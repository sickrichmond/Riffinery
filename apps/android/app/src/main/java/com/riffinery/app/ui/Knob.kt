package com.riffinery.app.ui

import android.os.Build
import android.view.HapticFeedbackConstants
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.gestures.awaitEachGesture
import androidx.compose.foundation.gestures.awaitFirstDown
import androidx.compose.foundation.gestures.awaitVerticalTouchSlopOrCancellation
import androidx.compose.foundation.gestures.detectTapGestures
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.sizeIn
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberUpdatedState
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Path
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.input.pointer.PointerEventPass
import androidx.compose.ui.input.pointer.pointerInput
import androidx.compose.ui.input.pointer.positionChange
import androidx.compose.ui.platform.LocalDensity
import androidx.compose.ui.platform.LocalView
import androidx.compose.ui.semantics.CustomAccessibilityAction
import androidx.compose.ui.semantics.ProgressBarRangeInfo
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.customActions
import androidx.compose.ui.semantics.progressBarRangeInfo
import androidx.compose.ui.semantics.setProgress
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.unit.IntOffset
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.ui.window.Popup
import com.riffinery.app.live.KnobRange
import com.riffinery.app.ui.theme.V5
import com.riffinery.app.ui.theme.V5Type
import kotlin.math.PI
import kotlin.math.abs
import kotlin.math.cos
import kotlin.math.roundToInt
import kotlin.math.sin

/**
 * v5.1 knob (design/v5/knob-spec-v5): 64 dp body, notch at the default, pointer -135..+135 degrees.
 * Vertical drag after touch slop, up = more, relative, 8 dp per step (32 dp per step in fine mode: a second
 * finger, or holding still for 400 ms before moving), snaps to the step and stops at the ends. A bubble
 * shows the value above the knob while dragging. Double-tap resets to the default. Haptics: a tick when
 * the value lands on or crosses the default, an end tick once at min/max. TalkBack: name, value text,
 * ProgressBarRangeInfo with the step count, setProgress, and a "Reset to ..." action.
 */
@Composable
fun Knob(name: String, value: Double, range: KnobRange, format: (Double) -> String, onChange: (Double) -> Unit, modifier: Modifier = Modifier) {
    val view = LocalView.current
    val density = LocalDensity.current
    val current by rememberUpdatedState(value)
    val change by rememberUpdatedState(onChange)
    var dragging by remember { mutableStateOf(false) }
    val stepPx = with(density) { 8.dp.toPx() }
    val finePx = with(density) { 32.dp.toPx() }

    fun haptic(constant: Int) { view.performHapticFeedback(constant) }
    fun set(newValue: Double) {
        val old = current
        val v = range.snap(newValue)
        if (v == old) return
        val d = range.default
        if (v == d || (old - d) * (v - d) < 0) haptic(if (Build.VERSION.SDK_INT >= 34) HapticFeedbackConstants.SEGMENT_TICK else HapticFeedbackConstants.CLOCK_TICK)
        if (v == range.min || v == range.max) haptic(when {
            Build.VERSION.SDK_INT >= 34 -> HapticFeedbackConstants.GESTURE_THRESHOLD_ACTIVATE
            Build.VERSION.SDK_INT >= 30 -> HapticFeedbackConstants.CONFIRM
            else -> HapticFeedbackConstants.LONG_PRESS
        })
        change(v)
    }

    Column(modifier, horizontalAlignment = Alignment.CenterHorizontally) {
        Box(
            Modifier.sizeIn(minWidth = 64.dp, minHeight = 64.dp)
                .clearAndSetSemantics {
                    contentDescription = name
                    stateDescription = format(current)
                    progressBarRangeInfo = ProgressBarRangeInfo(current.toFloat(), range.min.toFloat()..range.max.toFloat(), steps = range.steps - 1)
                    setProgress { target -> set(target.toDouble()); true }
                    customActions = listOf(CustomAccessibilityAction("Reset to ${format(range.default)}") { set(range.default); true })
                }
                .pointerInput(range) { detectTapGestures(onDoubleTap = { set(range.default) }) }
                .pointerInput(range) {
                    awaitEachGesture {
                        val down = awaitFirstDown(requireUnconsumed = false)
                        var moved = false
                        // hold still 400 ms before moving = fine mode
                        val first = withTimeoutOrNull(400) {
                            awaitVerticalTouchSlopOrCancellation(down.id) { c, _ -> c.consume() }.also { moved = true }
                        }
                        var fine = !moved
                        val start = if (moved) first else awaitVerticalTouchSlopOrCancellation(down.id) { c, _ -> c.consume() }
                        if (start == null) return@awaitEachGesture
                        dragging = true
                        var acc = 0f
                        var baseIndex = range.index(current)
                        var baseAcc = 0f
                        try {
                            while (true) {
                                val ev = awaitPointerEvent(PointerEventPass.Main)
                                val pressed = ev.changes.filter { it.pressed }
                                if (pressed.isEmpty()) break
                                if (!fine && pressed.size > 1) { fine = true; baseIndex = range.index(current); baseAcc = acc }
                                val c = ev.changes.firstOrNull { it.id == down.id && it.pressed } ?: pressed.first()
                                acc += -c.positionChange().y
                                c.consume()
                                val per = if (fine) finePx else stepPx
                                set(range.valueAt(baseIndex + ((acc - baseAcc) / per).toInt()))
                            }
                        } finally { dragging = false }
                    }
                },
            contentAlignment = Alignment.Center,
        ) {
            KnobFace(range.index(value).toFloat() / range.steps, range.index(range.default).toFloat() / range.steps)
            if (dragging) Popup(alignment = Alignment.TopCenter, offset = IntOffset(0, -with(density) { 72.dp.roundToPx() })) {
                Box(Modifier.background(V5.display).border(1.5.dp, V5.onSurface).padding(horizontal = 10.dp, vertical = 6.dp)) {
                    Text(format(value), style = V5Type.body(16.sp, androidx.compose.ui.text.font.FontWeight.Bold, 1f), color = V5.onDisplay)
                }
            }
        }
        Text(name.uppercase(), style = V5Type.caps(), color = V5.onSurface, modifier = Modifier.padding(top = 2.dp))
        Text(format(value), style = V5Type.body(15.sp, androidx.compose.ui.text.font.FontWeight.Bold, 1.2f), color = V5.onSurface)
    }
}

/** 11 ticks, the default notch outside the ring, a 19.2-unit body and a light pointer (mockup SVG, 64-unit box). */
@Composable
private fun KnobFace(fraction: Float, defaultFraction: Float) {
    Canvas(Modifier.size(64.dp)) {
        val u = size.width / 64f
        val c = Offset(32f * u, 32f * u)
        fun at(deg: Double, r: Float) = Offset(c.x + (r * u * sin(deg * PI / 180)).toFloat(), c.y - (r * u * cos(deg * PI / 180)).toFloat())
        for (i in 0..10) {
            val a = -135.0 + 27.0 * i
            drawLine(KnobTick, at(a, 25.6f), at(a, if (i == 5) 30.1f else 29.6f), strokeWidth = 1.5f * u)
        }
        val da = -135.0 + 270.0 * defaultFraction
        val notch = Path().apply {
            val tip = at(da, 25.9f); val l = at(da - 6.5, 30.9f); val r = at(da + 6.5, 30.9f)
            moveTo(tip.x, tip.y); lineTo(l.x, l.y); lineTo(r.x, r.y); close()
        }
        drawPath(notch, V5.onSurface)
        drawCircle(V5.onSurface, 19.2f * u, c)
        val a = -135.0 + 270.0 * fraction
        drawLine(V5.surface, at(a, 2.9f), at(a, 18.2f), strokeWidth = 2.5f * u, cap = StrokeCap.Round)
    }
}

private val KnobTick = androidx.compose.ui.graphics.Color(0xFF4C5463)

/** "0 dB", "+1 dB", "−1.5 dB" (U+2212 minus), locale independent. */
fun formatDb(v: Double): String = formatHalf(v, signed = true) + " dB"

fun formatDrive(v: Double): String = formatHalf(v, signed = false)

private fun formatHalf(v: Double, signed: Boolean): String {
    val halves = (v * 2).roundToInt()
    val a = abs(halves)
    val body = if (a % 2 == 0) "${a / 2}" else "${a / 2}.5"
    return when {
        halves == 0 -> "0"
        halves < 0 -> "\u2212$body"
        signed -> "+$body"
        else -> body
    }
}
