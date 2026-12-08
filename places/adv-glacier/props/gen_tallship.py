#!/usr/bin/env python3
"""gen_tallship: an old three-masted ship of about 1750-1800 (frigate / East Indiaman), intact, for adv-glacier
(frozen inside the ice cliff). Writes, next to this file:

  mesh/tallship.obj (+.mtl)              near mesh, surfaces in MATS order (wood, dark, rope, cloth, iron)
  mesh/tallship_far.obj (+.mtl)          far mesh, 2 surfaces (fwood, fcloth), flat colours
  mesh/tallship_lights.obj               the lit side gunports (node `Lights`)
  mesh/tallship_sternlights.obj          stern / quarter-gallery / quarterdeck windows, taffrail lanterns
                                         (node `SternLights`)
  tallship.tscn                          the prefab

Origin = keel bottom at midships; +Y up; bow toward +X; beam along Z. Metres. Run: python3 gen_tallship.py
"""
import math
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "assets" / "shared" / "props" / "generators"))
from meshkit import Mesh, add, sub, mul, norm, cross, dot, dist  # noqa: E402
from tscn import f as ff, v3  # noqa: E402

RES = "res://places/adv-glacier/props"
MATS = ["wood", "dark", "rope", "cloth", "iron"]

# ---- principal dimensions ---------------------------------------------------------------------------
WAIST, QD, POOP, FC = 7.5, 10.1, 12.3, 10.0       # deck heights (flat)
X_QD, X_POOP, X_FC = -6.0, -14.5, 10.0             # deck breaks (station x)
XAFT, XBOW = -19.0, 19.6                           # sternpost (at the keel) / stem head stations
KW, YK = 0.22, 0.45                                # keel half width, keel top (hull bottom)
BM, YMB = 5.5, 5.2                                 # max half beam and its height
RAKE = 0.16                                        # transom / sternpost rake (dx per dy, aft)
BUL = 0.25                                         # bulwark thickness
GAP0, GAP1, GAP_SIDE = 0.8, 3.2, -1                # entry port: a gap in the port (-Z) waist bulwark, sill at WAIST
FAT = 1.6                                          # far mesh: spars this much thicker (they go sub-pixel)


def with_gap(xs):
    return sorted(set(list(xs) + [GAP0, GAP1]))


def pieces(xs, side):
    """Split a station list at the entry port (on its side only): the stretches that keep the bulwark."""
    if side != GAP_SIDE or xs[0] >= GAP1 or xs[-1] <= GAP0:
        return [xs]
    xs = with_gap(xs)
    return [p for p in ([x for x in xs if x <= GAP0], [x for x in xs if x >= GAP1]) if len(p) >= 2]


STEM_H = 10.6                                      # forefoot curve height: stem meets the rail at XBOW


def clamp(v, a=0.0, b=1.0):
    return a if v < a else b if v > b else v


def lerp(a, b, t):
    return a + (b - a) * t


def ss(a, b, x):
    t = clamp((x - a) / (b - a))
    return t * t * (3 - 2 * t)


def sh(x):
    """Sheer rise of the side features (rails, wales, ports) above their midships height."""
    return 0.55 * ((x + 1) / 20.5) ** 2 if x > -1 else 0.75 * ((x + 1) / 18.0) ** 2


def ytop(x):
    """Top of the side (rail cap): waist rail, stepping up to the forecastle, quarterdeck and poop."""
    fore = (2.1 - 0.6 * max(0.0, sh(x) - sh(X_FC))) * ss(8.6, 10.0, x)   # forecastle rail ~1.1 m, low over the bow
    return 8.7 + sh(x) + 2.4 * ss(-4.6, -6.2, x) + 2.1 * ss(-13.3, -14.7, x) + fore


def ykeel(x):
    """Bottom of the hull planking at station x: flat keel, then the rounded forefoot up the stem."""
    if x <= 14.0:
        return YK
    u = clamp((x - 14.0) / 5.6)
    return YK + STEM_H * (1 - math.sqrt(1 - u * u))


def x_stem(y):
    if y <= YK:
        return 14.0
    t = clamp((y - YK) / STEM_H)
    return 14.0 + 5.6 * math.sqrt(max(0.0, 1 - (1 - t) ** 2))


def bplan(x, y):
    """Half breadth envelope in plan at height y (before the section shape)."""
    if x >= 3.0:
        xs = x_stem(y)
        if xs <= 3.0:
            return 0.0
        f = clamp((x - 3.0) / (xs - 3.0))
        pw = lerp(1.6, 2.2, ss(1.0, 7.0, y))
        q = lerp(0.62, 0.5, ss(1.0, 7.0, y))
        return BM * max(0.0, 1 - f ** pw) ** q
    if x <= X_QD:
        f = clamp((x - XAFT) / (X_QD - XAFT))
        ba = 3.9 * ss(2.0, 6.5, y)
        p = lerp(1.8, 0.5, ss(1.5, 6.5, y))
        g = (1 - (1 - f) ** 2) ** p
        return ba + (BM - ba) * g
    return BM


def sec(x, y):
    """Section shape factor: round bilge below the max beam, tumblehome above."""
    full = ss(XAFT, X_QD, x) if x < X_QD else (1 - ss(3.0, 16.0, x)) if x > 3.0 else 1.0
    if y <= YMB:
        n = lerp(1.7, 2.4, full)
        r = clamp((YMB - y) / (YMB - YK))
        return max(0.0, 1 - r ** n) ** (1 / n)
    t = 0.9 * ((y - YMB) / 3.5) ** 1.5 if y < 8.7 else 0.9 + 0.22 * (y - 8.7)
    return 1 - t / BM


def HB(x, y):
    return KW + max(0.0, bplan(x, y) - KW) * sec(x, y)


def X(xp, y):
    """Station -> world x, with the stern raked aft above the keel."""
    return xp - RAKE * y * ss(-12.0, XAFT, xp)


def P(xp, y, side, inset=0.0):
    return (X(xp, y), y, side * max(0.03, HB(xp, y) - inset))


def frame_at(xp, y, side):
    """Unit tangents along the hull (tx ~ +x, ty ~ up) and outward normal n at a hull point."""
    e = 0.02
    tx = norm(sub(P(xp + e, y, side), P(xp - e, y, side)))
    ty = norm(sub(P(xp, y + e, side), P(xp, y - e, side)))
    n = norm(cross(tx, ty))
    if n[2] * side < 0:
        n = mul(n, -1)
    return tx, ty, n


# ---- geometry helpers ---------------------------------------------------------------------------------
def grid_out(m, mat, rows, out, close_u=False, smooth=True):
    """meshkit grid, winding chosen so the middle quad's normal agrees with `out` (a vector)."""
    j = max(0, len(rows) // 2 - 1)
    i = max(0, len(rows[0]) // 2 - 1)
    a, b, c = rows[j][i], rows[j][i + 1], rows[j + 1][i + 1]
    n = cross(sub(b, a), sub(c, a))
    if dot(n, n) < 1e-14:
        a, b, c = rows[0][0], rows[0][1], rows[1][1]
        n = cross(sub(b, a), sub(c, a))
    m.grid(mat, rows, close_u=close_u, smooth=smooth, flip=dot(n, out) < 0)


def quad_out(m, mat, q, out):
    a, b, c, d = q
    if dot(cross(sub(b, a), sub(d, a)), out) < 0:
        q = (d, c, b, a)
    m.quad(mat, q)


def hexa(m, mat, C):
    """Eight corners C[ix][iy][iz] -> six outward quads."""
    cen = mul(add(add(add(C[0][0][0], C[1][1][1]), add(C[0][1][0], C[1][0][1])),
                  add(add(C[1][0][0], C[0][1][1]), add(C[0][0][1], C[1][1][0]))), 0.125)
    faces = [(C[0][0][0], C[0][1][0], C[0][1][1], C[0][0][1]), (C[1][0][0], C[1][1][0], C[1][1][1], C[1][0][1]),
             (C[0][0][0], C[1][0][0], C[1][0][1], C[0][0][1]), (C[0][1][0], C[1][1][0], C[1][1][1], C[0][1][1]),
             (C[0][0][0], C[1][0][0], C[1][1][0], C[0][1][0]), (C[0][0][1], C[1][0][1], C[1][1][1], C[0][1][1])]
    for q in faces:
        fc = mul(add(add(q[0], q[1]), add(q[2], q[3])), 0.25)
        quad_out(m, mat, q, sub(fc, cen))


def abox(m, mat, c, ax, ay, az, hx, hy, hz):
    """Oriented box: centre c, unit axes ax, ay, az, half sizes."""
    C = [[[add(c, add(add(mul(ax, sx * hx), mul(ay, sy * hy)), mul(az, sz * hz))) for sz in (-1, 1)]
          for sy in (-1, 1)] for sx in (-1, 1)]
    hexa(m, mat, C)


def box(m, mat, lo, hi):
    m.box(mat, lo, hi)


def seg_box(m, mat, a, b, hw, hh, up=(0, 1, 0)):
    """A square-ish timber from a to b (half width hw, half height hh)."""
    d = sub(b, a)
    L = math.sqrt(dot(d, d))
    ax = mul(d, 1 / L)
    if abs(dot(ax, up)) > 0.95:
        up = (1, 0, 0)
    az = norm(cross(ax, up))
    ay = cross(az, ax)
    abox(m, mat, mul(add(a, b), 0.5), ax, ay, az, L / 2, hh, hw)


def frame_of(t):
    ref = (0, 1, 0) if abs(t[1]) < 0.95 else (1, 0, 0)
    u = norm(cross(t, ref))
    return u, cross(u, t)


SCALE = [1.0]      # radius multiplier for spars, ropes and furled sails (FAT while building the far mesh)


def spar(m, mat, path, radii, sides=8, caps=True):
    """Round spar along a polyline, UVs with the grain along its length (grid rows run along the path)."""
    radii = [r * SCALE[0] for r in radii]
    rings = []
    ref = (0, 1, 0)
    for i, p in enumerate(path):
        t = norm(sub(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]))
        if abs(dot(t, ref)) > 0.95:
            ref = (1, 0, 0) if abs(t[0]) < 0.9 else (0, 0, 1)
        u = norm(cross(t, ref))
        v = cross(u, t)
        ref = v
        rings.append((p, u, v, radii[i]))
    rows = []
    for k in range(sides + 1):
        a = 2 * math.pi * (k % sides) / sides
        rows.append([add(p, add(mul(u, r * math.cos(a)), mul(v, r * math.sin(a)))) for p, u, v, r in rings])
    pos = m.surf[mat][0]
    n0 = len(pos)
    m.grid(mat, rows, smooth=True, flip=False)
    nrm = m.surf[mat][1]
    nu = len(path)
    for i in range(nu):
        i0, i1 = n0 + i, n0 + sides * nu + i
        nn = norm(add(nrm[i0], nrm[i1]))
        nrm[i0] = nn
        nrm[i1] = nn
    if caps:
        m.disc(mat, path[0], radii[0], sub(path[0], path[1]), sides)
        m.disc(mat, path[-1], radii[-1], sub(path[-1], path[-2]), sides)


def rope(m, a, b, r, sag=0.0, n=None, sides=4, mat="rope"):
    r *= SCALE[0]
    if sag <= 0:
        m.tube(mat, [a, b], r, sides=sides, caps=False)
        return
    n = n or 6
    pts = []
    for i in range(n + 1):
        t = i / n
        p = add(a, mul(sub(b, a), t))
        pts.append((p[0], p[1] - 4 * sag * t * (1 - t), p[2]))
    m.tube(mat, pts, r, sides=sides, caps=False)


def polyrope(m, pts, r, sides=3, mat="rope"):
    if len(pts) >= 2:
        m.tube(mat, pts, r, sides=sides, caps=False)


def lathe_ax(m, mat, base, axis, prof, sides=8, cap=True):
    axis = norm(axis)
    u, v = frame_of(axis)
    rows = []
    for r, s in prof:
        c = add(base, mul(axis, s))
        rows.append([add(c, add(mul(u, r * math.cos(2 * math.pi * k / sides)), mul(v, r * math.sin(2 * math.pi * k / sides))))
                     for k in range(sides)])
    j = max(1, len(rows) // 2)
    c0 = add(base, mul(axis, prof[j - 1][1]))
    a, b, c = rows[j - 1][0], rows[j - 1][1], rows[j][1]
    nn = cross(sub(b, a), sub(c, a))
    m.grid(mat, rows, close_u=True, smooth=True, flip=dot(nn, sub(a, c0)) < 0)
    if cap and prof[-1][0] > 0.01:
        m.disc(mat, add(base, mul(axis, prof[-1][1])), prof[-1][0], axis, sides)


def strip_slab(m, mat, inner, outer, hz):
    """A flat curved timber in the x-y plane: the strip between two polylines, extruded +-hz in z."""
    for s in (1, -1):
        rows = [[(p[0], p[1], s * hz) for p in inner], [(p[0], p[1], s * hz) for p in outer]]
        grid_out(m, mat, rows, (0, 0, s), smooth=False)
    for line, other in ((inner, outer), (outer, inner)):
        rows = [[(p[0], p[1], -hz) for p in line], [(p[0], p[1], hz) for p in line]]
        mid = len(line) // 2
        grid_out(m, mat, rows, (line[mid][0] - other[mid][0], line[mid][1] - other[mid][1], 0.0), smooth=False)
    for k in (0, -1):
        a, b = inner[k], outer[k]
        q = ((a[0], a[1], -hz), (b[0], b[1], -hz), (b[0], b[1], hz), (a[0], a[1], hz))
        o = inner[1 if k == 0 else -2]
        quad_out(m, mat, q, (inner[k][0] - o[0], inner[k][1] - o[1], 0.0))


def prism(m, mat, outline, y0, y1):
    """Vertical prism over a convex outline [(x, z)], both caps."""
    n = len(outline)
    cx = sum(p[0] for p in outline) / n
    cz = sum(p[1] for p in outline) / n
    for i in range(n):
        a, b = outline[i], outline[(i + 1) % n]
        quad_out(m, mat, ((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])),
                 ((a[0] + b[0]) / 2 - cx, 0, (a[1] + b[1]) / 2 - cz))
    for y, up in ((y1, 1), (y0, -1)):
        P_ = [(cx, y, cz)] + [(x, y, z) for x, z in outline]
        T = []
        for i in range(n):
            t = (0, 1 + i, 1 + (i + 1) % n)
            a, b, c = P_[t[0]], P_[t[1]], P_[t[2]]
            if cross(sub(b, a), sub(c, a))[1] * up < 0:
                t = (t[0], t[2], t[1])
            T.append(t)
        m.raw(mat, P_, T, smooth=False)


def window(L, m, c, tx, ty, n, w, h, mullions=(0, 0), frame=True, lid=None, far=False):
    """A lit window: emissive quad into L (a Mesh or None) at centre c on a surface (tangents tx, ty, outward n);
    a dark frame and mullions into m. lid: None, 'open' or 'closed' (gunport lids)."""
    if L is not None and lid != "closed":
        q = [add(c, add(mul(tx, sx * w / 2), add(mul(ty, sy * h / 2), mul(n, 0.04))))
             for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        quad_out(L, "light", q, n)
    if far:
        return
    fw = 0.08
    if frame:
        for sy in (-1, 1):
            abox(m, "dark", add(c, add(mul(ty, sy * (h / 2 + fw / 2)), mul(n, 0.05))), tx, ty, n, w / 2 + fw, fw / 2, 0.06)
        for sx in (-1, 1):
            abox(m, "dark", add(c, add(mul(tx, sx * (w / 2 + fw / 2)), mul(n, 0.05))), tx, ty, n, fw / 2, h / 2, 0.06)
    nv, nh = mullions
    for k in range(nv):
        off = (k + 1) / (nv + 1) - 0.5
        abox(m, "dark", add(c, add(mul(tx, off * w), mul(n, 0.06))), tx, ty, n, 0.025, h / 2, 0.025)
    for k in range(nh):
        off = (k + 1) / (nh + 1) - 0.5
        abox(m, "dark", add(c, add(mul(ty, off * h), mul(n, 0.06))), tx, ty, n, w / 2, 0.025, 0.025)
    if lid == "closed":
        abox(m, "dark", add(c, mul(n, 0.05)), tx, ty, n, w / 2 + 0.02, h / 2 + 0.02, 0.05)
    elif lid == "open":
        th = math.radians(112)
        hinge = add(c, add(mul(ty, h / 2 + fw), mul(n, 0.1)))
        d = add(mul(ty, -math.cos(th)), mul(n, math.sin(th)))
        pz = norm(cross(tx, d))
        abox(m, "dark", add(hinge, mul(d, h / 2 + 0.06)), tx, d, pz, w / 2 + 0.04, h / 2 + 0.06, 0.045)


# ---- the hull -----------------------------------------------------------------------------------------
def stations(n):
    out = []
    for i in range(n):
        s = i / (n - 1)
        s = 0.55 * s + 0.45 * (0.5 - 0.5 * math.cos(math.pi * s))
        out.append(XAFT + (XBOW - XAFT) * s)
    return out


def hull(m, far):
    xs = with_gap(stations(44 if far else 104))
    nv = 13 if far else 32
    vs = [j / (nv - 1) for j in range(nv)]

    def ycol(xp, v):
        y0, y1 = ykeel(xp), ytop(xp)
        return y0 + (y1 - y0) * v
    for side in (1, -1):
        for part in pieces(xs, side):
            rows = [[P(xp, ycol(xp, v), side) for xp in part] for v in vs]
            grid_out(m, "wood", rows, (0, 0, side))
    # entry port: the side below the sill, the sill, and the two jambs through the bulwark
    gx = [x for x in xs if GAP0 <= x <= GAP1]
    sd = GAP_SIDE
    rows = [[P(xp, lerp(ykeel(xp), WAIST, v), sd) for xp in gx] for v in vs]
    grid_out(m, "wood", rows, (0, 0, sd))
    grid_out(m, "dark", [[P(xp, WAIST, sd) for xp in gx], [P(xp, WAIST, sd, BUL + 0.02) for xp in gx]], (0, 1, 0), smooth=False)
    for xg, out in ((GAP0, 1), (GAP1, -1)):
        ys = [lerp(WAIST, ytop(xg), t / 3) for t in range(4)]
        grid_out(m, "dark", [[P(xg, y, sd), P(xg, y, sd, BUL)] for y in ys], (out, 0, 0), smooth=False)
    # transom: flat raked face closing the stern, rows matching the hull's aft column
    nz = 6 if far else 14
    rows = []
    for v in vs:
        y = ycol(XAFT, v)
        hb = HB(XAFT, y)
        rows.append([(X(XAFT, y), y, -hb + 2 * hb * k / (nz - 1)) for k in range(nz)])
    grid_out(m, "wood", rows, (-1, -RAKE, 0))
    # inner bulwarks (deck to rail) and the decks, per deck region
    regions = [(X_QD, X_FC, WAIST), (X_POOP, X_QD, QD), (XAFT + 0.28, X_POOP, POOP), (X_FC, XBOW - 0.35, FC)]
    for xa, xb, yd in regions:
        n = max(4, int((xb - xa) / (1.6 if far else 0.45)))
        rx = [xa + (xb - xa) * i / n for i in range(n + 1)]
        for side in (1, -1):
            for part in pieces(rx, side):
                rows = []
                for v in (0.0, 0.5, 1.0):
                    rows.append([P(xp, lerp(yd, ytop(xp), v), side, BUL) for xp in part])
                grid_out(m, "wood", rows, (0, 0, -side))
        nzd = 4 if far else 8
        rows = []
        for k in range(nzd + 1):
            t = -1 + 2 * k / nzd
            rows.append([(X(xp, yd), yd, t * max(0.03, HB(xp, yd) - BUL)) for xp in rx])
        grid_out(m, "wood", rows, (0, 1, 0))
    # rail cap along the whole side and across the taffrail
    rx0 = stations(36 if far else 80)
    for side in (1, -1):
        for rx in pieces(rx0, side):
            rows = [[P(xp, ytop(xp), side) for xp in rx], [P(xp, ytop(xp), side, BUL) for xp in rx]]
            rows = [[(p[0], p[1] + 0.06, p[2]) for p in r] for r in rows]
            rows2 = [[P(xp, ytop(xp), side) for xp in rx], rows[0]]
            grid_out(m, "dark", rows, (0, 1, 0), smooth=False)
            grid_out(m, "dark", rows2, (0, 0, side), smooth=False)
    yt = ytop(XAFT)
    hb = HB(XAFT, yt)
    xa = X(XAFT, yt)
    abox(m, "dark", (xa + BUL / 2, yt + 0.03, 0), (1, 0, 0), (0, 1, 0), (0, 0, 1), BUL / 2 + 0.03, 0.06, hb)
    # inner face of the taffrail above the poop deck
    rows = []
    for y in (POOP, yt):
        hb = HB(XAFT, y) - BUL
        rows.append([(X(XAFT, y) + 0.28, y, -hb + 2 * hb * k / 4) for k in range(5)])
    grid_out(m, "wood", rows, (1, 0, 0))
    # breastworks: the forward faces of the quarterdeck and poop, the after face of the forecastle
    for xp, y0, y1, out in ((X_QD, WAIST, QD, 1), (X_POOP, QD, POOP, 1), (X_FC, WAIST, FC, -1)):
        rows = []
        for y in (y0, (y0 + y1) / 2, y1):
            hb = HB(xp, y) - BUL
            rows.append([(X(xp, y), y, -hb + 2 * hb * k / 6) for k in range(7)])
        grid_out(m, "wood", rows, (out, 0, 0))


def side_bands(m, far):
    """Wales and mouldings: dark bands standing proud of the planking, following the sheer."""
    bands = [(4.3, 4.68, 0.08), (4.88, 5.22, 0.08), (6.72, 6.98, 0.06), (8.05, 8.18, 0.04)]
    if not far:
        bands.append((9.75, 9.9, 0.04))
    xs = with_gap(stations(40 if far else 90))
    for y0, y1, proud in bands:
        for side in (1, -1):
            runs = [[]]
            for xp in xs:
                a, b = y0 + sh(xp), y1 + sh(xp)
                if a <= ykeel(xp) + 0.02:
                    break
                if b > ytop(xp) - 0.1 or (side == GAP_SIDE and a > WAIST - 0.3 and GAP0 < xp < GAP1):
                    if runs[-1]:
                        runs.append([])
                    continue
                _, _, n0 = frame_at(xp, a, side)
                _, _, n1 = frame_at(xp, b, side)
                p0, p1 = P(xp, a, side), P(xp, b, side)
                runs[-1].append((p0, p1, add(p0, mul(n0, proud)), add(p1, mul(n1, proud))))
            for run in runs:
                if len(run) < 2:
                    continue
                r0, r1, ro0, ro1 = ([e[k] for e in run] for k in range(4))
                grid_out(m, "dark", [ro0, ro1], (0, 0, side))
                grid_out(m, "dark", [r1, ro1], (0, 1, 0), smooth=False)
                grid_out(m, "dark", [r0, ro0], (0, -1, 0), smooth=False)


def ports(m, L, far, rnd):
    """Gunports on the lower deck: 13 per side, ~2/3 open and lit (lids raised), the rest shut."""
    xs = [-13.6 + 2.2 * i for i in range(13)]
    lit = {}
    for side in (1, -1):
        order = list(range(13))
        rnd.shuffle(order)
        lit[side] = set(order[:9])
        for i, xp in enumerate(xs):
            y = 6.05 + sh(xp)
            tx, ty, n = frame_at(xp, y, side)
            c = P(xp, y, side)
            if i in lit[side]:
                window(L, m, c, tx, ty, n, 0.7, 0.6, lid="open", far=far)
            elif not far:
                window(None, m, c, tx, ty, n, 0.7, 0.6, lid="closed")
    return lit


def stern(m, SL, far):
    tn = norm((-1, -RAKE, 0))
    ty = norm((-RAKE, 1, 0))
    tz = (0, 0, 1)

    def tp(z, y):
        return (X(XAFT, y), y, z)
    rows = [(8.8, 6, 0.74, 1.2, (1, 2)), (11.2, 5, 0.7, 0.95, (1, 1))]
    for yc, nwin, w, h, mull in rows:
        sp = 0.98
        for k in range(nwin):
            z = (k - (nwin - 1) / 2) * sp
            window(SL, m, tp(z, yc), tz, ty, tn, w, h, mullions=mull, far=far)
        if far:
            continue
        # pilasters between windows and mouldings above/below the row
        for k in range(nwin + 1):
            z = (k - nwin / 2) * sp
            abox(m, "dark", add(tp(z, yc), mul(tn, 0.05)), tz, ty, tn, 0.07, h / 2 + 0.2, 0.07)
    hb = lambda y: HB(XAFT, y)  # noqa: E731
    for y, th, pr in ((7.75, 0.18, 0.14), (9.65, 0.14, 0.1), (10.45, 0.16, 0.12), (12.0, 0.14, 0.1), (13.0, 0.12, 0.08)):
        if far and y not in (7.75, 10.45):
            continue
        abox(m, "dark", add(tp(0, y), mul(tn, pr / 2)), tz, ty, tn, hb(y) + 0.02, th / 2, pr / 2 + 0.03)
    if not far:
        # stern walk below the great cabin windows: a floor, a low balustrade
        y = 7.92
        w = hb(y) - 0.35
        c = add(tp(0, y), (-0.45, 0, 0))
        abox(m, "dark", c, (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.5, 0.06, w)
        abox(m, "dark", add(c, (-0.42, 0.6, 0)), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.05, 0.04, w)
        k = 0
        z = -w + 0.1
        while z < w:
            abox(m, "dark", add(c, (-0.42, 0.3, z)), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.035, 0.27, 0.035)
            z += 0.5
            k += 1
    # quarter galleries: a two-tier glazed bay on each quarter with a drop below and a cupola above
    xc, hl = -17.55, 1.3
    ya, yb = 7.55, 12.25
    for side in (1, -1):
        z_in = HB(xc, yb) - 0.35
        z_out = HB(xc, ya) + 0.6
        C = [[[(X(xc + sx * hl, y), y, side * z) for z in (z_in, z_out)] for y in (ya, yb)] for sx in (-1, 1)]
        hexa(m, "wood", C)
        zo = side * (z_out + 0.0)
        for y in (8.75, 11.2):
            for k in (-1, 0, 1):
                xpp = xc + k * 0.8
                c = (X(xpp, y), y, zo)
                window(SL, m, c, (1, 0, 0), norm((-RAKE, 1, 0)), (0, 0, side), 0.56, 0.85 if y < 10 else 0.75,
                       mullions=(0, 1), far=far)
        for y, th, ex in ((ya, 0.2, 0.18), (9.85, 0.22, 0.14), (yb, 0.2, 0.2)):
            if far and y == 9.85:
                continue
            xm = X(xc, y)
            abox(m, "dark", (xm, y, side * (z_out + z_in) / 2), (1, 0, 0), (0, 1, 0), (0, 0, 1),
                 hl + ex, th / 2, (z_out - z_in) / 2 + ex)
        zc = side * (z_in + z_out) / 2 + side * 0.15
        lathe_ax(m, "dark", (X(xc, ya), ya - 0.1, zc), (0, -1, 0),
                 [(0.85, 0), (0.7, 0.45), (0.42, 0.9), (0.15, 1.35), (0.04, 1.6)], sides=6 if far else 10, cap=False)
        lathe_ax(m, "dark", (X(xc, yb), yb + 0.1, zc - side * 0.1), (0, 1, 0),
                 [(0.75, 0), (0.62, 0.35), (0.32, 0.75), (0.06, 1.05)], sides=6 if far else 10, cap=False)
    # taffrail lanterns (glass lit into SternLights)
    if SL is not None:
        yt = ytop(XAFT)
        for z, s in ((0.0, 1.25), (-2.1, 1.0), (2.1, 1.0)):
            yb_ = yt + (1.0 if z == 0 else 0.8)
            base = (X(XAFT, yt) - 0.05, yt, z)
            top = (base[0] - 0.25, yb_, z)
            if not far:
                seg_box(m, "iron", add(base, (0, 0.05, 0)), top, 0.05, 0.05)
            lathe_ax(SL, "light", top, (0, 1, 0), [(0.2 * s, 0), (0.32 * s, 0.15 * s), (0.34 * s, 0.6 * s), (0.25 * s, 0.75 * s)],
                     sides=6, cap=False)
            lathe_ax(m, "iron", add(top, (0, 0.75 * s, 0)), (0, 1, 0), [(0.3 * s, 0), (0.12 * s, 0.3 * s), (0.04, 0.45 * s)],
                     sides=6, cap=False)
            if not far:
                lathe_ax(m, "iron", add(top, (0, -0.1, 0)), (0, 1, 0), [(0.08, -0.2), (0.24 * s, 0.0), (0.22 * s, 0.1)],
                         sides=6, cap=True)


def keel_stem_rudder(m, far):
    box(m, "dark", (XAFT - 0.1, 0.0, -KW - 0.02), (14.2, YK + 0.12, KW + 0.02))
    # stem: a curved timber along the forefoot and stem, standing proud of the planking
    ys = [YK + (11.6 - YK) * (k / (8 if far else 20)) ** 0.8 for k in range((8 if far else 20) + 1)]
    inner = [(x_stem(y) - 0.25, y) for y in ys]
    outer = [(x_stem(y) + 0.3, y) for y in ys]
    inner[0] = (13.6, 0.0)
    outer[0] = (14.4, 0.0)
    strip_slab(m, "dark", inner, outer, KW + 0.03)
    # knee of the head: from the cutwater sweeping forward to carry the figurehead
    n = 6 if far else 14
    inner, outer = [], []
    for k in range(n + 1):
        t = k / n
        y = lerp(3.0, 9.25, t)
        inner.append((x_stem(y) + 0.25, y))
        p0, p1, p2 = (x_stem(3.0) + 0.25, 3.0), (22.6, 5.3), (22.9, 9.25)
        bx = (1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * p1[0] + t * t * p2[0]
        by = (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * p1[1] + t * t * p2[1]
        outer.append((bx, by))
    strip_slab(m, "dark", inner, outer, 0.2)
    # figurehead: a cloaked figure leaning out over the cutwater
    lathe_ax(m, "wood", (22.55, 9.05, 0), (math.sin(math.radians(38)), math.cos(math.radians(38)), 0),
             [(0.24, 0), (0.36, 0.35), (0.38, 0.8), (0.31, 1.25), (0.25, 1.45), (0.12, 1.6), (0.16, 1.68),
              (0.2, 1.86), (0.17, 2.06), (0.02, 2.22)], sides=6 if far else 10, cap=False)
    if not far:
        # beakhead platform and head rails
        prism(m, "dark", [(19.3, -1.0), (21.9, -0.3), (21.9, 0.3), (19.3, 1.0)], 8.95, 9.1)
        for side in (1, -1):
            for dy, r in ((0.0, 0.09), (-0.7, 0.08)):
                a = P(17.4, 9.9 + dy, side)
                c = (22.4, 9.75 + dy * 0.5, side * 0.24)
                b = (20.6, 9.1 + dy, side * 1.3)
                pts = []
                for k in range(9):
                    t = k / 8
                    pts.append(tuple((1 - t) ** 2 * a[i] + 2 * t * (1 - t) * b[i] + t * t * c[i] for i in range(3)))
                m.tube("dark", pts, r, sides=5, caps=False)
    # sternpost and rudder
    yt = 7.4
    a, b = (X(XAFT, 0.0) - 0.15, 0.0, 0), (X(XAFT, yt) - 0.15, yt, 0)
    seg_box(m, "dark", a, b, KW + 0.02, 0.22, up=(-1, 0, 0))
    ax = norm(sub(b, a))
    aft = norm((-1.0, -RAKE, 0.0))
    h0 = add(a, mul(aft, 0.36))
    h1 = add(b, mul(aft, 0.36))
    inner = [add(h0, mul(ax, 0.15)), add(h0, mul(sub(h1, h0), 0.5)), add(h1, mul(ax, 0.4))]
    outer = [add(inner[0], mul(aft, 1.7)), add(inner[1], mul(aft, 1.15)), add(inner[2], mul(aft, 0.55))]
    strip_slab(m, "dark", [(p[0], p[1]) for p in inner], [(p[0], p[1]) for p in outer], 0.2)
    if not far:
        for k in range(5):
            t = 0.12 + 0.19 * k
            c = add(add(h0, mul(sub(h1, h0), t)), mul(aft, 0.5))
            abox(m, "iron", c, aft, ax, (0, 0, 1), 0.55, 0.06, 0.22)


# ---- masts, yards, sails -------------------------------------------------------------------------------
class Mast:
    def __init__(self, name, x0, H, rake_deg, deck, yards):
        self.name, self.x0, self.H, self.deck = name, x0, H, deck
        r = math.radians(rake_deg)
        self.a = (-math.sin(r), math.cos(r), 0.0)
        self.f = (math.cos(r), math.sin(r), 0.0)
        self.R0 = 0.0135 * H
        self.fwd_top = self.R0 * 1.4
        self.fwd_tg = self.fwd_top + self.R0 * 0.72
        self.yards = yards        # list of (frac of H, length frac of H, which spar: 0 lower 1 top 2 tg)

    def pt(self, s, fwd=0.0, z=0.0):
        p = add((self.x0, WAIST, 0.0), add(mul(self.a, s), mul(self.f, fwd)))
        return (p[0], p[1], z)

    def spar_fwd(self, which):
        return (0.0, self.fwd_top, self.fwd_tg)[which]

    def spar_r(self, which, s):
        H, R = self.H, self.R0
        if which == 0:
            return lerp(R, 0.8 * R, clamp(s / (0.56 * H)))
        if which == 1:
            return lerp(0.56 * R, 0.4 * R, clamp((s - 0.455 * H) / (0.385 * H)))
        return lerp(0.3 * R, 0.12 * R, clamp((s - 0.8 * H) / (0.2 * H)))

    def top_y(self):
        return self.pt(0.48 * self.H)[1]


MASTS = [
    Mast("fore", 11.0, 30.0, 1.5, FC, [(0.455, 0.72, 0), (0.68, 0.53, 1), (0.885, 0.33, 2)]),
    Mast("main", -1.0, 34.0, 2.5, WAIST, [(0.455, 0.72, 0), (0.68, 0.53, 1), (0.885, 0.33, 2)]),
    Mast("mizzen", -12.0, 24.0, 3.5, QD, [(0.455, 0.66, 0), (0.70, 0.47, 1)]),
]


def yard_geom(M, frac, lfrac, which, tilt=0.0):
    s = frac * M.H
    L = lfrac * M.H
    fwd = M.spar_fwd(which) + M.spar_r(which, s) + 0.012 * L + 0.05
    c = M.pt(s, fwd)
    return c, L, tilt


def yard_pts(c, L, tilt, n=9, off=(0, 0, 0)):
    a = math.radians(tilt)
    pts = []
    for k in range(n):
        z = -L / 2 + L * k / (n - 1)
        pts.append(add(add(c, off), (0.0, z * math.sin(a), z * math.cos(a))))
    return pts


def yard_r(L, n=9):
    rc = 0.0088 * L + 0.02
    return [rc * (1 - 0.55 * abs(2 * k / (n - 1) - 1) ** 1.6) for k in range(n)]


def furled(m, c, L, tilt, rnd, far):
    n = 5 if far else 11
    pts = yard_pts(c, L * 0.86, tilt, n, off=(0.14, 0.16 + 0.004 * L, 0))
    rb0 = (0.011 * L + 0.09) * (1.25 if far else 1.0)
    rs = []
    for k in range(n):
        u = abs(2 * k / (n - 1) - 1)
        rs.append(max(0.08, rb0 * (1 - 0.62 * u * u) * (1 + (0 if far else rnd.uniform(-0.12, 0.12)))))
    pts = [(p[0] + (0 if far else rnd.uniform(-0.04, 0.04)), p[1] - (0 if far else rnd.uniform(0, 0.06)), p[2]) for p in pts]
    m.tube("cloth", pts, rs, sides=4 if far else 7, caps=True)


def cloth(m, top_pts, hang, rnd, far, billow=0.7, narrow=0.1, holes=0.05, tear=None, fwd=(1, 0, 0)):
    """A loose, torn sail hanging from a row of points. hang[i]: drop of column i (ragged foot)."""
    nu = len(top_pts)
    nv = 4 if far else 12
    Pp, T = [], []
    idx = {}
    cz = sum(p[2] for p in top_pts) / nu
    for i, p in enumerate(top_pts):
        u = i / (nu - 1)
        prof = 1 - abs(2 * u - 1) ** 2
        for j in range(nv):
            t = j / (nv - 1)
            y = p[1] - hang[i] * t
            z = p[2] + (cz - p[2]) * narrow * t
            bel = billow * math.sin(math.pi * min(1.0, t * 1.2)) * prof
            wr = 0 if far else 0.12 * math.sin(3.1 * z + 2.3 * y) + rnd.uniform(-0.04, 0.04)
            q = add((p[0], y, z), mul(fwd, -bel + wr))
            idx[(i, j)] = len(Pp)
            Pp.append(q)
    for i in range(nu - 1):
        if tear is not None and i == tear:
            continue
        for j in range(nv - 1):
            if not far and j > 1 and rnd.random() < holes:
                continue
            a, b, c, d = idx[(i, j)], idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]
            T += [(a, b, c), (a, c, d)]
    m.raw("cloth", Pp, T, U=[(p[2], p[1]) for p in Pp], smooth=True)


def ragged_hang(n, base, rnd, far, jag=0.35):
    out = []
    v = 1.0
    for i in range(n):
        v = clamp(0.6 * v + 0.4 * rnd.uniform(1 - jag * 1.6, 1.0), 0.25, 1.0)
        out.append(base * v)
    return out


def rig(m, far, rnd):
    """Masts, tops, yards, sails, and rigging. Returns the points the collider writer needs."""
    sides = 6 if far else 12
    info = {}
    rr = 0.04 if far else 0.05      # standing rigging radius (far: thin, few sides)
    rs_ = 3 if far else 4
    for M in MASTS:
        H, R = M.H, M.R0
        # lower mast, topmast, topgallant (+ pole)
        s0 = (M.deck - WAIST) - 0.2
        segs = [(0, s0, 0.56 * H), (1, 0.455 * H, 0.84 * H), (2, 0.8 * H, 1.0 * H)]
        for which, sa, sb in segs:
            n = 3 if far else 6
            ss_ = [sa + (sb - sa) * k / n for k in range(n + 1)]
            pts = [M.pt(s, M.spar_fwd(which)) for s in ss_]
            spar(m, "dark", pts, [M.spar_r(which, s) for s in ss_], sides=sides if which == 0 else max(5, sides - 4))
        # top (platform), caps, crosstrees
        ty = M.top_y()
        tc = M.pt(0.48 * H, 0.6 * R)
        TX, TZ = 0.095 * H, 0.135 * H
        # convex order around: start aft-left, go around
        outline = [(tc[0] - 0.42 * TX, -TZ / 2)] + [
            (tc[0] + 0.12 * TX + 0.46 * TX * math.sin(math.pi * k / 8), -TZ / 2 * math.cos(math.pi * k / 8))
            for k in range(1, 8)] + [(tc[0] - 0.42 * TX, TZ / 2)]
        if far:
            outline = [outline[0], outline[3], outline[5], outline[-1]]
        prism(m, "dark", outline, ty - 0.12, ty + 0.1)
        if not far:
            # rim rail around the top
            pts = [(x, ty + 0.75, z) for x, z in outline[1:-1]]
            m.tube("dark", pts, 0.05, sides=4, caps=False)
            for x, z in outline[1:-1:2]:
                m.tube("dark", [(x, ty + 0.1, z), (x, ty + 0.75, z)], 0.04, sides=4, caps=False)
        for s, fa, fb, hz in ((0.56 * H, -R, M.fwd_top + 0.56 * R, 1.25 * R), (0.84 * H, M.fwd_top - 0.4 * R, M.fwd_tg + 0.3 * R, 0.6 * R)):
            c = M.pt(s, (fa + fb) / 2)
            abox(m, "dark", (c[0], c[1] + 0.12, 0), M.f, M.a, (0, 0, 1), (fb - fa) / 2 + 0.06, 0.18 + 0.006 * H, hz)
        ct = M.pt(0.795 * H, M.fwd_top)
        CL = 0.085 * H
        for dx in (-0.35, 0.35):
            abox(m, "dark", add(ct, mul(M.f, dx)), M.f, M.a, (0, 0, 1), 0.08, 0.08, CL / 2)
        if not far:
            for dz in (-0.25, 0.25):
                abox(m, "dark", add(ct, (0, 0.16, dz)), M.f, M.a, (0, 0, 1), 0.7, 0.08, 0.07)
        info[M.name] = {"top_y": ty, "TX": TX, "TZ": TZ, "tc": tc, "ct": ct, "CL": CL}

        # yards and furled sails
        info[M.name]["yards"] = []
        for k, (frac, lf, which) in enumerate(M.yards):
            tilt = 0.0
            if M.name == "main" and which == 2:
                tilt = 7.0          # the main topgallant yard has slipped its lift: cockbilled
            c, L, tilt = yard_geom(M, frac, lf, which, tilt)
            n = 5 if far else 9
            spar(m, "dark", yard_pts(c, L, tilt, n), yard_r(L, n), sides=4 if far else 7, caps=not far)
            loose = (M.name == "fore" and which == 1)
            bare = (M.name == "mizzen" and which == 0)
            if not loose and not bare:
                furled(m, c, L, tilt, rnd, far)
            info[M.name]["yards"].append((c, L, tilt, which, frac))
            if not far:
                # footropes and stirrups
                for sd in (1, -1):
                    a = add(c, (0.08, -0.12, sd * 0.5))
                    b = add(c, (0.08, -0.12 + sd * (L / 2 - 0.4) * math.sin(math.radians(tilt)), sd * (L / 2 - 0.4)))
                    rope(m, a, b, 0.03, sag=0.75, n=7, sides=3)
        # standing rigging ------------------------------------------------------------------------
        # channel on each side, shrouds fanned along it, ratlines
        yc = (8.3 if M.name != "mizzen" else 10.55) + sh(M.x0)
        sc = H / 34.0
        offs = [0.9, 0.1, -0.7, -1.5, -2.3, -3.1]
        if M.name == "mizzen":
            offs = offs[:5]
        offs = [o * sc for o in offs]
        head_s = 0.465 * H
        info[M.name]["feet"] = {}
        for sd in (1, -1):
            xa, xb = M.x0 + offs[0] + 0.7, M.x0 + offs[-1] - 1.4
            pa, pb = P(xa, yc, sd), P(xb, yc, sd)
            _, _, n = frame_at((xa + xb) / 2, yc, sd)
            o = norm((0.0, 0.0, n[2]))
            tx = norm(sub(pa, pb))
            if not far:
                abox(m, "dark", add(mul(add(pa, pb), 0.5), mul(o, 0.3)), tx, (0, 1, 0), o, dist(pa, pb) / 2, 0.08, 0.45)
            feet = []
            for k, ox in enumerate(offs):
                xp = M.x0 + ox
                p = P(xp, yc, sd)
                foot = add(p, add(mul(o, 0.68), (0, 0.42, 0)))
                feet.append(foot)
                if not far:
                    abox(m, "dark", foot, tx, (0, 1, 0), o, 0.16, 0.18, 0.07)
                    abox(m, "iron", add(p, add(mul(o, 0.6), (0, -0.4, 0))), tx, (0, 1, 0), o, 0.04, 0.55, 0.03)
            info[M.name]["feet"][sd] = feet
            head = M.pt(head_s, 0.0, sd * R * 0.85)
            shrouds = feet if not far else feet[::2]
            for foot in shrouds:
                rope(m, foot, head, rr, sides=rs_)
            if not far:
                y = feet[0][1] + 0.6
                yh = head[1] - 2.0
                while y < yh:
                    pts = []
                    for foot in feet:
                        t = (y - foot[1]) / (head[1] - foot[1])
                        pts.append(add(foot, mul(sub(head, foot), t)))
                    polyrope(m, pts, 0.022)
                    y += 0.45
            # futtock shrouds
            topfeet = []
            for k in range(4):
                x = tc[0] - 0.4 * TX + 0.27 * TX * k
                topfeet.append((x, ty + 0.12, sd * (TZ / 2 - 0.12)))
            if not far:
                for tf in topfeet:
                    rope(m, (tf[0], ty - 0.1, tf[2]), M.pt(0.425 * H, 0.0, sd * R), 0.035, sides=3)
            # topmast shrouds (with ratlines)
            thead = M.pt(0.785 * H, M.fwd_top, sd * 0.5 * R)
            for tf in (topfeet if not far else topfeet[::3]):
                rope(m, tf, thead, rr * 0.8, sides=rs_)
            if not far:
                y = ty + 0.6
                while y < thead[1] - 1.2:
                    pts = []
                    for tf in topfeet:
                        t = (y - tf[1]) / (thead[1] - tf[1])
                        pts.append(add(tf, mul(sub(thead, tf), t)))
                    polyrope(m, pts, 0.02)
                    y += 0.45
            # topgallant shrouds from the crosstree ends
            gh = M.pt(0.965 * H, M.fwd_tg, sd * 0.2 * R)
            for dx in ((-0.35, 0.35) if not far else (0.0,)):
                rope(m, add(ct, add(mul(M.f, dx), (0, 0.05, sd * CL / 2))), gh, rr * 0.6, sides=3)
            # backstays to the after end of the channel
            for s, fwdv, xo in ((0.80 * H, M.fwd_top, -1.1), (0.965 * H, M.fwd_tg, -1.9)):
                xp = M.x0 + offs[-1] + xo * sc
                foot = add(P(xp, yc, sd), add(mul(o, 0.6), (0, 0.3, 0)))
                rope(m, foot, M.pt(s, fwdv, sd * 0.3 * R), rr * 0.9, sides=rs_)
            # lifts from the yardarms to the cap above
            if not far:
                for c, L, tilt, which, frac in info[M.name]["yards"]:
                    arm = add(c, (0.0, sd * (L / 2 - 0.3) * math.sin(math.radians(tilt)), sd * (L / 2 - 0.3) * math.cos(math.radians(tilt))))
                    cap_s = (0.56 * H, 0.84 * H, 0.975 * H)[which]
                    rope(m, arm, M.pt(cap_s, M.spar_fwd(which), sd * 0.3), 0.035, sides=3)
    return info


def bowsprit(m, far, rnd):
    d = (math.cos(math.radians(25)), math.sin(math.radians(25)), 0.0)
    up = (-d[1], d[0], 0.0)
    B0 = (15.0, 9.6, 0.0)

    def bs(t, o=0.0):
        return add(add(B0, mul(d, t)), mul(up, o))
    n = 3 if far else 6
    spar(m, "dark", [bs(12.5 * k / n) for k in range(n + 1)], [lerp(0.44, 0.3, k / n) for k in range(n + 1)],
         sides=6 if far else 12)
    J0 = 8.6
    spar(m, "dark", [bs(J0 + 10.2 * k / n, 0.62) for k in range(n + 1)], [lerp(0.22, 0.09, k / n) for k in range(n + 1)],
         sides=5 if far else 8)
    abox(m, "dark", bs(12.35, 0.3), d, up, (0, 0, 1), 0.2, 0.62, 0.36)
    # spritsail yard under the bowsprit, furled
    c = bs(10.0, -0.65)
    L = 15.0
    spar(m, "dark", yard_pts(c, L, 0, 5 if far else 9), yard_r(L, 5 if far else 9), sides=4 if far else 7, caps=not far)
    furled(m, add(c, (0, -0.5, 0)), L, 0.0, rnd, far)
    # dolphin striker and the bowsprit's own rigging
    ds0 = bs(12.1, -0.3)
    ds1 = add(ds0, (0.25, -2.3, 0))
    m.tube("dark", [ds0, ds1], 0.08, sides=5, caps=False)
    rr = 0.06 if not far else 0.05
    sides = 4 if not far else 3
    rope(m, bs(J0 + 10.0, 0.62), ds1, rr, sides=sides)
    for sd in (1, -1):
        rope(m, ds1, P(18.2, 8.6, sd), rr * 0.8, sides=sides)
        if not far:
            rope(m, bs(6.0), P(17.6, 7.6, sd), rr, sides=sides)
            rope(m, bs(9.0), P(18.6, 9.4, sd), rr * 0.8, sides=sides)
    for t, kp in ((4.6, (21.2, 5.0)), (6.4, (21.9, 6.3))):
        if far and t > 5:
            continue
        rope(m, bs(t), (kp[0], kp[1], 0), rr * 1.3, sides=sides)
    return bs, J0


def stays(m, far, info, bs, J0):
    F, Mn, Mz = MASTS
    rr = 1.0 if not far else 0.8
    sides = 4 if not far else 3

    def s(M, frac, which=0):
        return M.pt(frac * M.H, M.spar_fwd(which) + (M.spar_r(which, frac * M.H) if which else M.R0))
    L = [
        (s(F, 0.535), bs(4.8), 0.1, 0.0), (s(F, 0.53), bs(6.2), 0.08, 0.0),
        (s(F, 0.815, 1), bs(12.0), 0.07, 0.0), (s(F, 0.81, 1), bs(J0 + 4.0, 0.62), 0.06, 0.1),
        (s(F, 0.965, 2), bs(J0 + 9.8, 0.62), 0.05, 0.05),
        (s(Mn, 0.535), F.pt(F.deck - WAIST + 0.8, -F.R0), 0.1, 0.0), (s(Mn, 0.53), F.pt(F.deck - WAIST + 0.5, -F.R0, 0), 0.08, 0.0),
        (s(Mn, 0.815, 1), F.pt(0.48 * F.H, 1.0), 0.07, 0.0),
        (s(Mn, 0.965, 2), F.pt(0.795 * F.H, F.fwd_top), 0.05, 0.0),
        (s(Mz, 0.535), Mn.pt(1.8, -Mn.R0), 0.08, 0.0),
        (s(Mz, 0.815, 1), Mn.pt(0.47 * Mn.H, -Mn.R0), 0.06, 0.0),
        (s(Mz, 0.965, 2), Mn.pt(0.78 * Mn.H, Mn.fwd_top - 0.3), 0.045, 0.0),
    ]
    for a, b, r, sag in L:
        rope(m, a, b, r * rr, sag=sag, sides=sides)


def running(m, info, rnd):
    """Braces, gaff gear, a few broken lines hanging (near only)."""
    F, Mn, Mz = MASTS

    def arm(c, L, tilt, sd):
        a = math.radians(tilt)
        return add(c, (0.0, sd * (L / 2 - 0.25) * math.sin(a), sd * (L / 2 - 0.25) * math.cos(a)))
    targets = {
        ("fore", 0): lambda sd: P(3.6, ytop(3.6), sd),
        ("fore", 1): lambda sd: Mn.pt(0.47 * Mn.H, 0, sd * 1.6),
        ("fore", 2): lambda sd: Mn.pt(0.78 * Mn.H, Mn.fwd_top, sd * 0.4),
        ("main", 0): lambda sd: P(-10.5, ytop(-10.5), sd),
        ("main", 1): lambda sd: Mz.pt(0.47 * Mz.H, 0, sd * 1.2),
        ("main", 2): lambda sd: Mz.pt(0.8 * Mz.H, Mz.fwd_top, sd * 0.3),
        ("mizzen", 0): lambda sd: Mn.pt(0.2 * Mn.H, 0, sd * 0.5),
        ("mizzen", 1): lambda sd: Mn.pt(0.42 * Mn.H, 0, sd * 0.5),
    }
    for M in MASTS:
        for c, L, tilt, which, frac in info[M.name]["yards"]:
            for sd in (1, -1):
                if M.name == "fore" and which == 1 and sd == 1:
                    continue      # this brace has parted (the loose topsail)
                rope(m, arm(c, L, tilt, sd), targets[(M.name, which)](sd), 0.035, sag=0.35, n=6, sides=3)
    # broken lines hanging from yardarms
    for (mn, k, sd, length) in (("main", 0, 1, 7.5), ("fore", 1, 1, 9.0), ("main", 1, -1, 5.5), ("mizzen", 1, 1, 6.0)):
        c, L, tilt, which, frac = info[mn]["yards"][k]
        a = arm(c, L, tilt, sd)
        pts = [add(a, (0.15 * math.sin(i * 1.3) * (i / 6), -length * i / 6, 0.2 * (i / 6) ** 2 * sd)) for i in range(7)]
        polyrope(m, pts, 0.03)


def gaff_boom(m, far, rnd):
    Mz = MASTS[2]
    jaw = Mz.pt(0.39 * Mz.H, -Mz.R0 - 0.05)
    g = (-math.cos(math.radians(38)), math.sin(math.radians(38)), 0.0)
    gl = 10.0
    peak = add(jaw, mul(g, gl))
    n = 3 if far else 6
    spar(m, "dark", [add(jaw, mul(g, gl * k / n)) for k in range(n + 1)], [lerp(0.17, 0.1, k / n) for k in range(n + 1)],
         sides=5 if far else 8)
    bj = Mz.pt(QD - WAIST + 4.3, -Mz.R0 - 0.05)
    bd = norm((-1.0, 0.05, 0.0))
    bl = 11.5
    bend = add(bj, mul(bd, bl))
    spar(m, "dark", [add(bj, mul(bd, bl * k / n)) for k in range(n + 1)], [lerp(0.2, 0.15, k / n) for k in range(n + 1)],
         sides=5 if far else 8)
    # torn spanker remnant hanging from the gaff
    nu = 5 if far else 11
    top = [add(jaw, mul(g, (0.3 + 0.62 * gl) * i / (nu - 1) + 0.3)) for i in range(nu)]
    top = [add(p, (0, -0.15, 0)) for p in top]
    hang = []
    hv = ragged_hang(nu, 1.0, rnd, far, jag=0.45)
    for i, p in enumerate(top):
        full = p[1] - (bj[1] + 0.3)
        hang.append(max(0.6, full * (0.85 - 0.55 * i / (nu - 1)) * hv[i]))
    cloth(m, top, hang, rnd, far, billow=0.35, narrow=0.0, holes=0.06, fwd=(0, 0, 1))
    if not far:
        rope(m, peak, Mz.pt(0.8 * Mz.H, Mz.fwd_top), 0.035, sides=3)
        rope(m, add(jaw, mul(g, gl * 0.5)), Mz.pt(0.5 * Mz.H, 0), 0.035, sides=3)
        for sd in (1, -1):
            rope(m, peak, P(XAFT + 0.4, ytop(XAFT + 0.4), sd), 0.035, sag=0.25, sides=3)
        rope(m, bend, (X(XAFT + 0.3, POOP), POOP + 1.0, 0), 0.04, sides=3)
        rope(m, bend, Mz.pt(0.36 * Mz.H, 0), 0.035, sides=3)
    return bj, bend


def loose_topsail(m, far, rnd, info):
    """The fore topsail: loosed, hanging torn from its yard, one sheet gone."""
    c, L, tilt, which, frac = info["fore"]["yards"][1]
    nu = 6 if far else 16
    top = [add(c, (0.3, -0.05, -L * 0.45 + L * 0.9 * i / (nu - 1))) for i in range(nu)]
    course_y = info["fore"]["yards"][0][0][1]
    drop = (c[1] - course_y) * 0.95
    hang = ragged_hang(nu, drop, rnd, far)
    # torn short at the starboard clew (the parted brace side)
    for i in range(nu):
        u = i / (nu - 1)
        if u > 0.7:
            hang[i] *= 1 - 0.55 * (u - 0.7) / 0.3
    cloth(m, top, hang, rnd, far, billow=0.9, narrow=0.18, holes=0.07, tear=None if far else int(nu * 0.62), fwd=(-1, 0, 0))


def deck_furniture(m, far):
    if far:
        return
    # hatch coamings with gratings
    for x0, x1, hz in ((1.0, 3.4, 1.3), (6.3, 7.9, 1.0)):
        for sz in (-1, 1):
            box(m, "dark", (x0, WAIST, sz * hz - 0.08), (x1, WAIST + 0.36, sz * hz + 0.08))
        for xx in (x0, x1):
            box(m, "dark", (xx - 0.08, WAIST, -hz), (xx + 0.08, WAIST + 0.36, hz))
        box(m, "iron", (x0 + 0.08, WAIST + 0.2, -hz + 0.08), (x1 - 0.08, WAIST + 0.26, hz - 0.08))
        k = x0 + 0.3
        while k < x1 - 0.1:
            box(m, "dark", (k - 0.03, WAIST + 0.26, -hz + 0.08), (k + 0.03, WAIST + 0.33, hz - 0.08))
            k += 0.25
    # capstan
    lathe_ax(m, "dark", (5.0, WAIST, 0), (0, 1, 0), [(0.62, 0), (0.62, 0.12), (0.42, 0.2), (0.36, 0.7), (0.42, 0.85),
                                                     (0.7, 0.9), (0.7, 1.12), (0.5, 1.18)], sides=12)
    # bitts abaft the foremast
    for sz in (-0.8, 0.8):
        box(m, "dark", (9.3, WAIST, sz - 0.16), (9.62, WAIST + 1.1, sz + 0.16))
    box(m, "dark", (9.28, WAIST + 0.75, -1.15), (9.64, WAIST + 0.95, 1.15))
    # quarterdeck: wheel and binnacle, companion
    wx, wy = -9.2, QD + 1.08
    for sz in (-0.5, 0.5):
        box(m, "dark", (wx - 0.12, QD, sz - 0.08), (wx + 0.12, wy + 0.1, sz + 0.08))
    m.tube("dark", [(wx, wy, -0.62), (wx, wy, 0.62)], 0.07, sides=6, caps=True)
    for zc in (-0.3, 0.3):
        ring = [(wx + 0.72 * math.cos(2 * math.pi * k / 16), wy + 0.72 * math.sin(2 * math.pi * k / 16), zc) for k in range(17)]
        m.tube("dark", ring, 0.05, sides=4, caps=False)
        for k in range(10):
            a = 2 * math.pi * k / 10
            m.tube("dark", [(wx, wy, zc), (wx + 0.95 * math.cos(a), wy + 0.95 * math.sin(a), zc)], 0.03, sides=4, caps=False)
    box(m, "dark", (-8.15, QD, -0.35), (-7.55, QD + 1.0, 0.35))
    box(m, "iron", (-8.1, QD + 1.0, -0.3), (-7.6, QD + 1.2, 0.3))
    box(m, "dark", (-14.2, QD, -0.7), (-13.1, QD + 0.9, 0.7))
    prism(m, "dark", [(-14.3, -0.8), (-13.0, -0.8), (-13.0, 0.8), (-14.3, 0.8)], QD + 0.9, QD + 1.0)
    # stair from the waist to the quarterdeck, on the centreline
    nst = 13
    for k in range(nst):
        x1 = QD_STAIR_X0 + (X_QD - QD_STAIR_X0) * k / nst
        x0 = QD_STAIR_X0 + (X_QD - QD_STAIR_X0) * (k + 1) / nst
        y = WAIST + 2.6 * (k + 1) / nst
        box(m, "wood", (x0, y - 0.07, -QD_STAIR_HW), (x1 + 0.03, y, QD_STAIR_HW))
    for sz in (-QD_STAIR_HW - 0.06, QD_STAIR_HW + 0.06):
        seg_box(m, "dark", (QD_STAIR_X0 + 0.1, WAIST + 0.05, sz), (X_QD, QD - 0.05, sz), 0.06, 0.16)
        rope(m, (QD_STAIR_X0, WAIST + 1.0, sz), (X_QD, QD + 0.95, sz), 0.035, sides=4)
    # stairs from the waist up to the forecastle, one each side of the fore hatch and bitts
    for zc in (-FC_STAIR_Z, FC_STAIR_Z):
        for k in range(FC_NST):
            x0 = FC_STAIR_X0 + (X_FC - FC_STAIR_X0) * k / FC_NST
            x1 = FC_STAIR_X0 + (X_FC - FC_STAIR_X0) * (k + 1) / FC_NST
            y = WAIST + (FC - WAIST) * (k + 1) / FC_NST
            box(m, "wood", (x0 - 0.03, y - 0.07, zc - FC_STAIR_HW), (x1, y, zc + FC_STAIR_HW))
        for sz in (zc - FC_STAIR_HW - 0.06, zc + FC_STAIR_HW + 0.06):
            seg_box(m, "dark", (FC_STAIR_X0 - 0.1, WAIST + 0.05, sz), (X_FC, FC - 0.05, sz), 0.06, 0.16)
            rope(m, (FC_STAIR_X0, WAIST + 1.0, sz), (X_FC, FC + 0.95, sz), 0.035, sides=4)
    # rails along the deck breaks (gaps at the stair heads)
    for xp, yd, gaps in ((X_QD, QD, [(-QD_STAIR_HW - 0.12, QD_STAIR_HW + 0.12)]), (X_POOP, POOP, []),
                         (X_FC, FC, [(-FC_STAIR_Z - FC_STAIR_HW - 0.1, -FC_STAIR_Z + FC_STAIR_HW + 0.1),
                                     (FC_STAIR_Z - FC_STAIR_HW - 0.1, FC_STAIR_Z + FC_STAIR_HW + 0.1)])):
        x = X(xp, yd)
        hb = HB(xp, yd) - BUL
        edges = [-hb] + [e for g in gaps for e in g] + [hb]
        for z0, z1 in zip(edges[0::2], edges[1::2]):
            box(m, "dark", (x - 0.07, yd + 0.92, z0), (x + 0.07, yd + 1.02, z1))
            z = z0 + 0.1
            while z < z1:
                box(m, "dark", (x - 0.04, yd, z - 0.04), (x + 0.04, yd + 0.92, z + 0.04))
                z += 0.55
    # doors in the breastworks
    for xp, y0, out, zs in ((X_QD, WAIST, 1, (-1.9, 1.9)), (X_FC, WAIST, -1, (0.0,)), (X_POOP, QD, 1, (0.0,))):
        x = X(xp, y0)
        for zc in zs:
            box(m, "dark", (x + (0.0 if out > 0 else -0.06), y0, zc - 0.42), (x + (0.06 if out > 0 else 0.0), y0 + 1.85, zc + 0.42))
    # catheads and anchors
    for sd in (1, -1):
        base = P(16.6, ytop(16.6) - 0.25, sd)
        d = norm((0.45, 0.06, sd * 0.89))
        tip = add(base, mul(d, 1.8))
        seg_box(m, "dark", add(base, mul(d, -0.5)), tip, 0.17, 0.17)
        ring = add(tip, (0, -0.35, 0))
        crown = add(ring, (0.25, -3.3, 0))
        seg_box(m, "iron", ring, crown, 0.08, 0.08, up=(1, 0, 0))
        for ax_ in (1, -1):
            a = add(crown, (ax_ * 0.95, 0.75, 0))
            seg_box(m, "iron", crown, a, 0.08, 0.07, up=(0, 0, 1))
            abox(m, "iron", add(a, (ax_ * 0.08, -0.15, 0)), (1, 0, 0), (0, 1, 0), (0, 0, 1), 0.12, 0.3, 0.2)
        abox(m, "dark", add(ring, (0.02, -0.45, 0)), (0, 0, 1), (0, 1, 0), (1, 0, 0), 1.3, 0.12, 0.12)


QD_STAIR_X0, QD_STAIR_HW = -2.1, 0.95                               # quarterdeck stair: foot x, half width
FC_STAIR_X0, FC_STAIR_Z, FC_STAIR_HW, FC_NST = 6.0, 2.55, 0.55, 13   # forecastle stairs: foot x, |z|, half width


def build(m, L, SL, far, seed=7):
    rnd = random.Random(seed)
    hull(m, far)
    side_bands(m, far)
    lit = ports(m, L, far, rnd)
    # quarterdeck cabin windows on each side (SternLights)
    for side in (1, -1):
        for xp in (-8.4, -10.6, -12.8):
            y = 8.8 + sh(xp)
            tx, ty, n = frame_at(xp, y, side)
            window(SL, m, P(xp, y, side), tx, ty, n, 0.62, 0.62, mullions=(1, 1), far=far)
    # two lit windows in the poop's forward bulkhead, seen from the quarterdeck
    for zc in (-1.7, 1.7):
        window(SL, m, (X(X_POOP, 11.3), 11.3, zc), (0, 0, -1), (0, 1, 0), (1, 0, 0), 0.6, 0.55, mullions=(1, 1), far=far)
    stern(m, SL, far)
    keel_stem_rudder(m, far)
    info = rig(m, far, rnd)
    bs, J0 = bowsprit(m, far, rnd)
    stays(m, far, info, bs, J0)
    loose_topsail(m, far, rnd, info)
    bj, bend = gaff_boom(m, far, rnd)
    if not far:
        running(m, info, rnd)
    deck_furniture(m, far)
    return info, lit, bs, J0, bend


# ---- output ------------------------------------------------------------------------------------------
def bounds(m):
    lo, hi = [1e9] * 3, [-1e9] * 3
    for k in m.order:
        for p in m.surf[k][0]:
            for i in range(3):
                lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
    return lo, hi


def merge_far(m):
    out = Mesh(["fwood", "fcloth"])
    for k in m.order:
        dst = "fcloth" if k == "cloth" else "fwood"
        pos, nrm, uv, tri = m.surf[k]
        dp, dn, du, dt = out.surf[dst]
        base = len(dp)
        dp.extend(pos); dn.extend(nrm); du.extend(uv)
        dt.extend((a + base, b + base, c + base) for a, b, c in tri)
    return out


def colliders():
    """(name, centre, size, rotation_degrees) boxes, in the prefab's space."""
    S = []

    def zin(xp, y):
        return HB(xp, y) - BUL
    # solid hull under each deck (top = the deck)
    w = min(zin(x, WAIST + 0.6) for x in (X_QD, 0.0, X_FC))
    S.append(("WaistDeck", ((X_QD + X_FC) / 2, (WAIST + 1.0) / 2, 0), (X_FC - X_QD, WAIST - 1.0, 2 * w), (0, 0, 0)))
    xa = X(XAFT, QD) + 0.3
    w = min(zin(x, QD + 0.5) for x in (X_POOP, X_QD))
    S.append(("QuarterDeck", ((xa + X_QD) / 2, (QD + 1.0) / 2, 0), (X_QD - xa, QD - 1.0, 2 * w), (0, 0, 0)))
    xa = X(XAFT, POOP) + 0.3
    w = zin(XAFT + 0.3, POOP + 0.5)
    S.append(("Poop", ((xa + X(X_POOP, POOP)) / 2, (POOP + 1.0) / 2, 0), (X(X_POOP, POOP) - xa, POOP - 1.0, 2 * w), (0, 0, 0)))
    xs = [X_FC, 13.0, 15.5, 17.3, 18.6]
    for i in range(len(xs) - 1):
        w = max(0.3, zin(xs[i + 1], FC + 0.5))
        S.append((f"Forecastle{i}", ((xs[i] + xs[i + 1]) / 2, (FC + 1.0) / 2, 0), (xs[i + 1] - xs[i], FC - 1.0, 2 * w), (0, 0, 0)))
    # bulwark walls: inner face at the deck, outer face at the widest hull below
    xs = [XAFT + 0.3] + [-17.0 + 2.0 * k for k in range(17) if abs(-17.0 + 2.0 * k - 2.0) > 1.2] + [17.0, 18.0, 18.8, 19.5]
    xs = with_gap(xs)
    for side, nm in ((1, "Stbd"), (-1, "Port")):
        for i in range(len(xs) - 1):
            xa_, xb_ = xs[i], xs[i + 1]
            if side == GAP_SIDE and xa_ == GAP0:
                continue          # the entry port
            xm = (xa_ + xb_) / 2
            yd = WAIST if X_QD <= xm <= X_FC else (FC if xm > X_FC else (POOP if xm < X_POOP else QD))
            yt = max(ytop(xa_), ytop(xb_)) + 0.05
            za, zb = zin(xa_, yd + 0.5), zin(xb_, yd + 0.5)
            zo = max(HB(xm, y) for y in (YMB, yd + 0.5))
            if xm > 15.0:
                zo = max(za, zb) + 0.6
            A = (X(xa_, yd), side * za)
            B = (X(xb_, yd), side * zb)
            dx, dz = B[0] - A[0], B[1] - A[1]
            ln = math.hypot(dx, dz)
            dx, dz = dx / ln, dz / ln
            ox, oz = -dz, dx
            if oz * side < 0:
                ox, oz = -ox, -oz
            th = max(0.3, zo - (za + zb) / 2)
            y0 = 1.0
            c = ((A[0] + B[0]) / 2 + ox * th / 2, (y0 + yt) / 2, (A[1] + B[1]) / 2 + oz * th / 2)
            S.append((f"Wall{nm}{i}", c, (ln + 0.1, yt - y0, th), (0, math.degrees(math.atan2(-dz, dx)), 0)))
    # taffrail wall (inner face of the transom above the poop)
    yt = ytop(XAFT) + 0.05
    x = X(XAFT, POOP) + 0.28
    S.append(("Taffrail", (x - 0.25, (POOP + yt) / 2, 0), (0.5, yt - POOP, 2 * HB(XAFT, POOP)), (0, 0, 0)))
    # entry port: hull below the sill (top = the waist deck, out to the planking) so a gangway can land on it
    w = min(zin(x, WAIST + 0.6) for x in (X_QD, 0.0, X_FC))
    zo = HB((GAP0 + GAP1) / 2, WAIST) + 0.05
    S.append(("EntryPortSill", ((GAP0 + GAP1) / 2, (WAIST + 1.0) / 2, GAP_SIDE * (w + zo) / 2),
              (GAP1 - GAP0 + 0.1, WAIST - 1.0, zo - w + 0.02), (0, 0, 0)))

    def ramp(name, lo, hi, zc, width, ext=0.6):
        """Invisible ramp whose top surface runs from lo (x, y) (extended ext below it) to hi (x, y)."""
        dx, dy = lo[0] - hi[0], lo[1] - hi[1]
        ln = math.hypot(dx, dy)
        dx, dy = dx / ln, dy / ln
        nx, ny = (-dy, dx) if dx > 0 else (dy, -dx)
        L = ln + ext
        c = (hi[0] + dx * L / 2 - nx * 0.1, hi[1] + dy * L / 2 - ny * 0.1, zc)
        S.append((name, c, (L, 0.2, width), (0, 0, math.degrees(math.atan2(-nx, ny)))))
    # waist -> quarterdeck on the centreline; waist -> forecastle each side (stairs are drawn over them)
    ramp("Ramp", (QD_STAIR_X0, WAIST), (X_QD, QD), 0.0, 2 * QD_STAIR_HW)
    for zc, nm in ((FC_STAIR_Z, "Stbd"), (-FC_STAIR_Z, "Port")):
        ramp(f"RampForecastle{nm}", (FC_STAIR_X0, WAIST), (X_FC, FC), zc, 2 * FC_STAIR_HW)
    d = (math.cos(math.radians(25)), math.sin(math.radians(25)))
    S.append(("Bowsprit", (15.0 + 3.5 * d[0], 9.6 + 3.5 * d[1], 0), (7.0, 0.9, 0.9), (0, 0, 25.0)))
    # masts at deck, capstan, hatches, wheel
    for M in MASTS:
        p = M.pt(M.deck - WAIST + 1.4)
        S.append((f"Mast{M.name.title()}", (p[0], M.deck + 1.4, 0), (2 * M.R0, 2.8, 2 * M.R0), (0, 0, 0)))
    S.append(("Capstan", (5.0, WAIST + 0.6, 0), (1.4, 1.2, 1.4), (0, 0, 0)))
    S.append(("MainHatch", (2.2, WAIST + 0.18, 0), (2.4, 0.36, 2.76), (0, 0, 0)))
    S.append(("ForeHatch", (7.1, WAIST + 0.18, 0), (1.6, 0.36, 2.16), (0, 0, 0)))
    S.append(("Bitts", (9.46, WAIST + 0.55, 0), (0.36, 1.1, 2.3), (0, 0, 0)))
    S.append(("Wheel", (-9.2, QD + 0.9, 0), (1.9, 1.8, 1.3), (0, 0, 0)))
    S.append(("Binnacle", (-7.85, QD + 0.6, 0), (0.6, 1.2, 0.7), (0, 0, 0)))
    S.append(("Companion", (-13.65, QD + 0.5, 0), (1.3, 1.0, 1.6), (0, 0, 0)))
    S.append(("Keel", (-2.5, YK / 2 + 0.3, 0), (33.0, 1.2, 4.0), (0, 0, 0)))
    return S


def write_scene(near_keys, far_keys, meta, shapes):
    mat_ref = {
        "wood": 'ExtResource("m_wood")', "dark": 'ExtResource("m_dark")', "rope": 'SubResource("c_rope")',
        "cloth": 'SubResource("c_cloth")', "iron": 'SubResource("c_iron")',
        "fwood": 'SubResource("c_fwood")', "fcloth": 'SubResource("c_fcloth")',
    }
    ext = [f'[ext_resource type="ArrayMesh" path="{RES}/mesh/tallship.obj" id="near"]',
           f'[ext_resource type="ArrayMesh" path="{RES}/mesh/tallship_far.obj" id="far"]',
           f'[ext_resource type="ArrayMesh" path="{RES}/mesh/tallship_lights.obj" id="lights"]',
           f'[ext_resource type="ArrayMesh" path="{RES}/mesh/tallship_sternlights.obj" id="sternlights"]',
           '[ext_resource type="Material" path="res://assets/shared/prefabs/landmarks/materials/lm_wreck_wood.tres" id="m_wood"]',
           f'[ext_resource type="Material" path="{RES}/materials/tallship_darkwood.tres" id="m_dark"]']
    subs = [
        '[sub_resource type="StandardMaterial3D" id="c_rope"]\nresource_name = "rope"\nalbedo_color = Color(0.15, 0.11, 0.075, 1)\nroughness = 0.95\n',
        '[sub_resource type="StandardMaterial3D" id="c_cloth"]\nresource_name = "cloth"\ncull_mode = 2\nalbedo_color = Color(0.5, 0.45, 0.34, 1)\nroughness = 0.95\n',
        '[sub_resource type="StandardMaterial3D" id="c_iron"]\nresource_name = "iron"\nalbedo_color = Color(0.05, 0.05, 0.05, 1)\nmetallic = 0.4\nroughness = 0.6\n',
        '[sub_resource type="StandardMaterial3D" id="c_fwood"]\nresource_name = "far_wood"\nalbedo_color = Color(0.2, 0.155, 0.115, 1)\nroughness = 0.95\n',
        '[sub_resource type="StandardMaterial3D" id="c_fcloth"]\nresource_name = "far_cloth"\ncull_mode = 2\nalbedo_color = Color(0.46, 0.41, 0.31, 1)\nroughness = 0.95\n',
    ]
    for nm in ("lights", "sternlights"):
        subs.append(f'[sub_resource type="StandardMaterial3D" id="l_{nm}"]\nresource_local_to_scene = true\n'
                    f'resource_name = "{nm}"\nalbedo_color = Color(0.12, 0.08, 0.05, 1)\nroughness = 0.4\n'
                    'emission_enabled = true\nemission = Color(1, 0.6, 0.28, 1)\nemission_energy_multiplier = 3.5\n')
    for i, (nm, c, s, rot) in enumerate(shapes):
        subs.append(f'[sub_resource type="BoxShape3D" id="shape{i}"]\nsize = {v3(s)}\n')
    root = '[node name="TallShip" type="Node3D"]\n'
    for k, v in meta.items():
        root += f"metadata/{k} = {v}\n"
    near = ('[node name="Near" type="MeshInstance3D" parent="."]\nmesh = ExtResource("near")\n'
            "visibility_range_end = 140.0\nvisibility_range_end_margin = 10.0\nvisibility_range_fade_mode = 1\n")
    for i, k in enumerate(near_keys):
        near += f"surface_material_override/{i} = {mat_ref[k]}\n"
    far = ('[node name="Far" type="MeshInstance3D" parent="."]\nmesh = ExtResource("far")\ncast_shadow = 0\n'
           "visibility_range_begin = 140.0\nvisibility_range_begin_margin = 10.0\nvisibility_range_fade_mode = 1\n")
    for i, k in enumerate(far_keys):
        far += f"surface_material_override/{i} = {mat_ref[k]}\n"
    lights = ('[node name="Lights" type="MeshInstance3D" parent="."]\nmesh = ExtResource("lights")\ncast_shadow = 0\n'
              'material_override = SubResource("l_lights")\n')
    stern = ('[node name="SternLights" type="MeshInstance3D" parent="."]\nmesh = ExtResource("sternlights")\ncast_shadow = 0\n'
             'material_override = SubResource("l_sternlights")\n')
    nodes = [root, near, far, lights, stern, '[node name="Body" type="StaticBody3D" parent="."]\nmetadata/footstep = "wood"\n']
    for i, (nm, c, s, rot) in enumerate(shapes):
        t = f'[node name="{nm}" type="CollisionShape3D" parent="Body"]\nposition = {v3(c)}\n'
        if any(abs(r) > 1e-6 for r in rot):
            t += f"rotation_degrees = {v3(rot)}\n"
        t += f'shape = SubResource("shape{i}")\n'
        nodes.append(t)
    text = "[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n" + "\n".join(subs) + "\n" + "\n".join(nodes)
    (HERE / "tallship.tscn").write_text(text)


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main():
    (HERE / "mesh").mkdir(exist_ok=True)
    (HERE / "materials").mkdir(exist_ok=True)
    dark = HERE / "materials" / "tallship_darkwood.tres"
    src = (ROOT / "assets/shared/prefabs/landmarks/materials/lm_wreck_wood.tres").read_text()
    dark.write_text(src.replace("albedo_color = Color(0.5, 0.47, 0.42, 1)", "albedo_color = Color(0.25, 0.2, 0.16, 1)"))

    near = Mesh(MATS)
    L = Mesh(["light"])
    SL = Mesh(["light"])
    info, lit, bs, J0, bend = build(near, L, SL, False)
    far = Mesh(MATS)
    SCALE[0] = FAT
    build(far, None, None, True)
    SCALE[0] = 1.0
    farm = merge_far(far)
    near_keys = near.write(str(HERE / "mesh" / "tallship.obj"))
    far_keys = farm.write(str(HERE / "mesh" / "tallship_far.obj"))
    L.write(str(HERE / "mesh" / "tallship_lights.obj"))
    SL.write(str(HERE / "mesh" / "tallship_sternlights.obj"))

    lo, hi = bounds(near)
    for mm in (L, SL):
        a, b = bounds(mm)
        lo = [min(x, y) for x, y in zip(lo, a)]
        hi = [max(x, y) for x, y in zip(hi, b)]
    heads = {M.name: round(M.pt(M.H)[1], 2) for M in MASTS}
    summary = (
        "Three-masted ship of c.1750-1800 (frigate / East Indiaman), intact but old. Origin = keel bottom at midships, "
        "+Y up, bow +X, beam along Z. "
        f"Extents x {lo[0]:.1f}..{hi[0]:.1f} (hull {X(XAFT, ytop(XAFT)):.1f}..{XBOW + 3.3:.1f} incl. figurehead; "
        f"jibboom tip {hi[0]:.1f}), y 0..{hi[1]:.1f}, z {lo[2]:.1f}..{hi[2]:.1f}; max beam {2 * BM:.1f}. "
        f"Deck tops (walkable colliders): waist {WAIST} (x {X_QD}..{X_FC}), quarterdeck {QD} (x -19.5..{X_QD}), "
        f"poop {POOP} (x -21..{X_POOP}), forecastle {FC} (x {X_FC}..18.6); rails ~1.1 m above; centreline ramp "
        f"waist->quarterdeck x {QD_STAIR_X0}..{X_QD} (2*{QD_STAIR_HW} wide); stairs/ramps waist->forecastle at "
        f"z +-{FC_STAIR_Z}, x {FC_STAIR_X0}..{X_FC}. Entry port: {GAP1 - GAP0:.1f} m gap in the port (-Z) waist bulwark "
        f"at x {GAP0}..{GAP1}, sill at y {WAIST}, hull face there at z {-(HB(2.0, WAIST)):.2f} (sill collider reaches "
        f"z {-(HB(2.0, WAIST) + 0.05):.2f}). Masts at x 11 / -1 / -12 (fore/main/mizzen), mastheads y "
        f"{heads['fore']} / {heads['main']} / {heads['mizzen']}. Lit gunports in Lights, stern/quarter windows and "
        "taffrail lanterns in SternLights (each a local emissive material_override: tween "
        "material_override:emission_energy_multiplier). Near mesh to 140 m, Far beyond.")
    meta = {
        "summary": q(summary),
        "size": v3((hi[0] - lo[0], hi[1], hi[2] - lo[2])),
        "aabb_min": v3(lo), "aabb_max": v3(hi),
        "deck_waist": ff(WAIST), "deck_quarterdeck": ff(QD), "deck_poop": ff(POOP), "deck_forecastle": ff(FC),
        "tris": str(near.tris()), "tris_far": str(farm.tris()), "tris_lights": str(L.tris() + SL.tris()),
    }
    shapes = colliders()
    write_scene(near_keys, far_keys, meta, shapes)
    print(f"near {near.tris()} tris {near_keys}; far {farm.tris()} tris; lights {L.tris()} + {SL.tris()}")
    for k in MATS:
        print(f"  {k}: {len(near.surf[k][3])}")
    print(f"aabb {[round(v, 2) for v in lo]} .. {[round(v, 2) for v in hi]}; mastheads {heads}")
    print("lit ports", {k: sorted(v) for k, v in lit.items()})


if __name__ == "__main__":
    main()
