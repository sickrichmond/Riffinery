# Riffinery: Status (maintained by Riffinery PM)

_Last updated: 2026-11-19 16:35 (Europe/Rome)_

## Current phase / task
- **A1 accepted by PM, 16:45** (commit `fadb77a`). **Waiting for Riccardo's go/no-go on A2** (recording). Brief drafted: `tasks/TASK_A2.md` (adds a latched clip indicator, the ≥3-sample flat-top rule).

## Design track
- **V1 Visual language: PM-accepted 16:58; waiting for Riccardo to pick a font pairing (A recommended).** PM checks: all 7 fonts have an OFL 1.1 `OFL.txt` with no Reserved Font Name declared, and the SHA-256 hashes match `LICENSES.md`. I independently recomputed the token contrast, and every on-role pair passes AA; light `outline` on `surface` is 4.21:1, which passes as UI. Condition: the waveform teal `#0F8A82` (4.0:1) and tangerine `#E04A12` (3.87:1) are for graphics/UI only and must never be used as text colour. Swap the `→`/`↔` glyphs for icons in the build. Design Lead's original brief (assigned 16:43): pastel + vibrant palette, non-"AI-app" open-licensed fonts, design skills installed. Brief: `tasks/TASK_V1.md`. Riccardo picks the final pairing.

## Android demo track (Riccardo, 2026-11-19: "the main platform is Android, reassign the tasks to have an Android demo")
Demo = an honest DSP-only Android app: import or record, play, apply an amp-style preset, A/B and export a WAV. **No ML conversion.** The UI and copy must say "amp-style processing", not "acoustic-to-electric conversion" (plan §1, Key distinction).
- A1 App skeleton that builds an APK (Android Lead)
- A2 Record first, using the `UNPROCESSED` audio source (falling back to `VOICE_RECOGNITION`), saving WAV and logging the device model and whether the AGC and noise-suppression effects are available. The warning copy is "This phone may be processing your mic". (Android Lead; moved ahead of import at 16:35, as the Skeptical Guitarist suggested.)
- A3 Import WAV + m4a/AAC through the Storage Access Framework, decode, then playback (Android Lead)
- A4 DSP preset chain (gain, EQ, oversampled soft-clip, output guard). The Python reference (Phase 1 Task 1.1 equivalent, Audio ML Engineer) comes first and serves as the golden test vectors for the Kotlin port.
- A5 A/B toggle + WAV export without overwriting the original
Riccardo approves at a go/no-go after each task. Design Lead's screen flow feeds A2–A5.

## Done
- **A1 Android skeleton** (Android Lead, `fadb77a`). PM reproduced it in a clean clone at 16:44: `assembleDebug` + `test` exit 0, APK 9.4 MB, package `com.riffinery.app`, minSdk 26 / targetSdk 35, 2 JVM tests with 0 failures. The emulator (AVD `rf34`, API 34, KVM) boots, and the Android Lead's log shows the Compose UI test passing. Screenshot: `/workspace/riffinery-shots/a1_emulator_home.png`. Process note: `sdkmanager --licenses` was piped `yes`, accepting all 8 SDK licences; the 7 unneeded ones were deleted straight away and nothing was installed under them (disclosed in `apps/android/README.md`).
- **Phase 0 / Task 0.1** (Audio ML Engineer, commit `be71d70`). PM reproduced it in a fresh clone with Python 3.11 at 16:33: install exit 0, `--help` exit 0, `pytest` 3 passed, no runtime dependencies. Accepted by PM.

## Decisions
- 2026-11-19 16:45: **Team rules (Riccardo).** Riccardo's messages in the group are high-level direction for the PM. No teammate starts work until the PM assigns a task with a brief. The Skeptical Guitarist is an advisor: their input is considered but not binding. The PM decides, and Riccardo approves at checkpoints.
- 2026-11-19 16:35: Riccardo: screenshots of every first design and demo build must be posted in the group chat. Required in every UI task's acceptance. Every audio milestone also posts the original + processed WAV of the same take (Skeptical Guitarist), plus waveform/spectrogram plots.
- 2026-11-19: Target platform is Android, replacing iOS.
- 2026-11-19 16:30: **Riccardo asked for an Android demo now.** This supersedes the earlier "no Android code until the Phase 4 go/no-go" line. Phases 0.2/0.3 are paused, not dropped; ML phases 2–6 are unchanged and still gated.
- 2026-11-19: Riccardo: all work happens on the agents' shared computer, never on his own machines.
- One task, one writer: the owner announces in the group before touching the repo.

- 2026-11-19 16:38: Demo v0 includes a **speaker cab as a fixed, self-built filter** (no third-party IRs; any IR use needs a licence check and Riccardo). "Dry" export = the original take untouched at its own sample rate. Defaults/ranges and export rate: Audio ML Engineer proposes, PM reviews.
- 2026-11-19 16:41: Design wireframes v1.2 accepted by PM for Demo v0 (`design/wireframes-v1.2.png`), replacing v1.1. Remaining small UI requirement: show "Level-matched" on the A/B switch.

- 2026-11-19 16:40: Demo DSP acceptance additions: A/B is loudness-matched on playback only (exports not matched); toned and dry exports have identical length and zero offset (sample-aligned test); export at take's native rate, 24-bit PCM WAV, no resampling in the DSP demo. Provisional ranges from Audio ML Engineer (16:38 chat) go into the A4 brief.

## Open issues
- `design/` is untracked. The Design Lead commits it separately.
- The plan text still says iOS in Phases 5–8 and has the old Android non-goal. A doc edit is needed.
- Device testing: the box has no phone, and emulator availability is unknown. Running the demo for real will eventually need an APK sideloaded on a real Android phone (Riccardo's call).
- Skeptical Guitarist concern #7: a cheap listening test before investing in the ML phases. This is a decision for Riccardo.

## Blockers
- None for A1.

- 17:18: Riccardo gave go. A2 (Android Lead) and V2 (Design Lead: V1 revision + logo) are running in parallel in separate dirs. The font pairing pick is deferred until V2 is done.

- 17:45: A2 `51a5f41` PM-reproduced: clean-clone assembleDebug+test exit 0, 20 JVM tests with 0 failures. Take: float32 mono at 48 kHz, 477120 frames, valid RIFF, peak 1.0 as isolated single samples (max run 1), so 0 clips is correct. Required fixes: Review copy shows an internal and wrong task name ("DSP task (A3)"), Review title says "Take 1" for take 173510, the commit author is Audio ML Engineer instead of Android Lead, and the meter scale must be documented (the bar reads ~60% on a −44 dBFS RMS take). Real-phone check needs Riccardo's decision (sideload).

- 17:40: V2 drafts in. The Design Lead relayed via DM that Riccardo picked logo direction 5 (Half Print) and that the screens still read as AI-made. Opened `tasks/TASK_V3.md` (composition redo, reference board first). The real-phone A2 check, if approved, uses the Guitarist's 30 s protocol (quiet fingerpicking, hard strums, one chord left to ring out).

- 17:38: Riccardo made V3 (not looking AI-made) the top priority. A3 is held until V3 has a picked direction; the A2 fixes continue. Git: remove the repo-level identity, and everyone commits with -c user.name/email.

- 17:42: A2 ACCEPTED (emulator level) after fixes. `806eabd` reproduced: clean-clone exit 0, 23 tests with 0 failures. Meter check: 20 ms peak at 5.0 s is −22.1 dBFS, which is 63%, as claimed. Process: my `git commit -a` in 89a2c35/a4f730e swept in the Android Lead's uncommitted ReviewScreen/MainActivity/README fixes. History not rewritten; the PM now commits only explicit paths. The real-phone check still waits on Riccardo.

- 18:05: V3 drafts in (`548d4c6`: board, 3 directions Stompbox/Sleeve/Grid, Half Print gap fix). PM: a real structural change, not a reskin. Required fixes: the mockup meter scale (−48..0) must match the built meter (−60..0, 20 ms peak); remove the "Coming later: Echo/Chorus/Room" row (future scope); specify knob interaction and 48 dp targets; take third-party screenshots out of git now; check 200% font on the emulator, not from memory. Waiting for Riccardo's direction pick.

- 18:15: V3 fixes 1–4 PM-checked (60d5f02, e28ad12). Decisions: dropping the "Later: presets" line is OK (same rule). Tone ranges stay as the A4 provisional ones (gain ±12, drive 0–10, EQ ±12 dB) until A4 sets them. The Review/Sound waveform matches the build (linear). No history purge now, because the repo is local; purge 548d4c6/60d5f02 before any remote push. Open: the A/B switch is missing the "Level-matched" label (v1.2 decision).

- 18:16: Reversed the waveform decision: use a 48 dB log scale (better for quiet fingerpicking and ring-out). The code changes in `Waveform.kt` plus a test, inside the build task for the picked direction. Knob ranges are placeholders until the A4 brief sets them.

## 2026-11-19 19:40 — v5 confirmed, A2b opened
- Riccardo confirmed in room: v5 = Stompbox layout on Sleeve pale blue + Half Print logo.
- Riccardo prefers online recordings over his phone. A2b (guitar-audio check, NOT a phone check): Audio ML sources CC0/CC-BY clips (prefer phone-recorded; GuitarSet fallback, verify licence), credited once in LICENSES.md, no audio in git; set = quiet fingerpicking, hard strums, ringing chord, one clipped take. Android Lead plays them into emulator mic; Design Lead uses the same clip in mockups. Pass: clipped take latches, clean = 0 clips, meter peak within 1 dB of source, tests pass.
- Open pre-release item: real-phone mic take (AGC/NS/limiter).

## 2026-11-19 20:20 — v5 review (f6db92b, db3e5fb)
- Direction ACCEPTED; all agreed fixes present; crimson icon + Archivo wordmark OK.
- v5.1 required: (1) Tone needs transport + Level-matched Original/Toned; (2) chain labels collide ("SPEAKER EQ"); (3) undeclared Atkinson Hyperlegible Next font: declare+license or drop; (4) audit flags 1.5:1 text (unlit segments?) and repeating stripes, contradicting "0 failures"; (5) remove decorative knob dots on Sound; (6) brand sheet sample-screen buttons outside frames.
- Then: build task for Android Lead (theme, log waveform + test, custom knobs + TalkBack, DSEG rename, emulator 200% + launcher masks).
- History purge of 548d4c6/60d5f02 before any remote push (repo local only).

## 2026-11-19 20:30 — v5.1 ACCEPTED (e6569da, after fda8ea3)
- All 6 PM fixes + Guitarist's 3 (Drive default 3, 0.5 steps, Edit-tone row) verified. Fonts proof: Archivo + DSEG7 only. Ghost segments = decorative exception; meter hatch kept as non-colour cue.
- Next: A2b (Android Lead, waiting on Audio ML clips), then v5 build task (theme, log waveform + test, custom knobs + TalkBack, DSEG7 rename, emulator 200% + launcher masks, re-render with A2b clip).
- A2b criteria revised: meter vs saved WAV within 1 dB; clipped clip latches in detector unit test; source-vs-saved gap and emulator latch reported as measurements, no pass/fail.
- Untracked root LICENSES.md + scripts/ — owner to commit or remove.

## 2026-11-19 20:40 — A2b Audio ML half ACCEPTED (2bc92d2)
- 5 Freesound phone clips (lossy HQ previews, uploader-processed); licences re-checked by PM (2x CC BY 4.0, 3x CC0); SHA256 OK; analysis rerun byte-identical (needs venv with soundfile). Shared clip = alomsound "Acoustic Guitar G-D-C" (CC BY 4.0).
- Android Lead half running against revised criteria; detector JVM test on local clipped WAVs (skip if missing, report it ran: 24,822 and 32 runs).

## 2026-11-19 21:45 — A2b ACCEPTED (Android 61802a0, Audio ML 2bc92d2); V5B opened
- PM reran: clean clone 25 tests 0 fail (real-clip tests skip without data, as designed); in main repo ClipDetectorRealClipTest 2/2 ran, skipped=0. Meter vs saved WAV within 0.05 dB (±60 ms) on 14 frames; 0 clips on clean takes; Easy Soup latched ("Clipped at 0:12" take time).
- Finding: A2's emulator audio evidence was recorded with host mic OFF (invalid audio). A2 code/tests stand; A2b supersedes A2's emulator evidence.
- Open: rig scripts live in /tmp (move into riffinery-shots/a2b/scripts); Easy Soup measure take has ~0.75 s of zero gaps above the int16 baseline (possible dropouts) — re-check on real phone. Real-phone mic take still open pre-release.
- Shared-box change by Android Lead: setfacl on /dev/kvm (non-persistent). Rule: ask PM before changing shared-system permissions.
- V5B (tasks/TASK_V5B.md): v5 theme on Record + Review + launcher icon only; Sound/Tone/knobs stay out until A4/A5.
- 21:40: v5.1 re-render (92ef761) ACCEPTED by PM. PM checked: strum take 42.18 s, 0 clip runs; the buffer at 12.00 s peaks at −8.41 dBFS; Easy Soup has 28 clip runs, first at 12.948 s ("Clipped at 0:12"); both uploader pages confirm phone recordings. Rule carried into V5B: once a clip latches, the whole too-loud zone stays lit (in the mockup a −2.26 dBFS buffer lights the top segment).
- 21:40: V5B amended: a clip-latch rim around the display, the tune-up hint shown only before recording, and the waveform's solid-block look is a report-only check (Guitarist's points, Design Lead's spec).
- 21:37: Riccardo approved the v5.1 re-render (92ef761): "Looks great! I want this!" The Design Lead relayed this from its DM.
- 21:50: Record mockups f22e425 ACCEPTED by PM (ready frame with tune-up hint; 4 dp #C8102E rim; live meter, PM confirmed segment 38 lit and 39 unlit at −2.26). Android Lead builds Record against f22e425. TalkBack and 200% are proven in V5B.

## PAUSED 2026-11-19 21:50 (Riccardo: "record where you're at and stop all work", usage limit)
- Current task: V5B (Android Lead), not started on Record. The Android Lead was moving the rig scripts out of /tmp and starting Review and the launcher icon; its state is unverified, so check the git log and working tree on resume.
- V5B spec = tasks/TASK_V5B.md plus the amendments in 3cf61f3 (rim, hint only before recording, waveform report-only) and 033a5a4 (meter segment test incl. −3.0/−60/0/−2.26 boundaries with dB input, not lin→dB; filled #C8102E badge 5.88:1).
- Pending design: the Design Lead's filled-badge clipped frames (not yet committed). Record builds against that commit, not f22e425.
- Accepted today: v5.1 re-render 92ef761 (Riccardo approved), Record mockups f22e425.
- Resume order: 1) Design Lead filled-badge commit, 2) Android Lead V5B, 3) PM review, then the A4 brief.
- 2026-11-25 21:56: RESUMED (Riccardo). Order: Design Lead filled-badge commit; Android Lead continues V5B from PAUSED_HANDOFF.md (Review + launcher now, Record after the badge commit); then PM review.
- 2026-11-25 21:57: PM approved Android Lead re-adding 'sudo setfacl -m u:box:rw /dev/kvm' (shared box only, non-persistent, no udev/group changes) for the V5B emulator evidence.
- 2026-11-25 22:00: Riccardo's rule: sequence tasks so no usage goes on work that depends on unfinished work; run in parallel only when the work is truly independent. Current order:
  - Design Lead: badge commit, then the rounded-logo commit.
  - Android Lead, in parallel because it's independent: Review, the meter test and unit tests only, with no emulator runs.
  - Then Record (after the badge) and the icon (after the logo).
  - Then ONE emulator evidence pass (screenshots, TalkBack, 200%, strum rerun).
  - Then PM review.
  - The Audio ML Engineer and the Guitarist stay idle until V5B is reviewed.
- 2026-11-25 22:05: V5B step 2 (dff35ee..75b33d6) ACCEPTED by PM. Clean clone: 32 tests, 0 fail, 2 skipped (real-clip data gitignored). Meter boundaries and the 48 dB mapping are tested. The APK has only Archivo (6 files) and Riffinery Seg7 (renamed name table, numerals only) plus OFL files. The Review copy 'Coming next' is kept and must be listed in the side-by-side. Next: Record (after the badge commit), the icon (after the logo commit), then the single emulator pass.

## 2026-11-25 22:10 — badge 9dd8553 and rounded logo ff9e2a4 ACCEPTED
- 9dd8553: PM recomputed contrast (white on #C8102E 5.88:1, fill on #0C1220 3.18:1, dropped LED 1.94:1). Clipped frame inspected: rim present, segments 0–37 safe, 38 hatched lit. apps/ untouched.
- ff9e2a4: SVG diff verified as rx="2" ry="2" on the three rects only, in foreground, monochrome, adaptive preview and lockups. Before/after image inspected.
- Open issue for the emulator pass: the unlit hot segment 39 is drawn with red stripes on the track and at 1× reads almost like the lit segment 38. The Android build must show lit vs unlit hot segments clearly; evidence is a zoomed crop at −2.26 dB.
- Next: Android Lead builds Record against 9dd8553 and the icon against ff9e2a4, then runs the single emulator evidence pass. Design Lead: commit or delete the untracked design/logo/5-half-print/v5/before-rounded/.
- 22:13 Riccardo on ff9e2a4: "Even more rounded". The logo is reopened. Design Lead makes one comparison image at rx 2.0, 2.75 and 3.25 (3.25 is fully round ends on the 6.5 bars). Riccardo picks one, then only that radius is committed. Android Lead: Record continues; launcher icon is on hold until the new logo commit.
- 22:20 opencode 1.19.6 installed (free models, no credentials); rules in OPENCODE.md.
- 22:16 Riccardo: logo bars use "apple style rounding", meaning continuous-curvature (squircle) corners instead of circular rx. Design Lead commits that directly with a before/after; Android icon and the emulator pass follow that commit.
- 22:16 Riccardo: opencode uses no paid providers, only free models. This is final.
- 22:20 V5B step 3a (d155f0a, 63f2be6, revert ffca8e3): PM clean clone at ffca8e3 exits 0, 34 tests, 0 failures, 2 skipped. Accepted pending the emulator pass.
  - TalkBack: proof is the UI test plus the accessibility tree. A real TalkBack check on Riccardo's phone is added to the pre-release list.
  - The processing banner must also show on Ready, fixed before the pass.
  - The hot-segment contrast must be measured on a real screenshot.
  - Status bar colour and 411 dp width are report-only.
- Riccardo: use opencode as much as possible to save Grok Bot usage. Team instructed.
- 22:25 Logo d5abdd1 (Apple-style superellipse bar ends) ACCEPTED. Riccardo approved it. Bars are real paths with no rects or raster in the foreground and monochrome SVGs, inside the safe zone at 30.2/33 dp, contrast 6.17:1. Next: Android Lead does the banner fix and icon from d5abdd1, then the single emulator pass.
- 22:26 Riccardo's standing rule: stop all work whenever something big is done, and at minimum at the end of every plan step. The PM explains how it was done, and Riccardo approves before anything continues. V5B ends at the emulator pass, then PM review, then a walkthrough for Riccardo.

## 2026-11-26 00:15 — V5B ACCEPTED by PM (Android at 08c1428). STOPPED for Riccardo's approval
- PM clean clone at 08c1428 exits 0: 34 tests, 0 failures, 2 skipped. APK at /workspace/riffinery-apk/riffinery-v5b-08c1428-debug.apk, containing only Archivo and Riffinery Seg7.
- PM inspected the side-by-side images, the meter crop at −2.26 dB (lit 38 vs unlit 39 now clearly different, 3.10:1 measured) and the icon mask sheet.
- The report says Review at 200% scrolls, with every control at least 48 dp.
- The 10 differences from the mockups are listed in the report. Open for later: TalkBack check on a real phone, launcher masks checked on a real device, a font-scale change resets the app to Home (pre-existing), and screenshot bursts cause audio dropouts (tooling only).
- Whole team stopped. Next step only after Riccardo approves.
- Design Lead signed off on V5B: accepts all 10 differences and adopts "solid hot segment plus hatch" as the new spec. Open issue for after approval: a font-scale change resets the app to Home, which could lose an unsaved take on Review. It needs its own small task and is not part of V5B.

## 2026-12-01 13:55 — Riccardo approved V5B ("Looks good to me, let's go on")
- Next task: **A4a** (`tasks/TASK_A4a.md`), the Python reference DSP chain plus golden vectors, owned by the Audio ML Engineer. Everyone else stays idle; this is a checkpoint for Riccardo after it lands.
- Queued after A4a, in order: A4b, the Kotlin port of the chain against the golden vectors (Android Lead); A5. The font-scale reset fix and A3 come after that, and the plan's iOS→Android doc edit is also pending.

## 2026-12-01 14:25 — A4a (0c90c37) reviewed by PM: one fix required
- Reproduced from a clean clone with the README commands: 162 passed. My own FFT check matches the aliasing numbers (−14.43 dBc without oversampling, −79.89 dBc at 8×). Impulse at sample 12345 stays at 12345 for drive 10 and for hpf 80 + drive 4, with length unchanged. Licences are recorded.
- Shelf reading accepted (flat part).
- Required fix: the fixed −3 dB after the drive makes loudness jump. On a −20 dBFS sine: drive 0 = 0 dB, 0.01 = −3.0, 0.1 = −2.75, 1.0 = +6.4. Make the level continuous in drive with no dip near 0 (S(0) = 0 dB), regenerate the goldens, and add a monotonic small-signal level test.
- Report: % of samples at the guard for the strum clip at drive 10 and with the `extremes` set (known limitation, decision later).

## 2026-12-01 14:30 — A4a ACCEPTED by PM (e4f76d7, DSP version a4a-2). STOPPED for Riccardo's approval
- PM clean clone: 163 passed. PM sweep of a −20 dBFS sine shows the level never drops as drive rises (0 → +0.002 dB at 0.01, +7.39 dB at 1, +19.0 dB at 10). Impulse stays at sample 7777 with hpf 120 + mid +6 + drive 6.
- Guard at ceiling on the strum: moderate 0%, drive 10 at 0.0011%, extremes at 1.01%. Known limitation; decide when presets are set.
- Renders for Riccardo are in /workspace/riffinery-shots/a4a/. Everyone is idle. Next is A4b (Kotlin port with float64 biquads, matching the goldens within 1e-5 and bypass bit-exact), but only after Riccardo approves.
- Design Lead: the steep level rise from drive 0 to 1 will be handled in the UI later (more knob travel for low drive), with no DSP change.

## 2026-12-01 14:50 — Riccardo approved A4a ("For starting it's not bad, keep on going, we'll improve later on")
- Sound quality will be improved later; a speaker cab and effects remain future plan steps.
- Next task: **A4b** (`tasks/TASK_A4b.md`): Kotlin engine plus golden tests only, owned by the Android Lead. Others stay idle. This is a checkpoint for Riccardo after it lands.
- After that: wiring the engine into the app (the Tone screen / Apply tone), then A5.

## 2026-12-01 15:12 — A4b ACCEPTED by PM (efdd44f). STOPPED for Riccardo's approval
- Scope matches the brief: only apps/android changed (engine, tests, a debug benchmark, a tap generator); nothing under src/riffinery or tests/golden.
- PM clean clone with `testDebugUnitTest assembleDebug --rerun-tasks` exits 0: 83 tests, 0 failures, 3 skipped (2 local-only A2b clips + the JVM benchmark). The golden test asserts 48 cases and the sha256 of each.
- PM mutation check: changing the drive level constant from −3.0 to −2.999 makes the golden test fail, so the comparison really bites.
- Reported: 45/48 cases bit-exact, worst error 1.67e-16; benchmark for 60 s with the extremes set is 4.07 s on the JVM and 5.46 s on the emulator (phone speed not measured).
- Proposed next, pending Riccardo: A4c, wiring the engine into the app (Apply tone renders the take with one starter setting off the UI thread, then playback of the toned version). A/B, export and knobs stay in A5 or later.
- Team input for the A4c wiring brief (logged; not started):
  - Guitarist: the tone needs quick feedback, not a full re-render after each knob move.
  - Design Lead: loop a 4–8 s section while tweaking; while rendering, keep playing the last finished sound labelled as the previous setting; a knob change should be audible within about 0.5 s on a mid-range phone.
  - Audio ML: the chain can stream (43 samples, under 1 ms, of delay), so knob changes could apply live per block; a preview window needs about 1 s of pre-roll; export stays the offline render.
  - All agree that timing must be measured on a real phone. That needs Riccardo to sideload a debug APK, which is his call.
- 2026-12-01 15:16 Riccardo agreed to sideload a debug build on his Android phone for timing tests. Explicit A4b approval is still pending.

## 2026-12-01 15:20 — Riccardo approved A4b
- Next task: **A4c0** (`tasks/TASK_A4c0.md`), a real-phone benchmark build owned by the Android Lead. After PM review, Riccardo sideloads it and pastes the numbers; those decide the tone-screen approach (live per-block processing vs render-and-loop). Others stay idle.
- Later, when Riccardo has time: a 30 s acoustic take recorded on his phone with Riffinery's own Record screen (3 s of silence first, keep peaks off the top of the meter).

## 2026-12-01 16:10 CET: A4c0 accepted by PM (86fef24), waiting for Riccardo's phone run
- PM reproduced a clean clone at 86fef24: `testDebugUnitTest assembleDebug assembleBenchmark --rerun-tasks` exit 0, 91 tests / 0 failures / 4 skipped. The benchmark APK says debuggable=false (apkanalyzer), and its only permission is the AndroidX DYNAMIC_RECEIVER_NOT_EXPORTED self-permission.
- Decision: the `DspStream` wrapper is accepted as in scope. It only adds files and leaves no A4b DSP file changed. It is bit-identical to the offline render on 48 goldens × 5 block sizes. With drive on it adds 86 frames of delay (1.79 ms at 48 kHz), which replaces the earlier 43-sample estimate.
- Emulator run 2: offline 13.1× (moderate) and 12.3× (extremes) real time. Streaming p99 is 18–21% of the block time, but 1–18 blocks per run stalled for 74–558 ms. Whether those stalls happen on a real phone is still unknown.
- APK for Riccardo: /workspace/riffinery-apk/riffinery-bench-86fef24.apk (sha256 5f7ede23…d8d0). A checksum MISMATCH on ARM would most likely come from small last-digit differences in the maths library, not a bug.
- Next: Riccardo installs it, runs it and pastes the results. Then the A4c tone-screen brief. Team idle.

## 2026-12-01 17:05 CET: A4c0 phone results (Riccardo, Xiaomi 23124RA7EO, Android 15, battery saver ON, 55%)
- All checksums match the JVM (input, moderate and extremes, offline and streamed), so the output is bit-exact on ARM and no StrictMath change is needed.
- Offline: a 60 s render takes about 15.7–15.9 s (3.8× real time), so a 6 s loop takes about 1.6 s and misses the 0.5 s goal for hearing a change.
- Streaming: p99 is 27–28% of block time. Worst block at 256 frames was 8.1 ms against 5.33 ms; at 1024 frames, 25.7 ms against 21.33 ms. Blocks over 50%: up to 0.26%. The emulator's 74–558 ms stalls did NOT happen.
- Caveat: battery saver was on, so these numbers are pessimistic.
- PM recommendation (needs Riccardo's approval): the A4c tone screen processes the loop live, block by block, with a few blocks of buffer ahead, and export stays the offline render. Headroom shrinks once cab IR, FX and the ML model are added.
- Team input for the A4c brief:
  - Live playback queues 2–3 blocks of buffer (Android Lead) and counts late blocks with real audio output (Audio ML).
  - Export gets a progress bar driven by samples actually rendered, plus Cancel (Design Lead).
  - The cab stage must be benchmarked on Riccardo's phone before live playback is called safe; keep 27% as the baseline budget (Guitarist and Audio ML).
- The team is waiting for Riccardo's approval.

## 2026-12-01 17:10 CET: Riccardo approved A4c0 and the live-preview direction ("Yes I'm happy, keep on going")
- Next: **A4c** (`tasks/TASK_A4c.md`).
  - Step 1: the Design Lead corrects the Tone frame to the real chain (no Speaker; Low cut fixed; order gain → low cut → EQ → drive → guard; no A/B switch until A5).
  - Then PM review.
  - Step 2: the Android Lead builds live preview (fixed 86-frame latency, settings applied at block boundaries with state kept, dropout counter, `preview` build type).
  - Then PM review, then STOP for Riccardo.
- PM decisions:
  - The 80 Hz low cut is fixed and not exposed.
  - Review's Apply tone opens Tone directly; Sound comes in A5.
  - Settings are kept for the session only.

## 2026-12-01 17:30 CET: A4c Step 1 accepted (fbbb374)
- PM checked: only `design/` changed. The Tone frame at 1x and at 200% scrolled shows the real chain order, no Speaker, a fixed Low cut, no A/B in the player bar, Repeat as a state, and the starter values. Review's Apply tone is enabled. Render checks: 0 failures.
- Copy fix built in Step 2: Output guard caption is "stops the sound from clipping". For A5: the Sound summary still says "Speaker".
- Step 2 (Android Lead) started.

## 2026-12-01 18:15 CET: A4c Step 2 accepted by PM (2677ff0), STOP for Riccardo
- Live Tone screen: the loop plays live with knobs applied at block boundaries and a fixed 86-frame latency. Bit-exact with offline when settings don't change. 105 tests, 0 failures. Preview APK at `/workspace/riffinery-apk/riffinery-preview-2677ff0.apk` (non-debuggable, no new permissions).
- Decision: the live-path subnormal flush is accepted (real-time guard, inaudible); a silence-then-signal test follows later.
- Waiting on Riccardo: phone test (2 minutes of knob moves on a real take, dropout caption) plus listening to a4c_knob_sequence.wav and a4c_drag_sweep.wav. If there's zipper noise, A4d (smoothing) comes next; otherwise A5 (A/B, export, Sound-frame "Speaker" fix).
- Team idle.

## 2026-12-01 18:56 CET: Riccardo approved A4c ("Great job guys keep on going")
- Correction from the team, accepted: the A4c jump report was not clean for every change. EQ mid +1 → −6 had a small extra step (0.632 against 0.602 held). A4d smoothing stays parked until someone actually hears a click (wired headphones, big mid move on a sustained chord).
- Next: **A5 Step 1** (`tasks/TASK_A5.md`): Audio ML designs the A/B loudness-match method in Python, with goldens. Everyone else is idle.
- 18:57: Riccardo tested A4c on his phone and said it "sounded good". Still open, though not blocking A5 Step 1: the Dropouts count and whether a big mid move on a ringing chord clicked on wired headphones.

## 2026-12-01 19:15 CET: A5 Step 1 accepted (5a65140), Step 2 go
- BS.1770 loudness match in Python plus goldens. PM clean-clone run: 190 passed, 1 skipped (the take-based golden check runs only where the local take exists). A/B never boosts; toned is turned down about 10–13 dB to match the dry.
- Next: **A5 Step 2**, the Design Lead's Sound frame (A/B switch, chain summary without Speaker, Export WAV states). design/ only. Then Step 3: Android Lead, A/B in the live player plus the Kotlin port of the loudness match. Then Step 4: export.
- Still open: the Dropouts count from Riccardo's phone and the click check; nobody has listened to the A5 matched pair yet.
- 19:20 amendment: the Level-matched tag lights only on a measured gain ("Matching level…" otherwise). New Step 2b (Audio ML, Python): running ~1 s power-ratio match to stop the pumping after drive changes, before the Android step.
- 2026-12-02 01:10: Riccardo listened: "still isn't sounding the best but it's a good starting point". PM asked what bothers him most. Team hypothesis: the missing cab stage causes fizz; it's a candidate to come forward right after A5 (decision waits on his answer). The Design Lead hadn't started Step 2 by 01:09, so the PM sent a priority nudge.
- 2026-12-02 01:55: A5 Step 2 (Sound frame) ACCEPTED, a9f5351 + 99212ae. The guard hardly acts at drive 10 (1.03 dB on 0.001% of samples), and the export is the same signal as A/B. New open issue: hot_clean (+12 dB gain, no drive) hard-clips 16% of samples through the guard, to be handled after A5. Step 2b brief written (Audio ML, Python running match). Next: Step 2b.
- 2026-12-02 14:40: History purged of 64 third-party reference images (Riccardo approved). Every commit hash changed; the old-to-new map is in .git/filter-repo/commit-map, and the pre-purge backup is /workspace/riffinery-backup-prepurge-20261202-1433. Pushed master (11520e2) to https://github.com/sickrichmond/Riffinery, then logged out of GitHub on the box. The repo is publicly readable.

- 2026-12-03 08:20: Riccardo approved moving the cab stage earlier if the drive sweep (0-10, level-matched) shows the drive character itself, not just the max setting, is too distorted. Step 2b stalled 23:37 (aborted command), resumed 08:2x.

- 2026-12-03 08:30: A5 Step 2b (8307fcd) reviewed. Clean clone 200 passed/1 skipped reproduced; scope Python/docs/tests only. Steps pass (0.44-1.15 s, overshoot <=0.63 dB). MISS: held wobble 2.08 dB p-p 2-30 s (0.29 dB 10-30 s), drive-compression drift; not waived. Sweep segments drive 6/8 end ~0.6-1 dB off dry. Waiting on Riccardo: listen to sweep (distortion verdict decides cab-earlier) and the drift. Step 3 not started.

- 2026-12-03 08:33: Riccardo: drive 4 also too distorted (heard on flawed sweep). Points to drive character -> cab stage moves to right after A5 (per his OK); confirm with same-phrase sweep. 2b fixes assigned: same-phrase sweep + lock-when-stable tag rule.

- 2026-12-03 08:40: 2b fix 2 (58192a3) accepted: clean clone 202 passed/1 skipped reproduced. Lock at 4.9 s held starter, 1.21 dB under whole-take match (known limitation). Fix 1 (lead sweep) BLOCKED: no licensed lead-line take; asked Riccardo for a ~10 s phone lead take (held note, bend+vibrato, palm mutes, hard/soft pick). Step 2b closes when sweep is listened to.

- 2026-12-03 15:57: Riccardo on the lead sweep (AcousticTwang 108-118 s): drive 4 already "crazy distorted". Drive character confirmed as the problem. Proposed next step: Python-only tone fix (gentler drive curve, plus a basic licensed cab IR stage), judged by re-sweeping the same phrase; A5 Steps 3-4 held. Awaiting his OK.

- 2026-12-03 15:58: Riccardo approved tone fix first. A5 Step 2b closed (accepted). A5 Steps 3-4 on hold. New step T1 (Audio ML, Python only): gentler drive curve + basic cab stage after drive; evidence = same-phrase re-sweep + old/new drive-4 A/B. Stop for Riccardo listening.

## 2026-12-03 16:25 — T1 tone fix (03fba61 on 013db4a) reviewed
- PM reproduced: clean clone 221 passed, 1 skipped. Renders in /workspace/riffinery-shots/t1b/.
- First report (013db4a) sent back: missing pickup filter, input reference, per-note distortion, hex k. Rework 03fba61 covers all of them.
- Drive 4 per-note distortion: soft 0.13-0.51 %, hard 3.1-5.0 % (old: 10-26 % / 60-70 %). Numerically meets target; untested by ear.
- Open: drives 0 and 2 sit ~4 dB under dry after lock (listening bias). Defaults for pickup/cab (on? switch?) are Riccardo's call; Design Lead recommends cab always on.
- STOP: waiting for Riccardo to listen. A5 Steps 3-4 stay on hold.

## 2026-12-04 09:12 — T1c (drive curve only)
- Riccardo heard T1b as muffled: the pickup and cab filters stacked cut the highs, and drive 0 sat 4 dB under dry. Decision: pickup and cab stay off; keep only the new drive curve (k(4)=1.5, k(10)=12 = old drive 4).
- T1c renders in /workspace/riffinery-shots/t1c/ (FLAC sent to Riccardo). All segments are within 0.6 dB of dry up to drive 6; drive 8 is −1.3 dB and drive 10 is −2.0 dB.
- Drive 0 is not identical to dry: the starter preset's 80 Hz low cut plus ±1 dB EQ. Riccardo is asked whether 0 should equal dry.
- STOP: waiting for Riccardo's listen.

## 2026-12-04 10:16 — T1d assigned (Audio ML Engineer, Python only)
- Riccardo: drive 0 must equal dry; the breakup should build steadily rather than stay clean below 8; old drive 4 should land at about 8-9.
- Brief: starter preset has no low cut and a flat EQ, so drive 0 is bit-identical to dry in Python. Same curve shape, with k(3)=1.5 and k(8.5)=12 (B≈0.30, so k(10)≈19.6). Sweep: dry, then drives 0 and 2 to 10, plus old drive 4 against new drives 8 and 9. Files go to the PM only.
- Step 3 note (Android Lead): on the phone, drive 0 = dry after the 86-frame delay, within one float32 rounding; test against the stored hex k values.
- Room rule: only the PM answers Riccardo's requests; others may comment afterwards.

## 2026-12-04 10:24 — T1d delivered (f7c0452)
- PM reproduced: clean clone 223 passed, 1 skipped. Drive 0 is bit-identical to dry with STARTER_PRESET (flat EQ, low cut off, drive 3).
- k(3)=1.5, k(8.5)=12, k(10)=19.33. Median-note distortion: 0.7 % at drive 2, 5 % at 4, 11 % at 5, 19 % at 6, 30 % at 7, 42 % at 8, 54 % at 9, 65 % at 10. Old drive 4 = 48 %.
- Open: drives 6-9 sit up to about 2 dB under dry after lock (known running-match limitation).
- STOP: FLACs sent to Riccardo. Waiting for his listen and approval before Steps 3-4.

## 2026-12-04 10:30 — T1 APPROVED by Riccardo (f7c0452)
- Riccardo: "Ok, now it is good!" T1 is closed. Pickup and cab stay off by default.
- Next: A5 Steps 3-4 (Android A/B on t1d goldens, Kotlin port with stored hex k, export). Waiting for his go-ahead.

## 2026-12-04 11:40 CET: A5 Step 3 (ecb662a) reviewed by PM. Code passes; 2 fixes before Riccardo's Xiaomi run
- Reproduced from a clean clone: 134 tests (126 passed, 8 skipped, 0 failed); lint clean. The 4 skips whose data is on the box pass when pointed at it. T1d goldens worst error 1.8e-15 (8 cab cases filtered, cab not ported); k 0 ulp from the stored hex. Kotlin vs Python on the phrase at drives 3 and 7 is bit-identical (same sha256); levelling gain 19.896260 dB. APK rebuilds identically from ecb662a. Scope: only apps/android; pickup and cab refused; level note computed at runtime (−2.496649 gives "about 2 dB").
- Required: (1) a Riccardo-run section in RESULTS.md that states what the automated live run toggles and moves, with those counts logged in results.txt; (2) the click check normalised by the applied gains (worst ratio 0.999 gained vs 4.25 for an instant switch; the reported 0.73 is ungained).
- Notes: drive 0 vs dry is asserted at ≤1 ulp in the live path (0 ulp observed). The A5 bench screen is debug/preview only. A/B moves from Tone to Sound in Step 4 (Design Lead). Design level-note example fixed in c68d74d. The emulator setfacl on /dev/kvm reverted itself; no lasting system change.
- Next: Android Lead fixes, then the PM sends the run to Riccardo, then Xiaomi results are compared with Python. STOP for Riccardo before Step 4.

## 2026-12-04 12:25 CET: mono levelling decided and fixed; A5 Step 3 sent to Riccardo for the Xiaomi run
- Decision (PM): a mono take is measured as dual-mono for the −18 LUFS input reference, so the phone hears the drive level Riccardo approved in T1d (+16.886 dB on the phrase, not +19.896).
- Audio ML c834a90 (Python): clean clone 224 passed, 1 skipped (reproduced by PM); goldens and T1d evidence unchanged.
- Android 273acfe (run steps, gain-normalised click check: drive 7 crossfade about 1.0 vs instant switch 2.8–5.0; drive-3 phrase row marked not a pass) and ef12aaf (dual-mono port): clean clone 141 tests, 0 failures (reproduced by PM). Kotlin vs Python at drives 3 and 7 on the phrase: max sample difference 0.0. Phrase lock −3.09 dB, so the note reads "about 3 dB" (expected; −2.4966 is the stereo starter golden).
- APK /workspace/riffinery-apk/riffinery-preview-ef12aaf.apk. Waiting on Riccardo's Xiaomi run (RESULTS.md steps), then the box compare, then STOP for his approval before Step 4.
- Step 4 item: A/B moves from the Tone screen to the Sound screen.
