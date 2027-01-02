"""Lettering, handwriting and hand-set mathematics as vector paths on a cairo surface.

Font: shaped text from a .ttf (harfbuzz, so Caveat's alternates vary the hand). `hand()` adds per-letter wobble.
math(): a small TeX-like layout (\\frac{}{} \\sqrt{} ^{} _{} \\vec{} \\hat{} greek and operators) in the SAME hand:
letters are Caveat, symbols are single pen strokes drawn with the same pen width.
"""
import math, os, random, re
import cairo, uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from fontTools.pens.recordingPen import DecomposingRecordingPen

FD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../../../assets/shared/fonts/")

class Font:
    def __init__(self, file, **axes):
        import io
        f = TTFont(FD + file)
        if axes and "fvar" in f: f = instantiateVariableFont(f, axes)
        b = io.BytesIO(); f.save(b); self.tt = TTFont(io.BytesIO(b.getvalue()))
        self.gs = self.tt.getGlyphSet(); self.order = self.tt.getGlyphOrder()
        self.hb = hb.Font(hb.Face(b.getvalue())); self.upm = self.tt["head"].unitsPerEm; self.cache = {}; self.shape_cache = {}
    def glyph(self, name):
        if name not in self.cache:
            p = DecomposingRecordingPen(self.gs); self.gs[name].draw(p); self.cache[name] = p.value
        return self.cache[name]
    def shape(self, s):
        if not s: return []
        if s not in self.shape_cache:
            b = hb.Buffer(); b.add_str(s); b.guess_segment_properties(); hb.shape(self.hb, b)
            self.shape_cache[s] = [(self.order[i.codepoint], p.x_advance / self.upm, p.x_offset / self.upm, p.y_offset / self.upm) for i, p in zip(b.glyph_infos, b.glyph_positions)]
        return self.shape_cache[s]
    def width(self, s, size, track=0.0):
        g = self.shape(s); return sum(a for _, a, _, _ in g) * size + track * size * len(g)
    def _path(self, c, name):
        cur = (0, 0)
        for op, a in self.glyph(name):
            if op == "moveTo": c.move_to(*a[0]); cur = a[0]
            elif op == "lineTo": c.line_to(*a[0]); cur = a[0]
            elif op == "curveTo": c.curve_to(*a[0], *a[1], *a[2]); cur = a[2]
            elif op == "qCurveTo":
                pts = list(a)
                if pts[-1] is None:   # closed contour with no on-curve point
                    pts = pts[:-1]; st = ((pts[-1][0] + pts[0][0]) / 2, (pts[-1][1] + pts[0][1]) / 2); c.move_to(*st); cur = st; pts.append(st)
                for i in range(len(pts) - 1):
                    q = pts[i]; e = pts[i + 1] if i == len(pts) - 2 else ((q[0] + pts[i + 1][0]) / 2, (q[1] + pts[i + 1][1]) / 2)
                    c.curve_to(cur[0] + 2 / 3 * (q[0] - cur[0]), cur[1] + 2 / 3 * (q[1] - cur[1]), e[0] + 2 / 3 * (q[0] - e[0]), e[1] + 2 / 3 * (q[1] - e[1]), *e); cur = e
            else: c.close_path()
    def draw(self, c, x, y, s, size, rgba=None, align="l", track=0.0, angle=0.0, jit=0.0, rng=random, halo=None):
        """baseline at (x, y); angle in degrees clockwise on the page"""
        w = self.width(s, size, track)
        c.save(); c.translate(x, y); c.rotate(math.radians(angle))
        if align == "c": c.translate(-w / 2, 0)
        elif align == "r": c.translate(-w, 0)
        if rgba: c.set_source_rgba(*rgba)
        px = 0.0; drift = 0.0
        def put():
            nonlocal px, drift
            for n, a, ox, oy in self.shape(s):
                c.save(); drift = drift * .8 + rng.gauss(0, .012) * jit
                c.translate(px + ox * size, -oy * size + drift * size + rng.gauss(0, .008) * jit * size)
                c.rotate(rng.gauss(0, .03) * jit); k = size / self.upm * (1 + rng.gauss(0, .035) * jit)
                c.scale(k, -k); self._path(c, n); c.restore(); px += (a + track + rng.gauss(0, .006) * jit) * size
        if halo:
            c.new_path(); put(); c.set_source_rgba(*halo[1]); c.set_line_width(halo[0]); c.set_line_join(cairo.LINE_JOIN_ROUND); c.stroke()
            px = 0.0
            if rgba: c.set_source_rgba(*rgba)
        c.new_path(); put(); c.fill(); c.restore()
        return w

_F = {}
def font(k):
    if k not in _F:
        _F[k] = {"hand": lambda: Font("Caveat.ttf", wght=560), "handb": lambda: Font("Caveat.ttf", wght=700), "handl": lambda: Font("Caveat.ttf", wght=400),
                 "serif": lambda: Font("EBGaramond.ttf", wght=500), "serifb": lambda: Font("EBGaramond.ttf", wght=700), "ital": lambda: Font("EBGaramond-Italic.ttf", wght=500),
                 "sans": lambda: Font("IBMPlexSansCondensed-SemiBold.ttf"), "book": lambda: Font("GentiumBookPlus-Regular.ttf")}[k]()
    return _F[k]

# ---------------------------------------------------------------- pen-stroke symbols; unit = x-height, y up
def _ell(cx, cy, rx, ry, a0=60, n=14, sweep=375): return [(cx + rx * math.cos(math.radians(a0 + sweep * i / n)), cy + ry * math.sin(math.radians(a0 + sweep * i / n))) for i in range(n + 1)]
SYM = {  # name: (advance, [strokes]); a stroke starting with "L" is straight-cornered
 "alpha": (1.25, [[(1.05, 1.0), (.8, .4), (.42, 0), (.1, .25), (.1, .75), (.4, 1.0), (.72, .7), (.86, .2), (1.12, .02)]]),
 "beta": (1.05, [[(0, -.8), (.1, .5), (.2, 1.5), (.5, 1.9), (.75, 1.6), (.6, 1.15), (.3, 1.0)], [(.3, 1.02), (.8, .8), (.85, .3), (.5, 0), (.2, .15)]]),
 "gamma": (1.05, [[(0, .8), (.2, 1.0), (.4, .6), (.45, 0), (.35, -.65), (.25, -.8), (.2, -.5), (.5, .3), (.9, 1.05)]]),
 "delta": (.95, [[(.8, 1.7), (.45, 1.85), (.3, 1.5), (.7, .9), (.8, .4), (.5, 0), (.15, .2), (.15, .7), (.5, 1.0)]]),
 "epsilon": (.85, [[(.72, .85), (.4, 1), (.1, .8), (.4, .54), (.05, .25), (.35, 0), (.72, .15)]]),
 "theta": (.95, [[(.42, 1.9), (.12, 1.4), (.05, .7), (.3, 0), (.65, .4), (.76, 1.2), (.62, 1.8), (.38, 1.9)], [(.08, .95), (.74, 1.02)]]),
 "kappa": (.95, [[(.1, 1), (.02, 0)], [(.75, 1), (.1, .5), (.8, 0)]]),
 "lambda": (1.0, [[(.02, 1.75), (.22, 1.8), (.5, .95), (.9, 0)], [(.47, 1.05), (.05, 0)]]),
 "mu": (1.1, [[(.12, 1), (.05, 0), (-.05, -.8)], [(.08, .35), (.3, 0), (.62, .3), (.72, 1)], [(.72, 1), (.72, .2), (.95, .02)]]),
 "pi": (1.15, [[(0, .82), (.15, 1), (1.0, 1.02)], [(.32, 1), (.15, 0)], [(.7, 1), (.66, .3), (.86, 0)]]),
 "rho": (.95, [[(.02, -.8), (.1, .4), (.35, 1), (.72, .8), (.65, .25), (.35, 0), (.1, .25)]]),
 "sigma": (1.1, [[(1.0, 1.02), (.4, 1), (.08, .6), (.2, .05), (.6, .1), (.72, .6), (.45, 1)]]),
 "tau": (.95, [[(0, .85), (.2, 1), (.85, 1)], [(.45, 1), (.36, .2), (.58, 0)]]),
 "phi": (1.05, [[(.35, .95), (.05, .6), (.2, .05), (.65, .1), (.84, .6), (.62, 1), (.42, .8), (.35, 0), (.25, -.8)]]),
 "psi": (1.1, [[(0, 1), (.1, .4), (.45, .1), (.8, .4), (.95, 1)], [(.52, 1.6), (.4, -.7)]]),
 "omega": (1.3, [[(.18, 1), (0, .4), (.2, 0), (.45, .3), (.5, .62)], [(.48, .42), (.7, 0), (1.05, .3), (.92, 1)]]),
 "Omega": (1.45, [[(.05, .02), (.42, .03), (.15, .7), (.3, 1.5), (.72, 1.75), (1.1, 1.4), (1.2, .7), (.9, .03), (1.3, .02)]]),
 "Phi": (1.25, [[(.55, 1.8), (.52, 0)], _ell(.54, .9, .46, .5), [(.34, 1.8), (.76, 1.82)], [(.32, 0), (.74, .02)]]),
 "Delta": (1.4, [["L", (.62, 1.75), (.02, .02), (1.22, 0), (.64, 1.8)]]),
 "nabla": (1.4, [["L", (.02, 1.72), (1.25, 1.75), (.62, 0), (0, 1.76)]]),
 "partial": (.98, [[(.2, 1.5), (.48, 1.85), (.78, 1.3), (.72, .45), (.38, 0), (.08, .3), (.28, .88), (.74, .72)]]),
 "int": (.95, [[(.95, 2.15), (.72, 2.4), (.5, 1.7), (.4, .5), (.25, -.5), (0, -.75), (-.12, -.5)]]),
 "oint": (1.1, [[(1.0, 2.15), (.77, 2.4), (.55, 1.7), (.45, .5), (.3, -.5), (.05, -.75), (-.08, -.5)], _ell(.48, .88, .4, .38)]),
 "sum": (1.5, [["L", (1.2, 1.6), (1.15, 1.85), (.08, 1.82), (.7, .8), (0, -.2), (1.2, -.22), (1.28, .05)]]),
 "infty": (1.6, [[(.72, .6), (.4, .92), (.08, .6), (.38, .25), (.72, .58), (1.08, .92), (1.4, .6), (1.1, .25), (.72, .6)]]),
 "approx": (1.5, [[(.1, .85), (.4, 1.02), (.75, .82), (1.15, .98)], [(.1, .42), (.4, .6), (.75, .4), (1.15, .55)]]),
 "propto": (1.5, [[(1.2, .95), (.85, .75), (.45, .3), (.12, .55), (.42, .9), (.85, .5), (1.2, .25)]]),
 "times": (1.1, [[(.15, .95), (.78, .3)], [(.76, .97), (.14, .3)]]),
 "cdot": (.6, [[(.25, .62), (.3, .58)]]),
 "to": (1.9, [[(.1, .62), (1.55, .64)], ["L", (1.2, .95), (1.58, .64), (1.22, .3)]]),
 "implies": (2.1, [[(.1, .82), (1.5, .84)], [(.1, .42), (1.5, .42)], ["L", (1.3, 1.15), (1.82, .63), (1.3, .1)]]),
 "pm": (1.3, [[(.1, .9), (1.0, .92)], [(.55, 1.4), (.54, .45)], [(.1, .15), (1.0, .17)]]),
 "minus": (1.3, [[(.12, .62), (1.02, .65)]]), "plus": (1.3, [[(.12, .62), (1.05, .64)], [(.6, 1.12), (.57, .15)]]),
 "eq": (1.5, [[(.18, .88), (1.15, .9)], [(.16, .42), (1.17, .45)]]), "neq": (1.5, [[(.18, .88), (1.15, .9)], [(.16, .42), (1.17, .45)], [(.9, 1.3), (.45, 0)]]),
 "geq": (1.3, [["L", (.15, 1.25), (1.0, .8), (.15, .38)], [(.15, .05), (1.0, .07)]]), "leq": (1.3, [["L", (1.0, 1.25), (.15, .8), (1.0, .38)], [(.15, .05), (1.0, .07)]]),
 "ll": (1.6, [["L", (.75, 1.15), (.15, .65), (.75, .18)], ["L", (1.25, 1.15), (.65, .65), (1.25, .18)]]),
 "FT": (1.75, [[(.25, 1.55), (.5, 1.82), (1.1, 1.82), (1.65, 1.95)], [(1.0, 1.85), (.8, .8), (.45, .05), (.05, .05), (.02, .3)], [(.4, .95), (1.25, 1.02)]]),
 "bar": (.45, [[(.2, 1.95), (.18, -.35)]]), "prime": (.4, [[(.3, 2.0), (.12, 1.5)]]), "deg": (.5, [_ell(.22, 1.75, .17, .17)]),
 "sq": (1.2, [["L", (.1, 1.0), (.1, .1), (1.0, .1), (1.0, 1.0), (.1, 1.0)]]), "perp": (1.2, [[(.1, .02), (1.0, 0)], [(.56, 0), (.54, 1.35)]]), "tick": (1.2, [[(.1, .6), (.4, .05), (1.15, 1.7)]]), "qed": (1.2, [["L", (.1, 1.1), (.1, .1), (1.0, .1), (1.0, 1.1), (.1, 1.1)], [(.2, .9), (.9, .2)], [(.2, .5), (.6, .2)], [(.5, .95), (.9, .6)]]),
}

def spline(c, pts):
    c.move_to(*pts[0])
    if len(pts) == 2: c.line_to(*pts[1]); return
    for i in range(len(pts) - 1):
        p0 = pts[max(i - 1, 0)]; p1 = pts[i]; p2 = pts[i + 1]; p3 = pts[min(i + 2, len(pts) - 1)]
        c.curve_to(p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6, p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, *p2)

class Hand:
    """One writer with one implement: pen = stroke width as a fraction of the letter size."""
    def __init__(self, c, rng=None, face="hand", pen=0.062, jit=1.0, rgba=(1, 1, 1, 1)):
        self.c = c; self.r = rng or random.Random(1); self.f = font(face); self.pen = pen; self.j = jit; self.col = rgba; self.xh = .40; self.halo = None
    def text(self, x, y, s, size, **k):
        k.setdefault("halo", self.halo and (size * .2, self.halo)); k.setdefault("rgba", self.col); k.setdefault("jit", self.j); return self.f.draw(self.c, x, y, s, size, rng=self.r, **k)
    def stroke(self, pts, w, closed=False, wob=0.0):
        c = self.c; c.set_source_rgba(*self.col); c.set_line_width(w); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        pts = [(p[0] + self.r.gauss(0, wob), p[1] + self.r.gauss(0, wob)) for p in pts]
        c.new_path(); spline(c, pts + ([pts[0], pts[1]] if closed else [])); c.stroke()
    def line(self, a, b, w, wob=None):
        """a freehand straight line"""
        n = max(3, int(math.dist(a, b) / (w * 22)) + 2); wob = w * .22 if wob is None else wob
        self.stroke([(a[0] + (b[0] - a[0]) * i / (n - 1), a[1] + (b[1] - a[1]) * i / (n - 1)) for i in range(n)], w, wob=wob)
    def poly(self, pts, w, wob=0.0):
        for a, b in zip(pts, pts[1:]): self.line(a, b, w)
    def arrow(self, a, b, w, head=None):
        h = head or w * 5; self.line(a, b, w); t = math.atan2(b[1] - a[1], b[0] - a[0])
        for s in (2.6, -2.6): self.line(b, (b[0] + h * math.cos(t + s), b[1] + h * math.sin(t + s)), w)
    def circle(self, x, y, r, w, ry=None, over=20):
        ry = ry or r; a0 = self.r.uniform(-120, -60)
        self.stroke([(x + r * (1 + self.r.gauss(0, .01)) * math.cos(math.radians(a0 + (360 + over) * i / 16)), y + ry * (1 + self.r.gauss(0, .01)) * math.sin(math.radians(a0 + (360 + over) * i / 16))) for i in range(17)], w)
    def dash(self, pts, w, on, off):
        self.c.save(); self.c.set_dash([on, off]); self.stroke(pts, w); self.c.restore()
    def box(self, x, y, w, h, lw, times=1):
        for k in range(times):
            g = k * lw * 2.6; o = lambda: self.r.gauss(0, lw * .7)
            p = [(x - g + o(), y - g + o()), (x + w + g + o(), y - g + o()), (x + w + g + o(), y + h + g + o()), (x - g + o(), y + h + g + o())]
            for i in range(4): self.line(p[i], p[(i + 1) % 4], lw)
    # ---- math
    def _tok(self, s): return re.findall(r"\\[A-Za-z]+|\\.|[{}^_]|\s+|[A-Za-z0-9.,()\[\]/!?;:'°%]|[-+=−<>|*~]|.", s)
    def _parse(self, t, i, stop=False):
        out = []
        while i < len(t):
            k = t[i]
            if k == "}":
                return out, i + 1
            if k == "{": g, i = self._parse(t, i + 1); out.append(("grp", g)); continue
            if k in "^_" and len(k) == 1:
                g, i = self._arg(t, i + 1); b = out.pop() if out else ("grp", [])
                if b[0] == "ss": b[2 if k == "^" else 3] = g
                else: b = ["ss", b, g if k == "^" else None, g if k == "_" else None]
                out.append(b); continue
            if k in ("\\frac", "\\sqrt", "\\vec", "\\hat", "\\dot", "\\ub", "\\text", "\\over"):
                a, i = self._arg(t, i + 1)
                if k == "\\frac": b, i = self._arg(t, i); out.append(("frac", a, b))
                else: out.append((k[1:], a))
                continue
            out.append(("c", k)); i += 1
        return out, i
    def _arg(self, t, i):
        while t[i].isspace(): i += 1
        if t[i] == "{": return self._parse(t, i + 1)
        if t[i] in ("\\vec", "\\hat", "\\dot"): a, j = self._arg(t, i + 1); return [(t[i][1:], a)], j
        return [("c", t[i])], i + 1
    M = {"=": "eq", "+": "plus", "-": "minus", "−": "minus", "|": "bar", "*": "cdot"}
    def _lay(self, nodes, s, ops, x, y):
        """returns (width, ascent, descent)"""
        x0 = x; A = .45 * s; D = .05 * s; X = self.xh * s
        up = lambda a, d: None
        for n in nodes:
            k = n[0]
            if k == "c":
                ch = n[1]
                if ch.isspace(): x += .16 * s * min(len(ch), 4); continue
                if ch == "\\,": x += .1 * s; continue
                name = self.M.get(ch, ch[1:] if ch[0] == "\\" and len(ch) > 1 else None)
                if name in SYM:
                    if name in ("eq", "approx", "propto", "neq", "implies") and x > x0: x += .09 * s
                    adv, st = SYM[name]; ops.append(("sym", name, x + .03 * s, y, s)); x += (adv + .1) * X
                    ys = [p[1] for q in st for p in q if p != "L"]; A = max(A, max(ys) * X); D = max(D, -min(ys) * X)
                else:
                    if ch[0] == "\\": ch = ch[1:]
                    w = self.f.width(ch, s); ops.append(("txt", ch, x, y, s)); x += w + .012 * s; A = max(A, (.72 if (ch.isupper() or ch.isdigit() or ch in "bdfhklt()[]/") else .42) * s)
                    if ch in "gjpqy(),[]/": D = max(D, .22 * s)
            elif k == "grp": w, a, d = self._lay(n[1], s, ops, x, y); x += w; A = max(A, a); D = max(D, d)
            elif k == "text":
                t = "".join(q[1] for q in n[1]); ops.append(("txt", t, x, y, s)); x += self.f.width(t, s); A = max(A, .7 * s); D = max(D, .2 * s)
            elif k == "ss":
                w, a, d = self._lay([n[1]], s, ops, x, y); big = n[1][0] == "c" and n[1][1] in ("\\int", "\\oint", "\\sum"); x += w + .02 * s; wm = 0; A = max(A, a); D = max(D, d)
                if n[2] is not None: w2, a2, d2 = self._lay(n[2], s * .68, ops, x, y - max(.36 * s, a - .22 * s)); wm = max(wm, w2); A = max(A, max(.36 * s, a - .22 * s) + a2)
                if n[3] is not None: w2, a2, d2 = self._lay(n[3], s * .66, ops, x - (.12 * s if big else 0), y + max(.16 * s, d)); wm = max(wm, w2); D = max(D, max(.16 * s, d) + d2)
                x += wm + .03 * s
            elif k == "frac":
                o1, o2 = [], []; k2 = .88 if s >= self.size0 * .9 else .8
                w1, a1, d1 = self._lay(n[1], s * k2, o1, 0, 0); w2, a2, d2 = self._lay(n[2], s * k2, o2, 0, 0)
                W = max(w1, w2) + .16 * s; ym = y - .24 * s; x += .05 * s
                for o, w, yy in ((o1, w1, ym - d1 - .1 * s), (o2, w2, ym + a2 + .12 * s)):
                    for q in o: ops.append(self._shift(q, x + (W - w) / 2, yy))
                ops.append(("ln", (x, ym), (x + W, ym - .01 * s), s)); x += W + .07 * s
                A = max(A, .24 * s + d1 + a1 + .1 * s); D = max(D, a2 + d2 + .12 * s - .24 * s)
            elif k == "sqrt":
                o = []; w, a, d = self._lay(n[1], s, o, 0, 0); x1 = x + .36 * s
                for q in o: ops.append(self._shift(q, x1, y))
                ops.append(("pl", [(x, y - .22 * s), (x + .09 * s, y - .28 * s), (x + .2 * s, y + d), (x + .32 * s, y - a - .1 * s), (x1 + w + .05 * s, y - a - .12 * s)], s)); x = x1 + w + .1 * s; A = max(A, a + .14 * s); D = max(D, d)
            elif k in ("vec", "hat", "dot", "ub"):
                w, a, d = self._lay(n[1], s, ops, x, y)
                if k == "vec": yy = y - a - .07 * s; ops.append(("pl", [(x + .02 * s, yy), (x + w + .02 * s, yy)], s)); ops.append(("pl", [(x + w - .09 * s, yy - .07 * s), (x + w + .03 * s, yy), (x + w - .08 * s, yy + .06 * s)], s))
                elif k == "hat": yy = y - a - .03 * s; ops.append(("pl", [(x + .04 * s, yy), (x + w / 2, yy - .13 * s), (x + w - .03 * s, yy)], s))
                elif k == "dot": ops.append(("pl", [(x + w / 2, y - a - .09 * s), (x + w / 2 + .012 * s, y - a - .09 * s)], s))
                else: ops.append(("ln", (x, y + .12 * s), (x + w, y + .12 * s), s))
                x += w; A = max(A, a + .18 * s); D = max(D, d)
        return x - x0, A, D
    def _shift(self, q, dx, dy):
        if q[0] in ("sym", "txt"): return (q[0], q[1], q[2] + dx, q[3] + dy, q[4])
        if q[0] == "ln": return ("ln", (q[1][0] + dx, q[1][1] + dy), (q[2][0] + dx, q[2][1] + dy), q[3])
        return ("pl", [(a + dx, b + dy) for a, b in q[1]], q[2])
    def measure(self, s, size): self.size0 = size; return self._lay(self._parse(self._tok(s), 0)[0], size, [], 0, 0)
    def math(self, x, y, s, size, align="l", box=0, pad=.28):
        self.size0 = size; ops = []; w, a, d = self._lay(self._parse(self._tok(s), 0)[0], size, ops, 0, 0)
        if align == "c": x -= w / 2
        elif align == "r": x -= w
        r = self.r; lift = 0.0
        for q in ops:
            lift = lift * .7 + r.gauss(0, .008) * size * self.j
            if q[0] == "txt": self.text(x + q[2], y + q[3] + lift, q[1], q[4])
            elif q[0] == "sym":
                X = self.xh * q[4]; pw = self.pen * (size * .35 + q[4] * .65); sk = r.gauss(0, .05) * self.j; g = 1 + r.gauss(0, .04) * self.j
                for st in SYM[q[1]][1]:
                    straight = st[0] == "L"; p = [(x + q[2] + (px + sk * py) * X * g + r.gauss(0, .025) * X * self.j, y + q[3] + lift - py * X * g + r.gauss(0, .025) * X * self.j) for px, py in (st[1:] if straight else st)]
                    (self.poly if straight else self.stroke)(p, pw)
            elif q[0] == "ln": self.line((x + q[1][0], y + q[1][1] + lift), (x + q[2][0], y + q[2][1] + lift), self.pen * size)
            else: self.poly([(x + px, y + py + lift) for px, py in q[1]], self.pen * q[2])
        if box: self.box(x - pad * size, y - a - pad * size, w + 2 * pad * size, a + d + 2 * pad * size, self.pen * size, box)
        return w, a, d
