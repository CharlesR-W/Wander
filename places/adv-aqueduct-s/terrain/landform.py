# adv-aqueduct-s: a pale steppe, an aqueduct line running NNE to a mesa with a dark tower. X east, Z south.
L = Land(size=1536, res=1.0, walk=480, water=None)
x, z = L.x, L.z

h = 20 + L.noise(220, seed=1) * 2.2 + L.noise(60, seed=2, octaves=3) * 0.6 + L.noise(14, seed=21, octaves=2) * 0.15
# broad low swells so the far ground reads as rolling steppe, fading toward the pool
h += L.noise(140, seed=31, octaves=2) * 1.8 + L.noise(46, seed=32, octaves=2) * 0.4

# the mesa: a closed scarp (interior on the left of travel) with its face along z ~ -140
import math as _m
cx, cz, rx, rz = 130.0, -310.0, 300.0, 170.0
loop = [(cx + rx * _m.cos(t), cz - rz * _m.sin(t)) for t in np.linspace(0, 2 * _m.pi, 49)]
h = L.scarp(h, loop, height=23, face=12, side=1, wander=10, scree=0.15, crest=0.2, seed=5)
h += L.noise(80, seed=7, octaves=3) * 1.2 * smooth(-150, -200, z)       # a worn top
# the notch ramp the track climbs
notch = [(84, -105), (88, -150), (96, -195), (110, -225)]
ramp = np.interp(z, [-215, -118], [43.2, 20.0])
k = 1 - smooth(4, 11, L.dist(notch))
h = h * (1 - k) + np.minimum(h, ramp) * k

# low rise under the pool, so the fall lands in a bowl with a rim
_m = smooth(26, 70, np.hypot(x - 1.5, z - 157.5))
h = h * _m + (20.9 + L.noise(20, seed=41, octaves=2) * 0.15) * (1 - _m)     # a level apron round the pool
_lvl = 20.4
h = L.lake(h, (1.5, 157.5), (15, 15), _lvl, bottom=_lvl - 1.4, shelf=3.0, wobble=0.02, name="pool")

# the route, kept west of the aqueduct
h = L.path(h, [(-40, 200), (-22, 168), (-8, 125), (14, 80), (40, 28), (66, -22), (80, -70), (84, -105), (88, -150), (96, -195), (110, -225), (122, -228)],
           width=2.8, smooth_m=30, name="route")
h = L.path(h, [(-22, 168), (-6, 176), (14, 174), (20, 160)], width=2.4, smooth_m=8, name="pool_walk")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.6, 1.0, grad)
worn = smooth(0.7, 0.85, L.noise(12, seed=11, octaves=3)) * 0.35 + 0.5 * smooth(0.3, 0.6, L.noise(180, seed=17, octaves=2))
heather = np.clip(0.4 + 0.5 * L.noise(70, seed=13, octaves=3) + 0.4 * L.noise(260, seed=15, octaves=2), 0, 1)
cover = L.cover(base=0.6, edge=1.0, edge_m=12.0) * np.clip(0.85 + 0.4 * L.noise(18, seed=18, octaves=2), 0.3, 1.2)
L.mark("Spawn", -40, 200)
L.save(h, rock=rock, worn=worn, heather=heather, cover=np.clip(cover * (1 - smooth(0.3, 0.6, grad)), 0, 1))
