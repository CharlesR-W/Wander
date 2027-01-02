#!/usr/bin/env python3
"""The range under the ship: one periodic 16.384 km tile, so it scrolls forever without a seam.

    uv run --with numpy --with scipy --with numba --with pillow python gen/make_terrain.py [preview_dir]

1. uplift against stream-power river erosion on a periodic grid: ridges and branching valleys;
2. a shallow-ice glacier simulation on that bed: ice collects high, flows and fills the valleys;
3. finer rock relief, then maps: height.r16 (2048, metres in height.json), surface.webp (4096: normal x,
   normal z), cover.webp (4096: ice, snow, flow streaks along the ice, sky occlusion in alpha).
"""
import json, os, sys, time
import numpy as np
from numba import njit, prange
from scipy import fft, ndimage as ndi
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "..", "tex")
L = 16384.0
rng = np.random.default_rng(20270101)

def noise(n, beta, lo=1, hi=1e9, seed=0):
    """periodic noise, amplitude ~ k^-beta between wavenumbers lo and hi (cycles per tile), unit sd"""
    r = np.random.default_rng(seed)
    k = np.hypot(np.fft.fftfreq(n, 1 / n)[:, None], np.fft.rfftfreq(n, 1 / n)[None])
    a = np.where((k >= lo) & (k <= hi), np.maximum(k, 1.0) ** -beta, 0)
    f = (a * np.exp(2j * np.pi * r.random(k.shape))).astype(np.complex64); g = fft.irfft2(f, (n, n), workers=6)
    return (g - g.mean()) / g.std()

def resample(a, n):
    """band-limited-ish periodic upsample (cubic, wrapped)"""
    m = a.shape[0]; c = (np.arange(n) + .5) * m / n - .5
    i = np.floor(c).astype(int); f = c - i                                   # separable Catmull-Rom, wrapped
    w = np.stack([-.5 * f + f**2 - .5 * f**3, 1 - 2.5 * f**2 + 1.5 * f**3, .5 * f + 2 * f**2 - 1.5 * f**3, -.5 * f**2 + .5 * f**3])
    b = sum(w[k][:, None] * a[(i + k - 1) % m] for k in range(4))
    return sum(w[k][None] * b[:, (i + k - 1) % m] for k in range(4))

@njit(cache=True)
def spl(h, base, up, K, dx, steps, dt, m):
    n = h.shape[0]; N = n * n
    rec = np.zeros(N, np.int64); dist = np.ones(N); area = np.zeros(N)
    nd = np.zeros(N, np.int64); start = np.zeros(N + 1, np.int64); don = np.zeros(N, np.int64); stack = np.zeros(N, np.int64)
    H = h.ravel(); B = base.ravel(); U = up.ravel(); KK = K.ravel()
    for _ in range(steps):
        for i in range(n):
            for j in range(n):
                p = i * n + j; rec[p] = p; best = 0.0
                if B[p]: continue
                for di in range(-1, 2):
                    for dj in range(-1, 2):
                        if di == 0 and dj == 0: continue
                        q = ((i + di) % n) * n + (j + dj) % n
                        d = dx * (1.41421356 if di and dj else 1.0); s = (H[p] - H[q]) / d
                        if s > best: best = s; rec[p] = q; dist[p] = d
        nd[:] = 0
        for p in range(N):
            if rec[p] != p: nd[rec[p]] += 1
        start[0] = 0
        for p in range(N): start[p + 1] = start[p] + nd[p]
        nd[:] = 0
        for p in range(N):
            r = rec[p]
            if r != p: don[start[r] + nd[r]] = p; nd[r] += 1
        top = 0
        for p in range(N):
            if rec[p] == p:
                stack[top] = p; top += 1; k = top - 1
                while k < top:
                    q = stack[k]; k += 1
                    for c in range(start[q], start[q + 1]): stack[top] = don[c]; top += 1
        area[:] = dx * dx
        for k in range(N - 1, -1, -1):
            p = stack[k]
            if rec[p] != p: area[rec[p]] += area[p]
        for k in range(N):
            p = stack[k]
            if B[p]: H[p] = 0.0; continue
            H[p] += U[p] * dt
            if rec[p] != p:
                f = KK[p] * dt * area[p] ** m / dist[p]; H[p] = (H[p] + f * H[rec[p]]) / (1 + f)
    return area.reshape(n, n)

@njit(cache=True)
def talus(h, dx, smax, it):
    n = h.shape[0]
    for _ in range(it):
        d = np.zeros_like(h)
        for i in range(n):
            for j in range(n):
                for (a, b, w) in ((1, 0, 1.0), (0, 1, 1.0), (1, 1, 1.4142), (1, -1, 1.4142)):
                    i2 = (i + a) % n; j2 = (j + b) % n
                    s = h[i, j] - h[i2, j2]; ex = abs(s) - smax[i, j] * dx * w
                    if ex > 0:
                        t = 0.12 * ex * (1 if s > 0 else -1); d[i, j] -= t; d[i2, j2] += t
        h += d

@njit(cache=True)
def sia(bed, H, dx, years, ela, grad, bmax):
    n = bed.shape[0]; G = 2 * 1e-16 * (910 * 9.81) ** 3 / 5; t = 0.0
    qx = np.zeros_like(H); qy = np.zeros_like(H); it = 0
    while t < years and it < 60000:
        it += 1; Dm = 1e-9
        for i in range(n):
            ip = (i + 1) % n; im = i - 1
            for j in range(n):
                jp = (j + 1) % n; jm = j - 1
                s = bed[i, j] + H[i, j]
                sx = bed[ip, j] + H[ip, j] - s
                sy = ((bed[i, jp] + H[i, jp] - bed[i, jm] - H[i, jm]) + (bed[ip, jp] + H[ip, jp] - bed[ip, jm] - H[ip, jm])) / 4
                h = .5 * (H[i, j] + H[ip, j]); g2 = (sx * sx + sy * sy) / dx ** 2
                D = min(G * h ** 5 * min(g2, .25) + 3 * G * h ** 3 * min(g2, .25) * 2e3, 6e4)
                # upwinded: an empty upslope cell gives nothing
                if (sx > 0 and H[ip, j] <= 0) or (sx < 0 and H[i, j] <= 0): D = 0
                qx[i, j] = -D * sx / dx; Dm = max(Dm, D)
                sy = bed[i, jp] + H[i, jp] - s
                sx = ((bed[ip, j] + H[ip, j] - bed[im, j] - H[im, j]) + (bed[ip, jp] + H[ip, jp] - bed[im, jp] - H[im, jp])) / 4
                h = .5 * (H[i, j] + H[i, jp]); g2 = (sx * sx + sy * sy) / dx ** 2
                D = min(G * h ** 5 * min(g2, .25) + 3 * G * h ** 3 * min(g2, .25) * 2e3, 6e4)
                if (sy > 0 and H[i, jp] <= 0) or (sy < 0 and H[i, j] <= 0): D = 0
                qy[i, j] = -D * sy / dx; Dm = max(Dm, D)
        dt = min(.16 * dx * dx / Dm, 1.0); t += dt
        for i in range(n):
            for j in range(n):
                s = bed[i, j] + H[i, j]; b = min((s - ela) * grad, bmax)
                H[i, j] = max(0., H[i, j] + dt * (b - (qx[i, j] - qx[i - 1, j] + qy[i, j] - qy[i, j - 1]) / dx))
    return it, t

@njit(cache=True, parallel=True)
def lic(src, vx, vy, steps):
    n = src.shape[0]; out = np.zeros_like(src)
    for i in prange(n):
        for j in range(n):
            acc = src[i, j]; w = 1.0
            for sgn in (-1., 1.):
                x = float(i); y = float(j)
                for k in range(steps):
                    a = int(round(x)) % n; b = int(round(y)) % n
                    ux = vx[a, b]; uy = vy[a, b]
                    if ux * ux + uy * uy < .01: break
                    x += sgn * ux; y += sgn * uy
                    acc += src[int(round(x)) % n, int(round(y)) % n]; w += 1
            out[i, j] = acc / w
    return out

# ---- 1. rivers (cached beside the preview: pass a directory and delete rivers.npy to redo)
cache = os.path.join(sys.argv[1], 'rivers.npy') if len(sys.argv) > 1 else ''
n = 512; m = 1024; t0 = time.time()
def rivers():
    dx = L / n
    warp = [noise(n, 2.2, 1, 12, s) * 620 for s in (11, 12)]
    yy, xx = np.meshgrid(np.arange(n) * dx, np.arange(n) * dx, indexing="ij")
    X = xx + warp[0]; Y = yy + warp[1]
    # two trunk valleys per tile, wandering: the base level everything drains to
    band = np.abs(np.sin(np.pi * (Y * 2 + X) / L + .6)) * L / np.pi / np.hypot(2, 1)
    base = band < 130
    up = 1.0 + .42 * noise(n, 1.6, 1, 10, 21); up = np.clip(up, .25, 2.2)
    K = np.exp(.45 * noise(n, 1.2, 3, 90, 22))
    # start from a slope toward the trunks, or closed basins silt up into flat discs
    h = ndi.distance_transform_edt(np.tile(~base, (3, 3)))[n:2 * n, n:2 * n] * dx * .12 + np.abs(noise(n, 1.5, 8, 200, 23)) * 6
    spl(h, base, up * 1e-3, K * 3.2e-6, dx, 260, 2.0e4, .45)
    h = resample(h, m); K2 = resample(K, m); b2 = resample(base.astype(float), m) > .5
    h += noise(m, 1.4, 60, 500, 24) * 5 * (~b2)
    spl(h, b2, resample(up, m) * 1e-3, K2 * 3.2e-6, L / m, 60, 2.0e4, .45)
    print("rivers", h.max(), np.percentile(h, [50, 90, 99]))
    h *= 1650 / np.percentile(h, 99.9)
    talus(h, L / m, np.clip(1.15 + .3 * noise(m, 1., 4, 100, 25), .7, 2.), 60)

    return h
if cache and os.path.exists(cache): h = np.load(cache)
else:
    h = rivers()
    if cache: np.save(cache, h)
print('rivers', time.time() - t0)

# ---- 2. ice
ni = 256; dx = L / ni
bed = ndi.gaussian_filter(h, 2, mode="wrap").reshape(ni, 4, ni, 4).mean((1, 3))
bed = np.maximum(bed, ndi.gaussian_filter(bed, 2.5, mode="wrap") * .88)          # U, not V
H = np.zeros_like(bed); ela = float(np.percentile(bed, 66))
print("ela", ela, sia(bed, H, dx, 165., ela, .007, 1.6), "ice mean", H.mean(), "max", H.max(), "cover", (H > 12).mean())
S = bed + H

print('ice', time.time() - t0)
# ---- 3. surface at 4096
N = 4096; d4 = L / N
rock = resample(h, N)
ice = resample(ndi.gaussian_filter(S, .5, mode="wrap"), N); th = resample(ndi.gaussian_filter(H, .6, mode="wrap"), N)
# rock relief: ridged, stronger on steep ground
ridged = lambda lo, hi, s: 1 - 2 * np.abs(noise(N, 1.0, lo, hi, s)) / 1.6
gy, gx = np.gradient(ndi.gaussian_filter(rock, 6, mode="wrap"), d4); steep = np.clip(np.hypot(gx, gy) / .9, 0, 1.4)
rock += steep * (20 * ridged(40, 260, 31) + 6 * ridged(150, 800, 32) + 1.3 * noise(N, .8, 500, 1900, 33))
mask = np.clip((th - 14) / 22 + .18 * noise(N, 1.3, 40, 900, 34), 0, 1) * (np.clip((ice - rock) / 14 + .5, 0, 1))
mask = np.clip(mask * 1.5 - .2, 0, 1)
ice = np.where(th > 2, np.maximum(ice, rock - 400), rock)
# flow streaks (medial moraines, foliation)
m2 = 2048
s2 = resample(ndi.gaussian_filter(S, .9, mode="wrap"), m2); vy, vx = np.gradient(s2)
sp = np.hypot(vx, vy) + 1e-6
src = noise(m2, .35, 60, 900, 41)
st = lic(src, -vy / sp, -vx / sp, 70); st = st / st.std()
st = np.clip(.5 + .22 * st, 0, 1)
streak = resample(st, N)
z = rock * (1 - mask) + ice * mask
# crevasses where the ice bends down steeply; long swell along the flow
gy, gx = np.gradient(ndi.gaussian_filter(ice, 10, mode="wrap"), d4); gs = np.hypot(gx, gy)
z += mask * ((streak - .5) * 9 + np.clip(gs / .3, 0, 1) * 4.5 * ridged(350, 1500, 42))
gy, gx = np.gradient(z, d4); sl = np.hypot(gx, gy)
# snow: lies on what is not too steep, more of it high up and on the lee (+x is where the wind comes from)
snow = np.clip((1.05 - sl) / .35 + (z - ela) / 700 + .35 * np.clip(-gx, -1, 1) + .25 * noise(N, 1.2, 60, 1200, 51), 0, 1)
ao = np.zeros_like(z)
for s, w in ((6, .3), (24, .35), (80, .35)):
    c = (z - ndi.gaussian_filter(z, s, mode="wrap")) / (s * d4); ao += w * np.clip(.62 + 1.9 * c, 0, 1)
ao = np.clip(ao, 0, 1)
print("height", z.min(), z.max(), "ice", mask.mean(), "snow", snow.mean())

lo, hi = float(z.min()), float(z.max())
z2 = z.reshape(2048, 2, 2048, 2).mean((1, 3))
((z2 - lo) / (hi - lo) * 65535).astype("<u2").tofile(os.path.join(OUT, "height.r16"))
json.dump({"tile_m": L, "size": 2048, "min": lo, "max": hi, "summits": float(np.percentile(z, 99.5)), "valleys": float(np.percentile(z, 5))}, open(os.path.join(OUT, "height.json"), "w"))
inv = 1 / np.sqrt(1 + sl ** 2)
u8 = lambda *a: Image.fromarray((np.clip(np.dstack(a), 0, 1) * 255 + .5).astype(np.uint8))
u8(.5 - .5 * gx * inv, .5 - .5 * gy * inv, np.ones_like(ao)).save(os.path.join(OUT, "surface.webp"), quality=94, method=3)
u8(mask, snow, streak, np.maximum(ao, 1 / 255)).save(os.path.join(OUT, "cover.webp"), quality=90, method=3)
if len(sys.argv) > 1:
    l = np.array([.75, .45, -.48]); l /= np.linalg.norm(l)
    sh = np.clip((-gx * l[0] + l[1] - gy * l[2]) * inv, 0, 1)
    al = .1 + .6 * snow; al = al * (1 - mask) + (.45 + .35 * streak) * mask
    Image.fromarray((np.clip(al * (sh * .8 + .2 * ao), 0, 1) ** .6 * 255).astype(np.uint8)).resize((1400, 1400)).save(sys.argv[1] + "/hill.png")
