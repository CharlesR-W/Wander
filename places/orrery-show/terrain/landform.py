# Orrery showroom: a sea stack 34 m across its top, 20 m high, joined to the mainland at low tide by a
# causeway over sand flats; the mainland's cliffs to the north with a zigzag path down to the beach.
# The Orrery prefab stands on the stack top (origin 0, 0). X east, Z south (north = -Z), sea level 0.
L = Land(size=1536, res=1.0, walk=560, water=0.0)
x, z = L.x, L.z
r = np.hypot(x, z)

# mainland: coast wobbling along z ~ -160, a cove where the path comes down
cz = -158 + 14 * np.sin(x / 70.0) + 6 * L.noise(40, seed=4, octaves=2)
cove = np.exp(-(x / 45.0) ** 2) * 14                       # the coast steps back at the cove
sd_main = (cz - cove) - z                                  # + inland (north)
land = 26 + L.noise(160, seed=1) * 6 + L.noise(35, seed=2, octaves=3) * 1.2 + 30 * smooth(-260, -600, z)
cliff = 3.0 + 1.0 * L.noise(50, seed=5, octaves=2)
beach = np.exp(-(x / 60.0) ** 2)                           # a gully down to the beach: 27% ramp
slope = np.clip(cliff, 1.6, 4.5) * (1 - beach) + 0.27 * beach
h_main = np.minimum(land, sd_main * slope)

# the stack: a flat top at 20 m (a little domed), 70-degree faces, ragged edge
sd_stack = 34 + L.noise(18, seed=7, octaves=3) * 3.5 - r
h_stack = np.minimum(20.0 + 0.8 * smooth(34, 0, r), 1.0 + sd_stack * 3.2 + 2.0 * L.noise(9, seed=8, octaves=2))

# sand flats between them (exposed at low tide), pools where they dip under 0, sea floor beyond
flats = 0.25 + 0.35 * L.noise(30, seed=9, octaves=3) + 0.25 * L.noise(8, seed=10, octaves=2)
band = smooth(110, 50, np.abs(x + 0.06 * (z + 160))) * smooth(-185, -160, z) * smooth(10, -40, z)
flats = flats * band + (-6.0) * (1 - band)
h = np.maximum(np.maximum(h_main, h_stack), flats)
h = np.maximum(h, -8.0)

# a bench round the stack's west face, climbing from the causeway's end (north) to the top (south-west)
th = np.degrees(np.arctan2(-x, -z))
th_r = np.radians(np.clip(th, 0, 150))
rr_b = 43.0 - 12.0 * np.clip(th, 0, 150) / 150.0
hb = 1.3 + 18.9 * smooth(5, 150, th)
on = (th > -5) & (th < 155) & (np.abs(r - rr_b) < 3.0)
h_stack = np.where(on, np.maximum(h_stack, hb), np.maximum(h_stack, hb - np.maximum(0, np.abs(r - rr_b) - 3.0) * 2.5) * ((th > -5) & (th < 155)) + h_stack * ~((th > -5) & (th < 155)))
h = np.maximum(h, h_stack)

# the causeway: a raised paved bank from the beach to the stack's foot (painted worn)
cw = [(4, -182), (4, -150), (2, -120), (-2, -90), (-6, -62)]
dcw = L.dist(cw)
h = np.where(dcw < 3.5, np.maximum(h, 1.3), h)
h = np.maximum(h, 1.3 - np.maximum(0, dcw - 3.5) * 0.35)  # shoulders
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.9, 1.6, grad)

# paths: down the mainland cliff in a zigzag, along the causeway, round the stack's west face to the top
h = L.path(h, [(0, -236), (2, -205), (4, -182)], width=3, name="descent")
h = L.path(h, cw, width=4, name="causeway")
ramp = []
for tdeg in range(0, 151, 15):
    t = math.radians(tdeg)
    rr = 43.0 - 12.0 * tdeg / 150.0
    ramp.append((-rr * math.sin(t), -rr * math.cos(t)))
h = L.path(h, [(-6, -62), (-3, -50)] + ramp, width=3, name="stack ramp")
h = L.path(h, [ramp[-1], (-20, 10), (-14, -10), (-4, -20), (0, -24)], width=3, name="stack top")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
sand = smooth(3.0, 1.0, h) * smooth(-0.5, 0.1, h)
rock = np.maximum(rock, smooth(0.6, 1.0, grad))
cover = L.cover(base=0.45, edge=0.9, edge_m=8.0) * smooth(2.5, 5.0, h) * (1 - smooth(0.4, 0.8, grad))
heather = np.clip(0.3 + 0.5 * L.noise(60, seed=13, octaves=3), 0, 1) * smooth(4, 10, h)
for nm, px, pz in [("Spawn", 0, -236), ("Orrery", 0, 0), ("Moon", 47, -17), ("FarShot", -150, -280)]:
    L.mark(nm, px, pz)
L.save(h, rock=rock, worn=sand * 0.9, heather=heather, cover=np.clip(cover, 0, 1))
