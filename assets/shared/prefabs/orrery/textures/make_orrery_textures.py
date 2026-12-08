#!/usr/bin/env python3
"""Engraving and emission masks for the Orrery kit (docs/recipes/orrery.md). White = engraved / lit.

    python3 assets/shared/prefabs/orrery/textures/make_orrery_textures.py

engrave_atlas.png  2048 x 2048: 12 rows, one per 30 degrees of a ring (brass.gdshader engrave_mode 1):
                   degree ticks from both edges (1, 5, 10), double rules, the sign's glyph and Latin name,
                   degree numbers. Rows tile end to end, so a ring reads as one continuous scale.
hub_rose.png       2048 x 2048: the hub deck's engraved floor disc (engrave_mode 2): 360 ticks, twelve
                   sectors with glyphs, an eight-point star, tide hours round the inner ring.
sun_emit.png       2048 x 1024 equirectangular: pierced star holes and thin rays for the sun's core.
Fonts: Noto Serif / Noto Sans Symbols (SIL OFL), rendered into the images.
"""
import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
SERIF = "/usr/share/fonts/noto/NotoSerif-Regular.ttf"
SERIF_B = "/usr/share/fonts/noto/NotoSerif-Bold.ttf"
SYMB = "/usr/share/fonts/noto/NotoSansSymbols-Regular.ttf"
SIGNS = ["ARIES", "TAVRVS", "GEMINI", "CANCER", "LEO", "VIRGO", "LIBRA", "SCORPIVS",
         "SAGITTARIVS", "CAPRICORNVS", "AQVARIVS", "PISCES"]
GLYPHS = [chr(0x2648 + i) for i in range(12)]


def atlas():
    W, H = 2048, 2048
    rh = H / 12
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    f_name = ImageFont.truetype(SERIF_B, 44)
    f_num = ImageFont.truetype(SERIF, 26)
    f_gl = ImageFont.truetype(SYMB, 92)
    for row in range(12):
        y0 = row * rh
        y1 = y0 + rh
        # double rules at both edges
        for yy in (y0 + 6, y0 + 13, y1 - 7, y1 - 14):
            d.line([(0, yy), (W, yy)], fill=255, width=3)
        # ticks: 1 degree = W/30 px
        for k in range(30 * 4):            # quarter degrees as tiny ticks
            x = k * W / 120.0
            if k % 4 == 0:
                deg = k // 4
                L = 30 if deg % 10 == 0 else (22 if deg % 5 == 0 else 13)
                wd = 4 if deg % 5 == 0 else 3
            else:
                L, wd = 6, 2
            d.line([(x, y0 + 14), (x, y0 + 14 + L)], fill=255, width=wd)
            d.line([(x, y1 - 14), (x, y1 - 14 - L)], fill=255, width=wd)
        for deg in (10, 20):
            x = deg * W / 30.0
            t = str(deg)
            tw = d.textlength(t, font=f_num)
            d.text((x - tw / 2, y0 + 48), t, font=f_num, fill=255)
        # sign boundary: a heavy bar
        d.line([(1, y0 + 14), (1, y1 - 14)], fill=255, width=5)
        # glyph and name in the middle band
        cy = (y0 + y1) / 2
        g = GLYPHS[row]
        gw = d.textlength(g, font=f_gl)
        d.text((W * 0.5 - gw / 2, cy - 84), g, font=f_gl, fill=255)
        name = " ".join(SIGNS[row])
        nw = d.textlength(name, font=f_name)
        for side in (-1, 1):
            cx = W * 0.5 + side * W * 0.27
            d.text((cx - nw / 2, cy - 28), name, font=f_name, fill=255)
        # little star ornaments between
        for cx in (W * 0.115, W * 0.385, W * 0.615, W * 0.885):
            for a in range(8):
                ang = a * math.pi / 4
                rr = 16 if a % 2 == 0 else 8
                d.line([(cx, cy), (cx + rr * math.cos(ang), cy + rr * math.sin(ang))], fill=255, width=3)
    img = img.filter(ImageFilter.GaussianBlur(0.6))
    img.save(HERE / "engrave_atlas.png")


def rose():
    S = 2048
    c = S / 2
    img = Image.new("L", (S, S), 0)
    d = ImageDraw.Draw(img)

    def circ(r, w=4):
        d.ellipse([c - r, c - r, c + r, c + r], outline=255, width=w)

    for r in (1010, 1000, 930, 920, 760, 750, 560, 330, 320):
        circ(r, 5 if r in (1000, 920, 750) else 3)
    for k in range(360 * 2):
        a = math.radians(k / 2)
        L = 70 if k % 20 == 0 else (45 if k % 10 == 0 else (28 if k % 2 == 0 else 14))
        r0 = 1000
        d.line([(c + r0 * math.cos(a), c + r0 * math.sin(a)), (c + (r0 - L) * math.cos(a), c + (r0 - L) * math.sin(a))],
               fill=255, width=3 if k % 2 == 0 else 2)
    f_gl = ImageFont.truetype(SYMB, 110)
    f_t = ImageFont.truetype(SERIF_B, 40)
    for i in range(12):
        a = math.radians(i * 30)
        d.line([(c + 750 * math.cos(a), c + 750 * math.sin(a)), (c + 920 * math.cos(a), c + 920 * math.sin(a))], fill=255, width=5)
        am = math.radians(i * 30 + 15)
        g = GLYPHS[i]
        gw = d.textlength(g, font=f_gl)
        d.text((c + 835 * math.cos(am) - gw / 2, c + 835 * math.sin(am) - 75), g, font=f_gl, fill=255)
    # tide hours: I..XII round the inner ring
    rom = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for i in range(12):
        a = math.radians(i * 30 - 90)
        t = rom[i]
        tw = d.textlength(t, font=f_t)
        d.text((c + 655 * math.cos(a) - tw / 2, c + 655 * math.sin(a) - 26), t, font=f_t, fill=255)
        d.line([(c + 560 * math.cos(a), c + 560 * math.sin(a)), (c + 600 * math.cos(a), c + 600 * math.sin(a))], fill=255, width=4)
    # eight-point star
    for i in range(8):
        a = math.radians(i * 45)
        L = 540 if i % 2 == 0 else 380
        a0, a1 = a - math.radians(9 if i % 2 == 0 else 12), a + math.radians(9 if i % 2 == 0 else 12)
        pts = [(c + 330 * math.cos(a0), c + 330 * math.sin(a0)), (c + L * math.cos(a), c + L * math.sin(a)),
               (c + 330 * math.cos(a1), c + 330 * math.sin(a1))]
        d.line(pts, fill=255, width=4)
        d.line([(c + 330 * math.cos(a), c + 330 * math.sin(a)), (c + L * math.cos(a), c + L * math.sin(a))], fill=255, width=2)
    # wavy tide line in the centre disc
    for band in (-60, 0, 60):
        pts = [(c - 300 + x, c + band + 22 * math.sin(x / 40.0)) for x in range(0, 601, 6)
               if (x - 300) ** 2 + (band + 22) ** 2 < 300 ** 2]
        if len(pts) > 1:
            d.line(pts, fill=255, width=4)
    img = img.filter(ImageFilter.GaussianBlur(0.7))
    img.save(HERE / "hub_rose.png")


def sun():
    W, H = 2048, 1024
    img = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(img)
    rnd = random.Random(7)
    # pierced holes: area-uniform on the sphere (more columns near the poles are stretched; compensate)
    for _ in range(1400):
        u = rnd.random()
        v = math.acos(1 - 2 * rnd.random()) / math.pi
        x, y = u * W, v * H
        stretch = 1.0 / max(0.15, math.sin(v * math.pi))
        r = rnd.choice([2, 2, 3, 3, 4, 6])
        d.ellipse([x - r * stretch, y - r, x + r * stretch, y + r], fill=255)
    # bands of rays round the equator: slots
    for k in range(72):
        x = k * W / 72
        d.rectangle([x - 4, H * 0.44, x + 4, H * 0.56], fill=255)
    for k in range(36):
        x = (k + 0.5) * W / 36
        d.rectangle([x - 3, H * 0.30, x + 3, H * 0.38], fill=230)
        d.rectangle([x - 3, H * 0.62, x + 3, H * 0.70], fill=230)
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    img.save(HERE / "sun_emit.png")


if __name__ == "__main__":
    atlas()
    rose()
    sun()
    print("wrote", ", ".join(p.name for p in sorted(HERE.glob("*.png"))))
