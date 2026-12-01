# TASK A5: A/B comparison and WAV export (split into small steps, one at a time)

Riccardo approved A4c on 2026-12-01 18:56 ("Great job guys keep on going"). A4d (knob smoothing) is parked: it only goes ahead if someone actually hears a click or zipper noise (in a4c_knob_sequence.wav, a4c_drag_sweep.wav or on the phone). The only measured step so far is EQ mid +1 → −6 (0.632 against 0.602 held).

Planned steps; each one stops for PM review before the next:
1. **(now) Audio ML: level-matching method in Python.**
2. Design Lead: the Sound frame (A/B switch, export, the "Speaker" and guard-caption fixes).
3. Android Lead: A/B in the live player, using Step 1's goldens.
4. Android Lead: WAV export (offline render, never overwrites the original).

## Step 1 (Audio ML Engineer): loudness match for A/B
Goal: when the user flips between Original and Toned, both play at the same perceived loudness, so the toned version doesn't win just by being louder.

Deliver in the Python prototype only:
- A function that returns the gain in dB to apply to the processed signal so its loudness matches the dry. Use ITU-R BS.1770 integrated loudness (K-weighting plus gating), written with numpy/scipy. If you'd rather use a library, name it and its licence first; no new dependency without PM approval.
- The function must be defined for the edge cases:
  - Silent or near-silent takes: no infinite or NaN gain; the result is 0 dB or clamped.
  - Takes shorter than one 400 ms gating block.
  - A gain clamp, which you propose with a reason.
- A short proposal (≤ 1 page, `docs/ab_level_match.md`) answering:
  - Is the gain measured on the whole take's offline render with the current settings?
  - How does it update while the knobs are moving (for example, recomputed when the knobs settle), and what does that cost on the Xiaomi? Base the cost on the A4c0 numbers; don't guess.
  - How does the gain avoid pushing the toned signal past the −1 dBFS guard?
  - The A/B timing already agreed: dry delayed by 86 frames, ~10 ms crossfade, never restarts.

## Acceptance
- A. `pytest` passes. Give the exact command and the counts.
- B. A test on a known signal (pink noise or a sine) scaled by a known gain recovers that gain within ±0.1 dB, and the BS.1770 implementation passes at least one published reference value (cite the source).
- C. Edge-case tests for silence, a take under 400 ms, and the clamp.
- D. A table for the alomsound take (CC BY 4.0) with the starter setting plus the 8 golden settings: dry LUFS, processed LUFS, match gain and the processed peak after the gain. Save it as JSON goldens for the Kotlin port.
- E. A level-matched A/B pair (WAV) for the starter setting, so a person can check the levels by ear. Say plainly that nobody on the team has listened unless a human did.
- F. Only Python and docs change. `apps/android` is untouched, and existing goldens are unchanged.

## Out of scope
The Kotlin port, UI, crossfade code, export, knob smoothing, any change to the DSP chain.

## Rules
Announce before touching the repo. Commit with your own identity, using explicit paths. End-of-run template, then **STOP**. Everyone else stays idle.

## 2026-12-01 19:15: Step 1 ACCEPTED by PM (5a65140)
- PM reproduction in a clean clone with a fresh venv (`pip install -e ".[audio,dev]"`): **190 passed, 1 skipped**. The skipped test is `tests/test_loudness.py:129`, "local-only take not present". The alomsound golden check therefore only runs where that take exists. The report said 191 passed and 0 skipped, which was true on the author's machine only. From now on, reports must state clean-clone counts.
- Scope is correct: `apps/` and `tests/golden/` are untouched. Only the 5 new files changed.
- "8 golden settings" was the PM's mistake; there are 6 plus the starter. Accepted as delivered.
- Product consequence, logged for Step 2: matching brings the toned side down about 10–13 dB, so A/B playback sits at the dry take's −13 LUFS. The Sound screen must say this is for comparing, and that the exported file stays at full level.
- Live update proposal (recompute after the knobs settle, from ≥3 s of blocks, then a 50 ms ramp): accepted for now as a proposal. The cost (0.4% of block time) is only an estimate and gets measured on the Xiaomi in the Android step.
- E: nobody has listened yet; the matched pair goes to Riccardo and the Guitarist.

## Step 2 (Design Lead): the Sound frame, design/ only
Goal: the screen where you compare Original and Toned and export the WAV. Use the v5 visual language, nothing AI-looking.
1. **A/B switch** between Original and Toned. Switching never restarts playback; it's a short crossfade at the current position. Label it as level-matched, with one plain sentence on what that means. Show the state while the level is being re-measured after a knob change (about 3 s); don't hide it.
2. **Chain summary** matching the real chain: Input gain → Low cut → EQ → Drive → Output guard. No "Speaker". Output guard caption: "stops the sound from clipping". An "Edit tone" entry opens Tone.
3. **Export WAV:** one primary action. The original recording is never overwritten. Show the file name pattern and where the file goes. Progress must be real (a 60 s take takes about 16 s on Riccardo's phone), with Cancel. Design the success state, plus failure states for storage full and cancelled. Note that the exported file is at full level, not the quieter level-matched one.
4. **Frames:** 1× and 200% font scale, scrolled where needed. TalkBack labels for the switch, export and progress. Contrast checked with numbers.
5. Keep the AMP-SIM PREVIEW honesty stamp.

## Step 2 acceptance
- A. Frames saved in `design/v5/` as `mockups-v5-sound*.png`, copies in `/workspace/riffinery-shots/a5/step2/`, posted in the group.
- B. Every label and every number on the frames matches the real engine: no controls that don't exist, no Speaker, no presets, no FX.
- C. A written spec (`design/v5/sound-spec.md`) giving the exact copy, TalkBack strings, states and the transitions from Tone and Review.
- D. Only `design/` changes.

## Step 2 out of scope
Code, the production recipe, sharing to other apps, presets, cab or FX, a dark theme, the A/B maths.

## Amendment 2026-12-01 19:20 (team input)
- **Step 2 (Design), effective now:** the "Level-matched" tag lights only when a measured gain is applied. While the level is settling after a knob move, the tag is unlit and reads "Matching level…", with no countdown and no spinner implying a duration. No predicted or curve gain may light the tag.
- **Live gap (the Guitarist's pumping point):** the plan gets a new **Step 2b (Audio ML, Python only)**, after Step 2 and before the Android work. It's the Audio ML Engineer's running match: a smoothed ratio of the K-weighted dry and toned power over about 1 s, applied live, with the integrated measurement fine-tuning it after the knobs settle. It's measured, not a gain-versus-drive curve, which wouldn't carry over to other takes. Acceptance:
  - tests on drive steps of 0→10 and 10→0, on the alomsound take and on a take 12 dB quieter, reporting the time to within 1 dB of the final match and the largest overshoot in dB;
  - a pumping measure on a held setting (gain wobble in dB);
  - goldens for the Kotlin port;
  - the cost per sample.
  The full Step 2b brief follows Step 2's review.
- Renumbered: Step 3 is Android A/B plus the Kotlin port of Steps 1 and 2b. Step 4 is export.
- Nobody calls the pair "matched" by ear until a human has listened to it.
