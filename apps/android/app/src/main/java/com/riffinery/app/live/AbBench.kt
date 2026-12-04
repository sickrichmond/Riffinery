package com.riffinery.app.live

import com.riffinery.app.audio.WavFloat32Writer
import com.riffinery.app.dsp.ChainParams
import com.riffinery.app.dsp.DspChain
import com.riffinery.app.dsp.LiveChain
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
 *   with the largest step either source (Original or Toned, each with its applied gain) has in the same
 *   window. A click (a discontinuity) shows as a ratio well above 1; a clean crossfade stays near or below 1.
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

    /** [hardSwitchRatio]: the same ratio for an instant (no-crossfade) switch at each toggle, the negative control. */
    data class ClickResult(val toggles: Int, val worstRatio: Double, val worstStep: Double, val worstAtFrame: Long, val lockedBlocks: Int,
                           val hardSwitchRatio: Double)

    /** Captures the engine output and the two aligned, gained sources for the click check. */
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
        val inb = FloatArray(block); val tb = FloatArray(block)
        val dry = FloatArray(frames + block + LiveChain.LATENCY); val ton = FloatArray(frames + block)
        var locked = 0
        var pos = 0
        while (written < frames) {
            engine.step(); produced += block
            if (engine.abState.locked) locked++
            src.read(inb)
            for (i in 0 until block) inb[i] = inb[i] * gainLinear
            ref.process(inb, params, tb)
            inb.copyInto(dry, pos + LiveChain.LATENCY); tb.copyInto(ton, pos)
            pos += block
        }
        // Toggles happen at block starts: block b reads tonedSelected while produced == b * block.
        val xf = (LiveEngine.AB_XFADE_S * rate).toInt()
        var worst = 0.0; var worstStep = 0.0; var worstAt = -1L; var toggles = 0; var hard = 0.0
        var prevSel = true
        for (b in 0 until frames / block) {
            val sel = ((b.toLong() * block / toggleFrames) % 2L) == 0L
            if (sel != prevSel) {
                toggles++
                val s = b * block
                var stepOut = 0.0; var stepSrc = 1e-12
                for (n in maxOf(1, s) until minOf(frames, s + xf + 1)) {
                    stepOut = max(stepOut, abs(out[n].toDouble() - out[n - 1]))
                    stepSrc = max(stepSrc, abs(dry[n].toDouble() - dry[n - 1]))
                    stepSrc = max(stepSrc, abs(ton[n].toDouble() - ton[n - 1]))
                }
                val r = stepOut / stepSrc
                // instant switch from the old side to the new side at frame s (ungained sources)
                val (from, to) = if (sel) dry to ton else ton to dry
                if (s >= 1) hard = max(hard, abs(to[s].toDouble() - from[s - 1]) / stepSrc)
                if (r > worst) { worst = r; worstStep = stepOut; worstAt = s.toLong() }
            }
            prevSel = sel
        }
        return ClickResult(toggles, worst, worstStep, worstAt, locked, hard)
    }

    private fun db(v: Double) = if (v > 0) 20 * log10(v) else Double.NEGATIVE_INFINITY
}
