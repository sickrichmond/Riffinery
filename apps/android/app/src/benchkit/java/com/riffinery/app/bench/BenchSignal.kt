package com.riffinery.app.bench

import java.util.Random

/**
 * Deterministic synthetic test take for the A4c0 benchmark: 60 s mono at 48 kHz, generated in code
 * (no audio file). Single-note pluck bursts and 6-string strums (down/up, 8-14 ms between strings) at
 * positions, pitches and levels drawn from java.util.Random(SEED), plus a little noise. Only
 * StrictMath and java.util.Random are used, so the samples are bit-identical on every JVM/ART.
 */
object BenchSignal {
    const val SEED = 20261201L
    const val RATE = 48_000
    const val SECONDS = 60

    // Open-position chord voicings (Hz), low to high string.
    private val CHORDS = arrayOf(
        doubleArrayOf(82.41, 123.47, 164.81, 207.65, 246.94, 329.63), // E
        doubleArrayOf(110.0, 164.81, 220.0, 277.18, 329.63, 440.0), // A (5 strings + top E)
        doubleArrayOf(98.0, 123.47, 146.83, 196.0, 293.66, 392.0), // G
        doubleArrayOf(130.81, 164.81, 196.0, 261.63, 329.63, 392.0), // C
    )

    fun generate(seconds: Int = SECONDS, rate: Int = RATE): FloatArray {
        val n = seconds * rate
        val buf = DoubleArray(n)
        val rnd = Random(SEED)
        var t = 0.05
        while (t < seconds - 0.1) {
            if (rnd.nextDouble() < 0.6) {
                val chord = CHORDS[rnd.nextInt(CHORDS.size)]
                val down = rnd.nextBoolean()
                val gap = 0.008 + 0.006 * rnd.nextDouble()
                val amp = 0.06 + 0.06 * rnd.nextDouble()
                for (s in 0 until 6) {
                    val idx = if (down) s else 5 - s
                    pluck(buf, rate, t + s * gap, chord[idx], amp * (0.8 + 0.4 * rnd.nextDouble()), rnd)
                }
            } else {
                val f = 82.41 * StrictMath.pow(2.0, rnd.nextInt(24) / 12.0)
                pluck(buf, rate, t, f, 0.15 + 0.2 * rnd.nextDouble(), rnd)
            }
            t += 0.25 + 0.5 * rnd.nextDouble()
        }
        val noise = Random(SEED + 1)
        return FloatArray(n) { (buf[it] + 0.001 * noise.nextGaussian()).toFloat() }
    }

    /**
     * A pick attack (short noise burst) plus 8 decaying harmonics, 1.5 s long. Sines and decays use
     * recurrences (one StrictMath cos/sin/exp per harmonic), so generation is fast on a phone too and
     * stays bit-identical everywhere (plain IEEE multiply/add only).
     */
    private fun pluck(buf: DoubleArray, rate: Int, start: Double, f0: Double, amp: Double, rnd: Random) {
        val i0 = (start * rate).toInt()
        val len = minOf((1.5 * rate).toInt(), buf.size - i0)
        val decay = 2.0 + 3.0 * rnd.nextDouble()
        for (hN in 1..8) {
            val fh = f0 * hN
            if (fh > rate * 0.45) break
            val w = 2.0 * StrictMath.PI * fh / rate
            val c2 = 2.0 * StrictMath.cos(w)
            val g = StrictMath.exp(-decay * (1.0 + 0.35 * hN) / rate)
            val a = amp / hN
            var sPrev = -StrictMath.sin(w)
            var sCur = 0.0
            var env = 1.0
            for (i in 0 until len) {
                buf[i0 + i] += a * env * sCur
                val next = c2 * sCur - sPrev
                sPrev = sCur; sCur = next
                env *= g
            }
        }
        for (i in 0 until minOf(96, len)) buf[i0 + i] += amp * 0.5 * (rnd.nextDouble() * 2 - 1) * (1.0 - i / 96.0)
    }
}
