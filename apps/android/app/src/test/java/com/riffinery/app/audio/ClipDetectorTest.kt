package com.riffinery.app.audio

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.asin
import kotlin.math.sin

class ClipDetectorTest {
    private val rate = 48_000

    private fun sine(freq: Double, amp: Double, seconds: Double, clipAt: Double? = null) =
        FloatArray((rate * seconds).toInt()) { i ->
            val v = amp * sin(2 * PI * freq * i / rate)
            (if (clipAt != null) v.coerceIn(-clipAt, clipAt) else v).toFloat()
        }

    @Test
    fun cleanSineHasNoClips() {
        val d = ClipDetector(rate)
        d.process(sine(440.0, 0.9, 1.0))
        assertEquals(0, d.events.size)
    }

    @Test
    fun fullScaleButShortPeaksAreNotClips() {
        // A 4 kHz tone peaking at 0.995 has at most one sample per peak at or above 0.99:
        // full-scale transients without a flat top are not clips.
        val d = ClipDetector(rate)
        d.process(sine(4_000.0, 0.995, 0.5))
        assertEquals(0, d.events.size)
    }

    @Test
    fun flatToppedSineIsDetectedWithTimestampsWithin1ms() {
        val freq = 100.0
        val amp = 1.2
        val seconds = 1.0
        val d = ClipDetector(rate)
        d.process(sine(freq, amp, seconds, clipAt = 0.995))
        // |x| >= 0.99 starts at phase asin(0.99/1.2) of every half cycle.
        val firstOffset = asin(0.99 / amp) / (2 * PI * freq)
        val halfPeriod = 1.0 / (2 * freq)
        val expected = (0 until (seconds / halfPeriod).toInt()).map { firstOffset + it * halfPeriod }
        assertEquals(expected.size, d.events.size)
        d.events.zip(expected).forEach { (e, t) ->
            assertTrue("clip at ${e.seconds}s, expected $t s", abs(e.seconds - t) < 0.001)
        }
    }

    @Test
    fun singleIsolatedFullScaleSampleIsNotAClip() {
        val buf = FloatArray(4_800)
        buf[1_000] = 1.0f
        val d = ClipDetector(rate)
        d.process(buf)
        assertEquals(0, d.events.size)
    }

    @Test
    fun twoSamplesAreNotEnoughButThreeAre() {
        val d = ClipDetector(rate)
        d.process(floatArrayOf(0f, 1f, -1f, 0f))
        assertEquals(0, d.events.size)
        d.process(floatArrayOf(0.995f, 0.995f, 0.995f, 0f))
        assertEquals(listOf(ClipEvent(4, rate)), d.events)
    }

    @Test
    fun runSpanningTwoBuffersIsDetectedOnceAtItsStart() {
        val d = ClipDetector(rate)
        val a = FloatArray(1_000).also { it[998] = 0.995f; it[999] = -0.995f }
        val b = FloatArray(1_000).also { for (i in 0 until 10) it[i] = 0.995f }
        assertEquals(0, d.process(a).size)
        val found = d.process(b)
        assertEquals(1, found.size)
        assertEquals(1, d.events.size)
        assertEquals(998L, d.events[0].sampleIndex)
    }

    @Test
    fun longRunIsOneClipNotMany() {
        val d = ClipDetector(rate)
        val buf = FloatArray(500) { 1.0f }
        d.process(buf, 250); d.process(buf.copyOfRange(250, 500))
        assertEquals(1, d.events.size)
    }

    @Test
    fun resetClearsEventsAndPosition() {
        val d = ClipDetector(rate)
        d.process(FloatArray(5) { 1f })
        d.reset()
        assertEquals(0, d.events.size)
        assertEquals(0L, d.samplesProcessed)
    }

    @Test
    fun formatsMinSec() {
        assertEquals("0:00", formatMinSec(0.0))
        assertEquals("0:09", formatMinSec(9.99))
        assertEquals("1:12", formatMinSec(72.4))
    }
}
