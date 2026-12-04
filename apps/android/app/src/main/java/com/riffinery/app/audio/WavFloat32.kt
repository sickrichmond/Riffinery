package com.riffinery.app.audio

import java.io.File
import java.io.IOException
import java.io.RandomAccessFile
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.file.FileAlreadyExistsException

/**
 * Mono 32-bit IEEE-float WAV writer (WAVE_FORMAT_IEEE_FLOAT = 3).
 *
 * Why float32: AudioRecord gives us float samples, and float keeps the take bit-exact (no requantisation,
 * no dither decision) so "dry = original exactly as recorded" holds. Layout: RIFF/WAVE, an 18-byte fmt
 * chunk (cbSize = 0), a fact chunk (required for non-PCM formats) and the data chunk, 58 header bytes.
 * Sizes are patched on [close]; a crash mid-take leaves a file whose data size is 0 (known limitation).
 *
 * Never overwrites: [create] fails with [FileAlreadyExistsException] if the file exists (atomic check
 * via [File.createNewFile]).
 */
class WavFloat32Writer private constructor(private val file: File, val sampleRate: Int) : AutoCloseable {
    private val raf = RandomAccessFile(file, "rw")
    private var frames = 0L
    private var closed = false
    private var scratch = ByteBuffer.allocate(0).order(ByteOrder.LITTLE_ENDIAN)

    init {
        raf.write(header(sampleRate, 0))
    }

    val framesWritten: Long get() = frames

    fun write(samples: FloatArray, count: Int = samples.size) {
        check(!closed) { "writer is closed" }
        require(count in 0..samples.size) { "count out of range" }
        if (count == 0) return
        val bytes = count * 4
        if (scratch.capacity() < bytes) scratch = ByteBuffer.allocate(bytes).order(ByteOrder.LITTLE_ENDIAN)
        scratch.clear()
        for (i in 0 until count) scratch.putFloat(samples[i])
        raf.write(scratch.array(), 0, bytes)
        frames += count
    }

    override fun close() {
        if (closed) return
        closed = true
        try {
            raf.seek(0)
            raf.write(header(sampleRate, frames))
        } finally {
            raf.close()
        }
    }

    companion object {
        const val HEADER_BYTES = 58
        const val FORMAT_IEEE_FLOAT = 3

        fun create(file: File, sampleRate: Int): WavFloat32Writer {
            require(sampleRate > 0) { "sampleRate must be > 0" }
            file.parentFile?.mkdirs()
            if (!file.createNewFile()) throw FileAlreadyExistsException(file.path, null, "take already exists, refusing to overwrite")
            return WavFloat32Writer(file, sampleRate)
        }

        fun header(sampleRate: Int, frames: Long): ByteArray {
            val dataBytes = frames * 4
            require(dataBytes + HEADER_BYTES - 8 <= 0xFFFFFFFFL) { "take too long for a RIFF file" }
            val b = ByteBuffer.allocate(HEADER_BYTES).order(ByteOrder.LITTLE_ENDIAN)
            b.put("RIFF".toByteArray(Charsets.US_ASCII)); b.putInt((HEADER_BYTES - 8 + dataBytes).toInt())
            b.put("WAVE".toByteArray(Charsets.US_ASCII))
            b.put("fmt ".toByteArray(Charsets.US_ASCII)); b.putInt(18)
            b.putShort(FORMAT_IEEE_FLOAT.toShort()); b.putShort(1) // mono
            b.putInt(sampleRate); b.putInt(sampleRate * 4) // byte rate
            b.putShort(4); b.putShort(32) // block align, bits per sample
            b.putShort(0) // cbSize
            b.put("fact".toByteArray(Charsets.US_ASCII)); b.putInt(4); b.putInt(frames.toInt())
            b.put("data".toByteArray(Charsets.US_ASCII)); b.putInt(dataBytes.toInt())
            return b.array()
        }
    }
}

data class WavFloatData(val sampleRate: Int, val samples: FloatArray)

/** Reads the mono float32 WAVs we write (chunk-walking, so extra chunks are skipped). */
object WavFloat32Reader {
    fun read(file: File): WavFloatData = read(file.readBytes())

    fun read(bytes: ByteArray): WavFloatData {
        val b = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
        fun tag(at: Int) = String(bytes, at, 4, Charsets.US_ASCII)
        if (bytes.size < 12 || tag(0) != "RIFF" || tag(8) != "WAVE") throw IOException("not a RIFF/WAVE file")
        var pos = 12
        var rate = -1
        var data: FloatArray? = null
        while (pos + 8 <= bytes.size) {
            val id = tag(pos)
            val size = b.getInt(pos + 4).toLong() and 0xFFFFFFFFL
            val body = pos + 8
            when (id) {
                "fmt " -> {
                    val format = b.getShort(body).toInt()
                    val channels = b.getShort(body + 2).toInt()
                    val bits = b.getShort(body + 14).toInt()
                    if (format != WavFloat32Writer.FORMAT_IEEE_FLOAT || channels != 1 || bits != 32) {
                        throw IOException("expected mono float32, got format=$format channels=$channels bits=$bits")
                    }
                    rate = b.getInt(body + 4)
                }
                "data" -> {
                    val n = (minOf(size, (bytes.size - body).toLong()) / 4).toInt()
                    data = FloatArray(n) { b.getFloat(body + it * 4) }
                }
            }
            pos = body + size.toInt() + (size.toInt() and 1)
        }
        if (rate <= 0 || data == null) throw IOException("missing fmt or data chunk")
        return WavFloatData(rate, data!!)
    }
}
