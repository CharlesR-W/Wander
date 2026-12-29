"""Wander CLI: the agent's (and user's) interface to the project.

Each subcommand lives in its own module exposing `register(subparsers)`.
"""
from __future__ import annotations

import argparse
import importlib

MODULES = ["places", "render", "assets", "props", "concept", "voice", "scaffold", "kitwrap", "release", "modlint", "landform", "design"]


def main() -> None:
    p = argparse.ArgumentParser(prog="wander", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    for name in MODULES:
        try:
            mod = importlib.import_module(f"wander.{name}")
        except ModuleNotFoundError as e:
            if e.name == f"wander.{name}":
                continue
            raise
        mod.register(sub)
    args = p.parse_args()
    raise SystemExit(args.func(args) or 0)


if __name__ == "__main__":
    main()
