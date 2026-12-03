"""A5 Step 2b: running A/B level match that follows knob changes live.

Streaming, causal, block-wise. Every 100 ms sub-block it measures the K-weighted
(BS.1770-4, from ``loudness``) power of the aligned dry and toned streams and updates a target
match gain (dB to apply to toned so it is as loud as dry):

* ``running`` mode: ratio of exponentially weighted dry and toned sub-block powers. After a knob
  change the weights restart as a growing window (weight 1/n) until it reaches the exponential
  weight a = 1 - exp(-HOP_S / TAU_S) (TAU_S = 1 s, so after 10 blocks), so the first estimate
  comes 100 ms after the change. Only sub-blocks where both sides are above -70 LKFS update it.
  Because both powers come from the same blocks, the player's dynamics largely cancel.
* ``integrated`` mode: once SETTLE_S (3 s) of measurable audio (sub-blocks where both sides are
  above -70 LKFS) has been collected since the last change, the target
  is the Step 1 gated integrated match (400 ms blocks built from four 100 ms sub-blocks, -70 LKFS
  absolute and -10 LU relative gates) over everything since the change. With no change at all this
  equals ``loudness.match_gain_db`` on the same audio until it locks.
* ``hold``: no measurable block since the change; the previous target is kept.
* ``silent``: nothing measurable yet at all; target 0 dB.

The target is clamped to +/- CLAMP_DB and split with the Step 1 never-boost rule
(dry = min(0, -g), toned = min(0, g)). Each side's applied gain glides linearly in dB to its new
target over RAMP_S (100 ms), i.e. during the sub-block after the one that was measured.

Lock and tag rule (Step 2b fix): once the last LOCK_WINDOW_S (2 s) of measured targets since the
change (running or integrated sub-blocks only) span at most LOCK_P2P_DB (0.5 dB) peak to peak, the
target locks at that value (mode ``locked``) and stays fixed until ``notify_change()``. ``tag`` is lit
exactly on locked sub-blocks, starting with the one where the lock happens.

``notify_change()`` is called when any chain parameter changes; it discards the partial
sub-block, restarts sub-block alignment at that sample and clears the since-change history.

Subnormal rule (A4c): K-weighting filter states with |v| < 1e-60 are set to 0. Here that is done
after each processed piece (at most one sub-block); the Kotlin port may do it per sample. The
difference is below 1e-60 in state and has no effect on the reported gains.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np
from scipy import signal

from .loudness import ABS_GATE_LKFS, CLAMP_DB, _as_frames, integrated_from_powers, k_weighting_sos

HOP_S = 0.1
TAU_S = 1.0
SETTLE_S = 3.0
RAMP_S = 0.1
SMOOTH_S = 0.3  # one-pole smoothing of the running-mode target
LOCK_WINDOW_S = 2.0  # stability window for the lock
LOCK_P2P_DB = 0.5  # max peak-to-peak of the target over the window to lock
SUBS_PER_BLOCK = 4  # 400 ms gating block = 4 x 100 ms sub-blocks
MAX_SUBS = 3000  # since-change history kept for the integrated measurement (300 s)
TINY = 1e-60


def _lkfs(p: float) -> float:
    return -0.691 + 10.0 * math.log10(p) if p > 0.0 else -math.inf


@dataclass(frozen=True)
class BlockLog:
    end_sample: int  # absolute sample index (exclusive) where this sub-block ended
    dry_power: float
    toned_power: float
    mode: str  # running | integrated | hold | silent
    target_db: float  # clamped match gain to apply to toned (toned_db - dry_db after the split)
    tag: bool


class RunningMatch:
    def __init__(self, fs: int, channels: int, *, tau_s: float = TAU_S, settle_s: float = SETTLE_S,
                 ramp_s: float = RAMP_S, clamp_db: float = CLAMP_DB,
                 smooth_s: float = SMOOTH_S):
        if channels not in (1, 2):
            raise ValueError("channels must be 1 or 2")
        self.fs, self.channels, self.clamp_db = fs, channels, clamp_db
        self.hop = int(round(HOP_S * fs))
        self.alpha = 1.0 - math.exp(-HOP_S / tau_s)
        self.beta = 1.0 - math.exp(-HOP_S / smooth_s) if smooth_s > 0 else 1.0
        self.settle_subs = int(round(settle_s / HOP_S))
        self.lock_subs = int(round(LOCK_WINDOW_S / HOP_S))
        self.ramp = max(1, int(round(ramp_s * fs)))
        self.sos = k_weighting_sos(fs)
        self.zd = np.zeros((self.sos.shape[0], 2, channels))
        self.zt = np.zeros_like(self.zd)
        self.pos = 0
        self.target_db = 0.0
        self.mode = "silent"
        self.ever_measured = False
        self.cur = np.zeros(2)  # applied dB: [dry, toned]
        self.step = np.zeros(2)  # dB per sample during the glide
        self.left = 0  # glide samples left
        self.log: list[BlockLog] = []
        self._reset_since_change()

    def _reset_since_change(self) -> None:
        self.acc_d = self.acc_t = 0.0
        self.acc_n = 0
        self.pd: list[float] = []
        self.pt: list[float] = []
        self.sd = self.st = 0.0
        self.n_gated = 0
        self.hist: list[float] = []  # measured targets since the change (running/integrated only)
        self.locked = False

    def notify_change(self) -> None:
        self._reset_since_change()

    def _gains(self, m: int) -> np.ndarray:
        """Applied dB for the next m samples, shape (m, 2), advancing the glide."""
        out = np.empty((m, 2))
        k = min(m, self.left)
        if k:
            out[:k] = self.cur + self.step * np.arange(1, k + 1)[:, None]
            self.cur = out[k - 1].copy()
            self.left -= k
            if self.left == 0:
                self.cur = self.goal.copy()
                out[k - 1] = self.cur
        out[k:] = self.cur
        return out

    def push(self, dry: np.ndarray, toned: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Feed aligned dry and toned frames; returns per-frame (dry_db, toned_db) to apply."""
        d, t = _as_frames(dry), _as_frames(toned)
        if d.shape != t.shape or d.shape[1] != self.channels:
            raise ValueError("dry and toned must have the same shape and channel count")
        n = d.shape[0]
        gains = np.empty((n, 2))
        i = 0
        while i < n:
            m = min(n - i, self.hop - self.acc_n)
            yd, self.zd = signal.sosfilt(self.sos, d[i:i + m], axis=0, zi=self.zd)
            yt, self.zt = signal.sosfilt(self.sos, t[i:i + m], axis=0, zi=self.zt)
            self.zd[np.abs(self.zd) < TINY] = 0.0
            self.zt[np.abs(self.zt) < TINY] = 0.0
            self.acc_d += float(np.sum(yd * yd))
            self.acc_t += float(np.sum(yt * yt))
            self.acc_n += m
            gains[i:i + m] = self._gains(m)
            i += m
            self.pos += m
            if self.acc_n == self.hop:
                self._finish_sub(self.acc_d / self.hop, self.acc_t / self.hop)
                self.acc_d = self.acc_t = 0.0
                self.acc_n = 0
        return gains[:, 0], gains[:, 1]

    def _integrated(self) -> float | None:
        pd, pt = np.asarray(self.pd), np.asarray(self.pt)
        nb = pd.size - SUBS_PER_BLOCK + 1
        if nb < 1:
            return None
        k = np.ones(SUBS_PER_BLOCK) / SUBS_PER_BLOCK
        ld = integrated_from_powers(np.convolve(pd, k, mode="valid"))
        lt = integrated_from_powers(np.convolve(pt, k, mode="valid"))
        return None if ld is None or lt is None else ld - lt

    def _finish_sub(self, pd: float, pt: float) -> None:
        self.pd.append(pd)
        self.pt.append(pt)
        if len(self.pd) > MAX_SUBS:
            del self.pd[0], self.pt[0]
        if _lkfs(pd) > ABS_GATE_LKFS and _lkfs(pt) > ABS_GATE_LKFS:
            self.n_gated += 1
            w = max(1.0 / self.n_gated, self.alpha)
            self.sd += w * (pd - self.sd)
            self.st += w * (pt - self.st)
        if self.locked:
            self._emit(pd, pt, "locked", self.target_db, True)
            return
        g = None
        mode = "running"
        if self.n_gated >= self.settle_subs:
            g = self._integrated()
            mode = "integrated"
        if g is None and self.n_gated > 0:
            raw = 10.0 * math.log10(self.sd / self.st)
            g, mode = self.target_db + self.beta * (raw - self.target_db), "running"
        if g is None:
            mode = "hold" if self.ever_measured else "silent"
            g = self.target_db
        else:
            self.ever_measured = True
        g = min(max(g, -self.clamp_db), self.clamp_db)
        tag = False
        if mode in ("running", "integrated"):
            self.hist.append(g)
            w = self.hist[-self.lock_subs:]
            if len(w) == self.lock_subs and max(w) - min(w) <= LOCK_P2P_DB:
                self.locked, mode, tag = True, "locked", True
        self._emit(pd, pt, mode, g, tag)

    def _emit(self, pd: float, pt: float, mode: str, g: float, tag: bool) -> None:
        self.target_db, self.mode = g, mode
        self.goal = np.array([min(0.0, -g), min(0.0, g)])
        self.step = (self.goal - self.cur) / self.ramp
        self.left = self.ramp
        self.log.append(BlockLog(self.pos, pd, pt, mode, g, tag))


def run(dry: np.ndarray, toned: np.ndarray, fs: int, changes: tuple[int, ...] = (), chunk: int = 480,
        **kw) -> tuple[RunningMatch, np.ndarray, np.ndarray]:
    """Offline driver: stream whole signals in ``chunk``-frame callbacks, calling notify_change at
    each sample index in ``changes``. Returns (matcher, dry_db, toned_db) per frame."""
    d, t = _as_frames(dry), _as_frames(toned)
    rm = RunningMatch(fs, d.shape[1], **kw)
    cuts = sorted(set([0, d.shape[0], *[c for c in changes if 0 < c < d.shape[0]]]))
    gd, gt = [], []
    for a, b in zip(cuts[:-1], cuts[1:]):
        if a in changes:
            rm.notify_change()
        for s in range(a, b, chunk):
            e = min(b, s + chunk)
            x, y = rm.push(d[s:e], t[s:e])
            gd.append(x)
            gt.append(y)
    return rm, np.concatenate(gd) if gd else np.zeros(0), np.concatenate(gt) if gt else np.zeros(0)
