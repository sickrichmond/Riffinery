package com.riffinery.app.dsp

import kotlin.math.abs
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.tanh

/**
 * Offline port of the T1d reference chain (`src/riffinery/dsp.py`, dsp_version t1-1 at f7c0452,
 * `precision="float64"`, the mode the goldens come from). Pure Kotlin, no Android imports.
 *
 * Order: input_gain -> high_pass -> eq_low_shelf -> eq_mid_peak -> eq_high_shelf -> [pickup] -> drive
 * (8x oversampled) -> [cab] -> output_guard. Pickup and cab are NOT ported (A5 Step 3: they stay off);
 * params with either on are rejected.
 *
 * Drive curve (T1d): k = C * expm1(B * drive) with B = [DRIVE_B], C = [DRIVE_C] (k(3) = 1.5, k(8.5) = 12),
 * S = 10^((-3/20)(1 - tanh(k)/k)), y = S * tanh(k u) / tanh(k). The goldens are checked with the k stored
 * as a hex double in each sidecar (`drive_k_hex`), so the test does not depend on expm1's last bit.
 *
 * Precision, mirroring the reference: the float32 input is widened to double, every stage (gain,
 * biquad coefficients and state, FIR taps, tanh, S and tanh(k)) runs in double, and the result is
 * rounded to float32 once, just before the guard; the guard works on that float32 output. In the
 * reference float64 mode the `dt.type(...)` casts in `soft_clip_oversampled` (k, tanh(k), S, the taps)
 * are casts to float64, i.e. no-ops, so there is no intermediate float32 rounding to reproduce.
 *
 * - `bypass`: a copy of the input, bit-identical; nothing runs, not even the guard.
 * - a module at its neutral value (0 dB, hpf 0, drive 0) is skipped (exact identity).
 * - zero latency, output length = input length; FIR edges treat samples outside the clip as 0.
 */
object DspChain {
    const val DSP_VERSION = "t1-1"
    /** Python's module order; "pickup" and "cab" are listed because the goldens list them, but not ported. */
    val MODULE_ORDER = listOf(
        "input_gain", "high_pass", "eq_low_shelf", "eq_mid_peak", "eq_high_shelf", "pickup", "drive", "cab", "output_guard",
    )
    const val DRIVE_B = 0.29733257189670953
    const val DRIVE_C = 1.0416672378623126
    const val DRIVE_OUT_LEVEL_DB = -3.0
    const val OVERSAMPLE = OversamplingTaps.FACTOR

    /** Largest float32 <= 10^(-1/20) (-1 dBFS), computed as `dsp._guard_ceiling` does: 0x3f642905. */
    val GUARD_CEILING: Float = run {
        val exact = 10.0.pow(-1.0 / 20.0)
        var c = exact.toFloat()
        if (c.toDouble() > exact) c = Math.nextDown(c)
        c
    }

    /** Base-rate samples per drive block; bounds memory to ~(BLOCK*8 + 689) doubles whatever the take length. */
    private const val BLOCK = 2048

    /** T1d curve: k = C * expm1(B * drive); k(0) = 0 (module off). */
    fun driveK(drive: Double): Double = if (drive == 0.0) 0.0 else DRIVE_C * Math.expm1(DRIVE_B * drive)

    /** S(drive) = 10^((-3/20)(1 - tanh(k)/k)), k = [driveK]; S(0) = 1. */
    fun driveLevel(drive: Double): Double = driveLevelForK(driveK(drive))

    /** S for a given k (the goldens pass their stored k here). */
    fun driveLevelForK(k: Double): Double {
        if (k == 0.0) return 1.0
        return 10.0.pow((DRIVE_OUT_LEVEL_DB / 20.0) * (1.0 - tanh(k) / k))
    }

    /** Pickup and cab are not ported; the app never turns them on. */
    internal fun requirePorted(p: ChainParams) {
        require(!p.pickup && !p.cab) { "pickup and cab are not ported to the app (A5 Step 3); got pickup=${p.pickup} cab=${p.cab}" }
    }

    /** Mono convenience: [process] on one channel. */
    fun processMono(x: FloatArray, params: ChainParams, sampleRate: Int): FloatArray =
        process(arrayOf(x), params, sampleRate)[0]

    /**
     * Runs the chain on planar float32 audio: `channels[c][frame]`, 1 (mono) or 2 (stereo) channels of
     * equal length. Returns new arrays; the input is never modified. Channels are processed
     * independently (as dsp.py does: biquads along axis 0, drive per column); the guard decision uses
     * the peak over all channels, as in dsp.py.
     *
     * Throws [IllegalArgumentException] for NaN/Inf input (checked before bypass, as in dsp.py), a
     * channel count other than 1 or 2, unequal lengths, or sampleRate <= 0.
     */
    fun process(channels: Array<FloatArray>, params: ChainParams, sampleRate: Int): Array<FloatArray> =
        process(channels, params, sampleRate, driveK(params.drive))

    /** As [process] with an explicit drive k (tests pass the golden's stored `drive_k_hex`). */
    internal fun processMonoWithK(x: FloatArray, params: ChainParams, sampleRate: Int, k: Double): FloatArray =
        process(arrayOf(x), params, sampleRate, k)[0]

    internal fun process(channels: Array<FloatArray>, params: ChainParams, sampleRate: Int, k: Double): Array<FloatArray> {
        require(channels.size == 1 || channels.size == 2) { "expected 1 or 2 channels, got ${channels.size}" }
        val n = channels[0].size
        require(channels.all { it.size == n }) { "channels must have equal length" }
        for (ch in channels) for (v in ch) require(v.isFinite()) { "input contains NaN or Inf" }
        if (params.bypass) return Array(channels.size) { channels[it].copyOf() }
        require(sampleRate > 0) { "sampleRate must be > 0, got $sampleRate" }
        requirePorted(params)

        val bqs = Biquad.active(params, sampleRate)
        val gain = if (params.inputGainDb != 0.0) 10.0.pow(params.inputGainDb / 20.0) else 1.0
        val out = Array(channels.size) { c ->
            val src = channels[c]
            val y = DoubleArray(n)
            if (params.inputGainDb != 0.0) {
                for (i in 0 until n) y[i] = src[i].toDouble() * gain
            } else {
                for (i in 0 until n) y[i] = src[i].toDouble()
            }
            for (bq in bqs) bq.filterInPlace(y)
            val z = if (params.drive != 0.0) softClipOversampled(y, k) else y
            FloatArray(n) { z[it].toFloat() }
        }
        guardInPlace(out)
        return out
    }

    /**
     * `dsp.guard`: if the peak over all samples is <= [GUARD_CEILING] nothing changes (bit-identical);
     * otherwise every sample above the ceiling is hard-clipped to +-ceiling and nothing else is touched.
     */
    internal fun guardInPlace(x: Array<FloatArray>) {
        val c = GUARD_CEILING
        var peak = 0f
        for (ch in x) for (v in ch) peak = max(peak, abs(v))
        if (peak <= c) return
        for (ch in x) for (i in ch.indices) {
            val v = ch[i]
            if (v > c) ch[i] = c else if (v < -c) ch[i] = -c
        }
    }

    /**
     * `dsp.soft_clip_oversampled` in float64 with factor 8, zero latency:
     *  up[t]   = sum_j (8 h[j]) * xs[t + D - j],  xs = x zero-stuffed by 8, t in 0 until 8n
     *  y[t]    = S * (tanh(k * up[t]) / tanh(k))
     *  out[i]  = sum_j h[j] * y[D + 8 i - j]
     * with h the 689 taps from coeffs.json (via [OversamplingTaps]) and D = 344; samples outside the
     * clip are zero. Computed block by block so memory does not grow with the take length; each output
     * sample is computed from exactly the same y values in the same order as a one-shot render.
     */
    internal fun softClipOversampled(x: DoubleArray, k: Double): DoubleArray {
        val n = x.size
        val out = DoubleArray(n)
        if (n == 0) return out
        val l = OVERSAMPLE
        val d = OversamplingTaps.DELAY
        val h = OversamplingTaps.TAPS
        val nt = h.size
        val hu = DoubleArray(nt) { h[it] * l }
        val norm = tanh(k)
        val level = driveLevelForK(k)
        val total = n.toLong() * l
        require(total + nt < Int.MAX_VALUE) { "take too long for the drive stage" }
        val totalI = total.toInt()

        val yBuf = DoubleArray(BLOCK * l + nt)
        var i0 = 0
        while (i0 < n) {
            val i1 = min(n, i0 + BLOCK)
            // y indices needed by outputs i0 until i1: [d + l*i0 - (nt-1), d + l*(i1-1)], clipped to the clip.
            val lo = max(0, d + l * i0 - (nt - 1))
            val hi = min(totalI - 1, d + l * (i1 - 1))
            for (t in lo..hi) {
                val r = t + d // index in the full upsampling convolution
                var j = r % l
                val jMax = min(nt - 1, r)
                val jMin = r - l * (n - 1) // keeps (r - j) / l < n
                if (j < jMin) j += ((jMin - j + l - 1) / l) * l
                var acc = 0.0
                while (j <= jMax) {
                    acc += hu[j] * x[(r - j) / l]
                    j += l
                }
                yBuf[t - lo] = level * (tanh(k * acc) / norm)
            }
            for (i in i0 until i1) {
                val m = d + l * i
                val jLo = max(0, m - hi)
                val jHi = min(nt - 1, m - lo)
                var acc = 0.0
                for (j in jLo..jHi) acc += h[j] * yBuf[m - j - lo]
                out[i] = acc
            }
            i0 = i1
        }
        return out
    }
}
