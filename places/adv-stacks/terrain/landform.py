# adv-stacks: the Tide Orrery. A mainland headland (north), a ledge stair cut along its cliff face down
# to a cove, a rock spur walling the cove's south side with a cave through it, the strand of tidal flats
# the sea has left, a raised causeway out to a sea stack (origin) that carries the Orrery at y 20.
# X east, Z south (north = -Z), sea level 0. `./wander landform adv-stacks`.
import math

L = Land(size=1536, res=1.0, walk=600, water=0.0)
x, z = L.x, L.z
r = np.hypot(x, z)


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
    """Cut (only) a flat-floored trench along pts (rock-show's helper) for a RockTunnel."""
    d, s = along(pts)
    cum = np.concatenate([[0.0], np.cumsum([math.dist(a, b) for a, b in zip(pts[:-1], pts[1:])])])
    fl = np.interp(s, cum, floor)
    hw = np.interp(s, cum, half)
    k = 1 - smooth(hw, hw + wall, d)
    return np.minimum(h, fl * k + h * (1 - k)), k


TOP = 27.0            # the headland's cliff-top edge
BEACH = 2.3           # the cove floor and the cave floor are above the high tide (1.8)

# ---- the mainland: cliff line along z ~ -186 (wobbling), rising inland, grassy top
cz = -186 + 4 * np.sin(x / 47.0) + 3 * L.noise(40, seed=4, octaves=2)
sd_main = cz - z                                            # + inland (north)
land = TOP + L.noise(160, seed=1) * 4 + L.noise(35, seed=2, octaves=3) * 1.0 + 10 * smooth(-200, -420, z)
slope = np.clip(3.0 + 1.0 * L.noise(50, seed=5, octaves=2), 2.0, 4.5)
h_main = np.minimum(land, BEACH + sd_main * slope)

# ---- the spur: a rock ridge from the cliff (east) curling west, walling the cove's south side
SP = [(28, -190), (20, -176), (-2, -164), (-40, -159), (-82, -158)]
d_sp, s_sp = along(SP)
sp_len = sum(math.dist(a, b) for a, b in zip(SP[:-1], SP[1:]))
sp_top = 12.0 + 2.5 * L.noise(22, seed=11, octaves=3) - 5.0 * smooth(sp_len - 30, sp_len, s_sp)
# (approach builder) a ragged crest, not a dam: big swells and notches along it, held up over the cave
sp_top = sp_top - 1.0 + 3.2 * L.noise(34, seed=17, octaves=2) + 1.5 * L.noise(7, seed=18, octaves=2)
sp_top = np.where(np.abs(x + 28.5) < 9, np.maximum(sp_top, 12.5), sp_top)
# (approach builder: a thicker spur with steeper faces, so the cave's south mouth opens in a real rock face)
h_spur = np.minimum(sp_top, sp_top - (d_sp - 8.0 - 1.5 * L.noise(14, seed=12, octaves=2) - 2.0 * L.noise(9, seed=19, octaves=2) * (np.abs(x + 28.5) > 10)) * 4.0)

# ---- the stack: flat top at 20 m, steep ragged faces
sd_stack = 34 + L.noise(18, seed=7, octaves=3) * 3.5 - r
# (approach builder) near-vertical faces under the same rim (the rim stays where the 3.2 slope put it,
# sd 6.2): the steepness swings round the stack, so the foot flares into buttresses between gullies and
# the faces read as vertical, cracked rock, not a mound. Fine noise on the face only, for the cracks.
ang = np.arctan2(z, x)
rib = np.sin(ang * 26 + 2.5 * L.noise(25, seed=41, octaves=2)) * 0.75 + 0.45 * L.noise(6, seed=42, octaves=2)
k_face = 7.5 + 3.5 * rib
h_stack = np.minimum(20.0 + 0.8 * smooth(34, 0, r), 20.8 + (sd_stack - 6.2) * k_face + 2.0 * L.noise(9, seed=8, octaves=2))
h_stack = h_stack + 0.9 * L.noise(3, seed=43, octaves=2) * smooth(19.5, 15.0, h_stack) * smooth(0.5, 3.0, h_stack)

# ---- the cove floor: sand at BEACH under the cliff, falling to the sea west of the spur's tip
cove = BEACH - 0.02 * np.maximum(0, -40 - x) ** 1.45 + 0.15 * L.noise(6, seed=14, octaves=2)
cove_in = smooth(-150, -158, z) * smooth(-200, -194, z)     # between the spur and the cliff
h_cove = np.where(cove_in > 0, cove, -20.0) * cove_in + (-20.0) * (1 - cove_in)

# ---- the strand: tidal flats south of the spur round the stack (pools where they dip under 0)
flats = 0.55 + 0.35 * L.noise(30, seed=9, octaves=3) + 0.22 * L.noise(7, seed=10, octaves=2)
band = (smooth(150, 95, np.abs(x - 10 + 0.15 * (z + 100)) + 18 * L.noise(60, seed=15, octaves=2))
        * smooth(60, 25, z + 12 * L.noise(50, seed=16, octaves=2))
        * np.where(x < 22, smooth(-161, -153, z), 1.0))
flats = flats * band + (-7.0) * (1 - band)
# (approach builder) tide pools: shallow flat hollows down to 0.04 m, just above the sea line. The ground
# material (coast_terrain.gdshader `puddle_level`) shades ground under 0.13 m as standing water mirroring
# the sky. Kept above 0 on purpose: real pools under the Terrain's sea get wade-wall boxes round every
# cell, and hundreds of pools made `wander walk`'s navmesh bake time out (34 s for the strand alone).
pool = smooth(0.2, 0.45, L.noise(9, seed=31, octaves=3)) * smooth(0.85, 1.0, band)
flats = flats - pool * (flats - 0.04)
flats = np.where(band > 0.85, np.maximum(flats, 0.03), flats)

# ---- a rock buttress on the stack's NNE foot, east of the ramp's start: it holds the lantern grotto
d_but, _ = along([(15.5, -40.5), (9.0, -29.0)])
h_but = np.minimum(12.0 + 1.5 * L.noise(6, seed=21, octaves=2),
                   12.0 - (d_but - 8.0 - 1.0 * L.noise(5, seed=22, octaves=2)) * 3.2)

h = np.maximum.reduce([h_main, h_spur, h_stack, h_cove, flats, h_but])
h = np.maximum(h, -9.0)

# ---- the stack ramp: a bench round the stack's west face, from the causeway's end (north) to the top
th = np.degrees(np.arctan2(-x, -z))
rr_b = 43.0 - 12.0 * np.clip(th, 0, 150) / 150.0
hb = 1.5 + 18.7 * smooth(5, 150, th)
inarc = (th > -5) & (th < 155)
on = inarc & (np.abs(r - rr_b) < 3.0)
# (approach builder) the bench's outer fall is a ribbed cliff (seen from the strand), its inner side filled almost level to the stack wall (a terrace, no slot)
fall = np.where(r > rr_b, np.maximum(0, r - rr_b - 3.0 - 0.8 * rib) * (6.0 + 2.5 * rib), np.maximum(0, rr_b - r - 3.0) * 0.15)
h = np.where(on, np.maximum(h, hb), np.where(inarc, np.maximum(h, hb - fall), h))

# ---- the causeway bank: 1.5 m crest, 4 m wide, from the cave's south mouth to the stack foot
CW = [(-24, -141), (-21, -122), (-14, -104), (-6, -86), (-4, -70), (-6, -60)]
dcw = L.dist(CW)
h = np.where(dcw < 3.0, np.maximum(h, 1.5), h)
h = np.maximum(h, 1.5 - np.maximum(0, dcw - 3.0) * 0.45)

gz, gx = np.gradient(h)
grad0 = np.hypot(gx, gz)

# ---- paths
SPAWN = (-128, -232)
LX0 = -117.0
LZ0 = -186 + 4 * math.sin(LX0 / 47.0) - (TOP - 0.4 - BEACH) / 3.0 - 1.0
h = L.path(h, [SPAWN, (-125, -218), (-120, -205), (LX0, LZ0)], width=2.6, name="headland")
# the ledge stair: cut along the cliff face, descending east (CliffSteps in shore.tscn follow LEDGE)
LEDGE = []
for i in range(13):
    t = i / 12
    lx = -117 + 76 * t
    ly = TOP - 0.4 - (TOP - 0.4 - BEACH) * t
    lz = -186 + 4 * math.sin(lx / 47.0) - (ly - BEACH) / 3.0 - 1.0
    LEDGE.append((lx, lz, ly))
d_l, s_l = along([(p[0], p[1]) for p in LEDGE])
cum_l = np.concatenate([[0.0], np.cumsum([math.dist(a[:2], b[:2]) for a, b in zip(LEDGE[:-1], LEDGE[1:])])])
ly_s = np.interp(s_l, cum_l, [p[2] for p in LEDGE])
kl = 1 - smooth(1.5, 3.2, d_l)
in_ledge = (x > LEDGE[0][0] - 3) & (x < LEDGE[-1][0] + 3)
h = np.where(in_ledge, h * (1 - kl) + ly_s * kl, h)
L.paths.append(("ledge", [(p[0], p[1]) for p in LEDGE]))
L.paint_b = np.maximum(L.paint_b, np.where(in_ledge, 1 - smooth(0.6, 1.4, d_l), 0))
# the cove: from the ledge foot to the cave's north mouth
h = L.path(h, [(LEDGE[-1][0], LEDGE[-1][1]), (-36, -176), (-31, -172)], width=3, name="cove", floor=BEACH)

# the cave through the spur (RockTunnel in shore.tscn on the same points, floor CAVE_Y)
CAVE_Y = 2.4
# the trench starts out in the cove and runs past the south mouth; the RockTunnel (shore.tscn) runs
# from the north mouth (-30.5, -168.5) to the south mouth (-27.4, -152.5), its boat-store chamber just
# inside the south mouth, the floor falling to 2.0 there (above the high tide, 1.8)
TUN = [(-31, -178), (-30.5, -168.5), (-29.8, -164), (-29.0, -159.5), (-28.2, -155.5), (-27.4, -152.5), (-26, -145)]
h, k_tun = trench(h, TUN, [2.1, 2.1, 2.1, 2.05, 1.95, 1.7, 1.25], [3.0, 3.0, 3.2, 5.2, 6.0, 5.6, 4.0], wall=2.0)
# the lantern grotto at the stack's foot, NNE face, east of the ramp's start (RockTunnel `Grotto`, cap_end)
GROT = [(6.0, -49.5), (9.3, -46.3), (11.6, -43.7), (14.4, -40.6)]
h, k_grot = trench(h, GROT, [1.6] * 4, [3.2, 3.2, 3.2, 3.0], wall=2.0)

# out of the cave onto the strand and the causeway
h = L.path(h, [(-27.2, -150.5), (-26, -143), (-24, -137)], width=4.0, name="cave apron", floor=1.55)
h = L.path(h, CW, width=4, name="causeway", floor=1.5)
ramp = []
for tdeg in range(0, 151, 15):
    t = math.radians(tdeg)
    rr = 43.0 - 12.0 * tdeg / 150.0
    ramp.append((-rr * math.sin(t), -rr * math.cos(t)))
h = L.path(h, [(-6, -60), (-3, -50)] + ramp, width=3, name="stack ramp")
h = L.path(h, [ramp[-1], (-20, 10), (-14, -10), (-4, -20), (0, -24)], width=3, name="stack top")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = np.maximum(smooth(0.6, 1.0, grad), smooth(0.9, 1.6, grad0) * (h > 3))
rock = np.maximum(rock, (1 - smooth(6, 12, d_sp)) * smooth(3.0, 5.0, h) * smooth(0.25, 0.5, grad))   # the spur's faces are bare rock; turf on its crest
sand = smooth(3.5, 1.5, h) * smooth(-0.5, 0.1, h)
cover = L.cover(base=0.5, edge=0.95, edge_m=8.0) * smooth(4.0, 7.0, h) * (1 - smooth(0.4, 0.8, grad))
cover *= (1 - k_tun) * (1 - k_grot)
heather = np.clip(0.3 + 0.5 * L.noise(60, seed=13, octaves=3), 0, 1) * smooth(5, 12, h)
for nm, px, pz in [("Spawn", *SPAWN), ("Orrery", 0, 0), ("CaveN", -30, -170), ("CaveS", -27, -151),
                   ("LedgeTop", LEDGE[0][0], LEDGE[0][1]), ("LedgeFoot", LEDGE[-1][0], LEDGE[-1][1])]:
    L.mark(nm, px, pz)
print("LEDGE points (x, y, z):", ", ".join(f"({p[0]:.1f}, {L.sample(h, p[0], p[1]):.2f}, {p[1]:.1f})" for p in LEDGE))
print("causeway heights:", [round(L.sample(h, a, b), 2) for a, b in CW])
print("cave floor samples:", [round(L.sample(h, a, b), 2) for a, b in TUN])
print("grotto floor samples:", [round(L.sample(h, a, b), 2) for a, b in GROT])
L.save(h, rock=rock, worn=sand * 0.9, heather=heather, cover=np.clip(cover, 0, 1))
