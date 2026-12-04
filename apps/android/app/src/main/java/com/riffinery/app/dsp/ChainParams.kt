package com.riffinery.app.dsp

/**
 * Validated parameters of the T1d chain (dsp_version t1-1). `pickup` and `cab` exist so the T1d goldens
 * and `STARTER_PRESET` load as in Python, but neither is ported: the app keeps them off and the chain
 * rejects them.
 *
 * Original note (a4a-2): Port of `src/riffinery/params.py` (same names, ranges
 * and rejections). Nothing is ever clamped: an out-of-range, NaN or infinite value throws
 * [ParamError]; so does `0 < hpf_hz < 20` (the high-pass is either off at 0 or in 20..200 Hz).
 */
data class ChainParams(
    val bypass: Boolean = false,
    val inputGainDb: Double = 0.0,
    val hpfHz: Double = 0.0,
    val eqLowDb: Double = 0.0,
    val eqMidDb: Double = 0.0,
    val eqHighDb: Double = 0.0,
    val drive: Double = 0.0,
    val pickup: Boolean = false,
    val cab: Boolean = false,
) {
    init {
        check("input_gain_db", inputGainDb)
        check("hpf_hz", hpfHz)
        check("eq_low_db", eqLowDb)
        check("eq_mid_db", eqMidDb)
        check("eq_high_db", eqHighDb)
        check("drive", drive)
    }

    /** Same keys and value types as Python's `ChainParams.to_dict()`. */
    fun toMap(): Map<String, Any> = linkedMapOf(
        "bypass" to bypass,
        "input_gain_db" to inputGainDb,
        "hpf_hz" to hpfHz,
        "eq_low_db" to eqLowDb,
        "eq_mid_db" to eqMidDb,
        "eq_high_db" to eqHighDb,
        "pickup" to pickup,
        "drive" to drive,
        "cab" to cab,
    )

    companion object {
        /** Allowed ranges, identical to `params.RANGES`. */
        val RANGES: Map<String, ClosedFloatingPointRange<Double>> = linkedMapOf(
            "input_gain_db" to -12.0..12.0,
            "hpf_hz" to 0.0..200.0,
            "eq_low_db" to -12.0..12.0,
            "eq_mid_db" to -12.0..12.0,
            "eq_high_db" to -12.0..12.0,
            "drive" to 0.0..10.0,
        )
        val KEYS: Set<String> = linkedSetOf("bypass", "pickup", "cab") + RANGES.keys

        val BYPASS = ChainParams(bypass = true)

        /** `params.STARTER_PRESET` (T1d): flat EQ, low cut off (0 Hz), pickup off, drive 3, cab off. */
        val STARTER_PRESET = ChainParams(
            bypass = false, inputGainDb = 0.0, hpfHz = 0.0, eqLowDb = 0.0, eqMidDb = 0.0, eqHighDb = 0.0,
            pickup = false, drive = 3.0, cab = false,
        )

        private fun check(name: String, value: Double) {
            val r = RANGES.getValue(name)
            val allowed = "${r.start}..${r.endInclusive}"
            if (!value.isFinite()) throw ParamError("$name=$value must be finite, allowed range $allowed")
            if (!(r.start <= value && value <= r.endInclusive)) {
                throw ParamError("$name=$value is outside the allowed range $allowed")
            }
            if (name == "hpf_hz" && value > 0.0 && value < 20.0) {
                throw ParamError("$name=$value is outside the allowed range 0 or 20..200")
            }
        }

        /**
         * Port of `ChainParams.from_dict`: unknown keys are rejected, `bypass` must be a Boolean,
         * numbers must be Int/Long/Float/Double (a Boolean is not a number, as in Python), then the
         * range checks above run. Missing keys take their defaults.
         */
        fun fromMap(d: Map<String, Any?>): ChainParams {
            val unknown = d.keys - KEYS
            if (unknown.isNotEmpty()) throw ParamError("unknown parameter(s): " + unknown.sorted().joinToString(", "))
            fun flag(name: String): Boolean = if (name in d) {
                val v = d[name]
                v as? Boolean ?: throw ParamError("$name=$v must be a bool (true or false)")
            } else false
            val bypass = flag("bypass")
            val pickup = flag("pickup")
            val cab = flag("cab")
            fun num(name: String): Double {
                if (name !in d) return 0.0
                val v = d[name]
                val r = RANGES.getValue(name)
                return when (v) {
                    is Int, is Long, is Float, is Double -> (v as Number).toDouble()
                    else -> throw ParamError("$name=$v must be a number (int or float) in range ${r.start}..${r.endInclusive}")
                }
            }
            return ChainParams(
                bypass = bypass,
                inputGainDb = num("input_gain_db"),
                hpfHz = num("hpf_hz"),
                eqLowDb = num("eq_low_db"),
                eqMidDb = num("eq_mid_db"),
                eqHighDb = num("eq_high_db"),
                drive = num("drive"),
                pickup = pickup,
                cab = cab,
            )
        }
    }
}

/** Invalid chain parameters (Python: `ParamError(ValueError)`). */
class ParamError(message: String) : IllegalArgumentException(message)
