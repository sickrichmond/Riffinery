import json
import subprocess
import sys

import numpy as np
import pytest
import soundfile as sf

from riffinery.cli import main
from riffinery.params import (
    RANGES,
    ChainParams,
    ParamError,
    load_params_json,
)
from riffinery.wavio import WavError, read_wav, write_wav


def _random_audio(frames=1000, channels=2, seed=1234):
    rng = np.random.default_rng(seed)
    data = rng.standard_normal((frames, channels)).astype(np.float32)
    return (data * np.float32(0.9)).astype(np.float32)


def _write_random_wav(path, frames=2000, channels=2, samplerate=48000):
    data = _random_audio(frames, channels)
    write_wav(path, data, samplerate)
    return data


def _same_bits(a, b):
    return np.array_equal(a.view(np.uint32), b.view(np.uint32))


def test_params_defaults_are_valid():
    p = ChainParams()
    assert p.bypass is False
    for name in RANGES:
        assert isinstance(getattr(p, name), float)


def test_params_accept_each_range_bound():
    for name, (lo, hi) in RANGES.items():
        low = ChainParams(**{name: lo})
        high = ChainParams(**{name: hi})
        assert getattr(low, name) == float(lo)
        assert getattr(high, name) == float(hi)


def test_params_reject_out_of_range_without_clamping():
    for name, (lo, hi) in RANGES.items():
        for value in (lo - 0.001, hi + 0.001):
            with pytest.raises(ParamError) as exc:
                ChainParams(**{name: value})
            assert name in str(exc.value)


def test_params_hpf_low_band_rejected_and_allowed_values():
    with pytest.raises(ParamError):
        ChainParams(hpf_hz=10.0)
    for value in (0.0, 20.0, 200.0):
        assert ChainParams(hpf_hz=value).hpf_hz == value


def test_params_reject_bool_for_numeric_fields():
    for name in RANGES:
        with pytest.raises(ParamError):
            ChainParams(**{name: True})


def test_params_reject_string_nan_and_inf():
    with pytest.raises(ParamError):
        ChainParams(drive="1")
    with pytest.raises(ParamError):
        ChainParams(drive=float("nan"))
    with pytest.raises(ParamError):
        ChainParams(drive=float("inf"))


def test_params_reject_non_bool_bypass():
    with pytest.raises(ParamError):
        ChainParams(bypass=1)


def test_params_from_dict_unknown_key_is_named():
    with pytest.raises(ParamError) as exc:
        ChainParams.from_dict({"drive": 1.0, "bogus_key": 2})
    assert "bogus_key" in str(exc.value)


def test_params_dict_roundtrip():
    p = ChainParams(input_gain_db=3.5, hpf_hz=80.0, eq_low_db=-2.0, drive=4.0)
    assert ChainParams.from_dict(p.to_dict()) == p


def test_params_load_invalid_json(tmp_path):
    path = tmp_path / "bad.json"
    path.write_text("{this is not json", encoding="utf-8")
    with pytest.raises(ParamError):
        load_params_json(path)


def test_wavio_float_roundtrip_is_bit_identical(tmp_path):
    for channels in (1, 2):
        data = _random_audio(frames=1000, channels=channels)
        path = tmp_path / f"float_{channels}ch.wav"
        write_wav(path, data, 48000)
        got, samplerate, subtype = read_wav(path)
        assert got.shape == data.shape
        assert _same_bits(got, data)
        assert samplerate == 48000
        assert subtype == "FLOAT"
        assert sf.info(path).subtype == "FLOAT"


def test_wavio_output_bytes_are_deterministic(tmp_path):
    data = _random_audio(frames=777, channels=2)
    first = tmp_path / "first.wav"
    second = tmp_path / "second.wav"
    write_wav(first, data, 48000)
    write_wav(second, data, 48000)
    assert first.read_bytes() == second.read_bytes()


def test_wavio_int16_conversion(tmp_path):
    ints = np.array([-32768, -1, 0, 1, 12345, 32767], dtype=np.int16)
    path = tmp_path / "int16.wav"
    sf.write(path, ints, 48000, subtype="PCM_16")
    data, samplerate, subtype = read_wav(path)
    expected = (ints.astype(np.float64) / 32768.0).astype(np.float32)
    assert samplerate == 48000
    assert subtype == "PCM_16"
    assert data.shape == (len(ints), 1)
    assert np.array_equal(data.ravel(), expected)


def test_wavio_pcm24_conversion(tmp_path):
    ints = np.array(
        [-8388608, -1, 0, 1, 1234567, 8388607], dtype=np.int32
    )
    path = tmp_path / "pcm24.wav"
    sf.write(path, ints * 256, 48000, subtype="PCM_24")
    data, samplerate, subtype = read_wav(path)
    expected = (ints.astype(np.float64) / 8388608.0).astype(np.float32)
    assert samplerate == 48000
    assert subtype == "PCM_24"
    assert data.shape == (len(ints), 1)
    assert np.array_equal(data.ravel(), expected)


def test_wavio_rejects_float_with_nan(tmp_path):
    data = np.zeros((100, 1), dtype=np.float32)
    data[10, 0] = np.nan
    path = tmp_path / "nan.wav"
    sf.write(path, data, 48000, subtype="FLOAT")
    with pytest.raises(WavError):
        read_wav(path)


def test_wavio_rejects_pcm_u8(tmp_path):
    path = tmp_path / "u8.wav"
    sf.write(path, np.zeros(100, dtype=np.float32), 48000, subtype="PCM_U8")
    with pytest.raises(WavError):
        read_wav(path)


def test_wavio_rejects_three_channels(tmp_path):
    path = tmp_path / "three.wav"
    sf.write(path, np.zeros((100, 3), dtype=np.float32), 48000, subtype="FLOAT")
    with pytest.raises(WavError):
        read_wav(path)


def test_wavio_refuses_existing_output_without_force(tmp_path):
    path = tmp_path / "out.wav"
    data = _random_audio(frames=100, channels=1)
    write_wav(path, data, 48000)
    with pytest.raises(WavError, match="--force"):
        write_wav(path, data, 48000)
    write_wav(path, data, 48000, force=True)
    assert path.exists()


def test_wavio_refuses_output_equal_to_input(tmp_path):
    data = _random_audio(frames=100, channels=1)
    input_path = tmp_path / "in.wav"
    write_wav(input_path, data, 48000)
    with pytest.raises(WavError):
        write_wav(input_path, data, 48000, input_path=input_path)

    (tmp_path / "x").mkdir()
    spelled = tmp_path / "x" / ".." / "in.wav"
    with pytest.raises(WavError):
        write_wav(spelled, data, 48000, input_path=input_path)


def test_cli_bypass_render_and_force(tmp_path):
    input_path = tmp_path / "in.wav"
    output_path = tmp_path / "out.wav"
    data = _write_random_wav(input_path, frames=2000, channels=2)

    args = [
        "render",
        str(input_path),
        "--preset",
        "bypass",
        "--output",
        str(output_path),
    ]
    assert main(args) == 0
    out, samplerate, subtype = read_wav(output_path)
    assert samplerate == 48000
    assert subtype == "FLOAT"
    assert _same_bits(out, data)

    before_bytes = output_path.read_bytes()
    before_mtime = output_path.stat().st_mtime_ns
    assert main(args) == 2
    assert output_path.read_bytes() == before_bytes
    assert output_path.stat().st_mtime_ns == before_mtime

    assert main(args + ["--force"]) == 0

    input_bytes = input_path.read_bytes()
    same_path_args = [
        "render",
        str(input_path),
        "--preset",
        "bypass",
        "--output",
        str(input_path),
    ]
    assert main(same_path_args) == 2
    assert input_path.read_bytes() == input_bytes


def test_cli_params_error_and_success(tmp_path, capsys):
    input_path = tmp_path / "in.wav"
    _write_random_wav(input_path, frames=1500, channels=1)

    bad = tmp_path / "bad.json"
    bad.write_text(json.dumps({"drive": 11}), encoding="utf-8")
    bad_output = tmp_path / "bad_out.wav"
    assert (
        main(
            [
                "render",
                str(input_path),
                "--params",
                str(bad),
                "--output",
                str(bad_output),
            ]
        )
        == 2
    )
    assert "drive" in capsys.readouterr().err
    assert not bad_output.exists()

    good = tmp_path / "good.json"
    good.write_text(
        json.dumps({"drive": 4, "hpf_hz": 80}), encoding="utf-8"
    )
    good_output = tmp_path / "good_out.wav"
    assert (
        main(
            [
                "render",
                str(input_path),
                "--params",
                str(good),
                "--output",
                str(good_output),
            ]
        )
        == 0
    )
    source, _, _ = read_wav(input_path)
    rendered, _, _ = read_wav(good_output)
    assert rendered.shape == source.shape


def test_cli_preset_and_params_are_mutually_exclusive(tmp_path):
    input_path = tmp_path / "in.wav"
    _write_random_wav(input_path, frames=100, channels=1)
    params_path = tmp_path / "params.json"
    params_path.write_text(json.dumps({"drive": 1}), encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        main(
            [
                "render",
                str(input_path),
                "--preset",
                "bypass",
                "--params",
                str(params_path),
                "--output",
                str(tmp_path / "out.wav"),
            ]
        )
    assert exc.value.code == 2


def test_cli_module_subprocess_render(tmp_path):
    input_path = tmp_path / "in.wav"
    output_path = tmp_path / "out.wav"
    _write_random_wav(input_path, frames=500, channels=2)
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "riffinery",
            "render",
            str(input_path),
            "--preset",
            "bypass",
            "--output",
            str(output_path),
        ],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert output_path.exists()
