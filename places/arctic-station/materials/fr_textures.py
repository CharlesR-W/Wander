# Generates far-room v3 textures (2026-12-06): sheet linoleum (8 m tile, one welded seam) and white wall panel (1.2 m, shadow-gap joint).
import numpy as np, sys
from PIL import Image
out = sys.argv[1]
rng = np.random.default_rng(7)

def fnoise(n, lo, hi, seed):
    """Periodic band-limited noise in [-1,1], wavelengths lo..hi pixels."""
    r = np.random.default_rng(seed)
    w = r.standard_normal((n, n))
    F = np.fft.fft2(w)
    fy = np.fft.fftfreq(n)[:, None]; fx = np.fft.fftfreq(n)[None, :]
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

import os
def save(a, name):   # atomic: other agents' Godot runs may import while we write
    tmp = f"{out}/.{name}.tmp.png"
    Image.fromarray(a).save(tmp)
    os.replace(tmp, f"{out}/{name}")

# ---- linoleum (v3): grey flecked safety vinyl. 2048 px = 8 m (3.9 mm/px), room-local triplanar,
# uv1_offset (0.5, 0, 0.5) so the Room origin is the image centre: col = 1024 + 256*lx, row = 1024 + 256*lz
# (lx, lz = metres in the Room's local frame). Wing room: Room at wing (0.9, 0, -2.2), interior 4.8 x 4.0.
N = 2048
PX = 256.0
def px(lx, lz): return 1024 + PX * lx, 1024 + PX * lz
base = np.array([0.50, 0.51, 0.505])             # mid cool grey
cloud = fnoise(N, 60, 900, 1) * 0.03 + fnoise(N, 6, 40, 2) * 0.008 + fnoise(N, 2, 5, 3) * 0.012
alb = base[None, None, :] * (1 + cloud[..., None])
# flecks: sparse light and dark chips, 1-3 px (4-12 mm)
fl = rng.random((N, N))
light = (fl > 0.9965).astype(float); dark = (fl < 0.0035).astype(float)
from scipy.ndimage import gaussian_filter, maximum_filter
light = maximum_filter(light, 2) * 0.6 + light * 0.4; dark = maximum_filter(dark, 2) * 0.6 + dark * 0.4
alb = alb * (1 - 0.45 * dark[..., None]) + (np.array([0.78, 0.78, 0.76]) - alb) * 0.55 * light[..., None]
yy, xx = np.mgrid[0:N, 0:N].astype(float)
# weld seam N-S at room-local x = +1.1
sc = px(1.1, 0)[0]
seam = np.exp(-((xx - sc) / 0.9) ** 2)
alb = alb * (1 - 0.18 * seam[..., None])
wear = np.zeros((N, N))       # >0 = darker, slightly glossier (feet, wheels)
dust = np.zeros((N, N))       # >0 = paler, rougher (undisturbed edges)
# dust along the walls: interior lx -2.4..2.4, lz -2..2
x0, z0 = px(-2.4, -2.0); x1, z1 = px(2.4, 2.0)
dwall = np.minimum.reduce([xx - x0, x1 - xx, yy - z0, z1 - yy])
dust += np.clip(1 - dwall / 14.0, 0, 1) ** 1.5 * (0.7 + 0.3 * fnoise(N, 10, 80, 21))
# corners hold more
for cx, cz in [(x0, z0), (x1, z0), (x0, z1), (x1, z1)]:
    dust += np.exp(-(((xx - cx) ** 2 + (yy - cz) ** 2) / (2 * 28.0 ** 2))) * 0.8
# castor tracks: radiator wheeled in from the dock door (lx -0.9, lz 2.0) to beside the bench (lx 1.95, lz -1.75)
def track(pts, half_gap, width, amt):
    pts = np.array(pts, float)
    t = np.linspace(0, 1, 400)
    # quadratic bezier through 3 control points
    P = ((1 - t) ** 2)[:, None] * pts[0] + (2 * (1 - t) * t)[:, None] * pts[1] + (t ** 2)[:, None] * pts[2]
    d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True)
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    acc = np.zeros((N, N))
    for side in (-1, 1):
        Q = P + nrm * half_gap * side
        for (qx, qz), fade in zip(Q, np.clip(np.sin(np.pi * t) * 1.6, 0, 1)):
            r0, r1 = int(qz) - 4, int(qz) + 5; c0, c1 = int(qx) - 4, int(qx) + 5
            sub = np.exp(-(((xx[r0:r1, c0:c1] - qx) ** 2 + (yy[r0:r1, c0:c1] - qz) ** 2) / (2 * width ** 2)))
            acc[r0:r1, c0:c1] = np.maximum(acc[r0:r1, c0:c1], sub * fade)
    return acc * amt
wear += track([px(-0.85, 2.1), px(-0.2, -0.3), px(1.95, -1.6)], 0.13 * PX, 1.6, 0.035)
# heel scuffs: short dark streaks at the threshold and in front of the bench
def streak(lx, lz, ang, ln, amt):
    cx, cz = px(lx, lz); a = np.deg2rad(ang)
    u = (xx - cx) * np.cos(a) + (yy - cz) * np.sin(a); v = -(xx - cx) * np.sin(a) + (yy - cz) * np.cos(a)
    return np.exp(-(u / (ln * PX / 2)) ** 4 - (v / 1.3) ** 2) * amt
for (lx, lz, ang, ln, amt) in [(-1.1, 1.75, 20, 0.07, 0.55), (-0.7, 1.6, -35, 0.05, 0.45), (-0.95, 1.4, 70, 0.04, 0.35),
                              (0.85, -1.38, 5, 0.06, 0.4), (1.2, -1.42, -15, 0.05, 0.35), (0.95, -1.47, 80, 0.035, 0.3)]:
    wear += streak(lx, lz, ang, ln, amt)
# a faint trodden lane from the door toward the bench (few visitors: barely there)
lane_pts = [px(-0.9, 1.9), px(0.2, -0.2), px(1.0, -1.3)]
wear += gaussian_filter(track(lane_pts, 0.0, 1.0, 1.0), 40) * 3.0 * 0.05
alb = alb * (1 - np.clip(wear, 0, 0.6)[..., None]) + (np.array([0.56, 0.56, 0.54]) - alb) * np.clip(dust * 0.35, 0, 0.5)[..., None]
save((alb.clip(0, 1) * 255).astype(np.uint8), "fr_lino_albedo.png")
rough = 0.62 + fnoise(N, 80, 700, 4) * 0.05 + 0.08 * seam - 0.25 * gaussian_filter(wear, 3) + 0.15 * np.clip(dust, 0, 1)
save((np.repeat(rough.clip(0, 1)[..., None], 3, -1) * 255).astype(np.uint8), "fr_lino_rough.png")
h = fnoise(N, 30, 300, 6) * 2.0 - 0.6 * seam + light * 0.4
save(normal_from_height(h, 1.0), "fr_lino_normal.png")

# ---- wall panel: 1024 px = 1.2 m (1.17 mm/px); joint at the tile edge (u = 0/1), ~6 mm wide
N = 1024
paint = np.array([0.80, 0.805, 0.80])            # plain neutral white, a touch grey
var = fnoise(N, 80, 600, 11) * 0.012 + fnoise(N, 8, 40, 12) * 0.004
alb = paint[None, None, :] * (1 + var[..., None])
x = np.arange(N); d = np.minimum(x, N - x)        # px from joint centre
gap = np.clip((4.0 - d) / 2.0, 0, 1)                # ~7 mm gap, soft edged so mips hold
edge = np.exp(-((d - 4.6) / 1.4) ** 2)              # rounded panel edges
alb = alb * (1 - 0.38 * gap[None, :, None]) * (1 - 0.05 * edge[None, :, None])
save((alb.clip(0, 1) * 255).astype(np.uint8), "fr_panel_albedo.png")
rough = 0.72 + fnoise(N, 40, 500, 13) * 0.04 + 0.15 * gap[None, :]
save((np.repeat(rough.clip(0, 1)[..., None], 3, -1) * 255).astype(np.uint8), "fr_panel_rough.png")
prof = np.where(d < 2.6, -1.0, np.where(d < 4.5, -1.0 + (d - 2.6) / 1.9, 0.0))
h = np.broadcast_to(prof[None, :], (N, N)) * 1.2 
save(normal_from_height(h, 1.0), "fr_panel_normal.png")
print("ok")
