"""`wander modlint`: cheap, certain checks on module scenes (docs/fast-levels/MODULES.md).

Text checks reuse scaffold.read_module; geometry, lights and materials come from loading each
module headless (tools/godot/modlint_probe.gd: no rendering, physics rays at sockets and anchors).
One line per finding: ERROR for things that are certainly wrong, WARN for things to look at.
"""
from __future__ import annotations

import json
import re
import subprocess
from pathlib import Path

from . import godot
from .paths import GODOT, ROOT
from .scaffold import MODULES_DIR, Xf, read_module, res_path

RANGE_SLACK = 3.0   # m an unshadowed indoor light may reach past the bounds (fall-off is faint there)
LIGHT_LIMIT = 3
TOL = 0.012          # socket geometry, metres
BOUNDS_TOL = 0.03    # geometry poking out of bounds
HUGE = 6.0           # a single prop bigger than this in any axis is almost certainly unscaled
KINDS = {"room", "corridor", "outdoor", "stair"}


def _side(p, mn, mx, tol):
    """Which faces of the bounds box a point lies beyond: e.g. "N", "SE", "up"."""
    s = ""
    if p[2] < mn[2] - tol: s += "N"
    if p[2] > mx[2] + tol: s += "S"
    if p[0] > mx[0] + tol: s += "E"
    if p[0] < mn[0] - tol: s += "W"
    if p[1] > mx[1] + tol: s += ("/" if s else "") + "up"
    if p[1] < mn[1] - tol: s += ("/" if s else "") + "down"
    return s


def _seg_hits_box(a, b, mn, mx):
    """2D (x, z) segment a-b against box mn-mx (slab test)."""
    t0, t1 = 0.0, 1.0
    for i in (0, 1):
        d = b[i] - a[i]
        if abs(d) < 1e-9:
            if a[i] < mn[i] or a[i] > mx[i]:
                return False
            continue
        u0, u1 = (mn[i] - a[i]) / d, (mx[i] - a[i]) / d
        if u0 > u1: u0, u1 = u1, u0
        t0, t1 = max(t0, u0), min(t1, u1)
        if t0 > t1:
            return False
    return True


def lint_text(path: Path, out: list):
    name = path.stem
    text = path.read_text()
    def err(m): out.append(("ERROR", name, m))
    def warn(m): out.append(("WARN", name, m))
    for pat, what in ((r'path="res://core/kit/markers.gd"', "uses markers.gd (modules carry plain Marker3D anchors)"),
                      (r'type="WorldEnvironment"', "contains a WorldEnvironment (the place owns it)"),
                      (r'path="res://core/kit/weather.gd"', "contains Weather (the place owns it)"),
                      (r'path="res://core/place.gd"', "uses place.gd as a node script"),
                      (r'clearcoat_enabled\s*=\s*true', "a material in the file sets clearcoat_enabled (renders garbage on the UHD 630)")):
        if re.search(pat, text):
            err(what)
    # every footstep value must name a set in core/audio/footsteps/ (else the player hears `default`)
    kinds = {d.name for d in (Path(__file__).resolve().parents[2] / "core/audio/footsteps").iterdir() if d.is_dir()}
    for k in sorted(set(re.findall(r'^(?:metadata/)?footstep = "([^"]*)"', text, re.M)) - kinds):
        err(f'footstep "{k}" is not a kind in core/audio/footsteps/ ({", ".join(sorted(kinds))})')
    try:
        m = read_module(path)
    except SystemExit as e:
        err(f"not readable as a module: {e}")
        return None
    meta = m["meta"]
    if meta.get("module_kind") not in KINDS:
        err(f"module_kind {meta.get('module_kind')!r} not one of {sorted(KINDS)}")
    for k in ("lights", "summary", "style"):
        if k not in meta:
            err(f"root metadata `{k}` missing")
    mn, mx = meta["bounds_min"], meta["bounds_max"]
    if any(mn[i] >= mx[i] for i in range(3)):
        err(f"bounds_min {mn} not below bounds_max {mx}")
    if mn[1] > -0.05 and meta.get("indoor"):
        warn(f"bounds_min.y = {mn[1]}: the floor slab (usually -0.15) is outside bounds")
    for sn, s in m["sockets"].items():
        if not re.fullmatch(r"[A-Z0-9][A-Za-z0-9]*", sn):
            err(f"Socket{sn}: name should be Socket<Name> with a capitalised name, no _ or -")
        k = s["socket_kind"]
        if k == "door":
            if not (0.7 <= s["socket_width"] <= 2.0) or not (2.0 <= s["socket_height"] <= 2.6):
                warn(f"Socket{sn}: unusual door size {s['socket_width']} x {s['socket_height']} (standard 1.0 x 2.1)")
            if s["wall_depth"] not in (0.0, 0.15):
                warn(f"Socket{sn}: wall_depth {s['wall_depth']} (standard 0.15, or 0 for a wall-less edge)")
        elif k == "open":
            if s["socket_height"] != 0.0 or s["wall_depth"] != 0.0:
                err(f"Socket{sn}: open sockets have socket_height 0 and wall_depth 0")
        else:
            err(f"Socket{sn}: socket_kind {k!r} (door | open)")
        yaw = s["yaw"] % 90.0
        if min(yaw, 90 - yaw) > 0.01:
            warn(f"Socket{sn}: yaw {s['yaw']} is not a multiple of 90 (overlap checks become conservative)")
    if len(m["sockets"]) < 2 and meta.get("module_kind") != "outdoor":
        warn(f"only {len(m['sockets'])} socket(s); a module usually has two or more")
    for an, a in m["anchors"].items():
        if an.startswith("View") and "aim_at" not in a:
            err(f"Anchor{an}: view anchors need metadata/aim_at")
    # windows (MODULES.md "Windows"): a DaylightWindow per framed window, and no socket on a window wall
    # (a module joined there covers the window and swallows its outside light Fixture: GAPS Trap 27)
    def face(p, tol):
        for i, lo, hi in ((2, "n", "s"), (0, "w", "e")):
            if abs(p[i] - mn[i]) < tol: return lo
            if abs(p[i] - mx[i]) < tol: return hi
        return None
    for w in m.get("windows", []):
        wf = face(w["pos"], 0.2)
        for sn, s in m["sockets"].items():
            if wf and face(s["pos"], 0.02) == wf:
                warn(f"Socket{sn} is on the {wf} wall with a window: a module joined there covers it and swallows its light (put sockets on windowless walls)")
    framed = [o for o in re.findall(r'\{[^{}]*"frame": true[^{}]*\}', text) if float((re.search(r'"sill": ([0-9.]+)', o) or [0, "0"])[1]) > 0.3]
    if framed and meta.get("indoor") and not m.get("windows"):
        warn(f"{len(framed)} framed window opening(s) but no DaylightWindow: the room stays a night room under day and dusk presets")
    return m


def lint_probe(m: dict, p: dict, out: list):
    name = m["path"].stem
    def err(s): out.append(("ERROR", name, s))
    def warn(s): out.append(("WARN", name, s))
    meta = m["meta"]
    mn, mx = meta["bounds_min"], meta["bounds_max"]
    if "error" in p:
        err(f"probe: {p['error']}"); return
    # lights
    lights = [l for l in p["lights"] if l["visible"]]
    by = {}
    for l in lights:
        src = l["fixture"] or (l["prop"].split("|")[0] if l["prop"] else l["path"])
        by.setdefault(src, []).append(l["type"].replace("Light3D", ""))
    desc = ", ".join(f"{k}: {'+'.join(v)}" for k, v in by.items())
    if len(lights) > LIGHT_LIMIT:
        err(f"{len(lights)} real Light3D > {LIGHT_LIMIT} ({desc}); a panel/dome Fixture is 2 (spot + ceiling fill: `ceiling_fill = false` drops it)")
    if int(meta.get("lights", -1)) != len(lights):
        err(f"metadata lights = {meta.get('lights')} but the scene has {len(lights)} Light3D ({desc})")
    shadowed = [l for l in lights if l["shadow"]]
    if len(shadowed) > 2:
        warn(f"{len(shadowed)} shadowed lights; fills should be unshadowed")
    if not meta.get("indoor") and shadowed:
        warn("outdoor module with shadowed lights (MODULES.md: outdoor lights unshadowed)")
    # range audit: an unshadowed light whose range reaches well past the walls lights the neighbour's
    # floor through them and costs per pixel there (a shadowed one is stopped by its walls, but its
    # shadow map then draws the neighbour's geometry)
    for l in lights:
        if l["fixture"] in {f["path"] for f in p["fixtures"] if f["kind"] == "window"} or _side(l["pos"], mn, mx, 0.05):
            continue
        r = float(l.get("range") or 0)
        over = max(max(l["pos"][i] + r - mx[i], mn[i] - (l["pos"][i] - r)) for i in (0, 2))
        if over > RANGE_SLACK and not l["shadow"] and meta.get("indoor"):
            warn(f"light {l['fixture'] or l['path']} (range {r:g}, unshadowed) reaches {over:.1f} m past the bounds: it lights neighbours through walls; shorten it")
    # keep-clear: lights and fixtures outside bounds
    windows = {f["path"] for f in p["fixtures"] if f["kind"] == "window"}
    for l in lights:
        if l["fixture"] in windows:
            continue
        sd = _side(l["pos"], mn, mx, 0.05)
        if sd:
            warn(f"keep clear {sd}: light {l['fixture'] or l['path']} at {l['pos']} lies outside bounds (a neighbour there would block or swallow it)")
    for f in p["fixtures"]:
        b = f.get("below")
        # only over floors (footstep meta, or kit brushes/ramps): a lamp over a table is fine
        walkable = b is not None and (b.get("footstep") or str(b["collider"]).startswith("_"))
        if f["kind"] == "bulb" and walkable and 0.3 < f["pos"][1] - b["pos"][1] < 1.85:
            warn(f"bulb {f['path']} hangs {f['pos'][1] - b['pos'][1]:.2f} m above {b['collider']}: `walk` treats it as a ceiling under 1.85 m (the player walks under it)")
    for f in p["fixtures"]:
        if f["kind"] == "window":
            sd = _side(f["pos"], mn, mx, 0.0)
            warn(f"keep clear {sd or 'inside'}: window Fixture {f['path']} at {f['pos']} needs open sky on that side")
    # geometry outside bounds, unscaled props
    props = {}
    for g in p["meshes"]:
        size = [g["max"][i] - g["min"][i] for i in range(3)]
        if g["prop"]:
            pr = props.setdefault(g["prop"], [list(g["min"]), list(g["max"])])
            for i in range(3):
                pr[0][i] = min(pr[0][i], g["min"][i]); pr[1][i] = max(pr[1][i], g["max"][i])
        if g["prop"] and max(size) > HUGE:
            err(f"prop {g['prop'].split('|')[0]} mesh {g['path'].split('/')[-1]} is {size[0]:.1f} x {size[1]:.1f} x {size[2]:.1f} m (unscaled?)")
        if g["fixture"]:
            continue
        over = max([mn[i] - g["min"][i] for i in range(3)] + [g["max"][i] - mx[i] for i in range(3)])
        if over > BOUNDS_TOL:
            c = [(g["min"][i] + g["max"][i]) / 2 for i in range(3)]
            sd = _side([g["min"][0] if g["min"][0] < mn[0] - BOUNDS_TOL else g["max"][0] if g["max"][0] > mx[0] + BOUNDS_TOL else c[0],
                        g["min"][1] if g["min"][1] < mn[1] - BOUNDS_TOL else g["max"][1] if g["max"][1] > mx[1] + BOUNDS_TOL else c[1],
                        g["min"][2] if g["min"][2] < mn[2] - BOUNDS_TOL else g["max"][2] if g["max"][2] > mx[2] + BOUNDS_TOL else c[2]], mn, mx, BOUNDS_TOL)
            (err if over > 0.08 else warn)(f"geometry outside bounds by {over:.2f} m ({sd}): {g['path']} (grow bounds_min/max or move it; overlap checks use bounds)")
    # parts of one prop far from its main mesh: a variant set, or stray bits of an imported model
    parts = {}
    for g in p["meshes"]:
        if g["prop"]:
            parts.setdefault(g["prop"], []).append(g)
    for key, (pmn, pmx) in props.items():
        os_ = [o for o in p.get("origins", {}).get(key, []) if o]
        if not os_:
            continue
        c = [(pmn[i] + pmx[i]) / 2 for i in range(3)]
        foot = max(pmx[0] - pmn[0], pmx[2] - pmn[2])
        off = min(((c[0] - o[0]) ** 2 + (c[2] - o[2]) ** 2) ** 0.5 for o in os_)
        if off > max(0.75, 1.5 * foot):
            warn(f"prop {key.split('|')[0]}: its mesh is {off:.1f} m from the node's position (model offset from its origin; `wander info` prints the offset; wrap it in a Node3D placed where the prop stands)")
    for key, gs in parts.items():
        vol = lambda g: max(1e-9, (g["max"][0] - g["min"][0]) * (g["max"][1] - g["min"][1]) * (g["max"][2] - g["min"][2]))
        main = max(gs, key=vol)
        mc = [(main["min"][i] + main["max"][i]) / 2 for i in range(3)]
        diag = sum((main["max"][i] - main["min"][i]) ** 2 for i in range(3)) ** 0.5
        for g in gs:
            c = [(g["min"][i] + g["max"][i]) / 2 for i in range(3)]
            dist = sum((c[i] - mc[i]) ** 2 for i in range(3)) ** 0.5
            if dist > max(1.0, 2.0 * diag):
                warn(f"prop {key.split('|')[0]}: part {g['path'].split('/')[-2]}/{g['path'].split('/')[-1]} floats {dist:.1f} m from the main mesh (variant set or stray part: hide it with [editable path])")
    for c in p["clearcoat"]:
        err(f"clearcoat_enabled material: {c}")
    # sound, footsteps, indoors
    if meta.get("indoor"):
        if not any(z["stream"] for z in p["zones"]):
            err("indoor module without an AmbientZone room tone (with a stream)")
        if p["indoors"] == 0:
            warn("indoor module without an Indoors box")
    else:
        if p["indoors"]:
            err("outdoor module contains Indoors")
        # outdoor ambience belongs to the place's environment preset: no zone needed
    # anchors
    for an, a in p["anchors"].items():
        f = a["floor"]
        if an.startswith("AnchorWaypoint"):
            if f is None or abs(f["pos"][1] - a["pos"][1]) > 0.05:
                err(f"{an} is not on a floor (ray down from 1 m above hit {f['pos'] if f else 'nothing'})")
            elif not f["footstep"]:
                err(f"{an}: the floor under it ({f['collider']}) has no footstep metadata")
        elif an.startswith("AnchorView") and a.get("below") is not None and a["below"]["pos"][1] > a["pos"][1] - 0.5:
            b = a["below"]
            warn(f"{an} at {a['pos']} is inside or just above {b['collider']} (top at y {b['pos'][1]}): the camera may sit in furniture")
    # sockets
    for sname, s in p["sockets"].items():
        sn = sname[6:]
        ts = m["sockets"].get(sn)
        if ts is None:
            continue
        r = s["rays"]
        k, w, h, d = ts["socket_kind"], ts["socket_width"], ts["socket_height"], ts["wall_depth"]
        def loc(key, i):
            return None if r.get(key) is None else r[key]["local"][i]
        fy = loc("floor", 1)
        # metadata/floor_rise: a ramp starting at the socket may stand this much higher 0.35 m inside (out_porch S)
        if fy is None or abs(fy) > 0.02 + float(ts.get("floor_rise", 0.0)):
            err(f"{sname}: no floor at the socket's height just inside (hit {fy})")
        elif not r["floor"]["footstep"]:
            warn(f"{sname}: floor just inside has no footstep metadata ({r['floor']['collider']})")
        if r.get("through") is not None:
            warn(f"{sname}: something blocks the doorway line (hit {r['through']['collider']} at local {r['through']['local']})")
        if k == "door" and d > 0:
            for key, axis, want, what in (("outer_l", 2, 0.0, "outer wall face"), ("outer_r", 2, 0.0, "outer wall face"),
                                          ("jamb_l", 0, -w / 2, "opening edge"), ("jamb_r", 0, w / 2, "opening edge"),
                                          ("head", 1, h, "opening head")):
                v = loc(key, axis)
                if v is None:
                    err(f"{sname}: no {what} found ({key}); expected at {want:+.3f}")
                elif abs(v - want) > TOL:
                    err(f"{sname}: {what} at {v:+.3f}, expected {want:+.3f} ({key}; socket must sit on the outer face, opening exactly {w} x {h})")
            for key in ("inner_l", "inner_r"):
                v = loc(key, 2)
                if v is not None and abs(v - d) > TOL and abs(loc(key.replace("inner", "outer"), 2) or 0) <= TOL:
                    warn(f"{sname}: inner wall face at {v:.3f} but wall_depth = {d}")
    # props on the route without colliders (straight lines socket -> waypoints)
    wps = [a["pos"] for an, a in m["anchors"].items() if an.startswith("Waypoint")]
    segs = []
    for sn, s in m["sockets"].items():
        a = Xf(s["yaw"], s["pos"]).point((0, 0, 0.6))
        for wp in wps:
            if abs(wp[1] - a[1]) < 0.5:
                segs.append(((a[0], a[2]), (wp[0], wp[2]), a[1], sn))
    cols = p["colliders"]
    for key, (pmn, pmx) in props.items():
        size = [pmx[i] - pmn[i] for i in range(3)]
        if max(size[0], size[2]) < 0.25 or size[1] < 0.2:
            continue
        for a, b, y, sn in segs:
            if pmn[1] > y + 1.7 or pmx[1] < y + 0.15:
                continue
            if not _seg_hits_box(a, b, (pmn[0] - 0.3, pmn[2] - 0.3), (pmx[0] + 0.3, pmx[2] + 0.3)):
                continue
            area = size[0] * size[2]
            cov = 0.0
            for c in cols:
                ox = max(0.0, min(pmx[0], c["max"][0]) - max(pmn[0], c["min"][0]))
                oz = max(0.0, min(pmx[2], c["max"][2]) - max(pmn[2], c["min"][2]))
                oy = min(pmx[1], c["max"][1]) - max(pmn[1], c["min"][1])
                if oy > 0.05 and not (c.get("csg") and c["max"][1] - c["min"][1] < 0.3 and c["max"][1] <= pmn[1] + 0.05):
                    cov = max(cov, ox * oz / max(area, 1e-6))
            if cov < 0.5:
                warn(f"prop {key.split('|')[0]} near the line Socket{sn} -> waypoint has no collider ({size[0]:.2f} x {size[2]:.2f} m footprint)")
            break


def cmd_modlint(args):
    if args.modules:
        paths = []
        for a in args.modules:
            p = Path(a) if a.endswith(".tscn") else MODULES_DIR / "source" / (a + ".tscn")
            if not p.exists():
                p = next(MODULES_DIR.rglob(a + ".tscn"), p)
            paths.append(p.resolve())
    else:
        paths = sorted(MODULES_DIR.rglob("*.tscn"))
    paths = [p for p in paths if "/materials/" not in str(p)]
    out: list = []
    mods = {}
    for p in paths:
        m = lint_text(p, out)
        if m:
            mods[res_path(p)] = m
    if mods and not args.text_only:
        godot.import_assets()
        r = subprocess.run([str(GODOT), "--headless", "--path", str(ROOT), "--script", "res://tools/godot/modlint_probe.gd", "--", *mods],
                           capture_output=True, text=True, timeout=600)
        seen = set()
        for line in r.stdout.splitlines():
            if line.startswith('{"'):
                pr = json.loads(line)
                seen.add(pr["path"])
                lint_probe(mods[pr["path"]], pr, out)
        for rp in mods:
            if rp not in seen:
                out.append(("ERROR", Path(rp).stem, "probe produced no result (load error?): " + (r.stdout + r.stderr)[-300:].replace("\n", " ")))
        for line in (r.stdout + r.stderr).splitlines():
            if "SCRIPT ERROR" in line or "Parse Error" in line:
                out.append(("ERROR", "probe", line.strip()))
    for lvl, n, msg in out:
        if args.errors and lvl != "ERROR":
            continue
        print(f"{lvl:<5} {n:<24} {msg}")
    ne = sum(1 for o in out if o[0] == "ERROR")
    print(f"{len(paths)} modules: {ne} errors, {len(out) - ne} warnings")
    return 1 if ne else 0


def register(sub):
    p = sub.add_parser("modlint", help="check module scenes against MODULES.md (lights, bounds, sockets, sound, footsteps)")
    p.add_argument("modules", nargs="*", help="module names (e.g. inst_stair_full) or .tscn paths; default all")
    p.add_argument("--errors", action="store_true", help="print errors only")
    p.add_argument("--text-only", action="store_true", help="skip loading scenes (no Godot)")
    p.set_defaults(func=cmd_modlint)
