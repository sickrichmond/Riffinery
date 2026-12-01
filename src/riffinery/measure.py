"""Measurement helpers used by the A4a tests and scripts/a4a_measure.py (no DSP here)."""
from __future__ import annotations

import math

import numpy as np

from . import dsp


def dbfs(v: float) -> float:
    return 20.0 * math.log10(v) if v > 0 else float("-inf")


def peak_rms_dbfs(x: np.ndarray) -> tuple[float, float]:
    """Sample peak and RMS (all channels pooled) in dBFS."""
    x = np.asarray(x, dtype=np.float64)
    return dbfs(float(np.max(np.abs(x)))), dbfs(float(np.sqrt(np.mean(x * x))))


def aliasing_db(factor: int, *, fs: int = 48000, f0: float = 5000.0, amp: float = 0.5,
                drive: float = 10.0) -> dict:
    """Strongest non-harmonic component vs the fundamental for the drive stage alone.

    3 s sine, analyse the middle 1 s (fs samples, rectangular window: f0 and all its harmonics
    fall exactly on bins, so leakage is zero). Harmonic bins (multiples of f0 below Nyquist)
    and DC are excluded; everything else counts as aliasing/non-harmonic.
    """
    t = np.arange(3 * fs, dtype=np.float64) / fs
    x = (amp * np.sin(2.0 * np.pi * f0 * t)).astype(np.float32)
    y = dsp.soft_clip_oversampled(x.astype(np.float64), drive, factor)[fs: 2 * fs]
    spec = np.abs(np.fft.rfft(y)) / (fs / 2)  # bin spacing 1 Hz
    k0 = int(round(f0))
    fund = spec[k0]
    mask = np.ones_like(spec, dtype=bool)
    mask[0] = False
    mask[np.arange(k0, spec.size, k0)] = False
    i = int(np.argmax(np.where(mask, spec, 0.0)))
    h3 = spec[3 * k0] if 3 * k0 < spec.size else 0.0
    return {
        "factor": factor,
        "fundamental_dbfs": dbfs(float(fund)),
        "worst_alias_hz": i,
        "worst_alias_dbc": dbfs(float(spec[i])) - dbfs(float(fund)),
        "h3_dbc": dbfs(float(h3)) - dbfs(float(fund)),
    }
