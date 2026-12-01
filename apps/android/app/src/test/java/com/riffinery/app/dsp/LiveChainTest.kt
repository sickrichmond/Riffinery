package com.riffinery.app.dsp

import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.util.Random
import kotlin.math.abs
import kotlin.math.pow

/**
 * A4c acceptance B (chain part): LiveChain at constant settings is the offline render delayed by 86
 * frames, bit for bit; state survives changes; drive on/off never moves the timing; the oversampler is
 * warm when drive switches on; the input gain ramps linearly over exactly one block.
 */
class LiveChainTest {
    private val lat = LiveChain.LATENCY

    private fun live(x: FloatArray, rate: Int, block: Int, paramsAt: (Int) -> ChainParams, extra: Int = lat): FloatArray {
        val c = LiveChain(rate)
        val total = x.size + extra
        val out = FloatArray(total)
        var pos = 0; var b = 0
        while (pos < total) {
            val n = minOf(block, total - pos)
            val inb = FloatArray(n) { if (pos + it < x.size) x[pos + it] else 0f }
            c.process(inb, paramsAt(b)).copyInto(out, pos)
            pos += n; b++
        }
        return out
    }

    private fun assertDelayedEqual(msg: String, offline: FloatArray, liveOut: FloatArray, frames: Int) {
        for (i in 0 until lat) assertEquals("$msg latency fill $i", 0, liveOut[i].toRawBits())
        for (i in 0 until frames) if (offline[i].toRawBits() != liveOut[i + lat].toRawBits())
            throw AssertionError("$msg frame $i offline=${offline[i]} live=${liveOut[i + lat]}")
    }

    @Test
    fun constantSettingsAreOfflinePlus86BitExact() {
        val sets = listOf(
            ChainParams(),                                                     // all neutral, drive 0
            ChainParams(hpfHz = 80.0, eqMidDb = 1.0, eqHighDb = -1.0, drive = 3.0), // the Tone starter values
            ChainParams(hpfHz = 80.0, eqLowDb = 2.0, eqMidDb = 3.0, eqHighDb = -2.0, drive = 0.0),
            ChainParams(inputGainDb = 12.0, hpfHz = 200.0, eqLowDb = 12.0, eqMidDb = -12.0, eqHighDb = 12.0, drive = 10.0),
            ChainParams(inputGainDb = -6.0, hpfHz = 80.0, drive = 0.5),
        )
        var n = 0
        for (inp in listOf("inputs/48000_pluck.wav", "inputs/44100_sweep.wav", "inputs/48000_impulse.wav")) {
            val (rate, x) = GoldenFiles.samples(inp)
            for (p in sets) {
                val off = DspChain.processMono(x, p, rate)
                for (block in intArrayOf(256, 1024)) {
                    val y = live(x, rate, block, { p })
                    // frames whose 86-frame lookahead stays inside the take (past it, live sees the biquad tail of
                    // the zeros that follow, offline sees the clip edge)
                    val frames = if (p.drive == 0.0) x.size else x.size - lat
                    assertDelayedEqual("$inp $p block $block", off, y, frames)
                    n++
                }
            }
        }
        println("A4c LiveChain == offline + 86: $n renders bit-exact")
    }

    @Test
    fun midStreamChangeKeepsStateAndDiffersFromAFreshStream() {
        val (rate, x) = GoldenFiles.samples("inputs/48000_sweep.wav")
        val a = ChainParams(hpfHz = 80.0, eqMidDb = 1.0, eqHighDb = -1.0, drive = 3.0)
        val b = ChainParams(hpfHz = 80.0, eqMidDb = 6.0, eqHighDb = -1.0, drive = 8.0)
        val block = 256; val k = 10
        val cont = live(x, rate, block, { if (it < k) a else b }, extra = 0)
        val tail = x.copyOfRange(k * block, x.size)
        val fresh = live(tail, rate, block, { b }, extra = 0)
        var diff = 0
        for (i in 0 until 2048) if (cont[k * block + i].toRawBits() != fresh[i].toRawBits()) diff++
        assertTrue("continuous stream must differ from a fresh stream started at the change ($diff)", diff > 1500)   // 1841 of 2048 here; equal frames are guard-ceiling hits
        // and it is not silent where a fresh stream would be (the first 86 frames after the boundary)
        assertTrue((0 until lat).any { cont[k * block + it] != 0f })
    }

    @Test
    fun driveSwitchOnIsWarmAndSwitchOffIsExact() {
        val (rate, x) = GoldenFiles.samples("inputs/48000_pluck.wav")
        val off = ChainParams(hpfHz = 80.0, drive = 0.0)
        val on = ChainParams(hpfHz = 80.0, drive = 4.0)
        val block = 256; val k = 12
        val kb = k * block
        // drive switched on at input frame kb: output frames i >= kb equal a stream that had drive on all along
        val sw = live(x, rate, block, { if (it < k) off else on })
        val always = live(x, rate, block, { on })
        for (i in kb until x.size - lat) assertEquals("on: frame $i", always[i + lat].toRawBits(), sw[i + lat].toRawBits())
        // a cold oversampler (a fresh stream started at the switch) would not match
        val cold = live(x.copyOfRange(kb, x.size), rate, block, { on })
        assertTrue((0 until 200).any { cold[it + lat].toRawBits() != sw[kb + it + lat].toRawBits() })
        // drive switched off at kb: frames i >= kb are exactly the drive-0 stream (delayed identity)
        val sw2 = live(x, rate, block, { if (it < k) on else off })
        val never = live(x, rate, block, { off })
        for (i in kb until x.size) assertEquals("off: frame $i", never[i + lat].toRawBits(), sw2[i + lat].toRawBits())
        // before the switch, the off->on stream is exactly the drive-0 stream
        for (i in 0 until kb - lat) assertEquals(never[i + lat].toRawBits(), sw[i + lat].toRawBits())
        // Warm history: in the first transition frames (kb-86 until kb-60) the down-FIR window holds only
        // the last few post-switch y samples at its far tail, so the output is still almost the drive-0
        // stream. A cold (emptied) oversampler would put almost nothing out there.
        var dev = 0.0; var ref = 0.0
        for (i in kb - lat until kb - 60) { dev += abs(sw[i + lat] - never[i + lat]); ref += abs(never[i + lat]) }
        println("A4c drive-on transition: early-frame deviation from drive-0 = ${dev / ref} of its level (ref sum $ref)")
        assertTrue(ref > 1e-3)
        assertTrue("oversampler history not warm: ${dev / ref}", dev / ref < 0.05)
    }

    @Test
    fun latencyStays86WhileDriveTogglesEveryFewBlocks() {
        val rate = 48_000; val block = 256
        val x = FloatArray(40 * block)
        val pulses = (1 until 40).map { it * block + 37 }
        for (p in pulses) x[p] = 0.5f
        val y = live(x, rate, block, { b -> if ((b / 3) % 2 == 0) ChainParams() else ChainParams(drive = 1.0) })
        for (p in pulses) {
            var best = p
            for (i in p - 40..p + 40) if (abs(y[i + lat]) > abs(y[best + lat])) best = i
            assertEquals("pulse at $p must come out at ${p + lat}", p, best)
        }
    }

    @Test
    fun inputGainRampsLinearlyOverExactlyOneBlock() {
        val rate = 48_000
        for (block in intArrayOf(256, 1024)) {
            val k = 5
            val x = FloatArray(10 * block) { 0.25f }
            val g0 = 0.0; val g1 = 6.0
            val y = live(x, rate, block, { if (it < k) ChainParams(inputGainDb = g0) else ChainParams(inputGainDb = g1) })
            val a = 1.0; val b = 10.0.pow(g1 / 20.0)
            for (i in 0 until k * block) assertEquals(0.25f, y[i + lat], 0f)
            for (n in 0 until block) {
                val g = a + (b - a) * (n + 1).toDouble() / block
                assertEquals("block $block ramp n=$n", (0.25 * g).toFloat(), y[k * block + n + lat], 0f)
            }
            for (i in (k + 1) * block until x.size) assertEquals((0.25 * b).toFloat(), y[i + lat], 0f)
        }
    }

    /** Found on the emulator: silence after sound decayed into subnormal doubles, ~25x slower per block. */
    @Test
    fun silenceAfterSoundStaysFast() {
        val c = LiveChain(48_000)
        val r = Random(1)
        val p = ChainParams(inputGainDb = 5.0, hpfHz = 80.0, eqMidDb = 1.0, eqHighDb = -1.0, drive = 10.0)
        val blk = FloatArray(1024)
        val times = LongArray(1500)
        for (b in times.indices) {
            for (i in blk.indices) blk[i] = if (b < 50) (r.nextGaussian() * 1e-3).toFloat() else 0f
            val t0 = System.nanoTime(); val y = c.process(blk, p); times[b] = System.nanoTime() - t0
            if (b >= 100) for (v in y) assertEquals(0, v.toRawBits())
        }
        fun median(a: Int, b: Int) = times.copyOfRange(a, b).sorted()[(b - a) / 2]
        val sound = median(300, 500); val silence = median(1300, 1500)
        println("A4c silence timing: median block ${sound / 1e6} ms early vs ${silence / 1e6} ms after 25 s of silence")
        // without the flush this ratio was ~22 (2.4 ms -> 54 ms); allow generous noise
        assertTrue("silence got ${silence.toDouble() / sound}x slower", silence < 4 * sound)
    }
}
