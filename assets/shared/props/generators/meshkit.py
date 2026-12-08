"""Tiny mesh builder shared by the street/home/curio generators: grids, lathes, tubes, fans -> OBJ.

Every patch gets smooth normals (averaged inside the patch, so separate patches keep a hard seam) and UVs in
metres (arc length along u and v), so UV-mapped materials keep real texel density. Surfaces are written
in the order of `Mesh(order=[...])`; a scene's `surface_material_override/<i>` follows that order.
Godot's OBJ importer splits surfaces by `usemtl`; a matching .mtl is written beside the .obj.

    m = Mesh(["steel", "lens"])
    m.lathe("steel", [(0.12, 0), (0.06, 7.5)], sides=16)
    m.write("/abs/path/name.obj")
"""
import math


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def mul(a, s):
    return (a[0] * s, a[1] * s, a[2] * s)


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def norm(a):
    l = math.sqrt(dot(a, a)) or 1.0
    return (a[0] / l, a[1] / l, a[2] / l)


def dist(a, b):
    return math.sqrt(dot(sub(a, b), sub(a, b)))


class Mesh:
    def __init__(self, order):
        self.order = list(order)
        self.surf = {k: ([], [], [], []) for k in order}  # positions, normals, uvs, tris(index triples)

    def tris(self):
        return sum(len(s[3]) for s in self.surf.values())

    def _patch(self, mat, P, U, tris, smooth=True):
        pos, nrm, uv, tri = self.surf[mat]
        base = len(pos)
        acc = [(0.0, 0.0, 0.0)] * len(P)
        for a, b, c in tris:
            n = cross(sub(P[b], P[a]), sub(P[c], P[a]))
            acc[a] = add(acc[a], n); acc[b] = add(acc[b], n); acc[c] = add(acc[c], n)
        if smooth:
            pos.extend(P); nrm.extend(norm(n) for n in acc); uv.extend(U)
            tri.extend((a + base, b + base, c + base) for a, b, c in tris)
        else:
            for a, b, c in tris:
                n = norm(cross(sub(P[b], P[a]), sub(P[c], P[a])))
                i = len(pos)
                for k in (a, b, c):
                    pos.append(P[k]); nrm.append(n); uv.append(U[k])
                tri.append((i, i + 1, i + 2))

    def grid(self, mat, rows, close_u=False, smooth=True, flip=False):
        """rows: list (v) of lists (u) of points. Quads between neighbours; UVs by arc length."""
        nv, nu = len(rows), len(rows[0])
        if close_u:
            rows = [r + [r[0]] for r in rows]
            nu += 1
        P, U = [], []
        vlen = [0.0] * nu
        for j, r in enumerate(rows):
            ul = 0.0
            for i, p in enumerate(r):
                if i:
                    ul += dist(r[i - 1], p)
                if j:
                    vlen[i] += dist(rows[j - 1][i], p)
                P.append(p); U.append((ul, vlen[i]))
        T = []
        for j in range(nv - 1):
            for i in range(nu - 1):
                a, b, c, d = j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i
                T += [(a, b, c), (a, c, d)] if not flip else [(a, c, b), (a, d, c)]
        if close_u and smooth:
            # weld the seam normals: average first/last column after the patch is built
            self._patch(mat, P, U, T, smooth)
            pos, nrm, _, _ = self.surf[mat]
            base = len(pos) - len(P)
            for j in range(nv):
                i0, i1 = base + j * nu, base + j * nu + nu - 1
                n = norm(add(nrm[i0], nrm[i1])); nrm[i0] = n; nrm[i1] = n
            return
        self._patch(mat, P, U, T, smooth)

    def lathe(self, mat, prof, sides=16, center=(0, 0, 0), cap_top=True, cap_bottom=False, smooth=True, phase=0.0):
        """prof: [(r, y)] bottom->top; revolves about the y axis through center."""
        rows = []
        for r, y in prof:
            rows.append([(center[0] + r * math.cos(2 * math.pi * k / sides + phase), center[1] + y,
                          center[2] + r * math.sin(2 * math.pi * k / sides + phase)) for k in range(sides)])
        self.grid(mat, rows, close_u=True, smooth=smooth, flip=True)
        if cap_top:
            r, y = prof[-1]
            self.disc(mat, add(center, (0, y, 0)), r, (0, 1, 0), sides)
        if cap_bottom:
            r, y = prof[0]
            self.disc(mat, add(center, (0, y, 0)), r, (0, -1, 0), sides)

    def disc(self, mat, c, r, n, sides=16, rx=None):
        n = norm(n)
        t = norm(cross(n, (0, 0, 1) if abs(n[2]) < 0.9 else (1, 0, 0)))
        b = cross(n, t)
        rx = rx or r
        P = [c] + [add(c, add(mul(t, rx * math.cos(2 * math.pi * k / sides)), mul(b, r * math.sin(2 * math.pi * k / sides))))
                   for k in range(sides)]
        U = [(dot(sub(p, c), t), dot(sub(p, c), b)) for p in P]
        T = [(0, 1 + k, 1 + (k + 1) % sides) for k in range(sides)]
        # orient toward n
        a, bb, cc = T[0]
        if dot(cross(sub(P[bb], P[a]), sub(P[cc], P[a])), n) < 0:
            T = [(a, cc, bb) for a, bb, cc in T]
        self._patch(mat, P, U, T, smooth=False)

    def tube(self, mat, path, r, sides=8, caps=True):
        """Tube along a polyline; r may be a float or a list per path point."""
        rs = r if isinstance(r, (list, tuple)) else [r] * len(path)
        rows = []
        prev_t = None
        ref = (0, 1, 0)
        for i, p in enumerate(path):
            d = sub(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)])
            t = norm(d)
            if abs(dot(t, ref)) > 0.95:
                ref = (1, 0, 0)
            u = norm(cross(t, ref)); v = cross(u, t)
            ref = v  # carry the frame along (parallel-transport-ish)
            rows.append([add(p, add(mul(u, rs[i] * math.cos(2 * math.pi * k / sides)), mul(v, rs[i] * math.sin(2 * math.pi * k / sides))))
                         for k in range(sides)])
        self.grid(mat, rows, close_u=True, flip=True)
        if caps:
            self.disc(mat, path[0], rs[0], sub(path[0], path[1]), sides)
            self.disc(mat, path[-1], rs[-1], sub(path[-1], path[-2]), sides)

    def box(self, mat, lo, hi):
        x0, y0, z0 = lo; x1, y1, z1 = hi
        quads = [((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)),
                 ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)),
                 ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)),
                 ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)),
                 ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)),
                 ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))]
        for q in quads:
            self.quad(mat, q)

    def quad(self, mat, q):
        a, b, c, d = q
        e1 = norm(sub(b, a)); n = norm(cross(sub(b, a), sub(d, a))); e2 = cross(n, e1)
        U = [(dot(sub(p, a), e1), dot(sub(p, a), e2)) for p in q]
        self._patch(mat, list(q), U, [(0, 1, 2), (0, 2, 3)], smooth=False)

    def raw(self, mat, P, T, U=None, smooth=True):
        U = U or [(p[0], p[2]) for p in P]
        self._patch(mat, P, U, T, smooth)

    def write(self, path):
        name = path.rsplit("/", 1)[-1][:-4]
        mtl = path[:-4] + ".mtl"
        with open(mtl, "w") as fh:
            for k in self.order:
                fh.write(f"newmtl {k}\nKd 0.8 0.8 0.8\n\n")
        out = [f"# generated; {self.tris()} tris", f"mtllib {name}.mtl", f"o {name}"]
        vi = 1
        for k in self.order:
            pos, nrm, uv, tri = self.surf[k]
            if not tri:
                continue
            for p in pos:
                out.append(f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}")
            for t in uv:
                out.append(f"vt {t[0]:.4f} {t[1]:.4f}")
            for n in nrm:
                out.append(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}")
            out.append(f"usemtl {k}")
            for a, b, c in tri:
                a += vi; b += vi; c += vi
                out.append(f"f {a}/{a}/{a} {b}/{b}/{b} {c}/{c}/{c}")
            vi += len(pos)
        with open(path, "w") as fh:
            fh.write("\n".join(out) + "\n")
        return [k for k in self.order if self.surf[k][3]]
