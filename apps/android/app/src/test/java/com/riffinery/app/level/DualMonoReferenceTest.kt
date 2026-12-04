package com.riffinery.app.level

import com.riffinery.app.live.TakeLevel
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.Random
import kotlin.math.PI
import kotlin.math.log10
import kotlin.math.pow
import kotlin.math.sin

// Ports the Python test_input_reference_gain_measures_mono_as_dual_mono (Audio ML commit c834a90).
class DualMonoReferenceTest {

    private val fs = 48000

    private fun monoTake(): FloatArray {
        val rnd = Random(7)
        return FloatArray(3 * fs) { (0.05 * rnd.nextGaussian()).toFloat() }
    }

    private fun scaled(take: FloatArray, db: Double): FloatArray {
        val linear = 10.0.pow(db / 20.0)
        return FloatArray(take.size) { (take[it] * linear).toFloat() }
    }

    private fun referenceGain(channels: Array<FloatArray>): Double =
        Loudness.INPUT_REF_LUFS - Loudness.integratedLoudness(channels, fs)!!

    @Test
    fun monoMeasuresAsIdenticalStereo() {
        val m = monoTake()
        val stereo = arrayOf(m, m.copyOf())

        val monoGain = Loudness.inputReferenceGainDb(arrayOf(m), fs)
        val stereoGain = Loudness.inputReferenceGainDb(stereo, fs)
        assertEquals(stereoGain, monoGain, 0.0)

        val monoLevel = Loudness.inputLevel(arrayOf(m), fs)
        val stereoLevel = Loudness.inputLevel(stereo, fs)
        assertEquals(stereoLevel.gainDb, monoLevel.gainDb, 0.0)
        assertEquals(stereoLevel.rawGainDb!!, monoLevel.rawGainDb!!, 0.0)

        assertEquals(stereoGain, TakeLevel.measure(m, fs).gainDb, 0.0)
    }

    @Test
    fun plainMonoGainIsHotterByThreeDb() {
        val m = monoTake()
        val oldPlainMonoGain = Loudness.INPUT_REF_LUFS - Loudness.integratedLoudness(arrayOf(m), fs)!!
        val newGain = Loudness.inputReferenceGainDb(arrayOf(m), fs)
        assertEquals(oldPlainMonoGain, newGain + 10.0 * log10(2.0), 1e-9)
    }

    @Test
    fun stereoIsUnchangedByTheRule() {
        val m = monoTake()
        val identicalStereo = arrayOf(m, m.copyOf())
        assertEquals(
            referenceGain(identicalStereo),
            Loudness.inputReferenceGainDb(identicalStereo, fs),
            0.0,
        )

        val differentStereo = arrayOf(m, FloatArray(m.size) { (0.5f * m[it]).toFloat() })
        assertEquals(
            referenceGain(differentStereo),
            Loudness.inputReferenceGainDb(differentStereo, fs),
            0.0,
        )
    }

    @Test
    fun silentMonoGetsZeroAndTooQuiet() {
        val silent = FloatArray(3 * fs)
        val level = Loudness.inputLevel(arrayOf(silent), fs)
        assertEquals(0.0, level.gainDb, 0.0)
        assertTrue(level.tooQuiet)
    }

    @Test
    fun quietMonoAndIdenticalStereoClampAtPlus24() {
        // A loud source so that a 60 dB reduction still clears the -70 LKFS absolute gate and
        // exercises the clamp instead of the "no gated block" silence path.
        val loud = FloatArray(3 * fs) { (0.9 * sin(2.0 * PI * 997.0 * it / fs)).toFloat() }
        val quiet = scaled(loud, -60.0)
        val monoLevel = Loudness.inputLevel(arrayOf(quiet), fs)
        assertEquals(24.0, monoLevel.gainDb, 0.0)
        assertTrue(monoLevel.tooQuiet)

        val stereoLevel = Loudness.inputLevel(arrayOf(quiet, quiet.copyOf()), fs)
        assertEquals(24.0, stereoLevel.gainDb, 0.0)
        assertTrue(stereoLevel.tooQuiet)
    }
}
