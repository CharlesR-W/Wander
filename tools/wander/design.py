"""`wander design <slug> [--frames]`: the design page for a place, before anything is built in Godot.

Reads places/<slug>/design.toml (and every design-*.toml beside it, each shown as an alternative tab)
and writes places/<slug>/design/index.html: header, key art in route order, route diagram, to-scale
plan, sections, a walkable three.js greybox and the room lists. No Godot; no network at view time
(three.js is vendored in tools/design/vendor/ and copied beside the page). The schema, with a
commented example, is docs/DESIGN_FILE.md. Coordinates are place metres as in Godot: x east,
z south (north = -z), y up.

The page takes URL parameters: ?alt=<n> picks a tab, ?view=<name> puts the Walk camera at a view
(`space:<id>` or a [[view]] name), and &frame=1 hides everything but the 3D view. `--frames` uses
that with headless Chromium to write places/<slug>/design/frames/<view>.png (design-b.toml's under
frames/b/), for `wander concept <slug> "..." --ref <frame>`.
"""
from __future__ import annotations

import functools
import http.server
import json
import math
import os
import re
import shutil
import subprocess
import tempfile
import threading
import tomllib
from pathlib import Path

from .paths import ROOT, place_dir

TOOL = ROOT / "tools" / "design"
SIDES = ("N", "E", "S", "W")
OPP = {"N": "S", "S": "N", "E": "W", "W": "E"}
OUT = {"N": (0.0, -1.0), "S": (0.0, 1.0), "E": (1.0, 0.0), "W": (-1.0, 0.0)}   # outward normals (x, z)
KINDS = ("room", "corridor", "outdoor", "stair", "ramp", "deck")
LINK_KINDS = ("door", "open", "window")
DEFAULT_H = {"room": 2.6, "corridor": 2.5, "outdoor": 0.0, "stair": 2.4, "ramp": 2.4, "deck": 2.4}
MAX_GAP = 0.8      # spaces this close (wall thickness) count as sharing a wall
EPS = 0.01
BODY = (0.3, 1.7)  # height band above the feet that a wall must cover to block the walker
INSET = 0.45       # route points stand this far inside a space from the opening
CHROMES = ["/usr/bin/chromium", "/usr/bin/google-chrome-stable", "/usr/bin/chromium-browser", "/usr/bin/google-chrome"]


class DesignError(Exception):
    pass


# ------------------------------------------------------------------ small readers

def _check_keys(d: dict, allowed: set, where: str):
    if not isinstance(d, dict):
        raise DesignError(f"{where}: expected a table, got {d!r}")
    bad = sorted(set(d) - allowed)
    misplaced = [k for k in bad if k in TOP_KEYS]
    if misplaced:
        raise DesignError(f"{where}: has `{misplaced[0]}`, which is a top-level key: in TOML, a plain `key = ...` written after "
                          f"a [[table]] header belongs to that table, so move `{misplaced[0]} = ...` above the first [[...]]")
    if bad:
        raise DesignError(f"{where}: unknown key{'s' if len(bad) > 1 else ''} {', '.join(f'`{k}`' for k in bad)} "
                          f"(allowed: {', '.join(sorted(allowed))})")


def _isnum(v) -> bool:
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def _num(d, key, where, default=None, req=False):
    v = d.get(key, default)
    if v is None:
        if req:
            raise DesignError(f"{where}: missing `{key}`")
        return None
    if not _isnum(v):
        raise DesignError(f"{where}: `{key}` must be a number, got {v!r}")
    return float(v)


def _vec(d, key, where, sizes=(2,), req=False):
    v = d.get(key)
    if v is None:
        if req:
            raise DesignError(f"{where}: missing `{key}`")
        return None
    if not isinstance(v, list) or len(v) not in sizes or not all(_isnum(x) for x in v):
        names = " or ".join("[" + ", ".join(("x", "z") if n == 2 else ("x", "y", "z") if n == 3 else ("w", "d", "h")) + "]" for n in sizes)
        raise DesignError(f"{where}: `{key}` must be {names} in metres, got {v!r}")
    return [float(x) for x in v]


def _str(d, key, where, default=None, req=False, choices=None):
    v = d.get(key, default)
    if v is None:
        if req:
            raise DesignError(f"{where}: missing `{key}`")
        return None
    if not isinstance(v, str):
        raise DesignError(f"{where}: `{key}` must be a string, got {v!r}")
    if choices and v not in choices:
        raise DesignError(f"{where}: `{key}` = {v!r}, expected one of {', '.join(choices)}")
    return v


def _strs(d, key, where) -> list[str]:
    v = d.get(key, [])
    if isinstance(v, str):
        return [v]
    if not isinstance(v, list) or not all(isinstance(x, str) for x in v):
        raise DesignError(f"{where}: `{key}` must be a list of strings")
    return list(v)


def _side_ref(text: str, where: str, key: str, need_side: bool):
    m = re.fullmatch(r"\s*([A-Za-z0-9_-]+)(?:\s+([NSEW]))?\s*", text)
    if not m or (need_side and not m.group(2)):
        form = '"<space> <N|E|S|W>"' if need_side else '"<space>" or "<space> <N|E|S|W>"'
        raise DesignError(f"{where}: `{key}` = {text!r}, expected {form}, e.g. \"hall S\"")
    return m.group(1), m.group(2)


# ------------------------------------------------------------------ geometry helpers

def edge_level(s: dict, side: str) -> float:
    if s["kind"] in ("stair", "ramp"):
        if side == s["rise"]:
            return s["top"]
        if side == OPP[s["rise"]]:
            return s["level"]
        return min(s["level"], s["top"])
    return s["level"]


def floor_at(s: dict, x: float, z: float) -> float:
    if s["kind"] not in ("stair", "ramp"):
        return s["level"]
    r = s["rise"]
    t = {"E": (x - s["x0"]) / s["w"], "W": (s["x1"] - x) / s["w"],
         "S": (z - s["z0"]) / s["d"], "N": (s["z1"] - z) / s["d"]}[r]
    return s["level"] + (s["top"] - s["level"]) * min(1.0, max(0.0, t))


def vrange(s: dict):
    if s["kind"] in ("stair", "ramp"):
        return min(s["level"], s["top"]), max(s["level"], s["top"]) + s["h"]
    if s["kind"] == "outdoor":
        return s["level"], s["level"] + max(s["h"], 2.5)
    return s["level"], s["level"] + s["h"]


def contains(s: dict, x: float, z: float, tol=EPS) -> bool:
    return s["x0"] - tol <= x <= s["x1"] + tol and s["z0"] - tol <= z <= s["z1"] + tol


def ancestors(s: dict, by_id: dict) -> list[str]:
    out, p = [], s.get("parent")
    while p:
        out.append(p)
        p = by_id[p].get("parent")
    return out


def side_line(s: dict, side: str):
    """(fixed coordinate, axis along which the side runs, lo, hi)."""
    if side == "N":
        return s["z0"], "x", s["x0"], s["x1"]
    if side == "S":
        return s["z1"], "x", s["x0"], s["x1"]
    if side == "E":
        return s["x1"], "z", s["z0"], s["z1"]
    return s["x0"], "z", s["z0"], s["z1"]


def pt(axis: str, along: float, fixed: float):
    return (along, fixed) if axis == "x" else (fixed, along)


def subtract(pieces, cut):
    u0, u1, y0, y1 = cut
    out = []
    for p in pieces:
        a0, a1, b0, b1 = p
        if u1 <= a0 + EPS or u0 >= a1 - EPS or y1 <= b0 + EPS or y0 >= b1 - EPS:
            out.append(p)
            continue
        if u0 > a0:
            out.append((a0, u0, b0, b1))
        if u1 < a1:
            out.append((u1, a1, b0, b1))
        c0, c1 = max(a0, u0), min(a1, u1)
        if y0 > b0:
            out.append((c0, c1, b0, y0))
        if y1 < b1:
            out.append((c0, c1, y1, b1))
    return [p for p in out if p[1] - p[0] > EPS and p[3] - p[2] > EPS]


def seg_hit(p, q, a, b):
    """Parameter t on p->q where it crosses segment a-b (2D), or None."""
    rx, rz = q[0] - p[0], q[1] - p[1]
    sx, sz = b[0] - a[0], b[1] - a[1]
    den = rx * sz - rz * sx
    if abs(den) < 1e-12:
        return None
    t = ((a[0] - p[0]) * sz - (a[1] - p[1]) * sx) / den
    u = ((a[0] - p[0]) * rz - (a[1] - p[1]) * rx) / den
    if 1e-6 < t < 1 - 1e-6 and -1e-6 <= u <= 1 + 1e-6:
        return t
    return None


def r2(v):
    if isinstance(v, float):
        return round(v, 3)
    if isinstance(v, (list, tuple)):
        return [r2(x) for x in v]
    if isinstance(v, dict):
        return {k: r2(x) for k, x in v.items()}
    return v


# ------------------------------------------------------------------ spaces

SPACE_KEYS = {"id", "label", "kind", "size", "at", "centre", "center", "join", "inside", "along", "align", "gap",
              "level", "top", "rise", "walls", "purpose", "art", "furniture", "read", "lights", "notes", "stop", "figure"}


def resolve_spaces(raw: list, top: dict, where0: str) -> dict:
    if not isinstance(raw, list) or not raw:
        raise DesignError(f"{where0}: no [[space]] entries")
    specs, order = {}, []
    for i, s in enumerate(raw):
        where = f"space {i + 1}" + (f" '{s.get('id')}'" if isinstance(s, dict) and s.get("id") else "")
        _check_keys(s, SPACE_KEYS, where)
        sid = _str(s, "id", where, req=True)
        if not re.fullmatch(r"[A-Za-z0-9_-]+", sid):
            raise DesignError(f"{where}: id must be letters, digits, - or _")
        if sid in specs:
            raise DesignError(f"{where}: duplicate id '{sid}'")
        specs[sid] = (s, f"space '{sid}'")
        order.append(sid)

    placed: dict[str, dict] = {}
    remaining = list(order)
    while remaining:
        progress = False
        for sid in list(remaining):
            s, where = specs[sid]
            ref = None
            for key in ("join", "inside"):
                if key in s:
                    ref, _ = _side_ref(_str(s, key, where), where, key, key == "join")
                    if ref not in specs:
                        raise DesignError(f"{where}: `{key}` names unknown space '{ref}' (have: {', '.join(order)})")
                    if ref == sid:
                        raise DesignError(f"{where}: `{key}` names itself")
            if ref and ref not in placed:
                continue
            placed[sid] = _place(s, where, placed, top, len(placed))
            remaining.remove(sid)
            progress = True
        if not progress:
            raise DesignError(f"spaces {', '.join(remaining)}: their `join`/`inside` refer to each other in a loop")
    return {sid: placed[sid] for sid in order}


def _place(s: dict, where: str, placed: dict, top: dict, idx: int) -> dict:
    kind = _str(s, "kind", where, "room", choices=KINDS)
    size = _vec(s, "size", where, (2, 3), req=True)
    if len(size) == 2:
        size = size + [DEFAULT_H[kind]]
    w, d, h = size
    if w <= 0 or d <= 0 or h < 0 or (h == 0 and kind != "outdoor"):
        raise DesignError(f"{where}: `size` must be positive (w, d, h), got {size}")
    along = _num(s, "along", where, 0.0)
    align = _str(s, "align", where, choices=SIDES)
    centre = _vec(s, "centre", where) or _vec(s, "center", where)
    at = _vec(s, "at", where)
    modes = [k for k in ("at", "centre", "center", "join") if k in s]
    if len(modes) > 1:
        raise DesignError(f"{where}: give only one of `at`, `centre`, `join` (has {', '.join(modes)})")
    parent, level_default = None, None
    if "join" in s:
        ref, side = _side_ref(s["join"], where, "join", True)
        if "inside" in s:
            raise DesignError(f"{where}: `join` and `inside` cannot both be set (use `inside = \"{ref} {side}\"` to sit against a side within it)")
        o = placed[ref]
        g = _num(s, "gap", where, top["wall"])
        x0, z0 = _attach(o, side, w, d, along, align, where, outside=True, gap=g)
        level_default = edge_level(o, side)
        joined = (o, side)
    else:
        joined = None
        if "gap" in s:
            raise DesignError(f"{where}: `gap` only applies with `join`")
        if "inside" in s:
            ref, side = _side_ref(s["inside"], where, "inside", False)
            p = placed[ref]
            parent = ref
            level_default = p["level"]
            if side:
                if at or centre:
                    raise DesignError(f"{where}: `inside = \"{ref} {side}\"` already places it; drop `at`/`centre`")
                x0, z0 = _attach(p, side, w, d, along, align, where, outside=False, gap=0.0)
            elif at:
                x0, z0 = at
            elif centre:
                x0, z0 = centre[0] - w / 2, centre[1] - d / 2
            else:
                x0, z0 = (p["x0"] + p["x1"]) / 2 - w / 2, (p["z0"] + p["z1"]) / 2 - d / 2
        elif at:
            x0, z0 = at
        elif centre:
            x0, z0 = centre[0] - w / 2, centre[1] - d / 2
        else:
            raise DesignError(f"{where}: needs a position: `at = [x, z]` (north-west corner), `centre = [x, z]`, "
                              f"`join = \"<space> <side>\"` or `inside = \"<space>\"`")
        if "along" in s or "align" in s:
            if not ("inside" in s and _side_ref(s["inside"], where, "inside", False)[1]):
                raise DesignError(f"{where}: `along`/`align` only apply with `join` or `inside = \"<space> <side>\"`")
    if level_default is None:
        level_default = top["ground"] if (kind == "outdoor" and top["ground"] is not None) else 0.0
    sp = {"id": s["id"], "label": _str(s, "label", where, s["id"].replace("_", " ").replace("-", " ").capitalize()),
          "kind": kind, "w": w, "d": d, "h": h, "x0": x0, "z0": z0, "x1": x0 + w, "z1": z0 + d,
          "parent": parent, "idx": idx,
          "purpose": _str(s, "purpose", where, ""), "art": _str(s, "art", where),
          "furniture": _strs(s, "furniture", where), "read": _strs(s, "read", where),
          "lights": _strs(s, "lights", where), "notes": _strs(s, "notes", where),
          "stop": _vec(s, "stop", where), "figure": s.get("figure", True)}
    if kind in ("stair", "ramp"):
        top_l = _num(s, "top", where)
        if top_l is None:
            raise DesignError(f"{where}: a {kind} needs `top` (the floor level it reaches; `level` is where it starts)")
        level = _num(s, "level", where, level_default)
        if abs(top_l - level) < EPS:
            raise DesignError(f"{where}: `level` and `top` are both {level}: a {kind} must change level (use a corridor)")
        rise = _str(s, "rise", where, choices=SIDES)
        if rise is None and joined:
            o, side = joined
            e = edge_level(o, side)
            rise = OPP[side] if abs(e - top_l) < EPS else side if abs(e - level) < EPS else None
        if rise is None:
            raise DesignError(f"{where}: say which way the {kind} goes up: `rise = \"N\"|\"E\"|\"S\"|\"W\"`")
        sp.update(level=level, top=top_l, rise=rise)
    else:
        for k in ("top", "rise"):
            if k in s:
                raise DesignError(f"{where}: `{k}` only applies to stairs and ramps")
        sp.update(level=_num(s, "level", where, level_default), top=None, rise=None)
    nested = parent is not None
    default_walls = "none" if kind == "outdoor" else "rail" if (kind == "deck" or (nested and kind in ("stair", "ramp"))) else "full"
    sp["walls"] = _str(s, "walls", where, default_walls, choices=("full", "rail", "none"))
    if not isinstance(sp["figure"], bool):
        raise DesignError(f"{where}: `figure` must be true or false")
    return sp


def _attach(o, side, w, d, along, align, where, outside, gap):
    def lateral(lo, hi, size, names):
        if align is None:
            return (lo + hi) / 2 - size / 2 + along
        if align == names[0]:
            return lo + along
        if align == names[1]:
            return hi - size + along
        raise DesignError(f"{where}: `align` must be {names[0]} or {names[1]} on a {side} side")
    if side in ("N", "S"):
        x0 = lateral(o["x0"], o["x1"], w, ("W", "E"))
        if side == "N":
            z0 = o["z0"] - gap - d if outside else o["z0"]
        else:
            z0 = o["z1"] + gap if outside else o["z1"] - d
    else:
        z0 = lateral(o["z0"], o["z1"], d, ("N", "S"))
        if side == "W":
            x0 = o["x0"] - gap - w if outside else o["x0"]
        else:
            x0 = o["x1"] + gap if outside else o["x1"] - w
    return x0, z0


def check_spaces(spaces: dict, warnings: list):
    sl = list(spaces.values())
    for s in sl:
        if s["parent"]:
            p = spaces[s["parent"]]
            if s["x0"] < p["x0"] - EPS or s["x1"] > p["x1"] + EPS or s["z0"] < p["z0"] - EPS or s["z1"] > p["z1"] + EPS:
                raise DesignError(f"space '{s['id']}': it is `inside` '{p['id']}' but sticks out of it "
                                  f"(x {s['x0']:.2f}..{s['x1']:.2f}, z {s['z0']:.2f}..{s['z1']:.2f} vs "
                                  f"x {p['x0']:.2f}..{p['x1']:.2f}, z {p['z0']:.2f}..{p['z1']:.2f})")
        if s["kind"] in ("stair", "ramp"):
            run = s["d"] if s["rise"] in ("N", "S") else s["w"]
            slope = abs(s["top"] - s["level"]) / run
            if s["kind"] == "stair" and slope > 0.9:
                warnings.append(f"stair '{s['id']}' is steep: {abs(s['top'] - s['level']):.2f} m up over {run:.2f} m "
                                f"({math.degrees(math.atan(slope)):.0f}°; comfortable stairs are 30-37°, about {abs(s['top'] - s['level']) / 0.7:.1f} m of run)")
            if s["kind"] == "ramp" and slope > 0.125:
                warnings.append(f"ramp '{s['id']}' is steeper than 1:8")
        elif s["kind"] != "outdoor" and s["walls"] == "full" and s["h"] < 2.1:
            warnings.append(f"space '{s['id']}': ceiling {s['h']:.2f} m is below head height for doors")
    by = spaces
    for i, a in enumerate(sl):
        for b in sl[i + 1:]:
            if a["id"] in ancestors(b, by) or b["id"] in ancestors(a, by):
                continue
            ox = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
            oz = min(a["z1"], b["z1"]) - max(a["z0"], b["z0"])
            if ox > EPS and oz > EPS:
                va, vb = vrange(a), vrange(b)
                if min(va[1], vb[1]) - max(va[0], vb[0]) > EPS:
                    raise DesignError(
                        f"spaces '{a['id']}' and '{b['id']}' overlap by {ox:.2f} × {oz:.2f} m in plan at heights that meet "
                        f"('{a['id']}' y {va[0]:.2f}..{va[1]:.2f}, '{b['id']}' y {vb[0]:.2f}..{vb[1]:.2f}). Move one, or, "
                        f"if one is a gallery/stair within the other, give it `inside = \"<other>\"`")


# ------------------------------------------------------------------ links

LINK_KEYS = {"between", "space", "side", "kind", "width", "along", "at", "height", "sill", "head", "label"}


def resolve_links(raw: list, spaces: dict) -> list:
    out = []
    for i, L in enumerate(raw):
        desc = ""
        if isinstance(L, dict):
            if isinstance(L.get("between"), list):
                desc = " (" + " ↔ ".join(map(str, L["between"])) + ")"
            elif "space" in L:
                desc = f" ({L['space']} {L.get('side', '?')})"
        where = f"link {i + 1}{desc}"
        _check_keys(L, LINK_KEYS, where)
        kind = _str(L, "kind", where, "door", choices=LINK_KINDS)
        if "between" in L:
            bt = L["between"]
            if not (isinstance(bt, list) and len(bt) == 2 and all(isinstance(x, str) for x in bt)):
                raise DesignError(f"{where}: `between` must be two space ids, e.g. [\"hall\", \"mess\"]")
            for x in bt:
                if x not in spaces:
                    raise DesignError(f"{where}: unknown space '{x}' (have: {', '.join(spaces)})")
            if bt[0] == bt[1]:
                raise DesignError(f"{where}: links a space to itself")
            a, b = spaces[bt[0]], spaces[bt[1]]
        elif "space" in L:
            sid = _str(L, "space", where)
            if sid not in spaces:
                raise DesignError(f"{where}: unknown space '{sid}' (have: {', '.join(spaces)})")
            a, b = spaces[sid], None
            if "side" not in L:
                raise DesignError(f"{where}: an opening to the outside needs `side` (N, E, S or W of '{sid}')")
        else:
            raise DesignError(f"{where}: needs `between = [\"a\", \"b\"]`, or `space` + `side` for an opening to the outside")
        side_given = _str(L, "side", where, choices=SIDES)
        width = _num(L, "width", where)
        if width is not None and width <= 0:
            raise DesignError(f"{where}: `width` must be positive")
        height = _num(L, "height", where, 2.1)
        sill = _num(L, "sill", where, 0.9)
        head = _num(L, "head", where, 2.1)
        if kind != "door" and "height" in L:
            raise DesignError(f"{where}: `height` is for doors (windows use `sill` and `head`)")
        if kind != "window" and ("sill" in L or "head" in L):
            raise DesignError(f"{where}: `sill`/`head` are for windows")
        if kind == "window" and head <= sill:
            raise DesignError(f"{where}: window `head` must be above `sill`")

        cuts = []   # (space id, side)
        if b is None:
            side = side_given
            fixed, axis, s0, s1 = side_line(a, side)
            line_a = line_b = fixed
            n = OUT[side]
            base = edge_level(a, side)
            cuts.append((a["id"], side))
            mode = "outside"
        else:
            anc_a, anc_b = ancestors(a, spaces), ancestors(b, spaces)
            if b["id"] in anc_a or a["id"] in anc_b:
                child, par = (a, b) if b["id"] in anc_a else (b, a)
                side = side_given
                if side is None and child["kind"] in ("stair", "ramp"):
                    if abs(child["level"] - par["level"]) < EPS:
                        side = OPP[child["rise"]]
                    elif abs(child["top"] - par["level"]) < EPS:
                        side = child["rise"]
                if side is None:
                    raise DesignError(f"{where}: '{child['id']}' is inside '{par['id']}': say which side of '{child['id']}' opens (`side = \"N\"` etc.)")
                fixed, axis, s0, s1 = side_line(child, side)
                line_a = line_b = fixed
                n = OUT[side] if child is a else (-OUT[side][0], -OUT[side][1])
                base = edge_level(child, side)
                if kind != "window" and abs(base - floor_at(par, *pt(axis, (s0 + s1) / 2, fixed))) > 0.05 and par["kind"] not in ("stair", "ramp"):
                    raise DesignError(f"{where}: '{child['id']}' {side} edge is at {base:.2f} m but '{par['id']}' floor is at "
                                      f"{par['level']:.2f} m: a {kind} needs both floors at one height")
                cuts.append((child["id"], side))
                mode = "nested"
            else:
                gx = max(b["x0"] - a["x1"], a["x0"] - b["x1"])
                gz = max(b["z0"] - a["z1"], a["z0"] - b["z1"])
                ox = min(a["x1"], b["x1"]) - max(a["x0"], b["x0"])
                oz = min(a["z1"], b["z1"]) - max(a["z0"], b["z0"])
                if -EPS <= gx <= MAX_GAP and oz > EPS:
                    side = "E" if b["x0"] >= a["x1"] - EPS else "W"
                    s0, s1, gap = max(a["z0"], b["z0"]), min(a["z1"], b["z1"]), max(gx, 0.0)
                elif -EPS <= gz <= MAX_GAP and ox > EPS:
                    side = "S" if b["z0"] >= a["z1"] - EPS else "N"
                    s0, s1, gap = max(a["x0"], b["x0"]), min(a["x1"], b["x1"]), max(gz, 0.0)
                else:
                    far = max(gx, gz)
                    why = (f"they are {far:.2f} m apart" if far > MAX_GAP else "they overlap" if gx < -EPS and gz < -EPS
                           else "they only meet at a corner")
                    raise DesignError(f"{where}: '{a['id']}' and '{b['id']}' do not share a wall ({why}; a link needs a "
                                      f"shared wall with at most {MAX_GAP} m between the rooms)")
                if side_given and side_given != side:
                    raise DesignError(f"{where}: '{b['id']}' is on the {side} side of '{a['id']}', not {side_given}")
                fixed_a, axis, _, _ = side_line(a, side)
                fixed_b, _, _, _ = side_line(b, OPP[side])
                line_a, line_b = fixed_a, fixed_b
                n = OUT[side]
                ea, eb = edge_level(a, side), edge_level(b, OPP[side])
                if kind != "window" and abs(ea - eb) > 0.05:
                    raise DesignError(f"{where}: floors differ ('{a['id']}' {ea:.2f} m, '{b['id']}' {eb:.2f} m): a {kind} needs "
                                      f"one floor height; put a stair or ramp space between them")
                base = max(ea, eb)
                cuts += [(a["id"], side), (b["id"], OPP[side])]
                mode = "adjacent"
        span = s1 - s0
        if width is None:
            width = span if kind == "open" else min(1.0 if kind == "door" else 1.2, span)
        if "at" in L and "along" in L:
            raise DesignError(f"{where}: give `at` (absolute {axis}) or `along` (offset from the middle of the shared wall), not both")
        c = _num(L, "at", where) if "at" in L else (s0 + s1) / 2 + _num(L, "along", where, 0.0)
        if c - width / 2 < s0 - EPS or c + width / 2 > s1 + EPS:
            raise DesignError(f"{where}: a {width:.2f} m {kind} at {axis} = {c:.2f} does not fit the shared wall "
                              f"({axis} {s0:.2f}..{s1:.2f})")
        if kind == "door":
            y0, y1 = base, base + height
        elif kind == "window":
            y0, y1 = base + sill, base + head
        else:
            y0, y1 = base, 1e4
        if mode != "nested":   # a nested space's side that lies on its parent's wall cuts that wall too
            for sid, sd in list(cuts):
                sp = spaces[sid]
                while sp["parent"] and abs(side_line(spaces[sp["parent"]], sd)[0] - side_line(sp, sd)[0]) < 0.02:
                    sp = spaces[sp["parent"]]
                    cuts.append((sp["id"], sd))
        out.append({"i": i, "kind": kind, "a": a["id"], "b": b["id"] if b else None, "mode": mode, "side": side,
                    "axis": axis, "c": c, "w": width, "u0": c - width / 2, "u1": c + width / 2,
                    "line_a": line_a, "line_b": line_b, "n": list(n), "y0": y0, "y1": y1, "base": base,
                    "cuts": cuts, "label": _str(L, "label", where, "")})
    return out


def opening_mid(o):
    return pt(o["axis"], o["c"], (o["line_a"] + o["line_b"]) / 2)


def opening_inner(o, sid):
    """A point INSET inside space `sid` on the opening's centre line."""
    nx, nz = o["n"]
    if sid == o["a"]:
        x, z = pt(o["axis"], o["c"], o["line_a"])
        return x - nx * INSET, z - nz * INSET
    x, z = pt(o["axis"], o["c"], o["line_b"])
    return x + nx * INSET, z + nz * INSET


# ------------------------------------------------------------------ walls and solids

def build_walls(spaces: dict, links: list):
    walls, solids = [], []
    sl = list(spaces.values())
    for s in sl:
        if s["walls"] == "none":
            continue
        anc = ancestors(s, spaces)
        stair = s["kind"] in ("stair", "ramp")
        for side in SIDES:
            fixed, axis, lo, hi = side_line(s, side)
            if s["parent"]:
                pf, paxis, plo, phi = side_line(spaces[s["parent"]], side)
                if abs(pf - fixed) < 0.02:
                    continue           # sits against the parent's own wall
            if stair:
                if side == s["rise"]:
                    base = s["top"]
                elif side == OPP[s["rise"]]:
                    base = s["level"]
                else:
                    base = min(s["level"], s["top"])
                peak = max(s["level"], s["top"])
            else:
                base = peak = s["level"]
            if s["walls"] == "rail":
                top = peak + 1.0 if (stair and side not in (s["rise"], OPP[s["rise"]])) else base + 1.0
            else:
                top = peak + s["h"]
            pieces = [(lo, hi, base, top)]
            for o in links:
                if (s["id"], side) in o["cuts"]:
                    pieces = subtract(pieces, (o["u0"], o["u1"], o["y0"], o["y1"]))
            # thickness: half the gap to a neighbour across this side, at most 0.1 m
            t = 0.1
            for o in sl:
                if o is s or o["id"] in anc or s["id"] in ancestors(o, spaces):
                    continue
                ofixed, _, olo, ohi = side_line(o, OPP[side])
                gap = (ofixed - fixed) * (1 if side in ("E", "S") else -1)
                if -EPS <= gap <= MAX_GAP and min(hi, ohi) - max(lo, olo) > EPS:
                    va, vb = vrange(s), vrange(o)
                    if min(va[1], vb[1]) - max(va[0], vb[0]) > EPS:
                        t = min(t, max(0.02, gap / 2))
            walls.append({"space": s["id"], "side": side, "axis": axis, "fixed": fixed, "lo": lo, "hi": hi,
                          "t": t, "rail": s["walls"] == "rail", "pieces": [list(p) for p in pieces]})
            for p in pieces:
                solids.append({"a": pt(axis, p[0], fixed), "b": pt(axis, p[1], fixed), "y0": p[2], "y1": p[3],
                               "what": f"{s['id']} {side} wall"})
    for o in links:
        if o["kind"] == "window":
            for line in {o["line_a"], o["line_b"]}:
                solids.append({"a": pt(o["axis"], o["u0"], line), "b": pt(o["axis"], o["u1"], line),
                               "y0": o["base"], "y1": o["y1"], "what": "window", "window": True})
        elif o["mode"] == "adjacent" and abs(o["line_b"] - o["line_a"]) > 0.02:
            top = o["y1"] if o["kind"] == "door" else o["base"] + 3.0
            for u in (o["u0"], o["u1"]):
                solids.append({"a": pt(o["axis"], u, o["line_a"]), "b": pt(o["axis"], u, o["line_b"]),
                               "y0": o["base"], "y1": top, "what": "door jamb"})
    return walls, solids


def connectors(links: list) -> list:
    """Floor strips across the wall gap of each walkable opening."""
    out = []
    for o in links:
        if o["kind"] == "window" or o["mode"] != "adjacent" or abs(o["line_b"] - o["line_a"]) < 0.02:
            continue
        f0, f1 = sorted((o["line_a"], o["line_b"]))
        if o["axis"] == "x":
            out.append({"x0": o["u0"], "x1": o["u1"], "z0": f0, "z1": f1, "y": o["base"]})
        else:
            out.append({"x0": f0, "x1": f1, "z0": o["u0"], "z1": o["u1"], "y": o["base"]})
    return out


def blocked(p3, q3, solids, band=BODY, skip_windows=False, skip_what=()):
    """First solid that the segment p->q (x, y, z; y = feet or eye) runs into, or None."""
    p, q = (p3[0], p3[2]), (q3[0], q3[2])
    best = None
    for s in solids:
        if (skip_windows and s.get("window")) or s["what"] in skip_what:
            continue
        t = seg_hit(p, q, s["a"], s["b"])
        if t is None:
            continue
        y = p3[1] + (q3[1] - p3[1]) * t
        lo, hi = y + band[0], y + band[1]
        if band[1] - band[0] < EPS:      # a sightline: a point at the crossing, blocked if it is under the top
            hit = s["y0"] - EPS <= y <= s["y1"] + EPS
        else:
            hit = min(hi, s["y1"]) - max(lo, s["y0"]) > EPS
        if hit and (best is None or t < best[0]):
            best = (t, s)
    return best


# ------------------------------------------------------------------ blocks

BLOCK_KEYS = {"id", "label", "space", "size", "at", "centre", "center", "side", "along", "align", "inset",
              "count", "spacing", "dir", "gaps"}
DOOR_CLEAR = 0.4    # a block keeps this far from the mouth of a door or open link
ROUTE_CLEAR = 0.25  # and the route line keeps about a body's radius from a block


def resolve_blocks(raw: list, spaces: dict, links: list, top: dict) -> list:
    """[[block]] entries -> a flat list of boxes standing on their space's floor (a row is several boxes)."""
    out, ids = [], set()
    for i, B in enumerate(raw):
        bid = B.get("id") if isinstance(B, dict) and isinstance(B.get("id"), str) else None
        where = f"block {i + 1}" + (f" '{bid}'" if bid else "")
        _check_keys(B, BLOCK_KEYS, where)
        bid = bid or f"block{i + 1}"
        if bid in ids:
            raise DesignError(f"{where}: duplicate id '{bid}'")
        ids.add(bid)
        sid = _str(B, "space", where, req=True)
        if sid not in spaces:
            raise DesignError(f"{where}: unknown space '{sid}' (have: {', '.join(spaces)})")
        s = spaces[sid]
        if s["kind"] in ("stair", "ramp"):
            raise DesignError(f"{where}: blocks cannot stand on a {s['kind']} ('{sid}')")
        w, d, h = _vec(B, "size", where, (3,), req=True)
        if min(w, d, h) <= 0:
            raise DesignError(f"{where}: `size` must be positive [w, d, h], got {[w, d, h]}")
        label = _str(B, "label", where, "")
        side = _str(B, "side", where, choices=SIDES)
        along, align = _num(B, "along", where, 0.0), _str(B, "align", where, choices=SIDES)
        inset = _num(B, "inset", where, 0.0)
        at, centre = _vec(B, "at", where), _vec(B, "centre", where) or _vec(B, "center", where)
        modes = [k for k in ("at", "centre", "center", "side") if k in B]
        if len(modes) != 1:
            raise DesignError(f"{where}: give exactly one of `at = [x, z]` (north-west corner), `centre = [x, z]` or "
                              f"`side = \"N\"|\"E\"|\"S\"|\"W\"` (against that side of '{sid}') (has {', '.join(modes) or 'none'})")
        if side is None and ("align" in B or "inset" in B or "along" in B):
            raise DesignError(f"{where}: `along`, `align` and `inset` only apply with `side`")
        if side:
            x0, z0 = _attach(s, side, w, d, along, align, where, outside=False, gap=0.0)
            x0 += {"W": inset, "E": -inset}.get(side, 0.0)
            z0 += {"N": inset, "S": -inset}.get(side, 0.0)
        elif at:
            x0, z0 = at
        else:
            x0, z0 = centre[0] - w / 2, centre[1] - d / 2
        axis = _str(B, "dir", where, ("x" if side in (None, "N", "S") else "z"), choices=("x", "z"))
        count = int(_num(B, "count", where, 1))
        if count < 1:
            raise DesignError(f"{where}: `count` must be at least 1")
        run = w if axis == "x" else d
        spacing = _num(B, "spacing", where, run)
        if count > 1 and spacing < run - EPS:
            raise DesignError(f"{where}: `spacing` {spacing:g} m is less than the block's size along {axis} ({run:g} m): the copies would overlap")
        gaps = B.get("gaps", [])
        if not (isinstance(gaps, list) and all(isinstance(g, list) and len(g) == 2 and all(_isnum(v) for v in g) and g[1] > 0 for g in gaps)):
            raise DesignError(f"{where}: `gaps` must be a list of [centre, width] pairs along {axis}, e.g. [[58.35, 1.2], [67.35, 2.1]]")
        inst = []
        for n in range(count):
            a0 = (x0 if axis == "x" else z0) + n * spacing
            segs = [(a0, a0 + run)]
            for gc, gw in sorted(gaps):
                nxt = []
                for lo, hi in segs:
                    if gc + gw / 2 <= lo + EPS or gc - gw / 2 >= hi - EPS:
                        nxt.append((lo, hi))
                        continue
                    if gc - gw / 2 > lo + EPS:
                        nxt.append((lo, gc - gw / 2))
                    if gc + gw / 2 < hi - EPS:
                        nxt.append((gc + gw / 2, hi))
                segs = nxt
            inst += [(n, lo, hi) for lo, hi in segs]
        if not inst:
            raise DesignError(f"{where}: the gaps leave nothing of the block")
        for k, (n, lo, hi) in enumerate(inst):
            bx0, bx1 = (lo, hi) if axis == "x" else (x0, x0 + w)
            bz0, bz1 = (z0, z0 + d) if axis == "x" else (lo, hi)
            name = bid if len(inst) == 1 else f"{bid}.{k + 1}"
            if (bx0 < s["x0"] - EPS or bx1 > s["x1"] + EPS or bz0 < s["z0"] - EPS or bz1 > s["z1"] + EPS):
                raise DesignError(f"block '{name}' sticks out of '{sid}' (block x {bx0:.2f}..{bx1:.2f}, z {bz0:.2f}..{bz1:.2f}; "
                                  f"'{sid}' x {s['x0']:.2f}..{s['x1']:.2f}, z {s['z0']:.2f}..{s['z1']:.2f})")
            for o in links:
                if o["kind"] == "window" or sid not in (o["a"], o["b"]):
                    continue
                f0, f1 = sorted((o["line_a"], o["line_b"]))
                f0, f1 = f0 - DOOR_CLEAR, f1 + DOOR_CLEAR
                r = (o["u0"], o["u1"], f0, f1) if o["axis"] == "x" else (f0, f1, o["u0"], o["u1"])
                if min(bx1, r[1]) - max(bx0, r[0]) > EPS and min(bz1, r[3]) - max(bz0, r[2]) > EPS:
                    other = o["b"] if o["a"] == sid else o["a"]
                    raise DesignError(f"block '{name}' in '{sid}' stands across the {o['kind']} to "
                                      f"'{other or 'outside'}' (it needs {DOOR_CLEAR:g} m clear in front of it): move or shorten the block")
            out.append({"id": name, "group": bid, "label": label, "space": sid, "x0": bx0, "z0": bz0, "x1": bx1, "z1": bz1,
                        "y0": s["level"], "y1": s["level"] + h, "h": h})
    return out


def block_solids(blocks: list) -> list:
    """Each block's four faces as wall-like solids (for the walker and sightlines)."""
    out = []
    for b in blocks:
        cs = [(b["x0"], b["z0"]), (b["x1"], b["z0"]), (b["x1"], b["z1"]), (b["x0"], b["z1"])]
        for k in range(4):
            out.append({"a": cs[k], "b": cs[(k + 1) % 4], "y0": b["y0"], "y1": b["y1"], "what": f"block {b['id']}", "block": True})
    return out


def seg_rect(p, q, x0, z0, x1, z1):
    """Does the 2D segment p-q touch the rectangle? Returns the entry point or None."""
    t0, t1 = 0.0, 1.0
    dx, dz = q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - x0), (dx, x1 - p[0]), (-dz, p[1] - z0), (dz, z1 - p[1])):
        if abs(pp) < 1e-12:
            if qq < 0:
                return None
            continue
        t = qq / pp
        if pp < 0:
            if t > t1:
                return None
            t0 = max(t0, t)
        else:
            if t < t0:
                return None
            t1 = min(t1, t)
    return (p[0] + dx * t0, p[1] + dz * t0) if t0 <= t1 else None


# ------------------------------------------------------------------ route

def floor_here(spaces: dict, x, z, prefer: str | None = None, near: float | None = None):
    if prefer and contains(spaces[prefer], x, z, 0.05):
        return floor_at(spaces[prefer], x, z)
    hs = [floor_at(s, x, z) for s in spaces.values() if contains(s, x, z)]
    if not hs:
        return None
    if near is not None:
        return min(hs, key=lambda h: abs(h - near))
    return max(hs)


def resolve_route(raw, spaces, links, speed, where="route"):
    if raw is None:
        raise DesignError("missing `route = [\"first\", \"second\", ...]` (the order the player walks the spaces)")
    if not isinstance(raw, list) or len(raw) < 1:
        raise DesignError("`route` must be a list of space ids")
    steps = []
    for i, e in enumerate(raw):
        w = f"route step {i + 1}"
        if isinstance(e, str):
            e = {"space": e}
        _check_keys(e, {"space", "via", "stop"}, w)
        sid = _str(e, "space", w, req=True)
        if sid not in spaces:
            raise DesignError(f"{w}: unknown space '{sid}' (have: {', '.join(spaces)})")
        via = e.get("via", [])
        if not isinstance(via, list) or not all(isinstance(v, list) and len(v) == 2 and all(_isnum(x) for x in v) for v in via):
            raise DesignError(f"{w}: `via` must be a list of [x, z] points")
        for v in via:
            if not contains(spaces[sid], *v):
                raise DesignError(f"{w}: via point {v} is not inside '{sid}'")
        stop = _vec(e, "stop", w)
        for st_, what in ((stop, "stop"), (spaces[sid]["stop"], f"space '{sid}' stop")):
            if st_ and not contains(spaces[sid], *st_):
                raise DesignError(f"{w}: {what} {st_} is not inside '{sid}'")
        # `stop` on the route step always applies; the space's own `stop` only where the walk turns back or ends
        steps.append({"space": sid, "via": [list(map(float, v)) for v in via], "stop": stop, "dead_stop": spaces[sid]["stop"]})
    hops = []
    for i in range(len(steps) - 1):
        a, b = steps[i]["space"], steps[i + 1]["space"]
        cand = [o for o in links if o["kind"] != "window" and {o["a"], o["b"]} == {a, b}]
        if not cand:
            raise DesignError(f"route step {i + 1} → {i + 2} ({a} → {b}): no door or open link between them; "
                              f"add a [[link]] or put the space in between on the route")
        hops.append(cand[0])

    pts = []   # dict(x, z, y, step)

    def add(x, z, step, sid=None, y=None):
        if y is None:
            s = spaces[sid]
            y = floor_at(s, x, z)
        if pts and abs(pts[-1]["x"] - x) < 1e-6 and abs(pts[-1]["z"] - z) < 1e-6:
            return
        pts.append({"x": x, "z": z, "y": y, "step": step})

    for i, st in enumerate(steps):
        sid, s = st["space"], spaces[st["space"]]
        entry = hops[i - 1] if i > 0 else None
        exit_ = hops[i] if i < len(hops) else None
        cx, cz = (s["x0"] + s["x1"]) / 2, (s["z0"] + s["z1"]) / 2
        if entry:
            mx, mz = opening_mid(entry)
            add(mx, mz, i, y=entry["base"])
            add(*opening_inner(entry, sid), i, sid)
        else:
            if st["stop"] and not st["via"]:
                add(*st["stop"], i, sid)
            elif exit_:
                ix, iz = opening_inner(exit_, sid)
                nx, nz = exit_["n"] if exit_["a"] == sid else (-exit_["n"][0], -exit_["n"][1])
                # walk in from the far side, opposite the exit
                if abs(nx) > 0.5:
                    x = s["x0"] + 0.6 if nx > 0 else s["x1"] - 0.6
                    add(x, min(max(iz, s["z0"] + 0.6), s["z1"] - 0.6), i, sid)
                else:
                    z = s["z0"] + 0.6 if nz > 0 else s["z1"] - 0.6
                    add(min(max(ix, s["x0"] + 0.6), s["x1"] - 0.6), z, i, sid)
            else:
                add(cx, cz, i, sid)
        for v in st["via"]:
            add(*v, i, sid)
        if entry and (st["stop"] or exit_ is None or exit_ is entry):
            if st["stop"]:
                add(*st["stop"], i, sid)
            elif st["dead_stop"]:
                add(*st["dead_stop"], i, sid)
            elif not st["via"]:
                add(cx, cz, i, sid)
        if exit_:
            add(*opening_inner(exit_, sid), i, sid)
    # cumulative distance and time
    dist = 0.0
    for k, p in enumerate(pts):
        if k:
            q = pts[k - 1]
            dist += math.dist((q["x"], q["y"], q["z"]), (p["x"], p["y"], p["z"]))
        p["d"] = dist
        p["t"] = dist / speed
    for i, st in enumerate(steps):
        idx = [k for k, p in enumerate(pts) if p["step"] == i]
        k0 = idx[0]
        k1 = idx[-1] + 1 if idx[-1] + 1 < len(pts) else idx[-1]
        st["t0"], st["t1"] = pts[k0]["t"], pts[k1]["t"]
        st["d"] = pts[k1]["d"] - pts[k0]["d"]
        st["y0"], st["y1"] = pts[k0]["y"], pts[k1]["y"]
    return steps, pts


def point_at_time(pts, t):
    if t <= 0 or len(pts) < 2:
        return pts[0]
    for k in range(1, len(pts)):
        if pts[k]["t"] >= t:
            a, b = pts[k - 1], pts[k]
            f = 0 if b["t"] == a["t"] else (t - a["t"]) / (b["t"] - a["t"])
            return {c: a[c] + (b[c] - a[c]) * f for c in ("x", "y", "z", "t")}
    return pts[-1]


def nearest_on_path(pts, x, z):
    best = (1e18, 0.0)
    for k in range(1, len(pts)):
        a, b = pts[k - 1], pts[k]
        dx, dz = b["x"] - a["x"], b["z"] - a["z"]
        L2 = dx * dx + dz * dz
        f = 0 if L2 == 0 else max(0, min(1, ((x - a["x"]) * dx + (z - a["z"]) * dz) / L2))
        px, pz = a["x"] + dx * f, a["z"] + dz * f
        dd = (px - x) ** 2 + (pz - z) ** 2
        if dd < best[0]:
            best = (dd, a["t"] + (b["t"] - a["t"]) * f)
    return best[1], math.sqrt(best[0])


# ------------------------------------------------------------------ the whole file

TOP_KEYS = {"title", "variant", "walk_speed", "eye", "ground", "wall", "space", "link", "route", "beat",
            "sightline", "landmark", "section", "view", "block"}


def resolve(path: Path, slug: str) -> dict:
    try:
        raw = tomllib.loads(path.read_text())
    except tomllib.TOMLDecodeError as e:
        raise DesignError(f"not valid TOML: {e}")
    _check_keys(raw, TOP_KEYS, "top level")
    warnings: list[str] = []
    top = {"title": _str(raw, "title", "top level", slug), "speed": _num(raw, "walk_speed", "top level", 2.4),
           "eye": _num(raw, "eye", "top level", 1.62), "ground": _num(raw, "ground", "top level"),
           "wall": _num(raw, "wall", "top level", 0.2)}
    if top["speed"] <= 0:
        raise DesignError("`walk_speed` must be positive")
    spaces = resolve_spaces(raw.get("space"), top, path.name)
    check_spaces(spaces, warnings)
    links = resolve_links(raw.get("link", []), spaces)
    walls, solids = build_walls(spaces, links)
    conns = connectors(links)
    blocks = resolve_blocks(raw.get("block", []), spaces, links, top)
    steps, pts = resolve_route(raw.get("route"), spaces, links, top["speed"])

    # does the route walk through a wall?
    for k in range(1, len(pts)):
        a, b = pts[k - 1], pts[k]
        hit = blocked((a["x"], a["y"], a["z"]), (b["x"], b["y"], b["z"]), solids)
        if hit:
            st = steps[b["step"]]
            warnings.append(f"route step {b['step'] + 1} ('{st['space']}') runs through the {hit[1]['what']} near "
                            f"({a['x'] + (b['x'] - a['x']) * hit[0]:.1f}, {a['z'] + (b['z'] - a['z']) * hit[0]:.1f}): "
                            f"add `via` points to that route step")

    # does it walk into a block?
    said_b = set()
    for k in range(1, len(pts)):
        a, b = pts[k - 1], pts[k]
        for bl in blocks:
            if (b["step"], bl["group"]) in said_b or (abs(a["y"] - bl["y0"]) > 0.6 and abs(b["y"] - bl["y0"]) > 0.6):
                continue   # already said, or on another floor
            hit = seg_rect((a["x"], a["z"]), (b["x"], b["z"]), bl["x0"] - ROUTE_CLEAR, bl["z0"] - ROUTE_CLEAR, bl["x1"] + ROUTE_CLEAR, bl["z1"] + ROUTE_CLEAR)
            if hit:
                said_b.add((b["step"], bl["group"]))
                warnings.append(f"route step {b['step'] + 1} ('{steps[b['step']]['space']}') runs into block '{bl['id']}' near "
                                f"({hit[0]:.1f}, {hit[1]:.1f}): add `via` points to that route step")

    # does it walk through the body of a stair or the edge of a deck?
    said = set()
    for k in range(1, len(pts)):
        a, b = pts[k - 1], pts[k]
        n = max(1, int(math.dist((a["x"], a["z"]), (b["x"], b["z"])) / 0.25))
        for j in range(1, n):
            f = j / n
            x, z, y = a["x"] + (b["x"] - a["x"]) * f, a["z"] + (b["z"] - a["z"]) * f, a["y"] + (b["y"] - a["y"]) * f
            for s in spaces.values():
                if s["kind"] in ("stair", "ramp", "deck") and contains(s, x, z, -0.05):
                    h = floor_at(s, x, z)
                    if y + 0.25 < h < y + BODY[1] and (b["step"], s["id"]) not in said:
                        said.add((b["step"], s["id"]))
                        warnings.append(f"route step {b['step'] + 1} ('{steps[b['step']]['space']}') walks into the side of "
                                        f"'{s['id']}' near ({x:.1f}, {z:.1f}): add `via` points to that route step")

    # landmarks
    landmarks = []
    for i, L in enumerate(raw.get("landmark", [])):
        where = f"landmark {i + 1}" + (f" '{L.get('id')}'" if isinstance(L, dict) and L.get("id") else "")
        _check_keys(L, {"id", "label", "shape", "at", "size", "radius", "height", "level", "note"}, where)
        shape = _str(L, "shape", where, "box", choices=("box", "cylinder"))
        lm = {"id": _str(L, "id", where, req=True), "label": _str(L, "label", where), "shape": shape,
              "at": _vec(L, "at", where, req=True), "level": _num(L, "level", where, top["ground"] or 0.0),
              "note": _str(L, "note", where, "")}
        lm["label"] = lm["label"] or lm["id"].replace("_", " ").capitalize()
        if shape == "box":
            sz = _vec(L, "size", where, (3,), req=True)
            lm.update(w=sz[0], d=sz[1], h=sz[2])
        else:
            lm.update(r=_num(L, "radius", where, req=True), h=_num(L, "height", where, req=True))
        landmarks.append(lm)
        x, z = lm["at"]
        if shape == "box":
            cs = [(x - lm["w"] / 2, z - lm["d"] / 2), (x + lm["w"] / 2, z - lm["d"] / 2), (x + lm["w"] / 2, z + lm["d"] / 2), (x - lm["w"] / 2, z + lm["d"] / 2)]
        else:
            cs = [(x + lm["r"] * math.cos(a * math.pi / 8), z + lm["r"] * math.sin(a * math.pi / 8)) for a in range(16)]
        for k in range(len(cs)):
            solids.append({"a": cs[k], "b": cs[(k + 1) % len(cs)], "y0": lm["level"], "y1": lm["level"] + lm["h"], "what": f"landmark {lm['id']}"})
    lm_by = {l["id"]: l for l in landmarks}
    solids += block_solids(blocks)

    def target(v, where, key):
        """[x, z] / [x, y, z] / space id / landmark id -> (x, y or None, z, name)."""
        if isinstance(v, str):
            if v in spaces:
                s = spaces[v]
                cx, cz = (s["x0"] + s["x1"]) / 2, (s["z0"] + s["z1"]) / 2
                return cx, floor_at(s, cx, cz) + top["eye"], cz, s["label"]
            if v in lm_by:
                l = lm_by[v]
                return l["at"][0], l["level"] + l["h"] * 0.75, l["at"][1], l["label"]
            raise DesignError(f"{where}: `{key}` = '{v}' is not a space or landmark id")
        if isinstance(v, list) and len(v) in (2, 3) and all(_isnum(x) for x in v):
            if len(v) == 2:
                f = floor_here(spaces, v[0], v[1])
                return v[0], None if f is None else f + top["eye"], v[1], None
            return v[0], v[1], v[2], None
        raise DesignError(f"{where}: `{key}` must be a space id, a landmark id, [x, z] or [x, y, z]")

    # sightlines
    sightlines = []
    for i, S in enumerate(raw.get("sightline", [])):
        where = f"sightline {i + 1}"
        _check_keys(S, {"from", "to", "label"}, where)
        if "from" not in S or "to" not in S:
            raise DesignError(f"{where}: needs `from` and `to`")
        fx, fy, fz, _ = target(S["from"], where, "from")
        tx, ty, tz, tname = target(S["to"], where, "to")
        fy = fy if fy is not None else (top["ground"] or 0) + top["eye"]
        ty = ty if ty is not None else fy
        hit = blocked((fx, fy, fz), (tx, ty, tz), solids, band=(0.0, 0.0), skip_windows=True,
                      skip_what={f"landmark {v}" for v in (S["from"], S["to"]) if isinstance(v, str)})   # the thing looked at
        sl = {"from": [fx, fy, fz], "to": [tx, ty, tz], "label": _str(S, "label", where, "") or (f"to {tname}" if tname else ""),
              "clear": hit is None, "len": math.dist((fx, fz), (tx, tz))}
        if hit:
            t = hit[0]
            sl["block"] = [fx + (tx - fx) * t, fz + (tz - fz) * t]
            sl["blocked_by"] = hit[1]["what"]
            warnings.append(f"sightline {i + 1} {sl['label']!r} is blocked by the {hit[1]['what']}")
        sightlines.append(sl)

    # beats
    beats = []
    for i, B in enumerate(raw.get("beat", [])):
        where = f"beat {i + 1}"
        _check_keys(B, {"text", "space", "at", "step"}, where)
        text = _str(B, "text", where, req=True)
        if "step" in B:
            k = int(_num(B, "step", where))
            if not 1 <= k <= len(steps):
                raise DesignError(f"{where}: `step` must be 1..{len(steps)} (a position in the route)")
            t = steps[k - 1]["t0"] + min(1.0, (steps[k - 1]["t1"] - steps[k - 1]["t0"]) / 2)
        elif "space" in B:
            sid = _str(B, "space", where)
            if sid not in spaces:
                raise DesignError(f"{where}: unknown space '{sid}'")
            hits = [st for st in steps if st["space"] == sid]
            if not hits:
                raise DesignError(f"{where}: space '{sid}' is not on the route; use `at = [x, z]`")
            t = hits[0]["t0"] + min(1.0, (hits[0]["t1"] - hits[0]["t0"]) / 2)
        elif "at" in B:
            x, z = _vec(B, "at", where)
            t, off = nearest_on_path(pts, x, z)
            if off > 4:
                warnings.append(f"beat {i + 1} {text!r} is {off:.1f} m from the route")
        else:
            raise DesignError(f"{where}: needs `space`, `at` or `step`")
        p = point_at_time(pts, t)
        beats.append({"text": text, "t": t, "x": p["x"], "z": p["z"], "y": p["y"]})
    beats.sort(key=lambda b: b["t"])

    # sections
    xs = [s["x0"] for s in spaces.values()] + [s["x1"] for s in spaces.values()]
    zs = [s["z0"] for s in spaces.values()] + [s["z1"] for s in spaces.values()]
    for l in landmarks:
        half = l["r"] if l["shape"] == "cylinder" else max(l["w"], l["d"]) / 2
        xs += [l["at"][0] - half, l["at"][0] + half]
        zs += [l["at"][1] - half, l["at"][1] + half]
    bounds = [min(xs), min(zs), max(xs), max(zs)]
    sections = []
    for i, S in enumerate(raw.get("section", [])):
        where = f"section {i + 1}"
        _check_keys(S, {"name", "from", "to", "x", "z", "label"}, where)
        name = _str(S, "name", where, chr(65 + i))
        if "x" in S:
            x = _num(S, "x", where)
            a, b = [x, bounds[1] - 2], [x, bounds[3] + 2]
        elif "z" in S:
            z = _num(S, "z", where)
            a, b = [bounds[0] - 2, z], [bounds[2] + 2, z]
        else:
            a, b = _vec(S, "from", where, req=True), _vec(S, "to", where, req=True)
        if "from" in S and ("x" in S or "z" in S):
            a = _vec(S, "from", where)
            b = _vec(S, "to", where, req=True)
        sections.append({"name": name, "from": a, "to": b, "label": _str(S, "label", where, "")})

    # views: one per space (entry on the route, looking in) + explicit ones
    views = []
    seen = set()
    for i, st in enumerate(steps):
        sid = st["space"]
        if sid in seen:
            continue
        seen.add(sid)
        s = spaces[sid]
        idx = [k for k, p in enumerate(pts) if p["step"] == i]
        p0 = dict(pts[idx[1] if (i and len(idx) > 1) else idx[0]])
        if i:   # stand on the room's edge in the doorway, which shows more of a small room than 0.45 m in
            o = next(o for o in links if o["kind"] != "window" and {o["a"], o["b"]} == {sid, steps[i - 1]["space"]})
            nx, nz = o["n"] if o["a"] == sid else (-o["n"][0], -o["n"][1])
            ex, ez = pt(o["axis"], o["c"], o["line_a"] if o["a"] == sid else o["line_b"])
            p0["x"], p0["z"] = ex - nx * 0.08, ez - nz * 0.08
            p0["y"] = floor_at(s, p0["x"], p0["z"])
        cx, cz = st["stop"] or ((s["x0"] + s["x1"]) / 2, (s["z0"] + s["z1"]) / 2)
        if math.hypot(cx - p0["x"], cz - p0["z"]) < 1.0:
            q = pts[min(idx[-1] + 1, len(pts) - 1)]
            cx, cz = q["x"], q["z"]
        if math.hypot(cx - p0["x"], cz - p0["z"]) < 0.5:
            cx, cz = p0["x"], p0["z"] - 3
        views.append({"name": f"space:{sid}", "label": s["label"], "space": sid,
                      "pos": [p0["x"], p0["y"] + top["eye"], p0["z"]],
                      "look": [cx, floor_at(s, cx, cz) + top["eye"] - 0.15, cz]})
    for s in spaces.values():
        if s["id"] in seen:
            continue
        os_ = [o for o in links if o["kind"] != "window" and s["id"] in (o["a"], o["b"])]
        cx, cz = (s["x0"] + s["x1"]) / 2, (s["z0"] + s["z1"]) / 2
        if os_:
            x, z = opening_inner(os_[0], s["id"])
        else:
            x, z = cx, s["z1"] - 0.5
            cz = s["z0"]
        views.append({"name": f"space:{s['id']}", "label": s["label"], "space": s["id"],
                      "pos": [x, floor_at(s, x, z) + top["eye"], z], "look": [cx, floor_at(s, cx, cz) + top["eye"] - 0.15, cz]})
    for i, V in enumerate(raw.get("view", [])):
        where = f"view {i + 1}"
        _check_keys(V, {"name", "label", "at", "look"}, where)
        name = _str(V, "name", where, req=True)
        if not re.fullmatch(r"[A-Za-z0-9_-]+", name):
            raise DesignError(f"{where}: name must be letters, digits, - or _ (it becomes a file name)")
        if "at" not in V or "look" not in V:
            raise DesignError(f"{where}: needs `at` and `look`")
        ax, ay, az, _ = target(V["at"], where, "at")
        if ay is None:
            raise DesignError(f"{where}: `at` {V['at']} is not over any space: give [x, y, z] with the eye height")
        lx, ly, lz, _ = target(V["look"], where, "look")
        views.append({"name": name, "label": _str(V, "label", where, name), "pos": [ax, ay, az], "look": [lx, ly if ly is not None else ay, lz]})
    names = [v["name"] for v in views]
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        raise DesignError(f"views: duplicate name(s) {', '.join(sorted(dup))}")

    # art
    for s in spaces.values():
        if s["art"]:
            f = path.parent / s["art"]
            if not f.is_file():
                warnings.append(f"space '{s['id']}': art {s['art']!r} not found (paths are relative to places/{slug}/)")
                s["art_missing"] = True

    # scale figures: in each sizeable room, at the quarter point farthest from the route
    figures = []
    for s in spaces.values():
        if not s["figure"] or s["kind"] in ("stair", "ramp") or min(s["w"], s["d"]) < 1.2:
            continue
        if s["kind"] == "corridor" and max(s["w"], s["d"]) < 10:
            continue
        if s["kind"] != "corridor" and s["w"] * s["d"] < 10:
            continue
        cands = [(s["x0"] + s["w"] * fx, s["z0"] + s["d"] * fz) for fx in (0.25, 0.75) for fz in (0.25, 0.75)]
        cands += [((s["x0"] + s["x1"]) / 2, s["z0"] + 0.6), ((s["x0"] + s["x1"]) / 2, s["z1"] - 0.6),
                  (s["x0"] + 0.6, (s["z0"] + s["z1"]) / 2), (s["x1"] - 0.6, (s["z0"] + s["z1"]) / 2)]
        if s["kind"] == "corridor":
            cands = ([(s["x0"] + s["w"] * f, s["z0"] + 0.4) for f in (0.3, 0.7)] if s["w"] > s["d"]
                     else [(s["x0"] + 0.4, s["z0"] + s["d"] * f) for f in (0.3, 0.7)])
        v = next((v for v in views if v.get("space") == s["id"]), None)
        def score(c):
            d = nearest_on_path(pts, *c)[1]
            return min(d, math.dist(c, (v["pos"][0], v["pos"][2])) * 0.6) if v else d
        best = max(cands, key=score)
        figures.append([best[0], s["level"], best[1]])

    # levels (for colour): distinct floor levels of spaces that are not stairs
    levels = sorted({round(s["level"], 2) for s in spaces.values() if s["kind"] not in ("stair", "ramp")}
                    | {round(s["top"], 2) for s in spaces.values() if s["kind"] in ("stair", "ramp")}
                    | {round(s["level"], 2) for s in spaces.values() if s["kind"] in ("stair", "ramp")})
    area = sum(s["w"] * s["d"] for s in spaces.values() if s["kind"] != "outdoor")
    inner = [s for s in spaces.values() if s["kind"] != "outdoor"]
    return r2({
        "file": path.name, "title": top["title"],
        "variant": _str(raw, "variant", "top level") or ("Main" if path.name == "design.toml" else path.stem[len("design-"):]),
        "speed": top["speed"], "eye": top["eye"], "ground": top["ground"],
        "spaces": list(spaces.values()), "links": links, "walls": walls, "solids": solids, "blocks": blocks, "connectors": conns,
        "route": {"steps": steps, "pts": pts, "time": pts[-1]["t"], "length": pts[-1]["d"]},
        "beats": beats, "sightlines": sightlines, "landmarks": landmarks, "sections": sections, "views": views,
        "figures": figures, "levels": levels, "bounds": bounds,
        "stats": {"spaces": len(spaces), "rooms": len(inner), "area": area},
        "warnings": warnings,
    })


def design_files(d: Path) -> list[Path]:
    main = d / "design.toml"
    if not main.exists():
        raise SystemExit(f"no {main.relative_to(ROOT)} (schema and example: docs/DESIGN_FILE.md)")
    return [main] + sorted(p for p in d.glob("design-*.toml"))


def fmt_time(t: float) -> str:
    t = round(t)
    return f"{t // 60}:{t % 60:02d}"


def write_page(slug: str, models: list, out: Path):
    out.mkdir(parents=True, exist_ok=True)
    tpl = (TOOL / "page.html").read_text()
    js = (TOOL / "design.js").read_text()
    data = json.dumps({"slug": slug, "alts": models}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    html = (tpl.replace("{{TITLE}}", models[0]["title"].replace("<", "&lt;"))
               .replace("{{DATA}}", data).replace("{{SCRIPT}}", js.replace("</script", "<\\/script")))
    (out / "index.html").write_text(html)
    shutil.copy(TOOL / "vendor" / "three.module.min.js", out / "three.module.min.js")
    return out / "index.html"


# ------------------------------------------------------------------ frames

def find_chrome() -> str | None:
    env = os.environ.get("WANDER_CHROME")
    for c in ([env] if env else []) + CHROMES:
        if c and Path(c).exists():
            return c
    return shutil.which("chromium") or shutil.which("google-chrome-stable")


class _Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def make_frames(slug: str, models: list, out: Path, size: tuple[int, int]) -> int:
    chrome = find_chrome()
    if not chrome:
        raise SystemExit("--frames needs Chromium or Chrome (set WANDER_CHROME to its path)")
    frames = out / "frames"
    if frames.exists():
        shutil.rmtree(frames)
    handler = functools.partial(_Quiet, directory=str(ROOT))
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    port = srv.server_address[1]
    n, failed = 0, []
    try:
        with tempfile.TemporaryDirectory(prefix="wander-design-") as prof:
            for ai, m in enumerate(models):
                d = frames if ai == 0 else frames / m["file"][len("design-"):-len(".toml")]   # design-b.toml -> frames/b/
                d.mkdir(parents=True, exist_ok=True)
                for v in m["views"]:
                    fname = v["name"].replace("space:", "") + ".png"
                    dest = d / fname
                    url = f"http://127.0.0.1:{port}/places/{slug}/design/index.html?alt={ai}&view={v['name']}&frame=1&w={size[0]}&h={size[1]}"
                    cmd = [chrome, "--headless=new", f"--user-data-dir={prof}", "--use-angle=swiftshader",
                           "--enable-unsafe-swiftshader", "--hide-scrollbars", "--mute-audio", "--no-first-run",
                           f"--window-size={size[0]},{size[1] + 200}", "--virtual-time-budget=6000",
                           f"--screenshot={dest}", url]
                    r = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
                    if r.returncode or not dest.exists() or dest.stat().st_size < 2000:
                        failed.append(f"{dest.name}: exit {r.returncode}: {r.stderr.strip().splitlines()[-1:] or ''}")
                        continue
                    from PIL import Image   # the window is taller than the frame (headless counts its chrome): crop
                    with Image.open(dest) as im:
                        im.crop((0, 0, size[0], size[1])).save(dest)
                    n += 1
                    print(f"  {dest.relative_to(ROOT)}")
    finally:
        srv.shutdown()
    if failed:
        print("frames that failed:\n  " + "\n  ".join(failed))
    return n


# ------------------------------------------------------------------ command

def cmd_design(args):
    d = place_dir(args.slug)
    models = []
    for f in design_files(d):
        try:
            models.append(resolve(f, args.slug))
        except DesignError as e:
            raise SystemExit(f"{f.relative_to(ROOT)}: {e}")
    out = d / "design"
    page = write_page(args.slug, models, out)
    for m in models:
        st = m["stats"]
        print(f"{m['file']} [{m['variant']}]: {st['spaces']} spaces, {st['area']:.0f} m² floor, route "
              f"{m['route']['length']:.0f} m = {fmt_time(m['route']['time'])} at {m['speed']} m/s, "
              f"{len(m['views'])} views")
        for w in m["warnings"]:
            print(f"  warning: {w}")
    print(f"wrote {page.relative_to(ROOT)}")
    if args.frames:
        w, h = (int(x) for x in args.size.lower().split("x"))
        n = make_frames(args.slug, models, out, (w, h))
        print(f"wrote {n} frame(s) to {(out / 'frames').relative_to(ROOT)}")
        if n == 0:
            return 1


def register(sub):
    p = sub.add_parser("design", help="design page (plan, sections, route, walkable greybox) from places/<slug>/design.toml")
    p.add_argument("slug")
    p.add_argument("--frames", action="store_true", help="also save a greybox still per space and per [[view]] (headless Chromium)")
    p.add_argument("--size", default="1600x900", help="frame size for --frames (default 1600x900)")
    p.set_defaults(func=cmd_design)
