"""`wander catalog`: everything a quick builder can choose from, generated from the files.

Sections (`--kind`): modules, env, props, audio, materials. Nothing here is hand-maintained: module
lines come from module root metadata and sockets (docs/fast-levels/MODULES.md), environments from
their root metadata, prop sizes from the CSG boxes / box colliders in each scene (a rough outer box,
rotation ignored), audio and materials from the file names. Compact by default; `--long` prints
full module and environment summaries.
"""
from __future__ import annotations

import re
from pathlib import Path

from .paths import ROOT
from .scaffold import MODULES_DIR, ENV_DIR, read_module, _f, _value

PROPS_DIR = ROOT / "assets" / "shared" / "props"
PREFAB_DIR = ROOT / "assets" / "shared" / "prefabs" / "outdoor"
NATURE_DIR = ROOT / "assets" / "shared" / "prefabs" / "nature"
LANDMARK_DIR = ROOT / "assets" / "shared" / "prefabs" / "landmarks"
AMBIENT_DIR = ROOT / "assets" / "shared" / "prefabs" / "ambient"   # ambient life + sound markers
WATER_DIR = ROOT / "assets" / "shared" / "prefabs" / "water"       # lakes, rivers, falls (docs/recipes/water.md)
VOLCANIC_DIR = ROOT / "assets" / "shared" / "prefabs" / "volcanic"   # basalt columns, lava rocks, geothermal (docs/recipes/volcanic.md)
TRAVERSAL_DIR = ROOT / "assets" / "shared" / "prefabs" / "traversal"   # bridges, ladders, gates, cairns, levers (docs/recipes/traversal.md)
EVENTS_DIR = ROOT / "assets" / "shared" / "prefabs" / "events"   # things that happen: sequences, triggers, set pieces (docs/recipes/events.md)
DESERT_DIR = ROOT / "assets" / "shared" / "prefabs" / "desert"   # palms, reeds, dry scrub, dead wood, sandstone boulders (docs/recipes/desert.md)
RELICS_DIR = ROOT / "assets" / "shared" / "prefabs" / "relics"   # doorways, rings, stairs, obelisks, lines of posts, winch, aqueduct, beacon, bells, statues (docs/recipes/relics.md)
ROCK_DIR = ROOT / "assets" / "shared" / "prefabs" / "rock"   # caves/tunnels, arches, stacks, pillars, overhangs (core/kit/rock/, docs/recipes/rock-forms.md)
ISLES_DIR = ROOT / "assets" / "shared" / "prefabs" / "isles"   # floating islands, spire, void return, cloud sea (core/kit/isles/, docs/recipes/floating-isles.md)
ORRERY_DIR = ROOT / "assets" / "shared" / "prefabs" / "orrery"   # the walkable brass orrery (core/kit/orrery/, docs/recipes/orrery.md)
RAIL_DIR = ROOT / "assets" / "shared" / "prefabs" / "rail"   # rail line, inspection car, halts, poles, signals (core/kit/rail/, docs/recipes/rail-ride.md)
GLACIER_DIR = ROOT / "assets" / "shared" / "prefabs" / "glacier"   # glacier surface, ice step + cave + ship in the ice, refuge hut (core/kit/glacier/, docs/recipes/glacier.md)
FOREST_DIR = ROOT / "assets" / "shared" / "prefabs" / "forest"   # giant trees, trunk bridge, understory, trunk door, lanterns (core/kit/forest/, docs/recipes/deep-forest.md)
AMB_DIR = ROOT / "assets" / "shared" / "audio" / "ambience"
SFX_DIR = ROOT / "assets" / "shared" / "audio" / "sfx"
STEP_DIR = ROOT / "core" / "audio" / "footsteps"
MAT_DIR = ROOT / "assets" / "shared" / "materials"
LIB_TEX = ROOT / "assets" / "library" / "textures"
LIB_MOD = ROOT / "assets" / "library" / "models"
GROUND_DIR = ENV_DIR / "ground"
KINDS = ("modules", "env", "props", "audio", "materials", "library", "ps1kit")
PS1_DIR = ROOT / "assets" / "ps1"


def _short(s: str, n: int) -> str:
    """Drop the socket sentence (the socket column says it) and cut to n characters at a word."""
    s = re.split(r";\s*(?:door |open )?sockets?\b|;\s*door sockets?\b|\.\s*Sockets?\b", s, maxsplit=1)[0].strip()
    if len(s) <= n:
        return s
    cut = s[:n].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def _scene_nodes(path: Path) -> list[dict]:
    nodes, cur = [], None
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("[node ") or line.startswith("[sub_resource "):
            attrs = dict(re.findall(r'(\w+)="([^"]*)"', line))
            cur = {"tag": line.split()[0][1:], **attrs, "props": {}}
            nodes.append(cur)
        elif line.startswith("["):
            cur = None
        elif cur is not None and " = " in line:
            k, v = line.split(" = ", 1)
            cur["props"][k.strip()] = v
    return nodes


def prop_size(path: Path) -> str:
    """Rough outer size W x D x H from root-level CSG boxes, or the largest box collider."""
    nodes = _scene_nodes(path)
    lo, hi = [1e9] * 3, [-1e9] * 3
    for n in nodes:
        if n["tag"] == "node" and n.get("parent") == "." and n.get("type") == "CSGBox3D" and "size" in n["props"]:
            s = _value(n["props"]["size"]); p = _value(n["props"].get("position", "Vector3(0, 0, 0)"))
            if isinstance(s, tuple) and isinstance(p, tuple):
                for i in range(3):
                    lo[i] = min(lo[i], p[i] - s[i] / 2); hi[i] = max(hi[i], p[i] + s[i] / 2)
    if hi[0] > lo[0]:
        dims = [hi[i] - lo[i] for i in range(3)]
    else:
        boxes = [_value(n["props"]["size"]) for n in nodes
                 if n["tag"] == "sub_resource" and n.get("type") == "BoxShape3D" and "size" in n["props"]]
        boxes = [b for b in boxes if isinstance(b, tuple)]
        if not boxes:
            return ""
        dims = list(max(boxes, key=lambda b: b[0] * b[1] * b[2]))
    return f"{_f(round(dims[0], 2))}x{_f(round(dims[2], 2))}x{_f(round(dims[1], 2))}"


def section_modules(style: str | None, long: bool) -> list[str]:
    out = ["## Modules  (name kind in/out WxDxH m, L=lights, [door sockets 1x2.1 | open sockets 2 m wide], "
           "@y = socket floor height; layout `scene = \"source/<name>\"`)"]
    root = MODULES_DIR / style if style else MODULES_DIR
    for p in sorted(root.rglob("*.tscn")):
        rel = str(p.relative_to(MODULES_DIR))[:-5]
        try:
            m = read_module(p)
        except SystemExit as e:
            out.append(f"{rel}: not a module ({e})")
            continue
        md = m["meta"]; mn, mx = md["bounds_min"], md["bounds_max"]
        doors, opens = [], []
        for n, sk in m["sockets"].items():
            t = n + (f'@{_f(sk["pos"][1])}' if abs(sk["pos"][1]) > 1e-6 else "")
            std = (sk["socket_kind"] == "door" and abs(sk["socket_width"] - 1) < 1e-3 and abs(sk["socket_height"] - 2.1) < 1e-3) \
                or (sk["socket_kind"] == "open" and abs(sk["socket_width"] - 2) < 1e-3)
            if not std:
                t += f':{sk["socket_kind"]}{_f(sk["socket_width"])}'
            (opens if sk["socket_kind"] == "open" else doors).append(t)
        socks = " ".join(doors) + (" | open " + " ".join(opens) if opens else "")
        summ = str(md.get("summary", ""))
        out.append(f'{rel.split("/", 1)[-1]} {md["module_kind"]} {"in" if md["indoor"] else "out"} '
                   f'{_f(round(mx[0] - mn[0], 1))}x{_f(round(mx[2] - mn[2], 1))}x{_f(round(mx[1] - mn[1], 1))} '
                   f'L{int(md.get("lights", 0))} [{socks}] {summ if long else _short(summ, 55)}')
    return out


def section_env(long: bool) -> list[str]:
    out = ["## Environments  (layout `environment = \"<name>\"`; ground material/footstep/shape are the Terrain defaults)"]
    for p in sorted(ENV_DIR.glob("*.tscn")):
        md = {}
        for line in p.read_text().splitlines():
            if line.startswith("metadata/"):
                k, v = line[9:].split(" = ", 1); md[k] = _value(v)
            elif md and line.startswith("["):
                break
        ms = re.match(r"[\d\-–, ]+", str(md.get("frame_ms", "")))
        gm = Path(str(md.get("ground_material", ""))).stem or "snow"
        summ = str(md.get("summary", ""))
        out.append(f'{p.stem}: {summ if long else _short(summ, 70)} | ground {gm}/{md.get("ground_footstep", "?")}/'
                   f'{md.get("ground_shape", "?")} | {ms.group(0).strip(" ,") if ms else "?"} ms')
    for p in sorted((PS1_DIR / "environments").glob("*.tscn")):
        md = {}
        for line in p.read_text().splitlines():
            if line.startswith("metadata/"):
                k, v = line[9:].split(" = ", 1); md[k] = _value(v)
        summ = str(md.get("summary", ""))
        out.append(f'ps1 look: res://assets/ps1/environments/{p.name}: {summ if long else _short(summ, 90)}')
    out.append("ground materials (Terrain `material`): " + ", ".join(sorted(p.stem for p in GROUND_DIR.glob("*.tres"))))
    out.append("core/look presets (no-environment `look = …`): " + ", ".join(
        sorted(p.stem for p in (ROOT / "core" / "look").glob("*.tres") if p.stem != "water")))
    return out


def _summary(path: Path) -> str:
    """The root node's `metadata/summary` (first one in the file), or ""."""
    for line in path.read_text(errors="replace").splitlines():
        if line.startswith("metadata/summary = "):
            v = _value(line.split(" = ", 1)[1])
            return str(v).strip('"')
        if line.startswith("[node ") and 'parent="' in line:
            break
    return ""


def section_props() -> list[str]:
    out = ["## Props  (res://assets/shared/props/<name>.tscn; WxDxH m, rough; +col = has collision; "
           "front faces -Z, origin at base centre; wall pieces sit on the wall plane)"]
    groups: dict[str, list[str]] = {}
    for base, label in ((PROPS_DIR, ""), (PREFAB_DIR, "prefabs/outdoor/"), (NATURE_DIR, "prefabs/nature/"),
                        (LANDMARK_DIR, "prefabs/landmarks/"), (AMBIENT_DIR, "prefabs/ambient/"),
                        (WATER_DIR, "prefabs/water/"), (VOLCANIC_DIR, "prefabs/volcanic/"),
                        (TRAVERSAL_DIR, "prefabs/traversal/"), (EVENTS_DIR, "prefabs/events/"),
                        (DESERT_DIR, "prefabs/desert/"), (RELICS_DIR, "prefabs/relics/"),
                        (ROCK_DIR, "prefabs/rock/"), (ISLES_DIR, "prefabs/isles/"), (ORRERY_DIR, "prefabs/orrery/"),
                        (RAIL_DIR, "prefabs/rail/"), (GLACIER_DIR, "prefabs/glacier/"),
                        (FOREST_DIR, "prefabs/forest/")):
        for p in sorted(base.rglob("*.tscn")):
            rel = str(p.relative_to(base))[:-5]
            if "/mesh/" in f"/{rel}" or rel.startswith("generators/"):
                continue
            txt = p.read_text(errors="replace")
            size = prop_size(p)
            col = " +col" if ("StaticBody3D" in txt or "AnimatableBody3D" in txt or "use_collision = true" in txt) else ""
            summ = _summary(p)
            key = label + (rel.rsplit("/", 1)[0] + "/" if "/" in rel else "")
            groups.setdefault(key, []).append((rel.rsplit("/", 1)[-1], size, col, summ))
    for key, items in groups.items():
        if any(s for *_, s in items):
            out.append(f"{key or '(top level)'}:")
            # a summary states the real size; the collider-derived one can mislead (a parking bay's wheel stop)
            out += [f"  {n}{c}: {_short(s, 110)}" if s else f"  {n}{' ' + sz if sz else ''}{c}" for n, sz, c, s in items]
        else:
            out.append(f"{key or '(top level)'}: " + "; ".join(f"{n}{' ' + sz if sz else ''}{c}" for n, sz, c, _ in items))
    return out


def section_library() -> list[str]:
    out = ["## Library models"]
    if LIB_MOD.exists():
        names = sorted(d.name for d in LIB_MOD.iterdir() if d.is_dir())
        arc = [n[7:] for n in names if n.startswith("arctic_")]
        rest = [n for n in names if not n.startswith("arctic_")]
        out.append("library models (res://assets/library/models/<id>/; CC0, often variant SETS with offsets: "
                   "`wander info` before use; add a collider): " + ", ".join(rest)
                   + (" + arctic_{" + ",".join(arc) + "}" if arc else ""))
    return out


def section_audio() -> list[str]:
    def names(d: Path) -> str:
        return ", ".join(sorted(p.stem for p in d.glob("*.ogg")))
    return ["## Audio  (res://assets/shared/audio/ambience/<name>.ogg; loops are forced to loop)",
            "ambience: " + names(AMB_DIR),
            "sfx (assets/shared/audio/sfx): " + names(SFX_DIR),
            "footstep kinds (Room `footstep`, CSG `metadata/footstep`): "
            + ", ".join(sorted(d.name for d in STEP_DIR.iterdir() if d.is_dir()))]


def section_ps1kit() -> list[str]:
    out = ["## PS1 kit pieces (Kenney retro, CC0; res://assets/ps1/<pack>/wrapped/<name>.tscn; size x*y*z m; "
           "full table and catalog.png in each pack's CATALOG.md)"]
    for cat in sorted(PS1_DIR.glob("*/CATALOG.md")):
        groups: dict[str, list[str]] = {}
        for line in cat.read_text().splitlines():
            c = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(c) >= 7 and c[0].isdigit():
                sz = "x".join(_f(round(float(v), 1)) for v in c[3].replace("×", "x").split("x"))
                groups.setdefault(c[2], []).append(f"{c[1]} {sz}{'' if c[6] in ('', '-', 'none') else ''}")
        out.append(f"{cat.parent.name}: " + " | ".join(f"{k}: " + ", ".join(v) for k, v in sorted(groups.items())))
    return out


def section_materials() -> list[str]:
    out = ["## Materials",
           "shared (res://assets/shared/materials/<name>.tres): " + ", ".join(sorted(p.stem for p in MAT_DIR.glob("*.tres"))),
           "volcanic (res://assets/shared/materials/volcanic/<name>.tres; ground_* are Terrain materials): "
           + ", ".join(sorted(p.stem for p in (MAT_DIR / "volcanic").glob("*.tres"))),
           "desert (res://assets/shared/materials/desert/<name>.tres; ground_* are Terrain materials, look: vista_desert; docs/recipes/desert.md): "
           + ", ".join(sorted(p.stem for p in (MAT_DIR / "desert").glob("*.tres")))]
    out.append("rock kit (res://assets/shared/prefabs/rock/materials/<name>.tres; world triplanar, any rock piece's `material`): "
               + ", ".join(sorted(p.stem for p in (ROCK_DIR / "materials").glob("*.tres"))))
    if LIB_TEX.exists():
        out.append("library textures (res://assets/library/textures/<id>/<id>.tres): "
                   + ", ".join(sorted(d.name for d in LIB_TEX.iterdir() if d.is_dir())))
    for d in sorted(MODULES_DIR.glob("*/materials")):
        out.append(f"module palette (res://{d.relative_to(ROOT)}/<name>.tres): "
                   + ", ".join(sorted(p.stem for p in d.glob("*.tres"))))
    return out


def cmd_catalog(args):
    kinds = args.kind.split(",") if args.kind else [k for k in KINDS if k not in ("materials", "library", "ps1kit")]
    for k in kinds:
        if k not in KINDS:
            raise SystemExit(f"--kind: unknown {k!r}; choose from {', '.join(KINDS)}")
    out: list[str] = []
    if "modules" in kinds:
        out += section_modules(args.style, args.long)
    if "env" in kinds:
        out += section_env(args.long)
    if "props" in kinds:
        out += section_props()
    if "audio" in kinds:
        out += section_audio()
    if "materials" in kinds:
        out += section_materials()
    if "library" in kinds:
        out += section_library()
    if "ps1kit" in kinds:
        out += section_ps1kit()
    if "materials" not in kinds or "library" not in kinds:
        n_lib = sum(1 for d in LIB_TEX.iterdir() if d.is_dir()) if LIB_TEX.exists() else 0
        out.append(f"## More: `--kind ps1kit` lists the PS1 Kenney pieces; `--kind library` lists {sum(1 for d in LIB_MOD.iterdir() if d.is_dir())} CC0 library models; `--kind materials` lists {len(list(MAT_DIR.glob('*.tres')))} shared, "
                   f"{n_lib} library textures and the module palettes ({sum(1 for _ in MODULES_DIR.glob('*/materials/*.tres'))}).")
    print("\n".join(out))


def add_parser(sub):
    p = sub.add_parser("catalog", help="everything a quick builder can choose from: modules, environments, props, audio, materials")
    p.add_argument("--kind", help=f"comma list of sections: {','.join(KINDS)} (default all)")
    p.add_argument("--style", help="module style folder (e.g. source)")
    p.add_argument("--long", action="store_true", help="full module and environment summaries")
    p.set_defaults(func=cmd_catalog)
