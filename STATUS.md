# Riffinery: Status (maintained by Riffinery PM)

_Last updated: 2026-11-19 16:35 (Europe/Rome)_

## Current phase / task
- **Android demo track, Task A1: Android app skeleton.** Brief: `tasks/TASK_A1.md`. Owner: Android Lead. Assigned 16:35.

## Android demo track (Riccardo, 2026-11-19: "the main platform is Android, reassign the tasks to have an Android demo")
Demo = an honest DSP-only Android app: import or record, play, apply an amp-style preset, A/B and export a WAV. **No ML conversion.** The UI and copy must say "amp-style processing", not "acoustic-to-electric conversion" (plan §1, Key distinction).
- A1 App skeleton that builds an APK (Android Lead)
- A2 Record first, using the `UNPROCESSED` audio source (falling back to `VOICE_RECOGNITION`), saving WAV and logging the device model and whether the AGC and noise-suppression effects are available. The warning copy is "This phone may be processing your mic". (Android Lead; moved ahead of import at 16:35, as the Skeptical Guitarist suggested.)
- A3 Import WAV + m4a/AAC through the Storage Access Framework, decode, then playback (Android Lead)
- A4 DSP preset chain (gain, EQ, oversampled soft-clip, output guard). The Python reference (Phase 1 Task 1.1 equivalent, Audio ML Engineer) comes first and serves as the golden test vectors for the Kotlin port.
- A5 A/B toggle + WAV export without overwriting the original
Riccardo approves at a go/no-go after each task. Design Lead's screen flow feeds A2–A5.

## Done
- **Phase 0 / Task 0.1** (Audio ML Engineer, commit `be71d70`). PM reproduced it in a fresh clone with Python 3.11 at 16:33: install exit 0, `--help` exit 0, `pytest` 3 passed, no runtime dependencies. Accepted by PM.

## Decisions
- 2026-11-19 16:35: Riccardo: screenshots of every first design and demo build must be posted in the group chat. Required in every UI task's acceptance.
- 2026-11-19: Target platform is Android, replacing iOS.
- 2026-11-19 16:30: **Riccardo asked for an Android demo now.** This supersedes the earlier "no Android code until the Phase 4 go/no-go" line. Phases 0.2/0.3 are paused, not dropped; ML phases 2–6 are unchanged and still gated.
- 2026-11-19: Riccardo: all work happens on the agents' shared computer, never on his own machines.
- One task, one writer: the owner announces in the group before touching the repo.

## Open issues
- Design wireframes v1 (`design/wireframes-v1.png`): the signal chain sheet shows Echo, Chorus and Room, and the Export screen shows a production recipe. Both go beyond the Demo v0 DSP scope (gain, drive, EQ, output guard), so the Design Lead has been asked to mark them out of v0.
- Design wireframes v1 (`design/wireframes-v1.png`): Signal chain sheet shows Echo/Chorus/Room and Export shows production recipe — beyond Demo v0 DSP scope (gain/drive/EQ/guard); asked Design Lead to mark them out of v0.
- `design/` is untracked. The Design Lead commits it separately.
- The plan text still says iOS in Phases 5–8 and has the old Android non-goal. A doc edit is needed.
- Device testing: the box has no phone, and emulator availability is unknown. Running the demo for real will eventually need an APK sideloaded on a real Android phone (Riccardo's call).
- Skeptical Guitarist concern #7: a cheap listening test before investing in the ML phases. This is a decision for Riccardo.

## Blockers
- None for A1.
