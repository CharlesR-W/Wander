"""Key the desert kit's magenta-background plant art (places/desert-plants/art/, GPT-image via
`wander concept desert-plants "..." --art`, prompts in that folder's prompts.md) into alpha textures in
../textures/. Run: python3 -I key_desert_art.py [names]

Uses the nature set's keyer (assets/shared/prefabs/nature/generators/key_art.py: magenta distance ramp,
despill, colour bleed). palm_fronds is re-laid as a 1x4 atlas: one frond per 1024x256 row, stem base at
u = 0, tip at u = 1, the rachis on the row's centre line (gen_palms.py splits each frond into its two
leaflet halves there). Rows 0-2 green, row 3 dead brown.
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
sys.path.insert(0, str(ROOT / "assets/shared/prefabs/nature/generators"))
from key_art import key as _key, bleed   # noqa: E402


def key(rgb):
    """The nature keyer, then a harder despill: these plants have nothing bluer than green (the leaflet tips
    and the reed plumes kept a mauve fringe), so pull R and B down by B's excess over G."""
    out, a = _key(rgb)
    m = np.clip(out[..., 2] - out[..., 1], 0, None)
    out[..., 0] -= m
    out[..., 2] -= m
    return np.clip(out, 0, 255), a

SRC = ROOT / "places/desert-plants/art"
OUT = HERE.parent / "textures"

# name: (source, output size, extra desaturation 0..1, brightness)
JOBS = {
    "reeds_plume": ("reeds_plume.png", (512, 768), 0.1, 1.0),
    "reeds_green": ("reeds_green.png", (768, 768), 0.0, 1.0),
    "oasis_grass": ("oasis_grass.png", (1024, 384), 0.0, 1.0),
    "dry_shrub": ("dry_shrub.png", (1024, 640), 0.0, 1.0),
    "oasis_bush": ("oasis_bush.png", (768, 768), 0.0, 1.0),
}

# max R/G and B/G per texture (straw is about R/G 1.15)
HUE_CLAMP = {"reeds_plume": (1.16, 0.76), "oasis_grass": (1.2, 0.9), "reeds_green": (1.15, 0.95), "dry_shrub": (1.2, 1.0)}


def trim(rgb, a, pad=6):
    ys, xs = np.nonzero(a > 0.3)
    x0, x1 = max(xs.min() - pad, 0), min(xs.max() + pad, a.shape[1])
    y0, y1 = max(ys.min() - pad, 0), ys.max() + 1
    return rgb[y0:y1, x0:x1], a[y0:y1, x0:x1]


def save(name, rgb, a, size):
    rgb = bleed(rgb, a)
    img = Image.fromarray(np.concatenate([np.clip(rgb, 0, 255), a[..., None] * 255], -1).astype(np.uint8), "RGBA")
    img = img.resize(size, Image.LANCZOS)
    img.save(OUT / f"{name}.png", optimize=True)
    print(name, img.size, f"coverage {float((np.asarray(img)[..., 3] > 127).mean()):.2f}")


def run_card(name):
    src, size, desat, gain = JOBS[name]
    rgb, a = key(np.asarray(Image.open(SRC / src).convert("RGB")))
    rgb, a = trim(rgb, a)
    if name in HUE_CLAMP:   # fine, half see-through plumes and blades keep a mauve / red fringe from the magenta: clamp to buff
        rmax, bmax = HUE_CLAMP[name]
        g = rgb[..., 1]
        rgb[..., 0] = np.minimum(rgb[..., 0], g * rmax)
        rgb[..., 2] = np.minimum(rgb[..., 2], g * bmax)
    if desat:
        lum = rgb @ np.array([0.3, 0.59, 0.11])
        rgb = rgb * (1 - desat) + lum[..., None] * desat
    save(name, rgb * gain, a, size)


def run_fronds():
    rgb, a = key(np.asarray(Image.open(SRC / "palm_fronds.png").convert("RGB")))
    H, W = a.shape
    rows = (a > 0.3).sum(1) > 3
    bands, y = [], 0
    while y < H:   # runs of covered rows = one frond each
        if rows[y]:
            y0 = y
            while y < H and rows[y]:
                y += 1
            if y - y0 > 40:
                bands.append((y0, y))
        y += 1
    assert len(bands) == 4, bands
    cells_rgb, cells_a = [], []
    CW, CH = 1024, 256
    for (y0, y1) in bands:
        ba = a[y0:y1]
        xs = np.nonzero((ba > 0.3).any(0))[0]
        x0, x1 = xs.min(), xs.max() + 1
        # rachis: the pixel row covered most continuously over the frond's first 80% (the stiff midrib)
        cov = (ba[:, x0:x0 + int(0.8 * (x1 - x0))] > 0.5).mean(1)
        cov = np.convolve(cov, np.ones(5) / 5, "same")
        r = y0 + int(np.argmax(cov))
        half = max(r - y0, y1 - r) + 4
        top, bot = r - half, r + half
        # pad out of range rows with transparent
        crop_rgb = np.zeros((2 * half, x1 - x0, 3), np.float32)
        crop_a = np.zeros((2 * half, x1 - x0), np.float32)
        s0, s1 = max(top, 0), min(bot, H)
        crop_rgb[s0 - top:s1 - top] = rgb[s0:s1, x0:x1]
        crop_a[s0 - top:s1 - top] = a[s0:s1, x0:x1]
        print(f"  frond rows {y0}-{y1}, rachis {r}, crop {x1 - x0}x{2 * half} (width/length {2 * half / (x1 - x0):.3f})")
        g = crop_rgb[..., 1]   # leaflet tips keep a red fringe from the magenta: clamp the hue (looser for the dead row)
        crop_rgb[..., 0] = np.minimum(crop_rgb[..., 0], g * (1.35 if len(cells_rgb) == 3 else 1.05))
        crop_rgb[..., 2] = np.minimum(crop_rgb[..., 2], g * (0.85 if len(cells_rgb) == 3 else 1.0))
        if len(cells_rgb) == 3:   # the dead frond read hot orange in low sun: darker, less saturated
            lum = crop_rgb @ np.array([0.3, 0.59, 0.11])
            crop_rgb = (crop_rgb * 0.75 + lum[..., None] * 0.25) * 0.78
        crop_rgb = bleed(crop_rgb, crop_a)
        im = Image.fromarray(np.concatenate([np.clip(crop_rgb, 0, 255), crop_a[..., None] * 255], -1).astype(np.uint8), "RGBA")
        im = im.resize((CW, CH), Image.LANCZOS)
        arr = np.asarray(im).astype(np.float32)
        cells_rgb.append(arr[..., :3])
        cells_a.append(arr[..., 3] / 255)
    rgb2 = np.concatenate(cells_rgb, 0)
    a2 = np.concatenate(cells_a, 0)
    img = Image.fromarray(np.concatenate([rgb2, a2[..., None] * 255], -1).astype(np.uint8), "RGBA")
    img.save(OUT / "palm_fronds.png", optimize=True)
    print("palm_fronds", img.size, f"coverage {float((a2 > 0.5).mean()):.2f}")


if __name__ == "__main__":
    for n in (sys.argv[1:] or ["palm_fronds"] + list(JOBS)):
        run_fronds() if n == "palm_fronds" else run_card(n)
