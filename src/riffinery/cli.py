"""Command-line interface. Phase 0 / Task 0.1: no processing commands yet."""

from __future__ import annotations

import argparse
from collections.abc import Sequence

from . import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="riffinery",
        description=(
            "Riffinery prototype CLI (offline). Future commands will inspect, prepare "
            "and render a single acoustic-guitar WAV. No commands exist yet."
        ),
    )
    parser.add_argument("--version", action="version", version=f"riffinery {__version__}")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)
    parser.print_help()
    return 0
