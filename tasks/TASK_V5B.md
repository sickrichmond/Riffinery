# TASK V5B — Build the v5 look into the screens that exist (Record, Review) + launcher icon

Owner: Android Lead. Status: GO after PM review of A2b (2026-11-19).
Source of truth: design/visual-language-v5.md, design/tokens-v5.json, design/v5/mockups-v5-{record,review}*.png,
design/logo/5-half-print/v5/*, design/LICENSES.md.

## In scope
1. Theme: v5 colour tokens (light only), Archivo + renamed DSEG7 subset (Reserved Font Name: rename family and
   files, ship OFL.txt for both). Archivo for all text; DSEG7 only for numerals (timer, times).
2. Record screen to v5: processing banner as cream label, DSEG7 timer + meter as the hero (-60..0 dBFS, too-loud
   zone from -3 with hatch as non-colour cue), latched "Clipped at m:ss" panel, crimson footswitch Stop/Record
   bottom-right, tune-up hint. No knobs, no live waveform.
3. Review screen to v5: waveform peaks as hero on the 48 dB log scale (change Waveform.kt + unit test for the
   mapping: 0 dBFS -> full, -48 dBFS and below -> 0, -24 dBFS -> half), clip markers at real clip events, DSEG7
   times, "Too loud in places" label when clips exist, Re-record. "Apply tone" shown disabled with honest copy
   (tone is not built yet) — no fake processing.
4. Launcher icon: adaptive icon from design/logo/5-half-print/v5 (foreground, background, monochrome), Play
   Store 512 png not needed in the APK.

## Out of scope (do NOT build)
Sound and Tone screens, knobs, Original/Toned switch, export, presets, dark theme. These come with A4/A5.

## Acceptance (all required)
- Clean clone: `./gradlew assembleDebug test` passes; report test count; new Waveform log-scale test included.
- Emulator screenshots (AVD rf34, host mic ON, rig from A2b) of Record (idle, recording with the shared strum,
  clip latched with Easy Soup) and Review (strum take, Easy Soup take with markers), each at font scale 1.0 and
  2.0, plus a side-by-side against the v5 mockups. Anything that differs from the mockup is listed, not hidden.
- Nothing clipped or overlapping at 200% font; touch targets >= 48 dp.
- TalkBack: screen-recording or screenshots with TalkBack on showing the timer, meter (value announced), clip
  panel and Stop are reachable and labelled. Unlit DSEG7 ghost segments not announced.
- Launcher: screenshots on the emulator home screen with circle and squircle masks (or the AVD default plus the
  Pixel themed-icon setting showing the monochrome layer).
- Font licences: APK assets list shows only Archivo + renamed DSEG7, each with OFL.txt.
- A2 regression: the A2b measure take of the strum re-run once with the new UI; sidecar clip_events empty and
  peak within 0.1 dB of the A2b take.
- Report with the plan's end-of-run template. STOP for PM review.

## Amendment 2026-11-19 21:40 (PM)
- Clip latch: a 4 dp record-red rim around the whole display housing, shown from the latch until Stop. The badge keeps the text and time. TalkBack announces it once, when it latches. Screenshot proof in the latched frames.
- Tune-up hint: shown only before recording starts and hidden once the take begins. Screenshot proof: idle shows it, recording does not.
- Review waveform: report-only check in V5B. State whether the strum reads as a solid block at 1.0 font scale. Don't add a loudness body in V5B; if it's needed, it goes in a later task.
- Design Lead updates mockups-v5-record*.png for the rim and the hint first. The Android Lead builds against that commit.

## Amendment 2026-11-19 21:52 (PM)
- Meter check replaces "within 1 dB on screen":
  - A JVM test of the segment mapping. Segment k lights when the peak > −60 + 1.5k dB. Cases: −2.26 lights 0–38; exactly −3.0 leaves 38 unlit; exactly −60 lights nothing; 0 dBFS lights all 40.
  - In each screenshot, the lit segment must match the take's 20 ms buffer peak, within ±1 segment where the level moves fast.
  - The TalkBack level readout must be within 1 dB of the saved WAV's buffer peak.
- Clip badge: filled #C8102E with white text (5.89:1, PM computed), and the 4 dp rim stays. The Design Lead updates the clipped frames, and Record builds against that commit.
