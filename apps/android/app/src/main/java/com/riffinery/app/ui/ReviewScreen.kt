package com.riffinery.app.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.Alignment
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import com.riffinery.app.audio.ClipEvent
import com.riffinery.app.audio.formatMinSec

@Composable
fun ReviewScreen(
    title: String,
    durationSeconds: Double,
    peaks: FloatArray,
    clips: List<ClipEvent>,
    playing: Boolean,
    positionSeconds: Double,
    processingBanner: Boolean,
    clipWarningDismissed: Boolean,
    onPlayToggle: () -> Unit,
    onUseAnyway: () -> Unit,
    onReRecord: () -> Unit,
    onBack: () -> Unit,
) {
    Column(Modifier.fillMaxSize().padding(16.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            TextButton(onClick = onBack) { Text("←") }
            Text(title, style = MaterialTheme.typography.titleLarge)
        }
        if (processingBanner) ProcessingBanner()
        Text("Original · untouched", style = MaterialTheme.typography.labelLarge)
        Waveform(peaks, clips, durationSeconds, positionSeconds)
        Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
            Text(formatMinSec(positionSeconds))
            Spacer(Modifier.weight(1f))
            Button(onClick = onPlayToggle) { Text(if (playing) "■ Stop" else "▶ Play") }
            Spacer(Modifier.weight(1f))
            Text(formatMinSec(durationSeconds))
        }
        if (clips.isNotEmpty() && !clipWarningDismissed) {
            Card(colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.errorContainer), modifier = Modifier.fillMaxWidth()) {
                Column(Modifier.padding(12.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                    Text("⚠ Too loud in places", fontWeight = FontWeight.Bold)
                    Text("Some parts may crackle. Try again a bit further away?")
                    val stamps = clips.map { formatMinSec(it.seconds) }.distinct()
                    Text("Clipped at " + stamps.take(6).joinToString() + if (stamps.size > 6) " and ${stamps.size - 6} more" else "",
                        style = MaterialTheme.typography.bodySmall)
                    Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        TextButton(onClick = onUseAnyway) { Text("Use anyway") }
                        OutlinedButton(onClick = onReRecord) { Text("Re-record") }
                    }
                }
            }
        }
        Spacer(Modifier.weight(1f))
        Text("Next: an amp-style preset (input gain, drive, speaker, EQ, output guard). You can tweak it after.", style = MaterialTheme.typography.bodySmall)
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            OutlinedButton(onClick = onReRecord, modifier = Modifier.weight(1f)) { Text("Re-record") }
            Button(onClick = {}, enabled = false, modifier = Modifier.weight(1f)) { Text("Apply tone") }
        }
        Text("Apply tone arrives with the DSP task (A3).", style = MaterialTheme.typography.bodySmall)
    }
}

/** Peak waveform of the original with a red marker (and ▼) at every clip. */
@Composable
fun Waveform(peaks: FloatArray, clips: List<ClipEvent>, durationSeconds: Double, positionSeconds: Double) {
    val wave = MaterialTheme.colorScheme.primary
    val marker = MaterialTheme.colorScheme.error
    val head = MaterialTheme.colorScheme.onSurface
    val bg = MaterialTheme.colorScheme.surfaceVariant
    Canvas(Modifier.fillMaxWidth().height(140.dp).semantics { contentDescription = "Waveform, ${clips.size} clip markers" }) {
        drawRect(bg)
        val mid = size.height / 2
        if (peaks.isNotEmpty()) {
            val w = size.width / peaks.size
            peaks.forEachIndexed { i, p ->
                val h = p.coerceIn(0f, 1f) * mid
                drawLine(wave, Offset(i * w + w / 2, mid - h), Offset(i * w + w / 2, mid + h), strokeWidth = maxOf(1f, w * 0.8f))
            }
        }
        if (durationSeconds > 0) {
            clips.forEach { c ->
                val x = (c.seconds / durationSeconds).toFloat() * size.width
                drawLine(marker, Offset(x, 0f), Offset(x, size.height), strokeWidth = 4f)
                val p = androidx.compose.ui.graphics.Path().apply { moveTo(x - 10f, 0f); lineTo(x + 10f, 0f); lineTo(x, 16f); close() }
                drawPath(p, marker)
            }
            val px = (positionSeconds / durationSeconds).toFloat().coerceIn(0f, 1f) * size.width
            if (positionSeconds > 0) drawLine(head, Offset(px, 0f), Offset(px, size.height), strokeWidth = 2f)
        }
    }
}
