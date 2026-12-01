# Riffinery Bench

A short guide to install and run the benchmark app. Thanks for helping!

The app on your phone is called **Riffinery Bench**. The file is named `riffinery-bench-<commit>.apk`.

It is a separate app (package `com.riffinery.app.bench`). It installs next to the normal Riffinery app and does not replace it.

It plays no sound, records nothing, and needs no permissions and no internet.

## Install

1. Download the APK from the chat on your phone.
2. Open the file.
3. If Android says installing from this source is not allowed, tap Settings and turn on "Allow from this source" for the app you opened it from (Chrome, Files, or your chat app). Then go back and tap Install.
4. If Play Protect warns about an unknown app, tap "More details" then "Install anyway". It is signed with a developer test key, not a Play Store key.

## Run

1. Unplug the charger (charging changes the speed).
2. Close other apps.
3. Turn off battery saver.
4. Open Riffinery Bench and tap Run.
5. Leave the phone alone with the screen on until the status says "done in ... s". The app keeps the screen on by itself. It does 36 renders of a 60-second test signal and can take about 5 to 15 minutes.
6. Do not switch apps meanwhile.

## Send the results

1. Tap "Copy results" and paste the text into the chat.

If any line says MISMATCH, paste it anyway. It is useful.

## Remove it afterwards

1. Long-press the Riffinery Bench icon, choose App info, then Uninstall.

## For the team

Build with `./gradlew assembleBenchmark` (output `app/build/outputs/apk/benchmark/app-benchmark.apk`).

The build type `benchmark` is not debuggable and is signed with the standard Android debug key from `~/.android/debug.keystore` on the build machine (never committed). The applicationId suffix is `.bench`.

The screen code lives in `app/src/benchmark` and the shared benchmark code in `app/src/benchkit`. The expected checksums come from `BenchKitTest` on the JVM.
