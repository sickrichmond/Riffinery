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

    @Test
    fun logScale48Mapping() {
        assertEquals(1f, waveformLogLevel(1f), 1e-6f)               // 0 dBFS -> full
        assertEquals(0.5f, waveformLogLevel(0.0630957f), 1e-4f)      // -24 dBFS -> half
        assertEquals(0f, waveformLogLevel(0.00398107f), 1e-4f)       // -48 dBFS -> 0
        assertEquals(0f, waveformLogLevel(1e-4f), 0f)                // below -48 -> 0
        assertEquals(0f, waveformLogLevel(0f), 0f)                   // silence -> 0
        assertEquals(0.75f, waveformLogLevel(0.2511886f), 1e-4f)     // -12 dBFS -> 3/4
        assertEquals(1f, waveformLogLevel(1.3f), 0f)                 // over full scale clamps
    }

    @Test
    fun levelsAreLogPeaksPerBucket() {
        val s = floatArrayOf(0.0630957f, -1f, 0f, 0f)
        assertArrayEquals(floatArrayOf(1f, 0f), waveformLevels(s, 2), 1e-4f)
    }
}
