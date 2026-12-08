"""Compose the spruce/fir foliage-card atlas (../textures/spruce_sprays.png, 2x2 cells of 512 px) from real
fir sprigs: Poly Haven fir_tree_01's twig texture (CC0, src/fir_tree_01_twigs.png = its twig_diff with
twig_alpha as alpha). Each cell is one flat branch spray as seen from above: a stem from the twig base at
(0.04, 0.62) of the cell (gen_trees.py FOLIAGE anchor) running right, sprigs fanning off both sides and a
leading sprig at the tip. Lower layers are drawn darker (self-shadow inside the spray), the colour is pulled
toward a dark blue-green, and colours are bled into the transparent area so mipmaps keep the edge colour.
Run: python3 -I make_conifer_sprays.py
"""
import math
import random
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "textures"
SRC = HERE / "src/fir_tree_01_twigs.png"
# sprig boxes in the 2048 px source (x0, y0, x1, y1); every sprig's stem base is at the bottom, tip up
SPRIGS = [(624, 816, 1320, 1592), (1296, 928, 1960, 1704), (1336, 80, 1920, 760), (384, 96, 880, 640)]
CELL = 512
ANCHOR = (0.04, 0.5)     # gen_trees.py FOLIAGE["spruce"] anchor


def load_sprigs():
    im = Image.open(SRC).convert("RGBA")
    out = []
    for box in SPRIGS:
        s = im.crop(box)
        arr = np.array(s)
        arr[..., 3] = np.where(largest_component(arr[..., 3] > 40), arr[..., 3], 0)
        s = Image.fromarray(arr, "RGBA")
        a = arr[..., 3]
        ys, xs = np.nonzero(a > 40)
        s = s.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
        out.append(s)
    return out


def largest_component(mask, k=4):
    """Mask of the biggest 8-connected blob (found at 1/k resolution, grown back by a pixel band):
    drops neighbouring sprigs and bark slivers that fall inside a sprig's box."""
    from collections import deque
    h, w = mask.shape
    sm = mask[:h // k * k, :w // k * k].reshape(h // k, k, w // k, k).any((1, 3))
    lab = np.zeros(sm.shape, int)
    best, best_n, cur = 0, 0, 0
    for y, x in zip(*np.nonzero(sm)):
        if lab[y, x]:
            continue
        cur += 1
        q = deque([(y, x)])
        lab[y, x] = cur
        n = 0
        while q:
            cy, cx = q.popleft()
            n += 1
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    ny, nx = cy + dy, cx + dx
                    if 0 <= ny < sm.shape[0] and 0 <= nx < sm.shape[1] and sm[ny, nx] and not lab[ny, nx]:
                        lab[ny, nx] = cur
                        q.append((ny, nx))
        if n > best_n:
            best, best_n = cur, n
    keep = np.repeat(np.repeat(lab == best, k, 0), k, 1)
    out = np.zeros_like(mask)
    out[:keep.shape[0], :keep.shape[1]] = keep
    return out


def paste_sprig(canvas, sprig, base, ang, length, shade):
    """Rotate the sprig (base bottom-centre, pointing up) to point along `ang` (radians, image coords,
    0 = +x, positive = down), scale to `length` px, and alpha-composite it with its base at `base`."""
    w, h = sprig.size
    k = length / h
    s = sprig.resize((max(2, int(w * k)), max(2, int(h * k))), Image.LANCZOS)
    arr = np.asarray(s).astype(np.float32)
    arr[..., :3] *= shade
    s = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
    # pointing up = angle -90 deg in image coords; PIL rotates counter-clockwise
    deg = -math.degrees(ang) - 90
    r = s.rotate(deg, resample=Image.BICUBIC, expand=True)
    # where did the base (bottom centre) land? rotate its offset from the centre
    cx, cy = s.size[0] / 2, s.size[1] / 2
    bx, by = 0.0, s.size[1] / 2          # base offset from centre (image coords)
    t = math.radians(deg)
    rx = bx * math.cos(t) + by * math.sin(t)
    ry = -bx * math.sin(t) + by * math.cos(t)
    px = int(base[0] - (r.size[0] / 2 + rx))
    py = int(base[1] - (r.size[1] / 2 + ry))
    canvas.alpha_composite(r, (max(px, 0), max(py, 0)), (max(-px, 0), max(-py, 0)))


def spray(sprigs, seed):
    rnd = random.Random(seed)
    big = sprigs
    c = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
    x0, y0 = ANCHOR[0] * CELL, ANCHOR[1] * CELL
    L = CELL * 0.84
    bend = rnd.uniform(-0.12, 0.05)
    def stem(t):
        return (x0 + t * L, y0 + math.sin(t * 2.2) * bend * L * 0.5 - t * t * 0.06 * L)
    # bare stem: a few brown strokes
    from PIL import ImageDraw
    d = ImageDraw.Draw(c)
    pts = [stem(i / 20) for i in range(21)]
    d.line(pts, fill=(58, 44, 32, 255), width=5)
    # two layers: under (darker, wider spread) then over
    for layer, shade in ((0, 0.55), (1, 0.85), (2, 1.0)):
        n = (9, 8, 6)[layer]
        for i in range(n):
            t = 0.08 + 0.84 * (i + rnd.uniform(-0.3, 0.3)) / n
            t = min(max(t, 0.05), 0.92)
            bx, by = stem(t)
            side = 1 if (i + layer) % 2 else -1
            spread = rnd.uniform(0.55, 1.05) if layer < 2 else rnd.uniform(0.25, 0.6)
            ang = side * spread + rnd.uniform(-0.1, 0.1)
            size = CELL * (0.44 - 0.26 * t) * rnd.uniform(0.85, 1.15) * (1.0 if layer < 2 else 0.8)
            sp = rnd.choice(big)
            paste_sprig(c, sp, (bx, by), ang, size, shade * rnd.uniform(0.9, 1.05))
    # leading sprig at the tip
    tx, ty = stem(0.8)
    paste_sprig(c, rnd.choice(big), (tx, ty), rnd.uniform(-0.12, 0.08), CELL * 0.22, 1.0)
    return c


def bleed(rgb, a, iters=24):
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
    col[w == 0] = rgb[have].mean(0) if have.any() else 0
    return col


def main():
    sprigs = load_sprigs()
    atlas = Image.new("RGBA", (CELL * 2, CELL * 2), (0, 0, 0, 0))
    for i in range(4):
        atlas.alpha_composite(spray(sprigs, 101 + i * 7), ((i % 2) * CELL, (i // 2) * CELL))
    arr = np.asarray(atlas).astype(np.float32)
    rgb, a = arr[..., :3], arr[..., 3] / 255.0
    # toward a dark blue-green spruce colour, keeping the photo's light/dark texture
    lum = rgb @ np.array([0.3, 0.59, 0.11])
    target = np.array([0.62, 0.86, 0.74])     # hue of Norway spruce needles relative to luminance
    rgb = rgb * 0.45 + (lum[..., None] * target) * 0.55
    rgb = bleed(rgb, a)
    out = np.concatenate([np.clip(rgb, 0, 255), (a[..., None] * 255)], -1).astype(np.uint8)
    Image.fromarray(out, "RGBA").save(OUT / "spruce_sprays.png", optimize=True)
    print("spruce_sprays", f"coverage {float((a > 0.5).mean()):.2f}")


if __name__ == "__main__":
    main()
