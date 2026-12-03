"""A5 Step 2b evidence: step tests, held-setting wobble, cost, drive-sweep WAV, Kotlin goldens.

Usage (repo root):
  PYTHONPATH=src python scripts/a5_running_match.py goldens          # writes tests/golden_a5/running_match.json
  PYTHONPATH=src python scripts/a5_running_match.py evidence [--wav-dir DIR]   # needs the local-only take
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf

from riffinery import dsp, loudness, running_match as rmod
from riffinery.params import ChainParams

ROOT = Path(__file__).resolve().parents[1]
TAKE = ROOT / "data" / "a2b" / "strum_fs765330_alomsound_acoustic-gdc.f32.wav"
GOLDEN = ROOT / "tests" / "golden_a5" / "running_match.json"
STARTER = dict(bypass=False, input_gain_db=0.0, hpf_hz=80.0, eq_low_db=0.0, eq_mid_db=1.0, eq_high_db=-1.0, drive=3.0)


def _r(v, n=6):
    return None if v is None else round(float(v), n)


def render(x, fs, drive):
    return dsp.process(x, ChainParams.from_dict({**STARTER, "drive": float(drive)}), fs)


def step_metrics(dry, ta, tb, fs, T):
    toned = np.concatenate([ta[:T], tb[T:]])
    rm, gd, gt = rmod.run(dry, toned, fs, changes=(T,))
    g = gt - gd
    final = loudness.match_gain_db(dry[T:], tb[T:], fs).gain_db
    before = float(g[T - 1])
    err = np.abs(g[T:] - final)
    bad = np.nonzero(err > 1.0)[0]
    settle = 0.0 if bad.size == 0 else (bad[-1] + 1) / fs
    first = np.nonzero(err <= 1.0)[0]
    first_in = None if first.size == 0 else first[0] / fs
    after = g[T:]
    over = max(0.0, final - after.min()) if final < before else max(0.0, after.max() - final)
    lk = next((b for b in rm.log if b.end_sample > T and b.mode == "locked"), None)
    tag_at = next(((b.end_sample - T) / fs for b in rm.log if b.end_sample > T and b.tag), None)
    return dict(gain_before_db=_r(before, 3), final_integrated_db=_r(final, 3), settle_within_1db_s=_r(settle, 3),
                first_within_1db_s=_r(first_in, 3), overshoot_db=_r(over, 3), tag_lit_after_s=_r(tag_at, 3),
                locked_db=_r(lk.target_db if lk else None, 3),
                locked_minus_whole_db=_r(lk.target_db - final if lk else None, 3),
                live_at_end_db=_r(rm.target_db, 3))


def evidence(wav_dir: Path | None):
    x, fs = sf.read(TAKE, dtype="float32")
    out = {"take": TAKE.name, "fs": fs, "frames": int(x.shape[0]),
           "sha256": hashlib.sha256(TAKE.read_bytes()).hexdigest(), "licence": "CC BY 4.0 (alomsound, freesound 765330)"}
    T = int(10.0 * fs)
    steps = {}
    for label, gdb in (("take", 0.0), ("take_minus12db", -12.0)):
        xx = (x * np.float32(10 ** (gdb / 20))).astype(np.float32)
        r0, r10 = render(xx, fs, 0), render(xx, fs, 10)
        steps[f"{label}_drive0_to_10"] = step_metrics(xx, r0, r10, fs, T)
        steps[f"{label}_drive10_to_0"] = step_metrics(xx, r10, r0, fs, T)
    out["steps_at_10s"] = steps
    rs = render(x, fs, 3)
    t0 = time.perf_counter()
    rm, gd, gt = rmod.run(x, rs, fs)
    secs = time.perf_counter() - t0
    g = gt - gd
    win = g[int(2 * fs):int(30 * fs)]
    whole = loudness.match_gain_db(x, rs, fs).gain_db
    lk = next((b for b in rm.log if b.mode == "locked"), None)
    held = dict(p2p_2s_to_30s_db=_r(win.max() - win.min(), 4), final_live_db=_r(rm.target_db, 4),
                step1_offline_db=_r(whole, 4), locked_at_s=None, locked_db=None, locked_minus_whole_db=None,
                p2p_after_lock_db=None, locked_within_15s=False)
    if lk is not None:
        a = lk.end_sample + rm.ramp  # after the glide onto the locked value
        after = g[a:int(30 * fs)]
        held.update(locked_at_s=_r(lk.end_sample / fs, 2), locked_db=_r(lk.target_db, 4),
                    locked_minus_whole_db=_r(lk.target_db - whole, 4),
                    p2p_after_lock_db=_r(after.max() - after.min(), 4), locked_within_15s=lk.end_sample <= 15 * fs)
    out["held_starter"] = held
    out["python_seconds_per_minute_audio"] = _r(secs * 60.0 / (x.shape[0] / fs), 3)
    if wav_dir is not None:
        out["sweep"] = sweep(x, fs, wav_dir)
    return out


def sweep(x, fs, wav_dir: Path, seg_s=5.0, drives=(0, 2, 4, 6, 8, 10), xfade_s=0.01):
    seg = int(seg_s * fs)
    n = seg * len(drives)
    x = x[:n]
    renders = [render(x, fs, d) for d in drives]
    toned = np.array(renders[0])
    xf = int(xfade_s * fs)
    ramp = np.linspace(0.0, 1.0, xf, dtype=np.float32)[:, None]
    for i in range(1, len(drives)):
        a = i * seg
        toned[a:] = renders[i][a:]
        toned[a - xf // 2:a - xf // 2 + xf] = (renders[i - 1][a - xf // 2:a - xf // 2 + xf] * (1 - ramp)
                                               + renders[i][a - xf // 2:a - xf // 2 + xf] * ramp)
    changes = tuple(i * seg for i in range(1, len(drives)))
    rm, gd, gt = rmod.run(x, toned, fs, changes=changes)
    y = (toned * (10.0 ** (gt / 20.0))[:, None]).astype(np.float32)
    wav_dir.mkdir(parents=True, exist_ok=True)
    path = wav_dir / "a5_2b_drive_sweep_0-2-4-6-8-10_running_matched.wav"
    sf.write(path, y, fs, subtype="FLOAT")
    rows = []
    for i, d in enumerate(drives):
        a, b = i * seg, (i + 1) * seg
        rows.append(dict(drive=d, start_s=_r(a / fs, 2), end_s=_r(b / fs, 2),
                         toned_gain_at_end_db=_r(gt[b - 1], 3), dry_gain_at_end_db=_r(gd[b - 1], 3),
                         out_lufs=_r(loudness.integrated_loudness(y[a + int(fs):b], fs), 2),
                         dry_lufs=_r(loudness.integrated_loudness(x[a + int(fs):b], fs), 2),
                         out_peak_dbfs=_r(20 * math.log10(float(np.max(np.abs(y[a:b])))), 2)))
    return dict(file=str(path), segment_s=seg_s, crossfade_ms=xfade_s * 1000, segments=rows,
                note="LUFS measured from 1 s after each change to the segment end")


# ---- goldens for the Kotlin port: inputs are closed-form so Kotlin regenerates them exactly ----
def golden_input(case: dict) -> tuple[np.ndarray, np.ndarray]:
    fs, n = case["fs"], int(case["seconds"] * case["fs"])
    t = np.arange(n) / fs
    dry = 0.3 * np.sin(2 * np.pi * 220.0 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.5 * t))
    for a, b in case["silence_s"]:
        dry[int(a * fs):int(b * fs)] = 0.0
    toned = np.empty(n)
    edges = [int(s["start_s"] * fs) for s in case["segments"]] + [n]
    for s, a, b in zip(case["segments"], edges[:-1], edges[1:]):
        seg = dry[a:b]
        if s["kind"] == "gain":
            toned[a:b] = seg * 10 ** (s["db"] / 20)
        else:  # "tanh": tanh(k * x) / tanh(k)
            toned[a:b] = np.tanh(s["k"] * seg) / math.tanh(s["k"])
    if case["channels"] == 2:
        dry = np.stack([dry, 0.5 * dry], axis=1)
        toned = np.stack([toned, 0.5 * toned], axis=1)
    return dry, toned


GOLDEN_CASES = [
    dict(name="mono48k_steps", fs=48000, channels=1, seconds=12.0, chunk=480, silence_s=[[4.0, 5.0]],
         segments=[dict(start_s=0.0, kind="gain", db=6.0), dict(start_s=3.05, kind="tanh", k=8.0),
                   dict(start_s=7.53, kind="gain", db=-15.0)]),
    dict(name="stereo44k1_steps", fs=44100, channels=2, seconds=9.0, chunk=441, silence_s=[],
         segments=[dict(start_s=0.0, kind="tanh", k=3.0), dict(start_s=4.2, kind="gain", db=30.0)]),
    dict(name="mono48k_silence_then_signal", fs=48000, channels=1, seconds=6.0, chunk=256, silence_s=[[0.0, 2.5]],
         segments=[dict(start_s=0.0, kind="gain", db=-9.0)]),
    dict(name="mono48k_all_silent", fs=48000, channels=1, seconds=2.0, chunk=480, silence_s=[[0.0, 2.0]],
         segments=[dict(start_s=0.0, kind="gain", db=0.0)]),
]


def golden_case(case: dict) -> dict:
    fs = case["fs"]
    dry, toned = golden_input(case)
    changes = tuple(int(s["start_s"] * fs) for s in case["segments"][1:])
    rm, gd, gt = rmod.run(dry, toned, fs, changes=changes, chunk=case["chunk"])
    every = fs // 10
    idx = list(range(every - 1, gd.size, every))
    return dict(case=case, change_samples=list(changes),
                blocks=[dict(end_sample=b.end_sample, dry_power=b.dry_power, toned_power=b.toned_power,
                             mode=b.mode, target_db=b.target_db, tag=b.tag) for b in rm.log],
                gain_checkpoints=[dict(sample=i, dry_db=float(gd[i]), toned_db=float(gt[i])) for i in idx])


def goldens() -> dict:
    return {"version": "a5-2b-2",
            "constants": dict(hop_s=rmod.HOP_S, tau_s=rmod.TAU_S, settle_s=rmod.SETTLE_S, ramp_s=rmod.RAMP_S,
                              smooth_s=rmod.SMOOTH_S, lock_window_s=rmod.LOCK_WINDOW_S, lock_p2p_db=rmod.LOCK_P2P_DB,
                              clamp_db=loudness.CLAMP_DB, abs_gate_lkfs=loudness.ABS_GATE_LKFS,
                              rel_gate_lu=loudness.REL_GATE_LU, max_subs=rmod.MAX_SUBS, flush_below=rmod.TINY),
            "input_formula": "dry = 0.3*sin(2*pi*220*t)*(0.6+0.4*sin(2*pi*0.5*t)), t=n/fs, zeroed in silence_s "
                             "[int(a*fs), int(b*fs)); toned per segment from int(start_s*fs): gain -> dry*10^(db/20), "
                             "tanh -> tanh(k*dry)/tanh(k); stereo = [x, 0.5*x]; notify_change at each later segment start; "
                             "fed in `chunk`-frame pushes",
            "tolerance": "powers rel 1e-9, dB abs 1e-6, mode/tag exact",
            "cases": [golden_case(c) for c in GOLDEN_CASES]}


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["goldens", "evidence"])
    ap.add_argument("--wav-dir", type=Path)
    a = ap.parse_args(argv)
    if a.what == "goldens":
        GOLDEN.parent.mkdir(parents=True, exist_ok=True)
        GOLDEN.write_text(json.dumps(goldens(), indent=1, sort_keys=True) + "\n")
        print(GOLDEN)
    else:
        print(json.dumps(evidence(a.wav_dir), indent=1))


if __name__ == "__main__":
    sys.exit(main())
