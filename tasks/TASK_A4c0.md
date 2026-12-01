# Task A4c0: real-phone DSP benchmark build

**Owner:** Android Lead. **Reviewer:** Riffinery PM. **Runs on:** Riccardo's phone (he agreed on 2026-12-01 15:16 to sideload).
**Approved by Riccardo:** 2026-12-01 15:17 (A4b approved; phone test agreed).
**Why:** the tone screen design (live processing vs. render-and-loop) depends on real-phone speed. Emulator numbers can't stand in.

## Scope: do exactly this
1. A `benchmark` build type: not debuggable (debuggable builds slow ART down), no minification needed, signed with the debug key so Riccardo can sideload it. It uses its own applicationId suffix (`.bench`) so it can sit beside the normal app.
2. A Benchmark screen that exists in this build type only (not in release or debug's normal flow). It has one Run button and runs off the UI thread with a visible "running N/M" state that counts real completed runs.
3. Input: a deterministic synthetic 60 s mono signal at 48 kHz (pluck-like bursts plus strums from a fixed seed), generated in code, with no audio file. Print its checksum.
4. Measurements, all with a1 warm-up first, then 5 timed runs, reporting median/min/max:
   - a. Full offline render of 60 s with the `extremes` set and with the moderate set (hpf 80, eq +2/+3/−2, drive 4). Report time and × real time.
   - b. Streaming: the same engine fed in blocks of 256 and 1024 frames with state carried across blocks. Report per-block processing time p50/p99/max against the block's duration (5.33 ms / 21.3 ms at 48 kHz), and the share of blocks over 50% of their duration.
   - c. Output checksum for each set, which must equal the JVM checksum for the same input (proves the phone runs the same maths).
5. The results screen shows device model, Android version, ABI, core count, and the thermal and battery-saver state at start and end. A **Copy results** button copies plain text so Riccardo can paste it in the chat.
6. A short `apps/android/BENCHMARK.md` with install steps for Riccardo (allow install from this source, open the app, tap Run, keep the screen on, don't charge, paste the results).

## Acceptance (before it goes to Riccardo)
- A. Clean clone: `./gradlew testDebugUnitTest assembleDebug assembleBenchmark --rerun-tasks` exits 0; the existing 83 tests pass.
- B. Run it on the emulator: post the copied text plus a screenshot of the results screen. The checksums match the JVM.
- C. APK at `/workspace/riffinery-apk/riffinery-bench-<sha>.apk`, with its size reported. The PM verifies `debuggable=false` with aapt.
- D. No network permission and no storage permission added for this.

## Out of scope: reject on sight
Audio output or Oboe, the tone screen, knobs, A/B, export, recording changes, any DSP change, optimisation work (measure first).

## Rules
opencode per OPENCODE.md for mechanical parts. Announce before touching the repo. Commit with your own identity, explicit paths. End-of-run template, then **STOP**. The PM sends the APK to Riccardo.
