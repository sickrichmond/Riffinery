package com.riffinery.app.audio

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Assert.fail
import org.junit.Rule
import org.junit.Test
import org.junit.rules.TemporaryFolder
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.nio.file.FileAlreadyExistsException

class WavFloat32Test {
    @get:Rule val tmp = TemporaryFolder()

    @Test
    fun headerFieldsAreCorrect() {
        val f = tmp.root.resolve("a.wav")
        WavFloat32Writer.create(f, 48_000).use { it.write(FloatArray(1_000)); it.write(FloatArray(500)) }
        val bytes = f.readBytes()
        val b = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
        fun tag(at: Int) = String(bytes, at, 4, Charsets.US_ASCII)
        assertEquals(58 + 1_500 * 4, bytes.size)
        assertEquals("RIFF", tag(0)); assertEquals(bytes.size - 8, b.getInt(4)); assertEquals("WAVE", tag(8))
        assertEquals("fmt ", tag(12)); assertEquals(18, b.getInt(16))
        assertEquals(3, b.getShort(20).toInt())        // IEEE float
        assertEquals(1, b.getShort(22).toInt())        // mono
        assertEquals(48_000, b.getInt(24))             // sample rate
        assertEquals(192_000, b.getInt(28))            // byte rate
        assertEquals(4, b.getShort(32).toInt())        // block align
        assertEquals(32, b.getShort(34).toInt())       // bits
        assertEquals(0, b.getShort(36).toInt())        // cbSize
        assertEquals("fact", tag(38)); assertEquals(4, b.getInt(42)); assertEquals(1_500, b.getInt(46))
        assertEquals("data", tag(50)); assertEquals(6_000, b.getInt(54))
    }

    @Test
    fun samplesRoundTripBitExact() {
        val f = tmp.root.resolve("b.wav")
        val src = FloatArray(10_007) { i -> ((i * 7919) % 2001 - 1000) / 1000.123f }
        src[0] = 1.0f; src[1] = -1.0f; src[2] = 1e-9f; src[3] = 0.99999994f
        WavFloat32Writer.create(f, 44_100).use { w ->
            var pos = 0
            while (pos < src.size) { val n = minOf(960, src.size - pos); w.write(src.copyOfRange(pos, pos + n)); pos += n }
        }
        val back = WavFloat32Reader.read(f)
        assertEquals(44_100, back.sampleRate)
        assertArrayEquals(src, back.samples, 0f)
    }

    @Test
    fun partialBufferWritesOnlyCount() {
        val f = tmp.root.resolve("c.wav")
        WavFloat32Writer.create(f, 48_000).use { it.write(floatArrayOf(0.1f, 0.2f, 0.3f), 2) }
        assertArrayEquals(floatArrayOf(0.1f, 0.2f), WavFloat32Reader.read(f).samples, 0f)
    }

    @Test
    fun refusesToOverwriteAnExistingTake() {
        val f = tmp.root.resolve("d.wav")
        WavFloat32Writer.create(f, 48_000).use { it.write(floatArrayOf(0.5f)) }
        val before = f.readBytes()
        try {
            WavFloat32Writer.create(f, 48_000)
            fail("expected FileAlreadyExistsException")
        } catch (_: FileAlreadyExistsException) {
        }
        assertArrayEquals(before, f.readBytes())
    }

    @Test
    fun emptyTakeIsAValidFile() {
        val f = tmp.root.resolve("e.wav")
        WavFloat32Writer.create(f, 48_000).close()
        val r = WavFloat32Reader.read(f)
        assertEquals(0, r.samples.size)
        assertTrue(f.length() == 58L)
    }
}
