#!/usr/bin/env python3
"""gen3d: text -> GPT-image concept -> TRELLIS.2 on Modal -> normalised GLB (no preview on Modal).

  .venv/bin/python gen3d.py deploy [--containers N]      # (re)deploy the Modal app
  .venv/bin/python gen3d.py prefetch                     # once: weights onto the Volume (CPU only)
  .venv/bin/python gen3d.py one NAME "W,D,H" "prompt"   # single asset
  .venv/bin/python gen3d.py batch items.json [--grid]    # [{name, prompt, size_m:[w,d,h], [image]}]
  .venv/bin/python gen3d.py sheet                        # out/sheet.png from all previews

Scale: uniform, largest model dimension = largest of size_m; base y=0, footprint centred, front +Z.
Outputs: OUT/<name>/<name>.glb, meta.json, input.png (+ input_cut.png).
Concept images are cached in OUT/_concepts/<name>.png; an item's "image" key skips GPT-image.
--grid makes one GPT image per 4 items (2x2) and crops it, instead of one image per item.
Finished assets are skipped on rerun, so an interrupted batch resumes.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("GEN3D_OUT", HERE.parent / "out"))
CONCEPTS = OUT / "_concepts"
sys.path.insert(0, str(HERE))


def ensure_images(items: list[dict], grid: bool, workers: int = 4) -> None:
    import concepts
    todo = [it for it in items if not it.get("image")]
    for it in todo:
        it["image"] = str(CONCEPTS / (f"{it['name']}__grid.png" if grid else f"{it['name']}.png"))
    todo = [it for it in todo if not Path(it["image"]).exists()]
    if not todo:
        return
    if grid:
        jobs = [todo[i:i + 4] for i in range(0, len(todo), 4)]

        def run(group):
            group = group + [group[-1]] * (4 - len(group))  # pad a short last group
            g = CONCEPTS / f"grid-{group[0]['name']}.png"
            if not g.exists():
                concepts.grid([x["prompt"] for x in group], g)
            concepts.crop_grid(g, [Path(x["image"]) for x in group])
    else:
        jobs = todo

        def run(it):
            concepts.single(it["prompt"], Path(it["image"]))
    print(f"GPT-image: {len(jobs)} call(s)...", flush=True)
    with ThreadPoolExecutor(workers) as ex:
        for r in ex.map(lambda j: _safe(run, j), jobs):
            if r:
                print("  concept FAILED:", r, flush=True)


def _safe(fn, arg):
    try:
        fn(arg)
    except Exception as e:  # keep the batch going; the asset is reported as failed later
        return repr(e)[:300]


def generate(items: list[dict], seed: int, pipeline_type: str) -> None:
    import modal
    Gen3D = modal.Cls.from_name("wander-gen3d", "Gen3D")
    todo = [it for it in items if not (OUT / it["name"] / "meta.json").exists() and Path(it["image"]).exists()]
    if not todo:
        print("nothing to do")
        return
    print(f"Modal: {len(todo)} asset(s)...", flush=True)
    t0 = time.time()
    args = [(it["name"], Path(it["image"]).read_bytes(), [float(x) for x in it["size_m"]], seed, pipeline_type, int(it.get("tri_budget", 30000))) for it in todo]
    obj = Gen3D()
    for it, res in zip(todo, obj.generate.starmap(args, return_exceptions=True, order_outputs=True)):
        if isinstance(res, Exception):
            print(f"  {it['name']}: FAILED {res!r}"[:400], flush=True)
            continue
        d = OUT / it["name"]
        d.mkdir(parents=True, exist_ok=True)
        (d / f"{it['name']}.glb").write_bytes(res["glb"])
        (d / "input_cut.png").write_bytes(res["input_cut"])
        (d / "input.png").write_bytes(Path(it["image"]).read_bytes())
        m = res["meta"] | {"prompt": it.get("prompt", ""), "image": it["image"]}
        (d / "meta.json").write_text(json.dumps(m, indent=1))
        print(f"  {it['name']}: {m['triangles']} tris, ratio {m['ratio_whd']}, {m['glb_bytes'] / 1e6:.1f} MB, "
              f"{m['gpu_seconds']} GPU s (${m['est_cost_usd']}), timing {m['timing_s']}", flush=True)
    print(f"wall {time.time() - t0:.0f}s")


def sheet() -> Path | None:
    """Contact sheet of the concept images of finished assets (no 3D previews are rendered)."""
    from PIL import Image, ImageDraw
    ds = sorted(p for p in OUT.iterdir() if (p / "meta.json").exists())
    if not ds:
        return None
    n, c = len(ds), 5
    s = Image.new("RGB", (c * 256, ((n + c - 1) // c) * 276), "white")
    for i, d in enumerate(ds):
        x, y = i % c * 256, i // c * 276
        s.paste(Image.open(d / "input.png").convert("RGB").resize((256, 256)), (x, y))
        ImageDraw.Draw(s).text((x + 4, y + 258), d.name[:40], fill=(0, 0, 0))
    p = OUT / "sheet.png"
    s.save(p)
    return p


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("deploy"); d.add_argument("--containers", type=int, default=1)
    sub.add_parser("prefetch")
    sub.add_parser("smoke")
    o = sub.add_parser("one"); o.add_argument("name"); o.add_argument("size_m", type=lambda t: [float(x) for x in t.split(",")]); o.add_argument("prompt")
    b = sub.add_parser("batch"); b.add_argument("items"); b.add_argument("--grid", action="store_true")
    for p in (o, b):
        p.add_argument("--seed", type=int, default=42)
        p.add_argument("--pipeline", default="1024_cascade", choices=["512", "1024", "1024_cascade", "1536_cascade"])
        p.add_argument("--image", help=argparse.SUPPRESS) if p is o else None
    sub.add_parser("sheet")
    a = ap.parse_args()
    CONCEPTS.mkdir(parents=True, exist_ok=True)
    if a.cmd == "deploy":
        env = os.environ | {"GEN3D_MAX_CONTAINERS": str(a.containers)}
        subprocess.run([sys.executable, "-m", "modal", "deploy", str(HERE / "gen3d_modal.py")], check=True, env=env, cwd=HERE)
    elif a.cmd in ("prefetch", "smoke"):
        import modal
        print(modal.Function.from_name("wander-gen3d", a.cmd).remote())
    elif a.cmd in ("one", "batch"):
        items = ([{"name": a.name, "size_m": a.size_m, "prompt": a.prompt, **({"image": a.image} if a.image else {})}]
                 if a.cmd == "one" else json.loads(Path(a.items).read_text()))
        ensure_images(items, grid=getattr(a, "grid", False))
        generate(items, a.seed, a.pipeline)
        sheet()
    elif a.cmd == "sheet":
        sheet()


if __name__ == "__main__":
    main()
