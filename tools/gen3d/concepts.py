"""Concept images for set pieces via GPT-image through `codex exec` (ChatGPT subscription).

Mirrors Wander's tools/wander/concept.py. One image per object, or one 2x2 grid image
holding four objects that is then cropped into four inputs.
"""
from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

RULES = ("Product-catalogue style studio photo for an image-to-3D model: a single object, the WHOLE "
         "object in frame with a margin on every side, seen from a slightly elevated three-quarter front "
         "view, on a plain uniform light-grey background, flat even diffuse lighting from all sides, NO cast "
         "shadows, no floor shadow, no reflections, no props other than those described, photorealistic "
         "real-world materials (not stylised, not a render-looking toy), square 1:1 image.")

GRID_RULES = ("A 2x2 grid of four separate square cells, each cell a product-catalogue studio photo of ONE "
              "object, the whole object inside its cell with a generous margin, slightly elevated three-quarter "
              "front view, plain uniform light-grey background, flat even diffuse lighting, NO cast shadows, "
              "photorealistic real-world materials. No borders, labels or text. The four cells are, in reading "
              "order (top-left, top-right, bottom-left, bottom-right):")


def _codex(brief: list[str], out_files: list[Path], timeout: int) -> None:
    out_files[0].parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".concept-", dir=out_files[0].parent) as tmp:
        staged = [Path(tmp) / f.name for f in out_files]
        brief = brief + ["Save the PNGs exactly to these paths, in order:\n" + "\n".join(map(str, staged)),
                         "Do not do anything else. Reply with the saved paths."]
        cmd = ["codex", "exec", "--skip-git-repo-check", "-s", "workspace-write", "-C", tmp, "--", "\n\n".join(brief)]
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        missing = [s.name for s in staged if not s.is_file() or not s.stat().st_size]
        if r.returncode or missing:
            raise RuntimeError(f"codex exited {r.returncode}, missing {missing}: {(r.stdout + r.stderr)[-800:]}")
        for s, f in zip(staged, out_files):
            s.replace(f)


def single(prompt: str, out: Path) -> Path:
    _codex(["Use your image generation tool to create 1 image.", f"Image prompt: {prompt}", RULES], [out], 600)
    return out


def grid(prompts: list[str], out: Path) -> Path:
    assert len(prompts) == 4
    cells = "\n".join(f"{i + 1}. {p}" for i, p in enumerate(prompts))
    _codex(["Use your image generation tool to create 1 square image.", GRID_RULES + "\n" + cells], [out], 600)
    return out


def crop_grid(img_path: Path, outs: list[Path]) -> list[Path]:
    from PIL import Image
    im = Image.open(img_path).convert("RGB")
    w, h = im.size
    boxes = [(0, 0, w // 2, h // 2), (w // 2, 0, w, h // 2), (0, h // 2, w // 2, h), (w // 2, h // 2, w, h)]
    for b, o in zip(boxes, outs):
        o.parent.mkdir(parents=True, exist_ok=True)
        im.crop(b).save(o)
    return outs
