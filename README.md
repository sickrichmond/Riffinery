# Riffinery

*Record the idea. Hear the record.*

Riffinery takes a phone recording of **one acoustic guitar** and lets you hear how the
**same performance** could sound as an electric-guitar-style production. The eventual
product is an **Android** app; this repository starts with a small offline Python
audio/ML prototype, following `RIFFINERY_IMPLEMENTATION_PLAN.md`.

## Narrow MVP (later phases, fully offline)

One acoustic-guitar WAV in; an electric-style render through a small editable
amp/cabinet/effects chain, A/B against the untouched original, and export of the
processed WAV plus a readable production recipe. No live playing, no multitrack.

## Current state (Phase 0 / Task 0.1)

Only the skeleton exists: an installable package, `python -m riffinery --help`, and smoke
tests. There is no audio I/O, DSP, dataset or ML code yet.

## Install and test

Requires Python 3.11+. No runtime dependencies; `pytest` is the only dev extra.

```bash
python3.11 -m venv .venv
.venv/bin/pip install -e ".[dev]"
.venv/bin/python -m riffinery --help
.venv/bin/pytest -q
```
