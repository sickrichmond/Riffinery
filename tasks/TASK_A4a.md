# Task A4a: Python reference DSP chain + golden vectors (plan Phase 1 Task 1.1 equivalent)

**Owner:** Audio ML Engineer. **Reviewer:** Riffinery PM (required). Android Lead: FYI, since these vectors become the Kotlin port's tests in A4b.
**Approved by Riccardo:** 2026-12-01 ("let's go on" after V5B).

## Scope: do exactly this
1. Minimal WAV I/O for the reference. Read PCM 16/24-bit and float32 WAV, mono or stereo, at the file's native rate. No resampling, no normalisation. Write float32 WAV. Refuse to overwrite the input, and refuse to overwrite an existing output unless `--force` is given. Reject NaN/Inf.
2. Processing modules with an explicit, fixed order and typed, validated parameters (dataclasses or similar). Out-of-range values raise a clear error and are never silently clamped:
   - `input_gain_db` from −12 to +12
   - high-pass filter (fixed or set, documented)
   - 3-band EQ: low shelf, mid peak and high shelf, each ±12 dB
   - `drive` from 0 to 10: a soft clipper, **oversampled** (factor of your choice, justified)
   - output guard with a peak ceiling (−1 dBFS proposed)
   These ranges are the provisional ones from 19 Nov. If you want different ranges, propose them with a reason in the report; don't just change them.
3. CLI: `python -m riffinery render in.wav --preset bypass --output out.wav`, plus `--params file.json` for a parameter set.
4. Golden vectors for the Kotlin port, from **synthetic signals only**: an impulse, sines at 100 Hz / 1 kHz / 5 kHz, a sweep, and a decaying pluck-like burst. For each one, record the input, the params JSON and the expected output, using 4–6 parameter sets including bypass and max drive. Commit them under `tests/golden/` (at most 2 MB in total), with a script that regenerates them deterministically.
5. Dependencies: numpy, scipy and soundfile (the runtime extra). Add their licences to `LICENSES.md`.

## Acceptance criteria (each needs a test or a measured number in the report)
- A. Bypass is bit-identical to the input for float32 input. For 16/24-bit input, it is exact after the documented int-to-float conversion. Same rate, frame count and channel count.
- B. No latency or duration shift for **any** parameter set. Output length equals input length, and the impulse peak stays at the same sample index (the oversampling filters must be delay-compensated). Tested.
- C. Gain is exact to within 0.01 dB. On a sine at each band's centre frequency, the EQ gain measures within ±0.5 dB of the setting.
- D. Drive=0 is transparent apart from the documented gain staging. Max drive is bounded and produces harmonics. Aliasing: for a 5 kHz sine at 48 kHz and max drive, report the strongest non-harmonic (aliased) component in dB relative to the fundamental, with and without oversampling. With oversampling it must be at least 20 dB lower, and you report the real numbers.
- E. The output guard never lets the sample peak exceed the ceiling. When the input is already below the ceiling, the output is bit-identical (the guard does nothing). There is no dynamics compression below the ceiling, and you document what happens above it.
- F. 44.1 kHz and 48 kHz both work, with no resampling.
- G. The golden vectors are deterministic: regenerating them gives byte-identical files (tested).
- H. `pytest` passes from a clean clone with the commands in the README. Report the exact counts.
- I. Render the A2b strum clip through bypass and through one moderate-drive set. Put the WAVs in `/workspace/riffinery-shots/a4a/` (not in git) for Riccardo to listen to, and report the peak and RMS. **No claims about how it sounds**, because nobody on the team can listen.

## Out of scope: reject on sight
Speaker cab, delay, chorus, reverb, named presets (clean/crunch/ambient), A/B, export UI, any Kotlin or Android code, ML, m4a/AAC, real third-party IRs or samples.

## Rules
Use opencode (`/home/box/.opencode/bin/oc-run`, DeepSeek free) for the mechanical parts, following OPENCODE.md. You own the result, so review every diff yourself. Announce in the group before touching the repo. Commit with your own `-c user.name/email`, explicit paths only. Finish with the plan's end-of-run template, then **STOP**: Riccardo approves this step before anything else starts.

## Amendment (2026-12-01 13:56, from the Android Lead's request, accepted by PM)
- "Match" for A4b means two different things. **Bypass must be bit-identical.** Every other parameter set must have the same length and sample-exact alignment, with a maximum absolute error of at most **1e-5** (full scale = 1.0) against the golden output. A4a also reports the max abs error of its own float32-vs-float64 run, to show that the 1e-5 limit is achievable.
- Golden files are float32 WAV plus a JSON sidecar per case. The sidecar lists the exact parameters, sample rate, oversampling factor, and the module order and version.
- Publish every filter's coefficients (EQ, high-pass, and the oversampling up/down filters) as float64 values in the sidecar or a `coeffs.json`, along with the design method. The tanh/soft-clip formula must be given exactly, with no hidden constants.
