"""A5 Step 1: level-match table (JSON golden) and matched A/B WAV pair on the alomsound take.

Usage: python scripts/a5_level_match.py [--wav-dir DIR]
The take is local-only (data/ is gitignored): data/a2b/strum_fs765330_alomsound_acoustic-gdc.f32.wav,
"Acoustic Guitar G-D-C" by alomsound, https://freesound.org/s/765330/, CC BY 4.0.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from riffinery import dsp, loudness
from riffinery.params import ChainParams
from riffinery.wavio import read_wav, write_wav

ROOT = Path(__file__).resolve().parents[1]
TAKE = ROOT / "data" / "a2b" / "strum_fs765330_alomsound_acoustic-gdc.f32.wav"
OUT = ROOT / "tests" / "golden_a5" / "level_match.json"
STARTER = dict(bypass=False, input_gain_db=0.0, hpf_hz=80.0, eq_low_db=0.0, eq_mid_db=1.0,
               eq_high_db=-1.0, drive=3.0)


def _settings() -> dict[str, dict]:
    s = {"starter": STARTER}
    for p in sorted((ROOT / "tests" / "golden" / "params").glob("*.json")):
        s[p.stem] = json.loads(p.read_text())
    return s


def _peak_dbfs(x: np.ndarray) -> float | None:
    m = float(np.max(np.abs(x))) if x.size else 0.0
    return None if m == 0.0 else 20.0 * np.log10(m)


def _r(v):
    return None if v is None else round(float(v), 6)


def generate(take: Path = TAKE) -> tuple[dict, dict]:
    x, fs, _ = read_wav(take)
    rows, renders = [], {}
    for name, d in _settings().items():
        y = dsp.process(x, ChainParams.from_dict(d), fs)
        m = loudness.match_gain_db(x, y, fs)
        dg, tg = loudness.ab_gains(m.gain_db)
        pk = _peak_dbfs(y)
        rows.append({
            "setting": name, "params": d,
            "dry_lufs": _r(m.dry_lufs), "processed_lufs": _r(m.processed_lufs),
            "raw_gain_db": _r(m.raw_gain_db), "match_gain_db": _r(m.gain_db), "status": m.status,
            "processed_peak_dbfs": _r(pk),
            "processed_peak_after_match_dbfs": _r(None if pk is None else pk + m.gain_db),
            "ab_dry_gain_db": _r(dg), "ab_toned_gain_db": _r(tg),
            "ab_toned_peak_dbfs": _r(None if pk is None else pk + tg),
        })
        renders[name] = (y, dg, tg)
    table = {
        "dsp_version": dsp.DSP_VERSION if hasattr(dsp, "DSP_VERSION") else "a4a-2",
        "method": "ITU-R BS.1770-4 integrated loudness; gain to processed = dry - processed; "
                  f"clamp +/-{loudness.CLAMP_DB} dB; A/B split never boosts",
        "take": {"file": TAKE.name, "sha256": hashlib.sha256(take.read_bytes()).hexdigest(),
                 "samplerate": fs, "channels": int(x.shape[1]), "frames": int(x.shape[0]),
                 "licence": "CC BY 4.0, alomsound, https://freesound.org/s/765330/"},
        "rows": rows,
    }
    return table, {"x": x, "fs": fs, "renders": renders}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--wav-dir", type=Path, default=None)
    a = ap.parse_args()
    table, r = generate()
    OUT.write_text(json.dumps(table, indent=1, sort_keys=True) + "\n")
    for row in table["rows"]:
        print(f"{row['setting']:15s} dry {row['dry_lufs']:8.2f}  proc {row['processed_lufs']:8.2f}  "
              f"gain {row['match_gain_db']:+7.2f} {row['status']:8s} peak {row['processed_peak_dbfs']:+6.2f} "
              f"-> {row['processed_peak_after_match_dbfs']:+7.2f}  A/B dry {row['ab_dry_gain_db']:+6.2f} toned {row['ab_toned_gain_db']:+6.2f}")
    if a.wav_dir:
        a.wav_dir.mkdir(parents=True, exist_ok=True)
        x, fs = r["x"], r["fs"]
        y, dg, tg = r["renders"]["starter"]
        A = (x.astype(np.float64) * 10 ** (dg / 20)).astype(np.float32)
        B = (y.astype(np.float64) * 10 ** (tg / 20)).astype(np.float32)
        write_wav(a.wav_dir / "a5_A_original_starter_matched.wav", A, fs)
        write_wav(a.wav_dir / "a5_B_toned_starter_matched.wav", B, fs)
        for name, s in (("A", A), ("B", B)):
            print(name, "LUFS", round(loudness.integrated_loudness(s, fs), 3), "peak", round(_peak_dbfs(s), 3))


if __name__ == "__main__":
    main()
