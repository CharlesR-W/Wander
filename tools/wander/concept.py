"""GPT-image via `codex exec` (uses the ChatGPT subscription; no API key).

Concept art goes to places/<slug>/concept/; flat 2D game art (posters, signs, paintings,
notes, labels, sky backdrops) goes to places/<slug>/art/ with --art.
"""
from __future__ import annotations

import shutil
import subprocess
import time
from pathlib import Path

from .paths import place_dir

ART_RULES = ("This is a flat 2D texture for use inside a 3D game, not a scene: fill the whole frame "
             "edge to edge with the artwork itself, straight-on orthographic view, even lighting, "
             "no perspective, no frame/border/wall around it unless asked, no mockup.")


def cmd_concept(args):
    d = place_dir(args.slug)
    sub = "art" if args.art else "concept"
    out = d / sub
    out.mkdir(exist_ok=True)
    use_style = not args.no_style and (not args.art or args.style)
    style = (d / "style.md").read_text().strip() if (d / "style.md").exists() and use_style else ""
    stamp = time.strftime("%Y%m%d-%H%M%S")
    name = args.name or stamp
    files = [out / (f"{name}.png" if args.n == 1 else f"{name}-{i + 1}.png") for i in range(args.n)]
    brief = [
        f"Use your image generation tool to create {args.n} image(s).",
        f"Image prompt: {args.prompt}",
    ]
    if style:
        brief.append(f"Apply this project style guide to every image:\n{style}")
    if args.art:
        brief.append(ART_RULES)
    if args.aspect:
        brief.append(f"Aspect ratio: {args.aspect}.")
    if args.ref:
        brief.append("Attached reference image(s): match their palette, materials and mood (not necessarily the composition).")
    if args.n > 1:
        brief.append("Make the images genuinely different interpretations (composition, time of day, framing), not near-duplicates.")
    brief.append("Save the PNGs exactly to these paths, in order:\n" + "\n".join(str(f) for f in files))
    brief.append("Do not do anything else. Reply with the saved paths and the final prompt(s) you used.")
    cmd = ["codex", "exec", "--skip-git-repo-check", "-s", "workspace-write", "-C", str(out)]
    for r in args.ref or []:
        cmd += ["-i", str(Path(r).resolve())]
    cmd.append("\n\n".join(brief))
    print(f"generating {args.n} image(s) with codex (takes ~1-2 min each)...", flush=True)
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300 + 180 * args.n)
    made = [f for f in files if f.exists()]
    if not made:
        # fall back: newest images in codex's default output dir
        gen = sorted(Path.home().glob(".codex/generated_images/*/*.png"), key=lambda p: p.stat().st_mtime)
        fresh = [g for g in gen if g.stat().st_mtime > time.time() - 300 - 180 * args.n][-args.n:]
        for src, dst in zip(fresh, files):
            shutil.copy(src, dst)
        made = [f for f in files if f.exists()]
    with open(out / "prompts.md", "a") as f:
        f.write(f"\n## {name}\n{args.prompt}\n" + (f"refs: {args.ref}\n" if args.ref else "") + "".join(f"- {m.name}\n" for m in made))
    if not made:
        print("FAILED: no image produced. codex output tail:\n" + (r.stdout + r.stderr)[-1500:])
        return 1
    for m in made:
        print(m)
    return 0


def register(sub):
    p = sub.add_parser("concept", help="generate concept art (or --art: flat 2D game art) with GPT-image via codex")
    p.add_argument("slug")
    p.add_argument("prompt")
    p.add_argument("-n", type=int, default=1, help="number of images (each ~1-2 min)")
    p.add_argument("--ref", action="append", help="reference image (repeatable): a concept, a shot, a photo")
    p.add_argument("--art", action="store_true", help="flat 2D in-game art (poster, sign, painting, label, backdrop) -> art/")
    p.add_argument("--aspect", help="e.g. 16:9, 2:3, 1:1")
    p.add_argument("--name", help="output file stem")
    p.add_argument("--no-style", action="store_true", help="ignore the place's style.md")
    p.add_argument("--style", action="store_true", help="with --art: apply style.md anyway (off by default for --art)")
    p.set_defaults(func=cmd_concept)
