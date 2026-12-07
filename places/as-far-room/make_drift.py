#!/usr/bin/env python3
"""Far room (v2, open snow): the drift banked against the room, as a smooth heightfield mesh.

Writes places/arctic-station/props/fr_drift.obj in WING coordinates (origin = dock threshold, +Y up, the
room toward -Z; snow level = y -0.8824). Height above the snow at a point outside the footprint is
H(b) * (1 - d / L(b))^2, where d is the distance to the footprint rectangle, b the nearest point on it, H(b)
the drift height against the wall there (deepest in the north-west corner, banked along the north and
west walls, a small lip on the east, none on the south where the car docks) and L = 2H + 0.5 the tail.
Grid lines fall on the outer faces, so the drift meets the walls cleanly; flat triangles are dropped.
Run after changing the footprint; the wing scene instances the OBJ with the shared snow material.
"""
import math
from pathlib import Path

OX, OZ = 4.4, -6.6          # outer half-width, north outer face (south face at z 0)
SNOW = -0.8824
STEP = 0.2
X0, X1, Z0, Z1 = -13.2, 8.4, -15.0, 2.0   # grid extent (multiples of STEP from the faces)
OUT = Path(__file__).resolve().parents[1] / "arctic-station/props/fr_drift.obj"


def wall_h(px, pz):
    """Drift height against the wall at the footprint boundary point (px, pz)."""
    u = (px + OX) / (2 * OX)               # 0 west .. 1 east
    v = pz / OZ                            # 0 south .. 1 north
    if abs(pz - OZ) < 1e-6:                # north face
        return 3.3 - 2.3 * u ** 1.5
    if abs(px + OX) < 1e-6:                # west face
        return 0.25 + 3.05 * v ** 1.3
    if abs(px - OX) < 1e-6:                # east face
        return 0.3 + 0.7 * v ** 2
    return 0.25 * max(0.0, 1 - u * 4)      # south face: only the west end, fading


def height(x, z):
    inside = -OX < x < OX and OZ < z < 0
    if inside:
        return None
    px, pz = min(max(x, -OX), OX), min(max(z, OZ), 0.0)
    d = math.hypot(x - px, z - pz)
    H = wall_h(px, pz)
    L = 2 * H + 0.5
    h = H * (1 - d / L) ** 2 if d < L else 0.0
    if h > 0:
        h += 0.04 * math.sin(0.9 * x + 1.7 * z) * math.sin(1.3 * z - 0.4 * x) * min(1.0, h)
    return h


nx = int(round((X1 - X0) / STEP)) + 1
nz = int(round((Z1 - Z0) / STEP)) + 1
H = [[height(X0 + i * STEP, Z0 + j * STEP) for i in range(nx)] for j in range(nz)]
# vertices on the outer faces get the wall height (d = 0); those strictly inside drop to -1 m, so the
# triangles between slope down inside the 0.3 m wall, out of sight, and the drift meets the wall cleanly
for j in range(nz):
    for i in range(nx):
        if H[j][i] is None:
            H[j][i] = -1.0


def y(j, i):
    return SNOW - 0.03 + H[j][i]


verts, norms, idx = [], [], {}
faces = []


def vid(j, i):
    if (j, i) not in idx:
        x, z = X0 + i * STEP, Z0 + j * STEP
        dx = (y(j, min(i + 1, nx - 1)) - y(j, max(i - 1, 0))) / (2 * STEP)
        dz = (y(min(j + 1, nz - 1), i) - y(max(j - 1, 0), i)) / (2 * STEP)
        n = (-dx, 1.0, -dz)
        ln = math.sqrt(sum(c * c for c in n))
        verts.append((x, y(j, i), z))
        norms.append(tuple(c / ln for c in n))
        idx[(j, i)] = len(verts)
    return idx[(j, i)]


for j in range(nz - 1):
    for i in range(nx - 1):
        q = [H[j][i], H[j][i + 1], H[j + 1][i], H[j + 1][i + 1]]
        if max(q) <= 0.0:
            continue
        a, b, c, d = vid(j, i), vid(j, i + 1), vid(j + 1, i), vid(j + 1, i + 1)
        faces += [(a, c, b), (b, c, d)]         # counter-clockwise seen from above (+Y)

with OUT.open("w") as f:
    f.write("# far room drift, written by places/as-far-room/make_drift.py\no FarRoomDrift\n")
    for v in verts:
        f.write("v %.4f %.4f %.4f\n" % v)
    for n in norms:
        f.write("vn %.4f %.4f %.4f\n" % n)
    for t in faces:
        f.write("f %s\n" % " ".join(f"{k}//{k}" for k in t))
print(f"wrote {OUT}: {len(verts)} vertices, {len(faces)} triangles")
