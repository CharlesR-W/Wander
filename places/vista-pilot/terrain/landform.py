# Vista pilot: a coastal headland. Run `./wander landform vista-pilot`, then look at
# places/vista-pilot/_shots/landform/preview.png. X east, Z south (north = -Z), metres, sea level 0.
# Composition: spawn on a moorland shoulder (NE) looking down a valley to a cove; west of the cove a
# headland with sea cliffs and the lighthouse at its tip; east of the cove sea cliffs; hills behind
# (north); an island ridge across the bay (south, ~500 m out).
L = Land(size=1536, res=1.0, walk=480, water=0.0)
x, z = L.x, L.z

# mainland + headland outline (clockwise), and the island across the bay
coast = [(-800, -300), (-420, -270), (-300, -210), (-235, -130), (-180, -70), (-200, -10), (-238, 50),
         (-250, 112), (-222, 152), (-178, 150), (-140, 118), (-110, 88), (-84, 84), (-62, 100), (-36, 110), (-4, 116),
         (30, 112), (58, 98), (84, 118), (100, 140), (140, 160), (220, 166), (320, 182), (450, 168), (800, 196),
         (800, -800), (-800, -800)]
island = [(-330, 500), (-120, 440), (140, 452), (360, 508), (310, 600), (0, 640), (-300, 610)]
# coast wobble at several scales (one 30 m noise alone cut evenly spaced gullies that read as stripes)
sd = (np.maximum(L.sdist(coast), L.sdist(island)) + L.noise(70, seed=4, octaves=2) * 9
      + L.noise(23, seed=14, octaves=2) * 3.5 * (0.5 + 0.5 * L.noise(120, seed=15, octaves=1)))

# land: a rolling plateau ~24 m, hills rising to the north, a shoulder for the start, a raised headland
h = 24 + L.noise(140, seed=1) * 6 + L.noise(35, seed=2, octaves=3) * 1.5
h += 55 * smooth(-160, -520, z) * (1 + 0.4 * L.noise(200, seed=3))
h += 18 * np.exp(-((x - 175) ** 2 + (z + 170) ** 2) / (2 * 60 ** 2))                 # start shoulder
h += 7 * smooth(-60, 60, z) * smooth(-120, -200, x)                                     # headland rises to its tip
h += np.where(z > 400, 30 * smooth(0, 60, sd) + 20 * smooth(0, 1, (L.noise(90, seed=9) + 1) / 2), 0)   # island ridge

# the valley from the hills down to the cove (floor 1 m at the beach, 34 m at its head)
vline = [(70, -330), (55, -170), (30, -40), (8, 60), (0, 150)]
dv = L.dist(vline)
vfloor = 1.5 + 32 * smooth(130, -330, z)
dv = dv + L.noise(40, seed=6, octaves=2) * 8
h = h + (np.minimum(h, vfloor + 0.03 * np.maximum(dv, 0) ** 1.6) - h) * smooth(-340, -220, z)

# coast: the ground rises from the waterline (sd = 0) at `slope` per metre inland until it meets the
# land: cliffs (slope 3, about 70 degrees) everywhere except the cove beach (5%); sea floor -8 m
beach = 1 - smooth(40, 95, np.hypot(x - 2, z - 112))
cliff = 3.0 + 1.2 * L.noise(55, seed=16, octaves=2)          # 60-80 degree faces, varying along the coast
slope = np.clip(cliff, 1.6, 4.5) * (1 - beach) + 0.1 * beach
edge = sd * slope
h = np.minimum(h, edge) - np.maximum(0, 2.0 - np.abs(h - edge)) ** 2 / 8.0      # smooth min, 2 m rounding
h = np.maximum(h, -8.0)
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.9, 1.6, grad)
# paths (carved last): main descent from the shoulder, the cove spur, the headland branch and
# the ridge path home
h = L.path(h, [(124, -128), (112, -118), (100, -112), (78, -84), (70, -52), (46, -26), (30, 6), (22, 40)],
           width=3, name="descent")
h = L.path(h, [(22, 40), (14, 70), (8, 92), (4, 104)], width=3, name="cove")
h = L.path(h, [(22, 40), (-10, 30), (-50, 20), (-90, 10), (-130, 20), (-160, 50), (-180, 82), (-196, 112)],
           width=2.5, name="headland")
h = L.path(h, [(-90, 10), (-80, -40), (-50, -100), (0, -150), (60, -175), (110, -165), (124, -128)],
           width=2.5, name="ridge")
h = L.path(h, [(46, -26), (90, 20), (125, 70), (150, 112)], width=2.2, name="cliff spur")

# a small stream down the valley (west of the descent path) to the cove; cut after the paths
h = L.river(h, [(48, -130), (34, -70), (18, -20), (6, 30), (-2, 70), (-6, 98), (-8, 110)],
            width=1.8, depth=0.2, name="stream")

# ground paint (moorland mix): rock outcrops on the steeper slopes and scree at the cliff feet and tops,
# bare peat in hollows of the flat moor, heather on the high ground, cover thick along the path edges
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
outcrop = smooth(0.45, 0.7, L.noise(16, seed=12, octaves=3)) * smooth(0.15, 0.4, grad)
scree = np.clip(L.blur(rock, 5) * 1.6 - rock, 0, 1) * smooth(-0.2, 0.5, L.noise(9, seed=17, octaves=2))
rock = np.maximum(rock, np.maximum(outcrop, scree * 0.8))
flat = 1 - smooth(0.05, 0.2, grad)
land = smooth(1.5, 4.0, h)
peat = smooth(0.76, 0.95, L.noise(11, seed=11, octaves=3)) * flat * land * 0.4   # small and soft: pale peat read as puddles
# shingle band along the cove's shore (layer B, paler via shore_tint), a little rock at its edges
shore = smooth(2.6, 0.6, h) * smooth(0.2, 0.0, np.abs(h - 0) * 0 + np.maximum(0, -h)) * beach
shore = np.clip(shore * (0.75 + 0.5 * L.noise(7, seed=21, octaves=2)), 0, 1)
heather = np.clip(0.25 + 0.6 * smooth(18, 60, h) + 0.45 * L.noise(60, seed=13, octaves=3), 0, 1)
heather *= smooth(10, 40, np.maximum(L.dist(vline), 0)) * 0.7 + 0.3      # greener in the sheltered valley floor
heather *= land
cover = L.cover(base=0.5, edge=0.9, edge_m=10.0)   # most cards where the player walks
cover *= np.clip(0.75 + 0.5 * L.noise(14, seed=18, octaves=2), 0.25, 1.2)
cover *= (1 - peat * 0.6) * (1 - smooth(0.35, 0.7, grad)) * smooth(1.2, 3.0, h)

for nm, px, pz in [("Spawn", 124, -128), ("cottage", 34, 22), ("jetty", 4, 112), ("neck", -90, 10),
                   ("lighthouse", -200, 120), ("lookout", 152, 118)]:
    L.mark(nm, px, pz)
rock = np.maximum(rock, shore * smooth(0.55, 0.85, L.noise(5, seed=22, octaves=2)) * 0.8)
L.save(h, rock=rock, worn=np.maximum(peat, shore), heather=heather, cover=np.clip(cover, 0, 1))
