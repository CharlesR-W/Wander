# Crossing wing textures (2026-12-06): frost creeping in from the edges of the rail car's side
# windows, and a grime decal for its floor and lower walls.
# Run: uv run --with numpy --with pillow python places/arctic-station/materials/cr_textures.py
# Writes atomically (other agents' Godot runs import while we write).
import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def fnoise(h, w, lo, hi, seed):
    """Band-limited noise in [-1, 1], wavelengths lo..hi pixels (periodic)."""
    r = np.random.default_rng(seed)
    F = np.fft.fft2(r.standard_normal((h, w)))
    fy = np.fft.fftfreq(h)[:, None]
    fx = np.fft.fftfreq(w)[None, :]
    f = np.sqrt(fx**2 + fy**2) + 1e-9
    mask = (f >= 1.0 / hi) & (f <= 1.0 / lo)
    x = np.real(np.fft.ifft2(F * mask / np.sqrt(f)))
    return x / (np.abs(x).max() + 1e-9)


def save(img, name):
    tmp = os.path.join(HERE, "." + name + ".tmp.png")
    img.save(tmp)
    os.replace(tmp, os.path.join(HERE, name))


def frost():
    # 2.71 m x 1.49 m pane -> 1024 x 576 px (2.65 mm/px)
    W, H = 1024, 576
    y, x = np.mgrid[0:H, 0:W].astype(np.float64)
    u = x / (W - 1)
    v = y / (H - 1)            # 0 = top, 1 = bottom
    # distance (m) from the nearest edge, the bottom counting as nearer (frost climbs from the sill)
    dx = np.minimum(u, 1 - u) * 2.71
    dtop = v * 1.49
    dbot = (1 - v) * 1.49 * 0.55
    d = np.minimum(np.minimum(dx, dtop * 1.4), dbot)
    # corners grow further
    corner = np.minimum(dx, np.minimum(dtop, dbot))
    d = np.minimum(d, np.hypot(np.minimum(u, 1 - u) * 2.71, np.minimum(v, 1 - v) * 1.49) * 0.8)
    n1 = fnoise(H, W, 30, 260, 3)
    n2 = fnoise(H, W, 4, 24, 5)
    reach = 0.10 + 0.07 * n1                     # metres of frost from the edge
    a = 1.0 - np.clip((d - reach) / 0.05, 0.0, 1.0)
    # feathery crystals: streaks of fine noise just beyond the solid edge
    feather = np.clip(n2 * 1.6 + 0.2, 0, 1) * (1.0 - np.clip((d - reach) / 0.16, 0.0, 1.0))
    a = np.clip(np.maximum(a * (0.55 + 0.25 * n2), feather * 0.45), 0, 0.85)
    a[corner < 0.004] = 0.85
    # faint general haze of rime over the whole pane, more toward the bottom
    a = np.maximum(a, 0.04 + 0.06 * v * (0.5 + 0.5 * n1))
    rgb = np.empty((H, W, 3))
    base = 0.86 + 0.08 * n2
    rgb[..., 0] = base * 0.95
    rgb[..., 1] = base * 0.98
    rgb[..., 2] = base
    img = np.dstack([np.clip(rgb, 0, 1), a])
    save(Image.fromarray((img * 255).astype(np.uint8), "RGBA"), "cr_frost.png")


def grime():
    # soft dirt for a decal: tracked-in grit and scuffs, darker at one edge (the door end)
    N = 512
    y, x = np.mgrid[0:N, 0:N].astype(np.float64) / (N - 1)
    n1 = fnoise(N, N, 40, 300, 11)
    n2 = fnoise(N, N, 3, 18, 12)
    n3 = fnoise(N, N, 12, 60, 13)
    edge = np.clip(1.0 - y / 0.55, 0, 1) ** 1.5           # heavy near v = 0 (the threshold)
    side = np.clip(1.0 - np.minimum(x, 1 - x) / 0.18, 0, 1) ** 2   # along the walls
    a = (0.45 * edge + 0.35 * side) * (0.6 + 0.4 * n1) + 0.12 * np.clip(n3, 0, 1)
    a *= 0.75 + 0.25 * n2
    # fade out at the decal border so it never shows a rectangle
    fade = np.clip(np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) / 0.08, 0, 1)
    a = np.clip(a * fade, 0, 0.7)
    rgb = np.dstack([0.20 + 0.04 * n2, 0.18 + 0.04 * n2, 0.16 + 0.03 * n2])
    img = np.dstack([np.clip(rgb, 0, 1), a])
    save(Image.fromarray((img * 255).astype(np.uint8), "RGBA"), "cr_grime.png")


if __name__ == "__main__":
    frost()
    grime()
