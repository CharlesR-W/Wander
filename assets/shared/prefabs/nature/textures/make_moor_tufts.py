"""Low moorland ground-cover cards for Terrain `grass_textures` (core/kit/terrain.gd):
moor_tufts_grass.png (olive and straw blades) and moor_tufts_heath.png (dark heathy twigs and
dead grass). Drawn, not photographed, so their colours sit in the moor ground's palette and the
blades are thick enough to survive mipmapping (photo clumps shrink to coloured blobs at 10 m).
Run: uv run --project tools python assets/shared/prefabs/nature/textures/make_moor_tufts.py
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent
W, H, SS = 512, 256, 3   # card 2:1, drawn at 3x and downsampled for coverage-correct edges


def blade(dr, rng, x0, h, lean, w0, col, tip):
    """One tapering, curved blade from (x0, bottom) up to height h, as a strip of quads."""
    n = 10
    pts_l, pts_r = [], []
    cx = x0 + lean * h * 0.5
    for i in range(n + 1):
        t = i / n
        # quadratic bend: x moves more near the tip
        x = x0 + (cx - x0) * 2 * t * (1 - t) + (x0 + lean * h - x0) * t * t
        y = H * SS - t * h
        w = w0 * (1 - t) ** 0.8 + 0.6 * SS
        pts_l.append((x - w / 2, y)); pts_r.append((x + w / 2, y))
    for i in range(n):
        t = i / n
        c = tuple(int(col[k] + (tip[k] - col[k]) * t) for k in range(3)) + (255,)
        dr.polygon([pts_l[i], pts_r[i], pts_r[i + 1], pts_l[i + 1]], fill=c)


def card(path, seed, palette, tips, blades, twigs=0):
    rng = random.Random(seed)
    im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    for _ in range(blades):
        # bases bunched towards the middle, tallest in the middle (a tuft's dome)
        u = rng.gauss(0.5, 0.16)
        u = min(max(u, 0.06), 0.94)
        dome = 1 - ((u - 0.5) / 0.5) ** 2
        h = H * SS * rng.uniform(0.35, 0.95) * (0.45 + 0.55 * dome)
        lean = rng.uniform(-0.45, 0.45) + (u - 0.5) * 0.6
        col = rng.choice(palette)
        col = tuple(min(255, max(0, int(c * rng.uniform(0.8, 1.1)))) for c in col)
        tip = rng.choice(tips)
        blade(dr, rng, u * W * SS, h, lean, rng.uniform(4.5, 8.0) * SS, (int(col[0] * 0.55), int(col[1] * 0.55), int(col[2] * 0.55)), col if rng.random() < 0.6 else tip)
    for _ in range(twigs):   # short stubby heath shoots: small dark leaf clusters along a stem
        u = min(max(rng.gauss(0.5, 0.18), 0.05), 0.95)
        dome = 1 - ((u - 0.5) / 0.5) ** 2
        h = H * SS * rng.uniform(0.25, 0.7) * (0.4 + 0.6 * dome)
        x, y = u * W * SS, H * SS
        ang = math.radians(rng.uniform(-35, 35) + (u - 0.5) * 60)
        col = rng.choice(palette)
        steps = 7
        for i in range(steps):
            nx, ny = x + math.sin(ang) * h / steps, y - math.cos(ang) * h / steps
            dr.line([(x, y), (nx, ny)], fill=(60, 45, 35, 255), width=int(2.5 * SS))
            r = rng.uniform(3.5, 6.5) * SS * (1 - i / steps * 0.4)
            c = tuple(min(255, int(col[k] * rng.uniform(0.75, 1.1))) for k in range(3)) + (255,)
            dr.ellipse([nx - r, ny - r * 0.8, nx + r, ny + r * 0.8], fill=c)
            x, y = nx, ny
            ang += math.radians(rng.uniform(-12, 12))
    im = im.resize((W, H), Image.LANCZOS)
    # bleed colour into transparent pixels so mipmaps don't fringe dark
    rgb = im.convert("RGB").filter(ImageFilter.MaxFilter(5))
    bled = Image.composite(im.convert("RGB"), rgb, im.getchannel("A").point(lambda a: 255 if a > 8 else 0))
    out = bled.convert("RGBA")
    out.putalpha(im.getchannel("A"))
    out.save(path)
    print("wrote", path)


if __name__ == "__main__":
    # sRGB, in the moor ground's palette (mossy olive, straw, dead bracken brown)
    card(OUT / "moor_tufts_grass.png", 1,
         palette=[(96, 104, 58), (118, 118, 66), (84, 92, 52), (140, 128, 80), (110, 96, 62)],
         tips=[(170, 150, 100), (150, 140, 90), (128, 110, 72)], blades=260)
    card(OUT / "moor_tufts_heath.png", 2,
         palette=[(74, 70, 46), (88, 74, 56), (96, 72, 70), (70, 78, 50)],
         tips=[(140, 122, 84), (118, 100, 70)], blades=70, twigs=55)
