package com.riffinery.app.live

import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.roundToInt
import kotlin.math.sin

/**
 * The take, looped for the Tone screen, with a 15 ms equal-power crossfade on the INPUT across each wrap
 * (A4c amendment). The first pass is the take itself up to frame N - C; the last C frames of every pass
 * are x[N - C + j] * cos(a_j) + x[j] * sin(a_j), a_j = (pi / 2) * (j + 0.5) / C, and the next pass
 * continues at x[C] (its first C frames were already heard inside the fade). Period = N - C frames.
 * C = round(0.015 * sampleRate) (720 at 48 kHz, 662 at 44.1 kHz), capped at N / 2 for very short takes.
 * A new source always starts at frame 0.
 */
class LoopSource(private val take: FloatArray, sampleRate: Int) {
    val fadeFrames: Int = minOf(crossfadeFrames(sampleRate), take.size / 2)
    private val n = take.size
    private var pos = 0          // position in the take, 0 until n
    private var produced = 0L
    private val fadeStart = n - fadeFrames

    init { require(take.isNotEmpty()) { "empty take" } }

    /** Position (frames into the take) of the next frame [read] will return. */
    val position: Int get() = pos

    /** Frames produced so far (the live stream's input frame counter). */
    val framesProduced: Long get() = produced

    fun read(dst: FloatArray, count: Int = dst.size) {
        for (i in 0 until count) {
            dst[i] = if (pos < fadeStart) take[pos] else {
                val j = pos - fadeStart
                val a = (PI / 2) * (j + 0.5) / fadeFrames
                (take[pos].toDouble() * cos(a) + take[j].toDouble() * sin(a)).toFloat()
            }
            pos++
            if (pos >= n) pos = fadeFrames
            produced++
        }
    }

    companion object {
        const val CROSSFADE_MS = 15
        fun crossfadeFrames(sampleRate: Int): Int = (sampleRate * CROSSFADE_MS / 1000.0).roundToInt()
    }
}
