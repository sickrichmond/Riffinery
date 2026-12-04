package com.riffinery.app.dsp

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.Random
import kotlin.math.abs
import kotlin.math.log10
import kotlin.math.tanh

/** Engine-level checks that the T1d goldens (48 of 56 ported; cab/pickup skipped) do not cover on their own. */
class DspChainTest {

    @Test
    fun tapsAreTheCoeffsJsonTapsBitForBit() {
        val coeffs = GoldenFiles.json("coeffs.json")
        assertEquals(OversamplingTaps.COEFFS_SHA256, GoldenFiles.sha256("coeffs.json"))
        assertEquals(OversamplingTaps.DSP_VERSION, coeffs.getString("dsp_version"))
        val os = coeffs.getJSONObject("oversampling")
        assertEquals(OversamplingTaps.FACTOR, os.getInt("factor"))
        assertEquals(OversamplingTaps.DELAY, os.getInt("delay_D_high_rate"))
        assertEquals(OversamplingTaps.NUM_TAPS, os.getInt("num_taps"))
        val taps = os.getJSONArray("taps")
        assertEquals(689, taps.length())
        assertEquals(689, OversamplingTaps.TAPS.size)
        for (i in 0 until taps.length()) {
            val ref = java.lang.Double.parseDouble(taps.get(i).toString())
            assertEquals("tap $i", ref.toRawBits(), OversamplingTaps.TAPS[i].toRawBits())
        }
    }

    @Test
    fun guardCeilingIs0x3f642905() {
        assertEquals(0x3f642905, DspChain.GUARD_CEILING.toRawBits())
        val g = GoldenFiles.json("coeffs.json").getJSONObject("output_guard")
        assertEquals("0x3f642905", g.getString("ceiling_float32_bits"))
    }

    @Test
    fun driveLevelMatchesFormulaAndIsContinuousAtZero() {
        assertEquals(1.0, DspChain.driveLevel(0.0), 0.0)
        assertEquals(1.0, DspChain.driveLevel(1e-9), 1e-12)
        // Python dsp.drive_level (t1-1): -1.760947 dB at drive 4, -2.844801 at 10, -1.189703 at 3.
        assertEquals(-1.760947118957317, 20 * log10(DspChain.driveLevel(4.0)), 1e-9)
        assertEquals(-2.8448013490406083, 20 * log10(DspChain.driveLevel(10.0)), 1e-9)
        assertEquals(-1.189703492710267, 20 * log10(DspChain.driveLevel(3.0)), 1e-9)
    }

    /**
     * T1d curve vs coeffs.json `drive.k_at_drive_0_to_10_hex` (exact doubles from NumPy). Tolerance: 2 ulp,
     * because Java's StrictMath/Math.expm1 is not guaranteed bit-equal to the C library's; the goldens
     * themselves are run with the stored k (GoldenCasesTest), so this tolerance never reaches them.
     */
    @Test
    fun driveCurveMatchesStoredHexKWithin2Ulp() {
        val d = GoldenFiles.json("coeffs.json").getJSONObject("drive")
        assertEquals(DspChain.DRIVE_B.toRawBits(), d.getDouble("curve_B").toRawBits())
        assertEquals(DspChain.DRIVE_C.toRawBits(), d.getDouble("curve_C").toRawBits())
        val hex = d.getJSONArray("k_at_drive_0_to_10_hex")
        assertEquals(11, hex.length())
        var maxUlp = 0.0
        for (i in 0..10) {
            val want = java.lang.Double.parseDouble(hex.getString(i))
            val got = DspChain.driveK(i.toDouble())
            if (want == 0.0) { assertEquals(0.0, got, 0.0); continue }
            val ulps = abs(got - want) / Math.ulp(want)
            maxUlp = maxOf(maxUlp, ulps)
            assertTrue("drive $i: k=$got want=$want ($ulps ulp)", ulps <= 2.0)
        }
        assertEquals(1.5, DspChain.driveK(3.0), Math.ulp(1.5) * 2)
        assertEquals(12.0, DspChain.driveK(8.5), Math.ulp(12.0) * 2)
        println("driveK vs stored hex: max ${maxUlp} ulp")
    }

    @Test
    fun starterPresetIsPythonStarter() {
        val s = ChainParams.STARTER_PRESET
        // params.STARTER_PRESET: input_gain_db 0, hpf_hz 0, eq 0/0/0, pickup false, drive 3, cab false.
        assertEquals(ChainParams(drive = 3.0), s)
        assertEquals(s, ChainParams.fromMap(mapOf("bypass" to false, "input_gain_db" to 0.0, "hpf_hz" to 0.0,
            "eq_low_db" to 0.0, "eq_mid_db" to 0.0, "eq_high_db" to 0.0, "pickup" to false, "drive" to 3.0, "cab" to false)))
    }

    @Test
    fun pickupAndCabAreRejectedNotPorted() {
        val x = FloatArray(16)
        assertThrows(IllegalArgumentException::class.java) { DspChain.processMono(x, ChainParams(pickup = true), 48_000) }
        assertThrows(IllegalArgumentException::class.java) { DspChain.processMono(x, ChainParams(cab = true), 48_000) }
        assertThrows(IllegalArgumentException::class.java) { DspStream(ChainParams(cab = true), 48_000) }
        assertThrows(IllegalArgumentException::class.java) { LiveChain(48_000).process(x, ChainParams(drive = 3.0, pickup = true)) }
    }

    /** Starter with drive 0 (EQ flat, low cut off) is the dry signal, bit for bit, offline. */
    @Test
    fun starterAtDriveZeroIsDryOffline() {
        val rnd = Random(3)
        val x = FloatArray(20_000) { (rnd.nextGaussian() * 0.2).toFloat().coerceIn(-0.85f, 0.85f) }
        val y = DspChain.processMono(x, ChainParams.STARTER_PRESET.copy(drive = 0.0), 48_000)
        for (i in x.indices) assertEquals(x[i].toRawBits(), y[i].toRawBits())
    }

    @Test
    fun blockedDriveEqualsOneShotReferenceBitForBit() {
        // Literal one-shot transcription of dsp.soft_clip_oversampled (full zero-stuffed signal, full
        // convolutions, then slicing) on a signal long enough to cross several BLOCK boundaries.
        val rnd = Random(1234)
        for (n in intArrayOf(1, 7, 2047, 2048, 2049, 5000)) {
            val x = DoubleArray(n) { rnd.nextGaussian() * 0.3 }
            val drive = 7.3
            val got = DspChain.softClipOversampled(x, DspChain.driveK(drive))
            val want = oneShot(x, drive)
            assertEquals(n, got.size)
            for (i in 0 until n) assertEquals("n=$n i=$i", want[i].toRawBits(), got[i].toRawBits())
        }
    }

    private fun oneShot(x: DoubleArray, drive: Double): DoubleArray {
        val l = 8; val d = 344; val h = OversamplingTaps.TAPS; val n = x.size
        val hu = DoubleArray(h.size) { h[it] * l }
        val xs = DoubleArray((n - 1) * l + 1).also { for (i in 0 until n) it[i * l] = x[i] }
        fun conv(a: DoubleArray, b: DoubleArray) = DoubleArray(a.size + b.size - 1) { m ->
            var acc = 0.0
            for (j in 0 until b.size) { val q = m - j; if (q in a.indices) acc += b[j] * a[q] }
            acc
        }
        val full = conv(xs, hu)
        val k = DspChain.driveK(drive); val norm = tanh(k); val s = DspChain.driveLevel(drive)
        val y = DoubleArray(n * l) { t -> val r = t + d; val u = if (r < full.size) full[r] else 0.0; s * (tanh(k * u) / norm) }
        val down = conv(y, h)
        return DoubleArray(n) { down[d + l * it] }
    }

    @Test
    fun driveIsZeroLatency() {
        // A centred impulse through drive only: the output peak stays on the impulse sample.
        val x = FloatArray(4801).also { it[2400] = 0.5f }
        val y = DspChain.processMono(x, ChainParams(drive = 4.0), 48_000)
        assertEquals(x.size, y.size)
        val peak = y.indices.maxBy { abs(y[it]) }
        assertEquals(2400, peak)
    }

    @Test
    fun neutralNonBypassIsExactIdentityBelowCeiling() {
        val rnd = Random(7)
        val x = FloatArray(10_000) { (rnd.nextGaussian() * 0.2).toFloat().coerceIn(-0.85f, 0.85f) }
        val y = DspChain.processMono(x, ChainParams(), 48_000)
        assertArrayEquals(x, y, 0f)
        for (i in x.indices) assertEquals(x[i].toRawBits(), y[i].toRawBits())
    }

    @Test
    fun bypassIsBitIdenticalEvenAboveCeilingAndReturnsACopy() {
        val x = floatArrayOf(0f, 1f, -1f, 0.95f, -0.0f, Float.MIN_VALUE)
        val y = DspChain.processMono(x, ChainParams.BYPASS, 48_000)
        assertTrue(x !== y)
        for (i in x.indices) assertEquals(x[i].toRawBits(), y[i].toRawBits())
    }

    @Test
    fun guardClipsOnlySamplesAboveCeiling() {
        val c = DspChain.GUARD_CEILING
        val x = floatArrayOf(0.5f, 0.95f, -0.97f, c, -c, 0.1f)
        val y = DspChain.processMono(x, ChainParams(), 48_000)
        assertArrayEquals(floatArrayOf(0.5f, c, -c, c, -c, 0.1f), y, 0f)
    }

    @Test
    fun stereoEqualsTwoMonoRendersWhenNoChannelHitsTheGuard() {
        val rnd = Random(99)
        val l = FloatArray(3000) { (rnd.nextGaussian() * 0.05).toFloat() }
        val r = FloatArray(3000) { (rnd.nextGaussian() * 0.05).toFloat() }
        val p = ChainParams(inputGainDb = 3.0, hpfHz = 80.0, eqLowDb = 2.0, eqMidDb = -3.0, eqHighDb = 4.0, drive = 2.0)
        val st = DspChain.process(arrayOf(l, r), p, 44_100)
        assertArrayEquals(DspChain.processMono(l, p, 44_100), st[0], 0f)
        assertArrayEquals(DspChain.processMono(r, p, 44_100), st[1], 0f)
    }

    @Test
    fun rejectsBadInput() {
        assertThrows(IllegalArgumentException::class.java) { DspChain.processMono(floatArrayOf(0f, Float.NaN), ChainParams(), 48_000) }
        // As in dsp.py the finite check runs before bypass.
        assertThrows(IllegalArgumentException::class.java) { DspChain.processMono(floatArrayOf(Float.POSITIVE_INFINITY), ChainParams.BYPASS, 48_000) }
        assertThrows(IllegalArgumentException::class.java) { DspChain.process(arrayOf(FloatArray(3), FloatArray(3), FloatArray(3)), ChainParams(), 48_000) }
        assertThrows(IllegalArgumentException::class.java) { DspChain.process(arrayOf(FloatArray(3), FloatArray(4)), ChainParams(), 48_000) }
        assertThrows(IllegalArgumentException::class.java) { DspChain.processMono(FloatArray(3), ChainParams(drive = 1.0), 0) }
    }

    @Test
    fun emptyInputGivesEmptyOutput() {
        assertEquals(0, DspChain.processMono(FloatArray(0), ChainParams(drive = 10.0, hpfHz = 100.0), 48_000).size)
    }
}
