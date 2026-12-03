# A/B loudness match (A5 Step 1)

> T1 note: the numbers below were measured with DSP a4a-2. The T1 drive curve and cab change the
> driven rows; current values are in `tests/golden_a5/level_match.json`.

Python reference: `src/riffinery/loudness.py`. Golden table: `tests/golden_a5/level_match.json`
(regenerate with `PYTHONPATH=src python scripts/a5_level_match.py`). Nobody has listened to any output.

## Method
- ITU-R BS.1770-4 integrated loudness: K-weighting (two biquads; coefficients match the
  BS.1770-4 Annex 1 48 kHz tables, derived for any rate from the analog prototype used by
  libebur128), 400 ms blocks with 100 ms hop, absolute gate -70 LKFS, relative gate -10 LU,
  channel weights 1 (mono or stereo). Validated against EBU Tech 3341 v4 cases 1-4 at 44.1 and
  48 kHz (+/-0.1 LU) and the 997 Hz 0 dBFS one-channel sine (-3.01 LKFS).
- Match gain = dry LUFS - processed LUFS, clamped to +/-24 dB (status `clamped`). The clamp stops
  a near-silent render from asking for a huge boost.
- Silent or near-silent (every block below -70 LKFS) on either side: gain 0, status `silent`.
- Take shorter than 400 ms: one block over the whole take, status gets `+short`.

## 1. Is the gain measured on the whole take's render?
Yes, for the golden definition: the whole-take offline render (zero latency) against the whole
dry take. That is what the JSON table records and what Android must reproduce in tests.

## 2. Live updates while knobs move, and the cost (estimate)
A full re-render is not usable live: A4c0 measured a 60 s take at 16 s on the Xiaomi (3.8x real
time). Proposal: while playing, K-weight the streamed dry and toned signals (dry delayed 86
frames so they line up) and keep 100 ms block powers per side; after the knobs settle
(~300 ms without change), recompute the gated loudness of each side from at least ~3 s of
post-change blocks, then ramp the new gain in (~50 ms). Until then the previous gain holds.
Cost estimate by operation count, not measured: K-weighting is 2 biquads per side, about
20 multiply-adds per sample total, against about 1400 multiply-adds plus 8 tanh per sample for
the chain (8x oversampling). That is roughly 1.5% of the chain, about 0.4% of block time given
A4c0's ~27% block-time use. To be measured on the phone in a later step.

## 3. Staying under the -1 dBFS guard
The match never boosts (`ab_gains`): if the toned side is louder, the toned side is turned
down; if it is quieter, the dry side is turned down and toned stays at 0 dB. The toned side is
therefore never above the guard's output. The `tone` setting shows why: the raw match is
+3.09 dB, which would put the processed peak at +1.00 dBFS. With the split, dry gets -3.09 dB.
Two caveats: `bypass` is a bit-identical passthrough by contract, so the guard does not run
and the toned peak equals the input peak (-0.015 dBFS on the alomsound take); and the dry (A)
side is the untouched recording, so its peak is whatever the take's is.

## 4. Agreed A/B timing (restated)
Dry is delayed by the chain's fixed 86 frames (1.79 ms at 48 kHz) so A and B are
sample-aligned; switching is an ~10 ms crossfade between the two aligned streams;
switching never restarts playback.

## Golden table (alomsound take, CC BY 4.0, dry -13.07 LUFS)
| Setting | Processed LUFS | Match dB | Peak after match dBFS | A/B split |
|---|---|---|---|---|
| starter | -3.35 | -9.72 | -11.90 | toned -9.72 |
| bypass | -13.07 | 0.00 | -0.01 | none |
| drive_max | -1.26 | -11.80 | -12.80 | toned -11.80 |
| drive_moderate | -2.46 | -10.61 | -12.73 | toned -10.61 |
| extremes | +0.07 | -13.14 | -14.14 | toned -13.14 |
| hot_clean | -3.18 | -9.88 | -10.88 | toned -9.88 |
| tone | -16.16 | +3.09 | +1.00 (raw) | dry -3.09, toned 0 |
