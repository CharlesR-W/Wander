"""Tileable noise textures for the water kit (core/kit/water/, docs/recipes/water.md).

    tools/.venv/bin/python core/kit/water/textures/make_water_textures.py

Spectral synthesis (white noise shaped in the frequency domain, so every texture tiles by construction),
then each channel is histogram-equalised to a uniform 0..1 spread: a shader threshold `t` then keeps a
share 1 - t of the texture, whatever the noise. Writes:
  foam.png     512 x 512  R: bubbly foam (cell edges of tileable Worley noise x fbm), G: broad patches
                          (fbm ~1/4 tile), B: fine grain (fbm ~1/32 tile)
  streaks.png  256 x 512  R: long vertical streaks (anisotropic spectrum: detail across, little along),
                          G: clumps (isotropic mid-scale), B: fine grain. For the waterfall sheet and the
                          river's foam streaks (sampled stretched along the flow).
"""
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def equalise(a: np.ndarray) -> np.ndarray:
    r = np.argsort(np.argsort(a.ravel()))
    return (r / (r.size - 1)).reshape(a.shape).astype(np.float32)


def spectral(h: int, w: int, beta: float, fmin: float, fmax: float, seed: int, ax: float = 1.0, ay: float = 1.0) -> np.ndarray:
    """Noise with amplitude ~ f^-beta between fmin and fmax cycles per tile; ax / ay scale the frequency
    along x / y before that (ay > 1 = fewer cycles along y kept: long vertical features)."""
    rng = np.random.default_rng(seed)
    wn = rng.standard_normal((h, w))
    F = np.fft.fft2(wn)
    ky = np.fft.fftfreq(h) * h
    kx = np.fft.fftfreq(w) * w
    KX, KY = np.meshgrid(kx, ky)
    f = np.sqrt((KX * ax) ** 2 + (KY * ay) ** 2)
    amp = np.where((f >= fmin) & (f <= fmax), np.maximum(f, 1e-6) ** -beta, 0.0)
    out = np.real(np.fft.ifft2(F * amp))
    return equalise(out)


def worley_edges(n: int, cells: int, seed: int) -> np.ndarray:
    """Tileable F2 - F1 (bright on cell borders), n x n, `cells` x `cells` feature points."""
    rng = np.random.default_rng(seed)
    pts = rng.uniform(0, 1, (cells, cells, 2))
    yy, xx = np.mgrid[0:n, 0:n] / n * cells
    ci, cj = np.floor(xx).astype(int), np.floor(yy).astype(int)
    f1 = np.full((n, n), 9.0)
    f2 = np.full((n, n), 9.0)
    for dj in (-1, 0, 1):
        for di in (-1, 0, 1):
            ni, nj = ci + di, cj + dj
            p = pts[nj % cells, ni % cells]
            px = ni + p[..., 0]
            py = nj + p[..., 1]
            d = np.hypot(xx - px, yy - py)
            f2 = np.where(d < f1, f1, np.minimum(f2, d))
            f1 = np.minimum(f1, d)
    return f2 - f1


def save(path: Path, chans: list[np.ndarray]) -> None:
    rgb = np.stack(chans + [np.zeros_like(chans[0])] * (3 - len(chans)), -1)
    Image.fromarray(np.round(np.clip(rgb, 0, 1) * 255).astype(np.uint8), "RGB").save(path)
    print("wrote", path)


def main() -> None:
    n = 512
    # foam: thin bright cell borders (bubbles) at two sizes, broken up by fbm so it clumps
    e1 = 1.0 - np.clip(worley_edges(n, 24, 1) / 0.35, 0, 1)
    e2 = 1.0 - np.clip(worley_edges(n, 56, 2) / 0.35, 0, 1)
    fb = spectral(n, n, 1.2, 2, 64, 3)
    foam = equalise(0.45 * e1 + 0.3 * e2 + 0.55 * fb)
    patches = spectral(n, n, 1.6, 1, 12, 4)
    grain = spectral(n, n, 0.6, 8, 160, 5)
    save(HERE / "foam.png", [foam, patches, grain])

    h, w = 512, 256
    streak = spectral(h, w, 1.0, 1, 90, 6, ax=1.0, ay=6.0)    # few cycles along y: long vertical streaks
    clumps = spectral(h, w, 1.3, 2, 40, 7)
    fine = spectral(h, w, 0.5, 10, 120, 8, ax=1.0, ay=3.0)
    save(HERE / "streaks.png", [streak, clumps, fine])


if __name__ == "__main__":
    main()
