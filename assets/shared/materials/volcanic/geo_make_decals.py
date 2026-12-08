#!/usr/bin/env python3
"""Ground-stain decal textures for the geothermal pieces (core/kit/volcanic/geo_*.gd, docs/recipes/volcanic.md).

    python3 assets/shared/materials/volcanic/geo_make_decals.py

Writes, next to this script, RGBA albedo PNGs whose alpha is the stain's shape (soft, lumpy, fading to 0 at
the border, so a Decal needs no fade tricks) and one shared normal map:
  geo_crust_sulphur.png   sulphur-yellow crust on pale sinter, orange-rust fringe (under a fumarole)
  geo_crust_sinter.png    white-grey sinter with faint ochre flecks (round a spring, run-off flats)
  geo_crust_ochre.png     orange-rust iron staining in streaky patches (run-off, vent fringes)
  geo_rim_ring.png        a hot spring's bed and rim: pale sinter in the middle (seen through the water),
                          white terraces at ~0.5 of the half-size, patchy yellow, broken orange outside
  geo_crust_normal.png    Ground099's normal map tiled 3 x 3 (CC0, ambientCG), shared by all of them
Detail (grain, cracks) is Ground099's colour as a luminance multiplier, tiled 3 x 3; the colour zones are
domain-warped value noise. Deterministic (fixed seeds). Self-made from CC0 inputs; CC0.
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
G99 = ROOT / "assets/library/textures/Ground099"
N = 1024


def noise(seed: int, base: int, octaves: int = 5, gain: float = 0.5) -> np.ndarray:
    """Fractal value noise in [0, 1], N x N: random grids upsampled bicubically."""
    rng = np.random.default_rng(seed)
    out = np.zeros((N, N), np.float32)
    amp, tot = 1.0, 0.0
    for o in range(octaves):
        g = base * (2 ** o)
        grid = rng.random((g + 3, g + 3)).astype(np.float32)
        im = Image.fromarray(grid, mode="F").resize((N + N * 3 // g, N + N * 3 // g), Image.BICUBIC)
        a = np.asarray(im)[N // g: N // g + N, N // g: N // g + N]
        out += a * amp
        tot += amp
        amp *= gain
    out /= tot
    lo, hi = np.percentile(out, 1), np.percentile(out, 99)
    return np.clip((out - lo) / (hi - lo), 0, 1)


def warp(field: np.ndarray, wx: np.ndarray, wy: np.ndarray, k: float) -> np.ndarray:
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    x = np.clip(xx + (wx - 0.5) * k * N, 0, N - 1).astype(np.int32)
    y = np.clip(yy + (wy - 0.5) * k * N, 0, N - 1).astype(np.int32)
    return field[y, x]


def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)


def radius(seed: int, k: float = 0.22) -> np.ndarray:
    """Distance from the centre (0 centre .. 1 at the inscribed circle), warped so the outline is lumpy."""
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    r = np.hypot(xx / (N - 1) * 2 - 1, yy / (N - 1) * 2 - 1)
    return warp(r, noise(seed, 3, 3), noise(seed + 1, 3, 3), k)


def tiled(path: Path, mode: str) -> np.ndarray:
    im = Image.open(path).convert(mode).resize((N // 3 + 1, N // 3 + 1), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    t = np.tile(a, (3, 3) + ((1,) if a.ndim == 3 else ()))
    return t[:N, :N]


DETAIL = tiled(G99 / "Ground099_2K-JPG_Color.jpg", "L")
DETAIL = DETAIL / DETAIL.mean()   # luminance multiplier around 1

# albedos for black-sand ground (~0.08): real sinter is ~0.5-0.6, sulphur crust a dull mustard
WHITE = np.array([0.60, 0.59, 0.55])
GREY = np.array([0.38, 0.37, 0.35])
YELLOW = np.array([0.64, 0.54, 0.13])
PALE_Y = np.array([0.66, 0.62, 0.38])
ORANGE = np.array([0.46, 0.25, 0.09])
RUST = np.array([0.28, 0.15, 0.07])


def mix(a, b, t):
    return a * (1 - t[..., None]) + b * t[..., None]


def save(name: str, rgb: np.ndarray, alpha: np.ndarray, contrast: float = 0.6) -> None:
    d = 1.0 + (DETAIL - 1.0) * contrast
    rgb = np.clip(rgb * d[..., None], 0, 1)
    a = np.clip(alpha, 0, 1)
    # the outer 3 % is always clear, so a decal's box edge never shows
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    edge = np.minimum(np.minimum(xx, N - 1 - xx), np.minimum(yy, N - 1 - yy)) / N
    a *= smooth(0.0, 0.03, edge)
    img = np.dstack([rgb, a])
    Image.fromarray((img * 255 + 0.5).astype(np.uint8), "RGBA").save(HERE / f"{name}.png", optimize=True)
    print(f"  {name}.png: coverage {a.mean():.2f}")


def sulphur():
    r = radius(11)
    n1, n2, n3 = noise(12, 4), noise(13, 8), noise(14, 16, 3)
    shape = smooth(1.0, 0.55, r + (n1 - 0.5) * 0.5)
    rgb = mix(GREY, WHITE, smooth(0.3, 0.7, n2))
    y = smooth(0.5, 0.68, n1 * 0.6 + n3 * 0.4 + (0.55 - r) * 0.5) * 0.85   # yellow patches nearer the middle
    rgb = mix(rgb, mix(YELLOW, PALE_Y, smooth(0.5, 0.9, n3)), y)
    o = smooth(0.45, 0.85, r + (n2 - 0.5) * 0.4) * smooth(0.35, 0.7, n3)   # orange towards the fringe
    rgb = mix(rgb, mix(ORANGE, RUST, n2), o * 0.85)
    a = shape * (0.55 + 0.45 * smooth(0.2, 0.6, n3)) + y * 0.2
    save("geo_crust_sulphur", rgb, np.minimum(a, shape * 1.2), contrast=0.9)


def sinter():
    r = radius(21, 0.28)
    n1, n2, n3 = noise(22, 4), noise(23, 10), noise(24, 24, 3)
    shape = smooth(1.0, 0.5, r + (n1 - 0.5) * 0.6)
    # terrace lines: faint concentric bands
    bands = 0.5 + 0.5 * np.sin((r + n1 * 0.15) * 60.0)
    rgb = mix(GREY, WHITE, smooth(0.25, 0.75, n2) * 0.7 + bands * 0.3)
    fl = smooth(0.72, 0.85, n3) * smooth(0.4, 0.8, r)
    rgb = mix(rgb, ORANGE * 1.1, fl * 0.6)
    a = shape * (0.6 + 0.4 * smooth(0.2, 0.55, n2))
    save("geo_crust_sinter", rgb, a, contrast=0.5)


def ochre():
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    r = radius(31, 0.3)
    n1, n2 = noise(32, 3), noise(33, 12)
    streak = noise(34, 6)
    streak = warp(streak, n1, n1 * 0 + 0.5, 0.15)  # smear along x: run-off streaks
    shape = smooth(1.0, 0.45, r + (n1 - 0.5) * 0.6)
    rgb = mix(RUST, ORANGE, smooth(0.3, 0.8, n2))
    rgb = mix(rgb, PALE_Y * 0.95, smooth(0.8, 0.95, streak) * 0.5)
    a = shape * smooth(0.45, 0.7, streak * 0.7 + n2 * 0.3) * 0.75
    save("geo_crust_ochre", rgb, a, contrast=0.9)


def rim():
    """A full disc: pale sinter under the water (the bed seen through it), white terraces at the shore,
    patchy sulphur yellow, then broken orange staining, fading out at ~0.9 of the half-size."""
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    r0 = np.hypot(xx / (N - 1) * 2 - 1, yy / (N - 1) * 2 - 1)
    n1, n2, n3 = noise(41, 6), noise(42, 14), noise(43, 28, 3)
    r = warp(r0, noise(44, 5, 3), noise(45, 5, 3), 0.06)
    t = r + (n1 - 0.5) * 0.12
    bed = mix(GREY * 1.15, WHITE * 0.95, smooth(0.3, 0.7, n2))
    bands = 0.5 + 0.5 * np.sin((t + n1 * 0.1) * 90.0)
    rgb = mix(bed, WHITE, smooth(0.4, 0.55, t) * (0.6 + 0.4 * bands))
    y = smooth(0.55, 0.65, t) * (1 - smooth(0.78, 0.9, t)) * smooth(0.5, 0.7, n2 * 0.6 + n3 * 0.4)
    rgb = mix(rgb, mix(YELLOW, PALE_Y, n3), y)
    o = smooth(0.7, 0.85, t) * smooth(0.55, 0.75, n1 * 0.5 + n3 * 0.5)
    rgb = mix(rgb, mix(ORANGE, RUST, n2), o * 0.8)
    a = 1 - smooth(0.78, 1.0, t + (n2 - 0.5) * 0.25)
    a *= 0.75 + 0.25 * smooth(0.2, 0.5, n3)
    a *= 1 - 0.5 * smooth(0.7, 0.9, t) * (1 - smooth(0.4, 0.6, n1))   # the outer band breaks up
    save("geo_rim_ring", rgb, a, contrast=0.8)


def normal():
    nm = tiled(G99 / "Ground099_2K-JPG_NormalGL.jpg", "RGB")
    Image.fromarray((nm * 255 + 0.5).astype(np.uint8), "RGB").save(HERE / "geo_crust_normal.png", optimize=True)
    print("  geo_crust_normal.png")


if __name__ == "__main__":
    sulphur(); sinter(); ochre(); rim(); normal()
    # a preview sheet for checking by eye (kept out of the project)
    out = Path.home() / ".cache/wander-scratch/volcanic/decals_sheet.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    names = ["geo_crust_sulphur", "geo_crust_sinter", "geo_crust_ochre", "geo_rim_ring"]
    sheet = Image.new("RGB", (256 * 4, 256), (24, 22, 22))
    for i, n in enumerate(names):
        im = Image.open(HERE / f"{n}.png").resize((256, 256))
        bg = Image.new("RGBA", (256, 256), (30, 28, 28, 255))
        sheet.paste(Image.alpha_composite(bg, im).convert("RGB"), (256 * i, 0))
    sheet.save(out)
    print(f"  preview: {out}")
