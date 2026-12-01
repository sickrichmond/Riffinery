package com.riffinery.app.live

import com.riffinery.app.dsp.ChainParams
import kotlin.math.roundToInt

/**
 * Tone screen state (A4c, session only). Section switches: Off sends neutral values to the chain (gain
 * 0 dB, EQ flat, drive 0) but the knob values are kept and come back when the section is switched On.
 * Low cut (80 Hz high-pass) and the output guard are always on and not exposed.
 */
data class ToneSettings(
    val gainOn: Boolean = true,
    val gainDb: Double = 0.0,
    val eqOn: Boolean = true,
    val bassDb: Double = 0.0,
    val midDb: Double = 1.0,
    val trebleDb: Double = -1.0,
    val driveOn: Boolean = true,
    val drive: Double = 3.0,
) {
    fun toParams(): ChainParams = ChainParams(
        inputGainDb = if (gainOn) gainDb else 0.0,
        hpfHz = LOW_CUT_HZ,
        eqLowDb = if (eqOn) bassDb else 0.0,
        eqMidDb = if (eqOn) midDb else 0.0,
        eqHighDb = if (eqOn) trebleDb else 0.0,
        drive = if (driveOn) drive else 0.0,
    )

    companion object {
        const val LOW_CUT_HZ = 80.0
        val STARTER = ToneSettings()
    }
}

/** A knob's range and step (knob-spec-v5 + A4c delta). Values snap to the step and stop at the ends. */
data class KnobRange(val min: Double, val max: Double, val step: Double, val default: Double) {
    val steps: Int get() = ((max - min) / step).roundToInt()
    fun snap(v: Double): Double = (min + ((v.coerceIn(min, max) - min) / step).roundToInt() * step).coerceIn(min, max)
    fun index(v: Double): Int = ((v - min) / step).roundToInt()
    fun valueAt(i: Int): Double = (min + i.coerceIn(0, steps) * step)

    companion object {
        val GAIN = KnobRange(-12.0, 12.0, 0.5, 0.0)
        val DRIVE = KnobRange(0.0, 10.0, 0.5, 3.0)
        val BASS = KnobRange(-12.0, 12.0, 0.5, 0.0)
        val MID = KnobRange(-12.0, 12.0, 0.5, 1.0)
        val TREBLE = KnobRange(-12.0, 12.0, 0.5, -1.0)
    }
}
