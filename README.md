# Riffinery (Python prototype)

Record the idea. Hear the record. Offline Python reference for Riffinery's processing.

## Current state (A4a: reference DSP chain)

`python -m riffinery render` runs one WAV through a fixed chain:
input gain -> high-pass -> 3-band EQ -> pickup filter (optional) -> 8x oversampled soft-clip drive -> cab (optional parametric
speaker model) -> output guard (-1 dBFS).
There is no cab, effects, presets other than `bypass`, or ML. Details, formulas and filter
design: `docs/A4A_DSP_REFERENCE.md`. Golden vectors for the Android port: `tests/golden/`.

## Install and test

Requires Python 3.11+. The `audio` extra (numpy, scipy, soundfile) is needed for rendering and for
the tests; `dev` adds pytest.

```bash
python3.11 -m venv .venv
.venv/bin/pip install -e ".[audio,dev]"
.venv/bin/python -m riffinery --help
.venv/bin/pytest -q
```

## Render

```bash
.venv/bin/python -m riffinery render in.wav --preset bypass --output out.wav
.venv/bin/python -m riffinery render in.wav --params params.json --output out.wav [--force]
```

`params.json` keys (all optional, out-of-range values are rejected, never clamped):
`bypass` (bool), `input_gain_db` (-12..12), `hpf_hz` (0 = off, or 20..200), `eq_low_db`,
`eq_mid_db`, `eq_high_db` (-12..12 each), `drive` (0..10), `pickup` and `cab` (true/false, default false).
Input reference level: normalise the whole take to -18 LUFS first (`loudness.input_reference_gain_db`). Input: 16/24-bit PCM or float32 WAV,
mono or stereo, at its own sample rate. Output: float32 WAV at the same rate and length.

## Regenerate the golden vectors

```bash
.venv/bin/python scripts/make_goldens.py      # rewrites tests/golden/ (byte-identical on rerun)
.venv/bin/python scripts/a4a_measure.py [WAV ...]   # aliasing and level numbers
```
