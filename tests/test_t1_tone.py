"""T1 tone fix: gentler drive curve and the parametric cab (synthetic signals only)."""
from __future__ import annotations

import math

import numpy as np
import pytest

from riffinery import dsp
from riffinery.params import ChainParams, ParamError

FS = 48000


def _thd_pct(drive: float, amp_db: float = -6.0, f: float = 200.0) -> float:
    t = np.arange(FS) / FS
    x = (10 ** (amp_db / 20) * np.sin(2 * np.pi * f * t)).astype(np.float32)
    y = dsp.process(x, ChainParams(drive=drive), FS).astype(np.float64)[FS // 4 :]
    spec = np.abs(np.fft.rfft(y * np.hanning(len(y))))

    def band(ff):
        i = int(round(ff * len(y) / FS))
        return math.sqrt(float(np.sum(spec[i - 3 : i + 4] ** 2)))

    harm = math.sqrt(sum(band(f * k) ** 2 for k in range(2, 40) if f * k < FS / 2))
    return 100.0 * harm / band(f)


def test_drive_curve_anchor_points_and_monotonic():
    assert dsp.drive_k(0.0) == 0.0
    assert dsp.drive_k(3.0) == pytest.approx(1.5, abs=1e-12)
    assert dsp.drive_k(8.5) == pytest.approx(12.0, abs=1e-9)
    assert dsp.drive_k(10.0) == pytest.approx(19.330, abs=1e-3)
    ks = [dsp.drive_k(d / 10) for d in range(101)]
    assert all(b > a for a, b in zip(ks, ks[1:]))
    assert dsp.drive_k(1e-6) < 1e-6  # continuous out of drive 0


def test_drive_8_5_equals_old_drive_4():
    # a4a-2 had k = 3 * drive; T1d puts a4a-2's drive 4 (k = 12) at 8.5, and 10 goes past it
    assert dsp.drive_k(8.5) == pytest.approx(3.0 * 4.0, abs=1e-9)
    assert dsp.drive_k(10.0) > 3.0 * 4.0


def test_drive_thd_regions_on_minus6dbfs_sine():
    thd = {d: _thd_pct(float(d)) for d in (1, 2, 3, 7, 10)}
    print("THD% at -6 dBFS 200 Hz:", {d: round(v, 2) for d, v in thd.items()})
    assert thd[1] < 1.0  # clean
    assert thd[2] < 2.0  # T1d: dirt builds from low on the knob (measured 1.44 %)
    assert thd[3] < 6.0  # edge of breakup on a loud note (T1d: k = 1.5 moved from drive 4 to 3)
    assert thd[7] > 15.0  # heavy
    assert thd[10] > 30.0
    assert _thd_pct(3.0, amp_db=-18.0) < 0.5  # a soft note stays near clean at drive 3
    assert thd[1] < thd[2] < thd[3] < thd[7] < thd[10]


@pytest.mark.parametrize("fs", [44100, 48000])
def test_cab_trim_matches_measured_peak_and_never_boosts(fs):
    assert dsp.CAB_TRIM_DB == pytest.approx(dsp._measure_cab_trim(), abs=1e-9)
    f = np.linspace(1.0, fs / 2 - 1.0, 40000)
    assert float(np.max(dsp.cab_response_db(f, fs))) <= 0.01


def test_cab_rolls_off_the_top():
    db = dsp.cab_response_db(np.array([1000.0, 5000.0, 8000.0, 12000.0]), FS)
    rel = db - db[0]
    assert rel[1] < -3.0
    assert rel[2] < -15.0
    assert rel[3] < -30.0


def test_cab_adds_no_frames_and_is_causal():
    n, i0 = 4800, 1000
    x = np.zeros(n, dtype=np.float32)
    x[i0] = 0.5
    y = dsp.process(x, ChainParams(cab=True), FS)
    assert y.shape == x.shape
    assert np.all(y[:i0] == 0.0)
    assert y[i0] != 0.0


def test_cab_off_is_identity_and_flag_validated():
    rng = np.random.default_rng(7)
    x = rng.uniform(-0.5, 0.5, 2000).astype(np.float32)
    assert np.array_equal(dsp.process(x, ChainParams(cab=False), FS), x)
    with pytest.raises(ParamError):
        ChainParams(cab=1)


def test_cab_reduces_energy_above_5k_on_driven_noise():
    rng = np.random.default_rng(11)
    x = (0.3 * rng.standard_normal(FS)).astype(np.float32)
    def hf_ratio(y):
        s = np.abs(np.fft.rfft(y.astype(np.float64))) ** 2
        f = np.fft.rfftfreq(len(y), 1 / FS)
        return float(np.sum(s[f > 5000]) / np.sum(s))
    a = hf_ratio(dsp.process(x, ChainParams(drive=8.0), FS))
    b = hf_ratio(dsp.process(x, ChainParams(drive=8.0, cab=True), FS))
    assert b < 0.1 * a


def test_pickup_response_and_identity():
    f = np.array([1000.0, 160.0, 9000.0, 18000.0])
    h = np.ones(len(f), dtype=complex)
    from scipy import signal
    for bq in dsp.pickup_biquads(FS):
        h *= signal.freqz(bq.b, bq.a, worN=f, fs=FS)[1]
    db = 20 * np.log10(np.abs(h))
    assert abs(db[0]) < 0.3
    assert db[1] == pytest.approx(-4.0, abs=0.1)
    assert db[2] < -12.0 and db[3] < -30.0
    x = np.random.default_rng(3).uniform(-0.5, 0.5, 2000).astype(np.float32)
    assert np.array_equal(dsp.process(x, ChainParams(pickup=False), FS), x)
    with pytest.raises(ParamError):
        ChainParams(pickup="yes")


def test_pickup_adds_no_frames():
    x = np.zeros(4800, dtype=np.float32)
    x[1000] = 0.5
    y = dsp.process(x, ChainParams(pickup=True), FS)
    assert y.shape == x.shape and np.all(y[:1000] == 0.0) and y[1000] != 0.0


def test_input_reference_gain():
    from riffinery import loudness
    t = np.arange(4 * FS) / FS
    x = (0.1 * np.sin(2 * np.pi * 997 * t)).astype(np.float32)[:, None].repeat(2, 1)
    g = loudness.input_reference_gain_db(x, FS)
    y = (x * 10 ** (g / 20)).astype(np.float32)
    assert loudness.integrated_loudness(y, FS) == pytest.approx(loudness.INPUT_REF_LUFS, abs=0.05)
    assert loudness.input_reference_gain_db(np.zeros((FS, 2), np.float32), FS) == 0.0
    assert loudness.input_reference_gain_db(x * np.float32(1e-2), FS) == loudness.CLAMP_DB


def test_golden_sidecars_store_exact_k_as_hex():
    import json
    from pathlib import Path
    driven = 0
    for p in sorted(Path(__file__).parent.joinpath("golden", "cases").glob("*.json")):
        meta = json.loads(p.read_text())
        if "drive_k" not in meta:
            continue
        assert float.fromhex(meta["drive_k_hex"]) == meta["drive_k"]
        params = meta.get("params", {})
        if not params.get("bypass", False) and params.get("drive", 0.0) > 0:
            assert float.fromhex(meta["drive_k_hex"]) == dsp.drive_k(params["drive"])
            driven += 1
    assert driven > 0


@pytest.mark.parametrize("fs", [44100, 48000])
def test_starter_preset_at_drive_0_is_bit_identical_to_dry(fs):
    from riffinery.params import STARTER_PRESET, ChainParams
    rng = np.random.default_rng(1234)
    x = np.clip(0.1 * rng.standard_normal((fs, 2)), -0.85, 0.85).astype(np.float32)  # under the -1 dBFS guard
    y = dsp.process(x, ChainParams.from_dict({**STARTER_PRESET, "drive": 0.0}), fs)
    assert y.dtype == x.dtype and y.shape == x.shape
    assert np.array_equal(y, x)


def test_input_reference_gain_measures_mono_as_dual_mono():
    """A5 Step 3: a mono take gets the same reference gain as the same audio as identical stereo."""
    from riffinery import loudness
    rng = np.random.default_rng(7)
    m = (0.05 * rng.standard_normal(3 * FS)).astype(np.float32)
    st = np.stack([m, m], axis=1)
    g_st = loudness.input_reference_gain_db(st, FS)
    assert loudness.input_reference_gain_db(m, FS) == g_st
    assert loudness.input_reference_gain_db(m[:, None], FS) == g_st
    # the plain mono measurement is 3.01 dB lower, so without dual-mono the gain would be 3.01 dB hotter
    assert loudness.INPUT_REF_LUFS - loudness.integrated_loudness(m, FS) == pytest.approx(g_st + 10 * np.log10(2), abs=1e-9)
    # stereo input is unchanged by the rule
    assert g_st == pytest.approx(loudness.INPUT_REF_LUFS - loudness.integrated_loudness(st, FS), abs=0.0)
