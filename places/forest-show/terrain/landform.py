# Forest showroom: a temperate rainforest ravine (docs/recipes/deep-forest.md). `./wander landform forest-show`.
# X east, Z south (north = -Z), metres. No sea.
# A forest floor at ~20 m, rolling a little, cut by a ravine that runs west -> east through the middle
# (12 m deep, a stream on its floor with a 2 m step-fall upstream of the crossing). A fallen giant trunk
# spans the ravine at x = 0 (lips flattened to LIP). South side: the spawn, a giant with a stair and a door.
# North side: a sunlit clearing. A path drops into the ravine east of the bridge, fords the stream and
# climbs back up the north wall, so the trunk is seen from below.
L = Land(size=768, res=1.0, walk=256, water=None)
x, z = L.x, L.z

LIP = 19.4          # bridge deck level (both lips)
BX = 0.0            # bridge x (span along Z)

# ---- forest floor: gentle swells, rising a little north and south away from the ravine, hills far out
h = 20 + L.noise(70, seed=1, octaves=3) * 2.2 + L.noise(18, seed=2, octaves=2) * 0.5
r = np.hypot(x, z)
h += 30 * smooth(150, 380, r) * (1 + 0.4 * L.noise(120, seed=3))

# ---- the ravine: centre line, floor and walls
R = [(-400, 30), (-200, 14), (-120, 2), (-60, 6), (0, 0), (50, -6), (100, -4), (160, 6), (400, 20)]
rz = np.interp(x, [p[0] for p in R], [p[1] for p in R])
u = z - rz
au = np.abs(u)
# floor falls west -> east; a 2 m step at x = -40 (the fall seen upstream from the bridge)
floor = np.interp(x, [-400, -44, -38, 200, 400], [12.0, 10.6, 8.6, 7.2, 6.0])
hw = 4.2 + 1.2 * L.noise(40, seed=5, octaves=2)
wall = np.maximum(au - hw, 0)
steep = 2.4 * (1 + 0.25 * L.noise(30, seed=6, octaves=2))
ledges = L.noise(9, seed=7, octaves=2) * 1.0 * smooth(1.0, 3.0, wall)
rav = floor + wall * steep + ledges
h = np.minimum(h, rav)

# ---- the lips at the bridge: two flat pads at LIP, so the trunk lies on level ground at both ends
for side in (-1, 1):
    pz = side * 13.0 + float(np.interp(BX, [p[0] for p in R], [p[1] for p in R]))
    k = 1 - smooth(4.0, 9.0, np.hypot((x - BX) * 0.8, z - pz))
    h = h * (1 - k) + LIP * k

# ---- the clearing (north) and the dwelling tree's knoll (south): flat-ish ground
for (cx, cz, rad, lvl) in [(18, -58, 18, None), (-16, 34, 9, None)]:
    lv = L.sample(h, cx, cz) if lvl is None else lvl
    k = 1 - smooth(rad * 0.6, rad, np.hypot(x - cx, z - cz))
    h = h * (1 - 0.8 * k) + lv * 0.8 * k

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.9, 1.5, grad)

# ---- paths (after the shaping, before the river)
h = L.path(h, [(6, 72), (2, 52), (-6, 40), (-10, 30), (-6, 22), (BX, 16)], width=2.2, name="south walk")
h = L.path(h, [(BX, -16), (4, -28), (12, -42), (18, -58)], width=2.2, name="to clearing")
# east from the clearing and down the north wall to the ford (one path, so its profile is continuous)
h = L.path(h, [(18, -58), (34, -48), (42, -34), (46, -24), (56, -16), (70, -13.2), (85, -11), (100, -8.4)], width=2.4, falloff=3.0,
           smooth_m=10, name="to the ford")
h = L.path(h, [(102, 0.5), (84, 4), (66, 9), (50, 16), (36, 22), (22, 28), (12, 38), (6, 52)], width=2.2, falloff=3.0, smooth_m=10,
           name="south ascent")

# ---- the stream along the ravine floor (after the paths: the ford stays wet)
# two reaches: "upper" ends at the lip of the 2 m step (a [[fall]] continues it), "stream" runs on below
bed = lambda xx, zz: np.interp(xx, [-400, -44, -38, 200, 400], [12.0, 10.6, 8.6, 7.2, 6.0]) - 0.3
h = L.river(h, [(-200, 14), (-120, 2), (-60, 6), (-42, 4.4)], width=3.0, depth=0.3, bank=2.5, profile=bed, name="upper")
h = L.river(h, [(-39.5, 4.1), (0, 0), (50, -6), (82, -4), (100, -4), (160, 6), (200, 10)], width=3.2, depth=0.3, bank=2.5,
            profile=bed, name="stream")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = np.maximum(rock, smooth(0.9, 1.5, grad))
wet_floor = (1 - smooth(hw, hw + 2.5, au)) * smooth(0, 1, 1.0)
worn = 0.35 * wet_floor + 0.3 * smooth(0.55, 0.8, L.noise(12, seed=9, octaves=2))
cover = L.cover(base=0.22, edge=0.85, edge_m=3.0) * (0.4 + 0.6 * smooth(0.4, 0.7, L.noise(14, seed=10, octaves=2))) * (1 - 0.6 * smooth(0.3, 0.9, grad))
L.mark("bridge", BX, 0)
L.mark("clearing", 18, -58)
L.mark("dwelling", -16, 34)
L.save(h, rock=rock, worn=worn, cover=cover)
