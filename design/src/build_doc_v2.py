"""Assemble ../visual-language-v2.md from the hand-written head + generated tables. Run after palette_v2.py and audit_contrast_v2.py."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import palette_v2 as P
S = pathlib.Path(__file__).resolve().parent; D = S.parent
head = (S / "visual-language-v2.head.md").read_text()

fonts = r'''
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
'''

def ctable(th, base, ext):
    rows = ["| Role | Hex | | Role | Hex |", "|---|---|---|---|---|"]
    items = list(base.items()); half = (len(items) + 1) // 2
    for i in range(half):
        a = items[i]; b = items[i + half] if i + half < len(items) else ("", "")
        rows.append(f"| {a[0]} | `{a[1]}` | | {b[0]} | {('`'+b[1]+'`') if b[1] else ''} |")
    rows += ["", f"Extended ({th}): " + " · ".join(f"**{k}** `{v}`" for k, v in ext.items())]
    return "\n".join(rows)

palette = f'''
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
{ctable("light", P.LIGHT, P.LIGHT_EXT)}

### Dark theme (Material 3 roles), required, a first-class scheme rather than an inversion
{ctable("dark", P.DARK, P.DARK_EXT)}

Compose: put the M3 roles in `lightColorScheme(...)` / `darkColorScheme(...)` and the extended roles in a `RiffineryColors` data class provided through `staticCompositionLocalOf`. The hex values are in `tokens/colors.json`.
'''

def ttable():
    rows = ["| Role | Font | Size (sp) | Line height (sp) | Weight | Letter spacing (sp) | Used for |", "|---|---|---|---|---|---|---|"]
    use = {"displayLarge": "(reserved)", "displayMedium": "(reserved)", "displaySmall": "type-board headers", "headlineLarge": "(reserved)", "headlineMedium": "empty-state title “No takes yet”",
           "headlineSmall": "(reserved)", "titleLarge": "app bar titles, sheet titles, “Applying the amp-style preset”", "titleMedium": "list row titles, A/B segment labels",
           "titleSmall": "section labels (“Tone”, “Coming later”), block names", "bodyLarge": "empty-state body", "bodyMedium": "banners, cards, errors", "bodySmall": "captions, preset summary, sub-labels",
           "labelLarge": "buttons, links", "labelMedium": "chips, “Always on”, “Later”", "labelSmall": "AMP-SIM PREVIEW badge (caps +0.4), “Playing: Toned”",
           "numericTimer": "record timer 0:42", "numericLarge": "large dB / time readouts", "numericSmall": "playhead times, slider values (0 dB, +1, −1), file names"}
    fam = {k: v["family"] for k, v in P.FONTS.items()}
    for k, (f, s, lh, w, ls) in {**P.TYPE, **P.TYPE_EXT}.items():
        rows.append(f"| {k} | {fam[f]} | {s} | {lh} | {w} | {ls} | {use.get(k,'')} |")
    return "\n".join(rows)

rest = f'''
## 3. Type scale (Material 3 roles, pairing A)
Display, headline and titleLarge use the display face; titleMedium and below use the text face; the numeric styles use the mono. Always sp. Nothing is smaller than 12 sp (M3's labelSmall default of 11 sp was raised to 12 for arm's-length reading). Numbers that change live (time, dB) always use the mono, or `fontFeatureSettings = "tnum"`, so they don't jitter.
{ttable()}

## 4. Shape
| Token | Corner (dp) | Used for |
|---|---|---|
{chr(10).join(f"| {k} | {v} | " + {"extraSmall":"checkboxes (6)","small":"snackbar, file list (8–14)","medium":"cards, banners, tone blocks, A/B segments (16)","large":"waveform card, big Record CTA, play button (20–24)","extraLarge":"bottom sheet top corners, ink panel (28–32)","full":"buttons, chips, badges, switches"}[k] + " |" for k, v in P.SHAPE.items())}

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
| Stop/Record button | 72 dp solid `record` disc, a 4 dp surface gap, then a 4 dp `record` ring (~88 dp overall, 14 mm); `onRecord` square 26 dp | disc vs surface **{P.ratio(P.LIGHT_EXT["record"],P.LIGHT["surface"]):.2f} / {P.ratio(P.DARK_EXT["record"],P.DARK["surface"]):.2f}**; square vs disc **{P.ratio(P.LIGHT_EXT["onRecord"],P.LIGHT_EXT["record"]):.2f} / {P.ratio(P.DARK_EXT["onRecord"],P.DARK_EXT["record"]):.2f}** | ≈ 69 arcmin: the only circle and the only red, so there's nothing to confuse it with |
| Timer `0:42` | numericTimer 56 sp mono 500, white on ink | **{P.ratio(P.LIGHT_EXT["onMeterPanel"],P.LIGHT_EXT["meterPanel"]):.2f} / {P.ratio(P.DARK_EXT["onMeterPanel"],P.DARK_EXT["meterPanel"]):.2f}** | Cap height ≈ 6 mm ≈ 30 arcmin |
| “● Recording” | 16 sp bold, `meterHot` on ink | **{P.ratio(P.LIGHT_EXT["meterHot"],P.LIGHT_EXT["meterPanel"]):.2f} / {P.ratio(P.DARK_EXT["meterHot"],P.DARK_EXT["meterPanel"]):.2f}** | ≈ 9 arcmin: a confirmation, not the primary cue |
| Level meter | 24 dp tall, full width; `meterSafe` fill on `meterTrack` | fill vs track **{P.ratio(P.LIGHT_EXT["meterSafe"],P.LIGHT_EXT["meterTrack"]):.2f} / {P.ratio(P.DARK_EXT["meterSafe"],P.DARK_EXT["meterTrack"]):.2f}**; fill vs panel **{P.ratio(P.LIGHT_EXT["meterSafe"],P.LIGHT_EXT["meterPanel"]):.2f} / {P.ratio(P.DARK_EXT["meterSafe"],P.DARK_EXT["meterPanel"]):.2f}** | 3.8 mm ≈ 19 arcmin tall |
| Too-loud zone | Last 22% of the meter: `meterHot` 45° hatch + a 3 dp solid edge + the label “too loud zone ▾” (14 sp bold) | hatch vs track **{P.ratio(P.LIGHT_EXT["meterHot"],P.LIGHT_EXT["meterTrack"]):.2f} / {P.ratio(P.DARK_EXT["meterHot"],P.DARK_EXT["meterTrack"]):.2f}**; label **{P.ratio(P.LIGHT_EXT["meterHot"],P.LIGHT_EXT["meterPanel"]):.2f} / {P.ratio(P.DARK_EXT["meterHot"],P.DARK_EXT["meterPanel"]):.2f}** | Hot vs safe green is only **{P.ratio(P.LIGHT_EXT["meterHot"],P.LIGHT_EXT["meterSafe"]):.2f}** (luminance), so colour is not the cue here: the stripe pattern and the zone's fixed position carry it |
| Panel edge | Light: ink on blush; dark: `#A08C93` 2 dp border | **{P.ratio(P.LIGHT_EXT["meterPanelBorder"],P.LIGHT["surface"]):.2f} / {P.ratio(P.DARK_EXT["meterPanelBorder"],P.DARK["surface"]):.2f}** | — |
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
''' 
rendered = (D / "contrast-v2-rendered.md").read_text().split("\n", 3)[3]
token = (D / "contrast-v2.md").read_text().split("\n", 2)[2]
tail = '''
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
'''
(D / "visual-language-v2.md").write_text(head + fonts + palette + rest + rendered + "\n### 10b. Token-level table (both themes, generated)\n" + token + tail, encoding="utf-8")
print("ok")
