# adv-caldera: a black ash plain rising to a caldera rim; a low saddle (the Ring Gate) due south of the
# caldera where the path crosses the rim; inside, a floor with vents round a turquoise crater lake, an island
# with the beacon tower in the middle, and a black stair that walks down into the water from the south shore,
# runs on as a drowned causeway, and climbs the island (three RelicStairs in extras.tscn). The lake drains
# DROP m (events.tscn: WaterDrain), which uncovers the causeway. A lumpy lava field to the west of the plain
# hides a hot spring in a fold.
# From tools/wander/landforms/caldera.py (docs/recipes/volcanic.md). X east, Z south (north = -Z), metres.
L = Land(size=1536, res=1.0, walk=480, water=None)
x, z = L.x, L.z

C = (0.0, -95.0)              # caldera centre
RX, RZ = 185.0, 145.0         # rim crest radii (south crest at z = 50)
PLAIN, FLOOR = 20.0, 24.5     # outside plain and caldera floor heights
LEVEL = 23.2                  # crater lake level (before the drain)
DROP = 4.6                    # the drain (events.tscn Drain.drop): the lake ends at LEVEL - DROP = 18.6
LAKE = dict(centre=(-25.0, -127.0), radii=(120.0, 68.0))   # off the island, which stands east of the middle
SADDLE = 180.0                # bearing of the saddle the path crosses (due south: the spawn looks through it)

# the crossing along x = 0 (extras.tscn: ShoreStair, Causeway, IslandStair; keep in step)
SR, RUN = 0.17, 0.48          # step rise / run
YC = 19.9                     # causeway top
HEAD_Y, HEAD_Z = 25.0, -54.0  # the shore stair's top step edge (a 3 m landing south of it)
Z_O = HEAD_Z - (HEAD_Y - YC) / SR * RUN     # the shore stair's foot (= the causeway's south end): -68.4
Z_I = -90.0                   # the island stair's foot (the causeway's north end)
ISLE_Y = 29.6                 # the island stair's top (its landing and the tower plaza)
Z_T = Z_I - (ISLE_Y - YC) / SR * RUN         # the island stair's top step edge: -117.4
STAIR_HALF = 3.5              # half width (RelicStair width 7)

dx, dz = x - C[0], z - C[1]
bearing = np.degrees(np.arctan2(dx, -dz)) % 360
def adiff(b):
    return np.abs((bearing - b + 180) % 360 - 180)
r = np.sqrt((dx / RX) ** 2 + (dz / RZ) ** 2) * (1 + 0.05 * L.noise(90, seed=3, octaves=2))

# plain and rim
plain = PLAIN + 2.0 * L.noise(300, seed=1, octaves=2) + 0.5 * L.noise(45, seed=2, octaves=3)
plain += 9.0 * smooth(110, 250, z)                            # the plain rises south to the spawn: it looks over the saddle
saddle = np.exp(-(adiff(SADDLE) / 19.0) ** 2)
crest = 80 + 12 * L.noise(140, seed=4, octaves=3)              # high banded walls round the lake (concept 1)
crest += 9.0 * (np.abs(L.noise(11, seed=40, octaves=2)) - 0.35) + 4.0 * L.noise(4, seed=41, octaves=2)   # a jagged crest: crags and notches
crest = crest * (1 - saddle) + 40.0 * saddle                  # the saddle: crest ~ 40 m
north = np.exp(-(adiff(0.0) / 24.0) ** 2)
crest = crest * (1 - north) + (49.0 + 3 * L.noise(40, seed=20, octaves=2)) * north   # a low notch north, behind the tower
floor = FLOOR + 0.5 * L.noise(40, seed=5, octaves=2)
# broken ground: low rocky knolls and ridges of old lava on the floor and the plain (rock-painted below)
knoll = smooth(0.32, 0.72, L.noise(16, seed=30, octaves=3)) * (0.55 + 0.45 * np.abs(L.noise(4, seed=31, octaves=2)))
wall0 = 0.70 - 0.14 * saddle                                  # the inner wall starts lower (gentler) at the saddle
# inner wall: a scree apron (0.3 of the height) under a cliff band (concept: sheer banded walls); at the
# saddle the band spreads out so the path can come down it
band0 = 0.905 - 0.25 * saddle
inner = floor + (crest - floor) * (0.16 * smooth(wall0, 0.9, r) + 0.84 * smooth(band0, 0.96, r))
outer = plain + (crest - plain) * (1 - smooth(1.04, 1.6, r)) ** 1.6   # a narrow flat top, then the flank
h = np.where(r < 1.0, inner, np.where(r < 1.04, crest, outer))
h += 3.0 * L.noise(22, seed=6, octaves=2) * smooth(0.75, 0.95, r) * (1 - smooth(1.3, 1.8, r)) * (1 - 0.7 * saddle)
knoll_at = knoll * ((1 - smooth(0.55, 0.75, r)) + smooth(1.25, 1.45, r))   # floor and plain, not the walls
# the outer flanks: ribs and gullies running down from the crest, so the rim is not two smooth domes from the plain
rib = np.abs(L.noise(26, seed=32, octaves=3)) * smooth(1.0, 1.08, r) * (1 - smooth(1.35, 1.6, r)) * (1 - 0.6 * saddle)
h += 7.0 * rib - 2.5 * smooth(1.0, 1.08, r) * (1 - smooth(1.35, 1.6, r)) * (1 - 0.6 * saddle)
h += 1.8 * knoll_at

# lava field west of the plain: a raised lumpy sheet with a steep flow front, a fold holding a hot spring
lava_poly = [(-245, 60), (-175, 40), (-105, 62), (-70, 110), (-78, 185), (-140, 232), (-245, 215)]
lsd = L.sdist(lava_poly) + 10 * L.noise(35, seed=8, octaves=3)
lava = smooth(0.0, 7.0, lsd) * smooth(1.1, 1.3, r)
hum = np.abs(L.noise(14, seed=9, octaves=3)) * 2.2 + 0.7 * L.noise(5, seed=10, octaves=2)
h += lava * (3.5 + hum)
SPRING = (-122.0, 148.0)
fold = np.exp(-((x - SPRING[0]) ** 2 / (2 * 7.0 ** 2) + (z - SPRING[1]) ** 2 / (2 * 5.0 ** 2)))
h -= 3.2 * fold                                               # the fold: a hollow 3 m into the lava

# the crater lake (cut only), then the island raised in it
h = L.lake(h, LAKE["centre"], LAKE["radii"], LEVEL, bottom=LEVEL - 8.0, shelf=40.0, name="crater")
ISLAND, ISLAND_R = (0.0, -137.0), (26.0, 19.0)
ri = np.sqrt(((x - ISLAND[0]) / ISLAND_R[0]) ** 2 + ((z - ISLAND[1]) / ISLAND_R[1]) ** 2) + 0.06 * L.noise(12, seed=17, octaves=2)
isl = LEVEL - 7 + (ISLE_Y - LEVEL + 7) * (1 - smooth(0.5, 1.12, ri)) + 0.4 * L.noise(6, seed=18, octaves=2) * (1 - smooth(0.3, 0.6, ri))
h = np.maximum(h, isl)
# the plaza at the island stair's landing: level with the stair top from the landing to the tower
plaza = (1 - smooth(5.0, 8.0, np.abs(x))) * smooth(Z_T + 1.0, Z_T - 1.0, z) * (1 - smooth(-136.0, -140.0, z))
h = h * (1 - plaza) + (ISLE_Y - 0.05) * plaza


# paths; the scaffold walks them
MAIN = [(0, 225), (-4, 175), (3, 128), (-14, 100), (9, 74), (0, 50), (2, 20), (-3, -12), (0, -38), (0, -47)]
SIDE = [(-4, 175), (-45, 168), (-88, 156), (-110, 150)]
ISLE = [(0, Z_T - 4.0), (0, -131.0)]
h = L.path(h, MAIN, width=2.6, smooth_m=30, name="processional", paint=1.6)
h = L.path(h, SIDE, width=2.2, smooth_m=20, name="to the spring", paint=1.2)

# the stair head: a level apron at HEAD_Y south of the top step (after the path, which would sag it)
apron = (1 - smooth(7.0, 11.0, np.abs(x))) * smooth(HEAD_Z - 0.5, HEAD_Z + 1.0, z) * (1 - smooth(HEAD_Z + 9.0, HEAD_Z + 16.0, z))
h = h * (1 - apron) + (HEAD_Y + 0.03) * apron

# the crossing: under the three stairs the ground is the stair's tread line less 0.45 m (cut and fill), so
# it shows as a pale ridge through the water before the drain and is shallow (no wade walls) after it
def tread(zz):
    shore = YC + np.clip((zz - Z_O) / RUN * SR, 0.0, HEAD_Y - YC)
    isle = YC + np.clip((Z_I - zz) / RUN * SR, 0.0, ISLE_Y - YC)
    return np.where(zz > Z_O, shore, np.where(zz < Z_I, isle, YC))
under = tread(z) - 0.45
core = (1 - smooth(STAIR_HALF + 0.5, STAIR_HALF + 1.5, np.abs(x))) * smooth(Z_T - 0.5, Z_T + 0.5, z) * (1 - smooth(HEAD_Z - 0.5, HEAD_Z + 0.5, z))
h = h * (1 - core) + core * np.where(z > Z_O + 3, np.minimum(h, under), under)
h = L.path(h, ISLE, width=2.4, smooth_m=6, name="island", paint=1.4)

# paint
gz, gx = np.gradient(h, L.res)
grad = np.hypot(gx, gz)
rock = smooth(0.95, 1.4, grad)                                       # faces over ~45-55 deg
rock = np.maximum(rock, lava * smooth(0.25, 0.7, L.noise(9, seed=11, octaves=2)) * 0.8)   # bare aa between moss
bands = smooth(0.35, 0.8, np.sin(h / 6.5 + 1.7 * L.noise(60, seed=14, octaves=2)) * 0.5 + 0.5 + 0.3 * L.noise(25, seed=15))
rust = bands * smooth(0.25, 0.6, grad) * smooth(0.7, 0.9, r) * (1 - smooth(0.98, 1.08, r))   # the inner wall only: outside is ash
rock = np.maximum(rock, 0.85 * smooth(0.25, 0.6, knoll_at))       # the knolls are bare rock
moss_lava = lava * smooth(-0.25, 0.25, L.noise(18, seed=12, octaves=3))
moss_isle = (1 - smooth(0.6, 1.0, ri)) * smooth(-0.2, 0.3, L.noise(5, seed=19, octaves=2))
rl = np.sqrt(((x - LAKE["centre"][0]) / LAKE["radii"][0]) ** 2 + ((z - LAKE["centre"][1]) / LAKE["radii"][1]) ** 2)
moss_shore = smooth(1.0, 1.04, rl) * (1 - smooth(1.12, 1.3, rl)) * smooth(-0.3, 0.2, L.noise(7, seed=21, octaves=3)) * (r < 0.9)
moss_knoll = 0.8 * smooth(0.5, 0.8, knoll_at) * smooth(0.0, 0.4, L.noise(6, seed=22, octaves=2))   # moss on some knoll tops
moss = np.maximum.reduce([moss_lava, moss_isle, moss_shore, moss_knoll]) * (1 - smooth(0.6, 1.0, grad)) * (1 - L.wet * (ri > 1.0))
pd = L.path_d
track = 1 - smooth(1.3, 2.4, pd)
rock *= 1 - track
rock *= 1 - core
cover = smooth(0.45, 0.9, moss) * (0.3 + 0.45 * (1 - smooth(2.0, 6.0, pd))) * (1 - track) * (1 - core)
cover *= np.where(ri < 1.0, 1.0, 0.0)                                # cushions on the island only: elsewhere the cards read as green worms

for name, (px, pz) in [("Spawn", (0, 225)), ("Gate", (0, 50)), ("Head", (0, HEAD_Z)), ("Isle", ISLAND),
                       ("Spring", SPRING), ("Foot", (0, Z_O)), ("IsleFoot", (0, Z_I))]:
    L.mark(name, px, pz)
print(f"crossing: head {HEAD_Y} at z {HEAD_Z}, shore foot z {Z_O:.2f}, island foot z {Z_I}, island top z {Z_T:.2f}")
print(f"spawn ground {h[int(225 + 768), 768]:.1f}; sightline spawn -> tower top: {L.sees(h, (0, 225, h[int(225 + 768), 768] + 1.62), (0, -136, 60))}, -> tower 50 m: {L.sees(h, (0, 225, h[int(225 + 768), 768] + 1.62), (0, -136, 50))}")
L.save(h, rock=rock, heather=moss, cover=cover)   # TINT moss: materials/ground.tres
