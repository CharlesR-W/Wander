# Water showroom: a hill tarn feeding a stream that drops over a fall into a lower loch and runs out to
# the sea. `./wander landform water-show`. X east, Z south (north = -Z), metres, sea level 0.
# It also writes places/water-show/water.tscn (the kit's WaterLake / WaterRiver / WaterFall nodes on the
# same courses, so the water and its bed never drift apart; layout.toml lists it as a [[prop]]).
#
#   tarn (level 36) at (-25, -128) -> outlet sill (SE) -> stream: cascade, a gentle ford reach, a step,
#   riffles -> the lip of a 14 m scarp at z -16 -> fall into the loch (level 9) -> outlet ford -> river
#   riffles -> beach and the sea (south, z ~120).
from pathlib import Path

L = Land(size=1024, res=1.0, walk=320, water=0.0)
x, z = L.x, L.z

TARN = dict(c=(-25.0, -128.0), ab=(30.0, 20.0), level=36.0, bottom=30.0, k=8.0)
LOCH = dict(c=(3.0, 18.0), ab=(46.0, 34.0), level=9.0, bottom=3.0, k=10.0)
LIP_Z = -16.0

# ---- base: a valley running north -> south; floor by z, sides rising to ridges ~140 m off the axis
axis_z = [-400, -150, 0, 150]
axis_x = [0, -6, 0, 12]
u = x - np.interp(z, axis_z, axis_x)
au = np.abs(u)
fz = [-400, -200, -150, -112, -100, -60, -40, -20, LIP_Z, -14, 30, 60, 90, 115, 135]
fh = [95, 55, 41, 38.2, 35, 32.4, 29.5, 25.5, 24.6, 10.5, 10.5, 10.2, 6.5, 2.0, -6]
floor_sharp = np.interp(z, fz, fh)
# away from the valley floor the scarp spreads into a hillside step you can climb
fz_soft = [-400, -200, -150, -112, -100, -60, -45, 5, 30, 60, 90, 115, 135]
fh_soft = [95, 55, 41, 38.2, 35, 32.4, 29.0, 11.0, 10.5, 10.2, 6.5, 2.0, -6]
floor_soft = np.interp(z, fz_soft, fh_soft)
k_soft = smooth(45, 75, au)
floor = floor_sharp * (1 - k_soft) + floor_soft * k_soft
h = floor + 52 * smooth(55, 165, au) * (1 + 0.3 * L.noise(120, seed=3)) + L.noise(60, seed=1, octaves=3) * 2.5 * smooth(10, 40, au)
h += L.noise(18, seed=2, octaves=2) * 0.6
# the scarp face: rock bands and a broken edge (only near the cliff line)
near_scarp = 1 - smooth(3, 9, np.abs(z - (LIP_Z + 1)))
h += near_scarp * (1 - k_soft) * L.noise(7, seed=5, octaves=2) * 0.8

# ---- coast: cliffs, except a beach where the river comes out
coast_z = 118 + L.noise(80, seed=4, octaves=2) * 10 + L.noise(25, seed=14, octaves=2) * 3
sd = coast_z - z
beach = 1 - smooth(30, 80, np.hypot(x - 35, z - 122))
slope = np.clip(2.6 + L.noise(55, seed=16, octaves=2), 1.4, 4.0) * (1 - beach) + 0.09 * beach
edge = sd * slope
h = np.minimum(h, edge) - np.maximum(0, 2.0 - np.abs(h - edge)) ** 2 / 8.0
h = np.maximum(h, -8.0)


def basin(h, c, ab, level, bottom, k, keep=False):
    r = np.sqrt(((x - c[0]) / ab[0]) ** 2 + ((z - c[1]) / ab[1]) ** 2)
    r = r + L.noise(30, seed=31, octaves=2) * 0.06
    # shelving shore inside r ~1.15, then the cone rises steeply away so it never reaches the hills
    target = np.maximum(bottom, level + k * (r - 1.0) + 200.0 * smooth(1.15, 1.6, r))
    return np.minimum(h, np.where(keep, h, target))


h = basin(h, **TARN)
h = basin(h, **LOCH, keep=z < LIP_Z + 1.5)   # the scarp is the loch's north wall
# the plunge pool under the fall
pool = LOCH["level"] - 3.0 + 2.0 * np.maximum(np.hypot(x - 0, z - (LIP_Z + 5)) - 2.0, 0) ** 1.3
h = np.where(z > LIP_Z + 1.5, np.minimum(h, pool), h)

# ---- paths (before the rivers, so the fords stay wet when the channels are cut through them)
h = L.path(h, [(55, 112), (48, 95), (42, 78), (38, 64), (46, 46), (54, 26), (58, 8)], width=2.5, name="east shore")
h = L.path(h, [(58, 8), (70, 0), (82, -12), (70, -20), (80, -32), (62, -44)], width=2.5, name="scarp east")
h = L.path(h, [(62, -44), (40, -46), (20, -50), (10, -60), (7, -72), (-6, -73), (-22, -76), (-30, -92), (-34, -104)],
           width=2.5, name="ford")
h = L.path(h, [(-34, -104), (-50, -96), (-58, -74), (-52, -50), (-36, -32), (-16, -24)], width=2.5, name="west bench")
h = L.path(h, [(-16, -24), (-44, -30), (-66, -28), (-78, -16), (-64, -6), (-76, 6), (-62, 20), (-56, 24), (-40, 46), (-20, 60), (0, 64)],
           width=2.5, name="scarp west")
h = L.path(h, [(0, 64), (14, 64), (28, 66), (40, 74)], width=2.5, name="outlet ford")


# ---- rivers: a channel cut along a polyline to a bed profile given by z (the courses run north -> south)
def resample(pts, step=1.0):
    out = []
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        n = max(1, int(np.hypot(bx - ax, bz - az) / step))
        for i in range(n):
            t = i / n
            out.append((ax + (bx - ax) * t, az + (bz - az) * t))
    out.append(pts[-1])
    return out


def catmull(pts, per=8):
    """The same Catmull-Rom the WaterRiver ribbon uses, so the channel follows the water's curves."""
    out = []
    P = [np.array(p, float) for p in pts]
    for k in range(len(P) - 1):
        p0, p1, p2, p3 = P[max(k - 1, 0)], P[k], P[k + 1], P[min(k + 2, len(P) - 1)]
        for i in range(per):
            t = i / per
            out.append(tuple(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                                    + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)))
    out.append(tuple(P[-1]))
    return out


def river(h, pts, width, depth, prof_z, prof_h, bank=0.7):
    """Cut a channel: bed at the profile (by z), water `depth` over it, the surface `width` wide, banks
    rising at `bank` (rise / run) to meet the ground. Only cuts. Returns the new heights."""
    hw = width / 2
    reach = hw + 24
    for cx, cz in resample(catmull(pts), 0.7):
        bed = float(np.interp(cz, prof_z, prof_h))
        i0, i1 = int((cx - reach + L.size / 2) / L.res), int((cx + reach + L.size / 2) / L.res) + 1
        j0, j1 = int((cz - reach + L.size / 2) / L.res), int((cz + reach + L.size / 2) / L.res) + 1
        sx, sz = x[j0:j1, i0:i1], z[j0:j1, i0:i1]
        d = np.hypot(sx - cx, sz - cz)
        tgt = bed + depth * smooth(0.25 * hw, hw, d) + np.maximum(d - hw, 0) * bank
        h[j0:j1, i0:i1] = np.minimum(h[j0:j1, i0:i1], tgt)
    return h


STREAM = [(-12, -122), (-4, -110), (-2, -100), (-9, -86), (-10, -72), (-6, -60), (2, -48), (3, -34), (0, -24), (0, LIP_Z)]
# outlet sills 0.2 m under the lake levels and 8 m long (the lakes' fill stops where the ground is less
# than `sill` 0.25 m under the level, so a shorter or deeper sill lets the lake run on down the channel)
STREAM_Z = [-130, -113, -105, -100, -90, -62, -58, -40, -24, -17, LIP_Z]
STREAM_H = [30.0, 35.8, 35.8, 33.0, 31.2, 30.2, 28.0, 26.0, 23.6, 23.1, 23.1]
RIVER = [(6, 40), (10, 52), (14, 62), (20, 76), (19, 92), (27, 106), (34, 122), (38, 138)]
RIVER_Z = [30, 48, 56, 64, 80, 95, 112, 125, 140]
RIVER_H = [4.0, 8.8, 8.8, 8.3, 6.2, 4.4, 1.4, -1.0, -3.0]
h = h.astype(np.float32)
h = river(h, STREAM, 3.4, 0.3, STREAM_Z, STREAM_H)
h = river(h, RIVER, 5.0, 0.32, RIVER_Z, RIVER_H)

# ---- paint
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.8, 1.4, grad)
outcrop = smooth(0.45, 0.7, L.noise(16, seed=12, octaves=3)) * smooth(0.15, 0.4, grad)
scree = np.clip(L.blur(rock, 4) * 1.6 - rock, 0, 1) * smooth(-0.2, 0.5, L.noise(9, seed=17, octaves=2))
rock = np.maximum(rock, np.maximum(outcrop, scree * 0.8))
dstream = np.minimum(L.dist(STREAM), L.dist(RIVER))
# stony bed and banks along the water, a pale shingle strand round the lakes
wet = 1 - smooth(1.5, 4.0, dstream)
def shore(c, ab, level):
    r = np.sqrt(((x - c[0]) / ab[0]) ** 2 + ((z - c[1]) / ab[1]) ** 2)
    return (1 - smooth(level + 0.6, level + 1.6, h)) * (1 - smooth(1.0, 1.4, r))
strand = np.maximum(shore(TARN["c"], TARN["ab"], TARN["level"]), shore(LOCH["c"], LOCH["ab"], LOCH["level"]))
flat = 1 - smooth(0.05, 0.2, grad)
peat = smooth(0.66, 0.86, L.noise(11, seed=11, octaves=3)) * flat * smooth(14, 20, h)
worn = np.maximum(np.maximum(peat, wet * 0.85), strand * 0.9)
land = smooth(0.5, 3.0, h)
heather = np.clip(0.25 + 0.6 * smooth(25, 60, h) + 0.45 * L.noise(60, seed=13, octaves=3), 0, 1) * land
cover = L.cover(base=0.3, edge=0.9, edge_m=8.0)
cover *= np.clip(0.75 + 0.5 * L.noise(14, seed=18, octaves=2), 0.25, 1.2)
cover *= (1 - peat * 0.6) * (1 - smooth(0.25, 0.5, grad)) * smooth(1.5, 3.5, h) * (1 - wet) * (1 - strand)

for nm, px, pz in [("tarn", *TARN["c"]), ("loch", *LOCH["c"]), ("lip", 0, LIP_Z), ("ford", -8, -72),
                   ("outlet ford", 14, 64), ("mouth", 36, 128), ("spawn", 55, 112)]:
    L.mark(nm, px, pz)
L.save(h, rock=rock, worn=worn, heather=heather, cover=np.clip(cover, 0, 1))


# ---- the water nodes, on the same courses (layout.toml [[prop]] "water")
def vec3s(pts):
    return "PackedVector3Array(" + ", ".join(f"{px:g}, 0, {pz:g}" for px, pz in pts) + ")"


scene = f"""[gd_scene format=3]

[ext_resource type="PackedScene" path="res://assets/shared/prefabs/water/water_lake.tscn" id="lake"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/water/water_river.tscn" id="river"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/water/water_fall.tscn" id="fall"]

; Written by places/water-show/terrain/landform.py (`wander landform water-show`): don't edit by hand.
[node name="Water" type="Node3D"]

[node name="Tarn" parent="." instance=ExtResource("lake")]
position = Vector3({TARN['c'][0]:g}, {TARN['level']:g}, {TARN['c'][1]:g})
clarity = 1.0
sill = 0.3

[node name="Stream" parent="." instance=ExtResource("river")]
points = {vec3s(STREAM)}
width = 3.4
depth = 0.3

[node name="Fall" parent="." instance=ExtResource("fall")]
position = Vector3(0, {STREAM_H[-1] + 0.3:g}, {LIP_Z:g})
rotation_degrees = Vector3(0, 0, 0)

[node name="Loch" parent="." instance=ExtResource("lake")]
position = Vector3({LOCH['c'][0]:g}, {LOCH['level']:g}, {LOCH['c'][1]:g})
clarity = 2.2
sill = 0.3

[node name="River" parent="." instance=ExtResource("river")]
points = {vec3s(RIVER)}
width = 5.0
depth = 0.32
"""
out = Path(__file__).resolve().parent.parent / "water.tscn"
out.write_text(scene)
print("wrote", out)
