package com.riffinery.app.bench

import com.riffinery.app.dsp.ChainParams
import com.riffinery.app.dsp.DspChain
import com.riffinery.app.dsp.DspStream
import java.security.MessageDigest
import java.util.Locale

/**
 * A4c0 benchmark core, pure Kotlin (shared by the `benchmark` app and the debug JVM tests through the
 * `src/benchkit` source dir). Measures the unchanged A4b engine; no optimisation.
 *
 *  - offline: [DspChain.processMono] on the whole 60 s take, for the moderate and extremes sets;
 *  - stream: [DspStream] fed blocks of 256 and 1024 frames with its state carried across blocks; each
 *    block is timed on its own and compared with the block's duration at 48 kHz.
 * Every configuration: [WARMUPS] untimed run, then [RUNS] timed runs. Checksums: SHA-256 of the
 * float32 samples' raw bits (little-endian), first 16 hex digits. The stream output is realigned
 * (latency dropped, tail appended) before hashing, so it must equal the offline hash.
 */
object BenchKit {
    const val WARMUPS = 1
    const val RUNS = 5
    val BLOCKS = intArrayOf(256, 1024)
    const val OVER_SHARE = 0.5

    val MODERATE = ChainParams(hpfHz = 80.0, eqLowDb = 2.0, eqMidDb = 3.0, eqHighDb = -2.0, drive = 4.0)
    val EXTREMES = ChainParams(inputGainDb = 12.0, hpfHz = 200.0, eqLowDb = 12.0, eqMidDb = -12.0, eqHighDb = 12.0, drive = 10.0)
    val SETS = linkedMapOf("moderate" to MODERATE, "extremes" to EXTREMES)

    /** Reference checksums computed on the JVM (asserted by BenchKitTest in testDebugUnitTest). Output sums: T1d curve (t1-1, A5 Step 3). */
    const val EXPECTED_INPUT_SHA = "fdd6a3413d7923fc"
    val EXPECTED_OUTPUT_SHA = mapOf("moderate" to "4c19ef767690af7e", "extremes" to "8d3a29fad64230e3")

    val totalRuns: Int get() = SETS.size * (1 + BLOCKS.size) * (WARMUPS + RUNS)

    fun sha16(x: FloatArray): String {
        val md = MessageDigest.getInstance("SHA-256")
        val b = ByteArray(x.size * 4)
        for (i in x.indices) {
            val v = java.lang.Float.floatToRawIntBits(x[i])
            b[4 * i] = v.toByte(); b[4 * i + 1] = (v ushr 8).toByte(); b[4 * i + 2] = (v ushr 16).toByte(); b[4 * i + 3] = (v ushr 24).toByte()
        }
        val hex = "0123456789abcdef"
        val sb = StringBuilder()
        for (byte in md.digest(b).copyOf(8)) sb.append(hex[(byte.toInt() shr 4) and 15]).append(hex[byte.toInt() and 15])
        return sb.toString()
    }

    /** Runs the stream over [x] in [block]-frame blocks; per-block nanos go to [blockNanos] if given. */
    fun renderStream(x: FloatArray, p: ChainParams, rate: Int, block: Int, blockNanos: LongArray? = null): FloatArray {
        val s = DspStream(p, rate)
        val lat = s.latencyFrames
        val out = FloatArray(x.size + lat)
        var pos = 0
        var b = 0
        while (pos < x.size) {
            val n = minOf(block, x.size - pos)
            val inBlock = x.copyOfRange(pos, pos + n)
            val t0 = System.nanoTime()
            val o = s.process(inBlock)
            val t1 = System.nanoTime()
            if (blockNanos != null) blockNanos[b] = t1 - t0
            o.copyInto(out, pos)
            pos += n; b++
        }
        val tail = s.finish()
        tail.copyInto(out, pos)
        val drop = minOf(lat, x.size)
        return out.copyOfRange(drop, drop + x.size)
    }

    class Stats(values: DoubleArray) {
        private val v = values.sortedArray()
        val min = v.first(); val max = v.last()
        val median = pct(50.0)
        fun pct(p: Double): Double = v[minOf(v.size - 1, maxOf(0, Math.ceil(p / 100.0 * v.size).toInt() - 1))]
    }

    private fun f(v: Double, d: Int = 2) = String.format(Locale.US, "%.${d}f", v)

    /**
     * Runs everything and returns the plain-text report. [onProgress] gets (completed runs, total) after
     * each real run; [env] returns the device/thermal/battery lines and is called at start and end.
     */
    fun run(rate: Int = BenchSignal.RATE, onProgress: (Int, Int) -> Unit = { _, _ -> }, env: () -> String = { "" }): String {
        val sb = StringBuilder()
        sb.append("Riffinery A4c0 DSP benchmark (dsp ${DspChain.DSP_VERSION})\n")
        sb.append("START ").append(env()).append('\n')
        val x = BenchSignal.generate(BenchSignal.SECONDS, rate)
        val audioMs = x.size * 1000.0 / rate
        val inSha = sha16(x)
        sb.append("input: ${BenchSignal.SECONDS} s mono ${rate} Hz synthetic (seed ${BenchSignal.SEED}), sha=$inSha ")
            .append(if (inSha == EXPECTED_INPUT_SHA) "(= JVM)" else "(JVM $EXPECTED_INPUT_SHA: MISMATCH)").append('\n')
        sb.append("each config: $WARMUPS warm-up + $RUNS timed runs\n")
        var done = 0
        val total = totalRuns
        onProgress(0, total)
        for ((name, p) in SETS) {
            // a. offline
            val times = DoubleArray(RUNS)
            var outSha = ""
            for (r in 0 until WARMUPS + RUNS) {
                val t0 = System.nanoTime()
                val y = DspChain.processMono(x, p, rate)
                val ms = (System.nanoTime() - t0) / 1e6
                if (r >= WARMUPS) times[r - WARMUPS] = ms
                if (r == WARMUPS + RUNS - 1) outSha = sha16(y)
                onProgress(++done, total)
            }
            val st = Stats(times)
            val exp = EXPECTED_OUTPUT_SHA[name]
            sb.append("\n[$name] offline 60 s render: median ${f(st.median, 0)} ms (min ${f(st.min, 0)}, max ${f(st.max, 0)}), ")
                .append("${f(audioMs / st.median, 1)}x real time; runs ms ${times.joinToString(", ") { f(it, 0) }}\n")
            sb.append("[$name] output sha=$outSha ").append(if (outSha == exp) "(= JVM)" else "(JVM $exp: MISMATCH)").append('\n')
            // b. stream
            for (block in BLOCKS) {
                val nBlocks = (x.size + block - 1) / block
                val all = DoubleArray(nBlocks * RUNS)
                val runMs = DoubleArray(RUNS)
                var streamSha = ""
                for (r in 0 until WARMUPS + RUNS) {
                    val nanos = LongArray(nBlocks)
                    val t0 = System.nanoTime()
                    val y = renderStream(x, p, rate, block, nanos)
                    val ms = (System.nanoTime() - t0) / 1e6
                    if (r >= WARMUPS) {
                        runMs[r - WARMUPS] = ms
                        for (b in 0 until nBlocks) all[(r - WARMUPS) * nBlocks + b] = nanos[b] / 1e6
                    }
                    if (r == WARMUPS + RUNS - 1) streamSha = sha16(y)
                    onProgress(++done, total)
                }
                val bs = Stats(all)
                val blockMs = block * 1000.0 / rate
                val over = all.count { it > OVER_SHARE * blockMs }
                val rs = Stats(runMs)
                sb.append("[$name] stream $block frames (${f(blockMs)} ms/block, $nBlocks blocks x $RUNS runs): ")
                    .append("per block p50 ${f(bs.median, 3)} ms, p99 ${f(bs.pct(99.0), 3)} ms, max ${f(bs.max, 3)} ms; ")
                    .append("p50 ${f(100 * bs.median / blockMs, 1)}% / p99 ${f(100 * bs.pct(99.0) / blockMs, 1)}% of block time; ")
                    .append("blocks over 50%: $over/${all.size} (${f(100.0 * over / all.size, 3)}%); ")
                    .append("whole take median ${f(rs.median, 0)} ms (min ${f(rs.min, 0)}, max ${f(rs.max, 0)}); ")
                    .append("sha=$streamSha ").append(if (streamSha == exp) "(= JVM offline)" else "(JVM $exp: MISMATCH)").append('\n')
            }
        }
        sb.append("\nEND ").append(env()).append('\n')
        return sb.toString()
    }
}
