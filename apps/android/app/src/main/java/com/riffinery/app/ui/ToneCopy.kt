package com.riffinery.app.ui

import com.riffinery.app.live.ToneSettings
import kotlin.math.abs
import kotlin.math.floor

/**
 * A5 Step 3 copy, pasted from design/v5/sound-spec.md "A5 Step 3 copy" (Design Lead f58c84c; PM: final as
 * written, Low cut shown as "Off" with no switch) and the Sound frame strings (a9f5351 + 99212ae).
 * Pure Kotlin so the strings and the level-note number are unit-tested.
 */
object ToneCopy {
    const val INPUT_GAIN_CAPTION = "your take is levelled first, then this adds or cuts"
    const val LOW_CUT_VALUE = "Off"
    const val LOW_CUT_CAPTION = "trims phone-mic rumble"
    const val OUTPUT_GUARD_VALUE = "Always on"
    const val OUTPUT_GUARD_CAPTION = "stops the sound from clipping"
    val CHAIN_STEPS = listOf("Input gain", "Low cut", "EQ", "Drive", "Output guard")
    const val CHAIN_LINE = "Input gain → Low cut → EQ → Drive → Output guard"
    const val CHAIN_LABEL = "Input gain, then Low cut, then EQ, then Drive, then Output guard"

    // Load-time levelling: the existing "too quiet" line (Sound spec, Silent state), used when the take needs
    // more than +24 dB to reach -18 LUFS. The take is never rejected.
    const val TOO_QUIET = "This take is too quiet to compare fairly."

    // A/B (Sound spec, a9f5351 + 99212ae).
    const val AB_GROUP = "Compare Original or Toned"
    const val AB_ORIGINAL = "Original"
    const val AB_TONED = "Toned"
    const val AB_CLICK_ORIGINAL = "Play Original from the same position"
    const val AB_CLICK_TONED = "Play Toned from the same position"
    const val TAG_MATCHED = "LEVEL-MATCHED"
    const val TAG_MATCHED_SENTENCE = "Original and Toned are set to the same loudness, so you hear the tone, not the volume."
    const val TAG_MATCHING = "Matching level…"
    const val TAG_MATCHING_SENTENCE = "You changed the tone, so the level is being measured again. Until that finishes, Toned may be louder or quieter than Original."
    const val TAG_SILENT = "Level can't be measured"
    const val TAG_SILENT_SENTENCE = "This take is too quiet to compare fairly."

    /**
     * Sound spec "Level note" rule (f58c84c + c68d74d): n = |g| rounded to the nearest integer, a half rounding
     * away from zero (0.5 -> 1, -0.5 -> 1, 2.5 -> 3, -2.5 -> 3). All in Double, no float32 step: the starter
     * golden -2.496649 is only 0.003 dB from the 2.5 boundary. Written without `floor(|g| + 0.5)` because that
     * sum rounds 0.49999999999999994 up to 1.
     */
    fun roundedDb(g: Double): Int {
        val a = abs(g)
        val f = floor(a)
        return (if (a - f >= 0.5) f + 1.0 else f).toInt()
    }

    /**
     * Level note from the runtime A/B split ([dryDb], [tonedDb], both <= 0, from the measured match gain via
     * Loudness.abGains). Toned side first (the split never turns both down). null = omit the note (n = 0 on
     * both sides). The number is never stored: it is printed from the live measurement.
     */
    fun levelNote(dryDb: Double, tonedDb: Double): String? {
        val nt = roundedDb(tonedDb)
        val nd = roundedDb(dryDb)
        return when {
            nt >= 1 -> "To match them, Toned is turned down about $nt dB, so this is quieter than the Tone screen."
            nd >= 1 -> "To match them, Original is turned down about $nd dB."
            else -> null
        }
    }

    enum class Tag { MATCHED, MATCHING, SILENT }

    /** Tag state: silent take (Step 1 status silent) -> SILENT; lit only once the running match has locked. */
    fun tag(takeSilent: Boolean, locked: Boolean): Tag = when {
        takeSilent -> Tag.SILENT
        locked -> Tag.MATCHED
        else -> Tag.MATCHING
    }

    private fun db(v: Double): String = formatDb(v)
    private fun drv(v: Double): String = formatDrive(v)

    /** Chain summary rows (Edit tone block), current values; starter = the f58c84c rows. */
    fun chainSummaryRows(s: ToneSettings): List<Pair<String, String>> {
        val p = s.toParams()
        return listOf(
            "Input gain" to db(p.inputGainDb),
            "Low cut" to LOW_CUT_VALUE,
            "EQ" to "Bass ${db(p.eqLowDb)} · Mid ${db(p.eqMidDb)} · Treble ${db(p.eqHighDb)}",
            "Drive" to drv(p.drive),
            "Output guard" to OUTPUT_GUARD_VALUE,
        )
    }

    /** Edit tone TalkBack description; at the starter: exactly the f58c84c string. */
    fun editToneDescription(s: ToneSettings): String {
        val p = s.toParams()
        val eq = if (p.eqLowDb == 0.0 && p.eqMidDb == 0.0 && p.eqHighDb == 0.0) "flat EQ"
            else "EQ bass ${db(p.eqLowDb)}, mid ${db(p.eqMidDb)}, treble ${db(p.eqHighDb)}"
        return "Input gain ${db(p.inputGainDb)}, Low cut off, $eq, Drive ${drv(p.drive)}, Output guard always on, " +
            "stops the sound from clipping. Opens the Tone screen."
    }
}
