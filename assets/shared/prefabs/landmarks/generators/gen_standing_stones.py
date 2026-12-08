"""lm_standing_stones: a stone circle on open moor (in the manner of Stenness / Castlerigg).

Thirteen weathered slabs on a 13 m radius ring, tallest pair (6.4 and 7.0 m) flanking the entrance on
+Z, falling to ~3 m on the far side with one 5.2 m stone opposite (so the ring reads from 300 m); two stones fallen and half sunk; an outlier ("heel stone", 5.2 m) 22 m
out on the entrance axis; a low recumbent slab at the centre. Material: rock_face_02 (Poly Haven, CC0)
as a world-triplanar monolith rock. Run: python3 -I gen_standing_stones.py
"""
import math
import random

from lmkit import Landmark, RES, ring  # noqa: F401

NAME = "lm_standing_stones"
MATS = {"rock": f"{RES}/materials/lm_monolith.tres"}


def monolith(m, base, w, t, hgt, yaw, lean, seed, far=False, lie=0.0):
    """A weathered slab: rounded-rectangle section (w x t) tapering upward, domed top, noisy faces.
    base: (x, y, z) of the foot centre; lean: degrees about the stone's own thickness axis;
    lie: degrees about its width axis (90 = fallen flat)."""
    rnd = random.Random(seed)
    nu = 8 if far else 14
    rows = 3 if far else 9
    ph = [rnd.uniform(0, 6.28) for _ in range(6)]
    # a broken, slanted top: each column ends at its own height (the slab's top edge runs downhill
    # across its width, with chips), and a fixed irregular section (broad faces, chamfered edges)
    tilt = rnd.uniform(0.05, 0.16) * rnd.choice((-1, 1))
    col_r = [1.0 + rnd.uniform(-0.1, 0.12) for _ in range(nu)]
    col_top = []
    for i in range(nu):
        a = 2 * math.pi * i / nu
        xn = math.copysign(abs(math.cos(a)) ** 0.4, math.cos(a))
        col_top.append(hgt * (1.0 + tilt * xn * 0.5) + (0 if far else rnd.uniform(-0.07, 0.04) * hgt ** 0.5))
    pts_rows = []
    for j in range(rows + 1):
        v = j / rows
        # taper toward the top; the last row pulls in to round the broken edge
        top = 1.0 if j == rows else 0.0
        s = (1.0 - 0.16 * v) * (0.86 if top else 1.0)
        row = []
        for i in range(nu):
            a = 2 * math.pi * i / nu
            c, sn = math.cos(a), math.sin(a)
            px = (w / 2) * math.copysign(abs(c) ** 0.4, c)
            pz = (t / 2) * math.copysign(abs(sn) ** 0.4, sn)
            y = -0.6 + (col_top[i] + 0.6) * v + (0.05 * hgt ** 0.5 if top else 0.0)
            n = 0.0 if far else (0.035 * math.sin(3 * a + ph[0] + 2.1 * v) + 0.03 * math.sin(5 * a + ph[1] - 3.3 * v)
                                + 0.025 * math.sin(7 * v * hgt + ph[2] + a))
            k = s * (col_r[i] if not far else 1.0) * (1.0 + n) * (1.0 + 0.05 * math.sin(ph[3] + 2.5 * v))
            row.append([px * k, y, pz * k])
        pts_rows.append(row)
    la, ya, li = math.radians(lean), math.radians(yaw), math.radians(lie)
    out = []
    for row in pts_rows:
        r2 = []
        for x, y, z in row:
            y0 = y
            # fallen: rotate about the local X (width) axis
            y, z = y0 * math.cos(li) - z * math.sin(li), y0 * math.sin(li) + z * math.cos(li)
            # lean about the local Z (thickness) axis
            x, y = x * math.cos(la) - y * math.sin(la), x * math.sin(la) + y * math.cos(la)
            x, z = x * math.cos(ya) + z * math.sin(ya), -x * math.sin(ya) + z * math.cos(ya)
            r2.append((x + base[0], y + base[1], z + base[2]))
        out.append(r2)
    m.grid("rock", out, close_u=True, smooth=True, flip=True)
    tip = out[-1]
    cx = sum(p[0] for p in tip) / len(tip); cy = sum(p[1] for p in tip) / len(tip) + (0.02 if not far else 0.0)
    cz = sum(p[2] for p in tip) / len(tip)
    P = [(cx, cy, cz)] + tip
    T = [(0, 1 + (k + 1) % len(tip), 1 + k) for k in range(len(tip))]
    m.raw("rock", P, T, smooth=True)


def build():
    L = Landmark(NAME, MATS, far_tint={"rock": 0.82})
    R = 13.0
    n = 13
    rnd = random.Random(7)
    stones = []
    for k in range(n):
        a = math.pi / 2 + 2 * math.pi * (k + 0.5) / n   # k=0 and k=n-1 flank the entrance on +Z
        # height: tallest at the entrance (+Z), lowest opposite
        f = 0.5 + 0.5 * math.cos(a - math.pi / 2)
        hgt = 3.2 + 2.6 * f ** 1.2 + rnd.uniform(-0.3, 0.5)
        if k in (0, n - 1):
            hgt = 6.4 if k == 0 else 7.0
        if k == 6:   # a tall stone opposite the entrance, so the ring reads as a ring from any side
            hgt = 5.2
        w = 0.9 + 0.35 * hgt ** 0.8 * rnd.uniform(0.8, 1.1)
        t = 0.35 + 0.06 * hgt * rnd.uniform(0.8, 1.2)
        x, z = R * math.cos(a), R * math.sin(a)
        yaw = -math.degrees(a) + 90 + rnd.uniform(-8, 8)   # face lies along the ring
        lean = rnd.uniform(-5, 5)
        if k in (5, 9):   # fallen, half sunk
            stones.append(dict(base=(x, -0.25, z), w=w, t=t, hgt=hgt + 0.6, yaw=yaw + 25, lean=0, lie=84, seed=100 + k))
        else:
            stones.append(dict(base=(x, 0.0, z), w=w, t=t, hgt=hgt, yaw=yaw, lean=lean, lie=0.0, seed=100 + k))
    # the outlier on the entrance axis, and the recumbent slab at the centre
    stones.append(dict(base=(1.0, 0.0, 22.0), w=1.9, t=1.1, hgt=5.2, yaw=20, lean=9, lie=0.0, seed=300))
    stones.append(dict(base=(0.0, -0.35, -1.0), w=1.9, t=0.6, hgt=2.6, yaw=75, lean=0, lie=88, seed=301))
    for far in (False, True):
        m = L.far if far else L.near
        for s in stones:
            # far: a little fatter, so a 2 m slab doesn't thin to a broken sub-pixel line at 300 m
            fw, ft = (1.2, 1.35) if far and not s["lie"] else (1.0, 1.0)
            monolith(m, s["base"], s["w"] * fw, s["t"] * ft, s["hgt"], s["yaw"], s["lean"], s["seed"], far=far, lie=s["lie"])
    for i, s in enumerate(stones):
        if s["lie"]:
            L.box_collider((s["base"][0], 0.25, s["base"][2]), (s["w"] * 0.9, 0.7, s["hgt"] * 0.85), yaw=s["yaw"])
        else:
            L.box_collider((s["base"][0], s["hgt"] / 2, s["base"][2]), (s["w"] * 0.9, s["hgt"], s["t"] * 0.95), yaw=s["yaw"])
    L.write(
        summary=("Stone circle, 30 x 37 x 7.2 m (13 grey lichened slabs on a 13 m ring, 3-7 m tall, tallest pair at the "
                 "entrance on +Z; two fallen, a recumbent slab at the centre, an outlier 22 m out on +Z); generated "
                 "(rock_face_02, CC0, world triplanar); box colliders; no light"),
        pad=(32.0, 48.0),
        root_meta={"radius": 14.0, "entrance": "+Z"})


if __name__ == "__main__":
    build()
