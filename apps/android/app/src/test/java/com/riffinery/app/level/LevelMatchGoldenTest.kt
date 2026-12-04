package com.riffinery.app.level

import com.riffinery.app.dsp.ChainParams
import com.riffinery.app.dsp.DspChain
import com.riffinery.app.dsp.GoldenFiles
import org.junit.Assert.assertEquals
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.File
import java.nio.ByteBuffer
import java.nio.ByteOrder
import java.security.MessageDigest
import kotlin.math.abs

/**
 * tests/golden_a5/level_match.json (Step 1 table, regenerated for T1d): the Kotlin chain + the Kotlin BS.1770
 * port on the local-only stereo alomsound take (data/a2b, gitignored). Skipped when the take is absent (a
 * clean clone); cab_drive is skipped because pickup and cab are not ported. Tolerance: 1e-5 dB on every
 * loudness and gain figure (the JSON stores 6 decimals), status and A/B split exact after rounding.
 */
class LevelMatchGoldenTest {
    @Test
    fun levelMatchTableReproduces() {
        val g = GoldenFiles.jsonAt("../golden_a5/level_match.json")
        assertEquals(DspChain.DSP_VERSION, g.getString("dsp_version"))
        val t = g.getJSONObject("take")
        val f = GoldenFiles.repoFile("data/a2b/" + t.getString("file"))
        assumeTrue("local-only take absent: ${f.path}", f.isFile)
        val bytes = f.readBytes()
        assertEquals(t.getString("sha256"), MessageDigest.getInstance("SHA-256").digest(bytes).joinToString("") { "%02x".format(it) })
        val (rate, ch) = readStereoFloat(bytes)
        assertEquals(t.getInt("samplerate"), rate); assertEquals(t.getInt("frames"), ch[0].size)
        val rows = g.getJSONArray("rows")
        var ran = 0
        for (i in 0 until rows.length()) {
            val r = rows.getJSONObject(i)
            val p = GoldenFiles.params(r.getJSONObject("params"))
            if (p.pickup || p.cab) continue
            val y = DspChain.process(ch, p, rate)
            val m = Loudness.matchGainDb(ch, y, rate)
            val s = r.getString("setting")
            assertEquals("$s dry", r.getDouble("dry_lufs"), m.dryLufs!!, 1e-5)
            assertEquals("$s processed", r.getDouble("processed_lufs"), m.processedLufs!!, 1e-5)
            assertEquals("$s gain", r.getDouble("match_gain_db"), m.gainDb, 1e-5)
            assertEquals("$s status", r.getString("status"), m.status)
            val (d, tn) = Loudness.abGains(m.gainDb)
            assertEquals(r.getDouble("ab_dry_gain_db"), d, 1e-5); assertEquals(r.getDouble("ab_toned_gain_db"), tn, 1e-5)
            println("level_match $s: gain ${m.gainDb} (golden ${r.getDouble("match_gain_db")}, diff ${abs(m.gainDb - r.getDouble("match_gain_db"))})")
            ran++
        }
        assertEquals(7, ran)
    }

    private fun readStereoFloat(bytes: ByteArray): Pair<Int, Array<FloatArray>> {
        val b = ByteBuffer.wrap(bytes).order(ByteOrder.LITTLE_ENDIAN)
        fun tag(at: Int) = String(bytes, at, 4, Charsets.US_ASCII)
        var pos = 12; var rate = 0; var nch = 0; var out: Array<FloatArray>? = null
        while (pos + 8 <= bytes.size) {
            val id = tag(pos); val size = b.getInt(pos + 4); val body = pos + 8
            if (id == "fmt ") { assertEquals(3, b.getShort(body).toInt()); nch = b.getShort(body + 2).toInt(); rate = b.getInt(body + 4); assertEquals(32, b.getShort(body + 14).toInt()) }
            if (id == "data") { val n = size / 4 / nch; out = Array(nch) { c -> FloatArray(n) { b.getFloat(body + (it * nch + c) * 4) } } }
            pos = body + size + (size and 1)
        }
        assertEquals(2, nch)
        return rate to out!!
    }
}
