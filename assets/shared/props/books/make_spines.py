#!/usr/bin/env python3
"""Procedural book-spine atlas for the ShelfRun kit (core/kit/shelf_run.gd).

Writes, next to this file:
  spines.png   RGBA 4096x4096: ROWS horizontal "shelf strips", each ~4 m of books standing on the
               strip's bottom edge at PX_PER_M. Alpha = 1 on books, 0 above them and in gaps.
  spines.json  the layout: for every row, every book's x/width/height (px) and depth (m), so the
               near per-book geometry and the far alpha-card show exactly the same books.

Run:  python3 assets/shared/props/books/make_spines.py [--seed N]
Muted, believable colours: cloth hardcovers, dust jackets, paperbacks, bound journals and
matching runs. No legible text: titles are suggested by small marks.
"""
import argparse, colorsys, json, math, os, random
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 4096
ROWS = 12
ROW_H = H // ROWS            # 341 px
PX_PER_M = 1024.0            # 341 px = 0.333 m: the tallest book that fits a row

# ---------------------------------------------------------------- palettes (sRGB 0-255, weight)
CLOTH = [((112, 36, 36), 5), ((92, 40, 46), 4), ((138, 62, 46), 3), ((150, 84, 52), 2),
         ((160, 128, 90), 3), ((186, 168, 130), 3), ((210, 200, 176), 2), ((98, 98, 62), 3),
         ((42, 70, 56), 5), ((118, 132, 108), 2), ((46, 84, 90), 3), ((36, 46, 76), 6),
         ((74, 90, 112), 4), ((100, 118, 142), 2), ((118, 118, 116), 3), ((52, 52, 54), 4),
         ((30, 30, 32), 4), ((84, 56, 74), 2), ((176, 142, 66), 1), ((166, 118, 54), 2),
         ((70, 48, 36), 3)]
JACKET = [((214, 210, 198), 4), ((222, 219, 210), 2), ((34, 34, 36), 5), ((178, 178, 172), 3),
          ((200, 112, 60), 2), ((86, 128, 94), 2), ((186, 140, 134), 2), ((132, 164, 186), 2),
          ((212, 178, 86), 2), ((168, 58, 48), 3), ((60, 72, 104), 3), ((140, 150, 120), 2),
          ((96, 60, 50), 3), ((204, 196, 176), 3), ((120, 46, 40), 2), ((44, 66, 60), 2)]
GILT = (176, 146, 86)


def pick(pal, rng):
    tot = sum(w for _, w in pal)
    r = rng.uniform(0, tot)
    for c, w in pal:
        r -= w
        if r <= 0:
            return c
    return pal[-1][0]


def jitter(c, rng, dv=0.08, ds=0.08, dh=0.015):
    h, s, v = colorsys.rgb_to_hsv(*[x / 255 for x in c])
    h = (h + rng.uniform(-dh, dh)) % 1
    s = min(1, max(0, s * (1 + rng.uniform(-ds, ds) * 2)))
    v = min(1, max(0, v * (1 + rng.uniform(-dv, dv))))
    return tuple(int(255 * x) for x in colorsys.hsv_to_rgb(h, s, v))


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def ink_for(c, rng):
    if lum(c) < 110:
        return GILT if rng.random() < 0.6 else (215, 208, 190)
    return (28, 28, 30) if rng.random() < 0.75 else (120, 40, 36)


# ---------------------------------------------------------------- spine painting
def paint_spine(b, rng, nrng):
    """Return an (h, w, 3) float array 0..1 for book b."""
    w, h, kind = b["w"], b["h"], b["kind"]
    base = np.array(b["color"], np.float32) / 255
    img = np.ones((h, w, 3), np.float32) * base
    # material grain
    if kind in ("cloth", "journal"):
        n = nrng.normal(0, 0.035, (h, w, 1)).astype(np.float32)
        weave = (np.sin(np.arange(w)[None, :, None] * 2.6) * np.sin(np.arange(h)[:, None, None] * 2.6)) * 0.012
        img *= 1 + n + weave
    else:
        img *= 1 + nrng.normal(0, 0.012, (h, w, 1)).astype(np.float32)
    # gentle large-scale fading / soiling
    fade = np.linspace(rng.uniform(1.04, 1.1), 1.0, h, dtype=np.float32)[:, None, None]
    if kind in ("cloth", "journal") and rng.random() < 0.6:
        img = img * (1 / fade) + (fade - 1) * 0.5   # top a touch sun-faded
    # rounded spine shading across the width (hardcovers more)
    x = (np.arange(w, dtype=np.float32) + 0.5) / w * 2 - 1
    depth = 0.28 if kind in ("cloth", "journal", "jacket") else 0.12
    prof = 1 - depth * np.abs(x) ** 3
    img *= prof[None, :, None]
    ink = np.array(b["ink"], np.float32) / 255

    def rect(y0, y1, x0, x1, col, a=1.0):
        y0, y1 = max(0, int(y0)), min(h, int(y1)); x0, x1 = max(0, int(x0)), min(w, int(x1))
        if y1 > y0 and x1 > x0:
            col = np.asarray(col, np.float32)
            if col.max() > 1.5:
                col = col / 255
            img[y0:y1, x0:x1] = img[y0:y1, x0:x1] * (1 - a) + col * a * prof[None, x0:x1, None]

    def title_marks(y0, y1, col, vertical):
        """Illegible 'lettering': a column (vertical text) or a few short lines (horizontal)."""
        if vertical:
            cw = max(2, min(9, int(w * rng.uniform(0.18, 0.3))))
            cx = w // 2 - cw // 2
            y = y0
            while y < y1:
                L = rng.randint(2, 7)
                rect(y, min(y + L, y1), cx, cx + cw, col, 0.7)
                y += L + rng.choice([1, 1, 2, 2, 5])
        else:
            y = y0
            for _ in range(rng.randint(1, 3)):
                lw = int(w * rng.uniform(0.35, 0.7)); lh = rng.randint(2, 4)
                rect(y, y + lh, (w - lw) / 2, (w + lw) / 2, col, 0.75)
                y += lh + rng.randint(2, 4)

    s = b["style"]
    if kind == "journal":
        # black/dark label panels with gilt marks; volume block lower down
        lab = b["label"]
        o = (s % 5) * 0.03
        rect(h * (0.08 + o), h * (0.22 + o), 1, w - 1, lab)
        title_marks(h * (0.11 + o), h * (0.19 + o), GILT, False)
        if s % 2 == 0:
            rect(h * (0.27 + o), h * (0.33 + o), 1, w - 1, lab)
            rect(h * (0.29 + o), h * (0.31 + o), w * 0.3, w * 0.7, GILT, 0.9)
        for yb in (0.06, 0.08, 0.92, 0.94):
            rect(h * yb, h * yb + 2, 0, w, GILT, 0.8)
    elif kind == "cloth":
        if s % 3 == 0:   # gilt bands top and bottom
            for yb in (0.05, 0.075, 0.925, 0.95):
                rect(h * yb, h * yb + 2, 0, w, ink, 0.75)
        if s % 4 == 1:   # a dark title label
            lab = np.clip(base * 0.45, 0, 1)

            lo = rng.uniform(-0.04, 0.1)
            rect(h * (0.12 + lo), h * (0.3 + lo), 1, w - 1, lab)
            title_marks(h * (0.15 + lo), h * (0.27 + lo), GILT, w < 22)
        else:
            t0 = rng.uniform(0.06, 0.2)
            title_marks(h * t0, h * (t0 + rng.uniform(0.15, 0.45)), ink, w < 34)
        if rng.random() < 0.6:                                  # publisher mark
            py = rng.uniform(0.84, 0.92); pw = rng.uniform(0.2, 0.4)
            rect(h * py, h * (py + rng.uniform(0.015, 0.035)), w * (0.5 - pw), w * (0.5 + pw), ink, 0.7)
    elif kind == "jacket":
        if s % 3 == 0:   # colour block
            c2 = np.array(jitter(pick(JACKET, rng), rng), np.float32) / 255
            y0 = h * rng.uniform(0.0, 0.5)
            rect(y0, y0 + h * rng.uniform(0.15, 0.4), 0, w, c2)
        t0 = rng.uniform(0.04, 0.3)
        title_marks(h * t0, h * (t0 + rng.uniform(0.2, 0.45)), ink, True)
        if rng.random() < 0.7:
            py = rng.uniform(0.85, 0.92)
            rect(h * py, h * (py + rng.uniform(0.02, 0.05)), w * 0.25, w * 0.75, ink, 0.8)
    elif kind == "paperback":
        if s % 2 == 0:   # coloured band
            c2 = np.array(jitter(pick(JACKET, rng), rng), np.float32) / 255
            rect(h * 0.0, h * rng.uniform(0.12, 0.22), 0, w, c2)
            rect(h * 0.86, h, 0, w, c2)
        t0 = rng.uniform(0.12, 0.35)
        title_marks(h * t0, h * (t0 + rng.uniform(0.25, 0.45)), ink, True)
        if rng.random() < 0.75:
            py = rng.uniform(0.86, 0.93)
            rect(h * py, h * (py + rng.uniform(0.02, 0.045)), w * 0.2, w * 0.8, ink, 0.8)
    elif kind == "pamphlet":
        rect(h * 0.1, h * 0.4, w * 0.3, w * 0.7, ink, 0.5)
    # head and tail: board edges / wear
    edge = 3 if kind in ("cloth", "journal", "jacket") else 1
    img[:edge] *= 0.7
    img[-edge:] *= 0.75
    img[:, :1] *= 0.55
    img[:, -1:] *= 0.55
    return np.clip(img, 0, 1)


# ---------------------------------------------------------------- book generators
def mk(kind, rng, color=None, h=None, w=None, d=None, style=None, label=None):
    if kind == "cloth":
        h = h or rng.choice([rng.uniform(0.205, 0.245), rng.uniform(0.225, 0.26), rng.uniform(0.24, 0.29)])
        w = w or rng.uniform(0.016, 0.048)
        d = d or h * rng.uniform(0.62, 0.72)
        color = color or jitter(pick(CLOTH, rng), rng)
    elif kind == "jacket":
        h = h or rng.uniform(0.215, 0.255)
        w = w or rng.uniform(0.02, 0.05)
        d = d or h * rng.uniform(0.64, 0.7)
        color = color or jitter(pick(JACKET, rng), rng, dv=0.05)
    elif kind == "paperback":
        h = h or rng.choice([rng.uniform(0.176, 0.2), rng.uniform(0.2, 0.235)])
        w = w or rng.uniform(0.010, 0.032)
        d = d or h * rng.uniform(0.6, 0.66)
        color = color or jitter(pick(JACKET, rng), rng, dv=0.05)
    elif kind == "journal":
        h = h or rng.uniform(0.245, 0.27)
        w = w or rng.uniform(0.03, 0.048)
        d = d or rng.uniform(0.185, 0.2)
    elif kind == "large":
        kind = "cloth"
        h = rng.uniform(0.285, 0.325); w = rng.uniform(0.014, 0.04); d = h * rng.uniform(0.7, 0.78)
        color = color or jitter(pick(CLOTH + JACKET, rng), rng)
    elif kind == "pamphlet":
        h = rng.uniform(0.27, 0.3); w = rng.uniform(0.004, 0.008); d = rng.uniform(0.2, 0.21)
        color = color or jitter(rng.choice([(226, 224, 216), (200, 200, 196), (214, 206, 180)]), rng, dv=0.03)
    hh_, ss_, vv_ = colorsys.rgb_to_hsv(*[x / 255 for x in color])
    color = tuple(int(255 * x) for x in colorsys.hsv_to_rgb(hh_, ss_ * 0.82, vv_ * (0.96 if vv_ > 0.8 else 1)))
    b = {"kind": kind, "h": h, "w": w, "d": min(d, 0.27), "color": color,
         "style": rng.randrange(12) if style is None else style}
    b["ink"] = ink_for(color, rng) if kind != "journal" else GILT
    if label is not None:
        b["label"] = label
    return b


def group(rng, max_h):
    """A plausible group of neighbouring books."""
    r = rng.random()
    out = []
    if r < 0.22:      # a matching run: series / bound journal volumes / collected works
        kind = rng.choice(["journal", "journal", "cloth", "cloth", "paperback"])
        n = rng.randint(4, 12)
        color = jitter(pick(CLOTH if kind != "paperback" else JACKET, rng), rng, dv=0.04)
        hh = {"journal": rng.uniform(0.245, 0.27), "cloth": rng.uniform(0.21, 0.26),
              "paperback": rng.uniform(0.178, 0.2)}[kind]
        ww = rng.uniform(0.022, 0.045) if kind != "paperback" else rng.uniform(0.012, 0.022)
        style = rng.randrange(12)
        label = tuple(int(x * 0.35) for x in color) if rng.random() < 0.5 else (24, 24, 26)
        for i in range(n):
            c = jitter(color, rng, dv=0.03, ds=0.03, dh=0.004)
            out.append(mk(kind, rng, color=c, h=hh, w=ww * rng.uniform(0.85, 1.15), style=style, label=label))
    elif r < 0.38:
        for _ in range(rng.randint(3, 9)):
            out.append(mk("paperback", rng))
    elif r < 0.9:
        for _ in range(rng.randint(3, 8)):
            out.append(mk(rng.choice(["cloth", "cloth", "cloth", "jacket", "jacket", "large" if rng.random() < 0.15 else "cloth"]), rng))
    else:
        for _ in range(rng.randint(2, 6)):
            out.append(mk(rng.choice(["large", "pamphlet", "pamphlet"]), rng))
    return [b for b in out if b["h"] <= max_h]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=7)
    a = ap.parse_args()
    rng = random.Random(a.seed)
    nrng = np.random.default_rng(a.seed)
    atlas = np.zeros((H, W, 4), np.float32)
    rows = []
    for r in range(ROWS):
        # rows 0-1 take folios (<= 0.333 m), rows 2-9 standard (<= 0.28 m), rows 10-11 short (<= 0.25 m),
        # so shelves with less clearance can still pick from several strips
        max_h = (ROW_H - 2) / PX_PER_M if r < 2 else (0.28 if r < 9 else (0.235 if r < 11 else 0.205))
        y_base = (r + 1) * ROW_H               # strip bottom (exclusive)
        x = 0
        books = []
        while True:
            g = group(rng, max_h)
            if rng.random() < 0.1:
                x += rng.randint(8, 30)        # an occasional gap
            done = False
            for b in g:
                wpx = max(4, round(b["w"] * PX_PER_M)); hpx = round(b["h"] * PX_PER_M)
                if x + wpx > W:
                    done = True; break
                b["w"], b["h"] = wpx, hpx
                sp = paint_spine(b, rng, nrng)
                atlas[y_base - hpx:y_base, x:x + wpx, :3] = sp
                atlas[y_base - hpx:y_base, x:x + wpx, 3] = 1
                books.append([x, wpx, hpx, round(b["d"], 3), b["kind"]] + [round(c / 255, 3) for c in b["color"]])
                x += wpx + (1 if rng.random() < 0.3 else 0)
            if done:
                break
        rows.append({"y": y_base, "max_h": max(bk[2] for bk in books), "books": books})
    # bleed book colour into the transparent texels above each book so mips don't fringe dark
    rgb = atlas[..., :3]; alpha = atlas[..., 3]
    for r in rows:
        for (x, w_, h_, *_rest) in r["books"]:
            top = r["y"] - h_
            y0 = r["y"] - ROW_H
            if top > y0:
                rgb[y0:top, x:x + w_] = rgb[top:top + 1, x:x + w_]
    img = Image.fromarray((np.clip(atlas, 0, 1) * 255 + 0.5).astype(np.uint8))
    img.save(os.path.join(HERE, "spines.png"))
    meta = {"width": W, "height": H, "row_h": ROW_H, "px_per_m": PX_PER_M, "rows": rows,
            "note": "books: [x_px, w_px, h_px, depth_m, kind, r, g, b]; y = strip bottom px (exclusive)"}
    with open(os.path.join(HERE, "spines.json"), "w") as f:
        json.dump(meta, f, separators=(",", ":"))
    # Godot sometimes marks a re-generated 4096^2 atlas valid=false on re-import; a fresh .import
    # (no uid/valid lines) makes the next `wander check` import it cleanly.
    with open(os.path.join(HERE, "spines.png.import"), "w") as f:
        f.write('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=2\n'
                'compress/high_quality=false\nmipmaps/generate=true\nmipmaps/limit=-1\n'
                'process/fix_alpha_border=false\ndetect_3d/compress_to=0\n')
    print("rows", len(rows), "books", sum(len(r["books"]) for r in rows))


if __name__ == "__main__":
    main()
