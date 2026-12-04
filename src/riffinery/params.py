"""Validated effect-chain parameters.

Numeric values are never clamped: out-of-range input raises :class:`ParamError`.
"""

from __future__ import annotations

import json
import math
import os
from dataclasses import asdict, dataclass, fields

RANGES: dict[str, tuple[float, float]] = {
    "input_gain_db": (-12.0, 12.0),
    "hpf_hz": (0.0, 200.0),
    "eq_low_db": (-12.0, 12.0),
    "eq_mid_db": (-12.0, 12.0),
    "eq_high_db": (-12.0, 12.0),
    "drive": (0.0, 10.0),
}


class ParamError(ValueError):
    """Raised when chain parameters are invalid."""


def _check_number(name: str, value: object, lo: float, hi: float) -> float:
    allowed = f"{lo}..{hi}"
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ParamError(
            f"{name}={value!r} must be a number (int or float) in range {allowed}"
        )
    if not math.isfinite(value):
        raise ParamError(f"{name}={value!r} must be finite, allowed range {allowed}")
    if not lo <= value <= hi:
        raise ParamError(f"{name}={value!r} is outside the allowed range {allowed}")
    return float(value)


@dataclass(frozen=True)
class ChainParams:
    bypass: bool = False
    input_gain_db: float = 0.0
    hpf_hz: float = 0.0
    eq_low_db: float = 0.0
    eq_mid_db: float = 0.0
    eq_high_db: float = 0.0
    pickup: bool = False
    drive: float = 0.0
    cab: bool = False

    def __post_init__(self) -> None:
        for flag in ("bypass", "pickup", "cab"):
            if not isinstance(getattr(self, flag), bool):
                raise ParamError(
                    f"{flag}={getattr(self, flag)!r} must be a bool (True or False)"
                )
        for name, (lo, hi) in RANGES.items():
            value = _check_number(name, getattr(self, name), lo, hi)
            if name == "hpf_hz" and 0 < value < 20:
                raise ParamError(
                    f"hpf_hz={value!r} is outside the allowed range 0 or 20..200"
                )
            object.__setattr__(self, name, value)

    @classmethod
    def from_dict(cls, d: dict) -> ChainParams:
        if not isinstance(d, dict):
            raise ParamError(f"parameters must be a dict, got {type(d).__name__}")
        known = {field.name for field in fields(cls)}
        unknown = set(d) - known
        if unknown:
            raise ParamError(
                "unknown parameter(s): " + ", ".join(sorted(map(str, unknown)))
            )
        return cls(**d)

    def to_dict(self) -> dict:
        return asdict(self)


def load_params_json(path: str | os.PathLike[str]) -> ChainParams:
    try:
        with open(path, encoding="utf-8") as handle:
            data = json.load(handle)
    except json.JSONDecodeError as exc:
        raise ParamError(f"invalid JSON in {path!s}: {exc}") from exc
    return ChainParams.from_dict(data)


BYPASS = ChainParams(bypass=True)
PRESETS = {"bypass": BYPASS}


# Starter preset (T1d): no low cut, flat EQ, filters off, so at drive 0 the chain output is
# bit-identical to the input (exact identity of every neutral module). Riccardo: "drive 0 should
# sound like dry". Earlier starter (a5): hpf_hz=80, eq_mid_db=+1, eq_high_db=-1.
STARTER_PRESET: dict = dict(bypass=False, input_gain_db=0.0, hpf_hz=0.0, eq_low_db=0.0, eq_mid_db=0.0,
                            eq_high_db=0.0, pickup=False, drive=3.0, cab=False)
