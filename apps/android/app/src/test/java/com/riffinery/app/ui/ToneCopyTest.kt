package com.riffinery.app.ui

import com.riffinery.app.dsp.GoldenFiles
import com.riffinery.app.level.Loudness
import com.riffinery.app.live.ToneSettings
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** A5 Step 3 copy (design/v5/sound-spec.md, f58c84c + c68d74d) and the runtime level note. */
class ToneCopyTest {
    @Test
    fun f58c84cStringsAtTheStarter() {
        assertEquals("your take is levelled first, then this adds or cuts", ToneCopy.INPUT_GAIN_CAPTION)
        assertEquals("Off", ToneCopy.LOW_CUT_VALUE)
        assertEquals("trims phone-mic rumble", ToneCopy.LOW_CUT_CAPTION)
        assertEquals("Always on", ToneCopy.OUTPUT_GUARD_VALUE)
        assertEquals("stops the sound from clipping", ToneCopy.OUTPUT_GUARD_CAPTION)
        assertEquals("Input gain → Low cut → EQ → Drive → Output guard", ToneCopy.CHAIN_STEPS.joinToString(" → "))
        assertEquals(ToneCopy.CHAIN_LINE, ToneCopy.CHAIN_STEPS.joinToString(" → "))
        assertEquals("Input gain, then Low cut, then EQ, then Drive, then Output guard", ToneCopy.CHAIN_LABEL)
        assertEquals(
            listOf("Input gain" to "0 dB", "Low cut" to "Off", "EQ" to "Bass 0 dB · Mid 0 dB · Treble 0 dB", "Drive" to "3", "Output guard" to "Always on"),
            ToneCopy.chainSummaryRows(ToneSettings.STARTER))
        assertEquals("Input gain 0 dB, Low cut off, flat EQ, Drive 3, Output guard always on, stops the sound from clipping. Opens the Tone screen.",
            ToneCopy.editToneDescription(ToneSettings.STARTER))
        // no Speaker or Pickup anywhere in the copy
        val all = listOf(ToneCopy.INPUT_GAIN_CAPTION, ToneCopy.CHAIN_LINE, ToneCopy.CHAIN_LABEL, ToneCopy.editToneDescription(ToneSettings.STARTER)) +
            ToneCopy.chainSummaryRows(ToneSettings.STARTER).flatMap { listOf(it.first, it.second) }
        for (s in all) { assert("Speaker" !in s && "Pickup" !in s && "pickup" !in s) { s } }
    }

    /** c68d74d: the T1d starter golden ab_toned_gain_db = -2.496649 reads "about 2 dB" (0.003 dB from the 2.5 boundary). */
    @Test
    fun starterGoldenLevelNoteReads2dB() {
        val rows = GoldenFiles.jsonAt("../golden_a5/level_match.json").getJSONArray("rows")
        val starter = (0 until rows.length()).map { rows.getJSONObject(it) }.single { it.getString("setting") == "starter" }
        val g = starter.getDouble("match_gain_db")
        assertEquals(-2.496649, g, 0.0)
        val (dry, toned) = Loudness.abGains(g)
        assertEquals(starter.getDouble("ab_dry_gain_db"), dry, 0.0)
        assertEquals(starter.getDouble("ab_toned_gain_db"), toned, 0.0)
        assertEquals(2, ToneCopy.roundedDb(toned))
        assertEquals("To match them, Toned is turned down about 2 dB, so this is quieter than the Tone screen.", ToneCopy.levelNote(dry, toned))
        // the other goldens, as listed in the spec
        val want = mapOf("tone" to "To match them, Original is turned down about 3 dB.", "bypass" to null,
            "drive_moderate" to "5", "drive_max" to "11", "extremes" to "13", "hot_clean" to "10")
        for (i in 0 until rows.length()) {
            val r = rows.getJSONObject(i)
            val w = want[r.getString("setting")] ?: continue
            val note = ToneCopy.levelNote(r.getDouble("ab_dry_gain_db"), r.getDouble("ab_toned_gain_db"))!!
            if (w.length <= 2) assertEquals("To match them, Toned is turned down about $w dB, so this is quieter than the Tone screen.", note) else assertEquals(w, note)
        }
        val b = (0 until rows.length()).map { rows.getJSONObject(it) }.single { it.getString("setting") == "bypass" }
        assertNull(ToneCopy.levelNote(b.getDouble("ab_dry_gain_db"), b.getDouble("ab_toned_gain_db")))
    }

    /** Spec: nearest integer, a half rounds away from zero (0.5 -> 1, -0.5 -> 1); all in Double. */
    @Test
    fun roundingBoundaries() {
        assertEquals(3, ToneCopy.roundedDb(2.5)); assertEquals(3, ToneCopy.roundedDb(-2.5))
        assertEquals(2, ToneCopy.roundedDb(Math.nextDown(2.5))); assertEquals(2, ToneCopy.roundedDb(-Math.nextDown(2.5)))
        assertEquals(3, ToneCopy.roundedDb(Math.nextUp(2.5)))
        assertEquals(2, ToneCopy.roundedDb(-2.496649)); assertEquals(2, ToneCopy.roundedDb(-2.4999999))
        assertEquals(1, ToneCopy.roundedDb(0.5)); assertEquals(1, ToneCopy.roundedDb(-0.5))
        assertEquals(0, ToneCopy.roundedDb(0.49999999999999994)) // floor(x + 0.5) would give 1 here
        assertEquals(0, ToneCopy.roundedDb(0.0)); assertEquals(0, ToneCopy.roundedDb(-0.0))
        assertEquals(24, ToneCopy.roundedDb(-24.0))
        assertNull(ToneCopy.levelNote(0.0, -0.4999))
        assertEquals("To match them, Toned is turned down about 3 dB, so this is quieter than the Tone screen.", ToneCopy.levelNote(0.0, -2.5))
        assertEquals("To match them, Original is turned down about 3 dB.", ToneCopy.levelNote(-2.5, 0.0))
        assertEquals("To match them, Original is turned down about 1 dB.", ToneCopy.levelNote(-0.5, 0.0))
    }

    @Test
    fun tagLightsOnlyOnLock() {
        assertEquals(ToneCopy.Tag.MATCHING, ToneCopy.tag(takeSilent = false, locked = false))
        assertEquals(ToneCopy.Tag.MATCHED, ToneCopy.tag(takeSilent = false, locked = true))
        assertEquals(ToneCopy.Tag.SILENT, ToneCopy.tag(takeSilent = true, locked = false))
        assertEquals("LEVEL-MATCHED", ToneCopy.TAG_MATCHED); assertEquals("Matching level…", ToneCopy.TAG_MATCHING)
        assertEquals("Level can't be measured", ToneCopy.TAG_SILENT)
    }
}
