"""Seeing and testing a place: shots, plan, walk, perf, bake, check, play."""
from __future__ import annotations

import json
import re
import math
import os
import shutil
import time
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from . import godot
from .paths import PLACES, ROOT, place_dir


def _font(size: int):
    for f in ["/usr/share/fonts/TTF/DejaVuSans.ttf", "/usr/share/fonts/noto/NotoSans-Regular.ttf",
              "/usr/share/fonts/liberation/LiberationSans-Regular.ttf"]:
        if Path(f).exists():
            return ImageFont.truetype(f, size)
    return ImageFont.load_default()


def _run_dir(slug: str, label: str) -> Path:
    base = place_dir(slug) / "_shots"
    base.mkdir(exist_ok=True)
    (base / ".gdignore").touch()  # keep Godot from importing renders
    stamp = time.strftime('%Y%m%d-%H%M%S')
    d = base / f"{stamp}-{label}"
    n = 2
    while True:
        try:
            d.mkdir()
            return d
        except FileExistsError:
            d = base / f"{stamp}-{label}-{n}"
            n += 1


def _link(slug: str, label: str, d: Path) -> Path | None:
    """Publish a completed run and retain the previous completed run for A/B."""
    base = place_dir(slug) / "_shots"
    cur, prev = base / label, base / f"{label}-prev"
    with godot._flock(base / f".{label}.lock"), tempfile.TemporaryDirectory(dir=base) as tmp:
        link = Path(tmp) / "link"
        previous = cur.readlink() if cur.is_symlink() else None
        if previous:
            link.symlink_to(previous)
            os.replace(link, prev)
        link.symlink_to(d.name)
        os.replace(link, cur)
        return base / previous if previous else None


KEEP_RUNS = 3               # newest runs kept per place and label, besides the linked ones
KEEP_YOUNGER_S = 2 * 3600   # never prune a run this young: another agent may still be rendering it


def _prune(slug: str, label: str) -> None:
    """Delete old runs of this label so `_shots` stays bounded (it reached 90 GB in a week).

    Kept: the `<label>` and `<label>-prev` targets, the newest KEEP_RUNS, anything younger than
    KEEP_YOUNGER_S, and any run holding a `.keep` file (touch one in a run that a doc cites)."""
    base = place_dir(slug) / "_shots"
    pat = re.compile(rf"\d{{8}}-\d{{6}}-{re.escape(label)}(-\d+)?")
    try:
        with godot._flock(base / f".{label}.lock"):
            linked = {l.readlink().name for l in (base / label, base / f"{label}-prev") if l.is_symlink()}
            runs = sorted(p.name for p in base.iterdir()
                          if pat.fullmatch(p.name) and p.is_dir() and not p.is_symlink())
            now = time.time()
            for name in runs[:-KEEP_RUNS]:
                p = base / name
                if name in linked or (p / ".keep").exists() or now - p.stat().st_mtime < KEEP_YOUNGER_S:
                    continue
                shutil.rmtree(p, ignore_errors=True)
    except OSError:
        pass  # pruning is housekeeping; it must never fail a render


def _job(args, slug: str, tasks: list[str], out: Path, **extra) -> dict:
    w, h = (int(x) for x in getattr(args, "res", "1280x720").split("x"))
    job = {"scene": f"res://places/{slug}/place.tscn", "out": str(out), "tasks": tasks,
           "width": w, "height": h, "settle_frames": getattr(args, "settle", 60),
           "quality": getattr(args, "quality", "medium")}
    job.update(extra)
    return job


def _execute(args, slug, tasks, label, link=True, **extra):
    probs = godot.import_assets()
    d = _run_dir(slug, label)
    # A whole-station walk takes 8+ minutes alone and longer when other agents are rendering.
    report, more = godot.run_job(_job(args, slug, tasks, d, **extra),
                                 timeout=1800 if "walk" in tasks else 600)
    probs += [p for p in more if p not in probs]
    if link:
        _link(slug, label, d)
    _prune(slug, label)
    return d, report, probs


def _print_problems(report: dict, probs: list[str]) -> None:
    errs = report.get("errors", [])
    if errs or probs:
        print("\nPROBLEMS:")
        for e in errs:
            print("  harness:", e)
        for p in probs[:40]:
            print("  godot:", p)
        if len(probs) > 40:
            print(f"  ... {len(probs) - 40} more in godot.log")


def contact_sheet(paths: list[tuple[str, Path]], out: Path, cols: int = 2, tile_w: int = 800) -> Path:
    ims = [(n, Image.open(p)) for n, p in paths]
    if not ims:
        return out
    th = int(tile_w * ims[0][1].height / ims[0][1].width)
    rows = math.ceil(len(ims) / cols)
    sheet = Image.new("RGB", (cols * tile_w, rows * (th + 28)), (12, 12, 14))
    dr = ImageDraw.Draw(sheet)
    f = _font(18)
    for i, (n, im) in enumerate(ims):
        x, y = (i % cols) * tile_w, (i // cols) * (th + 28)
        sheet.paste(im.convert("RGB").resize((tile_w, th), Image.LANCZOS), (x, y + 28))
        dr.text((x + 8, y + 4), n, fill=(230, 230, 220), font=f)
    sheet.save(out, compress_level=1)  # the default level took over a second per sheet
    return out


# ------------------------------------------------------------------ shots
def cmd_shots(args):
    only = args.only.split(",") if args.only else []
    views = []
    for v in args.view or []:
        name, pos, look = v.split(":")
        views.append({"name": name, "pos": [float(x) for x in pos.split(",")], "look": [float(x) for x in look.split(",")]})
    tasks = ["shots"] + (["plan"] if not args.no_plan else [])
    partial = bool(only or views)
    # A draft is for iteration: a quarter of the pixels and a third of the settle frames. Drafts
    # have their own label and links, so A/B never sets a draft beside a full render.
    label = "shots-draft" if args.draft else "shots"
    if args.draft:
        w, h = (int(x) for x in args.res.split("x"))
        args.res, args.settle = f"{w // 2}x{h // 2}", min(args.settle, 20)
    d, report, probs = _execute(args, args.slug, tasks, label, link=False, only=only, views=views)
    shots = report.get("shots", [])
    if args.draft:
        print(f"DRAFT at {args.res}, {args.settle} settle frames: for layout and rough light only. "
              "Judge the picture on a run without --draft.")
    print(f"GPU: {report.get('gpu')}  run: {d}")
    for s in shots:
        print(f"  {s['name']:<22} {s['path']}   pos={s['pos']} yaw={s['yaw_deg']:.0f}  {s.get('note') or ''}")
    if shots:
        tag = "DRAFT " if args.draft else ""
        print("contact sheet:", contact_sheet([(tag + s["name"], Path(s["path"])) for s in shots], d / "sheet.png"))
    if "plan" in report:
        print("plan:", draw_plan(report["plan"], d / "plan_annotated.png"))
    # full runs compare with the previous full run; partial runs with the latest full run
    prev = (d.parent / label).resolve() if partial else _link(args.slug, label, d)
    if prev and prev.is_dir() and shots:
        ab = ab_sheet(prev, d)
        if ab:
            print(f"A/B vs previous {'draft' if args.draft else 'run'} (left = previous, right = now):", ab)
    _print_problems(report, probs)


def ab_sheet(prev: Path, cur: Path) -> Path | None:
    pairs = []
    for p in sorted(cur.glob("shot_*.png")):
        q = prev / p.name
        if q.exists():
            pairs += [(f"BEFORE {p.stem[5:]}", q), (f"NOW {p.stem[5:]}", p)]
    if not pairs:
        return None
    return contact_sheet(pairs, cur / "ab.png", cols=2, tile_w=640)


# ------------------------------------------------------------------ plan
def draw_plan(plan: dict, out: Path, walk: dict | None = None) -> Path:
    im = Image.open(plan["path"]).convert("RGB")
    W, H = im.size
    ppm = H / plan["size_m"]
    cx, cz = plan["center"]
    to_px = lambda x, z: (W / 2 + (x - cx) * ppm, H / 2 + (z - cz) * ppm)
    dr = ImageDraw.Draw(im)
    f = _font(14)
    # scale bar
    bar = next(b for b in (5, 10, 20, 50, 100, 200, 500) if b * ppm >= W / 12 or b == 500)
    dr.line([(20, H - 20), (20 + bar * ppm, H - 20)], fill=(255, 255, 255), width=3)
    dr.text((20, H - 40), f"{bar} m", fill=(255, 255, 255), font=f)
    if walk:
        pts = [to_px(p[0], p[2]) for p in walk.get("route", [])]
        if len(pts) > 1:
            dr.line(pts, fill=(230, 60, 50), width=3)
    for m in plan["markers"]:
        x, y = to_px(m["pos"][0], m["pos"][2])
        yaw = math.radians(m.get("yaw_deg") or 0)
        fx, fy = -math.sin(yaw), -math.cos(yaw)   # Godot -Z forward, rotated by yaw; screen y = +z
        if m["kind"] == "spawn":
            dr.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(60, 220, 90))
            dr.line([(x, y), (x + fx * 22, y + fy * 22)], fill=(60, 220, 90), width=3)
            dr.text((x + 9, y - 18), "Spawn", fill=(60, 220, 90), font=f)
        elif m["kind"] == "shot":
            half = math.radians((m.get("fov") or 72) / 2) * 1.3
            L = 40
            a1 = (x + L * -math.sin(yaw - half), y + L * -math.cos(yaw - half))
            a2 = (x + L * -math.sin(yaw + half), y + L * -math.cos(yaw + half))
            dr.polygon([(x, y), a1, a2], outline=(250, 200, 40))
            dr.text((x + 6, y + 4), m["name"], fill=(250, 200, 40), font=f)
        elif m["kind"] == "waypoint":
            dr.ellipse([x - 6, y - 6, x + 6, y + 6], outline=(80, 200, 255), width=3)
            dr.text((x + 8, y - 6), m["name"], fill=(80, 200, 255), font=f)
    if walk:
        for leg in walk.get("legs", []):
            if leg["status"] != "ok":
                tgt = next((m for m in plan["markers"] if m["name"] == leg["to"]), None)
                if tgt:
                    x, y = to_px(tgt["pos"][0], tgt["pos"][2])
                    dr.line([(x - 9, y - 9), (x + 9, y + 9)], fill=(255, 40, 40), width=4)
                    dr.line([(x - 9, y + 9), (x + 9, y - 9)], fill=(255, 40, 40), width=4)
    im.save(out)
    return out


def cmd_plan(args):
    d, report, probs = _execute(args, args.slug, ["plan"], "plan")
    if "plan" in report:
        print("plan:", draw_plan(report["plan"], d / "plan_annotated.png"))
        b = report["plan"]["bounds"]
        print(f"bounds: {b[0]} .. {b[1]}  (metres)")
    _print_problems(report, probs)


# ------------------------------------------------------------------ walk
def cmd_walk(args):
    d, report, probs = _execute(args, args.slug, ["plan", "walk"], "walk", walk_frame_every_m=args.every)
    walk = report.get("walk", {})
    print(f"navmesh polygons: {report.get('navmesh_polygons')}")
    total_s = 0.0
    for leg in walk.get("legs", []):
        total_s += leg.get("seconds_at_walk_speed", 0)
        ev = "; ".join(leg["events"])
        print(f"  -> {leg['to']:<20} {leg['status']:<11} walked {leg['walked_m']:.1f} m  {ev}")
    print(f"total walk time at normal speed: {total_s:.0f} s")
    if "plan" in report:
        print("route plan:", draw_plan(report["plan"], d / "plan_route.png", walk))
    frames = walk.get("frames", [])
    if frames:
        # a long route makes hundreds of frames: keep at most 48, evenly spaced along the route (first and
        # last kept), in a 6-wide grid, so the sheet is one screenful to read; every frame stays on disk
        keep = list(range(len(frames)))
        if len(frames) > 48:
            keep = sorted({round(k * (len(frames) - 1) / 47) for k in range(48)})
        print("walkthrough sheet:", contact_sheet([(f"{i:03d} -> {frames[i]['leg']}", Path(frames[i]["path"])) for i in keep],
                                               d / "walk_sheet.png", cols=6 if len(keep) > 24 else 4,
                                               tile_w=320 if len(keep) > 24 else 400),
              f"({len(keep)} of {len(frames)} frames; all in walk_NNN.png)" if len(keep) < len(frames) else "")
    _print_problems(report, probs)
    bad = [l for l in walk.get("legs", []) if l["status"] != "ok"]
    return 1 if bad or report.get("errors") else 0


def cmd_teleports(args):
    d, report, probs = _execute(args, args.slug, ["teleports"], "teleports")
    tps = report.get("teleports", [])
    print(f"GPU: {report.get('gpu')}  run: {d}")
    for t in tps:
        ev = "; ".join(t["events"])
        print(f"  {'ok ' if t['ok'] else 'BAD'} {t['order']:>2} {t['label'] or t['name']:<22} floor={t['on_floor']!s:<5} "
              f"across {t['across_m']:.2f} m  dy {t['dy_m']:+.2f} m  lowest {t['lowest_dy_m']:+.2f} m"
              + (f"  overlaps {t['overlaps']}" if t["overlaps"] else "") + (f"  {ev}" if ev else ""))
    shots = [(f"{t['order']} {t['label'] or t['name']}" + ("" if t["ok"] else "  BAD"), Path(t["path"])) for t in tps]
    if report.get("pause_goto"):
        shots.append(("pause menu: Go to", Path(report["pause_goto"])))
    if shots:
        print("sheet:", contact_sheet(shots, d / "sheet.png", cols=3, tile_w=560))
    _print_problems(report, probs)
    return 1 if any(not t["ok"] for t in tps) or report.get("errors") else 0


# ------------------------------------------------------------------ perf / bake / check
def _parse_views(args):
    views = []
    for v in getattr(args, "view", None) or []:
        name, pos, look = v.split(":")
        views.append({"name": name, "pos": [float(x) for x in pos.split(",")], "look": [float(x) for x in look.split(",")]})
    return views


def cmd_perf(args):
    only = args.only.split(",") if args.only else []
    extra = {"only": only, "views": _parse_views(args)}
    task = "sweep" if args.sweep else "perf"
    if args.profile:
        extra["profile"] = True
    if args.present:
        extra["present"] = True
    if args.draws:
        task = "draws"
        extra["draw_groups"] = args.draws.split(",")
    if args.floor or args.floor_steps:
        task = "floor"
        extra.update(floor_groups=args.floor.split(",") if args.floor else [], floor_mode=args.floor_mode,
                     perf_settle=20, perf_frames=60)
        if args.floor_steps:
            extra["floor_steps"] = re.split(r",(?![^()]*\))", args.floor_steps)   # commas inside (...) stay
    d, report, probs = _execute(args, args.slug, [task], "perf", **extra)
    for dv in report.get("draws", []):
        print(f"[{dv['view']}] draws {dv['draws']} prims {dv['prims'] / 1000:.0f}k")
        for g, (dd, dp) in sorted(dv["groups"].items(), key=lambda kv: -kv[1][0])[:args.draws_top]:
            print(f"  {g:<48} draws {dd:5d}  prims {dp / 1000:6.0f}k")
    if args.draws:
        _print_problems(report, probs)
        return
    for st in report.get("floor", []):
        print(f"[{st['step']}]")
        for v in st["views"]:
            print(f"  {v['name']:<22} wall {v['gpu_ms_median']:5.1f}  proc {v['process_ms']:5.1f}  rcpu {v['render_cpu_ms']:5.1f}  rgpu {v['render_gpu_ms']:5.1f}  draws {v['draw_calls']:5d} prims {v['primitives'] / 1000:6.0f}k")
    if args.sweep and "sweep" in report:
        sw = report["sweep"]
        print(f"cost of each effect at view {sw['view']} (baseline {sw['baseline_ms']:.1f} ms):")
        for k, v in sorted(sw["without"].items(), key=lambda kv: kv[1]):
            print(f"  without {k:<15} {v:5.1f} ms   (saves {sw['baseline_ms'] - v:+.1f} ms)")
    p = report.get("perf", {})
    for v in p.get("views", []) if args.profile else []:
        pr = v.get("profile", {})
        print(f"[{v['name']}] wall {v['gpu_ms_median']:.1f}  process {v.get('process_only_ms', 0):.1f}  physics {v.get('physics_ms', 0):.1f}  objects {v.get('objects', 0):.0f}")
        top = sorted(pr.items(), key=lambda kv: -max(kv[1]))[:args.profile_top]
        for nm, (c, g) in top:
            print(f"  {nm[:60]:<60} cpu {c:6.2f}  gpu {g:6.2f}")
    print(f"GPU: {report.get('gpu')}  resolution {p.get('resolution')}")
    # the Intel GPU shares power and memory bandwidth with the CPU: other work on the machine slows it
    busy, cpus = p.get("cpu_busy"), p.get("cpus", 12) or 12
    noisy = [v["name"] for v in p.get("views", []) if v["gpu_ms_p95"] > 1.6 * v["gpu_ms_median"]]
    if (busy is not None and busy > 2.5 / cpus) or noisy:
        print(f"WARNING: the machine was busy while measuring (CPU {busy * 100 if busy is not None else 0:.0f}% "
              f"busy, load {p.get('load_before')} -> {p.get('load_after')}{'; p95 > 1.6 x median: ' + ', '.join(noisy) if noisy else ''}). "
              "Other agents' CPU work slows the Intel GPU by up to 2x: these numbers are pessimistic; re-run when it is quiet.")
    for v in p.get("views", []):
        flag = "  <-- over 16.7 ms (60 fps)" if v["gpu_ms_p95"] > 16.7 else ""
        dc = f"  draws {v['draw_calls']} prims {v['primitives'] / 1000:.0f}k  shadow draws {v['shadow_draw_calls']} prims {v['shadow_primitives'] / 1000:.0f}k" if "draw_calls" in v else ""
        cg = f"  proc {v['process_ms']:.1f} rcpu {v['render_cpu_ms']:.1f} rgpu {v['render_gpu_ms']:.1f}" if "process_ms" in v else ""
        print(f"  {v['name']:<22} frame median {v['gpu_ms_median']:.1f} ms  p95 {v['gpu_ms_p95']:.1f} ms{cg}{dc}{flag}")
    _print_problems(report, probs)


def cmd_bake(args):
    d, report, probs = _execute(args, args.slug, ["bake"], "bake")
    for b in report.get("bake", []):
        print(f"  VoxelGI {b['node']}: {'saved' if b['ok'] else 'FAILED'} {b['path']}")
    if not report.get("bake"):
        print("no VoxelGI nodes in this place")
    _print_problems(report, probs)


def cmd_check(args):
    slugs = [args.slug] if args.slug else sorted(p.name for p in PLACES.iterdir() if (p / "place.tscn").exists())
    probs = godot.import_assets()
    bad = 0
    for s in slugs:
        d = _run_dir(s, "check")
        report, more = godot.run_job(_job(args, s, [], d))
        issues = report.get("errors", []) + [p for p in more if p not in probs]
        print(f"{s}: {'OK' if not issues else f'{len(issues)} problem(s)'}")
        for i in issues[:30]:
            print("   ", i)
        bad += bool(issues)
        shutil.rmtree(d)
    if probs:
        print("import problems:")
        for p in probs[:30]:
            print("   ", p)
    return 1 if bad or probs else 0


def cmd_play(args):
    scene = f"res://places/{args.slug}/place.tscn" if args.slug else None
    if args.slug:
        place_dir(args.slug)
    godot.import_assets()
    godot.play(scene)
    print("launched", scene or "hub")


def register(sub):
    def common(p, res="1280x720"):
        p.add_argument("slug")
        p.add_argument("--res", default=res, help="render resolution WxH")
        p.add_argument("--settle", type=int, default=60, help="frames to wait per view (fog/GI converge)")
        p.add_argument("--quality", default="medium", choices=["low", "medium", "high", "ultra"])

    p = sub.add_parser("shots", help="render all shot markers + spawn view + plan, off-screen")
    common(p)
    p.add_argument("--only", help="comma-separated shot names")
    p.add_argument("--view", action="append", help="ad-hoc view NAME:x,y,z:lookx,looky,lookz (repeatable)")
    p.add_argument("--no-plan", action="store_true")
    p.add_argument("--draft", action="store_true",
                   help="quick look: half resolution, 20 settle frames; kept and A/B-compared apart from full runs")
    p.set_defaults(func=cmd_shots)

    p = sub.add_parser("plan", help="top-down height-coded plan with markers")
    common(p, "1600x1200")
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("walk", help="drive the real player spawn -> every waypoint; report + walkthrough frames")
    common(p, "960x540")
    p.add_argument("--every", type=float, default=2.0, help="metres between walkthrough frames")
    p.set_defaults(func=cmd_walk)

    p = sub.add_parser("teleports", help="jump the player to each teleport marker: landing check + view, and the Go to menu")
    common(p, "960x540")
    p.set_defaults(func=cmd_teleports)

    p = sub.add_parser("perf", help="frame time on the Intel GPU at each shot view (off-screen; takes every lane)")
    common(p, "1600x900")
    p.add_argument("--sweep", action="store_true", help="measure the cost of each post/lighting effect")
    p.add_argument("--only", help="comma-separated shot names (sweep: the first view only)")
    p.add_argument("--floor", help="comma-separated node paths: measure the place with these hidden/freed (see harness _task_floor)")
    p.add_argument("--floor-mode", default="cumulative", choices=["cumulative", "each"])
    p.add_argument("--floor-steps", help="comma-separated cumulative steps verb:path[:Class] (hide, free, off, stop, mute)")
    p.add_argument("--view", action="append", help="ad-hoc view NAME:x,y,z:lookx,looky,lookz (repeatable)")
    p.add_argument("--draws", help="comma-separated node paths ('Path/*' = its children): draw calls and primitives each group adds per view (untimed, any lane)")
    p.add_argument("--profile", action="store_true", help="per-pass CPU/GPU ms from Godot's frame profiler, plus process/physics ms")
    p.add_argument("--present", action="store_true", help="measure with the presenting loop instead of off-screen. On the Intel lane under cage presenting fails every frame and reads 10-22 ms slow; off-screen (the default) is the figure to budget against")
    p.add_argument("--profile-top", type=int, default=25, help="passes listed per view with --profile")
    p.add_argument("--draws-top", type=int, default=12, help="groups listed per view with --draws")
    p.set_defaults(func=cmd_perf)

    p = sub.add_parser("bake", help="bake VoxelGI nodes")
    common(p)
    p.set_defaults(func=cmd_bake)

    p = sub.add_parser("check", help="import + load each place, report script/scene errors")
    p.add_argument("slug", nargs="?")
    p.set_defaults(func=cmd_check, res="640x360", settle=1)

    p = sub.add_parser("play", help="launch a place (or the hub) on the desktop")
    p.add_argument("slug", nargs="?")
    p.set_defaults(func=cmd_play)
