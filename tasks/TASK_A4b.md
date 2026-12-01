# Task A4b: Kotlin port of the a4a-2 DSP chain (engine + tests only)

**Owner:** Android Lead. **Reviewer:** Riffinery PM (required). Audio ML Engineer answers questions about the reference but does not write the port.
**Approved by Riccardo:** 2026-12-01 14:48 ("keep on going, we'll improve later on").
**Reference:** `e4f76d7` (DSP version a4a-2), `docs/A4A_DSP_REFERENCE.md`, `tests/golden/` (cases, inputs, params, `coeffs.json`, `manifest.json`).

## Scope: do exactly this
1. A pure-Kotlin package `com.riffinery.app.dsp` with no Android imports, so it runs in JVM unit tests:
   - `ChainParams` uses the same names, ranges and validation as the Python version. Out-of-range values, NaN and unknown values throw; nothing is clamped.
   - The stages run in the same fixed order: gain, HPF, low shelf, mid peak, high shelf, 8× oversampled drive (the 689 taps loaded from `coeffs.json` or a generated Kotlin constant made from it, not redesigned), then the −1 dBFS guard.
   - Biquad coefficients and state are kept in **double**. The drive formula is the exact a4a-2 one: `S = 10^((−3/20)(1 − tanh(k)/k))`, `k = 3·drive`.
   - The API processes a whole float32 buffer offline, mono or stereo.
2. JVM unit tests that read the golden files **directly from `tests/golden/` at the repo root** (as a Gradle test-resource dir or a path), with no copied duplicates. Cover all 48 cases.
3. A small timing benchmark: render a 60 s mono take at 48 kHz with the `extremes` set. Report the time on the JVM and on the emulator (an instrumented test or a debug-only entry point). The emulator number is indicative only, not a phone measurement.

## Acceptance criteria
- A. Bypass is bit-identical on every bypass golden.
- B. Every other case matches length and alignment exactly, with a max abs error of at most 1e-5. Report the worst case per param set.
- C. Validation tests show the same rejections as Python (out-of-range values, NaN).
- D. Clean clone: `./gradlew testDebugUnitTest assembleDebug --rerun-tasks` exits 0. Report the counts. The existing 34 tests still pass.
- E. Report the benchmark numbers honestly, with the device/JVM named.
- F. No changes to the Python reference or the goldens. If you find a mismatch you believe is a reference bug, stop and report it.

## Out of scope: reject on sight
Any UI (Tone screen, knobs, Apply tone button), playback of processed audio, A/B, export, speaker cab or effects, presets, NDK/C++/Oboe processing, any change under `src/riffinery` or `tests/golden`.

## Rules
Use opencode (`/home/box/.opencode/bin/oc-run`, DeepSeek free) for mechanical parts per OPENCODE.md. Review every diff yourself. Announce before touching the repo. Commit with your own `-c user.name/email`, explicit paths only. Finish with the end-of-run template, then **STOP** for PM review and Riccardo's approval.
