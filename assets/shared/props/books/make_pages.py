#!/usr/bin/env python3
"""Paper textures for loose books (core/kit/book_prop.gd):
  page_edge.png    the stacked page edges (fore-edge / head / tail), lines run along U
  page_spread.png  an open two-page spread of a maths book: illegible text lines, a few display
                   equations and a figure. Left page = left half, right page = right half.
Run: python3 assets/shared/props/books/make_pages.py
"""
import os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(3)

# ---- page edges: fine horizontal lines, cream, slight darkening (dust) at the borders
W, H = 256, 128
a = np.ones((H, W, 3), np.float32) * np.array([0.88, 0.85, 0.78], np.float32)
lines = np.random.default_rng(1).normal(0, 0.035, (H, 1, 1)).astype(np.float32)
a *= 1 + lines
a *= 1 + np.random.default_rng(2).normal(0, 0.01, (H, W, 1)).astype(np.float32)
Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(HERE, "page_edge.png"))

# ---- spread
SW, SH = 2048, 1536
paper = (236, 231, 218)
img = Image.new("RGB", (SW, SH), paper)
d = ImageDraw.Draw(img)
ink = (52, 50, 48)


FONT = "/usr/share/fonts/liberation/LiberationSerif-Regular.ttf"
FONT_I = "/usr/share/fonts/liberation/LiberationSerif-Italic.ttf"
f_body = ImageFont.truetype(FONT, 25)
f_head = ImageFont.truetype(FONT_I, 21)
f_eq = ImageFont.truetype(FONT_I, 30)
f_eqr = ImageFont.truetype(FONT, 30)
LET = "eeeeeeeettttttaaaaaooooiiiinnnnssssrrrrhhhllldddcccuummfpgwybvkxjqz"


def word():
    return "".join(rng.choice(LET) for _ in range(rng.choice([1, 2, 2, 3, 3, 4, 4, 5, 6, 7, 8, 9])))


def text_line(x0, x1, y, h=9, font=None):
    """Pseudo-words in a book face, justified between x0 and x1 (illegible nonsense)."""
    font = font or f_body
    words = []
    while True:
        w = word()
        if rng.random() < 0.06:
            w = w.capitalize()
        if rng.random() < 0.05:
            w += rng.choice([",", ".", ";"])
        if rng.random() < 0.04:
            w = rng.choice("xynfgkpt") + rng.choice(["", "", "\u2032", "\u2080", "\u00b2"])
        trial = words + [w]
        if d.textlength(" ".join(trial), font=font) > x1 - x0:
            break
        words = trial
    if not words:
        return
    total = sum(d.textlength(w, font=font) for w in words)
    gap = (x1 - x0 - total) / max(1, len(words) - 1)
    x = x0
    for w in words:
        d.text((x, y - 12), w, font=font, fill=ink)
        x += d.textlength(w, font=font) + gap


EQS = ["\u222b f(x) e\u207b\u2071\u02e3\u1d57 dx  =  \u2211 a\u2099 t\u207f",
       "\u2016 T u \u2016  \u2264  C \u2016 u \u2016\u2081,\u209a",
       "\u2202\u209c u  =  \u0394 u + f(u)",
       "H\u207f(X; \u2124)  \u2245  \u2295 H\u1d56(X) \u2297 H\u1d60",
       "\u03b6(s)  =  \u220f (1 \u2212 p\u207b\u02e2)\u207b\u00b9",
       "\u03bb\u2081 \u2264  \u222b |\u2207\u03c6|\u00b2 / \u222b \u03c6\u00b2"]


def equation(cx, y):
    s = rng.choice(EQS)
    w = d.textlength(s, font=f_eq)
    d.text((cx - w / 2, y - 16), s, font=f_eq, fill=ink)
    d.text((cx + w / 2 + 120, y - 16), "(%d.%d)" % (rng.randint(1, 9), rng.randint(1, 30)), font=f_eqr, fill=ink)


def figure(cx, cy, r):
    d.line([cx - r - 40, cy + r // 2, cx + r + 40, cy + r // 2], fill=ink, width=3)
    d.line([cx - r // 2, cy - r - 30, cx - r // 2, cy + r + 30], fill=ink, width=3)
    d.ellipse([cx - r, cy - r * 0.6, cx + r, cy + r * 0.6], outline=ink, width=3)
    pts = [(cx - r + i * 2 * r / 40, cy + np.sin(i / 40 * 6.28) * r * 0.5) for i in range(41)]
    d.line(pts, fill=ink, width=3)


for page in (0, 1):
    px0 = page * SW // 2
    m_in, m_out, m_top = 110, 150, 150
    x0 = px0 + (m_out if page == 0 else m_in)
    x1 = px0 + SW // 2 - (m_in if page == 0 else m_out)
    y = m_top
    # running head
    head = "%s %s" % (word().upper(), word().upper())
    d.text(((x0 + x1) / 2 - d.textlength(head, font=f_head) / 2, y - 80), head, font=f_head, fill=ink)
    while y < SH - 170:
        r = rng.random()
        if r < 0.1 and y < SH - 400:
            y += 30
            equation((x0 + x1) // 2, y + 20)
            y += 80
        elif r < 0.13 and y < SH - 600 and page == 1:
            y += 30
            figure((x0 + x1) // 2, y + 170, 150)
            y += 380
        else:
            n = rng.randint(3, 9)
            for i in range(n):
                end = x1 if i < n - 1 else x0 + int((x1 - x0) * rng.uniform(0.3, 0.9))
                start = x0 + (28 if i == 0 else 0)
                text_line(start, end, y)
                y += 34
                if y >= SH - 170:
                    break
            y += 14
    # folio
    d.text(((x0 + x1) // 2 - 12, SH - 120), str(rng.randint(40, 300)), font=f_body, fill=ink)

img = img.filter(ImageFilter.GaussianBlur(0.5))
a = np.asarray(img).astype(np.float32) / 255
# gutter shadow and soft page curvature shading, slight paper grain
x = np.linspace(-1, 1, SW, dtype=np.float32)
g = 1 - 0.35 * np.exp(-((x) / 0.05) ** 2) - 0.05 * np.exp(-((np.abs(x) - 1) / 0.08) ** 2)
a *= g[None, :, None]
a *= 1 + np.random.default_rng(4).normal(0, 0.012, (SH, SW, 1)).astype(np.float32)
Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).save(os.path.join(HERE, "page_spread.png"))
print("ok")

# ---- cover detail: neutral cloth with a blind-stamped border and a small title panel; it is
# multiplied by each book's own colour (BookProp), so one image serves every loose book.
CW, CH = 512, 768
g = np.random.default_rng(5)
c = np.ones((CH, CW), np.float32) * 0.92
yy, xx = np.mgrid[0:CH, 0:CW]
c *= 1 + 0.035 * np.sin(xx * 2.2) * np.sin(yy * 2.2) + g.normal(0, 0.03, (CH, CW)).astype(np.float32)
for inset, wdt in ((0.07, 3), (0.085, 2)):
    x0, y0, x1, y1 = int(CW * inset), int(CH * inset * 0.8), int(CW * (1 - inset)), int(CH * (1 - inset * 0.8))
    for (a0, a1, b0, b1) in ((y0, y0 + wdt, x0, x1), (y1 - wdt, y1, x0, x1), (y0, y1, x0, x0 + wdt), (y0, y1, x1 - wdt, x1)):
        c[a0:a1, b0:b1] *= 0.72
c[int(CH * 0.2):int(CH * 0.2) + 46, int(CW * 0.3):int(CW * 0.7)] *= 0.8   # title panel
c[int(CH * 0.2) + 6:int(CH * 0.2) + 40, int(CW * 0.33):int(CW * 0.67)] *= 1.12
# worn edges
edge = np.minimum(np.minimum(xx, CW - 1 - xx), np.minimum(yy, CH - 1 - yy)).astype(np.float32)
c *= 0.85 + 0.15 * np.clip(edge / 10, 0, 1)
c = np.clip(c, 0, 1)
Image.fromarray((c * 255).astype(np.uint8), "L").convert("RGB").save(os.path.join(HERE, "cover_detail.png"))
print("cover ok")
