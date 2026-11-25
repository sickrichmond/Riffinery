package com.riffinery.app

import android.graphics.Bitmap
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import androidx.compose.ui.graphics.asAndroidBitmap
import androidx.compose.ui.test.assertIsDisplayed
import androidx.compose.ui.test.captureToImage
import androidx.compose.ui.test.getUnclippedBoundsInRoot
import androidx.compose.ui.test.junit4.createComposeRule
import androidx.compose.ui.test.onNodeWithContentDescription
import androidx.compose.ui.test.onNodeWithText
import androidx.compose.ui.test.onRoot
import androidx.compose.ui.test.performClick
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import com.riffinery.app.audio.ClipDetector
import com.riffinery.app.audio.peakDbfs
import com.riffinery.app.audio.waveformLevels
import com.riffinery.app.ui.theme.RiffineryTheme
import com.riffinery.app.record.RecordingState
import com.riffinery.app.ui.RecordScreen
import com.riffinery.app.ui.ReviewScreen
import org.junit.Assert.assertEquals
import org.junit.Rule
import org.junit.Test
import org.junit.runner.RunWith
import java.io.File
import kotlin.math.PI
import kotlin.math.sin

/**
 * Drives the real ClipDetector with a SYNTHETIC 10 s buffer (quiet 196 Hz tone with two flat-topped
 * bursts at 4.0 s and 7.0 s) and checks the Record latch and the Review markers. This is not mic input:
 * the emulator's mic path does not pass a test signal faithfully (see the A2 report).
 */
@RunWith(AndroidJUnit4::class)
class ClipLatchUiTest {
    @get:Rule val compose = createComposeRule()
    private val rate = 48_000

    private fun synthetic(): FloatArray = FloatArray(rate * 10) { i ->
        val t = i.toDouble() / rate
        val loud = (t in 4.0..4.3) || (t in 7.0..7.2)
        val v = (if (loud) 2.5 else 0.3) * sin(2 * PI * 196 * t)
        v.coerceIn(-0.995, 0.995).toFloat()
    }

    private fun save(name: String) {
        val ctx = InstrumentationRegistry.getInstrumentation().targetContext
        val dir = File(ctx.getExternalFilesDir(null), "a2-shots").apply { mkdirs() }
        val bmp = compose.onRoot().captureToImage().asAndroidBitmap()
        File(dir, name).outputStream().use { bmp.compress(Bitmap.CompressFormat.PNG, 100, it) }
    }

    @Test
    fun latchShowsFilledBadgeUntilStopAndAnnouncesOnce() {
        val samples = synthetic()
        val detector = ClipDetector(rate)
        var state by mutableStateOf(RecordingState(recording = true, processingBanner = true))
        val announced = mutableListOf<String>()
        compose.setContent {
            RiffineryTheme { Surface { RecordScreen(state, showHint = true, onDismissHint = {}, onStart = {}, onStop = {},
                announce = { announced += it }) } }
        }
        // the hint is for the ready state only
        compose.onNodeWithText("Tune up first", substring = true).assertDoesNotExist()
        // Feed in 20 ms buffers exactly like the recorder does, recomposing as we go (the meter level changes every buffer).
        var pos = 0
        var step = 0
        while (pos < samples.size) {
            val n = minOf(rate / 50, samples.size - pos)
            val buf = samples.copyOfRange(pos, pos + n)
            val found = detector.process(buf)
            pos += n
            state = state.copy(elapsedSeconds = pos.toDouble() / rate, levelDbfs = peakDbfs(buf),
                latchedClip = state.latchedClip ?: found.firstOrNull(), clipCount = state.clipCount + found.size)
            if (++step % 25 == 0) compose.waitForIdle()
        }
        compose.waitForIdle()
        assertEquals(4.0, detector.events.first().seconds, 0.001)
        assertEquals(true, detector.events.size >= 2)          // second burst at 7.0 s does not re-announce
        assertEquals(listOf("Clipped at 0:04"), announced)
        compose.onNodeWithContentDescription("Clipped at 0:04").assertIsDisplayed()
        compose.onNodeWithText("Clipped at 0:04").assertIsDisplayed()
        // live meter, not latched: the last buffer is the quiet tone (0.3 peak -> -10.5 dBFS)
        compose.onNodeWithContentDescription("Input level -10.5 dBFS").assertIsDisplayed()
        save("03_clip_latched_synthetic.png")
        // Stop: the latch (badge, rim) goes with the take; ready state shows the hint again
        state = state.copy(recording = false)
        compose.waitForIdle()
        compose.onNodeWithText("Clipped at 0:04").assertDoesNotExist()
        compose.onNodeWithText("Tune up first", substring = true).assertIsDisplayed()
        compose.onNodeWithContentDescription("Input level, idle").assertIsDisplayed()
        compose.onNodeWithContentDescription("Start recording").assertIsDisplayed()
        assertEquals(1, announced.size)
    }

    @Test
    fun reviewShowsClipWarningAndMarkers() {
        val samples = synthetic()
        val detector = ClipDetector(rate).also { it.process(samples) }
        compose.setContent {
            RiffineryTheme { Surface { ReviewScreen("Take 2 (synthetic)", 10.0, waveformLevels(samples, 96), detector.events, false, 0.0,
                processingBanner = true, clipWarningDismissed = false, onPlayToggle = {}, onUseAnyway = {}, onReRecord = {}) } }
        }
        compose.onNodeWithText("Too loud in places", substring = true).assertIsDisplayed()
        compose.onNodeWithContentDescription("Waveform of the take, ${detector.events.size} clip markers").assertIsDisplayed()
        compose.onNodeWithContentDescription("Clipped at 0:04, 0:07").assertIsDisplayed()
        save("04_review_clips_synthetic.png")
    }

    @Test
    fun bannerAndDisplayDoNotMoveBetweenReadyAndRecording() {
        var state by mutableStateOf(RecordingState(recording = false, processingBanner = true))
        compose.setContent {
            RiffineryTheme { Surface { RecordScreen(state, showHint = false, onDismissHint = {}, onStart = {}, onStop = {},
                announce = {}) } }
        }
        compose.onNodeWithText("This phone may be processing your mic", substring = true).assertIsDisplayed()
        val readyTop = compose.onNodeWithContentDescription("Time 0:00").getUnclippedBoundsInRoot().top
        state = state.copy(recording = true, elapsedSeconds = 1.0, levelDbfs = -20f)
        compose.waitForIdle()
        compose.onNodeWithText("This phone may be processing your mic", substring = true).assertIsDisplayed()
        val recTop = compose.onNodeWithContentDescription("Time 0:01").getUnclippedBoundsInRoot().top
        assertEquals(readyTop, recTop)
    }
}
