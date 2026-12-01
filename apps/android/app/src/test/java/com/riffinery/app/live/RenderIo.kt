package com.riffinery.app.live

import java.io.File
import java.io.IOException
import java.nio.ByteBuffer
import java.nio.ByteOrder

/** Shared file helpers for the live render tests. */
internal object RenderIo {

    /** Folder holding the local-only A2b audio, from a system property/env var or by walking up to `data/a2b`. */
    fun a2bDir(): File? {
        (System.getProperty("riffinery.a2bDir") ?: System.getenv("RIFFINERY_A2B_DIR"))?.let { return File(it) }
        var dir: File? = File(System.getProperty("user.dir") ?: ".").absoluteFile
        while (dir != null) {
            val candidate = File(dir, "data/a2b")
            if (candidate.isDirectory) return candidate
            dir = dir.parentFile
        }
        return null
    }

    /** Output folder for A4c renders, or null when not configured. */
    fun outDir(): File? = (System.getProperty("riffinery.a4cOut") ?: System.getenv("RIFFINERY_A4C_OUT"))?.let { File(it) }

    /** Decoded float WAV with a mono downmix. */
    class FloatWav(val sampleRate: Int, val channels: Int, val mono: FloatArray)

    /** Minimal float32 WAV reader (format 3 or WAVE_FORMAT_EXTENSIBLE), any channel count, mono downmix. */
    fun readFloatWav(file: File): FloatWav {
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

    /** Writes mono float32 samples (format 3) as a little-endian RIFF/WAVE file. */
    fun writeFloatWavMono(file: File, sampleRate: Int, samples: FloatArray) {
        val dataSize = samples.size * 4
        val buffer = ByteBuffer.allocate(44 + dataSize).order(ByteOrder.LITTLE_ENDIAN)
        buffer.put("RIFF".toByteArray(Charsets.US_ASCII))
        buffer.putInt(36 + dataSize)
        buffer.put("WAVE".toByteArray(Charsets.US_ASCII))
        buffer.put("fmt ".toByteArray(Charsets.US_ASCII))
        buffer.putInt(16)
        buffer.putShort(3)
        buffer.putShort(1)
        buffer.putInt(sampleRate)
        buffer.putInt(sampleRate * 4)
        buffer.putShort(4)
        buffer.putShort(32)
        buffer.put("data".toByteArray(Charsets.US_ASCII))
        buffer.putInt(dataSize)
        for (s in samples) buffer.putFloat(s)
        file.parentFile?.mkdirs()
        file.writeBytes(buffer.array())
    }
}
