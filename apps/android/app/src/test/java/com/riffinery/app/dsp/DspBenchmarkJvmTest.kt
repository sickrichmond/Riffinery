package com.riffinery.app.dsp

import org.junit.Assume.assumeTrue
import org.junit.Test

/**
 * JVM render-time benchmark (A4b). Skipped unless `riffinery.bench=true` (system property) or
 * RIFFINERY_BENCH=1 (env), so the normal unit-test run stays fast. Prints one line starting with
 * "A4B_BENCH_JVM".
 */
class DspBenchmarkJvmTest {
    @Test
    fun render60sExtremes() {
        assumeTrue(System.getProperty("riffinery.bench") == "true" || System.getenv("RIFFINERY_BENCH") == "1")
        val r = DspBenchmark.run()
        println(
            "A4B_BENCH_JVM $r jvm=${System.getProperty("java.vm.name")} ${System.getProperty("java.runtime.version")} " +
                "os=${System.getProperty("os.name")} ${System.getProperty("os.arch")} cpus=${Runtime.getRuntime().availableProcessors()}",
        )
    }
}
