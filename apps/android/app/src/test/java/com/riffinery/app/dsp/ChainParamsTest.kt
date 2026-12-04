package com.riffinery.app.dsp

import org.junit.Assert.assertEquals
import org.junit.Assert.assertThrows
import org.junit.Assert.assertTrue
import org.junit.Test

/**
 * Expected outcomes in this test were produced by running `src/riffinery/params.py`
 * `ChainParams.from_dict` (commit e4f76d7) via
 * `/workspace/riffinery-shots/a4b/scripts/py_validation_table.py` and recorded line by line in
 * `/workspace/riffinery-shots/a4b/python_validation_table.jsonl`.
 *
 * Number formatting inside messages differs between Kotlin and Python `repr`, so error messages
 * are only compared on the `<name>=` prefix and the reason phrase, never on the formatted value.
 */
class ChainParamsTest {
    private val reasons = listOf(
        "is outside the allowed range 0 or 20..200",
        "is outside the allowed range",
        "must be finite",
        "must be a number (int or float)",
        "must be a bool",
    )

    private fun accepted(input: Map<String, Any?>, expected: Map<String, Any>) {
        // T1d (t1-1) params.to_dict adds pickup and cab (default False); the a4a-2 table predates them.
        val t1d = linkedMapOf<String, Any>("pickup" to false, "cab" to false).apply { putAll(expected) }
        assertEquals(t1d, ChainParams.fromMap(input).toMap())
    }

    private fun rejected(input: Map<String, Any?>, pythonError: String) {
        val error = assertThrows(ParamError::class.java) { ChainParams.fromMap(input) }
        val message = error.message ?: ""
        if (pythonError.startsWith("unknown parameter(s):")) {
            assertEquals(pythonError, message)
        } else {
            val prefix = pythonError.substringBefore('=') + "="
            assertTrue("message '$message' should start with '$prefix'", message.startsWith(prefix))
            val phrase = reasons.firstOrNull { pythonError.contains(it) }
                ?: error("no known reason phrase in: $pythonError")
            assertTrue("message '$message' should contain '$phrase'", message.contains(phrase))
        }
    }

    private fun expected(
        bypass: Boolean = false,
        inputGainDb: Double = 0.0,
        hpfHz: Double = 0.0,
        eqLowDb: Double = 0.0,
        eqMidDb: Double = 0.0,
        eqHighDb: Double = 0.0,
        drive: Double = 0.0,
    ): Map<String, Any> = linkedMapOf(
        "bypass" to bypass,
        "input_gain_db" to inputGainDb,
        "hpf_hz" to hpfHz,
        "eq_low_db" to eqLowDb,
        "eq_mid_db" to eqMidDb,
        "eq_high_db" to eqHighDb,
        "drive" to drive,
    )

    @Test
    fun emptyMapUsesAllDefaults() {
        accepted(mapOf(), expected())
    }

    @Test
    fun bypassTrueIsAccepted() {
        accepted(mapOf("bypass" to true), expected(bypass = true))
    }

    @Test
    fun integerDriveTenIsAccepted() {
        accepted(mapOf("drive" to 10), expected(drive = 10.0))
    }

    @Test
    fun floatDriveZeroIsAccepted() {
        accepted(mapOf("drive" to 0.0), expected(drive = 0.0))
    }

    @Test
    fun integerInputGainAtLowerBoundIsAccepted() {
        accepted(mapOf("input_gain_db" to -12), expected(inputGainDb = -12.0))
    }

    @Test
    fun floatInputGainAtUpperBoundIsAccepted() {
        accepted(mapOf("input_gain_db" to 12.0), expected(inputGainDb = 12.0))
    }

    @Test
    fun integerHpfAtLowerLimitIsAccepted() {
        accepted(mapOf("hpf_hz" to 20), expected(hpfHz = 20.0))
    }

    @Test
    fun integerHpfAtUpperLimitIsAccepted() {
        accepted(mapOf("hpf_hz" to 200), expected(hpfHz = 200.0))
    }

    @Test
    fun integerHpfZeroTurnsHighPassOff() {
        accepted(mapOf("hpf_hz" to 0), expected(hpfHz = 0.0))
    }

    @Test
    fun hpfJustBelowTwentyIsRejected() {
        rejected(mapOf("hpf_hz" to 19.999), "hpf_hz=19.999 is outside the allowed range 0 or 20..200")
    }

    @Test
    fun integerHpfTenIsRejected() {
        rejected(mapOf("hpf_hz" to 10), "hpf_hz=10.0 is outside the allowed range 0 or 20..200")
    }

    @Test
    fun hpfBelowTwentyIsRejected() {
        rejected(mapOf("hpf_hz" to 0.5), "hpf_hz=0.5 is outside the allowed range 0 or 20..200")
    }

    @Test
    fun negativeHpfIsRejected() {
        rejected(mapOf("hpf_hz" to -1), "hpf_hz=-1 is outside the allowed range 0.0..200.0")
    }

    @Test
    fun hpfAboveUpperLimitIsRejected() {
        rejected(mapOf("hpf_hz" to 200.0001), "hpf_hz=200.0001 is outside the allowed range 0.0..200.0")
    }

    @Test
    fun slightlyNegativeDriveIsRejected() {
        rejected(mapOf("drive" to -0.0001), "drive=-0.0001 is outside the allowed range 0.0..10.0")
    }

    @Test
    fun driveAboveUpperLimitIsRejected() {
        rejected(mapOf("drive" to 10.0001), "drive=10.0001 is outside the allowed range 0.0..10.0")
    }

    @Test
    fun nanDriveIsRejected() {
        rejected(mapOf("drive" to Double.NaN), "drive=nan must be finite, allowed range 0.0..10.0")
    }

    @Test
    fun infiniteDriveIsRejected() {
        rejected(
            mapOf("drive" to Double.POSITIVE_INFINITY),
            "drive=inf must be finite, allowed range 0.0..10.0",
        )
    }

    @Test
    fun inputGainAboveUpperLimitIsRejected() {
        rejected(
            mapOf("input_gain_db" to 12.5),
            "input_gain_db=12.5 is outside the allowed range -12.0..12.0",
        )
    }

    @Test
    fun inputGainBelowLowerLimitIsRejected() {
        rejected(
            mapOf("input_gain_db" to -12.5),
            "input_gain_db=-12.5 is outside the allowed range -12.0..12.0",
        )
    }

    @Test
    fun integerEqLowAboveUpperLimitIsRejected() {
        rejected(mapOf("eq_low_db" to 13), "eq_low_db=13 is outside the allowed range -12.0..12.0")
    }

    @Test
    fun integerEqMidBelowLowerLimitIsRejected() {
        rejected(mapOf("eq_mid_db" to -13), "eq_mid_db=-13 is outside the allowed range -12.0..12.0")
    }

    @Test
    fun negativeInfiniteEqHighIsRejected() {
        rejected(
            mapOf("eq_high_db" to Double.NEGATIVE_INFINITY),
            "eq_high_db=-inf must be finite, allowed range -12.0..12.0",
        )
    }

    @Test
    fun nanEqMidIsRejected() {
        rejected(mapOf("eq_mid_db" to Double.NaN), "eq_mid_db=nan must be finite, allowed range -12.0..12.0")
    }

    @Test
    fun booleanDriveIsRejected() {
        rejected(
            mapOf("drive" to true),
            "drive=True must be a number (int or float) in range 0.0..10.0",
        )
    }

    @Test
    fun stringDriveIsRejected() {
        rejected(
            mapOf("drive" to "5"),
            "drive='5' must be a number (int or float) in range 0.0..10.0",
        )
    }

    @Test
    fun nullDriveIsRejected() {
        rejected(
            mapOf("drive" to null),
            "drive=None must be a number (int or float) in range 0.0..10.0",
        )
    }

    @Test
    fun integerBypassIsRejected() {
        rejected(mapOf("bypass" to 1), "bypass=1 must be a bool (True or False)")
    }

    @Test
    fun stringBypassIsRejected() {
        rejected(mapOf("bypass" to "true"), "bypass='true' must be a bool (True or False)")
    }

    @Test
    fun nullBypassIsRejected() {
        rejected(mapOf("bypass" to null), "bypass=None must be a bool (True or False)")
    }

    @Test
    fun unknownGainParameterIsRejected() {
        rejected(mapOf("gain" to 1.0), "unknown parameter(s): gain")
    }

    @Test
    fun severalUnknownParametersAreReportedSorted() {
        rejected(
            mapOf("drive" to 1, "tone" to 2, "extra" to 3),
            "unknown parameter(s): extra, tone",
        )
    }

    @Test
    fun constructorRejectsNanDrive() {
        assertThrows(ParamError::class.java) { ChainParams(drive = Double.NaN) }
    }

    @Test
    fun constructorRejectsHpfBetweenZeroAndTwenty() {
        assertThrows(ParamError::class.java) { ChainParams(hpfHz = 5.0) }
    }

    @Test
    fun constructorRejectsInputGainAboveUpperLimit() {
        assertThrows(ParamError::class.java) { ChainParams(inputGainDb = 12.000001) }
    }

    @Test
    fun constructorAcceptsBoundaryValuesWithoutClamping() {
        val params = ChainParams(drive = 10.0, hpfHz = 200.0)
        assertEquals(10.0, params.drive, 0.0)
        assertEquals(200.0, params.hpfHz, 0.0)
    }
}
