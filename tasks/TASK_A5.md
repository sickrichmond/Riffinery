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

## 2026-12-02 01:40: Step 2 review (a9f5351): two fixes required, then accepted
Checked: only design/ changed; 0 of 422 text nodes below their contrast threshold; no "Speaker"; the tag rule is implemented; export progress is real with no time estimate. Good work.
Required fixes:
1. **The level note must use the real number.** "Turned down about 10 dB" is wrong for some settings: the goldens run from −9.7 to −13.1 dB, and for `tone` the *Original* is turned down 3.1 dB. Make the copy a template: "To match them, Toned is turned down {n} dB…" or "…Original is turned down {n} dB…", with n rounded to 1 dB. When no gain is needed, the note isn't shown. Add a frame for the Original-turned-down case.
2. **Silent take state** (Step 1 status `silent`): the tag stays unlit with "Level can't be measured", plus one plain line saying the take is too quiet to compare fairly. A/B still works. Add a frame and the TalkBack string.
Decisions on the open calls:
1. Yes, the tag trigger is the settled measurement; Step 2b may move only the trigger.
2. Music/Riffinery, yes. The repeat-export name is whatever MediaStore actually gives, and the done frame shows the real name. Step 4 note: minSdk 26 means API 26–28 would need a storage permission for a public folder, and the rule is no new permissions, so Step 4 decides how to handle that.
3. Keep "amp-sim-preview" in the file name; it's honest.
4. Playback pauses during export, and Back cancels it, landing on the Cancelled frame.
5. No dry WAV and no Share for now.
6. Covered by fix 2.
3. (01:45) **File name:** `take-<n>_amp-sim-preview_d<drive>_<HHMM>.wav`. The MediaStore suffix is only for an exact clash, and the done frame shows the real name. This replaces the "(2)" call.
**Before the full-level copy is final:** the Audio ML Engineer reports the guard's gain reduction (max and the % of samples above the guard threshold) at drive 10 and at the starter setting on the alomsound take, with the command used. This is a measurement only, no code change. If the reduction is material, the export note says the file can sound a little more compressed than the matched A/B.

## 2026-12-02 01:55: Step 2 ACCEPTED (a9f5351 + 99212ae)
The fixes are verified: the level-note template, the original-down and silent frames, and the file-name pattern. Only design/ changed. 0 of 540 text nodes below their contrast threshold.
Guard numbers (Audio ML, measured on their computer, not committed): drive_max gives at most 1.03 dB on 0.0011% of samples, 0.000 LU; the starter setting is 0 dB. A/B and export are the same signal (the match gain is applied after the guard), so no compression copy is needed.
Carried to Step 4: the done frame says "mono", so Step 4 confirms the export channel count against the real take, and the copy follows the file.
Open issue (not in A5): `hot_clean` (+12 dB input gain, no drive) hard-clips 16% of samples by up to 13 dB through the guard (−2.1 LU). Nobody has listened to it yet. It goes to the cab/drive work after A5 (input gain range or a soft guard).

## Step 2b brief: running level match (Audio ML, Python only)
Goal: the A/B match follows knob changes within about 1 s, so there is no ~3 s pumping after a drive change, and it stays still on a held setting.
Do:
- `src/riffinery/loudness.py` (or a new `running_match.py`): a block-wise running gain from the ratio of K-weighted dry power to toned power, smoothed over about 1 s (time constants stated). Clamp ±24 dB, never boost (the same rule as Step 1). Once the knobs have been still for long enough for an integrated measurement, glide to the Step 1 integrated gain. Apply the subnormal flush rule from A4c.
- Tag rule unchanged: it lights only when the integrated measurement is applied. State the exact trigger in the doc.
Tests and evidence (a clean-clone pytest count, plus a reproducible script):
1. Drive 0→10 and 10→0 step changes on the alomsound take and on the same take 12 dB quieter. Report the time for the running gain to come within 1 dB of the final integrated gain (target ≤1.5 s) and the largest overshoot (target ≤2 dB).
2. Pumping: starter setting held for 30 s; the peak-to-peak gain after the first 2 s (target ≤0.5 dB).
3. Silence then signal, and the silent-take status: no NaN, no boost, and the tag never lights.
4. Goldens JSON (per-block gains for fixed inputs) for the Kotlin port in Step 3.
5. Cost per sample: ops per sample and Python time per minute of audio.
6. One listening WAV: a drive sweep with the running match applied, in /workspace/riffinery-shots/a5/step2b/.
Not in scope: Kotlin/Android, UI, cab, any change to the chain itself. Report with the plan template, then STOP.

## 2026-12-04 10:35 — Step 3 brief: Android A/B + Kotlin port on the T1d chain (Android Lead)
Riccardo approved T1d (f7c0452) and gave the go-ahead. Step 3 only; export is Step 4, after Riccardo approves Step 3.
1. Port the T1d chain to Kotlin: the drive curve tested against the stored `drive_k_hex` values (no reliance on exp() bit equality), plus STARTER_PRESET (flat EQ, low cut 0 Hz, drive 3). Pickup and cab are NOT ported; they stay off.
2. Port the Step 1 loudness match and the Step 2b running match with the lock rule, tested against tests/golden_a5.
3. In-app input levelling: one whole-take BS.1770 pass at load to −18 LUFS, clamped to +24 dB. Above the clamp the take is flagged with the existing "too quiet" line, never rejected. Report the load time on the Xiaomi.
4. A/B switch in the live player per the Sound frame (a9f5351 + 99212ae): the tag lights only on lock, and the level note uses the real number.
5. Tests: Kotlin vs t1d goldens (state the tolerance); drive 0 equals dry after the 86-frame delay, within one float32 rounding; JVM counts reproducible on a clean clone.
6. Device evidence (Xiaomi): p99 block usage and dropout count for 2 minutes of A/B toggling and knob moves; a WAV of the AcousticTwang phrase rendered on the device at drives 3 and 7, compared numerically with Python (max difference in dB); a click check on the A/B toggle.
7. Design Lead, done first and in parallel (copy only, design/): Drive default 3; the Input gain caption ("your take is levelled first, then this adds or cuts"); no Speaker or Pickup rows. Android applies those strings before reporting.
Not in scope: export, new knobs, pickup or cab, UI beyond the A/B switch. Report with the plan template, then STOP for Riccardo.
