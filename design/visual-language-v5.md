# Riffinery v5.1 · Stompbox on blue

_v5.1 (19 Nov): the PM accepted the v5 direction; the fixes are listed under "v5.1 changes" below. File names keep the v5 suffix (edited in place)._

**Decision (Riccardo, 19 Nov):** "Keep the first design but put the background color of the second, update logo and brand identity accordingly with the colors."
v5 therefore takes the v4 **Stompbox** layout, type and components and puts them on **Sleeve's pale-blue surface (#DCE9FF)**. The v4 files are untouched.

## Files
- **Palette:**
  - `src/palette_v5.py` produces `tokens-v5.json`, `tokens/colors-v5.json` and `contrast-v5.md`.
  - `src/render_mockups_v5.py` produces `contrast-v5-rendered.md` and `v5/render-checks-v5.json`.
- **Screens:** `src/build_mockups_v5.py` builds them, reusing the v4 Stompbox components from `build_mockups_v4.py`. The renders are `v5/mockups-v5-{record,review,sound,tone}.png`, each with a `-fs200.png` version.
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

**Rendered contrast** (`contrast-v5-rendered.md`): 162 checked text nodes across 4 screens at 1x and 200 %, 0 failing among them. The 8 ghost-segment readouts are listed as an explicit exception (aria-hidden, not checked as text), not counted as passes.
- None of them is set in teal, tangerine or the meter colours.
- The lowest rendered text is "Recording", #FF5A6A on #0C1220, **6.16:1**.
- "Level-matched" measures #0E1420 on #DCE9FF, 15.04:1.

Only a light scheme exists so far. The dark scheme is still to design.

## Carried over from v4 (PM fixes)
- **Meter.** These are the built meter's values:
  - range −60 to 0 dBFS, linear
  - the loudest sample in each 20 ms buffer (peak, no smoothing)
  - the too-loud zone starts at −3 dBFS. It is hatched normally and solid while a clip is latched.

  The meter is drawn as 40 segments of 1.5 dB, with ticks at −60/−48/−36/−24/−12/−6/0. At 200 %, −48 and −6 are hidden.

  The value shown, −17.8 dBFS, is the take's real 20 ms peak at 0:07.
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
- The take is the synthetic A2 emulator signal. A licensed real recording may replace it once the PM scopes that.
- The take has 0 clip events, so the "Clipped at 0:04" state and the clip markers are illustrative.
- The knob haptic constants and TalkBack behaviour are not checked on a device.
- No device renders yet.

## Logo and brand (milestone 2)

- **Icon colours:** the bg layer is crimson primary #A3164D and the Half Print mark is v5 surface blue #DCE9FF, at **6.17:1**. I tried a blue bg layer first and dropped it because the icon had no edge on light wallpapers. The geometry is the unchanged `_v2` Half Print (outline-to-outline gap 6.5 dp, inside the 66 dp safe circle).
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
   - **Stripes:** two repeating gradients existed. The hazard-tape stripe on the cream warning label was decoration, so it is gone (and the unused `labelStripe` token with it). The remaining one is the **meter's hatched too-loud zone**, which is the non-colour cue for that zone (hatched while live, solid when a clip is latched) and matches the built `RecordScreen.kt`, so it stays.
   - Frame captions (outside the phone) are sentence case now; the hint row on Record has 6 dp vertical padding.
5. **Brand sheet:** the sample screens (now Record, Sound and Tone) sit in phone frames that clip to the 360 × 776 dp screen, so Stop and Export read as inside the phone.

**Impeccable after v5.1** (`v5/impeccable-v5.json`, 7 flags per file, both files the same):
- low-contrast 1.5:1 #2c323f on #0c1220: the ghost segments, a documented exception above.
- repeating-stripes-gradient (advisory): the meter hatch, kept because it carries meaning.
- cramped-padding × 3 "screen … flush on bottom": the screen's last child (gesture bar / footer blocks) meets the phone's bottom edge by design.
- tight-leading × 2 (1.2×): single-line caps labels and tags; no multi-line body text uses 1.2.
