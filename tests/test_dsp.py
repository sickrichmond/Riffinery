"""A4a acceptance tests A-F for the reference DSP chain (synthetic signals only)."""
from __future__ import annotations

import importlib.util
import math
from pathlib import Path

import numpy as np
import pytest

from riffinery import dsp
from riffinery.measure import aliasing_db, dbfs
from riffinery.params import ChainParams

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("make_goldens", ROOT / "scripts" / "make_goldens.py")
make_goldens = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(make_goldens)

RATES = (44100, 48000)
EXTRA_SETS = {
    "hpf20": ChainParams(hpf_hz=20.0),
    "cut_all": ChainParams(input_gain_db=-12.0, eq_low_db=-12.0, eq_mid_db=-12.0, eq_high_db=-12.0),
    "drive_tiny": ChainParams(drive=0.01),
    "drive_1": ChainParams(drive=1.0),
    "drive_7_boost": ChainParams(input_gain_db=6.0, eq_high_db=12.0, drive=7.0),
}
ALL_SETS = {**make_goldens.PARAM_SETS, **EXTRA_SETS}
RNG_SEED = 4242


def _bits(a: np.ndarray) -> np.ndarray:
    return np.ascontiguousarray(a, dtype=np.float32).view(np.uint32)


def _sine(f, fs, seconds, amp):
    t = np.arange(int(seconds * fs), dtype=np.float64) / fs
    return (amp * np.sin(2 * np.pi * f * t)).astype(np.float32)


def _rms(x):
    x = np.asarray(x, dtype=np.float64)
    return math.sqrt(float(np.mean(x * x)))


# ---------- A. bypass ----------
@pytest.mark.parametrize("channels", [1, 2])
def test_a_bypass_bit_identical_float32(channels):
    rng = np.random.default_rng(RNG_SEED)
    x = (rng.uniform(-1, 1, (4801, channels)) * 1.0).astype(np.float32)
    x[10, 0] = 1.0  # 0 dBFS stays 0 dBFS: bypass does not even run the guard
    y = dsp.process(x, ChainParams(bypass=True), 48000)
    assert y.dtype == np.float32 and y.shape == x.shape
    assert np.array_equal(_bits(y), _bits(x))


def test_a_neutral_chain_below_ceiling_bit_identical():
    rng = np.random.default_rng(RNG_SEED)
    x = (rng.uniform(-0.8, 0.8, (4800, 2))).astype(np.float32)
    assert np.array_equal(_bits(dsp.process(x, ChainParams(), 48000)), _bits(x))


# ---------- B. no latency / length shift ----------
@pytest.mark.parametrize("fs", RATES)
@pytest.mark.parametrize("name", sorted(ALL_SETS))
@pytest.mark.parametrize("amp", [0.05, 0.5])
def test_b_impulse_peak_index_and_length(fs, name, amp):
    n, i0 = 9001, 3000
    x = np.zeros(n, dtype=np.float32)
    x[i0] = amp
    p = ALL_SETS[name]
    y = dsp.process(x, p, fs)
    assert y.shape == x.shape
    if p.cab and not p.bypass:
        # T1: the cab is a causal minimum-phase IIR (4th-order low-pass), so the impulse peak
        # trails by its group delay (a few samples). No frames are added: see test_t1_tone.py.
        assert i0 <= int(np.argmax(np.abs(y))) <= i0 + 8
    else:
        assert int(np.argmax(np.abs(y))) == i0


@pytest.mark.parametrize("fs", RATES)
def test_b_oversampling_is_zero_phase(fs):
    """In the near-linear region the drive stage's impulse response is symmetric about the impulse."""
    n, i0 = 4001, 2000
    x = np.zeros(n, dtype=np.float64)
    x[i0] = 1e-4
    y = dsp.soft_clip_oversampled(x, 1.0)
    left = y[i0 - 200 : i0][::-1]
    right = y[i0 + 1 : i0 + 201]
    assert np.max(np.abs(left - right)) < 1e-12 * 1e4 * np.max(np.abs(y))


@pytest.mark.parametrize("name", sorted(ALL_SETS))
def test_b_stereo_length_and_channel_independence(name):
    rng = np.random.default_rng(RNG_SEED)
    x = (rng.uniform(-0.3, 0.3, (3001, 2))).astype(np.float32)
    y = dsp.process(x, ALL_SETS[name], 48000)
    assert y.shape == x.shape
    left = dsp.process(np.ascontiguousarray(x[:, 0]), ALL_SETS[name], 48000)
    if not ALL_SETS[name].bypass:
        # guard is a per-sample clamp, so per-channel processing must match exactly
        assert np.array_equal(_bits(y[:, 0]), _bits(left))


# ---------- C. gain and EQ accuracy ----------
@pytest.mark.parametrize("g", [-12.0, -6.0, -0.5, 0.01, 3.0, 12.0])
def test_c_input_gain_exact(g):
    x = _sine(1000, 48000, 0.5, 0.05)
    y = dsp.process(x, ChainParams(input_gain_db=g), 48000)
    measured = dbfs(_rms(y)) - dbfs(_rms(x))
    assert abs(measured - g) < 0.01


BAND_CASES = [
    # (param, test frequency, expected fraction of the setting) -- shelves measured on their
    # plateau (low shelf at f0/4, high shelf at 4*f0) and at f0 (RBJ shelf: half the dB there)
    ("eq_low_db", dsp.EQ_LOW_HZ / 4, 1.0),
    ("eq_low_db", dsp.EQ_LOW_HZ, 0.5),
    ("eq_mid_db", dsp.EQ_MID_HZ, 1.0),
    ("eq_high_db", dsp.EQ_HIGH_HZ * 4, 1.0),
    ("eq_high_db", dsp.EQ_HIGH_HZ, 0.5),
]


def _steady_gain_db(params, f, fs):
    x = _sine(f, fs, 2.0, 0.05)
    y = dsp.process(x, params, fs)
    return dbfs(_rms(y[fs:])) - dbfs(_rms(x[fs:]))


@pytest.mark.parametrize("fs", RATES)
@pytest.mark.parametrize("param,f,frac", BAND_CASES)
@pytest.mark.parametrize("g", [-12.0, -6.0, 6.0, 12.0])
def test_c_eq_band_gain(fs, param, f, frac, g):
    measured = _steady_gain_db(ChainParams(**{param: g}), f, fs)
    assert abs(measured - frac * g) <= 0.5, measured


@pytest.mark.parametrize("fs", RATES)
@pytest.mark.parametrize("fc", [20.0, 80.0, 200.0])
def test_c_hpf_corner_and_passband(fs, fc):
    assert abs(_steady_gain_db(ChainParams(hpf_hz=fc), fc, fs) - (-3.01)) <= 0.5
    assert abs(_steady_gain_db(ChainParams(hpf_hz=fc), 2000.0, fs)) <= 0.05


# ---------- D. drive ----------
def test_d_drive_zero_is_exact_identity():
    x = _sine(440, 48000, 0.2, 0.5)
    assert np.array_equal(_bits(dsp.process(x, ChainParams(drive=0.0), 48000)), _bits(x))


def test_d_max_drive_bounded_without_guard():
    rng = np.random.default_rng(RNG_SEED)
    x = (rng.uniform(-4, 4, 48000)).astype(np.float32)  # far beyond full scale
    y = dsp.process(x, ChainParams(input_gain_db=12.0, drive=10.0), 48000, apply_guard=False)
    assert np.all(np.isfinite(y))
    h, _, _ = dsp.oversampling_fir()
    # |S*tanh/tanh(k)| <= S/tanh(k), then at most the down-sampling FIR's L1 gain
    bound = dsp.drive_level(10.0) * float(np.sum(np.abs(h))) / math.tanh(dsp.drive_k(10.0))
    peak = float(np.max(np.abs(y)))
    print(f"max-drive peak on +-4 uniform noise, no guard: {peak:.4f} (hard bound {bound:.4f})")
    assert peak <= bound


def test_d_drive_produces_harmonics():
    for drive, min_h3 in [(4.0, -35.0), (7.0, -20.0), (10.0, -15.0)]:  # T1 curve: 4 is edge of breakup
        r = aliasing_db(8, f0=1000.0, drive=drive)
        assert r["h3_dbc"] > min_h3, r


def test_d_steady_tones_at_max_drive_stay_below_guard():
    """The drive output level S keeps steady tones off the guard, so the guard does not undo the
    oversampling (it would hard-clip at the base rate). Holds up to 5 kHz; a steady 10 kHz tone
    at max drive peaks at 0.904 (FIR overshoot) and is clipped by the guard (see report)."""
    for f0 in (100.0, 1000.0, 2500.0, 5000.0):
        x = _sine(f0, 48000, 0.5, 0.5)
        y = dsp.process(x, ChainParams(input_gain_db=12.0, drive=10.0), 48000, apply_guard=False)
        assert float(np.max(np.abs(y))) < float(dsp.GUARD_CEILING), f0


def test_d_aliasing_improves_by_20_db():
    no_os = aliasing_db(1)
    os8 = aliasing_db(dsp.OVERSAMPLE)
    print(f"aliasing no-OS {no_os} | {dsp.OVERSAMPLE}x {os8}")
    assert os8["worst_alias_dbc"] <= no_os["worst_alias_dbc"] - 20.0


# ---------- E. output guard ----------
def test_e_ceiling_value():
    c = float(dsp.GUARD_CEILING)
    assert c <= 10 ** (-1 / 20) and dbfs(c) <= -1.0 and dbfs(c) > -1.000001


@pytest.mark.parametrize("name", sorted(n for n, p in ALL_SETS.items() if not p.bypass))
def test_e_guard_never_exceeds_ceiling(name):
    rng = np.random.default_rng(RNG_SEED)
    x = np.concatenate([rng.uniform(-1, 1, 4800), _sine(100, 48000, 0.1, 1.0)]).astype(np.float32)
    y = dsp.process(x, ALL_SETS[name], 48000)
    assert float(np.max(np.abs(y))) <= float(dsp.GUARD_CEILING)


def test_e_guard_identity_below_and_only_touches_overs():
    rng = np.random.default_rng(RNG_SEED)
    x = rng.uniform(-0.89, 0.89, 10000).astype(np.float32)
    assert dsp.guard(x) is x  # below ceiling: untouched object, bit-identical
    hot = x * np.float32(1.5)
    y = dsp.guard(hot)
    under = np.abs(hot) <= dsp.GUARD_CEILING
    assert np.array_equal(_bits(y[under]), _bits(hot[under]))  # no compression below ceiling
    assert np.all(np.abs(y[~under]) == dsp.GUARD_CEILING)  # overs hard-clipped to the ceiling
    assert np.array_equal(np.sign(y), np.sign(hot))


# ---------- F. sample rates ----------
@pytest.mark.parametrize("fs", RATES)
def test_f_rates_no_resampling(fs):
    x = _sine(1000, fs, 0.5, 0.3)
    for p in ALL_SETS.values():
        y = dsp.process(x, p, fs)
        assert y.shape == x.shape
    # a 1 kHz tone stays at 1 kHz (strongest bin) at drive 4, i.e. nothing was resampled
    y = dsp.process(_sine(1000, fs, 1.0, 0.3), ChainParams(drive=4.0), fs)
    spec = np.abs(np.fft.rfft(y.astype(np.float64)))
    assert int(np.argmax(spec)) == 1000


def test_rejects_non_finite_and_non_float32():
    with pytest.raises(ValueError):
        dsp.process(np.array([0.0, np.nan], dtype=np.float32), ChainParams(), 48000)
    with pytest.raises(TypeError):
        dsp.process(np.zeros(4, dtype=np.float64), ChainParams(), 48000)


def test_d_small_signal_level_monotonic_in_drive():
    x = _sine(1000, 48000, 1.0, 0.1)
    grid = sorted({0.0, 0.01, 0.1, 0.5} | {round(0.05 * i, 2) for i in range(0, 201)} | set(float(i) for i in range(1, 11)))
    levels = {}
    for d in grid:
        y = dsp.process(x, ChainParams(drive=d), 48000)
        levels[d] = dbfs(_rms(y[12000:36000])) - dbfs(_rms(x[12000:36000]))
    assert abs(levels[0.0]) < 1e-9
    for a, b in zip(grid, grid[1:]):
        assert levels[b] - levels[a] >= -1e-6, f"drive {a} level {levels[a]} -> drive {b} level {levels[b]}"
    assert abs(levels[0.01] - levels[0.0]) <= 0.1
    pairs = " ".join(f"{d:g}={levels[d]:.3f}" for d in (0, 0.01, 0.1, 1, 4, 10))
    print(f"small-signal level dB: {pairs}")
