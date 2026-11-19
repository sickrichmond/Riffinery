# Riffinery v4 · three directions (Record, Review, Sound, Tone)

Why v4 exists: Riccardo rejected v3 ("still looks AI generated… not so different from before"). v3 changed the surface, but the skeleton stayed the same: a top app bar, a centred column of rounded cards, a bottom sheet, and evenly spaced buttons. v4 changes the skeleton. The reference board is at `refs/board-v4.png`, with sources in `refs/README.md` (internal only).

Common to all three:
- **Copy, flow and states are unchanged from v1.2.** That covers the mic banner, the tune hint, the "Clipped at m:ss" light (latched, tap to clear), Too loud in places, Next:, Apply tone, the AMP-SIM PREVIEW badge, Original/Toned, the Tone panel and the Later lines.
- **Original vs Toned is never shown by colour alone.**
  - Original: hollow outline bars or cells, the "raw" icon and the word.
  - Toned: filled bars or cells, the cab icon, a check mark and the word.
- **Hero elements:**
  - Record: the meter plus the timer. There is no live waveform.
  - Review/Sound: the real take's peaks, shown on a 48 dB log display.
- **Removed AI tells:**
  - No top app bar with a back arrow. The screen title is the take name, set big.
  - No uniform card stacks.
  - No rounded bottom sheet. Tone is a full screen, closed by system back or a drawn close icon.
  - No row of evenly spaced full-width buttons. There is one forward action, a solid colour block bottom-right; secondary actions are plain text.
  - Nothing is centred.
  - No pastel blobs, no gradients, no sparkles.
- **Colour:** pastel fields plus 2–3 vivid accents used as blocks.
  - Teal and tangerine appear only in waveforms and meters, never in text. A script checks this.
- **Clip markers:** the "too loud" zone uses a hatched pattern, so it doesn't rely on red alone.
- **Clip data:** the "Clipped at 0:04" state and the 0:04 / 0:07 markers are **illustrative**. The A2 take used for the peaks has 0 clip events under the 3-sample rule; the markers sit on its two hottest regions.

| | Stompbox | Sleeve | Grid |
|---|---|---|---|
| Idea | The phone is the pedal: a pastel enclosure, a black 7-segment display window, small silk-screen labels and footswitches. | A Swiss record sleeve: huge condensed numerals against tiny tracked caps, flat blocks running off the edges, and the take as a full-width waveform band. | A sequencer grid: square cells, pastel colour coding per module, an LED-matrix waveform and the chain as a row of blocks. |
| Composition | Enclosure → display window → controls zone → footswitch. | A 6-column grid. Blocks are full-bleed, and the type is huge. | A 4-column cell grid with 4 dp gutters and a vertical meter column. |
| Type contrast | DSEG7 at 104 sp against Archivo caps at 11 sp. | Big Shoulders at 200 sp against 11 sp caps. | Chivo Black at 96 sp against 11 sp caps. |
| Controls | Chicken-head knobs with tick scales, a bat toggle for A/B, and round footswitches. | Tick rulers, square check marks, and giant stacked words for A/B. | Stepped 10-cell parameter rows, with pastel module cells. |
| Fonts | DSEG7 Classic Bold, Archivo (wdth 72–100) | Big Shoulders Display, Atkinson Hyperlegible Next | Chivo, Chivo Mono |
| Key hex | surface #FFD2BC, display #16100E, label #FFE27A, primary #A3164D, record #C8102E, waveOriginal #5ED3C8, waveToned #FF8A5C, led #FF4D5E | surface #DCE9FF, block #B0174F, ink #0E1420, block3 #FFB59A, tape #FFE27A, waveOriginal #0B6E68, waveToned (on ink) #FF8A5C | surface #131116, cell #1F1C24, lilac #CDBFFF, mint #AEE8CA, butter #FFE49A, peach #FFC4AE, sky #BFD9FF, record #FF6B9D, waveOriginal #55D1C4, waveToned #FF8A4C |
| Theme | Light (peach). | Light (paper blue). | Dark. |

Each direction ships in one theme, the one that fits its scene. The other theme gets designed only after a direction is picked.

## Checks (scripts in `src/`)
- **Palette contrast** (`palette_v4.py`): 76 role pairs, 0 failing.
  - Lowest text pair:
    - Stompbox: primary on surface, 5.47.
    - Sleeve: primary on surface, 5.56.
    - Grid: primary on cell, 6.27.
  - Lowest UI pair:
    - Stompbox: meterHot on meterTrack, 3.99.
    - Sleeve: meterHot on meterTrack, 3.60.
    - Grid: outline on cell, 5.43.
- **Rendered contrast** (`audit_contrast_v4.py` → `contrast-v4-rendered.md`): 460 text nodes after the PM fixes (544 before the Later rows were removed), 0 failing, and 0 set in a wave colour. The meter scale labels are aria-hidden, so the audit skips them; checked separately against their backgrounds: Stompbox 8.76, Sleeve 8.13, Grid 9.11.
  - Lowest rendered text pair:
    - Stompbox: #FF4D5E on #16100E, 5.81.
    - Sleeve: #FFFFFF on #B0174F, 6.81.
    - Grid: #FF6B9D on #1F1C24, 6.27.
- **Layout** (`render_mockups_v4.py` → `v4/render-checks-v4.json`): 24 renders (3 directions × 4 screens × 1x and 200 %).
  - No horizontal overflow, no clipped text, and all buttons are at least 40 dp.
  - The overlap check still flags Sleeve Record and Review. These are false positives: Big Shoulders' content box at 76–200 sp overlaps neighbouring lines, but its ink doesn't. I checked this visually at 2x.
- **impeccable detector** (`v4/impeccable-v4-*.json`): the remaining findings are deliberate.
  - The hatched "too loud" zone triggers "repeating stripes". That is the non-colour clip cue.
  - Stompbox's unlit "8:88" ghost segments trigger "low contrast". They are decorative and aria-hidden.
  - A few cramped-padding notes on flush rules.
- **200 % font scale** uses Android 14's non-linear table, taken from AOSP from memory and not checked on a device. Text at 100 sp or larger is not scaled, which is why the big timers keep their size.

## PM review fixes (19 Nov, after the V3 review)

### 1 · Meter scale: matches the built meter
- **What the meter shows, as built** (`RecordScreen.LevelMeter`, `TakeRecorder`, `peakDbfs`):
  - Range −60 to 0 dBFS, linear in dB.
  - Each reading is the loudest sample in one 20 ms buffer (`sampleRate / 50` samples).
  - It's a peak meter: no RMS, no smoothing, no hold.
  - The floor is −60 dBFS.
- **Too-loud zone:** starts at −3 dBFS (`TOO_LOUD_DB`). It's hatched while nothing is latched and solid while a clip is latched. The latched state is the one shown on Record, with the label "too loud zone, lit".
- **Segments:** all three directions use 40 segments of 1.5 dB each, so −3 dBFS falls exactly on a segment edge; the last 2 segments are the zone. A segment is lit when the level is above its lower edge. The built meter is a continuous bar, and the segments are only a drawing of the same scale, so the steps are at most 1.5 dB coarse.
- **Ticks:** −60, −48, −36, −24, −12, −6, 0, positioned linearly; at 200 % font −48 and −6 are hidden so the labels don't collide. In Grid the meter is vertical, with 0 dB at the top.
- **Value shown:** −17.8 dBFS. That's the take's own 20 ms peak at 0:07 (`take-v4.json` → `meter_20ms_dbfs[350]`), the time shown on the timer. TalkBack reads it as "Input level −17 dB, too loud zone lit", which matches the built `contentDescription`, where `toInt()` truncates.
- **Not changed, flagged:** the Review/Sound waveforms in the mockups are still drawn on a 48 dB log display. The built `ReviewScreen` draws linear peaks (0–1). One of the two has to change before build.

### 2 · No teasing of unbuilt features
- Removed from Tone in all three directions: the "Coming later: Echo / Chorus / Room" row.
- Also removed from Sound in all three: the line "Later (not in Demo v0): Clean / Crunch / Ambient presets · …sliders (Phase 9)". It was v1.2 copy, so the PM may want to confirm.
- Tone now ends after Output guard. In Grid, Close moved up next to Reset.

### 3 · Knobs and other drag controls: interaction spec
Annotated sheet: `v4/knob-spec-v4.png`.

The spec applies to the Stompbox knobs. The Sleeve tick rulers and Grid step rows follow it too, with horizontal drag (right = more) and the same dp per step. The small knobs on the Sound screen are read-only indicators: not focusable, not draggable.

**Ranges.** These are a design proposal; the Tone parameters are not yet in app code.

| Param | Range | Step | Preset default | Coarse dp/step | Fine dp/step | Full sweep (coarse) |
|---|---|---|---|---|---|---|
| Gain | −12 to +12 dB | 1 dB | 0 dB | 8 | 32 | 192 dp |
| Drive | 0 to 10 | 1 | 6 | 16 | 64 | 160 dp |
| Bass / Mid / Treble | −6 to +6 dB | 1 dB | 0 / +1 / 0 dB | 14 | 56 | 168 dp |

- **Vertical drag:**
  - Up = more.
  - The drag starts after the system touch slop (about 8 dp, `ViewConfiguration.scaledTouchSlop`) in the vertical direction. The knob then consumes the drag, so the screen does not scroll under the finger. Scroll the screen by dragging outside a knob.
  - It's relative: the value never jumps to where the finger lands. Values snap to steps and stop at the ends.
- **Fine mode:** 4× the distance per step. Turn it on by putting a second finger down anywhere during the drag, or by long-pressing 400 ms before moving. The readout shows FINE, and it ends when the finger lifts.
- **Readout above the thumb:**
  - While dragging, a bubble with the name and value sits with its bottom edge 72 dp above the touch point. It's centred on the finger's x and clamped 8 dp from the screen edges.
  - If there is less than 120 dp above the touch point, it moves beside the finger instead: left, or right near the left edge. It's never under the finger.
  - It fades 600 ms after lift. The value under the knob updates live.
- **Tap to type:**
  - A tap on the value opens an inline numeric field at once. A tap on the knob opens it after the double-tap timeout (300 ms), so the tap and the reset gesture can be told apart.
  - The value is pre-selected. Numeric keyboard, plus a ± key for signed values.
  - Done rounds to the step and clamps. Out of range shows the limit for 2 s ("Max +6 dB"). Back or a tap outside cancels.
- **Touch target:** the whole knob cell (knob, name and value) is at least 48 × 48 dp, with 8 dp between cells. The visible knob is at least 40 dp; it's 64 dp on Tone. Ruler and step rows are at least 44 dp tall, and the full row is the target.
- **Default notch:**
  - A filled wedge outside the tick ring marks the **preset default**, not the middle of the range. Rulers use a longer tick with a dot under it; step rows use a mark above the default cell.
  - Double-tap resets to the default.
- **Haptics:** only at the default and at the ends. Nothing on the other steps.
  - Default tick: each time the value lands on or crosses the default. `HapticFeedbackConstants.SEGMENT_TICK` on API 34+, `CLOCK_TICK` below.
  - End tick: once when the value reaches the minimum or maximum, not repeated while pushing past. `GESTURE_THRESHOLD_ACTIVATE` on API 34+, `CONFIRM` on 30–33, `LONG_PRESS` below.
  - Always through `performHapticFeedback`, so the system Touch feedback setting is respected.
- **TalkBack:**
  - One merged node per knob: `contentDescription` is the name, `stateDescription` is the value ("plus 1 decibel" for dB).
  - `progressBarRangeInfo = ProgressBarRangeInfo(value, min..max, steps = n − 1)` with `setProgress`, so it is exposed as an adjustable range.
  - Swipe up/down, or the volume keys while focused, moves exactly one step.
  - TalkBack's double-tap activates, which opens the type-a-value field. Reset is a custom action: "Reset to 6". After a reset it announces "Drive reset to 6".
  - Tick marks and the notch are hidden from accessibility services.
- **Unverified:**
  - The exact haptic constants and their API levels.
  - TalkBack's swipe and volume-key behaviour on a custom `progressBarRangeInfo` node.
  - The dp per step values.
  - These are written from documentation knowledge, so they need a device pass.

## Recommendation
**Stompbox.** It is the only direction whose metaphor comes from the guitarist's own world without faking an amp. The display window gives the take a hero frame, the footswitch is a real affordance for a phone propped on a music stand, and its knobs make the Tone screen feel like gear instead of a settings form.

Risks:
- The 7-segment face must be renamed if subset, because DSEG has a Reserved Font Name.
- The light peach enclosure needs a dark variant before build.

Sleeve is the strongest graphic voice and is the fallback if Riccardo wants it bolder. Grid is the most "pro tool", but it risks reading as a DAW clone.
