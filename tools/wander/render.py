"""Seeing and testing a place: shots, plan, walk, perf, bake, check, play."""
from __future__ import annotations

import json
import math
import shutil
import time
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
    while d.exists():
        d = base / f"{stamp}-{label}-{n}"; n += 1
    d.mkdir()
    return d


def _link(slug: str, label: str, d: Path) -> None:
    """Keep `<label>` -> newest run and `<label>-prev` -> the one before, for A/B."""
    base = place_dir(slug) / "_shots"
    cur, prev = base / label, base / f"{label}-prev"
    if cur.is_symlink():
        if prev.is_symlink() or prev.exists():
            prev.unlink()
        prev.symlink_to(cur.readlink())
        cur.unlink()
    cur.symlink_to(d.name)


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
    report, more = godot.run_job(_job(args, slug, tasks, d, **extra))
    probs += [p for p in more if p not in probs]
    if link:
        _link(slug, label, d)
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
    sheet.save(out)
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
    d, report, probs = _execute(args, args.slug, tasks, "shots", link=not partial, only=only, views=views)
    shots = report.get("shots", [])
    print(f"GPU: {report.get('gpu')}  run: {d}")
    for s in shots:
        print(f"  {s['name']:<22} {s['path']}   pos={s['pos']} yaw={s['yaw_deg']:.0f}  {s.get('note') or ''}")
    if shots:
        print("contact sheet:", contact_sheet([(s["name"], Path(s["path"])) for s in shots], d / "sheet.png"))
    if "plan" in report:
        print("plan:", draw_plan(report["plan"], d / "plan_annotated.png"))
    # full runs compare with the previous full run; partial runs with the latest full run
    prev = place_dir(args.slug) / "_shots" / ("shots" if partial else "shots-prev")
    if prev.exists() and shots:
        ab = ab_sheet(prev.resolve(), d)
        if ab:
            print("A/B vs previous run (left = previous, right = now):", ab)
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
    dr.line([(20, H - 20), (20 + 5 * ppm, H - 20)], fill=(255, 255, 255), width=3)
    dr.text((20, H - 40), "5 m", fill=(255, 255, 255), font=f)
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
        print("walkthrough sheet:", contact_sheet([(f"{i:02d} -> {f['leg']}", Path(f["path"])) for i, f in enumerate(frames)],
                                               d / "walk_sheet.png", cols=4, tile_w=400))
    _print_problems(report, probs)
    bad = [l for l in walk.get("legs", []) if l["status"] != "ok"]
    return 1 if bad or report.get("errors") else 0


# ------------------------------------------------------------------ perf / bake / check
def cmd_perf(args):
    d, report, probs = _execute(args, args.slug, ["sweep" if args.sweep else "perf"], "perf")
    if args.sweep and "sweep" in report:
        sw = report["sweep"]
        print(f"cost of each effect at view {sw['view']} (baseline {sw['baseline_ms']:.1f} ms):")
        for k, v in sorted(sw["without"].items(), key=lambda kv: kv[1]):
            print(f"  without {k:<15} {v:5.1f} ms   (saves {sw['baseline_ms'] - v:+.1f} ms)")
    p = report.get("perf", {})
    print(f"GPU: {report.get('gpu')}  resolution {p.get('resolution')}")
    for v in p.get("views", []):
        flag = "  <-- over 16.7 ms (60 fps)" if v["gpu_ms_p95"] > 16.7 else ""
        print(f"  {v['name']:<22} frame median {v['gpu_ms_median']:.1f} ms  p95 {v['gpu_ms_p95']:.1f} ms{flag}")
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
    p.set_defaults(func=cmd_shots)

    p = sub.add_parser("plan", help="top-down height-coded plan with markers")
    common(p, "1600x1200")
    p.set_defaults(func=cmd_plan)

    p = sub.add_parser("walk", help="drive the real player spawn -> every waypoint; report + walkthrough frames")
    common(p, "960x540")
    p.add_argument("--every", type=float, default=2.0, help="metres between walkthrough frames")
    p.set_defaults(func=cmd_walk)

    p = sub.add_parser("perf", help="GPU frame time at each shot view")
    common(p, "1600x900")
    p.add_argument("--sweep", action="store_true", help="measure the cost of each post/lighting effect")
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
