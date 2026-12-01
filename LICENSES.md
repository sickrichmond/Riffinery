# Third-party material

Design assets have their own list in `design/LICENSES.md`.

## Python runtime dependencies (`audio` extra, A4a)

Installed from PyPI, not vendored in this repo. Versions used for A4a: numpy 2.4.6, scipy 1.17.1,
soundfile 0.14.0 (licences read from the installed wheels' metadata on 2026-12-01).

- **numpy** — BSD-3-Clause (the wheel's licence expression also lists 0BSD, MIT, Zlib and CC0-1.0
  for bundled parts; the Linux wheel bundles OpenBLAS (BSD-3-Clause) and the GCC runtime
  (GPL-3.0-or-later WITH GCC-exception-3.1)). https://numpy.org/doc/stable/license.html
- **scipy** — BSD-3-Clause. The Linux wheel bundles OpenBLAS (BSD-3-Clause), LAPACK
  (BSD-3-Clause-Open-MPI) and the GCC runtime (GPL-3.0-or-later WITH GCC-exception-3.1), per the
  wheel's `LICENSE.txt`. https://github.com/scipy/scipy/blob/main/LICENSE.txt
- **soundfile** (python-soundfile) — BSD-3-Clause. Its wheel bundles **libsndfile**, which is
  LGPL-2.1-or-later (`_soundfile_data/COPYING`). Used only by the offline Python reference, never
  shipped in the Android app. https://github.com/bastibe/python-soundfile

The golden WAVs in `tests/golden/` are generated from synthetic signals by
`scripts/make_goldens.py` and contain no third-party audio.

## Audio test clips

Test audio is local-only (`data/`, gitignored) and is never committed or shipped. The full list of
A2b clips, their licences and attribution is in `data/README.md`. The one clip shared by the Android
emulator test and the v5 design mockups is:

- "Acoustic Guitar G-D-C" by alomsound — https://freesound.org/s/765330/ — licensed under
  CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). Recorded on an iPhone 14 Pro Max internal
  mic (per the uploader). Changes: Freesound's Ogg Vorbis "HQ" preview was decoded to 32-bit float
  WAV. Any waveform drawn from it in the mockups is derived from this recording.
