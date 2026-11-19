package com.riffinery.app.record

import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack

/** Plays the untouched take as-is (float32, its own rate, no processing, no level change). */
class TakePlayer {
    @Volatile private var stopRequested = false
    private var thread: Thread? = null

    val playing: Boolean get() = thread != null

    fun play(samples: FloatArray, sampleRate: Int, onProgress: (Double) -> Unit, onDone: () -> Unit) {
        stop()
        stopRequested = false
        thread = Thread({
            val minBuf = AudioTrack.getMinBufferSize(sampleRate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_FLOAT)
            val track = AudioTrack.Builder()
                .setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build())
                .setAudioFormat(AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_FLOAT).setSampleRate(sampleRate).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
                .setBufferSizeInBytes(maxOf(minBuf, sampleRate / 10 * 4))
                .setTransferMode(AudioTrack.MODE_STREAM).build()
            try {
                track.play()
                var pos = 0
                val chunk = sampleRate / 20
                while (!stopRequested && pos < samples.size) {
                    val n = minOf(chunk, samples.size - pos)
                    val w = track.write(samples, pos, n, AudioTrack.WRITE_BLOCKING)
                    if (w <= 0) break
                    pos += w
                    onProgress(pos.toDouble() / sampleRate)
                }
                if (!stopRequested) Thread.sleep(150)
                track.stop()
            } catch (_: InterruptedException) {
            } finally {
                track.release()
                thread = null
                onDone()
            }
        }, "riffinery-play").also { it.start() }
    }

    fun stop() {
        stopRequested = true
        thread?.join(500)
    }
}
