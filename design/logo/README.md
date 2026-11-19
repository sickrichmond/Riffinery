# Riffinery logo exploration (task V2, Part 2)

**Overview:** `../overview-logo-v3.png`. Built by `../src/build_logo_v3.py`, rendered by `../src/render_logo_v3.py`, safe zone measured by `../src/check_safezone_v3.py`.

Every mark is hand-written SVG path data in `build_logo_v3.py`. Nothing is stock, generated, traced or third-party. Every direction comes from one idea: **a rough take turning into a finished one**. None uses a pick, headstock, lightning bolt, Les Paul/Strat outline or flames. Colours are tokens from `palette_v3.py`.

| # | Direction | Idea (one sentence) | bg / fg (contrast) | Farthest ink from centre |
|---|---|---|---|---|
| 1 | Take Line | One pen stroke: a loose cursive loop, the idea you hum into the phone, runs straight into a single ruled line, the take that's done. | primary `#B4235A` / surface `#FFF7FA` (5.99:1) | 31.6 dp |
| 2 | Rough Ring | A ring sketched by hand, overshooting where the pen started, around a solid pressed disc: the rough idea circled, with the record at its centre. | onSurface `#221A1F` / meterHot `#FF4D5E` (5.24:1) | 30.5 dp |
| 3 | Inked r | A lowercase r whose stem is still three pencil strokes while its shoulder is already inked and cut square, a letter caught between sketch and print. | tertiaryContainer `#FFDBC9` / onSurface `#221A1F` (13.13:1) | 29.5 dp |
| 4 | Torn Tape | The strip of masking tape you label a demo with, torn by hand on one end and cut clean on the other, with a stencilled R like a road case. | secondary `#00696B` / tape `#FFF0B3` (5.68:1) | 30.2 dp |
| 5 | Half Print | Level bars split at the playhead: the ones already played are crisp solid blocks, and the ones still to come are wobbly hand-drawn outlines, so the mark reads as a sketch being printed. | primaryContainer `#FFD9E4` / primary `#B4235A` (4.90:1) | 32.7 dp |

All five sit inside the 66 dp safe circle (≤ 33 dp from the centre, measured on a 10× render).

## Files per direction (`<n>-<slug>/`)
- `ic_fg.svg`, `ic_bg.svg`: adaptive-icon layers on the 108 dp canvas, with explicit colours (no `currentColor`) for Android Studio's Vector Asset import. Only paths, rects, circles, group transforms and `evenodd` are used, all of which vector drawables support.
- `ic_mono.svg`: the monochrome (themed-icon) layer, one flat colour.
- `adaptive_preview.svg`: both layers with the 72 dp viewport and the 66 dp safe circle drawn in.
- `wordmark_light.svg`, `wordmark_dark.svg`: mark + "Riffinery" in Bricolage Grotesque (SIL OFL 1.1, listed in `../LICENSES.md`) at wdth 75 / wght 800, **outlined to paths**, so the SVG needs no font.
- `preview_masks_mono_wordmark.png`: layers, then circle / squircle / teardrop masks at 192 and 48 px, themed icon light/dark at 96 and 48 px, the mono layer at 48 px shown at 4× (nearest neighbour), and the wordmarks.
- `mono_48dp_circle.png` (+ `_x4`): the mono layer rendered at 48 px, 1×, circle-cropped. I checked each one by eye.
- `compare_real_apps.png`: the mark beside 10 real app icons, all at 96 px.

## Monochrome at 48 dp (checked by eye on `mono_48dp_circle_x4.png`)
- 1 Take Line: the loop and the line both read. The loop stays open.
- 2 Rough Ring: the strongest at 48. The ring, the gap and the disc are all clear.
- 3 Inked r: reads as "r", but at 48 px the gaps between the three pencil strokes nearly close, so the sketch detail mostly shows from 96 px up. The letter itself doesn't depend on it.
- 4 Torn Tape: the R and the torn edge read. The 2.4 dp stencil gaps blur at 48, but the letter doesn't depend on them.
- 5 Half Print: the bars read, and the outlines stay hollow but get small. The sketch-versus-print idea is the weakest of the five at 48.

## Collision check (real store icons, viewed side by side at 96 px)
Checked: GarageBand, BandLab, Fender Tune (Fender Guitar Tuner), Fender Tone, GuitarTuna, Yousician, BIAS FX 2, Ultimate Guitar, Spotify, SoundCloud. Sources are in `reference/README.md`.
- None of the five copies any of them. The set itself is mostly guitar clichés (GarageBand's guitar, GuitarTuna's pick, Yousician and Fender Tune's headstocks, BIAS's knob), which these marks avoid.
- 1 Take Line: closest to **BandLab** (a single white line glyph on red). The shapes differ, but a white stroke on a red/berry field is a similar feel.
- 2 Rough Ring: no match in the set. **Risk:** generic "record" buttons in voice-recorder apps (not checked). The hand-drawn ring is what separates it.
- 3 Inked r: no match. Ultimate Guitar is the only other letter mark (a yellow G on black), and the two aren't alike.
- 4 Torn Tape: no match. Nothing in the set uses a label or tape shape.
- 5 Half Print: closest to **SoundCloud** (vertical bars) and to generic equaliser icons. This is the highest collision risk.

## Recommendation
**4 Torn Tape**, with **2 Rough Ring** as the runner-up. Torn Tape is the most ownable: nothing in the category looks like it, it ties straight into the v3 UI (the tape hint, stencil and road-case cues), it reads in one colour at 48 px, and torn-to-clean says "rough demo becomes a finished take" without any guitar imagery. Rough Ring is the most legible at small sizes but closer to generic record buttons.

## Not verified
- I haven't converted these to Android vector drawables or seen them on a real launcher. The masks are simulated: circle, n=4 superellipse squircle, and a teardrop with three 36 dp corners and one 8 dp corner.
- The themed-icon tints in the previews come from our own tokens. On a real phone Android derives them from the wallpaper.
- No trademark search was done beyond this visual check of 10 icons.

## Git note (2026-11-19)
`*/compare_real_apps.png` and `../overview-logo-v3.png` show real store icons next to our marks, so they are kept local and out of git (see `design/.gitignore`). `overview-logo-v3.html` stays in git: it only links to `reference/` by path and embeds no third-party image.
