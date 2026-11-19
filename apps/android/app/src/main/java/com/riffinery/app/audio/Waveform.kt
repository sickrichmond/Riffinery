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

/** Peak level of a buffer in dBFS, floored at [floorDb]. */
fun peakDbfs(buffer: FloatArray, count: Int = buffer.size, floorDb: Float = -60f): Float {
    var peak = 0f
    for (i in 0 until count) peak = max(peak, abs(buffer[i]))
    if (peak <= 0f) return floorDb
    return max(floorDb, (20 * log10(peak.toDouble())).toFloat())
}
