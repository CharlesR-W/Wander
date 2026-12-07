"""One-off: writes assets/shared/materials/ice_cracks.png (tileable, 512^2).
R = sparse Voronoi crack lines (1 on the crack), G = finer crack network, B = low-frequency blotch mask.
Run: python3 tools/ice/make_crack_texture.py"""
import numpy as np
from PIL import Image

N = 512
rng = np.random.default_rng(7)
yy, xx = np.mgrid[0:N, 0:N] / N

def voronoi_edges(n_pts, width, jag):
    pts = rng.random((n_pts, 2))
    d1 = np.full((N, N), 9.0); d2 = np.full((N, N), 9.0)
    # jagged edges: perturb lookup coords with a small tileable warp
    wx = xx + jag * np.sin(2 * np.pi * (3 * yy + 5 * xx)) * 0.5 + jag * np.sin(2 * np.pi * 11 * yy) * 0.25
    wy = yy + jag * np.sin(2 * np.pi * (4 * xx - 2 * yy)) * 0.5 + jag * np.sin(2 * np.pi * 13 * xx) * 0.25
    for px, py in pts:
        dx = np.abs(wx - px); dx = np.minimum(dx % 1.0, 1.0 - dx % 1.0)
        dy = np.abs(wy - py); dy = np.minimum(dy % 1.0, 1.0 - dy % 1.0)
        d = np.sqrt(dx * dx + dy * dy)
        nd1 = np.minimum(d1, d)
        d2 = np.where(d < d1, d1, np.minimum(d2, d))
        d1 = nd1
    e = d2 - d1
    return np.clip(1.0 - e / width, 0, 1) ** 2

def blotch(freqs):
    v = np.zeros((N, N))
    for f, a in freqs:
        ph = rng.random(4) * 2 * np.pi
        v += a * (np.sin(2 * np.pi * f * xx + ph[0]) * np.sin(2 * np.pi * f * yy + ph[1])
                  + np.sin(2 * np.pi * f * (xx + yy) + ph[2]) * 0.5)
    v = (v - v.min()) / (v.max() - v.min())
    return v

r = voronoi_edges(10, 0.018, 0.006)
g = voronoi_edges(40, 0.008, 0.004)
b = blotch([(1, 1.0), (2, 0.6), (3, 0.4), (5, 0.2)])
img = np.stack([r, g, b], -1)
Image.fromarray((img * 255).astype(np.uint8)).save("assets/shared/materials/ice_cracks.png")
print("ok")
