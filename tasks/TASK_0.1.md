# Task 0.1 — Python project skeleton (Phase 0)

**Owner:** Audio/ML Engineer  **Reviewers:** Riffinery PM (required), Android Lead (FYI)
**Repo root:** `/workspace/riffinery/` (keep `RIFFINERY_IMPLEMENTATION_PLAN.md` and `STATUS.md` untouched except the plan's Task 0.1 checkboxes + "Current status").

## Scope — do exactly this
1. `git init` (if not already) and create `pyproject.toml` (PEP 621, Python >=3.11, src layout) for package `riffinery` under `src/riffinery/` with `__init__.py` (exposing `__version__`) and `__main__.py`.
2. `python -m riffinery --help` prints usage and exits 0 (argparse is fine; no subcommands required yet).
3. `README.md`: the narrow MVP (one acoustic guitar WAV in, electric-style render + recipe out, offline), Android as the eventual target, and exact install/test commands.
4. `tests/test_smoke.py`: imports the package and runs the `--help` entrypoint via subprocess, asserting exit code 0.
5. `.gitignore`: `.venv/`, `__pycache__/`, build artefacts, output audio (`*.wav` outside test fixtures), `local_data/`, checkpoints, datasets.
6. Dependencies: **none at runtime**; `pytest` as an optional dev extra only.

## Out of scope (reject on sight)
Any audio I/O, `inspect`/`prepare` commands, NumPy/SciPy/SoundFile/PyTorch, DSP, `configs/`, `scripts/`, `docs/`, Android/Kotlin code, CI pipelines.

## Acceptance criteria (all required)
- Fresh venv from a clean clone: `python3.11 -m venv /tmp/rf && /tmp/rf/bin/pip install -e '.[dev]'` succeeds.
- `/tmp/rf/bin/python -m riffinery --help` exits 0.
- `/tmp/rf/bin/pytest -q` passes (≥2 tests).
- `pip show riffinery` lists no runtime dependencies.
- `git status` clean after a single commit scoped to this task.

## Report back (paste raw terminal output, not a summary)
```
Implemented: Phase 0 / Task 0.1
Files changed: <list>
Validation: <exact commands + raw output, pass/fail>
Known limitations: <honest>
Next suggested task: Phase 0 / Task 0.2
STOP: Waiting for approval.
```
