"""A5 Step 2b: streaming running A/B level match."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from riffinery import running_match as rm, loudness

ROOT = Path(__file__).resolve().parents[1]


def _pink(secs, fs=48000, seed=20261201):
    rng = np.random.default_rng(seed)
    n = int(secs * fs)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / fs)
    f[0] = f[1]
    x = np.fft.irfft(spec / np.sqrt(f), n)
    return (0.1 * x / np.max(np.abs(x))).astype(np.float32)


def _step_signals(secs, before_db, after_db, fs=48000):
    dry = _pink(secs, fs)
    change = int(secs * fs / 2)
    toned = np.empty_like(dry)
    toned[:change] = (dry[:change] * 10 ** (before_db / 20)).astype(np.float32)
    toned[change:] = (dry[change:] * 10 ** (after_db / 20)).astype(np.float32)
    return dry, toned, change


def test_matches_step1_when_held():
    dry = _pink(8)
    toned = (dry * 10 ** (-7 / 20)).astype(np.float32)
    m, gd, gt = rm.run(dry, toned, 48000)
    last = m.log[-1]
    assert last.mode == "locked"
    assert last.tag is True
    ref = loudness.match_gain_db(dry, toned, 48000).gain_db
    assert abs(last.target_db - ref) <= 0.01
    np.testing.assert_allclose(gd[-480:], -7.0, atol=0.01)
    np.testing.assert_allclose(gt[-480:], 0.0, atol=1e-12)


def test_step_change_settles_fast():
    dry, toned, change = _step_signals(12, -3, -15)
    m, gd, gt = rm.run(dry, toned, 48000, changes=(change,))
    g = gd - gt
    settled = change + int(1.5 * 48000)
    assert np.all(np.abs(g[settled:] - (-15.0)) <= 1.0)
    assert np.all(g[change:] >= -17.0)


@pytest.mark.parametrize("rel_db", [9.0, -9.0])
def test_never_boosts(rel_db):
    dry = _pink(8)
    toned = (dry * 10 ** (-rel_db / 20)).astype(np.float32)
    m, gd, gt = rm.run(dry, toned, 48000)
    assert np.all(gd <= 0.0) and np.all(gt <= 0.0)
    if rel_db > 0:
        np.testing.assert_allclose(gd[-1], -rel_db, atol=0.01)
        np.testing.assert_allclose(gt[-1], 0.0, atol=1e-9)
    else:
        np.testing.assert_allclose(gd[-1], 0.0, atol=1e-9)
        np.testing.assert_allclose(gt[-1], rel_db, atol=0.01)


def test_clamp():
    dry = _pink(8)
    dry = (dry / np.max(np.abs(dry))).astype(np.float32)
    toned = (dry * 10 ** (-40 / 20)).astype(np.float32)
    m, _, _ = rm.run(dry, toned, 48000)
    assert m.log[-1].target_db == loudness.CLAMP_DB


def test_silence_then_signal():
    fs = 48000
    signal = int(2.5 * fs)
    dry = np.concatenate([np.zeros(signal, np.float32), _pink(4)]).astype(np.float32)
    toned = (dry * 0.5).astype(np.float32)
    m, gd, gt = rm.run(dry, toned, fs)
    assert np.all(np.isfinite(gd)) and np.all(np.isfinite(gt))
    assert np.all(gd <= 0.0) and np.all(gt <= 0.0)
    silent = [b for b in m.log if b.end_sample <= signal]
    assert silent and all(b.mode == "silent" and not b.tag for b in silent)
    tagged = [b for b in m.log if b.tag]
    assert tagged and tagged[0].mode == "locked"
    assert tagged[0].end_sample - signal >= rm.LOCK_WINDOW_S * fs


def test_lock_holds_until_knob_moves():
    fs = 48000
    dry = _pink(12)
    toned = (dry * 10 ** (-6 / 20)).astype(np.float32)
    toned[6 * fs:] *= np.float32(10 ** (-6 / 20))  # playing gets quieter on the toned side, no knob change
    m, gd, gt = rm.run(dry, toned, fs)
    locked = [b for b in m.log if b.mode == "locked"]
    assert locked and locked[0].end_sample < 6 * fs
    assert all(b.tag and b.target_db == locked[0].target_db for b in m.log if b.end_sample >= locked[0].end_sample)
    # a knob change unlocks at once and the tag goes off
    m, gd, gt = rm.run(dry, toned, fs, changes=(8 * fs,))
    after = [b for b in m.log if b.end_sample > 8 * fs]
    assert not after[0].tag and after[0].mode != "locked"
    assert any(b.mode == "locked" for b in after)


def test_never_locks_while_gain_keeps_moving():
    fs = 48000
    dry = _pink(10)
    ramp_db = -1.0 * np.arange(dry.size) / fs  # toned falls 1 dB per second, steadily
    toned = (dry * 10 ** (ramp_db / 20)).astype(np.float32)
    m, _, _ = rm.run(dry, toned, fs)
    assert not any(b.mode == "locked" or b.tag for b in m.log)


def test_all_silent():
    dry = np.zeros(2 * 48000, np.float32)
    m, gd, gt = rm.run(dry, dry, 48000)
    assert all(b.mode == "silent" and not b.tag for b in m.log)
    assert np.all(gd == 0.0) and np.all(gt == 0.0)


def test_chunk_size_independent():
    dry, toned, change = _step_signals(12, -3, -15)
    _, gd_a, gt_a = rm.run(dry, toned, 48000, changes=(change,), chunk=480)
    _, gd_b, gt_b = rm.run(dry, toned, 48000, changes=(change,), chunk=97)
    np.testing.assert_allclose(gd_a, gd_b, atol=1e-9)
    np.testing.assert_allclose(gt_a, gt_b, atol=1e-9)


def test_bad_input():
    with pytest.raises(ValueError):
        rm.RunningMatch(48000, 3)
    matcher = rm.RunningMatch(48000, 1)
    with pytest.raises(ValueError):
        matcher.push(np.zeros(10), np.zeros((10, 2)))
    with pytest.raises(ValueError):
        matcher.push(np.array([np.nan]), np.array([0.0]))


def test_kotlin_goldens_reproduce():
    spec = importlib.util.spec_from_file_location("a5_rm", ROOT / "scripts" / "a5_running_match.py")
    a5 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a5)
    fresh = a5.goldens()
    committed = json.loads((ROOT / "tests" / "golden_a5" / "running_match.json").read_text())
    assert len(fresh["cases"]) == len(committed["cases"])
    for fcase, ccase in zip(fresh["cases"], committed["cases"]):
        assert fcase["case"]["name"] == ccase["case"]["name"]
        assert len(fcase["blocks"]) == len(ccase["blocks"])
        for fb, cb in zip(fcase["blocks"], ccase["blocks"]):
            assert fb["end_sample"] == cb["end_sample"]
            assert fb["mode"] == cb["mode"]
            assert fb["tag"] == cb["tag"]
            np.testing.assert_allclose(fb["dry_power"], cb["dry_power"], rtol=1e-9, atol=0)
            np.testing.assert_allclose(fb["toned_power"], cb["toned_power"], rtol=1e-9, atol=0)
            np.testing.assert_allclose(fb["target_db"], cb["target_db"], atol=1e-6)
        assert len(fcase["gain_checkpoints"]) == len(ccase["gain_checkpoints"])
        for fg, cg in zip(fcase["gain_checkpoints"], ccase["gain_checkpoints"]):
            assert fg["sample"] == cg["sample"]
            np.testing.assert_allclose(fg["dry_db"], cg["dry_db"], atol=1e-6)
            np.testing.assert_allclose(fg["toned_db"], cg["toned_db"], atol=1e-6)
