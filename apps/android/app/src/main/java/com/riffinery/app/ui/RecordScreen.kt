package com.riffinery.app.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.PaddingValues
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.geometry.Size
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.clipRect
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.riffinery.app.audio.formatMinSec
import com.riffinery.app.record.RecordingState

const val METER_FLOOR_DB = -60f
/** The too-loud zone starts at -3 dBFS; the latch itself only lights on a real clip. */
const val TOO_LOUD_DB = -3f

@Composable
fun ProcessingBanner() {
    Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.secondaryContainer), modifier = Modifier.fillMaxWidth()) {
        Column(Modifier.padding(12.dp)) {
            Text("ⓘ This phone may be processing your mic", fontWeight = FontWeight.Bold)
            Text("Auto-level or noise reduction may still be on, so your take can sound flatter than in the room.", style = MaterialTheme.typography.bodySmall)
        }
    }
}

@Composable
fun TuneHint(onDismiss: () -> Unit) {
    Card(modifier = Modifier.fillMaxWidth().semantics(mergeDescendants = true) {}) {
        Row(Modifier.padding(start = 12.dp), verticalAlignment = Alignment.CenterVertically) {
            Text("🎸 Tune up first, drive exaggerates sour notes", modifier = Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium)
            IconButton(onClick = onDismiss, modifier = Modifier.size(48.dp).semantics { contentDescription = "Dismiss hint" }) { Text("✕") }
        }
    }
}

@Composable
fun RecordScreen(
    state: RecordingState,
    showHint: Boolean,
    onDismissHint: () -> Unit,
    onStart: () -> Unit,
    onStop: () -> Unit,
    onClearClip: () -> Unit,
    onBack: () -> Unit,
) {
    Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = onBack, enabled = !state.recording) { Text("←") }
            Text("New take", style = MaterialTheme.typography.titleLarge)
        }
        if (state.processingBanner) ProcessingBanner()
        if (showHint) TuneHint(onDismissHint)
        Spacer(Modifier.weight(1f))
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.Center, verticalAlignment = Alignment.CenterVertically) {
            if (state.recording) {
                Box(Modifier.size(12.dp).padding(0.dp)) { Canvas(Modifier.fillMaxSize()) { drawCircle(Color(0xFFB3261E)) } }
                Spacer(Modifier.size(8.dp))
                Text("Recording", style = MaterialTheme.typography.titleMedium)
            } else {
                Text("Ready", style = MaterialTheme.typography.titleMedium)
            }
        }
        Text(formatMinSec(state.elapsedSeconds), fontSize = 56.sp, fontWeight = FontWeight.Light, modifier = Modifier.align(Alignment.CenterHorizontally))
        Text("Input level", style = MaterialTheme.typography.labelLarge)
        LevelMeter(state.levelDbfs, clipLit = state.latchedClip != null)
        state.latchedClip?.let { clip ->
            Card(
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.errorContainer),
                modifier = Modifier.fillMaxWidth().clickable(onClick = onClearClip)
                    .semantics { contentDescription = "Clipped at ${formatMinSec(clip.seconds)}. Tap to clear." },
            ) {
                Column(Modifier.padding(12.dp)) {
                    Text("⚠ Clipped at ${formatMinSec(clip.seconds)}", fontWeight = FontWeight.Bold)
                    Text("Too loud: move the phone a bit further away. Tap to clear.", style = MaterialTheme.typography.bodySmall)
                }
            }
        }
        state.error?.let { Text("Recording failed: $it", color = MaterialTheme.colorScheme.error) }
        Spacer(Modifier.weight(1f))
        Box(Modifier.fillMaxWidth(), contentAlignment = Alignment.Center) {
            if (state.recording) {
                Button(onClick = onStop, shape = CircleShape, contentPadding = PaddingValues(0.dp), modifier = Modifier.size(72.dp)) { Text("Stop") }
            } else {
                Button(onClick = onStart, shape = CircleShape, contentPadding = PaddingValues(0.dp), modifier = Modifier.size(72.dp)) { Text("Rec") }
            }
        }
    }
}

/** Horizontal peak meter, -60..0 dBFS, with a hatched too-loud zone that turns solid when a clip is latched. */
@Composable
fun LevelMeter(levelDbfs: Float, clipLit: Boolean) {
    val track = MaterialTheme.colorScheme.surfaceVariant
    val fill = MaterialTheme.colorScheme.primary
    val zone = MaterialTheme.colorScheme.error
    Column {
        Canvas(Modifier.fillMaxWidth().height(28.dp).semantics { contentDescription = "Input level ${levelDbfs.toInt()} dB" + if (clipLit) ", too loud zone lit" else "" }) {
            val zoneX = size.width * (TOO_LOUD_DB - METER_FLOOR_DB) / -METER_FLOOR_DB
            drawRect(track)
            val lvl = ((levelDbfs - METER_FLOOR_DB) / -METER_FLOOR_DB).coerceIn(0f, 1f)
            drawRect(fill, size = Size(size.width * lvl, size.height))
            if (clipLit) {
                drawRect(zone, topLeft = Offset(zoneX, 0f), size = Size(size.width - zoneX, size.height))
            } else {
                clipRect(left = zoneX) {
                    var x = zoneX - size.height
                    while (x < size.width) {
                        drawLine(zone, Offset(x, size.height), Offset(x + size.height, 0f), strokeWidth = 3f)
                        x += 10f
                    }
                }
            }
        }
        Row(Modifier.fillMaxWidth()) {
            Spacer(Modifier.weight(1f))
            Text(if (clipLit) "too loud zone ▴ LIT" else "too loud zone ▾", style = MaterialTheme.typography.labelSmall)
        }
    }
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
