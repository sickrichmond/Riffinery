package com.riffinery.app.audio

import kotlin.math.abs

/** One detected clip: the first sample of a run of >= [ClipDetector.minRun] samples at or above the threshold. */
data class ClipEvent(val sampleIndex: Long, val sampleRate: Int) {
    val seconds: Double get() = sampleIndex.toDouble() / sampleRate
}

/**
 * Streaming clip detector (Task A2, rule agreed with the Audio/ML Engineer).
 *
 * A clip is a run of at least [minRun] consecutive samples with |x| >= [threshold]. Phone ADCs flat-top
 * at or just below full scale, so we look for flat runs rather than samples above 1.0. The run is tracked
 * across buffer boundaries, so a run split over two `process` calls is reported exactly once, timestamped
 * at the run's first sample. A single loud sample (a transient) is not a clip.
 */
class ClipDetector(
    val sampleRate: Int,
    val threshold: Float = DEFAULT_THRESHOLD,
    val minRun: Int = DEFAULT_MIN_RUN,
) {
    init {
        require(sampleRate > 0) { "sampleRate must be > 0" }
        require(threshold > 0f && threshold <= 1f) { "threshold must be in (0, 1]" }
        require(minRun >= 1) { "minRun must be >= 1" }
    }

    private var position = 0L
    private var runLength = 0
    private var runStart = 0L
    private var runReported = false
    private val _events = mutableListOf<ClipEvent>()

    /** Every clip found since the last [reset], in order. */
    val events: List<ClipEvent> get() = _events.toList()

    /** Feeds [count] samples from [buffer]; returns only the clips that were completed by this buffer. */
    fun process(buffer: FloatArray, count: Int = buffer.size): List<ClipEvent> {
        require(count in 0..buffer.size) { "count out of range" }
        var found: MutableList<ClipEvent>? = null
        for (i in 0 until count) {
            if (abs(buffer[i]) >= threshold) {
                if (runLength == 0) {
                    runStart = position
                    runReported = false
                }
                runLength++
                if (!runReported && runLength >= minRun) {
                    runReported = true
                    val event = ClipEvent(runStart, sampleRate)
                    _events += event
                    (found ?: mutableListOf<ClipEvent>().also { found = it }) += event
                }
            } else {
                runLength = 0
            }
            position++
        }
        return found ?: emptyList()
    }

    /** Total samples seen since the last [reset]. */
    val samplesProcessed: Long get() = position

    fun reset() {
        position = 0L
        runLength = 0
        runStart = 0L
        runReported = false
        _events.clear()
    }

    companion object {
        const val DEFAULT_THRESHOLD = 0.99f
        const val DEFAULT_MIN_RUN = 3
    }
}

/** "m:ss" for the clip latch and the timer, e.g. 72.4 s -> "1:12". */
fun formatMinSec(seconds: Double): String {
    val total = seconds.toLong().coerceAtLeast(0)
    return "%d:%02d".format(total / 60, total % 60)
}
