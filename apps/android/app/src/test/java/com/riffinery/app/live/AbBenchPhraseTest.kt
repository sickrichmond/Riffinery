package com.riffinery.app.live

import com.riffinery.app.audio.WavFloat32Reader
import org.junit.Assume.assumeTrue
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import kotlin.math.abs
import kotlin.math.log10
import kotlin.math.max

/**
 * JVM twin of the phone bench on the AcousticTwang phrase (local-only, outside the repo). Runs only when
 * RIFFINERY_A5_PHRASE_DIR points at the folder made by a5s3_phrase_and_reference.py (phrase + Python renders);
 * skipped otherwise (a clean clone). Prints the same lines the bench screen shows.
 */
class AbBenchPhraseTest {
    @Test
    fun phraseBenchOnTheJvm() {
        val dir = System.getenv("RIFFINERY_A5_PHRASE_DIR")?.let(::File)
        assumeTrue("RIFFINERY_A5_PHRASE_DIR not set", dir != null && dir.isDirectory)
        val ph = WavFloat32Reader.read(File(dir, "a5s3_phrase_acoustictwang_108-118s_mono_raw.f32.wav"))
        val rate = ph.sampleRate; val x = ph.samples
        val runs = (1..5).map { TakeLevel.measure(x, rate) }
        val lv = runs.last()
        println("JVM LEVELLING: gain ${lv.gainDb} dB, tooQuiet=${lv.tooQuiet}, ms ${runs.map { it.loadMs }}")
        val lev = AbBench.levelled(x, lv.gainLinear)
        for (d in listOf(3.0, 7.0)) {
            val r = AbBench.renderDrive(lev, rate, d)
            val py = WavFloat32Reader.read(File(dir, "a5s3_python_drive${d.toInt()}.f32.wav")).samples
            var e = 0.0
            for (i in py.indices) e = max(e, abs(py[i].toDouble() - r.samples[i]))
            println("JVM RENDER drive $d: sha ${r.sha256}, peak ${r.peakDbfs}, ${r.ms} ms; max |kotlin - python| $e (${20 * log10(maxOf(e, 1e-300))} dBFS)")
            assertTrue(r.samples.size == py.size && e <= 1e-5)
        }
        println("JVM CLICK: ${AbBench.clickCheck(x, rate, lv.gainLinear)}")
        // Level-note sanity at the drive-3 starter (Audio ML: about 3 dB turn-down on this phrase)
        val e = LiveEngine(x, rate, 1024, { com.riffinery.app.dsp.ChainParams.STARTER_PRESET }, object : AudioSink {
            override fun write(block: FloatArray) = true }, inputGain = lv.gainLinear, abMatch = true)
        var lockedAt = -1.0
        repeat((10.0 * rate / 1024).toInt()) { b -> e.step(); if (lockedAt < 0 && e.abState.locked) lockedAt = (b + 1) * 1024.0 / rate }
        val split = com.riffinery.app.level.Loudness.abGains(e.abState.targetDb)
        println("JVM LEVEL NOTE (starter, drive 3): locked=${e.abState.locked} at $lockedAt s, target ${e.abState.targetDb} dB -> " +
            com.riffinery.app.ui.ToneCopy.levelNote(split.first, split.second))
    }
}
