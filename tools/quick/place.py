#!/usr/bin/env python3
"""Place furniture set pieces by relation: `tools/quick/place.py <slug> [--force]`.

Reads places/<slug>/placement.toml and writes, fully rewritten every run:
  places/<slug>/furniture.tscn       one Node3D root with the instances (generated: never edit it)
  places/<slug>/furniture_plan.png   top-down check drawing, 1 m grid (N = -Z up, E = +X right)
and prints a table. Exits 1 (and leaves furniture.tscn as it was, unless --force) when a piece leaves its
zone, two solid pieces overlap in 3D, a piece covers a `clear` spot, or a name/model/zone is unknown.
Reference it once from layout.toml:  [[prop]] name = "Furniture"  scene = "./furniture.tscn"
(no pos/at: the scene sits at the place origin and holds place coordinates).

placement.toml (docs/fast-levels/QUICK.md "Placing set pieces by relation"):
  packs = ["res://assets/ps1/kenney-retro-fantasy"]      # wrapped packs (wander kit-wrap): CATALOG.md sizes
  [[zone]]  name = "office"  min = [x, z]  max = [x, z]  floor = 0      # interior rectangle, place coords
  [[clear]] at = [x, z]  r = 0.6                                         # must stay free (doors, waypoints)
  [[piece]] name = "desk"  model = "detail_crate"  zone = "office"       # or scene = "res://…" + size = [x, y, z]
            wall = "N"  along = 0.5  gap = 0.03                           # exactly one relation:
            # corner = "NE" | centre = true (offset, yaw) | beside = "desk" (side, gap) | on = "desk" (offset)
            # row: wall + count + spacing (centred on `along`) or from/to | at = [x, y, z] (yaw)
            # any: lift, yaw (extra turn), yaw_fix (model's front is not +Z), allow_overlap,
            #      scale (uniform, default 1.0; or top-level [scales] model_name = 0.8; piece's own wins)
Convention: a piece's front is +Z of its own scene (yaw_fix turns a model that is built otherwise); the
tool takes each piece's real bounding box (kit-wrap keeps the pack's pivot: min x/z from the wrapped
scene's metadata/min_m, min y from CATALOG.md) so the box, not the pivot, lands where the relation says.
"""
from __future__ import annotations

import math
import os
import re
import sys
import tomllib
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:   # PIL lives in the wander CLI's uv environment
    tools = Path(__file__).resolve().parents[1]
    os.execvp("uv", ["uv", "run", "--quiet", "--project", str(tools), "python", __file__, *sys.argv[1:]])

ROOT = Path(__file__).resolve().parents[2]
RELS = ("wall", "corner", "centre", "beside", "row", "on", "at")
WALL_YAW = {"N": 0.0, "S": 180.0, "E": -90.0, "W": 90.0}   # front faces into the room
TOL = 0.002


class Err(Exception):
    pass


def res_to_path(res: str) -> Path:
    if not res.startswith("res://"):
        raise Err(f"not a res:// path: {res}")
    return ROOT / res[6:]


def rot(yaw: float, x: float, z: float) -> tuple[float, float]:
    """Godot rotation about +Y by `yaw` degrees (yaw 0: front +Z; yaw 90: front +X)."""
    c, s = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return x * c + z * s, -x * s + z * c


# ------------------------------------------------------------------ models

def load_packs(packs: list[str]) -> dict:
    """name -> {scene, min (x, y, z), size (x, y, z)} from each pack's CATALOG.md + wrapped/*.tscn."""
    out = {}
    for res in packs:
        d = res_to_path(res.rstrip("/"))
        cat = d / "CATALOG.md"
        if not cat.exists():
            raise Err(f"pack {res}: no CATALOG.md (run `wander kit-wrap` on it)")
        files = {re.sub(r"\W", "_", p.stem): p for p in (d / "wrapped").glob("*.tscn")}
        for line in cat.read_text().splitlines():
            m = re.match(r"\|\s*\d+\s*\|\s*(\S+)\s*\|[^|]*\|\s*([\d.]+) × ([\d.]+) × ([\d.]+)\s*\|\s*(-?[\d.]+)\s*\|", line)
            if not m or m.group(1) not in files:
                continue
            name, size, miny = m.group(1), tuple(float(m.group(i)) for i in (2, 3, 4)), float(m.group(5))
            f = files[name]
            mn = (-size[0] / 2, miny, -size[2] / 2)
            # kit-wrap keeps the pack's pivot; the wrapped scene records the true min corner
            mm = re.search(r"metadata/min_m = Vector3\(([^)]*)\)", f.read_text())
            if mm:
                mn = tuple(float(v) for v in mm.group(1).split(","))
            rec = {"scene": "res://" + str(f.relative_to(ROOT)), "min": mn, "size": size, "pack": d.name}
            out.setdefault(name, rec)
            out.setdefault(f.stem, rec)   # the file stem (hyphens) works too
    return out


# ------------------------------------------------------------------ geometry of one piece

class Piece:
    def __init__(self, spec: dict, name: str):
        self.spec, self.name = spec, name
        self.x = self.z = self.y = self.yaw = 0.0   # node position and node yaw (yaw_fix included)

    def corners_local(self):
        (x0, _, z0), (sx, _, sz) = self.min, self.size
        return [(x0, z0), (x0 + sx, z0), (x0 + sx, z0 + sz), (x0, z0 + sz)]

    def box_at(self, yaw: float):
        """Footprint AABB (x0, z0, x1, z1) relative to the origin when the piece faces `yaw` (yaw_fix added)."""
        pts = [rot(yaw + self.yaw_fix, x, z) for x, z in self.corners_local()]
        return (min(p[0] for p in pts), min(p[1] for p in pts), max(p[0] for p in pts), max(p[1] for p in pts))

    def poly(self):
        """World footprint corners."""
        return [(self.x + a, self.z + b) for a, b in (rot(self.yaw, x, z) for x, z in self.corners_local())]

    @property
    def base(self):
        return self.y + self.min[1]

    @property
    def top(self):
        return self.base + self.size[1]

    @property
    def facing(self):   # world yaw of the convention front (+Z)
        return self.yaw - self.yaw_fix

    def centre(self):
        p = self.poly()
        return sum(q[0] for q in p) / 4, sum(q[1] for q in p) / 4


def place_box(p: Piece, yaw: float, cx: float, cz: float, frame=(0.0, 0.0, 0.0)):
    """Put p's footprint centre at (cx, cz) in `frame` = (x, z, yaw) facing `yaw` there; set node pose."""
    x0, z0, x1, z1 = p.box_at(yaw)
    ox, oz = cx - (x0 + x1) / 2, cz - (z0 + z1) / 2
    fx, fz, fy = frame
    wx, wz = rot(fy, ox, oz)
    p.x, p.z, p.yaw = fx + wx, fz + wz, fy + yaw + p.yaw_fix


def local_box(ref: Piece):
    """ref's footprint in its own facing frame (origin = ref origin, +Z = ref's front)."""
    return ref.box_at(0.0)


def sat_overlap(a, b) -> bool:
    for poly in (a, b):
        for i in range(4):
            (x1, z1), (x2, z2) = poly[i], poly[(i + 1) % 4]
            nx, nz = z1 - z2, x2 - x1
            ln = math.hypot(nx, nz) or 1.0
            nx, nz = nx / ln, nz / ln
            pa = [x * nx + z * nz for x, z in a]
            pb = [x * nx + z * nz for x, z in b]
            if max(pa) <= min(pb) + TOL or max(pb) <= min(pa) + TOL:
                return False
    return True


def circle_hits(poly, cx, cz, r) -> bool:
    # rectangle frame from its first edge
    (ax, az), (bx, bz), _, (dx, dz) = poly
    ux, uz = bx - ax, bz - az
    vx, vz = dx - ax, dz - az
    lu, lv = math.hypot(ux, uz), math.hypot(vx, vz)
    px, pz = cx - ax, cz - az
    s = min(max((px * ux + pz * uz) / lu, 0.0), lu)
    t = min(max((px * vx + pz * vz) / lv, 0.0), lv)
    qx, qz = ax + ux / lu * s + vx / lv * t, az + uz / lu * s + vz / lv * t
    return math.hypot(cx - qx, cz - qz) < r - TOL


# ------------------------------------------------------------------ solving

def solve(cfg: dict):
    errors: list[str] = []
    models = load_packs(cfg.get("packs", []))
    scales = {k: float(v) for k, v in cfg.get("scales", {}).items()}   # model name -> default scale
    zones = {z["name"]: z for z in cfg.get("zone", [])}
    for z in zones.values():
        z["min"], z["max"] = [float(v) for v in z["min"]], [float(v) for v in z["max"]]
        z.setdefault("floor", 0.0)
    pieces: dict[str, Piece] = {}
    order: list[Piece] = []

    def zone_of(spec, what):
        zn = spec.get("zone")
        if zn is None:
            if len(zones) == 1:
                return next(iter(zones.values()))
            raise Err(f"{what}: give `zone` (one of {', '.join(zones) or 'none declared'})")
        if zn not in zones:
            raise Err(f"{what}: unknown zone {zn!r} (zones: {', '.join(zones)})")
        return zones[zn]

    def new_piece(spec, name, what):
        p = Piece(spec, name)
        if "scene" in spec:
            if "size" not in spec:
                raise Err(f"{what}: `scene` needs `size = [x, y, z]` (metres, in the scene's own axes)")
            if not res_to_path(spec["scene"]).exists():
                raise Err(f"{what}: no scene {spec['scene']}")
            sx, sy, sz = (float(v) for v in spec["size"])
            p.scene, p.size, p.min, p.label = spec["scene"], (sx, sy, sz), (-sx / 2, 0.0, -sz / 2), Path(spec["scene"]).stem
        elif "model" in spec:
            m = models.get(spec["model"])
            if m is None:
                near = [k for k in models if spec["model"].split("_")[0] in k][:6]
                raise Err(f"{what}: unknown model {spec['model']!r} in packs {cfg.get('packs', [])}"
                          + (f" (similar: {', '.join(near)})" if near else ""))
            p.scene, p.size, p.min, p.label = m["scene"], m["size"], m["min"], spec["model"]
        else:
            raise Err(f"{what}: give `model` (from a pack) or `scene` + `size`")
        sc = float(spec.get("scale", scales.get(spec.get("model"), 1.0)))
        if sc <= 0:
            raise Err(f"{what}: scale must be > 0")
        p.scale = sc   # uniform node scale: the box, min corner and size all use the scaled values
        p.size, p.min = tuple(v * sc for v in p.size), tuple(v * sc for v in p.min)
        p.yaw_fix = float(spec.get("yaw_fix", 0.0))
        p.lift = float(spec.get("lift", 0.0))
        p.extra = float(spec.get("yaw", 0.0))
        p.on = None
        return p

    def wall_slot(p, z, wall, along, gap):
        """Centre of p's footprint, flush against `wall` of zone z; `along` 0..1 maps flush-end to flush-end
        (N/S walls run W -> E, E/W walls run N -> S)."""
        yaw = WALL_YAW[wall] + p.extra
        x0, z0, x1, z1 = p.box_at(yaw)
        w, d = x1 - x0, z1 - z0
        (ax, az), (bx, bz) = z["min"], z["max"]
        if wall in "NS":
            cx = ax + w / 2 + along * ((bx - ax) - w)
            cz = az + gap + d / 2 if wall == "N" else bz - gap - d / 2
        else:
            cz = az + d / 2 + along * ((bz - az) - d)
            cx = bx - gap - w / 2 if wall == "E" else ax + gap + w / 2
        return yaw, cx, cz

    for i, spec in enumerate(cfg.get("piece", [])):
        name = spec.get("name") or f"piece{i}"
        what = f"[[piece]] {name}"
        try:
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
                raise Err(f"{what}: names are letters, digits and _")
            rels = [r for r in RELS if r in spec and not (r == "wall" and "row" in spec)]
            if len(rels) != 1:
                raise Err(f"{what}: needs exactly one relation of {', '.join(RELS)} (has {', '.join(rels) or 'none'})")
            rel = rels[0]
            gap = float(spec.get("gap", 0.03))
            made: list[Piece] = []
            if rel == "row":
                wall = str(spec.get("wall", "")).upper()
                if wall not in WALL_YAW:
                    raise Err(f"{what}: `row` needs wall = \"N|S|E|W\"")
                n = int(spec.get("count", spec["row"] if isinstance(spec["row"], int) and not isinstance(spec["row"], bool) else 0))
                if n < 1:
                    raise Err(f"{what}: `row` needs count >= 1")
                z = zone_of(spec, what)
                for k in range(n):
                    p = new_piece(spec, f"{name}_{k + 1}", what)
                    p.zone = z
                    if "spacing" in spec:
                        yaw, cx, cz = wall_slot(p, z, wall, float(spec.get("along", 0.5)), gap)
                        off = (k - (n - 1) / 2) * float(spec["spacing"])
                        cx, cz = (cx + off, cz) if wall in "NS" else (cx, cz + off)
                    else:
                        a0, a1 = float(spec.get("from", 0.0)), float(spec.get("to", 1.0))
                        yaw, cx, cz = wall_slot(p, z, wall, a0 + (a1 - a0) * (k / (n - 1) if n > 1 else 0.0), gap)
                    place_box(p, yaw, cx, cz)
                    p.y = z["floor"] + p.lift - p.min[1]
                    made.append(p)
            else:
                p = new_piece(spec, name, what)
                made.append(p)
                if rel in ("beside", "on"):
                    ref = pieces.get(spec[rel])
                    if ref is None:
                        raise Err(f"{what}: {rel} = {spec[rel]!r}: no earlier piece of that name"
                                  f" (rows are <name>_1, _2 …; known: {', '.join(pieces) or 'none'})")
                    p.zone = zones[spec["zone"]] if spec.get("zone") in zones else ref.zone
                    frame = (ref.x, ref.z, ref.facing)
                    rx0, rz0, rx1, rz1 = local_box(ref)
                    x0, z0, x1, z1 = p.box_at(p.extra)
                    w, d = x1 - x0, z1 - z0
                    if rel == "on":
                        ox, oz = (float(v) for v in spec.get("offset", (0.0, 0.0)))
                        place_box(p, p.extra, (rx0 + rx1) / 2 + ox, (rz0 + rz1) / 2 + oz, frame)
                        p.y = ref.top + p.lift - p.min[1]
                        p.on = ref.name
                    else:
                        side = spec.get("side", "right")
                        # its own left/right (sitting in it, looking out of its front = +Z); backs aligned
                        if side == "left":
                            cx, cz = rx1 + gap + w / 2, rz0 + d / 2
                        elif side == "right":
                            cx, cz = rx0 - gap - w / 2, rz0 + d / 2
                        elif side == "front":
                            cx, cz = (rx0 + rx1) / 2, rz1 + gap + d / 2
                        elif side == "behind":
                            cx, cz = (rx0 + rx1) / 2, rz0 - gap - d / 2
                        else:
                            raise Err(f"{what}: side = left|right|front|behind")
                        ox, oz = (float(v) for v in spec.get("offset", (0.0, 0.0)))
                        place_box(p, p.extra, cx + ox, cz + oz, frame)
                        p.y = ref.base + p.lift - p.min[1]
                elif rel == "at":
                    at = [float(v) for v in spec["at"]]
                    if len(at) != 3:
                        raise Err(f"{what}: at = [x, y, z] (the node position)")
                    p.zone = zone_of(spec, what) if ("zone" in spec or len(zones) == 1) else None
                    p.x, p.y, p.z = at
                    p.yaw = p.extra + p.yaw_fix
                else:
                    z = zone_of(spec, what)
                    p.zone = z
                    if rel == "wall":
                        wall = str(spec["wall"]).upper()
                        if wall not in WALL_YAW:
                            raise Err(f"{what}: wall = \"N|S|E|W\"")
                        yaw, cx, cz = wall_slot(p, z, wall, float(spec.get("along", 0.5)), gap)
                    elif rel == "corner":
                        c = str(spec["corner"]).upper()
                        if c not in ("NE", "NW", "SE", "SW"):
                            raise Err(f"{what}: corner = \"NE|NW|SE|SW\"")
                        # back to the N or S wall, flush with the E or W end
                        yaw, cx, cz = wall_slot(p, z, c[0], 1.0 if c[1] == "E" else 0.0, gap)
                        x0, z0, x1, z1 = p.box_at(yaw)
                        cx = z["max"][0] - gap - (x1 - x0) / 2 if c[1] == "E" else z["min"][0] + gap + (x1 - x0) / 2
                    else:   # centre
                        ox, oz = (float(v) for v in spec.get("offset", (0.0, 0.0)))
                        yaw = p.extra
                        cx, cz = (z["min"][0] + z["max"][0]) / 2 + ox, (z["min"][1] + z["max"][1]) / 2 + oz
                    place_box(p, yaw, cx, cz)
                    p.y = z["floor"] + p.lift - p.min[1]
            for p in made:
                p.rel = rel if rel != "on" else f"on {p.on}"
                if rel in ("wall", "row"):
                    p.rel = f"{rel} {str(spec.get('wall', '')).upper()}"
                elif rel == "corner":
                    p.rel = f"corner {spec['corner'].upper()}"
                elif rel == "beside":
                    p.rel = f"{spec.get('side', 'right')} of {spec['beside']}"
                if p.name in pieces:
                    raise Err(f"{what}: duplicate name {p.name}")
                pieces[p.name] = p
                order.append(p)
        except Err as e:
            errors.append(str(e))
        except (KeyError, TypeError, ValueError) as e:
            errors.append(f"{what}: bad or missing value ({e})")

    # ---- checks
    bad: set[str] = set()
    for p in order:
        if p.zone is not None:
            (ax, az), (bx, bz) = p.zone["min"], p.zone["max"]
            out = max(max(ax - x, x - bx, az - z, z - bz) for x, z in p.poly())
            if out > TOL:
                errors.append(f"{p.name}: footprint leaves zone {p.zone['name']} by {out:.2f} m")
                bad.add(p.name)
        for c in cfg.get("clear", []):
            cx, cz = (float(v) for v in c["at"])
            r = float(c.get("r", 0.6))
            if circle_hits(p.poly(), cx, cz, r):
                errors.append(f"{p.name}: covers clear spot {c.get('name', '')} at ({cx:g}, {cz:g}) r {r:g}".replace("  ", " "))
                bad.add(p.name)
    for i, a in enumerate(order):
        for b in order[i + 1:]:
            if a.on == b.name or b.on == a.name or a.spec.get("allow_overlap") or b.spec.get("allow_overlap"):
                continue
            if min(a.top, b.top) - max(a.base, b.base) > TOL and sat_overlap(a.poly(), b.poly()):
                errors.append(f"{a.name} and {b.name} overlap")
                bad |= {a.name, b.name}
    return order, zones, errors, bad


# ------------------------------------------------------------------ output

def write_tscn(path: Path, order: list[Piece], src: str):
    ids, ext = {}, []
    for p in order:
        if p.scene not in ids:
            ids[p.scene] = f"s{len(ids) + 1}"
            ext.append(f'[ext_resource type="PackedScene" path="{p.scene}" id="{ids[p.scene]}"]')
    f = lambda v: f"{round(v, 4):g}"
    lines = ["[gd_scene format=3]", "",
             f"; GENERATED by tools/quick/place.py from {src}: do not edit, re-run the tool.",
             "; Hand-placed extras go in their own [[prop]] or scene, never here.", "", *ext, "",
             '[node name="Furniture" type="Node3D"]', 'metadata/generated_by = "tools/quick/place.py"']
    for p in order:
        lines += ["", f'[node name="{p.name}" parent="." instance=ExtResource("{ids[p.scene]}")]',
                  f"position = Vector3({f(p.x)}, {f(p.y)}, {f(p.z)})"]
        if abs(p.scale - 1.0) > 1e-9:
            lines.append(f"scale = Vector3({f(p.scale)}, {f(p.scale)}, {f(p.scale)})")
        yaw = (p.yaw + 180) % 360 - 180
        if abs(yaw) > 1e-6:
            lines.append(f"rotation_degrees = Vector3(0, {f(yaw)}, 0)")
    path.write_text("\n".join(lines) + "\n")


def font(size):
    for f in ("/usr/share/fonts/TTF/DejaVuSans.ttf", "/usr/share/fonts/noto/NotoSans-Regular.ttf",
              "/usr/share/fonts/liberation/LiberationSans-Regular.ttf"):
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def draw_plan(path: Path, title: str, order, zones, clears, bad, errors):
    xs, zs = [], []
    for z in zones.values():
        xs += [z["min"][0], z["max"][0]]; zs += [z["min"][1], z["max"][1]]
    for p in order:
        for x, z in p.poly():
            xs.append(x); zs.append(z)
    for c in clears:
        r = float(c.get("r", 0.6))
        xs += [c["at"][0] - r, c["at"][0] + r]; zs += [c["at"][1] - r, c["at"][1] + r]
    if not xs:
        xs, zs = [-3, 3], [-3, 3]
    x0, x1 = math.floor(min(xs)) - 1, math.ceil(max(xs)) + 1
    z0, z1 = math.floor(min(zs)) - 1, math.ceil(max(zs)) + 1
    S = max(60, min(140, int(1100 / max(x1 - x0, z1 - z0))))
    head, foot = 46, 22 + 18 * min(len(errors), 12)
    W, H = (x1 - x0) * S, (z1 - z0) * S
    img = Image.new("RGB", (W, H + head + foot), (24, 26, 30))
    d = ImageDraw.Draw(img)
    P = lambda x, z: ((x - x0) * S, (z - z0) * S + head)
    fs, fm, fb = font(12), font(14), font(17)
    for gx in range(x0, x1 + 1):
        d.line([P(gx, z0), P(gx, z1)], fill=(52, 56, 62) if gx else (90, 96, 104))
        d.text((P(gx, z0)[0] + 2, head + 2), f"{gx}", fill=(110, 116, 124), font=fs)
    for gz in range(z0, z1 + 1):
        d.line([P(x0, gz), P(x1, gz)], fill=(52, 56, 62) if gz else (90, 96, 104))
        d.text((2, P(x0, gz)[1] + 2), f"{gz}", fill=(110, 116, 124), font=fs)
    for z in zones.values():
        a, b = P(*z["min"]), P(*z["max"])
        d.rectangle([a, b], fill=(40, 46, 40), outline=(150, 190, 140), width=2)
        d.text((a[0] + 4, b[1] + 3), f'zone {z["name"]}, floor {float(z["floor"]):g}', fill=(150, 190, 140), font=fs)
    for c in clears:
        cx, cz = P(*c["at"]); r = float(c.get("r", 0.6)) * S
        n = 24
        for k in range(0, n, 2):   # dashed circle
            d.arc([cx - r, cz - r, cx + r, cz + r], k * 360 / n, (k + 1) * 360 / n, fill=(240, 170, 60), width=2)
        d.line([cx - 5, cz, cx + 5, cz], fill=(240, 170, 60)); d.line([cx, cz - 5, cx, cz + 5], fill=(240, 170, 60))
        if c.get("name"):
            d.text((cx + 6, cz + 3), c["name"], fill=(240, 170, 60), font=fs)
    pal = [(86, 132, 196), (190, 120, 80), (120, 170, 110), (170, 110, 170), (200, 170, 80), (90, 170, 170), (180, 100, 110)]
    labels = []
    for i, p in enumerate(order):
        col = pal[i % len(pal)]
        poly = [P(x, z) for x, z in p.poly()]
        fill = tuple(int(c * 0.55) for c in col) if not p.on else None
        d.polygon(poly, fill=fill, outline=(255, 70, 70) if p.name in bad else col, width=3 if p.name in bad else 2)
        cx, cz = p.centre()
        fy = p.facing
        fx_, fz_ = rot(fy, 0, 1)
        x0b, z0b, x1b, z1b = p.box_at(0.0)
        L = max(0.18, min(0.6, (z1b - z0b) / 2 + 0.15))
        a, b = P(cx, cz), P(cx + fx_ * L, cz + fz_ * L)
        d.line([a, b], fill=(240, 240, 240), width=2)
        hx, hz = rot(fy + 150, 0, 0.12), rot(fy - 150, 0, 0.12)
        d.polygon([b, P(cx + fx_ * L + hx[0], cz + fz_ * L + hx[1]), P(cx + fx_ * L + hz[0], cz + fz_ * L + hz[1])], fill=(240, 240, 240))
        labels.append((p, a, fz_))
    for p, (ax, az), fz_ in labels:   # names last, outlined, so nothing covers them
        t = p.name + (f" (on {p.on})" if p.on else "")
        sub = f"y {p.base:.2f}-{p.top:.2f}"
        tw = d.textlength(t, font=fm)
        ty = az + (8 if fz_ < 0.3 and not p.on else -36)   # on the side away from the arrow
        d.text((ax - tw / 2, ty), t, fill=(255, 255, 255), font=fm, stroke_width=3, stroke_fill=(0, 0, 0))
        sw = d.textlength(sub, font=fs)
        d.text((ax - sw / 2, ty + 16), sub, fill=(200, 210, 220), font=fs, stroke_width=2, stroke_fill=(0, 0, 0))
    d.text((8, 6), title, fill=(235, 235, 235), font=fb)
    d.text((8, 27), "N (-Z) up, E (+X) right; 1 m grid; arrow = front; orange = clear spot; red = error",
           fill=(160, 170, 180), font=fs)
    y = H + head + 4
    d.text((8, y), f"{len(order)} pieces, {len(errors)} error(s)", fill=(255, 90, 90) if errors else (140, 210, 140), font=fm)
    for e in errors[:12]:
        y += 18
        d.text((8, y), e, fill=(255, 120, 120), font=fs)
    img.save(path)


def main(argv):
    args = [a for a in argv if not a.startswith("--")]
    force = "--force" in argv
    if len(args) != 1:
        print(__doc__)
        return 2
    slug = args[0]
    pdir = ROOT / "places" / slug
    src = pdir / "placement.toml"
    if not src.exists():
        print(f"no {src.relative_to(ROOT)}")
        return 2
    try:
        cfg = tomllib.loads(src.read_text())
        order, zones, errors, bad = solve(cfg)
    except (Err, tomllib.TOMLDecodeError) as e:
        print(f"error: {e}")
        return 1
    plan = pdir / "furniture_plan.png"
    draw_plan(plan, f"{slug}: furniture plan", order, zones, cfg.get("clear", []), bad, errors)
    print(f"{'piece':<16} {'model':<26} {'x':>6} {'y':>6} {'z':>6} {'yaw':>5}  {'size w×h×d':<16} relation")
    for p in order:
        x0, z0, x1, z1 = p.box_at(0.0)
        size = f"{x1 - x0:.2f}×{p.size[1]:.2f}×{z1 - z0:.2f}"
        yaw = (p.yaw + 180) % 360 - 180
        print(f"{p.name:<16} {p.label[:26]:<26} {p.x:6.2f} {p.y:6.2f} {p.z:6.2f} {yaw:5.0f}  {size:<16} {p.rel}"
              + ("   <-- error" if p.name in bad else ""))
    for e in errors:
        print("error:", e)
    out = pdir / "furniture.tscn"
    rel = lambda q: q.relative_to(ROOT)
    if errors and not force:
        print(f"{len(errors)} error(s): {rel(out)} not written (--force writes it anyway); plan: {rel(plan)}")
        return 1
    write_tscn(out, order, str(rel(src)))
    print(f"wrote {rel(out)} ({len(order)} pieces) and {rel(plan)}")
    if not re.search(r'scene\s*=\s*"\./furniture\.tscn"', (pdir / "layout.toml").read_text() if (pdir / "layout.toml").exists() else ""):
        print('note: layout.toml needs  [[prop]] name = "Furniture"  scene = "./furniture.tscn"  (then wander scaffold)')
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
