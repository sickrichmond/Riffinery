package com.riffinery.app.record

private val TAKE_NAME = Regex("""take_(\d{4})(\d{2})(\d{2})_(\d{2})(\d{2})(\d{2})(?:_(\d+))?\.wav""")
private val MONTHS = listOf("Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec")

/**
 * Review title derived from the take's own file name, so it always matches the file
 * (e.g. take_20261119_173510.wav -> "Take 19 Nov, 17:35:10"; a _2 suffix adds " (2)").
 */
fun takeTitle(fileName: String): String {
    val m = TAKE_NAME.matchEntire(fileName) ?: return fileName.removeSuffix(".wav")
    val (_, mo, d, h, mi, s) = m.destructured
    val month = MONTHS.getOrNull(mo.toInt() - 1) ?: mo
    val suffix = m.groupValues[7].takeIf { it.isNotEmpty() }?.let { " ($it)" } ?: ""
    return "Take ${d.toInt()} $month, $h:$mi:$s$suffix"
}
