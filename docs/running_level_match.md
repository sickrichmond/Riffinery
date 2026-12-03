# A5 Step 2b: running A/B level match

Code: `src/riffinery/running_match.py` (Python reference, causal, streaming).
Goldens for the Kotlin port: `tests/golden_a5/running_match.json` (made by `scripts/a5_running_match.py goldens`).
Evidence: `scripts/a5_running_match.py evidence` (needs the local take; not in a clean clone).

## What it does

Dry and toned are measured in step, on the same audio, so the playing dynamics mostly cancel.
Every 100 ms sub-block (`HOP_S`) it takes the K-weighted (BS.1770-4, the Step 1 filter) mean
square of each side. Filter state is carried across callbacks (`sosfilt` with `zi`).

Target g = dB to apply to toned so it is as loud as dry. Modes, per sub-block:

| mode | when | target |
|---|---|---|
| `silent` | nothing measurable since start | 0 dB |
| `hold` | nothing measurable since the last knob change | previous target |
| `running` | fewer than 30 measurable sub-blocks since the change | smoothed EMA ratio (below) |
| `integrated` | 30 or more measurable sub-blocks (3 s, `SETTLE_S`) since the change | Step 1 integrated match over everything since the change |
| `locked` | the target stopped moving (see Lock below), until the next knob change | fixed at the value it locked on |

A sub-block is measurable when both sides are above -70 LKFS. Silence never counts toward the 3 s.

Running estimate: Sd, St are exponentially weighted means of the measurable sub-block powers, with
weight w = max(1/n, a), a = 1 - exp(-0.1 / `TAU_S`), `TAU_S` = 1 s. So right after a change it is
a plain average of the n blocks so far (first estimate 100 ms after the change), and an EMA with
a 1 s time constant from the 10th block on. raw = 10 log10(Sd / St). The running target is then
one-pole smoothed: g += b (raw - g), b = 1 - exp(-0.1 / `SMOOTH_S`), `SMOOTH_S` = 0.3 s,
starting from the previous target. This smoothing was added because without it the first few
blocks after a change, if they land on a decaying chord, over-estimate the cut (4.7 dB overshoot
measured on the take, drive 0 to 10).

Integrated target: 400 ms blocks built from 4 consecutive sub-blocks (hop 100 ms), -70 LKFS
absolute gate and -10 LU relative gate, exactly as Step 1, over at most `MAX_SUBS` = 3000
sub-blocks (300 s) since the change. It is applied without smoothing. With no change at all, the
value equals `loudness.match_gain_db` on the same audio for as long as it is not locked.

Every target is clamped to +/-24 dB (`CLAMP_DB`) and split with the never-boost rule:
dry gain = min(0, -g), toned gain = min(0, g). Each side glides linearly in dB to its new value
over 100 ms (`RAMP_S`), during the sub-block after the one that was measured.

`notify_change()` must be called on any chain parameter change. It drops the partial sub-block,
restarts sub-block alignment at that sample and clears the since-change history. The applied gain
is not reset; it glides from where it is.

## Lock and tag trigger (exact)

"Stopped moving" means the last 20 measured targets since the last knob change (2 s,
`LOCK_WINDOW_S`, counting only sub-blocks in `running` or `integrated` mode, never `hold` or
`silent`) span at most 0.5 dB peak to peak (`LOCK_P2P_DB`). On the sub-block where that first
becomes true, the target is locked at that sub-block's value and the mode becomes `locked`.
While locked nothing is re-measured into the target: the gain stays fixed until
`notify_change()` (any knob move), which unlocks at once and clears the history.

The level-matched tag is lit exactly on `locked` sub-blocks, from the sub-block where the lock
happens until the next knob change. It never lights in `running`, `integrated`, `hold` or
`silent` mode, so never during silence or in a silent take. The earliest it can light is 2 s of
measurable audio after a change. A lock can happen in `running` mode, before the 3 s integrated
switch, if the running target is already steady. The lock value is applied with the normal
100 ms glide, which is under 0.5 dB by construction.

If the playing changes after the lock, the gain does not follow. That is the intended trade:
the A/B level stays still, and it can be off from the whole-take match (see the limitation
below).

## Subnormals (A4c)

K-weighting filter states with |v| < 1e-60 are set to 0 after each processed piece (at most one
sub-block). The Kotlin port may do it per sample; the difference has no effect on the gains.

## Cost

Per stereo frame: K-weighting is 2 biquads per channel per side, so 8 biquads, about 72 flops;
plus squares and accumulation (about 8) and two gain ramps (about 4 adds) and applying the two
gains (4 multiplies after a dB-to-linear per sub-block or per sample). About 90 flops per stereo
frame, half that for mono. Per 100 ms sub-block there are a few log10 calls. The integrated mode
as written recomputes the gated mean over the whole since-change history every sub-block, which
at the 3000 sub-block cap is about 3000 x ~10 operations per 4410 samples, under 7 operations per
sample. The Kotlin port can make that incremental (running sums plus a histogram for the relative
gate) if it shows up in profiles.

Python reference speed on the box: 0.64 s per minute of stereo 44.1 kHz audio (evidence run, Dec 3 2026).

## Known limitation: lock value versus whole-take match

On the alomsound take at the starter setting, with nothing touched, the gain locks at 4.9 s at
-10.93 dB. The whole-take Step 1 match is -9.72 dB, so the locked toned side is 1.21 dB quieter
than a whole-take match. After the lock the gain moves 0.00 dB (fixed by construction); from 2 s
to the lock it moves 0.98 dB. The cause is real: the drive compresses, so the toned/dry ratio of
single 100 ms sub-blocks ranges from about -7 dB to -16 dB depending on how hard that passage is
played, and the take's quieter opening seconds need a deeper cut than the rest. Before the lock
rule the gain kept following and drifted 2.08 dB over the first 10 s instead.

After knob steps on the same take the lock lands 0.02 to 0.34 dB from the post-change
whole-take match.
