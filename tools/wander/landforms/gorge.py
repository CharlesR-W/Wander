# A river gorge cut into high moor, opening to the sea: steep stepped walls, a floor path beside the water.
# Copy to places/<slug>/terrain/landform.py (docs/fast-levels/LANDSCAPES.md "Recipes"). X east, Z south.
# What mattered (land-gorge, 2026-12-07): the walls are a few 2 m cells across, so geometry alone reads as a
# smooth grey ramp; the ground shader's c_ledges (0.8, c_ledge_size 3-4) gives them strata, and a row of
# cliff_face_a/b along the wall foot seen from the floor path ([[scatter]] line = [...], see nature.md).
# A bridge over it: [[prop]] at = [x, z] on the gorge line; scaffold pads both lips at one deck level.
L = Land(size=1536, res=1.0, walk=480, water=0.0)
x, z = L.x, L.z

h = 21 + L.noise(140, seed=1) * 4 + L.noise(35, seed=2, octaves=3) * 1.0       # the moor, ~21 m
h += 30 * smooth(-200, -560, z)
G = [(50, -800), (40, -240), (8, -110), (0, -60), (-8, 20), (-14, 110), (-14, 800)]   # the gorge line
u = x - np.interp(z, [p[1] for p in G], [p[0] for p in G])                         # east of the line +
bed = np.interp(z, [-800, -240, -150, 800], [40, 6, 1.0, -2.0])                    # floor falls to the sea
hw = 8 + 2 * L.noise(45, seed=23, octaves=2)                                       # floor half width
wall = np.maximum(np.abs(u) - hw, 0) * np.where(u < 0, 1.4, 1.7)                   # ~55-60 deg walls
wn = wall + L.noise(30, seed=24, octaves=2) * 2.0                                  # benches 4 m apart:
f = wn / 4.0
wall += ((np.floor(f) + smooth(0.5, 1.0, f - np.floor(f))) * 4.0 - wn) * smooth(1, 4, wall)
h = np.minimum(h, bed + wall + L.noise(20, seed=22, octaves=2) * 2.0 * smooth(0.5, 4, wall))
coast = 110 - z + L.noise(60, seed=4, octaves=2) * 18                             # sea cliffs along z ~110:
h = np.minimum(h, coast * 2.5)                                                     # the gorge opens on the sea
h = np.maximum(h, -8.0)

h = L.path(h, [(30, -110), (28, -60), (34, 0), (40, 40)], width=2.5, name="east lip")
h = L.path(h, [(-14, 90), (-12, 20), (-6, -40), (4, -100), (14, -150)], width=3, falloff=2.0, name="gorge floor")
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.8, 1.3, grad)
cover = L.cover(base=0.5, edge=1.0, edge_m=8.0) * (1 - smooth(0.4, 0.8, grad))
for nm, mx, mz in [("Spawn", 30, -110), ("bridge", 0, -60)]:
    L.mark(nm, mx, mz)
L.save(h, rock=rock, cover=np.clip(cover, 0, 1))
