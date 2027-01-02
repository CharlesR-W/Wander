"""Framework for the charting props: a mesh with a transform stack, pictures mapped onto quads, small drawing-office
things (pencils, bottles, weights, books), and .tscn output. One .obj per prop, one surface per material.
All props face +Z (the person stands at +Z), origin on the floor; wall pieces have their back on z = 0."""
import json, math, os, sys, random
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); CH = os.path.normpath(HERE + "/.."); ROOT = os.path.normpath(CH + "/../../../..")
sys.path.insert(0, ROOT + "/assets/shared/props/generators")
from meshkit import Mesh
from tscn import Scene
RES = "res://places/armillary/props/charting/"; PAL = "res://places/armillary/materials/"
PRINT = json.load(open(CH + "/tex/print.json")); LAB = json.load(open(CH + "/tex/labels.json"))
NOLOCAL = {"glass_edge", "glass_thick"}
LAMP = "res://places/armillary/parts/lamps/"
# flat or nearly flat colours the palette has no reason to carry: name -> (rgb, roughness, metallic, extra lines)
FLAT = dict(red=((.50, .07, .05), .55, 0, ""), navy=((.05, .08, .20), .5, 0, ""), yellow=((.66, .46, .10), .5, 0, ""), wood=((.62, .46, .29), .8, 0, ""), lead=((.10, .10, .11), .5, .2, ""),
            string_red=((.62, .05, .04), .95, 0, ""), string=((.60, .50, .34), .95, 0, ""), dark=((.05, .045, .04), 1, 0, ""), coffee=((.045, .022, .012), .15, 0, ""), rubber=((.50, .25, .20), .9, 0, ""),
            chalk_w=((.86, .86, .83), 1, 0, ""), chalk_y=((.82, .66, .25), 1, 0, ""), chalk_r=((.72, .28, .24), 1, 0, ""), plaster=((.72, .70, .64), .95, 0, ""),
            ink_violet=((.20, .05, .34), .12, 0, ""), ink_black=((.015, .015, .018), .12, 0, ""), ink_blue=((.03, .13, .36), .12, 0, ""), ink_sepia=((.22, .10, .035), .12, 0, ""), ink_red=((.46, .03, .03), .12, 0, ""), ink_clear=((.16, .19, .18), .10, 0, ""), ink_pink=((.38, .08, .25), .12, 0, ""), ink_moss=((.07, .13, .04), .12, 0, ""),
            glass_bottle=((.78, .80, .76), .06, 0, "transparency = 1\n"), glass_plate=((.75, .88, .85), .10, 0, "transparency = 1\nspecular_mode = 2\nmetallic_specular = 0.3\n"), lens=((.55, .68, .72), .03, 0, "transparency = 1\n"))
ALPHA = dict(glass_bottle=.17, glass_plate=.07, lens=.30)
TEXR = dict(slate=(.85, 0), board=(.85, 0), globe=(.75, 0), copper=(.42, .55), SEEN=(.4, .6), print=(.75, 0), ring=(.5, 0), plates=(.25, 0), photo=(.35, 0))
def material(k):
    if k.startswith("lamp:"): return LAMP + k[5:] + ".tres"
    if k.startswith("tex:"):
        t = k[4:]; f = next(x for x in (t + ".jpg", t + ".png") if os.path.exists(f"{CH}/tex/{x}")); r, m = next((v for q, v in TEXR.items() if t.startswith(q)), (.92, 0)); al = f.endswith("png"); p = f"{CH}/mat/{t}.tres"
        body = f'[gd_resource type="StandardMaterial3D" load_steps=2 format=3]\n\n[ext_resource type="Texture2D" path="{RES}tex/{f}" id="t"]\n\n[resource]\n' + ("transparency = 1\n" if al else "") + f'cull_mode = 2\ntexture_filter = 5\nalbedo_texture = ExtResource("t")\nroughness = {r}\nmetallic = {m}\n' + ("metallic_specular = 0.3\n" if m == 0 and t not in ("plates",) else "")
    elif k in FLAT:
        c, r, m, x = FLAT[k]; p = f"{CH}/mat/{k}.tres"; body = f'[gd_resource type="StandardMaterial3D" format=3]\n\n[resource]\n{x}albedo_color = Color({c[0]}, {c[1]}, {c[2]}, {ALPHA.get(k, 1)})\nroughness = {r}\nmetallic = {m}\n'
    else: return PAL + k + ("" if k in NOLOCAL else "_local") + ".tres"
    os.makedirs(CH + "/mat", exist_ok=True)
    if not os.path.exists(p) or open(p).read() != body: open(p, "w").write(body)
    return f"{RES}mat/{os.path.basename(p)}"
def rot(rx=0, ry=0, rz=0):
    a, b, c = (math.radians(v) for v in (rx, ry, rz)); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); return Y @ X @ Z
class At:
    def __init__(s, p, M, o): s.p, s.v = p, (M, o)
    def __enter__(s): s.p.st.append(s.v)
    def __exit__(s, *a): s.p.st.pop()
class Prop(Mesh):
    def __init__(s, name, seed=1): super().__init__([]); s.name = name; s.st = []; s.col = []; s.inst = []; s.r = random.Random(seed); s.lights = []
    def at(s, o=(0, 0, 0), rx=0, ry=0, rz=0): return At(s, rot(rx, ry, rz), np.array(o, float))
    def w(s, p):
        p = np.array(p, float)
        for M, o in reversed(s.st): p = M @ p + o
        return tuple(float(v) for v in p)
    def _patch(s, mat, P, U, tris, smooth=True):
        if mat not in s.surf: s.surf[mat] = ([], [], [], []); s.order.append(mat)
        super()._patch(mat, [s.w(p) for p in P] if s.st else P, U, tris, smooth)
    # solids -------------------------------------------------------------------------------------------------------
    def b(s, mat, lo, hi, c=.003):
        """chamfered box: the chamfer is what catches a lamp along an edge"""
        lo, hi = np.minimum(lo, hi).astype(float), np.maximum(lo, hi).astype(float); m = (lo + hi) / 2; h = (hi - lo) / 2; c = min(c, h.min() * .6)
        if c < 4e-4: return s.box(mat, tuple(lo), tuple(hi))
        def q(sg, a): return m + np.array([sg[i] * (h[i] - (0 if i == a else c)) for i in range(3)])
        def face(L):
            L = [np.array(v) for v in L]; n = np.cross(L[1] - L[0], L[2] - L[0])
            if n @ (sum(L) / len(L) - m) < 0: L = L[::-1]
            s._patch(mat, [tuple(v) for v in L], [(0, 0)] * len(L), [(0, i, i + 1) for i in range(1, len(L) - 1)], False)
        for a in range(3):
            i, j = [k for k in range(3) if k != a]
            for v in (-1, 1):
                L = []
                for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1)): g = [0] * 3; g[a] = v; g[i] = x; g[j] = y; L.append(q(g, a))
                face(L)
            for x in (-1, 1):
                for y in (-1, 1):
                    L = []
                    for v, f in ((-1, i), (1, i), (1, j), (-1, j)): g = [0] * 3; g[a] = v; g[i] = x; g[j] = y; L.append(q(g, f))
                    face(L)
        for x in (-1, 1):
            for y in (-1, 1):
                for z in (-1, 1): face([q((x, y, z), a) for a in range(3)])
    def plate(s, mat, pts, z0, z1):
        """convex outline in XY, from z0 to z1"""
        n = len(pts); c = np.mean(pts, 0); A = sum(pts[i][0] * pts[(i + 1) % n][1] - pts[(i + 1) % n][0] * pts[i][1] for i in range(n)); pts = pts if A > 0 else pts[::-1]
        s._patch(mat, [(*p, z1) for p in pts], [tuple(p) for p in pts], [(0, i, i + 1) for i in range(1, n - 1)], False); s._patch(mat, [(*p, z0) for p in pts], [tuple(p) for p in pts], [(0, i + 1, i) for i in range(1, n - 1)], False)
        for i in range(n): a, b = pts[i], pts[(i + 1) % n]; s.quad(mat, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)])
    def arc(s, mat, r0, r1, a0, a1, z0, z1, n=24):
        """flat ring segment in XY"""
        A = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]; f = lambda r, a, z: (r * math.cos(a), r * math.sin(a), z)
        for a, b in zip(A, A[1:]): [s.quad(mat, q) for q in ([f(r0, a, z1), f(r1, a, z1), f(r1, b, z1), f(r0, b, z1)], [f(r0, b, z0), f(r1, b, z0), f(r1, a, z0), f(r0, a, z0)], [f(r1, a, z0), f(r1, b, z0), f(r1, b, z1), f(r1, a, z1)], [f(r0, b, z0), f(r0, a, z0), f(r0, a, z1), f(r0, b, z1)])]
    def cyl(s, mat, a, b, r, n=14): s.tube(mat, [tuple(a), tuple(b)], r, n)
    def ball(s, mat, c, r, n=12, sy=1): s.lathe(mat, [(max(1e-4, r * math.cos(t)), r * sy * math.sin(t)) for t in np.linspace(-math.pi / 2, math.pi / 2, max(5, n // 2 + 1))], n, c, cap_top=False)
    def curve(s, mat, pts, r, n=6, m=10):
        """smooth tube through points (Catmull-Rom)"""
        P = [np.array(p, float) for p in pts]; P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]; o = []
        for i in range(1, len(P) - 2):
            for k in range(m): t = k / m; a, b, c, d = P[i - 1:i + 3]; o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
        s.tube(mat, o + [tuple(P[-2])], r, n)
    def sag(s, mat, a, b, d, r=.0013): a, b = np.array(a, float), np.array(b, float); s.tube(mat, [tuple(a + (b - a) * t - np.array([0, 4 * d * t * (1 - t), 0])) for t in np.linspace(0, 1, 12)], r, 5)
    # pictures ------------------------------------------------------------------------------------------------------
    def img(s, tex, bl, U, V, reg=None, size=None, nx=1, ny=1, dz=None):
        """picture on a (bent) patch: bl = bottom left corner, U and V = whole width and height vectors"""
        bl, U, V = (np.array(v, float) for v in (bl, U, V)); n = np.cross(U, V); n /= np.linalg.norm(n); x, y, w, h, W, H = (0, 0, 1, 1, 1, 1) if reg is None else (*reg, *size); P, T, F = [], [], []
        for j in range(ny + 1):
            for i in range(nx + 1): a, b = i / nx, j / ny; P.append(tuple(bl + U * a + V * b + n * (dz(a, b) if dz else 0))); T.append(((x + w * a) / W, 1 - (y + h * (1 - b)) / H))
        for j in range(ny):
            for i in range(nx): k = j * (nx + 1) + i; F += [(k, k + 1, k + nx + 2), (k, k + nx + 2, k + nx + 1)]
        s._patch("tex:" + tex, P, T, F, True)
    def lab(s, k, bl, U, V, **kw): s.img("labels", bl, U, V, LAB[k], (LAB["w"], LAB["h"]), **kw)
    def prn(s, reg, bl, U, V, **kw): s.img("print", bl, U, V, reg, (PRINT["w"], PRINT["h"]), **kw)
    def sheet(s, tex, c, w, h, rz=0, curl=(0, 0, 0, 0), bow=.002, reg=None, lab=False, n=12):
        """loose paper in the local XY plane facing +Z; curl = lift in metres of the corners bl, br, tr, tl"""
        def dz(a, b):
            z = bow * (.5 + .5 * math.sin(a * 5 + b * 3 + w * 40))
            for (p, q), k in zip(((0, 0), (1, 0), (1, 1), (0, 1)), curl): d = math.hypot((a - p) * w, (b - q) * h) / min(w, h); z += k * max(0, 1 - d / .55) ** 2
            return z
        with s.at(c, rz=rz): (s.lab if lab else s.img)(tex, (-w / 2, -h / 2, 0), (w, 0, 0), (0, h, 0), **(dict(reg=reg[0], size=reg[1]) if reg else {}), nx=n, ny=n, dz=dz)
    def lay(s, tex, c, w, h, turn=0, **kw):
        with s.at(c, rx=-90, ry=turn): s.sheet(tex, (0, 0, 0), w, h, **kw)
    # little things -------------------------------------------------------------------------------------------------
    def pin(s, x, y, z, mat="brass", r=.0055): 
        with s.at((x, y, z), rx=90): s.lathe(mat, [(r * .5, 0), (r * .5, .003), (r, .004), (r * .9, .0065), (r * .4, .008)], 10)
    def screw(s, c, r=.006, axis="z", mat="brass"):
        with s.at(c, rx=90 if axis == "z" else 0): s.lathe(mat, [(r, 0), (r, r * .25), (r * .6, r * .5)], 10); s.box("dark", (-r * .55, r * .48, -r * .08), (r * .55, r * .53, r * .08))
    def pencil(s, c, turn, mat="red", L=.17, r=.0036):
        with s.at(c, ry=turn): s.tube(mat, [(-L / 2, r, 0), (L / 2 - .02, r, 0)], r, 6); s.tube("wood", [(L / 2 - .02, r, 0), (L / 2 - .004, r, 0)], [r, r * .28], 6); s.tube("lead" if mat != "red" else "red", [(L / 2 - .004, r, 0), (L / 2, r, 0)], [r * .28, .0003], 6)
    def bottle(s, c, k=None, ink="ink_violet", r=.027, h=.062, turn=0, stopper="cork", level=.75):
        with s.at(c, ry=turn):
            s.lathe(ink, [(r * .90, .003), (r * .92, h * level)], 20); s.lathe("glass_bottle", [(r * .9, 0), (r, .003), (r, h * .78), (r * .86, h * .90), (r * .5, h * .96), (r * .46, h * 1.10), (r * .56, h * 1.12), (r * .56, h * 1.18)], 20, cap_bottom=True); s.lathe(stopper, [(r * .42, h * 1.05), (r * .46, h * 1.34)], 14)
            if k:
                w = r * 1.7; hh = w * 190 / 250; q = r + .0006; A = w / q; x, y, a, b = LAB[k]; P, T, F = [], [], []; N = 8
                for j in range(2):
                    for i in range(N + 1): t = (i / N - .5) * A; P.append((q * math.sin(t), h * .38 + (j - .5) * hh, q * math.cos(t))); T.append(((x + a * i / N) / LAB["w"], 1 - (y + b * (1 - j)) / LAB["h"]))
                for i in range(N): F += [(i, i + 1, i + N + 2), (i, i + N + 2, i + N + 1)]
                s._patch("tex:labels", P, T, F)
    def duck(s, c, turn=0, L=.115):
        """draughtsman's weight with a hooked nose, for holding a spline"""
        with s.at(c, ry=turn):
            rows = []
            for t in np.linspace(0, 1, 12): a = .017 * math.sin(math.pi * min(1, t * .92 + .05)) ** .45 * (1 - .35 * t); hh = .044 * math.sin(math.pi * min(1, t * .88 + .06)) ** .6 * (1 - .25 * t); rows.append([(L * (t - .5), hh * (.5 + .5 * math.sin(q)) if math.sin(q) > -1.1 else 0, a * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 15)[:-1]])
            s.grid("steel_greygreen", rows, close_u=True, flip=False); s.b("felt_green", (-L * .42, 0, -.014), (L * .36, .004, .014), .001); s.curve("brass", [(L * .40, .018, 0), (L * .52, .024, 0), (L * .62, .016, 0), (L * .63, .004, 0)], .0022, 6, 6)
    def mug(s, c, turn=0, fill=.7):
        with s.at(c, ry=turn): s.lathe("enamel_cream", [(.036, 0), (.040, .004), (.041, .082)], 24, cap_top=False, cap_bottom=True); s.lathe("navy", [(.0405, .080), (.043, .083), (.0405, .086), (.0385, .083)], 24, cap_top=False); s.grid("enamel_cream", [[(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 25)[:-1]] for r, y in ((.039, .083), (.038, .006))], close_u=True, flip=True); s.disc("coffee", (0, .083 * fill, 0), .0385, (0, 1, 0), 24); s.curve("enamel_cream", [(.040, .068, 0), (.062, .066, 0), (.066, .044, 0), (.056, .022, 0), (.040, .018, 0)], .0042, 8, 6)
    def roll(s, a, b, r, mat="paper_chart", band=None):
        s.tube(mat, [tuple(a), tuple(b)], r, 18); a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a)
        for p, q in ((a, -d), (b, d)): s.disc("dark", tuple(p + q * .0006), r * .72, tuple(q), 16); s.tube(mat, [tuple(p - q * .01), tuple(p + q * .003)], r * .5, 12); s.disc("dark", tuple(p + q * .0036), r * .32, tuple(q), 12)
        if band: m = a + (b - a) * .5; s.tube(band, [tuple(m - d * .006), tuple(m + d * .006)], r * 1.03, 18)
    def chalk(s, c, turn, k="w", L=.05): 
        with s.at(c, ry=turn): s.tube("chalk_" + k, [(-L / 2, .005, 0), (L / 2, .005, 0)], .005, 9)
    def eraser(s, c, turn=0):
        with s.at(c, ry=turn): s.b("felt_green", (-.06, 0, -.024), (.06, .022, .024)); s.b("oak_joinery_h", (-.062, .022, -.025), (.062, .040, .025), .006); s.b("chalk_w", (-.058, -.0004, -.0235), (.058, .003, .0235), .0005)
    def cloth(s, rgb): return PRINT["cloth"][min(CL, key=lambda k: sum((a - b) ** 2 for a, b in zip(CL[k], rgb)))]
    def book(s, e, c=(0, 0, 0), ry=0, rz=0, rx=0, depth=None):
        """e = a spine from print.json. Local: x 0..thickness, y 0..height, spine at z = 0 facing +Z"""
        x, y, w, h, H, t, rgb = e; d = depth or H * .70; q = s.cloth(rgb); g = .0025; i = .004
        with s.at(c, rx=rx, ry=ry, rz=rz):
            s.prn([x + 1, y + 1, w - 2, h - 2], (0, 0, 0), (t, 0, 0), (0, H, 0), nx=6, dz=lambda a, b: .22 * t * (1 - (2 * a - 1) ** 2) ** .5 * .6)
            s.prn(q, (0, 0, -d), (0, 0, d), (0, H, 0)); s.prn(q, (t, 0, 0), (0, 0, -d), (0, H, 0))
            for a, b in ((g, 0), (t, -g)): s.prn(q, (a if b == 0 else t - g, 0, -d), (0, 0, d), (0, H, 0))
            P = PRINT["pages"]; s.prn(P, (g, H - i, 0), (t - 2 * g, 0, 0), (0, 0, -d + i)); s.prn(P, (t - g, i, -d + i), (-t + 2 * g, 0, 0), (0, H - 2 * i, 0)); s.prn(P, (g, i, -d), (t - 2 * g, 0, 0), (0, 0, d))
            for a in (0, t - g): s.prn(q, (a, H, 0), (g, 0, 0), (0, 0, -d)); s.prn(q, (a + g, 0, -d), (-g, 0, 0), (0, H, 0))
    def journal(s, k, c, turn=0, h=.24, t=.012):
        """soft-covered quarterly lying flat, cover up"""
        w = h * 214 / 300; x, y, a, b = PRINT["cover"][k]; sw = [x + 14, y + 14, 40, 30]
        with s.at(c, ry=turn): s.prn([x, y, a, b], (-w / 2, t, h / 2), (w, 0, 0), (0, 0, -h), nx=6, ny=2, dz=lambda a, b: .0015 * math.sin(3 * a)); s.prn(PRINT["pages"], (-w / 2, 0, h / 2), (w, 0, 0), (0, t, 0)); s.prn(PRINT["pages"], (w / 2, 0, h / 2), (0, 0, -h), (0, t, 0)); s.prn(sw, (-w / 2 - .0005, 0, -h / 2), (0, 0, h), (0, t, 0)); s.prn(PRINT["pages"], (w / 2, 0, -h / 2), (-w, 0, 0), (0, t, 0))
    def frame(s, w, h, t=.05, d=.035, z=0, mat="oak_joinery", y=0):
        """four rails around a w x h opening centred on x = 0, bottom of the opening at y"""
        s.b(mat + "_h", (-w / 2 - t, y - t, z), (w / 2 + t, y, z + d)); s.b(mat + "_h", (-w / 2 - t, y + h, z), (w / 2 + t, y + h + t, z + d)); s.b(mat + "_v", (-w / 2 - t, y, z), (-w / 2, y + h, z + d)); s.b(mat + "_v", (w / 2, y, z), (w / 2 + t, y + h, z + d))
    def pull(s, c, w=.075):
        """brass cup pull, on a front facing +Z"""
        x, y, z = c; N = 9; rows = [[(x + w / 2 * math.cos(a) * k, y - .011 + .026 * math.sin(a) * k + 0, z + .024 * (1 - k ** 3)) for a in np.linspace(0, math.pi, N)] for k in (1, .93, .8, .5, .01)]; s.grid("brass", rows, flip=False); s.grid("dark", [[(a, b - .0006, max(z + .0004, c_ - .002)) for a, b, c_ in r] for r in rows], flip=True); [s.screw((x + k * (w / 2 + .004), y - .007, z), .0035) for k in (-1, 1)]
    def holder(s, k, c, w=.075, asp=3.0):
        x, y, z = c; h = w / asp; s.lab(k, (x - w / 2, y - h / 2, z + .0012), (w, 0, 0), (0, h, 0)); e = .005
        for a, b in (((x - w / 2 - e, y - h / 2 - e), (x + w / 2 + e, y - h / 2)), ((x - w / 2 - e, y + h / 2), (x + w / 2 + e, y + h / 2 + e)), ((x - w / 2 - e, y - h / 2), (x - w / 2, y + h / 2)), ((x + w / 2, y - h / 2), (x + w / 2 + e, y + h / 2))): s.b("brass", (*a, z), (*b, z + .0016), 0)
    # output --------------------------------------------------------------------------------------------------------
    def solid(s, lo, hi): s.col.append((lo, hi))
    def put(s, path, pos, ry=0, rx=0, rz=0, scale=1, name=None): s.inst.append((path, pos, (rx, ry, rz), scale, name))
    def save(s, sub=""):
        os.makedirs(f"{CH}/mesh", exist_ok=True)
        if s.name.startswith("books_"):   # rows are laid left to right: centre them on the origin
            X = [q[0] for v in s.surf.values() for q in v[0]]; m = (min(X) + max(X)) / 2
            for v in s.surf.values(): v[0][:] = [(q[0] - m, *q[1:]) for q in v[0]]
        s.order.sort(key=lambda k: (k.startswith("glass") or k == "lens", 0)); used = s.write(f"{CH}/mesh/{s.name}.obj"); S = Scene(); m = S.ext_res("ArrayMesh", f"{RES}mesh/{s.name}.obj", "mesh"); S.node("".join(w.capitalize() for w in s.name.split("_")), "Node3D", None)
        S.node("Mesh", "MeshInstance3D", ".", mesh=m, **{f"surface_material_override__{i}": S.ext_res("Material", material(k), f"m{i}") for i, k in enumerate(used)})
        ids = {}
        for i, (p, pos, r, sc, nm) in enumerate(s.inst):
            if p not in ids: ids[p] = S.ext_res("PackedScene", p, f"p{len(ids)}")
            S.node(nm or f"Part{i}", None, ".", instance=ids[p], position=pos, rotation_degrees=r, **(dict(scale=(sc,) * 3) if sc != 1 else {}))
        if s.col:
            S.node("Solid", "StaticBody3D", ".")
            for i, (lo, hi) in enumerate(s.col): S.node(f"S{i}", "CollisionShape3D", "Solid", position=tuple((a + b) / 2 for a, b in zip(lo, hi)), shape=S.shape_box(tuple(abs(b - a) for a, b in zip(lo, hi))))
        if s.lights:
            lg, fx = S.ext_res("Script", LAMP + "lamp.gd", "lampgd"), S.ext_res("Script", "res://core/kit/fixture.gd", "fix")
            for i, (pos, aim, en, rng, ang) in enumerate(s.lights):
                S.node(f"Lamp{i}", "Node3D", ".", position=pos, rotation_degrees=aim, script=lg, energy=float(en), light_range=float(rng)); S.node("Light", "Node3D", f"Lamp{i}", script=fx, kind='"bulb"', cord="0.0", source_glow="1.6", power_children=True)
                S.node("Pool", "SpotLight3D", f"Lamp{i}/Light", position=(0, -.01, 0), rotation_degrees=(-90, 0, 0), light_color="Color(1, 0.85, 0.69, 1)", light_size="0.05", shadow_enabled=True, shadow_bias="0.05", shadow_blur="1.2", spot_range=f"{rng + 3}", spot_attenuation="0.8", spot_angle=str(ang), spot_angle_attenuation="0.8")
        t = S.text(); p = f"{CH}/{sub}{s.name}.tscn"; os.makedirs(os.path.dirname(p), exist_ok=True); open(p, "w").write(t); P = np.array([q for k in used for q in s.surf[k][0]]); lo, hi = P.min(0), P.max(0); print(f"{sub}{s.name:22s} {hi[0]-lo[0]:.2f} x {hi[2]-lo[2]:.2f} x {hi[1]:.2f} h   z {lo[2]:+.2f}..{hi[2]:+.2f}  {s.tris()} tris, {len(used)} surfaces", flush=True)
CL = dict(navy=(.13, .17, .27), green=(.14, .25, .20), red=(.42, .13, .11), brown=(.30, .19, .12), black=(.11, .11, .12), grey=(.40, .41, .40), buff=(.72, .62, .44), blue=(.27, .38, .48), ochre=(.62, .45, .20), plum=(.30, .15, .24), cream=(.82, .76, .63), teal=(.16, .32, .34))
