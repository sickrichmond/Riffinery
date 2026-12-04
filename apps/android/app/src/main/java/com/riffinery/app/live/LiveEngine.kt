package com.riffinery.app.live

import com.riffinery.app.dsp.ChainParams
import com.riffinery.app.dsp.LiveChain
import com.riffinery.app.level.RunningMatch
import kotlin.math.pow
import kotlin.math.roundToInt

/** Where processed blocks go: AudioTrack on a device, a capture buffer in JVM tests. */
interface AudioSink {
    /** Writes a whole block (blocking until it is queued). Returns false if the sink is closed. */
    fun write(block: FloatArray): Boolean
    /** Underruns reported by the output (AudioTrack.getUnderrunCount), 0 if unknown. */
    val underruns: Int get() = 0
}

/** A/B match state the UI reads (published by the audio thread once per block). */
data class AbState(val tonedSelected: Boolean, val mode: String, val locked: Boolean, val targetDb: Double,
                   val dryDb: Double, val tonedDb: Double)

/**
 * One live playback session (pure Kotlin, so JVM tests drive the exact path the app uses): a fresh
 * [LoopSource] from the take's start, a fresh [LiveChain], a settings provider read exactly once per
 * block, and a sink. [step] = read snapshot -> read input block -> process -> write.
 *
 * A5 Step 3 (A/B, design/v5/sound-spec.md):
 * - [inputGain] is the load-time levelling gain (linear, -18 LUFS, clamped +24 dB); the chain input is
 *   `take * inputGain` rounded to float, like the Python evidence render.
 * - With [abMatch] on, "Original" is that levelled chain input delayed by the chain's 86 frames (so the two
 *   sides are sample-aligned and the switch never restarts), a [RunningMatch] is fed the aligned
 *   Original/Toned blocks and gives per-frame never-boost gains, and [tonedSelected] (read once per block)
 *   picks the side with a linear ~10 ms crossfade ([AB_XFADE_S]). [RunningMatch.notifyChange] is called on
 *   the first block whose params differ from the previous block's. Matched playback sits at Original's level.
 * - With [abMatch] off (the A4c Tone preview and its tests) the output is the chain output, bit for bit.
 *
 * A block is counted late when its processing took longer than its own playback time; every block's usage
 * (processing time / block duration) goes into a 0.1 % histogram so p99 can be read without allocation.
 */
class LiveEngine(
    take: FloatArray,
    val sampleRate: Int,
    val blockFrames: Int,
    private val settings: () -> ChainParams,
    private val sink: AudioSink,
    private val clock: () -> Long = System::nanoTime,
    private val inputGain: Float = 1f,
    private val abMatch: Boolean = false,
    private val tonedSelected: () -> Boolean = { true },
) {
    val source = LoopSource(take, sampleRate)
    val chain = LiveChain(sampleRate)
    private val inBuf = FloatArray(blockFrames)
    private val outBuf = FloatArray(blockFrames)
    private val blockNanos = blockFrames * 1_000_000_000L / sampleRate

    // A/B state (allocated only when used)
    val match: RunningMatch? = if (abMatch) RunningMatch(sampleRate, 1) else null
    private val toneBuf = if (abMatch) FloatArray(blockFrames) else outBuf
    private val delay = if (abMatch) FloatArray(LiveChain.LATENCY) else FloatArray(0)
    private var delayPos = 0
    private val dryD = if (abMatch) arrayOf(DoubleArray(blockFrames)) else emptyArray()
    private val tonD = if (abMatch) arrayOf(DoubleArray(blockFrames)) else emptyArray()
    private val gDry = if (abMatch) DoubleArray(blockFrames) else DoubleArray(0)
    private val gTon = if (abMatch) DoubleArray(blockFrames) else DoubleArray(0)
    private val xfFrames = maxOf(1, (AB_XFADE_S * sampleRate).roundToInt())
    private var mixW = 1.0 // 0 = Original, 1 = Toned
    private var lastParams: ChainParams? = null
    private var lastDryDb = Double.NaN; private var lastDryLin = 1.0
    private var lastTonDb = Double.NaN; private var lastTonLin = 1.0
    @Volatile var abState: AbState = AbState(true, "silent", false, 0.0, 0.0, 0.0); private set
    /** Frames since the session start at which the A/B selection flipped (for the bench's click check). */
    var lastToggleFrame = -1L; private set

    var blocks = 0L; private set
    var lateBlocks = 0L; private set
    var maxProcessNanos = 0L; private set
    private val usageHist = IntArray(USAGE_BINS)

    /** Take position (seconds) of the newest frame written to the sink, i.e. input position minus the 86-frame latency. */
    val outputPositionFrames: Int
        get() {
            val p = source.position - LiveChain.LATENCY
            return if (source.framesProduced <= LiveChain.LATENCY) 0 else if (p >= 0) p else p + (take0Size - source.fadeFrames)
        }
    private val take0Size = take.size

    /** Processes and writes one block. Returns false when the sink is closed. */
    fun step(): Boolean {
        val p = settings()             // the only read of the shared snapshot for this block
        source.read(inBuf)
        val t0 = clock()
        if (inputGain != 1f) for (i in 0 until blockFrames) inBuf[i] = inBuf[i] * inputGain
        chain.process(inBuf, p, toneBuf)
        if (abMatch) abMix(p)
        val dt = clock() - t0
        if (dt > blockNanos) lateBlocks++
        if (dt > maxProcessNanos) maxProcessNanos = dt
        usageHist[((dt * 1000) / blockNanos).toInt().coerceIn(0, USAGE_BINS - 1)]++
        blocks++
        return sink.write(outBuf)   // the sink must copy or consume outBuf before returning (it is reused)
    }

    private fun abMix(p: ChainParams) {
        val m = match!!
        val prev = lastParams
        if (prev != null && prev != p) m.notifyChange()
        lastParams = p
        val dd = dryD[0]; val td = tonD[0]
        for (i in 0 until blockFrames) {
            // Original = levelled input delayed by the chain latency (aligned with the toned output)
            val x = inBuf[i]
            dd[i] = delay[delayPos].toDouble()
            delay[delayPos] = x
            delayPos++; if (delayPos == delay.size) delayPos = 0
            td[i] = toneBuf[i].toDouble()
        }
        m.push(dryD, tonD, blockFrames, gDry, gTon)
        val wantToned = tonedSelected()
        val goal = if (wantToned) 1.0 else 0.0
        if (goal != mixW && (abState.tonedSelected != wantToned)) lastToggleFrame = source.framesProduced - blockFrames
        val stepW = 1.0 / xfFrames
        for (i in 0 until blockFrames) {
            if (mixW < goal) mixW = minOf(goal, mixW + stepW) else if (mixW > goal) mixW = maxOf(goal, mixW - stepW)
            val a = linDry(gDry[i]); val b = linTon(gTon[i])
            val y = (1.0 - mixW) * dd[i] * a + mixW * td[i] * b
            outBuf[i] = y.coerceIn(-1.0, 1.0).toFloat()
        }
        abState = AbState(wantToned, m.mode, m.locked, m.targetDb, gDry[blockFrames - 1], gTon[blockFrames - 1])
    }

    private fun linDry(db: Double): Double { if (db != lastDryDb) { lastDryDb = db; lastDryLin = 10.0.pow(db / 20.0) }; return lastDryLin }
    private fun linTon(db: Double): Double { if (db != lastTonDb) { lastTonDb = db; lastTonLin = 10.0.pow(db / 20.0) }; return lastTonLin }

    /** Usage percentile (fraction of the block's duration spent processing), from the 0.1 % histogram. */
    fun usagePercentile(q: Double): Double {
        val total = usageHist.sum()
        if (total == 0) return 0.0
        val need = kotlin.math.ceil(q * total).toInt().coerceAtLeast(1)
        var acc = 0
        for (b in usageHist.indices) { acc += usageHist[b]; if (acc >= need) return (b + 1) / 1000.0 }
        return USAGE_BINS / 1000.0
    }

    companion object {
        const val AB_XFADE_S = 0.010
        private const val USAGE_BINS = 3000 // 0.1 % bins up to 300 %
    }
}
