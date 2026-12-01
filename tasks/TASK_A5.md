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
