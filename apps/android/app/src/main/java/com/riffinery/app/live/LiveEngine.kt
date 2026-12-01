package com.riffinery.app.live

import com.riffinery.app.dsp.ChainParams
import com.riffinery.app.dsp.LiveChain

/** Where processed blocks go: AudioTrack on a device, a capture buffer in JVM tests. */
interface AudioSink {
    /** Writes a whole block (blocking until it is queued). Returns false if the sink is closed. */
    fun write(block: FloatArray): Boolean
    /** Underruns reported by the output (AudioTrack.getUnderrunCount), 0 if unknown. */
    val underruns: Int get() = 0
}

/**
 * One live playback session (pure Kotlin, so JVM tests drive the exact path the app uses): a fresh
 * [LoopSource] from the take's start, a fresh [LiveChain], a settings provider read exactly once per
 * block, and a sink. [step] = read snapshot -> read input block -> process -> write.
 *
 * A block is counted late when its processing took longer than its own playback time.
 */
class LiveEngine(
    take: FloatArray,
    val sampleRate: Int,
    val blockFrames: Int,
    private val settings: () -> ChainParams,
    private val sink: AudioSink,
    private val clock: () -> Long = System::nanoTime,
) {
    val source = LoopSource(take, sampleRate)
    val chain = LiveChain(sampleRate)
    private val inBuf = FloatArray(blockFrames)
    private val outBuf = FloatArray(blockFrames)
    private val blockNanos = blockFrames * 1_000_000_000L / sampleRate

    var blocks = 0L; private set
    var lateBlocks = 0L; private set
    var maxProcessNanos = 0L; private set

    /** Take position (seconds) of the newest frame written to the sink, i.e. input position minus the 86-frame latency. */
    val outputPositionFrames: Int
        get() {
            val p = source.position - LiveChain.LATENCY
            return if (source.framesProduced <= LiveChain.LATENCY) 0 else if (p >= 0) p else p + (take0Size - source.fadeFrames)
        }
    private val take0Size = take.size

    /** Processes and writes one block. Returns false when the sink is closed. */
    fun step(): Boolean {
        val p = settings()             // the only read of the shared snapshot for this block
        source.read(inBuf)
        val t0 = clock()
        chain.process(inBuf, p, outBuf)
        val dt = clock() - t0
        if (dt > blockNanos) lateBlocks++
        if (dt > maxProcessNanos) maxProcessNanos = dt
        blocks++
        return sink.write(outBuf)   // the sink must copy or consume outBuf before returning (it is reused)
    }
}
