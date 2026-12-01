"""A4a reference DSP chain (offline, deterministic).

Fixed module order (``MODULE_ORDER``)::

    input_gain -> high_pass -> eq_low_shelf -> eq_mid_peak -> eq_high_shelf
    -> drive (8x oversampled soft clip) -> output_guard (-1 dBFS sample-peak clamp)

* ``bypass=True`` returns the input samples unchanged (float32, bit-identical). Nothing runs,
  not even the guard, so a 0 dBFS input stays at 0 dBFS.
* Otherwise every module at its neutral setting (gain 0 dB, hpf_hz 0, band 0 dB, drive 0) is
  skipped, i.e. it is an exact identity, and the guard always runs last.
* No module adds latency: biquads are causal IIR with no delay line, and the oversampling FIRs are
  linear-phase (type I, odd length N = 2*D + 1) with their group delay D (a multiple of the factor)
  trimmed at the high rate, so the chain is sample-aligned with its input. Output length = input
  length. The FIR convolutions treat samples outside the clip as zero.
* Works at the file's native sample rate; biquads are designed for that rate, the oversampling FIRs
  are rate-independent (normalised to the base Nyquist).

Filters (RBJ "Audio EQ Cookbook", bilinear transform, a0 normalised to 1, applied as
transposed direct form II with zero initial state, i.e. ``scipy.signal.lfilter``):

* high_pass: 2nd-order Butterworth high-pass, Q = 1/sqrt(2), corner ``hpf_hz`` (0 = off).
* eq_low_shelf: low shelf, f0 = 120 Hz, shelf slope S = 1, gain ``eq_low_db``.
* eq_mid_peak: peaking, f0 = 800 Hz, Q = 1.0, gain ``eq_mid_db``.
* eq_high_shelf: high shelf, f0 = 3200 Hz, S = 1, gain ``eq_high_db``.

Drive (exact formula, no other constants)::

    k = 3 * drive                             (drive in (0, 10], so k in (0, 30])
    g = k / tanh(k)                           (small-signal gain of tanh(k*u)/tanh(k); g -> 1 as k -> 0)
    S = 10 ** ((-3 / 20) * (1 - 1 / g))       (= 10 ** (-0.15 * (1 - tanh(k) / k)); output level)
    y = S * (tanh(k * u) / tanh(k))           evaluated on u = the 8x-upsampled signal

drive = 0: the module is skipped (exact identity). S is continuous in drive with S -> 1 (0 dB) as
drive -> 0+, so there is no level step out of drive 0, and S -> -3 dB (DRIVE_OUT_LEVEL_DB) as
drive grows (-2.75 dB at drive 4, -2.90 dB at drive 10). Small-signal level in dB is
L(g) = 20*log10(g) - 3*(1 - 1/g), with dL/dg = (20/ln 10 * g - 3) / g**2 > 0 for g >= 1 and g
increasing in k, so it never decreases with drive (+26.6 dB at drive 10). The -3 dB limit exists so
that the saturated output sits about 2 dB below the -1 dBFS guard and the oversampling FIR's
overshoot near the top of the band does not reach it (the guard would hard-clip at the base rate
and re-introduce aliasing). |y| <= S for |u| <= 1 and |y| < S / tanh(k) for any u; after the
down-sampling FIR the stage output is bounded by S * sum(|h|) / tanh(k).

Oversampling: factor 8. Up: zero-stuff by 8, FIR h * 8. Down: FIR h, keep every 8th sample.
h = scipy.signal.firwin(N, 0.925 / 8, window=("kaiser", beta)) with (N, beta) from
scipy.signal.kaiserord(100 dB, 0.15 / 8), N raised to 2*D + 1 with D a multiple of 8
(N = 689, D = 344).

Output guard: ceiling ``GUARD_CEILING`` = the largest float32 <= 10**(-1/20) (-1 dBFS). Applied to
the float32 output: samples with |x| <= ceiling are untouched (bit-identical); samples above it are
hard-clipped to +-ceiling (no look-ahead, no gain change elsewhere, no compression below ceiling).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import signal

from .params import ChainParams

DSP_VERSION = "a4a-2"
MODULE_ORDER = (
    "input_gain",
    "high_pass",
    "eq_low_shelf",
    "eq_mid_peak",
    "eq_high_shelf",
    "drive",
    "output_guard",
)
HPF_Q = 1.0 / math.sqrt(2.0)
EQ_LOW_HZ = 120.0
EQ_MID_HZ = 800.0
EQ_MID_Q = 1.0
EQ_HIGH_HZ = 3200.0
DRIVE_K_PER_UNIT = 3.0
DRIVE_OUT_LEVEL_DB = -3.0  # limit of the drive output level as drive grows
OVERSAMPLE = 8
FIR_ATTEN_DB = 100.0
FIR_WIDTH = 0.15  # transition width, fraction of the base-rate Nyquist
FIR_CUTOFF = 0.925  # -6 dB point, fraction of the base-rate Nyquist


def _guard_ceiling() -> np.float32:
    c = np.float32(10.0 ** (-1.0 / 20.0))
    if float(c) > 10.0 ** (-1.0 / 20.0):
        c = np.nextafter(c, np.float32(0.0))
    return np.float32(c)


GUARD_CEILING = _guard_ceiling()
PRECISIONS = ("float64", "float32", "float32_f64biquads")


@dataclass(frozen=True)
class Biquad:
    name: str
    b: tuple[float, float, float]
    a: tuple[float, float, float]  # a[0] == 1


def _norm(name: str, b0, b1, b2, a0, a1, a2) -> Biquad:
    return Biquad(name, (b0 / a0, b1 / a0, b2 / a0), (1.0, a1 / a0, a2 / a0))


def highpass(fc: float, fs: int) -> Biquad:
    w0 = 2.0 * math.pi * fc / fs
    c, s = math.cos(w0), math.sin(w0)
    al = s / (2.0 * HPF_Q)
    return _norm("high_pass", (1 + c) / 2, -(1 + c), (1 + c) / 2, 1 + al, -2 * c, 1 - al)


def low_shelf(f0: float, gain_db: float, fs: int) -> Biquad:
    A = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * f0 / fs
    c, s = math.cos(w0), math.sin(w0)
    al = s / 2.0 * math.sqrt(2.0)  # S = 1
    sa = 2.0 * math.sqrt(A) * al
    return _norm(
        "eq_low_shelf",
        A * ((A + 1) - (A - 1) * c + sa),
        2 * A * ((A - 1) - (A + 1) * c),
        A * ((A + 1) - (A - 1) * c - sa),
        (A + 1) + (A - 1) * c + sa,
        -2 * ((A - 1) + (A + 1) * c),
        (A + 1) + (A - 1) * c - sa,
    )


def high_shelf(f0: float, gain_db: float, fs: int) -> Biquad:
    A = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * f0 / fs
    c, s = math.cos(w0), math.sin(w0)
    al = s / 2.0 * math.sqrt(2.0)  # S = 1
    sa = 2.0 * math.sqrt(A) * al
    return _norm(
        "eq_high_shelf",
        A * ((A + 1) + (A - 1) * c + sa),
        -2 * A * ((A - 1) + (A + 1) * c),
        A * ((A + 1) + (A - 1) * c - sa),
        (A + 1) - (A - 1) * c + sa,
        2 * ((A - 1) - (A + 1) * c),
        (A + 1) - (A - 1) * c - sa,
    )


def peaking(f0: float, q: float, gain_db: float, fs: int) -> Biquad:
    A = 10.0 ** (gain_db / 40.0)
    w0 = 2.0 * math.pi * f0 / fs
    c, s = math.cos(w0), math.sin(w0)
    al = s / (2.0 * q)
    return _norm("eq_mid_peak", 1 + al * A, -2 * c, 1 - al * A, 1 + al / A, -2 * c, 1 - al / A)


def biquads(p: ChainParams, fs: int) -> list[Biquad]:
    """Active biquads in chain order (neutral ones are skipped)."""
    out = []
    if p.hpf_hz != 0.0:
        out.append(highpass(p.hpf_hz, fs))
    if p.eq_low_db != 0.0:
        out.append(low_shelf(EQ_LOW_HZ, p.eq_low_db, fs))
    if p.eq_mid_db != 0.0:
        out.append(peaking(EQ_MID_HZ, EQ_MID_Q, p.eq_mid_db, fs))
    if p.eq_high_db != 0.0:
        out.append(high_shelf(EQ_HIGH_HZ, p.eq_high_db, fs))
    return out


_FIR_CACHE: dict[int, tuple[np.ndarray, int, float]] = {}


def oversampling_fir(factor: int = OVERSAMPLE) -> tuple[np.ndarray, int, float]:
    """(taps float64, delay D at the high rate, kaiser beta). Unity DC gain."""
    if factor not in _FIR_CACHE:
        n, beta = signal.kaiserord(FIR_ATTEN_DB, FIR_WIDTH / factor)
        d = ((n - 1) // 2 + factor - 1) // factor * factor
        h = signal.firwin(2 * d + 1, FIR_CUTOFF / factor, window=("kaiser", beta))
        _FIR_CACHE[factor] = (h, d, float(beta))
    h, d, beta = _FIR_CACHE[factor]
    return h.copy(), d, beta


def drive_k(drive: float) -> float:
    return DRIVE_K_PER_UNIT * drive


def drive_level(drive: float) -> float:
    """Output level S(drive) = 10**((-3/20) * (1 - tanh(k)/k)), k = 3*drive; S(0) = 1."""
    k = drive_k(drive)
    if k == 0.0:
        return 1.0
    return 10.0 ** ((DRIVE_OUT_LEVEL_DB / 20.0) * (1.0 - math.tanh(k) / k))


def soft_clip_oversampled(x: np.ndarray, drive: float, factor: int = OVERSAMPLE) -> np.ndarray:
    """1-D drive stage, zero latency. dtype of x (float32 or float64) is kept throughout.

    factor=1 runs the same soft clip with no oversampling (used only for the D measurement).
    """
    dt = x.dtype
    k = dt.type(drive_k(drive))
    norm = dt.type(np.tanh(k))
    level = dt.type(drive_level(drive))
    n = x.shape[0]
    if factor == 1:
        return (level * (np.tanh(k * x) / norm)).astype(dt, copy=False)
    h64, d, _ = oversampling_fir(factor)
    h = h64.astype(dt)
    hu = (h64 * factor).astype(dt)
    up = signal.upfirdn(hu, x, up=factor)[d : d + n * factor]
    y = level * (np.tanh(k * up) / norm)
    down = signal.upfirdn(h, y)[d : d + n * factor : factor]
    return np.ascontiguousarray(down.astype(dt, copy=False))


def guard(x32: np.ndarray) -> np.ndarray:
    """Sample-peak clamp at GUARD_CEILING on float32 data. Identity when peak <= ceiling."""
    if x32.dtype != np.float32:
        raise TypeError("guard works on float32 output")
    c = GUARD_CEILING
    if x32.size == 0 or float(np.max(np.abs(x32))) <= float(c):
        return x32
    return np.clip(x32, -c, c)


def process(
    x: np.ndarray,
    params: ChainParams,
    fs: int,
    *,
    precision: str = "float64",
    oversample: int = OVERSAMPLE,
    apply_guard: bool = True,
) -> np.ndarray:
    """Run the chain on float32 audio shaped (frames,) or (frames, channels). Returns float32.

    precision="float64" (the reference, used for goldens) computes every stage in float64 and
    rounds to float32 once before the guard. "float32" computes every stage in float32 with
    float32-rounded coefficients. "float32_f64biquads" is float32 everywhere except the biquads,
    which keep float64 coefficients and state (samples are rounded to float32 between stages).
    The two float32 modes exist only to measure what a float32 port can reach.
    """
    x = np.asarray(x)
    if x.dtype != np.float32:
        raise TypeError("input must be float32")
    if not np.all(np.isfinite(x)):
        raise ValueError("input contains NaN or Inf")
    if params.bypass:
        return x.copy()
    if precision not in PRECISIONS:
        raise ValueError(f"precision must be one of {PRECISIONS}")
    dt = np.float64 if precision == "float64" else np.float32
    bq_dt = np.float32 if precision == "float32" else np.float64
    y = x.astype(dt)
    if params.input_gain_db != 0.0:
        y = y * dt(10.0 ** (params.input_gain_db / 20.0))
    for bq in biquads(params, fs):
        y = signal.lfilter(np.array(bq.b, dtype=bq_dt), np.array(bq.a, dtype=bq_dt), y.astype(bq_dt), axis=0)
        y = y.astype(dt)
    if params.drive != 0.0:
        if y.ndim == 1:
            y = soft_clip_oversampled(y, params.drive, oversample)
        else:
            y = np.stack(
                [soft_clip_oversampled(np.ascontiguousarray(y[:, c]), params.drive, oversample)
                 for c in range(y.shape[1])],
                axis=1,
            )
    out = np.ascontiguousarray(y.astype(np.float32))
    return guard(out) if apply_guard else out
