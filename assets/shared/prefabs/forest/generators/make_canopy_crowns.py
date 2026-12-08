"""Crown map for the forest kit's canopy (docs/recipes/deep-forest.md).

python3 -I make_canopy_crowns.py   (numpy + Pillow; writes ../textures/canopy_crowns.png)

canopy_crowns.png  512^2 L, tileable: tree crowns seen from below. A warped Voronoi of `CELLS` x `CELLS`
                   jittered cells; the value is the distance to the nearest crown boundary, 0 on the
                   boundary rising to 1 at a crown's heart (about a third of a crown across). The canopy
                   shader opens "crown shyness" gaps along the boundaries (the canopy's light comes
                   through a network of cracks and holes between crowns, not speckle) and shades the
                   hearts of crowns darkest; ForestCanopy domes the sheet up under each crown with it.
                   One tile = `crown_tile` m in the shader (84 m -> crowns about 14 m across).
"""
from pathlib import Path

import numpy as np
from PIL import Image

OUT = Path(__file__).resolve().parent.parent / "textures"
N = 512
CELLS = 6


def fft_noise(n: int, scale_px: float, seed: int, power: float = 2.0) -> np.ndarray:
    r = np.random.default_rng(seed)
    w = r.normal(size=(n, n))
    fx = np.fft.fftfreq(n)[:, None]
    fy = np.fft.fftfreq(n)[None, :]
    f = np.sqrt(fx * fx + fy * fy) * scale_px
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * (1.0 / (1.0 + f ** (2 * power)))))
    return (out - out.min()) / (out.max() - out.min())


def main() -> None:
    rng = np.random.default_rng(21)
    c = N / CELLS
    pts = []
    for j in range(CELLS):
        for i in range(CELLS):
            pts.append(((i + 0.5 + rng.uniform(-0.38, 0.38)) * c, (j + 0.5 + rng.uniform(-0.38, 0.38)) * c))
    pts = np.array(pts)
    # wrap the points so the tile repeats
    allp = np.concatenate([pts + np.array([dx, dy]) * N for dx in (-1, 0, 1) for dy in (-1, 0, 1)])
    yy, xx = np.mgrid[0:N, 0:N].astype(np.float32)
    # domain warp: lobed, organic crown outlines
    wx = (fft_noise(N, 40, 31) - 0.5) * c * 0.38 + (fft_noise(N, 12, 33) - 0.5) * c * 0.12
    wy = (fft_noise(N, 40, 32) - 0.5) * c * 0.38 + (fft_noise(N, 12, 34) - 0.5) * c * 0.12
    px = xx + wx
    py = yy + wy
    f1 = np.full((N, N), 1e9, np.float32)
    f2 = np.full((N, N), 1e9, np.float32)
    for (ax, ay) in allp:
        d = np.sqrt((px - ax) ** 2 + (py - ay) ** 2)
        f2 = np.where(d < f1, f1, np.minimum(f2, d))
        f1 = np.minimum(f1, d)
    edge = (f2 - f1) / (c * 0.65)
    val = np.clip(edge, 0.0, 1.0) ** 0.8
    Image.fromarray((val * 255).astype(np.uint8), "L").save(OUT / "canopy_crowns.png")
    print("canopy_crowns.png", float(val.mean()))


if __name__ == "__main__":
    main()
