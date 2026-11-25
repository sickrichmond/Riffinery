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
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.disabled
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.riffinery.app.audio.ClipEvent
import com.riffinery.app.audio.formatMinSec
import com.riffinery.app.ui.theme.V5
import com.riffinery.app.ui.theme.V5Type

/** Clip stamps shown as chips under the waveform before folding into "+N". */
private const val MAX_CLIP_CHIPS = 4

/**
 * v5 Review (design/v5/mockups-v5-review*.png): waveform hero on the 48 dB log scale ([levels] are 0..1 bar heights
 * from [com.riffinery.app.audio.waveformLevels]), clip markers at the real clip events, DSEG7 times, the
 * "Too loud in places" label only when clips exist, Re-record, and "Apply tone" shown disabled (tone is not built yet).
 */
@OptIn(ExperimentalLayoutApi::class)
@Composable
fun ReviewScreen(
    title: String,
    durationSeconds: Double,
    levels: FloatArray,
    clips: List<ClipEvent>,
    playing: Boolean,
    positionSeconds: Double,
    processingBanner: Boolean,
    clipWarningDismissed: Boolean,
    onPlayToggle: () -> Unit,
    onUseAnyway: () -> Unit,
    onReRecord: () -> Unit,
) {
    val stamps = clips.map { formatMinSec(it.seconds) }.distinct()
    BoxWithConstraints(Modifier.fillMaxSize().background(V5.surface).windowInsetsPadding(WindowInsets.safeDrawing)) {
        val viewport = maxHeight
        Column(
            Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).heightIn(min = viewport),
            verticalArrangement = Arrangement.SpaceBetween,
        ) {
            Column {
                if (processingBanner) ProcessingLabel()
                FlowRow(
                    Modifier.fillMaxWidth().padding(start = 16.dp, end = 16.dp, top = 10.dp, bottom = 10.dp),
                    horizontalArrangement = Arrangement.SpaceBetween, verticalArrangement = Arrangement.spacedBy(6.dp),
                ) {
                    Text(title, style = V5Type.big(48.sp, lineHeight = 0.9f, letterSpacing = (-1).sp), color = V5.onSurface,
                        modifier = Modifier.align(Alignment.Bottom).padding(end = 8.dp).semantics { heading() })
                    Row(Modifier.align(Alignment.Bottom).padding(bottom = 4.dp), verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
                        V5IconView(V5Icon.Raw, 16.dp, V5.onSurface)
                        Text("ORIGINAL · UNTOUCHED", style = V5Type.caps(), color = V5.onSurface)
                    }
                }
                Column(Modifier.fillMaxWidth().background(V5.display).padding(top = 12.dp, bottom = 10.dp)) {
                    Waveform(levels, clips, durationSeconds, positionSeconds)
                    Row(
                        Modifier.fillMaxWidth().padding(start = 16.dp, end = 16.dp, top = 8.dp),
                        horizontalArrangement = Arrangement.spacedBy(10.dp), verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Seg7Text(formatMinSec(positionSeconds), V5Type.seg(22.sp), V5.onDisplay,
                            Modifier.semantics { contentDescription = "Position ${formatMinSec(positionSeconds)}" })
                        FlowRow(Modifier.weight(1f).semantics(mergeDescendants = true) {
                            if (stamps.isNotEmpty()) contentDescription = "Clipped at " + stamps.joinToString()
                        }, horizontalArrangement = Arrangement.spacedBy(10.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            stamps.take(MAX_CLIP_CHIPS).forEach { ClipChip(it) }
                            if (stamps.size > MAX_CLIP_CHIPS) Text("+${stamps.size - MAX_CLIP_CHIPS}", style = V5Type.body(13.sp, FontWeight.Bold, 1f), color = V5.onDisplay)
                        }
                        Seg7Text(formatMinSec(durationSeconds), V5Type.seg(14.sp), V5.onDisplayVariant, ghost = false,
                            modifier = Modifier.semantics { contentDescription = "Length ${formatMinSec(durationSeconds)}" })
                    }
                }
                Row(
                    Modifier.fillMaxWidth().padding(start = 22.dp, end = 16.dp, top = 16.dp),
                    horizontalArrangement = Arrangement.spacedBy(20.dp), verticalAlignment = Alignment.Top,
                ) {
                    Footswitch(64.dp, V5.display, ringGap = 4.dp, ring = 2.dp,
                        Modifier.clickable(onClickLabel = if (playing) "Stop" else "Play", role = Role.Button, onClick = onPlayToggle)
                            .semantics { contentDescription = if (playing) "Stop" else "Play" }) {
                        V5IconView(if (playing) V5Icon.Stop else V5Icon.Play, 26.dp, V5.onDisplay)
                    }
                    if (clips.isNotEmpty() && !clipWarningDismissed) ClipWarning(onUseAnyway, onReRecord, Modifier.weight(1f))
                }
                Text(
                    buildAnnotatedString {
                        // mockup copy ends "You can tweak it after."; dropped because no tone or editing exists yet
                        append("Coming next: an ")
                        withStyle(SpanStyle(fontWeight = FontWeight.Bold, color = V5.onSurface)) { append("amp-style preset") }
                        append(" (input gain, drive, speaker, EQ, output guard).")
                    },
                    style = V5Type.body(13.sp), color = V5.onSurfaceVariant,
                    modifier = Modifier.padding(start = 16.dp, end = 16.dp, top = 14.dp),
                )
                Text(
                    "Tone isn't built yet, so Apply tone is switched off in this version.",
                    style = V5Type.body(13.sp), color = V5.onSurfaceVariant,
                    modifier = Modifier.padding(start = 16.dp, end = 16.dp, top = 6.dp),
                )
            }
            Row(Modifier.fillMaxWidth().padding(top = 16.dp), horizontalArrangement = Arrangement.SpaceBetween, verticalAlignment = Alignment.Bottom) {
                Box(
                    Modifier.padding(bottom = 14.dp).heightIn(min = 48.dp).clickable(role = Role.Button, onClick = onReRecord).padding(horizontal = 16.dp),
                    contentAlignment = Alignment.Center,
                ) {
                    Text("Re-record", style = V5Type.body(14.sp, FontWeight.Bold, 1f).copy(textDecoration = TextDecoration.Underline), color = V5.onSurface)
                }
                ApplyToneDisabled()
            }
        }
    }
}

@Composable
private fun ClipChip(stamp: String) {
    Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(4.dp)) {
        Box(Modifier.size(width = 4.dp, height = 12.dp).background(V5.led))
        Text(stamp, style = V5Type.body(13.sp, FontWeight.Bold, 1f), color = V5.onDisplay)
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun ClipWarning(onUseAnyway: () -> Unit, onReRecord: () -> Unit, modifier: Modifier) {
    Column(modifier.background(V5.label).padding(start = 12.dp, end = 12.dp, top = 10.dp, bottom = 8.dp)) {
        Text(
            buildAnnotatedString {
                withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append("Too loud in places") }
                append("\nSome parts may crackle. Try again a bit further away?")
            },
            style = V5Type.body(13.sp, lineHeight = 1.3f), color = V5.onLabel,
        )
        FlowRow(Modifier.padding(top = 4.dp), horizontalArrangement = Arrangement.spacedBy(6.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            LabelButton("Use anyway", onUseAnyway)
            LabelButton("Re-record", onReRecord)
        }
    }
}

/** Mockup: 40 dp tall outlined button on the label; the touch target is padded to 48 dp. */
@Composable
private fun LabelButton(text: String, onClick: () -> Unit) {
    Box(Modifier.heightIn(min = 48.dp).clickable(role = Role.Button, onClick = onClick), contentAlignment = Alignment.Center) {
        Box(Modifier.heightIn(min = 40.dp).border(1.5.dp, V5.onLabel).padding(horizontal = 10.dp), contentAlignment = Alignment.Center) {
            Text(text, style = V5Type.body(13.sp, FontWeight.Bold, 1f), color = V5.onLabel)
        }
    }
}

/** The mockup's crimson "Apply tone" block, shown disabled: tone processing does not exist yet, so nothing is faked. */
@Composable
private fun ApplyToneDisabled() {
    Row(
        Modifier.widthIn(min = 196.dp).heightIn(min = 96.dp).background(V5.surfaceContainer).border(1.5.dp, V5.outline)
            .semantics(mergeDescendants = true) {
                role = Role.Button; disabled(); contentDescription = "Apply tone. Not available yet: tone isn't built in this version."
            }
            .padding(horizontal = 16.dp, vertical = 14.dp),
        horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.Bottom,
    ) {
        Column {
            Text("NOT BUILT YET", style = V5Type.caps(), color = V5.onSurfaceVariant)
            Spacer(Modifier.height(6.dp))
            Text("Apply tone", style = V5Type.big(26.sp), color = V5.onSurfaceVariant)
        }
        V5IconView(V5Icon.Chain, 22.dp, V5.onSurfaceVariant)
    }
}

/** Waveform: 96 hollow bars (filled once played), symmetric about the centre line, 4 dp clip markers, 2 dp playhead. */
@Composable
fun Waveform(levels: FloatArray, clips: List<ClipEvent>, durationSeconds: Double, positionSeconds: Double) {
    val desc = if (clips.isEmpty()) "Waveform of the take, no clip markers"
    else "Waveform of the take, ${clips.size} clip markers"
    Canvas(Modifier.fillMaxWidth().height(200.dp).semantics { contentDescription = desc }) {
        val h = size.height
        val played = if (durationSeconds > 0) (positionSeconds / durationSeconds).toFloat().coerceIn(0f, 1f) else 0f
        if (levels.isNotEmpty()) {
            val bw = size.width / levels.size
            val gap = 1.2.dp.toPx(); val sw = 1.5.dp.toPx(); val pad = 4.dp.toPx()
            levels.forEachIndexed { i, lv ->
                // the mockup floors bars at 0.06 so silence still reads as a line; the 0..1 mapping itself is exact
                val bh = maxOf(0.06f, lv) * (h - pad)
                val x = i * bw + gap / 2; val y = (h - bh) / 2
                val on = (i + 0.5f) / levels.size <= played
                val tl = Offset(x + sw / 2, y + sw / 2); val sz = Size(maxOf(0.6f, bw - gap - sw), maxOf(1f, bh - sw))
                if (on) drawRect(V5.waveOriginal, Offset(x, y), Size(bw - gap, bh))
                else drawRect(V5.waveOriginal, tl, sz, style = Stroke(sw))
            }
        }
        if (durationSeconds > 0) {
            val mw = 4.dp.toPx()
            clips.forEach { c ->
                // clamp so a clip at 0:00 or at the very end still shows the full 4 dp marker
                val x = ((c.seconds / durationSeconds).toFloat() * size.width).coerceIn(mw / 2, size.width - mw / 2)
                drawRect(V5.led.copy(alpha = 0.9f), Offset(x - mw / 2, 0f), Size(mw, h))
            }
            if (positionSeconds > 0) {
                val x = played * size.width
                drawRect(V5.onDisplay, Offset(x - 6.dp.toPx(), 0f), Size(12.dp.toPx(), 6.dp.toPx()))
                drawRect(V5.onDisplay, Offset(x - 1.dp.toPx(), 0f), Size(2.dp.toPx(), h))
            }
        }
    }
}
