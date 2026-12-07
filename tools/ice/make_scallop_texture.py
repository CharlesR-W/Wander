"""Writes assets/shared/materials/ice_scallops.png (tileable, 1024^2, RGBA, linear data).
Ablation scallops: shallow dishes meeting in sharp curved ridges, as on the walls of real ice caves.
R, G = surface normal x, y (0.5 = flat), B = height (1 on the ridges, 0 in the dish bottoms),
A = soft tileable noise (frost / layer variation). Run: uv run --no-project --with numpy --with scipy --with pillow python tools/ice/make_scallop_texture.py"""
import os
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

N = 1024
CELLS = 42          # dishes per tile
SLOPE = 5.0         # normal strength (height units per tile-fraction)
rng = np.random.default_rng(11)


def tile_noise(octaves, seed):
    """Tileable fBm by filtering white noise in the frequency domain."""
    r = np.random.default_rng(seed)
    out = np.zeros((N, N))
    f = np.fft.fftfreq(N) * N
    fr = np.sqrt(f[:, None] ** 2 + f[None, :] ** 2)
    for freq, amp in octaves:
        spec = np.fft.fft2(r.standard_normal((N, N)))
        band = np.exp(-((fr - freq) / (0.6 * freq + 0.5)) ** 2)
        layer = np.real(np.fft.ifft2(spec * band))
        out += amp * layer / layer.std()
    return out


# jittered points with a minimum spacing (blue-noise-ish), sizes vary naturally
pts = []
min_d = 0.6 / np.sqrt(CELLS)
while len(pts) < CELLS:
    p = rng.random(2)
    ok = True
    for q in pts:
        d = np.abs(p - q); d = np.minimum(d, 1 - d)
        if np.hypot(*d) < min_d: ok = False; break
    if ok: pts.append(p)
pts = np.array(pts)
tree = cKDTree(pts, boxsize=1.0)

yy, xx = np.mgrid[0:N, 0:N] / N
# curved ridges: warp lookup coordinates with smooth tileable noise
wx = tile_noise([(3, 1.0), (6, 0.4)], 1) * 0.012
wy = tile_noise([(3, 1.0), (6, 0.4)], 2) * 0.012
q = np.stack([(xx + wx) % 1.0, (yy + wy) % 1.0], -1).reshape(-1, 2)
d, idx = tree.query(q, k=2)
c1 = pts[idx[:, 0]]; c2 = pts[idx[:, 1]]
dc = c2 - c1; dc -= np.round(dc)                      # periodic
sep = np.hypot(dc[:, 0], dc[:, 1])
e = (d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * sep)         # distance to the bisector (ridge)
t = np.clip(e / (sep * 0.5), 0, 1)                    # 0 on the ridge .. 1 at the dish centre
h = (1 - t) ** 2.2
h = h.reshape(N, N)
# soften the crests a little: at viewing distance a knife-edge ridge reads as a bright line net
from scipy.ndimage import gaussian_filter
h = gaussian_filter(h, 5.0, mode="wrap")
h += 0.012 * tile_noise([(24, 1.0), (48, 0.5)], 3)    # fine melt texture
h = (h - h.min()) / (h.max() - h.min())

gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * N / 2 / N * SLOPE * 10
gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * N / 2 / N * SLOPE * 10
nz = 1.0 / np.sqrt(gx ** 2 + gy ** 2 + 1)
nx = -gx * nz; ny = gy * nz                            # OpenGL convention (+Y up in image = -row)

a = tile_noise([(2, 1.0), (5, 0.6), (11, 0.35), (23, 0.2)], 4)
a = (a - a.min()) / (a.max() - a.min())

img = np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, h, a], -1)
out = "assets/shared/materials/ice_scallops.png"
tmp = out + ".tmp"
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8), ).save(tmp, format="PNG")
os.replace(tmp, out)
print("wrote", out)
