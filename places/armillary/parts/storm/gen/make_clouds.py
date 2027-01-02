#!/usr/bin/env python3
"""Tiling 3D cloud noise for clouds.gdshader: clouds.rgba8 = 128^3 texels: R broad torn shapes, G fine billows,
B wind-drawn streaks along x, A very broad fields,
with the whole mip chain (128, 64 .. 1) one after another.
    uv run --with numpy --with scipy python gen/make_clouds.py"""
import os
import numpy as np
from scipy import fft
n = 128; r = np.random.default_rng(7)
f = np.fft.fftfreq(n, 1 / n); k = np.sqrt(f[:, None, None]**2 + f[None, :, None]**2 + np.arange(n // 2 + 1)[None, None]**2)
def noise(beta, lo, hi, k=k):
    a = np.where((k >= lo) & (k <= hi), np.maximum(k, 1)**-beta, 0)
    g = fft.irfftn(a * np.exp(2j * np.pi * r.random(k.shape)), (n,) * 3, workers=-1); return (g - g.mean()) / g.std()
# warp the broad field by another, so edges are drawn out and torn rather than blobby
b = noise(2.35, 1, 40); w = [noise(2.6, 1, 8) * 7 for _ in range(3)]
i = np.indices((n,) * 3)
from scipy.ndimage import map_coordinates
b = map_coordinates(b, [i[j] + w[j] for j in range(3)], order=1, mode="grid-wrap")
g = sum(a * (1 - np.abs(noise(1.9, lo, hi)) / 1.5) for a, lo, hi in ((.6, 4, 12), (.3, 10, 26), (.15, 22, 60)))
eq = lambda a: (np.argsort(np.argsort(a.ravel())) / (a.size - 1)).reshape(a.shape)      # uniform histogram: coverage = a threshold
kx = np.sqrt(k**2 + 48 * np.arange(n // 2 + 1)[None, None]**2)          # x is the last axis
v = np.stack([eq(b), eq(g), eq(noise(1.6, 3, 90, kx)), eq(noise(2.2, 1, 8))], -1); out = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../tex/clouds.rgba8"), "wb")
while True:
    out.write((v * 255 + .5).astype(np.uint8).tobytes()); m = v.shape[0]
    if m == 1: break
    v = v.reshape(m // 2, 2, m // 2, 2, m // 2, 2, 4).mean((1, 3, 5))
