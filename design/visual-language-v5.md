# Riffinery v5 · Stompbox on blue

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

**Contrast** (`contrast-v5.md`): 34 token pairs, 0 failing.
- Lowest text pair: white on record red, **5.88:1**. Next is the LED red on the display, 6.16:1.
- Lowest UI pair: outline on surface, **4.24:1**. Next is meterHot on meterTrack, 4.41:1.

**Rendered contrast** (`contrast-v5-rendered.md`): 152 text nodes across 4 screens at 1x and 200 %, 0 failing.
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
- **The "AMP-SIM PREVIEW" stamp also appears on Tone**, under the title. It stays on Sound as before.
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
- **Brand sheet:** `brand-v5.png` (source `src/build_brand_v5.py`). It covers palette swatches with roles and contrast, type, the logo and clear space, the icon at 512 / 96 / 48 / 24, five don'ts and three do's, and Sound and Record as the sample screens.
- **Detector:** the impeccable detector on `v5/mockups-v5-fs1.html` flags `--display-line` #2C323F on #0C1220 at 1.5:1. That colour is the unlit ghost segments behind the DSEG7 timer, which are decorative and carry no text, so it's intentionally low. The detector's other flags are padding and leading heuristics on the mockup frame. The tight-leading flag (1.2×) is on the single-line titles.
