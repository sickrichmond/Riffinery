package com.riffinery.app.live

import com.riffinery.app.audio.WavFloat32Writer
import com.riffinery.app.dsp.ChainParams
import com.riffinery.app.dsp.DspChain
import com.riffinery.app.dsp.LiveChain
import com.riffinery.app.level.RunningMatch
import kotlin.math.pow
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.MessageDigest
import kotlin.math.abs
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.sqrt

/**
 * A5 Step 3 bench (pure Kotlin: the bench screen on the phone and the JVM tests run the same code).
 *
 * - [renderDrive]: the T1d evidence render of a phrase: levelled input (`x * float32(10^(ref/20))`, the
 *   load-time levelling gain) through the offline chain at STARTER_PRESET with the given drive.
 * - [clickCheck]: the A/B engine run offline on a phrase with the selection flipped every [toggleEveryS];
 *   for each toggle it compares the largest sample-to-sample step of the output inside the 10 ms crossfade
 *   with the largest step of either source after the applied never-boost match gains, in the same window.
 *   (The earlier metric used the sources before those gains, which flatters the ratio; both numbers are
 *   reported. The crossfade itself is unchanged.) A click shows as a ratio well above 1; a clean crossfade
 *   stays near or below 1, often with almost no margin once gains are applied.
 * - [LiveRun]: the 2-minute bench script (A/B every 2 s, a knob every 3 s, six settings).
 */
object AbBench {
    data class Render(val drive: Double, val frames: Int, val peakDbfs: Double, val rmsDbfs: Double, val sha256: String, val ms: Long,
                      val samples: FloatArray)

    fun levelled(x: FloatArray, gainLinear: Float): FloatArray = FloatArray(x.size) { x[it] * gainLinear }

    fun renderDrive(levelledPhrase: FloatArray, rate: Int, drive: Double, clock: () -> Long = System::nanoTime): Render {
        val t0 = clock()
        val y = DspChain.processMono(levelledPhrase, ChainParams.STARTER_PRESET.copy(drive = drive), rate)
        val ms = (clock() - t0) / 1_000_000
        var peak = 0.0; var ss = 0.0
        for (v in y) { peak = max(peak, abs(v.toDouble())); ss += v.toDouble() * v }
        return Render(drive, y.size, db(peak), db(sqrt(ss / maxOf(1, y.size))), sha256(y), ms, y)
    }

    fun sha256(y: FloatArray): String {
        val b = ByteBuffer.allocate(y.size * 4).order(ByteOrder.LITTLE_ENDIAN)
        for (v in y) b.putFloat(v)
        return MessageDigest.getInstance("SHA-256").digest(b.array()).joinToString("") { "%02x".format(it) }
    }

    fun wavBytes(y: FloatArray, rate: Int): ByteArray {
        val h = WavFloat32Writer.header(rate, y.size.toLong())
        val b = ByteBuffer.allocate(h.size + y.size * 4).order(ByteOrder.LITTLE_ENDIAN)
        b.put(h); for (v in y) b.putFloat(v)
        return b.array()
    }

    /**
     * [worstRatio] / [hardSwitchRatio] use the sources after the applied never-boost match gains (the metric
     * that should be reported). [worstRatioUngained] / [hardSwitchRatioUngained] are the earlier figures,
     * against the sources before those gains, which flatter the crossfade.
     */
    data class ClickResult(
        val toggles: Int, val worstRatio: Double, val worstStep: Double, val worstAtFrame: Long, val lockedBlocks: Int,
        val hardSwitchRatio: Double, val worstRatioUngained: Double, val hardSwitchRatioUngained: Double,
    )

    /** Captures the engine output and the two aligned sources, then scores the 10 ms crossfade both ways. */
    fun clickCheck(phrase: FloatArray, rate: Int, gainLinear: Float, params: ChainParams = ChainParams.STARTER_PRESET,
                   seconds: Double = 20.0, toggleEveryS: Double = 1.5, block: Int = LivePlayer.BLOCK_FRAMES): ClickResult {
        val frames = (seconds * rate).toInt()
        val out = FloatArray(frames + block)
        var written = 0
        val sink = object : AudioSink {
            override fun write(block: FloatArray): Boolean { block.copyInto(out, written, 0, minOf(block.size, out.size - written)); written += block.size; return true }
        }
        val toggleFrames = (toggleEveryS * rate).toLong()
        var produced = 0L
        val engine = LiveEngine(phrase, rate, block, { params }, sink, inputGain = gainLinear, abMatch = true,
            tonedSelected = { ((produced / toggleFrames) % 2L) == 0L })
        // reference sources, rebuilt the same way: Original = levelled input delayed 86; Toned = chain output
        val src = LoopSource(phrase, rate)
        val ref = LiveChain(rate)
        val rm = RunningMatch(rate, 1)
        val inb = FloatArray(block); val tb = FloatArray(block)
        val dry = FloatArray(frames + block + LiveChain.LATENCY); val ton = FloatArray(frames + block)
        val dryG = FloatArray(frames + block); val tonG = FloatArray(frames + block)
        val d = arrayOf(DoubleArray(block)); val t = arrayOf(DoubleArray(block))
        val gDry = DoubleArray(block); val gTon = DoubleArray(block)
        var locked = 0
        var pos = 0
        while (written < frames) {
            engine.step(); produced += block
            if (engine.abState.locked) locked++
            src.read(inb)
            for (i in 0 until block) inb[i] = inb[i] * gainLinear
            ref.process(inb, params, tb)
            inb.copyInto(dry, pos + LiveChain.LATENCY); tb.copyInto(ton, pos)
            for (i in 0 until block) { d[0][i] = dry[pos + i].toDouble(); t[0][i] = ton[pos + i].toDouble() }
            rm.push(d, t, block, gDry, gTon)
            for (i in 0 until block) {
                dryG[pos + i] = (dry[pos + i].toDouble() * 10.0.pow(gDry[i] / 20.0)).toFloat()
                tonG[pos + i] = (ton[pos + i].toDouble() * 10.0.pow(gTon[i] / 20.0)).toFloat()
            }
            pos += block
        }
        // Toggles happen at block starts: block b reads tonedSelected while produced == b * block.
        val xf = (LiveEngine.AB_XFADE_S * rate).toInt()
        var worst = 0.0; var worstStep = 0.0; var worstAt = -1L; var toggles = 0; var hard = 0.0
        var worstU = 0.0; var hardU = 0.0
        var prevSel = true
        for (b in 0 until frames / block) {
            val sel = ((b.toLong() * block / toggleFrames) % 2L) == 0L
            if (sel != prevSel) {
                toggles++
                val s = b * block
                val (r, h, step) = ratioAt(out, dryG, tonG, sel, s, frames, xf)
                val (rU, hU, _) = ratioAt(out, dry, ton, sel, s, frames, xf)
                if (h > hard) hard = h
                if (hU > hardU) hardU = hU
                if (rU > worstU) worstU = rU
                if (r > worst) { worst = r; worstStep = step; worstAt = s.toLong() }
            }
            prevSel = sel
        }
        return ClickResult(toggles, worst, worstStep, worstAt, locked, hard, worstU, hardU)
    }

    private fun ratioAt(out: FloatArray, dry: FloatArray, ton: FloatArray, sel: Boolean, s: Int, frames: Int, xf: Int): Triple<Double, Double, Double> {
        var stepOut = 0.0; var stepSrc = 1e-12
        for (n in maxOf(1, s) until minOf(frames, s + xf + 1)) {
            stepOut = max(stepOut, abs(out[n].toDouble() - out[n - 1]))
            stepSrc = max(stepSrc, abs(dry[n].toDouble() - dry[n - 1]))
            stepSrc = max(stepSrc, abs(ton[n].toDouble() - ton[n - 1]))
        }
        val (from, to) = if (sel) dry to ton else ton to dry
        val hard = if (s >= 1) abs(to[s].toDouble() - from[s - 1]) / stepSrc else 0.0
        return Triple(stepOut / stepSrc, hard, stepOut)
    }

    private fun db(v: Double) = if (v > 0) 20 * log10(v) else Double.NEGATIVE_INFINITY
}

/**
 * The 2-minute A5 bench live run, factored so the screen and a unit test share one script.
 * Starts with [ToneSettings.STARTER] and Toned selected. Every 1 s tick: A/B flips on even ticks
 * (every 2 s) and a knob is published on ticks divisible by 3 (every 3 s), cycling [SETTINGS].
 */
object LiveRun {
    const val DURATION_S = 120
    const val AB_EVERY_S = 2
    const val KNOB_EVERY_S = 3
    val SETTINGS: List<ToneSettings> = listOf(
        ToneSettings.STARTER,                                    // 1. flat EQ, low cut off, drive 3
        ToneSettings(drive = 7.0),                               // 2. drive 7
        ToneSettings(bassDb = 4.0, drive = 5.0),                 // 3. bass +4 dB, drive 5
        ToneSettings(midDb = -3.0, trebleDb = 5.0, drive = 3.0), // 4. mid -3 dB, treble +5 dB, drive 3
        ToneSettings(gainDb = 6.0, drive = 8.5),                 // 5. input gain +6 dB, drive 8.5
        ToneSettings(eqOn = false, drive = 2.0),                 // 6. EQ off, drive 2
    )

    data class Tick(val toned: Boolean?, val knob: ToneSettings?)
    data class Counts(val ticks: Int, val abToggles: Int, val knobEvents: Int)

    fun tick(n: Int, tonedNow: Boolean): Tick = Tick(
        toned = if (n % AB_EVERY_S == 0) !tonedNow else null,
        knob = if (n % KNOB_EVERY_S == 0) SETTINGS[(n / KNOB_EVERY_S) % SETTINGS.size] else null,
    )

    /** What a complete [DURATION_S]-tick run produces if every 1 s tick lands on time. */
    fun countsThrough(ticks: Int = DURATION_S): Counts {
        var ab = 0; var knobs = 0; var toned = true
        for (n in 1..ticks) {
            val t = tick(n, toned)
            if (t.toned != null) { ab++; toned = t.toned }
            if (t.knob != null) knobs++
        }
        return Counts(ticks, ab, knobs)
    }
}

