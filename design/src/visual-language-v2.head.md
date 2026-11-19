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
