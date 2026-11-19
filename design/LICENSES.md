# Riffinery design: third-party licences

All fonts below are licensed under the **SIL Open Font License 1.1** (OFL). The OFL allows bundling the fonts in an app, including a commercial one, and redistributing them, as long as the licence text travels with them and the fonts are not sold on their own. None of the seven `OFL.txt` files declares a Reserved Font Name (checked with `grep -i "with Reserved Font Name"`: no matches), so subsetting or making static instances for the APK is allowed. Keep the `OFL.txt` next to each file you ship. Nothing here is paid.

Licence text: each font's `fonts/<dir>/OFL.txt` (copied from the google/fonts repository). Official OFL site: https://openfontlicense.org

Files were downloaded on 2026-11-19 from `https://github.com/google/fonts/tree/main/ofl/<dir>`.

| Font | Role | Designer / foundry | Licence | Licence file | Upstream source | Google Fonts | File | SHA-256 (first 16) |
|---|---|---|---|---|---|---|---|---|
| Bricolage Grotesque | A display | Mathieu Triay (Atelier Triay) | SIL OFL 1.1 | [`fonts/bricolagegrotesque/OFL.txt`](fonts/bricolagegrotesque/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/bricolagegrotesque/OFL.txt) | https://github.com/ateliertriay/bricolage | https://fonts.google.com/specimen/Bricolage+Grotesque | `fonts/bricolagegrotesque/BricolageGrotesque[opsz,wdth,wght].ttf` | `413e7357809ddd12` |
| Atkinson Hyperlegible Next | A text | Braille Institute, Applied Design Works, Elliott Scott, Megan Eiswerth, Letters From Sweden | SIL OFL 1.1 | [`fonts/atkinsonhyperlegiblenext/OFL.txt`](fonts/atkinsonhyperlegiblenext/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/atkinsonhyperlegiblenext/OFL.txt) | https://github.com/googlefonts/atkinson-hyperlegible-next | https://fonts.google.com/specimen/Atkinson+Hyperlegible+Next | `fonts/atkinsonhyperlegiblenext/AtkinsonHyperlegibleNext[wght].ttf` | `5a455d1cfa099b60` |
| Atkinson Hyperlegible Mono | A numbers | Braille Institute, Applied Design Works, Elliott Scott, Megan Eiswerth, Letters From Sweden | SIL OFL 1.1 | [`fonts/atkinsonhyperlegiblemono/OFL.txt`](fonts/atkinsonhyperlegiblemono/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/atkinsonhyperlegiblemono/OFL.txt) | https://github.com/googlefonts/atkinson-hyperlegible-next-mono | https://fonts.google.com/specimen/Atkinson+Hyperlegible+Mono | `fonts/atkinsonhyperlegiblemono/AtkinsonHyperlegibleMono[wght].ttf` | `5ce8b1698d1ded7d` |
| Familjen Grotesk | B display | Familjen STHLM AB | SIL OFL 1.1 | [`fonts/familjengrotesk/OFL.txt`](fonts/familjengrotesk/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/familjengrotesk/OFL.txt) | https://github.com/Familjen-Sthlm/Familjen-Grotesk | https://fonts.google.com/specimen/Familjen+Grotesk | `fonts/familjengrotesk/FamiljenGrotesk[wght].ttf` | `2d25fc41321a0456` |
| Instrument Sans | B text | Rodrigo Fuenzalida, Jordan Egstad (Instrument) | SIL OFL 1.1 | [`fonts/instrumentsans/OFL.txt`](fonts/instrumentsans/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/instrumentsans/OFL.txt) | https://github.com/Instrument/instrument-sans | https://fonts.google.com/specimen/Instrument+Sans | `fonts/instrumentsans/InstrumentSans[wdth,wght].ttf` | `b24f181258481695` |
| Spline Sans Mono | B numbers | Eben Sorkin, Mirko Velimirović (Sorkin Type) | SIL OFL 1.1 | [`fonts/splinesansmono/OFL.txt`](fonts/splinesansmono/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/splinesansmono/OFL.txt) | https://github.com/SorkinType/SplineSansMono | https://fonts.google.com/specimen/Spline+Sans+Mono | `fonts/splinesansmono/SplineSansMono[wght].ttf` | `e20c1df32aa2f886` |
| Recursive | C display + text + numbers | Arrow Type, Stephen Nixon | SIL OFL 1.1 | [`fonts/recursive/OFL.txt`](fonts/recursive/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/recursive/OFL.txt) | https://github.com/arrowtype/recursive | https://fonts.google.com/specimen/Recursive | `fonts/recursive/Recursive[CASL,CRSV,MONO,slnt,wght].ttf` | `653221ca467f4732` |

## Added in v4 (2026-11-19)

The statement above that no `OFL.txt` declares a Reserved Font Name covers the first seven fonts only. **DSEG7 Classic does declare one ("DSEG")**: a subset, static instance or any other modified copy shipped in the APK must be given a different font name (for example "Riffinery Seg7"), and the `OFL.txt` still has to travel with it. The four Google Fonts files below declare no Reserved Font Name (checked with the same grep). Same download date; Google Fonts files from `https://github.com/google/fonts/tree/main/ofl/<dir>`.

| Font | Role (v4 direction) | Designer / foundry | Licence | Licence file | Upstream source | Google Fonts | File | SHA-256 (first 16) |
|---|---|---|---|---|---|---|---|---|
| Archivo | Stompbox labels, headings, body | Omnibus-Type | SIL OFL 1.1 | [`fonts/archivo/OFL.txt`](fonts/archivo/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/archivo/OFL.txt) | https://github.com/Omnibus-Type/Archivo | https://fonts.google.com/specimen/Archivo | `fonts/archivo/Archivo[wdth,wght].ttf` | `0e094a7d3c7c4c25` |
| DSEG7 Classic Bold | Stompbox 7-segment readouts (digits, colon, hyphen only) | keshikan | SIL OFL 1.1, **Reserved Font Name "DSEG"** | [`fonts/dseg/OFL.txt`](fonts/dseg/OFL.txt) · [online](https://github.com/keshikan/DSEG/blob/master/DSEG-LICENSE.txt) | https://github.com/keshikan/DSEG (release v0.46) | not on Google Fonts | `fonts/dseg/DSEG7Classic-Bold.ttf` | `d16181c4eeae29e6` |
| Big Shoulders Display | Sleeve numerals and headings | Patric King (XO Type) | SIL OFL 1.1 | [`fonts/bigshouldersdisplay/OFL.txt`](fonts/bigshouldersdisplay/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/bigshouldersdisplay/OFL.txt) | https://github.com/xotypeco/big_shoulders | https://fonts.google.com/specimen/Big+Shoulders+Display | `fonts/bigshouldersdisplay/BigShouldersDisplay[wght].ttf` | `60e208dc276a1c35` |
| Chivo | Grid UI and numerals | Omnibus-Type | SIL OFL 1.1 | [`fonts/chivo/OFL.txt`](fonts/chivo/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/chivo/OFL.txt) | https://github.com/Omnibus-Type/Chivo | https://fonts.google.com/specimen/Chivo | `fonts/chivo/Chivo[wght].ttf` | `801674cbeff74901` |
| Chivo Mono | Grid values | Omnibus-Type | SIL OFL 1.1 | [`fonts/chivomono/OFL.txt`](fonts/chivomono/OFL.txt) · [online](https://github.com/google/fonts/blob/main/ofl/chivomono/OFL.txt) | https://github.com/Omnibus-Type/Chivo (mono sources) | https://fonts.google.com/specimen/Chivo+Mono | `fonts/chivomono/ChivoMono[wght].ttf` | `725256f30b7b1b25` |

Glyph notes: DSEG7 has no accented letters, no typographic minus (U+2212), plus, en/em dash or curly apostrophe, so v4 uses it for times only; signs and words stay in Archivo. Big Shoulders Display has no tabular figures; the Sleeve timer sets each digit in a fixed-width box so a running time does not jitter.

## Not fonts
- **Icons in the mockups** are drawn by the Design Lead as inline SVG (2 dp rounded stroke). There is no third-party licence.
- If the Android build uses **Material Symbols** instead, the google/material-design-icons repository is licensed under Apache License 2.0 (https://github.com/google/material-design-icons/blob/master/LICENSE, checked 2026-11-19). Apache 2.0 needs its licence notice in the app's open-source licences screen.

## Considered and rejected for licence reasons
- **Fontshare "Closed Source" fonts (ITF Free Font License v2.0, 17 Aug 2026)**: app embedding is allowed, but the licence forbids subsetting, format conversion and modification, and it is terminable by ITF (https://www.fontshare.com/licenses/itf-ffl). That's a poor fit for an APK that may need subset fonts, and it isn't OFL, which the Android Lead requires. None was used.

## Audio used as visual data (v5.1, A2b)

Used as visual data only, no audio shipped and no audio committed. The mockups' waveforms, timers, meter values and clip stamp are derived from these recordings (decoded from Freesound's HQ preview, played into the Android emulator mic and saved by the app; see `data/README.md` and `src/take_data_v5.py`).

| Title | Author | Source | Licence | Used for |
|---|---|---|---|---|
| "Acoustic Guitar G-D-C" | alomsound | https://freesound.org/people/alomsound/sounds/765330/ | CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ | v5.1 clean frames (Record, Review, Sound, Tone) |
| "Easy Soup" | Evandro.Meneses | https://freesound.org/people/Evandro.Meneses/sounds/854187/ | CC BY 4.0, https://creativecommons.org/licenses/by/4.0/ | v5.1 clipped Record frame |

Attribution text: "Acoustic Guitar G-D-C" by alomsound (https://freesound.org/people/alomsound/sounds/765330/), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); "Easy Soup" by Evandro.Meneses (https://freesound.org/people/Evandro.Meneses/sounds/854187/), licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: decoded from Ogg Vorbis to float WAV, re-recorded through the emulator mic by the app; only peak and level numbers are used here.

## v5.1 (2026-11-19): what v5 actually renders

v5 (Stompbox on blue: screens, overview, comparison, knob spec, brand sheet, logo sheet) uses **only Archivo and DSEG7 Classic Bold**, both listed above. Atkinson Hyperlegible Next and the other fonts above belong to earlier directions and are not embedded in any v5 page. Proof: `v5/fonts-rendered-sheets-v5.json`, made by `src/fonts_proof_v5.py`, lists the fonts Chrome drew each page with (DevTools `CSS.getPlatformFontsForNode`): Archivo and DSEG7 Classic only. The v4 column of `v5/compare-v4-v5.png` is a picture of the v4 screens. For the APK, ship Archivo and a renamed DSEG7 subset (Reserved Font Name), each with its `OFL.txt`.

Not legal advice: this is a reading of the licence texts above. Riccardo has the final sign-off.
