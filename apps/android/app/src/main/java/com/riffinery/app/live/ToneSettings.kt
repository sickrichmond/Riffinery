package com.riffinery.app.live

import com.riffinery.app.dsp.ChainParams
import kotlin.math.roundToInt

/**
 * Tone screen state (A4c, session only). Section switches: Off sends neutral values to the chain (gain
 * 0 dB, EQ flat, drive 0) but the knob values are kept and come back when the section is switched On.
 * A5 Step 3: the starter is `params.STARTER_PRESET` (T1d): flat EQ, low cut off (0 Hz, the high-pass
 * stays in the chain but starts off; no toggle in this step), drive 3. Pickup and cab are not ported.
 */
data class ToneSettings(
    val gainOn: Boolean = true,
    val gainDb: Double = 0.0,
    val eqOn: Boolean = true,
    val bassDb: Double = 0.0,
    val midDb: Double = 0.0,
    val trebleDb: Double = 0.0,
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
        /** Low cut is off in the starter (STARTER_PRESET hpf_hz = 0); no switch exposes it in Step 3. */
        const val LOW_CUT_HZ = 0.0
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
        val MID = KnobRange(-12.0, 12.0, 0.5, 0.0)
        val TREBLE = KnobRange(-12.0, 12.0, 0.5, 0.0)
    }
}
