"""Command-line interface: offline renderer for the A4a reference DSP chain."""

from __future__ import annotations

import argparse
import sys
from collections.abc import Sequence

import soundfile as sf

from . import __version__, dsp, params, wavio


def _render(args: argparse.Namespace) -> int:
    try:
        wavio.check_output_path(args.output, args.input, args.force)
        data, fs, subtype = wavio.read_wav(args.input)
        if args.preset is not None:
            chain_params = params.PRESETS[args.preset]
        else:
            chain_params = params.load_params_json(args.params)
        out = dsp.process(data, chain_params, fs)
        wavio.write_wav(
            args.output, out, fs, input_path=args.input, force=args.force
        )
    except (
        wavio.WavError,
        params.ParamError,
        FileNotFoundError,
        sf.LibsndfileError,
        RuntimeError,
    ) as exc:
        print(f"riffinery: error: {exc}", file=sys.stderr)
        return 2

    print(f"rendered {args.output}: {out.shape[0]} frames, {out.shape[1]} ch, {fs} Hz")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="riffinery",
        description="offline renderer for the A4a reference DSP chain.",
    )
    parser.add_argument("--version", action="version", version=f"riffinery {__version__}")
    subparsers = parser.add_subparsers(dest="command")

    render = subparsers.add_parser(
        "render",
        help="render a single WAV file through the reference DSP chain",
        description="offline renderer for the A4a reference DSP chain.",
    )
    render.add_argument("input", metavar="INPUT")
    render.add_argument("--output", required=True, metavar="OUT")
    source = render.add_mutually_exclusive_group(required=True)
    source.add_argument("--preset", choices=sorted(params.PRESETS))
    source.add_argument("--params", metavar="FILE.json")
    render.add_argument("--force", action="store_true")
    render.set_defaults(func=_render)

    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_help()
        return 0
    return args.func(args)
