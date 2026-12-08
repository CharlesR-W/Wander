#!/usr/bin/env python3
"""Side-by-side contact sheet of several versions of a level, each column a sheet.png with a header.

  tools/quick/compare.py <out.png> "<label>|<sheet.png>|<caption>" ...

Columns are scaled to the same width; the caption (cost, time, score) goes under the label.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

W, HEAD = 900, 120
FONT = "/usr/share/fonts/TTF/DejaVuSans.ttf"


def font(size):
    for f in (FONT, "/usr/share/fonts/noto/NotoSans-Regular.ttf", "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf"):
        try:
            return ImageFont.truetype(f, size)
        except OSError:
            pass
    return ImageFont.load_default()


cols = []
for arg in sys.argv[2:]:
    label, path, cap = (arg.split("|") + ["", ""])[:3]
    im = Image.open(path).convert("RGB")
    im = im.resize((W, round(im.height * W / im.width)), Image.LANCZOS)
    cols.append((label, cap, im))
H = HEAD + max(im.height for _, _, im in cols)
out = Image.new("RGB", (W * len(cols) + 12 * (len(cols) - 1), H), (18, 18, 22))
d = ImageDraw.Draw(out)
for i, (label, cap, im) in enumerate(cols):
    x = i * (W + 12)
    d.text((x + 10, 8), label, fill=(240, 240, 240), font=font(30))
    for j, line in enumerate(cap.split(";")):
        d.text((x + 10, 46 + j * 22), line.strip(), fill=(190, 190, 200), font=font(19))
    out.paste(im, (x, HEAD))
out.save(sys.argv[1], optimize=True)
print(sys.argv[1], out.size)
