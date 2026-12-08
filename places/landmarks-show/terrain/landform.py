# Landmarks showroom: one landscape with a site for every prefab in assets/shared/prefabs/landmarks/.
# `./wander landform landmarks-show`. X east, Z south (north = -Z), metres, sea level 0.
# A rolling plateau (18-30 m) rising to hills in the north, a glen running south to a beach in the SW
# (the bridge crosses it), sea cliffs along the south with a headland in the SE (lighthouse).
# Each landmark sits on a flat pad: SITES gives (x, z, pad radius, level or None = the ground there).
L = Land(size=1536, res=1.0, walk=480, water=0.0)
x, z = L.x, L.z

coast = [(-800, 150), (-300, 168), (-200, 172), (-150, 150), (-110, 158), (-70, 178), (-30, 190), (40, 178),
         (110, 182), (140, 200), (160, 232), (205, 236), (215, 198), (260, 176), (800, 170),
         (800, -800), (-800, -800)]
sd = L.sdist(coast) + L.noise(30, seed=4, octaves=3) * 6

h = 20 + L.noise(160, seed=1) * 5 + L.noise(40, seed=2, octaves=3) * 1.2
h += 22 * smooth(-120, -420, z) * (1 + 0.4 * L.noise(220, seed=3))                 # hills to the north
h += 16 * np.exp(-((x - 190) ** 2 + (z + 200) ** 2) / (2 * 55 ** 2))                # mast hill (NE)
h += 8 * np.exp(-((x + 180) ** 2 + (z - 60) ** 2) / (2 * 50 ** 2))                  # fort knoll (W)
h += 9 * np.exp(-((x + 175) ** 2 + (z + 140) ** 2) / (2 * 45 ** 2))                 # stone-circle rise (NW)

# the glen: from the northern hills south to the beach; floor 10 m below the plateau at the bridge
gline = [(-30, -330), (-45, -160), (-55, -60), (-70, 40), (-95, 120), (-110, 170)]
dg = L.dist(gline) + L.noise(50, seed=6, octaves=2) * 4
gfloor = 2.0 + 21 * smooth(170, -330, z)
glen = gfloor + 0.025 * np.maximum(dg - 12, 0) ** 2
h = np.minimum(h, glen + 0.0) * smooth(-360, -300, z) + h * (1 - smooth(-360, -300, z))

# coast: cliffs (slope 3) except the SW beach where the glen meets the sea
beach = 1 - smooth(45, 90, np.hypot(x + 115, z - 168))
slope = 3.0 * (1 - beach) + 0.08 * beach
edge = sd * slope
h = np.minimum(h, edge) - np.maximum(0, 2.0 - np.abs(h - edge)) ** 2 / 8.0
h = np.maximum(h, -8.0)

# flat pads under the landmarks (radius r flat, 10 m blend); level None = ground height at the centre
SITES = {
    "lighthouse": (182, 212, 10, None),
    "wreck": (-112, 158, 9, 0.5),         # on the sand above the tide line
    "bridge_w": (-77, -60, 6, 21.0),       # the bridge's two abutments, deck level 21 m
    "bridge_e": (-33, -60, 6, 21.0),
    "stones": (-175, -140, 16, None),
    "keep": (-180, 60, 14, None),
    "windmill": (95, -125, 9, None),
    "barn": (150, -20, 18, None),
    "chapel": (55, 95, 14, None),
    "mast": (190, -200, 12, None),
    "turbine": (10, -225, 8, None),
}
LEVELS = {}
for name, (px, pz, r, lvl) in SITES.items():
    lv = L.sample(h, px, pz) if lvl is None else lvl
    LEVELS[name] = lv
    if r > 0:
        d = np.hypot(x - px, z - pz)
        k = 1 - smooth(r, r + 10, d)
        h = h * (1 - k) + lv * k
    L.mark(name, px, pz)

gz, gx = np.gradient(h)
rock = smooth(0.9, 1.6, np.hypot(gx, gz)) + 0.6 * (1 - smooth(4, 9, dg)) * smooth(-300, 100, z)

h = L.path(h, [(40, -40), (60, -80), (95, -116)], width=2.5, name="to windmill")
h = L.path(h, [(-25, -60), (-12, -50), (10, -45), (40, -40)], width=2.5, name="to bridge")
h = L.path(h, [(-85, -60), (-120, -90), (-160, -125)], width=2.5, name="to stones")
for nm, lv in LEVELS.items():
    print(f"LEVEL {nm} {lv:.2f}")
L.save(h, rock=np.clip(rock, 0, 1))
