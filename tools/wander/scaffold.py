"""`wander scaffold` and `wander catalog`: assemble a place from modules (docs/fast-levels/MODULES.md).

scaffold reads places/<slug>/layout.toml, solves each module's transform from its join, refuses
mismatched sockets and overlapping bounds, and writes places/<slug>/place.tscn (instances, joins, caps,
ground, Spawn, shots, ordered waypoints). The scene carries a hash of what was written
(metadata/scaffold_hash): while nothing in it has been edited, scaffold simply rewrites it from the
layout; once it has hand edits, scaffold refuses (they would be lost) unless --force, and says which
nodes differ. Keep hand-made nodes in a sub-scene listed as a [[prop]] and the scene stays
re-scaffoldable. Transforms are yaw-only (modules are never tilted).
Landscapes (docs/fast-levels/LANDSCAPES.md): with [terrain] shape = "map", modules may stand free
(`at = [x, z]` on the height map, no `join`), and `spawn` / `waypoint` / `shot` lists, [[farland]] and
[[scatter]] (NatureScatter) are written instead of the module-anchor markers, and [[prop]]s may stand on
the map (`at = [x, z]`; landmarks get a flat pad of their metadata/pad size, see plan_props).
"""
from __future__ import annotations

import json
import math
import re
import shutil
import tomllib
from pathlib import Path

from .paths import PLACES, ROOT

MODULES_DIR = ROOT / "assets" / "shared" / "modules"
ENV_DIR = ROOT / "assets" / "shared" / "environments"
PS1_ENV_DIR = ROOT / "assets" / "ps1" / "environments"
DOORWAY = "res://core/kit/doorway.gd"
DEF_TRIM = "res://assets/shared/modules/source/materials/trim_paint.tres"
DEF_LEAF = "res://assets/shared/materials/door_wood.tres"
DEF_KNOB = "res://assets/shared/materials/knob.tres"
POS_TOL = 0.001
YAW_TOL = 0.1
SHRINK = 0.005

# ---------------------------------------------------------------- reading module scenes

_NUM = r"[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?"


def _value(s: str):
    s = s.strip()
    m = re.fullmatch(r"Vector3\(\s*(%s)\s*,\s*(%s)\s*,\s*(%s)\s*\)" % (_NUM, _NUM, _NUM), s)
    if m:
        return tuple(float(x) for x in m.groups())
    if re.fullmatch(_NUM, s):
        return float(s)
    if s in ("true", "false"):
        return s == "true"
    if len(s) >= 2 and s[0] == s[-1] == '"':
        return s[1:-1]
    return s


def read_module(path: Path) -> dict:
    """Root metadata, sockets and anchors of a module scene (text parse; children of the root only)."""
    nodes: list[dict] = []
    cur = None
    for line in path.read_text().splitlines():
        if line.startswith("[node "):
            attrs = dict(re.findall(r'(\w+)="([^"]*)"', line))
            cur = {"name": attrs.get("name"), "parent": attrs.get("parent"), "props": {}}
            nodes.append(cur)
        elif line.startswith("["):
            cur = None
        elif cur is not None and " = " in line:
            k, v = line.split(" = ", 1)
            cur["props"][k.strip()] = v
    if not nodes or nodes[0]["parent"] is not None:
        raise SystemExit(f"{path}: no root node")
    root = nodes[0]
    meta = {k[9:]: _value(v) for k, v in root["props"].items() if k.startswith("metadata/")}
    for req in ("module_kind", "indoor", "bounds_min", "bounds_max"):
        if req not in meta:
            raise SystemExit(f"{path}: root metadata `{req}` missing (see docs/fast-levels/MODULES.md)")
    for n in nodes[1:]:
        if n["name"] == "Spawn":
            raise SystemExit(f"{path}: modules must not contain a node named Spawn (place.gd finds it recursively)")
    sockets, anchors, grounds, windows = {}, {}, [], []
    for n in nodes[1:]:
        if n["parent"] != ".":
            continue
        name, p = n["name"], n["props"]
        if name.startswith("Daylight") and "position" in p:
            # a DaylightWindow (core/kit/daylight_window.gd): the facade cuts a real hole over it by day
            sz = re.fullmatch(r"Vector2\(\s*(%s)\s*,\s*(%s)\s*\)" % (_NUM, _NUM), p.get("size", "").strip())
            rot = _value(p.get("rotation_degrees", "Vector3(0, 0, 0)"))
            windows.append({"pos": _value(p["position"]), "yaw": rot[1] if isinstance(rot, tuple) else 0.0,
                            "size": (float(sz.group(1)), float(sz.group(2))) if sz else (1.2, 1.3)})
            continue
        if name.startswith("Ground") and "position" in p and "metadata/ground_size" in p:
            md = {k[9:]: _value(v) for k, v in p.items() if k.startswith("metadata/")}
            gs = md.get("ground_size", (1.0, 0.0, 1.0))
            grounds.append({"pos": _value(p["position"]), "size": (gs[0], gs[2])})
            continue
        if not (name.startswith("Socket") or name.startswith("Anchor")):
            continue
        if "transform" in p:
            raise SystemExit(f"{path}: {name} uses `transform`; author sockets/anchors with position + rotation_degrees")
        pos = _value(p.get("position", "Vector3(0, 0, 0)"))
        rot = _value(p.get("rotation_degrees", "Vector3(0, 0, 0)"))
        if abs(rot[0]) > 1e-6 or abs(rot[2]) > 1e-6:
            raise SystemExit(f"{path}: {name} has pitch/roll; sockets and anchors are yaw-only")
        md = {k[9:]: _value(v) for k, v in p.items() if k.startswith("metadata/")}
        if name.startswith("Socket"):
            for req in ("socket_kind", "socket_width", "socket_height", "wall_depth"):
                if req not in md:
                    raise SystemExit(f"{path}: {name} metadata `{req}` missing")
            sockets[name[6:]] = {"pos": pos, "yaw": rot[1], **md}
        else:
            anchors[name[6:]] = {"pos": pos, "yaw": rot[1], **md}
    if "Waypoint" not in anchors:
        raise SystemExit(f"{path}: AnchorWaypoint missing")
    if not grounds and not meta.get("no_ground", False):
        # default terrain contact: the module's footprint, ground 4 cm below its floor (y 0)
        mn, mx = meta["bounds_min"], meta["bounds_max"]
        grounds.append({"pos": ((mn[0] + mx[0]) / 2, -0.04, (mn[2] + mx[2]) / 2), "size": (mx[0] - mn[0], mx[2] - mn[2])})
    return {"path": path, "name": root["name"], "meta": meta, "sockets": sockets, "anchors": anchors, "grounds": grounds, "windows": windows}


def res_path(p: Path) -> str:
    return "res://" + str(p.resolve().relative_to(ROOT))


def find_module(ref: str, place_dir: Path) -> Path:
    if ref.startswith("res://"):
        p = ROOT / ref[6:]
    elif ref.startswith("./"):
        p = place_dir / ref[2:]
    else:
        p = MODULES_DIR / (ref if ref.endswith(".tscn") else ref + ".tscn")
    if not p.exists():
        raise SystemExit(f"module not found: {ref} ({p})")
    return p

# ---------------------------------------------------------------- yaw-only rigid transforms


class Xf:
    def __init__(self, yaw: float = 0.0, pos=(0.0, 0.0, 0.0)):
        self.yaw = yaw
        self.pos = tuple(pos)

    def rot(self, v):
        c, s = math.cos(math.radians(self.yaw)), math.sin(math.radians(self.yaw))
        return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)

    def __mul__(self, o: "Xf") -> "Xf":
        r = self.rot(o.pos)
        return Xf(self.yaw + o.yaw, (self.pos[0] + r[0], self.pos[1] + r[1], self.pos[2] + r[2]))

    def point(self, v):
        r = self.rot(v)
        return (self.pos[0] + r[0], self.pos[1] + r[1], self.pos[2] + r[2])

    def inv(self) -> "Xf":
        i = Xf(-self.yaw)
        p = i.rot(self.pos)
        return Xf(-self.yaw, (-p[0], -p[1], -p[2]))


def _yaw_norm(y: float) -> float:
    y = (y + 180.0) % 360.0 - 180.0
    return 0.0 if abs(y) < 1e-9 else y


def _f(x: float) -> str:
    x = round(x, 4) + 0.0
    return ("%.4f" % x).rstrip("0").rstrip(".") if x != int(x) else str(int(x))


def _v(v) -> str:
    return "Vector3(%s, %s, %s)" % tuple(_f(c) for c in v)


def _camel(s: str) -> str:
    return "".join(w[:1].upper() + w[1:] for w in re.split(r"[^A-Za-z0-9]+", s) if w)


def world_aabb(xf: Xf, mn, mx):
    pts = [xf.point((x, y, z)) for x in (mn[0], mx[0]) for y in (mn[1], mx[1]) for z in (mn[2], mx[2])]
    return tuple(min(p[i] for p in pts) for i in range(3)), tuple(max(p[i] for p in pts) for i in range(3))

def read_root_meta(path: Path) -> dict:
    meta = {}
    seen_root = False
    for line in path.read_text().splitlines():
        if line.startswith("[node "):
            if seen_root:
                break
            seen_root = True
        elif seen_root and line.startswith("metadata/") and " = " in line:
            k, v = line.split(" = ", 1)
            meta[k[9:]] = _value(v)
    return meta


def _tval(v) -> str:
    """A TOML value as .tscn text: ("ext", id), bool, number, string, [x, y(, z)] vectors, list of tables."""
    if isinstance(v, tuple) and v[0] == "raw":
        return v[1]
    if isinstance(v, tuple) and v[0] == "ext":
        return f'ExtResource("{v[1]}")'
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return _f(float(v)) if isinstance(v, float) else str(v)
    if isinstance(v, str):
        return '"%s"' % v
    if isinstance(v, list) and len(v) == 4 and all(isinstance(x, (int, float)) for x in v):
        return "Color(%s, %s, %s, %s)" % tuple(_f(float(x)) for x in v)   # [r, g, b, a]
    if isinstance(v, list) and v and all(isinstance(x, (int, float)) for x in v) and len(v) in (2, 3):
        return ("Vector2(%s, %s)" if len(v) == 2 else "Vector3(%s, %s, %s)") % tuple(_f(float(x)) for x in v)
    if isinstance(v, list):
        return "[" + ", ".join(_tval(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ", ".join(f'"{k}": {_tval(x)}' for k, x in v.items()) + "}"
    raise SystemExit(f"can't write value {v!r}")


def env_file(name: str) -> Path:
    """`environment` in a layout: a preset name (assets/shared/environments/), `ps1/<name>` or a bare
    `ps1_<name>` (assets/ps1/environments/), or a res:// path to any environment scene."""
    if name.startswith("res://"):
        p = ROOT / name[6:]
    elif name.startswith("ps1/") or name.startswith("ps1_"):
        p = PS1_ENV_DIR / f"{name.removeprefix('ps1/')}.tscn"
    else:
        p = ENV_DIR / f"{name}.tscn"
    if not p.exists():
        have = [q.stem for q in sorted(ENV_DIR.glob("*.tscn"))] + [f"ps1/{q.stem}" for q in sorted(PS1_ENV_DIR.glob("*.tscn"))]
        raise SystemExit(f"unknown environment {name} (have: {', '.join(have)}, or a res:// path)")
    return p


def env_daylit(env_path: Path) -> bool:
    """Day/dusk preset? Its look's `indoor_light_energy` >= 0.17 (night looks: 0.08-0.12), as DaylightWindow."""
    m = re.search(r'type="Environment" path="res://([^"]+)"', env_path.read_text())
    if not m or not (ROOT / m.group(1)).exists():
        return False
    e = re.search(r"metadata/indoor_light_energy = (%s)" % _NUM, (ROOT / m.group(1)).read_text())
    return bool(e) and float(e.group(1)) >= 0.17


def facade_node(fi: int, fc: dict, mods: dict, joins: list, fac_ext: str, daylit: bool = False) -> str:
    """A Facade around the listed modules: their union bounds (world, yaw multiples of 90 only) and one
    opening per socket of theirs lying on the envelope's faces (joined outside the group or capped)."""
    ids = fc.get("modules", [])
    if not ids:
        raise SystemExit(f"facade {fi}: `modules` missing")
    mn, mx = [1e9] * 3, [-1e9] * 3
    for k in ids:
        if k not in mods:
            raise SystemExit(f"facade {fi}: unknown module {k}")
        m = mods[k]
        if abs(((m["xf"].yaw % 90) + 90) % 90) > 0.01 and abs(((m["xf"].yaw % 90) + 90) % 90 - 90) > 0.01:
            raise SystemExit(f"facade {fi}: module {k} is not at a multiple of 90 degrees")
        a, b = world_aabb(m["xf"], m["meta"]["bounds_min"], m["meta"]["bounds_max"])
        mn = [min(mn[i], a[i]) for i in range(3)]
        mx = [max(mx[i], b[i]) for i in range(3)]
    base = min(mods[k]["xf"].pos[1] for k in ids)
    cx, cz = (mn[0] + mx[0]) / 2, (mn[2] + mx[2]) / 2
    size = (mx[0] - mn[0], mx[1] - base, mx[2] - mn[2])
    internal = {(j["a"], j["sa"]) for j in joins if j["a"] in ids and j["b"] in ids} | \
               {(j["b"], j["sb"]) for j in joins if j["a"] in ids and j["b"] in ids}
    openings = []
    for k in ids:
        m = mods[k]
        for sn, s in m["sockets"].items():
            if (k, sn) in internal or s["wall_depth"] <= 0:
                continue
            g = m["xf"] * Xf(s["yaw"], s["pos"])
            x, y, z = g.pos
            wall = None
            if abs(z - mn[2]) < 0.02: wall, at = "n", x - cx
            elif abs(z - mx[2]) < 0.02: wall, at = "s", x - cx
            elif abs(x - mn[0]) < 0.02: wall, at = "w", z - cz
            elif abs(x - mx[0]) < 0.02: wall, at = "e", z - cz
            if wall is None:
                print(f"warning: facade {fi}: socket {k}.{sn} is not on the envelope (recessed); no opening cut")
                continue
            openings.append({"wall": wall, "at": round(at, 4), "w": s["socket_width"], "h": s["socket_height"], "sill": round(y - base, 4)})
    # daylit presets: a real cut over each module window on the envelope (night keeps the solid cladding)
    open_windows = []
    for k in ids if daylit else []:
        m = mods[k]
        for wd in m.get("windows", []):
            g = m["xf"] * Xf(wd["yaw"], wd["pos"])
            x, y, z = g.pos
            w_, h_ = wd["size"]
            wall = None
            if abs(z - mn[2]) < 0.2: wall, at = "n", x - cx
            elif abs(z - mx[2]) < 0.2: wall, at = "s", x - cx
            elif abs(x - mn[0]) < 0.2: wall, at = "w", z - cz
            elif abs(x - mx[0]) < 0.2: wall, at = "e", z - cz
            if wall is None:
                print(f"warning: facade {fi}: window {k} is not on the envelope (recessed): it looks onto the facade's"
                      f" inside and gets no daylight; give the recessed module its own [[facade]]")
                continue
            open_windows.append({"wall": wall, "at": round(at, 4), "w": w_, "h": h_, "sill": round(y - h_ / 2 - base, 4), "open": True})
    t = (f'[node name="Facade{fi + 1 if fi else ""}" type="Node3D" parent="."]\nposition = {_v((cx, base, cz))}\n'
         f'script = ExtResource("{fac_ext}")\nsize = {_v(size)}\n')
    for k, v in fc.items():
        if k == "modules" or (k == "windows" and open_windows):
            continue
        t += f"{k} = {_tval(v)}\n"
    if open_windows:
        t += "windows = " + _tval(list(fc.get("windows", [])) + open_windows) + "\n"
    t += "door_openings = " + _tval(openings) + "\n"
    t += f'metadata/modules = "{",".join(ids)}"\n'
    return t

def _marker(name, kind, pos, aim_at=None, extra=""):
    t = (f'[node name="{name}" type="Marker3D" parent="Markers"]\nposition = {_v(pos)}\n'
         f'script = ExtResource("marker")\nkind = "{kind}"\n')
    if aim_at is not None:
        t += f"aim = true\naim_at = {_v(aim_at)}\n"
    return t + extra


def _waypoint_anchors(m: dict, entry) -> list[str]:
    """A module's AnchorWaypoint* in number order (Waypoint, Waypoint2, ..., Waypoint10), reversed when
    the route enters by a socket nearer the last one (a stair entered from the top walks down)."""
    def num(a: str) -> int:
        tail = a[len("Waypoint"):]
        return int(tail) if tail.isdigit() else (1 if tail == "" else 10 ** 6)
    wps = sorted((a for a in m["anchors"] if a.startswith("Waypoint")), key=lambda a: (num(a), a))
    if entry is not None and len(wps) > 1:
        first, last = (m["xf"].point(m["anchors"][a]["pos"]) for a in (wps[0], wps[-1]))
        if math.dist(entry, last) < math.dist(entry, first):
            wps.reverse()
    return wps


def marker_sections(mods: dict, joins: list, route: list, order: list) -> list[tuple[str, str, str]]:
    """(name, kind, .tscn text) of every marker the scaffold writes under Markers."""
    out: list[tuple[str, str, str]] = []
    names: set[str] = set()

    def add(nm, kind, text, dup_msg=None):
        if nm in names:
            raise SystemExit(dup_msg or f"duplicate marker name {nm}")
        names.add(nm)
        out.append((nm, kind, text))

    def socket_between(a, b):   # world position of a's socket joined to b, or None
        for j in joins:
            if (j["a"], j["b"]) in ((a, b), (b, a)):
                sk = j["sa"] if j["a"] == a else j["sb"]
                return mods[a]["xf"].point(mods[a]["sockets"][sk]["pos"])
        return None

    first = mods[route[0]]
    sp = first["xf"].point(first["anchors"]["Waypoint"]["pos"])
    look_to = socket_between(route[0], route[1]) if len(route) > 1 else None
    add("Spawn", "spawn", _marker("Spawn", "spawn", sp, look_to))
    i = 0
    for ri, k in enumerate(route[1:], 1):
        m = mods[k]
        for an in _waypoint_anchors(m, socket_between(k, route[ri - 1])):
            i += 1
            nm = f'{an}_{k}'
            add(nm, "waypoint", _marker(nm, "waypoint", m["xf"].point(m["anchors"][an]["pos"]), extra=f"order = {i}\n"),
                f"route visits {k} twice; give the second visit its own waypoint by hand")
    for k in order:
        m = mods[k]
        for an, a in m["anchors"].items():
            if not an.startswith("View") or "aim_at" not in a:
                continue
            nm = f'Shot_{k}_{an[4:]}'
            add(nm, "shot", _marker(nm, "shot", m["xf"].point(a["pos"]), m["xf"].point(a["aim_at"]),
                                    extra=f'note = "{k}: module view {an}"\n'))
    for j in joins:
        for cam_id, sock in ((j["a"], j["sa"]), (j["b"], j["sb"])):
            m = mods[cam_id]
            other = j["b"] if cam_id == j["a"] else j["a"]
            s = m["sockets"][sock]
            S = m["xf"] * Xf(s["yaw"], s["pos"])
            # how far the module extends inward from this socket (its bounds along +Z of the socket)
            mn, mx = m["meta"]["bounds_min"], m["meta"]["bounds_max"]
            inv = Xf(s["yaw"], s["pos"]).inv()
            depth = max(inv.point((x, s["pos"][1], z))[2] for x in (mn[0], mx[0]) for z in (mn[2], mx[2]))
            back = max(1.2, min(2.6, depth * 0.75))
            cam = S.point((0.35, 1.62, back))
            tgt = S.point((0.0, 1.1, -0.6))
            nm = f'ShotJoin_{cam_id}-{sock}_{other}'
            add(nm, "shot", _marker(nm, "shot", cam, tgt, extra=f'note = "join {j["a"]}.{j["sa"]} - {j["b"]}.{j["sb"]}, seen from {cam_id}"\n'))
    return out

# ---------------------------------------------------------------- landscapes (Terrain shape "map")


def _height_sampler(terrain: dict | None):
    """(x, z) world -> ground height (m) from the layout's [terrain] height_map (a .r16 written by
    `wander landform`, with its .json sidecar), or None. Bilinear, like core/kit/terrain.gd; it leaves
    out the Terrain's small `relief` noise, so a marker can sit a few cm off the drawn ground."""
    if not terrain or terrain.get("shape") != "map" or not terrain.get("height_map"):
        return None
    import array
    import json
    r16 = ROOT / terrain["height_map"][6:]
    meta = json.loads(r16.with_suffix(".json").read_text())
    n, size, lo, hi = int(meta["px"]), float(meta["size_m"]), float(meta["min"]), float(meta["max"])
    a = array.array("H")
    a.frombytes(r16.read_bytes())
    cx, cz = (float(c) for c in terrain.get("center", [0.0, 0.0]))
    res = size / n
    horizon = float(terrain.get("horizon", 3000.0))
    if n < 2:
        raise SystemExit(f"{r16}: a height map needs at least 2 x 2 pixels")

    def h(x: float, z: float) -> float:
        fx = min(max((x - cx + size / 2) / res - 0.5, 0.0), n - 1.001)
        fz = min(max((z - cz + size / 2) / res - 0.5, 0.0), n - 1.001)
        i, j = int(fx), int(fz)
        u, v = fx - i, fz - j
        k = j * n + i
        q = (a[k] * (1 - u) + a[k + 1] * u) * (1 - v) + (a[k + n] * (1 - u) + a[k + n + 1] * u) * v
        # Snowfield sinks the ground toward the horizon (snowfield.gd _sample): ~0.46 m at the corner
        # of a 480 m square with horizon 3000
        sink = ((x - cx) ** 2 + (z - cz) ** 2) / (horizon * horizon) * horizon * 0.012
        return lo + q / 65535.0 * (hi - lo) - sink
    return h


def _at3(at, ground, what: str) -> tuple:
    """A layout `at`: [x, y, z] as given, or [x, z] standing on the height map."""
    if len(at) == 3:
        return tuple(float(c) for c in at)
    if ground is None:
        raise SystemExit(f"{what}: `at = [x, z]` needs [terrain] shape = \"map\" with a height_map; else give [x, y, z]")
    return (float(at[0]), ground(float(at[0]), float(at[1])), float(at[1]))


_PREFAB_FIRST = ("outdoor", "landmarks", "nature", "ambient")


class _PrefabDirs:
    """The named directories first, then every other folder of assets/shared/prefabs/ (new kits)."""
    def __iter__(self):
        base = ROOT / "assets/shared/prefabs"
        rest = sorted(d.name for d in base.iterdir() if d.is_dir() and d.name not in _PREFAB_FIRST)
        return iter([*_PREFAB_FIRST, *rest])


PREFAB_DIRS = _PrefabDirs()


def prop_path(nm: str, place: Path, what: str) -> str:
    """A [[prop]] `scene`: a res:// path, ./file.tscn in the place folder, or a prefab name looked up in
    assets/shared/prefabs/{outdoor,landmarks,nature,ambient}/."""
    if nm.startswith("res://"):
        path = nm
    elif nm.startswith("./"):
        path = res_path(place / nm[2:])
    else:
        stem = nm if nm.endswith(".tscn") else nm + ".tscn"
        hit = next((ROOT / "assets/shared/prefabs" / d_ / stem for d_ in PREFAB_DIRS
                    if (ROOT / "assets/shared/prefabs" / d_ / stem).exists()), None)
        if hit is None:
            raise SystemExit(f"{what}: no prefab {nm} (looked in assets/shared/prefabs/{{{','.join(PREFAB_DIRS)}}}/)")
        path = res_path(hit)
    if not (ROOT / path[6:]).exists():
        raise SystemExit(f"{what}: no scene {path}")
    return path


def _smooth(e0, e1, a):
    t = min(max((a - e0) / (e1 - e0), 0.0), 1.0)
    return t * t * (3 - 2 * t)


def padded_ground(base, pads: list, falloff: float):
    """`base` (x, z) -> height with Terrain's `pads` applied (core/kit/terrain.gd _sample): inside each
    rect (x0, z0, x1, z1, y) the ground is held at y, blending back over `falloff` m; the strongest pad wins."""
    if base is None or not pads:
        return base

    def h(x: float, z: float) -> float:
        v = base(x, z)
        w, py = 0.0, 0.0
        for x0, z0, x1, z1, y in pads:
            dx, dz = max(x0 - x, x - x1, 0.0), max(z0 - z, z - z1, 0.0)
            pw = 1.0 - _smooth(0.0, max(falloff, 0.01), math.hypot(dx, dz))
            if pw > w:
                w, py = pw, y
        return v + (py - v) * w
    return h


def _rot_rect(cx: float, cz: float, yaw: float, lx0: float, lz0: float, lx1: float, lz1: float):
    """World AABB (x0, z0, x1, z1) of a local rect turned by yaw about (cx, cz)."""
    xf = Xf(yaw)
    pts = [xf.rot((x, 0.0, z)) for x in (lx0, lx1) for z in (lz0, lz1)]
    return (cx + min(p[0] for p in pts), cz + min(p[2] for p in pts), cx + max(p[0] for p in pts), cz + max(p[2] for p in pts))


def _vec2(v):
    """[w, d], (w, d), a number or "Vector2(w, d)" -> (w, d) floats, else None."""
    if isinstance(v, (list, tuple)) and len(v) >= 2:
        return float(v[0]), float(v[1])
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        return float(v), float(v)
    if isinstance(v, str):
        m_ = re.findall(_NUM, v.replace("Vector2", ""))
        if len(m_) >= 2:
            return float(m_[0]), float(m_[1])
    return None


def _gd_value(v, what: str) -> str:
    """A TOML value as a Godot .tscn literal, for [[prop]] `set`."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return repr(v)
    if isinstance(v, str):
        return v if re.match(r"^[A-Za-z_][A-Za-z0-9_]*\(|^\[|^\"|^&|^\^", v) else json.dumps(v)
    if isinstance(v, list) and v and all(isinstance(c, (int, float)) and not isinstance(c, bool) for c in v) and len(v) in (2, 3):
        return f"Vector{len(v)}({', '.join(repr(float(c)) for c in v)})"
    if isinstance(v, list) and v and all(isinstance(c, list) and len(c) == 3 for c in v):
        return "PackedVector3Array(" + ", ".join(repr(float(c)) for pt in v for c in pt) + ")"
    raise SystemExit(f"{what}: `set` value {v!r} is not a number, bool, vector, list of [x, y, z] points or Godot literal string")


def plan_props(L: dict, place: Path, ground) -> list[dict]:
    """[[prop]] records: scene path, position, yaw, and the ground pads a landmark needs.
    Position: `pos = [x, y, z]` as given; `at = [x, z]` stands on the height map (plus `y`, default 0);
    neither = the origin (a non-spatial prefab such as ambient/wind.tscn, or a hand-made sub-scene).
    A prefab whose root has `metadata/pad` (the landmarks) placed with `at` gets a Terrain pad of that
    size at its level (the mean ground over the pad, or `level = y`), so the ground is flat under it and
    the prop stands on it; `pad = [w, d]` sets one for any prop, `pad = false` none. A bridge
    (lm_stone_bridge: metadata span_axis / abutments_x) gets two 8 x 8 m pads at its ends, at one
    level: the mean of the two lips (or `level`), and the lips' heights are printed."""
    out = []
    for pi, pr in enumerate(L.get("prop", [])):
        what = f"[[prop]] {pr.get('name', pi)}"
        path = prop_path(pr["scene"], place, what)
        meta = read_root_meta(ROOT / path[6:])
        yaw = float(pr.get("yaw", 0.0))
        rec = {"name": pr.get("name", f"{Path(path).stem}_{pi}"), "path": path, "yaw": yaw, "pads": [], "clear": []}
        # `set = { key = value }`: extra properties written on the instance as given (numbers, bools,
        # [x, y] / [x, y, z] vectors, lists of [x, y, z] points, or a string holding a Godot literal)
        rec["nav_partition"] = meta.get("nav_partition")
        rec["set"] = [(k, _gd_value(v, what)) for k, v in (pr.get("set") or {}).items()]
        dy = float(pr.get("y", 0.0))
        if "pos" in pr and "at" in pr:
            raise SystemExit(f"{what}: give `pos` = [x, y, z] or `at` = [x, z], not both")
        if "pos" in pr:
            rec["pos"] = tuple(float(c) for c in pr["pos"])
            if len(rec["pos"]) != 3:
                raise SystemExit(f"{what}: `pos` is [x, y, z]; use `at = [x, z]` to stand it on the ground")
        elif "at" in pr:
            at = pr["at"]
            if len(at) == 3:
                rec["pos"] = tuple(float(c) for c in at)
            else:
                if ground is None:
                    raise SystemExit(f"{what}: `at = [x, z]` needs [terrain] shape = \"map\" with a height_map; else give [x, y, z]")
                x, z = float(at[0]), float(at[1])
                pad = pr.get("pad", True)
                bridge = "abutments_x" in meta and pad is not False
                if bridge:
                    a = float(meta["abutments_x"])
                    along_x = str(meta.get("span_axis", "X")).upper() == "X"
                    ends = []
                    for sgn in (-1, 1):
                        lx, lz = (sgn * (a + 4.0), 0.0) if along_x else (0.0, sgn * (a + 4.0))
                        ex, _, ez = Xf(yaw).rot((lx, 0.0, lz))
                        ends.append((x + ex, z + ez, lx, lz))
                    lips = [ground(ex, ez) for ex, ez, _, _ in ends]
                    level = float(pr["level"]) if "level" in pr else sum(lips) / 2
                    for ex, ez, lx, lz in ends:
                        rec["pads"].append((*_rot_rect(x, z, yaw, lx - 4, lz - 4, lx + 4, lz + 4), level))
                    rec["pos"] = (x, level - float(meta.get("deck_y", 0.0)) + dy, z)
                    rec["note"] = (f"{rec['name']} (a bridge): lips at {lips[0]:.1f} / {lips[1]:.1f} m, deck at {level:.1f} m; "
                                   f"its two end pads hold the ground at the deck" +
                                   (f" (a lip moves {max(abs(l - level) for l in lips):.1f} m: carve or raise it in landform)"
                                    if max(abs(l - level) for l in lips) > 1.0 else ""))
                else:
                    psz = _vec2(pr.get("pad")) if isinstance(pr.get("pad"), list) else _vec2(meta.get("pad"))
                    if psz is not None and pad is not False:
                        w, dd = psz
                        r = _rot_rect(x, z, yaw, -w / 2, -dd / 2, w / 2, dd / 2)
                        samples = [ground(x + u * (r[2] - r[0]) / 2, z + v * (r[3] - r[1]) / 2) for u in (-0.8, 0, 0.8) for v in (-0.8, 0, 0.8)]
                        level = float(pr["level"]) if "level" in pr else sum(samples) / len(samples)
                        rec["pads"].append((*r, level))
                        rec["pos"] = (x, level + dy, z)
                        spread = max(samples) - min(samples)
                        if spread > 4.0:
                            rec["note"] = (f"{rec['name']}: the ground under its {w:.0f} x {dd:.0f} m pad spans {spread:.1f} m; "
                                           f"the pad cuts and fills it to {level:.1f} m (a bank shows round it)")
                    else:
                        rec["pos"] = (x, ground(x, z) + dy, z)
        else:
            rec["pos"] = None
        if rec["pos"] is not None:
            px, py, pz = rec["pos"]
            if rec["pads"]:
                rec["clear"] = [(r[0] - 1, py, r[1] - 1, r[2] - r[0] + 2, r[3] - r[1] + 2) for r in rec["pads"]]
            elif meta.get("landmark") and _vec2(meta.get("pad")):
                w, dd = _vec2(meta["pad"])
                r = _rot_rect(px, pz, yaw, -w / 2, -dd / 2, w / 2, dd / 2)
                rec["clear"] = [(r[0], py, r[1], r[2] - r[0], r[3] - r[1])]
            else:
                rec["clear"] = [(px - 1.2, py, pz - 1.2, 2.4, 2.4)]
        out.append(rec)
    return out



def _water_courses(L: dict) -> dict:
    """height.json's lakes and rivers (written by landform.py L.lake / L.river), by name."""
    t = L.get("terrain") or {}
    if t.get("shape") != "map" or not t.get("height_map"):
        return {"lakes": {}, "rivers": {}}
    meta = json.loads((ROOT / t["height_map"][6:]).with_suffix(".json").read_text())
    return {"lakes": {d["name"]: d for d in meta.get("lakes", [])}, "rivers": {d["name"]: d for d in meta.get("rivers", [])}}


def water_nodes(L: dict, ground) -> list[tuple[str, str, list[tuple[str, str]]]]:
    """[[lake]] / [[river]] / [[fall]] -> (prefab, node name, [(property, .tscn value)]).
    [[lake]] name = "<L.lake name>" (or at = [x, z] + level): a WaterLake at the level, sill 0.3 (the
    landform's outlet sill is 0.2 under the level, so the fill stops there). [[river]] name = "<L.river
    name>" (or points = [[x, z], ...] + width + depth): a WaterRiver on the same course. [[fall]] river =
    "<name>" (or at = [x, z] + y): a WaterFall at the river's last point, facing along it. Other keys are
    passed to the node (clarity, speed, wade_depth, ...)."""
    if not any(k in L for k in ("lake", "river", "fall")):
        return []
    rec = _water_courses(L)
    out, used = [], set()

    def name_of(d, kind, i):
        nm = str(d.get("name", f"{kind.title()}{i + 1}"))
        nm = "".join(c if c.isalnum() or c in "_-" else "_" for c in nm)
        while nm in used:
            nm += "_"
        used.add(nm)
        return nm

    def rest(d, skip):
        return [(k, _tval(v)) for k, v in d.items() if k not in skip]

    for i, d in enumerate(L.get("lake", [])):
        r = rec["lakes"].get(d.get("name"), {})
        at = d.get("at", r.get("centre"))
        level = d.get("level", r.get("level"))
        if at is None or level is None:
            raise SystemExit(f"[[lake]] {d.get('name', i)}: give at = [x, z] and level, or the name of an L.lake "
                             f"in terrain/landform.py (recorded: {sorted(rec['lakes']) or 'none'})")
        props = [("position", _v((float(at[0]), float(level), float(at[1]))))]
        if "sill" not in d:
            props.append(("sill", "0.3"))
        out.append(("water_lake", name_of(d, "lake", i), props + rest(d, {"name", "at", "level"})))
    rivers = {}
    for i, d in enumerate(L.get("river", [])):
        r = rec["rivers"].get(d.get("name"), {})
        pts = d.get("points", r.get("points"))
        if not pts:
            raise SystemExit(f"[[river]] {d.get('name', i)}: give points = [[x, z], ...], or the name of an L.river "
                             f"in terrain/landform.py (recorded: {sorted(rec['rivers']) or 'none'})")
        width, depth = float(d.get("width", r.get("width", 3.0))), float(d.get("depth", r.get("depth", 0.3)))
        bed = r.get("bed") if "points" not in d else None
        rivers[str(d.get("name", i))] = (pts, depth, bed)
        props = [("points", "PackedVector3Array(%s)" % ", ".join(f"{_f(float(p[0]))}, 0, {_f(float(p[1]))}" for p in pts)),
                 ("width", _f(width)), ("depth", _f(depth))]
        out.append(("water_river", name_of(d, "river", i), props + rest(d, {"name", "points", "width", "depth"})))
    for i, d in enumerate(L.get("fall", [])):
        props = []
        if "river" in d:
            rv = rivers.get(str(d["river"]))
            if rv is None:
                raise SystemExit(f"[[fall]] {d.get('name', i)}: no [[river]] named {d['river']!r} in the layout")
            pts, depth, bed = rv
            (ax, az), (bx, bz) = pts[-2], pts[-1]
            y = (bed[-1] + depth) if bed else (ground(bx, bz) if ground else 0.0) + depth
            props.append(("position", _v((float(bx), float(y), float(bz)))))
            yaw = math.degrees(math.atan2(-(bx - ax), -(bz - az)))   # the water leaves toward the node's -Z
            props.append(("rotation_degrees", f"Vector3(0, {_f(yaw)}, 0)"))
        elif "at" in d:
            x, z = float(d["at"][0]), float(d["at"][1])
            y = float(d["y"]) if "y" in d else (ground(x, z) if ground else 0.0)
            props.append(("position", _v((x, y, z))))
            if "yaw" in d:
                props.append(("rotation_degrees", f"Vector3(0, {_f(float(d['yaw']))}, 0)"))
        else:
            raise SystemExit(f"[[fall]] {d.get('name', i)}: give river = \"<[[river]] name>\" or at = [x, z]")
        out.append(("water_fall", name_of(d, "fall", i), props + rest(d, {"name", "river", "at", "y", "yaw"})))
    return out


def landscape_markers(L: dict, ground) -> list[tuple[str, str, str]]:
    """[spawn], [[waypoint]] and [[shot]] tables (landscape places): positions [x, z] on the ground or
    [x, y, z]; spawn/shot `look` = [x, y, z] or [x, z] (1.6 m above the ground there)."""
    out = []
    eye = 1.62

    def look(v, what):
        p = _at3(v, ground, what)
        return (p[0], p[1] + (1.6 if len(v) == 2 else 0.0), p[2])
    sp = L["spawn"]
    out.append(("Spawn", "spawn", _marker("Spawn", "spawn", _at3(sp["at"], ground, "[spawn]"),
                                         look(sp["look"], "[spawn] look") if "look" in sp else None)))
    for i, w in enumerate(L.get("waypoint", []), 1):
        nm = w.get("name", f"Wp{i:02d}")
        out.append((nm, "waypoint", _marker(nm, "waypoint", _at3(w["at"], ground, f"waypoint {nm}"), extra=f"order = {i}\n")))
    for i, sh in enumerate(L.get("shot", []), 1):
        nm = sh.get("name", f"Shot{i:02d}")
        p = _at3(sh["at"], ground, f"shot {nm}")
        extra = 'note = "%s"\n' % sh["note"].replace("\\", "\\\\").replace('"', '\\"') if "note" in sh else ""
        if "fov" in sh:
            extra += f"fov = {_f(float(sh['fov']))}\n"
        out.append((nm, "shot", _marker(nm, "shot", (p[0], p[1] + (eye if len(sh["at"]) == 2 else 0.0), p[2]),
                                        look(sh["look"], f"shot {nm} look"), extra=extra)))
    return out

# ---------------------------------------------------------------- scaffold


def cmd_scaffold(args):
    d = PLACES / args.slug
    layout_path = Path(args.layout) if args.layout else d / "layout.toml"
    if not layout_path.exists():
        raise SystemExit(f"no layout file: {layout_path}")
    L = tomllib.loads(layout_path.read_text())
    out = d / "place.tscn"
    if args.markers and not out.exists():
        raise SystemExit(f"{out} does not exist; --markers updates a scaffolded place")
    # an existing place.tscn is rewritten only when nothing in it was edited since the last scaffold
    # (its metadata/scaffold_hash still matches), or with --force; see the end of this function

    mods: dict[str, dict] = {}
    order: list[str] = []
    joins: list[dict] = []
    ground_h = _height_sampler(L.get("terrain"))   # landscapes: (x, z) -> height map ground
    for m in L.get("module", []):
        mid = m["id"]
        if mid in mods:
            raise SystemExit(f"duplicate module id {mid}")
        info = read_module(find_module(m["scene"], d))
        if not re.fullmatch(r"[a-z][a-z0-9]*", mid):
            raise SystemExit(f"module id {mid!r}: lowercase letters and digits only (ids are joined with _ in node names)")
        node = mid
        if "join" not in m:
            if order and "at" not in m:
                raise SystemExit(f"module {mid}: only the first module may omit `join` without `at` "
                                 "(a landmark: `at = [x, z]` on the height map or [x, y, z], `yaw`)")
            xf = Xf(float(m.get("yaw", 0.0)), _at3(m["at"], ground_h, f"module {mid}") if "at" in m else (0.0, 0.0, 0.0))
        else:
            mine, other = m["join"].split()
            oid, osock = other.split(".")
            if oid not in mods:
                raise SystemExit(f"module {mid} joins {oid}, which is not defined above it")
            A, B = mods[oid], info
            if osock not in A["sockets"]:
                raise SystemExit(f"{oid} has no socket {osock} (has {', '.join(A['sockets'])})")
            if mine not in B["sockets"]:
                raise SystemExit(f"{mid} has no socket {mine} (has {', '.join(B['sockets'])})")
            sa, sb = A["sockets"][osock], B["sockets"][mine]
            for key in ("socket_kind", "socket_width", "socket_height"):
                if (sa[key] != sb[key]) if key == "socket_kind" else abs(sa[key] - sb[key]) > POS_TOL:
                    raise SystemExit(f"join {oid}.{osock} <-> {mid}.{mine}: {key} differs ({sa[key]} vs {sb[key]})")
            Sa, Sb = Xf(sa["yaw"], sa["pos"]), Xf(sb["yaw"], sb["pos"])
            xf = A["xf"] * Sa * Xf(180.0) * Sb.inv()
            joins.append({"a": oid, "sa": osock, "b": mid, "sb": mine, "leaf": m.get("leaf", "none")})
        info.update(id=mid, node=node, xf=xf, used=set(), caps=m.get("caps", {}))
        mods[mid] = info
        order.append(mid)
    for j in joins:
        for mid_, sn_ in ((j["a"], j["sa"]), (j["b"], j["sb"])):
            if sn_ in mods[mid_]["used"]:
                raise SystemExit(f"socket {mid_}.{sn_} is joined twice")
            mods[mid_]["used"].add(sn_)

    # verify every join numerically (the solve is exact; this guards against parser/sign mistakes)
    for j in joins:
        A, B = mods[j["a"]], mods[j["b"]]
        ga = A["xf"] * Xf(A["sockets"][j["sa"]]["yaw"], A["sockets"][j["sa"]]["pos"])
        gb = B["xf"] * Xf(B["sockets"][j["sb"]]["yaw"], B["sockets"][j["sb"]]["pos"])
        if math.dist(ga.pos, gb.pos) > POS_TOL or abs(_yaw_norm(ga.yaw - gb.yaw - 180.0)) > YAW_TOL:
            raise SystemExit(f"internal: join {j} does not coincide")
    # conservative overlap: transformed bounds, shrunk by SHRINK
    boxes = {k: world_aabb(m["xf"], m["meta"]["bounds_min"], m["meta"]["bounds_max"]) for k, m in mods.items()}
    errors = []
    ids = list(mods)
    for i, a in enumerate(ids):
        for b in ids[i + 1:]:
            (amn, amx), (bmn, bmx) = boxes[a], boxes[b]
            if all(amn[k] + SHRINK < bmx[k] - SHRINK and bmn[k] + SHRINK < amx[k] - SHRINK for k in range(3)):
                errors.append(f"bounds overlap: {a} {tuple(round(x, 2) for x in amn)}..{tuple(round(x, 2) for x in amx)}"
                              f" and {b} {tuple(round(x, 2) for x in bmn)}..{tuple(round(x, 2) for x in bmx)}")
    # unused sockets that coincide with another module's socket (an un-declared loop) or face into its bounds
    warnings = []
    for k, m in mods.items():
        for sn, s in m["sockets"].items():
            if sn in m["used"]:
                continue
            g = m["xf"] * Xf(s["yaw"], s["pos"])
            probe = g.point((0, 1.0, -0.3))   # 30 cm outside the socket, 1 m up
            for k2, (mn, mx) in boxes.items():
                if k2 != k and all(mn[i] - 0.01 <= probe[i] <= mx[i] + 0.01 for i in range(3)):
                    warnings.append(f"capped socket {k}.{sn} opens against {k2} (a cap inside a wall, or a missing join)")
    if errors:
        raise SystemExit("refused:\n  " + "\n  ".join(errors))

    for m in L.get("module", []):
        for k in ("route", "environment", "title", "look"):
            if k in m:
                raise SystemExit(f"module {m['id']} has a `{k}` key: in TOML, top-level keys must come before the first [[module]]")
    route = L.get("route", order)
    for r in route:
        if r not in mods:
            raise SystemExit(f"route: unknown module {r}")
    # [[prop]]s (landmark pads need the ground) and the ground the markers stand on: the height map
    # with every Terrain pad (module contacts and landmark pads) applied, as Terrain draws it
    props = plan_props(L, d, ground_h)
    world_pads = [p_ for r in props for p_ in r["pads"]]
    for k in order:
        m = mods[k]
        for g in m["grounds"]:
            (x0, y0, z0), (x1, y1, z1) = world_aabb(m["xf"], (g["pos"][0] - g["size"][0] / 2, g["pos"][1], g["pos"][2] - g["size"][1] / 2),
                                                    (g["pos"][0] + g["size"][0] / 2, g["pos"][1], g["pos"][2] + g["size"][1] / 2))
            world_pads.append((x0, z0, x1, z1, y0))
    pad_falloff = float((L.get("terrain") or {}).get("pad_falloff", 6.0))
    marker_ground = padded_ground(ground_h, world_pads, pad_falloff)

    if args.markers:
        if "spawn" in L:
            return rewrite_landscape_markers(out, landscape_markers(L, marker_ground))
        return rewrite_markers(out, mods, joins, route, order)

    d.mkdir(parents=True, exist_ok=True)
    # look
    env_name = L.get("environment")
    env_meta = {}
    look_override = None
    if env_name:
        env_path = env_file(env_name)
        env_meta = read_root_meta(env_path)
        lo_ = L.get("look")
        if isinstance(lo_, str) and lo_.endswith(".tres"):
            # a place-local copy of the preset's look (sun angle, exposure, ...): the Environment's `looks`
            # entry for its state points at it
            look_override = lo_ if lo_.startswith("res://") else res_path(d / lo_.removeprefix("./"))
            if not (ROOT / look_override[6:]).exists():
                raise SystemExit(f"look {lo_}: no file {look_override}")
            st = re.search(r'^state = "([^"]+)"', env_path.read_text(), re.M)
            if not st:
                raise SystemExit(f"look {lo_}: {env_path.name} has no `state`; can't tell which look to replace")
            look_override = (st.group(1), look_override)
        elif "look" in L or "sun" in L:
            print("warning: `environment` owns sky, sun and look; `look` (unless a path to a place-local "
                  "look .tres) and [sun] are ignored")
    else:
        look = L.get("look", "interior_night")
        look_src = ROOT / "core" / "look" / f"{look}.tres"
        if not look_src.exists():
            raise SystemExit(f"unknown look {look}")
        if not (d / "look.tres").exists() or args.force:
            shutil.copy(look_src, d / "look.tres")

    # ---- write the scene
    ext: list[str] = []
    ids_by_path: dict[str, str] = {}

    def ext_id(kind: str, path: str, hint: str) -> str:
        if path in ids_by_path:
            return ids_by_path[path]
        rid = hint
        n = 2
        while rid in ids_by_path.values():
            rid = f"{hint}{n}"; n += 1
        ids_by_path[path] = rid
        ext.append(f'[ext_resource type="{kind}" path="{path}" id="{rid}"]')
        return rid

    ext_id("Script", "res://core/place.gd", "place")
    ext_id("Script", "res://core/kit/markers.gd", "marker")
    ext_id("Script", DOORWAY, "doorway")
    if env_name:
        envr = ext_id("PackedScene", res_path(env_path), "environment")
    else:
        ext_id("Environment", f"res://places/{args.slug}/look.tres", "look")
    trim = ext_id("Material", L.get("trim", DEF_TRIM), "trim")
    leafm = ext_id("Material", L.get("leaf_material", DEF_LEAF), "leafmat")
    knob = ext_id("Material", DEF_KNOB, "knob")
    for k in order:
        mods[k]["rid"] = ext_id("PackedScene", res_path(mods[k]["path"]), "m_" + mods[k]["path"].stem)
    ground = L.get("ground")
    if ground:
        gmat = ext_id("Material", ground["material"], "ground")
    terrain = L.get("terrain")
    if terrain is not None:
        terrain = dict(terrain)
        tr_ext = ext_id("Script", "res://core/kit/terrain.gd", "terrain")
        if "material" not in terrain and env_meta.get("ground_material"):
            terrain["material"] = env_meta["ground_material"]
        terrain.setdefault("footstep", env_meta.get("ground_footstep", "grass"))
        terrain.setdefault("shape", env_meta.get("ground_shape", "field"))
        for k in list(terrain):
            v = terrain[k]
            if isinstance(v, str) and v.startswith("res://") and v.endswith(".tres"):
                terrain[k] = ("ext", ext_id("Material", v, "t_" + k))
    facades = L.get("facade", [])
    if facades:
        fac_ext = ext_id("Script", "res://core/kit/facade.gd", "facade")
        for fc in facades:
            for k in list(fc):
                v = fc[k]
                if isinstance(v, str) and v.startswith("res://") and v.endswith(".tres"):
                    fc[k] = ("ext", ext_id("Material", v, "f_" + k))

    title = L.get("title", args.slug)
    body: list[str] = []
    root_t = f'[node name="{_camel(title) or "Place"}" type="Node3D"]\nscript = ExtResource("place")\ntitle = "{title}"\n'
    # frame time (MODULES.md "Frame time"): the 64x64 fog grid, a cheaper soft-shadow filter, and
    # ModuleLights' shadow fade
    root_t += "vfog_grid = Vector2i(64, 64)\nshadow_filter = 1\n"
    ext_id("Script", "res://core/kit/module_lights.gd", "module_lights")
    navp = [int(m["meta"]["nav_partition"]) for m in mods.values() if "nav_partition" in m["meta"]]
    navp += [int(r["nav_partition"]) for r in props if r.get("nav_partition") is not None]   # e.g. the orrery's stacked stairs
    if navp:   # a module that needs another navmesh partition for `walk` (e.g. out_tower's spiral stair)
        root_t += f"metadata/nav_partition = {min(navp)}\n"
    if (L.get("terrain") or {}).get("shape") == "map":
        # landscapes: `walk` bakes at 0.25 m from colliders only (core/harness/harness.gd _bake_walk_region)
        # [terrain] nav_cell = 0.2 for narrow decks and bridges (slower bake)
        root_t += f"metadata/nav_cell = {float(L['terrain'].get('nav_cell', 0.25))}\nmetadata/nav_parse = 1\n"
    body.append(root_t)
    body.append('[node name="ModuleLights" type="Node" parent="."]\nscript = ExtResource("module_lights")\n')
    if env_name:
        t_env = f'[node name="Environment" parent="." instance=ExtResource("{envr}")]\n'
        if look_override:
            lid = ext_id("Environment", look_override[1], "look_override")
            t_env += f'looks = {{"{look_override[0]}": ExtResource("{lid}")}}\n'
        body.append(t_env)
    else:
        body.append('[node name="WorldEnvironment" type="WorldEnvironment" parent="."]\nenvironment = ExtResource("look")\n')
    sun = None if env_name else L.get("sun")
    if sun:
        body.append('[node name="Sun" type="DirectionalLight3D" parent="."]\n'
                    f'rotation_degrees = Vector3({_f(-float(sun.get("pitch", 20)))}, {_f(float(sun.get("yaw", 0)))}, 0)\n'
                    f'light_color = Color({", ".join(_f(c) for c in sun.get("color", [1, 0.9, 0.8]))}, 1)\n'
                    f'light_energy = {_f(float(sun.get("energy", 0.5)))}\nshadow_enabled = {"true" if sun.get("shadows", True) else "false"}\n')
    if ground:
        gs = float(ground.get("size", 80)); gy = float(ground.get("y", -0.1))
        body.append('[node name="Ground" type="CSGBox3D" parent="."]\n'
                    f'position = Vector3(0, {_f(gy - 0.1)}, 0)\nuse_collision = true\nsize = Vector3({_f(gs)}, 0.2, {_f(gs)})\n'
                    f'material = ExtResource("{gmat}")\nmetadata/footstep = "{ground.get("footstep", "gravel")}"\n')

    if terrain is not None:
        pads = []
        worn_rects = []   # outdoor modules' ground contacts (world x0, z0, x1, z1) for `worn`
        for k in order:
            m = mods[k]
            for g in m["grounds"]:
                (x0, y0, z0), (x1, y1, z1) = world_aabb(m["xf"], (g["pos"][0] - g["size"][0] / 2, g["pos"][1], g["pos"][2] - g["size"][1] / 2),
                                                        (g["pos"][0] + g["size"][0] / 2, g["pos"][1], g["pos"][2] + g["size"][1] / 2))
                pads.append(f"AABB({_f(x0)}, {_f(y0)}, {_f(z0)}, {_f(x1 - x0)}, 0, {_f(z1 - z0)})")

        for k in order:   # worn: a patch at each socket of an outdoor module (gates, path ends, doors)
            m = mods[k]
            if m["meta"]["indoor"]:
                continue
            for sn, sk in m["sockets"].items():
                g = m["xf"] * Xf(sk["yaw"], sk["pos"])
                hw = sk["socket_width"] / 2 + 0.3
                pts = [g.point((x, 0, z)) for x in (-hw, hw) for z in (-1.2, 1.2)]
                worn_rects.append((min(p[0] for p in pts), min(p[2] for p in pts), max(p[0] for p in pts), max(p[2] for p in pts)))
        cxz = terrain.pop("center", [0.0, 0.0])   # island/field centre (world XZ); pads and clear are local to it
        worn = float(terrain.pop("worn", 0.0))   # paint layer B round each outdoor module socket, grown by this (m)
        for key in ("patches_b", "patches_c"):
            rects = [list(map(float, r)) for r in terrain.get(key, [])]
            if key == "patches_b" and worn > 0:
                for x0, z0, x1, z1 in worn_rects:
                    rects.append([x0 - worn, z0 - worn, x1 - x0 + 2 * worn, z1 - z0 + 2 * worn])
            if rects:
                terrain[key] = ("raw", "Array[Rect2]([%s])" % ", ".join(
                    f"Rect2({_f(r[0] - cxz[0])}, {_f(r[1] - cxz[1])}, {_f(r[2])}, {_f(r[3])})" for r in rects))
        if "props" in terrain:   # prefab names from assets/shared/prefabs/outdoor/, or res:// paths
            ids = []
            for nm in terrain["props"]:
                path = nm if nm.startswith("res://") else f"res://assets/shared/prefabs/outdoor/{nm}.tscn"
                if not (ROOT / path[6:]).exists():
                    raise SystemExit(f"[terrain] props: no prefab {path}")
                ids.append(f'ExtResource("{ext_id("PackedScene", path, "pf_" + Path(path).stem)}")')
            terrain["props"] = ("raw", "Array[PackedScene]([%s])" % ", ".join(ids))
        if "grass_textures" in terrain:   # card images: nature texture names (moor_grass, heather_clump) or res:// paths
            ids = []
            for nm in terrain["grass_textures"]:
                path = nm if nm.startswith("res://") else f"res://assets/shared/prefabs/nature/textures/{nm}.png"
                if not (ROOT / path[6:]).exists():
                    raise SystemExit(f"[terrain] grass_textures: no image {path}")
                ids.append(f'ExtResource("{ext_id("Texture2D", path, "gt_" + Path(path).stem)}")')
            terrain["grass_textures"] = ("raw", "Array[Texture2D]([%s])" % ", ".join(ids))
        def _loc(a):   # "AABB(x, y, z, ...)" world -> Terrain-local
            n = [float(v) for v in a[5:-1].split(",")]
            return f"AABB({_f(n[0] - cxz[0])}, {_f(n[1])}, {_f(n[2] - cxz[1])}, {_f(n[3])}, 0, {_f(n[5])})"
        for r in props:   # landmark pads (plan_props)
            for x0, z0, x1, z1, y in r["pads"]:
                pads.append(f"AABB({_f(x0)}, {_f(y)}, {_f(z0)}, {_f(x1 - x0)}, 0, {_f(z1 - z0)})")
        pads = [_loc(p_) for p_ in pads]
        holes = []   # buried modules: cut the terrain over their footprint (their contacts hold the ground round it)
        for k in order:
            if mods[k]["meta"].get("buried"):
                (x0, _, z0), (x1, _, z1) = boxes[k]
                holes.append(f"Rect2({_f(x0 + 0.1 - cxz[0])}, {_f(z0 + 0.1 - cxz[1])}, {_f(x1 - x0 - 0.2)}, {_f(z1 - z0 - 0.2)})")
        if holes and "holes" not in terrain:
            terrain["holes"] = ("raw", "Array[Rect2]([%s])" % ", ".join(holes))
        t = '[node name="Ground" type="Node3D" parent="."]\n'
        if cxz != [0.0, 0.0] and cxz != [0, 0]:
            t += f"position = Vector3({_f(float(cxz[0]))}, 0, {_f(float(cxz[1]))})\n"
        t += 'script = ExtResource("%s")\n' % tr_ext
        for k, v in terrain.items():
            if k == "nav_cell":   # a walk setting, written on the root as metadata
                continue
            t += f"{k} = {_tval(v)}\n"
        if pads and "pads" not in terrain:
            t += "pads = Array[AABB]([%s])\n" % ", ".join(pads)
        if "clear" not in terrain:
            cl = []
            for k in order:
                if mods[k]["meta"].get("buried"):
                    continue   # underground (its Ground* contacts cover the roof): grass and plants may grow on top
                (x0, y0, z0), (x1, y1, z1) = boxes[k]
                cl.append(_loc(f"AABB({_f(x0 - 0.5)}, {_f(y0)}, {_f(z0 - 0.5)}, {_f(x1 - x0 + 1)}, 0, {_f(z1 - z0 + 1)})"))
            for r in props:   # hand-placed props keep grass and scatter off them too (landmarks: their pad)
                for x0, y0, z0, w0, d0 in r["clear"]:
                    cl.append(_loc(f"AABB({_f(x0)}, {_f(y0)}, {_f(z0)}, {_f(w0)}, 0, {_f(d0)})"))
            t += "clear = Array[AABB]([%s])\n" % ", ".join(cl)
        body.append(t)
    tls = L.get("treeline")
    if tls is not None:
        tle = ext_id("Script", "res://core/kit/treeline.gd", "treeline")
        for i, tl in enumerate(tls if isinstance(tls, list) else [tls]):   # [treeline] or [[treeline]] (islets)
            tl = dict(tl)
            tc = tl.pop("center", [0.0, 0.0])
            nm = tl.pop("name", "Treeline" if i == 0 else f"Treeline{i + 1}")
            t = (f'[node name="{nm}" type="Node3D" parent="."]\nposition = Vector3({_f(float(tc[0]))}, 0, {_f(float(tc[1]))})\n'
                 f'script = ExtResource("{tle}")\n')
            for k, v in tl.items():
                t += f"{k} = {_tval(v)}\n"
            body.append(t)

    fls = L.get("farland")   # [[farland]]: core/kit/farland.gd ranges beyond the walkable land (OUTDOORS.md "Vistas")
    if fls is not None:
        fle = ext_id("Script", "res://core/kit/farland.gd", "farland")
        for i, fl in enumerate(fls if isinstance(fls, list) else [fls]):
            fl = dict(fl)
            fc = fl.pop("center", [0.0, 0.0])
            nm = fl.pop("name", "FarLand" if i == 0 else f"FarLand{i + 1}")
            t = (f'[node name="{nm}" type="Node3D" parent="."]\nposition = Vector3({_f(float(fc[0]))}, 0, {_f(float(fc[1]))})\n'
                 f'script = ExtResource("{fle}")\n')
            for k, v in fl.items():
                t += f"{k} = {_tval(v)}\n"
            body.append(t)

    scs = L.get("scatter")   # [[scatter]]: NatureScatter (assets/shared/prefabs/nature/nature_scatter.gd) on the terrain
    if scs is not None:
        sce = ext_id("Script", "res://assets/shared/prefabs/nature/nature_scatter.gd", "nature_scatter")
        for i, sc in enumerate(scs if isinstance(scs, list) else [scs]):
            sc = dict(sc)
            c = sc.pop("center", [0.0, 0.0])
            nm = sc.pop("name", f"Scatter{i + 1}")
            ids = []
            for it in sc.pop("items"):   # nature prefab names, outdoor prefab names, or res:// paths
                path = it if it.startswith("res://") else next(
                    (f"res://assets/shared/prefabs/{d_}/{it}.tscn" for d_ in ("nature", "outdoor", *(x for x in PREFAB_DIRS if x not in ("nature", "outdoor")))
                     if (ROOT / "assets/shared/prefabs" / d_ / f"{it}.tscn").exists()), None)
                if path is None or not (ROOT / path[6:]).exists():
                    raise SystemExit(f"[[scatter]] {nm}: no prefab {it}")
                ids.append(f'ExtResource("{ext_id("PackedScene", path, "sc_" + Path(path).stem)}")')
            t = (f'[node name="{nm}" type="Node3D" parent="."]\nposition = Vector3({_f(float(c[0]))}, 0, {_f(float(c[1]))})\n'
                 f'script = ExtResource("{sce}")\nground = NodePath("../Ground")\nitems = Array[PackedScene]([{", ".join(ids)}])\n')
            if "weights" in sc:
                t += "weights = PackedFloat32Array(%s)\n" % ", ".join(_f(float(w)) for w in sc.pop("weights"))
            if "avoid" in sc:
                t += "avoid = Array[Rect2]([%s])\n" % ", ".join("Rect2(%s)" % ", ".join(_f(float(v)) for v in r) for r in sc.pop("avoid"))
            if "line" in sc:   # [[x, z], ...] relative to center: items set along it (nature_scatter.gd header)
                t += "line = PackedVector2Array(%s)\n" % ", ".join(f"{_f(float(p[0]))}, {_f(float(p[1]))}" for p in sc.pop("line"))
            for k, v in sc.items():
                t += f"{k} = {_tval(v)}\n"
            body.append(t)

    def doorway(name, parent, xf: Xf, s, depth_out, leaf, m_in=None, m_out=None):
        # casing (MODULES.md): each half of the reveal takes its own module's root `casing_material`,
        # else the layout's `trim`; a wall-less other side shares this module's casing
        def cas(m):
            c = m["meta"].get("casing_material") if m else None
            return ext_id("Material", c, "casing_" + Path(c).stem) if c else trim
        ci = cas(m_in)
        co = cas(m_out) if (m_out is not None and depth_out > 0) else ci
        # cap leaf, knob and plug fill: the module's root `leaf_material` / `knob_material` /
        # `plug_material`, else the layout's leaf, the default knob and the casing
        def own(key, dflt):
            c = m_in["meta"].get(key) if m_in else None
            return ext_id("Material", c, key.split("_")[0] + "_" + Path(c).stem) if c else dflt
        lf, kn = own("leaf_material", leafm), own("knob_material", knob)
        pl = own("plug_material", ci)
        return (f'[node name="{name}" type="Node3D" parent="{parent}"]\n'
                f'position = {_v(xf.pos)}\nrotation_degrees = Vector3(0, {_f(_yaw_norm(xf.yaw))}, 0)\n'
                f'script = ExtResource("doorway")\nwidth = {_f(s["socket_width"])}\nheight = {_f(s["socket_height"])}\n'
                f'depth_in = {_f(s["wall_depth"])}\ndepth_out = {_f(depth_out)}\nleaf = "{leaf}"\n'
                f'trim_material = ExtResource("{ci}")\n' + (f'trim_material_out = ExtResource("{co}")\n' if co != ci else '') +
                f'leaf_material = ExtResource("{lf}")\nknob_material = ExtResource("{kn}")\n' +
                (f'plug_material = ExtResource("{pl}")\n' if leaf == "plug" else ''))

    for k in order:
        m = mods[k]
        body.append(f'[node name="{m["node"]}" parent="." instance=ExtResource("{m["rid"]}")]\n'
                    f'position = {_v(m["xf"].pos)}\nrotation_degrees = Vector3(0, {_f(_yaw_norm(m["xf"].yaw))}, 0)\n')
        for sn, s in m["sockets"].items():
            if sn in m["used"] or s["wall_depth"] <= 0:
                continue   # wall-less (outdoor) sockets have nothing to close
            body.append(doorway(f"Cap{sn}", m["node"], Xf(s["yaw"], s["pos"]), s, 0.0, m["caps"].get(sn, m["meta"].get("cap_leaf", "fixed")), m))
    body.append('[node name="Joins" type="Node3D" parent="."]\n')
    for j in joins:
        A, B = mods[j["a"]], mods[j["b"]]
        sa, sb = A["sockets"][j["sa"]], B["sockets"][j["sb"]]
        # put the Doorway on the walled side so its +Z (depth_in) is the thicker wall
        if sa["wall_depth"] >= sb["wall_depth"]:
            g, s, other, m_in, m_out = A["xf"] * Xf(sa["yaw"], sa["pos"]), sa, sb, A, B
        else:
            g, s, other, m_in, m_out = B["xf"] * Xf(sb["yaw"], sb["pos"]), sb, sa, B, A
        jn = f'Join_{j["a"]}-{j["sa"]}_{j["b"]}-{j["sb"]}'
        if s["wall_depth"] <= 0 and other["wall_depth"] <= 0:
            continue   # `open` (or wall-less) on both sides: nothing to frame
        body.append(doorway(jn, "Joins", g, s, other["wall_depth"], "none", m_in, m_out))
        if bool(A["meta"]["indoor"]) != bool(B["meta"]["indoor"]):
            # the outdoors stays drawn while this doorway is on screen from inside (indoors.gd)
            w_, h_ = s["socket_width"], s["socket_height"]
            body.append(f'[node name="SkyPortal" type="VisibleOnScreenNotifier3D" parent="Joins/{jn}" groups=["sky_portals"]]\n'
                        f'aabb = AABB({_f(-w_ / 2)}, 0, -0.6, {_f(w_)}, {_f(h_)}, 1.2)\n')

    for fi, fc in enumerate(facades):
        body.append(facade_node(fi, fc, mods, joins, fac_ext, bool(env_name) and env_daylit(env_path)))

    # [[prop]]: hand-placed prefabs (scene = name in assets/shared/prefabs/outdoor/ or res:// path,
    # pos = [x, y, z] world, yaw = degrees)
    if props:
        body.append('[node name="Props" type="Node3D" parent="."]\n')
    for r in props:
        rid = ext_id("PackedScene", r["path"], "pf_" + Path(r["path"]).stem)
        t = f'[node name="{r["name"]}" parent="Props" instance=ExtResource("{rid}")]\n'
        if r["pos"] is not None:
            t += f'position = {_v(r["pos"])}\n'
        if r["yaw"]:
            t += f'rotation_degrees = Vector3(0, {_f(r["yaw"])}, 0)\n'
        t += "".join(f"{k} = {v}\n" for k, v in r.get("set", []))
        body.append(t)

    # [[lake]] / [[river]] / [[fall]]: the water kit (core/kit/water/, docs/recipes/water.md) on the courses
    # `wander landform` recorded with L.lake / L.river (height.json), matched by `name`; or given here
    water = water_nodes(L, ground_h)
    if water:
        body.append('[node name="Water" type="Node3D" parent="."]\n')
        for prefab, nm, props_ in water:
            wid = ext_id("PackedScene", f"res://assets/shared/prefabs/water/{prefab}.tscn", prefab)
            body.append(f'[node name="{nm}" parent="Water" instance=ExtResource("{wid}")]\n' +
                        "".join(f"{k} = {v}\n" for k, v in props_))

    # ---- markers
    msecs = landscape_markers(L, marker_ground) if "spawn" in L else marker_sections(mods, joins, route, order)
    names = {n for n, _, _ in msecs}
    i = sum(1 for _, kind, _ in msecs if kind == "waypoint")
    body.append('[node name="Markers" type="Node3D" parent="."]\n')
    body.extend(t for _, _, t in msecs)

    header = f"[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n"
    body[0] += f'{HASH_KEY} = "{HASH_SLOT}"\n'
    text = header + "\n".join(body)
    text = text.replace(HASH_SLOT, _scene_hash(text))
    if out.exists() and not args.force:
        old = out.read_text()
        if old == text:
            print(f"{out}: unchanged")
            for r in props:
                if r.get("note"):
                    print("  " + r["note"])
            return
        if not scene_unedited(old):
            hand = hand_edits(old, text)
            raise SystemExit(
                f"refused: {out} has edits made after the last scaffold" + (f" ({hand})" if hand else
                " (or was written before scaffold kept a hash)") + ", and a rewrite would lose them.\n"
                "  Move hand-made nodes into a sub-scene listed as a [[prop]] without a position "
                "(scene = \"./extras.tscn\"), put a changed look in the layout (look = \"./materials/<look>.tres\"), "
                "then `scaffold --force`.\n"
                + ("  Or `scaffold --markers` to only re-snap Spawn, waypoints and shots to the ground.\n" if "spawn" in L else ""))
    out.write_text(text)
    print(f"wrote {out}: {len(order)} modules, {len(joins)} joins, "
          f"{sum(1 for m in mods.values() for n, s in m['sockets'].items() if n not in m['used'] and s['wall_depth'] > 0)} caps, {sum(1 for n in names if n.startswith("Shot"))} shots, {i} waypoints")
    for w in warnings:
        print("warning:", w)
    for r in props:
        if r.get("note"):
            print("  " + r["note"])
    print(f"next: wander check {args.slug} && wander walk {args.slug} && wander shots {args.slug} --draft")

HASH_KEY = "metadata/scaffold_hash"
HASH_SLOT = "@SCAFFOLD_HASH@"


def _scene_hash(text: str) -> str:
    """Hash of a scene's text without its scaffold_hash line (what the scaffold wrote)."""
    import hashlib
    body = re.sub(rf'^{re.escape(HASH_KEY)} = "[^"\n]*"\n', "", text, flags=re.M)
    return hashlib.sha1(body.encode()).hexdigest()[:16]


def scene_unedited(text: str) -> bool:
    """True if a place.tscn is exactly as the scaffold last wrote it (its stored hash still matches)."""
    m = re.search(rf'^{re.escape(HASH_KEY)} = "([0-9a-f]+)"$', text, re.M)
    return bool(m) and m.group(1) == _scene_hash(text)


def hand_edits(old: str, new: str) -> str:
    """Which nodes differ between the scene on disk and a fresh scaffold, in a few words."""
    def nodes(t):
        out = {}
        for sec in _sections(t):
            if sec.startswith("[node "):
                h = dict(re.findall(r'(\w+)="([^"]*)"', sec.splitlines()[0]))
                out[(h.get("parent", ""), h.get("name"))] = re.sub(rf"^{re.escape(HASH_KEY)} = .*\n", "", sec, flags=re.M).strip()
        return out
    a, b = nodes(old), nodes(new)
    only = [k[1] for k in a if k not in b]
    changed = [k[1] for k in a if k in b and a[k] != b[k]]
    bits = []
    if only:
        bits.append("nodes not in the layout: " + ", ".join(only[:8]) + (" ..." if len(only) > 8 else ""))
    if changed:
        bits.append("nodes that differ from the layout: " + ", ".join(changed[:8]) + (" ..." if len(changed) > 8 else ""))
    return "; ".join(bits)


def rewrite_landscape_markers(out: Path, new: list) -> None:
    """`scaffold --markers` on a landscape: rewrite Spawn and the layout's waypoints and shots under
    Markers (standing on the current height map and pads); every other node, and markers not in the
    layout, stay as they are."""
    text = out.read_text()
    secs = _sections(text)
    hdr = lambda t: dict(re.findall(r'(\w+)="([^"]*)"', t.splitlines()[0])) if t.startswith("[node ") else None
    mid = re.search(r'path="res://core/kit/markers\.gd" id="([^"]+)"', "".join(secs))
    if not mid:
        raise SystemExit(f"refused: {out.name} has no ext_resource for res://core/kit/markers.gd")
    gen = {n for n, _, _ in new}
    fresh = [t.replace('ExtResource("marker")', f'ExtResource("{mid.group(1)}")') for _, _, t in new]
    fresh = [t if t.endswith("\n\n") else t + "\n" for t in fresh]
    res, placed, kept = [], False, 0
    for t in secs:
        h = hdr(t)
        if h and (h.get("parent") == "Markers" and h.get("name") in gen
                  or any(h.get("parent", "") == f"Markers/{n}" for n in gen)):
            continue
        if h and h.get("parent") == "Markers":
            kept += 1
        res.append(t)
        if h and h.get("name") == "Markers" and h.get("parent") == ".":
            res.extend(fresh)
            placed = True
    if not placed:
        raise SystemExit(f"refused: {out.name} has no Markers node")
    tail = len(text) - len(text.rstrip("\n"))
    out.write_text("".join(res).rstrip("\n") + "\n" * max(tail, 1))
    print(f"rewrote {out} markers: {len(fresh)} from the layout on the current ground, {kept} other markers kept")


def _sections(text: str) -> list[str]:
    """A .tscn split into sections, each starting at a `[` header line (the first may be the file head)."""
    out: list[str] = []
    in_str = False   # inside a multi-line string value (a note's text may hold a line starting with "[")
    for line in text.splitlines(keepends=True):
        if (line.startswith("[") and not in_str) or not out:
            out.append(line)
        else:
            out[-1] += line
        if (len(re.findall(r'(?<!\\)"', line)) % 2) == 1:
            in_str = not in_str
    return out


def rewrite_markers(out: Path, mods: dict, joins: list, route: list, order: list) -> None:
    """`scaffold --markers`: rewrite Spawn, the waypoints and the scaffold's surviving shots under Markers
    from the current module anchors (of the scene each instance points at, so a repointed copy counts);
    every other node, and hand-made markers, stay as they are."""
    text = out.read_text()
    secs = _sections(text)
    hdr = lambda t: dict(re.findall(r'(\w+)="([^"]*)"', t.splitlines()[0])) if t.startswith("[node ") else None
    # refuse if a module instance no longer sits where the layout puts it
    for k in order:
        m = mods[k]
        sec = next((t for t in secs if (h := hdr(t)) and h.get("name") == m["node"] and h.get("parent") == "."
                    and " instance=" in t.splitlines()[0]), None)
        if sec is None:
            raise SystemExit(f"refused: module instance {m['node']} is not in {out.name}")
        # an instance repointed at a copy (places/<slug>/modules/): use the copy's anchors
        rid = re.search(r'instance=ExtResource\("([^"]+)"\)', sec.splitlines()[0]).group(1)
        rp = re.search(r'path="res://([^"]+)" id="%s"' % re.escape(rid), "".join(secs))
        if rp and (ROOT / rp.group(1)).resolve() != m["path"].resolve():
            m["anchors"] = read_module(ROOT / rp.group(1))["anchors"]
        if re.search(r"^(transform|scale|quaternion|basis) = ", sec, re.M):
            raise SystemExit(f"refused: {m['node']} has a transform/scale edit; --markers needs position + rotation_degrees")
        props = {a: _value(b) for a, b in re.findall(r"^(position|rotation_degrees) = (.+)$", sec, re.M)}
        pos = props.get("position", (0.0, 0.0, 0.0)); rot = props.get("rotation_degrees", (0.0, 0.0, 0.0))
        yaw = rot[1]
        if (math.dist(pos, m["xf"].pos) > 0.002 or abs(_yaw_norm(yaw - m["xf"].yaw)) > YAW_TOL
                or abs(rot[0]) > YAW_TOL or abs(rot[2]) > YAW_TOL):
            raise SystemExit(f"refused: {m['node']} is at {pos} yaw {yaw}, the layout puts it at "
                             f"{tuple(round(c, 3) for c in m['xf'].pos)} yaw {_yaw_norm(m['xf'].yaw)}; "
                             "fix the layout (or the instance) first")
    new = marker_sections(mods, joins, route, order)
    gen = {n for n, _, _ in new}
    in_markers = lambda h: h and (h.get("parent") == "Markers" or h.get("parent", "").startswith("Markers/"))
    old_names = {h["name"] for t in secs if in_markers(h := hdr(t)) and h.get("parent") == "Markers"}
    # names the scaffold would generate for these modules: those no longer generated (a deleted anchor)
    # are dropped, not kept as hand-made
    idre = "|".join(re.escape(k) for k in mods)
    genre = re.compile(rf"Spawn|Waypoint\d*_({idre})|Shot_({idre})_\w+|ShotJoin_({idre})-\w+_({idre})")
    stale = [h["name"] for t in secs if in_markers(h := hdr(t)) and h.get("parent") == "Markers"
             and h["name"] not in gen and genre.fullmatch(h["name"])]
    drop = gen | set(stale)
    kept = [t for t in secs if in_markers(h := hdr(t)) and not (h.get("parent") == "Markers" and h["name"] in drop)
            and not any(h.get("parent") == f"Markers/{n}" for n in stale)]
    # Spawn and waypoints always; shots only if the place still has them (builders prune shots on purpose)
    fresh = [t for n, kind, t in new if kind != "shot" or n in old_names]
    hand_wp = [hdr(t)["name"] for t in kept if 'kind = "waypoint"' in t]
    mid = re.search(r'path="res://core/kit/markers\.gd" id="([^"]+)"', "".join(secs))
    if not mid:
        raise SystemExit(f"refused: {out.name} has no ext_resource for res://core/kit/markers.gd")
    fresh = [t.replace('ExtResource("marker")', f'ExtResource("{mid.group(1)}")') for t in fresh]
    fresh = [t if t.endswith("\n\n") else t + "\n" for t in fresh]
    res: list[str] = []
    placed = False
    for t in secs:
        h = hdr(t)
        if in_markers(h):
            continue
        res.append(t)
        if h and h.get("name") == "Markers" and h.get("parent") == ".":
            res.extend(fresh + kept)
            placed = True
    if not placed:
        raise SystemExit(f"refused: {out.name} has no Markers node")
    tail = len(text) - len(text.rstrip("\n"))   # keep the file's own trailing blank lines
    out.write_text("".join(res).rstrip("\n") + "\n" * tail)
    print(f"rewrote {out} markers: {sum(1 for t in fresh)} from anchors "
          f"({sum(1 for n, k, _ in new if k != "shot" and n not in old_names)} new, {sum(1 for n, k, _ in new if k == 'shot' and n not in old_names)} pruned shots left out), "
          f"{len(kept)} hand-made nodes kept")
    if stale:
        print(f"dropped markers whose anchors are gone: {', '.join(stale)}")
    if hand_wp:
        print(f"note: hand-made waypoints kept ({', '.join(hand_wp)}): check their `order` against the regenerated ones")

# ---------------------------------------------------------------- catalog: tools/wander/catalog.py


def register(sub):
    p = sub.add_parser("scaffold", help="write places/<slug>/place.tscn from layout.toml (again whenever it has no hand edits)")
    p.add_argument("slug")
    p.add_argument("--layout", help="layout file (default places/<slug>/layout.toml)")
    p.add_argument("--force", action="store_true", help="overwrite place.tscn even when it has hand edits (they are lost); "
                   "without hand edits scaffold rewrites it anyway")
    p.add_argument("--markers", action="store_true", help="only rewrite Spawn, waypoints and the surviving scaffold "
                   "shots under Markers (modules: from their anchors; landscapes: from the layout, on the current "
                   "height map); keeps every other edit")
    p.set_defaults(func=cmd_scaffold)
    from .catalog import add_parser
    add_parser(sub)
