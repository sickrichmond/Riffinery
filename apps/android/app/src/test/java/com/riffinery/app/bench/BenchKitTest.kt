package com.riffinery.app.bench

import com.riffinery.app.dsp.DspChain
import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assume.assumeTrue
import org.junit.Test

/**
 * A4c0: the JVM side of the checksum proof. The checksums the benchmark app compares against
 * (BenchKit.EXPECTED_*) are recomputed here on the JVM from the same code, offline and streamed in
 * 256/1024-frame blocks. The full timed report is opt-in (riffinery.bench=true / RIFFINERY_BENCH=1).
 */
class BenchKitTest {
    @Test
    fun signalIsDeterministicAndMatchesExpectedChecksum() {
        val a = BenchSignal.generate()
        assertEquals(60 * 48_000, a.size)
        assertArrayEquals(a, BenchSignal.generate(), 0f)
        val peak = a.maxOf { kotlin.math.abs(it) }
        println("A4C0_JVM input sha=${BenchKit.sha16(a)} peak=$peak")
        assertEquals(BenchKit.EXPECTED_INPUT_SHA, BenchKit.sha16(a))
        assert(peak in 0.3f..0.89f) { "peak $peak" }
    }

    @Test
    fun outputChecksumsOfflineAndStreamedMatchExpected() {
        val x = BenchSignal.generate()
        val got = LinkedHashMap<String, String>()
        for ((name, p) in BenchKit.SETS) {
            val off = BenchKit.sha16(DspChain.processMono(x, p, 48_000))
            println("A4C0_JVM $name offline sha=$off")
            for (block in BenchKit.BLOCKS) {
                val st = BenchKit.sha16(BenchKit.renderStream(x, p, 48_000, block))
                println("A4C0_JVM $name stream $block sha=$st")
                assertEquals("$name stream $block", off, st)
            }
            got[name] = off
        }
        assertEquals(BenchKit.EXPECTED_OUTPUT_SHA, got)
    }

    @Test
    fun fullReportOnJvm() {
        assumeTrue(System.getProperty("riffinery.bench") == "true" || System.getenv("RIFFINERY_BENCH") == "1")
        val env = "jvm=${System.getProperty("java.vm.name")} ${System.getProperty("java.runtime.version")} " +
            "os=${System.getProperty("os.name")} ${System.getProperty("os.arch")} cores=${Runtime.getRuntime().availableProcessors()}"
        val report = BenchKit.run(env = { env })
        println("A4C0_JVM_REPORT_BEGIN\n$report\nA4C0_JVM_REPORT_END")
        assert(!report.contains("MISMATCH")) { report }
    }
}
