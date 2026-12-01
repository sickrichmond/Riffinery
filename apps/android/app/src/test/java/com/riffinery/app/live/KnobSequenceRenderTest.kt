package com.riffinery.app.live

import com.riffinery.app.dsp.ChainParams
import com.riffinery.app.dsp.LiveChain
import org.json.JSONArray
import org.json.JSONObject
import org.junit.Assert.assertTrue
import org.junit.Assume.assumeTrue
import org.junit.Test
import java.io.File
import kotlin.math.abs
import kotlin.math.ceil

/**
 * A4c acceptance C: renders the local alomsound "Acoustic Guitar G-D-C" take (CC BY 4.0, local only, never
 * committed) through the same live path the app uses (LiveEngine: LoopSource -> LiveChain, one snapshot
 * per block, block = LivePlayer.BLOCK_FRAMES) with a scripted knob sequence and a drag sweep, and writes
 * the renders plus JSON with the change times and the largest sample-to-sample jumps around each change.
 * Runs only when the take is present and an output dir is given (-Driffinery.a4cOut / RIFFINERY_A4C_OUT).
 * It measures; it makes no claim about how anything sounds.
 */
class KnobSequenceRenderTest {
    private val takeName = "strum_fs765330_alomsound_acoustic-gdc.f32.wav"
    private val block = LivePlayer.BLOCK_FRAMES
    private val lat = LiveChain.LATENCY

    private class Event(val seconds: Double, val label: String, val change: (ToneSettings) -> ToneSettings)

    private class Capture : AudioSink {
        var out = FloatArray(1 shl 16); var n = 0
        override fun write(block: FloatArray): Boolean {
            if (n + block.size > out.size) out = out.copyOf(maxOf(out.size * 2, n + block.size))
            block.copyInto(out, n); n += block.size; return true
        }
        fun result() = out.copyOf(n)
    }

    /** Renders [frames] frames; [perBlock] gives the settings for block b (read once per block, like the app). */
    private fun render(take: FloatArray, rate: Int, frames: Int, perBlock: (Int) -> ToneSettings): FloatArray {
        val sink = Capture(); var b = 0
        val e = LiveEngine(take, rate, block, { perBlock(b++).toParams() }, sink)
        while (sink.n < frames) e.step()
        return sink.result().copyOf(frames)
    }

    private fun maxJump(y: FloatArray, from: Int, to: Int): Pair<Double, Int> {
        var m = 0.0; var at = -1
        for (i in maxOf(1, from) until minOf(to, y.size)) { val d = abs(y[i].toDouble() - y[i - 1]); if (d > m) { m = d; at = i } }
        return m to at
    }

    private fun setup(): Triple<FloatArray, Int, File>? {
        val f = RenderIo.a2bDir()?.resolve(takeName)
        val out = RenderIo.outDir()
        assumeTrue("take $takeName not present (local only)", f != null && f.isFile)
        assumeTrue("no output dir (-Driffinery.a4cOut)", out != null)
        val wav = RenderIo.readFloatWav(f!!)
        return Triple(wav.mono, wav.sampleRate, out!!)
    }

    private fun runSchedule(name: String, take: FloatArray, rate: Int, out: File, seconds: Double, start: ToneSettings,
                            events: List<Event>, sweeps: List<Triple<Double, String, List<(ToneSettings) -> ToneSettings>>>) {
        val frames = (seconds * rate).toInt()
        // per-block settings table: events at the first block boundary at/after their time, sweeps one step per block
        val nBlocks = frames / block + 2
        val table = ArrayList<ToneSettings>(nBlocks)
        val evAt = events.associateBy { ceil(it.seconds * rate / block).toInt() }
        val swAt = sweeps.associateBy { ceil(it.first * rate / block).toInt() }
        var cur = start; var sweepSteps: Iterator<(ToneSettings) -> ToneSettings>? = null
        for (b in 0 until nBlocks) {
            evAt[b]?.let { cur = it.change(cur) }
            swAt[b]?.let { sweepSteps = it.third.iterator() }
            sweepSteps?.let { if (it.hasNext()) cur = it.next()(cur) else sweepSteps = null }
            table.add(cur)
        }
        val y = render(take, rate, frames) { table[minOf(it, table.size - 1)] }
        assertTrue(y.all { it.isFinite() && abs(it) <= Float.fromBits(0x3f642905) })
        val takeJump = maxJump(take, 1, take.size)
        val json = JSONObject()
            .put("take", takeName).put("take_license", "CC BY 4.0, alomsound (freesound 765330), see design/LICENSES.md")
            .put("take_mono", "(L+R)/2 downmix").put("sample_rate", rate).put("block_frames", block).put("latency_frames", lat)
            .put("render_seconds", seconds).put("loop_wrap_input_frame", take.size - LoopSource.crossfadeFrames(rate))
            .put("take_max_jump", takeJump.first).put("take_max_jump_frame", takeJump.second)
            .put("output_max_jump", maxJump(y, 1, y.size).first)
            .put("start_settings", start.toString())
            .put("note", "jump = max |y[n]-y[n-1]| in the window; hold = same window rendered with the settings before the change kept; after_held = rendered with the settings after the change from the start; zone = output frames [first changed block - 86, end of last changed block + 86)")
        val arr = JSONArray()
        fun report(label: String, b0: Int, b1: Int) {
            val from = b0 * block - block; val to = b1 * block + lat + 2 * block
            val held = render(take, rate, minOf(frames, to)) { table[minOf(it, b0 - 1)] }
            val after = render(take, rate, minOf(frames, to)) { table[b1] }
            val live = maxJump(y, from, to); val hold = maxJump(held, from, to); val inp = maxJump(take, from, minOf(to, take.size))
            // transition zone: output frames whose input or lookahead straddles the change (first changed block + 86)
            val z0 = b0 * block - lat; val z1 = (b1 + 1) * block + lat
            val zl = maxJump(y, z0, z1).first; val zh = maxJump(held, z0, z1).first; val za = maxJump(after, z0, z1).first
            arr.put(JSONObject().put("change", label).put("time_s", b0 * block / rate.toDouble()).put("first_block", b0).put("last_block", b1)
                .put("input_frame", b0 * block).put("output_frame", b0 * block + lat).put("settings_after", table[b1].toString())
                .put("window_output_frames", JSONArray(listOf(from, to)))
                .put("max_jump_live", live.first).put("max_jump_live_frame", live.second)
                .put("max_jump_hold", hold.first).put("max_jump_after_held", maxJump(after, from, to).first)
                .put("max_jump_input_window", inp.first)
                .put("zone_output_frames", JSONArray(listOf(z0, z1))).put("zone_max_jump_live", zl)
                .put("zone_max_jump_hold", zh).put("zone_max_jump_after_held", za)
                .put("ratio_live_to_take_max", live.first / takeJump.first))
        }
        for ((b, e) in evAt.toSortedMap()) report(e.label, b, b)
        for ((b, s) in swAt.toSortedMap()) report(s.second, b, b + s.third.size - 1)
        json.put("changes", arr)
        RenderIo.writeFloatWavMono(File(out, "$name.wav"), rate, y)
        File(out, "$name.json").writeText(json.toString(2))
        println("A4c render $name: ${y.size} frames -> ${File(out, "$name.wav")}")
    }

    @Test
    fun knobSequence() {
        val (take, rate, out) = setup() ?: return
        val start = ToneSettings.STARTER.copy(drive = 0.0)
        val ev = listOf(
            Event(4.0, "drive 0 -> 3") { it.copy(drive = 3.0) },
            Event(8.0, "drive 3 -> 8") { it.copy(drive = 8.0) },
            Event(12.0, "drive off") { it.copy(driveOn = false) },
            Event(16.0, "drive on (8)") { it.copy(driveOn = true) },
            Event(20.0, "EQ mid +1 -> -6") { it.copy(midDb = -6.0) },
            Event(24.0, "EQ mid -6 -> +6") { it.copy(midDb = 6.0) },
            Event(28.0, "gain 0 -> -6") { it.copy(gainDb = -6.0) },
            Event(32.0, "gain -6 -> +6") { it.copy(gainDb = 6.0) },
        )
        runSchedule("a4c_knob_sequence", take, rate, out, 40.0, start, ev, emptyList())
    }

    @Test
    fun dragSweep() {
        val (take, rate, out) = setup() ?: return
        val start = ToneSettings.STARTER.copy(drive = 0.0)
        val driveSteps = (1..20).map { i -> { s: ToneSettings -> s.copy(drive = i * 0.5) } }
        val midSteps = (1..48).map { i -> { s: ToneSettings -> s.copy(midDb = -12.0 + i * 0.5) } }
        runSchedule("a4c_drag_sweep", take, rate, out, 14.0, start,
            listOf(Event(8.0, "EQ mid +1 -> -12 (sweep start position)") { it.copy(midDb = -12.0) }),
            listOf(Triple(4.0, "drag drive 0 -> 10, 0.5 per block", driveSteps), Triple(10.0, "drag EQ mid -12 -> +12, 0.5 per block", midSteps)))
    }
}
