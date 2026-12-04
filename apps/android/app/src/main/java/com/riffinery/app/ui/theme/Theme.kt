package com.riffinery.app.ui.theme

import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Typography
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.text.TextStyle
import androidx.compose.ui.text.font.Font
import androidx.compose.ui.text.font.FontFamily
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.TextUnit
import androidx.compose.ui.unit.sp
import com.riffinery.app.R

/** v5 colour tokens (design/tokens-v5.json, light only; dark theme is out of scope for V5B). */
object V5 {
    val surface = Color(0xFFDCE9FF)
    val surfaceContainer = Color(0xFFD0DCF2)
    val onSurface = Color(0xFF0E1420)
    val onSurfaceVariant = Color(0xFF3B4351)
    val outline = Color(0xFF656D7E)
    val outlineVariant = Color(0xFFA8B4C7)
    val primary = Color(0xFFA3164D)
    val onPrimary = Color(0xFFFFFFFF)
    val display = Color(0xFF0C1220)
    val onDisplay = Color(0xFFEEF4FF)
    val onDisplayVariant = Color(0xFFAAB0BC)
    val displayLine = Color(0xFF2C323F)   // unlit DSEG7 ghost segments only (decorative)
    val waveOriginal = Color(0xFF5ED3C8)
    val waveDim = Color(0xFF474D5A)
    val led = Color(0xFFFF5A6A)
    val ledOff = Color(0xFF393F4D)
    val unlitTag = Color(0xFF4C5463)      // Sound spec: dashed border + hollow LED of the unlit level tag (6.22:1)
    val meterSafe = Color(0xFF7BE495)
    val meterHot = Color(0xFFFF5A6A)
    val meterTrack = Color(0xFF292F3D)
    val record = Color(0xFFC8102E)
    val onRecord = Color(0xFFFFFFFF)
    val label = Color(0xFFFFE9A8)
    val onLabel = Color(0xFF0E1420)
}

/** Archivo static instances (wdth 100) + the two narrow cuts the mockups use, and the renamed DSEG7 subset. */
object V5Fonts {
    val archivo = FontFamily(
        Font(R.font.archivo_regular, FontWeight.Normal),
        Font(R.font.archivo_semibold, FontWeight.SemiBold),
        Font(R.font.archivo_bold, FontWeight.Bold),
        Font(R.font.archivo_extrabold, FontWeight.ExtraBold),
    )
    /** Archivo wdth 87.5, Bold: the caps labels (mockup: font-stretch 87%). */
    val archivoSemiCondensed = FontFamily(Font(R.font.archivo_semicondensed_bold, FontWeight.Bold))
    /** Archivo wdth 75, ExtraBold: big words (Stop 75%, Take N 72%, Apply tone 80% in the mockup; one cut ships). */
    val archivoCondensed = FontFamily(Font(R.font.archivo_condensed_extrabold, FontWeight.ExtraBold))
    /** "Riffinery Seg7" = DSEG7 Classic Bold subset, renamed (Reserved Font Name "DSEG"). Numerals only. */
    val seg7 = FontFamily(Font(R.font.riffinery_seg7_bold, FontWeight.Bold))
}

object V5Type {
    fun caps(size: TextUnit = 11.sp, weight: FontWeight = FontWeight.Bold) = TextStyle(
        fontFamily = if (weight == FontWeight.Bold) V5Fonts.archivoSemiCondensed else V5Fonts.archivo,
        fontWeight = weight, fontSize = size, lineHeight = size * 1.2f, letterSpacing = 1.6.sp,
    )
    fun body(size: TextUnit, weight: FontWeight = FontWeight.Normal, lineHeight: Float = 1.35f) =
        TextStyle(fontFamily = V5Fonts.archivo, fontWeight = weight, fontSize = size, lineHeight = size * lineHeight)
    fun big(size: TextUnit, lineHeight: Float = 1f, letterSpacing: TextUnit = 0.sp) = TextStyle(
        fontFamily = V5Fonts.archivoCondensed, fontWeight = FontWeight.ExtraBold, fontSize = size,
        lineHeight = size * lineHeight, letterSpacing = letterSpacing,
    )
    fun seg(size: TextUnit) = TextStyle(fontFamily = V5Fonts.seg7, fontWeight = FontWeight.Bold, fontSize = size, lineHeight = size)
}

private val colors = lightColorScheme(
    primary = V5.primary, onPrimary = V5.onPrimary,
    background = V5.surface, onBackground = V5.onSurface,
    surface = V5.surface, onSurface = V5.onSurface, onSurfaceVariant = V5.onSurfaceVariant,
    surfaceVariant = V5.surfaceContainer, surfaceContainer = V5.surfaceContainer,
    outline = V5.outline, outlineVariant = V5.outlineVariant,
    error = V5.record, onError = V5.onRecord,
)

private val typography = Typography().let { t ->
    fun TextStyle.a() = copy(fontFamily = V5Fonts.archivo)
    Typography(
        displayLarge = t.displayLarge.a(), displayMedium = t.displayMedium.a(), displaySmall = t.displaySmall.a(),
        headlineLarge = t.headlineLarge.a(), headlineMedium = t.headlineMedium.a(), headlineSmall = t.headlineSmall.a(),
        titleLarge = t.titleLarge.a(), titleMedium = t.titleMedium.a(), titleSmall = t.titleSmall.a(),
        bodyLarge = t.bodyLarge.a(), bodyMedium = t.bodyMedium.a(), bodySmall = t.bodySmall.a(),
        labelLarge = t.labelLarge.a(), labelMedium = t.labelMedium.a(), labelSmall = t.labelSmall.a(),
    )
}

@Composable
fun RiffineryTheme(content: @Composable () -> Unit) = MaterialTheme(colorScheme = colors, typography = typography, content = content)
