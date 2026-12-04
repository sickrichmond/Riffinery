package com.riffinery.app.level

import kotlin.math.abs
import kotlin.math.exp
import kotlin.math.log10
import kotlin.math.max
import kotlin.math.min

data class BlockLog(
    val endSample: Long,
    val dryPower: Double,
    val tonedPower: Double,
    val mode: String,
    val targetDb: Double,
    val tag: Boolean,
)

private const val REL_GATE_LU_DB = -10.0

/**
 * A5 Step 2b running A/B level match (`src/riffinery/running_match.py`, version a5-2b-2), ported by
 * opencode (deepseek-v4.1-flash-free) and reviewed; allocation-free in [push] (ring buffers, NaN for None).
 * K-weighting states below [TINY] are flushed once per processed piece (<= one 100 ms sub-block), as in Python.
 * The tag is lit exactly on locked sub-blocks ([locked]); [notifyChange] clears the since-change history.
 */
class RunningMatch(
    fs: Int,
    private val channels: Int,
    tauS: Double = TAU_S,
    settleS: Double = SETTLE_S,
    rampS: Double = RAMP_S,
    private val clampDb: Double = Loudness.CLAMP_DB,
    smoothS: Double = SMOOTH_S,
    private val logBlocks: Boolean = false,
) {
    private val hop = Math.rint(HOP_S * fs).toInt()
    private val alpha = 1.0 - exp(-HOP_S / tauS)
    private val beta = if (smoothS > 0.0) 1.0 - exp(-HOP_S / smoothS) else 1.0
    private val settleSubs = Math.rint(settleS / HOP_S).toInt()
    private val lockSubs = Math.rint(LOCK_WINDOW_S / HOP_S).toInt()
    private val ramp = max(1, Math.rint(rampS * fs).toInt())
    private val sos = Loudness.kWeightingSos(fs)
    private val sections = sos.size
    private val zd = DoubleArray(sections * channels * 2)
    private val zt = DoubleArray(sections * channels * 2)

    private val pd = DoubleArray(MAX_SUBS)
    private val pt = DoubleArray(MAX_SUBS)
    private var pdSize = 0
    private var pdHead = 0

    private val hist = DoubleArray(lockSubs)
    private var histSize = 0
    private var histHead = 0

    private val convD = DoubleArray(MAX_SUBS)
    private val convT = DoubleArray(MAX_SUBS)

    private var accD = 0.0
    private var accT = 0.0
    private var accN = 0
    private var sd = 0.0
    private var st = 0.0
    private var nGated = 0

    private var curD = 0.0
    private var curT = 0.0
    private var stepD = 0.0
    private var stepT = 0.0
    private var goalD = 0.0
    private var goalT = 0.0
    private var left = 0

    var pos: Long = 0L
        private set
    var targetDb: Double = 0.0
        private set
    var mode: String = "silent"
        private set
    var everMeasured: Boolean = false
        private set
    var locked: Boolean = false
        private set
    val log = ArrayList<BlockLog>()

    init {
        require(channels == 1 || channels == 2) { "channels must be 1 or 2" }
        resetSinceChange()
    }

    fun notifyChange() {
        resetSinceChange()
    }

    private fun resetSinceChange() {
        accD = 0.0
        accT = 0.0
        accN = 0
        pdSize = 0
        pdHead = 0
        sd = 0.0
        st = 0.0
        nGated = 0
        histSize = 0
        histHead = 0
        locked = false
    }

    fun push(
        dry: Array<DoubleArray>,
        toned: Array<DoubleArray>,
        n: Int,
        outDryDb: DoubleArray,
        outTonedDb: DoubleArray,
    ) {
        require(dry.size == channels && toned.size == channels) {
            "dry and toned must have the same channel count"
        }
        require(n >= 0 && n <= outDryDb.size && n <= outTonedDb.size) { "output buffers too small" }
        var i = 0
        while (i < n) {
            val m = min(n - i, hop - accN)
            process(dry, toned, i, m, outDryDb, outTonedDb)
            i += m
            pos += m.toLong()
            if (accN == hop) {
                finishSub(accD / hop, accT / hop)
                accD = 0.0
                accT = 0.0
                accN = 0
            }
        }
    }

    private fun process(
        dry: Array<DoubleArray>,
        toned: Array<DoubleArray>,
        start: Int,
        m: Int,
        outDryDb: DoubleArray,
        outTonedDb: DoubleArray,
    ) {
        for (j in 0 until m) {
            val frame = start + j
            for (ch in 0 until channels) {
                var x = dry[ch][frame]
                for (s in 0 until sections) {
                    val section = sos[s]
                    val base = (s * channels + ch) * 2
                    val z0 = zd[base]
                    val z1 = zd[base + 1]
                    val y = section[0] * x + z0
                    val nz0 = section[1] * x + z1 - section[4] * y
                    val nz1 = section[2] * x - section[5] * y
                    zd[base] = nz0
                    zd[base + 1] = nz1
                    x = y
                }
                accD += x * x
            }
        }
        for (j in 0 until m) {
            val frame = start + j
            for (ch in 0 until channels) {
                var x = toned[ch][frame]
                for (s in 0 until sections) {
                    val section = sos[s]
                    val base = (s * channels + ch) * 2
                    val z0 = zt[base]
                    val z1 = zt[base + 1]
                    val y = section[0] * x + z0
                    val nz0 = section[1] * x + z1 - section[4] * y
                    val nz1 = section[2] * x - section[5] * y
                    zt[base] = nz0
                    zt[base + 1] = nz1
                    x = y
                }
                accT += x * x
            }
        }
        for (i in zd.indices) if (abs(zd[i]) < TINY) zd[i] = 0.0
        for (i in zt.indices) if (abs(zt[i]) < TINY) zt[i] = 0.0
        accN += m

        val k = min(m, left)
        if (k > 0) {
            for (j in 1..k) {
                outDryDb[start + j - 1] = curD + stepD * j.toDouble()
                outTonedDb[start + j - 1] = curT + stepT * j.toDouble()
            }
            curD += stepD * k.toDouble()
            curT += stepT * k.toDouble()
            left -= k
            if (left == 0) {
                curD = goalD
                curT = goalT
                outDryDb[start + k - 1] = curD
                outTonedDb[start + k - 1] = curT
            }
        }
        for (j in k until m) {
            outDryDb[start + j] = curD
            outTonedDb[start + j] = curT
        }
    }

    private fun appendSub(dryPower: Double, tonedPower: Double) {
        if (pdSize < MAX_SUBS) {
            pd[pdSize] = dryPower
            pt[pdSize] = tonedPower
            pdSize++
        } else {
            pd[pdHead] = dryPower
            pt[pdHead] = tonedPower
            pdHead++
            if (pdHead == MAX_SUBS) pdHead = 0
        }
    }

    private fun pdAt(i: Int): Double {
        val index = pdHead + i
        return pd[if (index >= MAX_SUBS) index - MAX_SUBS else index]
    }

    private fun ptAt(i: Int): Double {
        val index = pdHead + i
        return pt[if (index >= MAX_SUBS) index - MAX_SUBS else index]
    }

    private fun appendHist(value: Double) {
        if (histSize < lockSubs) {
            hist[histSize] = value
            histSize++
        } else {
            hist[histHead] = value
            histHead++
            if (histHead == lockSubs) histHead = 0
        }
    }

    /** NaN = None (no boxing on the audio thread). */
    private fun integrated(): Double {
        val nb = pdSize - SUBS_PER_BLOCK + 1
        if (nb < 1) return Double.NaN
        for (i in 0 until nb) {
            convD[i] = 0.25 * pdAt(i) + 0.25 * pdAt(i + 1) + 0.25 * pdAt(i + 2) + 0.25 * pdAt(i + 3)
            convT[i] = 0.25 * ptAt(i) + 0.25 * ptAt(i + 1) + 0.25 * ptAt(i + 2) + 0.25 * ptAt(i + 3)
        }
        val ld = integratedFromPowersNoAlloc(convD, nb)
        val lt = integratedFromPowersNoAlloc(convT, nb)
        return if (ld.isNaN() || lt.isNaN()) Double.NaN else ld - lt
    }

    private fun integratedFromPowersNoAlloc(p: DoubleArray, n: Int): Double {
        if (n <= 0) return Double.NaN
        var count = 0
        var sum = 0.0
        for (i in 0 until n) {
            val value = p[i]
            if (Loudness.lkfs(value) > Loudness.ABS_GATE_LKFS) {
                sum += value
                count++
            }
        }
        if (count == 0) return Double.NaN
        val relative = Loudness.lkfs(sum / count) + REL_GATE_LU_DB
        var countRelative = 0
        var sumRelative = 0.0
        for (i in 0 until n) {
            val value = p[i]
            val lkfs = Loudness.lkfs(value)
            if (lkfs > Loudness.ABS_GATE_LKFS && lkfs > relative) {
                sumRelative += value
                countRelative++
            }
        }
        if (countRelative == 0) return Double.NaN
        return Loudness.lkfs(sumRelative / countRelative)
    }

    private fun finishSub(dryPower: Double, tonedPower: Double) {
        appendSub(dryPower, tonedPower)
        if (Loudness.lkfs(dryPower) > Loudness.ABS_GATE_LKFS &&
            Loudness.lkfs(tonedPower) > Loudness.ABS_GATE_LKFS
        ) {
            nGated++
            val w = max(1.0 / nGated, alpha)
            sd += w * (dryPower - sd)
            st += w * (tonedPower - st)
        }
        if (locked) {
            emit(dryPower, tonedPower, "locked", targetDb, true)
            return
        }
        var g = Double.NaN
        var mode = "running"
        if (nGated >= settleSubs) {
            g = integrated()
            mode = "integrated"
        }
        if (g.isNaN() && nGated > 0) {
            val raw = 10.0 * log10(sd / st)
            g = targetDb + beta * (raw - targetDb)
            mode = "running"
        }
        if (g.isNaN()) {
            mode = if (everMeasured) "hold" else "silent"
            g = targetDb
        } else {
            everMeasured = true
        }
        val clamped = min(max(g, -clampDb), clampDb)
        var tag = false
        if (mode == "running" || mode == "integrated") {
            appendHist(clamped)
            var lo = Double.POSITIVE_INFINITY
            var hi = Double.NEGATIVE_INFINITY
            for (i in 0 until histSize) {
                val value = hist[i]
                if (value < lo) lo = value
                if (value > hi) hi = value
            }
            if (histSize == lockSubs && hi - lo <= LOCK_P2P_DB) {
                locked = true
                mode = "locked"
                tag = true
            }
        }
        emit(dryPower, tonedPower, mode, clamped, tag)
    }

    private fun emit(dryPower: Double, tonedPower: Double, mode: String, g: Double, tag: Boolean) {
        targetDb = g
        this.mode = mode
        goalD = min(0.0, -g)
        goalT = min(0.0, g)
        stepD = (goalD - curD) / ramp
        stepT = (goalT - curT) / ramp
        left = ramp
        if (logBlocks) log.add(BlockLog(pos, dryPower, tonedPower, mode, g, tag))
    }

    companion object {
        const val HOP_S = 0.1
        const val TAU_S = 1.0
        const val SETTLE_S = 3.0
        const val RAMP_S = 0.1
        const val SMOOTH_S = 0.3
        const val LOCK_WINDOW_S = 2.0
        const val LOCK_P2P_DB = 0.5
        const val SUBS_PER_BLOCK = 4
        const val MAX_SUBS = 3000
        const val TINY = 1e-60
        const val VERSION = "a5-2b-2"
    }
}
