package com.riffinery.app.audio

import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

class TakeSidecarTest {
    private val off = EffectState(available = true, disabled = true)
    private val stuck = EffectState(available = true, disabled = false)
    private val absent = EffectState(available = false, disabled = null)

    @Test
    fun bannerRule() {
        assertFalse(processingBannerNeeded(MicSource.UNPROCESSED, off, absent))
        assertTrue(processingBannerNeeded(MicSource.VOICE_RECOGNITION, absent, absent))
        assertTrue(processingBannerNeeded(MicSource.UNPROCESSED, stuck, absent))
        assertTrue(processingBannerNeeded(MicSource.UNPROCESSED, off, stuck))
    }

    @Test
    fun jsonHasEveryRequiredField() {
        val s = TakeSidecar(
            takeFile = "take_1.wav", createdUtc = "2026-11-19T16:00:00Z", appVersion = "0.0.2-a2 (2)",
            deviceManufacturer = "Goo\"gle", deviceModel = "sdk_gphone64_x86_64", androidRelease = "14", sdkInt = 34,
            sampleRate = 48_000, sampleRateSource = "AudioManager.PROPERTY_OUTPUT_SAMPLE_RATE",
            unprocessedSupported = false, audioSourceUsed = MicSource.VOICE_RECOGNITION,
            agc = absent, noiseSuppressor = stuck, frames = 480_000,
            clipEvents = listOf(ClipEvent(48_000, 48_000), ClipEvent(96_123, 48_000)),
        )
        val j = JSONObject(s.toJson())
        assertEquals("Goo\"gle", j.getJSONObject("device").getString("manufacturer"))
        assertEquals("sdk_gphone64_x86_64", j.getJSONObject("device").getString("model"))
        assertEquals("14", j.getJSONObject("device").getString("android_release"))
        assertEquals(48_000, j.getInt("sample_rate"))
        assertEquals("VOICE_RECOGNITION", j.getString("audio_source_used"))
        assertFalse(j.getBoolean("unprocessed_supported"))
        assertFalse(j.getJSONObject("automatic_gain_control").getBoolean("available"))
        assertTrue(j.getJSONObject("automatic_gain_control").isNull("disabled"))
        assertTrue(j.getJSONObject("noise_suppressor").getBoolean("available"))
        assertFalse(j.getJSONObject("noise_suppressor").getBoolean("disabled"))
        assertTrue(j.getBoolean("processing_banner_shown"))
        assertEquals(10.0, j.getDouble("duration_s"), 1e-9)
        val clips = j.getJSONArray("clip_events")
        assertEquals(2, clips.length())
        assertEquals(96_123L, clips.getJSONObject(1).getLong("sample_index"))
        assertEquals(2.0025625, clips.getJSONObject(1).getDouble("time_s"), 1e-6)
    }
}
