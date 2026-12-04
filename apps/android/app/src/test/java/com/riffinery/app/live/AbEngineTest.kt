package com.riffinery.app.live

import com.riffinery.app.dsp.ChainParams
import com.riffinery.app.dsp.DspChain
import com.riffinery.app.dsp.GoldenFiles
import com.riffinery.app.dsp.LiveChain
import com.riffinery.app.level.RunningMatch
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test
import kotlin.math.abs
import kotlin.math.max
import kotlin.math.pow

/** A5 Step 3: drive 0 = dry, silence-then-signal (subnormal guard), the A/B engine, the lock rule, clicks. */
class AbEngineTest {
    private val lat = LiveChain.LATENCY

    private fun liveRender(x: FloatArray, rate: Int, p: ChainParams, block: Int = 1024): FloatArray {
        val c = LiveChain(rate)
        val total = x.size + lat
        val out = FloatArray(total)
        var pos = 0
        while (pos < total) {
            val n = minOf(block, total - pos)
            val inb = FloatArray(n) { if (pos + it < x.size) x[pos + it] else 0f }
            c.process(inb, p).copyInto(out, pos); pos += n
        }
        return out
    }

    /** Brief: drive 0 equals dry after removing the 86-frame delay, within one float32 rounding. */
    @Test
    fun liveStarterAtDriveZeroIsDryAfterThe86FrameDelay() {
        for (name in listOf("inputs/48000_pluck.wav", "inputs/44100_sweep.wav")) {
            val (rate, x) = GoldenFiles.samples(name)
            val y = liveRender(x, rate, ChainParams.STARTER_PRESET.copy(drive = 0.0))
            for (i in 0 until lat) assertEquals(0f, y[i], 0f)
            var maxUlp = 0.0; var identical = 0
            for (i in x.indices) {
                val e = abs(y[i + lat].toDouble() - x[i].toDouble())
                val u = if (x[i] == 0f) (if (e == 0.0) 0.0 else Double.POSITIVE_INFINITY) else e / Math.ulp(x[i]).toDouble()
                maxUlp = max(maxUlp, u)
                if (y[i + lat].toRawBits() == x[i].toRawBits()) identical++
            }
            println("drive0==dry $name: max ${maxUlp} ulp, ${identical}/${x.size} bit-identical")
            assertTrue("$name: $maxUlp ulp", maxUlp <= 1.0)
        }
    }

    /**
     * Pending from A4c: silence followed by signal still matches the offline render. Signal, 5 s of digital
     * silence (long enough for every filter state to decay into the subnormal range, where the live path
     * flushes below 1e-60), then the signal again, at a setting with every stage on.
     */
    @Test
    fun silenceThenSignalStillMatchesOffline() {
        val (rate, s) = GoldenFiles.samples("inputs/48000_pluck.wav")
        val gap = 5 * rate
        val x = FloatArray(s.size * 2 + gap).also { s.copyInto(it, 0); s.copyInto(it, s.size + gap) }
        for (p in listOf(ChainParams.STARTER_PRESET, ChainParams(inputGainDb = 6.0, hpfHz = 80.0, eqLowDb = 4.0, eqMidDb = -3.0, eqHighDb = 5.0, drive = 7.0))) {
            val off = DspChain.processMono(x, p, rate)
            val live = liveRender(x, rate, p)
            // The last 86 frames are excluded: offline ends the take there (no input beyond it), the live
            // stream keeps running into the padding; that end effect is not part of this check.
            val m = x.size - lat
            var err = 0.0; var mism = 0; var signedZero = 0
            for (i in 0 until m) {
                val e = abs(off[i].toDouble() - live[i + lat]); err = max(err, e)
                if (off[i].toRawBits() != live[i + lat].toRawBits()) { if (off[i] == 0f && live[i + lat] == 0f) signedZero++ else mism++ }
            }
            var err2 = 0.0
            for (i in s.size + gap until m) err2 = max(err2, abs(off[i].toDouble() - live[i + lat]))
            // In the silence the offline render carries subnormal states that round to -0.0f or +0.0f, the live
            // path has flushed them to exactly 0: the only allowed difference is the sign of a zero.
            println("silence-then-signal $p: max err $err (after the silence $err2), $mism of $m frames differ, $signedZero only in the sign of 0")
            assertEquals("bit-identical apart from the sign of zero", 0, mism)
            assertEquals(0.0, err, 0.0)
            assertEquals("bit-identical after the silence", 0.0, err2, 0.0)
        }
    }

    private class Cap : AudioSink {
        val out = ArrayList<Float>()
        override fun write(block: FloatArray): Boolean { for (v in block) out.add(v); return true }
    }

    /** Toned selected the whole time: output = (levelled input -> chain) * 10^(toned_db/20) from a reference RunningMatch. */
    @Test
    fun tonedOutputIsChainTimesTheRunningMatchGain() {
        val (rate, x) = GoldenFiles.samples("inputs/48000_sine1k.wav")
        val g = 10.0.pow(9.5 / 20).toFloat()
        val block = 256
        val sink = Cap()
        val p = ChainParams.STARTER_PRESET
        val e = LiveEngine(x, rate, block, { p }, sink, inputGain = g, abMatch = true)
        val src = LoopSource(x, rate); val ch = LiveChain(rate); val rm = RunningMatch(rate, 1)
        val delay = ArrayDeque<Float>().apply { repeat(lat) { add(0f) } }
        val inb = FloatArray(block); val tb = FloatArray(block)
        val d = arrayOf(DoubleArray(block)); val t = arrayOf(DoubleArray(block)); val gd = DoubleArray(block); val gt = DoubleArray(block)
        repeat(800) { b ->
            e.step()
            src.read(inb); for (i in 0 until block) inb[i] = inb[i] * g
            ch.process(inb, p, tb)
            for (i in 0 until block) { delay.addLast(inb[i]); d[0][i] = delay.removeFirst().toDouble(); t[0][i] = tb[i].toDouble() }
            rm.push(d, t, block, gd, gt)
            for (i in 0 until block) {
                val want = (tb[i].toDouble() * 10.0.pow(gt[i] / 20)).coerceIn(-1.0, 1.0).toFloat()
                assertEquals("block $b frame $i", want.toRawBits(), sink.out[b * block + i].toRawBits())
            }
        }
        assertTrue("the match locked on a constant setting", e.abState.locked)
    }

    /** The tag lights only at the lock; a knob change clears it ("Matching level…") until the next lock. */
    @Test
    fun tagLightsOnlyAtTheLockAndClearsOnChange() {
        val (rate, x) = GoldenFiles.samples("inputs/48000_sine1k.wav")
        val block = 1024
        var params = ChainParams.STARTER_PRESET
        val e = LiveEngine(x, rate, block, { params }, Cap(), abMatch = true)
        val states = ArrayList<AbState>()
        val blocksPerS = rate / block.toDouble()
        repeat((12 * blocksPerS).toInt()) { b ->
            if (b == (6 * blocksPerS).toInt()) params = params.copy(drive = 8.0)
            e.step(); states.add(e.abState)
        }
        val firstLock = states.indexOfFirst { it.locked }
        val change = (6 * blocksPerS).toInt()
        assertTrue("locked before the change (at block $firstLock)", firstLock in 1 until change)
        assertTrue(states.subList(0, firstLock).none { it.locked })
        assertFalse("change clears the lock", states[change].locked)
        val relock = (change until states.size).firstOrNull { states[it].locked }
        assertTrue("re-locks after the change", relock != null && relock > change)
        println("lock at ${firstLock * block / rate.toDouble()} s; after the change at 6 s re-lock at ${relock!! * block / rate.toDouble()} s; target ${states.last().targetDb} dB")
    }

    /** A/B toggle click check (JVM twin of the bench's), with a hard-switch negative control. */
    @Test
    fun abToggleDoesNotClick() {
        for (name in listOf("inputs/48000_pluck.wav", "inputs/44100_sweep.wav")) {
            val (rate, x) = GoldenFiles.samples(name)
            val r = AbBench.clickCheck(x, rate, 1f, ChainParams.STARTER_PRESET.copy(drive = 7.0), seconds = 12.0, toggleEveryS = 0.75)
            println("click $name: $r")
            assertTrue(r.toggles >= 14)
            println("click $name ungained (old): ${r.worstRatioUngained} / hard ${r.hardSwitchRatioUngained}")
            assertTrue("gained worst step ratio ${r.worstRatio}", r.worstRatio <= 1.05)
            assertTrue("negative control: an instant switch would step ${r.hardSwitchRatio}x", r.hardSwitchRatio > 2 * r.worstRatio)
            assertTrue("ungained metric is the flatter one (${r.worstRatioUngained} vs gained ${r.worstRatio})", r.worstRatioUngained <= r.worstRatio + 1e-12)
        }
    }

    @Test
    fun levellingGainIsAppliedToTheChainInputAsFloat() {
        val (rate, x) = GoldenFiles.samples("inputs/48000_pluck.wav")
        val g = TakeLevel(19.9, 19.9, false, false, 0).gainLinear
        val sink = Cap()
        val p = ChainParams.STARTER_PRESET
        val e = LiveEngine(x, rate, 512, { p }, sink, inputGain = g)
        repeat(20) { e.step() }
        val src = LoopSource(x, rate); val c = LiveChain(rate)
        val inb = FloatArray(512 * 20).also { src.read(it) }
        for (i in inb.indices) inb[i] = inb[i] * g
        val want = c.process(inb, p)
        for (i in want.indices) assertEquals(want[i].toRawBits(), sink.out[i].toRawBits())
    }
}
