package com.riffinery.app.audio

/** Which mic source AudioRecord actually opened with. */
enum class MicSource(val jsonName: String) { UNPROCESSED("UNPROCESSED"), VOICE_RECOGNITION("VOICE_RECOGNITION") }

/**
 * State of one platform effect (AutomaticGainControl or NoiseSuppressor) on our record session.
 * [disabled] is null when the effect is not available (nothing to disable).
 */
data class EffectState(val available: Boolean, val disabled: Boolean?) {
    /** True when the effect exists on this session and we could not confirm it is off. */
    val possiblyActive: Boolean get() = available && disabled != true
}

/**
 * Banner rule from the v1.2 wireframes: show "This phone may be processing your mic" when we had to fall
 * back from UNPROCESSED, or when AGC / noise suppression could not be disabled. We never claim processing
 * is definitely off; "no banner" only means nothing reported it.
 */
fun processingBannerNeeded(source: MicSource, agc: EffectState, ns: EffectState): Boolean =
    source != MicSource.UNPROCESSED || agc.possiblyActive || ns.possiblyActive

/** Everything written next to a take as `<take>.json`. */
data class TakeSidecar(
    val takeFile: String,
    val createdUtc: String,
    val appVersion: String,
    val deviceManufacturer: String,
    val deviceModel: String,
    val androidRelease: String,
    val sdkInt: Int,
    val sampleRate: Int,
    val sampleRateSource: String,
    val unprocessedSupported: Boolean,
    val audioSourceUsed: MicSource,
    val agc: EffectState,
    val noiseSuppressor: EffectState,
    val frames: Long,
    val clipEvents: List<ClipEvent>,
    val clipThreshold: Float = ClipDetector.DEFAULT_THRESHOLD,
    val clipMinRun: Int = ClipDetector.DEFAULT_MIN_RUN,
) {
    val processingBannerShown: Boolean get() = processingBannerNeeded(audioSourceUsed, agc, noiseSuppressor)
    val durationSeconds: Double get() = frames.toDouble() / sampleRate

    fun toJson(): String = buildString {
        append("{\n")
        field("schema", "riffinery.take.v1")
        field("take_file", takeFile)
        field("created_utc", createdUtc)
        field("app_version", appVersion)
        field("format", "WAV IEEE float32, mono, no resampling")
        append("  \"device\": {\"manufacturer\": ").append(q(deviceManufacturer))
            .append(", \"model\": ").append(q(deviceModel))
            .append(", \"android_release\": ").append(q(androidRelease))
            .append(", \"sdk_int\": ").append(sdkInt).append("},\n")
        rawField("sample_rate", sampleRate.toString())
        field("sample_rate_source", sampleRateSource)
        rawField("frames", frames.toString())
        rawField("duration_s", "%.6f".format(java.util.Locale.ROOT, durationSeconds))
        rawField("unprocessed_supported", unprocessedSupported.toString())
        field("audio_source_used", audioSourceUsed.jsonName)
        rawField("automatic_gain_control", effect(agc))
        rawField("noise_suppressor", effect(noiseSuppressor))
        rawField("processing_banner_shown", processingBannerShown.toString())
        append("  \"clip_rule\": {\"threshold_abs\": ").append(clipThreshold)
            .append(", \"min_consecutive_samples\": ").append(clipMinRun).append("},\n")
        append("  \"clip_events\": [")
        clipEvents.forEachIndexed { i, e ->
            if (i > 0) append(", ")
            append("{\"sample_index\": ").append(e.sampleIndex)
                .append(", \"time_s\": ").append("%.6f".format(java.util.Locale.ROOT, e.seconds)).append("}")
        }
        append("]\n}\n")
    }

    private fun StringBuilder.field(k: String, v: String) { append("  ").append(q(k)).append(": ").append(q(v)).append(",\n") }
    private fun StringBuilder.rawField(k: String, v: String) { append("  ").append(q(k)).append(": ").append(v).append(",\n") }
    private fun effect(e: EffectState) = "{\"available\": ${e.available}, \"disabled\": ${e.disabled?.toString() ?: "null"}}"

    companion object {
        fun q(s: String): String = buildString {
            append('"')
            for (c in s) when {
                c == '"' -> append("\\\"")
                c == '\\' -> append("\\\\")
                c == '\n' -> append("\\n")
                c == '\r' -> append("\\r")
                c == '\t' -> append("\\t")
                c < ' ' -> append("\\u%04x".format(c.code))
                else -> append(c)
            }
            append('"')
        }
    }
}
