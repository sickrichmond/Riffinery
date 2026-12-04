package com.riffinery.app

import android.Manifest
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Bundle
import android.provider.Settings
import androidx.activity.ComponentActivity
import androidx.activity.compose.BackHandler
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.compose.setContent
import androidx.activity.SystemBarStyle
import androidx.activity.enableEdgeToEdge
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.collectAsState
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableDoubleStateOf
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.tooling.preview.Preview
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import com.riffinery.app.audio.WavFloat32Reader
import com.riffinery.app.audio.waveformLevels
import com.riffinery.app.live.LivePlayer
import com.riffinery.app.live.TakeLevel
import com.riffinery.app.level.Loudness
import com.riffinery.app.ui.AbUi
import com.riffinery.app.ui.BenchA5Screen
import androidx.compose.material3.OutlinedButton
import com.riffinery.app.ui.ToneCopy
import com.riffinery.app.live.ToneSettings
import com.riffinery.app.record.Take
import com.riffinery.app.record.TakePlayer
import com.riffinery.app.record.TakeRecorder
import com.riffinery.app.record.takeTitle
import com.riffinery.app.ui.MicDeniedCard
import com.riffinery.app.ui.RecordScreen
import com.riffinery.app.ui.ReviewScreen
import com.riffinery.app.ui.ToneScreen
import com.riffinery.app.ui.theme.RiffineryTheme
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.withContext

class MainActivity : ComponentActivity() {
    private lateinit var recorder: TakeRecorder
    private val player = TakePlayer()
    private val livePlayer = LivePlayer()

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        recorder = TakeRecorder(applicationContext)
        // v5 is light only: dark status/navigation icons over the app's own surfaces (drawn edge to edge)
        enableEdgeToEdge(
            statusBarStyle = SystemBarStyle.light(android.graphics.Color.TRANSPARENT, android.graphics.Color.TRANSPARENT),
            navigationBarStyle = SystemBarStyle.light(android.graphics.Color.TRANSPARENT, android.graphics.Color.TRANSPARENT),
        )
        setContent {
            RiffineryTheme {
                Surface(modifier = Modifier.fillMaxSize()) {
                    AppRoot(recorder, player, livePlayer)
                }
            }
        }
    }

    override fun onStop() {
        super.onStop()
        player.stop()
        livePlayer.stop()   // A4c: the app going to the background stops Tone playback
    }
}

private sealed interface Screen {
    data object Home : Screen
    data object Record : Screen
    data object MicDenied : Screen
    data class Review(val take: Take) : Screen
    data class Tone(val take: Take) : Screen
    data object Bench : Screen
}

private const val PREFS = "riffinery"
private const val KEY_HINT_DISMISSED = "tune_hint_dismissed"

@Composable
private fun AppRoot(recorder: TakeRecorder, player: TakePlayer, livePlayer: LivePlayer) {
    val context = LocalContext.current
    val prefs = remember { context.getSharedPreferences(PREFS, Context.MODE_PRIVATE) }
    var screen by remember { mutableStateOf<Screen>(Screen.Home) }
    var hintDismissed by remember { mutableStateOf(prefs.getBoolean(KEY_HINT_DISMISSED, false)) }
    val recState by recorder.stateFlow.collectAsState()

    val permission = rememberLauncherForActivityResult(ActivityResultContracts.RequestPermission()) { granted ->
        screen = if (granted) Screen.Record else Screen.MicDenied
    }
    fun goRecord() {
        val granted = ContextCompat.checkSelfPermission(context, Manifest.permission.RECORD_AUDIO) == PackageManager.PERMISSION_GRANTED
        if (granted) screen = Screen.Record else permission.launch(Manifest.permission.RECORD_AUDIO)
    }

    // Tone settings live for the session only (A4c): kept while the app runs, never saved
    var tone by remember { mutableStateOf(ToneSettings.STARTER) }

    BackHandler(enabled = screen != Screen.Home && !recState.recording) {
        player.stop(); livePlayer.stop()
        screen = (screen as? Screen.Tone)?.let { Screen.Review(it.take) } ?: Screen.Home
    }

    // Review and Record draw their own surfaces to the screen edges; Home and MicDenied (not restyled) keep clear of the system bars
    val inset = Modifier.fillMaxSize().windowInsetsPadding(WindowInsets.safeDrawing)
    when (val s = screen) {
        Screen.Home -> Box(inset) { HomeScreen(
            AppInfo.versionLabel(BuildConfig.VERSION_NAME, BuildConfig.VERSION_CODE),
            onRecord = ::goRecord,
            onBench = if (BuildConfig.SHOW_DROPOUTS) ({ screen = Screen.Bench }) else null,
        ) }
        Screen.Bench -> Box(inset) { BenchA5Screen(livePlayer, onBack = { screen = Screen.Home }) }
        Screen.MicDenied -> Box(inset) { MicDeniedCard(
            onOpenSettings = {
                context.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.fromParts("package", context.packageName, null)))
            },
            onBack = { screen = Screen.Home },
        ) }
        // Record (v5) draws its own surfaces edge to edge like Review; back = system back (disabled while recording)
        Screen.Record -> {
            // banner decided before the take, so Ready and Recording share one layout
            LaunchedEffect(Unit) { recorder.probeProcessing() }
            RecordScreen(
                state = recState,
                showHint = !hintDismissed,
                onDismissHint = { hintDismissed = true; prefs.edit().putBoolean(KEY_HINT_DISMISSED, true).apply() },
                onStart = { recorder.start { take -> if (take != null) screen = Screen.Review(take) } },
                onStop = { recorder.stop() },
            )
        }
        // back from Review: system back (BackHandler above); the v5 Review has no on-screen back control
        is Screen.Review -> ReviewRoute(s.take, player, onReRecord = { player.stop(); screen = Screen.Record },
            onApplyTone = { player.stop(); screen = Screen.Tone(s.take) })
        is Screen.Tone -> ToneRoute(s.take, livePlayer, tone, onSettings = { tone = it }, onClose = { livePlayer.stop(); screen = Screen.Review(s.take) })
    }
}

@Composable
private fun ReviewRoute(take: Take, player: TakePlayer, onReRecord: () -> Unit, onApplyTone: () -> Unit) {
    var samples by remember(take) { mutableStateOf<FloatArray?>(null) }
    var levels by remember(take) { mutableStateOf(FloatArray(0)) }
    var playing by remember(take) { mutableStateOf(false) }
    var position by remember(take) { mutableDoubleStateOf(0.0) }
    var warningDismissed by remember(take) { mutableStateOf(false) }
    LaunchedEffect(take) {
        val data = withContext(Dispatchers.IO) { WavFloat32Reader.read(take.wav) }
        samples = data.samples
        levels = withContext(Dispatchers.Default) { waveformLevels(data.samples, 96) }   // 96 bars, 48 dB log scale
    }
    ReviewScreen(
        title = takeTitle(take.wav.name),
        durationSeconds = take.sidecar.durationSeconds,
        levels = levels,
        clips = take.sidecar.clipEvents,
        playing = playing,
        positionSeconds = position,
        processingBanner = take.sidecar.processingBannerShown,
        clipWarningDismissed = warningDismissed,
        onPlayToggle = {
            val data = samples
            if (playing) player.stop()
            else if (data != null) {
                playing = true
                player.play(data, take.sidecar.sampleRate, onProgress = { position = it }, onDone = { playing = false })
            }
        },
        onUseAnyway = { warningDismissed = true },
        onReRecord = onReRecord,
        onApplyTone = onApplyTone,
    )
}

/**
 * A4c Tone: live preview of the take through the chain. Every settings change publishes an immutable
 * ChainParams snapshot; the audio thread picks it up at the next block. Play always starts at the take's
 * start with fresh state; leaving the screen (or the app going to the background) stops playback.
 *
 * A5 Step 3: at load the whole take gets one BS.1770 pass ([TakeLevel.measure]) that levels it to -18 LUFS
 * (clamped at +24 dB; above that the "too quiet" line shows, the take is never rejected). The live player
 * runs in A/B mode with the running level match; the Original/Toned switch never restarts playback.
 */
@Composable
private fun ToneRoute(take: Take, live: LivePlayer, settings: ToneSettings, onSettings: (ToneSettings) -> Unit, onClose: () -> Unit) {
    var samples by remember(take) { mutableStateOf<FloatArray?>(null) }
    var level by remember(take) { mutableStateOf<TakeLevel?>(null) }
    var stats by remember(take) { mutableStateOf<LivePlayer.Stats?>(null) }
    var toned by remember(take) { mutableStateOf(live.isToned) }
    LaunchedEffect(take) {
        val x = withContext(Dispatchers.IO) { WavFloat32Reader.read(take.wav).samples }
        level = withContext(Dispatchers.Default) { TakeLevel.measure(x, take.sidecar.sampleRate) }
        samples = x
    }
    LaunchedEffect(settings) { live.publish(settings.toParams()) }
    DisposableEffect(take) { onDispose { live.stop() } }
    val rate = take.sidecar.sampleRate
    val st = stats
    val lv = level
    val playing = st?.playing == true
    val abState = st?.ab
    val tag = ToneCopy.tag(takeSilent = lv?.silent == true, locked = abState?.locked == true)
    val split = abState?.let { Loudness.abGains(it.targetDb) }
    ToneScreen(
        settings = settings,
        playing = playing,
        positionSeconds = (st?.positionFrames ?: 0) / rate.toDouble(),
        durationSeconds = take.sidecar.durationSeconds,
        dropouts = if (BuildConfig.SHOW_DROPOUTS && st != null)
            "Dropouts: ${st.underruns} underruns · ${st.lateBlocks} late blocks / ${st.blocks} · p99 ${"%.1f".format(st.p99Usage * 100)}%" +
                (lv?.let { " · levelling ${it.loadMs} ms, ${"%+.1f".format(it.gainDb)} dB" } ?: "")
        else null,
        ab = AbUi(
            tonedSelected = toned,
            tag = tag,
            note = if (tag == ToneCopy.Tag.MATCHED && split != null) ToneCopy.levelNote(split.first, split.second) else null,
            tooQuiet = lv?.tooQuiet == true,
            onSelect = { toned = it; live.setToned(it) },
        ),
        onSettings = onSettings,
        onReset = { onSettings(ToneSettings.STARTER) },
        onClose = onClose,
        onPlayToggle = {
            val data = samples
            if (playing) live.stop()
            else if (data != null) live.play(data, rate, inputGain = lv?.gainLinear ?: 1f) { s -> stats = s }
        },
    )
}

@Composable
fun HomeScreen(versionLabel: String, modifier: Modifier = Modifier, onRecord: () -> Unit = {}, onBench: (() -> Unit)? = null) {
    Column(
        modifier = modifier.fillMaxSize().padding(24.dp),
        verticalArrangement = Arrangement.Center,
        horizontalAlignment = Alignment.CenterHorizontally,
    ) {
        Text(AppInfo.APP_NAME, style = MaterialTheme.typography.headlineLarge)
        Text(versionLabel, style = MaterialTheme.typography.bodyMedium)
        Spacer(Modifier.height(24.dp))
        Button(onClick = onRecord) { Text("Record a take") }
        // non-release builds only (BuildConfig.SHOW_DROPOUTS): the A5 Step 3 device bench
        if (onBench != null) { Spacer(Modifier.height(12.dp)); OutlinedButton(onClick = onBench) { Text("A5 bench") } }
    }
}

@Preview(showBackground = true)
@Composable
private fun HomeScreenPreview() {
    RiffineryTheme { HomeScreen("Version 0.0.2-a2 (2)") }
}
