package com.riffinery.app.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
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
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.heading
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextDecoration
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.riffinery.app.audio.formatMinSec
import com.riffinery.app.live.KnobRange
import com.riffinery.app.live.ToneSettings
import com.riffinery.app.ui.theme.V5
import com.riffinery.app.ui.theme.V5Type

/**
 * v5.1 Tone (A4c, design/v5/mockups-v5-tone*.png + the A4c delta): the real a4a-2 chain as five full-width
 * modules in chain order, a pinned transport (footswitch, position/length, Repeat status, AMP-SIM PREVIEW
 * stamp). At 1x the modules fit without scrolling; at large font scales they scroll above the transport.
 * [dropouts] is shown only in non-release builds (BuildConfig.SHOW_DROPOUTS).
 */
@Composable
fun ToneScreen(
    settings: ToneSettings,
    playing: Boolean,
    positionSeconds: Double,
    durationSeconds: Double,
    dropouts: String?,
    onSettings: (ToneSettings) -> Unit,
    onReset: () -> Unit,
    onClose: () -> Unit,
    onPlayToggle: () -> Unit,
) {
    Column(Modifier.fillMaxSize().background(V5.surface).windowInsetsPadding(WindowInsets.safeDrawing)) {
        Column(Modifier.weight(1f).verticalScroll(rememberScrollState())) {
            Header(onReset, onClose)
            Module("Input gain", "level going into the amp", on = settings.gainOn, onToggle = { onSettings(settings.copy(gainOn = it)) }) {
                Knob("Gain", settings.gainDb, KnobRange.GAIN, ::formatDb, { onSettings(settings.copy(gainDb = it)) })
            }
            Module("Low cut", "trims phone-mic rumble", on = null)
            Module("EQ", null, on = settings.eqOn, onToggle = { onSettings(settings.copy(eqOn = it)) }) {
                Knob("Bass", settings.bassDb, KnobRange.BASS, ::formatDb, { onSettings(settings.copy(bassDb = it)) }, Modifier.weight(1f))
                Knob("Mid", settings.midDb, KnobRange.MID, ::formatDb, { onSettings(settings.copy(midDb = it)) }, Modifier.weight(1f))
                Knob("Treble", settings.trebleDb, KnobRange.TREBLE, ::formatDb, { onSettings(settings.copy(trebleDb = it)) }, Modifier.weight(1f))
            }
            Module("Drive", "how hard the amp is pushed", on = settings.driveOn, onToggle = { onSettings(settings.copy(driveOn = it)) }) {
                Knob("Drive", settings.drive, KnobRange.DRIVE, ::formatDrive, { onSettings(settings.copy(drive = it)) })
            }
            Module("Output guard", "stops the sound from clipping", on = null, last = true)
        }
        Transport(playing, positionSeconds, durationSeconds, dropouts, onPlayToggle)
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun Header(onReset: () -> Unit, onClose: () -> Unit) {
    val large = LocalDensity.current.fontScale > 1.3f
    Column(Modifier.fillMaxWidth().padding(start = 16.dp, end = 8.dp, top = 8.dp, bottom = 8.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text("Amp-style preset", style = V5Type.big(40.sp, lineHeight = 0.95f, letterSpacing = (-1).sp), color = V5.onSurface,
                modifier = Modifier.weight(1f).semantics { heading() })
            Box(Modifier.heightIn(min = 48.dp).clickable(role = Role.Button, onClick = onReset).padding(horizontal = 8.dp), contentAlignment = Alignment.Center) {
                Text("Reset", style = V5Type.body(17.sp, FontWeight.Bold, 1f).copy(textDecoration = TextDecoration.Underline), color = V5.onSurface)
            }
            Box(Modifier.size(48.dp).clickable(role = Role.Button, onClickLabel = null, onClick = onClose).semantics { contentDescription = "Close" },
                contentAlignment = Alignment.Center) {
                V5IconView(V5Icon.Close, 24.dp, V5.onSurface)
            }
        }
        val steps = listOf("INPUT GAIN", "LOW CUT", "EQ", "DRIVE", "OUTPUT GUARD")
        val chainDesc = "Chain: input gain, low cut, EQ, drive, output guard"
        if (large) {
            FlowRow(Modifier.fillMaxWidth().padding(top = 10.dp, end = 8.dp).clearAndSetSemantics { contentDescription = chainDesc },
                horizontalArrangement = Arrangement.spacedBy(12.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                steps.forEach {
                    Row(Modifier.widthIn(min = 140.dp), verticalAlignment = Alignment.CenterVertically) {
                        Box(Modifier.size(10.dp).background(V5.onSurface)); Spacer(Modifier.width(6.dp))
                        Text(it, style = V5Type.caps(12.sp), color = V5.onSurface)
                    }
                }
            }
        } else {
            Row(Modifier.fillMaxWidth().padding(top = 6.dp, end = 8.dp).clearAndSetSemantics { contentDescription = chainDesc }) {
                steps.forEachIndexed { i, s ->
                    Column(Modifier.weight(1f), horizontalAlignment = Alignment.CenterHorizontally) {
                        Box(Modifier.fillMaxWidth().height(16.dp)) {
                            Canvas(Modifier.fillMaxSize()) {
                                val y = size.height / 2
                                if (i > 0) drawLine(V5.onSurface, Offset(0f, y), Offset(size.width / 2, y), 1.5.dp.toPx())
                                if (i < steps.size - 1) drawLine(V5.onSurface, Offset(size.width / 2, y), Offset(size.width, y), 1.5.dp.toPx())
                            }
                            Box(Modifier.align(Alignment.Center).size(16.dp).background(V5.onSurface))
                        }
                        Text(s, style = V5Type.caps(11.sp), color = V5.onSurface, textAlign = TextAlign.Center, modifier = Modifier.padding(top = 4.dp))
                    }
                }
            }
        }
    }
    HorizontalDivider(thickness = 2.dp, color = V5.onSurface)
}

/** One chain module. [on] null = fixed "Always on" row (lock + lit LED, no control). */
@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun Module(
    title: String, caption: String?, on: Boolean?, last: Boolean = false, onToggle: (Boolean) -> Unit = {},
    knobs: (@Composable androidx.compose.foundation.layout.RowScope.() -> Unit)? = null,
) {
    Column(Modifier.fillMaxWidth().padding(start = 16.dp, end = 12.dp, top = 6.dp, bottom = 4.dp)) {
        FlowRow(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween, verticalArrangement = Arrangement.spacedBy(2.dp)) {
            Column(Modifier.padding(end = 8.dp)) {
                Text(title, style = V5Type.body(18.sp, FontWeight.Bold, 1.2f), color = V5.onSurface, modifier = Modifier.semantics { heading() })
                if (caption != null) Text(caption, style = V5Type.body(14.sp), color = V5.onSurfaceVariant)
            }
            if (on == null) AlwaysOn() else OnSwitch(title, on, onToggle)
        }
        if (knobs != null) Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Start, content = knobs)
    }
    if (!last) HorizontalDivider(thickness = 1.dp, color = V5.onSurface)
}

@Composable
private fun Led(on: Boolean) = Box(Modifier.size(10.dp).background(if (on) V5.led else V5.ledOff, CircleShape))

@Composable
private fun AlwaysOn() {
    Row(Modifier.heightIn(min = 32.dp).semantics(mergeDescendants = true) { contentDescription = "Always on" },
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
        V5IconView(V5Icon.Lock, 14.dp, V5.onSurface)
        Led(true)
        Text("Always on", style = V5Type.body(15.sp, FontWeight.Bold, 1f), color = V5.onSurface)
    }
}

/** LED + toggle + "On"/"Off"; the whole row is one 48 dp switch for TalkBack ("Input gain, switch, on"). */
@Composable
private fun OnSwitch(section: String, on: Boolean, onToggle: (Boolean) -> Unit) {
    Row(
        Modifier.heightIn(min = 44.dp).toggleable(value = on, role = Role.Switch, onValueChange = onToggle)
            .semantics { contentDescription = section },
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp),
    ) {
        Led(on)
        Box(Modifier.size(width = 38.dp, height = 22.dp).border(2.dp, V5.onSurface).padding(3.dp),
            contentAlignment = if (on) Alignment.CenterEnd else Alignment.CenterStart) {
            Box(Modifier.size(width = 16.dp, height = 14.dp).background(V5.onSurface))
        }
        Text(if (on) "On" else "Off", style = V5Type.body(17.sp, FontWeight.Bold, 1f), color = V5.onSurface,
            modifier = Modifier.widthIn(min = 30.dp))
    }
}

@OptIn(ExperimentalLayoutApi::class)
@Composable
private fun Transport(playing: Boolean, positionSeconds: Double, durationSeconds: Double, dropouts: String?, onPlayToggle: () -> Unit) {
    Column(Modifier.fillMaxWidth()) {
        HorizontalDivider(thickness = 2.dp, color = V5.onSurface)
        Row(Modifier.fillMaxWidth().padding(start = 16.dp, end = 16.dp, top = 8.dp), verticalAlignment = Alignment.CenterVertically,
            horizontalArrangement = Arrangement.spacedBy(14.dp)) {
            Footswitch(60.dp, V5.display, ringGap = 4.dp, ring = 2.dp,
                Modifier.clickable(role = Role.Button, onClick = onPlayToggle).semantics { contentDescription = if (playing) "Pause" else "Play" }) {
                V5IconView(if (playing) V5Icon.Pause else V5Icon.Play, 26.dp, V5.onDisplay)
            }
            Row(Modifier.weight(1f).background(V5.display).padding(horizontal = 14.dp, vertical = 8.dp), verticalAlignment = Alignment.CenterVertically) {
                Seg7Text(formatMinSec(positionSeconds), V5Type.seg(32.sp), V5.onDisplay,
                    Modifier.weight(1f).semantics { contentDescription = "Position ${formatMinSec(positionSeconds)}" })
                Seg7Text(formatMinSec(durationSeconds), V5Type.seg(18.sp), V5.onDisplayVariant, ghost = false,
                    modifier = Modifier.semantics { contentDescription = "Length ${formatMinSec(durationSeconds)}" })
            }
        }
        FlowRow(Modifier.fillMaxWidth().padding(start = 16.dp, end = 16.dp, top = 6.dp, bottom = 8.dp),
            horizontalArrangement = Arrangement.spacedBy(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
            Row(Modifier.align(Alignment.CenterVertically).semantics(mergeDescendants = true) {
                contentDescription = "Repeat, on"; liveRegion = LiveRegionMode.Polite
            }, verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Led(true)
                Text("Repeat", style = V5Type.body(15.sp, FontWeight.Bold, 1f), color = V5.onSurface)
            }
            Text("AMP-SIM PREVIEW", style = V5Type.caps(13.sp).copy(letterSpacing = 2.sp), color = V5.onSurface,
                modifier = Modifier.align(Alignment.CenterVertically).rotate(-2f).border(2.dp, V5.onSurface).padding(horizontal = 9.dp, vertical = 6.dp))
            if (dropouts != null) Text(dropouts, style = V5Type.body(11.sp, lineHeight = 1.2f), color = V5.onSurfaceVariant,
                modifier = Modifier.align(Alignment.CenterVertically))
        }
    }
}
