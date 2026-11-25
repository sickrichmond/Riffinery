package com.riffinery.app.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.BoxWithConstraints
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.ExperimentalLayoutApi
import androidx.compose.foundation.layout.FlowRow
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.safeDrawing
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.drawscope.DrawScope
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.layout.Layout
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.riffinery.app.audio.METER_SEGMENTS
import com.riffinery.app.audio.MeterSegmentLook
import com.riffinery.app.audio.formatMinSec
import com.riffinery.app.audio.meterLevelDescription
import com.riffinery.app.audio.meterSegmentLook
import com.riffinery.app.record.RecordingState
import com.riffinery.app.ui.theme.V5
import com.riffinery.app.ui.theme.V5Type

/** Meter scale labels (dBFS, fraction of the ladder width). -48 and -6 drop out at large font scales (mockup fs2). */
private val SCALE = listOf(-60 to 0f, -48 to 0.2f, -36 to 0.4f, -24 to 0.6f, -12 to 0.8f, -6 to 0.9f, 0 to 1f)

/** Alpha of the unlit hot hatch: low, so an unlit too-loud segment reads as "zone marked, not lit" (PM, 25 Nov). */
const val HOT_UNLIT_HATCH_ALPHA = 0.35f

/**
 * v5 Record (design/v5/mockups-v5-record*.png @ 9dd8553). Ready: LED off "Ready", 0:00, idle meter, tune-up hint,
 * footswitch "Record". Recording: LED on, live meter from the 20 ms buffer peak (never latched). On a clip latch: a
 * 4 dp record-red rim around the display housing and a filled record-red "Clipped at m:ss" badge, both until Stop;
 * TalkBack announces the latch once through [announce].
 */
@Composable
fun RecordScreen(
    state: RecordingState,
    showHint: Boolean,
    onDismissHint: () -> Unit,
    onStart: () -> Unit,
    onStop: () -> Unit,
    announce: ((String) -> Unit)? = null,
) {
    val view = LocalView.current
    val say by rememberUpdatedState(announce ?: { text: String -> @Suppress("DEPRECATION") view.announceForAccessibility(text) })
    val latched = state.latchedClip?.takeIf { state.recording }
    // keyed on the clip itself: one announcement per latch, not per recomposition or meter update
    LaunchedEffect(latched) { if (latched != null) say("Clipped at ${formatMinSec(latched.seconds)}") }

    BoxWithConstraints(Modifier.fillMaxSize().background(V5.surface).windowInsetsPadding(WindowInsets.safeDrawing)) {
        val viewport = maxHeight
        Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).heightIn(min = viewport)) {
            if (state.processingBanner) ProcessingLabel()
            Row(
                Modifier.fillMaxWidth().padding(start = 16.dp, end = 16.dp, top = 12.dp, bottom = 8.dp),
                horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.CenterVertically,
            ) {
                Text("NEW TAKE", style = V5Type.caps(), color = V5.onSurfaceVariant, modifier = Modifier.semantics { heading() })
                Text("RIFFINERY · R-1", style = V5Type.caps(weight = FontWeight.SemiBold), color = V5.onSurfaceVariant)
            }
            Display(state, latched?.let { formatMinSec(it.seconds) })
            if (showHint && !state.recording) TuneHint(onDismissHint)
            state.error?.let {
                Text("Recording failed: $it", style = V5Type.body(13.sp, FontWeight.SemiBold), color = V5.record,
                    modifier = Modifier.padding(horizontal = 16.dp, vertical = 8.dp))
            }
            Spacer(Modifier.weight(1f))
            Row(
                Modifier.fillMaxWidth().padding(start = 16.dp, end = 24.dp, top = 12.dp, bottom = 18.dp),
                horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.Bottom,
            ) {
                Column(Modifier.weight(1f).padding(end = 12.dp).clearAndSetSemantics { }) {
                    Text("FOOTSWITCH", style = V5Type.caps(), color = V5.onSurfaceVariant)
                    Spacer(Modifier.height(2.dp))
                    Text(if (state.recording) "Stop" else "Record", style = V5Type.big(44.sp, letterSpacing = (-0.5).sp), color = V5.onSurface)
                }
                val label = if (state.recording) "Stop recording" else "Start recording"
                Footswitch(112.dp, V5.record, ringGap = 6.dp, ring = 2.dp,
                    Modifier.clickable(onClickLabel = label, role = Role.Button, onClick = if (state.recording) onStop else onStart)
                        .semantics { contentDescription = label }) {
                    Box(Modifier.size(34.dp).background(V5.onRecord, if (state.recording) androidx.compose.ui.graphics.RectangleShape else CircleShape))
                }
            }
        }
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun Display(state: RecordingState, clipStamp: String?) {
    // latch: the 4 dp rim sits in a 4 dp margin around the housing (mockup .disp.latched: margin 4px + 4px ring)
    val housing = if (clipStamp != null) Modifier.padding(4.dp).border(4.dp, V5.record).padding(4.dp) else Modifier
    Column(Modifier.fillMaxWidth().then(housing).background(V5.display).padding(start = 16.dp, end = 16.dp, top = 14.dp, bottom = 14.dp)) {
        FlowRow(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Row(Modifier.align(Alignment.CenterVertically).semantics(mergeDescendants = true) { }, verticalAlignment = Alignment.CenterVertically,
                horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Box(Modifier.size(10.dp).background(if (state.recording) V5.led else V5.ledOff, CircleShape))
                Text(if (state.recording) "RECORDING" else "READY",
                    style = V5Type.body(13.sp, FontWeight.ExtraBold, 1f).copy(letterSpacing = 1.4.sp),
                    color = if (state.recording) V5.led else V5.onDisplayVariant)
            }
            if (clipStamp != null) ClipBadge(clipStamp)
        }
        // DSEG7 timer: a display, so its size is fixed in dp via Density.toSp (non-linear font scaling on API 34+)
        val fontScale = LocalDensity.current.fontScale
        val timerStyle = with(LocalDensity.current) { V5Type.seg(104.dp.toSp()).copy(letterSpacing = 2.dp.toSp()) }
        val time = formatMinSec(state.elapsedSeconds)
        Seg7Text(time, timerStyle, V5.onDisplay,
            Modifier.padding(top = 10.dp, bottom = 4.dp).semantics { contentDescription = "Time $time" })
        Row(Modifier.fillMaxWidth().padding(top = 10.dp).clearAndSetSemantics { }, horizontalArrangement = Arrangement.SpaceBetween) {
            Text("Input level", style = V5Type.body(12.sp, FontWeight.Bold, 1.2f).copy(letterSpacing = 0.6.sp), color = V5.onDisplay)
            Text("too loud zone", style = V5Type.body(12.sp, FontWeight.Bold, 1.2f).copy(letterSpacing = 0.6.sp), color = V5.onDisplayVariant)
        }
        MeterLadder(state.levelDbfs, state.recording)
        MeterScale(hideMinor = fontScale >= 1.5f)
    }
}

/** Filled record-red badge, white text, no LED (9dd8553: the LED is only 1.94:1 on the fill). Not interactive. */
@Composable
private fun ClipBadge(stamp: String) {
    Box(
        Modifier.heightIn(min = 48.dp).background(V5.record).padding(horizontal = 12.dp)
            .semantics(mergeDescendants = true) { contentDescription = "Clipped at $stamp" },
        contentAlignment = Alignment.Center,
    ) {
        Text("Clipped at $stamp", style = V5Type.body(13.sp, FontWeight.Bold, 1f), color = V5.onRecord)
    }
}

/**
 * 40 x 1.5 dB segments, -60..0 dBFS, from the live level ([meterSegmentLook]). Safe: green lit / track unlit.
 * Too-loud (38, 39): lit = solid meterHot with thin track hatch (the non-colour cue kept); unlit = track with a
 * low-alpha meterHot hatch, so lit and unlit hot segments are clearly apart.
 */
@Composable
fun MeterLadder(levelDbfs: Float, recording: Boolean) {
    val desc = meterLevelDescription(levelDbfs, recording)
    Canvas(Modifier.fillMaxWidth().padding(top = 6.dp).height(72.dp).semantics { contentDescription = desc }) {
        val gap = 2.dp.toPx()
        val w = (size.width - gap * (METER_SEGMENTS - 1)) / METER_SEGMENTS
        for (k in 0 until METER_SEGMENTS) {
            val x = k * (w + gap)
            val look = if (recording) meterSegmentLook(levelDbfs, k) else meterSegmentLook(-60f, k)
            when (look) {
                MeterSegmentLook.SafeLit -> drawRect(V5.meterSafe, Offset(x, 0f), Size(w, size.height))
                MeterSegmentLook.SafeUnlit -> drawRect(V5.meterTrack, Offset(x, 0f), Size(w, size.height))
                MeterSegmentLook.HotLit -> {
                    drawRect(V5.meterHot, Offset(x, 0f), Size(w, size.height))
                    hatch(x, w, V5.meterTrack, 1.dp.toPx(), 1f)
                }
                MeterSegmentLook.HotUnlit -> {
                    drawRect(V5.meterTrack, Offset(x, 0f), Size(w, size.height))
                    hatch(x, w, V5.meterHot, 2.dp.toPx(), HOT_UNLIT_HATCH_ALPHA)
                }
            }
        }
    }
}

/** Diagonal stripes ("/"), 6 dp period measured across the stripe, clipped to one segment. */
private fun DrawScope.hatch(x: Float, w: Float, color: androidx.compose.ui.graphics.Color, stroke: Float, alpha: Float) {
    val step = 6.dp.toPx() * 1.41421356f
    clipRect(left = x, top = 0f, right = x + w, bottom = size.height) {
        var sx = x - size.height
        while (sx < x + w + step) {
            drawLine(color, Offset(sx, size.height), Offset(sx + size.height, 0f), strokeWidth = stroke, alpha = alpha)
            sx += step
        }
    }
}

@Composable
private fun MeterScale(hideMinor: Boolean) {
    val marks = SCALE.filter { !hideMinor || (it.first != -48 && it.first != -6) }
    Layout(
        content = {
            marks.forEach { (db, _) ->
                Text(if (db == 0) "0" else "\u2212${-db}", style = V5Type.body(11.sp, FontWeight.SemiBold, 1f), color = V5.onDisplayVariant)
            }
        },
        modifier = Modifier.fillMaxWidth().padding(start = 4.dp, end = 6.dp, top = 5.dp).clearAndSetSemantics { },
    ) { measurables, constraints ->
        val ps = measurables.map { it.measure(constraints.copy(minWidth = 0)) }
        val h = ps.maxOfOrNull { it.height } ?: 0
        layout(constraints.maxWidth, h) {
            ps.forEachIndexed { i, p ->
                val cx = (marks[i].second * constraints.maxWidth).toInt()
                val x = when (i) { 0 -> cx; ps.lastIndex -> cx - p.width; else -> cx - p.width / 2 }
                p.place(x, 0)
            }
        }
    }
}

/** Tune-up hint, ready state only (V5B amendment 21:40): fork icon, text, 48 dp dismiss. */
@Composable
fun TuneHint(onDismiss: () -> Unit) {
    Row(
        Modifier.fillMaxWidth().heightIn(min = 52.dp).drawBottomRule().padding(start = 16.dp, end = 4.dp, top = 6.dp, bottom = 6.dp),
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        V5IconView(V5Icon.Fork, 18.dp, V5.onSurface)
        Text("Tune up first, drive exaggerates sour notes", style = V5Type.body(13.sp, FontWeight.SemiBold, 1.3f),
            color = V5.onSurface, modifier = Modifier.weight(1f))
        Box(Modifier.size(48.dp).clickable(onClickLabel = "Dismiss hint", role = Role.Button, onClick = onDismiss)
            .semantics { contentDescription = "Dismiss hint" }, contentAlignment = Alignment.Center) {
            V5IconView(V5Icon.Close, 18.dp, V5.onSurface)
        }
    }
}

private fun Modifier.drawBottomRule() = drawBehind {
    val sw = 1.5.dp.toPx()
    drawRect(V5.onSurface, Offset(0f, size.height - sw), Size(size.width, sw))
}

@Composable
fun MicDeniedCard(onOpenSettings: () -> Unit, onBack: () -> Unit) {
    Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = onBack) { Text("←") }
            Text("New take", style = MaterialTheme.typography.titleLarge)
        }
        Card(Modifier.fillMaxWidth()) {
            Column(Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Text("🎙 Riffinery needs the mic to record", fontWeight = FontWeight.Bold)
                Text("Only used while you record. You can still import a file.")
                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    OutlinedButton(onClick = {}, enabled = false) { Text("Import instead") }
                    Button(onClick = onOpenSettings) { Text("Open settings") }
                }
                Text("Import arrives in a later task.", style = MaterialTheme.typography.bodySmall)
            }
        }
    }
}
