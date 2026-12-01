package com.riffinery.app.dsp

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.sqrt

/**
 * One biquad section, a0 normalised to 1, coefficients in double. Designs are the RBJ Audio EQ
 * Cookbook formulas exactly as written in `dsp.py` (same operation order).
 */
data class Biquad(val name: String, val b: DoubleArray, val a: DoubleArray) {
    init {
        require(b.size == 3 && a.size == 3 && a[0] == 1.0) { "biquad needs 3+3 coefficients with a0 = 1" }
    }

    /**
     * Filters [x] in place: transposed direct form II, zero initial state, double state, with the
     * same per-sample operation order as `scipy.signal.lfilter` for a 3-tap filter with a0 = 1.
     */
    fun filterInPlace(x: DoubleArray) {
        val b0 = b[0]; val b1 = b[1]; val b2 = b[2]; val a1 = a[1]; val a2 = a[2]
        var z0 = 0.0
        var z1 = 0.0
        for (i in x.indices) {
            val xn = x[i]
            val yn = z0 + b0 * xn
            z0 = z1 + xn * b1 - yn * a1
            z1 = xn * b2 - yn * a2
            x[i] = yn
        }
    }

    override fun equals(other: Any?): Boolean =
        other is Biquad && name == other.name && b.contentEquals(other.b) && a.contentEquals(other.a)

    override fun hashCode(): Int = 31 * (31 * name.hashCode() + b.contentHashCode()) + a.contentHashCode()

    companion object {
        const val HPF_Q = 0.7071067811865475 // 1/sqrt(2), as math computes it in dsp.py
        const val EQ_LOW_HZ = 120.0
        const val EQ_MID_HZ = 800.0
        const val EQ_MID_Q = 1.0
        const val EQ_HIGH_HZ = 3200.0

        private fun norm(name: String, b0: Double, b1: Double, b2: Double, a0: Double, a1: Double, a2: Double) =
            Biquad(name, doubleArrayOf(b0 / a0, b1 / a0, b2 / a0), doubleArrayOf(1.0, a1 / a0, a2 / a0))

        fun highpass(fc: Double, fs: Int): Biquad {
            val w0 = 2.0 * PI * fc / fs
            val c = cos(w0); val s = sin(w0)
            val al = s / (2.0 * HPF_Q)
            return norm("high_pass", (1 + c) / 2, -(1 + c), (1 + c) / 2, 1 + al, -2 * c, 1 - al)
        }

        fun lowShelf(f0: Double, gainDb: Double, fs: Int): Biquad {
            val aa = 10.0.pow(gainDb / 40.0)
            val w0 = 2.0 * PI * f0 / fs
            val c = cos(w0); val s = sin(w0)
            val al = s / 2.0 * sqrt(2.0) // S = 1
            val sa = 2.0 * sqrt(aa) * al
            return norm(
                "eq_low_shelf",
                aa * ((aa + 1) - (aa - 1) * c + sa),
                2 * aa * ((aa - 1) - (aa + 1) * c),
                aa * ((aa + 1) - (aa - 1) * c - sa),
                (aa + 1) + (aa - 1) * c + sa,
                -2 * ((aa - 1) + (aa + 1) * c),
                (aa + 1) + (aa - 1) * c - sa,
            )
        }

        fun highShelf(f0: Double, gainDb: Double, fs: Int): Biquad {
            val aa = 10.0.pow(gainDb / 40.0)
            val w0 = 2.0 * PI * f0 / fs
            val c = cos(w0); val s = sin(w0)
            val al = s / 2.0 * sqrt(2.0) // S = 1
            val sa = 2.0 * sqrt(aa) * al
            return norm(
                "eq_high_shelf",
                aa * ((aa + 1) + (aa - 1) * c + sa),
                -2 * aa * ((aa - 1) + (aa + 1) * c),
                aa * ((aa + 1) + (aa - 1) * c - sa),
                (aa + 1) - (aa - 1) * c + sa,
                2 * ((aa - 1) - (aa + 1) * c),
                (aa + 1) - (aa - 1) * c - sa,
            )
        }

        fun peaking(f0: Double, q: Double, gainDb: Double, fs: Int): Biquad {
            val aa = 10.0.pow(gainDb / 40.0)
            val w0 = 2.0 * PI * f0 / fs
            val c = cos(w0); val s = sin(w0)
            val al = s / (2.0 * q)
            return norm("eq_mid_peak", 1 + al * aa, -2 * c, 1 - al * aa, 1 + al / aa, -2 * c, 1 - al / aa)
        }

        /** Active biquads in chain order; neutral ones (0 Hz / 0 dB) are skipped, as in `dsp.biquads`. */
        fun active(p: ChainParams, fs: Int): List<Biquad> {
            val out = ArrayList<Biquad>(4)
            if (p.hpfHz != 0.0) out.add(highpass(p.hpfHz, fs))
            if (p.eqLowDb != 0.0) out.add(lowShelf(EQ_LOW_HZ, p.eqLowDb, fs))
            if (p.eqMidDb != 0.0) out.add(peaking(EQ_MID_HZ, EQ_MID_Q, p.eqMidDb, fs))
            if (p.eqHighDb != 0.0) out.add(highShelf(EQ_HIGH_HZ, p.eqHighDb, fs))
            return out
        }
    }
}
