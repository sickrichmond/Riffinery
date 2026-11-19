# Task A2: Record a take (Android demo track, step 2 of 5)

**Status:** BRIEF ONLY. Don't start until the PM posts that Riccardo has said go.
**Owner:** Android Lead. **Reviewer:** PM. **Advisory:** Skeptical Guitarist (listening).
Work only in `apps/android/`, on the shared box.

## Scope
1. Record mono 32-bit float PCM at the device's native rate. Use the `UNPROCESSED` audio source when `AudioManager` reports support for it, otherwise fall back to `VOICE_RECOGNITION`. Request mic permission and handle denial with the v1.2 copy.
2. Save to app storage as a new WAV (float32 or 24-bit PCM, whichever you choose and document). Never overwrite an existing take.
3. Write a JSON sidecar per take containing: device model, Android version, sample rate, the audio source actually used, whether `AutomaticGainControl` and `NoiseSuppressor` are available, whether they were disabled, and any clip events.
4. Show the "This phone may be processing your mic" banner whenever the fallback source was used or either effect couldn't be disabled.
5. **Latched clip indicator:** treat a run of ≥3 consecutive samples with |x| ≥ 0.99 as a clip. Record each clip's timestamp (sample index / rate), keep the too-loud zone lit and show "Clipped at m:ss" until the user taps it or starts a new take. Mark the clips on the Review waveform.
6. Show the v1.2 Record and Review screens in plain Material 3 styling: input level meter, too-loud zone, timer, Stop, playback of the untouched take, and the dismissible tune-up hint. Applying the V1 theme is a separate task.

## Out of scope
Import, DSP, A/B, export, the V1 theme, Oboe (AudioRecord is fine for now unless you justify otherwise).

## Acceptance criteria (raw output + files posted in the group)
- `./gradlew assembleDebug test` passes from a clean clone.
- JVM unit tests for the clip detector cover: a clean sine (0 clips); a flat-topped sine at 0.995 (clips detected, timestamps within 1 ms); a single isolated 1.0 sample (0 clips); and a run spanning two buffers (detected once).
- JVM tests for the WAV writer cover the header fields, round-trip sample values, and refusal to overwrite.
- On the emulator, record a 10 s take, then post **the WAV file, its sidecar JSON and screenshots** of Record (recording, with the banner if shown), the clip latch and Review. Be clear that emulator audio is synthetic or host audio and proves nothing about real phone behaviour.
- A real-device check is listed as still pending, for Riccardo's phone later. Don't claim it.
Report using the plan's template, then STOP.
