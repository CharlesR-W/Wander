# A flat plain with one strong line: an escarpment across the north, a notch where the track climbs it.
# Copy to places/<slug>/terrain/landform.py (docs/fast-levels/LANDSCAPES.md "Recipes"). X east, Z south.
# What mattered (land-steppe, 2026-12-07): the plain must be nearly flat (a few metres over hundreds, or it
# reads as hills), and the scarp needs a STEEP face (L.scarp: face 0.7 x height, ~55 deg) so the ground
# shader draws it as rock; a smooth() ramp 60 m wide reads as a dune. Give the material c_ledges 0.6.
L = Land(size=1536, res=1.0, walk=480, water=None)   # water=None: no sea
x, z = L.x, L.z

h = 20 + L.noise(260, seed=1) * 3 + L.noise(60, seed=2, octaves=3) * 0.6
# 24 m scarp; points run west -> east, so side=1 (left of travel) = north rises
h = L.scarp(h, [(-800, -110), (-250, -140), (60, -160), (350, -150), (800, -120)], height=24, side=1, wander=14, seed=5)
h += 5 * smooth(-200, -500, z)                     # the tableland keeps rising gently behind the edge
# the notch: a ramp cut through the face along the track (a path alone would bench a 55-degree face)
notch = [(40, -110), (52, -160), (80, -240), (110, -280)]
ramp = np.interp(z, [-260, -140], [48.0, 21.0])                  # foot -> back into the top: ~22%
k = 1 - smooth(10, 26, L.dist(notch))
h = h * (1 - k) + np.minimum(h, ramp) * k
# a low rise for a landmark (scaffold pads it flat under the prop: [[prop]] at = [x, z])
h += 6 * np.exp(-((x - 150) ** 2 + (z - 95) ** 2) / (2 * 38 ** 2))

h = L.path(h, [(-200, 190), (-110, 100), (-20, 30), (30, -60), (40, -110), (52, -160), (75, -225), (170, -230)], width=2.8, smooth_m=40, name="out")
h = L.path(h, [(-20, 30), (70, 20), (150, 85)], width=2.8, name="stones")
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.6, 1.0, grad)                      # L.scarp already painted the face
cover = L.cover(base=0.55, edge=1.0, edge_m=12.0) * np.clip(0.8 + 0.4 * L.noise(18, seed=18, octaves=2), 0.3, 1.2)
heather = np.clip(0.4 + 0.5 * L.noise(70, seed=13, octaves=3), 0, 1)
L.mark("Spawn", -200, 190)
L.save(h, rock=rock, heather=heather, cover=np.clip(cover * (1 - smooth(0.3, 0.6, grad)), 0, 1))
