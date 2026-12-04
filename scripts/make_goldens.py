#!/usr/bin/env python3
"""Regenerate the A4a golden vectors (synthetic signals only) deterministically.

Usage:  python scripts/make_goldens.py [OUT_DIR]      (default: tests/golden)

Writes, for every (sample rate, signal, parameter set) case:
  inputs/<sr>_<signal>.wav            float32 mono input
  cases/<sr>_<signal>__<set>.wav      float32 expected output (float64 reference pipeline)
  cases/<sr>_<signal>__<set>.json     sidecar: params, sample rate, oversampling factor, module
                                      order and version, active biquad coefficients (float64),
                                      sha256 of input/output, float32-vs-float64 max abs error
plus params/<set>.json, coeffs.json (oversampling FIR taps + design) and manifest.json.
No randomness except the pluck's noise, which uses a fixed seed. No wall-clock data is written.
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
from pathlib import Path

import numpy as np
from scipy import signal as sps

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from riffinery import dsp  # noqa: E402
from riffinery.params import ChainParams  # noqa: E402
from riffinery.wavio import float_wav_bytes  # noqa: E402

SEED = 20261201
SECONDS = 0.15
MATCH_TOL = 1e-5

PARAM_SETS: dict[str, ChainParams] = {
    "bypass": ChainParams(bypass=True),
    "tone": ChainParams(input_gain_db=-3.0, hpf_hz=80.0, eq_low_db=4.0, eq_mid_db=-3.0, eq_high_db=5.0),
    "hot_clean": ChainParams(input_gain_db=12.0),
    "drive_moderate": ChainParams(hpf_hz=80.0, eq_low_db=2.0, eq_mid_db=3.0, eq_high_db=-2.0, drive=4.0),
    "drive_max": ChainParams(drive=10.0),
    "extremes": ChainParams(input_gain_db=12.0, hpf_hz=200.0, eq_low_db=12.0, eq_mid_db=-12.0, eq_high_db=12.0, drive=10.0),
    "cab_drive": ChainParams(hpf_hz=80.0, eq_mid_db=1.0, eq_high_db=-1.0, pickup=True, drive=8.0, cab=True),
}
SIGNALS_BY_RATE = {
    48000: ["impulse", "sine100", "sine1k", "sine5k", "sweep", "pluck"],
    44100: ["sweep", "pluck"],
}


def make_signal(name: str, fs: int) -> np.ndarray:
    n = int(round(SECONDS * fs))
    t = np.arange(n, dtype=np.float64) / fs
    if name == "impulse":
        x = np.zeros(n)
        x[n // 6] = 0.5
    elif name.startswith("sine"):
        f = {"sine100": 100.0, "sine1k": 1000.0, "sine5k": 5000.0}[name]
        x = 0.5 * np.sin(2.0 * np.pi * f * t)
    elif name == "sweep":
        x = 0.5 * sps.chirp(t, f0=20.0, t1=t[-1], f1=20000.0, method="logarithmic", phi=-90.0)
    elif name == "pluck":
        rng = np.random.default_rng(SEED)
        f0 = 196.0  # G3
        tone = sum(np.sin(2.0 * np.pi * f0 * k * t) / k for k in range(1, 9))
        tone /= np.max(np.abs(tone))
        attack = rng.standard_normal(n) * (t < 0.004)
        x = 0.6 * np.exp(-t / 0.04) * tone + 0.2 * attack * np.exp(-t / 0.001)
        x[: n // 10] = 0.0
    else:
        raise ValueError(name)
    return x.astype(np.float32)


def sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def dump(obj) -> bytes:
    return (json.dumps(obj, indent=1, sort_keys=True) + "\n").encode()


def coeffs_doc() -> dict:
    h, d, beta = dsp.oversampling_fir(dsp.OVERSAMPLE)
    return {
        "dsp_version": dsp.DSP_VERSION,
        "module_order": list(dsp.MODULE_ORDER),
        "biquads": {
            "form": "transposed direct form II, zero initial state, a0 normalised to 1 (scipy.signal.lfilter)",
            "design": "RBJ Audio EQ Cookbook (bilinear transform); per-case float64 b/a are in each case sidecar",
            "high_pass": {"type": "2nd-order Butterworth high-pass", "Q": dsp.HPF_Q, "fc": "hpf_hz (0 = module off)"},
            "eq_low_shelf": {"type": "RBJ low shelf", "f0_hz": dsp.EQ_LOW_HZ, "S": 1.0},
            "eq_mid_peak": {"type": "RBJ peaking EQ", "f0_hz": dsp.EQ_MID_HZ, "Q": dsp.EQ_MID_Q},
            "eq_high_shelf": {"type": "RBJ high shelf", "f0_hz": dsp.EQ_HIGH_HZ, "S": 1.0},
        },
        "input_gain": "y = x * 10**(input_gain_db/20) (module off at 0 dB)",
        "drive": {
            "formula": "k = C*(exp(B*drive) - 1) with B, C below (k(3) = 1.5, k(8.5) = 12); S = 10**((-3/20)*(1 - tanh(k)/k)); y = S*(tanh(k*u)/tanh(k)), u = oversampled signal; module off at drive = 0 (S(0) = 1)",
            "evaluation_order": "y = S * (tanh(k*u) / tanh(k)) with tanh(k) and S computed once per render in float64; per-case S is in each sidecar",
            "curve_B": dsp.DRIVE_B,
            "curve_C": dsp.DRIVE_C,
            "k_at_drive_0_to_10": [dsp.drive_k(float(d)) for d in range(11)],
            "k_at_drive_0_to_10_hex": [float(dsp.drive_k(float(d))).hex() for d in range(11)],
            "porting_note": "ports may test against the stored k (drive_k_hex in each sidecar) instead of relying on exp() matching NumPy bit for bit",
            "output_level_limit_db": dsp.DRIVE_OUT_LEVEL_DB,
        },
        "oversampling": {
            "factor": dsp.OVERSAMPLE,
            "design": (
                f"scipy.signal.kaiserord({dsp.FIR_ATTEN_DB} dB, {dsp.FIR_WIDTH}/factor) -> beta; "
                f"N = 2*D+1 with D = ((N_kaiser-1)//2 rounded up to a multiple of factor); "
                f"h = scipy.signal.firwin(N, {dsp.FIR_CUTOFF}/factor, window=('kaiser', beta)); unity DC gain"
            ),
            "upsample": "zero-stuff by factor (x at indices 0, L, 2L...), convolve with h*factor, keep indices D .. D+n*L-1",
            "downsample": "convolve with h, keep indices D, D+L, D+2L, ... (n samples)",
            "edges": "samples outside the clip are zero",
            "num_taps": int(h.size),
            "delay_D_high_rate": int(d),
            "kaiser_beta": beta,
            "taps": [float(v) for v in h],
        },
        "pickup": {
            "when": "pickup=true only (off = module skipped, exact identity); after the EQ, before the drive",
            "sections_in_order": [
                {"name": "pickup_lpf", "type": "RBJ low-pass (2nd-order Butterworth)", "fc_hz": dsp.PICKUP_LPF_HZ, "Q": dsp.PICKUP_LPF_Q},
                {"name": "pickup_body_cut", "type": "RBJ peaking EQ", "f0_hz": dsp.PICKUP_BODY[0], "Q": dsp.PICKUP_BODY[1], "gain_db": dsp.PICKUP_BODY[2]},
            ],
        },
        "cab": {
            "when": "cab=true only (off = module skipped, exact identity); after drive, before the guard",
            "type": "parametric speaker model, filters only (no impulse response, no licence involved)",
            "sections_in_order": [
                {"name": "cab_hpf", "type": "RBJ high-pass", "fc_hz": dsp.CAB_HPF_HZ, "Q": dsp.HPF_Q},
                *[{"name": f"cab_peak{i + 1}", "type": "RBJ peaking EQ", "f0_hz": f, "Q": q, "gain_db": g}
                  for i, (f, q, g) in enumerate(dsp.CAB_PEAKS)],
                *[{"name": f"cab_lpf{i + 1}", "type": "RBJ low-pass", "fc_hz": dsp.CAB_LPF_HZ, "Q": q}
                  for i, q in enumerate(dsp.CAB_LPF_QS)],
            ],
            "trim_db": dsp.CAB_TRIM_DB,
            "trim_rule": "y *= 10**(trim_db/20) after the seven biquads; trim_db = -max|H| at 48 kHz, so the cab never boosts",
        },
        "output_guard": {
            "ceiling_float32": float(dsp.GUARD_CEILING),
            "ceiling_float32_bits": f"0x{np.float32(dsp.GUARD_CEILING).view(np.uint32):08x}",
            "rule": "on the float32 output: if max|x| <= ceiling, output = input (bit-identical); else x = clip(x, -ceiling, +ceiling)",
        },
        "bypass": "bypass=true returns the input samples unchanged; no module runs, not even the guard",
        "match_rule_for_ports": f"bypass bit-identical; every other case same length, sample-aligned, max abs error <= {MATCH_TOL}",
    }


def generate(out: Path) -> dict:
    (out / "inputs").mkdir(parents=True, exist_ok=True)
    (out / "cases").mkdir(exist_ok=True)
    (out / "params").mkdir(exist_ok=True)
    files: dict[str, bytes] = {}
    files["coeffs.json"] = dump(coeffs_doc())
    for name, p in PARAM_SETS.items():
        files[f"params/{name}.json"] = dump(p.to_dict())
    cases = []
    for fs, sig_names in SIGNALS_BY_RATE.items():
        for sig in sig_names:
            x = make_signal(sig, fs)
            in_name = f"inputs/{fs}_{sig}.wav"
            files[in_name] = float_wav_bytes(x[:, None], fs)
            for set_name, p in PARAM_SETS.items():
                y64 = dsp.process(x, p, fs, precision="float64")
                errs = {}
                for prec in ("float32", "float32_f64biquads"):
                    y32 = dsp.process(x, p, fs, precision=prec)
                    errs[prec] = float(np.max(np.abs(y64.astype(np.float64) - y32.astype(np.float64))))
                err = errs["float32"]
                case = f"{fs}_{sig}__{set_name}"
                wav = float_wav_bytes(y64[:, None], fs)
                files[f"cases/{case}.wav"] = wav
                side = {
                    "case": case,
                    "signal": sig,
                    "param_set": set_name,
                    "params": p.to_dict(),
                    "sample_rate": fs,
                    "frames": int(x.size),
                    "channels": 1,
                    "dsp_version": dsp.DSP_VERSION,
                    "module_order": list(dsp.MODULE_ORDER),
                    "oversampling_factor": dsp.OVERSAMPLE,
                    "active_biquads": [
                        {"name": b.name, "b": list(b.b), "a": list(b.a)} for b in ([] if p.bypass else dsp.biquads(p, fs))
                    ],
                    "pickup_biquads": [
                        {"name": b.name, "b": list(b.b), "a": list(b.a)}
                        for b in ([] if p.bypass or not p.pickup else dsp.pickup_biquads(fs))
                    ],
                    "cab_biquads": [
                        {"name": b.name, "b": list(b.b), "a": list(b.a)}
                        for b in ([] if p.bypass or not p.cab else dsp.cab_biquads(fs))
                    ],
                    "cab_trim_db": dsp.CAB_TRIM_DB if (p.cab and not p.bypass) else 0.0,
                    "drive_k": 0.0 if p.bypass else dsp.drive_k(p.drive),
                    "drive_k_hex": float(0.0 if p.bypass else dsp.drive_k(p.drive)).hex(),
                    "drive_output_level_S": 1.0 if p.bypass else dsp.drive_level(p.drive),
                    "guard_ceiling_float32": float(dsp.GUARD_CEILING),
                    "input": in_name,
                    "input_sha256": sha(files[in_name]),
                    "expected": f"cases/{case}.wav",
                    "expected_sha256": sha(wav),
                    "expected_peak_abs": float(np.max(np.abs(y64))),
                    "reference_precision": "float64 pipeline, rounded to float32 before the guard",
                    "float32_pipeline_max_abs_error": err,
                    "float32_f64biquads_pipeline_max_abs_error": errs["float32_f64biquads"],
                    "match": "bit-identical" if p.bypass else f"max abs error <= {MATCH_TOL}",
                }
                files[f"cases/{case}.json"] = dump(side)
                cases.append({"case": case, "float32_pipeline_max_abs_error": err,
                              "float32_f64biquads_pipeline_max_abs_error": errs["float32_f64biquads"]})
    files["manifest.json"] = dump(
        {"dsp_version": dsp.DSP_VERSION, "seed": SEED, "seconds": SECONDS,
         "files": {k: sha(v) for k, v in sorted(files.items())}}
    )
    for rel, b in files.items():
        (out / rel).write_bytes(b)
    return {"files": len(files), "bytes": sum(len(b) for b in files.values()), "cases": cases}


def main(argv: list[str]) -> int:
    out = Path(argv[1]) if len(argv) > 1 else ROOT / "tests" / "golden"
    info = generate(out)
    worst = max(info["cases"], key=lambda c: c["float32_pipeline_max_abs_error"])
    print(f"wrote {info['files']} files, {info['bytes']} bytes to {out}")
    print(f"worst float32-vs-float64 error: {worst['case']} {worst['float32_pipeline_max_abs_error']:.3e}")
    key = "float32_f64biquads_pipeline_max_abs_error"
    worst = max(info["cases"], key=lambda c: c[key])
    print(f"worst float32 (float64 biquads) error: {worst['case']} {worst[key]:.3e}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
