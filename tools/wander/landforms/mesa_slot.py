# Mesa country: a sand plain under a long mesa wall, a slot canyon cut through the mesa, opening into a
# walled basin with a spring pool (the oasis), and a side gully climbing to the rim. Desert kit
# (docs/recipes/desert.md). Copy to places/<slug>/terrain/landform.py; worked place: places/desert-show. X east, Z south.
# What matters (desert-show, 2026-12-07):
#  - cliffs are vertical-ish walls (face ~ H/5, about 80 deg) cut into 7 m benches, over a talus apron;
#    the ground shader's c_ledges + c_strata do the rest (materials/desert/ground_desert.tres);
#  - the slot is a min() trench: floor 4-6 m wide, walls 8:1, its centre line itself wiggled (wiggle()), so
#    the walls curve and close the view and a path laid on the line stays on the floor; a narrower floor
#    (3 m) failed `walk`. Terrain `cell = 1` or the slot is two cells wide;
#  - a straight reach (REACH) aimed at a planar wall (DOOR_Z) leaves room for relics (bells across the gap,
#    faces carved in the walls, a door in the cliff); the script prints their coordinates;
#  - rock forms (assets/shared/prefabs/rock/) drop in along SLOT and round the basin: keep the floor 4 m+
#    wide so wall pieces fit inside it and the player still passes;
#  - mesa tops are not benched (terrace() is faded out near the top), or paths across them meet steps.
L = Land(size=1024, res=1.0, walk=320, water=None)
x, z = L.x, L.z


def along(points):
    """Distance to a polyline and the distance along it (m) of the nearest point."""
    best = np.full_like(x, np.inf)
    s = np.zeros_like(x)
    acc = 0.0
    for a, b in zip(points[:-1], points[1:]):
        d, t = L._seg(a, b)
        seg = math.dist(a, b)
        m = d < best
        best = np.where(m, d, best)
        s = np.where(m, acc + t * seg, s)
        acc += seg
    return best, s


def terrace(rise, step=7.0, seed=5):
    """Cut a cliff's rise (m above its foot) into benches `step` m tall: risers stay steep, treads tilt."""
    wn = rise + L.noise(30, seed=seed, octaves=2) * 1.5
    f = wn / step
    return rise + ((np.floor(f) + smooth(0.55, 1.0, f - np.floor(f))) * step - wn) * smooth(1, 4, rise)


# 1. the plain: sand falling gently south, low swells, a dry wash
floor = 1.0 - 0.012 * z + L.noise(140, seed=1) * 1.4 + L.noise(22, seed=2, octaves=2) * 0.25
WASH = [(-512, 170), (-200, 130), (-60, 95), (30, 80), (150, 110), (512, 60)]
wash = 1 - smooth(4, 14, L.dist(WASH) + L.noise(20, seed=3, octaves=2) * 3)
floor -= 0.8 * wash

# 2. mesas: the main mesa north of a ragged front, buttes out on the plain
H = 42.0
top = floor + H + L.noise(160, seed=4) * 3.0
FRONT = [(-600, -600), (600, -600), (600, 30), (260, 10), (150, 48), (60, 34), (14, 44),
         (-30, 40), (-110, 22), (-200, 52), (-320, 30), (-600, 60)]
sd = L.sdist(FRONT) + L.noise(60, seed=6, octaves=3) * 11.0     # metres inside the mesa edge
face = H / 5.0


def wall(sd, height, face, base, talus_k=0.22):
    """height above base: a talus apron outside the edge (talus_k x height tall), a steep benched face, a flat top."""
    raw = height * smooth(-face / 2, face / 2, sd)
    k = smooth(height - 4.0, height - 0.5, raw)          # no benches on the flat top (it would step)
    rise = terrace(raw) * (1 - k) + raw * k
    talus = talus_k * height * np.clip(1 - (-sd + face / 2) / (0.55 * height), 0, 1) ** 1.5
    return base + np.maximum(rise, talus)


h = np.maximum(floor, wall(sd, H, face, floor) + (top - floor - H) * smooth(0, face, sd))
for i, (bx, bz, r, bh) in enumerate([(-250, 230, 40, 58), (290, 190, 65, 46), (-420, -40, 70, 66),
                                     (330, 330, 50, 70), (-150, 420, 22, 84), (110, 330, 28, 36)]):
    bsd = r - np.hypot(x - bx, z - bz) + L.noise(30, seed=40 + i, octaves=3) * r * 0.18
    h = np.maximum(h, wall(bsd, bh, bh / 5.0, floor))

# 3. the slot: a trench through the mesa from the front to the basin, floor rising 1 m over 110 m
def wiggle(points, step=3.0, amp=2.4, seed=8, straight=(0.0, 0.0)):
    """Resample a polyline every `step` m and push it sideways by smooth 1-D noise (two sines of
    random phase, ~9 m and ~4 m): the line itself curves, so a path laid on it stays on the floor.
    Between `straight` = (s0, s1) m along it the line stays straight (ramping in over 8 m)."""
    rng = np.random.default_rng(seed)
    ph = rng.uniform(0, 6.28, 3)
    out, acc = [], 0.0
    for (ax, az), (bx, bz) in zip(points[:-1], points[1:]):
        seg = math.dist((ax, az), (bx, bz))
        nx, nz = -(bz - az) / seg, (bx - ax) / seg
        for i in range(max(1, int(seg / step))):
            t = i * step / seg
            o = amp * (0.65 * math.sin((acc + i * step) / 9.0 + ph[0]) + 0.35 * math.sin((acc + i * step) / 4.3 + ph[1]))
            sa = acc + i * step
            o *= min(1.0, sa / 12.0)   # straight at the mouth
            o *= 1.0 - float(smooth(straight[0] - 8, straight[0], sa) * smooth(straight[1] + 8, straight[1], sa))
            out.append((ax + (bx - ax) * t + nx * o, az + (bz - az) * t + nz * o))
        acc += seg
    out.append(points[-1])
    return out


# the last 44 m is a straight reach (s 98-142), floor 6 m wide, walls planar, aimed across the pool at the
# basin's straight north wall (DOOR_Z): room for things hung across the gap or carved into the walls (relics
# kit), and the view down it ends on whatever stands in that wall. Wiggles before it close the view.
SLOT_BASE = [(4, 70), (2, 44), (-6, 20), (4, -6), (-1, -24), (1, -68), (1.4, -84)]
REACH = (100.0, 150.0)
SLOT = wiggle(SLOT_BASE, straight=REACH)
u = L.side(SLOT)                                                             # the walls curve with the line
_, s = along(SLOT)
bed = np.interp(s, [0, 40, 140, 165], [0.6, 1.6, 2.5, 2.6]) + L.noise(9, seed=9, octaves=2) * 0.12
hw = 2.5 + 0.6 * L.noise(26, seed=10, octaves=2)                              # floor half width 2-3 (4-6 m)
inreach = smooth(REACH[0] - 10, REACH[0], s) * smooth(REACH[1] + 10, REACH[1], s)
hw = hw + (3.0 - hw) * inreach                                                  # 6 m in the reach
gap = np.maximum(np.abs(u) - hw, 0)
slot = bed + gap * 8.0 + smooth(0, 1.2, gap) * 0.4 + L.noise(6, seed=11, octaves=2) * 0.8 * smooth(1, 3, gap) * (1 - 0.7 * inreach)
inslot = (s > 1) & (s < 170)
h = np.where(inslot, np.minimum(h, slot), h)

# 4. the basin: a walled amphitheatre round the pool, floor dished toward it. Its north wall, facing the
# slot exit across the pool, is cut straight (DOOR_Z) with no talus: a planar cliff ~50 m wide with level
# sand at its foot, for something built into the cliff (a door, a facade; relics kit)
BC, BR = (6, -112), (62, 50)
DOOR_Z = -155.0
br = np.hypot((x - BC[0]) / BR[0], (z - BC[1]) / BR[1]) + L.noise(26, seed=12, octaves=3) * 0.08
bsd = np.maximum((br - 1.0) * 56.0, DOOR_Z - z)                                # metres beyond the basin edge
doorwall = smooth(DOOR_Z + 14, DOOR_Z + 4, z) * (1 - smooth(22, 34, np.abs(x - BC[0])))
bfloor = 2.55 + 1.2 * smooth(0.35, 1.0, br) * (1 - doorwall) + L.noise(18, seed=13, octaves=2) * 0.12
basin = wall(bsd, H + 2, face, bfloor, talus_k=0.12 * (1 - doorwall))
h = np.minimum(h, np.where(bsd < 30, basin, 1e4))

# 5. the gully: from the basin's east side up to the mesa top (the overlook), ~28 % at worst
GULLY = [(48, -120), (92, -146), (138, -138), (152, -100), (150, -80)]
gd, gs = along(GULLY)
glen = sum(math.dist(a, b) for a, b in zip(GULLY[:-1], GULLY[1:]))
gtop = L.sample(top, *GULLY[-1])
gbed = np.interp(gs, [0, 12, glen - 8, glen], [3.4, 4.0, gtop - 0.6, gtop])
gu = gd + L.noise(12, seed=14, octaves=2) * 1.2
gully = gbed + np.maximum(gu - 3.0, 0) * 3.0
h = np.minimum(h, np.where(gs < glen + 5, gully, 1e4))

# 6. the pool and the paths (paths after the shaping, the lake after the paths)
h = L.path(h, [(0, 150), (-6, 118), (2, 88), (3, 66), (3.6, 62)], width=3, name="approach")
h = L.path(h, SLOT[3:-6], width=1.6, falloff=0.6, smooth_m=10, paint=0, name="slot")   # sand floor: no worn track
h = L.path(h, [(1, -70), (-6, -86), (-26, -100), (-28, -126), (-12, -144), (4, -147), (24, -142), (40, -128),
               (48, -120)], width=2.4, falloff=2.5, smooth_m=12, paint=0, name="pool loop")
h = L.path(h, GULLY, width=2.4, falloff=1.5, smooth_m=16, name="gully")
h = L.path(h, [(150, -80), (128, -64), (100, -70), (80, -86), (73, -91)], width=2, smooth_m=20, name="rim")
h = L.lake(h, (3, -114), (17, 11), level=2.4, name="pool")

# 7. paint: rock on faces, scree on the talus, cracked earth in the wash and pans, oasis tint near water
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.9, 1.6, grad)
talus = np.clip(L.blur(rock, 6) * 1.8 - rock, 0, 1) * smooth(0.12, 0.5, grad)
scree = talus * smooth(-0.3, 0.4, L.noise(7, seed=15, octaves=2))
rock = np.maximum(rock, scree * 0.85)
flat = 1 - smooth(0.05, 0.18, grad)
pans = smooth(0.62, 0.85, L.noise(40, seed=16, octaves=3)) * flat * smooth(50, 80, z) * 0.8   # dry pans on the plain
worn = np.maximum(wash * flat * 0.75, pans)
pr = np.hypot((x - 3) / 17, (z + 114) / 11)
oasis = (1 - smooth(1.2, 2.6, pr + L.noise(10, seed=17, octaves=2) * 0.3)) * (1 - rock)   # green-brown damp ground
# Terrain grass is one card set with one tint: keep it to the oasis (green); desert scrub is NatureScatter
cover = (1 - smooth(1.3, 2.0, pr + L.noise(6, seed=19, octaves=2) * 0.25)) * (0.6 + 0.4 * smooth(0.2, 0.7, L.noise(8, seed=18, octaves=2))) * (1 - smooth(0.35, 0.7, grad))   # a carpet near the water, none beyond: sparse cards read as stickers
cover *= 1 - L.wet

for nm, px, pz in [("Spawn", 0, 150), ("mouth", 2, 50), ("slot exit", 0, -66), ("pool", 3, -114), ("door wall", 4, -153),
                   ("overlook", 72, -92)]:
    L.mark(nm, px, pz)
L.save(h, rock=rock, worn=worn, heather=oasis, cover=np.clip(cover, 0, 1))
# coordinates for the pieces that stand in the land (relics, events): the reach and the door wall
r0 = min(SLOT, key=lambda p: abs(L.sample(s, *p) - REACH[0]))
r1 = min(SLOT, key=lambda p: abs(L.sample(s, *p) - 142.0))   # where the reach meets the basin
print(f"reach: ({r0[0]:.1f}, {r0[1]:.1f}) -> ({r1[0]:.1f}, {r1[1]:.1f}), floor {L.sample(h, *r0):.1f} -> {L.sample(h, *r1):.1f} m, "
      f"6 m wide, walls {L.sample(h, r0[0] + 9, r0[1]):.0f} m")
print(f"door wall: z = {DOOR_Z:.0f} (face foot about z = {DOOR_Z + face / 2:.0f}), x {BC[0] - 24:.0f}..{BC[0] + 24:.0f}, "
      f"sand at its foot {L.sample(h, BC[0], DOOR_Z + face / 2 + 3):.1f} m, top {L.sample(h, BC[0], DOOR_Z - 8):.0f} m")
