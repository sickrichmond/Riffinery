package com.riffinery.app.audio

/** Record meter ladder (v5): 40 segments of 1.5 dB from -60 to 0 dBFS. */
const val METER_SEGMENTS = 40
const val METER_FLOOR_DB = -60f
const val METER_SEGMENT_DB = 1.5f
/** The too-loud zone starts at -3 dBFS: the top two segments (38, 39), hatched as the non-colour cue. */
const val TOO_LOUD_DB = -3f

/** Lower edge of segment [k] in dBFS. */
fun meterSegmentLowDb(k: Int): Float = METER_FLOOR_DB + METER_SEGMENT_DB * k

/** Segment [k] lights when the live 20 ms peak is strictly above its lower edge. */
fun meterSegmentLit(levelDbfs: Float, k: Int): Boolean = levelDbfs > meterSegmentLowDb(k)

/** Number of lit segments (they always light from the bottom: lit = 0 until count - 1). */
fun meterLitCount(levelDbfs: Float): Int = (0 until METER_SEGMENTS).count { meterSegmentLit(levelDbfs, it) }

/** True for the hatched too-loud segments (lower edge at or above -3 dBFS). */
fun meterSegmentHot(k: Int): Boolean = meterSegmentLowDb(k) >= TOO_LOUD_DB
