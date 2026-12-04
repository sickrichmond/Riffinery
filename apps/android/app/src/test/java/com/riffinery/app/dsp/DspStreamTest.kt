package com.riffinery.app.dsp

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Test
import java.util.Random

/**
 * A4c0: [DspStream] fed in blocks (state carried across blocks) must reproduce [DspChain.processMono]
 * bit for bit once its latency is dropped: on the 48 ported T1d goldens' inputs and params (cab_drive skipped), for block sizes from 1
 * frame to longer than the take, and on short takes shorter than the latency.
 */
class DspStreamTest {
    private fun stream(x: FloatArray, p: ChainParams, rate: Int, block: Int): FloatArray {
        val s = DspStream(p, rate)
        val parts = ArrayList<FloatArray>()
        var pos = 0
        while (pos < x.size) {
            val n = minOf(block, x.size - pos)
            val o = s.process(x.copyOfRange(pos, pos + n))
            assertEquals(n, o.size)
            parts.add(o); pos += n
        }
        parts.add(s.finish())
        val all = FloatArray(parts.sumOf { it.size })
        var at = 0
        for (q in parts) { q.copyInto(all, at); at += q.size }
        val drop = minOf(s.latencyFrames, x.size)
        assertEquals(x.size + drop, all.size)
        for (i in 0 until drop) assertEquals("latency fill", 0f.toRawBits(), all[i].toRawBits())
        return all.copyOfRange(drop, drop + x.size)
    }

    private fun assertBitEqual(msg: String, want: FloatArray, got: FloatArray) {
        assertEquals(msg, want.size, got.size)
        for (i in want.indices) if (want[i].toRawBits() != got[i].toRawBits()) {
            throw AssertionError("$msg: frame $i offline=${want[i]} stream=${got[i]}")
        }
    }

    @Test
    fun allGoldenCasesStreamEqualsOffline() {
        val files = GoldenFiles.json("manifest.json").getJSONObject("files")
        val cases = files.keySet().filter { it.startsWith("cases/") && it.endsWith(".json") }.sorted()
        assertEquals(56, cases.size)
        var compared = 0
        for (rel in cases) {
            val c = GoldenFiles.json(rel)
            val p = GoldenFiles.params(c.getJSONObject("params"))
            if (p.pickup || p.cab) continue // not ported
            val (rate, x) = GoldenFiles.samples(c.getString("input"))
            val offline = DspChain.processMono(x, p, rate)
            for (block in intArrayOf(1, 97, 256, 1024, 100_000)) {
                assertBitEqual("$rel block $block", offline, stream(x, p, rate, block))
                compared++
            }
        }
        assertEquals(48 * 5, compared)
        println("A4c0 stream==offline bit-identical: $compared renders (48 ported cases x 5 block sizes)")
    }

    @Test
    fun latencyIs86FramesWithDriveElseZero() {
        assertEquals(86, DspStream.LOOKAHEAD)
        assertEquals(86, DspStream(ChainParams(drive = 0.1), 48_000).latencyFrames)
        assertEquals(0, DspStream(ChainParams(hpfHz = 80.0, eqMidDb = 3.0), 48_000).latencyFrames)
        assertEquals(0, DspStream(ChainParams.BYPASS, 48_000).latencyFrames)
    }

    @Test
    fun shortTakesAroundTheLatency() {
        val rnd = Random(5)
        for (n in intArrayOf(0, 1, 10, 85, 86, 87, 88, 200)) {
            val x = FloatArray(n) { (rnd.nextGaussian() * 0.3).toFloat() }
            for (p in listOf(ChainParams(drive = 10.0, inputGainDb = 12.0), ChainParams(drive = 2.0, hpfHz = 120.0), ChainParams(eqHighDb = 5.0))) {
                for (block in intArrayOf(1, 3, 64, 256)) {
                    assertBitEqual("n=$n $p block $block", DspChain.processMono(x, p, 44_100), stream(x, p, 44_100, block))
                }
            }
        }
    }

    @Test
    fun guardClipsPerSampleLikeOffline() {
        val x = FloatArray(4000) { if (it % 500 == 0) 0.99f else 0.01f }
        val p = ChainParams(inputGainDb = 12.0)
        assertBitEqual("guard", DspChain.processMono(x, p, 48_000), stream(x, p, 48_000, 256))
    }

    @Test
    fun misuseIsRejected() {
        val s = DspStream(ChainParams(drive = 1.0), 48_000)
        assertThrows(IllegalArgumentException::class.java) { s.process(floatArrayOf(Float.NaN)) }
        s.finish()
        assertThrows(IllegalStateException::class.java) { s.process(FloatArray(4)) }
        assertThrows(IllegalStateException::class.java) { s.finish() }
    }
}
