"""Chart drawing: paper, line layers, contours, rock hachures, washes, printed border and lettering (cairo + numpy)."""
import numpy as np, cairo, math, random
from scipy import ndimage as ndi
from PIL import Image
import contourpy
from ink import Hand, font, spline
from chalk import noise, imp
import ranges
R = ranges.load(); N, L, D = ranges.N, ranges.L, ranges.D
INK = (.13, .12, .13); BROWN = (.38, .25, .16); BLUE = (.16, .33, .52); VIOLET = (.36, .22, .50); RED = (.72, .13, .10); PENCIL = (.25, .25, .28); GREEN = (.20, .36, .27)

def paper(w, h, seed, tone=(.925, .890, .800), age=1.0):
    n = noise(h, w, 900, seed, 4); f = noise(h, w, 3.5, seed + 1, 2); g = noise(h, w, 160, seed + 2, 3)
    d = np.minimum.reduce([np.arange(w)[None].repeat(h, 0), np.arange(w)[::-1][None].repeat(h, 0), np.arange(h)[:, None].repeat(w, 1), np.arange(h)[::-1][:, None].repeat(w, 1)]).astype(np.float32)
    e = np.exp(-d / (w * .018)) * (.4 + .6 * g)
    k = 1 - age * (.055 * n + .03 * f + .07 * e); return np.asarray(tone, np.float32) * np.stack([k, k ** 1.25, k ** 1.9], -1)

def window(a, x0, y0, wkm, hkm, pw, ph, sig=0.0):
    """resample the periodic tile: window origin (km), size (km), output px"""
    if sig: a = ndi.gaussian_filter(a, sig, mode="wrap")
    yy, xx = np.meshgrid((y0 + (np.arange(ph) + .5) / ph * hkm) * 1000 / D, (x0 + (np.arange(pw) + .5) / pw * wkm) * 1000 / D, indexing="ij")
    return ndi.map_coordinates(a, [yy, xx], order=3, mode="grid-wrap").astype(np.float32)

class Sheet:
    def __init__(s, w=2560, h=1820, seed=1, tone=(.925, .890, .800), age=1.0):
        s.w, s.h = w, h; s.im = paper(w, h, seed, tone, age); s.r = random.Random(seed); s.seed = seed; s.new()
    def new(s):
        s.s = cairo.ImageSurface(cairo.FORMAT_ARGB32, s.w, s.h); s.c = cairo.Context(s.s); s.c.set_line_join(cairo.LINE_JOIN_ROUND); s.c.set_line_cap(cairo.LINE_CAP_ROUND)
    def flush(s, soft=0.0, grain=0.0):
        """lay the current ink on the paper"""
        a = np.ndarray((s.h, s.w, 4), np.uint8, s.s.get_data()).astype(np.float32) / 255; s.s.flush()
        rgb = a[..., 2::-1]; al = a[..., 3:]
        if grain: k = 1 - grain * noise(s.h, s.w, 2.6, s.seed + 77, 1)[..., None]; rgb = rgb * k; al = al * k
        if soft: rgb = ndi.gaussian_filter(rgb, (soft, soft, 0)); al = ndi.gaussian_filter(al, (soft, soft, 0))
        m = s.im * .25 + .75   # ink over paper keeps a little of its tooth
        s.im = s.im * (1 - al) + rgb * m; s.new()
    def wash(s, mask, col, k=1.0, x=0, y=0):
        """transparent watercolour: mask 0..1 multiplies the paper toward col"""
        h, w = mask.shape; t = np.clip(mask * k, 0, 1)[..., None]; s.im[y:y + h, x:x + w] *= 1 - t * (1 - np.asarray(col, np.float32))
    def text(s, x, y, t, size, f="serif", col=INK, a=.92, **k): return font(f).draw(s.c, x, y, t, size, (*col, a), rng=s.r, **k)
    def hand(s, col=PENCIL, a=.9, face="hand", pen=.05, halo=False):
        h = Hand(s.c, s.r, face, pen, 1.0, (*col, a)); h.halo = (.905, .87, .785, .8) if halo else None; return h
    def line(s, pts, w, col=INK, a=.9, dash=None, close=False):
        c = s.c; c.set_source_rgba(*col, a); c.set_line_width(w); c.set_dash(dash or []); c.new_path(); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
        if close: c.close_path()
        c.stroke(); c.set_dash([])
    def rect(s, x, y, w, h, lw, col=INK, a=.9): s.line([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], lw, col, a, close=True)
    def curve(s, pts, w, col, a=.9, dash=None):
        c = s.c; c.set_source_rgba(*col, a); c.set_line_width(w); c.set_dash(dash or []); c.new_path(); spline(c, pts); c.stroke(); c.set_dash([])
    def contours(s, Z, ox, oy, step, index=5, w=(1.0, 2.2), col=BROWN, mask=None, col2=BLUE, a=.85, lo=None, hi=None, label=None, lab_f="sans", dash=None):
        """Z at sheet resolution (may be 1/q of it). Where mask is true the line is drawn in col2. Every index-th line is heavy, some labelled."""
        q = label_q = 1
        lo = math.ceil((Z.min() if lo is None else lo) / step); hi = math.floor((Z.max() if hi is None else hi) / step); g = contourpy.contour_generator(z=Z[::2, ::2], name="serial"); labs = []
        for n in range(lo, hi + 1):
            heavy = n % index == 0
            for ln in g.lines(n * step):
                if len(ln) < 14: continue
                p = ln * 2; p = np.stack([ndi.uniform_filter1d(p[:, 0], 3, mode="nearest"), ndi.uniform_filter1d(p[:, 1], 3, mode="nearest")], 1)
                m = np.zeros(len(p), bool) if mask is None else mask[np.clip(p[:, 1].astype(int), 0, Z.shape[0] - 1), np.clip(p[:, 0].astype(int), 0, Z.shape[1] - 1)]
                c = s.c; cut = np.flatnonzero(np.diff(m)) + 1; st = [0, *cut, len(p)]
                c.set_line_width(w[1] if heavy else w[0]); c.set_dash(dash or [])
                for i, j in zip(st, st[1:]):
                    c.set_source_rgba(*(col2 if m[i] else col), a if heavy else a * .8); q = p[i:min(j + 1, len(p))]
                    if len(q) < 2: continue
                    c.new_path(); c.move_to(ox + q[0, 0], oy + q[0, 1]); [c.line_to(ox + u, oy + v) for u, v in q[1:]]; c.stroke()
                if heavy and label and len(p) > 160: labs.append((n * step, p))
        s.c.set_dash([])
        for v, p in labs:   # figures set into the line, foot downhill
            k = s.r.randrange(40, len(p) - 40); t = p[k + 6] - p[k - 6]; an = math.degrees(math.atan2(t[1], t[0])); x, y = p[k]
            if not (30 < x < Z.shape[1] - 30 and 30 < y < Z.shape[0] - 30): continue
            if an > 90: an -= 180
            if an < -90: an += 180
            yield_ = (ox + x - math.sin(math.radians(an)) * -label * .32, oy + y + math.cos(math.radians(an)) * label * .32)
            s.text(*yield_, label_fmt(v), label, lab_f, col, .95, align="c", angle=an, halo=(label * .34, (.905, .87, .78, 1)))
    def rock(s, Z, mpp, ox, oy, steep=.78, n=26000, col=INK, a=.62, ln=(5, 13), light=(-.6, -.6), mask=None):
        """Swiss-style rock drawing: strokes down the fall line, heavier on the side away from the light"""
        gy, gx = np.gradient(ndi.gaussian_filter(Z, 2.0), mpp); sl = np.hypot(gx, gy); r = np.random.default_rng(s.seed + 3); h, w = Z.shape
        xs, ys = r.random(n) * (w - 2), r.random(n) * (h - 2); i, j = ys.astype(int), xs.astype(int); k = sl[i, j]; sel = k > steep * (.85 + .3 * r.random(n))
        if mask is not None: sel &= ~mask[i, j]
        c = s.c
        for x, y, u, v, k in zip(xs[sel], ys[sel], gx[i, j][sel], gy[i, j][sel], k[sel]):
            u, v = -u / k, -v / k; sh = .5 + .5 * (u * -light[0] + v * -light[1]) / .85; q = ln[0] + (ln[1] - ln[0]) * s.r.random(); c.set_source_rgba(*col, a * (.25 + .75 * sh)); c.set_line_width(.7 + 1.3 * sh)
            b = s.r.gauss(0, .18); c.new_path(); c.move_to(ox + x, oy + y); c.curve_to(ox + x + u * q * .4, oy + y + v * q * .4, ox + x + (u - v * b) * q * .7, oy + y + (v + u * b) * q * .7, ox + x + (u - v * b) * q, oy + y + (v + u * b) * q); c.stroke()
    def border(s, x, y, w, h, nx=15, ny=10, e0=412, n0=88):
        s.rect(x, y, w, h, 2.2); o = 26; s.rect(x - o, y - o, w + 2 * o, h + 2 * o, 1.4); s.rect(x - o - 8, y - o - 8, w + 2 * o + 16, h + 2 * o + 16, 4.5)
        for i in range(nx):   # black and white graduation
            for yy in (y - o, y + h): (s.c.set_source_rgba(*INK, .9), s.c.rectangle(x + w * i / nx, yy + 9 if i % 2 else yy + 17, w / nx, 8), s.c.fill()) if i % 2 == 0 else None
        for i in range(ny):
            for xx in (x - o, x + w): (s.c.set_source_rgba(*INK, .9), s.c.rectangle(xx + 17 if xx < x else xx + 1, y + h * i / ny, 8, h / ny), s.c.fill()) if i % 2 == 0 else None
        for i in range(nx + 1): s.text(x + w * i / nx, y - o - 18, f"{e0 + i}", 21, "serif", align="c"); s.text(x + w * i / nx, y + h + o + 32, f"{e0 + i}", 21, "serif", align="c")
        for i in range(ny + 1): s.text(x - o - 17, y + h * i / ny + 7, f"{n0 + ny - i}", 21, "serif", align="r"); s.text(x + w + o + 17, y + h * i / ny + 7, f"{n0 + ny - i}", 21, "serif")
    def grid(s, x, y, w, h, nx=15, ny=10, a=.28):
        for i in range(1, nx): s.line([(x + w * i / nx, y), (x + w * i / nx, y + h)], 1, INK, a)
        for i in range(1, ny): s.line([(x, y + h * i / ny), (x + w, y + h * i / ny)], 1, INK, a)
    def scale(s, x, y, px, km, unit="kilometres"):
        for i in range(km):
            s.c.rectangle(x + px * i, y, px, 9); s.c.set_source_rgba(*INK, .9); s.c.set_line_width(1.3); (s.c.fill if i % 2 == 0 else s.c.stroke)()
        for i in range(km + 1): s.text(x + px * i, y - 8, str(i), 19, align="c")
        s.text(x + px * km + 16, y + 10, unit, 21, "ital")
    def label(s, x, y, t, size, col=INK, f="ital", halo=True, **k): s.text(x, y, t, size, f, col, .96, halo=(size * .30, (.905, .87, .785, .92)) if halo else None, **k)
    def peak(s, x, y, t, hgt, size=27, col=INK, dx=13, dy=-10, align="l"):
        c = s.c; c.set_source_rgba(*col, .95); c.new_path(); c.move_to(x, y - 8); c.line_to(x + 7, y + 5); c.line_to(x - 7, y + 5); c.close_path(); c.fill()
        s.label(x + dx, y + dy, t, size, col, "serifb", align=align)
        if hgt: s.label(x + dx, y + dy + size * .82, str(int(round(hgt))), size * .8, col, "serif", align=align)
    def stain(s, x, y, r, k=.16, seed=0):
        """a ring left by a mug"""
        q = int(r * 1.3); yy, xx = np.mgrid[-q:q, -q:q].astype(np.float32); d = np.hypot(xx, yy) / r; an = np.arctan2(yy, xx); g = noise(2 * q, 2 * q, r * .5, 40 + seed)
        m = np.exp(-((d - 1) / .025) ** 2) * (.35 + .65 * g) + .5 * np.exp(-((d - .96) / .05) ** 2) * g + .10 * (d < .97) * g; m *= np.clip(.7 + .6 * np.cos(an - 1.1 - seed), 0, 1)
        y0, x0 = max(0, y - q), max(0, x - q); y1, x1 = min(s.h, y + q), min(s.w, x + q); s.wash(m[y0 - y + q:y1 - y + q, x0 - x + q:x1 - x + q] * k * 3, (.62, .42, .22), 1, x0, y0)
    def creases(s, xs=(), ys=(), k=.10):
        for v in xs: d = np.abs(np.arange(s.w) - v); s.im *= (1 - k * np.exp(-(d / 2.5) ** 2) - k * .3 * np.exp(-(d / 30.) ** 2))[None, :, None]
        for v in ys: d = np.abs(np.arange(s.h) - v); s.im *= (1 - k * np.exp(-(d / 2.5) ** 2) - k * .3 * np.exp(-(d / 30.) ** 2))[:, None, None]
    def save(s, path):
        Image.fromarray((np.clip(s.im, 0, 1) * 255 + .5).astype(np.uint8)).save(path, quality=93, subsampling=0); imp(path)
def label_fmt(v): return f"{v:.0f}" if v >= 0 else f"−{-v:.0f}"
def shade(Z, mpp, z=1.6):
    gy, gx = np.gradient(Z, mpp); n = np.sqrt(1 + z * z * (gx * gx + gy * gy)); return np.clip((.62 * z * gx + .62 * z * gy + .48) / n, 0, 1)   # light from the north-west; 1 = lit
