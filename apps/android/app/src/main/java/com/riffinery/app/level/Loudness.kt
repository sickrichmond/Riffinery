package com.riffinery.app.level

import kotlin.math.PI
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.min
import kotlin.math.pow
import kotlin.math.tan

object Loudness {
    const val BLOCK_S = 0.4
    const val HOP_S = 0.1
    const val ABS_GATE_LKFS = -70.0
    const val REL_GATE_LU = -10.0
    const val CLAMP_DB = 24.0
    const val INPUT_REF_LUFS = -18.0

    fun kWeightingSos(fs: Int): Array<DoubleArray> {
        var f0 = 1681.974450955533
        val gDb = 3.999843853973347
        var q = 0.7071752369554196
        var k = tan(PI * f0 / fs)
        val vh = 10.0.pow(gDb / 20.0)
        val vb = vh.pow(0.4996667741545416)
        var a0 = 1.0 + k / q + k * k
        val shelf = doubleArrayOf(
            (vh + vb * k / q + k * k) / a0,
            2.0 * (k * k - vh) / a0,
            (vh - vb * k / q + k * k) / a0,
            1.0,
            2.0 * (k * k - 1.0) / a0,
            (1.0 - k / q + k * k) / a0,
        )
        f0 = 38.13547087602444
        q = 0.5003270373238773
        k = tan(PI * f0 / fs)
        a0 = 1.0 + k / q + k * k
        val hp = doubleArrayOf(
            1.0,
            -2.0,
            1.0,
            1.0,
            2.0 * (k * k - 1.0) / a0,
            (1.0 - k / q + k * k) / a0,
        )
        return arrayOf(shelf, hp)
    }

    fun blockPowers(channels: Array<FloatArray>, fs: Int): Pair<DoubleArray, Boolean> {
        require(channels.size == 1 || channels.size == 2) {
            "audio must have 1 or 2 channels"
        }
        val n = channels[0].size
        require(channels.all { it.size == n }) { "channels must have equal lengths" }
        for (channel in channels) {
            for (sample in channel) {
                require(sample.isFinite()) { "audio contains NaN or Inf" }
            }
        }
        if (n == 0) return DoubleArray(0) to true

        val sos = kWeightingSos(fs)
        val power = DoubleArray(n)
        for (channel in channels) {
            var filtered = DoubleArray(n) { channel[it].toDouble() }
            for (section in sos) {
                filtered = filterSection(filtered, section)
            }
            for (i in 0 until n) {
                power[i] += filtered[i] * filtered[i]
            }
        }

        val blk = pyRound(BLOCK_S * fs).toInt()
        val hop = pyRound(HOP_S * fs).toInt()
        if (n < blk) {
            var sum = 0.0
            for (i in 0 until n) sum += power[i]
            return doubleArrayOf(sum / n) to true
        }

        val cumulative = DoubleArray(n + 1)
        cumulative[0] = 0.0
        for (i in 0 until n) {
            cumulative[i + 1] = cumulative[i] + power[i]
        }
        val count = (n - blk) / hop + 1
        val out = DoubleArray(count)
        var index = 0
        var start = 0
        while (start <= n - blk) {
            out[index++] = (cumulative[start + blk] - cumulative[start]) / blk
            start += hop
        }
        return out to false
    }

    private fun filterSection(x: DoubleArray, sos: DoubleArray): DoubleArray {
        val b0 = sos[0]
        val b1 = sos[1]
        val b2 = sos[2]
        val a1 = sos[4]
        val a2 = sos[5]
        var z0 = 0.0
        var z1 = 0.0
        val y = DoubleArray(x.size)
        for (i in x.indices) {
            val xn = x[i]
            val yn = b0 * xn + z0
            z0 = b1 * xn - a1 * yn + z1
            z1 = b2 * xn - a2 * yn
            y[i] = yn
        }
        return y
    }

    private fun pyRound(value: Double): Long = Math.rint(value).toLong()

    fun lkfs(p: Double): Double =
        if (p <= 0.0) Double.NEGATIVE_INFINITY else -0.691 + 10.0 * log10(p)

    fun integratedFromPowers(p: DoubleArray): Double? {
        if (p.isEmpty()) return null
        val aboveAbsolute = p.filter { lkfs(it) > ABS_GATE_LKFS }
        if (aboveAbsolute.isEmpty()) return null
        var sum = 0.0
        for (value in aboveAbsolute) sum += value
        val relative = lkfs(sum / aboveAbsolute.size) + REL_GATE_LU
        val aboveRelative = aboveAbsolute.filter { lkfs(it) > relative }
        if (aboveRelative.isEmpty()) return null
        var sumRelative = 0.0
        for (value in aboveRelative) sumRelative += value
        return lkfs(sumRelative / aboveRelative.size)
    }

    fun integratedLoudness(channels: Array<FloatArray>, fs: Int): Double? =
        integratedFromPowers(blockPowers(channels, fs).first)

    data class Match(
        val dryLufs: Double?,
        val processedLufs: Double?,
        val rawGainDb: Double?,
        val gainDb: Double,
        val status: String,
    )

    fun matchGainDb(
        dry: Array<FloatArray>,
        processed: Array<FloatArray>,
        fs: Int,
        clampDb: Double = CLAMP_DB,
    ): Match {
        val (dryPowers, dryShort) = blockPowers(dry, fs)
        val (processedPowers, processedShort) = blockPowers(processed, fs)
        val dryLufs = integratedFromPowers(dryPowers)
        val processedLufs = integratedFromPowers(processedPowers)
        val short = if (dryShort || processedShort) "+short" else ""
        if (dryLufs == null || processedLufs == null) {
            return Match(dryLufs, processedLufs, null, 0.0, "silent$short")
        }
        val raw = dryLufs - processedLufs
        val gain = min(max(raw, -clampDb), clampDb)
        return Match(dryLufs, processedLufs, raw, gain, (if (gain != raw) "clamped" else "ok") + short)
    }

    fun abGains(gainDb: Double): Pair<Double, Double> =
        if (gainDb <= 0.0) 0.0 to gainDb else -gainDb to 0.0

    /**
     * c834a90 (A5 Step 3): a 1-channel take is measured as dual-mono, i.e. the channel counted twice, exactly as
     * the same audio stored as identical L/R. Only the input reference gain uses this; the A/B match does not.
     * Stereo is returned unchanged. (Kotlin has no (frames,) vs (frames,1) distinction: both are one channel.)
     */
    private fun asReferenceChannels(channels: Array<FloatArray>): Array<FloatArray> =
        if (channels.size == 1) arrayOf(channels[0], channels[0]) else channels

    fun inputReferenceGainDb(channels: Array<FloatArray>, fs: Int): Double {
        val lufs = integratedLoudness(asReferenceChannels(channels), fs)
        if (lufs == null || !lufs.isFinite()) return 0.0
        return max(-CLAMP_DB, min(CLAMP_DB, INPUT_REF_LUFS - lufs))
    }

    data class InputLevel(
        val gainDb: Double,
        val rawGainDb: Double?,
        val tooQuiet: Boolean,
    )

    fun inputLevel(channels: Array<FloatArray>, fs: Int): InputLevel {
        val lufs = integratedLoudness(asReferenceChannels(channels), fs)
        val rawGainDb = if (lufs == null || !lufs.isFinite()) null else INPUT_REF_LUFS - lufs
        val gainDb = inputReferenceGainDb(channels, fs)
        val tooQuiet = rawGainDb == null || rawGainDb > CLAMP_DB
        return InputLevel(gainDb, rawGainDb, tooQuiet)
    }
}
