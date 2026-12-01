# Task A4c: Tone screen with live preview

**Approved by Riccardo:** 2026-12-01 17:02 ("Yes I'm happy, keep on going"), after the A4c0 phone run.
**Why live:** on Riccardo's Xiaomi 23124RA7EO, rendering a 60 s take offline takes about 16 s, but streaming uses about 27% of each block's time (p99, battery saver on). A knob change is heard live while the take plays. Export stays an offline render (A5).
**Order:** Step 1 (Design Lead), then PM review, then Step 2 (Android Lead), then PM review, then **STOP for Riccardo**. Nobody starts Step 2 before the PM accepts Step 1. The Guitarist and the Audio ML Engineer stay idle unless the PM asks.

## Step 1: Tone design changes to match the real chain (Design Lead)
The v5 Tone frame (`design/v5/mockups-v5-tone.png`) was drawn before the DSP existed, and parts of it are now untrue. Change only what's needed, keeping the v5 look:
1. **Chain line = the real a4a-2 order:** Input gain → Low cut → EQ → Drive → Output guard.
2. **Remove the Speaker row.** There is no cabinet yet. Showing "Always on" for something that doesn't exist is a false claim.
3. **Low cut** (the 80 Hz high-pass) is a fixed row: "Always on", with no control, and a musician-word caption such as "trims phone-mic rumble". Don't write Hz/HPF in the UI.
4. **Remove the Original/Toned switch and the Level-matched tag from the transport** (they belong to A5). Keep the play/pause footswitch, the position and length display, and the AMP-SIM PREVIEW stamp. Add a visible **Repeat** state, since the take loops while you tweak (always on in A4c; show it, don't make it a control).
5. Section On/Off switches stay. Off means neutral values (gain 0 dB, EQ flat, drive 0); the knob values are remembered and come back when you switch it On again.
6. Starter values: Gain 0 dB, Drive 3, Bass 0, Mid +1, Treble −1, Low cut on. Steps: gain and EQ 0.5 dB, drive 0.5. Reset returns to these values. Remove the "placeholder" labels for these ranges, since A4 has now set them (gain ±12, EQ ±12, drive 0–10).
7. **Entry:** Review's "Apply tone" is enabled and opens Tone directly. Sound (the A/B and export screen) comes in A5. Give the exact button label and the TalkBack text.
8. Deliver the updated `mockups-v5-tone.png` and `-fs200.png`, a short "A4c delta" section in `visual-language-v5.md`, and the render checks still passing. Commit only under `design/`.

## Step 2: build it (Android Lead), after the PM accepts Step 1
1. **Tone screen** in Compose, built to the accepted Step 1 frames and `knob-spec-v5` (drag, steps, haptics, TalkBack `ProgressBarRangeInfo`). Tone settings are kept in memory for the session only; saving them comes later.
2. **Live player:** `AudioTrack` float stream (no Oboe or NDK), with processing on the playback thread, block by block, through `DspStream`. The take loops. Leaving the screen, or the app going to background, stops playback.
3. **Changing settings while playing:**
   - The UI publishes an immutable `ChainParams` snapshot. The audio thread picks it up at the next block boundary and **keeps filter and oversampling state**: no reset and no restart from silence.
   - A change of input gain ramps linearly across one block.
   - **The latency stays fixed at 86 frames whatever the settings**, so switching drive on or off never shifts the timing.
   - With unchanged settings, the output stays bit-identical to `DspChain.processMono` delayed by 86 frames.
   - Any `DspStream` API addition must not change the maths. All existing golden and stream tests stay green.
4. **Buffering:** 2–3 blocks queued ahead. State the block size and queue length, and compute the worst-case delay from a knob move to the speaker (target ≤ 250 ms, and it must be under the Design Lead's 0.5 s).
5. **Dropout counter:** read `AudioTrack.getUnderrunCount()` and the number of blocks processed late. Show them as a small caption on Tone **only in non-release builds** (BuildConfig flag), so Riccardo can report them.
6. **A `preview` build type:** the full app, non-debuggable, signed with the debug key, applicationId suffix `.preview`. It's for Riccardo's listening test, because debuggable builds slow ART down.

## Acceptance (PM checks each one)
- A. Clean clone: `./gradlew testDebugUnitTest assembleDebug assemblePreview --rerun-tasks` exits 0; the existing 91 tests pass; report the new test count.
- B. Unit tests run with an injectable sink instead of `AudioTrack`:
  - with constant settings, it's bit-exact against offline plus 86 frames, at block sizes 256 and 1024 and across a loop wrap;
  - a mid-stream change does not reset state (the output differs from a fresh stream started at that block);
  - drive off/on keeps the latency at 86;
  - the gain ramp is linear across exactly one block;
  - the snapshot is only read at block boundaries.
- C. Audio evidence: a JVM render through the same live path, with a scripted knob sequence (drive 0 → 3 → 8 → off → on, EQ mid −6 → +6, gain −6 → +6, all at fixed seconds), on the alomsound "Acoustic Guitar G-D-C" take (CC BY 4.0, already in `design/LICENSES.md`). Output to `/workspace/riffinery-shots/a4c/a4c_knob_sequence.wav` plus a JSON file listing the change times. Report the largest sample-to-sample jump at each change versus the take's own largest jump. No claims about how it sounds; Riccardo and the Guitarist will listen.
- D. Emulator: screenshots of Tone at 1x and 200% font scale, playing, plus Review with Apply tone enabled. Report the underrun and late-block counts from 2 minutes of playback with knob moves, labelled as emulator-only.
- E. APK at `/workspace/riffinery-apk/riffinery-preview-<sha>.apk`. The PM checks with aapt that debuggable=false and that the only permission added since V5B is none (RECORD_AUDIO stays).

## Out of scope: reject on sight
Sound screen, Original/Toned A/B, level matching, export, saving settings, speaker or cabinet, effects, choosing a loop region, Oboe/NDK, any DSP maths change, the drive knob remap, the font-scale reset fix, optimisation.

## Rules
opencode per OPENCODE.md for the mechanical parts. Announce before touching the repo. Commit with your own identity, using explicit paths. End-of-run template, then **STOP**.

## Amendment 2026-12-01 17:08 (team input)
- **Loop seam (Step 2):** a 15 ms equal-power crossfade on the *input* across the loop wrap, before the chain. The engine state carries across the wrap, so no pre-roll is needed per pass. Playback always starts at the take's start from a fresh state, the same as offline, so no first-start pre-roll is needed either. Test B changes: bit-exact within the first pass. Add a test that the crossfade spans exactly 15 ms of input and that the state isn't reset at the wrap. For Step 1, the Design Lead just shows Repeat; the seam is not a UI element.
- **Knob smoothing: not in A4c.** A coefficient glide is a DSP change and needs the Python reference and goldens first. A4c keeps settings applied at block boundaries in their 0.5 steps, plus the one-block input gain ramp. Acceptance C adds a **drag sweep**: drive 0→10 and EQ mid −12→+12, one 0.5 step every block, then report the largest output jump. If Riccardo or the Guitarist hears zipper noise or clicks, smoothing becomes the next task (A4d): Audio ML in Python plus goldens, then the Kotlin port.
- **A/B (A5, not now):** logged for the A5 brief.
  - The dry and processed signals run in sync, with the dry delayed by the same fixed 86 frames.
  - A ~10 ms crossfade at the current position, never restarting.
  - Level matching by measured loudness, not peak; the Audio ML Engineer designs and tests the method in Python.

## 2026-12-01 17:30: Step 1 ACCEPTED by PM (fbbb374), Step 2 GO
- One copy change, which the Android Lead builds directly with no design round-trip: Output guard caption reads **"stops the sound from clipping"** (not "the export"; there's no export in A4c and the guard also runs on playback).
- Logged for A5, not now: the Sound frame summary still lists "Speaker" and the Output guard caption there needs the same fix.

## 2026-12-01 18:15: Step 2 ACCEPTED by PM (2677ff0), stop for Riccardo
- A: PM clean clone at 2677ff0, `testDebugUnitTest assembleDebug assemblePreview --rerun-tasks` gives EXIT 0. The rebuilt preview APK's contents are identical to the delivered one; only the zip and signature bytes differ.
- B: 105 tests, 0 failures, 0 errors, 6 skipped (PM count from the XML results).
- C: jump_report covers the knob sequence and the drag sweep. Every change is accounted for: the live jump matches either the old setting held or the new one, with no extra transient. EQ mid +1→−6 gives a small step (0.632 against 0.602 held). Zipper noise or clicks are decided by ear (Riccardo and the Guitarist); if they're audible, A4d does smoothing.
- D: screenshots at 1× and 200% font scale; 0 underruns and 3 late blocks out of 5677 over 2 minutes on the emulator. The emulator take was nearly silent, so this is weak evidence; the real check is Riccardo's phone.
- E: `riffinery-preview-2677ff0.apk` (sha256 da9164d9…8b09), package com.riffinery.app.preview, debuggable=false, permissions RECORD_AUDIO plus the dynamic-receiver permission only.
- Subnormal flush (|v|<1e-60 to 0 on live filter, xRing and yRing state): ACCEPTED as a real-time guard, not a DSP change. It's live path only, offline and goldens untouched, and its effect is far below audibility (around −1200 dB). Follow-up (not blocking): add a test showing silence-then-signal stays within 1e-9 of offline.
- Noted for later: LiveChain duplicates the chain maths from DspChain/DspStream, so the two copies could drift apart. The bit-exact tests guard this; merge them when the cab and FX work starts.
