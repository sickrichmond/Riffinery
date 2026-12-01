package com.riffinery.app.dsp

import android.os.Build
import android.os.Bundle
import android.util.Log
import androidx.test.ext.junit.runners.AndroidJUnit4
import androidx.test.platform.app.InstrumentationRegistry
import org.junit.Assume.assumeTrue
import org.junit.Test
import org.junit.runner.RunWith

/**
 * On-device (emulator) render-time benchmark for A4b, no UI. Skipped unless the instrumentation
 * argument `riffinery.bench` is `true`:
 *   adb shell am instrument -w -r -e riffinery.bench true \
 *     -e class com.riffinery.app.dsp.DspBenchmarkInstrumentedTest \
 *     com.riffinery.app.test/androidx.test.runner.AndroidJUnitRunner
 * The result is logged (tag A4B_BENCH) and sent as an instrumentation status line.
 */
@RunWith(AndroidJUnit4::class)
class DspBenchmarkInstrumentedTest {
    @Test
    fun render60sExtremes() {
        val args = InstrumentationRegistry.getArguments()
        assumeTrue(args.getString("riffinery.bench") == "true")
        val r = DspBenchmark.run()
        val line = "A4B_BENCH_DEVICE $r device=${Build.MANUFACTURER} ${Build.MODEL} sdk=${Build.VERSION.SDK_INT} " +
            "abi=${Build.SUPPORTED_ABIS.joinToString("/")} cpus=${Runtime.getRuntime().availableProcessors()}"
        Log.i("A4B_BENCH", line)
        InstrumentationRegistry.getInstrumentation().sendStatus(0, Bundle().apply { putString("a4b_bench", line) })
    }
}
