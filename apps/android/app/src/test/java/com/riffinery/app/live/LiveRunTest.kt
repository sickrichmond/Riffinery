package com.riffinery.app.live

import org.junit.Assert.assertEquals
import org.junit.Test

/** The 2-minute bench script: event counts a complete on-time run must log. */
class LiveRunTest {
    @Test
    fun aFullOnTimeRunIs60AbTogglesAnd40KnobEvents() {
        val c = LiveRun.countsThrough()
        assertEquals(120, c.ticks)
        assertEquals(60, c.abToggles)   // ticks 2, 4, …, 120
        assertEquals(40, c.knobEvents)  // ticks 3, 6, …, 120
    }

    @Test
    fun sixSettingsCycleInTheDocumentedOrder() {
        assertEquals(6, LiveRun.SETTINGS.size)
        assertEquals(ToneSettings.STARTER, LiveRun.SETTINGS[0])
        assertEquals(ToneSettings(drive = 7.0), LiveRun.SETTINGS[1])
        assertEquals(ToneSettings(bassDb = 4.0, drive = 5.0), LiveRun.SETTINGS[2])
        assertEquals(ToneSettings(midDb = -3.0, trebleDb = 5.0, drive = 3.0), LiveRun.SETTINGS[3])
        assertEquals(ToneSettings(gainDb = 6.0, drive = 8.5), LiveRun.SETTINGS[4])
        assertEquals(ToneSettings(eqOn = false, drive = 2.0), LiveRun.SETTINGS[5])
        // first knob event (tick 3) is settings[1] (drive 7), not a re-publish of the starter already playing
        var toned = true
        val knobs = ArrayList<ToneSettings>()
        var flips = 0
        for (n in 1..18) {
            val t = LiveRun.tick(n, toned)
            if (t.toned != null) { toned = t.toned; flips++ }
            if (t.knob != null) knobs.add(t.knob)
        }
        assertEquals(listOf(LiveRun.SETTINGS[1], LiveRun.SETTINGS[2], LiveRun.SETTINGS[3], LiveRun.SETTINGS[4], LiveRun.SETTINGS[5], LiveRun.SETTINGS[0]), knobs)
        // ticks 1..18 include 9 even ticks (2,4,…,18)
        assertEquals(9, flips)
        assertEquals(false, toned)
    }
}
