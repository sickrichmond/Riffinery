# v5.1 rendered contrast audit (src/render_mockups_v5.py)

Text nodes checked: 540 (14 frames × 1x/200 %: record-ready, record, review, sound, sound-matching, sound-original, sound-original-down, sound-silent, sound-export-run, sound-export-done, sound-export-cancel, sound-export-full, tone, record-clipped). Distinct fg/bg pairs: 8. Failing among checked text: 0. Text in teal/tangerine/meter colours: 0.
Level tag (Level-matched / Matching level… / Level can't be measured): #EEF4FF on #0C1220 = 16.94:1 (1x, sound), #3B4351 on #DCE9FF = 8.13:1 (1x, sound-matching), #EEF4FF on #0C1220 = 16.94:1 (1x, sound-original), #EEF4FF on #0C1220 = 16.94:1 (1x, sound-original-down), #3B4351 on #DCE9FF = 8.13:1 (1x, sound-silent), #EEF4FF on #0C1220 = 16.94:1 (200 %, sound), #3B4351 on #DCE9FF = 8.13:1 (200 %, sound-matching), #EEF4FF on #0C1220 = 16.94:1 (200 %, sound-original), #EEF4FF on #0C1220 = 16.94:1 (200 %, sound-original-down), #3B4351 on #DCE9FF = 8.13:1 (200 %, sound-silent).

## Exception: decorative ghost segments (not counted above)

The unlit "8" segments behind every DSEG7 readout are drawn in #2C323F on #0C1220 = 1.46:1. That is **below 3:1 on purpose**: they imitate unlit LCD segments and carry no information. 22 instances in the renders, all `aria-hidden="true"`: yes. They are excluded from the text audit because they are hidden from assistive tech, not because they pass. In Compose they are drawn in a `Canvas` (or `drawBehind`) with no semantics, so TalkBack never reaches them; the readable value is the lit text on top (16.94:1).

## Checked text, lowest first

| screen | sample | fg | bg | ratio | need |
|---|---|---|---|---|---|
| record-clipped | Clipped at 0:12 | #FFFFFF | #C8102E | 5.88 | 4.5 |
| record | Recording | #FF5A6A | #0C1220 | 6.16 | 4.5 |
| review | Apply tone | #FFFFFF | #A3164D | 7.56 | 3.0 |
| record-ready | New take | #3B4351 | #DCE9FF | 8.13 | 4.5 |
| record-ready | Ready | #AAB0BC | #0C1220 | 8.59 | 4.5 |
| record-ready | Tune up first, drive exaggerates sour no | #0E1420 | #DCE9FF | 15.04 | 4.5 |
| record-ready | 9:41 | #0E1420 | #FFE9A8 | 15.33 | 4.5 |
| record-ready | 0:00 | #EEF4FF | #0C1220 | 16.94 | 3.0 |
