package com.riffinery.app.audio

import org.junit.Assert.assertEquals
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.File
import java.io.IOException
import java.nio.ByteBuffer
import java.nio.ByteOrder

/**
 * Task A2b: feeds the real clipped Freesound clips (data/a2b/, local-only, never committed) straight
 * through [ClipDetector] and checks it against the reference numbers from scripts/a2b_analyze.py
 * (data/a2b/analysis.json). Stereo files are downmixed exactly like the script: (L + R) / 2 in float32.
 * Samples are fed in 20 ms buffers (sampleRate / 50) so runs that cross buffer edges are exercised too.
 *
 * The audio is not in git, so each test is skipped (Assume) when its file is missing. The folder is found
 * from the system property / env var `riffinery.a2bDir` / `RIFFINERY_A2B_DIR`, else by walking up from the
 * working directory to `data/a2b`.
 */
class ClipDetectorRealClipTest {

    @Test
    fun clippedExtremeFs465945MatchesReference() {
        val events = detect("clipped-extreme_fs465945_samrodeghier_intense-distorted.f32.wav", 48_000, 1)
        assertEquals(24_822, events.size)
        // First three runs from a2b_analyze.clip_runs: samples 12128, 12134, 12549 (first clip 0:00, 0.253 s).
        assertEquals(listOf(12_128L, 12_134L, 12_549L), events.take(3).map { it.sampleIndex })
        assertEquals("0:00", formatMinSec(events.first().seconds))
    }

    @Test
    fun clippedEasySoupFs854187MatchesReference() {
        val events = detect("clipped_fs854187_evandro-meneses_easy-soup.f32.wav", 48_000, 2)
        assertEquals(32, events.size)
        // First three runs from a2b_analyze.clip_runs: samples 428512, 429384, 712981 (first clip 0:08, 8.927 s).
        assertEquals(listOf(428_512L, 429_384L, 712_981L), events.take(3).map { it.sampleIndex })
        assertEquals("0:08", formatMinSec(events.first().seconds))
    }

    private fun detect(name: String, expectedRate: Int, expectedChannels: Int): List<ClipEvent> {
        val file = a2bDir()?.resolve(name)
        assumeTrue("A2b clip not present locally (audio is never committed): $name", file != null && file.isFile)
        val wav = readFloatWav(file!!)
        assertEquals(expectedRate, wav.sampleRate)
        assertEquals(expectedChannels, wav.channels)
        val detector = ClipDetector(wav.sampleRate)
        val slice = wav.sampleRate / 50
        var i = 0
        while (i < wav.mono.size) {
            val n = minOf(slice, wav.mono.size - i)
            detector.process(wav.mono.copyOfRange(i, i + n))
            i += n
        }
        assertEquals(wav.mono.size.toLong(), detector.samplesProcessed)
        return detector.events
    }

    private fun a2bDir(): File? {
        (System.getProperty("riffinery.a2bDir") ?: System.getenv("RIFFINERY_A2B_DIR"))?.let { return File(it) }
        var dir: File? = File(System.getProperty("user.dir") ?: ".").absoluteFile
        while (dir != null) {
            val candidate = File(dir, "data/a2b")
            if (candidate.isDirectory) return candidate
            dir = dir.parentFile
        }
        return null
    }

    private class FloatWav(val sampleRate: Int, val channels: Int, val mono: FloatArray)

    /** Minimal float32 WAV reader (format 3 or WAVE_FORMAT_EXTENSIBLE), any channel count, mono downmix. */
    private fun readFloatWav(file: File): FloatWav {
        val bytes = file.readBytes()
        val b = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
        fun tag(at: Int) = String(bytes, at, 4, Charsets.US_ASCII)
        if (tag(0) != "RIFF" || tag(8) != "WAVE") throw IOException("not RIFF/WAVE: $file")
        var pos = 12
        var rate = -1
        var channels = -1
        var mono: FloatArray? = null
        while (pos + 8 <= bytes.size) {
            val size = b.getInt(pos + 4).toLong() and 0xFFFFFFFFL
            val body = pos + 8
            when (tag(pos)) {
                "fmt " -> {
                    val format = b.getShort(body).toInt() and 0xFFFF
                    channels = b.getShort(body + 2).toInt()
                    rate = b.getInt(body + 4)
                    val bits = b.getShort(body + 14).toInt()
                    val sub = if (format == 0xFFFE) b.getShort(body + 24).toInt() else format
                    if (sub != 3 || bits != 32) throw IOException("expected float32, got format=$format bits=$bits")
                }
                "data" -> {
                    check(channels > 0) { "data before fmt" }
                    val frames = (minOf(size, (bytes.size - body).toLong()) / (4L * channels)).toInt()
                    mono = FloatArray(frames) { f ->
                        val at = body + f * 4 * channels
                        if (channels == 1) {
                            b.getFloat(at)
                        } else {
                            var sum = 0f
                            for (c in 0 until channels) sum += b.getFloat(at + 4 * c)
                            sum / channels.toFloat()
                        }
                    }
                }
            }
            pos = body + size.toInt() + (size.toInt() and 1)
        }
        if (rate <= 0 || mono == null) throw IOException("missing fmt or data chunk: $file")
        return FloatWav(rate, channels, mono!!)
    }
}
