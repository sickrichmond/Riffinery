"""A5 Step 1: BS.1770 loudness and A/B level match (acceptance B, C, D)."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pytest

from riffinery import dsp, loudness
from riffinery.params import ChainParams

ROOT = Path(__file__).resolve().parents[1]


def _sine(f, dbfs, secs, fs=48000, ch=2):
    t = np.arange(int(secs * fs)) / fs
    s = 10 ** (dbfs / 20) * np.sin(2 * np.pi * f * t)
    return np.repeat(s[:, None], ch, axis=1)


def _pink(secs, fs=48000, seed=20261201):
    rng = np.random.default_rng(seed)
    n = int(secs * fs)
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1 / fs)
    f[0] = f[1]
    x = np.fft.irfft(spec / np.sqrt(f), n)
    return (0.1 * x / np.max(np.abs(x))).astype(np.float32)


# BS.1770-4 (10/2015) Annex 1, Tables 1 and 2: K-weighting coefficients at 48 kHz.
def test_k_weighting_matches_bs1770_table_at_48k():
    sos = loudness.k_weighting_sos(48000)
    ref = [[1.53512485958697, -2.69169618940638, 1.19839281085285, 1.0, -1.69065929318241, 0.73248077421585],
           [1.0, -2.0, 1.0, 1.0, -1.99004745483398, 0.99007225036621]]
    np.testing.assert_allclose(sos, ref, atol=1e-10)


def test_bs1770_997hz_full_scale_sine_one_channel_reads_minus_3_01():
    # BS.1770-4 Annex 1: a 0 dBFS 997 Hz sine on one front channel reads -3.01 LKFS.
    assert loudness.integrated_loudness(_sine(997, 0.0, 10, ch=1), 48000) == pytest.approx(-3.01, abs=0.01)


@pytest.mark.parametrize("fs", [44100, 48000])
@pytest.mark.parametrize("segments,expected", [
    ([(-23, 20)], -23.0),                                          # EBU Tech 3341 v4 case 1
    ([(-33, 20)], -33.0),                                          # case 2
    ([(-36, 10), (-23, 60), (-36, 10)], -23.0),                    # case 3 (relative gate)
    ([(-72, 10), (-36, 10), (-23, 60), (-36, 10), (-72, 10)], -23.0),  # case 4 (absolute gate)
])
def test_ebu_tech_3341_minimum_requirement_cases(fs, segments, expected):
    x = np.concatenate([_sine(1000, db, s, fs) for db, s in segments])
    assert loudness.integrated_loudness(x, fs) == pytest.approx(expected, abs=0.1)


@pytest.mark.parametrize("g", [-17.3, -6.0, 0.0, 4.5, 11.9])
def test_known_gain_is_recovered(g):
    x = _pink(10)
    y = (x * 10 ** (g / 20)).astype(np.float32)
    m = loudness.match_gain_db(x, y, 48000)
    assert m.status == "ok"
    assert m.gain_db == pytest.approx(-g, abs=0.1)


def test_known_gain_through_the_chain_input_gain_only():
    x = _pink(10)
    y = dsp.process(x, ChainParams(input_gain_db=7.5), 48000)
    assert loudness.match_gain_db(x, y, 48000).gain_db == pytest.approx(-7.5, abs=0.1)


@pytest.mark.parametrize("y", [np.zeros(48000, np.float32), (1e-5 * _pink(1) / 0.1).astype(np.float32)])
def test_silent_or_near_silent_gives_zero_db_not_inf_or_nan(y):
    x = _pink(1)
    for a, b in ((x, y), (y, x), (y, y)):
        m = loudness.match_gain_db(a, b, 48000)
        assert m.status == "silent" and m.gain_db == 0.0 and np.isfinite(m.gain_db)


def test_empty_take_is_silent():
    e = np.zeros(0, np.float32)
    assert loudness.match_gain_db(e, e, 48000).status == "silent+short"


def test_take_shorter_than_one_400ms_block_is_measured_as_one_block():
    x = _pink(0.25)
    y = (x * 10 ** (-5 / 20)).astype(np.float32)
    m = loudness.match_gain_db(x, y, 48000)
    assert m.status == "ok+short" and m.gain_db == pytest.approx(5.0, abs=0.1)
    _, short = loudness.block_powers(_pink(0.4), 48000)
    assert not short


def test_gain_is_clamped():
    x = _pink(5)
    m = loudness.match_gain_db(x, (x * 10 ** (40 / 20)).astype(np.float32), 48000)
    assert m.status == "clamped" and m.gain_db == -loudness.CLAMP_DB and m.raw_gain_db == pytest.approx(-40, abs=0.1)
    loud = (x * 10.0).astype(np.float32)  # peak 1.0, so the -40 dB copy stays above the -70 LKFS gate
    m = loudness.match_gain_db(loud, (loud * 10 ** (-40 / 20)).astype(np.float32), 48000)
    assert m.status == "clamped" and m.gain_db == loudness.CLAMP_DB and m.raw_gain_db == pytest.approx(40, abs=0.1)


@pytest.mark.parametrize("g", [-30.0, -3.0, 0.0, 3.0, 30.0])
def test_ab_split_never_boosts_and_keeps_the_difference(g):
    d, t = loudness.ab_gains(g)
    assert d <= 0.0 and t <= 0.0 and t - d == pytest.approx(g)


def test_bad_input_rejected():
    with pytest.raises(ValueError):
        loudness.block_powers(np.array([0.0, np.nan]), 48000)
    with pytest.raises(ValueError):
        loudness.block_powers(np.zeros((10, 3)), 48000)


def test_golden_table_reproduces():
    spec = importlib.util.spec_from_file_location("a5", ROOT / "scripts" / "a5_level_match.py")
    a5 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(a5)
    committed = json.loads(a5.OUT.read_text())
    for row in committed["rows"]:  # guard-safe and never boosted
        assert row["ab_dry_gain_db"] <= 0 and row["ab_toned_gain_db"] <= 0
        if row["params"]["bypass"]:  # bypass is a bit-identical passthrough by contract: no guard, no gain
            assert row["match_gain_db"] == 0.0 and row["ab_toned_peak_dbfs"] == row["processed_peak_dbfs"]
        else:
            assert row["ab_toned_peak_dbfs"] <= 20 * np.log10(float(dsp._guard_ceiling())) + 1e-6
    if not a5.TAKE.exists():
        pytest.skip("local-only take not present")
    fresh, _ = a5.generate()
    assert json.loads(json.dumps(fresh, sort_keys=True)) == committed
