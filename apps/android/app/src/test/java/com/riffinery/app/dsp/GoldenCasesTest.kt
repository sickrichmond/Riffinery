package com.riffinery.app.dsp

import org.junit.Assert.assertArrayEquals
import org.junit.Assert.assertEquals
import org.junit.Assert.assertTrue
import org.junit.Test
import java.io.File
import kotlin.math.abs
import kotlin.math.max

/**
 * T1d goldens (A5 Step 3): tests/golden/manifest.json holds 56 cases (8 signals x 7 param sets). The 8
 * `cab_drive` cases (pickup + cab on) are skipped because pickup and cab are not ported; the other 48 run,
 * read in place from the repo root. Drive uses the sidecar's stored k (`drive_k_hex`, an exact double),
 * never the rounded `drive_k` and never the port's own expm1, so no exp() bit equality is assumed. Bypass cases must be bit-identical; all others same length,
 * sample-aligned (index by index, no shift search), max abs error <= 1e-5.
 *
 * Writes a per-case CSV to `riffinery.a4bCsv` / RIFFINERY_A4B_CSV if set, else
 * app/build/a4b/golden_errors.csv.
 */
class GoldenCasesTest {
    private val tol = 1e-5

    private data class Row(
        val case: String, val paramSet: String, val rate: Int, val frames: Int, val expectedFrames: Int,
        val match: String, val maxAbsErr: Double, val worstIndex: Int, val mismatchedSamples: Int,
        val biquadCoeffMaxDiff: Double, val driveSDiff: Double, val expectedVsInputMaxDiff: Double,
        val shiftedByOneMaxErr: Double, val pass: Boolean,
    )

    @Test
    fun allGoldenCasesMatch() {
        val manifest = GoldenFiles.json("manifest.json")
        assertEquals(DspChain.DSP_VERSION, manifest.getString("dsp_version"))
        val files = manifest.getJSONObject("files")
        // Goldens untouched: every listed file hashes to its manifest sha256.
        for (rel in files.keySet()) assertEquals("sha256 $rel", files.getString(rel), GoldenFiles.sha256(rel))
        val cases = files.keySet().filter { it.startsWith("cases/") && it.endsWith(".json") }.sorted()
        assertEquals("golden case count", 56, cases.size)
        val (skipped, ported) = cases.partition { GoldenFiles.json(it).getString("param_set") == "cab_drive" }
        assertEquals("cab_drive cases skipped (pickup/cab not ported)", 8, skipped.size)
        println("T1d goldens: ${ported.size} run, ${skipped.size} skipped (cab_drive: pickup/cab not ported)")

        val rows = ported.map { runCase(it) }
        writeCsv(rows)
        val worst = rows.groupBy { it.paramSet }.mapValues { (_, r) -> r.maxBy { it.maxAbsErr } }
        worst.toSortedMap().forEach { (ps, r) -> println("A4b worst per param set: $ps ${r.case} maxAbsErr=${r.maxAbsErr}") }
        println("A4b overall max abs error: ${rows.maxOf { it.maxAbsErr }} over ${rows.size} cases")
        val failed = rows.filter { !it.pass }
        assertTrue("failing cases: " + failed.joinToString { "${it.case} err=${it.maxAbsErr} frames=${it.frames}/${it.expectedFrames}" }, failed.isEmpty())
    }

    private fun runCase(rel: String): Row {
        val c = GoldenFiles.json(rel)
        assertEquals(DspChain.DSP_VERSION, c.getString("dsp_version"))
        assertEquals(DspChain.MODULE_ORDER, c.getJSONArray("module_order").map { it as String })
        assertEquals(DspChain.OVERSAMPLE, c.getInt("oversampling_factor"))
        assertEquals(DspChain.GUARD_CEILING.toDouble(), c.getDouble("guard_ceiling_float32"), 0.0)
        val params = GoldenFiles.params(c.getJSONObject("params"))
        val (rate, input) = GoldenFiles.samples(c.getString("input"))
        val (expRate, expected) = GoldenFiles.samples(c.getString("expected"))
        assertEquals(c.getInt("sample_rate"), rate)
        assertEquals(rate, expRate)
        assertEquals(c.getInt("frames"), expected.size)
        assertEquals(1, c.getInt("channels"))
        val inputCopy = input.copyOf()

        // Coefficients designed by the port vs the float64 b/a in the sidecar.
        val active = Biquad.active(params, rate)
        val ref = c.getJSONArray("active_biquads")
        assertEquals(ref.length(), active.size)
        var coeffDiff = 0.0
        for (i in active.indices) {
            val o = ref.getJSONObject(i)
            assertEquals(o.getString("name"), active[i].name)
            for (j in 0..2) {
                coeffDiff = max(coeffDiff, abs(active[i].b[j] - o.getJSONArray("b").getDouble(j)))
                coeffDiff = max(coeffDiff, abs(active[i].a[j] - o.getJSONArray("a").getDouble(j)))
            }
        }
        assertTrue("$rel biquad coefficient diff $coeffDiff", coeffDiff <= 1e-12)
        val k = java.lang.Double.parseDouble(c.getString("drive_k_hex"))
        assertTrue("$rel stored k vs port expm1 within 2 ulp", params.drive == 0.0 && k == 0.0 ||
            abs(DspChain.driveK(params.drive) - k) <= 2 * Math.ulp(k))
        val sDiff = abs(DspChain.driveLevelForK(k) - c.getDouble("drive_output_level_S"))
        assertTrue("$rel S diff $sDiff", sDiff <= 1e-15)

        val out = DspChain.processMonoWithK(input, params, rate, k)
        assertArrayEquals("$rel input must not be modified", inputCopy, input, 0f)

        val match = c.getString("match")
        var err = 0.0
        var at = 0
        var mismatched = 0
        val n = minOf(out.size, expected.size)
        for (i in 0 until n) {
            val e = abs(out[i].toDouble() - expected[i].toDouble())
            if (out[i].toRawBits() != expected[i].toRawBits()) mismatched++
            if (e > err) { err = e; at = i }
        }
        // Negative controls, so a pass means something: how far the golden is from its own input, and the
        // error the same render would have if it were one sample late (an alignment bug must fail).
        var vsInput = 0.0
        for (i in 0 until n) vsInput = max(vsInput, abs(expected[i].toDouble() - input[i].toDouble()))
        var shifted = 0.0
        for (i in 1 until n) shifted = max(shifted, abs(out[i - 1].toDouble() - expected[i].toDouble()))
        if (!params.bypass) assertTrue("$rel one-sample shift must fail the 1e-5 rule (got $shifted)", shifted > tol)
        val pass = out.size == expected.size && if (params.bypass) {
            assertEquals("bit-identical", match)
            mismatched == 0
        } else {
            assertEquals("max abs error <= 1e-05", match)
            err <= tol
        }
        return Row(
            c.getString("case"), c.getString("param_set"), rate, out.size, expected.size, match,
            err, at, mismatched, coeffDiff, sDiff, vsInput, shifted, pass,
        )
    }

    private fun writeCsv(rows: List<Row>) {
        val path = System.getProperty("riffinery.a4bCsv") ?: System.getenv("RIFFINERY_A4B_CSV") ?: "build/a4b/golden_errors.csv"
        val f = File(path).absoluteFile
        f.parentFile?.mkdirs()
        f.writeText(buildString {
            append("case,param_set,sample_rate,frames,expected_frames,match_rule,max_abs_error,worst_index,samples_not_bit_identical,biquad_coeff_max_abs_diff,drive_S_abs_diff,golden_vs_input_max_abs_diff,one_sample_shift_max_abs_error,pass\n")
            for (r in rows) append("${r.case},${r.paramSet},${r.rate},${r.frames},${r.expectedFrames},${r.match},${r.maxAbsErr},${r.worstIndex},${r.mismatchedSamples},${r.biquadCoeffMaxDiff},${r.driveSDiff},${r.expectedVsInputMaxDiff},${r.shiftedByOneMaxErr},${r.pass}\n")
        })
        println("A4b CSV: $f")
    }
}
