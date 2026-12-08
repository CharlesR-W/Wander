"""Generated trees for the nature set (assets/shared/prefabs/nature/): Scots pine, wind-bent oak,
dead snag. Each tree is

  mesh/<name>.obj          near mesh: bark tubes (surface 0) + crossed foliage cards (surface 1)
  mesh/<name>_far.obj      far impostor: two crossed cards, trimmed to the covered cells of a 12x20 grid
                           (about 80-96 triangles; less empty alpha-tested area than two full quads)
  mesh/<name>_shadow.obj   opaque shadow proxy: bark + a few crown blobs, drawn shadows-only (alpha-card
                           shadows cost 20-70 ms on the Intel GPU inside a stand)
  textures/<name>_far.png  the impostor atlas: the near mesh rasterised here from +Z (left half) and
                           +X (right half) with the same crown AO the shader applies, so near and far match
  materials/<name>_*.tres  bark (nature_bark.gdshader), foliage + impostor (nature_foliage.gdshader)
  <name>.tscn              Near + Far, cross-faded per tree by shader dither (lod_role) between NEAR_END -/+ MARGIN,
                           with node visibility ranges 4 m wider; Shadow (to NEAR_END + MARGIN); trunk collider;
                           metadata summary / radius / tris / tris_far

Also writes the ground-cover prefabs (COVER: heather, moor grass, gorse: 3 crossed cards each).
Run: python3 -I gen_trees.py [names]. Edit the numbers in TREES and re-run; never edit the outputs.
Foliage textures: textures/pine_tufts.png, leaf_sprays.png (2x2 atlases, key_art.py).
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
NAT = HERE.parent
ROOT = NAT.parents[3]
RES = "res://assets/shared/prefabs/nature"
NEAR_END = 32.0     # m: near mesh fades out over NEAR_END..+MARGIN, impostor fades in over NEAR_END-MARGIN..NEAR_END (70 m cost 20+ ms more inside a dense stand on the UHD 630: tiny alpha cards)
MARGIN = 4.0      # m: a narrower dither band shows less of the stipple where near and far crowns differ

# bark: (albedo, normal (GL), roughness) texture paths under res://, shader tint/uv parameters. Tints are
# linear multipliers on the albedo. pine_bark_* = Poly Haven pine_tree_01 bark (CC0), dark grey-brown plates;
# the old ambientCG Bark004 was a pale grey (sRGB 150) that read white in daylight at any distance.
PINE_BARK = (f"{RES}/textures/pine_bark_diff.jpg", f"{RES}/textures/pine_bark_nor_gl.jpg", f"{RES}/textures/pine_bark_rough.jpg")
LIB_BARK1 = tuple(f"res://assets/library/textures/Bark001/Bark001_1K-JPG_{k}.jpg" for k in ("Color", "NormalGL", "Roughness"))
BARK = {
    # Scots pine: grey-brown plates low, orange-red flaky bark up in the crown (kept dark: it is a small,
    # shaded area, and a bright trunk is what made a far stand read as pale sticks)
    "pine": (PINE_BARK, dict(tint_low=(1.0, 0.94, 0.88), tint_high=(1.5, 1.0, 0.75), tint_from=0.45, tint_to=0.7, uv=(1.0, 0.5))),
    "spruce": (PINE_BARK, dict(tint_low=(0.95, 0.9, 0.86), tint_high=(1.05, 0.9, 0.8), tint_from=0.0, tint_to=1.0, uv=(1.2, 0.6))),
    "oak": (LIB_BARK1, dict(tint_low=(0.3, 0.29, 0.26), tint_high=(0.3, 0.29, 0.26), tint_from=0.0, tint_to=1.0, uv=(1.2, 1.0))),
    "dead": (LIB_BARK1, dict(tint_low=(0.72, 0.7, 0.66), tint_high=(0.82, 0.8, 0.76), tint_from=0.0, tint_to=1.0, uv=(1.4, 1.0))),
}
FOLIAGE = {
    # atlas, anchor of the twig base inside a cell (x right, y down, 0..1), card aspect (w/len)
    "pine": ("pine_tufts", (0.04, 0.62), 1.0),
    "oak": ("leaf_sprays", (0.05, 0.90), 1.0),
    "spruce": ("spruce_sprays", (0.04, 0.50), 1.0),   # make_conifer_sprays.py: fir sprigs from Poly Haven fir_tree_01
}


# ------------------------------------------------------------------ small vector helpers
def v(*a):
    return np.array(a, dtype=np.float64)


def unit(a):
    n = np.linalg.norm(a)
    return a / n if n > 1e-9 else a


def perp(d):
    a = v(0, 1, 0) if abs(d[1]) < 0.9 else v(1, 0, 0)
    return unit(np.cross(d, a))


def rot(axis, ang, x):
    axis = unit(axis)
    return x * math.cos(ang) + np.cross(axis, x) * math.sin(ang) + axis * np.dot(axis, x) * (1 - math.cos(ang))


class Tree:
    def __init__(self):
        self.P = {"bark": [], "leaf": []}   # lists of (pos, normal, uv) triangles

    def tube(self, path, radii, sides=6):
        path = [np.asarray(p, float) for p in path]
        n = len(path)
        T = [unit(path[min(i + 1, n - 1)] - path[max(i - 1, 0)]) for i in range(n)]
        N = [perp(T[0])]
        for i in range(1, n):   # parallel transport
            b = np.cross(T[i - 1], T[i])
            if np.linalg.norm(b) < 1e-8:
                N.append(N[-1])
            else:
                ang = math.acos(max(-1.0, min(1.0, float(np.dot(T[i - 1], T[i])))))
                N.append(unit(rot(b, ang, N[-1])))
        circ = 2 * math.pi * radii[0]
        L = [0.0]
        for i in range(1, n):
            L.append(L[-1] + float(np.linalg.norm(path[i] - path[i - 1])))
        rings = []
        for i in range(n):
            B = np.cross(T[i], N[i])
            ring = []
            for s in range(sides + 1):
                a = 2 * math.pi * s / sides
                d = N[i] * math.cos(a) + B * math.sin(a)
                ring.append((path[i] + d * radii[i], d, (s / sides * circ, L[i])))
            rings.append(ring)
        for i in range(n - 1):
            for s in range(sides):
                a, b, c, d = rings[i][s], rings[i][s + 1], rings[i + 1][s + 1], rings[i + 1][s]
                self.P["bark"] += [(a, c, b), (a, d, c)]

    def card(self, anchor, along, up, length, width, cell, cols, anc, flip=False, normal=None):
        """Quad with the cell's twig base (anc) at `anchor`, image x along `along`, image -y along `up`."""
        along, up = unit(along), unit(up)
        if flip:
            up = -up
        nrm = unit(np.cross(along, up)) if normal is None else normal
        cx, cy = cell % cols, cell // cols
        x0, x1 = -anc[0] * length, (1 - anc[0]) * length
        y0, y1 = -(1 - anc[1]) * width, anc[1] * width      # image bottom .. image top
        corners = []
        for (x, y, u, w) in ((x0, y0, 0, 1), (x1, y0, 1, 1), (x1, y1, 1, 0), (x0, y1, 0, 0)):
            corners.append((anchor + along * x + up * y, nrm, ((cx + u) / cols, (cy + w) / cols)))
        a, b, c, d = corners
        self.P["leaf"] += [(a, b, c), (a, c, d)]

    def tris(self):
        return len(self.P["bark"]) + len(self.P["leaf"])

    def arrays(self, mat):
        tri = self.P[mat]
        if not tri:
            return np.zeros((0, 3, 3)), np.zeros((0, 3, 3)), np.zeros((0, 3, 2))
        pos = np.array([[c[0] for c in t] for t in tri])
        nrm = np.array([[c[1] for c in t] for t in tri])
        uv = np.array([[c[2] for c in t] for t in tri])
        return pos, nrm, uv


# ------------------------------------------------------------------ species
def wobble_path(rnd, start, direction, length, n, bend, droop=0.0, curl=0.0):
    pts = [np.asarray(start, float)]
    d = unit(np.asarray(direction, float))
    step = length / (n - 1)
    for i in range(1, n):
        d = unit(d + v(rnd.uniform(-bend, bend), rnd.uniform(-bend, bend) - droop + curl * i / n, rnd.uniform(-bend, bend)))
        pts.append(pts[-1] + d * step)
    return pts


def foliage_normal(p, c):
    return unit(p - c)


def trunk_point(trunk, h):
    """Point on a trunk polyline (from y -0.3) at height h."""
    for k in range(len(trunk) - 1):
        if trunk[k + 1][1] >= h or k == len(trunk) - 2:
            s = (h - trunk[k][1]) / max(trunk[k + 1][1] - trunk[k][1], 1e-6)
            return trunk[k] + (trunk[k + 1] - trunk[k]) * min(max(s, 0.0), 1.0)


def scots_pine(seed, H, crown_lo_f=0.45, card_k=0.8):
    """Scots pine: straight trunk bare to crown_lo_f of the height, then many near-level branches carrying
    overlapping needle clouds along their outer half, so the crown reads as one dark tufted mass with a
    ragged, flat-ish top (not a few separate puffs on sticks). card_k scales the needle cards: their total
    area is the alpha-test overdraw inside a stand (kept within ~10% of the 2026-12-07 sparse version)."""
    rnd = random.Random(seed)
    t = Tree()
    s15 = H / 15
    lean = v(rnd.uniform(-0.04, 0.04), 1, rnd.uniform(-0.04, 0.04))
    trunk = wobble_path(rnd, (0, -0.3, 0), lean, H + 0.3, 9, 0.05)
    rb = 0.018 * H
    radii = [rb * (1.25 if i == 0 else 1.0) * (1 - 0.8 * i / 8) for i in range(9)]
    t.tube(trunk, radii, sides=8)
    crown_lo = crown_lo_f * H
    tip = trunk[-1]
    centre = v(tip[0], (crown_lo + H) / 2 + 0.3, tip[2])
    nb = int((14 + H * 0.8) * max(1.0, (1 - crown_lo_f) / 0.55))   # same branch spacing up a longer crown
    ang0 = rnd.uniform(0, 6.28)
    cards = []
    for i in range(nb):
        f = i / (nb - 1)
        h = crown_lo + f * (H - crown_lo - 0.7)
        base = trunk_point(trunk, h)
        az = ang0 + i * 2.4 + rnd.uniform(-0.3, 0.3)
        # widest a third of the way up the crown, rounded to a broad flat-ish top
        L = (1.6 + 2.4 * math.sin(math.pi * min(1.0, 0.15 + 0.95 * (1 - f)))) * s15 * rnd.uniform(0.75, 1.15)
        elev = rnd.uniform(-0.05, 0.25) + 0.3 * f
        d = v(math.cos(az), elev, math.sin(az))
        path = wobble_path(rnd, base, d, L, 4, 0.12, droop=0.04, curl=0.2)
        t.tube(path, [0.1 * s15 * (1 - 0.8 * j / 3) for j in range(4)], sides=4)
        out = unit(path[-1] - path[0])
        # several small clouds strung along the outer two thirds (3-4 cards each) rather than a few big
        # ones: the same card area covers more of the silhouette, with less self-overlap (= overdraw)
        nclouds = 4 if L > 2.2 * s15 else 3
        for c in range(nclouds):
            q = 1.0 - c * rnd.uniform(0.2, 0.25)
            seg = min(int(q * 3), 2)
            cpt = path[seg] + (path[seg + 1] - path[seg]) * (q * 3 - seg)
            ncard = rnd.randint(3, 4)
            sz = 1.0 - 0.1 * c
            for j in range(ncard):
                a = rnd.uniform(0, 6.28)
                el = rnd.uniform(-0.3, 0.9)
                dd = unit(v(math.cos(a), el, math.sin(a)) + out * 0.7)
                cards.append((cpt - dd * 0.3 * s15, dd, rnd.uniform(1.15, 1.6) * sz * s15 * card_k))
    for j in range(9):   # leader tuft
        a = rnd.uniform(0, 6.28)
        cards.append((tip - v(0, 0.6, 0), unit(v(math.cos(a) * 0.7, 1.0, math.sin(a) * 0.7)), rnd.uniform(0.9, 1.25) * s15))
    for (p, dd, size) in cards:
        side = unit(np.cross(dd, v(0, 1, 0)))
        if np.linalg.norm(side) < 0.1:
            side = v(1, 0, 0)
        upv = unit(np.cross(side, dd))
        roll = rnd.uniform(-0.35, 0.35)
        cell = rnd.randrange(4)
        n = foliage_normal(p, centre)
        # a near-horizontal plate (pine foliage hangs in flat clouds) and a vertical card across it
        t.card(p, dd, rot(dd, roll, side), size, size, cell, 2, FOLIAGE["pine"][1], rnd.random() < 0.5, normal=n)
        t.card(p, dd, rot(dd, roll, upv), size * 0.9, size * 0.9, (cell + 1) % 4, 2, FOLIAGE["pine"][1], rnd.random() < 0.5, normal=n)
    rad = v(max(2.0, 0.3 * H), (H - crown_lo) / 2 + 0.6, max(2.0, 0.3 * H))
    return t, centre, rad, rb * 1.1


def spruce(seed, H):
    """Norway spruce / fir: one straight stem, branch whorls from near the ground to the tip, long drooping
    branches at the base shortening to a spire, each carrying flat fir sprays (spruce_sprays atlas) in an X
    across the branch so the cone is solid from every side and from above."""
    rnd = random.Random(seed)
    t = Tree()
    lean = v(rnd.uniform(-0.02, 0.02), 1, rnd.uniform(-0.02, 0.02))
    trunk = wobble_path(rnd, (0, -0.3, 0), lean, H + 0.3, 8, 0.02)
    rb = 0.019 * H
    t.tube(trunk, [rb * (1.3 if i == 0 else 1.0) * (1 - 0.9 * i / 7) for i in range(8)], sides=7)
    lo = 0.07 * H + rnd.uniform(0.3, 0.8)
    step = 0.5 * H / 15
    nwh = int((H - 0.8 - lo) / step)
    centre = v(0, lo + (H - lo) * 0.38, 0)
    anc = FOLIAGE["spruce"][1]
    ang0 = rnd.uniform(0, 6.28)
    for w in range(nwh + 1):
        h = lo + w * step + rnd.uniform(-0.1, 0.1) * step
        f = (h - lo) / (H - lo)
        base = trunk_point(trunk, h)
        nbr = 4 if f < 0.75 else 3
        for k in range(nbr):
            az = ang0 + w * 0.9 + k * 6.283 / nbr + rnd.uniform(-0.35, 0.35)
            L = (0.2 + 0.17 * (H - h)) * rnd.uniform(0.8, 1.1)
            elev = -0.35 + 0.6 * f + rnd.uniform(-0.08, 0.08)       # low branches droop, the top ones rise
            d = v(math.cos(az), elev, math.sin(az))
            if L > 1.6:
                path = wobble_path(rnd, base, d, L * 0.8, 3, 0.05, droop=0.0, curl=0.12)
                t.tube(path, [0.06 * H / 15, 0.025 * H / 15, 0.01], sides=3)
            dd = unit(d + v(0, 0.12, 0))
            side = unit(np.cross(dd, v(0, 1, 0)))
            if np.linalg.norm(side) < 0.1:
                side = v(1, 0, 0)
            size = L * 1.05 + 0.2
            n = unit(v(base[0] - centre[0], 0, base[2] - centre[2]) + dd + v(0, 0.35, 0))
            cell = rnd.randrange(4)
            tilt = rnd.uniform(0.55, 0.8)
            # X across the branch: each plate tilted ~40 deg from level, one each way
            t.card(base, dd, rot(dd, tilt, side), size, size, cell, 2, anc, rnd.random() < 0.5, normal=n)
            t.card(base, dd, rot(dd, -tilt, side), size * 0.92, size * 0.92, (cell + 1) % 4, 2, anc, rnd.random() < 0.5, normal=n)
    tip = trunk[-1]
    for j in range(4):   # leader
        a = j * 1.57 + rnd.uniform(-0.2, 0.2)
        t.card(tip - v(0, 1.1 * H / 15, 0), v(0, 1, 0), v(math.cos(a), 0, math.sin(a)), 1.3 * H / 15, 1.0 * H / 15, j % 4, 2, anc,
               normal=v(math.cos(a), 0.6, math.sin(a)))
    rad = v(0.23 * H * 0.8, (H - lo) * 0.5, 0.23 * H * 0.8)
    return t, centre, rad, rb * 1.1


def wind_oak(seed, H):
    """Wind-bent sessile oak/hawthorn: leans and streams toward +X (leeward), crown flattened on top."""
    rnd = random.Random(seed)
    t = Tree()
    trunk = wobble_path(rnd, (0, -0.6, 0), v(0.28, 1, rnd.uniform(-0.08, 0.08)), 0.42 * H + 0.6, 5, 0.06, curl=0.0)
    rb = 0.045 * H
    t.tube(trunk, [rb * 1.3, rb, rb * 0.92, rb * 0.85, rb * 0.8], sides=8)
    fork = trunk[-1]
    centre = fork + v(0.55 * H * 0.35, 0.22 * H, 0)
    cards = []
    limbs = rnd.randint(3, 4)
    for i in range(limbs):
        az = -1.0 + 2.0 * i / (limbs - 1) + rnd.uniform(-0.25, 0.25)   # fan mostly toward +X
        d = v(math.cos(az) * 1.0 + 0.5, 0.9 + rnd.uniform(-0.2, 0.2), math.sin(az) * 0.9)
        L = H * rnd.uniform(0.42, 0.55)
        limb = wobble_path(rnd, fork, d, L, 5, 0.15, droop=0.12, curl=0.0)
        t.tube(limb, [rb * 0.7 * (1 - 0.75 * j / 4) for j in range(5)], sides=6)
        for s in range(rnd.randint(3, 4)):   # secondary branches
            q = rnd.uniform(0.35, 0.8)
            seg = min(int(q * 4), 3)
            p = limb[seg] + (limb[seg + 1] - limb[seg]) * (q * 4 - seg)
            dd = unit(unit(limb[-1] - limb[0]) + v(rnd.uniform(-0.6, 0.8), rnd.uniform(-0.1, 0.5), rnd.uniform(-0.7, 0.7)))
            br = wobble_path(rnd, p, dd, H * rnd.uniform(0.18, 0.28), 4, 0.2, droop=0.05)
            t.tube(br, [rb * 0.28 * (1 - 0.7 * j / 3) for j in range(4)], sides=4)
            for k in range(rnd.randint(12, 15)):
                qq = rnd.uniform(0.3, 1.0)
                sg = min(int(qq * 3), 2)
                pp = br[sg] + (br[sg + 1] - br[sg]) * (qq * 3 - sg)
                cards.append((pp, unit(unit(br[-1] - br[0]) + v(0.4, rnd.uniform(-0.1, 0.4), 0)), rnd.uniform(0.75, 1.1) * H / 7))
        for k in range(rnd.randint(10, 13)):
            qq = rnd.uniform(0.55, 1.0)
            sg = min(int(qq * 4), 3)
            pp = limb[sg] + (limb[sg + 1] - limb[sg]) * (qq * 4 - sg)
            cards.append((pp, unit(unit(limb[-1] - limb[0]) + v(0.5, rnd.uniform(-0.2, 0.3), rnd.uniform(-0.4, 0.4))), rnd.uniform(0.8, 1.15) * H / 7))
    for (p, dd, size) in cards:
        side = unit(np.cross(dd, v(0, 1, 0)))
        if np.linalg.norm(side) < 0.1:
            side = v(0, 0, 1)
        upv = unit(np.cross(side, dd))
        n = foliage_normal(p, centre)
        cell = rnd.randrange(4)
        roll = rnd.uniform(-0.5, 0.5)
        t.card(p, dd, rot(dd, roll, upv), size, size, cell, 2, FOLIAGE["oak"][1], rnd.random() < 0.5, normal=n)
        t.card(p, dd, rot(dd, roll, side), size * 0.85, size * 0.85, (cell + 2) % 4, 2, FOLIAGE["oak"][1], rnd.random() < 0.5, normal=n)
    rad = v(0.42 * H, 0.26 * H, 0.36 * H)
    return t, centre, rad, rb * 1.2


def dead_snag(seed, H):
    rnd = random.Random(seed)
    t = Tree()
    trunk = wobble_path(rnd, (0, -0.3, 0), v(rnd.uniform(-0.1, 0.1), 1, rnd.uniform(-0.1, 0.1)), H + 0.3, 8, 0.07)
    rb = 0.035 * H
    t.tube(trunk, [rb * (1.3 if i == 0 else 1.0) * (1 - 0.7 * i / 7) for i in range(8)], sides=7)
    nb = rnd.randint(10, 13)
    for i in range(nb):
        f = 0.3 + 0.65 * i / (nb - 1)
        k = min(int(f * 7), 6)
        base = trunk[k] + (trunk[k + 1] - trunk[k]) * (f * 7 - k)
        az = i * 2.4 + rnd.uniform(-0.4, 0.4)
        d = v(math.cos(az), rnd.uniform(0.3, 1.1), math.sin(az))
        L = H * rnd.uniform(0.22, 0.42) * (1.1 - 0.5 * f)
        br = wobble_path(rnd, base, d, L, 5, 0.22, droop=0.03, curl=0.1)
        r0 = rb * 0.45 * (1 - 0.5 * f)
        t.tube(br, [r0 * (1 - 0.85 * j / 4) for j in range(5)], sides=5)
        for s in range(rnd.randint(2, 4)):
            q = rnd.uniform(0.3, 0.85)
            seg = min(int(q * 4), 3)
            p = br[seg] + (br[seg + 1] - br[seg]) * (q * 4 - seg)
            dd = unit(unit(br[-1] - br[0]) + v(rnd.uniform(-0.8, 0.8), rnd.uniform(0.0, 0.8), rnd.uniform(-0.8, 0.8)))
            tw = wobble_path(rnd, p, dd, L * rnd.uniform(0.3, 0.5), 4, 0.3)
            t.tube(tw, [r0 * 0.4 * (1 - 0.85 * j / 3) for j in range(4)], sides=4)
    centre = v(0, H * 0.6, 0)
    return t, centre, v(H * 0.3, H * 0.3, H * 0.3), rb * 1.2


TREES = {
    # name: (builder, seed, height m, bark, foliage, tint, sway, summary)
    "tree_pine_a": (lambda s, h: scots_pine(s, h, 0.45, 0.85), 11, 15.0, "pine", "pine", (0.48, 0.62, 0.44), 0.07,
                    "Scots pine, mature: straight trunk bare to under half its height, orange upper bark, dense flat-topped tufted crown"),
    "tree_pine_b": (lambda s, h: scots_pine(s, h, 0.3, 0.8), 23, 11.5, "pine", "pine", (0.5, 0.64, 0.46), 0.06,
                    "Scots pine, younger: full crown from a quarter of its height, conical-rounded"),
    "tree_spruce_a": (spruce, 31, 18.0, "spruce", "spruce", (0.9, 0.95, 0.9), 0.05,
                      "Norway spruce / fir: dark narrow cone of drooping branch whorls from near the ground to a spire top"),
    "tree_spruce_b": (spruce, 37, 11.0, "spruce", "spruce", (0.92, 0.97, 0.92), 0.04,
                      "Norway spruce / fir, younger: dark cone of branch whorls to the ground"),
    "tree_oak_wind": (wind_oak, 5, 7.0, "oak", "oak", (0.34, 0.54, 0.56), 0.05,
                      "Wind-bent sessile oak / hawthorn: short leaning trunk, crown streaming toward +X (leeward)"),
    "tree_oak_wind_b": (wind_oak, 17, 5.5, "oak", "oak", (0.36, 0.56, 0.58), 0.04,
                        "Wind-bent sessile oak / hawthorn, smaller: leaning toward +X"),
    "tree_dead": (dead_snag, 7, 9.0, "dead", None, (1, 1, 1), 0.02,
                  "Dead snag: bleached silver-grey trunk and bare branches"),
}


# ------------------------------------------------------------------ outputs
def write_obj(path, surfaces):
    """surfaces: list of (name, pos[T,3,3], nrm[T,3,3], uv[T,3,2]); OBJ v/vt/vn per corner, usemtl per surface."""
    lines = [f"mtllib {path.with_suffix('.mtl').name}"]
    mtl = []
    vi = 1
    for name, pos, nrm, uv in surfaces:
        if len(pos) == 0:
            continue
        mtl.append(f"newmtl {name}\nKd 1 1 1\n")
        flat_p, flat_n, flat_t = pos.reshape(-1, 3), nrm.reshape(-1, 3), uv.reshape(-1, 2)
        lines += [f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}" for p in flat_p]
        lines += [f"vt {t[0]:.5f} {1 - t[1]:.5f}" for t in flat_t]    # OBJ v is up; Godot flips back
        lines += [f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}" for n in flat_n]
        lines.append(f"usemtl {name}")
        for i in range(len(pos)):
            a, b, c = vi + 3 * i, vi + 3 * i + 1, vi + 3 * i + 2
            lines.append(f"f {a}/{a}/{a} {b}/{b}/{b} {c}/{c}/{c}")
        vi += len(flat_p)
    path.write_text("\n".join(lines) + "\n")
    path.with_suffix(".mtl").write_text("\n".join(mtl))
    imp = Path(str(path) + ".import")
    if not imp.exists():   # no auto-LOD: it collapses foliage cards; the impostor is the far LOD
        imp.write_text('[remap]\n\nimporter="wavefront_obj"\nimporter_version=1\ntype="Mesh"\n\n[params]\n\n'
                       "generate_tangents=true\ngenerate_lods=false\ngenerate_shadow_mesh=true\n"
                       "generate_lightmap_uv2=false\ngenerate_lightmap_uv2_texel_size=0.2\n"
                       "scale_mesh=Vector3(1, 1, 1)\noffset_mesh=Vector3(0, 0, 0)\nforce_disable_mesh_compression=false\n")


def ao_of(p, centre, rad, ao_min):
    """Same as nature_foliage.gdshader's vertex AO."""
    q = (p - centre) / rad
    L = np.linalg.norm(q, axis=-1)
    s = np.clip((L - 0.1) / 0.9, 0, 1)
    s = s * s * (3 - 2 * s)
    ao = ao_min + (1 - ao_min) * s
    hk = np.clip(q[..., 1] * 0.5 + 0.5, 0, 1)
    low = ao_min + (1 - ao_min) * 0.6
    return ao * (low + (1 - low) * hk)


def load_tex(path):
    im = np.asarray(Image.open(path).convert("RGBA"), dtype=np.float32) / 255.0
    rgb = im[..., :3] ** 2.2    # work in linear
    return np.concatenate([rgb, im[..., 3:]], -1)


def raster(tris, views, size, ppm):
    """tris: list of (pos[3,3], uvs[3,2], col[3,3] linear per-corner multiplier, tex RGBA, wrap, uv_scale).
    views: function mapping world pos -> (sx, sy, depth) in metres; returns RGBA float image (linear)."""
    W, Hh = size
    img = np.zeros((Hh, W, 4), np.float32)
    zb = np.full((Hh, W), -1e9, np.float32)
    for pos, uvs, col, tex, wrap, uvs_scale in tris:
        sx = pos[:, 0] * ppm
        sy = pos[:, 1] * ppm
        x0, x1 = int(max(math.floor(sx.min()), 0)), int(min(math.ceil(sx.max()), W - 1))
        y0, y1 = int(max(math.floor(sy.min()), 0)), int(min(math.ceil(sy.max()), Hh - 1))
        if x1 < x0 or y1 < y0:
            continue
        xs, ys = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        (ax, ay), (bx, by), (cx, cy) = (sx[0], sy[0]), (sx[1], sy[1]), (sx[2], sy[2])
        den = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(den) < 1e-9:
            continue
        w0 = ((by - cy) * (xs - cx) + (cx - bx) * (ys - cy)) / den
        w1 = ((cy - ay) * (xs - cx) + (ax - cx) * (ys - cy)) / den
        w2 = 1 - w0 - w1
        inside = (w0 >= -1e-4) & (w1 >= -1e-4) & (w2 >= -1e-4)
        if not inside.any():
            continue
        z = w0 * pos[0, 2] + w1 * pos[1, 2] + w2 * pos[2, 2]
        u = (w0 * uvs[0, 0] + w1 * uvs[1, 0] + w2 * uvs[2, 0]) * uvs_scale[0]
        vv = (w0 * uvs[0, 1] + w1 * uvs[1, 1] + w2 * uvs[2, 1]) * uvs_scale[1]
        th, tw = tex.shape[:2]
        if wrap:
            ti = (np.floor(vv * th).astype(int)) % th
            tj = (np.floor(u * tw).astype(int)) % tw
        else:
            ti = np.clip((vv * th).astype(int), 0, th - 1)
            tj = np.clip((u * tw).astype(int), 0, tw - 1)
        s = tex[ti, tj]
        ok = inside & (s[..., 3] > 0.5)
        sub = zb[y0:y1 + 1, x0:x1 + 1]
        ok &= z > sub
        if not ok.any():
            continue
        c = w0[..., None] * col[0] + w1[..., None] * col[1] + w2[..., None] * col[2]
        blk = img[y0:y1 + 1, x0:x1 + 1]
        blk[ok, :3] = s[ok, :3] * c[ok]
        blk[ok, 3] = 1.0
        sub[ok] = z[ok]
    return img


def bleed(rgb, have, iters=16):
    col = rgb * have[..., None]
    w = have.astype(np.float32)
    for _ in range(iters):
        pc = np.pad(col, ((1, 1), (1, 1), (0, 0)), mode="edge")
        pw = np.pad(w, 1, mode="edge")
        sc = sum(pc[1 + dy:pc.shape[0] - 1 + dy, 1 + dx:pc.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        sw = sum(pw[1 + dy:pw.shape[0] - 1 + dy, 1 + dx:pw.shape[1] - 1 + dx] for dy in (-1, 0, 1) for dx in (-1, 0, 1))
        new = (w == 0) & (sw > 0)
        col[new] = sc[new] / sw[new][:, None]
        w = np.where(new, 1.0, w)
    col[w == 0] = rgb[have].mean(0) if have.any() else 0
    return col


def res_path(r):
    return ROOT / r.replace("res://", "")


def bake_impostor(name, t, centre, rad, bark, fol, tint, ao_min, H):
    bark_paths, bp = BARK[bark]
    bark_tex = load_tex(res_path(bark_paths[0]))
    leaf_tex = load_tex(NAT / f"textures/{FOLIAGE[fol][0]}.png") if fol else None
    bpos, _, buv = t.arrays("bark")
    lpos, _, luv = t.arrays("leaf")
    allp = np.concatenate([bpos.reshape(-1, 3), lpos.reshape(-1, 3)])
    ymin, ymax = -0.3, float(allp[:, 1].max()) + 0.2
    half = float(max(np.abs(allp[:, 0]).max(), np.abs(allp[:, 2]).max())) + 0.2
    Hm, Wm = ymax - ymin, 2 * half
    ppm = min(1024 / Hm, 512 / Wm)
    ws, hs = int(math.ceil(Wm * ppm / 4) * 4), int(math.ceil(Hm * ppm / 4) * 4)
    SS = 3
    # shader tints are Vector3 parameters, i.e. linear multipliers (no sRGB conversion): same here
    tint_lin = np.array(tint) * FOLIAGE_GAIN
    lowc, highc = np.array(bp["tint_low"]), np.array(bp["tint_high"])
    out = []
    for view in range(2):
        def proj(p):
            # view 0: camera on +Z looking -Z: screen x = +X. view 1: camera on +X looking -X: screen x = -Z
            sx = (p[..., 0] if view == 0 else -p[..., 2]) + half
            sy = ymax - p[..., 1]
            d = p[..., 2] if view == 0 else p[..., 0]
            return np.stack([sx, sy, d], -1)
        tris = []
        for i in range(len(bpos)):
            hk = np.clip((bpos[i][:, 1] - bp["tint_from"] * H) / max((bp["tint_to"] - bp["tint_from"]) * H, 1e-3), 0, 1)
            hk = hk * hk * (3 - 2 * hk)
            col = (lowc[None] * (1 - hk[:, None]) + highc[None] * hk[:, None]) * BARK_GAIN   # bark faces sideways: lit differently from an up-lit card
            tris.append((proj(bpos[i]), buv[i], col, bark_tex, True, bp["uv"]))
        if fol:
            ao = ao_of(lpos, centre, rad, ao_min)
            for i in range(len(lpos)):
                col = tint_lin[None] * ao[i][:, None]
                tris.append((proj(lpos[i]), luv[i], col, leaf_tex, False, (1, 1)))
        img = raster(tris, None, (ws * SS, hs * SS), ppm * SS)
        # downsample: average colour over covered samples, coverage = alpha
        a = img[..., 3].reshape(hs, SS, ws, SS).mean((1, 3))
        rgb = (img[..., :3] * img[..., 3:]).reshape(hs, SS, ws, SS, 3).sum((1, 3)) / np.maximum(
            img[..., 3].reshape(hs, SS, ws, SS).sum((1, 3)), 1e-6)[..., None]
        out.append((rgb, a))
    rgb = np.concatenate([out[0][0], out[1][0]], 1)
    a = np.concatenate([out[0][1], out[1][1]], 1)
    rgb = bleed(rgb, a > 0.02)
    srgb = np.clip(rgb, 0, 1) ** (1 / 2.2)
    a2 = np.clip(a * 1.25, 0, 1)    # thin twigs stay above the 0.5 cut
    Image.fromarray((np.concatenate([srgb, a2[..., None]], -1) * 255 + 0.5).astype(np.uint8), "RGBA").save(
        NAT / f"textures/{name}_far.png", optimize=True)
    # crossed impostor cards
    T = Tree()
    def quad(c):
        a_, b_, c_, d_ = c
        T.P["leaf"] += [(a_, b_, c_), (a_, c_, d_)]
    na, nb = v(0, 0, 1), v(1, 0, 0)   # true card normals (edge_fade); the shader lights them as up-facing
    # Trimmed cards: each view is cut into a GRID and only cells the tree covers are kept (runs of kept
    # cells in a row merge into one quad). Most of a tree's bounding rectangle is empty, and inside a
    # dense stand those discarded alpha-test fragments were the frame time.
    GX, GY = 12, 20
    cov = a2 > 0.5
    for view in range(2):
        img = cov[:, view * ws:(view + 1) * ws]
        for gy in range(GY):
            y0p, y1p = int(gy * hs / GY), int((gy + 1) * hs / GY)
            row = []
            for gx in range(GX):
                x0p, x1p = int(gx * ws / GX), int((gx + 1) * ws / GX)
                # keep a cell if it or a neighbour pixel band has coverage (no clipped edges)
                cell = img[max(y0p - 2, 0):y1p + 2, max(x0p - 2, 0):x1p + 2]
                row.append(bool(cell.any()))
            gx = 0
            while gx < GX:
                if not row[gx]:
                    gx += 1
                    continue
                g0 = gx
                while gx < GX and row[gx]:
                    gx += 1
                u0, u1 = g0 / GX, gx / GX
                w0, w1 = gy / GY, (gy + 1) / GY                    # image v (0 top)
                y_top, y_bot = ymax - w0 * Hm, ymax - w1 * Hm
                a0, a1 = -half + u0 * Wm, -half + u1 * Wm           # screen metres
                ub = view * 0.5
                if view == 0:
                    P = [v(a0, y_bot, 0), v(a1, y_bot, 0), v(a1, y_top, 0), v(a0, y_top, 0)]
                    nn = na
                else:
                    P = [v(0, y_bot, -a0), v(0, y_bot, -a1), v(0, y_top, -a1), v(0, y_top, -a0)]
                    nn = nb
                U = [(ub + u0 * 0.5, w1), (ub + u1 * 0.5, w1), (ub + u1 * 0.5, w0), (ub + u0 * 0.5, w0)]
                quad([(P[i], nn, U[i]) for i in range(4)])
    p, n, uv = T.arrays("leaf")
    write_obj(NAT / f"mesh/{name}_far.obj", [("impostor", p, n, uv)])
    area = sum(0.5 * np.linalg.norm(np.cross(t_[1] - t_[0], t_[2] - t_[0])) for t_ in p)
    print(f"  impostor: {len(p)} tris, {area / (2 * Wm * Hm):.0%} of the two full cards")
    return (ws * 2, hs), (Wm, Hm)


def mat_bark(name, bark, H):
    (alb, nor, rgh), bp = BARK[bark]
    def c(t):
        return f"Vector3({t[0]}, {t[1]}, {t[2]})"
    (NAT / f"materials/{name}_bark.tres").write_text(f"""[gd_resource type="ShaderMaterial" load_steps=5 format=3]

[ext_resource type="Shader" path="{RES}/shaders/nature_bark.gdshader" id="sh"]
[ext_resource type="Texture2D" path="{alb}" id="a"]
[ext_resource type="Texture2D" path="{nor}" id="n"]
[ext_resource type="Texture2D" path="{rgh}" id="r"]

[resource]
shader = ExtResource("sh")
shader_parameter/albedo_tex = ExtResource("a")
shader_parameter/normal_tex = ExtResource("n")
shader_parameter/rough_tex = ExtResource("r")
shader_parameter/uv_scale = Vector2({bp['uv'][0]}, {bp['uv'][1]})
shader_parameter/tint_low = {c(bp['tint_low'])}
shader_parameter/tint_high = {c(bp['tint_high'])}
shader_parameter/tint_from = {bp['tint_from'] * H:.2f}
shader_parameter/tint_to = {bp['tint_to'] * H:.2f}
shader_parameter/sway = {{SWAY}}
shader_parameter/sway_height = {{SWAYH}}
shader_parameter/lod_role = 1
shader_parameter/lod_fade_begin = {NEAR_END - MARGIN}
shader_parameter/lod_fade_end = {NEAR_END + MARGIN}
""")


def mat_foliage(path, tex, tint, centre, rad, ao_min, normal_up, sway, sway_h, alpha_cut=0.5, boost=0.0, transl=0.3, edge=0.0, lod=0, view_normal=False):
    path.write_text(f"""[gd_resource type="ShaderMaterial" load_steps=3 format=3]

[ext_resource type="Shader" path="{RES}/shaders/nature_foliage.gdshader" id="sh"]
[ext_resource type="Texture2D" path="{tex}" id="t"]

[resource]
shader = ExtResource("sh")
shader_parameter/tex = ExtResource("t")
shader_parameter/alpha_cut = {alpha_cut}
shader_parameter/tint = Vector3({tint[0]}, {tint[1]}, {tint[2]})
shader_parameter/crown_center = Vector3({centre[0]:.3f}, {centre[1]:.3f}, {centre[2]:.3f})
shader_parameter/crown_radius = Vector3({rad[0]:.3f}, {rad[1]:.3f}, {rad[2]:.3f})
shader_parameter/ao_min = {ao_min}
shader_parameter/normal_up = {normal_up}
shader_parameter/sway = {sway}
shader_parameter/sway_height = {sway_h}
shader_parameter/translucency = {transl}
shader_parameter/far_alpha_boost = {boost}
shader_parameter/edge_fade = {edge}
shader_parameter/lod_role = {lod}
shader_parameter/lod_fade_begin = {NEAR_END - MARGIN}
shader_parameter/lod_fade_end = {NEAR_END + MARGIN}
""" + ("shader_parameter/view_normal = true\n" if view_normal else ""))


AO_MIN = 0.55
FOLIAGE_GAIN = 0.88    # impostor brightness vs the near mesh: the near crowns also self-shadow (proxy blobs) in sun, the cards cannot
BARK_GAIN = 0.9
NORMAL_UP = 0.45   # near cards: outward crown normal bent this far toward up (form shading across the crown)
TRANSLUCENCY = {"pine": 0.35, "spruce": 0.3, "oak": 0.3}


def icosa():
    g = (1 + 5 ** 0.5) / 2
    V = [(-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g),
         (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1)]
    F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6),
         (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10),
         (8, 6, 7), (9, 8, 1)]
    V = np.array(V, float)
    return V / np.linalg.norm(V, axis=1, keepdims=True), F


def shadow_proxy(name, t, k):
    """Opaque shadow caster: the bark tubes plus one low-poly blob per foliage cluster (k-means of the
    leaf cards). Opaque geometry renders depth-only into the shadow map, no alpha-test fill: in a dense
    stand at dusk this cut the shadow pass from 72 ms (near meshes) and 22 ms (impostor cards) to ~2 ms."""
    T = Tree()
    T.P["bark"] = list(t.P["bark"])
    lp, _, _ = t.arrays("leaf")
    if len(lp):
        c = lp.mean(1)
        rng = np.random.default_rng(1)
        cen = c[rng.choice(len(c), k, replace=False)]
        for _ in range(12):
            lab = np.argmin(((c[:, None] - cen[None]) ** 2).sum(-1), 1)
            cen = np.array([c[lab == j].mean(0) if (lab == j).any() else cen[j] for j in range(k)])
        V, F = icosa()
        for j in range(k):
            m = c[lab == j]
            if len(m) < 3:
                continue
            sd = np.maximum(m.std(0) * 1.5, 0.35)
            P = cen[j] + V * sd
            for f in F:
                tri = tuple((P[i], V[i], (0.0, 0.0)) for i in f)
                T.P["bark"].append(tri)
    p, n, uv = T.arrays("bark")
    write_obj(NAT / f"mesh/{name}_shadow.obj", [("shadow", p, n, uv)])
    return T.tris()


def build(name):
    builder, seed, H, bark, fol, tint, sway, desc = TREES[name]
    t, centre, rad, trunk_r = builder(seed, H)
    surfaces = [("bark",) + t.arrays("bark")]
    if fol:
        surfaces.append(("leaf",) + t.arrays("leaf"))
    write_obj(NAT / f"mesh/{name}.obj", surfaces)
    (tw, th), (Wm, Hm) = bake_impostor(name, t, centre, rad, bark, fol, tint, AO_MIN, H)
    far_tris = sum(1 for l in open(NAT / f"mesh/{name}_far.obj") if l.startswith("f "))
    shadow_tris = shadow_proxy(name, t, 14 if bark in ("pine", "spruce") else 9)
    sway_h = H
    mat_bark(name, bark, H)
    p = NAT / f"materials/{name}_bark.tres"
    p.write_text(p.read_text().replace("{SWAY}", str(sway)).replace("{SWAYH}", str(sway_h)))
    if fol:
        mat_foliage(NAT / f"materials/{name}_leaf.tres", f"{RES}/textures/{FOLIAGE[fol][0]}.png", tint, centre, rad,
                    AO_MIN, NORMAL_UP, sway, sway_h, transl=TRANSLUCENCY[fol], lod=1)
    mat_foliage(NAT / f"materials/{name}_far.tres", f"{RES}/textures/{name}_far.png", (1, 1, 1), centre, rad,
                1.0, NORMAL_UP, sway, sway_h, alpha_cut=0.5, boost=0.6, transl=TRANSLUCENCY[fol] if fol else 0.0, edge=0.3,
                lod=2, view_normal=True)
    near_tris = t.tris()
    allp = np.concatenate([t.arrays(m)[0].reshape(-1, 3) for m in ("bark", "leaf") if t.P[m]])
    w = allp[:, 0].max() - allp[:, 0].min()
    d = allp[:, 2].max() - allp[:, 2].min()
    radius = round(0.35 * max(w, d), 2)   # canopy footprint, for scatter spacing
    summary = (f"{desc}. {w:.1f} x {d:.1f} m, {H:g} m tall (generated, gen_trees.py; bark {Path(BARK[bark][0][0]).stem}, "
               f"foliage {FOLIAGE[fol][0] if fol else 'none'}). Near {near_tris} tris to {NEAR_END:g} m (dithered per-tree crossfade +-{MARGIN:g} m), then a {far_tris}-tri trimmed crossed impostor; shadows from an opaque {shadow_tris}-tri proxy (bark + crown blobs, shadows-only); trunk collider")
    over = "surface_material_override/0 = ExtResource(\"bark\")" + ("\nsurface_material_override/1 = ExtResource(\"leaf\")" if fol else "")
    leaf_ext = f'[ext_resource type="Material" path="{RES}/materials/{name}_leaf.tres" id="leaf"]\n' if fol else ""
    (NAT / f"{name}.tscn").write_text(f"""[gd_scene format=3]

[ext_resource type="ArrayMesh" path="{RES}/mesh/{name}.obj" id="mesh"]
[ext_resource type="ArrayMesh" path="{RES}/mesh/{name}_far.obj" id="far"]
[ext_resource type="ArrayMesh" path="{RES}/mesh/{name}_shadow.obj" id="shadow"]
[ext_resource type="Material" path="{RES}/materials/{name}_bark.tres" id="bark"]
{leaf_ext}[ext_resource type="Material" path="{RES}/materials/{name}_far.tres" id="farmat"]

[sub_resource type="CylinderShape3D" id="trunk"]
radius = {trunk_r:.3f}
height = 3.0

[node name="{name}" type="Node3D"]
metadata/summary = "{summary}"
metadata/radius = {radius}
metadata/scatter = true
metadata/tris = {near_tris}
metadata/tris_far = {far_tris}
metadata/height = {H}

[node name="Near" type="MeshInstance3D" parent="."]
cast_shadow = 0
mesh = ExtResource("mesh")
{over}
visibility_range_end = {NEAR_END + MARGIN + 4}

[node name="Far" type="MeshInstance3D" parent="."]
cast_shadow = 0
mesh = ExtResource("far")
surface_material_override/0 = ExtResource("farmat")
visibility_range_begin = {NEAR_END - MARGIN - 4}

[node name="Shadow" type="MeshInstance3D" parent="."]
cast_shadow = 3
mesh = ExtResource("shadow")
visibility_range_end = {NEAR_END + MARGIN + 4}

[node name="Body" type="StaticBody3D" parent="."]

[node name="Shape" type="CollisionShape3D" parent="Body"]
position = Vector3(0, 1.2, 0)
shape = SubResource("trunk")
""")
    print(f"{name}: near {near_tris} tris ({len(t.P['bark'])} bark, {len(t.P['leaf'])} leaf), "
          f"{w:.1f}x{d:.1f}x{H} m, impostor {tw}x{th}")


# ------------------------------------------------------------------ ground cover: crossed cards
COVER = {
    # name: (texture, width m, height m, cards, alpha_cut, tint, sway, visible to m, summary)
    "cover_heather": ("heather_clump", 1.3, 0.62, 3, 0.45, (0.5, 0.44, 0.47), 0.02, 55.0,
                      "Heather tussock (Calluna) in flower, purple over dark olive"),
    "cover_moor_grass": ("moor_grass", 1.0, 0.75, 3, 0.4, (0.78, 0.82, 0.68), 0.05, 45.0,
                         "Tawny moor-grass clump, arching blades and seed heads"),
    "shrub_gorse": ("gorse_bush", 1.7, 1.6, 3, 0.45, (0.82, 0.86, 0.78), 0.02, 130.0,
                    "Gorse bush in flower: dense spiny dark green dome with yellow blossom"),
}


def build_cover(name):
    tex, W, Hc, n, cut, tint, sway, vend, desc = COVER[name]
    t = Tree()
    for i in range(n):
        a = math.pi * i / n + 0.2
        d = v(math.cos(a), 0, math.sin(a))
        c = [(-d * W / 2 + v(0, -0.04, 0), (0.0, 1.0)), (d * W / 2 + v(0, -0.04, 0), (1.0, 1.0)),
             (d * W / 2 + v(0, Hc, 0), (1.0, 0.0)), (-d * W / 2 + v(0, Hc, 0), (0.0, 0.0))]
        up = v(0, 1, 0)
        q = [(p_, up, uv) for p_, uv in c]
        t.P["leaf"] += [(q[0], q[1], q[2]), (q[0], q[2], q[3])]
    p_, n_, uv = t.arrays("leaf")
    write_obj(NAT / f"mesh/{name}.obj", [("leaf", p_, n_, uv)])
    mat_foliage(NAT / f"materials/{name}.tres", f"{RES}/textures/{tex}.png", tint, (0, Hc * 0.4, 0),
                (W * 0.5, Hc * 0.6, W * 0.5), 0.6, 1.0, sway, Hc, alpha_cut=cut, transl=0.35)
    tris = t.tris()
    (NAT / f"{name}.tscn").write_text(f"""[gd_scene format=3]

[ext_resource type="ArrayMesh" path="{RES}/mesh/{name}.obj" id="mesh"]
[ext_resource type="Material" path="{RES}/materials/{name}.tres" id="mat"]

[node name="{name}" type="Node3D"]
metadata/summary = "{desc}. {W:g} m across, {Hc:g} m tall: {n} crossed alpha cards (GPT-image art, key_art.py), {tris} tris, fades out by {vend + 8:g} m; no collider, no shadow"
metadata/radius = {round(W * 0.45, 2)}
metadata/scatter = true
metadata/tris = {tris}

[node name="Near" type="MeshInstance3D" parent="."]
cast_shadow = 0
mesh = ExtResource("mesh")
surface_material_override/0 = ExtResource("mat")
visibility_range_end = {vend}
visibility_range_end_margin = 8.0
visibility_range_fade_mode = 1
""")
    print(f"{name}: {tris} tris")


if __name__ == "__main__":
    for n in (sys.argv[1:] or list(TREES) + list(COVER)):
        (build_cover if n in COVER else build)(n)
