package com.riffinery.app.audio

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Test

class WaveformTest {
    @Test
    fun peaksPerBucket() {
        val s = floatArrayOf(0.1f, -0.5f, 0.2f, 0.9f, -0.3f, 0f)
        assertArrayEquals(floatArrayOf(0.5f, 0.9f, 0.3f), waveformPeaks(s, 3), 0f)
    }

    @Test
    fun peakDbfs() {
        assertEquals(0f, peakDbfs(floatArrayOf(1f, -0.5f)), 1e-4f)
        assertEquals(-6.0206f, peakDbfs(floatArrayOf(0.5f)), 1e-3f)
        assertEquals(-60f, peakDbfs(FloatArray(10)), 0f)
    }
}
