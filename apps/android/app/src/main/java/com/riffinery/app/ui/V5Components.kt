package com.riffinery.app.ui

import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.drawBehind
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.drawscope.Fill
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.scale
import androidx.compose.ui.graphics.vector.PathParser
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.drawText
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.rememberTextMeasurer
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.riffinery.app.ui.theme.V5
import com.riffinery.app.ui.theme.V5Type

/**
 * DSEG7 numerals. With [ghost], the unlit "8" segments are drawn behind the value in displayLine: drawn on the
 * canvas, so they carry no semantics (TalkBack reads only the value).
 */
@Composable
fun Seg7Text(value: String, style: TextStyle, color: Color, modifier: Modifier = Modifier, ghost: Boolean = true) {
    val measurer = rememberTextMeasurer()
    val ghostText = remember(value) { value.map { if (it.isDigit()) '8' else it }.joinToString("") }
    Text(
        value, style = style, color = color, softWrap = false,
        modifier = if (!ghost) modifier else modifier.drawBehind {
            drawText(measurer, ghostText, style = style.copy(color = V5.displayLine))
        },
    )
}

/** The mockup icon set (24-unit viewBox, 2-unit round strokes; "f" parts filled), from design/src/build_mockups_v3.py. */
enum class V5Icon(val stroke: List<String>, val fill: List<String> = emptyList()) {
    Info(listOf("M12 3a9 9 0 1 0 0.001 0z", "M12 11v6M12 7.5v.01")),
    Fork(listOf("M9 3v7a3 3 0 0 0 6 0V3M12 13v8")),
    Close(listOf("M6 6l12 12M18 6L6 18")),
    Check(listOf("M5 12.5l4.5 4.5L19 7.5")),
    Play(emptyList(), listOf("M8 5.5v13l11-6.5z")),
    Stop(emptyList(), listOf("M7 7h10v10h-10z")),
    Raw(listOf("M2.5 13c1.6-4.5 3-5.2 4.3-1.2 1.2 3.8 2.6 4.6 4-.3 1.3-4.6 2.8-5.4 4.2-.8 1.2 3.6 2.6 4.2 3.8 1.5L21.5 11")),
    Chain(listOf("M2 12h12", "M18 12h4"), listOf("M14 8.5h4v7h-4z")),
    Down(listOf("M6 9l6 6 6-6")),
    Pause(emptyList(), listOf("M7 5.5h3.5v13h-3.5z", "M13.5 5.5h3.5v13h-3.5z")),
    Lock(listOf("M7 11V8a5 5 0 0 1 10 0v3", "M5 11h14v10h-14z")),
}

/** Decorative icon: no semantics of its own (the control or text next to it carries the label). */
@Composable
fun V5IconView(icon: V5Icon, size: Dp, color: Color, modifier: Modifier = Modifier) {
    val strokes = remember(icon) { icon.stroke.map { PathParser().parsePathString(it).toPath() } }
    val fills = remember(icon) { icon.fill.map { PathParser().parsePathString(it).toPath() } }
    Canvas(modifier.size(size).clearAndSetSemantics { }) {
        val k = this.size.width / 24f
        scale(k, pivot = Offset.Zero) {
            strokes.forEach { drawPath(it, color, style = Stroke(width = 2f, cap = StrokeCap.Round, join = StrokeJoin.Round)) }
            fills.forEach { drawPath(it, color, style = Fill) }
        }
    }
}

/** Cream label strip: "This phone may be processing your mic" (v5 Record banner). */
@Composable
fun ProcessingLabel(modifier: Modifier = Modifier) {
    Row(
        modifier.fillMaxWidth().background(V5.label).padding(start = 16.dp, end = 16.dp, top = 10.dp, bottom = 12.dp),
        horizontalArrangement = Arrangement.spacedBy(10.dp),
    ) {
        V5IconView(V5Icon.Info, 18.dp, V5.onLabel, Modifier.padding(top = 1.dp))
        Text(
            buildAnnotatedString {
                withStyle(SpanStyle(fontWeight = FontWeight.Bold)) { append("This phone may be processing your mic") }
                append(" Auto-level or noise reduction may still be on, so your take can sound flatter than in the room.")
            },
            style = V5Type.body(12.sp), color = V5.onLabel,
        )
    }
}

/** Round "footswitch" with the double ring (ring gap in surface, then a thin onSurface ring). */
@Composable
fun Footswitch(diameter: Dp, fill: Color, ringGap: Dp, ring: Dp, modifier: Modifier = Modifier, content: @Composable () -> Unit) {
    Box(
        modifier.size(diameter + (ringGap + ring) * 2).border(ring, V5.onSurface, CircleShape).padding(ring + ringGap)
            .background(fill, CircleShape),
        contentAlignment = Alignment.Center,
    ) { content() }
}
