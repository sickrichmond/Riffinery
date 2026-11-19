# data/ — local-only audio (A2b licensed guitar test clips)

Everything in `data/` is gitignored **except this README**. Audio is never committed. To rebuild
`data/a2b/` on another machine, re-download the preview URLs below, check them against
`data/a2b/SHA256SUMS.txt` (sha256 of the downloaded `.hq.ogg` files as fetched 2026-11-19), decode,
and run the analysis (commands at the end).

Licence rule for this folder: **CC0 1.0 or CC BY (3.0/4.0) only.** No NC, no SA, no "Sampling+",
no unclear licence. Every licence below was read from the sound's own Freesound page on
2026-11-19 (the "Go to the full license text" link on the page), not from memory.

All five clips are from Freesound and all five uploaders say on the page that they were recorded on
a phone. GuitarSet was **not** needed and was not used.

## Clips

| # | Role | Title | Author (Freesound user) | Source page | Licence | Phone evidence (quote from the sound page) |
|---|---|---|---|---|---|---|
| 1 | Fingerpicking (hot, not quiet: peak −3.8 dBFS, RMS −22.7 dBFS; uploader does not say whether it was normalised) | J.S.Bach BWV 816 Gavotte | tootoos24 | https://freesound.org/people/tootoos24/sounds/737895/ | CC0 1.0 Universal — http://creativecommons.org/publicdomain/zero/1.0/ | "Recorded on iPhone. Classical guitar." |
| 2 | Hard open-chord strums — **SHARED CLIP** | Acoustic Guitar G-D-C | alomsound | https://freesound.org/people/alomsound/sounds/765330/ | CC BY 4.0 (Attribution 4.0 International) — https://creativecommons.org/licenses/by/4.0/ | "Simple G-D-C chord progression played rhythmically on an steel strings acoustic guitar (Cort MR 710F). Recorded with the internal mic of an iPhone 14 Pro Max throug the AudioShare app. Normalized. Not effects applied." |
| 3 | One chord left to ring out | Guitar Cmin by OMAT | Sadiquecat | https://freesound.org/people/Sadiquecat/sounds/787744/ | CC0 1.0 Universal — http://creativecommons.org/publicdomain/zero/1.0/ | "Recording a friend and their guitar. [...] Phone is a samsung A51, recorded on stock app. This time edited on Audacity, fading out." |
| 4 | Clipped take (realistic: clean most of the time, clips on loud notes) | Easy Soup | Evandro.Meneses | https://freesound.org/people/Evandro.Meneses/sounds/854187/ | CC BY 4.0 (Attribution 4.0 International) — https://creativecommons.org/licenses/by/4.0/ | "Recorded at home using an acoustic nylon-string guitar and a cell phone recorder, Edited using open-source software." |
| 5 | Clipped take, extreme (clipped almost throughout; the flat tops may come from the Premiere edit or an effect rather than mic clipping, despite the title; uploader calls it acoustic; use only as a clip-light latch test) | Intense Distorted Guitar | SamRodeghier | https://freesound.org/people/SamRodeghier/sounds/465945/ | CC0 1.0 Universal — http://creativecommons.org/publicdomain/zero/1.0/ | "Recording of me messing around with my acoustic guitar. Recorded on my iPhone X, and edited in Adobe Premiere." |

### What was downloaded, local files, edits

Freesound's original-file download requires a Freesound login, so none was used. All five files
are Freesound's public **"HQ" preview (Ogg Vorbis, lossy)**, fetched without an account.

| # | Downloaded from (no login) | Format as downloaded | Freesound-listed original | Local original | Local decoded WAV |
|---|---|---|---|---|---|
| 1 | https://cdn.freesound.org/previews/737/737895_4501116-hq.ogg | Ogg Vorbis, 48 kHz, mono, ~110 kb/s | M4a (.m4a), 48 kHz | `data/a2b/fingerpicking_fs737895_tootoos24_bach-gavotte.hq.ogg` | `data/a2b/fingerpicking_fs737895_tootoos24_bach-gavotte.f32.wav` |
| 2 | https://cdn.freesound.org/previews/765/765330_13691957-hq.ogg | Ogg Vorbis, 44.1 kHz, stereo (L = R, dual mono), ~192 kb/s | Wave (.wav), 44.1 kHz | `data/a2b/strum_fs765330_alomsound_acoustic-gdc.hq.ogg` | `data/a2b/strum_fs765330_alomsound_acoustic-gdc.f32.wav` |
| 3 | https://cdn.freesound.org/previews/787/787744_5287430-hq.ogg | Ogg Vorbis, 48 kHz, stereo (near-identical channels, r = 0.999998), ~192 kb/s | Wave (.wav), 48 kHz | `data/a2b/ringout_fs787744_sadiquecat_cmin-chord.hq.ogg` | `data/a2b/ringout_fs787744_sadiquecat_cmin-chord.f32.wav` |
| 4 | https://cdn.freesound.org/previews/854/854187_10582689-hq.ogg | Ogg Vorbis, 48 kHz, stereo (true stereo, r = 0.979), ~192 kb/s | Wave (.wav), 48 kHz, 16-bit | `data/a2b/clipped_fs854187_evandro-meneses_easy-soup.hq.ogg` | `data/a2b/clipped_fs854187_evandro-meneses_easy-soup.f32.wav` |
| 5 | https://cdn.freesound.org/previews/465/465945_3402804-hq.ogg | Ogg Vorbis, 48 kHz, mono, ~110 kb/s | Mp3 (.mp3), 48 kHz (so the preview is lossy twice) | `data/a2b/clipped-extreme_fs465945_samrodeghier_intense-distorted.hq.ogg` | `data/a2b/clipped-extreme_fs465945_samrodeghier_intense-distorted.f32.wav` |

**Edits by us:** decode only — `ffmpeg -i X.hq.ogg -map_metadata -1 -c:a pcm_f32le X.f32.wav`
(native sample rate and channel count kept, float32, no gain, no trim, no resample). The mono
downmix used for the "mono" numbers is computed in memory by the analysis script, ((L + R) / 2), and
not written to disk. Edits by the uploaders, as they state them: #2 "Normalized", #3 fade-out in
Audacity, #4 edited in "open-source software" (tagged "Reverb"), #5 edited in Adobe Premiere, #1
none stated.

### Required attribution text

CC BY 4.0 requires credit (title, author, source, licence, and a note if changed). CC0 requires
nothing, but we credit anyway as a courtesy.

1. "J.S.Bach BWV 816 Gavotte" by tootoos24 — https://freesound.org/s/737895/ — CC0 1.0 (no attribution required).
2. "Acoustic Guitar G-D-C" by alomsound — https://freesound.org/s/765330/ — licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: decoded from Freesound's Ogg Vorbis preview to 32-bit float WAV.
3. "Guitar Cmin by OMAT" by Sadiquecat — https://freesound.org/s/787744/ — CC0 1.0 (no attribution required).
4. "Easy Soup" by Evandro.Meneses — https://freesound.org/s/854187/ — licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Changes: decoded from Freesound's Ogg Vorbis preview to 32-bit float WAV.
5. "Intense Distorted Guitar" by SamRodeghier — https://freesound.org/s/465945/ — CC0 1.0 (no attribution required). The uploader asks "just let me know if you do" use it; that is a courtesy request, not a licence condition. We have not contacted them.

## Shared clip

**#2 "Acoustic Guitar G-D-C" by alomsound** is the one shared clip: the Android Lead plays it into the
emulator microphone, and the Design Lead uses it for the v5 waveform/meter mockups. It is credited
once in the root `LICENSES.md`.

Why this one: it is the only take that is hard open-chord strumming, it was recorded on a phone's
**internal mic** (iPhone 14 Pro Max) with no effects, and its first ~0.75 s are quieter (20 ms-slice peaks about
-12 to -19 dBFS) before the strums hit, so the waveform and meter show both quiet and loud playing. It is
also hot without clipping by the app's rule: peak -0.01 dBFS, only 2 samples at or above 0.99, no
run of 3, so the app should show **0 clips**.

**Warning for the emulator test:** 0.99 is -0.087 dBFS, so this file has under 0.1 dB of headroom
before the clip rule. Any gain above unity in the playback → emulator-mic path (or resampling
overshoot from 44.1 kHz to the recorder's rate) can create a real clip run. If the app latches a
clip on this take, check the playback gain before calling it a detector bug.

## Reference analysis (`scripts/a2b_analyze.py`)

Rule mirrored from the app: a clip is a run of >= 3 consecutive samples with |x| >= 0.99
(`ClipDetector.kt`), counted once per run and timestamped at its first sample. The meter is the loudest
|x| in each 20 ms buffer (`sampleRate / 50` samples, non-overlapping from sample 0), floored at
-60 dBFS, fill = (dBFS + 60) / 60 clamped to 0..1 (`TakeRecorder.kt`, `Waveform.peakDbfs`,
`RecordScreen.LevelMeter`). "Mono" = (L + R) / 2 in float32, which is what the emulator mic
effectively gets from a stereo file; mono files are used as-is. The loudest 20 ms slice always
contains the true sample peak, so those two columns match by construction.
These are the reference numbers for the PM's "meter peak within 1 dB of the source" check.

| File | Dur | SR | Ch | Peak dBFS (mono / max ch) | RMS dBFS (mono) | Loudest 20 ms slice (mono) | Meter fill | Clips (mono) | First clip | Clips per channel |
|---|---|---|---|---|---|---|---|---|---|---|
| clipped-extreme_fs465945_samrodeghier_intense-distorted.f32.wav | 0:35 (35.2 s) | 48000 | 1 | +1.12 / +1.12 | -3.03 | +1.12 @ 26.02 s | 1.000 (full) | 24822 | 0:00 | (mono file) |
| clipped_fs854187_evandro-meneses_easy-soup.f32.wav | 3:45 (225.2 s) | 48000 | 2 | +0.22 / +0.27 | -13.29 | +0.22 @ 34.02 s | 1.000 (full) | 32 | 0:08 | 37, 57 |
| fingerpicking_fs737895_tootoos24_bach-gavotte.f32.wav | 2:26 (146.1 s) | 48000 | 1 | -3.79 / -3.79 | -22.68 | -3.79 @ 28.40 s | 0.937 | 0 | - | (mono file) |
| ringout_fs787744_sadiquecat_cmin-chord.f32.wav | 0:06 (6.4 s) | 48000 | 2 | -2.01 / -2.01 | -25.05 | -2.01 @ 0.16 s | 0.967 | 0 | - | 0, 0 |
| strum_fs765330_alomsound_acoustic-gdc.f32.wav | 0:35 (35.6 s) | 44100 | 2 | -0.01 / -0.01 | -15.58 | -0.01 @ 6.16 s | 1.000 | 0 | - | 0, 0 |

Notes on the table:
- Peaks above 0 dBFS (#4, #5) are decoder overshoot in the lossy Vorbis preview; a recorder would hold these at full scale. The meter fills to 100 % and stays there.
- #4 is clipped for real: 32 runs on the mono downmix (37 left, 57 right), first at 0:08 (8.93 s), mono runs are 4–46 samples long (0.08–0.96 ms at 48 kHz), most of them 10+, sitting flat at about 0.99. That is a flat top, not codec ripple, which only gives 1–2 sample overs. It is clean before 0:08. #5 is clipped almost throughout (RMS -3 dBFS, 24,822 runs, first at 0:00 = 0.25 s); good for "the light latches at once", not for a realistic take.
- Neither uploader says whether the clipping came from the phone's input or from their editing (#4 "edited using open-source software", #5 "edited in Adobe Premiere"). What we can say is that the clipping is in the published file.

## Reproduce

```bash
python3 -m venv /tmp/rfa && /tmp/rfa/bin/pip install numpy soundfile
mkdir -p data/a2b && cd data/a2b
curl -L -o strum_fs765330_alomsound_acoustic-gdc.hq.ogg https://cdn.freesound.org/previews/765/765330_13691957-hq.ogg
# ... same for the other four URLs and filenames above ...
sha256sum -c SHA256SUMS.txt     # SHA256SUMS.txt is local too; the hashes are listed below
for f in *.hq.ogg; do ffmpeg -v error -y -i "$f" -map_metadata -1 -c:a pcm_f32le "${f%.hq.ogg}.f32.wav"; done
cd ../.. && /tmp/rfa/bin/python scripts/a2b_analyze.py   # prints the table, writes data/a2b/analysis.json
```

sha256 of the downloaded previews (2026-11-19):

```
da35c127470f4b8f2deba548c19b410fe610e7334a2476d69e1c374e39e98e5f  clipped-extreme_fs465945_samrodeghier_intense-distorted.hq.ogg
25ee4a682b78cb4cf2b5969fa9c92f7cf8be59c2fcde51c1350a67398eb18ab6  clipped_fs854187_evandro-meneses_easy-soup.hq.ogg
f75cd24c104ae205f419cae64a258bb3de872cda1547920e7868b910eb724c0c  fingerpicking_fs737895_tootoos24_bach-gavotte.hq.ogg
ca6de06471b310facf08a172124c26df1da7ef50b90cc95c8c45ca3f48a25eb9  ringout_fs787744_sadiquecat_cmin-chord.hq.ogg
61c73da138378824370c77a871e35a58be9c76db711e0545f55a9847958b2f47  strum_fs765330_alomsound_acoustic-gdc.hq.ogg
```

## Known gaps

- **Lossy previews, not originals.** Vorbis can create overs and inter-sample peaks and smears flat tops. Clip counts and peaks are for these preview files, not the uploaders' originals.
- **Not a real-phone check.** These are phone recordings, but after the uploaders' editing (normalising, fading, possibly limiting) and Freesound's transcoding. Playing them into the emulator still goes through the emulator's own mic path. The real-phone take (Riccardo's phone, our recorder) is still open before release.
- **Instrument mix:** #1 and #4 are nylon-string classical guitar, #2 is a steel-string acoustic, and the guitar type isn't stated for #3 and #5. #4 is tagged "Reverb".
- **#3's ring-out is shortened** by the uploader's Audacity fade-out (−2 dBFS to about −70 dBFS over 6.4 s), so the very end is a fade and not the natural decay.
- We did not do a listening check of the role labels beyond the uploaders' descriptions and level/envelope analysis. A person should listen before the clips are used as evidence.
