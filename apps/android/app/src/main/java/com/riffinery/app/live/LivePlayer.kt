package com.riffinery.app.live

import android.media.AudioAttributes
import android.media.AudioFormat
import android.media.AudioTrack
import android.os.Process
import com.riffinery.app.dsp.ChainParams
import java.util.concurrent.atomic.AtomicReference

/**
 * Live Tone preview: AudioTrack float stream (no Oboe/NDK), processing on the playback thread, block by
 * block, through [LiveEngine] / LiveChain. The UI calls [publish] with an immutable [ChainParams]; the audio
 * thread reads it once per block. Each [play] starts a new session at the take's start with fresh state.
 *
 * Buffering: [BLOCK_FRAMES] = 1024 frames per block and an AudioTrack buffer of [QUEUE_BLOCKS] = 3 blocks
 * (or the device minimum if that is larger; the real size is reported in [stats]).
 *
 * A5 Step 3: [play] takes the load-time levelling gain and runs the engine in A/B mode (running level match,
 * Original = the levelled input delayed 86 frames); [setToned] flips Original/Toned without restarting.
 * [Stats.p99Usage] is the 99th percentile of per-block processing time / block duration.
 */
class LivePlayer {
    data class Stats(val playing: Boolean, val positionFrames: Int, val underruns: Int, val lateBlocks: Long, val blocks: Long,
                     val bufferFrames: Int, val maxProcessMs: Double, val p99Usage: Double = 0.0, val ab: AbState? = null)

    private val params = AtomicReference(ToneSettings.STARTER.toParams())
    @Volatile private var stopRequested = false
    @Volatile private var thread: Thread? = null
    @Volatile var stats = Stats(false, 0, 0, 0, 0, 0, 0.0); private set

    private val toned = java.util.concurrent.atomic.AtomicBoolean(true)

    fun publish(p: ChainParams) = params.set(p)
    fun setToned(on: Boolean) = toned.set(on)
    val isToned: Boolean get() = toned.get()

    fun play(take: FloatArray, sampleRate: Int, inputGain: Float = 1f, abMatch: Boolean = true, onStats: (Stats) -> Unit) {
        stop()
        stopRequested = false
        thread = Thread({
            Process.setThreadPriority(Process.THREAD_PRIORITY_AUDIO)
            val minBuf = AudioTrack.getMinBufferSize(sampleRate, AudioFormat.CHANNEL_OUT_MONO, AudioFormat.ENCODING_PCM_FLOAT)
            val track = AudioTrack.Builder()
                .setAudioAttributes(AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_MEDIA).setContentType(AudioAttributes.CONTENT_TYPE_MUSIC).build())
                .setAudioFormat(AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_FLOAT).setSampleRate(sampleRate).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
                .setBufferSizeInBytes(maxOf(minBuf, QUEUE_BLOCKS * BLOCK_FRAMES * 4))
                .setTransferMode(AudioTrack.MODE_STREAM).build()
            val sink = object : AudioSink {
                override fun write(block: FloatArray): Boolean =
                    !stopRequested && track.write(block, 0, block.size, AudioTrack.WRITE_BLOCKING) == block.size
                override val underruns: Int get() = track.underrunCount
            }
            val engine = LiveEngine(take, sampleRate, BLOCK_FRAMES, { params.get() }, sink,
                inputGain = inputGain, abMatch = abMatch, tonedSelected = { toned.get() })
            try {
                // prime the queue before starting so the first blocks are not counted as underruns
                repeat(QUEUE_BLOCKS) { if (!stopRequested) engine.step() }
                track.play()
                var last = 0L
                while (!stopRequested && engine.step()) {
                    val now = System.nanoTime()
                    if (now - last > 100_000_000L) {
                        last = now
                        stats = Stats(true, engine.outputPositionFrames, sink.underruns, engine.lateBlocks, engine.blocks,
                            track.bufferSizeInFrames, engine.maxProcessNanos / 1e6, engine.usagePercentile(0.99), engine.abState)
                        onStats(stats)
                    }
                }
                track.pause(); track.flush(); track.stop()
            } catch (_: IllegalStateException) {
            } finally {
                stats = stats.copy(playing = false, underruns = runCatching { track.underrunCount }.getOrDefault(stats.underruns),
                    lateBlocks = engine.lateBlocks, blocks = engine.blocks, p99Usage = engine.usagePercentile(0.99))
                track.release()
                thread = null
                onStats(stats)
            }
        }, "riffinery-live").also { it.start() }
    }

    fun stop() {
        stopRequested = true
        thread?.join(1000)
    }

    companion object {
        const val BLOCK_FRAMES = 1024
        const val QUEUE_BLOCKS = 3
    }
}
