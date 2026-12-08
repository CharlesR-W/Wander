# Rock-forms showroom (docs/recipes/rock-forms.md): a meadow, a hill with a cave mouth at its foot, a
# tunnel through it (bend, a chamber with a skylight), out into a slot canyon that runs down through a
# plateau to a beach: a walk-under arch and an overhang on the beach, sea stacks and a big arch offshore.
# `./wander landform rock-show`. X east, Z south (north = -Z), metres, sea level 0.
# The rock pieces themselves are in ../extras.tscn (RockTunnel, SlotCanyon) and layout.toml ([[prop]]s).
import math

L = Land(size=1024, res=1.0, walk=320, water=0.0)
x, z = L.x, L.z

MEADOW = 8.0          # the meadow south of the hill
PLATEAU = 30.0        # the hill top / plateau the tunnel and the slot run through


def along(pts):
    """Distance to the polyline [(x, z), ...] and the arc length (m) of the nearest point on it."""
    best = np.full_like(x, np.inf)
    s_at = np.zeros_like(x)
    s0 = 0.0
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        dx, dz = bx - ax, bz - az
        seg = math.hypot(dx, dz)
        t = np.clip(((x - ax) * dx + (z - az) * dz) / (seg * seg), 0, 1)
        d = np.hypot(x - ax - t * dx, z - az - t * dz)
        m = d < best
        best = np.where(m, d, best)
        s_at = np.where(m, s0 + t * seg, s_at)
        s0 += seg
    return best, s_at


def trench(h, pts, floor, half, wall=2.0):
    """Cut (only) a flat-floored trench along pts: floor[i] (m) and half[i] (half width at the floor)
    per point, walls rising over `wall` m. For RockTunnel: floor 0.3 m under the tunnel floor, half
    width >= the tunnel's half width + 1 (chambers wider); RockTunnel's lid roofs it over. For
    SlotCanyon: floor = the slot floor, half >= the slot's widest half width at any height."""
    d, s = along(pts)
    cum = np.concatenate([[0.0], np.cumsum([math.dist(a, b) for a, b in zip(pts[:-1], pts[1:])])])
    fl = np.interp(s, cum, floor)
    hw = np.interp(s, cum, half)
    k = 1 - smooth(hw, hw + wall, d)
    return np.minimum(h, fl * k + h * (1 - k)), k


# ---- base: meadow in the south rising through a hill face (z 78 -> 50) to the plateau, which ends in
# sea cliffs at z ~ -108 above a beach
h = MEADOW + L.noise(90, seed=1, octaves=3) * 1.2 + L.noise(25, seed=2, octaves=2) * 0.3
rise = smooth(78, 46, z + L.noise(60, seed=3, octaves=2) * 6)
h += (PLATEAU - MEADOW) * rise + rise * (L.noise(70, seed=4, octaves=3) * 3 + L.noise(14, seed=5, octaves=2) * 0.8)
# the plateau falls to the far east/west so the coast doesn't read as one wall
h -= 10 * smooth(120, 260, np.abs(x)) * rise
# coast: cliff line, beach, sea
cliff_z = -108 + L.noise(70, seed=6, octaves=2) * 6
beach_h = np.clip(2.2 + (z - cliff_z) * 0.05, -9, 2.6)          # ~2 m at the cliff foot, falling seaward
sea_z = -150 + L.noise(90, seed=7, octaves=2) * 10
beach_h = np.minimum(beach_h, (z - sea_z) * 0.06)                 # sea floor beyond the waterline
beach_h = np.maximum(beach_h, -9.0)
on_land = smooth(cliff_z - 2, cliff_z + 4, z)                    # 0 beach .. 1 plateau (a ~70 deg face)
h = h * on_land + beach_h * (1 - on_land)

# ---- the cave: a trench through the hill, roofed by RockTunnel (extras.tscn: same points, floor 8.0)
TUN = [(0, 92), (0, 66), (0, 56), (6, 46), (12, 34), (8, 22), (2, 12), (0, 2)]
tfloor = [MEADOW - 0.3] * len(TUN)
thalf = [3.2, 3.2, 3.2, 4.5, 7.5, 4.5, 3.2, 3.2]
h, k_tun = trench(h, TUN, tfloor, thalf, wall=2.0)

# ---- a second, dead-end cave east of the first, built from the chained prefabs (cave_mouth + cave_bend +
# cave_straight with cap_end) to prove the joins: its trench follows their centrelines
CAVE2 = [(60, 92), (60, 66), (60, 52), (59.59, 48.89), (58.39, 46), (56.49, 43.51), (55.07, 42.1), (46.6, 33.6), (44.5, 31.5)]
h, k_c2 = trench(h, CAVE2, [MEADOW - 0.3] * len(CAVE2), [3.2] * len(CAVE2), wall=2.0)

# ---- the slot canyon: continues from the tunnel's north mouth down to the beach (SlotCanyon points)
SLOT = [(0, 2), (-5, -16), (2, -36), (-4, -58), (3, -80), (0, -104), (0, -118)]
sfloor = [MEADOW - 0.2, 7.0, 5.9, 4.7, 3.6, 2.4, 2.0]
shalf = [3.4, 4.0, 4.0, 4.0, 4.0, 4.0, 4.0]
h, k_slot = trench(h, SLOT, sfloor, shalf, wall=2.0)

# ---- paths: meadow to the cave mouth; along the beach (walk-under arch east, overhang and the view west)
h = L.path(h, [(0, 130), (-4, 112), (0, 96)], width=2.5, name="meadow")
h = L.path(h, [(0, -118), (18, -126), (36, -132), (52, -136)], width=2.5, falloff=3, name="beach east")
h = L.path(h, [(0, -118), (-20, -116), (-40, -116), (-64, -124)], width=2.5, falloff=3, name="beach west")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.7, 1.2, grad)
# the tunnel's lid (RockTunnel lid_width 20) shows from above as a strip of rock: paint the ground round
# it as rock too, so it reads as an outcrop on the hill rather than a slab laid on the grass
d_tun, _ = along(TUN[1:])
rock = np.maximum(rock, (1 - smooth(9, 16, d_tun + L.noise(12, seed=9, octaves=2) * 4)) * rise)
worn = np.maximum(np.maximum(k_tun, k_slot), k_c2) * 0.9
cover = L.cover(base=0.55, edge=1.0, edge_m=6.0) * (1 - smooth(0.4, 0.8, grad)) * (1 - np.maximum(np.maximum(k_tun, k_slot), k_c2))
cover *= smooth(1.0, 3.0, h)        # bare sand and shingle on the beach
for nm, mx, mz in [("Spawn", 0, 125), ("mouth S", 0, 66), ("chamber", 12, 34), ("mouth N", 0, 2),
                   ("slot", 2, -36), ("beach", 0, -118), ("arch", 40, -132), ("overhang", -38, -112)]:
    L.mark(nm, mx, mz)
L.save(h, rock=rock, worn=worn, cover=np.clip(cover, 0, 1))
