"""Creating and listing places."""
from __future__ import annotations

import re
import shutil

from .paths import PLACES, ROOT

TEMPLATE = ROOT / "core" / "templates" / "place"
LOOKS = ["interior_night", "interior_day", "overcast", "dusk", "void", "polar_clear", "polar_overcast", "polar_blizzard", "polar_night"]


def cmd_new(args):
    slug = args.slug
    if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", slug):
        raise SystemExit("slug: lowercase letters, digits, - and _ only")
    d = PLACES / slug
    if d.exists():
        raise SystemExit(f"{d} already exists")
    title = args.title or slug.replace("-", " ").replace("_", " ").title()
    for sub in ["concept", "art", "audio", "materials", "props"]:
        (d / sub).mkdir(parents=True)
    for f in TEMPLATE.iterdir():
        text = f.read_text().replace("{slug}", slug).replace("{title}", title).replace("{Title}", re.sub(r"\W", "", title) or "Place")
        (d / f.name).write_text(text)
    shutil.copy(ROOT / "core" / "look" / f"{args.look}.tres", d / "look.tres")
    print(f"created {d}")
    print(f"  brief.md     fill this in first (with the user)")
    print(f"  style.md     style prefix for `wander concept {slug} ...`")
    print(f"  place.tscn   the level (one grey room to start)")
    print(f"  look.tres    environment, copied from core/look/{args.look}.tres — tune freely")
    print(f"next: wander concept {slug} \"...\" -n 4   |   wander shots {slug}")


def cmd_list(args):
    for d in sorted(PLACES.iterdir()):
        if (d / "place.tscn").exists():
            brief = (d / "brief.md").read_text().splitlines()[0].lstrip("# ") if (d / "brief.md").exists() else ""
            n = len(list((d / "concept").glob("*.png"))) if (d / "concept").exists() else 0
            print(f"{d.name:<24} {brief:<40} concepts: {n}")


def register(sub):
    p = sub.add_parser("new", help="scaffold a new place")
    p.add_argument("slug")
    p.add_argument("--title")
    p.add_argument("--look", default="interior_night", choices=LOOKS)
    p.set_defaults(func=cmd_new)
    p = sub.add_parser("list", help="list places")
    p.set_defaults(func=cmd_list)
