package com.riffinery.app.level

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertNull
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.Random
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.pow
import kotlin.math.sin

class LoudnessTest {

    private fun sine(
        f: Double,
        dbfs: Double,
        secs: Double,
        fs: Int = 48000,
        ch: Int = 2,
    ): Array<FloatArray> {
        val frames = (secs * fs).toInt()
        val amplitude = 10.0.pow(dbfs / 20.0)
        return Array(ch) { channel ->
            FloatArray(frames) { i ->
                val t = i.toDouble() / fs
                (amplitude * sin(2.0 * PI * f * t)).toFloat()
            }
        }
    }

    // The Python helper shapes white noise to 1/sqrt(f) with numpy's FFT. The gain under test is
    // spectrum-independent, so this deterministic take uses white noise normalised to the same peak.
    private fun noise(secs: Double, fs: Int = 48000, seed: Long = 20261201L): Array<FloatArray> {
        val n = (secs * fs).toInt()
        val rnd = Random(seed)
        val raw = DoubleArray(n) { rnd.nextGaussian() }
        var peak = 0.0
        for (v in raw) peak = max(peak, abs(v))
        val gain = if (peak == 0.0) 0.0 else 0.1 / peak
        return arrayOf(FloatArray(n) { (raw[it] * gain).toFloat() })
    }

    private fun scale(channels: Array<FloatArray>, db: Double): Array<FloatArray> {
        val linear = 10.0.pow(db / 20.0)
        return Array(channels.size) { c ->
            FloatArray(channels[c].size) { (channels[c][it] * linear).toFloat() }
        }
    }

    private fun concat(parts: List<Array<FloatArray>>): Array<FloatArray> {
        val channels = parts.first().size
        return Array(channels) { c ->
            val total = parts.sumOf { it[c].size }
            val out = FloatArray(total)
            var position = 0
            for (part in parts) {
                part[c].copyInto(out, position)
                position += part[c].size
            }
            out
        }
    }

    // BS.1770-4 (10/2015) Annex 1, Tables 1 and 2: K-weighting coefficients at 48 kHz.
    @Test
    fun kWeightingMatchesBs1770TableAt48k() {
        val sos = Loudness.kWeightingSos(48000)
        val ref = arrayOf(
            doubleArrayOf(
                1.53512485958697, -2.69169618940638, 1.19839281085285,
                1.0, -1.69065929318241, 0.73248077421585,
            ),
            doubleArrayOf(
                1.0, -2.0, 1.0,
                1.0, -1.99004745483398, 0.99007225036621,
            ),
        )
        assertEquals(2, sos.size)
        for (section in 0 until 2) {
            for (coefficient in 0 until 6) {
                assertEquals(
                    "section $section coefficient $coefficient",
                    ref[section][coefficient],
                    sos[section][coefficient],
                    1e-10,
                )
            }
        }
    }

    // BS.1770-4 Annex 1: a 0 dBFS 997 Hz sine on one front channel reads -3.01 LKFS.
    @Test
    fun bs1770_997HzFullScaleSineOneChannelReadsMinus3_01() {
        val x = sine(997.0, 0.0, 10.0, 48000, 1)
        assertEquals(-3.01, Loudness.integratedLoudness(x, 48000)!!, 0.01)
    }

    // EBU Tech 3341 v4 minimum requirement cases 1-4 (source: tests/test_loudness.py).
    @Test
    fun ebuTech3341MinimumRequirementCases() {
        val cases = listOf(
            listOf(-23.0 to 20.0) to -23.0,
            listOf(-33.0 to 20.0) to -33.0,
            listOf(-36.0 to 10.0, -23.0 to 60.0, -36.0 to 10.0) to -23.0,
            listOf(-72.0 to 10.0, -36.0 to 10.0, -23.0 to 60.0, -36.0 to 10.0, -72.0 to 10.0) to -23.0,
        )
        for (fs in intArrayOf(44100, 48000)) {
            for ((segments, expected) in cases) {
                val x = concat(segments.map { (db, secs) -> sine(1000.0, db, secs, fs) })
                assertEquals(
                    "fs=$fs segments=$segments",
                    expected,
                    Loudness.integratedLoudness(x, fs)!!,
                    0.1,
                )
            }
        }
    }

    // Same gains as the Python parametrisation in tests/test_loudness.py.
    @Test
    fun knownGainIsRecovered() {
        val x = noise(10.0)
        for (g in doubleArrayOf(-17.3, -6.0, 0.0, 4.5, 11.9)) {
            val y = scale(x, g)
            val m = Loudness.matchGainDb(x, y, 48000)
            assertEquals("g=$g", "ok", m.status)
            assertEquals("g=$g", -g, m.gainDb, 0.1)
        }
    }

    @Test
    fun silentOrNearSilentGivesZeroDbNotInfOrNan() {
        val x = noise(1.0)
        val zero = arrayOf(FloatArray(48000))
        val near = scale(noise(1.0), -80.0)
        for (y in listOf(zero, near)) {
            for ((a, b) in listOf(x to y, y to x, y to y)) {
                val m = Loudness.matchGainDb(a, b, 48000)
                assertEquals("silent", m.status)
                assertEquals(0.0, m.gainDb, 0.0)
                assertTrue(m.gainDb.isFinite())
            }
        }
    }

    @Test
    fun emptyTakeIsSilent() {
        val e = arrayOf(FloatArray(0))
        assertEquals("silent+short", Loudness.matchGainDb(e, e, 48000).status)
    }

    @Test
    fun takeShorterThanOne400MsBlockIsMeasuredAsOneBlock() {
        val x = noise(0.25)
        val y = scale(x, -5.0)
        val m = Loudness.matchGainDb(x, y, 48000)
        assertEquals("ok+short", m.status)
        assertEquals(5.0, m.gainDb, 0.1)
        val (_, short) = Loudness.blockPowers(noise(0.4), 48000)
        assertFalse(short)
    }

    @Test
    fun gainIsClamped() {
        val x = noise(5.0)
        var m = Loudness.matchGainDb(x, scale(x, 40.0), 48000)
        assertEquals("clamped", m.status)
        assertEquals(-Loudness.CLAMP_DB, m.gainDb, 0.0)
        assertEquals(-40.0, m.rawGainDb!!, 0.1)

        val loud = scale(x, 20.0) // peak 1.0, so the -40 dB copy stays above the -70 LKFS gate
        m = Loudness.matchGainDb(loud, scale(loud, -40.0), 48000)
        assertEquals("clamped", m.status)
        assertEquals(Loudness.CLAMP_DB, m.gainDb, 0.0)
        assertEquals(40.0, m.rawGainDb!!, 0.1)
    }

    @Test
    fun abSplitNeverBoostsAndKeepsTheDifference() {
        for (g in doubleArrayOf(-30.0, -3.0, 0.0, 3.0, 30.0)) {
            val (dry, toned) = Loudness.abGains(g)
            assertTrue(dry <= 0.0 && toned <= 0.0)
            assertEquals(g, toned - dry, 1e-12)
        }
    }

    @Test
    fun badInputRejected() {
        assertThrows(IllegalArgumentException::class.java) {
            Loudness.blockPowers(arrayOf(floatArrayOf(0f, Float.NaN)), 48000)
        }
        assertThrows(IllegalArgumentException::class.java) {
            Loudness.blockPowers(Array(10) { FloatArray(3) }, 48000)
        }
        assertThrows(IllegalArgumentException::class.java) {
            Loudness.blockPowers(arrayOf(floatArrayOf(0f, Float.POSITIVE_INFINITY)), 48000)
        }
        assertThrows(IllegalArgumentException::class.java) {
            Loudness.blockPowers(arrayOf(FloatArray(4), FloatArray(5)), 48000)
        }
    }

    @Test
    fun inputLevelBringsTakeToReferenceAndClampsQuietTakes() {
        val fs = 48000
        val take = sine(997.0, -20.0, 4.0, fs, 2) // 4 s stereo 997 Hz sine at amplitude 0.1
        val level = Loudness.inputLevel(take, fs)
        assertFalse(level.tooQuiet)
        assertEquals(level.gainDb, Loudness.inputReferenceGainDb(take, fs), 0.0)

        val scaled = scale(take, level.gainDb)
        assertEquals(-18.0, Loudness.integratedLoudness(scaled, fs)!!, 0.05)
        assertEquals(0.0, Loudness.inputLevel(scaled, fs).rawGainDb!!, 0.05)

        val zero = Array(2) { FloatArray(4 * fs) }
        val silent = Loudness.inputLevel(zero, fs)
        assertEquals(0.0, silent.gainDb, 0.0)
        assertNull(silent.rawGainDb)
        assertTrue(silent.tooQuiet)

        val quiet = scale(take, -40.0) // sine times 1e-2
        val quietLevel = Loudness.inputLevel(quiet, fs)
        assertEquals(Loudness.CLAMP_DB, quietLevel.gainDb, 0.0)
        assertTrue(quietLevel.tooQuiet)
    }
}
