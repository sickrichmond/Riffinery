package com.riffinery.app.live

import com.riffinery.app.level.Loudness
import kotlin.math.pow

/**
 * A5 Step 3 load-time input levelling: one whole-take BS.1770 pass (Loudness.inputLevel, the port of
 * `loudness.input_reference_gain_db`) to -18 LUFS, clamped at +24 dB. [tooQuiet] = the take needs more than
 * +24 dB (or has no gated block); it is flagged, never rejected. [silent] = Step 1 status silent (no gated
 * block): the level tag shows "Level can't be measured". [gainLinear] is the float32 gain the chain input
 * is multiplied by, `float32(10^(gainDb/20))` as in the Python T1d evidence script.
 */
data class TakeLevel(val gainDb: Double, val rawGainDb: Double?, val tooQuiet: Boolean, val silent: Boolean, val loadMs: Long) {
    val gainLinear: Float get() = 10.0.pow(gainDb / 20.0).toFloat()

    companion object {
        fun measure(mono: FloatArray, sampleRate: Int, clock: () -> Long = System::nanoTime): TakeLevel {
            val t0 = clock()
            val l = Loudness.inputLevel(arrayOf(mono), sampleRate)
            val ms = (clock() - t0) / 1_000_000
            return TakeLevel(l.gainDb, l.rawGainDb, l.tooQuiet, l.rawGainDb == null, ms)
        }
    }
}
