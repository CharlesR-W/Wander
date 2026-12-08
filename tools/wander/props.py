"""Model inspection: size, pivot, parts — so props can be placed and given collision correctly."""
from __future__ import annotations

import json
import subprocess

from . import godot
from .paths import GODOT, ROOT


def cmd_info(args):
    godot.import_assets()
    res = args.path if args.path.startswith("res://") else "res://" + str((ROOT / args.path).resolve().relative_to(ROOT))
    r = subprocess.run([str(GODOT), "--headless", "--path", str(ROOT), "--script", "res://tools/godot/asset_info.gd", "--", res],
                       capture_output=True, text=True, timeout=120)
    line = next((l for l in r.stdout.splitlines() if l.startswith("{")), None)
    if not line:
        print("failed:\n" + (r.stdout + r.stderr)[-1500:]); return 1
    info = json.loads(line)
    if "error" in info:
        print(info["error"]); return 1
    sx, sy, sz = info["size_m"]
    print(f"{info['path']}\n  size  {sx} x {sy} x {sz} m (x, y, z)   min {info['min']}   center {info['center']}")
    cx, cz = info["center"][0], info["center"][2]
    if (cx * cx + cz * cz) ** 0.5 > 0.3:
        print(f"  note: the model sits {cx}, {cz} m (x, z) away from its origin; place the instance at (target - that offset × scale)")
    if abs(info["min"][1]) > 0.02:
        print(f"  note: base is at y={info['min'][1]} (not on the origin) — offset the instance by {-info['min'][1]} m")
    print(f"  {len(info['meshes'])} mesh(es):")
    for m in info["meshes"][:30]:
        print(f"    {m['node']:<40} size {m['size']}  center {m['center']}")
    if len(info["meshes"]) > 1:
        print("  (several meshes spread apart = probably a SET of variants; use `[editable path=...]` + hide the extras, or pick one)")
    print("  collision: add a StaticBody3D child with a BoxShape3D of size", info["size_m"], "centred at", info["center"])


def register(sub):
    p = sub.add_parser("info", help="size / pivot / parts of a model (.gltf/.glb/.tscn)")
    p.add_argument("path", help="res:// path or repo-relative path")
    p.set_defaults(func=cmd_info)
