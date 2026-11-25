# v5.1 rendered contrast audit (src/render_mockups_v5.py)

Text nodes checked: 194 (6 frames × 1x/200 %: Record ready, Record clean, Review, Sound, Tone, Record clipped). Distinct fg/bg pairs: 9. Failing among checked text: 0. Text in teal/tangerine/meter colours: 0.
"Level-matched" label: #0E1420 on #DCE9FF = 15.04:1 (1x, sound), #0E1420 on #DCE9FF = 15.04:1 (1x, tone), #0E1420 on #DCE9FF = 15.04:1 (200 %, sound), #0E1420 on #DCE9FF = 15.04:1 (200 %, tone).

## Exception: decorative ghost segments (not counted above)

The unlit "8" segments behind every DSEG7 readout are drawn in #2C323F on #0C1220 = 1.46:1. That is **below 3:1 on purpose**: they imitate unlit LCD segments and carry no information. 12 instances in the renders, all `aria-hidden="true"`: yes. They are excluded from the text audit because they are hidden from assistive tech, not because they pass. In Compose they are drawn in a `Canvas` (or `drawBehind`) with no semantics, so TalkBack never reaches them; the readable value is the lit text on top (16.94:1).

## Checked text, lowest first

| screen | sample | fg | bg | ratio | need |
|---|---|---|---|---|---|
| record-clipped | Clipped at 0:12 | #FFFFFF | #C8102E | 5.88 | 4.5 |
| record | Recording | #FF5A6A | #0C1220 | 6.16 | 4.5 |
| sound | Original | #4C5463 | #DCE9FF | 6.22 | 4.5 |
| review | Apply tone | #FFFFFF | #A3164D | 7.56 | 3.0 |
| record-ready | New take | #3B4351 | #DCE9FF | 8.13 | 4.5 |
| record-ready | Ready | #AAB0BC | #0C1220 | 8.59 | 4.5 |
| record-ready | Tune up first, drive exaggerates sour no | #0E1420 | #DCE9FF | 15.04 | 4.5 |
| record-ready | 9:41 | #0E1420 | #FFE9A8 | 15.33 | 4.5 |
| record-ready | 0:00 | #EEF4FF | #0C1220 | 16.94 | 3.0 |
