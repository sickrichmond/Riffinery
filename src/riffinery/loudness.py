"""A5 Step 1: ITU-R BS.1770-4 integrated loudness and the A/B level match.

K-weighting is derived for any sample rate from the analog prototype parameters used by
libebur128 (MIT); at 48 kHz they reproduce the coefficients published in BS.1770-4 Annex 1
(checked in tests/test_loudness.py). Gating: 400 ms blocks, 75 % overlap, absolute gate
-70 LKFS, relative gate -10 LU. Channel weights are 1.0 (mono or stereo L/R only).
"""
from __future__ import annotations

import math
from dataclasses import asdict, dataclass

import numpy as np
from scipy import signal

BLOCK_S = 0.4
HOP_S = 0.1
ABS_GATE_LKFS = -70.0
REL_GATE_LU = -10.0
CLAMP_DB = 24.0


def k_weighting_sos(fs: int) -> np.ndarray:
    """Second-order sections [pre-filter shelf, RLB high-pass] for sample rate ``fs``."""
    f0, g_db, q = 1681.974450955533, 3.999843853973347, 0.7071752369554196
    k = math.tan(math.pi * f0 / fs)
    vh = 10.0 ** (g_db / 20.0)
    vb = vh ** 0.4996667741545416
    a0 = 1.0 + k / q + k * k
    shelf = [(vh + vb * k / q + k * k) / a0, 2.0 * (k * k - vh) / a0, (vh - vb * k / q + k * k) / a0,
             1.0, 2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0]
    f0, q = 38.13547087602444, 0.5003270373238773
    k = math.tan(math.pi * f0 / fs)
    a0 = 1.0 + k / q + k * k
    hp = [1.0, -2.0, 1.0, 1.0, 2.0 * (k * k - 1.0) / a0, (1.0 - k / q + k * k) / a0]
    return np.array([shelf, hp], dtype=np.float64)


def _as_frames(x: np.ndarray) -> np.ndarray:
    x = np.asarray(x, dtype=np.float64)
    if x.ndim == 1:
        x = x[:, None]
    if x.ndim != 2 or x.shape[1] not in (1, 2):
        raise ValueError("audio must be shaped (frames,) or (frames, 1|2)")
    if not np.all(np.isfinite(x)):
        raise ValueError("audio contains NaN or Inf")
    return x


def block_powers(x: np.ndarray, fs: int) -> tuple[np.ndarray, bool]:
    """Channel-summed K-weighted mean square per gating block.

    Returns ``(powers, short)``. A take shorter than one 400 ms block is measured as a single
    block spanning the whole take (``short=True``); an empty take gives no blocks.
    """
    x = _as_frames(x)
    n = x.shape[0]
    if n == 0:
        return np.zeros(0), True
    z = (signal.sosfilt(k_weighting_sos(fs), x, axis=0) ** 2).sum(axis=1)
    blk = int(round(BLOCK_S * fs))
    hop = int(round(HOP_S * fs))
    if n < blk:
        return np.array([z.mean()]), True
    c = np.concatenate([[0.0], np.cumsum(z)])
    starts = np.arange(0, n - blk + 1, hop)
    return (c[starts + blk] - c[starts]) / blk, False


def _lkfs(p: np.ndarray | float) -> np.ndarray | float:
    with np.errstate(divide="ignore"):
        return -0.691 + 10.0 * np.log10(p)


def integrated_from_powers(p: np.ndarray) -> float | None:
    """Gated integrated loudness in LUFS, or None when every block is below the absolute gate."""
    if p.size == 0:
        return None
    p = p[_lkfs(p) > ABS_GATE_LKFS]
    if p.size == 0:
        return None
    rel = _lkfs(p.mean()) + REL_GATE_LU
    p = p[_lkfs(p) > rel]
    return float(_lkfs(p.mean()))


def integrated_loudness(x: np.ndarray, fs: int) -> float | None:
    return integrated_from_powers(block_powers(x, fs)[0])


@dataclass(frozen=True)
class Match:
    dry_lufs: float | None
    processed_lufs: float | None
    raw_gain_db: float | None
    gain_db: float
    status: str  # "ok", "clamped", "silent"; "+short" appended when a take is < 400 ms

    def to_dict(self) -> dict:
        return asdict(self)


def match_gain_db(dry: np.ndarray, processed: np.ndarray, fs: int, clamp_db: float = CLAMP_DB) -> Match:
    """Gain in dB to apply to ``processed`` so its integrated loudness equals ``dry``'s.

    Silent or near-silent (all blocks below -70 LKFS) on either side gives 0 dB, status "silent".
    The gain is clamped to +/- ``clamp_db``.
    """
    pd, sd = block_powers(dry, fs)
    pp, sp = block_powers(processed, fs)
    ld, lp = integrated_from_powers(pd), integrated_from_powers(pp)
    short = "+short" if (sd or sp) else ""
    if ld is None or lp is None:
        return Match(ld, lp, None, 0.0, "silent" + short)
    raw = ld - lp
    g = min(max(raw, -clamp_db), clamp_db)
    return Match(ld, lp, raw, g, ("clamped" if g != raw else "ok") + short)


def ab_gains(gain_db: float) -> tuple[float, float]:
    """Split a match gain into (dry_gain_db, toned_gain_db) so that nothing is ever boosted.

    A louder toned side is turned down; a quieter toned side leaves it alone and turns the dry
    down instead. Both values are <= 0, so neither side can exceed its own peak, and the toned
    side stays at or below the -1 dBFS guard.
    """
    return (0.0, gain_db) if gain_db <= 0.0 else (-gain_db, 0.0)


INPUT_REF_LUFS = -18.0  # T1 input reference level for the whole chain


def input_reference_gain_db(x, fs: int) -> float:
    """Fixed gain (dB) that brings a whole take to INPUT_REF_LUFS before the chain (T1).

    Measured once on the whole take with BS.1770-4 integrated loudness and applied as a constant,
    so the drive knob means the same thing on quiet and loud takes. Clamped to +-CLAMP_DB; a take
    with no gated blocks (silence, integrated_loudness None) gets 0 dB. This replaces per-phrase peak normalisation.

    A mono take, shaped (frames,) or (frames, 1), is measured as dual-mono: the channel is
    counted twice, exactly as the same audio stored as identical L/R stereo (A5 Step 3 decision).
    Without this a mono phone take measures 3.01 dB quieter and is levelled 3.01 dB hotter than
    the stereo reference the T1d drive curve was approved on (+19.90 vs +16.89 dB on the
    AcousticTwang phrase). Only this reference gain changes; the A/B match still compares like
    with like and is unaffected.
    """
    f = _as_frames(x)
    if f.shape[1] == 1:
        f = np.concatenate([f, f], axis=1)
    lufs = integrated_loudness(f, fs)
    if lufs is None or not math.isfinite(lufs):
        return 0.0
    return float(max(-CLAMP_DB, min(CLAMP_DB, INPUT_REF_LUFS - lufs)))
