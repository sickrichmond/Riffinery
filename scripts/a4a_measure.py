#!/usr/bin/env python3
"""Print the A4a measured numbers (aliasing per oversampling factor, drive peaks).

Usage:  python scripts/a4a_measure.py [WAV ...]
For each WAV given, also prints sample peak / RMS in dBFS and how many samples sit at the guard
ceiling. Synthetic signals only unless you pass files.
"""
from __future__ import annotations

import sys

import numpy as np

from riffinery import dsp
from riffinery.measure import aliasing_db, peak_rms_dbfs
from riffinery.params import ChainParams
from riffinery.wavio import read_wav


def main(argv: list[str]) -> int:
    print("D: 5 kHz sine, amp 0.5, 48 kHz, drive 10, drive stage only (no guard)")
    for f in (1, 2, 4, 8, 16):
        r = aliasing_db(f)
        print(f"  factor {f:2d}: worst non-harmonic {r['worst_alias_dbc']:8.2f} dBc at {r['worst_alias_hz']} Hz,"
              f" fundamental {r['fundamental_dbfs']:.2f} dBFS")
    fs = 48000
    t = np.arange(3 * fs) / fs
    x = (0.5 * np.sin(2 * np.pi * 5000 * t)).astype(np.float32)
    for guard in (False, True):
        y = dsp.process(x, ChainParams(drive=10.0), fs, apply_guard=guard)[fs:2 * fs].astype(np.float64)
        spec = np.abs(np.fft.rfft(y))
        mask = np.ones_like(spec, bool); mask[0] = False; mask[np.arange(5000, spec.size, 5000)] = False
        i = int(np.argmax(np.where(mask, spec, 0)))
        print(f"  full chain drive=10 guard={guard}: worst non-harmonic {20*np.log10(spec[i]/spec[5000]):.2f} dBc"
              f" at {i} Hz, peak {np.max(np.abs(y)):.4f}")
    for f0 in (100.0, 1000.0, 5000.0, 10000.0):
        s = (0.5 * np.sin(2 * np.pi * f0 * t)).astype(np.float32)
        y = dsp.process(s, ChainParams(drive=10.0), fs, apply_guard=False)
        print(f"  steady {f0:.0f} Hz sine 0.5 at drive 10, no guard: peak {np.max(np.abs(y)):.4f}")
    for path in argv[1:]:
        d, sr, sub = read_wav(path)
        pk, rms = peak_rms_dbfs(d)
        at_c = int(np.sum(np.abs(d) == dsp.GUARD_CEILING))
        print(f"{path}: {sr} Hz {sub} {d.shape[0]} frames x {d.shape[1]} ch; peak {pk:.2f} dBFS, RMS {rms:.2f} dBFS;"
              f" samples at guard ceiling {at_c} ({100*at_c/d.size:.2f}%)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
