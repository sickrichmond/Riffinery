package com.riffinery.app.dsp

import java.util.Random
import kotlin.math.PI
import kotlin.math.exp
import kotlin.math.sin

/**
 * Debug-only render-time benchmark for A4b (src/debug, not in release builds). Renders a synthetic,
 * deterministic 60 s mono take at 48 kHz with the golden `extremes` param set (every module active,
 * drive 10) through [DspChain.processMono]. Wall-clock times via System.nanoTime: [warmups] untimed
 * renders first (JIT/ART warm-up), then [runs] timed renders. No audio is written anywhere.
 */
object DspBenchmark {
    val EXTREMES = ChainParams(
        bypass = false, inputGainDb = 12.0, hpfHz = 200.0, eqLowDb = 12.0, eqMidDb = -12.0, eqHighDb = 12.0, drive = 10.0,
    )

    /** Strum-like test signal: a pluck chord every 0.5 s (6 decaying partials stacks) plus low noise, seed 42. */
    fun take(seconds: Int = 60, rate: Int = 48_000): FloatArray {
        val n = seconds * rate
        val rnd = Random(42)
        val f = doubleArrayOf(82.41, 110.0, 146.83, 196.0, 246.94, 329.63)
        return FloatArray(n) { i ->
            val t = (i % (rate / 2)).toDouble() / rate
            var s = 0.0
            for (q in f.indices) s += sin(2 * PI * f[q] * (i.toDouble() / rate)) * exp(-t * (3.0 + q))
            (0.06 * s + 0.002 * rnd.nextGaussian()).toFloat()
        }
    }

    data class Result(val frames: Int, val rate: Int, val warmups: Int, val timedMs: List<Double>, val checksum: Double) {
        val medianMs: Double get() = timedMs.sorted().let { if (it.size % 2 == 1) it[it.size / 2] else (it[it.size / 2 - 1] + it[it.size / 2]) / 2 }
        val minMs: Double get() = timedMs.min()
        val realtimeFactor: Double get() = frames.toDouble() / rate * 1000.0 / medianMs
        override fun toString(): String =
            "frames=$frames rate=$rate audio_s=${frames / rate} params=extremes warmups=$warmups " +
                "timed_ms=${timedMs.joinToString(prefix = "[", postfix = "]") { "%.1f".format(it) }} " +
                "median_ms=${"%.1f".format(medianMs)} min_ms=${"%.1f".format(minMs)} " +
                "x_realtime=${"%.1f".format(realtimeFactor)} checksum=$checksum"
    }

    fun run(warmups: Int = 2, runs: Int = 5, seconds: Int = 60, rate: Int = 48_000): Result {
        val x = take(seconds, rate)
        var sink = 0.0
        repeat(warmups) { sink += DspChain.processMono(x, EXTREMES, rate)[rate] }
        val times = ArrayList<Double>(runs)
        var checksum = 0.0
        repeat(runs) {
            val t0 = System.nanoTime()
            val y = DspChain.processMono(x, EXTREMES, rate)
            val t1 = System.nanoTime()
            times.add((t1 - t0) / 1e6)
            checksum = 0.0
            for (v in y) checksum += v
        }
        if (sink.isNaN()) throw IllegalStateException("NaN in warm-up output")
        return Result(x.size, rate, warmups, times, checksum)
    }
}
