"""Writes textures/relic_noise.png: the tileable weathering noise read by core/kit/relics/relic_surface.gdshader.
R = fine fbm (lichen, moss edges), G = broad blotches (where weather gathers), B = vertical streaks
(stains running down: x varies fast, y slowly; sample with u across, v down), A = grain.
Run: tools/.venv/bin/python assets/shared/prefabs/relics/generators/make_noise.py"""
from pathlib import Path
import numpy as np
from PIL import Image

N = 512
rng = np.random.default_rng(7)


def fbm(octaves, base, persistence=0.55, stretch=(1, 1)):
    out = np.zeros((N, N))
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        fx, fy = base * 2 ** o * stretch[0], base * 2 ** o * stretch[1]
        fx, fy = max(1, int(fx)), max(1, int(fy))
        g = rng.random((fy, fx))
        # periodic bicubic-ish upsample via FFT-free cosine interp
        ys = np.arange(N) * fy / N
        xs = np.arange(N) * fx / N
        y0 = np.floor(ys).astype(int); x0 = np.floor(xs).astype(int)
        ty = ys - y0; tx = xs - x0
        ty = ty * ty * (3 - 2 * ty); tx = tx * tx * (3 - 2 * tx)
        y1 = (y0 + 1) % fy; x1 = (x0 + 1) % fx
        a = g[y0][:, x0]; b = g[y0][:, x1]; c = g[y1][:, x0]; d = g[y1][:, x1]
        tx2 = tx[None, :]; ty2 = ty[:, None]
        v = (a * (1 - tx2) + b * tx2) * (1 - ty2) + (c * (1 - tx2) + d * tx2) * ty2
        out += v * amp
        tot += amp
        amp *= persistence
    out /= tot
    out = (out - out.min()) / (out.max() - out.min())
    return out


r = fbm(6, 8)
g = fbm(4, 3, 0.5)
b = fbm(5, 4, 0.6, stretch=(4, 0.25))
a = fbm(3, 64, 0.5)
img = np.stack([r, g, b, a], -1)
Image.fromarray((img * 255).astype(np.uint8), "RGBA").save(Path(__file__).resolve().parent.parent / "textures" / "relic_noise.png")
print("ok")
