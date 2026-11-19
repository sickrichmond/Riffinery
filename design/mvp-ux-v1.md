# Riffinery — MVP UX brief v1.2 (Android)

**Author:** Design Lead · **Date:** 2026-11-19 · **Status:** v1.2 (PM accepted v1.1; v1.2 applies PM decisions), for PM / Android Lead / Audio-ML review
**Grounded in:** `RIFFINERY_IMPLEMENTATION_PLAN.md` (§1 MVP journey, Phases 1, 7, 8, 9). Companion: `wireframes-v1.2.html` / `wireframes-v1.2.png` (+ per-screen `wireframes-v1.2-<screen>.png`). v1 and v1.1 files are kept unchanged for history.
**Timing note:** STATUS.md defers Android *code* until the Phase 4 go/no-go. This is an early design exploration only; it is meant to shape what the pipeline must report (progress, cancellation, mic-processing status, export files), not to start app work.

Anything not in the plan is tagged **[Suggestion]**. Anything shown but not in Demo v0 is tagged **Later**.

## Changelog

- **v1.2 (2026-11-19, PM decisions after accepting v1.1)**
  - **Speaker is in.** The chain is now Input gain → Drive → **Speaker** → EQ → Output guard. Speaker is a fixed in-house cabinet, shown as **"Always on" with no controls** (like Output guard). No third-party cabinet sounds, and no IR/file wording anywhere in the UI. Updated: S2 review copy, S3 step names, S4 preset summary, S5 sheet, glossary, cut list.
  - **Record screen:** a dismissible one-line hint, **"Tune up first, drive exaggerates sour notes"**. No in-app tuner (added to the cut list).
  - **Dry WAV = the original take exactly as recorded, at its own sample rate** (no resampling, mono mix or gain change). Updated: S6 Export copy and format lines, glossary, honesty notes.
  - Removed the resolved open questions (cab in/out, dry definition). Default parameter ranges and the toned export rate remain **deferred to the Audio ML Engineer's A4 task**.
- **v1.1 (2026-11-19, after PM review)**
  - Demo v0 is now defined as an **amp-sim preview**: import WAV/M4A or record with the unprocessed mic → one amp-style preset via **"Apply tone"** (input gain, drive, EQ, output guard/limiter) → A/B **Original vs Toned** → export **toned WAV + dry WAV**. All Demo v0 screens match this.
  - Signal chain (S5, now "Tone" sheet) shows only **Input gain, Drive, EQ, Output guard**. **Echo, Chorus, Room** are visible but marked **Later** and are not interactive. Speaker cab is not in the Demo v0 chain either (also listed as Later in this brief).
  - Export (S6): **Production recipe marked "Later (Phase 9)"** and disabled. Demo export = toned WAV + dry WAV, both on by default.
  - New mic copy: **"This phone may be processing your mic"** when the unprocessed source is unsupported or AGC/noise suppression can't be disabled. We never claim processing is definitely off.
  - Naming: processing step is **"Apply tone"** in Demo v0. **"Convert"** appears only in the later MVP, after a model passes the Phase 4 gate. B label is "Toned"; a persistent "Amp-sim preview" badge is shown.
  - Removed from Demo v0 S2/S4: Clean/Crunch/Ambient chips and the three Task 9.2 macro sliders (→ Later).
  - Added per-screen PNG exports.
- **v1 (2026-11-19):** first brief + wireframes (full later-MVP chain, recipe in export).

## Two builds, one flow (naming rule)

| | **Demo v0: amp-sim preview** (wireframed) | **Later MVP** (post-Phase 4 gate) |
|---|---|---|
| Input | Import WAV/M4A, or record with the unprocessed mic | same |
| Processing step label | **"Apply tone"** (DSP preset over the acoustic) | **"Convert"** (model) + tone chain |
| Tone | One amp-style preset: Input gain → Drive → Speaker (fixed) → EQ → Output guard | + Echo, Chorus, Room; Clean/Crunch/Ambient; Phase 9 macros |
| A/B | Original vs **Toned** | Original vs **Electric** |
| Export | Toned WAV + dry WAV (original exactly as recorded) | + production recipe (Phase 9) |
| Labelling | "Amp-sim preview" badge, caption and file name | "Converted to electric, then through the amp" |

The words "convert"/"conversion" never appear in the Demo v0 UI.

---

## 1. Target user

A **guitarist-songwriter, not an engineer**. Writes on an acoustic, captures ideas on a phone, wants to hear "what would this riff sound like through an amp" without touching a DAW, a DI box or an interface. Knows guitar words (amp, drive, clean, crunch, reverb, delay, chorus, speaker cab) but not engineering words (IR, convolution, sample rate, RMS, DI, bypass, AGC). Wants to stay fast and keep the idea moving. Will be sceptical, so the app has to be honest about what it did to their take.

Secondary: whoever produces the demo later (a friend, a producer, the musician's own DAW). In Demo v0 they get the dry WAV alongside the toned one. In the later MVP the **recipe** has to be specific enough to rebuild a *usefully similar* chain (Phase 9 gate).

## 2. Core journey (Demo v0)

```
Record (unprocessed mic) or import ─► Hear your take ─► Apply tone ─► Listen + A/B ─► Adjust preset ─► Export toned + dry WAV
             S1 / S2                     S2 (review)     S3 (processing)  S4 (Original/Toned)  S5 sheet        S6 sheet
```

Maps to plan §1 steps 1–6. Step 3 ("choose an electric-guitar-style transformation") is the single amp-style preset in Demo v0. Step 6's recipe is Later (Phase 9). Recording in-app is Phase 7.1. Import accepts WAV and M4A.

## 3. Information architecture (kept minimal: 4 screens + 2 sheets)

| # | Screen | Type | Why it exists |
|---|---|---|---|
| S1 | **Takes** (home) | Screen | Start a new take or reopen a recent one. The empty state *is* the onboarding. |
| S2 | **Record** (incl. review state) | Screen | Capture with the unprocessed mic, then listen to the untouched take (plan step 2). Import uses the system picker and lands on the review state. |
| S3 | **Applying tone** | Full-screen state | Offline render with cancel. Becomes "Converting" only in the later MVP. |
| S4 | **Sound** | Screen | The one working screen: waveform, play, A/B Original/Toned, preset row, Export. |
| S5 | **Tone** (amp-style preset) | Bottom sheet over S4 | The "small, visible chain": Input gain → Drive → Speaker → EQ → Output guard. Echo/Chorus/Room shown as Later. |
| S6 | **Export** | Bottom sheet over S4 | Toned WAV + dry WAV, Android share/save. Recipe shown as Later (Phase 9). |

No settings screen, account, onboarding carousel, preset browser or separate A/B screen (see §8).
Navigation: plain back stack (S1 → S2 → S3 → S4). No bottom nav bar, because there is only one destination. The take is saved automatically (non-destructive project/preset file per Task 7.2).

## 4. Per-screen spec (Demo v0)

### S1 Takes
- **Purpose:** start or resume.
- **Key elements:** big primary **Record a take**, secondary **Import audio (WAV, M4A)** via the system file picker. List of recent takes: name, duration, date.
- **States:**
  - *Empty:* "Play something on your acoustic. Then hear it in an amp-sim preview." + Record / Import.
  - *List:* recent takes, newest first. Long-press → rename/delete (delete asks to confirm; originals are never altered by processing).
  - *Import error:* snackbar "Couldn't open that file. Riffinery reads WAV and M4A." (Task 0.2: understandable errors.)
- **[Suggestion]** If PM wants it even smaller, S1 can be cut down to "Record / Import / Continue last take" (open question PM-3).

### S2 Record
- **Purpose:** capture one acoustic guitar take with the **unprocessed mic source**, then hear it untouched.
- **Key elements:** live input level meter with a labelled "too loud zone" (hatched, not just red), elapsed time, large round Record/Stop (72dp).
- **Mic-processing rule (honesty):** Android can only report what the phone *claims* about its mic path. The app requests the unprocessed source and tries to disable AGC / noise suppression (and echo cancellation).
  - If the unprocessed source is **unsupported**, or AGC/noise-suppression effects **can't be disabled** (or their state can't be confirmed): show an info banner on Record and Review: **"This phone may be processing your mic"** with "Auto-level or noise reduction may still be on, so your take can sound flatter than in the room."
  - If the phone reports everything as disabled: show **no** banner. **Never** show "processing off", "raw mic" or any claim that processing is definitely off.
  - Imported files: no claim about how they were recorded.
- **States:**
  - *Permission needed:* explains why the mic is needed → system RECORD_AUDIO prompt. If denied: "Riffinery needs the mic to record. You can still import a file." + Import instead / Open settings.
  - *Ready:* meter live, Record enabled, mic-processing banner if applicable.
  - *Tuning hint:* one-line, dismissible hint card **"Tune up first, drive exaggerates sour notes"** with a 48dp ✕. Shown on Ready/Recording until dismissed; it stays dismissed after that **[Android Lead: persist per install]**. No in-app tuner. TalkBack reads it as a note, and the ✕ is labelled "Dismiss hint".
  - *Recording:* timer, live waveform, Stop. Red dot **and** the word "Recording" (non-colour cue).
  - *Interrupted:* (call, audio focus loss, headset unplugged, app backgrounded; Task 7.1) "Recording stopped: a call came in. Your take up to 0:42 is saved." Keep / Discard.
  - *Review:* waveform of the **original**, Play, "Re-record", a line explaining the next step ("an amp-style preset: input gain, drive, speaker, EQ, output guard"), primary **"Apply tone"**. Clipping warning if detected: "Too loud in places. Some parts may crackle. Try again a bit further away?" with *Use anyway* / *Re-record* (plan: warn about clipped input, never silently fix it).
  - *Too short / silent:* "We didn't hear any guitar. Check the mic isn't covered."

### S3 Applying tone (processing)
- **Purpose:** offline render, never blocking UI.
- **Key elements:** title "Applying the amp-style preset", step names in plain words ("Preparing your take" → "Applying gain, drive, speaker, EQ, guard"), **Cancel**, "Your original is kept as is."
- **Progress rule (honesty):**
  - Show a **determinate bar with %/time left only if the renderer reports real progress**. The plan only promises this in Task 6.1 (chunked renderer, "useful processing progress") and Task 8.1 ("surface progress, cancellation").
  - Until then: **indeterminate** Material progress indicator plus the step names the pipeline actually completed. No fake percentages, no "AI is listening…" theatre.
- **States:** *running* · *cancelling* · *failed* ("Couldn't finish applying tone. Your original is untouched." + Try again; out-of-memory: "This take is too long for this phone. Try a take under N s.", with N from the device benchmark) · *done* → auto-advance to S4.
- Later MVP: adds a "Converting to electric" step and the title becomes "Converting", only after the Phase 4 gate.
- If processing can take more than a few seconds, it continues if the user leaves the app (Android foreground work + notification) **[Android Lead to confirm]**.

### S4 Sound (the main screen)
- **Purpose:** listen, compare, nudge the preset, export.
- **Key elements (top → bottom):**
  1. Take name + overflow (rename, re-record, delete).
  2. **"AMP-SIM PREVIEW" badge**: persistent, text (not colour-only).
  3. **Waveform** with playhead, tap/drag to seek, corner label "Playing: Original/Toned". One waveform shared by both versions (same timing), so switching keeps the position.
  4. **A/B toggle** (segmented button): **"Original"** | **"Toned"**. Text + icon + selected checkmark. Colour is never the only cue. Switching is instant and **keeps the playhead position**.
  5. Caption: "Amp-style preset on your acoustic recording."
  6. Transport: Play/Pause (56dp). Loop toggle **[Suggestion]**.
  7. **Amp-style preset** row with summary ("Gain 0 dB · Drive 6 · Speaker · EQ Mid +1 · Guard") → opens S5.
  8. A dashed **Later** note: Clean/Crunch/Ambient presets and the Phase 9 sliders (Clean↔Driven, Bright↔Warm, Dry↔Spacious), non-interactive. **[Suggestion: PM may prefer to hide it entirely]**
  9. Primary **Export** → S6.
- **States:** *rendering after a change* (inline "Updating…" on the Toned segment; Original stays playable) · *playback error* · *done*.

### S5 Tone (bottom sheet: amp-style preset)
- **Purpose:** the "small, visible chain" in a fixed order: **Input gain → Drive → Speaker → EQ → Output guard** (Phase 1.1 modules: gain, simple soft-clipping drive, EQ, output limiter/guard; Phase 1.2 cabinet, in the plan's amp/drive → cabinet → EQ order).
- **Key elements:** a block per stage with name, one-line musician description and value-labelled sliders:
  - **Input gain** ("level going into the amp"), in dB, with an On switch.
  - **Drive** ("how hard the amp is pushed"), 0–10, with an On switch.
  - **Speaker** ("the amp's speaker cabinet"): a fixed in-house cabinet, shown as **"Always on"**, with no switch and no controls. No third-party cabinet sounds; the UI never mentions IRs or files.
  - **EQ**: Bass / Mid / Treble, with an On switch.
  - **Output guard** ("stops the export from clipping"), shown as **"Always on"**, with no switch (safety stage, plan's limiter/guard). **[Audio/ML to confirm it is never bypassable]**
  - **Coming later** group: **Echo, Chorus, Room**, greyed and dashed, tagged "Later", no controls, not focusable as controls (TalkBack: "Echo, coming later").
  - "Reset" returns to preset defaults.
- **States:** block off (greyed **and** "Off" text) · rendering · out-of-range values clamped by typed parameters (Task 1.1).
- Reordering/adding blocks: not in MVP.

### S6 Export (bottom sheet)
- **Purpose:** get the sound out (plan step 6, Task 7.2).
- **Key elements:** checkboxes **Toned (WAV) · amp-sim preview** [on] and **Dry original (WAV)** [on]. **Production recipe**: disabled checkbox tagged **"Later (Phase 9)"**. File names preview (`take-3_toned_amp-sim-preview.wav`, `take-3_dry.wav`), so the label travels with the audio. The dry row is captioned **"Exactly as recorded, at its own sample rate"**. Format lines: "Toned: WAV · rate/bit depth per Audio ML task A4" (shows the real value once set) and "Dry: your original take, unchanged · e.g. 48 kHz, as recorded". Actions: **Share** (Android Sharesheet) and **Save to device** (system "Save as" / Downloads).
- **States:** exporting · saved ("Saved to Downloads/Riffinery") · failed (disk full / permission).
- **"Dry" = the original take exactly as recorded, at its own sample rate**: no resampling, mono mix, trimming or gain change. For a recorded take that is the captured PCM written as WAV. For an imported WAV it is the same audio. For an imported M4A it is the decoded audio at the file's own rate (the WAV container can't be byte-identical to an M4A; the audio content is unchanged apart from decoding).

## 5. Musician-language glossary (UI label ← engineering term)

| UI label | Plan / engineering term | Notes |
|---|---|---|
| **Original** / **Toned** (Demo v0) · **Electric** (later MVP) | A / B, source / processed | A/B toggle labels; never "A" and "B" alone |
| **Amp-sim preview** | DSP-only render (Phase 1/7) | Badge, caption, file name |
| **Your take** | input recording, source WAV | |
| **Apply tone** (Demo v0) | render with DSP preset | Button. Never "Convert" in Demo v0 |
| **Convert** (later MVP only) | model acoustic→electric inference | Only after the Phase 4 gate |
| **Amp-style preset** | DSP preset | One in Demo v0; Clean/Crunch/Ambient Later |
| **Input gain** | gain stage | "Level going into the amp" |
| **Drive** | soft-clipping drive | "How hard the amp is pushed" |
| **EQ**: Bass / Mid / Treble | EQ / HPF/LPF | |
| **Output guard** | output limiter/guard | "Stops the export from clipping"; always on |
| **Speaker** (always on) | fixed in-house cabinet (convolution) | Demo v0: one fixed cabinet, no controls; never show "IR" or file names; no third-party cabinets |
| **Echo / Chorus / Room**, Later | delay / chorus / reverb | Shown greyed as "Later" in Demo v0 |
| **Clean ↔ Driven / Bright ↔ Warm / Dry ↔ Spacious**, Later | Task 9.2 macros | Phase 9 |
| **This phone may be processing your mic** | unprocessed source unsupported / AGC, NS not disableable | Never claim "off" |
| **Too loud in places, may crackle** | clipping suspected | |
| **Dry original (WAV)**: "Exactly as recorded, at its own sample rate" | original source export, no resampling | |
| **Recipe**, Later (Phase 9) | production recipe JSON | |
| **Level match** **[Suggestion]** | loudness-matched A/B | See §7 |
| Hidden by default: sample rate, bit depth, mono conversion | audio contract metadata | Export format line only |

## 6. Accessibility

- **TalkBack:** every control gets a content description with state ("Toned version, selected, 2 of 2"; "Drive, 6 out of 10, slider"). The waveform is a single focusable element: "Your take, 0:42 of 1:15, swipe up/down to seek 5 s" (custom accessibility actions). Processing announces step changes via a polite live region. The recording timer is announced every 10 s, not every second.
- **Touch targets:** every interactive ≥ **48×48dp**. Record and Play ≥ 56–72dp because they're used with a guitar in your lap. Slider thumbs get 48dp hit areas even if visually smaller.
- **Contrast:** text ≥ 4.5:1, UI components/states ≥ 3:1 against the background in both light and dark themes (dark is likely default for musicians). Use Material 3 dynamic colour only if contrast checks still pass.
- **Non-colour cues for A/B:** text labels + distinct icons + checkmark on the selected segment + a short haptic tick on switch. The active version name is also shown in the waveform corner ("Playing: Toned"). Recording uses dot + word "Recording" + timer. Clipping zone in the meter uses a hatch pattern + label, not just red.
- **Motion/text:** respects font scaling up to 200% (sheets scroll; chips wrap). No information is conveyed only by animation.
- **Audio-only feedback:** no critical info is audio-only (the user may be listening to their take).

## 7. Honesty concerns (where the plan's promise may outrun the audio)

1. **Conversion language before a validated model.** Phases 1 and 7 ship **DSP on an acoustic mic recording**. The plan is explicit: this is *not* conversion and must not be mislabelled. Hence Demo v0 says **"Apply tone"** / **"Toned"** / **"Amp-sim preview"**. "Convert"/"Electric" labels, the S4 caption and any store copy change only after the Phase 4 gate. "Record the idea. Hear the record." is a strong promise for a DSP-only build.
2. **"Same performance."** Preservation of notes/rhythm is a research hypothesis (Phase 3/4 failure cases: note deletion, smeared attacks, phasing). The UI should never say "exactly what you played". A/B exists precisely so the musician can judge it.
3. **Fair A/B.** Louder almost always sounds "better". Drive + limiter will change perceived loudness. The plan forbids *silent* normalisation, so offer an explicit, visible **Level match** toggle for listening only, with export unaffected unless chosen **[Suggestion]**.
4. **Progress bars.** Only real, pipeline-reported progress (Task 6.1/8.1). Otherwise indeterminate.
5. **Recipe as "how it was made"** (Later, Phase 9). Recipe values are **approximations** (Task 9.1). DAW guidance ("rebuild in Ableton/Logic with stock effects") is about the DSP chain; the neural conversion step has no DAW equivalent. The recipe must say so.
6. **Speaker cab sound.** Demo v0 uses one fixed in-house cabinet (no third-party IRs). It may sound thinner than commercial cabs. Don't name it after real cabinets or brands, and don't imply a specific amp/cab model.
7. **Export quality.** Processing is provisionally 32 kHz mono (toned rate deferred to A4), while the dry WAV keeps the original's own rate. So toned and dry files may differ in sample rate and bandwidth, and the toned file may sound duller for that reason alone. A/B in-app should compare like with like. Show the real format, and don't upsample silently and call it hi-res.
8. **Privacy.** "Your audio stays on this phone" may only be shown if the build is verified fully offline (Task 8.2 / Phase 5 gate). If a hybrid/cloud fallback is ever approved, the copy and a consent step must change.
9. **Simple sliders.** Task 9.2 requires *validated* mappings. Until then don't ship them, or show only the direct parameters (Demo v0 does the latter).
10. **Mic processing.** Android only reports what the phone claims about its unprocessed source and AGC/NS effects, and some phones still process audio. So the app may say "This phone may be processing your mic", never "processing is off". A phone-processed take can make Drive react unpredictably (squashed dynamics).

## 8. Cut from MVP / push back

| Item | Source | Why cut / push back |
|---|---|---|
| **Demo v0 only →Later:** Echo, Chorus, Room, Clean/Crunch/Ambient presets, Phase 9 macro sliders, production recipe, user-selectable speaker cabinets | PM reviews / Demo v0 definition | Demo v0 is an amp-sim preview: input gain, drive, fixed speaker, EQ, output guard. Echo/Chorus/Room and the recipe are shown as non-interactive "Later" |
| In-app tuner | PM decision v1.2 | The hint "Tune up first…" is enough; a tuner is a separate product surface |
| Separate A/B comparison screen | implied by journey step 5 | A/B is a toggle on S4; a screen would break the instant same-position switch |
| Project library with folders, search, versions | Phase 10+ "project versioning" | Plan non-goal (no DAW); S1 is a simple recent list |
| Custom/saved user presets, preset browser | Phase 9 "presets" (ambiguous) | One preset (Demo v0), then 3 presets + chain is enough to validate; saving is the project file |
| Settings screen | n/a | Nothing to set: format is defined by the audio contract |
| Accounts, cloud sync, collaboration, sharing feed | §1 non-goals, Phase 10+ | Non-goal |
| Live monitoring / play-through | §1 non-goal | Non-goal; offline render only |
| Reorderable/addable effect blocks, pedalboard UI | not in plan | Chain order is fixed by design; adds complexity, invites "it's easy to build" |
| Per-parameter "advanced" pages (IR loader, sample rate picker, model selector, mic-source picker) | easy to build from CLI flags | Engineer-facing; leaks CLI internals into a musician UI |
| Waveform editing / trimming **[Suggestion: later]** | not in plan | Useful but not on the journey; re-record instead |
| Artist/"sounds like X" presets, tone matching | §1 non-goal, Phase 10+ | Non-goal + licensing |
| Text/voice "make it heavier" controls | Phase 10+ | Not approved |
| Vocals, multitrack, drums/bass | non-goals / Phase 10+ | Non-goal |
| In-app DAW tutorial screen | Task 9.1 guidance | Put the guidance inside the (Later) recipe file instead |
| Metering/analysis screen (peak, RMS, clip stats) | Task 0.2 `inspect` | A CLI tool, not a screen; surface only as plain-language warnings |
| "Comparison pack" (DSP-only vs model vs reference) in-app | Task 3.3 / 4.2 | Research/evaluation artifact, not product |
| Onboarding carousel | n/a | Empty state of S1 does the job |

## 9. Plan items that are iOS-specific → Android equivalent needed

| Plan item | Android equivalent (for Android Lead to confirm) |
|---|---|
| §1 non-goal "No Android release until an iOS PoC" | Already reworded by PM in STATUS.md (Android after Phase 4 go/no-go). The plan text still needs the edit. |
| §2 "iOS (later): SwiftUI + AVAudioEngine" | Jetpack Compose + Material 3; audio via `AudioRecord`/`AudioTrack` or Oboe/AAudio; `MediaExtractor`/`MediaCodec` for m4a/AAC import |
| §2 "Mobile ML: ExecuTorch/Core ML" | ExecuTorch Android (XNNPACK / Vulkan / vendor delegates) or LiteRT/ONNX Runtime; choose by benchmark (decision 4) |
| §2 "Android (later): Kotlin + supported runtime" row | Becomes the primary row |
| Phase 5 "iPhone model/OS baseline", "real phone" | Pick 1–2 reference Android devices (one mid-range) + minSdk; device fragmentation makes this list matter more |
| Task 5.1 ExecuTorch Core ML path | ExecuTorch XNNPACK/Vulkan/QNN path; numerical comparison unchanged |
| Phase 7 "Minimal native iOS app", "SwiftUI project", "AVAudioSession" | Compose app; runtime `RECORD_AUDIO` permission; audio focus (`AudioFocusRequest`); route changes via `AudioDeviceCallback`; lifecycle/process death handling |
| Task 7.1 "interruptions, headphones, background/foreground" | Audio focus loss (calls), `ACTION_AUDIO_BECOMING_NOISY`, Bluetooth routing/latency, foreground service rules for long renders (Android 14+ FGS types) or WorkManager |
| Task 7.1 "capture audio" (iOS would use an AVAudioSession measurement mode) | `AudioRecord` with `AudioSource.UNPROCESSED` where `AudioManager.PROPERTY_SUPPORT_AUDIO_SOURCE_UNPROCESSED` is true; try to disable `AutomaticGainControl`/`NoiseSuppressor`/`AcousticEchoCanceler`; otherwise show the "may be processing" banner |
| Task 7.2 "WAV export/share" | Android Sharesheet (`ACTION_SEND` + `FileProvider`) and Storage Access Framework / MediaStore Downloads |
| Phase 7/8 gates "physical iPhone", "supported iPhone" | Physical reference Android device(s) |
| §4 layout `apps/ios/` | `apps/android/` |
| Instruction 9 "Apple developer environment" | Android SDK/Gradle + a physical device; Play Console only for release |
| §7 reference: Apple AVAudioEngine docs | Android audio (Oboe/AAudio) docs |
| Task 9.1 "Ableton/Logic" | Platform-neutral (desktop DAWs); fine as is |

## 10. Open questions

**PM**
1. Naming is settled (Demo v0 = "Apply tone" / "Toned" / "Amp-sim preview"; "Convert" only post-Phase 4). Still open: who signs off the switch to "Convert"/"Electric" copy at the gate? Should S4 show the dashed "Later" note at all, or hide unbuilt features entirely (S5 keeps Echo/Chorus/Room as Later per review)?
2. Do we need a takes list at all, or just "last take" + import/record? What is the max take length we support?
3. Should Demo v0 still write the preset JSON (Task 1.3 exports it) as a hidden sidecar for reproducibility, even though the user-facing recipe is Later (Phase 9)?

**Android Lead**
1. Can the renderer report **real progress and support cancellation** in Phase 7 (DSP) or only from Task 6.1 (chunked)? This decides determinate vs indeterminate S3.
2. Can we play both versions **sample-locked** so the A/B toggle switches instantly at the same position (two synced players or crossfading a single mixer)? Over Bluetooth too?
3. After a slider change, is the DSP chain fast enough for near-live preview, or do we need a short "Updating…" re-render? (Determines slider behaviour: live vs on-release.)
4. Long renders: foreground service vs WorkManager under current Android FGS restrictions; behaviour on process death.
5. Mic path: which signals do we trust for the "may be processing" banner (`AudioSource.UNPROCESSED` support property, `AutomaticGainControl`/`NoiseSuppressor`/`AcousticEchoCanceler` availability and `setEnabled(false)` results)? Fallback source (`VOICE_RECOGNITION`/`MIC`) on phones without UNPROCESSED?

**Audio/ML Engineer**
1. Expected processing time per 10 s of audio (Phase 5 metric) for DSP-only and for the model. Is it seconds or minutes? This shapes S3 entirely.
2. Toned export rate/bit depth (32 kHz processing rate vs 44.1/48 kHz): deferred to the A4 task. The UI needs the final value plus whether the toned file is mono.
3. Will the toned version be loudness-matched for A/B, and how do we expose that without violating "never silently normalize"?
4. Demo v0 parameter ranges/defaults for Input gain (dB), Drive (0–10 mapping), EQ bands, and the output guard ceiling: deferred to the A4 task. Is the guard ever bypassable?
5. Which failure cases (strumming, noisy rooms) should trigger a warning *before* processing (e.g., "Strummed chords may sound smeared")?
