package com.riffinery.app.level

import com.riffinery.app.dsp.GoldenFiles
import org.json.JSONObject
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.pow
import kotlin.math.sin
import kotlin.math.tanh

class RunningMatchTest {

    private val golden: JSONObject by lazy {
        val dir = File(GoldenFiles.dir.parentFile, "golden_a5/running_match.json")
        JSONObject(dir.readText())
    }

    @Test
    fun constantsMatchGolden() {
        val constants = golden.getJSONObject("constants")
        assertEquals(RunningMatch.VERSION, golden.getString("version"))
        assertEquals(RunningMatch.HOP_S, constants.getDouble("hop_s"), 0.0)
        assertEquals(RunningMatch.TAU_S, constants.getDouble("tau_s"), 0.0)
        assertEquals(RunningMatch.SETTLE_S, constants.getDouble("settle_s"), 0.0)
        assertEquals(RunningMatch.RAMP_S, constants.getDouble("ramp_s"), 0.0)
        assertEquals(RunningMatch.SMOOTH_S, constants.getDouble("smooth_s"), 0.0)
        assertEquals(RunningMatch.LOCK_WINDOW_S, constants.getDouble("lock_window_s"), 0.0)
        assertEquals(RunningMatch.LOCK_P2P_DB, constants.getDouble("lock_p2p_db"), 0.0)
        assertEquals(Loudness.CLAMP_DB, constants.getDouble("clamp_db"), 0.0)
        assertEquals(Loudness.ABS_GATE_LKFS, constants.getDouble("abs_gate_lkfs"), 0.0)
        assertEquals(Loudness.REL_GATE_LU, constants.getDouble("rel_gate_lu"), 0.0)
        assertEquals(RunningMatch.MAX_SUBS.toDouble(), constants.getDouble("max_subs"), 0.0)
        assertEquals(RunningMatch.TINY, constants.getDouble("flush_below"), 0.0)
    }

    @Test
    fun matchesEveryGoldenCase() {
        val cases = golden.getJSONArray("cases")
        for (index in 0 until cases.length()) {
            runCase(cases.getJSONObject(index))
        }
    }

    private fun runCase(entry: JSONObject) {
        val spec = entry.getJSONObject("case")
        val name = spec.getString("name")
        val fs = spec.getInt("fs")
        val channels = spec.getInt("channels")
        val n = (spec.getDouble("seconds") * fs).toInt()
        val chunk = spec.getInt("chunk")

        val dry = synthesizeDry(spec, fs, n)
        for (i in 0 until spec.getJSONArray("silence_s").length()) {
            val range = spec.getJSONArray("silence_s").getJSONArray(i)
            val a = (range.getDouble(0) * fs).toInt()
            val b = (range.getDouble(1) * fs).toInt()
            for (j in a until b) dry[j] = 0.0
        }
        val toned = synthesizeToned(spec, dry, fs, n)

        val dryChannels = if (channels == 2) arrayOf(dry, DoubleArray(n) { 0.5 * dry[it] }) else arrayOf(dry)
        val tonedChannels = if (channels == 2) arrayOf(toned, DoubleArray(n) { 0.5 * toned[it] }) else arrayOf(toned)

        val changeSamples = entry.getJSONArray("change_samples")
        val changes = HashSet<Int>()
        for (i in 0 until changeSamples.length()) changes.add(changeSamples.getInt(i))

        val cuts = sortedSetOf(0, n)
        for (change in changes) if (change > 0 && change < n) cuts.add(change)
        val cutList = cuts.toList()

        val rm = RunningMatch(fs, channels, logBlocks = true)
        val gd = DoubleArray(n)
        val gt = DoubleArray(n)
        val chunkD = DoubleArray(chunk)
        val chunkT = DoubleArray(chunk)

        for (cutIndex in 0 until cutList.size - 1) {
            val a = cutList[cutIndex]
            val b = cutList[cutIndex + 1]
            if (changes.contains(a)) rm.notifyChange()
            var start = a
            while (start < b) {
                val end = minOf(b, start + chunk)
                val len = end - start
                val d = Array(channels) { dryChannels[it].copyOfRange(start, end) }
                val t = Array(channels) { tonedChannels[it].copyOfRange(start, end) }
                rm.push(d, t, len, chunkD, chunkT)
                for (j in 0 until len) {
                    gd[start + j] = chunkD[j]
                    gt[start + j] = chunkT[j]
                }
                start = end
            }
        }

        val blocks = entry.getJSONArray("blocks")
        assertEquals("$name block count", blocks.length(), rm.log.size)
        for (i in 0 until blocks.length()) {
            val expected = blocks.getJSONObject(i)
            val actual = rm.log[i]
            assertEquals("$name block $i end_sample", expected.getLong("end_sample"), actual.endSample)
            assertRelative("$name block $i dry_power", expected.getDouble("dry_power"), actual.dryPower)
            assertRelative("$name block $i toned_power", expected.getDouble("toned_power"), actual.tonedPower)
            assertEquals("$name block $i target_db", expected.getDouble("target_db"), actual.targetDb, 1e-6)
            assertEquals("$name block $i mode", expected.getString("mode"), actual.mode)
            assertEquals("$name block $i tag", expected.getBoolean("tag"), actual.tag)
        }

        val checkpoints = entry.getJSONArray("gain_checkpoints")
        for (i in 0 until checkpoints.length()) {
            val point = checkpoints.getJSONObject(i)
            val sample = point.getInt("sample")
            assertEquals("$name checkpoint $sample dry_db", point.getDouble("dry_db"), gd[sample], 1e-6)
            assertEquals("$name checkpoint $sample toned_db", point.getDouble("toned_db"), gt[sample], 1e-6)
        }

        var firstLocked = -1
        var firstTag = -1
        for (i in rm.log.indices) {
            val block = rm.log[i]
            assertEquals("$name block $i tag only while locked", block.mode == "locked", block.tag)
            if (block.mode == "locked" && firstLocked < 0) firstLocked = i
            if (block.tag && firstTag < 0) firstTag = i
        }
        assertEquals("$name first locked is first tagged", firstLocked, firstTag)
        if (firstLocked >= 0) {
            assertTrue("$name locked after lock", rm.log[firstLocked].tag)
            assertTrue("$name locked state", rm.locked)
        } else {
            assertFalse("$name not locked", rm.locked)
        }
    }

    private fun synthesizeDry(spec: JSONObject, fs: Int, n: Int): DoubleArray =
        DoubleArray(n) { i ->
            val t = i.toDouble() / fs
            0.3 * sin(2.0 * PI * 220.0 * t) * (0.6 + 0.4 * sin(2.0 * PI * 0.5 * t))
        }

    private fun synthesizeToned(spec: JSONObject, dry: DoubleArray, fs: Int, n: Int): DoubleArray {
        val segments = spec.getJSONArray("segments")
        val starts = IntArray(segments.length() + 1)
        for (i in 0 until segments.length()) {
            starts[i] = (segments.getJSONObject(i).getDouble("start_s") * fs).toInt()
        }
        starts[segments.length()] = n
        val toned = DoubleArray(n)
        for (i in 0 until segments.length()) {
            val segment = segments.getJSONObject(i)
            val a = starts[i]
            val b = starts[i + 1]
            if (segment.getString("kind") == "gain") {
                val gain = 10.0.pow(segment.getDouble("db") / 20.0)
                for (j in a until b) toned[j] = dry[j] * gain
            } else {
                val k = segment.getDouble("k")
                val denominator = tanh(k)
                for (j in a until b) toned[j] = tanh(k * dry[j]) / denominator
            }
        }
        return toned
    }

    private fun assertRelative(message: String, expected: Double, actual: Double) {
        if (expected == 0.0) {
            assertEquals(message, 0.0, actual, 0.0)
        } else {
            assertTrue(
                "$message expected=$expected actual=$actual",
                abs(actual - expected) <= 1e-9 * abs(expected),
            )
        }
    }
}
