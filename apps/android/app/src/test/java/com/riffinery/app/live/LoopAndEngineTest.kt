package com.riffinery.app.live

import com.riffinery.app.dsp.ChainParams
import com.riffinery.app.dsp.DspChain
import com.riffinery.app.dsp.GoldenFiles
import com.riffinery.app.dsp.LiveChain
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.sin

/** A4c acceptance B (loop + engine part) and the loop-seam amendment tests. */
class LoopAndEngineTest {
    private val lat = LiveChain.LATENCY

    class CaptureSink : AudioSink {
        val blocks = ArrayList<FloatArray>()
        override fun write(block: FloatArray): Boolean { blocks.add(block.copyOf()); return true }
        fun all(): FloatArray { val o = FloatArray(blocks.sumOf { it.size }); var p = 0; for (b in blocks) { b.copyInto(o, p); p += b.size }; return o }
    }

    private fun loopInput(take: FloatArray, rate: Int, frames: Int): FloatArray = FloatArray(frames).also { LoopSource(take, rate).read(it) }

    @Test
    fun crossfadeIsExactly15msEqualPowerOnTheInput() {
        assertEquals(720, LoopSource.crossfadeFrames(48_000))
        assertEquals(662, LoopSource.crossfadeFrames(44_100))   // 661.5 rounds up
        val (rate, x) = GoldenFiles.samples("inputs/44100_sweep.wav")
        val n = x.size; val c = LoopSource(x, rate).fadeFrames
        assertEquals(662, c)
        val s = loopInput(x, rate, 3 * n)
        val period = n - c
        for (pass in 0 until 2) {
            val base = pass * period
            val start = if (pass == 0) 0 else c
            for (i in start until n - c) assertEquals("pass $pass plain $i", x[i].toRawBits(), s[base + i].toRawBits())
            for (j in 0 until c) {
                val a = (PI / 2) * (j + 0.5) / c
                assertEquals("pass $pass fade $j", (x[n - c + j].toDouble() * cos(a) + x[j].toDouble() * sin(a)).toFloat(), s[base + n - c + j], 0f)
            }
        }
        // equal power: a tail of ones fading out and a head of ones fading in have g_out^2 + g_in^2 = 1
        val t1 = FloatArray(4000).also { for (i in 2000 until 4000) it[i] = 1f }
        val t2 = FloatArray(4000).also { for (i in 0 until 2000) it[i] = 1f }
        val f1 = loopInput(t1, 48_000, 4000); val f2 = loopInput(t2, 48_000, 4000)
        var changed = 0
        for (i in 0 until 4000) {
            if (i >= 4000 - 720) { assertEquals(1.0, f1[i].toDouble() * f1[i] + f2[i].toDouble() * f2[i], 1e-6); changed++ }
            else { assertEquals(t1[i], f1[i], 0f); assertEquals(t2[i], f2[i], 0f) }
        }
        assertEquals("the fade spans exactly 15 ms of input", 720, changed)
    }

    private fun runEngine(take: FloatArray, rate: Int, block: Int, frames: Int, p: (Long) -> ChainParams): FloatArray {
        val sink = CaptureSink()
        var b = 0L
        val e = LiveEngine(take, rate, block, { p(b++) }, sink)
        while (sink.blocks.size * block < frames) e.step()
        return sink.all()
    }

    @Test
    fun firstPassIsOfflinePlus86BitExactThroughTheEngine() {
        val (rate, x) = GoldenFiles.samples("inputs/48000_pluck.wav")
        val c = LoopSource.crossfadeFrames(rate)
        for (p in listOf(ToneSettings.STARTER.toParams(), ChainParams(hpfHz = 80.0, drive = 0.0))) {
            val off = DspChain.processMono(x, p, rate)
            for (block in intArrayOf(256, 1024)) {
                val y = runEngine(x, rate, block, x.size + lat) { p }
                for (i in 0 until x.size - c - lat) assertEquals("$p block $block frame $i", off[i].toRawBits(), y[i + lat].toRawBits())
            }
        }
    }

    @Test
    fun stateCarriesAcrossTheWrap() {
        val (rate, x) = GoldenFiles.samples("inputs/44100_pluck.wav")
        val p = ToneSettings.STARTER.toParams()
        val frames = (2.5 * x.size).toInt()
        val looped = loopInput(x, rate, frames)
        // the live output across two wraps equals ONE continuous offline render of the looped input
        val off = DspChain.processMono(looped, p, rate)
        for (block in intArrayOf(256, 1024)) {
            val y = runEngine(x, rate, block, frames) { p }
            for (i in 0 until frames - lat) assertEquals("block $block frame $i", off[i].toRawBits(), y[i + lat].toRawBits())
        }
        // ... and not a render restarted at the wrap (fresh state there)
        val wrap = x.size - LoopSource.crossfadeFrames(rate)
        val restarted = DspChain.processMono(looped.copyOfRange(wrap, frames), p, rate)
        assertTrue((0 until 500).any { restarted[it].toRawBits() != off[wrap + it].toRawBits() })
    }

    @Test
    fun snapshotIsReadOncePerBlockAndAppliedFromThatBlock() {
        val (rate, x) = GoldenFiles.samples("inputs/48000_sweep.wav")
        val block = 256
        val shared = java.util.concurrent.atomic.AtomicReference(ToneSettings.STARTER.toParams())
        var reads = 0
        val seen = ArrayList<ChainParams>()
        val sets = listOf(ToneSettings.STARTER, ToneSettings(drive = 8.0), ToneSettings(midDb = -6.0), ToneSettings(gainDb = 6.0, driveOn = false))
        lateinit var engine: LiveEngine
        val sink = object : AudioSink {
            val out = ArrayList<FloatArray>()
            override fun write(block: FloatArray): Boolean {
                // the UI publishes a new snapshot while the block is being handed to the output
                out.add(block.copyOf())
                shared.set(sets[out.size % sets.size].toParams())
                assertEquals(seen.last(), engine.chain.currentParams)
                return true
            }
        }
        engine = LiveEngine(x, rate, block, { reads++; shared.get().also { seen.add(it) } }, sink)
        repeat(20) { engine.step() }
        assertEquals(20, reads)
        // reference: an explicit LiveChain fed the same per-block snapshots
        val ref = LiveChain(rate)
        val src = LoopSource(x, rate)
        for (b in 0 until 20) {
            val inb = FloatArray(block).also { src.read(it) }
            val r = ref.process(inb, seen[b])
            for (i in 0 until block) assertEquals(r[i].toRawBits(), sink.out[b][i].toRawBits())
        }
        assertEquals(sets.map { it.toParams() }.toSet() + ToneSettings.STARTER.toParams(), seen.toSet())
    }

    @Test
    fun lateBlocksAreCountedAgainstTheBlockDuration() {
        val x = FloatArray(48_000)
        var t = 0L
        var call = 0
        // fake clock: every 3rd block takes 30 ms against a 21.3 ms block
        val clock = { call++; if (call % 2 == 1) t else { t += if ((call / 2) % 3 == 0) 30_000_000L else 1_000_000L; t } }
        val e = LiveEngine(x, 48_000, 1024, { ChainParams() }, CaptureSink(), clock)
        repeat(9) { e.step() }
        assertEquals(3, e.lateBlocks)
    }

    @Test
    fun toneSettingsOffMeansNeutralAndKnobsAreRemembered() {
        val s = ToneSettings(gainDb = 4.5, bassDb = 2.0, midDb = -3.0, trebleDb = 6.0, drive = 7.5)
        val off = s.copy(gainOn = false, eqOn = false, driveOn = false)
        assertEquals(ChainParams(), off.toParams()) // low cut off in the T1d starter
        assertEquals(s.toParams(), off.copy(gainOn = true, eqOn = true, driveOn = true).toParams())
        assertEquals(ChainParams.STARTER_PRESET, ToneSettings.STARTER.toParams())
        assertEquals(0.0, KnobRange.MID.default, 0.0); assertEquals(0.0, KnobRange.TREBLE.default, 0.0); assertEquals(3.0, KnobRange.DRIVE.default, 0.0)
        assertEquals(48, KnobRange.GAIN.steps); assertEquals(20, KnobRange.DRIVE.steps)
        assertEquals(3.5, KnobRange.DRIVE.snap(3.4), 0.0); assertEquals(12.0, KnobRange.MID.snap(40.0), 0.0)
        assertEquals(-12.0, KnobRange.GAIN.valueAt(-5), 0.0)
        assertTrue(abs(KnobRange.MID.valueAt(KnobRange.MID.index(1.0)) - 1.0) == 0.0)
    }
}
