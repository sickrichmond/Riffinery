#!/usr/bin/env python3
"""A2b reference analysis of the licensed guitar test clips in data/a2b/.

Deterministic: reads every data/a2b/*.f32.wav (decoded from the downloaded files, see
data/README.md), prints a Markdown table and writes data/a2b/analysis.json.

The clip rule and the meter mirror the Android app exactly:
  * ClipDetector.kt: a clip is a run of >= 3 consecutive samples with |x| >= 0.99f; each run is
    counted once and timestamped at its first sample (m:ss, truncated like formatMinSec).
  * TakeRecorder.kt / Waveform.peakDbfs: the meter reads the loudest |x| of each 20 ms buffer
    (sampleRate / 50 samples, non-overlapping, starting at sample 0), in dBFS floored at -60.
  * RecordScreen.LevelMeter: fill = clamp((dBFS + 60) / 60, 0, 1).

"mono" is the downmix the emulator microphone effectively gets when a stereo file is played into
it: the plain average (L + R) / 2 in float32, no gain compensation. Mono files are used as-is.

Usage:  python scripts/a2b_analyze.py [data_dir]      (needs numpy + soundfile)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

THRESHOLD = np.float32(0.99)
MIN_RUN = 3
FLOOR_DB = -60.0


def dbfs(x: float) -> float:
    return 20.0 * math.log10(x) if x > 0 else float("-inf")


def min_sec(seconds: float) -> str:
    total = max(0, int(seconds))
    return f"{total // 60}:{total % 60:02d}"


def clip_runs(v: np.ndarray) -> list[int]:
    """Start indices of runs of >= MIN_RUN samples with |x| >= THRESHOLD (each run once)."""
    hot = np.abs(v) >= THRESHOLD
    edges = np.diff(np.concatenate(([0], hot.astype(np.int8), [0])))
    starts = np.flatnonzero(edges == 1)
    ends = np.flatnonzero(edges == -1)
    return [int(s) for s, e in zip(starts, ends) if e - s >= MIN_RUN]


def meter(v: np.ndarray, sr: int) -> dict:
    n = sr // 50  # 20 ms, same integer division as TakeRecorder
    slices = math.ceil(len(v) / n)
    padded = np.zeros(slices * n, dtype=np.float32)
    padded[: len(v)] = np.abs(v)
    peaks = padded.reshape(slices, n).max(axis=1)
    i = int(np.argmax(peaks))  # first loudest slice
    peak_db = dbfs(float(peaks[i]))
    shown_db = max(FLOOR_DB, peak_db)
    fill = min(1.0, max(0.0, (shown_db - FLOOR_DB) / -FLOOR_DB))
    return {
        "slice_samples": n,
        "loudest_slice_index": i,
        "loudest_slice_time_s": round(i * n / sr, 3),
        "loudest_slice_peak_dbfs": round(peak_db, 2),
        "meter_fill_at_loudest": round(fill, 4),
        "meter_fill_saturated": peak_db >= 0.0,
    }


def describe(v: np.ndarray, sr: int) -> dict:
    runs = clip_runs(v)
    peak = float(np.max(np.abs(v)))
    rms = float(np.sqrt(np.mean(v.astype(np.float64) ** 2)))
    return {
        "true_sample_peak_dbfs": round(dbfs(peak), 2),
        "rms_dbfs": round(dbfs(rms), 2),
        "samples_ge_0p99": int(np.count_nonzero(np.abs(v) >= THRESHOLD)),
        "samples_gt_1p0": int(np.count_nonzero(np.abs(v) > 1.0)),
        "clip_count": len(runs),
        "first_clip": min_sec(runs[0] / sr) if runs else None,
        "first_clip_s": round(runs[0] / sr, 3) if runs else None,
        "first_clips_mss": [min_sec(s / sr) for s in runs[:10]],
        **meter(v, sr),
    }


def analyse(path: Path) -> dict:
    x, sr = sf.read(path, dtype="float32", always_2d=True)
    ch = x.shape[1]
    mono = x[:, 0] if ch == 1 else (x.sum(axis=1, dtype=np.float32) / np.float32(ch))
    res = {
        "file": path.name,
        "sample_rate": int(sr),
        "channels": int(ch),
        "duration_s": round(len(x) / sr, 3),
        "mono": describe(mono.astype(np.float32), sr),
    }
    if ch > 1:
        res["per_channel"] = [describe(x[:, c], sr) for c in range(ch)]
    return res


def fmt_db(v: float) -> str:
    return f"{v:+.2f}"


def table(results: list[dict]) -> str:
    head = ("| File | Dur | SR | Ch | Peak dBFS (mono / max ch) | RMS dBFS (mono) | Loudest 20 ms slice "
            "(mono) | Meter fill | Clips (mono) | First clip | Clips per channel |")
    sep = "|" + "---|" * 11
    rows = [head, sep]
    for r in results:
        m = r["mono"]
        pc = r.get("per_channel")
        max_ch = max(c["true_sample_peak_dbfs"] for c in pc) if pc else m["true_sample_peak_dbfs"]
        fill = f"{m['meter_fill_at_loudest']:.3f}" + (" (full)" if m["meter_fill_saturated"] else "")
        rows.append(
            f"| {r['file']} | {min_sec(r['duration_s'])} ({r['duration_s']:.1f} s) | {r['sample_rate']} "
            f"| {r['channels']} | {fmt_db(m['true_sample_peak_dbfs'])} / {fmt_db(max_ch)} "
            f"| {fmt_db(m['rms_dbfs'])} | {fmt_db(m['loudest_slice_peak_dbfs'])} @ "
            f"{m['loudest_slice_time_s']:.2f} s | {fill} | {m['clip_count']} | {m['first_clip'] or '-'} "
            f"| {', '.join(str(c['clip_count']) for c in pc) if pc else '(mono file)'} |"
        )
    return "\n".join(rows)


def main() -> int:
    root = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1] / "data" / "a2b"
    files = sorted(root.glob("*.f32.wav"))
    if not files:
        print(f"no *.f32.wav in {root}", file=sys.stderr)
        return 1
    results = [analyse(p) for p in files]
    out = {
        "rule": {"clip_threshold": float(THRESHOLD), "clip_min_run": MIN_RUN,
                 "meter_slice": "sampleRate // 50 (20 ms)", "meter_floor_dbfs": FLOOR_DB,
                 "mono_downmix": "(L + R) / 2, float32"},
        "clips": results,
    }
    (root / "analysis.json").write_text(json.dumps(out, indent=2) + "\n")
    print(table(results))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
