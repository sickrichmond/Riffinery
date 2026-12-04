package com.riffinery.app.dsp

import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.tanh

/**
 * Streaming (block-by-block) form of [DspChain] for one mono channel, with all state carried across
 * blocks. Same maths, same per-sample operation order, so the output is bit-identical to
 * [DspChain.processMono] on the same take, only delayed by [latencyFrames].
 *
 * Why a delay: the offline chain is zero-latency because its linear-phase oversampling FIRs look 344
 * high-rate samples ahead (D = 344 for both the up and the down FIR). Output frame i needs input up to
 * frame i + 86 (2 * 344 / 8), so a stream can only emit frame i once frame i + 86 has arrived: 86 frames
 * (1.79 ms at 48 kHz) when drive is on, 0 when drive is off or bypassed.
 *
 * Contract: [process] takes any block size and returns a block of the same size; output frame i comes
 * out latencyFrames frames after input frame i (the first latencyFrames outputs are 0f fill). At the end
 * of the take [finish] returns the frames still held back (see there). The -1 dBFS guard is applied per sample, which is
 * the same thing as the offline guard (it only ever changes samples above the ceiling). Input must be
 * finite (checked per block).
 */
class DspStream(private val params: ChainParams, sampleRate: Int) {
    init { DspChain.requirePorted(params) }
    private val bypass = params.bypass
    private val gain = if (params.inputGainDb != 0.0) 10.0.pow(params.inputGainDb / 20.0) else 1.0
    private val useGain = params.inputGainDb != 0.0
    private val useDrive = !bypass && params.drive != 0.0
    private val bqs: List<Biquad> = if (bypass) emptyList() else {
        require(sampleRate > 0) { "sampleRate must be > 0, got $sampleRate" }
        Biquad.active(params, sampleRate)
    }
    private val bqCoef = Array(bqs.size) { doubleArrayOf(bqs[it].b[0], bqs[it].b[1], bqs[it].b[2], bqs[it].a[1], bqs[it].a[2]) }
    private val bqZ = Array(bqs.size) { DoubleArray(2) }

    val latencyFrames: Int = if (useDrive) LOOKAHEAD else 0

    // Drive state. Absolute indices: x = frames after the biquads, y = 8x-rate shaped samples.
    private val l = OversamplingTaps.FACTOR
    private val d = OversamplingTaps.DELAY
    private val h = OversamplingTaps.TAPS
    private val nt = h.size
    private val hu = DoubleArray(nt) { h[it] * l }
    private val k = DspChain.driveK(params.drive)
    private val norm = tanh(k)
    private val level = DspChain.driveLevel(params.drive)
    private val xRing = DoubleArray(X_RING)
    private val yRing = DoubleArray(Y_RING)
    private var nx = 0L // frames received
    private var ny = 0L // y samples computed (indices 0 until ny)
    private var nOut = 0L // output frames emitted (drive path)
    private var finished = false

    fun process(input: FloatArray): FloatArray {
        check(!finished) { "stream already finished" }
        for (v in input) require(v.isFinite()) { "input contains NaN or Inf" }
        val out = FloatArray(input.size)
        if (bypass) {
            input.copyInto(out)
            return out
        }
        for (n in input.indices) {
            val x = stage1(input[n])
            out[n] = if (useDrive) pushDrive(x) else guard(x)
        }
        return out
    }

    /**
     * Ends the take and returns the output frames still held back: min(latencyFrames, frames received),
     * or none when latency is 0. Concatenate every [process] result and this, then drop the first
     * min(latencyFrames, frames received) frames: that is the offline render, frame for frame.
     */
    fun finish(): FloatArray {
        check(!finished) { "stream already finished" }
        finished = true
        if (!useDrive || nx == 0L) return FloatArray(0)
        val n = nx
        val total = n * l
        // Remaining y up to the end of the clip; y beyond the clip is 0 (not summed), as offline.
        while (ny < total) computeY(ny, n)
        val rest = FloatArray((n - nOut).toInt())
        var idx = 0
        while (nOut < n) rest[idx++] = guard(downsample(nOut, total))
        return rest
    }

    /** Gain then the biquads, per sample, in double (same operation order as Biquad.filterInPlace). */
    private fun stage1(v: Float): Double {
        var y = if (useGain) v.toDouble() * gain else v.toDouble()
        for (s in bqCoef.indices) {
            val c = bqCoef[s]; val z = bqZ[s]
            val xn = y
            val yn = z[0] + c[0] * xn
            z[0] = z[1] + xn * c[1] - yn * c[3]
            z[1] = xn * c[2] - yn * c[4]
            y = yn
        }
        return y
    }

    private fun guard(v: Double): Float {
        val f = v.toFloat()
        val c = DspChain.GUARD_CEILING
        return if (f > c) c else if (f < -c) -c else f
    }

    private fun pushDrive(x: Double): Float {
        xRing[(nx and X_MASK).toInt()] = x
        nx++
        // y[t] needs x up to (t + d) / l; with nx frames known that is t <= l*nx - d - 1.
        val tMax = l * nx - d - 1
        while (ny <= tMax) computeY(ny, -1L)
        // out[i] needs y up to d + l*i.
        return if (nOut + LOOKAHEAD < nx) guard(downsample(nOut, -1L)) else 0f
    }

    /** y[t] = S * (tanh(k * up[t]) / tanh(k)); [n] = clip length once known (finish), else -1. */
    private fun computeY(t: Long, n: Long) {
        val r = t + d
        var j = (r % l).toInt()
        val jMax = min((nt - 1).toLong(), r).toInt()
        if (n >= 0) {
            val jMin = r - l * (n - 1)
            if (j < jMin) j += (((jMin - j + l - 1) / l) * l).toInt()
        }
        var acc = 0.0
        while (j <= jMax) {
            acc += hu[j] * xRing((r - j) / l)
            j += l
        }
        yRing[(t and Y_MASK).toInt()] = level * (tanh(k * acc) / norm)
        ny = t + 1
    }

    /** out[i] = sum_j h[j] * y[d + l*i - j] over the y inside the clip; [total] = l*n once known, else -1. */
    private fun downsample(i: Long, total: Long): Double {
        val m = d + l * i
        val jLo = if (total >= 0) max(0L, m - (total - 1)).toInt() else 0
        val jHi = min((nt - 1).toLong(), m).toInt()
        var acc = 0.0
        for (j in jLo..jHi) acc += h[j] * yRing[((m - j) and Y_MASK).toInt()]
        nOut = i + 1
        return acc
    }

    private fun xRing(idx: Long): Double = xRing[(idx and X_MASK).toInt()]

    companion object {
        /** Output frame i needs input frame i + 86 (two 344-sample half-FIRs at 8x). */
        const val LOOKAHEAD = 2 * 344 / 8
        private const val X_RING = 256
        private const val X_MASK = (X_RING - 1).toLong()
        private const val Y_RING = 2048
        private const val Y_MASK = (Y_RING - 1).toLong()
    }
}
