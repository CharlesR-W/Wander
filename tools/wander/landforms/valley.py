# An alpine U-valley running north-south: lake on the floor, walls that leave the sky showing, a headwall.
# Copy to places/<slug>/terrain/landform.py (docs/fast-levels/LANDSCAPES.md "Recipes"). X east, Z south.
# What mattered (land-alpine, 2026-12-07): wall height against the sky. Keep every crest below ~0.35 x its
# distance from the route (about 20 degrees up): the first attempt put 520 m walls 240 m out and every view
# was wall. FarLand peaks beyond the map give the height. On the material: rock_slope 0.6 (meadow on the
# walls; the default 0.86 turns every slope over 30 degrees grey), c_ledges 0.7, snow_line above the crests'
# shoulders. Pines: [[scatter]] height_band = [0, 120], height_fade = 50.
L = Land(size=1536, res=1.0, walk=480, water=0.0)
x, z = L.x, L.z

axis = [(0, 800), (0, 200), (-6, 0), (8, -200), (18, -800)]
d = L.dist(axis) + L.noise(70, seed=3, octaves=2) * 8          # distance from the valley's axis
floor = np.interp(z, [-760, -320, -140, -40, 300, 770], [160, 45, 10, 3, 1.2, 0.6])
lake = 1 - smooth(0.55, 1.05, np.hypot((x + 2) / 36.0, (z - 40) / 95.0))
floor = floor - 10.0 * lake                                    # lake bed below the water (y 0)
# U walls: flat floor out to 85 m, then steep and easing off; ~95 m at the walkable edge (240 m out),
# ~150 m crests at 450 m, a ragged skyline from noise
wall = 150 * np.tanh(np.maximum(d - 85, 0) / 170) * (1 + 0.25 * L.noise(90, seed=6, octaves=3))
wall += 30 * smooth(250, 500, d) * L.noise(80, seed=9, octaves=3)
head = 120 * smooth(-260, -520, z)                             # the head of the valley climbs north
h = floor + wall + head
h = np.maximum(h, -10.0)

h = L.path(h, [(-40, 200), (-48, 110), (-52, 40), (-46, -40), (-36, -130)], width=2.6, name="west shore")
h = L.path(h, [(-36, -130), (0, -110), (44, -92), (46, 30), (30, 160)], width=2.6, name="east shore")
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
high = smooth(120, 200, h)                                     # bare rock and scree above the grass
rock = np.maximum(smooth(1.0, 1.6, grad), high * smooth(0.2, 0.5, grad))
cover = L.cover(base=0.35, edge=0.9, edge_m=10.0) * (1 - smooth(0.7, 1.1, grad)) * smooth(0.8, 3, h) * (1 - high)
L.mark("Spawn", -40, 200)
L.save(h, rock=rock, cover=np.clip(cover, 0, 1))
