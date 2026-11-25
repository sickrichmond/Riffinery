package com.riffinery.app.record

import android.annotation.SuppressLint
import android.content.Context
import android.media.AudioFormat
import android.media.AudioManager
import android.media.AudioRecord
import android.media.MediaRecorder
import android.media.audiofx.AutomaticGainControl
import android.media.audiofx.NoiseSuppressor
import android.os.Build
import android.util.Log
import com.riffinery.app.BuildConfig
import com.riffinery.app.audio.ClipDetector
import com.riffinery.app.audio.ClipEvent
import com.riffinery.app.audio.EffectState
import com.riffinery.app.audio.MicSource
import com.riffinery.app.audio.TakeSidecar
import com.riffinery.app.audio.WavFloat32Writer
import com.riffinery.app.audio.peakDbfs
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone

/** Live state the Record screen draws. */
data class RecordingState(
    val recording: Boolean = false,
    val elapsedSeconds: Double = 0.0,
    val levelDbfs: Float = -60f,
    /** First clip of this take that the user hasn't dismissed yet (latched until tapped or a new take). */
    val latchedClip: ClipEvent? = null,
    val clipCount: Int = 0,
    val processingBanner: Boolean = false,
    val error: String? = null,
)

/** A finished take: the WAV, its sidecar JSON and the parsed sidecar. */
data class Take(val wav: File, val sidecarFile: File, val sidecar: TakeSidecar)

/**
 * Records mono float32 at the device's native rate with AudioRecord (Task A2; Oboe is out of scope).
 *
 * Source: UNPROCESSED when AudioManager reports support, otherwise VOICE_RECOGNITION. We then try to
 * switch off AutomaticGainControl and NoiseSuppressor on the session and record what actually happened.
 */
class TakeRecorder(private val context: Context) {
    private val audioManager = context.getSystemService(Context.AUDIO_SERVICE) as AudioManager
    val state = MutableStateFlow(RecordingState())
    val stateFlow: StateFlow<RecordingState> get() = state

    @Volatile private var stopRequested = false
    private var thread: Thread? = null
    private var onFinished: ((Take?) -> Unit)? = null

    val takesDir: File get() = File(context.filesDir, "takes")

    fun unprocessedSupported(): Boolean =
        audioManager.getProperty(AudioManager.PROPERTY_SUPPORT_AUDIO_SOURCE_UNPROCESSED) == "true"

    /** Native rate = the HAL's primary output rate (Android exposes no input equivalent); falls back if AudioRecord rejects it. */
    private fun pickSampleRate(): Pair<Int, String> {
        val native = audioManager.getProperty(AudioManager.PROPERTY_OUTPUT_SAMPLE_RATE)?.toIntOrNull()
        val candidates = listOfNotNull(native?.let { it to "AudioManager.PROPERTY_OUTPUT_SAMPLE_RATE" }) +
            listOf(48000 to "fallback 48000", 44100 to "fallback 44100")
        for ((rate, why) in candidates) {
            if (AudioRecord.getMinBufferSize(rate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_FLOAT) > 0) return rate to why
        }
        return 48000 to "fallback 48000 (unverified)"
    }

    fun clearClipLatch() {
        state.value = state.value.copy(latchedClip = null)
    }

    /**
     * Works out the "This phone may be processing your mic" banner before the take, so Record shows the same layout in
     * Ready and Recording (V5B). Opens the same AudioRecord as a take (not started), tries to switch AGC/NS off,
     * releases everything. The take itself re-checks and the sidecar keeps the take's own value.
     */
    @SuppressLint("MissingPermission") // only called on the Record screen, after RECORD_AUDIO is granted
    fun probeProcessing() {
        if (thread != null) return
        Thread({
            try {
                val (rate, _) = pickSampleRate()
                val unprocessed = unprocessedSupported()
                val source = if (unprocessed) MicSource.UNPROCESSED else MicSource.VOICE_RECOGNITION
                val androidSource = if (unprocessed) MediaRecorder.AudioSource.UNPROCESSED else MediaRecorder.AudioSource.VOICE_RECOGNITION
                val minBuf = AudioRecord.getMinBufferSize(rate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_FLOAT)
                val record = AudioRecord.Builder()
                    .setAudioSource(androidSource)
                    .setAudioFormat(
                        AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_FLOAT)
                            .setSampleRate(rate).setChannelMask(AudioFormat.CHANNEL_IN_MONO).build(),
                    ).setBufferSizeInBytes(maxOf(minBuf, rate / 10 * 4) * 2).build()
                try {
                    if (record.state != AudioRecord.STATE_INITIALIZED) return@Thread
                    val agc = disableAgc(record.audioSessionId)
                    val ns = disableNs(record.audioSessionId)
                    try {
                        val banner = com.riffinery.app.audio.processingBannerNeeded(source, agc.first, ns.first)
                        Log.i(TAG, "probe: source=$source agc=${agc.first} ns=${ns.first} banner=$banner")
                        if (!state.value.recording) state.value = state.value.copy(processingBanner = banner)
                    } finally {
                        agc.second?.release(); ns.second?.release()
                    }
                } finally {
                    record.release()
                }
            } catch (t: Throwable) {
                Log.w(TAG, "probe failed", t)
            }
        }, "riffinery-probe").start()
    }

    @SuppressLint("MissingPermission") // the caller only starts after RECORD_AUDIO is granted
    fun start(onFinished: (Take?) -> Unit) {
        if (thread != null) return
        this.onFinished = onFinished
        stopRequested = false
        // A new take always clears the latch.
        state.value = RecordingState(recording = true, processingBanner = state.value.processingBanner)
        thread = Thread({ runTake() }, "riffinery-record").also { it.start() }
    }

    fun stop() {
        stopRequested = true
    }

    @SuppressLint("MissingPermission")
    private fun runTake() {
        var take: Take? = null
        try {
            val (rate, rateSource) = pickSampleRate()
            val unprocessed = unprocessedSupported()
            val source = if (unprocessed) MicSource.UNPROCESSED else MicSource.VOICE_RECOGNITION
            val androidSource = if (unprocessed) MediaRecorder.AudioSource.UNPROCESSED else MediaRecorder.AudioSource.VOICE_RECOGNITION
            val minBuf = AudioRecord.getMinBufferSize(rate, AudioFormat.CHANNEL_IN_MONO, AudioFormat.ENCODING_PCM_FLOAT)
            val bufBytes = maxOf(minBuf, rate / 10 * 4) * 2
            val record = AudioRecord.Builder()
                .setAudioSource(androidSource)
                .setAudioFormat(
                    AudioFormat.Builder().setEncoding(AudioFormat.ENCODING_PCM_FLOAT)
                        .setSampleRate(rate).setChannelMask(AudioFormat.CHANNEL_IN_MONO).build(),
                ).setBufferSizeInBytes(bufBytes).build()
            check(record.state == AudioRecord.STATE_INITIALIZED) { "AudioRecord failed to initialise" }
            val actualRate = record.sampleRate
            val agc = disableAgc(record.audioSessionId)
            val ns = disableNs(record.audioSessionId)
            Log.i(TAG, "take: device=${Build.MANUFACTURER} ${Build.MODEL} sdk=${Build.VERSION.SDK_INT} rate=$actualRate ($rateSource) " +
                "source=$source unprocessedSupported=$unprocessed agc=${agc.first} ns=${ns.first}")

            val banner = com.riffinery.app.audio.processingBannerNeeded(source, agc.first, ns.first)
            state.value = state.value.copy(processingBanner = banner)

            val stamp = SimpleDateFormat("yyyyMMdd_HHmmss", Locale.ROOT).format(Date())
            val wav = uniqueTakeFile(stamp)
            val detector = ClipDetector(actualRate)
            val buffer = FloatArray(actualRate / 50) // 20 ms
            WavFloat32Writer.create(wav, actualRate).use { writer ->
                record.startRecording()
                try {
                    while (!stopRequested) {
                        val n = record.read(buffer, 0, buffer.size, AudioRecord.READ_BLOCKING)
                        if (n < 0) error("AudioRecord.read returned $n")
                        if (n == 0) continue
                        writer.write(buffer, n)
                        val newClips = detector.process(buffer, n)
                        val s = state.value
                        state.value = s.copy(
                            elapsedSeconds = writer.framesWritten.toDouble() / actualRate,
                            levelDbfs = peakDbfs(buffer, n),
                            latchedClip = s.latchedClip ?: newClips.firstOrNull(),
                            clipCount = s.clipCount + newClips.size,
                        )
                    }
                } finally {
                    record.stop()
                    agc.second?.release(); ns.second?.release()
                    record.release()
                }
            }
            val frames = detector.samplesProcessed
            val iso = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.ROOT).apply { timeZone = TimeZone.getTimeZone("UTC") }.format(Date())
            val sidecar = TakeSidecar(
                takeFile = wav.name, createdUtc = iso,
                appVersion = "${BuildConfig.VERSION_NAME} (${BuildConfig.VERSION_CODE})",
                deviceManufacturer = Build.MANUFACTURER, deviceModel = Build.MODEL,
                androidRelease = Build.VERSION.RELEASE, sdkInt = Build.VERSION.SDK_INT,
                sampleRate = actualRate, sampleRateSource = rateSource,
                unprocessedSupported = unprocessed, audioSourceUsed = source,
                agc = agc.first, noiseSuppressor = ns.first,
                frames = frames, clipEvents = detector.events,
            )
            val json = File(wav.parentFile, wav.nameWithoutExtension + ".json")
            if (!json.createNewFile()) error("sidecar already exists: ${json.name}")
            json.writeText(sidecar.toJson())
            Log.i(TAG, "saved ${wav.name}: ${frames} frames, ${detector.events.size} clip(s)")
            take = Take(wav, json, sidecar)
            state.value = state.value.copy(recording = false)
        } catch (t: Throwable) {
            Log.e(TAG, "recording failed", t)
            state.value = state.value.copy(recording = false, error = t.message ?: t.javaClass.simpleName)
        } finally {
            thread = null
            onFinished?.invoke(take)
        }
    }

    private fun uniqueTakeFile(stamp: String): File {
        takesDir.mkdirs()
        var i = 0
        while (true) {
            val f = File(takesDir, if (i == 0) "take_$stamp.wav" else "take_${stamp}_$i.wav")
            if (!f.exists()) return f
            i++
        }
    }

    private fun disableAgc(session: Int): Pair<EffectState, AutomaticGainControl?> {
        if (!AutomaticGainControl.isAvailable()) return EffectState(false, null) to null
        val fx = runCatching { AutomaticGainControl.create(session) }.getOrNull() ?: return EffectState(true, false) to null
        runCatching { fx.setEnabled(false) }
        return EffectState(true, runCatching { !fx.enabled }.getOrDefault(false)) to fx
    }

    private fun disableNs(session: Int): Pair<EffectState, NoiseSuppressor?> {
        if (!NoiseSuppressor.isAvailable()) return EffectState(false, null) to null
        val fx = runCatching { NoiseSuppressor.create(session) }.getOrNull() ?: return EffectState(true, false) to null
        runCatching { fx.setEnabled(false) }
        return EffectState(true, runCatching { !fx.enabled }.getOrDefault(false)) to fx
    }

    companion object { const val TAG = "RiffineryRecord" }
}
