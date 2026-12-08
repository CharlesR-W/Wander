# Land gorge: a river gorge through high moor, opening to a sea loch. `./wander landform land-gorge`.
# X east, Z south (north = -Z), metres, sea level 0.
# Composition: the gorge runs north -> south through the middle of the walkable square and opens on a
# shingle shore (west of the mouth) at the head of a long sea loch running away south between rising
# headlands. A three-arch bridge crosses the gorge at z = -60 (deck 15 m, the gorge's narrowest, shallowest
# point); a ruined fort stands on a knoll on the west lip above the mouth; a wreck lies on the shingle.
# The water (core/kit/water, docs/recipes/water.md): a stream off the northern moor drops 12 m over the gorge's
# headwall (z -219) into a linn; the river runs down the gorge floor past the ford (z -150, where the route
# crosses), over a rapid, under the bridge's centre arch and out to the loch. A burn from a tarn on the east
# moor tumbles down the side valley (pines on its north side) and joins at the ford.
L = Land(size=1536, res=1.0, walk=480, water=0.0)
x, z = L.x, L.z

DECK = 15.0      # bridge deck level (origin of lm_stone_bridge)
BZ = -60.0       # bridge z (span along X, centred on the gorge line at x = 0)

# ---- moor: a rolling plateau ~21 m, hills rising to the north, a knoll for the fort, a shoulder for the start
h = 21 + L.noise(140, seed=1) * 5 + L.noise(35, seed=2, octaves=3) * 1.2
h += 38 * smooth(-200, -560, z) * (1 + 0.4 * L.noise(200, seed=3))
h += 9 * np.exp(-((x + 88) ** 2 + (z - 28) ** 2) / (2 * 42 ** 2))                  # fort knoll (west lip)
h += 6 * np.exp(-((x - 60) ** 2 + (z - 25) ** 2) / (2 * 55 ** 2))                   # headland shoulder (east lip)
# the moor dips to the bridge's level where the gorge is narrowest
dip = np.exp(-(x ** 2) / (2 * 50 ** 2) - (z - BZ) ** 2 / (2 * 38 ** 2))
h = h + (DECK + 1.0 - h) * 0.85 * dip

# ---- the far shores of the loch rise to headlands (south, beyond the walkable square)
loch = [(-150, 108), (-95, 122), (-50, 120), (-20, 112), (10, 110), (60, 112), (110, 102), (150, 120),
        (195, 200), (240, 330), (300, 520), (360, 800), (-420, 800), (-330, 540), (-270, 360), (-215, 220),
        (-175, 150)]
sd = (-L.sdist(loch) + L.noise(70, seed=4, octaves=2) * 8
      + L.noise(23, seed=14, octaves=2) * 3 * (0.5 + 0.5 * L.noise(120, seed=15, octaves=1)))
h += 55 * smooth(140, 620, z) * smooth(10, 120, sd) * (1 + 0.35 * L.noise(150, seed=19))

# ---- the side valley from the east, down to the ford: its burn comes out of a tarn on the moor (x ~205) and
# runs down the valley's south side; the path keeps to the north side (floor 1.8 at the gorge,
# ~21.9 m at the tarn, a lip at the tarn's outlet, rising again east of it so the tarn holds)
vline = [(24, -141), (60, -143), (100, -131), (150, -107), (198, -90), (260, -86)]
dv = L.dist(vline) + L.noise(40, seed=6, octaves=2) * 6
vfloor = 1.8 + 20.1 * smooth(30, 178, x) + 3.0 * smooth(226, 262, x)
h = np.minimum(h, vfloor + 0.028 * np.maximum(dv, 0) ** 1.7)

# ---- the gorge: a line north -> south; u = offset from the line (east +)
G = [(52, -320), (38, -235), (22, -160), (8, -112), (0, -84), (0, -36), (-6, 10), (-12, 60), (-14, 110), (-14, 200)]
gz_, gx_ = np.array([p[1] for p in G], float), np.array([p[0] for p in G], float)
gxz = lambda zz: float(np.interp(zz, gz_, gx_))
u = x - np.interp(z, gz_, gx_)
au = np.abs(u)
# the floor: a stream valley on the moor comes down to a 12 m headwall (the fall, z -219..-215) into a linn,
# then the floor falls gently to the loch, with one rapid (a 1 m step) between the ford and the bridge
LIP_Z, FORD_Z = -219.0, -150.0
up_floor = np.interp(z, [-340, -290, -250, LIP_Z], [27.0, 21.0, 17.5, 15.5])
lo_floor = np.interp(z, [-214, -196, FORD_Z, -110, -101, -60, 40, 85, 105, 120],
                     [3.45, 3.35, 2.2, 2.1, 1.25, 1.1, 0.85, 0.75, 0.3, -1.5])
fl = up_floor * (1 - smooth(LIP_Z, LIP_Z + 4, z)) + lo_floor * smooth(LIP_Z, LIP_Z + 4, z)
bed = fl
# floor half width: 9 m at the bridge (its piers stand at the wall feet), 7 m above the ford; elsewhere below
# the ford the wall stands 3 m further back (room for the cliff faces' row along the wall foot)
down = smooth(FORD_Z + 3, FORD_Z + 7, z)
away = smooth(10, 25, np.abs(z - BZ))
hw = 9.0 * down + 7.0 * (1 - down) + (3.0 + 1.2 * L.noise(45, seed=23, octaves=2)) * away * down
wslope = np.where(u < 0, 1.3, 1.5) * (1 + 0.25 * L.noise(60, seed=21, octaves=2) * (1 - dip))
wall = np.maximum(au - hw, 0) * wslope
# rock bands: the wall climbs in 2.6 m steps (steep riser, a narrow ledge), the steps warped by noise so the
# ledges wander and break instead of ringing the gorge; plus broken blocks at two scales
STEP = 4.5
wn = wall + L.noise(30, seed=24, octaves=2) * 3.0
f = wn / STEP
stepped = (np.floor(f) + smooth(0.45, 1.0, f - np.floor(f))) * STEP
wall = wall + (stepped - wn) * smooth(1.0, 4.0, wall)
ledges = (L.noise(25, seed=22, octaves=2) * 3.5 + L.noise(8, seed=25, octaves=2) * 1.2) * smooth(0.5, 4.0, wall)
gorge = bed + wall + ledges
inz = smooth(-340, -300, z)
h = h * (1 - inz) + np.minimum(h, gorge) * inz

# ---- coast: cliffs on the loch except the shingle shore west of the gorge mouth (slope 0.12)
# the shore: a flat shingle strip (16 m) then a 45% grassy slope up to the knoll; cliffs elsewhere
beach = 1 - smooth(55, 110, np.hypot(x + 75, z - 105))
cliff = 2.6 + 1.0 * L.noise(55, seed=16, octaves=2)
edge = sd * np.clip(cliff, 1.4, 4.0) * (1 - beach) + (0.06 * sd + 0.45 * np.maximum(sd - 16, 0)) * beach
h = np.minimum(h, edge) - np.maximum(0, 2.0 - np.abs(h - edge)) ** 2 / 8.0
h = np.maximum(h, -8.0)
# shingle: a storm ridge ~8 m up the beach and a low strand line at the water's edge, broken into cusps,
# so the flat strip has some shape under flat light
shingle = beach * smooth(-1.0, 0.5, sd) * (1 - smooth(14, 19, sd))
cusps = 0.6 + 0.4 * L.noise(7, seed=41, octaves=2)
h = h + shingle * cusps * (0.38 * np.exp(-((sd - 8.5) / 2.6) ** 2) + 0.14 * np.exp(-((sd - 2.8) / 1.1) ** 2))

# ---- pads: bridge abutments at deck level (outside |u| 20 only, so the gorge stays open), fort, wreck
bpad = smooth(18.5, 21.0, np.abs(x)) * (1 - smooth(5, 12, np.abs(z - BZ))) * (1 - smooth(32, 44, np.abs(x)))
h = h * (1 - bpad) + DECK * bpad
SITES = {"fort": (-88, 28, 15, None), "wreck": (-48, 106, 9, 0.5)}
LEVELS = {}
for name, (px, pz, r, lvl) in SITES.items():
    lv = L.sample(h, px, pz) if lvl is None else lvl
    LEVELS[name] = lv
    k = 1 - smooth(r, r + 10, np.hypot(x - px, z - pz))
    h = h * (1 - k) + lv * k

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.8, 1.4, grad)

# ---- paths (carved last)
h = L.path(h, [(34, -100), (34, -92), (30, -76), (27, BZ), (30, -44), (33, -24), (37, 0), (40, 24)], width=2.5, name="east lip")
h = L.path(h, [(-27, BZ), (-38, -42), (-50, -18), (-60, 4), (-66, 18)], width=2.5, name="to fort")
h = L.path(h, [(-66, 18), (-70, 40), (-88, 50), (-108, 44)], width=2.2, name="round fort")
h = L.path(h, [(-108, 44), (-112, 54), (-84, 62), (-58, 70), (-70, 80), (-100, 88), (-114, 98), (-100, 106), (-80, 106), (-60, 104)], width=2.5,
           name="descent")
# the return along the water: the west side of the floor, under the bridge's centre arch, to the ford
shelf = [(-36, 110), (-22, 96), (-18.5, 60), (-14, 30), (-10.5, 10), (-6, -16), (-4.5, -40), (-4.5, -84),
         (3.5, -112), (12, -135), (18, FORD_Z)]
h = L.path(h, shelf, width=3, falloff=2.0, name="gorge floor")
h = L.path(h, [(18, FORD_Z), (30, FORD_Z), (44, -153), (64, -151), (100, -139), (140, -119), (172, -102)],
           width=2.5, name="side valley")
h = L.path(h, [(172, -102), (160, -62), (135, -20), (105, 18), (80, 50), (58, 56), (44, 40), (40, 24)], width=2.5,
           name="moor home")

# the bridge ends again, after the paths (their smoothed profiles had left the banks ~1 m above the deck)
h = h * (1 - bpad) + DECK * bpad
# and nothing under the span may stand above the deck (the raised river floor lifted the east wall's top
# 1 m through the deck at x 18, and `walk` could not get onto the bridge)
under = (1 - smooth(20.0, 21.0, np.abs(x))) * (1 - smooth(4.0, 6.0, np.abs(z - BZ)))
h = np.minimum(h, DECK - 0.8 + 100.0 * (1 - under))

# ---- water (after the paths, so the fords stay wet): layout [[lake]] / [[river]] / [[fall]] by these names
LINN = (gxz(-207.5), -207.5)
h = L.lake(h, LINN, (7.5, 6.0), 3.25, name="linn")           # the fall's plunge pool under the headwall
TARN = (205.0, -90.0)
h = L.lake(h, TARN, (19.0, 12.0), 21.65, name="tarn")       # the burn's source on the east moor
up = [(gxz(zz), zz) for zz in (-305, -280, -256, -236)] + [(gxz(LIP_Z - 0.6), LIP_Z - 0.6)]
h = L.river(h, up, width=3.0, depth=0.3, bank=2.5, name="upper",
            profile=lambda px, pz: float(np.interp(pz, [-340, -290, -250, LIP_Z], [27.0, 21.0, 17.5, 15.5])) - 0.5)
uoff = lambda zz: float(np.interp(zz, [-172, -152], [0.0, 2.5]))
RZ = [-207.5, -199, -190, -178, -165, -150, -138, -124, -112, -104, -96, -84, -72, -60, -48, -34, -18, -2, 14, 30,
      46, 62, 78, 92, 104, 116, 130]
lofl = lambda pz: float(np.interp(pz, [-214, -196, FORD_Z, -110, -101, -60, 40, 85, 105, 120],
                                  [3.45, 3.35, 2.2, 2.1, 1.25, 1.1, 0.85, 0.75, 0.3, -1.5]))
# surface ~0.15 m under the floor (the default, 0.3, hid the water from anyone standing back from the bank)
h = L.river(h, [(gxz(zz) + uoff(zz), zz) for zz in RZ], width=6.5, depth=0.4, bank=2.5, name="gorge",
            profile=lambda px, pz: lofl(pz) - 0.55)   # bank 2.5: a gentler bank cut the gorge walls back to 35 deg
burn = [(205, -91), (186, -93), (176, -96), (162, -102), (150, -107), (125, -119), (100, -131), (80, -138),
        (60, -143), (42, -143), (30, -141.5), (22, -141)]
h = L.river(h, burn, width=2.4, depth=0.25, name="burn")

# ---- paint
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
outcrop = smooth(0.45, 0.7, L.noise(16, seed=12, octaves=3)) * smooth(0.15, 0.4, grad)
scree = np.clip(L.blur(rock, 5) * 1.6 - rock, 0, 1) * smooth(-0.2, 0.5, L.noise(9, seed=17, octaves=2))
floor = (1 - smooth(hw, hw + 3, au)) * inz * smooth(-0.5, 0.3, h) * (1 - smooth(2.5, 4.5, h))
ur = np.abs(u - np.interp(z, [-172, -152], [0.0, 2.5]))     # metres from the river's centre line
bars = 1 - smooth(4.5 + 2.0 * L.noise(13, seed=43, octaves=2), 7.5 + 2.5 * L.noise(13, seed=43, octaves=2), ur)
mouth = smooth(70, 95, z)                                    # the shingle at the gorge mouth stays stony
gorgefloor = floor * np.maximum(bars, mouth)                 # gravel bars along the water; turf on the rest
rock = np.maximum(rock, np.maximum(outcrop, scree * 0.8))
pebbles = shingle * (0.42 + 0.22 * L.noise(3, seed=42, octaves=2))   # grey cobbles mottled through the whole shingle strip
rock = np.maximum(rock, pebbles)
flat = 1 - smooth(0.05, 0.2, grad)
land = smooth(1.5, 4.0, h)
peat = smooth(0.62, 0.85, L.noise(11, seed=11, octaves=3)) * flat * land
worn = np.maximum(peat, gorgefloor * 0.9)             # shingle shelf in the gorge reads as stony shore
heather = np.clip(0.25 + 0.6 * smooth(18, 50, h) + 0.45 * L.noise(60, seed=13, octaves=3), 0, 1)
heather *= smooth(8, 30, np.maximum(dv, 0)) * 0.7 + 0.3      # greener in the sheltered side valley
heather *= land
cover = L.cover(base=0.3, edge=0.9, edge_m=10.0)
cover *= np.clip(0.75 + 0.5 * L.noise(14, seed=18, octaves=2), 0.25, 1.2)
cover *= (1 - peat * 0.6) * (1 - smooth(0.2, 0.45, grad)) * np.maximum(smooth(1.2, 3.0, h), floor * (1 - gorgefloor) * 0.8)   # none on the gorge walls; turf on the gorge floor

# the wall feet seen from the floor path, for the cliff-face rows ([[scatter]] line in layout.toml): walk out
# from the gorge line until the ground stands 0.6 m over the floor
def foot(side, z0, z1, step=6.0):
    pts = []
    for zz in np.arange(z0, z1 + 0.1, step):
        c = gxz(zz)
        base = float(np.interp(zz, [-214, -196, FORD_Z, -110, -101, -60, 40, 85, 105, 120],
                               [3.45, 3.35, 2.2, 2.1, 1.25, 1.1, 0.85, 0.75, 0.3, -1.5]))
        for d in np.arange(4.0, 30.0, 0.25):
            if L.sample(h, c + side * d, zz) > max(base, 0.6) + 0.6:
                break
        pts.append((round(c + side * (d - 0.3), 1), round(float(zz), 1)))
    return pts
for nm, side, z0, z1 in (("west", -1, -42, 72), ("east", 1, -30, 96)):
    print(f"FOOT {nm}: line = [" + ", ".join(f"[{a}, {b}]" for a, b in foot(side, z0, z1)) + "]")

for nm, px, pz in [("Spawn", 28, -88), ("headland", 70, 56), ("bridge", 0, BZ), ("fort", -88, 28), ("wreck", -48, 106),
                   ("ford", 20, FORD_Z), ("wood", 90, -178), ("tarn", 205, -90), ("fall", gxz(LIP_Z), LIP_Z)]:
    L.mark(nm, px, pz)
for nm, lv in LEVELS.items():
    print(f"LEVEL {nm} {lv:.2f}")
for zz in (-200, -150, BZ, 0, 60):
    print(f"gorge line z={zz}: x={np.interp(zz, gz_, gx_):.1f}")
L.save(h, rock=rock, worn=worn, heather=heather, cover=np.clip(cover, 0, 1))
