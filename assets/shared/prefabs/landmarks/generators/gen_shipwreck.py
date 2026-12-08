"""lm_shipwreck: the wreck of a wooden fishing schooner on a beach: a 22 m clinker-planked hull heeled
22 degrees onto its side and sunk ~0.75 m into the sand, bow raised; aft of midships the planking is gone
and the frames stand bare: floor timbers across the keel and a keelson over them, bent, tapering futtocks
following the hull section, many snapped at different heights, a few stringers still fastened across them; a broken mast stump, a scrap of foredeck.
Origin: the sand surface at the hull's middle; bow toward +X, heeled toward +Z (the deck faces -Z,
up-beach). Weathered plank wood, UV-mapped so the grain runs along each strake (Wood090A, CC0),
weed-dark below the turn of the bilge. Run: python3 gen_shipwreck.py
"""
import math
import random

from lmkit import RES, Landmark, Mesh, obox, add, sub, mul, norm, cross, dot

NAME = "lm_shipwreck"
MATS = {"wood": f"{RES}/materials/lm_wreck_wood.tres", "wet": f"{RES}/materials/lm_wreck_wet.tres"}

LEN = 22.0
B = 3.0          # max half beam
D = 3.2          # depth amidships
ROLL = 22.0      # heel (deg), toward +Z
PITCH = 3.5      # bow up (deg)
SINK = 0.75      # keel this far below the sand


def s_of(x):
    return (x + LEN / 2) / LEN


def breadth(s):
    if s >= 0.45:
        return B * max(0.0, 1 - ((s - 0.45) / 0.55) ** 2) ** 0.62
    return B * (0.62 + 0.38 * (1 - ((0.45 - s) / 0.45) ** 2))


def gunwale(s):
    return 0.95 * ((s - 0.4) / 0.6) ** 2 if s > 0.4 else 0.35 * ((0.4 - s) / 0.4) ** 2


def keel(s):
    return -D + (0.88 * D * ((s - 0.84) / 0.16) ** 2 if s > 0.84 else 0.0)


def hull_pt(x, t, side):
    """Point on the outer skin: station x, girth t (0 keel .. 1 gunwale), side +-1 (z)."""
    s = s_of(x)
    th = t * math.pi / 2
    yk, yg = keel(s), gunwale(s)
    z = side * breadth(s) * math.sin(th) ** 0.7
    y = yk + (yg - yk) * (1 - math.cos(th))
    return (x, y, z)


def strake(m, mat, t0, t1, x0, x1, side, n, inset=0.0):
    """One plank band between girths t0..t1 from x0 to x1 (u along the length so grain follows it)."""
    rows = []
    for t in (t0, t1):
        row = []
        for i in range(n + 1):
            x = x0 + (x1 - x0) * i / n
            p = hull_pt(x, t, side)
            if inset:
                p = (p[0], p[1] + inset * 0.6, p[2] - side * inset)
            row.append(p)
        rows.append(row)
    flip = (side < 0) != bool(inset)
    m.grid(mat, rows, smooth=True, flip=flip)


def inward(x, t, side):
    """Unit normal into the hull at girth t (in the y-z section plane)."""
    e = 0.01
    a, b = hull_pt(x, max(t - e, 0.0), side), hull_pt(x, min(t + e, 1.0), side)
    ty, tz = b[1] - a[1], b[2] - a[2]
    l = math.hypot(ty, tz) or 1.0
    n = (0.0, -tz / l * side, ty / l * side)
    if n[1] - side * n[2] < 0:
        n = (0.0, -n[1], -n[2])
    return n, (0.0, ty / l, tz / l)


def sweep(m, mat, path, U, V, su, sv, cut=None):
    """A timber of rectangular section along `path`: per point, section axes U, V (unit) and half-sizes su, sv.
    cut: per-corner extra shortening at the far end (a snapped, slanted break)."""
    rows = []
    for i, p in enumerate(path):
        u, v = U[i], V[i]
        row = []
        for k, (a, b) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
            q = add(p, add(mul(u, a * su[i]), mul(v, b * sv[i])))
            if cut and i == len(path) - 1:
                d = norm(sub(path[-1], path[-2]))
                q = sub(q, mul(d, cut[k]))
            row.append(q)
        rows.append(row)
    # winding: the first quad's normal must point away from the timber's axis
    a, b, c = rows[0][0], rows[0][1], rows[1][1]
    nrm = cross(sub(b, a), sub(c, a))
    mid = mul(add(add(rows[0][0], rows[0][1]), add(rows[1][0], rows[1][1])), 0.25)
    flip = dot(nrm, sub(mid, add(path[0], mul(sub(path[1], path[0]), 0.5)))) < 0
    m.grid(mat, rows, close_u=True, smooth=False, flip=flip)
    for row, inward_end in ((rows[0], True), (rows[-1], False)):
        q = row if inward_end != flip else row[::-1]
        m.quad(mat, (q[0], q[1], q[2], q[3]) if not inward_end else (q[3], q[2], q[1], q[0]))


def frame(m, mat, x, side, t0, t1, n, md0, md1, sd0, sd1, rnd, far, broken):
    """A futtock: a bent timber lying on the inside of the skin from girth t0 to t1, tapering."""
    path, U, V, su, sv = [], [], [], [], []
    for k in range(n + 1):
        t = t0 + (t1 - t0) * k / n
        f = k / n
        md = md0 + (md1 - md0) * f
        nv, _ = inward(x, t, side)
        p = hull_pt(x, t, side)
        path.append(add(p, mul(nv, md * 0.5 + 0.02)))
        U.append((1.0, 0.0, 0.0)); V.append(nv)
        su.append((sd0 + (sd1 - sd0) * f) * 0.5); sv.append(md * 0.5)
    cut = None
    if broken and not far:
        cut = [rnd.uniform(0.0, 0.25) for _ in range(4)]
    sweep(m, mat, path, U, V, su, sv, cut=cut)


def floor_timber(m, mat, x, tw, n):
    """The floor: one timber across the keel, from girth tw on one side to tw on the other."""
    pts = [(-1, tw * (1 - k / n)) for k in range(n)] + [(1, tw * k / n) for k in range(n + 1)]
    path, U, V, su, sv = [], [], [], [], []
    for side, t in pts:
        nv, _ = inward(x, max(t, 0.002), side)
        p = hull_pt(x, t, side)
        mdh = 0.13 + 0.06 * (1 - t / tw)    # deeper over the keel
        path.append(add(p, mul(nv, mdh + 0.02)))
        U.append((1.0, 0.0, 0.0)); V.append(nv)
        su.append(0.09); sv.append(mdh)
    sweep(m, mat, path, U, V, su, sv)


def stringer(m, mat, side, t, xa, xb, n, inset=0.24, w=0.13, th=0.035, sag=0.0):
    """A surviving ceiling plank / stringer running fore-and-aft along the inside of the frames.
    sag: girth drop at the aft end (a plank come loose at one end)."""
    path, U, V, su, sv = [], [], [], [], []
    for k in range(n + 1):
        x = xa + (xb - xa) * k / n
        tt = t - sag * (1 - k / n) ** 2
        nv, tg = inward(x, tt, side)
        t_ = tt
        path.append(add(hull_pt(x, t_, side), mul(nv, inset + (0.08 if sag else 0.0) * (1 - k / n))))
        U.append(tg); V.append(nv); su.append(w); sv.append(th)
    sweep(m, mat, path, U, V, su, sv)


def build_into(m, far, rnd):
    nst = 10 if far else 9            # strakes per side
    n_len = 10 if far else 28
    for side in (1, -1):
        for k in range(nst):
            t0, t1 = k / nst, (k + 1) / nst
            mat = "wet" if k < 3 else "wood"
            # where the planking stops aft (jagged, higher strakes reach further aft on the high side)
            xs = -1.0 + rnd.uniform(-2.5, 1.5) - (2.0 if side < 0 and k > 5 else 0.0)
            if far:
                xs = round(xs)
            strake(m, mat, t0, t1, xs, LEN / 2 - 0.02, side, max(4, int(n_len * (LEN / 2 - xs) / LEN)))
            if not far:
                strake(m, mat, t0, t1, xs, LEN / 2 - 0.02, side, max(4, int(n_len * (LEN / 2 - xs) / LEN)), inset=0.07)
            # a few surviving planks aft, broken off at random lengths
            if not far and rnd.random() < 0.45:
                xa = -LEN / 2 + 0.3 + rnd.uniform(0, 3)
                strake(m, mat, t0, t1, xa, xa + rnd.uniform(1.2, 4.0), side, 4)
    # frames every 0.6 m from the transom to midships, standing bare aft of the planking: each a floor timber
    # across the keel plus a bent, tapering futtock up each side, many snapped off at different heights
    step = 1.2 if far else 0.6
    x = -LEN / 2 + 0.4
    while x < 2.0:
        if not far:
            floor_timber(m, "wet", x, 0.3, 4)
        # erosion: frames stand taller toward midships, lower toward the transom, with a ragged spread
        env = 0.55 + 0.45 * min(1.0, (x + LEN / 2) / (LEN / 2))
        for side in (1, -1):
            r = rnd.random()
            if r < 0.1 and x < -2.0 and not far:
                continue                      # gone altogether
            tmax = min(1.0, env * rnd.uniform(0.8, 1.25)) if r < 0.75 else rnd.uniform(0.4, 0.7)
            if far:
                tmax = max(0.5, round(tmax * 4) / 4)
            frame(m, "wood", x + 0.1, side, 0.12, tmax, 2 if far else 7, 0.22, 0.12, 0.2, 0.13, rnd, far,
                  broken=tmax < 0.98 or rnd.random() < 0.5)
            # double frames: a second futtock beside the first, its joint staggered (shorter or longer)
            if not far and rnd.random() < 0.8:
                t2 = max(0.3, min(1.0, tmax + rnd.choice((-1, 1)) * rnd.uniform(0.12, 0.3)))
                frame(m, "wood", x + 0.3, side, 0.08, t2, 6, 0.2, 0.11, 0.17, 0.12, rnd, far, broken=True)
        x += step
    # a keelson over the floors, and a few stringers / ceiling planks still fastened across the bare frames
    # (short broken runs, some sagging off their frames, not continuous rails)
    obox(m, "wet", (-5.0, -D + 0.62, 0), (11.6, 0.24, 0.26))
    if not far:
        for side, t, xa, xb, sag in ((-1, 0.6, -6.2, -2.9, 0.0), (-1, 0.82, -3.4, 1.6, 0.0), (-1, 0.5, -9.8, -8.0, -0.1),
                                     (-1, 0.34, -8.0, -4.4, 0.0), (1, 0.62, -5.6, -2.4, 0.12), (-1, 0.95, -1.2, 1.8, 0.0)):
            stringer(m, "wood" if t > 0.4 else "wet", side, t, xa, xb, max(4, int((xb - xa) / 0.6)), sag=sag)
    else:
        stringer(m, "wood", -1, 0.82, -3.4, 1.6, 3, w=0.16, th=0.05)
    # keel, stern post, stem
    obox(m, "wet", (-0.3, -D + 0.1, 0), (LEN - 1.2, 0.5, 0.36))
    obox(m, "wood", (-LEN / 2 + 0.15, -D / 2 + 0.2, 0), (0.3, D + 0.7, 0.32))
    stem = [hull_pt(LEN / 2 * (0.84 + 0.16 * k / 6) * 2 - LEN / 2, 0.0, 1) for k in range(7)]
    stem = [(p[0], p[1], 0.0) for p in stem] + [(LEN / 2 + 0.1, gunwale(1.0) + 0.4, 0.0)]
    m.tube("wood", stem, 0.17, sides=4 if far else 6)
    # a scrap of foredeck and a broken mast stump
    if not far:
        for i in range(9):
            xa = 5.4 + i * 0.6
            if i in (3, 4):
                continue
            s0 = s_of(xa)
            obox(m, "wood", (xa, gunwale(s0) - 0.12, 0), (0.55, 0.06, 2 * breadth(s0) * 0.92))
    m.tube("wood", [(1.6, -D + 0.3, 0), (1.6, 3.2, 0), (1.62, 5.6, 0.05)], [0.23, 0.2, 0.16], sides=5 if far else 9)


def transform(m):
    """Heel, pitch, then lift so the keel sits SINK below the sand."""
    ar, ap = math.radians(ROLL), math.radians(PITCH)

    def R(p):
        x, y, z = p
        y, z = y * math.cos(ar) - z * math.sin(ar), y * math.sin(ar) + z * math.cos(ar)
        x, y = x * math.cos(ap) - y * math.sin(ap), x * math.sin(ap) + y * math.cos(ap)
        return (x, y, z)
    lift = D * math.cos(ar) - SINK + 0.35
    for k in m.order:
        pos, nrm, uv, tri = m.surf[k]
        m.surf[k] = ([(lambda q: (q[0], q[1] + lift, q[2]))(R(p)) for p in pos], [R(n) for n in nrm], uv, tri)
    return R, lift


def build():
    L = Landmark(NAME, MATS, far_tint={"wood": 0.85, "wet": 0.9})
    build_into(L.near, False, random.Random(3))
    build_into(L.far, True, random.Random(3))
    R, lift = transform(L.near)
    transform(L.far)
    # colliders: the planked fore body, the keel, and the two rib walls aft (you can step in between them)
    L.box_collider((5.4, lift - 1.4, 0.4), (11.0, 2.6, 5.2), pitch=0, roll=ROLL, name="ForeHull")
    L.box_collider((-5.5, 0.15, 0.0), (11.0, 0.6, 0.6), roll=ROLL, name="Keel")
    for side, nm in ((1, "RibsLow"), (-1, "RibsHigh")):
        c = R((-5.5, -D / 2 + 0.6, side * B * 0.82))
        L.box_collider((c[0], c[1] + lift, c[2]), (11.0, D, 0.35), roll=ROLL + side * -12, name=nm)
    L.write(
        summary=("Shipwreck on a beach, 23 x 8 x 4.5 m: a wooden fishing schooner's hull heeled 22 deg and sunk ~1 m in "
                 "the sand, bow up; bare frames aft (floors, keelson, bent tapering futtocks snapped at different heights, a "
                 "few surviving stringers), broken mast stump, scrap of foredeck; generated (Wood090A, "
                 "UV-mapped along the strakes); colliders on the fore hull, keel and rib walls (walk in among the "
                 "ribs); no light. Origin = sand at mid-hull; bow +X, heeled toward +Z"),
        pad=(26.0, 12.0),
        root_meta={"radius": 12.0})


if __name__ == "__main__":
    build()
