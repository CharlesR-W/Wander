# Traversal showroom: one short walk over every piece of the traversal kit (docs/recipes/traversal.md).
# `./wander landform traversal-show`. X east, Z south (north = -Z), metres.
# South to north: a meadow by a reedy mere (a boardwalk crosses its marshy east shore), the mere's
# brook (plank footbridge), a field wall (gate), a 22 m gorge with a stream (rope bridge), a rise to
# a cliff band (a pole ladder where it is sheer, stone steps zig-zagging up where it is a slope),
# a plateau with a cleft (drawbridge + lever) and a knoll with a tall cairn; marker poles and a
# chain rail along the cliff lip between the ladder and the steps. The brook falls into the gorge.
L = Land(size=768, res=1.0, walk=240, water=None)
x, z = L.x, L.z

GZ = -20.0       # gorge centre line (runs east-west)
BAND = -62.0     # cliff band line (z), plateau north of it
CLEFT_X = 28.0   # the cleft in the plateau (runs north-south)

h = 20.5 + L.noise(120, seed=1) * 1.2 + L.noise(30, seed=2, octaves=3) * 0.35
h += 2.5 * smooth(-34, -58, z)                                                     # rise toward the cliff
h += 30 * smooth(-150, -330, z) * (1 + 0.4 * L.noise(160, seed=3))                 # far hills north
h += 14 * smooth(160, 330, z) + 10 * smooth(150, 320, np.abs(x))                   # far rims east, west, south

# ---- cliff band: 6 m, sheer in the east (the ladder at x 10), a 35 deg slope in the west (the steps)
bz = BAND + 1.5 * np.sin((x - 10) / 18.0)
fw = np.interp(x, [-80, -52, -30, -12, 80], [12.0, 12.0, 3.0, 1.0, 1.0])
h += 6.0 * smooth(-fw / 2, fw / 2, bz - z)
h += 3.2 * np.exp(-((x - 50) ** 2 + (z + 86) ** 2) / (2 * 7.0 ** 2))              # knoll (tall cairn)

# ---- the mere and its marshy east shore
marsh = np.exp(-((x + 12) ** 2) / (2 * 9 ** 2) - ((z - 60) ** 2) / (2 * 20 ** 2))
h = h + (19.55 + 0.12 * L.noise(6, seed=8, octaves=2) - h) * smooth(0.25, 0.7, marsh)

# ---- gorge: a stepped cut 12 m deep, floor 7 m wide
u = z - GZ - 1.5 * np.sin(x / 40.0)
bed = np.interp(x, [-400, 400], [9.0, 6.5])
hw = 3.5 + 0.8 * L.noise(40, seed=23, octaves=2)
wall = np.maximum(np.abs(u) - hw, 0) * 1.7
wn = wall + L.noise(25, seed=24, octaves=2) * 1.5
f = wn / 3.0
wall += ((np.floor(f) + smooth(0.5, 1.0, f - np.floor(f))) * 3.0 - wn) * smooth(1, 3, wall)
h = np.minimum(h, bed + wall + L.noise(16, seed=22, octaves=2) * 1.2 * smooth(0.5, 3, wall))

# ---- paths (benches) between the pieces; the kit nodes span the gaps
h = L.path(h, [(6, 104), (6, 92), (5, 86)], width=2.4, name="meadow")
h = L.path(h, [(-3, 31), (0, 29.5)], width=2.4, falloff=3, name="to footbridge")
h = L.path(h, [(0, 19), (0, 12), (0, 4), (0, -7)], width=2.4, falloff=3, name="to rope bridge")
h = L.path(h, [(0, -33), (4, -44), (9, -54), (10, -58.6)], width=2.4, falloff=3, name="to ladder")
h = L.path(h, [(10, -64.5), (16, -72), (24, -79.5), (25.6, -80)], width=2.2, falloff=3, name="to drawbridge")
h = L.path(h, [(30.6, -80), (38, -83), (46, -86)], width=2.2, falloff=3, name="to knoll")
h = L.path(h, [(8, -65.5), (-6, -66.5), (-20, -66), (-34, -68)], width=2.0, falloff=2.5, name="lip path")
h = L.path(h, [(-40, -55), (-26, -48), (-10, -42), (0, -36)], width=2.4, falloff=3, name="back to bridge")
# the switchback the CliffSteps zig-zag follows (CliffSteps.route(): (-40,-55) -> (-40,-70), 3 legs, 10 m wide):
# a bench along each leg, so the steps sit level across the 40 deg slope
h = L.path(h, [(-40, -55), (-35, -60), (-45, -65), (-40, -70)], width=2.0, falloff=2.0, smooth_m=4.0, paint=0, name="switchback")

# ---- the cleft for the drawbridge: 3 m wide, 4 m deep, from the cliff edge north (after the paths, which would fill it)
h = h + (28.8 - h) * (1 - smooth(5.0, 9.0, np.hypot(x - CLEFT_X, z + 80)))          # level lips for the deck
cl = (1 - smooth(1.0, 1.5, np.abs(x - CLEFT_X) + 0.3 * L.noise(8, seed=31, octaves=2))) * smooth(BAND - 1, BAND - 4, z) * (1 - smooth(-112, -120, z))
h -= 4.5 * cl

# ---- water: the mere, its brook (falls into the gorge), the gorge stream
h = L.lake(h, (-40, 50), (24, 17), 19.35, name="mere")
h = L.river(h, [(-28, 38), (-14, 29), (0, 24.5), (16, 18), (32, 8), (42, -6)], width=2.4, depth=0.3, name="brook")
h = L.river(h, [(-300, GZ + 1.5 * np.sin(-300 / 40.0)), (-120, GZ + 1.5 * np.sin(-3.0)), (0, GZ), (120, GZ + 1.5 * np.sin(3.0)),
                (300, GZ + 1.5 * np.sin(7.5))], width=3.0, depth=0.35, bank=3.0, name="gorge stream")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.75, 1.2, grad)
worn = 0.55 * smooth(0.3, 0.7, marsh)                     # peat round the mere
cover = L.cover(base=0.5, edge=1.0, edge_m=6.0) * (1 - smooth(0.45, 0.85, grad))
for nm, mx, mz in [("Spawn", 6, 104), ("footbridge", 0, 24.5), ("rope bridge", 0, -20), ("ladder", 10, -60.5),
                   ("drawbridge", 28, -80), ("steps", -40, -62)]:
    L.mark(nm, mx, mz)
L.save(h, rock=rock, worn=worn, cover=np.clip(cover, 0, 1))
