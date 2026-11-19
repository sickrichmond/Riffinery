# Riffinery Android demo (Task A1: app skeleton)

A single-activity Kotlin + Jetpack Compose (Material 3) app that shows "Riffinery" and the build
version. No audio, recording, import, DSP or ML yet (those are tasks A2 to A5).

- Package: `com.riffinery.app`, `minSdk` 26 (Android 8.0, the first version with AAudio, which the
  recorder in A2 and later Oboe rely on), `targetSdk`/`compileSdk` 35.
- Toolchain: Gradle 8.9 (wrapper, pinned), Android Gradle Plugin 8.7.3, Kotlin 2.0.21,
  Compose BOM 2024.12.01, JDK 17.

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
