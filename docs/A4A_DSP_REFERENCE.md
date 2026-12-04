# A4a reference DSP chain (dsp_version `a4a-2`)

Source of truth: `src/riffinery/dsp.py`. Machine-readable: `tests/golden/coeffs.json` (oversampling
FIR taps, float64) and each `tests/golden/cases/*.json` (exact params, sample rate, factor, module
order, the active biquads' float64 `b`/`a`).

## Order
`input_gain -> high_pass -> eq_low_shelf -> eq_mid_peak -> eq_high_shelf -> pickup -> drive -> cab -> output_guard`
(DSP version t1-1; the T1 drive curve and cab are described below and in `src/riffinery/dsp.py`).
`bypass=true`: input returned unchanged (no module runs, not even the guard). Otherwise a module at
its neutral value (0 dB, `hpf_hz` 0, drive 0) is skipped (exact identity); the guard always runs.

## Modules
- **input_gain**: `y = x * 10**(g/20)`.
- **Biquads** (RBJ Audio EQ Cookbook, bilinear, `a0 = 1`, transposed direct form II, zero initial
  state): high-pass 2nd-order Butterworth (Q = 1/sqrt 2) at `hpf_hz`; low shelf 120 Hz S = 1;
  peaking 800 Hz Q = 1; high shelf 3200 Hz S = 1. Coefficients depend on the sample rate and are
  computed for the file's own rate (44.1 and 48 kHz tested).
- **drive** (`drive > 0`): T1d curve `k = C*(exp(B*drive) - 1)`, B = 0.29733257189670953,
  C = 1.0416672378623126, so k(3) = 1.5 and k(8.5) = 12 = a4a-2's drive 4, k(10) = 19.3301
  (k at 0..10: 0.00, 0.36, 0.85, 1.50, 2.38, 3.56, 5.16, 7.31, 10.20, 14.09, 19.33) (a4a-2 used `k = 3*drive`). The exact k per golden is stored as a hex double
  (`drive_k_hex`). Then `S = 10**((-3/20) * (1 - tanh(k)/k))`,
  `y = S * (tanh(k*u) / tanh(k))` on `u` = the 8x-upsampled signal (S and tanh(k) computed once per
  render in float64; per-case S is in each sidecar). S(0+) = 1 (0 dB, no step out of drive 0) and
  S falls smoothly towards -3 dB (-1.76 dB at drive 4, -2.84 dB at drive 10) so the saturated level
  stays about 2 dB under the guard and FIR overshoot does not reach it. Small-signal level
  `20*log10(g) - 3*(1 - 1/g)` dB with `g = k/tanh(k)`: increasing in drive (+22.9 dB at drive 10).
  a4a-1 used a fixed S = -3 dB, which made a -3 dB step at drive 0 -> 0+ (fixed in a4a-2).
- **Oversampling** (factor 8): `h = firwin(689, 0.925/8, window=('kaiser', 10.0613))` from
  `kaiserord(100 dB, 0.15/8)` with N raised to `2*D+1`, `D = 344` (a multiple of 8). Up: zero-stuff
  x8, convolve with `8*h`, keep indices `D .. D+8n-1`. Down: convolve with `h`, keep `D, D+8, ...`.
  Linear phase with its delay trimmed => zero latency, same length. Outside the clip = zeros.
- **output_guard**: ceiling = largest float32 <= 10**(-1/20) (0x3f642905 = 0.8912509). On the float32
  output: if `max|x| <= ceiling` nothing changes (bit-identical); otherwise samples above it are
  hard-clipped to +-ceiling. No look-ahead, no gain change, nothing below the ceiling is touched.
  Above the ceiling it is a plain clipper and adds distortion and (at the base rate) aliasing.

## Precision and the port match rule
Goldens come from the float64 pipeline rounded to float32 once, before the guard. Port rule: bypass
bit-identical; other cases same length, sample-aligned, max abs error <= 1e-5. Measured on the
goldens: an all-float32 pipeline misses it (up to 5.6e-3, the low-frequency biquads with float32
coefficients/state); float32 everywhere except float64 biquad coefficients and state stays within
6.0e-6. The port should keep the biquads in double.

## T1 input reference level

The chain is calibrated for input loudness-normalised to **-18 LUFS** (BS.1770-4 integrated, whole
take): `loudness.input_reference_gain_db(x, fs)` returns the constant gain (clamped +-24 dB, 0 dB for
silence) to apply to the take before the chain. This replaces per-phrase peak normalisation, so a
given drive setting means the same thing on quiet and loud takes. The drive curve was tuned at this
level with the pickup stage on.

## T1 pickup (`pickup: true`)

Before the drive, after the EQ: 2nd-order Butterworth low-pass at 4500 Hz (Q 0.7071, -12 dB/octave),
then a peaking cut at 160 Hz, Q 0.9, -4 dB (about 100..250 Hz body boom). Off = skipped (identity).
No latency.

## T1 cab (`cab: true`)

Minimal parametric speaker model, filters only (no impulse response, so no licence). After the
drive, before the guard, seven RBJ biquads: high-pass 70 Hz (Q 0.7071); peaks 120 Hz +2 dB (Q 1.2),
500 Hz -2 dB (Q 0.8), 2200 Hz +2 dB (Q 1.0); 4th-order Butterworth low-pass at 4800 Hz as two
low-pass biquads (Q 0.5412, 1.3066). Then a fixed trim of -1.8357955012172429 dB, which is minus the
peak of the cab's magnitude response at 48 kHz, so the cab never boosts. Off = skipped (identity).
Causal IIR: no frames added, the impulse peak trails by the low-pass group delay (a few samples).
Coefficients per case are in each sidecar (`cab_biquads`, `cab_trim_db`); the design is in `coeffs.json`.
