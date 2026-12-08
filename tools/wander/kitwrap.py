"""Wrap a downloaded model pack into placeable scenes: `wander kit-wrap <pack dir>`.

The pack dir (e.g. assets/ps1/kenney-retro-fantasy) holds the models under `models/` and a
`pack.json`:
    {"name": "...", "license": "CC0", "url": "...", "author": "...",
     "scale": 1.0,                         # model units -> metres (state how it was checked)
     "scale_note": "...",
     "rules": [["regex on file stem", "kind", "collision"], ...]}   # first match wins
collision: trimesh | convex | box | trunk | none (see tools/godot/kit_wrap.gd).

Writes, inside the pack dir:
    wrapped/<stem>.tscn   Node3D > Model (glb instance, scaled) + Body (StaticBody3D + shape)
    CATALOG.md            one line per piece: name, kind, size (m), triangles, collision
    catalog.png           contact sheet of every piece next to a 1.75 m figure and a 0.9 x 2.1 m door
                          outline on a 1 m grid (render via the harness; --no-sheet skips it)
--measure prints raw sizes (at the pack's scale) without writing anything.
"""
from __future__ import annotations

import json
import math
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from . import godot
from .paths import GODOT, ROOT


def _res(p: Path) -> str:
    return "res://" + str(p.resolve().relative_to(ROOT))


def _classify(stem: str, rules: list) -> tuple[str, str]:
    for rx, kind, col in rules:
        if re.search(rx, stem):
            return kind, col
    return "prop", "box"


def _godot_wrap(items: list[dict]) -> list[dict]:
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
        json.dump({"items": items}, f)
    r = subprocess.run([str(GODOT), "--headless", "--path", str(ROOT), "--script", "res://tools/godot/kit_wrap.gd", "--", f.name],
                       capture_output=True, text=True, timeout=900)
    out = [json.loads(l) for l in r.stdout.splitlines() if l.startswith("{")]
    if len(out) != len(items):
        raise SystemExit("kit_wrap.gd failed:\n" + (r.stdout + r.stderr)[-3000:])
    return out


def _catalog_scene(pack: Path, rows: list[dict]) -> tuple[Path, list[dict]]:
    """A scene with every piece on a row, a 1.75 m figure and a door outline beside each; one view per piece."""
    lines = ['[gd_scene format=3]', '',
             '[ext_resource type="Script" path="res://core/place.gd" id="place"]',
             '[ext_resource type="Script" path="res://core/style/ps1/ps1_style.gd" id="ps1"]']
    for i, r in enumerate(rows):
        lines.append(f'[ext_resource type="PackedScene" path="{r["out"]}" id="p{i}"]')
    lines += ['', '[sub_resource type="Environment" id="env"]', 'background_mode = 1', 'background_color = Color(0.42, 0.45, 0.5, 1)',
              'ambient_light_source = 2', 'ambient_light_color = Color(0.75, 0.75, 0.8, 1)', 'ambient_light_energy = 0.7', 'tonemap_mode = 2',
              '', '[sub_resource type="StandardMaterial3D" id="grid"]', 'albedo_color = Color(0.3, 0.32, 0.3, 1)',
              '', '[sub_resource type="StandardMaterial3D" id="fig"]', 'albedo_color = Color(0.85, 0.3, 0.2, 1)',
              '', '[sub_resource type="CapsuleMesh" id="figmesh"]', 'radius = 0.25', 'height = 1.75',
              '', '[sub_resource type="BoxMesh" id="tile"]', 'size = Vector3(0.96, 0.02, 0.96)',
              '', '[sub_resource type="BoxMesh" id="jamb"]', 'size = Vector3(0.05, 2.1, 0.05)',
              '', '[sub_resource type="BoxMesh" id="head"]', 'size = Vector3(0.9, 0.05, 0.05)',
              '', '[node name="Catalog" type="Node3D"]', 'script = ExtResource("place")', 'title = "catalog"',
              '', '[node name="PS1Style" type="Node" parent="."]', 'script = ExtResource("ps1")', 'internal_height = 360', 'color_depth = 0',
              '', '[node name="Env" type="WorldEnvironment" parent="."]', 'environment = SubResource("env")',
              '', '[node name="Sun" type="DirectionalLight3D" parent="."]', 'rotation_degrees = Vector3(-50, -35, 0)', 'light_energy = 1.0']
    views = []
    x = 0.0
    for i, r in enumerate(rows):
        sx, sy, sz = r["size"]
        span = max(sx, sz, sy, 1.0)
        cx = x + span / 2 + 1.5
        mx, my, mz = r["min"]
        ox = cx - (mx + sx / 2)
        oz = -(mz + sz / 2)
        lines += ['', f'[node name="P{i}" parent="." instance=ExtResource("p{i}")]', f'position = Vector3({ox:.3f}, 0, {oz:.3f})']
        # reference figure and door outline to the left of the piece, on a 1 m grid
        fx = cx - max(sx, 1.0) / 2 - 0.6
        lines += ['', f'[node name="Fig{i}" type="MeshInstance3D" parent="."]', f'position = Vector3({fx:.3f}, 0.875, {0.6:.3f})',
                  'mesh = SubResource("figmesh")', 'surface_material_override/0 = SubResource("fig")']
        for k, (dx, mesh, y) in enumerate([(-0.45, "jamb", 1.05), (0.45, "jamb", 1.05), (0.0, "head", 2.1)]):
            lines += ['', f'[node name="Door{i}_{k}" type="MeshInstance3D" parent="."]', f'position = Vector3({fx + dx:.3f}, {y}, -0.6)',
                      f'mesh = SubResource("{mesh}")', 'surface_material_override/0 = SubResource("fig")']
        for gx in range(int(math.floor(cx - span / 2 - 1.5)), int(math.ceil(cx + span / 2 + 1))):
            for gz in range(int(math.floor(-sz / 2 - 1)), int(math.ceil(sz / 2 + 1))):
                if (gx + gz) % 2 == 0:
                    lines += ['', f'[node name="T{i}_{gx}_{gz}" type="MeshInstance3D" parent="."]'.replace('-', 'm'),
                              f'position = Vector3({gx + 0.5}, -0.012, {gz + 0.5})', 'mesh = SubResource("tile")', 'surface_material_override/0 = SubResource("grid")']
        d = max(span, 2.2) * 1.55 + 1.0
        tgt = [cx - 0.4, max(sy, 1.8) * 0.45, 0.0]
        pos = [tgt[0] + d * 0.45, tgt[1] + d * 0.38, d * 0.85]
        views.append({"name": f"{i:03d}", "pos": pos, "look": tgt, "fov": 50.0})
        x = cx + span / 2 + 1.0
    scene = pack / "_catalog.tscn"
    scene.write_text("\n".join(lines) + "\n")
    return scene, views


def _sheet(pack: Path, rows: list[dict], shots: dict) -> Path:
    from .render import _font
    tw, th, cols = 240, 180, 8
    n = len(rows)
    sheet = Image.new("RGB", (cols * tw, math.ceil(n / cols) * (th + 30)), (20, 20, 24))
    d = ImageDraw.Draw(sheet)
    f = _font(12)
    for i, r in enumerate(rows):
        p = shots.get(f"{i:03d}")
        x, y = (i % cols) * tw, (i // cols) * (th + 30)
        if p and Path(p).exists():
            sheet.paste(Image.open(p).convert("RGB").resize((tw, th), Image.NEAREST), (x, y))
        sx, sy, sz = r["size"]
        d.text((x + 3, y + th + 1), r["name"][:34], fill=(235, 235, 235), font=f)
        d.text((x + 3, y + th + 15), f'{r["kind"]}  {sx:.2f}x{sy:.2f}x{sz:.2f}', fill=(160, 200, 255), font=f)
    out = pack / "catalog.png"
    sheet.save(out)
    return out


def cmd_kit_wrap(args):
    pack = (ROOT / args.pack).resolve() if not Path(args.pack).is_absolute() else Path(args.pack)
    cfg = json.loads((pack / "pack.json").read_text())
    models = sorted(p for p in (pack / "models").rglob("*") if p.suffix.lower() in (".glb", ".gltf"))
    if args.only:
        models = [m for m in models if re.search(args.only, m.stem)]
    godot.import_assets()
    items = []
    for m in models:
        kind, col = _classify(m.stem, cfg.get("rules", []))
        items.append({"src": _res(m), "name": re.sub(r"\W", "_", m.stem), "kind": kind, "collision": col,
                      "scale": float(cfg.get("scale", 1.0)),
                      "out": "" if args.measure else _res(pack / "wrapped" / f"{m.stem}.tscn")})
    if not args.measure:
        (pack / "wrapped").mkdir(exist_ok=True)
    rows = _godot_wrap(items)
    errs = [r for r in rows if "error" in r]
    for r, it in zip(rows, items):
        r["collision"] = it["collision"]
    if args.measure:
        for r in rows:
            print(f'{r["name"]:<36} {r["kind"]:<8} size {r["size"]}  min {r["min"]}  tris {r["tris"]}')
        return 1 if errs else 0
    lines = [f'# {cfg.get("name", pack.name)}: wrapped pieces', '',
             f'Source: {cfg.get("url", "")} ({cfg.get("author", "")}), licence {cfg.get("license", "")}.',
             f'Scale: model units x {cfg.get("scale", 1.0)} = metres. {cfg.get("scale_note", "")}',
             'Instance `wrapped/<name>.tscn`; its origin is the pack\'s own pivot (not re-centred, so grid pieces still snap).',
             'Generated by `wander kit-wrap`; do not hand-edit. Contact sheet: catalog.png (red figure 1.75 m, red door outline 0.9 x 2.1 m, 1 m tiles).', '',
             '| # | name | kind | size x × y × z (m) | min y | tris | collision |', '|---|---|---|---|---|---|---|']
    for i, r in enumerate(rows):
        sx, sy, sz = r["size"]
        lines.append(f'| {i} | {r["name"]} | {r["kind"]} | {sx:.2f} × {sy:.2f} × {sz:.2f} | {r["min"][1]:.2f} | {r["tris"]} | {r["collision"]} |')
    (pack / "CATALOG.md").write_text("\n".join(lines) + "\n")
    print(f"wrapped {len(rows) - len(errs)} pieces -> {pack / 'wrapped'}; catalogue {pack / 'CATALOG.md'}")
    for e in errs:
        print("  ERROR", e)
    if args.no_sheet:
        return 1 if errs else 0
    scene, views = _catalog_scene(pack, [r for r in rows if "error" not in r])
    godot.import_assets()
    with tempfile.TemporaryDirectory() as tmp:
        job = {"scene": _res(scene), "out": tmp, "tasks": ["shots"], "width": 480, "height": 360,
               "settle_frames": 4, "quality": "medium", "views": views, "only": ["__none__"]}
        report, probs = godot.run_job(job)
        shots = {s["name"]: s["path"] for s in report.get("shots", [])}
        out = _sheet(pack, [r for r in rows if "error" not in r], shots)
    print(f"contact sheet: {out}")
    for p in probs[:10]:
        print("  ", p)
    return 1 if errs else 0


def register(sub):
    p = sub.add_parser("kit-wrap", help="wrap a model pack (pack.json + models/) into scaled scenes with collision, a catalogue and a contact sheet")
    p.add_argument("pack", help="pack directory, e.g. assets/ps1/kenney-retro-fantasy")
    p.add_argument("--measure", action="store_true", help="print sizes at the pack's scale; write nothing")
    p.add_argument("--only", help="regex on file stems")
    p.add_argument("--no-sheet", action="store_true", help="skip the rendered contact sheet")
    p.set_defaults(func=cmd_kit_wrap)
