"""Key the magenta-background foliage art (places/nature-set/art/, GPT-image via `wander concept --art`)
into alpha textures in ../textures/. Run: python3 -I key_art.py

Alpha = distance from pure magenta (soft ramp), magenta spill removed at the edges, colours bled into
the transparent area (so mipmaps and alpha-scissor edges don't go purple or black), cropped, resized.
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
SRC = ROOT / "places/nature-set/art"
OUT = HERE.parent / "textures"

# name: (source, crop box or None = auto-trim, output size, keep cell layout)
JOBS = {
    "pine_tufts": ("pine_tufts.png", None, (1024, 1024), True),
    "leaf_sprays": ("leaf_sprays.png", None, (1024, 1024), True),
    "heather_clump": ("heather_clump.png", "trim", (1024, 512), False),
    "moor_grass": ("moor_grass.png", "trim", (1024, 768), False),
    "gorse_bush": ("gorse_bush.png", "trim", (768, 768), False),
}


def key(rgb, full_despill=True):
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    d = np.sqrt((255 - r) ** 2 + g ** 2 + (255 - b) ** 2)
    # magenta-ness: purple heather flowers keep green > a third of red/blue; the background has none
    m = np.minimum(r, b) - g * 2.2
    a = np.clip((d - 70) / 90, 0, 1)
    a = np.maximum(a, np.clip((60 - m) / 80, 0, 1))
    # despill where partly transparent: pull R and B down toward G
    spill = np.clip(np.minimum(r, b) - g * 1.15, 0, None) * (1 - a) ** 0.5
    if full_despill:   # green plants: nothing should be more magenta than green anywhere
        spill = np.maximum(spill, np.clip(np.minimum(r, b) - g, 0, None))
    out = np.stack([r - spill, g, b - spill], -1)
    out = np.clip(out, 0, 255)
    return out, a


def bleed(rgb, a, iters=24):
    """Spread opaque colours outward into transparent pixels."""
    have = a > 0.5
    col = rgb * have[..., None]
    w = have.astype(np.float32)
    for _ in range(iters):
        pc = np.pad(col, ((1, 1), (1, 1), (0, 0)), mode="edge")
        pw = np.pad(w, 1, mode="edge")
        sc = sum(pc[1 + dy:pc.shape[0] - 1 + dy, 1 + dx:pc.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        sw = sum(pw[1 + dy:pw.shape[0] - 1 + dy, 1 + dx:pw.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        new = (w == 0) & (sw > 0)
        col[new] = sc[new] / sw[new][:, None]
        w = np.where(new, 1.0, w)
    mean = rgb[have].mean(0) if have.any() else np.zeros(3)
    col[w == 0] = mean
    return col


def run(name):
    src, crop, size, cells = JOBS[name]
    im = Image.open(SRC / src).convert("RGB")
    rgb, a = key(np.asarray(im), name != "heather_clump")
    if crop == "trim":
        ys, xs = np.nonzero(a > 0.3)
        pad = 6
        box = (max(xs.min() - pad, 0), max(ys.min() - pad, 0), min(xs.max() + pad, im.width), ys.max() + 1)
        rgb = rgb[box[1]:box[3], box[0]:box[2]]
        a = a[box[1]:box[3], box[0]:box[2]]
    if name == "heather_clump":   # the generated flowers are hot pink; real heather reads dusty mauve
        lum = rgb @ np.array([0.3, 0.59, 0.11])
        rgb = rgb * 0.6 + lum[..., None] * 0.4
    rgb = bleed(rgb, a)
    img = Image.fromarray(np.concatenate([rgb, a[..., None] * 255], -1).astype(np.uint8), "RGBA")
    img = img.resize(size, Image.LANCZOS)
    img.save(OUT / f"{name}.png", optimize=True)
    print(name, img.size, f"coverage {float((np.asarray(img)[..., 3] > 127).mean()):.2f}")


if __name__ == "__main__":
    for n in (sys.argv[1:] or JOBS):
        run(n)
