# Riffinery visual language v2 (pastel + vibrant)

**Owner:** Design Lead · **Task:** `tasks/TASK_V1.md` · **Date:** 2026-11-19 · **Status:** proposal for PM review, then Riccardo picks a pairing.
**Scope:** visual only. The v1.2 layouts, flow and copy are unchanged, and so are the honesty rules: the "Amp-sim preview" badge, "Apply tone", no "electric"/"convert", the mic warning, the level-matched A/B (an A5 build note, not drawn here) and the toned + dry export. The v1.x files are untouched.

## Direction (in short)
Riffinery should look like a well-lit rehearsal room, not a SaaS dashboard. The surfaces are pastel (blush, mint, peach, butter, sky). Signals are loud: a berry primary for actions, teal for **Original**, tangerine for **Toned**, and a signal red for recording. Everything you need to read from a phone on a stand at about 70 cm in a dim room sits on a high-contrast ink panel: the record/stop button, timer, level meter and too-loud zone. The type is characterful but practical. Bricolage Grotesque gives the brand its voice. Atkinson Hyperlegible Next and Mono carry all the small text and the numbers, and they were designed for low-vision legibility.

## Files
| File | What |
|---|---|
| `visual-language-v2.md` | This spec |
| `tokens/colors.json` | Colours: light + dark, Material 3 roles + Riffinery extended roles, plain hex values (required by the Android Lead) |
| `tokens-v2.json` | Everything in one file: colours per theme, type scale (sp, weight, line height, letter spacing), shape radii, component sizes, font files |
| `LICENSES.md` | Licence, source link, file and hash for every font |
| `fonts/<family>/` | 7 OFL font files, each with its `OFL.txt` (+ the `METADATA.pb` from Google Fonts) |
| `contrast-v2.md` | Token-level WCAG table (106 pairs, both themes) |
| `contrast-v2-rendered.md` | Every text/background pair actually rendered in the mockups, measured from Chrome |
| `mockups-v2.html` / `mockups-v2.png` | All Demo v0 screens in pairing A, light; key screens dark; palette; type scale. Fonts are base64-embedded |
| `mockups-v2-<screen>.png` | Per screen, pairing A, light (s1-takes, s2-record, s2-review, s3-applying-tone, s4-sound, s5-tone, s6-export, states-errors) |
| `mockups-v2-pairings.html` / `.png` | Record, Sound A/B and Tone sheet in each pairing (light), plus pairing A dark |
| `mockups-v2-<pairing>-<theme>-<screen>.png` | 12 per-screen renders at 2×: `bricolage-atkinson`, `familjen-instrument`, `recursive` × light; `bricolage-atkinson` × dark |
| `mockups-v2-explore-{1,2,3}.png` | Exploration boards: the Sound screen + a type sample (Italian accents, tabular dB) for A, B, C |
| `src/palette_v2.py`, `src/build_mockups_v2.py`, `src/render_mockups_v2.py`, `src/audit_contrast_v2.py` | Reproduce everything (see "Reproduce") |

## Skills used, and what they changed
- **app-font-pairing**: set up the three roles (display / text / numbers) and the exclusion list. It made me verify `tnum` in the font files rather than assume it, check Italian glyph coverage with fontTools, and prove in the browser that the real fonts loaded. That check found that the Atkinson faces lack `→ ↔ ✓`, so the mockups now use drawn icons instead of those glyphs.
- **accessible-app-color-system**: split surfaces from signals, which is what produced the ink "stage" panel for the glanceable controls. Each accent got one job, every pair got a WCAG number in both themes, it prompted the colour-blindness simulation for Original vs Toned, and it gave the plain-hex JSON export.
- **impeccable** (Impeccable plugin v4.5.1, critique/polish pass plus its `detect` scanner, run once on the finished mockups): it flagged (1) the cream/beige surfaces as a template tell, so I moved the surface family from cream `#FFF8F2` to blush `#FFF7FA`; (2) 11 px text, so labelSmall went to 12 sp and no text is under 12 sp now; (3) the tight right edge of the hint, now padded; (4) Instrument Sans as an overused font, so pairing B is demoted; (5) emoji/Unicode glyphs used as icons (from its craft floor), now replaced by one authored SVG icon set. Its other flags were false positives or deliberate: the contrast warnings are for page labels it read against the wrong background, and the measured table shows all pairs pass; the scrim padding is an overlay; the meter's hatch stripes are the intended non-colour cue for the too-loud zone. Impeccable normally asks for a PRODUCT.md interview first. I couldn't run one inside the group chat, so `TASK_V1.md` and `mvp-ux-v1.md` stood in as the product brief.

## 1. Fonts: three pairings (all SIL OFL 1.1, free, bundle-able; details in `LICENSES.md`)
Excluded on purpose: Inter, Roboto-as-brand, Poppins, Montserrat, Open Sans, Lato, Space Grotesk, DM Sans, Manrope, Plus Jakarta Sans, Outfit, Geist, IBM Plex Sans, Nunito.
Coverage was checked with fontTools against `àèéìòù ÀÈÉÌÒÙ ç ñ ’ “ ” – — · − ° …`. Tabular figures were checked by reading the digit advance widths, with `tnum` applied where the font has it.

| | A · **recommended** | B | C |
|---|---|---|---|
| Display | **Bricolage Grotesque** (Mathieu Triay), variable opsz 12–96 · wdth 75–100 · wght 200–800 | **Familjen Grotesk** (Familjen STHLM), wght 400–700 | **Recursive** Casual (Arrow Type), CASL=1 |
| Text / UI | **Atkinson Hyperlegible Next** (Braille Institute et al.), wght 200–800 | **Instrument Sans** (Instrument), wdth 75–100 · wght 400–700 | **Recursive** Linear, CASL=0 |
| Numbers (time, dB) | **Atkinson Hyperlegible Mono**, wght 200–800 | **Spline Sans Mono** (Sorkin Type), wght 300–700 | **Recursive** MONO=1 |
| Italian + English | All 3 complete. Missing: `→ ↔ ✓` (text/mono), `↔ ✓` (display) | All complete. Missing: `↔` (Familjen), `✓` (Instrument), `→ ↔ ✓` (Spline) | Complete, including `→ ↔ ✓` |
| Tabular figures | Mono: all digits 632 units. Next has `tnum` (→ 632). Bricolage has `tnum` (→ 580) | Spline Mono: 1200 units. Familjen digits are already tabular (680) and it has `tnum`. Instrument has `tnum` (→ 600) | Digits tabular by default (600), MONO axis available |
| File size (variable TTF) | 400 + 112 + 56 KB ≈ 0.57 MB | 88 + 192 + 116 KB ≈ 0.40 MB | 2.3 MB (one file; can be cut to static instances) |
| Why it fits | Bricolage has the slightly irregular, hand-made, "gig-poster" grotesque feel of a band flyer, with optical sizes so it stays clean at 22 sp titles and gets punchier at 36 sp+. Atkinson was designed for low-vision readers: its 0/O, 1/l/I and 6/8 are unmistakable, which is exactly what you want for `−12 dB` read from a stand. The Mono matches Next, so the numbers and text feel like one family | Familjen is a tight, confident Swedish grotesque with ink-trap-like detailing that feels "design studio". Instrument Sans is calm and neutral at small sizes. Spline Mono is warm for a mono | One file with a personality dial: Casual reads like a handwritten setlist, Linear like a manual, Mono like a pedal readout. It's very coherent and the most "musical" of the three |
| Risks | Bricolage is getting fashionable in indie web design, so it may date. Atkinson Next is a little wider than average (more wrapping at 12 sp; the Sound preset summary wraps to 2 lines, which is allowed). Glyph gaps fall back to the system font: draw icons instead of using `✓` or `↔` (the copy's `→`/`↔` in Tone/Later text will fall back to the system font on device, a tiny mismatch) | Impeccable's scanner flags **Instrument Sans as overused**, so it risks the template look Riccardo wants to avoid. Familjen tops out at 700 and has no optical sizes. Spline Mono is wide (1200-unit digits), so dB columns get long | Casual can look jokey or "kids' app" if overused, so keep it to titles. The 2.3 MB file needs instancing for the APK. Casual and Linear are close enough at 14 sp that the hierarchy relies on weight |

**Recommendation: A.** It scores best on the two things this app is judged on: legibility at arm's length (Atkinson) and a voice that doesn't read as generated (Bricolage). C is the bolder alternative if Riccardo wants more personality. I'd only pick B if both A and C are rejected.

Android notes: variable fonts with axes need API 26+ (`FontVariation.Settings` in Compose). If minSdk is below 26, ship static instances (Regular 400, SemiBold 600, Bold 700 for text; 600/700 for display; Medium 500 for mono). The OFL allows this, and no Reserved Font Name is declared. Keep `OFL.txt` in the APK's licences screen.

## 2. Palette
**Idea:** pastel **surfaces** and loud **signals**. Each accent has one job:
- **Berry** `#B4235A` → `primary`: primary actions (Apply tone, Export, Share, play/pause, sliders).
- **Teal** `#00696B` / wave `#0F8A82` → `secondary`: **Original** (the untouched take). Hollow, outlined waveform bars, wave icon, "Original · untouched" tag.
- **Tangerine** `#A13D00` / wave `#E04A12` → `tertiary`: **Toned** (amp-sim preview). Solid waveform bars, bolt icon, checkmark, "Playing: Toned" label.
- **Signal red** `#D0102F` → extended `record`: record/stop only. It is not `error`, so a recording never looks like a failure, and an error never looks like recording.
- **Ink panel** `#221A1F` (dark theme: `#000000` with a `#A08C93` border) → extended `meterPanel`: the glanceable zone (timer, level meter, too-loud zone).
- Pastels: blush surfaces `#FFF7FA → #ECDBE4`, mint `#BDF3EC`, peach `#FFDBC9`, pink `#FFD9E4`, butter `#FFF0B3` (tips), sky `#D9E8FF` (mic info), honey `#FFE6A8` (too-loud warning), lilac `#E9DDFF` (empty-state art).

**Dynamic colour (Material You) is disabled.** Always use these schemes; don't derive them from the wallpaper. Otherwise Original/Toned/record lose their meaning and the contrast numbers below stop being true.

### Light theme (Material 3 roles)
| Role | Hex | | Role | Hex |
|---|---|---|---|---|
| primary | `#B4235A` | | surface | `#FFF7FA` |
| onPrimary | `#FFFFFF` | | onSurface | `#221A1F` |
| primaryContainer | `#FFD9E4` | | surfaceVariant | `#F6E1E6` |
| onPrimaryContainer | `#3E0019` | | onSurfaceVariant | `#54434A` |
| secondary | `#00696B` | | surfaceTint | `#B4235A` |
| onSecondary | `#FFFFFF` | | surfaceDim | `#E4D2DB` |
| secondaryContainer | `#BDF3EC` | | surfaceBright | `#FFF7FA` |
| onSecondaryContainer | `#00201F` | | surfaceContainerLowest | `#FFFFFF` |
| tertiary | `#A13D00` | | surfaceContainerLow | `#FCEFF5` |
| onTertiary | `#FFFFFF` | | surfaceContainer | `#F8E8F0` |
| tertiaryContainer | `#FFDBC9` | | surfaceContainerHigh | `#F2E1EA` |
| onTertiaryContainer | `#351000` | | surfaceContainerHighest | `#ECDBE4` |
| error | `#BA1A1A` | | outline | `#85737A` |
| onError | `#FFFFFF` | | outlineVariant | `#D8C2C9` |
| errorContainer | `#FFDAD6` | | inverseSurface | `#382E33` |
| onErrorContainer | `#410002` | | inverseOnSurface | `#FDEEF1` |
| background | `#FFF7FA` | | inversePrimary | `#FFB0CA` |
| onBackground | `#221A1F` | | scrim | `#000000` |

Extended (light): **waveOriginal** `#0F8A82` · **waveToned** `#E04A12` · **playhead** `#221A1F` · **record** `#D0102F` · **onRecord** `#FFFFFF` · **meterPanel** `#221A1F` · **meterPanelBorder** `#221A1F` · **meterTrack** `#3D3337` · **meterSafe** `#7BE495` · **meterHot** `#FF4D5E` · **onMeterPanel** `#FFFFFF` · **hintContainer** `#FFF0B3` · **onHintContainer** `#3D2E00` · **infoContainer** `#D9E8FF` · **onInfoContainer** `#0A2A55` · **infoAccent** `#2F5DA8` · **warnContainer** `#FFE6A8` · **onWarnContainer** `#3D2E00` · **warnAccent** `#8A5A00` · **pastelLilac** `#E9DDFF` · **pastelSky** `#D6ECFF` · **pastelButter** `#FFF0B3` · **pastelMint** `#C9F5DD`

### Dark theme (Material 3 roles), required, a first-class scheme rather than an inversion
| Role | Hex | | Role | Hex |
|---|---|---|---|---|
| primary | `#FFB0CA` | | surface | `#1A1216` |
| onPrimary | `#650030` | | onSurface | `#F0DEE3` |
| primaryContainer | `#8E1747` | | surfaceVariant | `#54434A` |
| onPrimaryContainer | `#FFD9E4` | | onSurfaceVariant | `#D8C2C9` |
| secondary | `#80D5CF` | | surfaceTint | `#FFB0CA` |
| onSecondary | `#003735` | | surfaceDim | `#1A1216` |
| secondaryContainer | `#00504F` | | surfaceBright | `#42373B` |
| onSecondaryContainer | `#BDF3EC` | | surfaceContainerLowest | `#140D10` |
| tertiary | `#FFB68F` | | surfaceContainerLow | `#231A1E` |
| onTertiary | `#571E00` | | surfaceContainer | `#271E22` |
| tertiaryContainer | `#7B2E00` | | surfaceContainerHigh | `#32282C` |
| onTertiaryContainer | `#FFDBC9` | | surfaceContainerHighest | `#3D3337` |
| error | `#FFB4AB` | | outline | `#A08C93` |
| onError | `#690005` | | outlineVariant | `#54434A` |
| errorContainer | `#93000A` | | inverseSurface | `#F0DEE3` |
| onErrorContainer | `#FFDAD6` | | inverseOnSurface | `#382E33` |
| background | `#1A1216` | | inversePrimary | `#B4235A` |
| onBackground | `#F0DEE3` | | scrim | `#000000` |

Extended (dark): **waveOriginal** `#5ED3C8` · **waveToned** `#FF8A5C` · **playhead** `#F0DEE3` · **record** `#FF5A6B` · **onRecord** `#2A0008` · **meterPanel** `#000000` · **meterPanelBorder** `#A08C93` · **meterTrack** `#3D3337` · **meterSafe** `#7BE495` · **meterHot** `#FF5A6B` · **onMeterPanel** `#FFFFFF` · **hintContainer** `#4A3F00` · **onHintContainer** `#FFE57A` · **infoContainer** `#13325C` · **onInfoContainer** `#D9E8FF` · **infoAccent** `#9DC1FF` · **warnContainer** `#4F3800` · **onWarnContainer** `#FFDEA0` · **warnAccent** `#F5BE48` · **pastelLilac** `#3A2F52` · **pastelSky** `#1F3550` · **pastelButter** `#4A3F00` · **pastelMint** `#1E4632`

Compose: put the M3 roles in `lightColorScheme(...)` / `darkColorScheme(...)` and the extended roles in a `RiffineryColors` data class provided through `staticCompositionLocalOf`. The hex values are in `tokens/colors.json`.

## 3. Type scale (Material 3 roles, pairing A)
Display, headline and titleLarge use the display face; titleMedium and below use the text face; the numeric styles use the mono. Always sp. Nothing is smaller than 12 sp (M3's labelSmall default of 11 sp was raised to 12 for arm's-length reading). Numbers that change live (time, dB) always use the mono, or `fontFeatureSettings = "tnum"`, so they don't jitter.
| Role | Font | Size (sp) | Line height (sp) | Weight | Letter spacing (sp) | Used for |
|---|---|---|---|---|---|---|
| displayLarge | Bricolage Grotesque | 57 | 64 | 700 | -0.5 | (reserved) |
| displayMedium | Bricolage Grotesque | 45 | 52 | 700 | -0.25 | (reserved) |
| displaySmall | Bricolage Grotesque | 36 | 44 | 700 | 0 | type-board headers |
| headlineLarge | Bricolage Grotesque | 32 | 40 | 700 | 0 | (reserved) |
| headlineMedium | Bricolage Grotesque | 28 | 36 | 700 | 0 | empty-state title “No takes yet” |
| headlineSmall | Bricolage Grotesque | 24 | 32 | 700 | 0 | (reserved) |
| titleLarge | Bricolage Grotesque | 22 | 28 | 600 | 0 | app bar titles, sheet titles, “Applying the amp-style preset” |
| titleMedium | Atkinson Hyperlegible Next | 16 | 24 | 700 | 0.1 | list row titles, A/B segment labels |
| titleSmall | Atkinson Hyperlegible Next | 14 | 20 | 700 | 0.1 | section labels (“Tone”, “Coming later”), block names |
| bodyLarge | Atkinson Hyperlegible Next | 16 | 24 | 400 | 0.15 | empty-state body |
| bodyMedium | Atkinson Hyperlegible Next | 14 | 20 | 400 | 0.2 | banners, cards, errors |
| bodySmall | Atkinson Hyperlegible Next | 12 | 16 | 400 | 0.3 | captions, preset summary, sub-labels |
| labelLarge | Atkinson Hyperlegible Next | 14 | 20 | 700 | 0.1 | buttons, links |
| labelMedium | Atkinson Hyperlegible Next | 12 | 16 | 700 | 0.4 | chips, “Always on”, “Later” |
| labelSmall | Atkinson Hyperlegible Next | 12 | 16 | 600 | 0.4 | AMP-SIM PREVIEW badge (caps +0.4), “Playing: Toned” |
| numericTimer | Atkinson Hyperlegible Mono | 56 | 64 | 500 | 0 | record timer 0:42 |
| numericLarge | Atkinson Hyperlegible Mono | 16 | 24 | 600 | 0 | large dB / time readouts |
| numericSmall | Atkinson Hyperlegible Mono | 12 | 16 | 500 | 0 | playhead times, slider values (0 dB, +1, −1), file names |

## 4. Shape
| Token | Corner (dp) | Used for |
|---|---|---|
| extraSmall | 6 | checkboxes (6) |
| small | 10 | snackbar, file list (8–14) |
| medium | 16 | cards, banners, tone blocks, A/B segments (16) |
| large | 24 | waveform card, big Record CTA, play button (20–24) |
| extraLarge | 32 | bottom sheet top corners, ink panel (28–32) |
| full | 999 | buttons, chips, badges, switches |

Rationale: soft, generous corners suit the pastel world. Pill-shaped buttons and chips are a clear "tap me" shape, separate from cards. The play button is a rounded square (22 dp corner), not a circle, so the Record button stays the only circle on screen: circle = record.

## 5. Iconography
- One authored set: 24 dp grid, 2 dp stroke, round caps and joins, filled only for play/pause/bolt. If the Android Lead prefers a library: **Material Symbols Rounded**, weight 400, grade 0, optical size 24 (Apache 2.0; see `LICENSES.md`).
- Fixed meanings: **wave** = Original, **bolt** = Toned / amp-sim preview, **filled circle** = record, **rounded square** = stop, **tuning fork** = tuning hint, **lock** = always on.
- No emoji and no Unicode glyphs as icons (`✓ ● 🎸 ⚠ ☑` from v1.2 are drawn now). The copy text is unchanged.

## 6. Waveform style
- Bars 3 dp wide, 2 dp gap, 1.8 dp corner, mirrored around the centre line.
- **Original:** hollow teal bars (1.6 dp outline), with a 22% teal fill on the played part.
- **Toned:** solid tangerine bars. Played part at 100%, unplayed at 42%.
- **Live (recording):** white bars at 85% on the ink panel.
- Playhead: 2 dp `playhead` line with a downward pick-shaped marker. The Original/Toned switch keeps its position (v1.2 rule).
- Shape plus colour plus icon plus label: the two versions stay different in greyscale and under every colour-blindness simulation (see §8).

## 7. Glanceable controls (stand at ~70 cm, dim room), measured
Viewing maths: 1 dp = 0.159 mm, and at 700 mm, 1 mm ≈ 4.9 arcmin. Common legibility guidance asks for about 16 to 20 arcmin of character height for text you read at a glance.
| Control | Spec | Contrast (light / dark) | Glance check |
|---|---|---|---|
| Stop/Record button | 72 dp solid `record` disc, a 4 dp surface gap, then a 4 dp `record` ring (~88 dp overall, 14 mm); `onRecord` square 26 dp | disc vs surface **5.25 / 6.07**; square vs disc **5.53 / 6.29** | ≈ 69 arcmin: the only circle and the only red, so there's nothing to confuse it with |
| Timer `0:42` | numericTimer 56 sp mono 500, white on ink | **17.00 / 21.00** | Cap height ≈ 6 mm ≈ 30 arcmin |
| “● Recording” | 16 sp bold, `meterHot` on ink | **5.24 / 6.93** | ≈ 9 arcmin: a confirmation, not the primary cue |
| Level meter | 24 dp tall, full width; `meterSafe` fill on `meterTrack` | fill vs track **7.74 / 7.74**; fill vs panel **10.82 / 13.37** | 3.8 mm ≈ 19 arcmin tall |
| Too-loud zone | Last 22% of the meter: `meterHot` 45° hatch + a 3 dp solid edge + the label “too loud zone ▾” (14 sp bold) | hatch vs track **3.75 / 4.01**; label **5.24 / 6.93** | Hot vs safe green is only **2.07** (luminance), so colour is not the cue here: the stripe pattern and the zone's fixed position carry it |
| Panel edge | Light: ink on blush; dark: `#A08C93` 2 dp border | **16.14 / 5.84** | — |
Rule: pastel is never used for a control you have to read at a glance.

## 8. Original vs Toned: not colour alone
Cues: text label, icon (wave vs bolt), checkmark on the selected segment, a 2.5 dp border and bold weight on the selection, the “Playing:” label, hollow vs solid bars, and a haptic tick (v1.2). Colour-blindness simulation (Machado 2009, full severity) of the two waveform colours, ΔE76:
| | normal | protanopia | deuteranopia | tritanopia |
|---|---|---|---|---|
| light `#0F8A82` vs `#E04A12` | 109 | 51.5 | 69.6 | 119.6 |
| dark `#5ED3C8` vs `#FF8A5C` | 90.7 | 40.1 | 55.7 | 103.2 |
The two colours have nearly the same luminance (1.04:1 light, 1.29:1 dark), so in **greyscale** they look alike. That's why the hollow vs solid bar shape is a requirement, not a decoration.

## 9. Do / Don't
| Do | Don't |
|---|---|
| Pastel on backgrounds and containers only | Pastel text, pastel meters, a pastel record button |
| Teal = Original, tangerine = Toned, everywhere (waveform, segment, tag, labels) | Use teal or tangerine for anything else |
| Red = record only; `error` for failures | Reuse record red for errors or delete actions |
| Mono or `tnum` for every changing number | Proportional digits in timers and dB values |
| Bricolage for titles (22 sp+) only | Bricolage for body or labels |
| Drawn icons from one set | Emoji or Unicode glyphs as icons |
| Keep the “AMP-SIM PREVIEW” badge high-contrast (inverse pill) | Fade or shrink the honesty badge |
| Dark theme designed and tested | Auto-invert, or Material You dynamic colour |
| Text ≥ 12 sp | 11 sp labels |

## 10. Contrast evidence
All text pairs pass AA. Body text needs ≥ 4.5:1; large text (≥ 24 px, or ≥ 18.66 px bold) and UI/graphics need ≥ 3:1. Lowest text pair: **5.24:1** (`meterHot` on the light ink panel). Lowest UI pair: **3.45:1** (Toned waveform on `surfaceContainer`). Two "decorative (info only)" rows record honestly where colour alone would *not* be enough (§7, §8).

### 10a. Every text/background pair rendered in the mockups (measured from Chrome)

| Theme | Text | Background | Size class | Ratio | Needs | Result | Screens | Examples |
|---|---|---|---|---|---|---|---|---|
| dark | `#FF5A6B` | `#000000` | body | 6.93:1 | 4.5:1 | pass | s2-record | Recording / too loud zone ▾ |
| dark | `#D8C2C9` | `#3D3337` | body | 7.23:1 | 4.5:1 | pass | s5-tone | Later |
| dark | `#FFDBC9` | `#7B2E00` | body | 7.27:1 | 4.5:1 | pass | s4-sound | Playing: Toned / Toned |
| dark | `#BDF3EC` | `#00504F` | body | 7.61:1 | 4.5:1 | pass | s5-tone | Always on |
| dark | `#650030` | `#FFB0CA` | body | 7.72:1 | 4.5:1 | pass | s4-sound | Export |
| dark | `#FFE57A` | `#4A3F00` | body | 8.36:1 | 4.5:1 | pass | s2-record | Tune up first, drive exaggerates sour no |
| dark | `#D8C2C9` | `#271E22` | body | 9.64:1 | 4.5:1 | pass | s4-sound | Gain 0 dB · Drive 6 · Speaker · EQ Mid + |
| dark | `#FFB0CA` | `#231A1E` | body | 9.95:1 | 4.5:1 | pass | s5-tone | Reset |
| dark | `#D8C2C9` | `#231A1E` | body | 10.08:1 | 4.5:1 | pass | s5-tone | Input gain → Drive → Speaker → EQ → Outp / Echo / delay |
| dark | `#D9E8FF` | `#13325C` | body | 10.34:1 | 4.5:1 | pass | s2-record | Auto-level or noise reduction may still  / This phone may be processing your mic |
| dark | `#D8C2C9` | `#1A1216` | body | 10.93:1 | 4.5:1 | pass | s2-record, s4-sound, s5-tone | 9:41 / Amp-style preset on your acoustic record / 0:20 |
| dark | `#D8C2C9` | `#140D10` | body | 11.40:1 | 4.5:1 | pass | s5-tone | level going into the amp / On / Gain |
| dark | `#F0DEE3` | `#271E22` | body | 12.56:1 | 4.5:1 | pass | s4-sound | Amp-style preset |
| dark | `#F0DEE3` | `#231A1E` | large | 13.14:1 | 3.0:1 | pass | s5-tone | Amp-style preset |
| dark | `#F0DEE3` | `#231A1E` | body | 13.14:1 | 4.5:1 | pass | s5-tone | Coming later |
| dark | `#F0DEE3` | `#1A1216` | body | 14.24:1 | 4.5:1 | pass | s2-record, s4-sound | New take / Stop / Take 3 |
| dark | `#1A1216` | `#F0DEE3` | body | 14.24:1 | 4.5:1 | pass | s4-sound | AMP-SIM PREVIEW |
| dark | `#F0DEE3` | `#140D10` | body | 14.85:1 | 4.5:1 | pass | s4-sound, s5-tone | Original / Input gain / 0 dB |
| dark | `#FFFFFF` | `#000000` | large | 21.00:1 | 3.0:1 | pass | s2-record | 0:42 |
| dark | `#FFFFFF` | `#000000` | body | 21.00:1 | 4.5:1 | pass | s2-record | Input level |
| light | `#FF4D5E` | `#221A1F` | body | 5.24:1 | 4.5:1 | pass | s2-record | Recording / too loud zone ▾ |
| light | `#B4235A` | `#F8E8F0` | body | 5.35:1 | 4.5:1 | pass | states-errors | Import instead / Discard / Back |
| light | `#FFFFFF` | `#D0102F` | body | 5.53:1 | 4.5:1 | pass | s1-takes | Record a take |
| light | `#B4235A` | `#FCEFF5` | body | 5.65:1 | 4.5:1 | pass | s5-tone, s6-export | Reset / Save to device |
| light | `#B4235A` | `#FFF7FA` | body | 5.99:1 | 4.5:1 | pass | s1-takes, s2-review, s3-applying-tone | Import audio (WAV, M4A) / Re-record / Cancel |
| light | `#FFFFFF` | `#B4235A` | body | 6.31:1 | 4.5:1 | pass | s2-review, s4-sound, s6-export, states-errors | Apply tone / Export / Share |
| light | `#54434A` | `#ECDBE4` | body | 6.94:1 | 4.5:1 | pass | s5-tone, s6-export | Later / Later (Phase 9) |
| light | `#54434A` | `#F8E8F0` | body | 7.81:1 | 4.5:1 | pass | s2-review, s3-applying-tone, s4-sound, states-errors | Next: an (input gain, drive, speaker, EQ / Your original is kept as is. / Gain 0 dB · Drive 6 · Speaker · EQ Mid + |
| light | `#54434A` | `#FCEFF5` | body | 8.25:1 | 4.5:1 | pass | s5-tone, s6-export | Input gain → Drive → Speaker → EQ → Outp / Echo / delay |
| light | `#54434A` | `#FFF7FA` | body | 8.75:1 | 4.5:1 | pass | s1-takes, s2-record, s2-review, s3-applying-tone, s4-sound, s5-tone, s6-export, states-errors | 9:41 / Play something on your acoustic. Then he / Recent takes appear here. |
| light | `#54434A` | `#FFFFFF` | body | 9.22:1 | 4.5:1 | pass | s5-tone | level going into the amp / On / Gain |
| light | `#3D2E00` | `#FFE6A8` | body | 10.78:1 | 4.5:1 | pass | s2-review | Some parts may crackle. Try again a bit  / Too loud in places / Use anyway |
| light | `#0A2A55` | `#D9E8FF` | body | 11.48:1 | 4.5:1 | pass | s2-record | Auto-level or noise reduction may still  / This phone may be processing your mic |
| light | `#3D2E00` | `#FFF0B3` | body | 11.56:1 | 4.5:1 | pass | s2-record | Tune up first, drive exaggerates sour no |
| light | `#FDEEF1` | `#382E33` | body | 11.62:1 | 4.5:1 | pass | states-errors | Couldn’t open that file. Riffinery reads |
| light | `#351000` | `#FFDBC9` | body | 13.24:1 | 4.5:1 | pass | s4-sound | Playing: Toned / Toned |
| light | `#00201F` | `#BDF3EC` | body | 14.02:1 | 4.5:1 | pass | s2-review, s5-tone | Original · untouched / Always on |
| light | `#221A1F` | `#F8E8F0` | body | 14.40:1 | 4.5:1 | pass | s2-review, s4-sound, states-errors | amp-style preset / Amp-style preset / Riffinery needs the mic to record |
| light | `#221A1F` | `#FCEFF5` | large | 15.22:1 | 3.0:1 | pass | s5-tone, s6-export | Amp-style preset / Export |
| light | `#221A1F` | `#FCEFF5` | body | 15.22:1 | 4.5:1 | pass | s5-tone, s6-export | Coming later / Toned (WAV) / Dry original (WAV) |
| light | `#221A1F` | `#FFF7FA` | body | 16.14:1 | 4.5:1 | pass | s1-takes, s2-record, s2-review, s3-applying-tone, s4-sound, states-errors | Riffinery / New take / Stop |
| light | `#221A1F` | `#FFF7FA` | large | 16.14:1 | 3.0:1 | pass | s1-takes | No takes yet |
| light | `#FFF7FA` | `#221A1F` | body | 16.14:1 | 4.5:1 | pass | s4-sound | AMP-SIM PREVIEW |
| light | `#FFFFFF` | `#221A1F` | large | 17.00:1 | 3.0:1 | pass | s2-record | 0:42 |
| light | `#FFFFFF` | `#221A1F` | body | 17.00:1 | 4.5:1 | pass | s2-record | Input level |
| light | `#221A1F` | `#FFFFFF` | body | 17.00:1 | 4.5:1 | pass | s4-sound, s5-tone, s6-export | Original / Input gain / 0 dB |

### 10b. Token-level table (both themes, generated)
| Theme | Foreground | Background | Use | Ratio | Needs | Result |
|---|---|---|---|---|---|---|
| light | onSurface `#221A1F` | surface `#FFF7FA` | text | 16.14:1 | 4.5:1 | pass |
| light | onSurface `#221A1F` | surfaceContainer `#F8E8F0` | text | 14.40:1 | 4.5:1 | pass |
| light | onSurface `#221A1F` | surfaceContainerHighest `#ECDBE4` | text | 12.80:1 | 4.5:1 | pass |
| light | onSurfaceVariant `#54434A` | surface `#FFF7FA` | text | 8.75:1 | 4.5:1 | pass |
| light | onSurfaceVariant `#54434A` | surfaceContainerHigh `#F2E1EA` | text | 7.34:1 | 4.5:1 | pass |
| light | onPrimary `#FFFFFF` | primary `#B4235A` | text | 6.31:1 | 4.5:1 | pass |
| light | onPrimaryContainer `#3E0019` | primaryContainer `#FFD9E4` | text | 13.37:1 | 4.5:1 | pass |
| light | primary `#B4235A` | surface `#FFF7FA` | text | 5.99:1 | 4.5:1 | pass |
| light | primary `#B4235A` | surfaceContainerLow `#FCEFF5` | text | 5.65:1 | 4.5:1 | pass |
| light | onSecondary `#FFFFFF` | secondary `#00696B` | text | 6.50:1 | 4.5:1 | pass |
| light | onSecondaryContainer `#00201F` | secondaryContainer `#BDF3EC` | text | 14.02:1 | 4.5:1 | pass |
| light | secondary `#00696B` | surface `#FFF7FA` | text | 6.17:1 | 4.5:1 | pass |
| light | onTertiary `#FFFFFF` | tertiary `#A13D00` | text | 6.60:1 | 4.5:1 | pass |
| light | onTertiaryContainer `#351000` | tertiaryContainer `#FFDBC9` | text | 13.24:1 | 4.5:1 | pass |
| light | tertiary `#A13D00` | surface `#FFF7FA` | text | 6.26:1 | 4.5:1 | pass |
| light | onError `#FFFFFF` | error `#BA1A1A` | text | 6.46:1 | 4.5:1 | pass |
| light | onErrorContainer `#410002` | errorContainer `#FFDAD6` | text | 13.26:1 | 4.5:1 | pass |
| light | error `#BA1A1A` | surface `#FFF7FA` | text | 6.13:1 | 4.5:1 | pass |
| light | inverseOnSurface `#FDEEF1` | inverseSurface `#382E33` | text | 11.62:1 | 4.5:1 | pass |
| light | onHintContainer `#3D2E00` | hintContainer `#FFF0B3` | text | 11.56:1 | 4.5:1 | pass |
| light | onInfoContainer `#0A2A55` | infoContainer `#D9E8FF` | text | 11.48:1 | 4.5:1 | pass |
| light | onWarnContainer `#3D2E00` | warnContainer `#FFE6A8` | text | 10.78:1 | 4.5:1 | pass |
| light | record `#D0102F` | surface `#FFF7FA` | text | 5.25:1 | 4.5:1 | pass |
| light | onMeterPanel `#FFFFFF` | meterPanel `#221A1F` | text | 17.00:1 | 4.5:1 | pass |
| light | meterHot `#FF4D5E` | meterPanel `#221A1F` | text | 5.24:1 | 4.5:1 | pass |
| light | outline `#85737A` | surface `#FFF7FA` | UI / graphic | 4.21:1 | 3.0:1 | pass |
| light | outline `#85737A` | surfaceContainerLow `#FCEFF5` | UI / graphic | 3.97:1 | 3.0:1 | pass |
| light | primary `#B4235A` | surface `#FFF7FA` | UI / graphic | 5.99:1 | 3.0:1 | pass |
| light | waveOriginal `#0F8A82` | surface `#FFF7FA` | UI / graphic | 4.00:1 | 3.0:1 | pass |
| light | waveOriginal `#0F8A82` | surfaceContainer `#F8E8F0` | UI / graphic | 3.57:1 | 3.0:1 | pass |
| light | waveToned `#E04A12` | surface `#FFF7FA` | UI / graphic | 3.87:1 | 3.0:1 | pass |
| light | waveToned `#E04A12` | surfaceContainer `#F8E8F0` | UI / graphic | 3.45:1 | 3.0:1 | pass |
| light | playhead `#221A1F` | surfaceContainer `#F8E8F0` | UI / graphic | 14.40:1 | 3.0:1 | pass |
| light | record `#D0102F` | surface `#FFF7FA` | UI / graphic | 5.25:1 | 3.0:1 | pass |
| light | onRecord `#FFFFFF` | record `#D0102F` | UI / graphic | 5.53:1 | 3.0:1 | pass |
| light | meterSafe `#7BE495` | meterTrack `#3D3337` | UI / graphic | 7.74:1 | 3.0:1 | pass |
| light | meterHot `#FF4D5E` | meterTrack `#3D3337` | UI / graphic | 3.75:1 | 3.0:1 | pass |
| light | meterTrack `#3D3337` | meterPanel `#221A1F` | decorative (info only) | 1.40:1 | – | n/a |
| light | meterPanelBorder `#221A1F` | surface `#FFF7FA` | UI / graphic | 16.14:1 | 3.0:1 | pass |
| light | infoAccent `#2F5DA8` | infoContainer `#D9E8FF` | UI / graphic | 5.21:1 | 3.0:1 | pass |
| light | warnAccent `#8A5A00` | warnContainer `#FFE6A8` | UI / graphic | 4.84:1 | 3.0:1 | pass |
| light | onSurfaceVariant `#54434A` | surfaceContainerLow `#FCEFF5` | text | 8.25:1 | 4.5:1 | pass |
| light | onSurfaceVariant `#54434A` | surfaceContainer `#F8E8F0` | text | 7.81:1 | 4.5:1 | pass |
| light | onSurfaceVariant `#54434A` | surfaceContainerHighest `#ECDBE4` | text | 6.94:1 | 4.5:1 | pass |
| light | onSurfaceVariant `#54434A` | surfaceContainerLowest `#FFFFFF` | text | 9.22:1 | 4.5:1 | pass |
| light | surface `#FFF7FA` | onSurface `#221A1F` | text | 16.14:1 | 4.5:1 | pass |
| light | onSurface `#221A1F` | surfaceContainerLowest `#FFFFFF` | text | 17.00:1 | 4.5:1 | pass |
| light | onSurface `#221A1F` | surfaceContainerLow `#FCEFF5` | text | 15.22:1 | 4.5:1 | pass |
| light | tertiary `#A13D00` | tertiaryContainer `#FFDBC9` | UI / graphic | 5.10:1 | 3.0:1 | pass |
| light | waveOriginal `#0F8A82` | surfaceContainerLow `#FCEFF5` | UI / graphic | 3.78:1 | 3.0:1 | pass |
| light | onRecord `#FFFFFF` | record `#D0102F` | text | 5.53:1 | 4.5:1 | pass |
| light | meterHot `#FF4D5E` | meterSafe `#7BE495` | decorative (info only) | 2.07:1 | – | n/a |
| light | waveOriginal `#0F8A82` | waveToned `#E04A12` | decorative (info only) | 1.04:1 | – | n/a |
| dark | onSurface `#F0DEE3` | surface `#1A1216` | text | 14.24:1 | 4.5:1 | pass |
| dark | onSurface `#F0DEE3` | surfaceContainer `#271E22` | text | 12.56:1 | 4.5:1 | pass |
| dark | onSurface `#F0DEE3` | surfaceContainerHighest `#3D3337` | text | 9.42:1 | 4.5:1 | pass |
| dark | onSurfaceVariant `#D8C2C9` | surface `#1A1216` | text | 10.93:1 | 4.5:1 | pass |
| dark | onSurfaceVariant `#D8C2C9` | surfaceContainerHigh `#32282C` | text | 8.46:1 | 4.5:1 | pass |
| dark | onPrimary `#650030` | primary `#FFB0CA` | text | 7.72:1 | 4.5:1 | pass |
| dark | onPrimaryContainer `#FFD9E4` | primaryContainer `#8E1747` | text | 6.89:1 | 4.5:1 | pass |
| dark | primary `#FFB0CA` | surface `#1A1216` | text | 10.78:1 | 4.5:1 | pass |
| dark | primary `#FFB0CA` | surfaceContainerLow `#231A1E` | text | 9.95:1 | 4.5:1 | pass |
| dark | onSecondary `#003735` | secondary `#80D5CF` | text | 7.72:1 | 4.5:1 | pass |
| dark | onSecondaryContainer `#BDF3EC` | secondaryContainer `#00504F` | text | 7.61:1 | 4.5:1 | pass |
| dark | secondary `#80D5CF` | surface `#1A1216` | text | 10.80:1 | 4.5:1 | pass |
| dark | onTertiary `#571E00` | tertiary `#FFB68F` | text | 7.76:1 | 4.5:1 | pass |
| dark | onTertiaryContainer `#FFDBC9` | tertiaryContainer `#7B2E00` | text | 7.27:1 | 4.5:1 | pass |
| dark | tertiary `#FFB68F` | surface `#1A1216` | text | 10.81:1 | 4.5:1 | pass |
| dark | onError `#690005` | error `#FFB4AB` | text | 7.72:1 | 4.5:1 | pass |
| dark | onErrorContainer `#FFDAD6` | errorContainer `#93000A` | text | 7.24:1 | 4.5:1 | pass |
| dark | error `#FFB4AB` | surface `#1A1216` | text | 10.83:1 | 4.5:1 | pass |
| dark | inverseOnSurface `#382E33` | inverseSurface `#F0DEE3` | text | 10.12:1 | 4.5:1 | pass |
| dark | onHintContainer `#FFE57A` | hintContainer `#4A3F00` | text | 8.36:1 | 4.5:1 | pass |
| dark | onInfoContainer `#D9E8FF` | infoContainer `#13325C` | text | 10.34:1 | 4.5:1 | pass |
| dark | onWarnContainer `#FFDEA0` | warnContainer `#4F3800` | text | 8.54:1 | 4.5:1 | pass |
| dark | record `#FF5A6B` | surface `#1A1216` | text | 6.07:1 | 4.5:1 | pass |
| dark | onMeterPanel `#FFFFFF` | meterPanel `#000000` | text | 21.00:1 | 4.5:1 | pass |
| dark | meterHot `#FF5A6B` | meterPanel `#000000` | text | 6.93:1 | 4.5:1 | pass |
| dark | outline `#A08C93` | surface `#1A1216` | UI / graphic | 5.84:1 | 3.0:1 | pass |
| dark | outline `#A08C93` | surfaceContainerLow `#231A1E` | UI / graphic | 5.39:1 | 3.0:1 | pass |
| dark | primary `#FFB0CA` | surface `#1A1216` | UI / graphic | 10.78:1 | 3.0:1 | pass |
| dark | waveOriginal `#5ED3C8` | surface `#1A1216` | UI / graphic | 10.18:1 | 3.0:1 | pass |
| dark | waveOriginal `#5ED3C8` | surfaceContainer `#271E22` | UI / graphic | 8.98:1 | 3.0:1 | pass |
| dark | waveToned `#FF8A5C` | surface `#1A1216` | UI / graphic | 7.92:1 | 3.0:1 | pass |
| dark | waveToned `#FF8A5C` | surfaceContainer `#271E22` | UI / graphic | 6.98:1 | 3.0:1 | pass |
| dark | playhead `#F0DEE3` | surfaceContainer `#271E22` | UI / graphic | 12.56:1 | 3.0:1 | pass |
| dark | record `#FF5A6B` | surface `#1A1216` | UI / graphic | 6.07:1 | 3.0:1 | pass |
| dark | onRecord `#2A0008` | record `#FF5A6B` | UI / graphic | 6.29:1 | 3.0:1 | pass |
| dark | meterSafe `#7BE495` | meterTrack `#3D3337` | UI / graphic | 7.74:1 | 3.0:1 | pass |
| dark | meterHot `#FF5A6B` | meterTrack `#3D3337` | UI / graphic | 4.01:1 | 3.0:1 | pass |
| dark | meterTrack `#3D3337` | meterPanel `#000000` | decorative (info only) | 1.73:1 | – | n/a |
| dark | meterPanelBorder `#A08C93` | surface `#1A1216` | UI / graphic | 5.84:1 | 3.0:1 | pass |
| dark | infoAccent `#9DC1FF` | infoContainer `#13325C` | UI / graphic | 7.02:1 | 3.0:1 | pass |
| dark | warnAccent `#F5BE48` | warnContainer `#4F3800` | UI / graphic | 6.50:1 | 3.0:1 | pass |
| dark | onSurfaceVariant `#D8C2C9` | surfaceContainerLow `#231A1E` | text | 10.08:1 | 4.5:1 | pass |
| dark | onSurfaceVariant `#D8C2C9` | surfaceContainer `#271E22` | text | 9.64:1 | 4.5:1 | pass |
| dark | onSurfaceVariant `#D8C2C9` | surfaceContainerHighest `#3D3337` | text | 7.23:1 | 4.5:1 | pass |
| dark | onSurfaceVariant `#D8C2C9` | surfaceContainerLowest `#140D10` | text | 11.40:1 | 4.5:1 | pass |
| dark | surface `#1A1216` | onSurface `#F0DEE3` | text | 14.24:1 | 4.5:1 | pass |
| dark | onSurface `#F0DEE3` | surfaceContainerLowest `#140D10` | text | 14.85:1 | 4.5:1 | pass |
| dark | onSurface `#F0DEE3` | surfaceContainerLow `#231A1E` | text | 13.14:1 | 4.5:1 | pass |
| dark | tertiary `#FFB68F` | tertiaryContainer `#7B2E00` | UI / graphic | 5.53:1 | 3.0:1 | pass |
| dark | waveOriginal `#5ED3C8` | surfaceContainerLow `#231A1E` | UI / graphic | 9.39:1 | 3.0:1 | pass |
| dark | onRecord `#2A0008` | record `#FF5A6B` | text | 6.29:1 | 4.5:1 | pass |
| dark | meterHot `#FF5A6B` | meterSafe `#7BE495` | decorative (info only) | 1.93:1 | – | n/a |
| dark | waveOriginal `#5ED3C8` | waveToned `#FF8A5C` | decorative (info only) | 1.29:1 | – | n/a |

## Reproduce
```
cd /workspace/riffinery/design/src
python3 palette_v2.py                 # tokens/colors.json, tokens-v2.json, contrast-v2.md (exit 1 if any pair fails)
python3 build_mockups_v2.py           # mockups-v2.html (fonts embedded), mockups-v2-pairings.html
/tmp/pwv/bin/python render_mockups_v2.py   # all PNGs + font-loaded check + overflow check
/tmp/pwv/bin/python audit_contrast_v2.py   # contrast-v2-rendered.md (exit 1 if any pair fails)
python3 build_doc_v2.py               # this file
```
Last run (2026-11-19): 106 token pairs with 0 failing; 437 rendered text elements → 46 unique pairs with 0 failing; overflow check `[]` on both pages; all 7 font faces `loaded`, and text measured in each face has the same width whatever the fallback, and differs from the fallback fonts, so the real fonts are rendering.

## Limitations
- These are browser renders of HTML mockups at 360 × 776 dp, not emulator screenshots. Real Android text rendering, font-scale 1.3 and Material component metrics still need checking in the A5 build.
- The "Level-matched" label on the A/B switch is an A5 build note (PM decision) and isn't drawn here, as agreed.
- The legibility angles in §7 are estimates from dp maths, not a user test. A quick stand test with the Skeptical Guitarist in a dim room would confirm them.
