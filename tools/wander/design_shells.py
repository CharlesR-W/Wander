"""Floors inside a tilted cylinder or a globe for the design page: [[shell]] entries and the spaces laid in them.

A shell is drawn (skin, glazed slot, glass end) and not walked; spaces with `shell = "<id>"` are level floors cut to its
inside. Places inside a shell are given along its plan heading: `run` in metres from its `from` end (a globe: from its
middle), and `across` to the right of that (facing along the heading). A floor's own sides are then N (far end), S (near
end), E (right) and W (left), like a turned room. A floor stops where a 1.8 m person would touch the skin.
"""
from __future__ import annotations

import math

from . import design_shapes as shp

HEAD = 1.8
SKIN = 0.3        # walking surface stops this far inside the outer skin


def _unit(v):
    L = math.sqrt(sum(x * x for x in v))
    return [x / L for x in v]


def _cross(a, b):
    return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def cylinder(p, q, radius, slot, width, slot_len) -> dict:
    """Geometry of a cylinder from p to q. slot: the direction its glazed slot faces, or None."""
    d = [b - a for a, b in zip(p, q)]
    L, ax = math.sqrt(sum(x * x for x in d)), _unit(d)
    flat = math.hypot(ax[0], ax[2])
    u = slot or ([0, -1, 0] if flat > 0.1 else [1, 0, 0])
    k = sum(a * b for a, b in zip(u, ax))
    e1 = _unit([a - k * b for a, b in zip(u, ax)])
    e2 = _cross(ax, e1)
    rim = lambda s: [[p[i] + ax[i] * s + radius * (e1[i] * math.cos(t) + e2[i] * math.sin(t)) for i in range(3)]
                     for t in (2 * math.pi * k / 32 for k in range(32))]
    h = math.radians(width / 2)
    side = lambda s, a: [p[i] + ax[i] * s + radius * (e1[i] * math.cos(a) + e2[i] * math.sin(a)) for i in range(3)]
    m = (L - slot_len) / 2
    return {"shape": "cylinder", "from": p, "to": q, "radius": radius, "len": L, "axis": ax, "e1": e1, "e2": e2,
            "heading": shp.bearing_of(ax[0], ax[2]), "sin": ax[1], "cos": flat, "rims": [rim(0), rim(L)],
            "slot": [side(m, -h), side(L - m, -h), side(L - m, h), side(m, h)] if slot else None,
            "slot_width": width, "slot_from": m, "slot_to": L - m}


def half_width(sh, level, u):
    """Half the walkable width at `u` along the heading on a floor at `level`, or a negative number outside."""
    R, out = sh["radius"] - SKIN, 1e9
    for y in (level, level + HEAD):
        if sh["shape"] == "globe":
            w2 = R * R - (y - sh["centre"][1]) ** 2 - u * u
        else:
            dy = y - sh["from"][1]
            s = u * sh["cos"] + dy * sh["sin"]
            if not SKIN / 2 <= s <= sh["len"] - SKIN / 2:
                return -1.0
            w2 = R * R - (dy * sh["cos"] - u * sh["sin"]) ** 2
        out = min(out, math.sqrt(w2) if w2 > 0 else -1.0)
    return out


def place(sh, u, v):
    """World x, z of a point `u` along the heading and `v` to its right."""
    c = sh["centre"] if sh["shape"] == "globe" else sh["from"]
    f = shp.bearing_vec(sh["heading"])
    return c[0] + f[0] * u - f[1] * v, c[2] + f[1] * u + f[0] * v


def floor(sh, level, run=None, notch=None, least=0.9):
    """A level floor as convex slices. notch: [side, u0, u1, across]: the strip beyond `across` on that side is open
    between u0 and u1 (a stair comes up through it). Returns the shape, or None when nothing is wide enough."""
    R = sh["radius"]
    lo, hi = (-R, R) if sh["shape"] == "globe" else (-R - 1, sh["len"] * sh["cos"] + R + 1)
    us = [lo + (hi - lo) * k / 4000 for k in range(4001)]
    ok = [u for u in us if half_width(sh, level, u) >= least]
    if not ok:
        return None
    u0, u1 = ok[0], ok[-1]
    full = (u0, u1)
    if run:
        u0, u1 = max(u0, run[0]), min(u1, run[1])
    if u1 - u0 < 0.5:
        return None
    step = 0.7 if u1 - u0 < 9 or sh["shape"] == "globe" else 1.5
    n = max(2, math.ceil((u1 - u0) / step))
    cuts = sorted({u0 + (u1 - u0) * k / n for k in range(n + 1)} | {x for x in (notch[1:3] if notch else []) if u0 < x < u1})
    cuts = [c for i, c in enumerate(cuts) if i == 0 or c - cuts[i - 1] > 0.02]
    in_notch = lambda a, b: bool(notch) and notch[1] - 0.03 <= a and b <= notch[2] + 0.03
    P = lambda u, v: place(sh, u, v)
    quads, segs, area = [], [], 0.0
    for a, b in zip(cuts, cuts[1:]):
        wa, wb = half_width(sh, level, a), half_width(sh, level, b)
        e, w, side = [wa, wb], [-wa, -wb], "EW"
        names = {"E": "E", "W": "W"}
        if in_notch(a, b):
            names[notch[0]] = "notch"
            if notch[0] == "E":
                e = [min(wa, notch[3]), min(wb, notch[3])]
            else:
                w = [max(-wa, -notch[3]), max(-wb, -notch[3])]
        q = [P(b, w[1]), P(b, e[1]), P(a, e[0]), P(a, w[0])]
        c = P((a + b) / 2, (sum(e) + sum(w)) / 4)
        quads.append(q)
        area += (b - a) * (e[0] + e[1] - w[0] - w[1]) / 2
        segs += [shp._seg(names["E"], q[1], q[2], c), shp._seg(names["W"], q[3], q[0], c)]
    mid = P((u0 + u1) / 2, 0)
    segs += [shp._seg("N", quads[-1][0], quads[-1][1], mid), shp._seg("S", quads[0][2], quads[0][3], mid)]
    if notch:
        sg = 1 if notch[0] == "E" else -1
        for u, back in ((notch[1], -1), (notch[2], 1)):   # the two short edges of the opening
            w = half_width(sh, level, u)
            if u0 < u < u1 and w > notch[3] + 0.1:
                segs.append(shp._seg("hatch", P(u, sg * notch[3]), P(u, sg * w), P(u + back * 0.5, sg * notch[3])))
    return {"quads": quads, "segs": segs, "cx": mid[0], "cz": mid[1], "area": area, "arc": None, "heading": sh["heading"],
            "mids": {}, "shell": sh["id"], "run": [u0, u1], "ends": [u0 - full[0] < 0.05, full[1] - u1 < 0.05],
            "across": max(half_width(sh, level, c) for c in cuts) * 2, **shp._bbox(quads)}
