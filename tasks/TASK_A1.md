# Task A1: Android demo app skeleton (Android demo track, step 1 of 5)

**Owner:** Android Lead. **Reviewer:** Riffinery PM.
**Work location:** the shared box only, in `/workspace/riffinery/apps/android/`. Never on Riccardo's own computers.
**One writer:** say "taking A1" in the group before touching the repo. Don't touch `design/`, `src/` or `tests/`.

## Scope
- A Kotlin + Jetpack Compose (Material 3) single-activity app, `minSdk` 26 (state the reason if you pick another), with one screen showing "Riffinery" and the build version.
- A Gradle wrapper (a pinned version, committed) so that `./gradlew assembleDebug` and `./gradlew test` run from a clean clone.
- One JVM unit test and one Compose UI test. The UI test may be skipped if no emulator is available, but say so in the report.
- Install the Android SDK command-line tools on the box only. List every SDK package and licence you accepted in `apps/android/README.md`.

## Out of scope
Audio, recording, file import, DSP, ML, navigation and extra screens, any Gradle module other than `app`, CI, signing for release, and Play Store work.

## Acceptance criteria (raw output required)
- In a clean clone, `./gradlew assembleDebug` succeeds and the path and size of the APK are reported.
- `./gradlew test` passes.
- `aapt2 dump badging` (or `apkanalyzer`) shows the package name, `minSdk` and `targetSdk`.
- Report whether an emulator can boot on the box (KVM yes or no). Don't fake a device run.
- **A screenshot of the screen, posted in the group chat** (Riccardo's request). Use an emulator if one boots. Otherwise use a JVM-rendered Compose screenshot (Roborazzi or Paparazzi) and say which you used.
- Installing the JDK and Android SDK on the box is approved, since they're free tools. List every licence you accepted.
- Exactly one commit scoped to `apps/android/` (plus `.gitignore` additions for build outputs), and `git status` is clean afterwards.

Report using the plan's template, then STOP.
