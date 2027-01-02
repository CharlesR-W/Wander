"""Plan geometry for the design page's spaces that are not plain axis-aligned boxes: arc rooms (a stretch of a
level ring) and turned rooms (a box with a `heading`), the doorways between them ("gates"), and overlap tests.

Bearings are compass bearings on the plan, in degrees clockwise from north (0 = north = -z, 90 = east = +x).
A shaped space `s` carries, beside the usual keys (x0..z1 are its bounding box):
  quads  convex floor pieces, corners in order: one for a turned room, one per facet for an arc
  segs   its wall faces: {side, a, b, n (outward normal), len}
  cx, cz its middle (on the ring's mean line for an arc);  area
  arc    {cx, cz, r, from, sweep, width, facet} for an arc room, else None
  slope  {p, q} for a turned stair or ramp: middles of the `level` end and the `top` end
"""
from __future__ import annotations

import math

EPS = 0.01
ARC_SIDES = ("inner", "outer", "start", "end")


def bearing_vec(deg: float):
    a = math.radians(deg)
    return math.sin(a), -math.cos(a)


def bearing_of(dx: float, dz: float) -> float:
    return math.degrees(math.atan2(dx, -dz)) % 360


def _seg(side, a, b, inside):
    dx, dz = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dz)
    n = (dz / L, -dx / L)
    if (inside[0] - a[0]) * n[0] + (inside[1] - a[1]) * n[1] > 0:
        n = (-n[0], -n[1])
    return {"side": side, "a": a, "b": b, "n": n, "len": L}


def _bbox(quads):
    xs = [p[0] for q in quads for p in q]
    zs = [p[1] for q in quads for p in q]
    return {"x0": min(xs), "x1": max(xs), "z0": min(zs), "z1": max(zs)}


def turned(cx, cz, w, d, heading) -> dict:
    """A w × d box whose N side faces `heading`."""
    fx, fz = bearing_vec(heading)            # local north
    rx, rz = -fz, fx                         # local east
    P = lambda u, v: (cx + rx * u + fx * v, cz + rz * u + fz * v)
    nw, ne, se, sw = P(-w / 2, d / 2), P(w / 2, d / 2), P(w / 2, -d / 2), P(-w / 2, -d / 2)
    c = (cx, cz)
    q = [[nw, ne, se, sw]]
    return {"quads": q, "segs": [_seg("N", nw, ne, c), _seg("E", ne, se, c), _seg("S", se, sw, c), _seg("W", sw, nw, c)],
            "cx": cx, "cz": cz, "area": w * d, "arc": None, "heading": heading % 360,
            "mids": {"N": P(0, d / 2), "S": P(0, -d / 2), "E": P(w / 2, 0), "W": P(-w / 2, 0)}, **_bbox(q)}


def arc(cx, cz, r, b0, b1, width, facet, wall) -> dict:
    """A stretch of ring from bearing b0 clockwise to b1; its ends stand back wall/2 from those bearings."""
    sweep = (b1 - b0) % 360
    back = math.degrees(wall / 2 / r)
    a0, sw = b0 + back, sweep - 2 * back
    n = max(1, round(sweep / facet))
    ri, ro = r - width / 2, r + width / 2
    at = lambda rad, k: (cx + bearing_vec(a0 + sw * k / n)[0] * rad, cz + bearing_vec(a0 + sw * k / n)[1] * rad)
    quads = [[at(ro, k), at(ro, k + 1), at(ri, k + 1), at(ri, k)] for k in range(n)]
    segs = []
    for q in quads:
        c = (sum(p[0] for p in q) / 4, sum(p[1] for p in q) / 4)
        segs += [_seg("outer", q[0], q[1], c), _seg("inner", q[3], q[2], c)]
    first, last = quads[0], quads[-1]
    segs.append(_seg("start", first[3], first[0], at(r, 0.5)))
    segs.append(_seg("end", last[2], last[1], at(r, n - 0.5)))
    mx, mz = bearing_vec(b0 + sweep / 2)
    return {"quads": quads, "segs": segs, "cx": cx + mx * r, "cz": cz + mz * r, "area": math.radians(sw) * r * width,
            "arc": {"cx": cx, "cz": cz, "r": r, "from": b0 % 360, "sweep": sweep, "width": width, "facet": sw / n},
            "heading": None, "mids": {}, **_bbox(quads)}


def in_quad(q, x, z, tol=EPS) -> bool:
    """Inside a convex quad, or within tol of it."""
    sign = 0.0
    for k in range(4):
        (ax, az), (bx, bz) = q[k], q[(k + 1) % 4]
        L = math.hypot(bx - ax, bz - az)
        d = ((bx - ax) * (z - az) - (bz - az) * (x - ax)) / L
        if k == 0:   # which way round the quad goes: the far corner is inside
            ox, oz = q[2]
            sign = 1.0 if (bx - ax) * (oz - az) - (bz - az) * (ox - ax) > 0 else -1.0
        if d * sign < -tol:
            return False
    return True


def footprint(s) -> list:
    return s.get("quads") or [[(s["x0"], s["z0"]), (s["x1"], s["z0"]), (s["x1"], s["z1"]), (s["x0"], s["z1"])]]


def overlap(a, b) -> float:
    """How deep two footprints cut into each other (0: they do not)."""
    if min(a["x1"], b["x1"]) - max(a["x0"], b["x0"]) <= EPS or min(a["z1"], b["z1"]) - max(a["z0"], b["z0"]) <= EPS:
        return 0.0
    worst = 0.0
    for p in footprint(a):
        for q in footprint(b):
            depth = 1e9
            for poly in (p, q):
                for k in range(4):
                    (ax, az), (bx, bz) = poly[k], poly[(k + 1) % 4]
                    L = math.hypot(bx - ax, bz - az)
                    nx, nz = (bz - az) / L, -(bx - ax) / L
                    pa, qa = [x * nx + z * nz for x, z in p], [x * nx + z * nz for x, z in q]
                    depth = min(depth, max(pa) - min(qa), max(qa) - min(pa))
            worst = max(worst, depth)
    return worst


def box_segs(s) -> list:
    """Wall faces of any space, plain boxes included."""
    if s.get("segs"):
        return s["segs"]
    c = ((s["x0"] + s["x1"]) / 2, (s["z0"] + s["z1"]) / 2)
    nw, ne, se, sw = (s["x0"], s["z0"]), (s["x1"], s["z0"]), (s["x1"], s["z1"]), (s["x0"], s["z1"])
    return [_seg("N", nw, ne, c), _seg("E", ne, se, c), _seg("S", se, sw, c), _seg("W", sw, nw, c)]


# ------------------------------------------------------------------ gates: an opening at any angle
# gate = {p: middle of the opening on space a's wall, n: direction a -> b, t: to the right of n, gap: a's wall to b's wall, w}

def right_of(n):
    return -n[1], n[0]


def find_gate(a, b, max_gap, side=None):
    """The stretch of wall two spaces share, as (gate over the whole stretch, side of a, side of b), or None."""
    best = None
    for ref, oth, flip in ((a, b, False), (b, a, True)):
        for R in box_segs(ref):
            if R["side"] in ("inner", "outer") or (ref.get("shell") and not ref.get("slope") and R["side"] in "EW"):
                continue                     # a facet: the other space's flat side is the better reference
            n, t = R["n"], right_of(R["n"])
            lo_r, hi_r = sorted((R["a"][0] * t[0] + R["a"][1] * t[1], R["b"][0] * t[0] + R["b"][1] * t[1]))
            base = R["a"][0] * n[0] + R["a"][1] * n[1]
            by_side = {}
            for S in box_segs(oth):
                if S["n"][0] * n[0] + S["n"][1] * n[1] > -0.85:
                    continue
                e = sorted(((p[0] * t[0] + p[1] * t[1], p[0] * n[0] + p[1] * n[1] - base) for p in (S["a"], S["b"])))
                lo, hi = max(lo_r, e[0][0]), min(hi_r, e[1][0])
                if hi - lo <= EPS:
                    continue
                v = [e[0][1] + (e[1][1] - e[0][1]) * (u - e[0][0]) / (e[1][0] - e[0][0]) for u in (lo, hi)]
                if min(v) < -0.1 or max(v) > max_gap:
                    continue
                by_side.setdefault(S["side"], []).append((lo, hi, max(v)))
            for sd, got in by_side.items():
                lo, hi, gap = min(g[0] for g in got), max(g[1] for g in got), max(0.0, max(g[2] for g in got))
                side_a, side_b = (sd, R["side"]) if flip else (R["side"], sd)
                if (side and side != side_a) or (best and best[0]["w"] >= hi - lo - EPS):
                    continue
                m = (lo + hi) / 2
                p = (t[0] * m + n[0] * base, t[1] * m + n[1] * base)
                if flip:
                    p, n2 = (p[0] + n[0] * gap, p[1] + n[1] * gap), (-n[0], -n[1])
                else:
                    n2 = n
                best = ({"p": p, "n": n2, "t": right_of(n2), "gap": gap, "w": hi - lo}, side_a, side_b)
    return best


def seg_gate(S, w=None):
    """The gate of an opening to the outside, centred on one wall face."""
    m = ((S["a"][0] + S["b"][0]) / 2, (S["a"][1] + S["b"][1]) / 2)
    return {"p": m, "n": S["n"], "t": right_of(S["n"]), "gap": 0.0, "w": w or S["len"]}


def gate_pt(g, u, v):
    return g["p"][0] + g["t"][0] * u + g["n"][0] * v, g["p"][1] + g["t"][1] * u + g["n"][1] * v


def gate_cut(g, a, b, slack=0.12):
    """Which stretch (from, to, in metres from a) of the wall face a-b lies in the gate, or None."""
    L = math.hypot(b[0] - a[0], b[1] - a[1])
    d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
    if abs(d[0] * g["n"][0] + d[1] * g["n"][1]) > 0.6:
        return None
    lo, hi = 0.0, L
    for ax, c0, c1 in ((g["t"], -g["w"] / 2, g["w"] / 2), (g["n"], -slack, g["gap"] + slack)):
        s0 = (a[0] - g["p"][0]) * ax[0] + (a[1] - g["p"][1]) * ax[1]
        k = d[0] * ax[0] + d[1] * ax[1]
        if abs(k) < 1e-9:
            if not c0 <= s0 <= c1:
                return None
            continue
        u0, u1 = sorted(((c0 - s0) / k, (c1 - s0) / k))
        lo, hi = max(lo, u0), min(hi, u1)
    return (lo, hi) if hi - lo > EPS else None


def arc_path(A, p, q):
    """Points that carry a walk from p to q round an arc room, along its mean line."""
    b0, b1 = (bearing_of(x[0] - A["cx"], x[1] - A["cz"]) for x in (p, q))
    m = (360 - A["sweep"]) / 2
    rel = [(b - A["from"] + m) % 360 - m for b in (b0, b1)]       # both measured from the arc's start, so the walk stays inside it
    diff = rel[1] - rel[0]
    ease = min(4.0, abs(diff) / 3)
    if abs(diff) < 6:
        return []
    sgn = 1 if diff > 0 else -1
    lo, hi = rel[0] + sgn * ease, rel[1] - sgn * ease
    n = max(1, math.ceil(abs(hi - lo) / 5))
    out = []
    for k in range(n + 1):
        v = bearing_vec(A["from"] + lo + (hi - lo) * k / n)
        out.append((A["cx"] + v[0] * A["r"], A["cz"] + v[1] * A["r"]))
    return out


def span(A, side_a, B, side_b, bearing=None):
    """The straight passage that meets two arc rooms square on: along the line through their two centres, or at
    `bearing` when they share one. Returns (bearing from A's centre, where it leaves A, where it meets B), the
    two in metres along that bearing; None when no such line runs clear between them."""
    D = math.hypot(B["cx"] - A["cx"], B["cz"] - A["cz"])
    b = bearing if D < 0.05 else bearing_of(B["cx"] - A["cx"], B["cz"] - A["cz"])
    best = None
    for sa in (1, -1):
        for sb in (1, -1):
            p = sa * (A["r"] + (A["width"] if side_a == "outer" else -A["width"]) / 2)
            q = D + sb * (B["r"] + (B["width"] if side_b == "outer" else -B["width"]) / 2)
            go = 1 if q > p else -1
            if go != (sa if side_a == "outer" else -sa) or -go != (sb if side_b == "outer" else -sb):
                continue
            if any((b + (0 if s > 0 else 180) - R["from"]) % 360 > R["sweep"] for s, R in ((sa, A), (sb, B))):
                continue
            if best is None or abs(q - p) < abs(best[2] - best[1]):
                best = (b, p, q)
    return best


# ------------------------------------------------------------------ structure: seen, not walked

def structure_path(st, n=120):
    """Its centreline (ring: the tube's; disc: the rim; boom: the two ends; sphere: its middle) as [x, y, z] points.
    Angles round a ring start at `heading` and go up through its highest point (clockwise on the plan when it is flat)."""
    if st["shape"] == "boom":
        return [st["from"], st["to"]]
    if st["shape"] == "sphere":
        return [st["centre"]]
    f, r = bearing_vec(st["heading"]), bearing_vec(st["heading"] + 90)
    c, s = math.cos(math.radians(st["tilt"])), math.sin(math.radians(st["tilt"]))
    x, y, z = st["centre"]
    out = []
    a0, sweep = st["arc"] or (0.0, 360.0)
    n = max(8, round(n * sweep / 360))
    for k in range(n + 1):
        a = math.radians(a0 + sweep * k / n)
        u, v = st["radius"] * math.cos(a), st["radius"] * math.sin(a)
        out.append([x + f[0] * u + r[0] * c * v, y + s * v, z + f[1] * u + r[1] * c * v])
    return out
