"""Small shared pieces: pictures from the atlases, pages, mugs, crates, sacks, bottles, coils."""
import json, math
import numpy as np
from kit import Mesh, HERE, rot
UV = json.load(open(HERE + "/uv.json")); rng = np.random.default_rng(11)
def pic(m, n, c, w=None, h=None, r=(0, 0, 0)):
    pg, *uv, asp = UV[n]; w = w or h * asp; h = h or w / asp; m.quad(pg, c, w, h, uv, r); return w, h
def wrap(m, n, rad, y0, y1, arc=150, c=(0, 0, 0), face=0, edge=False, seg=14): pg, *uv, _ = UV[n]; m.bend(pg, rad, y0, y1, uv, arc, seg, c, face, edge)
def disc(m, n, c, rad, r=(0, 0, 0), seg=40, at=(.5, .5), k=.5):
    """round cut-out of a picture, facing +Z"""
    pg, u0, v0, u1, v1, _ = UV[n]; t = np.linspace(0, 2 * math.pi, seg, endpoint=False); x, y = np.cos(t), np.sin(t)
    P = np.r_[[[0, 0, 0]], np.c_[x * rad, y * rad, 0 * x]]; f = lambda a, b: np.c_[u0 + (u1 - u0) * (at[0] + k * a), 1 - (v0 + (v1 - v0) * (at[1] - k * b))]
    with m.at(c, r): m.add(pg, P, [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)], np.r_[f(np.zeros(1), np.zeros(1)), f(x, y)], np.tile([0, 0, 1.], (seg + 1, 1)))
def page(m, n, c, w, d, side, lift=.014):
    """one leaf of an open book lying flat, arched; side +1 = right page"""
    pg, u0, v0, u1, v1, _ = UV[n]; s = np.linspace(0, 1, 14); y = lift * np.sin(np.pi * np.clip(s, 0, 1) ** .55) + .004; x = s * w
    if side < 0: x, y = -x[::-1], y[::-1]
    P = [np.c_[x, y, np.full_like(x, z)] for z in (d / 2, -d / 2)]; u = np.linspace(u0, u1, 14)
    with m.at(c): m.grid(pg, P, uv=np.array([np.c_[u, np.full_like(u, 1 - v1)], np.c_[u, np.full_like(u, 1 - v0)]]))
def book_open(m, L, R, c, w, d, r=(0, 0, 0), cover="wool_navy", th=.03):
    with m.at(c, r):
        m.box(cover, (0, .003, 0), (2 * w + .02, .006, d + .016), .001)
        for s in (-1, 1): m.box("paper", (s * w / 2, .006 + th / 2 - .004, 0), (w - .004, th - .008, d - .004), .002)
        page(m, L, (0, th - .006, 0), w, d, -1); page(m, R, (0, th - .006, 0), w, d, 1)
def mug(m, c, yaw=0, mat="enamel_cream", fill="beans", rad=.041, h=.086):
    with m.at(c, (0, yaw, 0)):
        m.lathe(mat, [(rad * .86, 0), (rad, .01), (rad, h), (rad - .004, h), (rad - .004, h * .8)], 20, caps=False)
        if fill: m.lathe(fill, [(rad - .004, h * .8), (0, h * .8 + .0001)], 20, caps=False)
        with m.at((rad - .002, h * .52, 0), (90, 0, 0)): m.tube(mat, [(.03 * math.sin(a), 0, .028 * math.cos(a)) for a in np.linspace(0, math.pi, 9)], .0055, 6)
def flask(m, c, h=.30, r=.045, mat="steel_greygreen", cup=True):
    with m.at(c):
        m.lathe(mat, [(r - .004, 0), (r, .006), (r, h * .68), (r * .82, h * .75)], 20, sharp=40); m.cyl("steel_bright", (0, h * .05, 0), (0, h * .08, 0), r + .001, 20)
        m.cyl("steel_bright", (0, h * .75, 0), (0, h * .8, 0), r * .8, 20)
        if cup: m.lathe("steel_bright", [(r * .84, h * .8), (r * .76, h), (r * .7, h)], 20)
        else: m.cyl("cork", (0, h * .8, 0), (0, h * .88, 0), r * .42, 12)
def nails(m, x, y, z, r=(0, 0, 0)): m.quad("iron", (x, y, z), .006, .006, r=r)
def crate(m, w, h, d, front=(), ends=(), lid=True, handle=False, wood="deal_uv"):
    """boarded crate on its base at the local origin; front/ends = [(picture, x, height, width)]"""
    t = .014; k = max(2, round(h / .125)); ph = h / k
    for i in range(k):
        y = ph * (i + .5)
        for s in (-1, 1):
            j = rng.uniform(-.001, .001); m.box(wood, (0, y, s * (d / 2 - t / 2 + j)), (w, ph - .003, t), .0015); m.box(wood, (s * (w / 2 - t / 2), y, 0), (t, ph - .003, d - 2 * t), .0015)
            for sx in (-1, 1):
                for dy in (-.25, .25): nails(m, sx * (w / 2 - .033), y + dy * ph, s * (d / 2 + t + .0006), (0, 0 if s > 0 else 180, 0))
    for sx in (-1, 1):
        for s in (-1, 1): m.box(wood, (sx * (w / 2 - .033), h / 2, s * (d / 2 + t / 2)), (.066, h - .002, t), .002)
        if handle:
            a = np.linspace(0, math.pi, 11); m.tube("rope", np.c_[np.full(11, sx * (w / 2 + .012)) + sx * .018 * np.sin(a), h * .66 - .05 * np.sin(a), .085 * np.cos(a)], .008, 7)
            for z in (-.085, .085): m.ball("rope", (sx * (w / 2 + .008), h * .66, z), .015, 8)
    m.box(wood, (0, .008, 0), (w - 2 * t, .012, d - 2 * t), .001)
    if lid: lid_boards(m, w, d, (0, h + t / 2, 0), wood)
    for n, x, y, pw in front: pic(m, n, (x, y, d / 2 + .0016), pw)
    for n, x, y, pw in ends: pic(m, n, (w / 2 + .0016, y, x), pw, r=(0, 90, 0))
def lid_boards(m, w, d, c=(0, 0, 0), wood="deal_uv", r=(0, 0, 0), cleats=False):
    k = max(2, round((d + .028) / .125)); pd = (d + .028) / k
    with m.at(c, r):
        for i in range(k):
            z = -d / 2 - .014 + pd * (i + .5); m.box(wood, (0, 0, z), (w, .014, pd - .003), .0015)
            for sx in (-1, 1): nails(m, sx * (w / 2 - .008), .0076, z, (-90, 0, 0))
        if cleats:
            for sx in (-1, 1): m.box(wood, (sx * w * .3, -.014, 0), (.06, .014, d - .06), .002)
def sack(m, mat, w, h, d, seed=0, top="tied", label=None, lw=.7, lt=(.32, .62), rows=30, n=40):
    """filled sack standing on its base; returns its surface function S(t, theta)"""
    q = np.random.default_rng(seed); ph = q.uniform(0, 6.3, 6)
    keys = {"tied": ([0, .012, .05, .25, .6, .8, .9, .935, 1], [0, .70, .90, 1, .97, .78, .34, .17, .42]), "open": ([0, .012, .05, .25, .6, .85, .97, 1], [0, .74, .92, 1, .98, .93, .95, 1.0]), "flat": ([0, .02, .08, .3, .7, .92, .98, 1], [0, .6, .86, 1, 1, .86, .5, .12])}[top]
    def S(t, th):
        t, th = np.broadcast_arrays(np.asarray(t, float), np.asarray(th, float)); i = np.clip(np.searchsorted(keys[0], t, "right") - 1, 0, len(keys[0]) - 2); K, V = map(np.array, keys)
        f = (t - K[i]) / (K[i + 1] - K[i]); f = f if top == "x" else f * f * (3 - 2 * f) * .6 + f * .4; R = V[i] + (V[i + 1] - V[i]) * f
        fold = .012 + .16 * np.exp(-((t - .92) / .10) ** 2) * (top == "tied") + .03 * np.exp(-((t - .08) / .1) ** 2)
        R = R * (1 + fold * (np.sin(7 * th + ph[0]) * .6 + np.sin(11 * th + ph[1]) * .4) + .025 * np.sin(2 * th + ph[2] + 4 * t) + .012 * np.sin(5 * th + 9 * t + ph[3])); e = 2 / 2.7
        x = np.sign(np.sin(th)) * np.abs(np.sin(th)) ** e; z = np.sign(np.cos(th)) * np.abs(np.cos(th)) ** e
        return np.stack([R * w / 2 * x + .02 * np.sin(3 * t + ph[4]), h * t, R * d / 2 * z], -1)
    T = np.r_[np.linspace(0, .06, 5), np.linspace(.09, .8, rows - 15), np.linspace(.82, 1, 10)]; th = np.linspace(0, 2 * math.pi, n, endpoint=False)
    m.grid(mat, S(T[:, None], th[None]), wrap=True)
    if top == "tied":
        P = S(.93, np.linspace(0, 2 * math.pi, 18, endpoint=False)) * [1.06, 1, 1.06]; m.tube("rope", P, .006, 6, closed=True); m.tube("rope", P + [0, .009, 0], .006, 6, closed=True); m.tube("rope", [P[2], P[2] + [.03, -.05, .03], P[2] + [.035, -.12, .035]], .005, 6)
    if label:
        pg, u0, v0, u1, v1, _ = UV[label]; a = math.asin(min(.99, lw * .92)); a = np.linspace(-a, a, 16); tt = np.linspace(*lt, 10); P = S(tt[:, None], a[None]); nrm = P * [1 / w, 0, 1 / d]; nrm /= np.linalg.norm(nrm, axis=2, keepdims=True)
        x = P[..., 0]; u = (x - x.min()) / (x.max() - x.min()); m.grid(pg, P + nrm * .003, uv=np.dstack([u0 + u * (u1 - u0), np.repeat(1 - (v1 + (v0 - v1) * np.linspace(0, 1, 10))[:, None], 16, 1)]))
    return S
def beans(m, mat, c, rx, rz, n, heap=.03, size=.0055, seed=2):
    """a heap of beans: a domed bed with separate beans on it"""
    q = np.random.default_rng(seed); r = np.linspace(1, 0, 6); th = np.linspace(0, 2 * math.pi, 20, endpoint=False); H = lambda s: heap * (1 - s ** 2)
    P = np.stack([np.outer(r, np.sin(th)) * rx, np.repeat(H(r)[:, None], 20, 1), np.outer(r, np.cos(th)) * rz], 2)
    with m.at(c):
        m.grid(mat, P, wrap=True)
        for k in range(n):
            s, a = math.sqrt(q.uniform(0, .95)), q.uniform(0, 6.3)
            with m.at((s * rx * math.sin(a), H(s) + .001, s * rz * math.cos(a)), (q.uniform(-25, 25), q.uniform(0, 360), q.uniform(-25, 25))): m.ball(mat, (0, 0, 0), size, 6, (1.35, .62, .95))
def coil(m, mat, c, R, rad, turns, spread, r=(0, 0, 0), seed=0, sides=5, sag=.06):
    """a hank hung on a peg at c (top inside of the coil), hanging down -Y, facing +Z"""
    q = np.random.default_rng(seed); n = 30 * turns; t = np.linspace(0, 2 * math.pi * turns, n); k = t / (2 * math.pi); w = lambda s: np.interp(k, np.arange(turns + 2), q.normal(0, s, turns + 2))
    r1 = R + w(spread * .5); x = r1 * np.sin(t) * (.9 + w(.02)); y = r1 * np.cos(t); y = np.where(y > 0, y, y * (1 + sag + w(.05))); P = np.c_[x, y - R + .0, np.linspace(-spread, spread, n) * .9 + w(spread * .3)]
    with m.at(c, r):
        m.tube(mat, P, rad, sides)
def valve(m, L=.165, r=.032, spent=False):
    """radio valve along +Z: bakelite base at z=0, glass dome out front"""
    with m.at((0, 0, 0), (90, 0, 0)):
        m.lathe("bakelite", [(r * .86, 0), (r * .9, .003), (r * .9, .036), (r * .8, .04)], 14)
        for a in range(0, 360, 72): m.cyl("brass", (.55 * r * math.cos(math.radians(a)), -.012, .55 * r * math.sin(math.radians(a))), (.55 * r * math.cos(math.radians(a)), .002, .55 * r * math.sin(math.radians(a))), .0022, 5)
        m.cyl("anode", (0, .05, 0), (0, L - .048, 0), r * .55, 12); [m.box("anode", (q * r * .62, L * .48, 0), (r * .2, L * .42, .003), .0005) for q in (-1, 1)]
        for y in (.048, L - .044): m.cyl("mica", (0, y, 0), (0, y + .002, 0), r * .84, 14)
        for q in (-1, 1): m.cyl("steel_bright", (q * r * .4, L - .046, 0), (q * r * .4, L - .030, 0), .0016, 5)
        m.torus("steel_bright", r * .34, .0016, (0, L - .029, 0), n=14, m=5)
        g = [(r * .8, .038), (r, .06), (r, L - .035), (r * .93, L - .022), (r * .72, L - .010), (r * .40, L - .003), (0, L)]
        m.lathe("iron" if spent else "getter", [(a * .97, b - .001) for a, b in g[4:]], 16, sharp=60, caps=False); m.lathe("glass", g, 16, sharp=60, caps=False); m.cyl("glass", (0, L - .001, 0), (0, L + .006, 0), .004, 8, .0012)
def bottle(m, c, label=None, h=.29, r=.039, level=.62, mat="bottle_green", ro=(0, 0, 0), face=0):
    with m.at(c, ro):
        m.lathe(mat, [(r * .9, 0), (r, .006), (r, h * .62), (r * .8, h * .70), (r * .36, h * .77), (r * .34, h * .95), (r * .42, h * .955), (r * .42, h * .985)], 18, sharp=50); m.cyl("cork", (0, h * .98, 0), (0, h * 1.03, 0), r * .33, 10)
        if label: wrap(m, label, r + .0008, h * .16, h * .5, 130, face=face)
def jar(m, c, fill, h=.12, r=.04, level=.7, lid="tinplate"):
    with m.at(c):
        g = np.random.default_rng(int(abs(c[0]) * 977) + 3); k = r * .17; rows = int(h * level / (k * 1.35)); m.cyl("iron" if fill != "cotton" else fill, (0, .004, 0), (0, h * level - k, 0), r * .74, 12)
        for q in range(rows + 1):                                               # parts, heaped against the glass
            y = .006 + q * k * 1.35; R = r * .80
            for t in np.linspace(0, 2 * math.pi, 13, endpoint=False) + g.uniform(0, 1): m.cyl(fill, (R * math.cos(t) - g.uniform(-k, k), y + g.uniform(-k, k) * .5, R * math.sin(t) - g.uniform(-k, k) * .6), (R * math.cos(t) + g.uniform(-k, k), y + g.uniform(0, k), R * math.sin(t) + g.uniform(-k, k) * .6), k * .55, 6)
        for t in g.uniform(-1, 1, (16, 2)): m.cyl(fill, (t[0] * r * .55, h * level - k, t[1] * r * .55), (t[0] * r * .55 + k * .9, h * level - k * .2, t[1] * r * .55 + k * .4), k * .55, 6)
        m.lathe("glass", [(r * .95, 0), (r, .005), (r, h * .86), (r * .84, h * .93)], 18, sharp=40, caps=False); m.cyl(lid, (0, h * .92, 0), (0, h, 0), r * .88, 18, ch=.002)
def wheel(m, c, R, tyre="rubber", rim=.018, hub=.03, spokes=8, mat="iron", width=.03, r=(0, 0, 0)):
    """wheel in the local YZ plane, axle along X"""
    with m.at(c, r):
        m.torus(tyre, R - rim / 2, rim / 2 * 1.2, ro=(0, 0, 90), n=32, m=8); m.torus(mat, R - rim * 1.5, rim / 2.2, ro=(0, 0, 90), n=32, m=6); m.cyl(mat, (-width, 0, 0), (width, 0, 0), hub, 14, ch=.003)
        for a in np.linspace(0, 2 * math.pi, spokes, endpoint=False): m.cyl(mat, (0, 0, 0), (0, (R - rim * 1.5) * math.cos(a), (R - rim * 1.5) * math.sin(a)), .0055, 6)

def oil_can(m, c, yaw=0):
    """thumb-press oil can: flanged body, domed shoulder, long spout"""
    with m.at(c, (0, yaw, 0)):
        m.lathe("enamel_green", [(.052, 0), (.055, .003), (.055, .060), (.050, .068), (.030, .082), (.015, .088)], 28, sharp=40); m.torus("brass", .055, .002, (0, .062, 0), n=28, m=6)
        m.cyl("brass", (0, .086, 0), (0, .104, 0), .013, 16, ch=.002); m.tube("brass", [(0, .10, 0), (.02, .135, 0), (.07, .185, 0), (.135, .235, 0), (.15, .24, 0)], [.006, .0055, .004, .0025, .0018], 10)
        m.tube("brass", [(-.05, .03, 0), (-.085, .045, 0), (-.088, .075, 0), (-.05, .085, 0), (-.012, .092, 0)], .0045, 8)
