# Riffinery v5.1 · Stompbox on blue

_v5.1 (19 Nov): the PM accepted the v5 direction; the fixes are listed under "v5.1 changes" below. File names keep the v5 suffix (edited in place)._

**Decision (Riccardo, 19 Nov):** "Keep the first design but put the background color of the second, update logo and brand identity accordingly with the colors."
v5 therefore takes the v4 **Stompbox** layout, type and components and puts them on **Sleeve's pale-blue surface (#DCE9FF)**. The v4 files are untouched.

## Files
- **Palette:**
  - `src/palette_v5.py` produces `tokens-v5.json`, `tokens/colors-v5.json` and `contrast-v5.md`.
  - `src/render_mockups_v5.py` produces `contrast-v5-rendered.md` and `v5/render-checks-v5.json`.
- **Screens:** `src/build_mockups_v5.py` builds them, reusing the v4 Stompbox components from `build_mockups_v4.py`. The renders are `v5/mockups-v5-{record-ready,record,record-clipped,review,sound,tone}.png`, each with a `-fs200.png` version.
- **Sheets:**
  - `v5/overview-v5.png`
  - `v5/compare-v4-v5.png`
  - `v5/knob-spec-v5.png`
- **Logo and brand:** `logo/5-half-print/v5/` and `brand-v5.png`, both described below.

## Palette: what stays, what moved
The Stompbox character stays the same:
- the DSEG7 display window
- the crimson primary #A3164D
- the record red #C8102E
- the label plate (creamier on blue: #FFE27A → **#FFE9A8**)

Everything else was re-derived around blue by `mix()` from the seeds (field #DCE9FF, ink #0E1420):

| Role | v4 Stompbox | v5 | Why |
|---|---|---|---|
| surface | #FFD2BC | **#DCE9FF** | Riccardo's pick |
| onSurface (ink) | #1B1311 | **#0E1420** | blue-black, so the ink belongs to the surface |
| onSurfaceVariant | (warm) | **#3B4351** | |
| outline | (warm) | **#656D7E** | |
| outlineVariant | (warm) | **#A8B4C7** | |
| surfaceContainer | (warm) | **#D0DCF2** | |
| surfaceContainerHigh | (warm) | **#C9D6EB** | |
| primaryContainer | (warm) | **#CFBBD8** | |
| display housing | #16100E | **#0C1220** | a cool black window in a blue enclosure |
| onDisplay | #FFF3EA | **#EEF4FF** | |
| onDisplayVariant | (warm) | **#AAB0BC** | |
| LED / meterHot | #FF4D5E | **#FF5A6A** | a touch lighter, for 4.4:1 on the cooler track |
| meterTrack | (warm) | **#292F3D** | |
| meterSafe | #7BE495 | #7BE495 | |
| waveOriginal / waveToned | #5ED3C8 / #FF8A5C | same | **non-text only** |
| A/B cues | onSurfaceVariant | **abOn #0E1420 / abOff #4C5463** | weight, icon and check carry the state |
| tick | (warm) | **#4C5463** | |
| knob / pointer | ink / peach | **#0E1420 / #DCE9FF** | |

**Contrast** (`contrast-v5.md`): 31 graded token pairs, 0 failing. Not graded: 2 ui-info surfaces and **1 decorative exception**, displayLine #2C323F on display #0C1220 = 1.46:1 (the ghost segments, see v5.1 changes).
- Lowest text pair: white on record red, **5.88:1**. Next is the LED red on the display, 6.16:1.
- Lowest UI pair: outline on surface, **4.24:1**. Next is meterHot on meterTrack, 4.41:1.

**Rendered contrast** (`contrast-v5-rendered.md`): 194 checked text nodes across 6 frames at 1x and 200 %, 0 failing among them. The 12 ghost-segment readouts are listed as an explicit exception (aria-hidden, not checked as text), not counted as passes.
- None of them is set in teal, tangerine or the meter colours.
- The lowest rendered text is "Recording", #FF5A6A on #0C1220, **6.16:1**.
- "Level-matched" measures #0E1420 on #DCE9FF, 15.04:1.
- "Ready" measures #AAB0BC on #0C1220, 8.59:1.

Only a light scheme exists so far. The dark scheme is still to design.

## Carried over from v4 (PM fixes)
- **Meter.** These are the built meter's values:
  - range −60 to 0 dBFS, linear
  - the loudest sample in each 20 ms buffer (peak, no smoothing)
  - the too-loud zone starts at −3 dBFS. It stays hatched (the non-colour cue for the zone). Since V5B a latch does not fill the zone solid; the live level alone decides which segments are lit (see “V5B Record changes”).

  The meter is drawn as 40 segments of 1.5 dB, with ticks at −60/−48/−36/−24/−12/−6/0. At 200 %, −48 and −6 are hidden. A segment lights when the live peak is above that segment’s lower edge.

  Since v5.1 (A2b) the values come from real app takes; see "v5.1 A2b real takes" below.
- **Waveform:** a 48 dB log display. The team agreed to change `Waveform.kt` to match, not the mockups.
- **No "Coming later" rows** and no "Later: presets" line.
- **Knob interaction spec:** see `v5/knob-spec-v5.png`, which has the same rules as `visual-language-v4.md` §3.

## New in v5
- **"Level-matched" is back on the Original/Toned switch on Sound.** It was a v1.2 decision and was dropped by mistake in v4.
  - It appears as a boxed caps tag directly under the switch: #0E1420 on #DCE9FF, 15.04:1.
  - The rendered audit checks it at 1x and at 200 %.
  - It describes playback only. The PM's A5 note says A/B is loudness-matched on playback, and exports are not matched.
- **The "AMP-SIM PREVIEW" stamp also appears on Tone**, in the pinned transport since v5.1 (it was under the title in v5). It stays on Sound as before.
- **Sound has no knobs (Skeptical Guitarist review).** The row of small value-only knobs is gone. The plain-text summary stays: "Gain 0 dB · Drive 3 · Speaker · EQ Mid +1 · Guard".
  - The whole preset block (caps label, preset name, summary and chevron) is one `<button>` of at least 48 dp. It has the accessible label **"Edit tone"** and is described by the summary line, and it opens Tone.
  - The visible caps label now reads "EDIT TONE", so the spoken name matches what's on screen.
  - The Pause footswitch stays a separate control to the left, because a button can't contain another button.
  - It reflows at 1x and 200 %. The layout checks are clean.
- **Record has no knobs, no tone readout and nothing that suggests live monitoring through the amp.** The take is recorded dry first. The builder asserts that the Record HTML contains no knob and no "Tone".
- **Knob ranges are placeholders until the A4 brief.** They are labelled that way on the Tone frame and on the spec sheet.
  - The provisional values come from the Audio ML Engineer: gain ±12 dB, drive 0–10, EQ ±12 dB per band.
  - **Drive (Skeptical Guitarist review, 19 Nov):** 0–10 in **0.5 steps** (20 steps), preset default **3**. It's used on Tone, in the Sound summary ("Gain 0 dB · Drive 3 · …") and on the knob spec. The 0.5 step and the default of 3 are also placeholders until the A4 brief, and they're labelled that way on the Sound and Tone frames and on the spec sheet. TalkBack: `ProgressBarRangeInfo(3f, 0f..10f, steps = 19)`.

  | Param | Range | Coarse dp/step | Fine dp/step | Full sweep |
  |---|---|---|---|---|
  | Gain | ±12 dB | 8 | 32 | 192 dp |
  | Drive | 0–10, step 0.5 (20 steps), default 3 | **8** (was 16 with 1-steps) | 32 | **160 dp** (unchanged) |
  | EQ (each band) | ±12 dB | **8** (was 14) | 32 | **192 dp** (at 14 dp it would have been 336 dp) |

  - The fit check is in `render-checks-v5.json`. For every Tone knob, the travel from its current value to max (up) and to min (down) fits the room above and below the knob on the 776 dp screen. The worst case is EQ, which needs 104 dp downwards and has 309 dp. Drive from its default of 3 needs 112 dp up (room 280) and 48 dp down (room 496).
  - Fine mode only slows the drag (4× the distance, 32 dp per step). It never changes the step size, so Drive still moves in 0.5.
  - At 200 % the Tone screen scrolls. A drag that starts on a knob is consumed by the knob, so the room is at least as large.

## 200 % font
The renders use Android 14's non-linear table for font scale 2.0: fromSp {8,10,12,14,18,20,24,30,100} → toDp {16,20,24,26,30,34,36,38,100}.
- I checked this against `FontScaleConverterFactory.java` on AOSP `main` (android.googlesource.com, fetched 19 Nov). It is no longer from memory.
- It has **not** been checked on the emulator, because there's no adb or emulator on the design box. The Android Lead should do that check in the build task.

## Still illustrative or unverified
- The Toned waveform is the same strum take, captioned "illustrative until A4 DSP exists".
- The clean frames are emulator takes of a phone recording played into the emulator mic, not a recording made on a real phone.
- The knob haptic constants and TalkBack behaviour are not checked on a device.
- No device renders yet.

## Logo and brand (milestone 2)

- **Icon colours:** the bg layer is crimson primary #A3164D and the Half Print mark is v5 surface blue #DCE9FF, at **6.17:1**. I tried a blue bg layer first and dropped it because the icon had no edge on light wallpapers. The geometry is the `_v2` Half Print with rounded corners on the three solid bars (rx=ry=2.0 in the 108-unit icon space; bar width 6.5, not pills). Outline-to-outline gap 6.5 dp, farthest ink 30.2 dp from centre, inside the 66 dp safe circle (`logo/5-half-print/v5/checks-v5.json`).
- **Layers:** `logo/5-half-print/v5/ic_launcher_{background,foreground,monochrome}.svg`. The monochrome layer is one flat colour, so Android 13+ tints it for themed icons. The tints in the mockups are examples only.
- **Launcher mockups:** `launcher_48dp_light.png` and `launcher_48dp_dark.png`. The Play Store icon is `play_store_512.png`, 512 × 512.
- **Lockups:** `wordmark_lockup_{light,dark,mono}.svg`, with the type outlined in Archivo 800 at 75 % width. Clear space is ¼ of the lockup height.
  - Light: crimson mark and ink on blue (15.04:1).
  - Dark: blue mark and #EEF4FF on #0C1220 (15.26:1 and 16.94:1).
- **Archivo vs DSEG7 for the wordmark:** Archivo wins. DSEG7 has no real lowercase, so "riffinery" reads as error-code segments. It also looks like a clock rather than a name and loses the descender rhythm. DSEG7 stays for numerals only (timer and times). The comparison is on the logo sheet.
- **Brand sheet:** `brand-v5.png` (source `src/build_brand_v5.py`). It covers palette swatches with roles and contrast, type, the logo and clear space, the icon at 512 / 96 / 48 / 24, five don'ts and three do's, and Record, Sound and Tone as sample screens, each in a phone frame (v5.1).
- **Detector:** superseded by the v5.1 section below.

## v5.1 changes (PM review, 19 Nov)

1. **Tone has a listening transport.** Choice: **pinned to the bottom, controls scroll above it**, at both scales.
   - Contents: play/pause footswitch (56 × 56 dp), the position and length in DSEG7 inside a small display window, the Original/Toned switch copied from Sound (same non-colour cues: icon, weight, check mark and switch position), the "Level-matched" tag, and the AMP-SIM PREVIEW stamp. The stamp moved here from the top so it can't scroll away.
   - 1x: the controls fit (scroll area 566 of 566 dp), so nothing scrolls. 200 %: the transport is 212 dp tall and the controls scroll (918 dp of content in 514 dp). `render-checks-v5.json` → `transport` asserts that every transport part is fully on screen at the top and after scrolling to the end; `v5/mockups-v5-tone-fs200-scrolled.png` shows the end state.
   - A knob drag is captured by the knob and may travel over the transport; the knob-room check now scrolls each knob into view and still passes for all five knobs at 1x and 200 %.
2. **Chain labels.** Five equal cells, stop and label centred in each, rule from the first to the last stop; labels at 87 % width. At 200 % they are two columns with 10/16 dp gaps. `render_mockups_v5.py` measures every pair of labels (rectangle-to-rectangle distance) and exits with an error under 8 dp. Minimum: **16.9 dp at 1x** (Input gain–Drive), **10.2 dp at 200 %** (Input gain–Speaker).
3. **Fonts: Archivo and DSEG7 only.** Atkinson Hyperlegible Next came from the shared v4 `BASE` (status bar time, page body, frame captions) and was embedded through `faces()`. v5 now swaps it for Archivo and embeds only Archivo and DSEG7; the logo sheet's launcher labels moved to Archivo too, and the knob spec's backspace key is an SVG (⌫ isn't in Archivo).
   - Proof: `v5/fonts-rendered-v5.json` (mockups) and `v5/fonts-rendered-sheets-v5.json` (all 7 v5 pages) list the platform fonts Chrome actually drew with, from DevTools `CSS.getPlatformFontsForNode` on every element: only "Archivo SemiBold" (the variable file's default instance name) and "DSEG7 Classic". `src/fonts_proof_v5.py` fails if anything else is drawn.
4. **Audit honesty.**
   - **Ghost segments** (#2C323F on #0C1220, 1.46:1) are decorative: `aria-hidden="true"` in the HTML. **In Compose they are drawn in a `Canvas`/`drawBehind` with no semantics**; the readable value is the lit text on top (16.94:1) with its own content description. Both contrast reports now state this exception explicitly.
   - **Stripes:** two repeating gradients existed. The hazard-tape stripe on the cream warning label was decoration, so it is gone (and the unused `labelStripe` token with it). The remaining one is the **meter's hatched too-loud zone**, which is the non-colour cue for that zone and stays hatched whether or not a clip is latched (V5B: the latch is the rim and badge, not a solid fill).
   - Frame captions (outside the phone) are sentence case now; the hint row on Record has 6 dp vertical padding.
5. **Brand sheet:** the sample screens (now Record, Sound and Tone) sit in phone frames that clip to the 360 × 776 dp screen, so Stop and Export read as inside the phone.

**Impeccable** (`v5/impeccable-v5.json`, re-run after V5B): 5 flags per file, both files the same, unchanged from v5.1 A2b (the two tight-leading flags went away earlier when the frame captions moved to 1.4 line height):
- low-contrast 1.5:1 #2c323f on #0c1220: the ghost segments, a documented exception above.
- repeating-stripes-gradient (advisory): the meter hatch, kept because it carries meaning.
- cramped-padding × 3 "screen … flush on bottom": the screen's last child (gesture bar / footer blocks) meets the phone's bottom edge by design.

## v5.1 A2b real takes (PM, 19 Nov evening)

The synthetic A2 take is gone from v5: `src/build_mockups_v5.py` no longer reads `take-v4.json`. All values come from `src/take_data_v5.py`, which reads the WAVs the app saved on the emulator (audio stays local in `/workspace/riffinery-shots/a2b/`, never committed) and writes only derived numbers to `take-v5-strum.json` and `take-v5-clipped.json`. It uses the app's own rules: meter = peak of each 20 ms buffer (rate/50 samples), dBFS, floor −60 (`TakeRecorder`/`peakDbfs`); timer = floor(frames written / rate) after that buffer (`formatMinSec`); clip = first sample of ≥ 3 consecutive samples with |x| ≥ 0.99 on the mono signal the app wrote (`ClipDetector`, `CHANNEL_IN_MONO`).

**Clean state (Record, Review, Sound, Tone, 1x and 200 %):** "Acoustic Guitar G-D-C" by alomsound, app take `strum/measure/take_20261119_210850.wav`: 2024640 frames at 48000 Hz = **42.18 s, shown as 0:42**; 0 clip events in the WAV and in the sidecar.
- Record (recording): timer **0:12** and meter **-8.41 dBFS** from the same buffer #600 (12.00–12.02 s). No clip light or rim; the too-loud zone stays hatched and unlit, its label is "too loud zone" in the secondary display colour. The tune-up hint is hidden. TalkBack: "Input level -8 dB".
- Review: no clip markers, and **the "Too loud in places" card is omitted**. v1.2 shows that card only "if detected" and has no clean-state card copy, so nothing replaces it. Position 0:13 of 0:42.
- Sound and Tone: position 0:21 of 0:42. **Toned waveform: the same take's peaks, captioned "Toned waveform illustrative until A4 DSP exists"** on the frame. No gain stand-in and no invented distortion shape.
- Waveforms: 48 dB log display; each of the 96 bars is the max |sample| over its 1/96 of the take (the max of its per-pixel peaks). The first ~4 s are the real lead-in before the clip was played into the emulator mic.

**Clipped Record frame ("from app capture (emulator)"):** "Easy Soup" by Evandro.Meneses, app take `clipped/screens/take_20261119_212223.wav` (231.48 s).
- Clip stamp verified from the WAV with the app rule: first clip at sample 621524 = **12.948 s take time → "Clipped at 0:12"**. The WAV gives 28 events, identical to the sidecar's 28. (0:08 is source time; the take has about 4 s of lead-in.)
- Timer **0:13** and meter **-2.26 dBFS** from buffer #661 (13.22–13.24 s), the buffer the A2b analysis matched to the real screenshot `clipped/screens/frames/f0000_at9.30s.png` (which shows 0:13, "Clipped at 0:12"; its bar reads −3.01 dB from the fill and is not copied: V5B uses the live buffer level).
- The latch is a 4 dp record-red rim around the display housing plus a filled “Clipped at 0:12” badge (record red, white text). The meter follows the live level; the too-loud zone is not filled solid. See “V5B Record changes”.

Credits for both clips: `LICENSES.md` (design) and the overview footer.

## V5B Record changes (PM, 19 Nov, TASK V5B amendment)

These are the Record-screen updates the Android Lead builds against for V5B. Sound, Tone, the knobs and the Original/Toned switch stay out of scope.

1. **Clip latch rim and filled badge.** Once a clip latches, a **4 dp record-red (#C8102E) rim** is drawn around the whole display housing and stays until Stop. It sits on the surface (#DCE9FF): **#C8102E on #DCE9FF = 4.80:1**, which passes the 3:1 UI threshold, so the LED red #FF5A6A is not used for the rim (that pair would be 2.48:1 on the surface and would fail). The **"Clipped at 0:12" badge** is a **filled** record-red badge with white text, still showing the take time: **#FFFFFF on #C8102E = 5.88:1** (AA for text; confirmed by `src/palette_v5.py`). The fill against the dark housing is **#C8102E on #0C1220 = 3.18:1**, which passes the 3:1 UI-component threshold (the same script grades this pair). The small LED dot was dropped: LED `#FF5A6A` on the fill is only **1.94:1**, so it would not stay visible. **TalkBack announces the clip once, at latch time, suggested copy “Clipped at 0:12”, with no repeats.** The badge remains on screen and reachable; the announcement is not repeated while the latch is visible.

2. **Tune-up hint.** “Tune up first, drive exaggerates sour notes” is shown **only before recording starts** and is hidden once the take begins. New frames: `v5/mockups-v5-record-ready.png` and `mockups-v5-record-ready-fs200.png` (timer 0:00, meter idle at the −60 dBFS floor, hint visible, Ready with the LED off, the existing crimson footswitch in its ready state with a circular mark and the word “Record”). The clean and clipped recording frames, at 1x and 200 %, no longer show the hint.

3. **Meter honesty.** The meter always shows the **live** peak of the current 20 ms buffer. A latch does not keep the too-loud zone lit.

   **Lit-segment rule.** Range −60 to 0 dBFS, linear. 40 segments of 1.5 dB. Segment *k* (0…39) has lower edge *lo* = −60 + *k* × 1.5 dB. The segment is lit when the live peak **> lo**. Segments with *lo* ≥ −3 dBFS (*k* = 38, covering −3.0 to −1.5, and *k* = 39, covering −1.5 to 0) are the too-loud zone: they stay hatched, and a lit one uses a denser hatch (`h on`) rather than a solid fill. Safe segments (*k* = 0…37) light in meter-safe. The zone label stays “too loud zone” in the secondary display colour; it does not switch to “too loud zone, lit”.

   At the clipped frame’s buffer of **−2.26 dBFS**: *k* = 0…37 are lit (safe), *k* = 38 is lit and hatched (−2.26 > −3.0), *k* = 39 is unlit hatch (−2.26 ≯ −1.5). TalkBack on the meter is “Input level -2 dB” (the live value, no “too loud zone lit” from the latch).

Layout and overlap checks are clean on all six frames at 1x and 200 %. I looked at the PNGs: the rim is a clear 4 dp band, the clipped frames show a filled record-red “Clipped at 0:12” badge with white text and no LED, the live meter is unchanged (segments 0–37 lit safe, 38 lit hatched, 39 unlit), nothing is clipped or overlapping, and the hint is gone from every recording-state frame.

## A4c delta (1 Dec 2026)

The Tone frame is updated to match the real a4a-2 chain. The v5.1 look (Archivo, DSEG7, tokens, Stompbox components) is unchanged. Sound (A/B, level-matching, export) stays out of scope and is unchanged; it comes in A5.

1. **Chain line** is Input gain → Low cut → EQ → Drive → Output guard.
2. **Speaker row removed.** There is no cabinet yet.
3. **Low cut** is a fixed row: “Always on”, no control, caption “trims phone-mic rumble”. No Hz or HPF in the UI.
4. **Transport.** Keep the play/pause footswitch, the position and length display, and the AMP-SIM PREVIEW stamp. The Original/Toned switch and the Level-matched tag are removed (they belong to A5). A **Repeat** state is visible and always on: a lit LED plus the word “Repeat”, `role="status"`, accessible name “Repeat, on”. It is not a control. The loop seam itself is not a UI element.
5. **Section On/Off switches stay** on Input gain, EQ and Drive. Off means neutral values (gain 0 dB, EQ flat, drive 0); the knob values are remembered and come back when the section is switched On. Low cut and Output guard stay Always on.
6. **Starter values and steps**, no longer labelled as placeholders: Gain 0 dB, Drive 3, Bass 0, Mid +1, Treble −1, Low cut on. Steps: gain and EQ 0.5 dB, drive 0.5. Reset returns to these values. Ranges: gain ±12 dB, EQ ±12 dB per band, drive 0–10. Coarse travel stays 8 dp per step (fine mode 32 dp per step). Full sweep is therefore **384 dp** for gain and each EQ band, and 160 dp for Drive. TalkBack: Gain `ProgressBarRangeInfo(0f, -12f..12f, steps = 47)`; Drive `ProgressBarRangeInfo(3f, 0f..10f, steps = 19)`; Mid `ProgressBarRangeInfo(1f, -12f..12f, steps = 47)` (same range and steps for Bass and Treble, with their current values).
7. **Review entry.** “Apply tone” is enabled and opens Tone directly. Visible label: **Apply tone**. TalkBack: **Apply tone, button. Opens the Tone screen to shape this take.** Markup: `aria-label="Apply tone"` and `aria-description="Opens the Tone screen to shape this take."` (the role supplies the word “button”; it is not repeated in the label). The Next line on Review now lists the real chain: “Next: an amp-style preset (input gain, low cut, EQ, drive, output guard). You can tweak it after.”

**Layout.** The five modules are full width, in chain order, so the on-screen order matches the chain. At 1x the controls still fit with no scroll (scroll area 624 of 624 dp). At 200 % they scroll above the pinned transport (`v5/mockups-v5-tone-fs200-scrolled.png` is the end state). Render checks are clean on all six frames at 1x and 200 %, including the scrolled Tone frame: no overflow, overlap, clipped text or undersized targets; 0 contrast failures among 190 checked text nodes; only Archivo and DSEG7 are used. Chain-label minimum gap: **9 dp at 1x** (Input gain–Low cut), **10.2 dp at 200 %** (Input gain–EQ), both above the 8 dp fail line. Knob sweep room: every knob still fits the 776 dp screen; the tightest is Gain at 1x, which needs 192 dp up and has 222 dp (28 dp margin).

Frames: `v5/mockups-v5-tone.png`, `mockups-v5-tone-fs200.png`, `mockups-v5-tone-fs200-scrolled.png`, `mockups-v5-review.png`, `mockups-v5-review-fs200.png`.

## A5 delta (Step 2: Sound frame)
Full spec with exact copy, states, TalkBack strings and contrast: `v5/sound-spec.md`. Source: `src/sound_v5.py`. Frames: `v5/mockups-v5-sound*.png` (9 states, each at 1× and 200 %, plus scrolled 200 % captures).
- **Replaces** the earlier Sound frame: the "Level-matched" boxed caps tag, the lever-style A/B toggle, the "Gain 0 dB · Drive 3 · Speaker · EQ Mid +1 · Guard" summary and the half-width Export block are gone. Nothing else in v5.1 changed.
- **Original / Toned** is a two-cell segmented control (52 dp cells, square corners like the other Stompbox parts). Selected = housing fill + check + bold. The switch crossfades at the current position and never restarts.
- **Level tag follows the settled measured gain.** Lit (housing box, lit LED, "LEVEL-MATCHED") only when that gain is applied; otherwise unlit (dashed outline, hollow LED), with no countdown or spinner. Unlit copy is "Matching level…" after a knob change, or "Level can't be measured" on a silent take. The matched state carries the plain sentence and a **note template** driven by the real split gain, rounded to 1 dB: "Toned is turned down about {n} dB…" or "Original is turned down about {n} dB…"; the note is omitted when no gain is needed.
- **Chain summary** lists the real chain with values (Input gain, Low cut, EQ, Drive, Output guard) and the caption "stops the sound from clipping"; it is one "Edit tone" button. **No "Speaker".** The same caption now sits on the Tone frame (it said "export" before).
- **Export WAV**: one full-width crimson block. File name: `take-<n>_amp-sim-preview_d<drive>_<HHMM>.wav` (0941 on these frames), in `Music/Riffinery`. A clash uses MediaStore's own suffix; the done frame shows the real name. Export states reuse the display window (DSEG7 rendered-time, bar from rendered samples), the yellow label plate (storage full) and an outlined Cancel / Back button.
- **Honesty:** AMP-SIM PREVIEW stays on the pinned title row, even at 200 %.
- **New render checks:** every Sound frame is run at 1× and 200 % (and scrolled at 200 %) through the overflow, overlap, clip, target-size and contrast checks; the run fails if the word "Speaker" appears in any frame.
