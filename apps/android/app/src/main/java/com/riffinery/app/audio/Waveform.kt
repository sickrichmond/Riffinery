package com.riffinery.app.audio

import kotlin.math.abs
import kotlin.math.log10
import kotlin.math.max

/** Peak |x| per bucket, for drawing the Review waveform. */
fun waveformPeaks(samples: FloatArray, buckets: Int): FloatArray {
    require(buckets > 0) { "buckets must be > 0" }
    val out = FloatArray(buckets)
    if (samples.isEmpty()) return out
    for (b in 0 until buckets) {
        val start = (b.toLong() * samples.size / buckets).toInt()
        val end = max(start + 1, ((b + 1).toLong() * samples.size / buckets).toInt()).coerceAtMost(samples.size)
        var peak = 0f
        for (i in start until end) peak = max(peak, abs(samples[i]))
        out[b] = peak
    }
    return out
}

/** Bottom of the Review waveform's display range: 48 dB (DAW-style log display, v5 visual language). */
const val WAVEFORM_RANGE_DB = 48f

/**
 * Maps a linear peak |x| to bar height 0..1 on the 48 dB log scale:
 * 0 dBFS -> 1, -24 dBFS -> 0.5, -48 dBFS and below (and silence) -> 0. Values above full scale clamp to 1.
 */
fun waveformLogLevel(peak: Float, rangeDb: Float = WAVEFORM_RANGE_DB): Float {
    if (peak <= 0f || peak.isNaN()) return 0f
    val db = 20 * log10(peak.toDouble()).toFloat()
    return ((db + rangeDb) / rangeDb).coerceIn(0f, 1f)
}

/** Review waveform bar heights: the peak of each bucket ([waveformPeaks]) on the 48 dB log scale. */
fun waveformLevels(samples: FloatArray, buckets: Int): FloatArray =
    waveformPeaks(samples, buckets).let { pk -> FloatArray(pk.size) { waveformLogLevel(pk[it]) } }

/** Peak level of a buffer in dBFS, floored at [floorDb]. */
fun peakDbfs(buffer: FloatArray, count: Int = buffer.size, floorDb: Float = -60f): Float {
    var peak = 0f
    for (i in 0 until count) peak = max(peak, abs(buffer[i]))
    if (peak <= 0f) return floorDb
    return max(floorDb, (20 * log10(peak.toDouble())).toFloat())
}
