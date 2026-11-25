package com.riffinery.app.audio

import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class MeterSegmentsTest {
    private fun lit(level: Float) = (0 until METER_SEGMENTS).filter { meterSegmentLit(level, it) }

    @Test
    fun easySoupFrameMinus226LightsZeroTo38() {
        assertEquals((0..38).toList(), lit(-2.26f))   // 38 = first hatched segment, lit; 39 unlit
        assertFalse(meterSegmentLit(-2.26f, 39))
    }

    @Test
    fun exactlyMinus3LeavesSegment38Unlit() {
        assertEquals((0..37).toList(), lit(-3.0f))     // strictly above the lower edge
    }

    @Test
    fun floorLightsNothingAndFullScaleLightsAll() {
        assertEquals(emptyList<Int>(), lit(-60f))
        assertEquals(0, meterLitCount(-75f))
        assertEquals(40, meterLitCount(0f))
        assertEquals((0..39).toList(), lit(0f))
    }

    @Test
    fun strumFrameAndZone() {
        assertEquals(35, meterLitCount(-8.41f))        // strum Record frame (take-v5-strum.json): 0..34 lit
        assertEquals(listOf(38, 39), (0 until METER_SEGMENTS).filter { meterSegmentHot(it) })
        assertTrue(meterSegmentLowDb(0) == -60f && meterSegmentLowDb(39) == -1.5f)
    }

    @Test
    fun everyLowerEdgeIsStrict() {
        // dB values go in directly (no linear -> dB round trip); -60 + 1.5k is exact in float for every k
        for (k in 0 until METER_SEGMENTS) {
            val edge = -60f + 1.5f * k
            assertFalse("segment $k at its edge $edge", meterSegmentLit(edge, k))
            assertTrue("segment $k just above $edge", meterSegmentLit(edge + 0.01f, k))
            assertEquals(k, meterLitCount(edge))
        }
    }

    @Test
    fun hotSegmentsLookDifferentLitAndUnlit() {
        // Easy Soup Record frame at -2.26 dBFS: 0..37 safe lit, 38 hot lit, 39 hot unlit
        val looks = (0 until METER_SEGMENTS).map { meterSegmentLook(-2.26f, it) }
        assertEquals(List(38) { MeterSegmentLook.SafeLit }, looks.take(38))
        assertEquals(MeterSegmentLook.HotLit, looks[38])
        assertEquals(MeterSegmentLook.HotUnlit, looks[39])
        assertEquals(MeterSegmentLook.HotUnlit, meterSegmentLook(-3.0f, 38))
        assertEquals(MeterSegmentLook.SafeUnlit, meterSegmentLook(-60f, 0))
        assertEquals(MeterSegmentLook.HotLit, meterSegmentLook(0f, 39))
    }

    @Test
    fun talkBackReadout() {
        assertEquals("Input level -2.3 dBFS", meterLevelDescription(-2.26f, recording = true))
        assertEquals("Input level -8.4 dBFS", meterLevelDescription(-8.41f, recording = true))
        assertEquals("Input level 0.0 dBFS", meterLevelDescription(0f, recording = true))
        assertEquals("Input level below -60 dBFS", meterLevelDescription(-60f, recording = true))
        assertEquals("Input level, idle", meterLevelDescription(-12f, recording = false))
    }
}
