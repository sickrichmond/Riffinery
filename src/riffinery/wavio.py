"""WAV file input/output helpers.

Only 16-bit PCM, 24-bit PCM and 32-bit float WAV files with one or two
channels are supported.  Samples are read as ``float32`` without any
resampling or normalisation, so the libsndfile float conversion applies:
int16 input becomes ``int / 32768`` and int24 becomes ``int / 8388608``
exactly, while float32 input is read unchanged.
"""

from __future__ import annotations

import os
import struct
from pathlib import Path

import numpy as np
import soundfile as sf

_ALLOWED_SUBTYPES = frozenset({"PCM_16", "PCM_24", "FLOAT"})
_ALLOWED_FORMATS = frozenset({"WAV", "WAVEX"})


class WavError(ValueError):
    """Raised when a WAV file cannot be read or written as requested."""


def read_wav(path: str | os.PathLike[str]) -> tuple[np.ndarray, int, str]:
    """Read a supported WAV file as ``(frames, channels)`` float32 data."""
    info = sf.info(path)
    if info.format not in _ALLOWED_FORMATS:
        raise WavError(
            f"unsupported audio format {info.format!r}; only WAV files are accepted"
        )
    if info.subtype not in _ALLOWED_SUBTYPES:
        allowed = ", ".join(sorted(_ALLOWED_SUBTYPES))
        raise WavError(
            f"unsupported WAV subtype {info.subtype!r}; allowed subtypes: {allowed}"
        )
    if info.channels not in (1, 2):
        raise WavError(
            f"unsupported channel count {info.channels}; only 1 or 2 channels are allowed"
        )

    data, samplerate = sf.read(path, dtype="float32", always_2d=True)
    if not np.isfinite(data).all():
        raise WavError(f"WAV file {path!s} contains NaN or infinite samples")
    return data, samplerate, info.subtype


def _same_file(path: str | os.PathLike[str], other: str | os.PathLike[str]) -> bool:
    if Path(path).resolve() == Path(other).resolve():
        return True
    if os.path.exists(path) and os.path.exists(other):
        try:
            return os.path.samefile(path, other)
        except OSError:
            return False
    return False


def check_output_path(
    path: str | os.PathLike[str],
    input_path: str | os.PathLike[str] | None = None,
    force: bool = False,
) -> None:
    """Refuse to write over the input or an existing file without force."""
    if input_path is not None and _same_file(path, input_path):
        raise WavError("refusing to overwrite the input file")

    if Path(path).exists() and not force:
        raise WavError(f"output file {path!s} already exists; use --force to overwrite it")


def write_wav(
    path: str | os.PathLike[str],
    data: np.ndarray,
    samplerate: int,
    *,
    input_path: str | os.PathLike[str] | None = None,
    force: bool = False,
) -> None:
    """Write float32 WAV data, refusing to overwrite the input or without force."""
    array = np.asarray(data)
    if array.dtype != np.float32 or array.ndim != 2:
        raise WavError("data must be a 2-D float32 array of shape (frames, channels)")
    if array.shape[1] not in (1, 2):
        raise WavError(
            f"unsupported channel count {array.shape[1]}; only 1 or 2 channels are allowed"
        )
    if not np.isfinite(array).all():
        raise WavError("data contains NaN or infinite samples")

    check_output_path(path, input_path, force)

    Path(path).write_bytes(float_wav_bytes(array, samplerate))


def float_wav_bytes(data: np.ndarray, samplerate: int) -> bytes:
    """Deterministic 32-bit float WAV: RIFF + fmt (format 3) + fact + data, little-endian.

    Written by hand instead of libsndfile because libsndfile adds a PEAK chunk with a
    wall-clock timestamp, which makes the bytes differ between runs.
    """
    frames, channels = data.shape
    payload = np.ascontiguousarray(data, dtype="<f4").tobytes()
    block = 4 * channels
    fmt = struct.pack("<HHIIHH", 3, channels, samplerate, samplerate * block, block, 32)
    chunks = (
        b"fmt " + struct.pack("<I", len(fmt)) + fmt
        + b"fact" + struct.pack("<II", 4, frames)
        + b"data" + struct.pack("<I", len(payload)) + payload
    )
    return b"RIFF" + struct.pack("<I", 4 + len(chunks)) + b"WAVE" + chunks
