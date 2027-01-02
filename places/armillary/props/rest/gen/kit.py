"""Mesh, cloth and scene kit for the rest/coffee/kitchen props. Meshes are in metres, y up; one OBJ per
ensemble, one surface per material. Cloth is a numba position-based sim against a voxelised SDF, with
self-collision, cached in gen/.cache. See make_rest.py for how it is used."""
import hashlib, math, os, pathlib, pickle
import numpy as np
from numba import njit

OUT = pathlib.Path(__file__).resolve().parents[1]
RES = "res://places/armillary/props/rest/"
PAL = "res://places/armillary/materials/"
CACHE = pathlib.Path(__file__).parent / ".cache"
PALETTE = {"oakh": "oak_joinery_h_local", "oakv": "oak_joinery_v_local", "green": "steel_greygreen_local",
           "cream": "steel_cream_local", "rib": "steel_rib_local", "enamel": "enamel_cream_local", "enamelg": "enamel_green_local",
           "brass": "brass_local", "nickel": "steel_bright_local", "bakelite": "bakelite_local", "leather": "leather_local",
           "felt": "felt_green_local", "paper": "paper_local", "chart": "paper_chart_local", "slate": "slate_local", "cork": "cork_local"}

def V(*a): return np.array(a, float)
def rotm(r):
    x, y, z = np.radians(np.asarray(r, float))
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    Rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return Ry @ Rx @ Rz          # Godot's YXZ order
def normals(P, F):
    fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P)
    for k in range(3): np.add.at(N, F[:, k], fn)
    return N / (np.linalg.norm(N, axis=1, keepdims=True) + 1e-15)
def grid(nr, nc):
    i, j = np.mgrid[0:nr - 1, 0:nc - 1]; a = (i * nc + j).ravel()
    return np.concatenate([np.stack([a, a + 1, a + nc + 1], 1), np.stack([a, a + nc + 1, a + nc], 1)])
def spline(pts, n=24, closed=False):
    """Catmull-Rom through pts"""
    p = np.asarray(pts, float)
    q = np.concatenate([p[-1:], p, p[:2]]) if closed else np.concatenate([2 * p[:1] - p[1:2], p, 2 * p[-1:] - p[-2:-1]])
    m = len(p) if closed else len(p) - 1; out = []
    for t in np.linspace(0, m, n, endpoint=not closed):
        k = min(int(t), m - 1); u = t - k; a, b, c, d = q[k:k + 4]
        out.append(.5 * ((2 * b) + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u * u + (3 * b - a - 3 * c + d) * u ** 3))
    return np.array(out)
def arc(c, r, a0, a1, n=12, plane="xy"):
    t = np.radians(np.linspace(a0, a1, n)); u, v = r * np.cos(t), r * np.sin(t); z = np.zeros(n)
    d = {"xy": (u, v, z), "zy": (z, v, u), "xz": (u, z, v)}[plane]
    return np.stack(d, 1) + np.asarray(c, float)

class Mesh:
    def __init__(s): s.p = {}; s.stack = [(np.eye(3), np.zeros(3))]
    def at(s, pos=(0, 0, 0), rot=(0, 0, 0), sc=1.0):
        """with m.at(pos, rot): parts are added in that frame"""
        R, t = s.stack[-1]; M = rotm(rot) * sc; m = s
        class C:
            def __enter__(c): m.stack.append((R @ M, t + R @ np.asarray(pos, float))); return m
            def __exit__(c, *a): m.stack.pop()
        return C()
    def add(s, mat, P, F, UV=None, N=None):
        P = np.asarray(P, float); F = np.asarray(F, int); N = normals(P, F) if N is None else np.asarray(N, float)
        UV = P[:, [0, 2]] if UV is None else np.asarray(UV, float)
        R, t = s.stack[-1]; sc = np.cbrt(abs(np.linalg.det(R)))
        s.p.setdefault(mat, []).append((P @ R.T + t, UV, N @ R.T / sc, F))
    def flat(s, mat, P, F, UV=None):
        P = np.asarray(P, float); F = np.asarray(F, int); Q = P[F].reshape(-1, 3)
        s.add(mat, Q, np.arange(len(Q)).reshape(-1, 3), None if UV is None else np.asarray(UV)[F].reshape(-1, 2))
    def box(s, mat, c, d, ch=.003, rot=None):
        """chamfered box, centre c, size d; UV metres with u along the longest side of each face"""
        h = np.asarray(d, float) / 2; ch = min(ch, h.min() * .6); P, U, F = [], [], []
        def face(q, n):
            q = np.array(q); nn = np.cross(q[1] - q[0], q[2] - q[0])
            if nn @ n < 0: q = q[::-1]
            b = len(P); n = np.abs(n); ax = [a for a in range(3) if a != int(np.argmax(n))]
            if d[ax[0]] < d[ax[1]]: ax = ax[::-1]
            P.extend(q); U.extend(q[:, ax]); F.extend([(b, b + i, b + i + 1) for i in range(1, len(q) - 1)])
        for a in range(3):
            b, c2 = (a + 1) % 3, (a + 2) % 3
            for sg in (-1, 1):
                q = []
                for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    p = np.zeros(3); p[a] = sg * h[a]; p[b] = u * (h[b] - ch); p[c2] = v * (h[c2] - ch); q.append(p)
                n = np.zeros(3); n[a] = sg; face(q, n)
            if ch > 0:
                for sb in (-1, 1):
                    for sc in (-1, 1):           # edge along a
                        q = []
                        for u, k in ((-1, 0), (1, 0), (1, 1), (-1, 1)):
                            p = np.zeros(3); p[a] = u * (h[a] - ch)
                            p[b] = sb * (h[b] - (0 if k == 0 else ch)); p[c2] = sc * (h[c2] - (ch if k == 0 else 0)); q.append(p)
                        n = np.zeros(3); n[b] = sb * 1.01; n[c2] = sc; face(q, n)
        if ch > 0:
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for sz in (-1, 1):
                        S = np.array([sx, sy, sz]); q = []
                        for k in range(3): p = S * (h - ch); p[k] = S[k] * h[k]; q.append(p)
                        face(q, S * [1.01, 1, 1])
        P = np.array(P); R = rotm(rot) if rot is not None else np.eye(3)
        s.flat(mat, P @ R.T + np.asarray(c, float), F, U)
    def bx(s, mat, lo, hi, ch=.003):
        lo, hi = np.minimum(lo, hi), np.maximum(lo, hi); s.box(mat, (lo + hi) / 2, hi - lo, ch)
    def lathe(s, mat, prof, o=(0, 0, 0), ax="y", sides=32, crease=38, uvw=None, a0=0, a1=360, flip=False):
        """(r, y) points, walked with the outside on the right (bottom -> top). Hard edges where it turns > crease."""
        pr = np.asarray(prof, float); pr = pr[np.r_[True, np.linalg.norm(np.diff(pr, axis=0), axis=1) > 1e-7]]
        seg = np.diff(pr, axis=0); L = np.linalg.norm(seg, axis=1); dr = seg / L[:, None]; arcl = np.r_[0, np.cumsum(L)]
        cut = [0] + [i for i in range(1, len(pr) - 1) if dr[i - 1] @ dr[i] < math.cos(math.radians(crease))] + [len(pr) - 1]
        th = np.radians(np.linspace(a0, a1, sides + 1)); C, S = np.cos(th), np.sin(th); R = max(pr[:, 0].max(), 1e-4)
        for a, b in zip(cut[:-1], cut[1:]):
            q = pr[a:b + 1]; d = dr[a:b]; t = np.concatenate([d[:1], d[:-1] + d[1:], d[-1:]]); nn = np.stack([t[:, 1], -t[:, 0]], 1)
            nn /= np.linalg.norm(nn, axis=1, keepdims=True) + 1e-12; nn *= -1 if flip else 1
            f = lambda r, y: np.stack([np.outer(r, C), np.repeat(y[:, None], sides + 1, 1), np.outer(r, S)], 2).reshape(-1, 3)
            P, N = f(q[:, 0], q[:, 1]), f(nn[:, 0], nn[:, 1])
            UV = np.stack([np.tile(1 - th / (2 * math.pi), b - a + 1) if uvw else np.tile(-th * R, b - a + 1),
                           np.repeat((q[:, 1] - pr[:, 1].min()) / np.ptp(pr[:, 1]) * -1 + 1 if uvw else arcl[a:b + 1], sides + 1)], 1)
            F = grid(b - a + 1, sides + 1)
            if not flip: F = F[:, [0, 2, 1]]
            if ax != "y":
                Q = rotm((90, 0, 0)) if ax == "z" else rotm((0, 0, -90)); P, N = P @ Q.T, N @ Q.T
            s.add(mat, P + np.asarray(o, float), F, UV, N)
    def cyl(s, mat, r, y0, y1, o=(0, 0, 0), ax="y", sides=28, ch=.0015):
        ch = min(ch, r * .4, abs(y1 - y0) * .4); s.lathe(mat, [(0, y0), (r - ch, y0), (r, y0 + ch), (r, y1 - ch), (r - ch, y1), (0, y1)], o, ax, sides)
    def tube(s, mat, pts, r, seg=10, closed=False, caps=True, flat=1.0):
        p = np.asarray(pts, float); rr = np.broadcast_to(np.asarray(r, float), (len(p),))
        if closed: p = np.concatenate([p, p[:1]]); rr = np.r_[rr, rr[0]]
        t = np.gradient(p, axis=0)
        if closed: t[0] = t[-1] = p[1] - p[-2]
        t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
        u = np.cross(t[0], (0, 1., 0)); u = np.cross(t[0], (1., 0, 0)) if np.linalg.norm(u) < .2 else u
        th = np.linspace(0, 2 * np.pi, seg + 1); P, N, U = [], [], []; l = 0; frames = []
        for i in range(len(p)):
            u = u - t[i] * (u @ t[i]); u /= np.linalg.norm(u); frames.append(u.copy())
        if closed:                       # spread the frame twist so the seam closes
            a = math.atan2(np.cross(frames[-1], frames[0]) @ t[0], frames[-1] @ frames[0])
        for i in range(len(p)):
            u = frames[i]; w = np.cross(t[i], u); ph = th + (a * i / (len(p) - 1) if closed else 0)
            l += np.linalg.norm(p[i] - p[i - 1]) if i else 0; n = np.outer(np.cos(ph), u) + np.outer(np.sin(ph), w) * flat
            P.append(p[i] + rr[i] * n); N.append(n); U.append(np.stack([np.full(seg + 1, l), th * rr.max()], 1))
        P = np.concatenate(P); s.add(mat, P, grid(len(p), seg + 1), np.concatenate(U), np.concatenate(N))
        if caps and not closed:
            for i, sg in ((0, -1), (len(p) - 1, 1)):
                ring = P[i * (seg + 1):(i + 1) * (seg + 1) - 1]; Q = np.concatenate([p[i:i + 1], ring])
                F = np.array([(0, 1 + k, 1 + (k + 1) % seg) for k in range(seg)]); s.add(mat, Q, F if sg > 0 else F[:, ::-1], None, np.repeat([t[i] * sg], len(Q), 0))
    def quad(s, mat, c, w, h, rot=(0, 0, 0), uv=(0, 0, 1, 1), bend=0.0, n=8):
        """flat card in its xy plane facing +z; uv = u0, v0 (top), u1, v1; bend bows it out along z (m)"""
        x = np.linspace(-.5, .5, n + 1); P, U = [], []
        for v in (.5, -.5):
            for a in x: P.append((a * w, v * h, bend * (1 - 4 * a * a))); U.append((uv[0] + (a + .5) * (uv[2] - uv[0]), uv[1] + (.5 - v) * (uv[3] - uv[1])))
        P = np.array(P) @ rotm(rot).T + np.asarray(c, float); s.add(mat, P, grid(2, n + 1)[:, [0, 2, 1]], U)
    def slab(s, mat, outline, y0, y1, ch=.002):
        """extruded convex-ish polygon (x, z) outline, y0..y1"""
        o = np.asarray(outline, float); n = len(o); c = o.mean(0); q = c + (o - c) * (1 - ch / max(np.ptp(o, axis=0).max() / 2, 1e-4))
        rows = [(q, y0), (o, y0 + ch), (o, y1 - ch), (q, y1)]; P = np.concatenate([np.stack([a[:, 0], np.full(n, y), a[:, 1]], 1) for a, y in rows])
        area = np.sum(o[:, 0] * np.roll(o[:, 1], -1) - np.roll(o[:, 0], -1) * o[:, 1]); F = []
        for k in range(3):
            for i in range(n):
                a, b = k * n + i, k * n + (i + 1) % n; F += [(a, b, b + n), (a, b + n, a + n)]
        F = [(a, b, c) if area < 0 else (a, c, b) for a, b, c in F]
        P = np.concatenate([P, [[c[0], y0, c[1]], [c[0], y1, c[1]]]])
        for i in range(n):
            j = (i + 1) % n; A, B = (i, j) if area < 0 else (j, i); F += [(4 * n, B, A), (4 * n + 1, 3 * n + A, 3 * n + B)]
        s.flat(mat, P, F)
    def sheet(s, mat, cl, hem=None, hem_r=.004, lift=0.0):
        P, UV, F, nr, nc = cl; N = normals(P, F); P = P + N * lift; s.add(mat, P, F, UV, N)
        if hem:
            G = P.reshape(nr, nc, 3); e = np.concatenate([G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:-1]]); s.tube(hem, e, hem_r, 6, True)
    def pillow(s, mat, c, d, rot=(0, 0, 0), dent=.25, seed=0, n=26, piping=None):
        """soft pillow w x h x depth (d = x, y thickness, z); a dent where a head was"""
        rng = np.random.default_rng(seed); u = np.linspace(-1, 1, n); uu, vv = np.meshgrid(u, u)
        pin = 1 - .10 * (uu * uu * vv * vv); edge = np.clip((1 - np.abs(uu) ** 2.6) * (1 - np.abs(vv) ** 2.6), 0, 1) ** .42
        x = uu * pin * d[0] / 2 * (1 - .05 * (1 - vv ** 2) * 0 - .04 * np.abs(uu) * (1 - vv ** 2)); z = vv * pin * d[2] / 2 * (1 - .04 * np.abs(vv) * (1 - uu ** 2))
        w = np.zeros_like(uu)
        for k in range(7):
            a, f = rng.uniform(0, 6.28), rng.uniform(4, 10); w += np.sin(f * (uu * math.cos(a) + vv * math.sin(a)) + rng.uniform(0, 6.28)) / 7
        cr = np.sin(np.arctan2(vv, uu) * 9 + seed) * np.clip(np.hypot(uu, vv) - .55, 0, 1) * .10
        cx, cz = rng.uniform(-.15, .15, 2); head = np.exp(-(((uu - cx) / .45) ** 2 + ((vv - cz) / .42) ** 2)) * dent
        top = d[1] / 2 * edge * (1 - head * 1.3 + .10 * w + cr) ; bot = -d[1] / 2 * edge * .8
        R = rotm(rot)
        for h, fl in ((top, False), (bot, True)):
            P = np.stack([x, h, z], 2).reshape(-1, 3); F = grid(n, n); F = F if fl else F[:, [0, 2, 1]]
            s.add(mat, P @ R.T + np.asarray(c, float), F, np.stack([x, z], 2).reshape(-1, 2))
        if piping:
            G = np.stack([x, 0 * x, z], 2); e = np.concatenate([G[0], G[1:, -1], G[-1, ::-1][1:], G[::-1, 0][1:-1]]); s.tube(piping, e @ R.T + np.asarray(c, float), .004, 6, True)
    def soft(s, mat, c, d, r=.04, rot=(0, 0, 0), dent=0., n=14, seed=0, mfn=None):
        """stuffed box (mattress, cushion, loaf): rounded edges, a slightly uneven skin; dent sinks the top's middle"""
        h = np.asarray(d, float) / 2; r = min(r, h.min() * .98); R = rotm(rot); rg = np.random.default_rng(seed); ph = rg.uniform(0, 6, 4)
        for a in range(3):
            b, e = (a + 1) % 3, (a + 2) % 3; nb, ne = [max(6, min(40, int(d[k] / .05) + n // 2)) for k in (b, e)]
            for sg in (-1, 1):
                f = lambda k: np.sin(np.linspace(-1, 1, k) * np.pi / 2) * .35 + np.linspace(-1, 1, k) * .65
                u, v = np.meshgrid(f(nb), f(ne), indexing="ij"); p = np.zeros((nb * ne, 3)); p[:, a] = sg * h[a]; p[:, b] = u.ravel() * h[b]; p[:, e] = v.ravel() * h[e]
                q = np.clip(p, -(h - r), h - r); w = p - q; N = w / (np.linalg.norm(w, axis=1, keepdims=True) + 1e-12); P = q + N * r
                up = np.clip(P[:, 1] / h[1], 0, 1); P[:, 1] -= up * dent * np.exp(-((P[:, 0] / h[0] / .6) ** 2 + (P[:, 2] / h[2] / .6) ** 2)); P += N * (r * .10 * (np.sin(P[:, 0] * 19 + ph[0]) * np.sin(P[:, 2] * 23 + ph[1]) + .5 * np.sin(P[:, 1] * 31 + P[:, 0] * 37 + ph[2])))[:, None]
                uv = P[:, [b, e]] if a == 1 else P[:, [(0 if a == 2 else 2), 1]]
                if a == 1: uv = P[:, [0, 2]]
                F = grid(nb, ne); F = F[:, [0, 2, 1]] if sg > 0 else F
                fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]).sum(0)
                if fn[a] * sg < 0: F = F[:, ::-1]
                s.add(mat, P @ R.T + np.asarray(c, float), F, uv, N @ R.T)
    def ell(s, mat, c, r, rot=(0, 0, 0), n=18, lo=-90, hi=90):
        t = np.radians(np.linspace(lo, hi, n)); q = np.linspace(0, 2 * np.pi, n * 2 + 1); S = np.stack([np.outer(np.cos(t), np.cos(q)), np.repeat(np.sin(t)[:, None], len(q), 1), np.outer(np.cos(t), np.sin(q))], 2).reshape(-1, 3)
        r = np.asarray(r, float) * np.ones(3); R = rotm(rot); N = S / r; N /= np.linalg.norm(N, axis=1, keepdims=True)
        s.add(mat, (S * r) @ R.T + np.asarray(c, float), grid(n, len(q))[:, [0, 2, 1]], np.stack([np.tile(q, n), np.repeat(t, len(q))], 1) * r.mean(), N @ R.T)
    def prism(s, mat, prof, sides=8, o=(0, 0, 0), turn=None):
        """faceted lathe"""
        pr = np.asarray(prof, float); th = np.linspace(0, 2 * np.pi, sides + 1) + (np.pi / sides if turn is None else turn)
        P = np.stack([np.outer(pr[:, 0], np.cos(th)), np.repeat(pr[:, 1:2], sides + 1, 1), np.outer(pr[:, 0], np.sin(th))], 2).reshape(-1, 3); s.flat(mat, P + np.asarray(o, float), grid(len(pr), sides + 1)[:, [0, 2, 1]])
    def write(s, name):
        """-> ordered material list"""
        o = [f"# generated by gen/make_rest.py", f"o {name}"]; f = []; b = 1; D = OUT / "mesh"; D.mkdir(exist_ok=True)
        for mat, parts in s.p.items():
            f.append(f"usemtl {mat}")
            for P, U, N, F in parts:
                o += ["v %.5f %.5f %.5f" % tuple(p) for p in P]; o += ["vt %.4f %.4f" % (t[0], 1 - t[1]) for t in U]
                o += ["vn %.3f %.3f %.3f" % tuple(n) for n in N]
                f += ["f " + " ".join(f"{k}/{k}/{k}" for k in t[::-1]) for t in (F[:, ::-1] + b)]; b += len(P)
        (D / f"{name}.obj").write_text("\n".join(o + f) + "\n"); return list(s.p)
    def tris(s): return sum(len(q[3]) for v in s.p.values() for q in v)

# ------------------------------------------------------------------ SDF + cloth
def sbox(c, d, r=.02, rot=None):
    c = np.asarray(c, float); h = np.asarray(d, float) / 2 - r; R = rotm(rot) if rot is not None else np.eye(3)
    def f(p):
        q = np.abs((p - c) @ R) - h; return np.linalg.norm(np.maximum(q, 0), axis=1) + np.minimum(q.max(1), 0) - r
    return f
def scap(a, b, r):
    a, b = np.asarray(a, float), np.asarray(b, float); ab = b - a
    return lambda p: np.linalg.norm(p - (a + np.clip((p - a) @ ab / (ab @ ab), 0, 1)[:, None] * ab), axis=1) - r
def sell(c, r):
    c, r = np.asarray(c, float), np.asarray(r, float)
    def f(p): k = np.linalg.norm((p - c) / r, axis=1); return (k - 1) * r.min()
    return f

@njit(cache=True)
def _sdf(G, o, h, x, y, z):
    nx, ny, nz = G.shape; a = (x - o[0]) / h; b = (y - o[1]) / h; c = (z - o[2]) / h
    if a < 0 or b < 0 or c < 0 or a >= nx - 1 or b >= ny - 1 or c >= nz - 1: return 1.0
    i, j, k = int(a), int(b), int(c); a -= i; b -= j; c -= k
    return ((G[i, j, k] * (1 - a) + G[i + 1, j, k] * a) * (1 - b) + (G[i, j + 1, k] * (1 - a) + G[i + 1, j + 1, k] * a) * b) * (1 - c) + \
           ((G[i, j, k + 1] * (1 - a) + G[i + 1, j, k + 1] * a) * (1 - b) + (G[i, j + 1, k + 1] * (1 - a) + G[i + 1, j + 1, k + 1] * a) * b) * c

@njit(cache=True)
def _sim(X, w, th, E, L, K, G, o, h, steps, iters, grav, mu, sd, nc):
    n = len(X); Xp = X.copy(); dt2 = (1 / 90.0) ** 2; hit = np.zeros(n); M = 1 << 15; head = np.empty(M, np.int64); nxt = np.empty(n, np.int64); e = h * .5
    for st in range(steps):
        for i in range(n):
            if w[i] == 0: continue
            for a in range(3):
                v = (X[i, a] - Xp[i, a]) * .985; v *= (1 - mu) if hit[i] > 0 else 1.0; Xp[i, a] = X[i, a]; X[i, a] += v
            X[i, 1] -= grav * dt2; hit[i] = 0
        for it in range(iters):
            for m in range(len(E)):
                i, j = E[m, 0], E[m, 1]; ws = w[i] + w[j]
                if ws == 0: continue
                dx = X[j, 0] - X[i, 0]; dy = X[j, 1] - X[i, 1]; dz = X[j, 2] - X[i, 2]; l = (dx * dx + dy * dy + dz * dz) ** .5 + 1e-9
                s = K[m] * (l - L[m]) / (l * ws); a, b = s * w[i], s * w[j]
                X[i, 0] += a * dx; X[i, 1] += a * dy; X[i, 2] += a * dz; X[j, 0] -= b * dx; X[j, 1] -= b * dy; X[j, 2] -= b * dz
            if it % 3 == 2:
                for i in range(n):
                    if w[i] == 0: continue
                    x, y, z = X[i, 0], X[i, 1], X[i, 2]; d = _sdf(G, o, h, x, y, z)
                    if d < th[i]:
                        gx = _sdf(G, o, h, x + e, y, z) - _sdf(G, o, h, x - e, y, z); gy = _sdf(G, o, h, x, y + e, z) - _sdf(G, o, h, x, y - e, z)
                        gz = _sdf(G, o, h, x, y, z + e) - _sdf(G, o, h, x, y, z - e); l = (gx * gx + gy * gy + gz * gz) ** .5 + 1e-9; p = (th[i] - d) / l
                        X[i, 0] += gx * p; X[i, 1] += gy * p; X[i, 2] += gz * p; hit[i] = 1
                        gx /= l; gy /= l; gz /= l; ux = X[i, 0] - Xp[i, 0]; uy = X[i, 1] - Xp[i, 1]; uz = X[i, 2] - Xp[i, 2]; un = ux * gx + uy * gy + uz * gz   # friction
                        X[i, 0] -= mu * (ux - un * gx); X[i, 1] -= mu * (uy - un * gy); X[i, 2] -= mu * (uz - un * gz)
                    if X[i, 1] < th[i]: X[i, 1] = th[i]; hit[i] = 1; X[i, 0] -= mu * (X[i, 0] - Xp[i, 0]); X[i, 2] -= mu * (X[i, 2] - Xp[i, 2])
        if sd > 0:
            head[:] = -1
            for i in range(n):
                c = (int(np.floor(X[i, 0] / sd)) * 73856093 ^ int(np.floor(X[i, 1] / sd)) * 19349663 ^ int(np.floor(X[i, 2] / sd)) * 83492791) & (M - 1)
                nxt[i] = head[c]; head[c] = i
            for i in range(n):
                cx, cy, cz = int(np.floor(X[i, 0] / sd)), int(np.floor(X[i, 1] / sd)), int(np.floor(X[i, 2] / sd))
                for a in range(-1, 2):
                    for b in range(-1, 2):
                        for g in range(-1, 2):
                            j = head[((cx + a) * 73856093 ^ (cy + b) * 19349663 ^ (cz + g) * 83492791) & (M - 1)]
                            while j >= 0:
                                if j < i and (abs(i // nc - j // nc) > 2 or abs(i % nc - j % nc) > 2):
                                    dx = X[i, 0] - X[j, 0]; dy = X[i, 1] - X[j, 1]; dz = X[i, 2] - X[j, 2]; l = (dx * dx + dy * dy + dz * dz) ** .5 + 1e-9; ws = w[i] + w[j]
                                    if l < sd and ws > 0:
                                        s = .5 * (sd - l) / l / ws
                                        X[i, 0] += s * dx * w[i]; X[i, 1] += s * dy * w[i]; X[i, 2] += s * dz * w[i]; X[j, 0] -= s * dx * w[j]; X[j, 1] -= s * dy * w[j]; X[j, 2] -= s * dz * w[j]
                                        hit[i] = 1; hit[j] = 1
                                j = nxt[j]
    return X

def drape(key, sdfs, w, d, init, sp=.027, steps=420, iters=14, bend=.06, thick=.008, mu=.5, self_d=.9, pins=None, smooth=2, grav=9.81, seed=1):
    """Cloth w (u) x d (v). init(u, v) -> (n,3) start positions; pins(u, v) -> bool mask; thick may be a function (u, v).
    `key` names the cache entry: change it (or any number here) to re-simulate. Returns (P, UV, F, nr, nc), UV in metres from the centre."""
    nc, nr = int(round(w / sp)) + 1, int(round(d / sp)) + 1; U, Q = np.meshgrid(np.linspace(-w / 2, w / 2, nc), np.linspace(-d / 2, d / 2, nr)); U, Q = U.ravel(), Q.ravel()
    X = np.asarray(init(U, Q), float); rng = np.random.default_rng(seed); X = X + rng.normal(0, .003, X.shape)
    th = np.broadcast_to(thick(U, Q) if callable(thick) else thick, U.shape).astype(float).copy(); wt = np.ones(len(U))
    if pins is not None: wt[pins(U, Q)] = 0
    lo, hi = X.min(0) - .35, X.max(0) + .35; lo[1] = -.03; vh = .0125; ax = [np.arange(a, b, vh) for a, b in zip(lo, hi)]; shp = tuple(map(len, ax))
    G = np.empty(shp)
    for i, x in enumerate(ax[0]):
        Y, Z = np.meshgrid(ax[1], ax[2], indexing="ij"); p = np.stack([np.full(Y.size, x), Y.ravel(), Z.ravel()], 1); g = np.full(len(p), 1.0)
        for f in sdfs: g = np.minimum(g, f(p))
        G[i] = g.reshape(shp[1:])
    CACHE.mkdir(exist_ok=True); hh = hashlib.sha1(pickle.dumps((key, X.round(5), th, wt, G[::3, ::3, ::3].round(3), w, d, sp, steps, iters, bend, mu, self_d, smooth, grav))).hexdigest()[:16]; fn = CACHE / f"{key}-{hh}.npy"
    F = grid(nr, nc)[:, [0, 2, 1]]; UV = np.stack([U, Q], 1)
    if fn.exists(): X = np.load(fn)
    else:
        id = np.arange(nr * nc).reshape(nr, nc); E, K = [], []
        for di, dj, k in ((0, 1, 1), (1, 0, 1), (1, 1, .5), (1, -1, .5), (0, 2, bend), (2, 0, bend)):
            a = id[:nr - di, max(0, -dj):nc - max(0, dj)]; b = id[di:, max(0, -dj) + dj:nc - max(0, dj) + dj]; E.append(np.stack([a.ravel(), b.ravel()], 1)); K.append(np.full(a.size, float(k)))
        E, K = np.concatenate(E), np.concatenate(K); L = np.linalg.norm(UV[E[:, 1]] - UV[E[:, 0]], axis=1); o = rng.permutation(len(E))
        X = _sim(X.copy(), wt, th, E[o], L[o], K[o], G, np.array([a[0] for a in ax]), vh, steps, iters, grav, mu, self_d * sp, nc)
        for _ in range(smooth):
            A = X.reshape(nr, nc, 3).copy(); A[1:-1, 1:-1] = (A[:-2, 1:-1] + A[2:, 1:-1] + A[1:-1, :-2] + A[1:-1, 2:] + 4 * A[1:-1, 1:-1]) / 8; X = A.reshape(-1, 3)
        np.save(fn, X)
    return X, UV, F, nr, nc
def ruck(U, Q, amp=.03, seed=1, n=6, f=(5, 15)):
    r = np.random.default_rng(seed); y = 0 * U
    for _ in range(n): a = r.uniform(0, 6.28); y = y + amp / n * 2 * np.sin(r.uniform(*f) * (U * math.cos(a) + Q * math.sin(a)) + r.uniform(0, 6.28))
    return y

# ------------------------------------------------------------------ scene
def fm(v): s = f"{v:.4f}".rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def v3(a): return "Vector3(" + ", ".join(fm(float(x)) for x in a) + ")"
class Prop:
    """One .tscn: a mesh, instances, lights, labels, collision."""
    def __init__(s, name): s.name = name; s.m = Mesh(); s.ext = {}; s.sub = []; s.nodes = []; s.boxes = []; s.used = {}
    def res(s, typ, path):
        if path not in s.ext: s.ext[path] = (typ, f"e{len(s.ext)}")
        return f'ExtResource("{s.ext[path][1]}")'
    def node(s, name, typ=None, parent="Set", inst=None, **kw):
        k = s.used.get(name, 0); s.used[name] = k + 1; name = name + (str(k + 1) if k else "")
        o = f'[node name="{name}"' + (f' type="{typ}"' if typ else "") + f' parent="{parent}"' + (f" instance={s.res('PackedScene', inst)}" if inst else "") + "]\n"
        for a, b in kw.items():
            if b is None: continue
            o += f"{a} = " + (v3(b) if isinstance(b, (tuple, list, np.ndarray)) else "true" if b is True else "false" if b is False else str(b)) + "\n"
        s.nodes.append(o); return name
    def inst(s, name, path, pos, rot=(0, 0, 0), sc=None, **kw):
        return s.node(name, None, "Set", path if path.startswith("res://") else "res://" + path, position=pos, rotation_degrees=rot, scale=None if sc is None else (sc,) * 3, **kw)
    def clear(s, name, sub):
        """swap a CC0 model's lens/dial glass (surface 1 of node `sub`), which renders black here, for plain clear glass"""
        s.nodes.append(f'[node name="{sub}" parent="Set/{name}" index="0"]\nsurface_material_override/1 = {s.res("Material", RES + "materials/clear.tres")}\n'); s.edit = getattr(s, "edit", []) + [f'[editable path="Set/{name}"]\n']
    def book(s, pose, pos, rot=(0, 0, 0), size=None, seed=1, pages=None, cover=None, split=None, name="Book"):
        s.node(name, "MeshInstance3D", position=pos, rotation_degrees=rot, script=s.res("Script", "res://core/kit/book_prop.gd"), pose=f'"{pose}"', seed=seed,
               size=size, split=split, pages_texture=pages and s.res("Texture2D", pages), cover_texture=cover and s.res("Texture2D", cover))
    def text(s, t, pos, rot, h=.012, color=(.13, .13, .16), font="Caveat.ttf", width=None, align=1, spacing=0, name="Writing"):
        """h = em height in metres; rot faces +z"""
        px = 64; t = t.replace('"', '\\"')
        s.node(name, "Label3D", position=pos, rotation_degrees=rot, pixel_size=f"{h / px:.7f}", shaded=True, double_sided=False, modulate=f"Color({color[0]}, {color[1]}, {color[2]}, 1)", outline_size=0,
               font=s.res("FontFile", "res://assets/shared/fonts/" + font), font_size=px, text=f'"{t}"', horizontal_alignment=align, line_spacing=float(spacing), texture_filter=5)
    def glow(s, pos, e=.3, r=1.5, c=(1, .78, .5), name="Glow"):
        s.node(name, "OmniLight3D", position=pos, light_color=f"Color({c[0]}, {c[1]}, {c[2]}, 1)", light_energy=e, omni_range=r, shadow_enabled=False)
    def spot(s, pos, to, e=1.2, r=2.5, ang=52, c=(1, .8, .55), shadow=True, name="LampBeam"):
        d = np.asarray(to, float) - pos; d /= np.linalg.norm(d)
        s.node(name, "SpotLight3D", position=pos, rotation_degrees=(math.degrees(math.asin(d[1])), math.degrees(math.atan2(-d[0], -d[2])), 0), light_color=f"Color({c[0]}, {c[1]}, {c[2]}, 1)", light_energy=e, spot_range=r, spot_angle=ang, spot_angle_attenuation=.6, shadow_enabled=shadow, light_size=.02)
    def solid(s, c, d, rot=None): s.boxes.append((c, d, rot))
    def save(s, note=""):
        mats = s.m.write(s.name) if s.m.p else []; body = ""
        if mats:
            body += f'[node name="Mesh" type="MeshInstance3D" parent="Set"]\nmesh = {s.res("ArrayMesh", RES + "mesh/" + s.name + ".obj")}\n'
            for i, k in enumerate(mats): body += f'surface_material_override/{i} = {s.res("Material", PAL + PALETTE[k] + ".tres" if k in PALETTE else RES + "materials/" + k + ".tres")}\n'
        sub = ""
        if s.boxes:
            s.node("Solid", "StaticBody3D")
            for i, (c, d, r) in enumerate(s.boxes):
                sub += f'[sub_resource type="BoxShape3D" id="s{i}"]\nsize = {v3(d)}\n\n'; s.node(f"Shape{i}", "CollisionShape3D", "Set/Solid", position=c, rotation_degrees=r, shape=f'SubResource("s{i}")')
        t = "[gd_scene format=3]\n\n" + (f"; {note}\n" if note else "") + "".join(f'[ext_resource type="{a}" path="{p}" id="{i}"]\n' for p, (a, i) in s.ext.items()) + "\n" + sub
        t += f'[node name="{"".join(w.title() for w in s.name.split("_"))}" type="Node3D"]\n\n[node name="Set" type="Node3D" parent="."]\nrotation_degrees = Vector3(0, 180, 0)\n\n' + body + "\n" + "\n".join(s.nodes) + "\n" + "\n".join(getattr(s, "edit", []))
        (OUT / f"{s.name}.tscn").write_text(t); print(f"{s.name}: {s.m.tris()} tris, {len(mats)} surfaces", flush=True)
