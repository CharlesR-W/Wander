# A volcanic caldera: a ring of high rim round a flat floor with a crater lake and an island in it, the rim breached on one
# side (a steep-walled gap the path walks in through), a low saddle on another where a second path climbs
# over the rim, a lumpy lava field with a flow front outside, and a black plain round it all.
# Copy to places/<slug>/terrain/landform.py (docs/fast-levels/LANDSCAPES.md "Recipes", docs/recipes/volcanic.md).
# X east, Z south (north = -Z), metres. Worked example: places/volcanic-show.
# Paint (volcanic ground material, assets/shared/materials/volcanic/ground_volcanic.tres):
#   R (layer B) = the paths (fine dark sand; L.path paints it, and NatureScatter keeps off it);
#   G (layer C) = rock: faces, and bare aa between the moss on the lava field; B (tint of layer A) = the
#   moss carpet (TINT = "moss", ground_volcanic.tres) or rust/ochre bands on the rim slopes and round the
#   vents (TINT = "rust", ground_volcanic_rust.tres); A = moss-cushion density (Terrain grass with the
#   moss_cushion cards, an accent on the carpet; beyond the cards `grass_far` tints the ground, so the moss
#   reads from the rim too).
# What mattered (2026-12-07): the inner wall must be steep (a scree apron, then a cliff band over 0.11 of
# the radius) or the caldera reads as a bowl of hills; crest under ~0.35 x its distance from the route (valley.py);
# one breach wall much steeper than the other (the steep one carries the organ-pipe basalt cliff).
L = Land(size=1536, res=1.0, walk=400, water=None)
x, z = L.x, L.z

C = (0.0, -150.0)            # caldera centre
RX, RZ = 165.0, 150.0         # rim crest radii
PLAIN, FLOOR = 20.0, 24.5     # outside plain and caldera floor heights
LAKE = dict(centre=(-10.0, -178.0), radii=(92.0, 68.0), level=23.2)
TINT = "moss"              # what the tint paint (B) carries: "moss" or "rust" (pick the matching material)
BREACH = 160.0                # bearing (deg, 0 = north, clockwise) of the breach from C
SADDLE = 235.0                # bearing of the low saddle the rim path crosses

dx, dz = x - C[0], z - C[1]
bearing = np.degrees(np.arctan2(dx, -dz)) % 360
def adiff(b):
    return np.abs((bearing - b + 180) % 360 - 180)
r = np.sqrt((dx / RX) ** 2 + (dz / RZ) ** 2) * (1 + 0.05 * L.noise(90, seed=3, octaves=2))

# plain and rim
plain = PLAIN + 2.0 * L.noise(300, seed=1, octaves=2) + 0.5 * L.noise(45, seed=2, octaves=3)
crest = 60 + 10 * L.noise(140, seed=4, octaves=3)
saddle = np.exp(-(adiff(SADDLE) / 16.0) ** 2)
crest = crest - 26 * saddle                                   # the saddle: crest ~ 34 m, 14 m over the plain
floor = FLOOR + 0.5 * L.noise(40, seed=5, octaves=2)
wall0 = 0.70 - 0.16 * saddle                                  # the inner wall starts lower (gentler) at the saddle
# inner wall: a scree apron (a third of the height) under a cliff band, as in the dream concept
inner = floor + (crest - floor) * (0.35 * smooth(wall0, 0.88, r) + 0.65 * smooth(0.86, 0.97, r))
outer = plain + (crest - plain) * (1 - smooth(1.0, 1.6, r)) ** 1.6   # concave flank down to the plain
h = np.where(r < 1.0, inner, outer)
# gullies down the inner wall and outer flanks (radial streaks), so the scree slopes are not smooth cones
h += 3.0 * L.noise(22, seed=6, octaves=2) * smooth(0.75, 0.95, r) * (1 - smooth(1.3, 1.8, r))

# the breach: a straight gap out from the floor, its east wall near-vertical (columns), west wall scree
ax = (math.sin(math.radians(BREACH)), -math.cos(math.radians(BREACH)))
axis = [(C[0] + ax[0] * 60, C[1] + ax[1] * 60), (C[0] + ax[0] * 420, C[1] + ax[1] * 420)]
s = L.side(axis) + 2.5 * L.noise(30, seed=7, octaves=2)        # + left of travel; travelling outward (SSE) that is east
half = 24.0
k = np.where(s > 0, 1 - smooth(half, half + 9.0, s), 1 - smooth(half, half + 30.0, -s))
bfloor = floor + (plain - floor) * smooth(0.95, 1.5, r)
h = np.minimum(h, h * (1 - k) + bfloor * k)

# lava field to the south-west: a raised lumpy sheet with a steep flow front
lava_poly = [(-250, -10), (-190, -35), (-120, -15), (-80, 30), (-70, 85), (-110, 130), (-180, 150), (-260, 110)]
lsd = L.sdist(lava_poly) + 10 * L.noise(35, seed=8, octaves=3)
lava = smooth(0.0, 7.0, lsd)
hum = np.abs(L.noise(14, seed=9, octaves=3)) * 2.2 + 0.7 * L.noise(5, seed=10, octaves=2)
h += lava * (3.0 + hum)

# geothermal field just inside the breach: a low mound, and a hollow for the hot spring
GEO = (52.0, -62.0)
h += 1.2 * np.exp(-((x - GEO[0]) ** 2 + (z - GEO[1]) ** 2) / (2 * 22 ** 2))
SPRING = (38.0, -78.0)
h -= 0.9 * np.exp(-((x - SPRING[0]) ** 2 + (z - SPRING[1]) ** 2) / (2 * 5.5 ** 2))

h = L.lake(h, LAKE["centre"], LAKE["radii"], LAKE["level"], name="crater")
# the island in the lake (a stage for a tower or a beacon: build its shore and top with BasaltColumns): steep
# sides from the lake bed, a flattish top ISLAND_TOP m over the water. After L.lake, which only cuts.
ISLAND, ISLAND_R, ISLAND_TOP = (-10.0, -165.0), (13.0, 10.0), 6.5
ri = np.sqrt(((x - ISLAND[0]) / ISLAND_R[0]) ** 2 + ((z - ISLAND[1]) / ISLAND_R[1]) ** 2) + 0.08 * L.noise(12, seed=17, octaves=2)
isl = LAKE["level"] - 6 + (ISLAND_TOP + 6) * (1 - smooth(0.55, 1.15, ri)) + 0.6 * L.noise(6, seed=18, octaves=2) * (1 - smooth(0.4, 0.8, ri))
h = np.maximum(h, isl)

# paths; the scaffold walks them
BREACH_PATH = [(30, 172), (55, 120), (72, 60), (70, 10), (62, -30), (52, -55), (44, -86), (40, -100)]
RIM_PATH = [(55, 120), (-20, 95), (-62, 82), (-95, 50), (-112, 10), (-128, -30), (-134, -66),
            (-118, -90), (-90, -108), (-50, -103), (-10, -100), (28, -98)]
h = L.path(h, BREACH_PATH, width=2.6, smooth_m=30, name="breach", paint=1.6)
h = L.path(h, RIM_PATH, width=2.4, smooth_m=26, name="rim", paint=1.4)

# paint
gz, gx = np.gradient(h, L.res)
grad = np.hypot(gx, gz)
rock = smooth(0.95, 1.4, grad)                                       # faces over ~45-55 deg
rock = np.maximum(rock, lava * smooth(0.25, 0.7, L.noise(9, seed=11, octaves=2)) * 0.8)   # bare aa between moss
moss = lava * smooth(-0.25, 0.25, L.noise(18, seed=12, octaves=3))   # moss over most of the lava field
moss = np.maximum(moss, smooth(0.45, 0.85, L.noise(30, seed=13, octaves=3)) * 0.9)  # patches on the plain and the floor
moss *= (1 - smooth(0.6, 1.0, grad)) * (1 - L.wet)
# rust / ochre: bands by height on the rim slopes, and the ground round the geothermal field
bands = smooth(0.35, 0.8, np.sin(h / 6.5 + 1.7 * L.noise(60, seed=14, octaves=2)) * 0.5 + 0.5 + 0.3 * L.noise(25, seed=15))
rust = bands * smooth(0.25, 0.6, grad) * smooth(0.7, 0.9, r) * (1 - smooth(1.2, 1.5, r))
rust = np.maximum(rust, 0.7 * np.exp(-((x - GEO[0]) ** 2 + (z - GEO[1]) ** 2) / (2 * 11 ** 2)) * smooth(-0.3, 0.3, L.noise(6, seed=16, octaves=2)))
# paths: no moss on the track, a little less rust
pd = np.minimum(L.dist(BREACH_PATH), L.dist(RIM_PATH))
track = 1 - smooth(1.3, 2.4, pd)
moss *= 1 - track
rock *= 1 - track
# moss cushions (cover cards) where the moss is, thicker along the path edges
cover = smooth(0.45, 0.9, moss) * (0.25 + 0.45 * (1 - smooth(2.0, 6.0, pd))) * (1 - track)   # only on a full carpet: cards on bare sand read as green stars

for name, (px, pz) in [("Spawn", (30, 172)), ("Breach", (70, 10)), ("Geo", GEO), ("Spring", SPRING),
                       ("Causeway", (40, -103)), ("Island", ISLAND), ("Saddle", (-134, -66)), ("Lava", (-160, 60))]:
    L.mark(name, px, pz)
L.save(h, rock=rock, heather=moss if TINT == "moss" else rust, cover=cover)
