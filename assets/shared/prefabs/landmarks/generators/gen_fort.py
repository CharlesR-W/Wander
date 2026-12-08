"""lm_fort: an old coastal fort: a squat round gun tower with two lengths of curtain wall, built from
Poly Haven's Modular Fort 01 (CC0, assets/library/models/modular_fort_01): each piece is one instance
of the glTF set with every other piece hidden ([editable] overrides), moved and turned into place.
The near mesh adds fallen blocks and rubble at the broken wall ends (world-triplanar copy of the set's
own wall texture, materials/lm_fort_stone.tres); the far mesh is a lathe + boxes in the same stone.
Origin: ground at the tower's centre. Front (-Z) is the open angle between the walls.
Run: python3 gen_fort.py
"""
import json
import math
import random

from lmkit import RES, ROOT, Landmark, obox, ring  # noqa: F401
from tscn import v3

NAME = "lm_fort"
GLTF = "res://assets/library/models/modular_fort_01/modular_fort_01.gltf"
MATS = {"stone": f"{RES}/materials/lm_fort_stone.tres"}

g = json.loads((ROOT / GLTF[6:]).read_text())
PIECES = {}
TRIS = {}
SURF = {}
for n in g["nodes"]:
    if "mesh" not in n:
        continue
    lo, hi = [1e9] * 3, [-1e9] * 3
    for p in g["meshes"][n["mesh"]]["primitives"]:
        a = g["accessors"][p["attributes"]["POSITION"]]
        lo = [min(x, y) for x, y in zip(lo, a["min"])]
        hi = [max(x, y) for x, y in zip(hi, a["max"])]
    PIECES[n["name"]] = (n.get("translation", [0, 0, 0]), lo, hi)
    TRIS[n["name"]] = sum(g["accessors"][p["indices"]]["count"] // 3 for p in g["meshes"][n["mesh"]]["primitives"])
    SURF[n["name"]] = len(g["meshes"][n["mesh"]]["primitives"])


def rot(x, z, yaw):
    a = math.radians(yaw)
    return x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)


def place(piece, yaw, at_min, y=0.0):
    """Instance position so the piece's turned footprint has its min corner at at_min (x, z)."""
    t, lo, hi = PIECES["modular_fort_01_" + piece]
    cs = [rot(x + t[0], z + t[2], yaw) for x in (lo[0], hi[0]) for z in (lo[2], hi[2])]
    mx, mz = min(c[0] for c in cs), min(c[1] for c in cs)
    return (at_min[0] - mx, y, at_min[1] - mz)


def footprint(piece, yaw, pos):
    t, lo, hi = PIECES["modular_fort_01_" + piece]
    cs = [rot(x + t[0], z + t[2], yaw) for x in (lo[0], hi[0]) for z in (lo[2], hi[2])]
    xs = [c[0] + pos[0] for c in cs]; zs = [c[1] + pos[2] for c in cs]
    return (min(xs), min(zs), max(xs), max(zs), hi[1] - lo[1])


# (node name, piece, yaw, footprint min corner (x, z))
LAYOUT = [
    ("Tower", "tower_round", 0, (-7.92, -7.92)),
    ("WallE", "wall_thick_straight_02", 90, (6.2, -2.115)),
    ("EndE", "wall_thick_end_01", 90, (20.76, -2.085)),
    ("WallS", "wall_thick_straight_01", 0, (-2.085, 6.2)),
    ("EndS", "wall_thick_end_02", 0, (-2.085, 20.76)),
]


def build():
    L = Landmark(NAME, MATS, far_tint={"stone": 0.85})
    L.ext_extra.append(f'[ext_resource type="PackedScene" path="{GLTF}" id="fort"]')
    boxes = []
    editable = []
    for node, piece, yaw, at in LAYOUT:
        pos = place(piece, yaw, at, y=-0.15)
        txt = f'[node name="{node}" parent="Near" instance=ExtResource("fort")]\nposition = {v3(pos)}\n'
        if yaw:
            txt += f"rotation_degrees = Vector3(0, {yaw}, 0)\n"
        L.add_node(txt)
        for other in PIECES:
            if other != "modular_fort_01_" + piece:
                L.add_node(f'[node name="{other}" parent="Near/{node}"]\nvisible = false\n')
        editable.append(f'[editable path="Near/{node}"]\n')
        boxes.append((node, piece, footprint(piece, yaw, pos)))
    # rubble: fallen blocks at the broken wall ends and along the tower foot (near only, a few in far)
    rnd = random.Random(5)
    for far in (False, True):
        m = L.far if far else L.near
        if far:
            # tower with its batter and a crenellated parapet; walls with merlons on both edges
            m.lathe("stone", [(8.2, -0.5), (8.05, 1.6), (7.8, 12.45)], sides=16, cap_top=True)
            for k in range(16):
                a = 2 * math.pi * (k + 0.5) / 16
                obox(m, "stone", (7.45 * math.cos(a), 12.95, 7.45 * math.sin(a)), (1.55, 1.05, 0.7),
                     yaw=-math.degrees(a) + 90)
            for node, piece, (x0, z0, x1, z1, hgt) in boxes[1:]:
                top = hgt - 0.95
                obox(m, "stone", ((x0 + x1) / 2, (top - 0.5) / 2, (z0 + z1) / 2), (x1 - x0, top + 0.5, z1 - z0))
                along_x = (x1 - x0) > (z1 - z0)
                length = max(x1 - x0, z1 - z0)
                nm = max(1, int(length / 2.6))
                for e in (0, 1):
                    for i in range(nm):
                        u = (i + 0.5) / nm
                        if along_x:
                            c = (x0 + (x1 - x0) * u, top + 0.45, (z0 + 0.3) if e == 0 else (z1 - 0.3))
                            sz = (1.3, 0.95, 0.6)
                        else:
                            c = ((x0 + 0.3) if e == 0 else (x1 - 0.3), top + 0.45, z0 + (z1 - z0) * u)
                            sz = (0.6, 0.95, 1.3)
                        obox(m, "stone", c, sz)
        piles = [((24.5, 0.0), 2.4), ((0.0, 24.8), 2.4), ((-6.5, -5.5), 1.4), ((9.0, -4.5), 1.2), ((-4.5, 9.5), 1.2)]
        for (cx, cz), spread in piles:
            nblk = 4 if far else 14
            for i in range(nblk):
                a = rnd.uniform(0, 6.28); r = rnd.uniform(0, spread)
                s = rnd.uniform(0.35, 0.9) * (1.4 if far else 1.0)
                obox(m, "stone", (cx + r * math.cos(a), s * 0.3, cz + r * math.sin(a)),
                     (s * rnd.uniform(0.9, 1.5), s * 0.8, s * rnd.uniform(0.7, 1.2)),
                     yaw=rnd.uniform(0, 90), pitch=rnd.uniform(-15, 15), roll=rnd.uniform(-15, 15))
    L.cyl_collider((0, 6.6, 0), 7.85, 13.5, name="Tower")
    for node, piece, (x0, z0, x1, z1, hgt) in boxes[1:]:
        L.box_collider(((x0 + x1) / 2, hgt / 2, (z0 + z1) / 2), (x1 - x0, hgt, z1 - z0), name=node)
    for e in editable:
        L.add_node(e)
    L.write(
        summary=("Old coastal fort, 34 x 34 x 13.5 m: a squat round gun tower (15.8 m across, 13.5 m) with two 15 m "
                 "lengths of curtain wall (8.5 m) at right angles ending in broken ends with rubble; Poly Haven "
                 "modular_fort_01 pieces (CC0) + generated rubble; tower and wall colliders; no light. Origin = tower "
                 "centre at ground; walls run +X and +Z"),
        pad=(36.0, 36.0), size=(34.0, 13.5, 34.0),
        root_meta={"radius": 18.0, "source": "polyhaven:modular_fort_01 (CC0)",
                   "tris": L.near.tris() + sum(TRIS["modular_fort_01_" + p] for _, p, _, _ in LAYOUT),
                   "draws": f"near {1 + sum(SURF['modular_fort_01_' + p] for _, p, _, _ in LAYOUT)} surfaces (+ shadow pass), far 1"})


if __name__ == "__main__":
    build()
