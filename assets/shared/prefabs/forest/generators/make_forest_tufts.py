"""Terrain grass cards for the forest floor (docs/recipes/deep-forest.md), with coverage-preserving mips.

python3 -I make_forest_tufts.py [preview.png]   (numpy + Pillow; writes ../textures/forest_tuft_{sword,lady,sorrel}.dds)

Each card is a side view of one plant, base on the bottom edge, filling the card edge to edge (the Terrain
widens a card to its texture's aspect, so empty margins are pure alpha-test overdraw). Fronds are modelled
in 3D (arching rachis, rolled blade, pinnae angled to the tip) and projected, so some are seen flat and
some foreshortened; few, bold pinnae with gaps between them, a pale rachis, darker crown and lighter,
yellower growing tips, so a frond still reads as a frond at 30-60 px tall. Levels are written by
alpha_mips.py (DDS, not imported: the mips in the file are the ones drawn).

- forest_tuft_sword.dds  512x256  sword-fern rosette: ~11 arching dark-green fronds
- forest_tuft_lady.dds   512x256  lady fern: fewer, broader, lacier yellow-green fronds
- forest_tuft_sorrel.dds 512x256  wood-sorrel carpet with three young fronds rising from it

The old forest_tuft_fern.png / forest_tuft_herb.png (make_forest_textures.py) stay for places that use them.
"""
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from alpha_mips import write_card  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "textures"
SS = 3   # supersampling


def norm(v):
    return v / max(np.linalg.norm(v), 1e-9)


def frond(rng, az, length, e0, e1, roll, pinnae, base, tip_col, width=0.13, stipe=0.14, lacy=False):
    """One frond in 3D, crown at the origin. Returns polygons [(depth, pts3d[N,3], rgb)], and the rachis."""
    rows = 28
    dirh = np.array([math.cos(az), 0.0, math.sin(az)])
    side = np.array([-math.sin(az), 0.0, math.cos(az)])
    p = np.zeros(3)
    P, T = [p.copy()], []
    ds = length / (rows - 1)
    for i in range(1, rows):
        e = e0 + (e1 - e0) * ((i - 0.5) / (rows - 1)) ** 1.4
        t = dirh * math.cos(e) + np.array([0, math.sin(e), 0])
        p = p + ds * t
        P.append(p.copy()); T.append(t)
    T.append(T[-1])
    P, T = np.array(P), np.array(T)
    polys = []
    base = np.array(base, float); tip_col = np.array(tip_col, float)
    for sgn in (-1, 1):
        for i in range(pinnae):
            u = (i + (0.5 if sgn > 0 else 0.0)) / pinnae
            t = stipe + (1 - stipe) * u
            if t > 0.97:
                continue
            f = t * (rows - 1)
            k = min(int(f), rows - 2)
            c = P[k] + (P[k + 1] - P[k]) * (f - k)
            tg = norm(T[k])
            # blade side vector, rolled about the rachis so edge-on fronds still show some blade
            sv = norm(side - tg * np.dot(side, tg))
            nv = np.cross(tg, sv)
            sv_r = sv * math.cos(roll) + nv * math.sin(roll)
            nrm = norm(np.cross(tg, sv_r))
            L = length * width * (math.sin(math.pi * min(1.0, 0.18 + u * 0.92)) ** 0.6) * (1 - 0.55 * u * u)
            L *= rng.uniform(0.88, 1.06)
            beta = math.radians(rng.uniform(18, 30) + 18 * u)            # leaning toward the tip
            d = norm(sv_r * sgn * math.cos(beta) + tg * math.sin(beta) - np.array([0, 0.18, 0]))
            pp = norm(np.cross(nrm, d))
            wmax = L * (0.095 if not lacy else 0.16)   # narrower than the spacing: gaps between pinnae
            pts_l, pts_r = [], []
            for j in range(9):
                s = j / 8
                hw = wmax * (math.sin(math.pi * min(1.0, s * 1.08)) ** 0.7)
                if lacy:   # lady fern: lobed pinnae
                    hw *= 0.75 + 0.35 * abs(math.sin(s * math.pi * 4))
                q = c + d * L * s
                pts_l.append(q + pp * hw); pts_r.append(q - pp * hw)
            pts = np.array(pts_l + pts_r[::-1])
            g = t ** 1.6
            col = base * (1 - g) + tip_col * g
            light = 0.78 + 0.32 * abs(nrm[1])                            # blade facing up is lighter
            col = col * light * rng.uniform(0.82, 1.12)
            polys.append((float(pts[:, 2].mean()), pts, col, c, c + d * L * 0.8))
    return polys, P


def project(pts, scale, ox, oy):
    return [(ox + x * scale, oy - y * scale) for x, y in zip(pts[:, 0], pts[:, 1])]


def render(plants, W, H, margin=0.02):
    """plants: list of (origin3d, polys, rachis, rachis_col, rachis_w). Fit to the card, base on the bottom."""
    allp = []
    for o, polys, P, *_ in plants:
        for _, pts, *__ in polys:
            allp.append(pts + o)
        allp.append(P + o)
    allp = np.concatenate(allp)
    x0, x1 = allp[:, 0].min(), allp[:, 0].max()
    ytop = allp[:, 1].max()
    Wc, Hc = W * SS, H * SS
    scale = min(Wc * (1 - 2 * margin) / (x1 - x0), Hc * (1 - margin) / ytop)
    ox = Wc / 2 - (x0 + x1) / 2 * scale
    oy = Hc - 1
    im = Image.new("RGBA", (Wc, Hc), (0, 0, 0, 0))
    # back to front over every plant: each frond's pinnae as one layer, then its rachis
    items = []
    for o, polys, P, rc, rw in plants:
        z = float((P + o)[:, 2].mean())
        items.append((z, o, polys, P, rc, rw))
    items.sort(key=lambda it: it[0])
    for z, o, polys, P, rc, rw in items:
        d = ImageDraw.Draw(im)
        dark = 0.86 + 0.14 * np.clip((z - allp[:, 2].min()) / (np.ptp(allp[:, 2]) + 1e-6), 0, 1)  # far fronds darker
        for _, pts, col, a, b in sorted(polys, key=lambda q: q[0]):
            c = tuple(int(np.clip(v * dark, 0, 255)) for v in col) + (255,)
            d.polygon(project(pts + o, scale, ox, oy), fill=c)
            vein = tuple(int(np.clip(v * dark * 1.22, 0, 255)) for v in col) + (255,)
            ab = project(np.array([a, b]) + o, scale, ox, oy)
            d.line(ab, fill=vein, width=max(1, SS // 2))
        pr = project(P + o, scale, ox, oy)
        n = len(pr)
        for i in range(n - 1):
            wdt = max(1, int(round(rw * SS * (1 - 0.75 * i / n))))
            c = tuple(int(np.clip(v * dark, 0, 255)) for v in rc) + (255,)
            d.line([pr[i], pr[i + 1]], fill=c, width=wdt)
    return im


def to_float(im, W, H):
    """Downsample premultiplied (no dark fringe), straight alpha out."""
    a = np.asarray(im, np.float32) / 255.0
    pm = np.concatenate([a[..., :3] * a[..., 3:], a[..., 3:]], -1)
    pm = pm.reshape(H, SS, W, SS, 4).mean((1, 3))
    al = pm[..., 3:]
    rgb = pm[..., :3] / np.maximum(al, 1e-6)
    # sharpen the edge ramp a little: the cut lands on a crisp, still anti-aliased line
    al = np.clip((al - 0.5) * 1.4 + 0.5, 0, 1)
    return np.concatenate([np.clip(rgb, 0, 1), al], -1)


def sword(rng):
    plants = []
    n = 13
    for k in range(n):
        az = math.tau * k / n + rng.uniform(-0.3, 0.3)
        young = k in (2, 7, 10)
        length = rng.uniform(0.8, 1.0) * (0.7 if young else 1.0)
        e0 = math.radians(rng.uniform(72, 84) if young else rng.uniform(55, 70))
        e1 = e0 - math.radians(rng.uniform(40, 60) if young else rng.uniform(100, 135))
        base = (44, 74, 27); tip = (118, 156, 54) if young else (88, 126, 42)
        polys, P = frond(rng, az, length, e0, e1, rng.uniform(-0.7, 0.7), 21, base, tip, width=0.17)
        o = np.array([rng.uniform(-0.03, 0.03), 0, rng.uniform(-0.03, 0.03)])
        plants.append((o, polys, P, (120, 128, 66), 2.2))
    return render(plants, 512, 256)


def lady(rng):
    plants = []
    n = 6
    for k in range(n):
        az = math.tau * k / n + rng.uniform(-0.35, 0.35)
        length = rng.uniform(0.8, 1.0)
        e0 = math.radians(rng.uniform(76, 86))
        e1 = e0 - math.radians(rng.uniform(80, 110))
        base = (58, 92, 30); tip = (132, 168, 58)
        polys, P = frond(rng, az, length, e0, e1, 0.9 * (1 if k % 2 else -1), 14, base, tip, width=0.21,
                         stipe=0.2, lacy=True)
        o = np.array([rng.uniform(-0.04, 0.04), 0, rng.uniform(-0.04, 0.04)])
        plants.append((o, polys, P, (150, 160, 80), 1.8))
    return render(plants, 512, 256)


def sorrel(rng):
    """Wood-sorrel trefoils on thin stems in a low mound, three young fronds rising behind and among them."""
    W, H = 512, 256
    plants = []
    for k, (x, az) in enumerate(((-0.45, 3.0), (0.0, 0.4), (0.45, 2.7))):
        polys, P = frond(rng, az, rng.uniform(0.8, 1.0), math.radians(rng.uniform(70, 78)),
                         math.radians(rng.uniform(-10, 10)), 1.1 * (1 if k % 2 else -1), 18,
                         (62, 98, 34), (140, 172, 62), width=0.17)
        plants.append((np.array([x, 0, -0.2]), polys, P, (150, 160, 80), 1.6))
    im = render(plants, W, H, margin=0.0)
    # rescale: fronds fill the card's width at full height; sorrel occupies the lower 0.36
    d = ImageDraw.Draw(im)
    Wc, Hc = W * SS, H * SS
    items = []
    for i in range(170):
        x = rng.uniform(0.03, 0.97) * Wc
        mound = 1 - ((x / Wc - 0.5) * 2) ** 2 * 0.55
        h = rng.uniform(0.07, 0.34) * Hc * mound
        items.append((h, x))
    items.sort(key=lambda q: -q[0])          # tall (back) first, low in front
    for h, x in items:
        g = rng.uniform(0.85, 1.15)
        lift = h / (0.34 * Hc)
        col = np.array([70, 118, 38]) * (0.85 + 0.35 * lift) * g
        stem = (96, 120, 52, 255)
        top = (x + rng.uniform(-14, 14) * SS / 2, Hc - h)
        d.line([(x, Hc), top], fill=stem, width=max(1, SS // 2 + 1))
        lr = rng.uniform(9, 15) * SS / 2
        spin = rng.uniform(0, 120)
        for k in range(3):   # three heart-shaped leaflets, seen from the side: flattened
            a = math.radians(90 + spin + k * 120)
            cx, cy = top[0] + math.cos(a) * lr * 0.9, top[1] - math.sin(a) * lr * 0.3
            c = tuple(int(np.clip(v * (0.92 + 0.16 * math.sin(a)), 0, 255)) for v in col) + (255,)
            d.ellipse([cx - lr, cy - lr * 0.42, cx + lr, cy + lr * 0.42], fill=c)
            d.line([(top[0], top[1]), (cx + math.cos(a) * lr * 0.6, cy)], fill=tuple(min(255, int(v * 1.25)) for v in c[:3]) + (255,), width=1)
    return im


def preview(path, cards):
    tiles = []
    for name, img in cards:
        lv = []
        for k, m in enumerate(img[:5]):
            a = m.astype(np.float32) / 255
            bg = np.array([0.42, 0.40, 0.33])
            rgb = np.where(a[..., 3:] >= 0.5, a[..., :3], bg)
            t = Image.fromarray((rgb * 255).astype(np.uint8)).resize((img[0].shape[1], img[0].shape[0]), Image.NEAREST)
            lv.append(t)
        col = Image.new("RGB", (img[0].shape[1], sum(t.height for t in lv)))
        y = 0
        for t in lv:
            col.paste(t, (0, y)); y += t.height
        tiles.append(col)
    sheet = Image.new("RGB", (sum(t.width for t in tiles), max(t.height for t in tiles)))
    x = 0
    for t in tiles:
        sheet.paste(t, (x, 0)); x += t.width
    sheet.save(path)


if __name__ == "__main__":
    cards = []
    for name, fn, seed, (W, H) in (("sword", sword, 11, (512, 256)), ("lady", lady, 12, (512, 256)),
                                   ("sorrel", sorrel, 13, (512, 256))):
        img = to_float(fn(np.random.default_rng(seed)), W, H)
        mips = write_card(OUT / f"forest_tuft_{name}.dds", img)
        cov = float((img[..., 3] >= 0.5).mean())
        print(f"forest_tuft_{name}.dds {W}x{H} coverage {cov:.2f}, {len(mips)} levels")
        cards.append((name, mips))
    if len(sys.argv) > 1:
        preview(sys.argv[1], cards)
