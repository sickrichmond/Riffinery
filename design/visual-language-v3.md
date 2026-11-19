# Riffinery visual language v3: "gear, not template"

**Owner:** Design Lead · **Task:** `tasks/TASK_V2.md` (Part 1 + Part 2) · **Date:** 2026-11-19 · **Status:** for PM review, then Riccardo picks.
**Scope:** visual only. The v1.2 layouts (element order), flow and copy are unchanged, and so are the honesty rules (the "Amp-sim preview" label, "Apply tone", no "electric"/"convert", the mic warning). The v1.x and v2 files are untouched; everything here is new `*-v3*` files or `logo/`.

## Direction
Riccardo asked for it to look less AI-made and said the visuals are a key part of the product. v2 was a clean but generic M3 app with pastel and rounded cards everywhere. v3 keeps the pastel base and the three vivid accents (berry, teal, tangerine) and takes its cues from gear you'd find in a rehearsal room: ink rules and printed labels, a faceplate with screws and grille cloth, an LED ladder meter, a footswitch-style A/B, faders with a scale, masking tape and a rubber stamp. The corners are hard (0–4 dp), and only the record button and the LEDs are round.

## Part 1: the tells, and what replaces each one
| # | Tell in v2 | Where | v3 replacement |
|---|---|---|---|
| 1 | Rounded tinted cards for everything | 16–28 dp cards on the waveform, the list row, every Tone block, the info and the hint | Ink rules and hairlines on the page, corners 0–4 dp. Only the record button and LEDs stay round |
| 2 | Pills everywhere | Badges, buttons, tags and the lock chip all at 999 dp | 4 dp buttons, a rubber-stamp AMP-SIM PREVIEW, an outlined "Always on" plate, LATER in tracked caps |
| 3 | Stacked pastel blobs | Blue info, yellow hint and peach tag, all the same radius and weight | Info becomes a footnote under a rule. The hint becomes a torn masking-tape strip, the one tactile pastel |
| 4 | Centred, symmetric composition | Timer, transport row and captions all centred | Left-aligned editorial grid: a condensed title on a 2 dp ink rule, a flush-left timer, the play button first and the time on a rule |
| 5 | Flat type hierarchy | 22 sp titles and weight 700 on everything | Bricolage Grotesque condensed (wdth 75) at weight 800 and 34 sp, tracked caps section labels with run-out rules, mono only for measurements |
| 6 | Stock M3 slider and switch | Round thumb on a pill track, pill switch | Faders with a 10-step scale and a rectangular cap with a centre line, and a square switch with an LED beside "On" |
| 7 | Smooth level bar | One rounded bar with a hatched end | A 24-segment LED ladder with the too-loud segments hatched and labelled |
| 8 | Generic dark rounded panel | A 28 dp black card for the live stage | A faceplate: 6 dp corners, four screws, and grille-cloth weave behind the live waveform |
| 9 | Two loose buttons for A/B | Separate rounded Original / Toned buttons | One joined A/B selector in an ink frame with an LED on the active side, like a footswitch box |
| 10 | Font glyphs and a bolt as icons | `→ ↔ ▾` from the font, and a lightning bolt for Toned | Drawn SVG: a patch-cable connector, a range bar and a chevron. Toned is a speaker-cab icon and Original a hand-drawn squiggle |
| 11 | Soft waveform | Rounded bars and a teardrop playhead | Square bars, a flat tape-head cap, and the waveform on a tape track between rules |
| 12 | Dashed rounded "Later" boxes | Dashed 16 dp outlines | Plain text and dashed hairline rows, with LATER printed rather than boxed |

The bolt ban only covers the logo, but I dropped the bolt from the UI anyway so the app and the mark don't fight. Colour is still never the only cue: Toned has a solid fill, the cab icon, an LED and the "Playing: Toned" label, and Original has the squiggle icon.

## Fonts (decided together with the logo, as the task asks)
**Recommendation: keep pairing A, with the display face set condensed.** There are no new fonts and no licence change.
- Display: **Bricolage Grotesque** at `wdth 75` and weight 750–800 (v2 used wdth 100 at 650–700). The condensed cut reads like amp-panel and road-case lettering, and it's also the wordmark face, outlined to paths.
- Text: **Atkinson Hyperlegible Next** (unchanged). Numbers: **Atkinson Hyperlegible Mono** (unchanged, used only for time, dB and values).
- All three are SIL OFL 1.1 and already listed in `LICENSES.md` with their `OFL.txt` files. None reserves its font name, so outlining the wordmark is allowed.
- v3 type tokens: displaySmall 40/40 · 800, headlineLarge 34/34 · 800, headlineMedium 28/30 · 800, headlineSmall 24/28 · 750, titleLarge 22/26 · 750, labelSmall 12/16 · 700 with +1.2 tracking (caps section labels). Every display style is `wdth 75`. See `tokens-v3.json`.
- B and C are not re-rendered: the task asks for the recommended pairing only.

## Colours
Every M3 role is **identical to v2**. v3 only adds extended roles, and `src/palette_v3.py` computes each one from a v2 role (`mix()` or an alias). None is typed in by hand.

| Role | Light | Dark | Derived from | Use |
|---|---|---|---|---|
| grilleWeave | `#383135` | `#1F1F1F` | mix(meterPanel → onMeterPanel, 10% / 12%) | grille-cloth threads (decoration, never behind text) |
| grilleWeaveAlt | `#2D252A` | `#0F0F0F` | mix(…, 5% / 6%) | grille-cloth ground, screws |
| tape / onTape | `#FFF0B3` / `#3D2E00` | `#4A3F00` / `#FFE57A` | pastelButter / onHintContainer | masking-tape hint strip |
| tapeEdge | `#D7C998` | `#685C29` | mix(tape → onSurface, 18%) | tape edge (decoration) |
| ruleStrong / rule | `#221A1F` / `#D8C2C9` | `#F0DEE3` / `#54434A` | onSurface / outlineVariant | 2 dp ink rules / 1 dp hairlines |
| faderTick, faderCap, faderCapLine | `#54434A`, `#221A1F`, `#FFF7FA` | `#D8C2C9`, `#F0DEE3`, `#1A1216` | onSurfaceVariant, onSurface, surface | fader scale and cap |
| ledOn / ledOff / ledToned | `#B4235A` / `#85737A` / `#E04A12` | `#FFB0CA` / `#A08C93` / `#FF8A5C` | primary / outline / waveToned | switch LED, A/B LED |
| stamp | `#B4235A` | `#FFB0CA` | primary | AMP-SIM PREVIEW stamp |

Teal (`waveOriginal`) and tangerine (`waveToned`, `ledToned`) are used only for bars, icons and LEDs, never for text. The 1 dp `rule` hairlines are decorative dividers. Nothing depends on them, and every control has its own ≥ 3:1 boundary or label.

## Contrast (generated)
- `contrast-v3.md`: 146 token pairs in both themes, from `src/palette_v3.py`, with **0 failing**. Lowest text pair: light meterHot `#FF4D5E` on meterPanel `#221A1F` = **5.24:1**. Lowest UI pair: light ledToned `#E04A12` on tertiaryContainer `#FFDBC9` = **3.15:1** (needs 3.0), then waveToned on surfaceContainer = 3.45:1.
- `contrast-v3-rendered.md`: every text/background pair actually rendered in the six v3 screens, read from Chrome's computed colours by `src/audit_contrast_v3.py`. That's 132 text elements and 30 unique pairs, **0 failing**, with the lowest at 5.24:1 (the same meterHot pair).

## Part 2: logo
See `logo/README.md` and `overview-logo-v3.png`.

## Files
| File | What |
|---|---|
| `overview-v3-part1.png` (+ `.html`) | **Part 1 overview**: the tells list, then Record / Sound / Tone before (v2) and after (v3), light and dark |
| `mockups-v3-bricolage-atkinson-{light,dark}-{s2-record,s4-sound,s5-tone}.png` | 6 "after" screens at 2× |
| `mockups-v3.html` / `mockups-v3.png` | v3 key screens, fonts embedded |
| `tokens-v3.json`, `tokens/colors-v3.json` | v3 tokens (v2's `tokens/colors.json` is untouched) |
| `contrast-v3.md`, `contrast-v3-rendered.md` | generated contrast tables |
| `overview-logo-v3.png` (+ `logo/overview-logo-v3.html`) | **Part 2 overview** |
| `logo/` | marks, previews, reference icons (see `logo/README.md`) |
| `src/palette_v3.py`, `build_mockups_v3.py`, `render_mockups_v3.py`, `audit_contrast_v3.py` | copies of the v2 scripts, changed for v3 |
| `src/build_overview_v3.py`, `render_overview_v3.py`, `build_logo_v3.py`, `render_logo_v3.py`, `check_safezone_v3.py` | new |

## Reproduce
```
cd design/src
python3 palette_v3.py                         # tokens + contrast-v3.md, exits 1 on any fail
python3 build_mockups_v3.py && /tmp/pwv/bin/python render_mockups_v3.py
/tmp/pwv/bin/python audit_contrast_v3.py      # contrast-v3-rendered.md, exits 1 on any fail
python3 build_overview_v3.py && /tmp/pwv/bin/python render_overview_v3.py
python3 build_logo_v3.py && /tmp/pwv/bin/python render_logo_v3.py && /tmp/pwv/bin/python check_safezone_v3.py
```
`build_logo_v3.py` needs fontTools (system python3 has it, and it's now also installed in /tmp/pwv).

## Skills used
- **impeccable** (v4.5.1, from the plugin cache): I followed its craft floor (no eyebrows, no pill/rounded-card defaults, drawn icons instead of Unicode glyphs, no hard offset shadows) and ran `impeccable detect` once on `mockups-v3.html`. Its findings: (a) 8 "low contrast" flags on the screen captions above the phones, read against the dark-theme screen colour rather than the page behind them. These are false positives, and the measured table shows all pairs pass. (b) "Cramped padding" on the A/B selector (deliberate: the joined segments fill the frame like a footswitch box) and on the scrim. (c) "Drive" repeated 3× in the Tone sheet. That's the v1.2 copy, kept as it is. (d) The torn-tape `clip-path` is flagged as an "organic contour" approximation. It's deliberate, a torn tape edge rather than a photo cut-out, and could be swapped for a drawn SVG edge in the app. (e) Repeating stripes, which are the too-loud hatching (the non-colour cue) and the grille cloth, both deliberate. Impeccable normally starts with a PRODUCT.md interview. I couldn't run one from here, so `TASK_V2.md`, `mvp-ux-v1.md` and Riccardo's request stood in.
- **app-font-pairing**: kept the three roles and the exclusion list. I checked in Chrome that the real faces loaded (`document.fonts` reports all three as loaded, and the title's computed `font-variation-settings` is `"wdth" 75`). It also confirmed no `→ ↔ ▾` glyphs remain in the rendered text.
- **accessible-app-color-system**: the surfaces/signals split stays, each new role has one job, every new pair is in the table, and colour is never the only cue (LED + label + icon + fill style).
