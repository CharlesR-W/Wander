# Generates arrival-wing textures (2026-12-06). Run: python3 arr_textures.py <this dir>
#  arr_clad_*      exterior insulated sandwich panels: 2.4 m square tile, a joint every 1.2 m (vertical),
#                  shallow micro-ribs every 0.15 m, faint vertical weather streaks. World triplanar.
#  arr_prints_*    a pair of old boot prints, half filled with drift: 0.5 m x 1.5 m (decal), RGBA.
import os, sys
import numpy as np
from PIL import Image

out = sys.argv[1]


def fnoise(shape, lo, hi, seed):
    """Periodic band-limited noise in [-1,1], wavelengths lo..hi pixels."""
    r = np.random.default_rng(seed)
    w = r.standard_normal(shape)
    F = np.fft.fft2(w)
    fy = np.fft.fftfreq(shape[0])[:, None]; fx = np.fft.fftfreq(shape[1])[None, :]
    f = np.sqrt(fx**2 + fy**2) + 1e-9
    mask = (f >= 1.0 / hi) & (f <= 1.0 / lo)
    x = np.real(np.fft.ifft2(F * mask / np.sqrt(f)))
    return x / (np.abs(x).max() + 1e-9)


def normal_from_height(h, strength):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength
    dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength
    n = np.stack([-dx, dy, np.ones_like(h)], -1)   # OpenGL convention (green up)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    return ((n * 0.5 + 0.5) * 255).clip(0, 255).astype(np.uint8)


def save(a, name):   # atomic: other agents' Godot runs may import while we write
    tmp = f"{out}/.{name}.tmp.png"
    Image.fromarray(a).save(tmp)
    os.replace(tmp, f"{out}/{name}")


# ---------------------------------------------------------------- cladding
N = 1024
M = N / 2.4                      # px per metre
x = np.arange(N)[None, :] / M    # metres across
y = np.arange(N)[:, None] / M
# micro-ribs: 0.15 m pitch, a flat-topped trapezoid 3 mm high
ph = (x % 0.15) / 0.15
rib = np.clip(np.minimum(ph, 1 - ph) * 8 - 0.6, 0, 1) * 0.003
# panel joint every 1.2 m: a 12 mm groove 10 mm deep, with rounded lips
d = np.abs(((x + 0.6) % 1.2) - 0.6)
joint = -0.010 * np.clip(1 - d / 0.008, 0, 1) + 0.0015 * np.exp(-((d - 0.012) / 0.004) ** 2)
h = np.broadcast_to(rib + joint, (N, N)).copy()
h += fnoise((N, N), 8, 200, 3) * 0.0004             # oil-canning on the skins
save(normal_from_height(h * M, 1.2), "arr_clad_normal.png")

base = np.array([0.80, 0.815, 0.82])
cloud = fnoise((N, N), 40, 600, 4) * 0.025
# vertical weather streaks, mostly on the lower and middle part of each 2.4 m tile
streak = fnoise((N, N), 3, 60, 5)
streak = np.clip(np.abs(np.repeat(streak[:1], N, 0)) * 0.6 + 0.0, 0, 1)  # columns
streak = streak * (0.4 + 0.6 * fnoise((N, N), 80, 900, 6) ** 2)
alb = base[None, None, :] * (1 + cloud[..., None]) - streak[..., None] * np.array([0.05, 0.05, 0.045])
jshade = np.clip(1 - d / 0.01, 0, 1)
alb *= (1 - 0.35 * jshade)[..., None]
alb = np.broadcast_to(alb, (N, N, 3))
save((alb.clip(0, 1) ** (1 / 2.2) * 255).astype(np.uint8), "arr_clad_albedo.png")

# ---------------------------------------------------------------- boot prints (pair)
W, H = 256, 768                  # 0.5 m x 1.5 m
P = W / 0.5
yy, xx = np.mgrid[0:H, 0:W] / P  # metres; y down the image = direction of travel


def boot(cx, cy, ang, depth):
    """Depth field of one boot print centred at (cx, cy) metres."""
    c, s = np.cos(ang), np.sin(ang)
    u = (xx - cx) * c + (yy - cy) * s     # across
    v = -(xx - cx) * s + (yy - cy) * c    # along (toe at -v)
    # sole: wide forefoot, narrow waist, round heel; 0.31 m long
    half_w = np.interp(v, [-0.155, -0.12, -0.05, 0.03, 0.08, 0.155], [0.0, 0.045, 0.055, 0.04, 0.045, 0.0])
    inside = np.clip((half_w - np.abs(u)) / 0.02, 0, 1) * (np.abs(v) < 0.155)
    return inside * depth


dep = boot(0.17, 0.42, 0.06, 1.0) + boot(0.33, 1.15, -0.05, 0.9)
# half filled: drifted snow softens and partly levels the prints
from numpy.fft import fft2, ifft2
def blur(a, r):
    ky = np.fft.fftfreq(a.shape[0])[:, None]; kx = np.fft.fftfreq(a.shape[1])[None, :]
    return np.real(ifft2(fft2(a) * np.exp(-2 * (np.pi * r) ** 2 * (kx**2 + ky**2))))
dep = blur(dep, 9) * 0.75
fill = fnoise((H, W), 30, 200, 9)
dep = np.clip(dep - np.clip(fill, 0, 1) * 0.35, 0, 1)
h = -dep * 0.05                                     # metres, up to 5 cm deep
nrm = normal_from_height(blur(h, 3) * P, 0.6)
a = np.clip(dep * 2.2, 0, 1)
col = np.array([0.58, 0.64, 0.76])                  # cold blue-grey shadow in the hollow
rgba = np.zeros((H, W, 4), np.uint8)
rgba[..., :3] = (col ** (1 / 2.2) * 255).astype(np.uint8)
rgba[..., 3] = (a * 0.85 * 255).astype(np.uint8)
save(rgba, "arr_prints_albedo.png")
nrgba = np.zeros((H, W, 4), np.uint8)
nrgba[..., :3] = nrm
nrgba[..., 3] = (a * 255).astype(np.uint8)
save(nrgba, "arr_prints_normal.png")
print("ok")
