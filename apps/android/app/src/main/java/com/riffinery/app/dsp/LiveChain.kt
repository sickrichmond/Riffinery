package com.riffinery.app.dsp

import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.tanh

/**
 * Live (playback) form of the a4a-2 chain, mono, block by block, for the Tone screen (A4c). Settings may
 * change between blocks; the maths per sample is the same as [DspChain] / [DspStream] (no DSP change):
 *
 *  - A new [ChainParams] snapshot is applied only at a block boundary (it is a [process] argument).
 *  - Filter and oversampling state is never reset. A biquad whose setting changes keeps its state and
 *    only gets new coefficients. A section at its neutral value is skipped exactly as offline does, but
 *    only while its state is exactly zero; if it still holds state (it was just switched to neutral) it
 *    keeps running with its neutral coefficients (b == a) so the old state settles out instead of being
 *    dropped.
 *  - A change of input gain ramps linearly over exactly one block: g[n] = g0 + (g1 - g0) * (n + 1) / B,
 *    so the last sample of the block is at the new gain.
 *  - **Fixed latency of [LATENCY] = 86 frames whatever the settings.** The oversampling front end (x
 *    history, 8x up-FIR, shaper, y history) runs on every sample even at drive 0, with the identity shaper
 *    y = u at drive 0 (the drive -> 0 limit of S * tanh(k u) / tanh(k)). So the oversampler is always
 *    warm: switching drive on mid-stream finds a full, real history, not silence.
 *    Output frame i (emitted 86 frames after input frame i) is the down-FIR of y when any y in its
 *    window [8i - 344, 8i + 344] was shaped with drive on, else the exact delayed identity x[i]. With
 *    drive 0 from the start that is offline-with-drive-skipped delayed by 86, bit for bit; with constant
 *    drive > 0 it is [DspStream] (= offline) delayed by 86, bit for bit. Switching drive on or off moves
 *    between the two paths when the down-FIR window is all linear, where both agree to within the
 *    FIR's passband ripple, and the drive itself fades in or out across the window (the change is
 *    applied to input frames from the boundary on, heard 86 frames later), with no timing shift.
 *  - The -1 dBFS guard runs per sample (same result as the offline guard).
 */
class LiveChain(private val sampleRate: Int) {
    // (See [flush]: values below 1e-60 are set to 0 so silence cannot fall into slow subnormal arithmetic.)
    init { require(sampleRate > 0) { "sampleRate must be > 0, got $sampleRate" } }

    private var params: ChainParams? = null

    // input gain
    private var gainNow = 1.0

    // biquad slots in chain order: high_pass, eq_low_shelf, eq_mid_peak, eq_high_shelf
    private val value = DoubleArray(4) { Double.NaN }
    private val coef = Array(4) { DoubleArray(5) }
    private val z = Array(4) { DoubleArray(2) }

    // drive / oversampling
    private val l = OversamplingTaps.FACTOR
    private val d = OversamplingTaps.DELAY
    private val h = OversamplingTaps.TAPS
    private val nt = h.size
    private val hu = DoubleArray(nt) { h[it] * l }
    private var driveOn = false
    private var k = 0.0
    private var norm = 1.0
    private var level = 1.0
    private val xRing = DoubleArray(X_RING)
    private val yRing = DoubleArray(Y_RING)
    private var nx = 0L
    private var ny = 0L
    private var lastShapedY = Long.MIN_VALUE / 2

    /** The snapshot used for the most recent block (null before the first block). */
    val currentParams: ChainParams? get() = params

    /** Input frames consumed so far. */
    val framesIn: Long get() = nx

    /** Processes one block with [p] (read once, here). Returns a new block of the same size, 86 frames late. */
    fun process(input: FloatArray, p: ChainParams): FloatArray {
        val out = FloatArray(input.size)
        process(input, p, out)
        return out
    }

    fun process(input: FloatArray, p: ChainParams, out: FloatArray) {
        require(out.size >= input.size)
        for (v in input) require(v.isFinite()) { "input contains NaN or Inf" }
        require(!p.bypass) { "bypass is not a live setting (A5 does A/B)" }
        DspChain.requirePorted(p)
        val prev = params
        val gainTarget = if (p.inputGainDb != 0.0) 10.0.pow(p.inputGainDb / 20.0) else 1.0
        val gainStart = if (prev == null) gainTarget else gainNow
        if (prev == null || prev != p) apply(p)
        params = p
        val nb = input.size
        val ramp = gainStart != gainTarget
        for (n in 0 until nb) {
            val g = if (ramp) gainStart + (gainTarget - gainStart) * (n + 1).toDouble() / nb else gainTarget
            val s = stage1(input[n].toDouble() * g)
            out[n] = push(s)
        }
        gainNow = gainTarget
    }

    private fun apply(p: ChainParams) {
        setSection(0, p.hpfHz) { Biquad.highpass(it, sampleRate) }
        setSection(1, p.eqLowDb) { Biquad.lowShelf(Biquad.EQ_LOW_HZ, it, sampleRate) }
        setSection(2, p.eqMidDb) { Biquad.peaking(Biquad.EQ_MID_HZ, Biquad.EQ_MID_Q, it, sampleRate) }
        setSection(3, p.eqHighDb) { Biquad.highShelf(Biquad.EQ_HIGH_HZ, it, sampleRate) }
        driveOn = p.drive != 0.0
        if (driveOn) {
            k = DspChain.driveK(p.drive)
            norm = tanh(k)
            level = DspChain.driveLevel(p.drive)
        }
    }

    private inline fun setSection(i: Int, v: Double, design: (Double) -> Biquad) {
        if (value[i] == v) return
        value[i] = v
        val bq = if (v != 0.0) design(v) else neutral(i)
        coef[i][0] = bq.b[0]; coef[i][1] = bq.b[1]; coef[i][2] = bq.b[2]; coef[i][3] = bq.a[1]; coef[i][4] = bq.a[2]
    }

    /** Neutral coefficients (b == a, an identity filter) used only while a neutral section's state settles. */
    private fun neutral(i: Int): Biquad = when (i) {
        0 -> Biquad("high_pass", doubleArrayOf(1.0, 0.0, 0.0), doubleArrayOf(1.0, 0.0, 0.0))
        1 -> Biquad.lowShelf(Biquad.EQ_LOW_HZ, 0.0, sampleRate)
        2 -> Biquad.peaking(Biquad.EQ_MID_HZ, Biquad.EQ_MID_Q, 0.0, sampleRate)
        else -> Biquad.highShelf(Biquad.EQ_HIGH_HZ, 0.0, sampleRate)
    }

    /** Gain is already applied; biquads in double, same per-sample operation order as Biquad.filterInPlace. */
    private fun stage1(v: Double): Double {
        var y = v
        for (s in 0 until 4) {
            val zz = z[s]
            if (value[s] == 0.0 && zz[0] == 0.0 && zz[1] == 0.0) continue // neutral and settled: skipped, as offline
            val c = coef[s]
            val xn = y
            val yn = zz[0] + c[0] * xn
            zz[0] = flush(zz[1] + xn * c[1] - yn * c[3])
            zz[1] = flush(xn * c[2] - yn * c[4])
            y = yn
        }
        return y
    }

    /**
     * Real-time guard, live path only: values below [TINY] (1e-60, about -1200 dBFS) become exactly 0.
     * Without it, silence after sound lets the filter states decay into subnormal doubles, which are up to
     * ~25x slower on x86 (measured: 2.4 ms -> 54 ms per 1024-frame block on the JVM), so a quiet take would
     * drop out. Any signal whose values stay above 1e-60 is processed bit-identically to offline (the tests
     * check it); below it, every output float32 would be 0 or within the last subnormal anyway.
     */
    private fun flush(v: Double): Double = if (v < TINY && v > -TINY) 0.0 else v

    private fun guard(v: Double): Float {
        val f = v.toFloat()
        val c = DspChain.GUARD_CEILING
        return if (f > c) c else if (f < -c) -c else f
    }

    private fun push(x: Double): Float {
        xRing[(nx and X_MASK).toInt()] = flush(x)
        nx++
        val tMax = l * nx - d - 1
        while (ny <= tMax) computeY(ny)
        val i = nx - 1 - LATENCY
        if (i < 0) return 0f
        val m = d + l * i
        return if (driveOn || m - (nt - 1) <= lastShapedY) guard(downsample(m)) else guard(xRing[(i and X_MASK).toInt()])
    }

    private fun computeY(t: Long) {
        val r = t + d
        var j = (r % l).toInt()
        val jMax = min((nt - 1).toLong(), r).toInt()
        var acc = 0.0
        while (j <= jMax) {
            acc += hu[j] * xRing[(((r - j) / l) and X_MASK).toInt()]
            j += l
        }
        yRing[(t and Y_MASK).toInt()] = if (driveOn) {
            lastShapedY = t
            flush(level * (tanh(k * acc) / norm))
        } else flush(acc)
        ny = t + 1
    }

    private fun downsample(m: Long): Double {
        val jHi = min((nt - 1).toLong(), m).toInt()
        var acc = 0.0
        for (j in 0..jHi) acc += h[j] * yRing[((m - j) and Y_MASK).toInt()]
        return acc
    }

    companion object {
        /** Fixed live latency in frames: output frame i needs input frame i + 86 (two 344-tap half-FIRs at 8x). */
        const val LATENCY = DspStream.LOOKAHEAD
        const val TINY = 1e-60
        private const val X_RING = 256
        private const val X_MASK = (X_RING - 1).toLong()
        private const val Y_RING = 2048
        private const val Y_MASK = (Y_RING - 1).toLong()
    }
}
