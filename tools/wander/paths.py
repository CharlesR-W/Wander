"""Shared paths and constants for the Wander CLI."""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLACES = ROOT / "places"
LIBRARY = ROOT / "assets" / "library"
LICENSES = ROOT / "assets" / "LICENSES.csv"

GODOT = Path(os.environ.get("WANDER_GODOT", Path.home() / ".local/opt/godot/Godot_v4.7.2-stable_linux.x86_64"))
CAGE_ROOT = Path(os.environ.get("WANDER_CAGE_ROOT", Path.home() / ".local/opt/cage-root"))


def place_dir(slug: str) -> Path:
    d = PLACES / slug
    if not d.is_dir():
        raise SystemExit(f"no such place: {slug} (have: {', '.join(sorted(p.name for p in PLACES.iterdir() if p.is_dir())) or 'none'})")
    return d
