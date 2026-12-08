# Soundscape test land (core/kit/soundscape.gd): one feature per sound cue. X east, Z south, sea level 0.
# A bare ridge (north-west), a hollow ringed by hills (north-east), a wood on low ground (west),
# a sand beach along the south, and a cliff headland in the east.
L = Land(size=512, res=1.0, walk=320, water=0.0)
x, z = L.x, L.z

h = 10 + L.noise(80, seed=1, octaves=3) * 2.5
d = L.dist([(-140, -80), (30, -80)])
h += 32 * np.exp(-d ** 2 / (2 * 22 ** 2))                                   # the ridge, crest ~42 m
r = np.hypot(x - 100, z + 40)
h += 15 * np.exp(-((r - 34) ** 2) / (2 * 9 ** 2)) - 4 * np.exp(-r ** 2 / (2 * 16 ** 2))   # the hollow
h += 14 * smooth(110, 160, x)                                               # the headland plateau

sd = 120 - z + L.noise(40, seed=3, octaves=2) * 5                           # sea to the south
slope = 0.08 + 0.5 * smooth(50, 110, sd) + 2.5 * smooth(110, 150, x)       # beach, cliffs in the east
edge = sd * slope
h = np.minimum(h, edge) - np.maximum(0, 2.0 - np.abs(h - edge)) ** 2 / 8.0
h = np.maximum(h, -6.0)

marks = [("Ridge", -50, -80), ("Hollow", 100, -40), ("Shore", -20, 112), ("Trees", -70, 30),
         ("Clifftop", 175, 96), ("Spawn", 0, 40)]
for nm, px, pz in marks:
    L.mark(nm, px, pz)
    print(f"  {nm}: ground {L.sample(h, px, pz):.2f} m")
L.save(h)
