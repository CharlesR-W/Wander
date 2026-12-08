# Relics showroom (docs/recipes/relics.md): an upland moor round a tarn. From the south a line of lantern
# poles leads up the path to an avenue of obelisks, then a broad stair that walks down into the tarn toward
# a colossal doorway standing in the water. Around it: half-sunk stone rings on the west plain, a beacon
# tower on the NW hill, an aqueduct coming off the east ridge to the tarn (spans fallen), a bell frame on
# a knoll, a stair to nothing on the east plain, a colossal head half buried west of the path.
# `./wander landform relics-show`. X east, Z south (north = -Z), metres. No sea: the tarn is a [[lake]].
import math

L = Land(size=1024, res=1.0, walk=400, water=None)
x, z = L.x, L.z

PLAIN = 12.0
h = PLAIN + L.noise(110, seed=1, octaves=3) * 1.6 + L.noise(28, seed=2, octaves=2) * 0.35
# the land rises gently to the south (the approach) so the spawn looks down over the tarn
h += 6.0 * smooth(60, 220, z)
# NW hill for the beacon tower
r_nw = np.hypot(x + 140, z + 135)
h += 26.0 * np.exp(-(r_nw / 70.0) ** 2) * (1 + 0.15 * L.noise(30, seed=5, octaves=2))
# east ridge the aqueduct comes off
h += 24.0 * smooth(100, 175, x + L.noise(80, seed=6, octaves=2) * 10) * (1 - 0.5 * smooth(-20, 120, z))
# knoll for the bell
h += 5.0 * np.exp(-(np.hypot(x - 85, z - 70) / 22.0) ** 2)
# distant rim of hills so the edge is land, not a plane
rr = np.hypot(x, z)
h += 55.0 * smooth(300, 520, rr) * (1 + 0.35 * L.noise(140, seed=9, octaves=3))

# the tarn north of the plaza; the stair walks down into it at (0, -26)
h = L.lake(h, (0, -82), (70, 52), level=9.0, bottom=4.0, shelf=5.0, name="tarn")

# paths: the axis from the spawn to the stair head; a loop east (bell, aqueduct foot, the lone stair) and
# west (rings, head)
AXIS = [(0, 160), (0, 120), (0, 80), (0, 40), (0, 0), (0, -22)]
h = L.path(h, AXIS, width=3.2, name="axis")
h = L.path(h, [(0, 20), (30, 30), (62, 52), (80, 66)], width=2.4, name="to bell")
h = L.path(h, [(62, 52), (96, 20), (110, -10), (88, -44)], width=2.4, name="east loop")
h = L.path(h, [(0, 60), (-40, 50), (-80, 30), (-100, 0)], width=2.4, name="west loop")

# a cutting for the RelicStair that walks down into the tarn (extras.tscn: foot at (0, 7.0, -30.2),
# climbing south 0.18 / 0.42 to 10.5 at z -22, then a 3 m landing): the ground 0.4 m under its steps
sz = np.clip((z + 30.2) / 0.42 * 0.18 + 7.0, 7.0 - 6 * 0.18, 10.5)
in_cut = (1 - smooth(5.0, 8.0, np.abs(x))) * (1 - smooth(-18.5, -16.5, z)) * smooth(-40, -36, z)
# 0.45 under the steps, but only 0.08 under the landing and beyond, so the player steps onto it
sink = 0.45 - 0.37 * smooth(-22.0, -21.4, z)
h = np.where(in_cut > 0, np.minimum(h, h * (1 - in_cut) + (sz - sink) * in_cut), h)

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.75, 1.25, grad)
cover = L.cover(base=0.5, edge=1.0, edge_m=6.0) * (1 - smooth(0.5, 0.9, grad))
# keep cover off the plaza at the stair head and the avenue (dressed ground)
plaza = (1 - smooth(9, 14, np.abs(x))) * smooth(-24, -18, z) * (1 - smooth(72, 80, z))
cover *= 1 - 0.85 * plaza
worn = plaza * 0.55
for nm, mx, mz in [("Spawn", 0, 150), ("avenue", 0, 40), ("stair", 0, -26), ("door", 0, -95),
                   ("rings", -95, 10), ("beacon", -140, -135), ("aqueduct", 120, -60), ("bell", 85, 70),
                   ("lone stair", 112, -6), ("head", -42, 100)]:
    L.mark(nm, mx, mz)
L.save(h, rock=rock, worn=worn, cover=np.clip(cover, 0, 1))
