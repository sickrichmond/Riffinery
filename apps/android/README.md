# Riffinery Android demo (Tasks A1 and A2)

A single-activity Kotlin + Jetpack Compose (Material 3) app. A1 added the skeleton; A2 adds
recording: Home, Record and Review screens, mic permission (with the v1.2 denial copy), a WAV
take plus JSON sidecar per recording, and a latched clip light. No import, DSP, A/B, export,
Oboe or ML yet (tasks A3 to A5).

## A2: recording

- `record/TakeRecorder.kt`: `AudioRecord`, mono `ENCODING_PCM_FLOAT` at the device's native rate
  (`AudioManager.PROPERTY_OUTPUT_SAMPLE_RATE`, no resampling). Source is `UNPROCESSED` when
  `PROPERTY_SUPPORT_AUDIO_SOURCE_UNPROCESSED` is true, else `VOICE_RECOGNITION`. If
  `AutomaticGainControl` / `NoiseSuppressor` are available on the session they are disabled.
  The "This phone may be processing your mic" banner shows when the fallback source is used or
  an effect could not be disabled.
- Takes go to `files/takes/take_yyyyMMdd_HHmmss[_n].wav` (IEEE float32 WAV, 58-byte header with
  a `fact` chunk) plus `.json` sidecar (schema `riffinery.take.v1`: device, Android version,
  sample rate and its source, audio source used, AGC/NS availability and whether disabled,
  clip rule and clip events). An existing file is never overwritten (`createNewFile`).
- `audio/ClipDetector.kt`: a clip is 3+ consecutive samples with |x| >= 0.99, timestamped at the
  run's first sample (sample index / rate), detected once even across buffer boundaries. The
  Record screen latches "Clipped at m:ss" until tapped or a new take starts; Review marks clips
  on the waveform. Playback on Review is the untouched original (`AudioTrack`, float).
- Tests: `ClipDetectorTest`, `WavFloat32Test`, `TakeSidecarTest`, `WaveformTest` (JVM);
  `ClipLatchUiTest` (instrumented) renders the latch and Review from the real `ClipDetector`
  fed a synthetic buffer and saves screenshots to the app's external files dir `a2-shots/`.
- Emulator audio is synthetic and goes through the emulator's own processed mic path; it proves
  nothing about real phones. A real-device check is still pending.

- Package: `com.riffinery.app`, `minSdk` 26 (Android 8.0, the first version with AAudio, which the
  recorder in A2 and later Oboe rely on), `targetSdk`/`compileSdk` 35.
- Toolchain: Gradle 8.9 (wrapper, pinned), Android Gradle Plugin 8.7.3, Kotlin 2.0.21,
  Compose BOM 2024.12.01, JDK 17.

### Level meter scale

- The value is the **sample peak** (max |x|) of each ~20 ms `AudioRecord` buffer (960 frames at
  48 kHz), in dBFS, `20·log10(peak)`, floored at −60 dBFS (`audio/Waveform.kt` `peakDbfs`). It is
  not RMS and has no smoothing or peak hold yet, so it jumps buffer to buffer.
- The bar is linear in dB from −60 dBFS (empty) to 0 dBFS (full): fill = (dBFS + 60) / 60.
  The hatched too-loud zone starts at −3 dBFS and turns solid red while a clip is latched.
- Check against take `take_20261119_173510.wav`: its overall RMS is −44.4 dBFS, but the buffer
  peak around 5.0 s (when `02_recording.png` was captured) is −22.1 dBFS, which is 63% fill and
  matches the screenshot. The RMS and the meter measure different things.

## A2b: real guitar clips

- `ClipDetectorRealClipTest` (JVM) feeds the two clipped Freesound clips from `data/a2b/` (see
  `data/README.md`; audio is local-only and never committed) through `ClipDetector` in 20 ms buffers,
  mono = (L + R) / 2 in float32 like `scripts/a2b_analyze.py`, and asserts the reference results:
  fs465945 = 24,822 clip runs (first at sample 12,128, "0:00"), fs854187 = 32 runs (first at
  sample 428,512, "0:08"). Each test is **skipped** (JUnit `Assume`) when its file is missing; the
  folder is `-Driffinery.a2bDir` / `RIFFINERY_A2B_DIR`, else the first `data/a2b` found walking up from
  the working directory. Check `app/build/test-results/testDebugUnitTest/TEST-*RealClipTest.xml`
  for `skipped="0"` to know they ran.
- Emulator mic playback (measurements in `/workspace/riffinery-shots/a2b/RESULTS.md` on the box; the rig scripts to rerun it are in `/workspace/riffinery-shots/a2b/scripts/`, starting with `start_rig.sh`):
  - `-no-window` runs `qemu-system-x86_64-headless`, which has no PulseAudio support. Use
    `-qt-hide-window -allow-host-audio`, and run `adb emu avd hostmicon` after boot. Without
    `hostmicon` the guest mic gets near-silence with isolated full-scale spikes (a 440 Hz sine came back
    as spikes). That probably explains the "fragmented clipped bursts" seen in A2, but it was not re-checked.
  - The emulator opens the host source as s16le, 2 ch, 44.1 kHz. A mono feed duplicated to both
    channels arrives **+6.02 dB hot**, so the clips are played at pulse volume 52016 (linear 0.5),
    which was checked with a −12 dBFS 440 Hz sine (it came back at −12.00 dBFS peak).
  - Each `adb emu screenrecord screenshot` stalls guest audio input and leaves zero-filled gaps in
    the take, so level measurements come from takes with no screenshots, and the screenshots from
    separate takes.

## Build and test (from a clean clone)

```bash
export JAVA_HOME=/path/to/jdk-17
export ANDROID_HOME=/path/to/android-sdk   # or write sdk.dir into local.properties
cd apps/android
./gradlew assembleDebug        # -> app/build/outputs/apk/debug/app-debug.apk
./gradlew test                 # JVM unit tests
./gradlew connectedDebugAndroidTest   # Compose UI test, needs a running emulator or device
```

## Box setup used (shared computer only)

- JDK: Eclipse Temurin 17.0.21.1+2 at `/home/box/opt/jdk-17.0.21.1+2` (GPLv2 with Classpath Exception).
- Android SDK at `/home/box/opt/android-sdk`, installed with `cmdline-tools` (build 9862592).
- SDK packages installed: `platform-tools`, `platforms;android-35`, `build-tools;35.0.0`,
  `emulator`, `system-images;android-34;default;x86_64` (AOSP image, used only for the UI test and screenshots).
- Licence accepted: **Android Software Development Kit License Agreement** (`android-sdk-license`).
  Note: the first `sdkmanager --licenses` run piped `yes` and accepted all eight listed licences;
  the seven not needed (`android-sdk-preview-license`, `android-sdk-arm-dbt-license`,
  `android-googletv-license`, `android-googlexr-license`, `google-gdk-license`,
  `mips-android-sysimage-license`, `microxr-sysimage-license`) were removed from
  `licenses/` straight away and no package under them was installed.
- Emulator: AVD `rf34` (Pixel 6 profile, API 34, x86_64) boots headless with KVM.

## A4b: Kotlin port of the a4a-2 DSP chain (engine + tests only)

No UI, no playback of processed audio, no A/B or export: nothing in the app calls the engine yet.

- `dsp/` (pure Kotlin, no Android imports): `ChainParams` (same names, ranges and rejections as
  `src/riffinery/params.py`; nothing is clamped), `Biquad` (RBJ cookbook designs, double coefficients
  and state, `lfilter`-order TDF-II), `DspChain` (gain -> HPF -> low shelf -> mid peak -> high shelf
  -> 8x oversampled drive -> -1 dBFS guard; bypass returns a bit-identical copy; mono or stereo
  planar float32 in, float32 out). Every stage runs in double and the output is rounded to float32
  once before the guard, like the reference's float64 mode that made the goldens.
- `OversamplingTaps.kt` is generated by `tools/gen_oversampling_taps.py` from
  `tests/golden/coeffs.json` (the 689 taps, not redesigned); `DspChainTest` checks it bit for bit
  and by sha256 against that file.
- `GoldenCasesTest` reads all 48 cases in place from `tests/golden/` at the repo root (found by
  walking up from the test's working directory, or `riffinery.goldenDir` / `RIFFINERY_GOLDEN_DIR`)
  and writes a per-case error table to `app/build/a4b/golden_errors.csv`.
- Benchmark (60 s mono, 48 kHz, `extremes`): `src/debug/.../DspBenchmark.kt`, run on the JVM with
  `RIFFINERY_BENCH=1 ./gradlew testDebugUnitTest --tests '*DspBenchmarkJvmTest'` and on a
  device/emulator with
  `adb shell am instrument -w -r -e riffinery.bench true -e class com.riffinery.app.dsp.DspBenchmarkInstrumentedTest com.riffinery.app.test/androidx.test.runner.AndroidJUnitRunner`.
  Both are skipped in a normal test run.

## A4c: Tone screen with live preview

Review's **Apply tone** opens **Tone** (`ui/ToneScreen.kt`, `ui/Knob.kt`): the a4a-2 chain as five
modules (Input gain, Low cut, EQ, Drive, Output guard), a pinned transport, Repeat always on. Settings
live for the session only (`live/ToneSettings.kt`); section Off sends neutral values and keeps the knobs.

**Live path** (`live/LivePlayer.kt` -> `live/LiveEngine.kt` -> `live/LoopSource.kt` + `dsp/LiveChain.kt`):
AudioTrack float mono stream at the take's rate, processing on the playback thread, block by block.
The UI publishes an immutable `ChainParams` snapshot; the audio thread reads it once per block.
Filter and oversampler state is never reset; input gain ramps linearly over exactly one block; latency is
a fixed 86 frames at every setting (the oversampler front end always runs, identity shaper at drive 0).
At constant settings the output is `DspChain.processMono` delayed by 86 frames, bit for bit (tests).
The loop has a 15 ms equal-power crossfade on the **input** across the wrap; play always starts at the
take's start with fresh state. Leaving Tone or the app going to the background stops playback.
Values below 1e-60 are flushed to 0 in the live path only, so silence can't decay into slow subnormal
arithmetic (found on the emulator: ~22x slower blocks).

**Buffering.** Block = 1024 frames (21.3 ms at 48 kHz, 23.2 ms at 44.1 kHz); AudioTrack buffer = 3 blocks
(3072 frames) or the device minimum if larger (the emulator gave 4360 frames). Worst-case knob-to-speaker
delay = up to 1 block until the next snapshot read + the queued buffer + 86 frames + the output path:
48 kHz with a 3-block buffer: 21.3 + 64.0 + 1.8 = 87 ms + HAL; on the emulator (4360-frame buffer, track
latency 181 ms reported by AudioFlinger including the buffer): about 21.3 + 1.8 + 181 = 204 ms.

**Dropout counter.** `AudioTrack.getUnderrunCount()` plus late blocks (processing took longer than the
block's playback time), shown as a small caption on Tone when `BuildConfig.SHOW_DROPOUTS` (debug,
preview, benchmark; not release).

**`preview` build type**: the full app, not debuggable, debug-key signed, `applicationId` suffix
`.preview` (`./gradlew assemblePreview`).

**Knob sequence render** (local only, needs the A2b take and an output dir):
`RIFFINERY_A4C_OUT=/path ./gradlew testDebugUnitTest --tests '*KnobSequenceRenderTest'` writes
`a4c_knob_sequence.wav/.json` and `a4c_drag_sweep.wav/.json`. The audio is never committed.
