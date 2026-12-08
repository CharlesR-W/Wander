"""Textures for the forest kit's canopy and sun patches (docs/recipes/deep-forest.md).

python3 -I make_forest_textures.py   (numpy + Pillow; writes into ../textures/)

- canopy_leaves.png  1024^2 RGBA, tileable: broadleaf (oak/beech-like) leaves in twig clusters, alpha cut.
                     Colour is a leaf green with per-leaf variation; the shader tints and lights it.
- canopy_noise.png   512^2 RGB, tileable low-frequency noise: R holes (~40 m features at the default
                     tile), G finer clumps (~8 m), B per-leaf-cluster brightness.
- dapple_a.png/.json 512^2 light cookie for SunPatch: soft, slightly elongated spots of sun through
                     gaps in the canopy, a few big bright ones and many small faint ones. The JSON lists
                     the bright spots (u, v, radius, brightness) so SunPatch can stand a shaft on each.
- clearing_a.png/.json  cookie for a canopy gap: a soft-edged, ragged disc of full sun with leafy
                     shadow flecks near its rim, plus the spots outside it.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent.parent / "textures"
rng = np.random.default_rng(7)


def fft_noise(n: int, scale_px: float, seed: int, power: float = 2.0) -> np.ndarray:
    """Tileable noise with features about scale_px across, 0..1."""
    r = np.random.default_rng(seed)
    w = r.normal(size=(n, n))
    fx = np.fft.fftfreq(n)[:, None]
    fy = np.fft.fftfreq(n)[None, :]
    f = np.sqrt(fx * fx + fy * fy) * scale_px
    filt = 1.0 / (1.0 + f ** (2 * power))
    out = np.real(np.fft.ifft2(np.fft.fft2(w) * filt))
    out = (out - out.min()) / (out.max() - out.min())
    return out


def leaf_sprite(size: int, kind: int) -> Image.Image:
    """One leaf, pointing up, on transparent ground, at 4x then downsampled for soft edges."""
    S = size * 4
    im = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(im)
    cx = S / 2
    pts = []
    n = 40
    for i in range(n + 1):
        t = i / n
        y = S * 0.95 - t * S * 0.9
        # leaf outline: widest at ~40%, pointed tip; oak kind gets lobes
        w = np.sin(np.pi * t ** 0.85) * S * (0.26 if kind == 0 else 0.2)
        if kind == 1:
            w *= 0.8 + 0.25 * np.cos(t * np.pi * 9)
        pts.append((cx + w, y))
    pts += [(2 * cx - x, y) for x, y in reversed(pts)]
    d.polygon(pts, fill=255)
    # stalk
    d.line([(cx, S * 0.95), (cx, S)], fill=255, width=max(2, S // 40))
    return im.resize((size, size), Image.LANCZOS)


def make_leaves(n: int = 1024) -> None:
    canvas = np.zeros((n, n, 4), np.float32)
    clusters = fft_noise(n, 40, 3)
    sprites = {}
    count = 0
    cl_n = 1500
    for _ in range(cl_n):
        cx, cy = rng.uniform(0, n, 2)
        # sparser where the cluster noise is low: small natural gaps inside the texture
        if rng.random() > 0.35 + 0.9 * clusters[int(cy) % n, int(cx) % n]:
            continue
        base_ang = rng.uniform(0, 2 * np.pi)
        tone = rng.uniform(0.75, 1.15)
        hue = rng.uniform(-1, 1)
        for _ in range(rng.integers(6, 16)):
            ang = base_ang + rng.normal(0, 0.9)
            dist = rng.uniform(0, 34)
            x = cx + np.cos(ang) * dist
            y = cy + np.sin(ang) * dist
            sz = int(rng.uniform(22, 40))
            kind = int(rng.random() < 0.6)
            key = (sz, kind)
            if key not in sprites:
                sprites[key] = leaf_sprite(sz, kind)
            spr = sprites[key].rotate(np.degrees(-ang) - 90 + rng.normal(0, 25), resample=Image.BILINEAR, expand=True)
            a = np.asarray(spr, np.float32) / 255.0
            h, w = a.shape
            # leaf colour: greens from yellow-green to deep green, a lighter midrib
            g = rng.uniform(0.40, 0.52) * tone
            col = np.array([0.27 + 0.07 * hue, g, 0.11 + 0.03 * hue], np.float32) * rng.uniform(0.85, 1.05)
            yy, xx = np.mgrid[0:h, 0:w]
            shade = 0.85 + 0.25 * (1 - np.abs(xx - w / 2) / (w / 2 + 1e-3))
            rgb = col[None, None, :] * shade[..., None]
            x0, y0 = int(x - w / 2), int(y - h / 2)
            for ox in (0, -n, n):
                for oy in (0, -n, n):
                    xa, ya = x0 + ox, y0 + oy
                    if xa + w <= 0 or ya + h <= 0 or xa >= n or ya >= n:
                        continue
                    sx0, sy0 = max(0, -xa), max(0, -ya)
                    sx1, sy1 = min(w, n - xa), min(h, n - ya)
                    dst = canvas[ya + sy0:ya + sy1, xa + sx0:xa + sx1]
                    aa = a[sy0:sy1, sx0:sx1, None]
                    dst[..., :3] = dst[..., :3] * (1 - aa) + rgb[sy0:sy1, sx0:sx1] * aa
                    dst[..., 3:] = dst[..., 3:] + aa[..., :1] * (1 - dst[..., 3:])
            count += 1
    # colour bleed under transparent pixels (no dark fringes in mips)
    a = canvas[..., 3:]
    rgb = canvas[..., :3]
    blurred = np.asarray(Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32) / 255
    ab = np.asarray(Image.fromarray((np.clip(a[..., 0], 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)), np.float32)[..., None] / 255
    fill = blurred / np.maximum(ab, 1e-3)
    rgb = np.where(a > 0.02, rgb / np.maximum(a, 1e-3), np.clip(fill, 0, 1))
    out = np.concatenate([np.clip(rgb, 0, 1), np.clip(a, 0, 1)], -1)
    Image.fromarray((out * 255).astype(np.uint8), "RGBA").save(OUT / "canopy_leaves.png")
    print("canopy_leaves.png", count, "leaves, coverage", float((a > 0.5).mean()))


def make_noise(n: int = 512) -> None:
    r = fft_noise(n, 20, 11)
    g = fft_noise(n, 90, 12, power=1.5)
    b = fft_noise(n, 160, 13, power=1.2)
    img = np.stack([r, g, b], -1)
    Image.fromarray((img * 255).astype(np.uint8), "RGB").save(OUT / "canopy_noise.png")
    print("canopy_noise.png")


def blob(img: np.ndarray, u: float, v: float, rad: float, val: float, stretch: float = 1.3, ang: float = 0.0) -> None:
    n = img.shape[0]
    yy, xx = np.mgrid[0:n, 0:n] / n
    dx, dy = xx - u, yy - v
    c, s = np.cos(ang), np.sin(ang)
    rx = (dx * c + dy * s) / stretch
    ry = -dx * s + dy * c
    d = np.sqrt(rx * rx + ry * ry) / rad
    img[:] = np.maximum(img, val * np.clip(1.0 - d, 0, 1) ** 0.7)


def make_cookie(name: str, clearing: float) -> None:
    n = 512
    img = np.zeros((n, n), np.float32)
    spots = []
    # the cookie is drawn on a disc (spot lights are round): keep spots inside r 0.45
    r2 = np.random.default_rng(21 if clearing == 0 else 22)
    big = 7 if clearing == 0 else 5
    for i in range(big + 60):
        while True:
            u, v = r2.uniform(0.08, 0.92, 2)
            rr = np.hypot(u - 0.5, v - 0.5)
            if rr < 0.42 and (clearing == 0 or rr > clearing * 0.9 or i >= big):
                break
        if i < big:
            rad, val = r2.uniform(0.035, 0.07), r2.uniform(0.85, 1.0)
            spots.append({"u": round(float(u), 4), "v": round(float(v), 4), "r": round(float(rad), 4),
                          "b": round(float(val), 3)})
        else:
            rad, val = r2.uniform(0.006, 0.022), r2.uniform(0.25, 0.7)
        blob(img, u, v, rad, val, stretch=r2.uniform(1.0, 1.6), ang=r2.uniform(0, np.pi))
    if clearing > 0:
        yy, xx = np.mgrid[0:n, 0:n] / n
        d = np.hypot(xx - 0.5, yy - 0.5)
        ang = np.arctan2(yy - 0.5, xx - 0.5)
        rim = clearing + (fft_noise(n, 60, 33) - 0.5) * 0.16
        disc = np.clip((rim - d) / 0.06, 0, 1)
        # leafy flecks of shade inside the rim
        fl = fft_noise(n, 5, 31)
        disc *= np.where(d > rim - 0.10, 0.6 + 0.4 * (fl > 0.4), 1.0)
        img = np.maximum(img, disc)
    # soften, and fade to black at the disc edge of the spot cone
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5))
    a = np.asarray(im, np.float32) / 255
    yy, xx = np.mgrid[0:n, 0:n] / n
    a *= np.clip((0.49 - np.hypot(xx - 0.5, yy - 0.5)) / 0.04, 0, 1)
    Image.fromarray((a * 255).astype(np.uint8), "L").convert("RGB").save(OUT / f"{name}.png")
    (OUT / f"{name}.json").write_text(json.dumps({"spots": spots, "clearing": clearing}, indent=1))
    print(name, len(spots), "bright spots")


def make_tufts() -> None:
    """Terrain grass cards (2:1, base at the bottom edge): forest_tuft_fern.png, a fan of sword-fern
    fronds (from understory/textures/fern_frond.png) arching out of the ground; forest_tuft_herb.png,
    low oxalis-like trefoils and moss sprigs."""
    W, H, SS = 512, 256, 2
    src = Image.open(OUT.parent / "understory" / "textures" / "fern_frond.png").convert("RGBA")
    fr = src.crop((0, 0, src.width // 2, src.height))
    r2 = np.random.default_rng(5)
    card = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    for i in range(13):
        ang = r2.uniform(-68, 68)
        ln = int(H * SS * r2.uniform(0.75, 1.05) * (1.0 - abs(ang) / 160))
        f = fr.resize((max(8, int(ln * fr.width / fr.height * 1.15)), ln), Image.LANCZOS)
        tone = r2.uniform(0.7, 1.05)
        a = np.asarray(f, np.float32)
        a[..., :3] *= tone
        f = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA")
        f = f.rotate(-ang, resample=Image.BICUBIC, expand=True)
        # stalk base at the card's bottom centre +- a little
        bx = W * SS / 2 + r2.uniform(-40, 40) * SS
        rad = np.radians(ang)
        tipx = np.sin(rad) * ln
        px = int(bx + tipx / 2 - f.width / 2)
        py = int(H * SS - (np.cos(rad) * ln) / 2 - f.height / 2)
        card.alpha_composite(f, (max(0, min(px, W * SS - f.width)) if f.width < W * SS else 0, max(0, py)))
    card = card.resize((W, H), Image.LANCZOS)
    card.save(OUT / "forest_tuft_fern.png")
    # herbs: trefoils on short stems + moss sprigs
    card = Image.new("RGBA", (W * SS, H * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(card)
    for i in range(130):
        x = r2.uniform(0.08, 0.92) * W * SS
        hgt = r2.uniform(0.08, 0.32) * H * SS
        g = r2.uniform(0.35, 0.55)
        col = tuple(int(c * 255) for c in (0.22 * g / 0.45, g, 0.12)) + (255,)
        stem = tuple(int(c * 255) for c in (0.25, 0.32, 0.12)) + (255,)
        top = (x + r2.uniform(-20, 20), H * SS - hgt)
        d.line([(x, H * SS), top], fill=stem, width=2)
        lr = r2.uniform(10, 18) * SS / 2
        for k in range(3):
            a = np.radians(90 + k * 120 + r2.uniform(-20, 20))
            cx, cy = top[0] + np.cos(a) * lr, top[1] - np.sin(a) * lr * 0.45
            d.ellipse([cx - lr, cy - lr * 0.55, cx + lr, cy + lr * 0.55], fill=col)
    for i in range(160):
        x = r2.uniform(0.02, 0.98) * W * SS
        hgt = r2.uniform(0.05, 0.22) * H * SS
        g = r2.uniform(0.3, 0.5)
        d.line([(x, H * SS), (x + r2.uniform(-10, 10), H * SS - hgt)],
               fill=(int(0.3 * 255 * g / 0.4), int(255 * g), int(0.1 * 255), 255), width=4)
    card = card.resize((W, H), Image.LANCZOS)
    card.save(OUT / "forest_tuft_herb.png")
    print("forest_tuft_fern.png, forest_tuft_herb.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    make_noise()
    make_cookie("dapple_a", 0.0)
    make_cookie("clearing_a", 0.30)
    make_leaves()
    make_tufts()
