"""Moss cushions for Terrain `grass_textures` on volcanic ground (docs/recipes/volcanic.md): the low,
lumpy yellow-green Icelandic moss (Racomitrium) that sits on lava and black sand in pillows.
moss_cushion.png (bright yellow-green) and moss_cushion_grey.png (the greyer, drier kind). Drawn, not
photographed: a dome silhouette of overlapping lumps, darker toward the foot, pale tips on top, so it
survives mipmapping as a soft pillow and not a blob.
Run: uv run --project tools python assets/shared/prefabs/volcanic/textures/make_moss_cushions.py
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).parent
W, H, SS = 512, 256, 3


def card(path, seed, base, top, tip, lumps=1400):
    rng = random.Random(seed)
    im = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)
    def prof(u):
        return (1 - u * u) ** 0.6 * (0.75 + 0.25 * math.sin(u * 5 + seed))
    # solid body under the dome, then lumps over it (most of them near its surface)
    body = [(W * SS * (0.5 + u * 0.47), H * SS * (1 - prof(u) * 0.8)) for u in [i / 60 - 1 for i in range(121)]]
    dr.polygon(body + [(W * SS * 0.97, H * SS), (W * SS * 0.03, H * SS)], fill=tuple(base) + (255,))
    for i in range(lumps):
        # lumps under a dome: x across the card, height under the dome profile there
        u = rng.uniform(-1, 1)
        u = math.copysign(abs(u) ** 0.8, u)
        dome = (1 - u * u) ** 0.6 * (0.75 + 0.25 * math.sin(u * 5 + seed))
        t = 1 - rng.random() ** 2.5                   # 0 foot .. 1 top of the dome there (mostly near the top)
        y = H * SS * (1 - dome * t * 0.92)
        x = W * SS * (0.5 + u * 0.47)
        r = SS * rng.uniform(4, 10) * (0.7 + 0.5 * dome)
        k = t ** 1.2
        c = [int(base[j] + (top[j] - base[j]) * k + rng.uniform(-10, 10)) for j in range(3)]
        dr.ellipse([x - r, y - r * 0.8, x + r, y + r * 0.8], fill=tuple(c) + (255,))
        if t > 0.75 and rng.random() < 0.5:   # pale tips catch the light
            rr = r * 0.35
            dr.ellipse([x - rr, y - r * 0.6 - rr, x + rr, y - r * 0.6 + rr], fill=tuple(tip) + (255,))
    # clip the bottom flat (the card stands on the ground) and soften
    im = im.filter(ImageFilter.GaussianBlur(SS * 0.6))
    a = im.getchannel("A").point(lambda v: 255 if v > 120 else 0)
    im.putalpha(a)
    im = im.resize((W, H), Image.LANCZOS)
    im.save(path)
    print("wrote", path)


card(OUT / "moss_cushion.png", 3, base=(34, 38, 16), top=(92, 102, 38), tip=(128, 132, 70))
card(OUT / "moss_cushion_grey.png", 8, base=(36, 40, 28), top=(88, 94, 64), tip=(124, 126, 100))
