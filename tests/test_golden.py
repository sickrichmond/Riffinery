"""A4a: golden vectors (G), Kotlin-port match rule, and CLI-level A/F checks."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import soundfile as sf

from riffinery import dsp
from riffinery.cli import main
from riffinery.params import ChainParams
from riffinery.wavio import read_wav

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests" / "golden"
_spec = importlib.util.spec_from_file_location("make_goldens", ROOT / "scripts" / "make_goldens.py")
make_goldens = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(make_goldens)


def _tree(d: Path) -> dict[str, bytes]:
    return {p.relative_to(d).as_posix(): p.read_bytes() for p in sorted(d.rglob("*")) if p.is_file()}


def test_g_regeneration_is_byte_identical_twice_and_matches_committed(tmp_path):
    a, b = tmp_path / "a", tmp_path / "b"
    make_goldens.generate(a)
    make_goldens.generate(b)
    ta, tb = _tree(a), _tree(b)
    assert ta == tb
    assert ta == _tree(GOLDEN), "committed tests/golden differs from a fresh regeneration"


def test_golden_size_and_contents():
    tree = _tree(GOLDEN)
    assert sum(len(v) for v in tree.values()) <= 2 * 1024 * 1024
    sides = [json.loads(v) for k, v in tree.items() if k.startswith("cases/") and k.endswith(".json")]
    assert {s["param_set"] for s in sides} == set(make_goldens.PARAM_SETS)
    assert {"bypass", "drive_max"} <= {s["param_set"] for s in sides}
    assert {s["signal"] for s in sides} == {"impulse", "sine100", "sine1k", "sine5k", "sweep", "pluck"}
    assert {s["sample_rate"] for s in sides} == {44100, 48000}
    coeffs = json.loads(tree["coeffs.json"])
    h, d, _ = dsp.oversampling_fir()
    assert coeffs["oversampling"]["taps"] == [float(v) for v in h]
    for s in sides:
        for key in ("params", "sample_rate", "oversampling_factor", "module_order", "dsp_version"):
            assert key in s
        x, fs, _ = read_wav(GOLDEN / s["input"])
        y, fs2, sub = read_wav(GOLDEN / s["expected"])
        assert fs == fs2 == s["sample_rate"] and sub == "FLOAT" and y.shape == x.shape
        p = ChainParams.from_dict(s["params"])
        # the reference reproduces its own golden exactly
        assert np.array_equal(dsp.process(x[:, 0], p, fs).view(np.uint32), y[:, 0].view(np.uint32))
        if p.bypass:
            assert np.array_equal(x.view(np.uint32), y.view(np.uint32))
        # a float32 port with float64 biquads meets the 1e-5 match rule (measured, see report)
        assert s["float32_f64biquads_pipeline_max_abs_error"] <= make_goldens.MATCH_TOL, s["case"]


def test_a_cli_bypass_pcm16_and_pcm24_exact(tmp_path):
    for subtype, scale, ints in [
        ("PCM_16", 32768.0, np.array([-32768, -1, 0, 1, 12345, 32767] * 50, dtype=np.int16)),
        ("PCM_24", 8388608.0, np.array([-8388608, -1, 0, 1, 1234567, 8388607] * 50, dtype=np.int32)),
    ]:
        src, out = tmp_path / f"{subtype}.wav", tmp_path / f"{subtype}_out.wav"
        sf.write(src, ints if subtype == "PCM_16" else ints * 256, 44100, subtype=subtype)
        assert main(["render", str(src), "--preset", "bypass", "--output", str(out)]) == 0
        y, fs, sub = read_wav(out)
        assert fs == 44100 and sub == "FLOAT" and y.shape == (ints.size, 1)
        assert np.array_equal(y[:, 0], (ints.astype(np.float64) / scale).astype(np.float32))


def test_f_cli_keeps_native_rate(tmp_path):
    for fs in (44100, 48000):
        src, out = tmp_path / f"in{fs}.wav", tmp_path / f"out{fs}.wav"
        sf.write(src, (0.3 * np.sin(np.arange(fs) * 0.05)).astype(np.float32), fs, subtype="FLOAT")
        pj = tmp_path / "p.json"
        pj.write_text(json.dumps({"drive": 4, "hpf_hz": 80, "eq_mid_db": 3}))
        assert main(["render", str(src), "--params", str(pj), "--output", str(out), "--force"]) == 0
        info = sf.info(out)
        assert info.samplerate == fs and info.frames == fs and info.subtype == "FLOAT"
