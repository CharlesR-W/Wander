# Stone stag bench: a forest floor at ~20 m cut by a straight 12 m ravine (west -> east along X), two level
# lips 28 m apart at z = +-14 where the stone stag (assets/shared/prefabs/forest/stone_stag.tscn) lies
# across it. `./wander landform stag-bench`. X east, Z south (north = -Z), metres. Simplified from forest-show.
L = Land(size=512, res=1.0, walk=160, water=None)
x, z = L.x, L.z

LIP = 20.0
FLOOR = 8.0

h = 20 + L.noise(60, seed=1, octaves=3) * 1.2
h += 25 * smooth(120, 250, np.hypot(x, z)) * (1 + 0.4 * L.noise(100, seed=3))

# the ravine: floor 8 m, steep walls reaching the lips at |z| ~ 14
rz = 1.5 * L.noise(80, seed=4, octaves=2) * smooth(30, 60, np.abs(x))
u = np.abs(z - rz)
hw = 6.0 + 0.8 * L.noise(30, seed=5, octaves=2)
steep = 1.9 * (1 + 0.2 * L.noise(25, seed=6, octaves=2))
rav = FLOOR + np.maximum(u - hw, 0) * steep + L.noise(8, seed=7, octaves=2) * 0.8 * smooth(1, 3, u - hw)
h = np.minimum(h, rav)

# the lips: level ground at LIP on both banks where the stag lies (x -12 .. 16)
for side in (-1, 1):
    k = 1 - smooth(6.0, 12.0, np.hypot((x - 3) * 0.55, (z - side * 20.0) * 0.9))
    k = np.where(np.abs(z) >= 13.5, k, 0)
    h = h * (1 - k) + LIP * k

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.9, 1.5, grad)

h = L.path(h, [(0, 60), (0, 40), (0, 22)], width=2.2, name="south")
h = L.path(h, [(0, -22), (-6, -40), (-12, -60)], width=2.2, name="north")

h = L.river(h, [(-200, 0), (-60, 1), (0, 0), (60, -1), (200, 0)], width=3.0, depth=0.3, bank=2.0,
            profile=lambda xx, zz: FLOOR - 0.3 + 0 * xx, name="stream")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = np.maximum(rock, smooth(0.9, 1.5, grad))
worn = 0.3 * smooth(0.55, 0.8, L.noise(12, seed=9, octaves=2))
cover = L.cover(base=0.25, edge=0.85, edge_m=3.0) * (1 - 0.6 * smooth(0.3, 0.9, grad))
L.mark("stag", 0, 0)
L.save(h, rock=rock, worn=worn, cover=cover)
