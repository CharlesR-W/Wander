"""Street props: car_sedan, car_pickup, utility_pole (+ utility_wire_span).

Writes OBJ meshes (smooth normals, UVs in metres, one surface per material slot) to
assets/shared/prefabs/outdoor/mesh/ and wrapping scenes to assets/shared/prefabs/outdoor/<name>.tscn.

Cars are lofted: a body is a stack of cross-sections (right half, mirrored) swept along Z, with
  * a lower body (hood / beltline / trunk top line yt(z), sill line yb(z) that rises over each wheel to
    cut the arches, plan-view rounded corners via hw(z)),
  * a greenhouse sitting on the beltline whose roof line h(z) ramps up the windscreen, along the roof and
    down the rear window; its sides tumble home and its quads are painted glass / chrome / paint / roof by
    rules on (z, section band), so pillars and window frames fall out of the same grid.
Wheels, hubcaps, bumpers, lamps, grille and mirrors are lathes and rounded boxes.
Origin = ground under the car's centre, nose toward -Z, car's right side toward +X.

New body: copy `sedan()` (or `pickup()`), change the numbers in its Body(...) call (axle positions,
wheel radius, hood/belt/roof heights, the z where the windscreen starts/ends, window breakpoints) and the
paint .tres, add a line to the __main__ block, then run:

    python3 assets/shared/props/generators/gen_car.py && ./wander check pk-cars

Utility pole: 9 m creosoted pole, crossarm with 3 pin insulators, pole-top transformer, steps, ground
wire. Its child `Span` holds the wires to +X: they end exactly on the insulators of another
`utility_pole` placed SPAN = 30 m along +X (same rotation). Hide `Span` on the last pole of a run;
`utility_wire_span.tscn` is the span alone (same origin) for the -X side of the first pole: place it at
the first pole's position minus 30 m in X.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from gen_furniture import Mesh as FMesh, _norm  # noqa: E402
from tscn import Scene  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "assets", "shared", "prefabs", "outdoor")
MESHDIR = os.path.join(OUT, "mesh")
RES_MAT = "res://assets/shared/prefabs/outdoor/materials/"
RES_MESH = "res://assets/shared/prefabs/outdoor/mesh/"

SPAN = 30.0  # pole spacing the wire span is built for


def lerp(a, b, t):
    return a + (b - a) * t


def clamp(x, a, b):
    return max(a, min(b, x))


def smooth(t):
    t = clamp(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def add(a, b):
    return (a[0] + b[0], a[1] + b[1], a[2] + b[2])


class Mesh(FMesh):
    """Furniture mesh plus grid surfaces (lofts, lathes, tubes) with area-weighted smooth normals."""

    def grid(self, P, matfn, sign=1.0, wrap_i=False, fix_x0=False, uvfn=None):
        """P[i][j] points. matfn(i, j) -> material slot for the cell (i..i+1, j..j+1) or None (skip).
        sign flips the normal convention (cross(dP/di, dP/dj) * sign points outward)."""
        ni, nj = len(P), len(P[0])
        N = [[(0.0, 0.0, 0.0)] * nj for _ in range(ni)]
        for i in range(ni - 1):
            for j in range(nj - 1):
                a, b, c, d = P[i][j], P[i + 1][j], P[i + 1][j + 1], P[i][j + 1]
                n = cross(sub(c, a), sub(d, b))
                n = (n[0] * sign, n[1] * sign, n[2] * sign)
                for (ii, jj) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                    N[ii][jj] = add(N[ii][jj], n)
        if wrap_i:
            for j in range(nj):
                s = add(N[0][j], N[-1][j])
                N[0][j] = N[-1][j] = s
        for i in range(ni):
            for j in range(nj):
                n = N[i][j]
                if fix_x0 and abs(P[i][j][0]) < 1e-6:
                    n = (0.0, n[1], n[2])
                l = math.sqrt(n[0] ** 2 + n[1] ** 2 + n[2] ** 2)
                N[i][j] = (n[0] / l, n[1] / l, n[2] / l) if l > 1e-12 else (0.0, 1.0, 0.0)
        uvfn = uvfn or (lambda p: (p[2], p[1] + abs(p[0])))
        quad = ((0, 1, 2), (0, 2, 3))
        for i in range(ni - 1):
            for j in range(nj - 1):
                mat = matfn(i, j)
                if mat is None:
                    continue
                ids = ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))
                ps = [P[a][b] for a, b in ids]
                ar = cross(sub(ps[2], ps[0]), sub(ps[3], ps[1]))
                if ar[0] ** 2 + ar[1] ** 2 + ar[2] ** 2 < 1e-14:
                    continue
                ns = [N[a][b] for a, b in ids]
                self._tris(self._g(mat), ps, ns, [uvfn(p) for p in ps], (0, 0, 0), 0, 0, quad)

    def fan(self, mat, pts, normal, uvfn=None):
        """Flat polygon (fan from centroid)."""
        c = tuple(sum(p[k] for p in pts) / len(pts) for k in range(3))
        uvfn = uvfn or (lambda p: (p[0], p[1]))
        g = self._g(mat)
        for a, b in zip(pts, pts[1:] + pts[:1]):
            ps = [c, a, b]
            ar = cross(sub(a, c), sub(b, c))
            if ar[0] ** 2 + ar[1] ** 2 + ar[2] ** 2 < 1e-14:
                continue
            self._tris(g, ps, [normal] * 3, [uvfn(p) for p in ps], (0, 0, 0), 0, 0, ((0, 1, 2),))

    def lathe(self, matfn, prof, center, axis="x", side=1.0, segs=24):
        """Revolve prof [(r, a, tag)] (a = offset along the axis, times `side`); tag = segment starting there.
        axis x / z: the profile runs from the axis at low a, round the outside, back to the axis at high a.
        axis y: the profile runs bottom -> top."""
        P = []
        for i in range(segs + 1):
            t = 2 * math.pi * i / segs
            ct, st = math.cos(t), math.sin(t)
            row = []
            for r, a, _ in prof:
                if axis == "x":
                    p = (center[0] + a * side, center[1] + r * ct, center[2] + r * st)
                elif axis == "z":
                    p = (center[0] + r * ct, center[1] + r * st, center[2] + a * side)
                else:
                    p = (center[0] + r * ct, center[1] + a, center[2] + r * st)
                row.append(p)
            P.append(row)
        sign = side if axis in ("x", "z") else -1.0
        self.grid(P, lambda i, j: matfn(prof[j][2]), sign=sign, wrap_i=True,
                  uvfn=lambda p: (p[0] + p[2], p[1]))

    def tube(self, mat, pts, r, sides=6):
        """Tube along a polyline (wires)."""
        P = []
        n = len(pts)
        for k, p in enumerate(pts):
            a = pts[max(0, k - 1)]
            b = pts[min(n - 1, k + 1)]
            t = _norm(sub(b, a))
            up = (0, 1, 0) if abs(t[1]) < 0.9 else (1, 0, 0)
            u = _norm(cross(t, up))
            v = cross(u, t)
            row = []
            for s in range(sides + 1):
                ang = 2 * math.pi * s / sides
                row.append(tuple(p[q] + r * (math.cos(ang) * u[q] + math.sin(ang) * v[q]) for q in range(3)))
            P.append(row)
        self.grid(P, lambda i, j: mat, sign=1.0, uvfn=lambda p: (p[0] + p[2], p[1]))

    def rbox(self, mat, center, size, r, seg=2, rx=0.0, ry=0.0, sag=0.0, mids=1):
        """Rounded box with smooth normals (copy of gen_furniture's, with fewer flat-face subdivisions)."""
        g = self._g(mat)
        h = [s / 2 for s in size]
        r = min(r, *(x * 0.98 for x in h))
        inner = [x - r for x in h]
        ou, ov = self._offset()

        def samples(k):
            out = []
            for i in range(seg, -1, -1):
                out.append(-inner[k] - r * math.tan(math.radians(45.0 * i / seg)))
            for i in range(1, mids):
                out.append(-inner[k] + 2 * inner[k] * i / mids)
            for i in range(0, seg + 1):
                out.append(inner[k] + r * math.tan(math.radians(45.0 * i / seg)))
            return out

        def surf(q):
            cl = [max(-inner[k], min(inner[k], q[k])) for k in range(3)]
            d = [q[k] - cl[k] for k in range(3)]
            n = _norm(d)
            p = [cl[k] + r * n[k] for k in range(3)]
            if sag and n[1] > 0:
                fx = max(0.0, 1 - (p[0] / h[0]) ** 2)
                fz = max(0.0, 1 - (p[2] / h[2]) ** 2)
                p[1] -= sag * fx * fz * n[1]
            return tuple(p), n

        quad = ((0, 1, 2), (0, 2, 3))
        for a in range(3):
            b, c = [k for k in range(3) if k != a]
            sb, sc = samples(b), samples(c)
            for sa in (-1, 1):
                grid = []
                for vb in sb:
                    row = []
                    for vc in sc:
                        q = [0, 0, 0]
                        q[a], q[b], q[c] = sa * h[a], vb, vc
                        p, n = surf(q)
                        row.append((p, n, (p[b] + ou, p[c] + ov)))
                    grid.append(row)
                for i in range(len(sb) - 1):
                    for j in range(len(sc) - 1):
                        cell = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                        self._tris(g, [x[0] for x in cell], [x[1] for x in cell], [x[2] for x in cell],
                                   center, rx, ry, quad)

    def tris(self):
        return sum(len(v) for v in self.groups.values())

    def write_obj(self, path, name):
        super().write_obj(path, name)
        with open(path) as fh:
            txt = fh.read()
        with open(path, "w") as fh:
            fh.write(txt.replace("gen_furniture.py", "gen_car.py", 1))


def mirror(P):
    return [[(-p[0], p[1], p[2]) for p in row] for row in P]


# ------------------------------------------------------------------------------------------------ car body

class Body:
    """Parameters for one car body. All lengths in metres; z runs nose (-) to tail (+)."""

    def __init__(self, **kw):
        self.__dict__.update(kw)

    # plan-view rounding at both ends
    def hw(self, z):
        d = min(z - self.ZF, self.ZR - z)
        rc = self.rc
        if d >= rc:
            return self.HW
        return self.HW - (rc - math.sqrt(max(0.0, rc * rc - (rc - d) ** 2)))

    def yb(self, z):
        if z < self.axles[0]:
            base = self.yb_front
        elif z > self.axles[1]:
            base = self.yb_rear
        else:
            base = self.yb_mid
        for zc in self.axles:
            dz = z - zc
            if abs(dz) < self.arch_r:
                base = max(base, self.arch_cy + math.sqrt(self.arch_r ** 2 - dz * dz))
        return base

    def arch_stations(self):
        out = []
        for zc in self.axles:
            for k in range(0, 11):
                a = math.pi * k / 10
                out.append(zc - self.arch_r * math.cos(a))
            out += [zc - self.arch_r - 0.003, zc + self.arch_r + 0.003]
        return out

    def end_stations(self):
        out = []
        for k in range(6):
            d = self.rc * (1 - math.cos(math.pi / 2 * k / 5))
            out += [self.ZF + d, self.ZR - d]
        return out


def stations(lo, hi, step, extra):
    zs = [lo + (hi - lo) * k / max(1, round((hi - lo) / step)) for k in range(round((hi - lo) / step) + 1)]
    zs += [z for z in extra if lo <= z <= hi]
    zs.sort()
    out = []
    for z in zs:
        if not out or z - out[-1] > 0.004:
            out.append(z)
        else:
            out[-1] = z if z in extra else out[-1]
    return out


def lower_section(B, z):
    """Right half of the lower body cross-section: list of (x, y, tag) from bottom centre to top centre.
    tag names the segment from this point to the next."""
    hw, yb, yt = B.hw(z), B.yb(z), B.yt(z)
    rs = B.rs
    lo = yb + 0.045
    hi = yt - rs
    crease = B.crease

    def sx(y):
        if y <= crease:
            t = (crease - y) / max(0.05, crease - B.yb_mid)
            return hw - B.tumble_under * t * t
        t = (y - crease) / max(0.05, hi - crease)
        return hw - B.tumble_over * t

    pts = [(0.0, yb, "under"), (hw - 0.10, yb, "under"), (hw - 0.045, yb + 0.004, "paint"),
           (sx(lo) - 0.004, lo - 0.02, "paint")]
    ys = [lo] + B.side_ys + [hi]
    for y in ys:
        yy = clamp(y, lo, hi)
        x = sx(yy)
        tag = "paint"
        if B.molding and abs(yy - B.molding[0]) < 1e-6:
            tag = "molding"
        if B.molding and (abs(yy - B.molding[0]) < 1e-6 or abs(yy - B.molding[1]) < 1e-6):
            x += 0.007
        pts.append((x, yy, tag))
    xs = sx(hi)
    for k in range(1, 6):
        a = math.pi / 2 * k / 5
        pts.append((xs - rs + rs * math.cos(a), hi + rs * math.sin(a), "top"))
    # top: hood/deck seam strip at x = xs - rs - 0.035 (hood edge gap)
    x0 = xs - rs
    seam_x = x0 - 0.03
    for x, tag in ((x0 - 0.015, "top"), (seam_x, "topseam"), (seam_x - 0.008, "top"),
                   (x0 * 0.55, "top"), (x0 * 0.25, "top"), (0.0, "top")):
        crown = B.crown * (1 - (x / hw) ** 2)
        pts.append((x, yt + crown, tag))
    # the tag on each point is for the segment that *starts* there; shift so tags describe segments
    return pts


def green_section(B, z):
    """Right half of the greenhouse: (x, y, tag) from belt (outer) up the side, over the roof edge, to the
    roof centre."""
    ytop = B.h(z)
    yb0 = B.ybelt - 0.025
    H = max(0.0, ytop - yb0)
    rr = min(B.rr, 0.45 * H)
    pts = []
    for v, tag in B.side_v:
        y = yb0 + (H - rr) * v
        x = lerp(B.hwg, B.hwr, v) + B.glass_bulge * math.sin(math.pi * v)
        pts.append((x, y, tag))
    xs = B.hwr
    for k in range(1, 5):
        a = math.pi / 2 * k / 4
        pts.append((xs - rr + rr * math.cos(a), ytop - rr + rr * math.sin(a), "edge"))
    x0 = xs - rr
    for u, tag in ((0.94, "toptrim"), (0.88, "topglass"), (0.6, "topglass"), (0.3, "topglass"), (0.0, None)):
        x = x0 * u
        crown = B.roof_crown * (1 - (x / xs) ** 2) * (H / max(H, 0.08))
        pts.append((x, ytop + crown, tag))
    # fix tags: first arc point continues "edge"
    return pts


def seg_tags(sec):
    """Tag of segment j (point j -> j+1) is the tag stored on point j."""
    return [sec[j][2] for j in range(len(sec) - 1)]


def build_body(m, B):
    # ---------------- lower body
    extra = B.arch_stations() + B.end_stations() + B.z_breaks
    for zc in B.seams_side + B.seams_top:
        extra += [zc - B.seam_w, zc + B.seam_w]
    zs = stations(B.ZF, B.ZR, 0.10, extra)
    secs = [lower_section(B, z) for z in zs]
    tags = seg_tags(secs[0])
    tags[0] = "under"
    tags[1] = "under"
    P = [[(x, y, z) for x, y, _ in s] for s, z in zip(secs, zs)]

    def lower_mat(i, j):
        zc = (zs[i] + zs[i + 1]) / 2
        t = tags[j]
        if t == "under":
            return "rubber"
        side = t in ("paint", "molding")
        if t == "molding":
            # molding stops at the arches
            if any(abs(zc - a) < B.arch_r + 0.02 for a in B.axles):
                return "paint"
            return B.molding_mat
        if side:
            ymid = (secs[i][j][1] + secs[i][j + 1][1]) / 2
            if any(abs(zc - s) < B.seam_w for s in B.seams_side) and ymid > B.yb_mid + 0.06:
                return "rubber"
            return "paint"
        if t == "topseam":
            if B.hood_seam[0] < zc < B.hood_seam[1] or B.deck_seam[0] < zc < B.deck_seam[1]:
                return "rubber"
            return "paint"
        if any(abs(zc - s) < B.seam_w for s in B.seams_top):
            # across the top, only where the hood / deck lid is
            return "rubber"
        return "paint"

    m.grid(P, lower_mat, sign=-1.0, fix_x0=True)
    m.grid(mirror(P), lower_mat, sign=1.0, fix_x0=True)
    for idx, nz in ((0, -1.0), (-1, 1.0)):
        s = secs[idx]
        z = zs[idx]
        right = [(x, y, z) for x, y, _ in s]
        left = [(-x, y, z) for x, y, _ in reversed(s)][1:-1]
        m.fan(B.cap_mat, right + left, (0.0, 0.0, nz))

    # ---------------- greenhouse
    gextra = list(B.z_breaks)
    zs2 = stations(B.zA, B.zD, 0.08, gextra + [B.zA + 0.01, B.zD - 0.01])
    gsecs = [green_section(B, z) for z in zs2]
    gtags = seg_tags(gsecs[0])
    G = [[(x, y, z) for x, y, _ in s] for s, z in zip(gsecs, zs2)]

    def in_ranges(z, ranges, pad=0.0):
        return any(a - pad < z < b + pad for a, b in ranges)

    def green_mat(i, j):
        zc = (zs2[i] + zs2[i + 1]) / 2
        t = gtags[j]
        roof = B.roof_mat
        ws = B.zA < zc < B.zB
        rw = B.zC < zc < B.zD
        pillar = B.pillar_mat(zc)
        if t in ("topglass", "toptrim"):
            if ws:
                inner = B.zA + 0.025 < zc < B.zB - 0.03
                return "glass" if (t == "topglass" and inner) else "chrome"
            if rw:
                inner = B.rw_glass[0] < zc < B.rw_glass[1]
                if t == "topglass" and inner:
                    return "glass"
                if in_ranges(zc, [B.rw_glass], 0.025):
                    return "chrome"
                return roof if zc < B.rw_glass[0] else "paint"
            return roof
        if t == "edge":
            if rw and zc > B.rw_glass[0]:
                return B.pillar_mat(zc) if B.kind == "sedan" else "paint"
            return roof if not (ws or rw) else pillar
        if t == "glass":
            if in_ranges(zc, B.windows):
                return "glass"
            return "chrome" if in_ranges(zc, B.windows, 0.022) else pillar
        if t == "frame":
            return "chrome" if in_ranges(zc, B.windows, 0.022) else pillar
        if t == "belt":
            return "chrome" if B.belt_chrome[0] < zc < B.belt_chrome[1] else pillar
        return pillar

    m.grid(G, green_mat, sign=-1.0, fix_x0=True)
    m.grid(mirror(G), green_mat, sign=1.0, fix_x0=True)


def wheel(m, c, side, R, W, rim_r, kind):
    """Tyre + wheel at centre c; side=+1 outer face toward +X."""
    w = W / 2
    prof = [
        (0.0, -w + 0.02, "rubber"), (rim_r, -w + 0.02, "rubber"), (rim_r + 0.03, -w - 0.005, "rubber"),
        (lerp(rim_r, R, 0.55), -w - 0.012, "rubber"), (R - 0.022, -w + 0.004, "rubber"), (R - 0.004, -w + 0.03, "rubber"),
        (R, -w + 0.05, "rubber"), (R, w - 0.05, "rubber"), (R - 0.004, w - 0.03, "rubber"),
        (R - 0.022, w - 0.004, "rubber"),
    ]
    if kind == "sedan":
        # whitewall band on the outer sidewall, chrome full wheel cover
        prof += [
            (lerp(rim_r, R, 0.72), w + 0.010, "rubber"), (lerp(rim_r, R, 0.64), w + 0.012, "white"),
            (lerp(rim_r, R, 0.40), w + 0.011, "white"), (rim_r + 0.03, w + 0.005, "rubber"),
            (rim_r, w - 0.005, "rubber"), (rim_r - 0.005, w + 0.004, "chrome"), (rim_r - 0.03, w + 0.022, "chrome"),
            (rim_r * 0.68, w + 0.026, "chrome"), (rim_r * 0.62, w + 0.03, "rubber"), (rim_r * 0.55, w + 0.031, "chrome"),
            (rim_r * 0.30, w + 0.042, "chrome"), (rim_r * 0.12, w + 0.046, "chrome"), (0.0, w + 0.047, "chrome"),
        ]
    else:
        # painted steel wheel (cream) with a small chrome dog-dish cap
        prof += [
            (lerp(rim_r, R, 0.6), w + 0.012, "rubber"), (rim_r + 0.03, w + 0.006, "rubber"), (rim_r, w - 0.002, "rubber"),
            (rim_r - 0.012, w + 0.004, "white"), (rim_r - 0.03, w - 0.03, "white"), (rim_r * 0.72, w - 0.03, "white"),
            (rim_r * 0.66, w - 0.012, "white"), (rim_r * 0.58, w - 0.012, "white"), (rim_r * 0.55, w + 0.008, "chrome"),
            (rim_r * 0.35, w + 0.025, "chrome"), (rim_r * 0.12, w + 0.032, "chrome"), (0.0, w + 0.033, "chrome"),
        ]
    m.lathe(lambda t: t, prof, c, axis="x", side=side, segs=22)


def arch_liner(m, B, zc, side):
    """Black wheel-house liner so nothing shows through above the tyre."""
    R = B.arch_r - 0.004
    xin, xout = B.HW - B.liner_depth, B.HW - 0.03
    P = []
    for k in range(13):
        a = math.pi * k / 12
        z = zc - R * math.cos(a)
        y = B.arch_cy + R * math.sin(a)
        P.append([(xin * side, y, z), (xout * side, y, z)])
    m.grid(P, lambda i, j: "rubber", sign=1.0 * side)
    m.grid(P, lambda i, j: "rubber", sign=-1.0 * side)


def common_parts(m, B):
    for zc in B.axles:
        for side in (1, -1):
            wheel(m, (side * B.wheel_x, B.wheel_cy, zc), side, B.tyre_R, B.tyre_W, B.rim_r, B.kind)
            arch_liner(m, B, zc, side)
    # chassis / underbody block
    m.cbox("rubber", (0, (B.chassis_y[0] + B.chassis_y[1]) / 2, (B.ZF + B.ZR) / 2 + 0.05),
           (2 * (B.HW - B.liner_depth) - 0.02, B.chassis_y[1] - B.chassis_y[0], B.ZR - B.ZF - 0.5), ch=0.02)


def rb(m, mat, c, size, r, seg=1, **kw):
    m.rbox(mat, c, size, r, seg=seg, **kw)


# ------------------------------------------------------------------------------------------------ sedan

def sedan():
    zA, zB, zC, zD = -0.78, -0.08, 1.02, 1.62
    B = Body(
        kind="sedan", ZF=-2.43, ZR=2.43, HW=0.915, rc=0.13,
        axles=(-1.53, 1.37), arch_r=0.425, arch_cy=0.37,
        yb_front=0.37, yb_mid=0.30, yb_rear=0.39,
        rs=0.085, crease=0.75, tumble_under=0.045, tumble_over=0.03, crown=0.018,
        side_ys=[0.44, 0.52, 0.565, 0.595, 0.66, 0.75, 0.82],
        molding=(0.565, 0.595), molding_mat="chrome",
        seams_side=[-0.72, 0.38, 1.02], seams_top=[zA - 0.05, zD + 0.05, 2.36, -2.36],
        hood_seam=(-2.36, zA - 0.05), deck_seam=(zD + 0.05, 2.36), seam_w=0.005,
        cap_mat="paint",
        zA=zA, zB=zB, zC=zC, zD=zD, ybelt=0.985,
        hwg=0.82, hwr=0.70, rr=0.075, glass_bulge=0.012, roof_crown=0.03,
        side_v=[(0.0, "belt"), (0.05, "frame"), (0.09, "glass"), (0.3, "glass"), (0.55, "glass"),
                (0.8, "glass"), (0.86, "frame"), (0.91, "paint"), (1.0, "paint")],
        windows=[(zA + 0.14, 0.34), (0.43, 0.97)], rw_glass=(zC + 0.04, zD - 0.035),
        belt_chrome=(zA + 0.08, 1.0),
        roof_mat="vinyl",
        wheel_cy=0.338, tyre_R=0.345, tyre_W=0.205, rim_r=0.19, liner_depth=0.30,
        chassis_y=(0.17, 0.40),
    )
    B.wheel_x = B.HW - 0.135
    B.pillar_mat = lambda z: "vinyl" if z > 0.97 else "paint"

    def yt(z):
        if z < zA:
            t = (z - B.ZF) / (zA - B.ZF)
            return 0.90 + 0.085 * (1 - (1 - t) ** 1.8)
        if z <= zD:
            return 0.985
        t = (z - zD) / (B.ZR - zD)
        return 0.985 - 0.035 * t ** 1.4

    def h(z):
        if z <= zB:
            t = (z - zA) / (zB - zA)
            return B.ybelt + (1.375 - B.ybelt) * (1 - (1 - t) ** 1.35) if t > 0 else B.ybelt
        if z <= zC:
            t = (z - zB) / (zC - zB)
            return 1.375 + 0.008 * math.sin(math.pi * t)
        t = (z - zC) / (zD - zC)
        return 1.375 - (1.375 - B.ybelt) * (t ** 1.25)

    B.yt, B.h = yt, h
    B.z_breaks = [zA, zB, zC, zD, zA + 0.025, zB - 0.03, zC + 0.04, zD - 0.035, zC + 0.015, zD - 0.01,
                  zA + 0.08, 1.0, 0.97]
    for a, b in B.windows:
        B.z_breaks += [a, b, a - 0.022, b + 0.022]
    m = Mesh()
    for s in ("paint", "glass", "chrome", "rubber", "vinyl", "white", "lens", "red", "plate"):
        m._g(s)
    build_body(m, B)
    common_parts(m, B)

    ZF, ZR = B.ZF, B.ZR
    # front bumper: chrome bar with rubber strip, wrapping the corners
    rb(m, "chrome", (0, 0.47, ZF - 0.035), (1.80, 0.17, 0.12), 0.045, seg=2)
    for s in (1, -1):
        rb(m, "chrome", (s * 0.835, 0.47, ZF + 0.06), (0.11, 0.17, 0.24), 0.045, ry=s * 12)
        rb(m, "chrome", (s * 0.30, 0.43, ZF - 0.11), (0.09, 0.15, 0.08), 0.03)  # bumper guards
    rb(m, "rubber", (0, 0.475, ZF - 0.098), (1.62, 0.035, 0.02), 0.01)
    # grille: chrome surround, dark insert, vertical bars
    rb(m, "chrome", (0, 0.70, ZF - 0.012), (0.80, 0.25, 0.035), 0.012)
    rb(m, "rubber", (0, 0.70, ZF - 0.026), (0.74, 0.19, 0.02), 0.005)
    for k in range(-8, 9):
        m.cbox("chrome", (k * 0.043, 0.70, ZF - 0.034), (0.012, 0.19, 0.012), ch=0.002)
    m.cbox("chrome", (0, 0.70, ZF - 0.04), (0.74, 0.015, 0.012), ch=0.002)
    # stacked rectangular headlights in chrome bezels, amber parking lamps
    for s in (1, -1):
        rb(m, "chrome", (s * 0.595, 0.70, ZF - 0.012), (0.30, 0.27, 0.035), 0.012)
        for y in (0.765, 0.635):
            rb(m, "lens", (s * 0.595, y, ZF - 0.03), (0.255, 0.105, 0.02), 0.01)
    # hood ornament
    rb(m, "chrome", (0, 0.925, ZF + 0.07), (0.025, 0.05, 0.06), 0.008)

    # rear bumper
    rb(m, "chrome", (0, 0.49, ZR + 0.035), (1.80, 0.17, 0.12), 0.045, seg=2)
    for s in (1, -1):
        rb(m, "chrome", (s * 0.835, 0.49, ZR - 0.06), (0.11, 0.17, 0.24), 0.045, ry=-s * 12)
    rb(m, "rubber", (0, 0.495, ZR + 0.098), (1.62, 0.035, 0.02), 0.01)
    # wide tail lamps with reverse lenses, chrome surrounds
    for s in (1, -1):
        rb(m, "chrome", (s * 0.49, 0.735, ZR + 0.012), (0.54, 0.20, 0.03), 0.012)
        rb(m, "red", (s * 0.52, 0.735, ZR + 0.028), (0.44, 0.16, 0.02), 0.008)
        rb(m, "lens", (s * 0.235, 0.735, ZR + 0.028), (0.06, 0.16, 0.02), 0.008)
    # plate recess + plate, trunk lock
    rb(m, "rubber", (0, 0.66, ZR + 0.004), (0.34, 0.18, 0.02), 0.01)
    plate(m, (0, 0.66, ZR + 0.016), 0.305, 0.152, 1.0)
    plate(m, (0, 0.63, ZF - 0.11), 0.305, 0.152, -1.0)
    rb(m, "chrome", (0, 0.86, ZR + 0.012), (0.05, 0.05, 0.02), 0.01)

    # wipers, mirror, door handles, antenna
    for x in (-0.38, 0.12):
        m.cbox("rubber", (x, B.ybelt + 0.03, zA + 0.05), (0.48, 0.012, 0.02), ch=0.003, ry=-6)
    side_mirror(m, -1, B.hwg + 0.05, B.ybelt + 0.09, zA + 0.2, small=True)
    for s in (1, -1):
        for z in (0.26, 0.92):
            m.cbox("chrome", (s * (B.HW - 0.02), 0.85, z), (0.03, 0.028, 0.17), ch=0.008)
    m.cbox("chrome", (0.72, 1.2, zA - 0.25), (0.006, 0.5, 0.006), ch=0.0)

    name = "car_sedan"
    write_scene(name, "CarSedan", m,
                boxes=[((1.84, 0.8, 4.96), (0, 0.6, 0)), ((1.62, 0.42, 2.3), (0, 1.17, 0.47))],
                mats={"paint": "car_paint_burgundy", "glass": "car_glass", "chrome": "car_chrome",
                      "rubber": "car_rubber", "vinyl": "car_vinyl_cream", "white": "car_vinyl_cream",
                      "lens": "car_lens", "red": "car_taillight", "plate": "car_plate"},
                shadow=(2.75, 5.7),
                summary="Parked late-70s US four-door sedan, burgundy with cream vinyl roof, whitewalls; "
                        "5.0 x 1.85 x 1.38 m, nose -Z; generated (gen_car.py); 2-box collider")


def plate(m, c, w, h, nz):
    """Number plate quad with 0..1 UVs (texture), facing +Z (nz=1) or -Z."""
    x0, x1, y0, y1 = c[0] - w / 2, c[0] + w / 2, c[1] - h / 2, c[1] + h / 2
    ps = [(x0, y0, c[2]), (x1, y0, c[2]), (x1, y1, c[2]), (x0, y1, c[2])]
    uvs = [(0.01, 0.98), (0.99, 0.98), (0.99, 0.02), (0.01, 0.02)]
    if nz < 0:
        uvs = [(0.99, 0.98), (0.01, 0.98), (0.01, 0.02), (0.99, 0.02)]
    n = (0.0, 0.0, nz)
    m._tris(m._g("plate"), ps, [n] * 4, uvs, (0, 0, 0), 0, 0, ((0, 1, 2), (0, 2, 3)))


def side_mirror(m, side, x, y, z, small=True):
    if small:
        m.cbox("chrome", (side * (x - 0.02), y - 0.04, z), (0.06, 0.04, 0.05), ch=0.01)
        rb(m, "chrome", (side * (x + 0.04), y, z + 0.01), (0.13, 0.08, 0.06), 0.025)
    else:
        # west-coast mirror: two chrome arms and a tall black head
        m.cbox("chrome", (side * (x + 0.06), y - 0.05, z), (0.16, 0.018, 0.018), ch=0.004)
        m.cbox("chrome", (side * (x + 0.06), y + 0.2, z), (0.16, 0.018, 0.018), ch=0.004)
        rb(m, "rubber", (side * (x + 0.15), y + 0.08, z + 0.02), (0.035, 0.30, 0.17), 0.012)
        rb(m, "chrome", (side * (x + 0.14), y + 0.08, z + 0.02), (0.012, 0.27, 0.15), 0.004)


# ------------------------------------------------------------------------------------------------ pickup

def pickup():
    zA, zB, zC, zD = -0.80, -0.33, 0.23, 0.33
    CAB_BACK = 0.37
    BED0, BED1 = 0.45, 2.52
    B = Body(
        kind="pickup", ZF=-2.55, ZR=CAB_BACK, HW=0.985, rc=0.09,
        axles=(-1.72, 1.58), arch_r=0.45, arch_cy=0.385,
        yb_front=0.47, yb_mid=0.47, yb_rear=0.47,
        rs=0.07, crease=0.86, tumble_under=0.03, tumble_over=0.02, crown=0.012,
        side_ys=[0.55, 0.62, 0.70, 0.78, 0.84, 0.86, 0.95, 1.02],
        molding=(0.84, 0.86), molding_mat="chrome",
        seams_side=[-0.86, 0.30], seams_top=[zA - 0.06, -2.50],
        hood_seam=(-2.50, zA - 0.06), deck_seam=(9, 9), seam_w=0.005,
        cap_mat="paint",
        zA=zA, zB=zB, zC=zC, zD=zD, ybelt=1.11,
        hwg=0.88, hwr=0.80, rr=0.06, glass_bulge=0.006, roof_crown=0.025,
        side_v=[(0.0, "belt"), (0.05, "frame"), (0.09, "glass"), (0.3, "glass"), (0.55, "glass"),
                (0.82, "glass"), (0.87, "frame"), (0.92, "paint"), (1.0, "paint")],
        windows=[(zA + 0.12, 0.13)], rw_glass=(zC + 0.012, zD - 0.028),
        belt_chrome=(zA + 0.07, 0.16),
        roof_mat="white",
        wheel_cy=0.375, tyre_R=0.385, tyre_W=0.225, rim_r=0.20, liner_depth=0.32,
        chassis_y=(0.28, 0.50),
    )
    B.wheel_x = B.HW - 0.15
    B.pillar_mat = lambda z: "paint"

    def yt(z):
        if z < zA:
            t = (z - B.ZF) / (zA - B.ZF)
            return 1.07 + 0.04 * (1 - (1 - t) ** 2)
        return 1.11

    def h(z):
        if z <= zB:
            t = (z - zA) / (zB - zA)
            return B.ybelt + (1.80 - B.ybelt) * (1 - (1 - t) ** 1.25) if t > 0 else B.ybelt
        if z <= zC:
            return 1.80
        t = (z - zC) / (zD - zC)
        return 1.80 - (1.80 - B.ybelt) * (t ** 1.15)

    B.yt, B.h = yt, h
    B.z_breaks = [zA, zB, zC, zD, zA + 0.025, zB - 0.03, zC + 0.012, zD - 0.028, zA + 0.07, 0.16]
    for a, b in B.windows:
        B.z_breaks += [a, b, a - 0.022, b + 0.022]
    m = Mesh()
    for s in ("paint", "glass", "chrome", "rubber", "white", "lens", "red", "plate", "bedfloor"):
        m._g(s)
    build_body(m, B)

    # ---------------- bed: U-section loft (inner wall, rail, outer wall) with the rear arch cut
    FLOOR, RAIL, HWo, HWi = 0.80, 1.13, B.HW, 0.80
    zr = B.axles[1]

    def yb_bed(z):
        y = 0.50
        dz = z - zr
        if abs(dz) < B.arch_r:
            y = max(y, B.arch_cy + math.sqrt(B.arch_r ** 2 - dz * dz))
        return y

    def bed_section(z):
        yb = yb_bed(z)
        rr = 0.035
        pts = [(0.0, FLOOR, "bedfloor"), (HWi - 0.002, FLOOR, "paint"), (HWi, FLOOR + 0.01, "paint"),
               (HWi, RAIL - rr, "paint")]
        for k in range(1, 4):
            a = math.pi / 2 * k / 3
            pts.append((HWi + rr - rr * math.cos(a), RAIL - rr + rr * math.sin(a), "paint"))
        pts.append((HWo - 0.05, RAIL, "paint"))
        for k in range(1, 4):
            a = math.pi / 2 * k / 3
            pts.append((HWo - 0.05 + 0.05 * math.sin(a), RAIL - 0.05 + 0.05 * math.cos(a), "paint"))
        for y in (1.02, 0.95, 0.86, 0.84, 0.70, 0.60):
            yy = max(y, yb + 0.03)
            x = HWo - 0.025 * ((0.86 - min(yy, 0.86)) / 0.36) ** 2
            if y in (0.86, 0.84) and yy == y:
                x += 0.007
            pts.append((x, yy, "molding" if y == 0.86 else "paint"))
        pts.append((HWo - 0.035, yb, "under"))
        pts.append((HWi, yb, "under"))
        return pts

    zs = stations(BED0, BED1, 0.06, B.arch_stations() + [BED0 + 0.01, BED1 - 0.01])
    secs = [bed_section(z) for z in zs]
    tags = [secs[0][j][2] for j in range(len(secs[0]) - 1)]
    P = [[(x, y, z) for x, y, _ in s] for s, z in zip(secs, zs)]

    def bed_mat(i, j):
        zc = (zs[i] + zs[i + 1]) / 2
        t = tags[j]
        if t == "molding":
            return "paint" if abs(zc - zr) < B.arch_r + 0.02 else "chrome"
        return {"under": "rubber"}.get(t, t)

    m.grid(P, bed_mat, sign=1.0, fix_x0=True)
    m.grid(mirror(P), bed_mat, sign=-1.0, fix_x0=True)
    # rear ends of the two walls
    s = secs[-1]
    wall = [(x, y, BED1) for x, y, _ in s[1:]]
    m.fan("paint", wall, (0, 0, 1))
    m.fan("paint", [(-x, y, z) for x, y, z in wall], (0, 0, 1))
    # bulkhead (front wall of the bed), tailgate, inner wheel houses, under-bed
    rb(m, "paint", (0, (0.50 + RAIL) / 2, BED0 + 0.035), (2 * HWo, RAIL - 0.50, 0.07), 0.02)
    TG0 = 0.63  # tailgate bottom (covers the rear sill down to the bumper)
    rb(m, "paint", (0, (TG0 + RAIL - 0.01) / 2, BED1 - 0.02), (2 * HWi - 0.01, RAIL - 0.01 - TG0, 0.045), 0.015)
    for y in (0.90, 1.03):
        rb(m, "paint", (0, y, BED1 + 0.004), (2 * HWi - 0.12, 0.025, 0.012), 0.006)
    rb(m, "chrome", (0, 1.08, BED1 + 0.006), (0.16, 0.035, 0.02), 0.008)
    for sx in (1, -1):
        rb(m, "paint", (sx * (HWi - 0.13), 0.84, zr), (0.27, 0.16, 2 * B.arch_r - 0.02), 0.05)
        arch_liner(m, B, zr, sx)
        # tall rear lamps on the wall ends
        rb(m, "chrome", (sx * 0.895, 0.83, BED1 + 0.012), (0.14, 0.30, 0.02), 0.01)
        rb(m, "red", (sx * 0.895, 0.86, BED1 + 0.022), (0.11, 0.20, 0.02), 0.008)
        rb(m, "lens", (sx * 0.895, 0.73, BED1 + 0.022), (0.11, 0.06, 0.02), 0.008)
    m.cbox("rubber", (0, 0.72, (BED0 + BED1) / 2), (2 * HWi, 0.15, BED1 - BED0 - 0.05), ch=0.01)

    # wheels, front liners, frame
    for side in (1, -1):
        for zc in B.axles:
            wheel(m, (side * B.wheel_x, B.wheel_cy, zc), side, B.tyre_R, B.tyre_W, B.rim_r, B.kind)
        arch_liner(m, B, B.axles[0], side)
    m.cbox("rubber", (0, 0.39, -0.95), (2 * (B.HW - B.liner_depth) - 0.02, 0.24, 3.0), ch=0.02)
    for sx in (1, -1):
        m.cbox("rubber", (sx * 0.45, 0.50, 1.4), (0.08, 0.18, 2.3), ch=0.01)

    ZF = B.ZF
    # front: chrome bar bumper, big chrome grille frame with round headlamps inside it
    rb(m, "chrome", (0, 0.56, ZF - 0.05), (2.0, 0.19, 0.10), 0.03, seg=2)
    rb(m, "chrome", (0, 0.84, ZF - 0.012), (1.66, 0.36, 0.035), 0.015)
    rb(m, "rubber", (0, 0.84, ZF - 0.025), (1.56, 0.29, 0.02), 0.005)
    for k in range(-3, 4):
        m.cbox("chrome", (k * 0.12, 0.84, ZF - 0.034), (0.022, 0.29, 0.014), ch=0.003)
    for y in (0.79, 0.89):
        m.cbox("chrome", (0, y, ZF - 0.036), (0.86, 0.02, 0.014), ch=0.003)
    for sx in (1, -1):
        rb(m, "chrome", (sx * 0.62, 0.84, ZF - 0.03), (0.30, 0.27, 0.02), 0.03)
        hl = [(0.0, 0.0, "chrome"), (0.112, 0.0, "chrome"), (0.105, 0.014, "chrome"), (0.092, 0.014, "lens"),
              (0.085, 0.022, "lens"), (0.05, 0.034, "lens"), (0.0, 0.037, "lens")]
        m.lathe(lambda t: t, hl, (sx * 0.62, 0.84, ZF - 0.035), axis="z", side=-1.0, segs=20)
        rb(m, "lens", (sx * 0.84, 0.70, ZF - 0.03), (0.10, 0.06, 0.02), 0.01)  # parking lamps
    plate(m, (0, 0.56, ZF - 0.102), 0.305, 0.152, -1.0)
    # rear step bumper + plate
    rb(m, "chrome", (0, 0.56, BED1 + 0.07), (1.96, 0.17, 0.14), 0.03, seg=2)
    plate(m, (0, 0.56, BED1 + 0.142), 0.305, 0.152, 1.0)

    # mirrors, door handles, wipers, fuel door
    for sx in (1, -1):
        side_mirror(m, sx, B.hwg, B.ybelt + 0.05, zA + 0.14, small=False)
        m.cbox("chrome", (sx * (B.HW - 0.01), 1.02, 0.12), (0.03, 0.03, 0.16), ch=0.008)
    for x in (-0.42, 0.14):
        m.cbox("rubber", (x, B.ybelt + 0.03, zA + 0.05), (0.50, 0.012, 0.02), ch=0.003, ry=-6)
    rb(m, "paint", (-(HWo + 0.004), 0.98, BED0 + 0.35), (0.02, 0.13, 0.13), 0.03)

    write_scene("car_pickup", "CarPickup", m,
                boxes=[((2.0, 0.92, 5.16), (0, 0.66, -0.02)), ((1.78, 0.68, 1.15), (0, 1.46, -0.27))],
                mats={"paint": "car_paint_harvest", "glass": "car_glass", "chrome": "car_chrome",
                      "rubber": "car_rubber", "white": "car_vinyl_cream", "lens": "car_lens",
                      "red": "car_taillight", "plate": "car_plate",
                      "bedfloor": "res://assets/library/textures/oak_wood_planks/oak_wood_planks.tres"},
                shadow=(2.9, 6.0),
                summary="Parked late-70s US pickup, faded harvest-gold with cream roof, open bed with "
                        "tailgate; 5.2 x 2.0 x 1.8 m, nose -Z; generated (gen_car.py); 2-box collider")


# ------------------------------------------------------------------------------------------------ pole

POLE_H = 9.0
ARM_Y = 8.35
ARM_X = -0.17          # crossarm bolted to the -X face of the pole, runs along Z
INSULATORS = (-1.05, -0.42, 1.05)
INS_TOP = ARM_Y + 0.055 + 0.16
TEL_Y, TEL_Z = 5.6, 0.16


def pole_mesh():
    m = Mesh()
    for s in ("wood", "galv", "insulator", "rubber"):
        m._g(s)
    # pole: slightly tapered, chamfered top
    prof = [(0.142, -0.3, "wood"), (0.14, 0.0, "wood"), (0.125, 4.5, "wood"), (0.11, POLE_H - 0.6, "wood"),
            (0.105, POLE_H - 0.01, "wood"), (0.08, POLE_H + 0.02, "wood"), (0.0, POLE_H + 0.02, "wood")]
    m.lathe(lambda t: t, prof, (0, 0, 0), axis="y", segs=14)
    # crossarm + braces
    m.cbox("wood", (ARM_X, ARM_Y, 0), (0.09, 0.11, 2.45), ch=0.008)
    for s in (1, -1):
        m.cbox("galv", (ARM_X + 0.02, ARM_Y - 0.33, s * 0.32), (0.012, 0.75, 0.04), ch=0.002, rx=s * 62)
    m.cbox("galv", (-0.115, ARM_Y, 0), (0.03, 0.13, 0.14), ch=0.004)
    # pin insulators (glass, ribbed)
    ins = [(0.0, 0.0, "galv"), (0.012, 0.0, "galv"), (0.012, 0.03, "insulator"), (0.045, 0.04, "insulator"),
           (0.05, 0.06, "insulator"), (0.04, 0.065, "insulator"), (0.042, 0.09, "insulator"),
           (0.034, 0.12, "insulator"), (0.03, 0.15, "insulator"), (0.012, 0.16, "insulator"), (0.0, 0.16, "insulator")]
    for z in INSULATORS:
        m.lathe(lambda t: t, ins, (ARM_X, ARM_Y + 0.055, z), axis="y", segs=10)
    # transformer can on the +Z face, with lid, bushings and hanger brackets
    tc = (0.0, 6.95, 0.42)
    can = [(0.0, 0.0, "galv"), (0.23, 0.0, "galv"), (0.24, 0.02, "galv"), (0.24, 0.78, "galv"), (0.25, 0.8, "galv"),
           (0.24, 0.84, "galv"), (0.12, 0.88, "galv"), (0.0, 0.9, "galv")]
    m.lathe(lambda t: t, can, tc, axis="y", segs=16)
    for dy in (0.18, 0.62):
        m.cbox("galv", (0, tc[1] + dy, 0.17), (0.08, 0.05, 0.08), ch=0.005)
    bush = [(0.0, 0.0, "insulator"), (0.03, 0.0, "insulator"), (0.03, 0.05, "insulator"), (0.04, 0.06, "insulator"),
            (0.025, 0.09, "insulator"), (0.035, 0.1, "insulator"), (0.02, 0.14, "insulator"), (0.0, 0.14, "insulator")]
    m.lathe(lambda t: t, bush, (0.08, tc[1] + 0.86, tc[2] + 0.05), axis="y", segs=8)
    m.lathe(lambda t: t, bush, (-0.08, tc[1] + 0.86, tc[2] + 0.05), axis="y", segs=8)
    # primary lead from the +Z insulator wire down to the bushing, cutout + ground wire down the pole
    m.tube("rubber", sag_pts((ARM_X, INS_TOP, 1.05), (0.08, tc[1] + 1.0, tc[2] + 0.05), 0.05, 8), 0.007)
    m.tube("rubber", sag_pts((-0.08, tc[1] + 1.0, tc[2] + 0.05), (-0.13, TEL_Y + 0.05, TEL_Z + 0.03), 0.15, 8), 0.009)
    m.cbox("galv", (0, 0.2 + 1.2, -0.151), (0.045, 2.4, 0.025), ch=0.004)   # ground-wire molding
    m.tube("rubber", [(0, 2.5, -0.143), (0, 4.5, -0.132), (0, ARM_Y - 0.6, -0.118)], 0.005)
    # telecom/secondary cable clamp
    m.cbox("galv", (0, TEL_Y, TEL_Z - 0.02), (0.06, 0.07, 0.06), ch=0.005)
    # pole steps, staggered
    for k in range(10):
        y = 2.6 + k * 0.42
        sgn = 1 if k % 2 == 0 else -1
        m.cbox("galv", (sgn * 0.17, y, 0), (0.2, 0.018, 0.018), ch=0.004)
    # tag plate
    m.cbox("galv", (-0.141, 1.7, 0.0), (0.006, 0.12, 0.08), ch=0.002)
    return m


def sag_pts(a, b, sag, n):
    out = []
    for k in range(n + 1):
        t = k / n
        p = [lerp(a[q], b[q], t) for q in range(3)]
        p[1] -= sag * 4 * t * (1 - t)
        out.append(tuple(p))
    return out


def span_mesh():
    m = Mesh()
    m._g("rubber")
    for z in INSULATORS:
        a = (ARM_X, INS_TOP - 0.01, z)
        b = (ARM_X + SPAN, INS_TOP - 0.01, z)
        m.tube("rubber", sag_pts(a, b, 0.55, 30), 0.01, sides=6)
    # lower telecom/secondary cable, heavier
    a = (0.0, TEL_Y, TEL_Z)
    m.tube("rubber", sag_pts(a, (SPAN, TEL_Y, TEL_Z), 0.45, 30), 0.016, sides=6)
    return m


# ------------------------------------------------------------------------------------------------ scenes

def mat_res(v):
    return v if v.startswith("res://") else RES_MAT + v + ".tres"


def shadow_png(path, w=64, h=128):
    """Soft rounded-rectangle contact shadow (white = no darkening) for a multiply-blend ground quad."""
    import struct
    import zlib
    rows = []
    for j in range(h):
        row = bytearray([0])
        for i in range(w):
            # signed distance to a rounded rectangle in normalised coords, then a soft falloff
            x = abs((i + 0.5) / w * 2 - 1)
            y = abs((j + 0.5) / h * 2 - 1)
            qx, qy = max(x - 0.62, 0.0) / 0.38, max(y - 0.80, 0.0) / 0.20
            d = math.sqrt(qx * qx + qy * qy)
            a = (1 - smooth(d) ** 0.7) * 0.72
            v = int(round(255 * (1 - a)))
            row += bytes((v, v, v))
        rows.append(bytes(row))
    raw = b"".join(rows)

    def chunk(t, d):
        return struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b"")
    with open(path, "wb") as fh:
        fh.write(png)


def write_scene(name, root_name, m, boxes, mats, summary, cyl=None, shadow=None):
    obj = os.path.join(MESHDIR, f"{name}.obj")
    m.write_obj(obj, name)
    s = Scene()
    mesh = s.ext_res("ArrayMesh", RES_MESH + f"{name}.obj", "mesh")
    ids = {k: s.ext_res("Material", mat_res(mats[k]), k) for k in m.order}
    props = {f"surface_material_override/{i}": ids[k] for i, k in enumerate(m.order)}
    s.node(root_name, "StaticBody3D", None, **{"metadata/summary": f'"{summary}"', "metadata/tris": m.tris()})
    s.node("Mesh", "MeshInstance3D", ".", mesh=mesh, **props)
    if shadow:
        sm = s.ext_res("Material", RES_MAT + "car_contact_shadow.tres", "shadow")
        s.node("ContactShadow", "MeshInstance3D", ".", position=(0, 0.02, 0), rotation_degrees=(-90, 0, 0),
               cast_shadow=0, mesh=s.quad(*shadow), **{"surface_material_override/0": sm})
    for k, (size, c) in enumerate(boxes):
        s.node(f"Collision{k}", "CollisionShape3D", ".", position=c, shape=s.shape_box(size))
    if cyl:
        r, hgt = cyl
        sh = s.sub_res("CylinderShape3D", "pole_shape", f"radius = {r}\nheight = {hgt}")
        s.node("Collision", "CollisionShape3D", ".", position=(0, hgt / 2, 0), shape=sh)
    with open(os.path.join(OUT, f"{name}.tscn"), "w") as fh:
        fh.write(s.text())
    print(f"{name}: {m.tris()} tris, surfaces {m.order}")


def poles():
    pm = pole_mesh()
    sm = span_mesh()
    pm.write_obj(os.path.join(MESHDIR, "utility_pole.obj"), "utility_pole")
    sm.write_obj(os.path.join(MESHDIR, "utility_wire_span.obj"), "utility_wire_span")
    mats = {"wood": "pole_wood", "galv": "pole_galv", "insulator": "pole_insulator", "rubber": "car_rubber"}
    summ = ("Wooden utility pole 9 m, crossarm, 3 insulators, transformer; child Span = wires 30 m to +X "
            "(meets next pole at +30 X); generated; cylinder collider")
    s = Scene()
    mesh = s.ext_res("ArrayMesh", RES_MESH + "utility_pole.obj", "mesh")
    smesh = s.ext_res("ArrayMesh", RES_MESH + "utility_wire_span.obj", "span")
    ids = {k: s.ext_res("Material", mat_res(mats[k]), k) for k in pm.order}
    s.node("UtilityPole", "StaticBody3D", None, **{"metadata/summary": f'"{summ}"',
                                                   "metadata/tris": pm.tris() + sm.tris(),
                                                   "metadata/span": SPAN})
    s.node("Mesh", "MeshInstance3D", ".", mesh=mesh,
           **{f"surface_material_override/{i}": ids[k] for i, k in enumerate(pm.order)})
    s.node("Span", "MeshInstance3D", ".", mesh=smesh, **{"surface_material_override/0": ids["rubber"]})
    sh = s.sub_res("CylinderShape3D", "pole_shape", "radius = 0.15\nheight = 9.0")
    s.node("Collision", "CollisionShape3D", ".", position=(0, 4.5, 0), shape=sh)
    with open(os.path.join(OUT, "utility_pole.tscn"), "w") as fh:
        fh.write(s.text())
    s = Scene()
    smesh = s.ext_res("ArrayMesh", RES_MESH + "utility_wire_span.obj", "span")
    wire = s.ext_res("Material", mat_res("car_rubber"), "wire")
    s.node("UtilityWireSpan", "MeshInstance3D", None, mesh=smesh, **{
        "surface_material_override/0": wire,
        "metadata/summary": '"Power + telecom wires for one 30 m pole span along +X, origin = the pole they leave '
                            '(same as utility_pole Span); generated; no collider"'})
    with open(os.path.join(OUT, "utility_wire_span.tscn"), "w") as fh:
        fh.write(s.text())
    print(f"utility_pole: {pm.tris()} tris; span {sm.tris()} tris")


if __name__ == "__main__":
    shadow_png(os.path.join(OUT, "materials", "car_contact_shadow.png"))
    which = sys.argv[1:] or ["sedan", "pickup", "pole"]
    if "sedan" in which:
        sedan()
    if "pickup" in which:
        pickup()
    if "pole" in which:
        poles()
