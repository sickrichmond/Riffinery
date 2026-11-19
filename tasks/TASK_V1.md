# Task V1: Visual language v1 (pastel + vibrant), requested by Riccardo on 2026-11-19

**Owner:** Design Lead. **Reviewer:** PM, then Riccardo for the final sign-off. Riccardo's words: "step up the design game".
Work only in `/workspace/riffinery/design/`. This is design only, with no app code: the Android Lead applies it later, in a separate task.

## Before starting
- Install or write design skills for yourself (for example colour systems, type pairing, Material 3 theming, accessibility) and list which ones you added in your report.

## Deliverables
1. **Palette:** pastel base surfaces plus 2–3 vibrant accents, mapped to Material 3 colour roles (primary, secondary, tertiary, surface, error, …) for both light and dark themes. Give the hex values in `design/tokens/colors.json`.
2. **Fonts:** 2–3 candidate pairings (display + text, optionally mono for numbers and dB). They must avoid the faces that make an app read as "AI-generated": not Inter, Roboto (as the brand face), Poppins, Montserrat, Space Grotesk, Geist, DM Sans, Manrope, Plus Jakarta Sans or Outfit. Each candidate needs:
   - its licence (SIL OFL or equivalent, free to bundle in an Android app; nothing paid without Riccardo's approval), with a source link saved in `design/LICENSES.md`
   - glyph coverage for Italian and English, plus a legible tabular-figure option for the dB readouts.
3. **Rendered screenshots** of 3 key screens (Record, Sound A/B, Tone sheet) in each pairing, using the palette, posted in the group chat. Show light and dark versions of the screen you recommend.
4. **Accessibility evidence:** a WCAG contrast table for every text and background pair (AA ≥ 4.5:1 for body text, ≥ 3:1 for large text and UI). Pastels often fail this, so show the real numbers.
5. **Constraint:** the wireframe v1.2 layouts and copy stay as they are. This task is visual only, with no new screens or features.

## Done when
The PM has checked the licences and contrast numbers, and Riccardo has picked one pairing.
