# Land-steppe: a vast open plain. X east, Z south (north = -Z). Plain ~20 m rolling gently; an escarpment
# across the north (z ~ -150) rising to a plateau with the radio mast; a dry wash in the east; a rise
# for the stones; the barn on the plain near the start.
L = Land(size=1536, res=1.0, walk=480, water=None)
x, z = L.x, L.z

h = 20 + L.noise(220, seed=1) * 3.2 + L.noise(60, seed=2, octaves=3) * 0.7 + L.noise(14, seed=21, octaves=2) * 0.15
# low broad rolls that catch the moon at grazing light (far ground reads as swells, not a plane)
h += L.noise(130, seed=31, octaves=2) * 2.4 * smooth(30, 120, np.hypot(x + 205, z - 195)) * (1 - smooth(-110, -170, z)) + L.noise(42, seed=32, octaves=2) * 0.45
# escarpment: a real scarp (L.scarp: a ~55 degree rock face 26 m high, flat plateau behind), wandering
# across the north at z ~ -150; the track climbs it through a notch at x ~ 40-80 (a ramp cut in the face)
h = L.scarp(h, [(-800, -140), (-300, -170), (0, -150), (120, -160), (300, -140), (800, -170)], height=26, side=1,
            wander=18, scree=0.2, seed=5)
notch = [(55, -110), (70, -150), (100, -200), (140, -240)]
ramp = np.interp(z, [-260, -140], [47.0, 22.0])   # from the foot back into the plateau: ~21%
k = 1 - smooth(12, 30, L.dist(notch))
h = h * (1 - k) + np.minimum(h, ramp) * k
h += 6 * smooth(-190, -500, z) + L.noise(90, seed=7, octaves=3) * 1.5 * smooth(-170, -230, z)  # plateau
# dry river cut in the east: a meander from the escarpment foot to the SE edge
wl = [(235, -150), (215, -90), (250, -30), (225, 40), (265, 110), (250, 220), (300, 300)]
dw = L.dist(wl) + L.noise(30, seed=8, octaves=2) * 6
cut = 7.0 * (1 - smooth(8, 26, dw))
h -= cut * smooth(-130, -80, z)
# stones' rise
h += 7 * np.exp(-((x - 150) ** 2 + (z - 95) ** 2) / (2 * 38 ** 2))

# a still pond on the plain left of the start view, off the track, so the moon lies in it
_r = np.hypot((x + 175) / 42.0, (z - 62) / 26.0)
_lvl = float(np.percentile(h[_r < 1.6], 8)) - 0.15
h = L.lake(h, (-175, 62), (42, 26), _lvl, name="pond")
print("POND level", _lvl)

# landmarks: no flattening here; `[[prop]] at = [x, z]` in layout.toml gets a pad from the scaffold

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.6, 1.0, grad) + 0.5 * (1 - smooth(4, 12, dw)) * smooth(-130, -80, z) * smooth(0.05, 0.2, grad)
# track: spawn -> barn -> junction J -> up the gap -> plateau -> mast; return down; stones branch; south loop home
h = L.path(h, [(-205, 195), (-160, 150), (-110, 100), (-60, 70), (-20, 30), (20, -10)], width=2.8, name="out")
h = L.path(h, [(20, -10), (40, -60), (55, -110), (70, -150), (100, -190), (140, -215), (172, -222)], width=2.8, smooth_m=40, name="gap")
h = L.path(h, [(20, -10), (70, 20), (120, 70), (150, 85)], width=2.8, name="stones")
h = L.path(h, [(150, 85), (110, 150), (50, 200), (-60, 220), (-150, 215), (-205, 195)], width=2.8, name="home")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
worn = smooth(0.7, 0.85, L.noise(12, seed=11, octaves=3)) * 0.6 + 0.5 * smooth(0.25, 0.55, L.noise(180, seed=17, octaves=2))
heather = np.clip(0.45 + 0.55 * L.noise(70, seed=13, octaves=3) + 0.5 * L.noise(260, seed=15, octaves=2), 0, 1)
cover = L.cover(base=0.55, edge=1.0, edge_m=12.0)
cover *= np.clip(0.8 + 0.4 * L.noise(18, seed=18, octaves=2) + 0.5 * L.noise(150, seed=19, octaves=2), 0.25, 1.3) * (1 - smooth(0.3, 0.6, grad))
L.save(h, rock=np.clip(rock, 0, 1), worn=worn, heather=heather, cover=np.clip(cover, 0, 1))
