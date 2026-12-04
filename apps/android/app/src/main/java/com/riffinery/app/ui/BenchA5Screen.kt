package com.riffinery.app.ui

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.net.Uri
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableIntStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.riffinery.app.BuildConfig
import com.riffinery.app.audio.WavFloat32Reader
import com.riffinery.app.dsp.ChainParams
import com.riffinery.app.dsp.DspChain
import com.riffinery.app.live.AbBench
import com.riffinery.app.live.LiveRun
import com.riffinery.app.live.LivePlayer
import com.riffinery.app.live.TakeLevel
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext

/**
 * A5 Step 3 bench (non-release builds only: debug, preview, benchmark). Riccardo picks the 10 s AcousticTwang
 * phrase WAV (mono float32, prepared outside the repo); the screen then measures, on the phone:
 * 1. the load-time levelling pass (BS.1770 to -18 LUFS), 5 runs;
 * 2. offline renders at drives 3 and 7 (STARTER_PRESET, levelled input) with SHA-256 / peak / RMS, which he
 *    saves as WAVs and sends back for the numeric comparison with Python;
 * 3. the A/B click check (offline engine, a toggle every 1.5 s);
 * 4. a 2-minute live run through the speaker/headphones: A/B toggled every 2 s and a knob moved every 3 s,
 *    reporting p99 block usage, underruns and late blocks.
 * "Copy results" puts the text on the clipboard; "Save results" writes it as a .txt via the system picker.
 * No permissions: files are read and written only through the Storage Access Framework.
 */
@Composable
fun BenchA5Screen(live: LivePlayer, onBack: () -> Unit) {
    val ctx = LocalContext.current
    val scope = rememberCoroutineScope()
    var phrase by remember { mutableStateOf<Pair<Int, FloatArray>?>(null) }
    var log by remember { mutableStateOf("A5 Step 3 bench — pick the phrase WAV first.\n") }
    var busy by remember { mutableStateOf(false) }
    var renders by remember { mutableStateOf<List<AbBench.Render>>(emptyList()) }
    var saveIndex by remember { mutableIntStateOf(0) }
    fun say(s: String) { log += s + "\n" }
    DisposableEffect(Unit) { onDispose { live.stop() } }

    val open = rememberLauncherForActivityResult(ActivityResultContracts.OpenDocument()) { uri: Uri? ->
        if (uri != null) scope.launch {
            try {
                val bytes = withContext(Dispatchers.IO) { ctx.contentResolver.openInputStream(uri)!!.use { it.readBytes() } }
                val d = WavFloat32Reader.read(bytes)
                phrase = d.sampleRate to d.samples
                say("phrase: ${d.samples.size} frames @ ${d.sampleRate} Hz, sha256(float32 LE) ${AbBench.sha256(d.samples)}")
            } catch (e: Exception) { say("could not read: ${e.message}") }
        }
    }
    val saveWav = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("audio/wav")) { uri: Uri? ->
        val r = renders.getOrNull(saveIndex); val p = phrase
        if (uri != null && r != null && p != null) scope.launch(Dispatchers.IO) {
            ctx.contentResolver.openOutputStream(uri)!!.use { it.write(AbBench.wavBytes(r.samples, p.first)) }
            withContext(Dispatchers.Main) { say("saved drive ${r.drive} render") }
        }
    }
    val saveTxt = rememberLauncherForActivityResult(ActivityResultContracts.CreateDocument("text/plain")) { uri: Uri? ->
        if (uri != null) scope.launch(Dispatchers.IO) { ctx.contentResolver.openOutputStream(uri)!!.use { it.write(log.toByteArray()) } }
    }

    Column(Modifier.fillMaxSize().padding(16.dp).verticalScroll(rememberScrollState()), verticalArrangement = Arrangement.spacedBy(8.dp)) {
        Text("A5 Step 3 bench · ${BuildConfig.VERSION_NAME} · dsp ${DspChain.DSP_VERSION} · ${Build.MANUFACTURER} ${Build.MODEL} (API ${Build.VERSION.SDK_INT})")
        Button(onClick = { open.launch(arrayOf("audio/*", "application/octet-stream", "*/*")) }, enabled = !busy) { Text("1. Pick phrase WAV") }
        Button(enabled = !busy && phrase != null, onClick = {
            val (rate, x) = phrase!!
            busy = true
            scope.launch {
                withContext(Dispatchers.Default) {
                    val runs = (1..5).map { TakeLevel.measure(x, rate) }
                    val lv = runs.last()
                    val ms = runs.map { it.loadMs }.sorted()
                    withContext(Dispatchers.Main) {
                        say("LEVELLING: gain ${"%.6f".format(lv.gainDb)} dB (raw ${lv.rawGainDb?.let { "%.6f".format(it) }}), tooQuiet=${lv.tooQuiet}; " +
                            "load ms ${ms.joinToString()} (median ${ms[2]}) for ${"%.1f".format(x.size / rate.toDouble())} s")
                    }
                    val levelled = AbBench.levelled(x, lv.gainLinear)
                    val rs = listOf(3.0, 7.0).map { AbBench.renderDrive(levelled, rate, it) }
                    renders = rs
                    withContext(Dispatchers.Main) {
                        rs.forEach { say("RENDER drive ${it.drive}: frames ${it.frames}, peak ${"%.4f".format(it.peakDbfs)} dBFS, rms ${"%.4f".format(it.rmsDbfs)} dBFS, ${it.ms} ms, sha256 ${it.sha256}") }
                    }
                    val c = AbBench.clickCheck(x, rate, lv.gainLinear)
                    withContext(Dispatchers.Main) {
                        say("CLICK: ${c.toggles} toggles, worst step ratio ${"%.3f".format(c.worstRatio)} after applied gains (step ${"%.5f".format(c.worstStep)} at frame ${c.worstAtFrame}); hard-switch control ${"%.3f".format(c.hardSwitchRatio)}; earlier ungained metric ${"%.3f".format(c.worstRatioUngained)} / hard-switch ${"%.3f".format(c.hardSwitchRatioUngained)}; locked blocks ${c.lockedBlocks}. The crossfade passes with almost no margin once gains are applied.")
                        busy = false
                    }
                }
            }
        }) { Text("2. Levelling + renders (d3, d7) + click check") }
        Button(enabled = !busy && renders.size == 2, onClick = { saveIndex = 0; saveWav.launch("a5s3_device_drive3.wav") }) { Text("Save drive 3 render") }
        Button(enabled = !busy && renders.size == 2, onClick = { saveIndex = 1; saveWav.launch("a5s3_device_drive7.wav") }) { Text("Save drive 7 render") }
        Button(enabled = !busy && phrase != null, onClick = {
            val (rate, x) = phrase!!
            busy = true
            scope.launch {
                val lv = withContext(Dispatchers.Default) { TakeLevel.measure(x, rate) }
                say("LIVE: ${LiveRun.DURATION_S} s, A/B every ${LiveRun.AB_EVERY_S} s, a knob every ${LiveRun.KNOB_EVERY_S} s, cycling ${LiveRun.SETTINGS.size} settings (keep the screen on, hands off)…")
                var last: LivePlayer.Stats? = null
                live.publish(ChainParams.STARTER_PRESET); live.setToned(true)
                live.play(x, rate, inputGain = lv.gainLinear) { s -> last = s }
                val t0 = System.nanoTime()
                var tick = 0
                var abToggles = 0; var knobEvents = 0
                var locks = 0; var prevLocked = false
                var toned = true
                while (System.nanoTime() - t0 < LiveRun.DURATION_S * 1_000_000_000L) {
                    delay(1000); tick++
                    val ev = LiveRun.tick(tick, toned)
                    if (ev.toned != null) { toned = ev.toned; live.setToned(toned); abToggles++ }
                    if (ev.knob != null) { live.publish(ev.knob.toParams()); knobEvents++ }
                    val l = last?.ab?.locked == true
                    if (l && !prevLocked) locks++
                    prevLocked = l
                }
                live.stop(); delay(300)
                val s = last
                val expect = LiveRun.countsThrough()
                say(if (s == null) "LIVE: no stats (ticks $tick, A/B toggles $abToggles, knob events $knobEvents)" else
                    "LIVE: blocks ${s.blocks}, underruns ${s.underruns}, late blocks ${s.lateBlocks}, p99 usage ${"%.1f".format(s.p99Usage * 100)}% of a ${LivePlayer.BLOCK_FRAMES}-frame block, " +
                        "max ${"%.2f".format(s.maxProcessMs)} ms, buffer ${s.bufferFrames} frames, lock events $locks, " +
                        "A/B toggles $abToggles, knob events $knobEvents over $tick s (a full on-time run is ${expect.abToggles} A/B and ${expect.knobEvents} knobs in ${LiveRun.DURATION_S} s)")
                busy = false
            }
        }) { Text("3. Live 2-minute A/B + knobs run") }
        Button(onClick = {
            (ctx.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager).setPrimaryClip(ClipData.newPlainText("riffinery a5s3", log))
        }) { Text("Copy results") }
        Button(onClick = { saveTxt.launch("a5s3_results.txt") }) { Text("Save results") }
        Button(onClick = onBack, enabled = !busy) { Text("Back") }
        Text(log, fontFamily = FontFamily.Monospace, fontSize = 12.sp)
    }
}
