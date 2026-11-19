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
- **Rendered contrast** (`audit_contrast_v4.py` → `contrast-v4-rendered.md`): 544 text nodes, 0 failing, and 0 set in a wave colour.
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

## Recommendation
**Stompbox.** It is the only direction whose metaphor comes from the guitarist's own world without faking an amp. The display window gives the take a hero frame, the footswitch is a real affordance for a phone propped on a music stand, and its knobs make the Tone screen feel like gear instead of a settings form.

Risks:
- The 7-segment face must be renamed if subset, because DSEG has a Reserved Font Name.
- The light peach enclosure needs a dark variant before build.

Sleeve is the strongest graphic voice and is the fallback if Riccardo wants it bolder. Grid is the most "pro tool", but it risks reading as a DAW clone.
