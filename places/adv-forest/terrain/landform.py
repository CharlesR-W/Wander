# The Lantern Wood (adv-forest). `./wander landform adv-forest`. X east, Z south (north = -Z), metres.
# A forest plateau at ~20 m. South (z > 100): the open heath at the wood's edge (spawn). A ravine runs
# west -> east through z ~ 0 (13 m deep, a stream with a 3 m step-fall upstream); the stone stag spans it at
# x = 0 (lips flattened to LIP at z = +-14). North of the ravine the keepers' clearing (6, -50) with a still
# pool, then the plateau ends at an escarpment (~32 m drop) with a promontory at x ~ 0 where the lookout is;
# below it the lower wood in mist runs on north.
L = Land(size=768, res=1.0, walk=256, water=None)
x, z = L.x, L.z

LIP = 19.5          # stag bridge: lip ground at both ends
GROVE = 20.0        # the two stair trees' knolls (decks at GROVE + rise)

# ---- plateau: gentle swells; the heath rises a little to the south; far hills
h = 20 + L.noise(70, seed=1, octaves=3) * 1.8 + L.noise(18, seed=2, octaves=2) * 0.45
h += 3.0 * smooth(110, 200, z) * (1 + 0.3 * L.noise(60, seed=4))
r = np.hypot(x, z)
h += 26 * smooth(170, 380, r) * (1 + 0.4 * L.noise(120, seed=3)) * smooth(-120, -60, z)

# ---- the escarpment: everything north of the edge line is 34 m lower (the lower wood), the plateau's
# edge juts out in a promontory at x ~ 0 (the lookout)
EDGE = [(-400, -76), (-60, -74), (-22, -80), (-8, -96), (8, -96), (22, -80), (60, -74), (400, -78)]
low = -14 + L.noise(60, seed=11, octaves=3) * 2.5 + 30 * smooth(220, 380, -z) * (1 + 0.3 * L.noise(90, seed=12))
sd = -L.side(EDGE) + L.noise(50, seed=13, octaves=3) * 4.0          # + = south of the edge (plateau side)
t = smooth(-8.0, 8.0, sd)
cliff = low + (h - low) * t
apron = 4.0 * smooth(-30.0, -8.0, sd) * (1 - t)
h = np.where(sd < 12, np.minimum(h, cliff + apron), h)
L.paint_c = np.maximum(L.paint_c, smooth(-9.0, -6.0, sd) * (1 - smooth(6.0, 9.0, sd)))

# ---- the ravine: centre line, floor and walls
R = [(-400, 26), (-160, 12), (-70, 5), (0, 0), (60, -5), (130, 2), (400, 16)]
rz = np.interp(x, [p[0] for p in R], [p[1] for p in R])
u = z - rz
au = np.abs(u)
floor = np.interp(x, [-400, -36, -31, 200, 400], [5.5, 4.4, 0.8, -0.4, -1.5])
hw = 5.0 + 1.0 * L.noise(40, seed=5, octaves=2)
wall = np.maximum(au - hw, 0)
steep = 3.2 * (1 + 0.25 * L.noise(30, seed=6, octaves=2))
ledges = L.noise(9, seed=7, octaves=2) * 1.6 * smooth(1.0, 3.0, wall) + 1.2 * np.round(wall * steep / 3.0) * 0.0
rav = floor + wall * steep + ledges
h = np.minimum(h, rav)

# ---- the lips at the stag: two flat pads at LIP
for side in (-1, 1):
    pz = side * 14.0
    k = 1 - smooth(4.5, 10.0, np.hypot((x - 0.0) * 0.7, z - pz - side * 2.0))
    k *= smooth(-hw.mean(), 2.0, au - hw)  # never fill the gap itself
    h = h * (1 - k) + LIP * k

# ---- level knolls: the two stair trees, the clearing, the lookout's promontory top
for (cx, cz, rad, lvl) in [(-10, 64, 9, GROVE), (12, 46, 9, GROVE), (6, -50, 19, None), (0, -86, 9, None)]:
    lv = L.sample(h, cx, cz) if lvl is None else lvl
    k = 1 - smooth(rad * 0.55, rad, np.hypot(x - cx, z - cz))
    h = h * (1 - 0.85 * k) + lv * 0.85 * k

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.9, 1.5, grad)

# ---- paths (after the shaping, before the water)
h = L.path(h, [(4, 124), (3, 108), (-1, 94), (-3, 82), (-6, 72), (-6, 66)], width=2.2, name="edge")
h = L.path(h, [(-6, 66), (0, 58), (8, 52), (12, 50)], width=2.0, name="grove floor")
h = L.path(h, [(12, 50), (10, 40), (5, 32), (1, 24), (0, 18)], width=2.2, name="to the lip")
h = L.path(h, [(0, -18), (3, -28), (5, -38), (6, -50)], width=2.2, name="to the clearing")
h = L.path(h, [(6, -50), (4, -62), (1, -74), (0, -84)], width=2.0, name="to the lookout")

# ---- water: the stream on the ravine floor (two reaches and a step-fall), the clearing's still pool
bed = lambda xx, zz: np.interp(xx, [-400, -36, -31, 200, 400], [5.5, 4.4, 0.8, -0.4, -1.5]) - 0.3
h = L.river(h, [(-200, 13.6), (-120, 8.5), (-70, 5), (-36, 2.5)], width=3.2, depth=0.3, bank=2.5, profile=bed, name="upper")
h = L.river(h, [(-33, 2.3), (0, 0), (60, -5), (130, 2), (220, 9)], width=3.6, depth=0.3, bank=2.5, profile=bed, name="stream")
pool_lv = L.sample(h, 14, -55) - 0.5
h = L.lake(h, (14, -55), (3.8, 2.9), pool_lv, name="pool")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = np.maximum(rock, smooth(0.9, 1.5, grad))
wet_floor = (1 - smooth(hw, hw + 2.5, au)) * (np.abs(u) < 20)
worn = 0.35 * wet_floor + 0.25 * smooth(0.55, 0.8, L.noise(12, seed=9, octaves=2))
cover = L.cover(base=0.22, edge=0.85, edge_m=3.0) * (0.4 + 0.6 * smooth(0.4, 0.7, L.noise(14, seed=10, octaves=2))) * (1 - 0.7 * smooth(0.3, 0.9, grad))
L.mark("stag", 0, 0)
L.mark("clearing", 6, -50)
L.mark("lookout", 0, -92)
L.mark("stairtree", -10, 64)
L.mark("bridgetree", 12, 46)
L.save(h, rock=rock, worn=worn, cover=cover)
