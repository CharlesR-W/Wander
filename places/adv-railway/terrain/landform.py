# adv-railway: a narrow-gauge line from a builders' camp in a high valley, round a cliff shelf above a
# still lake, through a spur and over a ravine, past the quarry where the door's stone was cut, down to
# the shore and out across the water on a low causeway, through a colossal free-standing doorway to a
# last halt on an islet. The lake is the Terrain sea at y 40. X east, Z south; mountains to the north and
# west, the lake to the south and east, far shores beyond the walkable square.
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "core/kit/rail"))
import railbed

LAKE = 40.0
L = Land(size=1536, res=1.0, walk=700, water=LAKE)
x, z = L.x, L.z


def along(poly):
    """(distance to the polyline, distance along it to the nearest point) per pixel."""
    best = np.full_like(x, np.inf)
    s_out = np.zeros_like(x)
    s0 = 0.0
    for a, b in zip(poly[:-1], poly[1:]):
        d, t = L._seg(a, b)
        seg = math.dist(a, b)
        m = d < best
        best = np.where(m, d, best)
        s_out = np.where(m, s0 + t * seg, s_out)
        s0 += seg
    return best, s_out


# ---- the north shore of the lake (land on the left = north of a line travelling east)
shore = [(-800, -20), (-320, -40), (-190, -62), (-115, -84), (-62, -98), (-10, -104), (25, -98), (48, -72),
         (70, -96), (98, -122), (124, -134), (150, -120), (190, -98), (222, -58), (236, -16), (268, 4), (330, 14), (400, -8), (470, 22), (560, -2), (650, 28),
         (800, 0)]
def side_closed(poly, far_side):
    """Signed distance to the shore, + on the land side: the sign from an even-odd test against the shore
    closed round `far_side` (L.side takes the sign from the nearest segment, which flips in a wedge off
    every sharp bend: a knife-edge fin stood in the lake off the spur)."""
    dist = L.dist(poly)
    ring = list(poly) + list(far_side)
    inside = np.zeros_like(x, dtype=bool)
    for (x1, z1), (x2, z2) in zip(ring, ring[1:] + ring[:1]):
        if z1 == z2:
            continue
        crosses = (z > min(z1, z2)) & (z <= max(z1, z2))
        xc = x1 + (z - z1) * (x2 - x1) / (z2 - z1)
        inside ^= crosses & (x < xc)
    return np.where(inside, dist, -dist)


d = side_closed(shore, [(800, -900), (-800, -900)]) + L.noise(50, seed=3, octaves=3) * 4
land = (39.4 + 20.5 * smooth(-1.5, 20, d) + 0.34 * np.clip(d - 20, 0, 600) + 70 * smooth(160, 520, d)
        + L.noise(70, seed=5, octaves=4) * 7 * smooth(10, 80, d) + L.noise(160, seed=9, octaves=3) * 25 * smooth(60, 300, d))
bed = LAKE - 0.6 - np.minimum(9, 0.16 * np.clip(-d, 0, None))
wet = smooth(2, -12, d)                                     # 1 out in the lake
h = land * (1 - wet) + np.minimum(land, bed) * wet

# ---- far shores: the lake is a basin ~400 m round the doorway, mountains beyond that rise well inside the
# map on the south, east and west (beyond the map the edge height carries on: a low edge read as a cut hill)
r = np.hypot(x - 230, (z - 250) * np.where(z > 250, 0.9, 0.55))   # reaching far north: the line's shore stays open
# a ring of ridges: rising from the shore, cresting 200-330 m up about 200 m back, falling away again before
# the map edge (beyond it the edge height carries on outward: a plateau there read as a pale wedge in the sky)
env = smooth(360, 560, r) * (1 - smooth(640, 860, r))
edge = np.minimum(768 - np.abs(x), 768 - np.abs(z))
crest = 210 + 120 * L.noise(150, seed=23, octaves=3) + 40 * L.noise(45, seed=24, octaves=3)
far = 38 + np.clip(crest, 90, None) * env * smooth(0, 140, edge) + L.noise(60, seed=21, octaves=4) * 10 * smooth(360, 440, r) * smooth(0, 140, edge)
h = np.maximum(h, np.where(r > 360, far, -1e9))

# ---- the high valley: the camp on its floor, opening south-east straight at the doorway
valley = [(-760, -560), (-430, -360), (-262, -248), (-176, -176), (-118, -118), (-80, -84)]
dv, sv = along(valley)
dv = dv + L.noise(90, seed=41, octaves=3) * 18 * smooth(40, 120, dv)
V0 = math.dist((-760, -560), (-430, -360))
floor = np.interp(sv - V0, [-V0, 0, 200, 300, 345, 410, 460], [150, 76, 66.6, 63.0, 55.0, 43.0, 39.0])
walls = (floor + 0.75 * np.clip(dv - 30, 0, None) + 0.006 * np.clip(dv - 30, 0, None) ** 2 + 3 * smooth(22, 32, dv)
         + L.noise(30, seed=7, octaves=3) * 2 * smooth(30, 60, dv))
h = np.minimum(h, walls)
h = np.where(dv < 30, h + L.noise(18, seed=8, octaves=2) * 0.6, h)

# ---- the spur the line tunnels through (x ~ 45), running south as a promontory
spur = 26 * np.exp(-((x - 44 - 0.15 * (z + 130)) / 46.0) ** 2) * smooth(-60, -135, z) * smooth(-320, -200, z)
h = h + spur

# the quarry hill (north of Quarry Halt), before the ravine cuts its west flank
qhill = 50 * np.exp(-(((x - 192) / 95.0) ** 2 + ((z + 215) / 70.0) ** 2))
h = h + qhill

# ---- the ravine the tall viaduct crosses (x ~ 122), falling to a bay of the lake
rav = [(60, -800), (100, -420), (112, -300), (118, -200), (124, -150), (126, -112)]
dr, sr = along(rav)
dr = dr + L.noise(70, seed=43, octaves=3) * 12 * smooth(20, 60, dr)
R0 = math.dist((60, -800), (100, -420))
rfloor = np.interp(sr - R0, [-R0, 0, 120, 215, 262, 320], [220, 120, 84, 50, 40.6, 37])
rw = 9 + 15 * smooth(140, 230, sr - R0)                     # the floor widens toward the viaduct
h = np.minimum(h, rfloor + 1.3 * np.clip(dr - rw, 0, None) + 0.01 * np.clip(dr - rw, 0, None) ** 2 + 2 * smooth(rw - 5, rw, dr))

# ---- the quarry hill (north of Quarry Halt) and its pit: a level floor with sheer cut faces
QF = 49.5                                                    # quarry floor
qx0, qx1, qz0, qz1 = 158.0, 224.0, -182.0, -130.0
ox = np.maximum(np.maximum(qx0 - x, x - qx1), 0)
oz = np.maximum(qz0 - z, 0)
inside = (x > qx0) & (x < qx1) & (z > qz0) & (z < qz1 + 20)
qcut = QF + 1.5 * np.hypot(ox, oz)                           # benched: CSG faces (extras.tscn) stand on this
h = np.where((z < qz1 + 20) & (h > qcut), qcut, h)

# ---- the islet beyond the door, and a gravel spit by the causeway's start (the flock feeds there)
isl = np.hypot(x - 247, (z - 322) / 1.25)
h = np.maximum(h, 43.4 - 0.18 * isl ** 1.25 + L.noise(8, seed=30, octaves=2) * 0.3 * smooth(16, 6, isl))
spit = np.hypot((x - 262) / 1.6, z - 6)
h = np.maximum(h, 40.6 - 0.05 * spit ** 1.4)

# ---- the railway
line = railbed.Line(L, [(-285, -262), (-262, -250), (-225, -229), (-186, -207), (-146, -186), (-110, -168),
                        (-74, -150), (-36, -136), (4, -133), (44, -136), (82, -140), (120, -143), (152, -140),
                        (188, -126), (214, -98), (229, -58), (240, -18), (246, 40), (246, 120), (246, 175),
                        (246, 232), (246, 290), (246, 336)],
                    heights=[68.6, 67.7, 66.3, 64.8, 63.2, 61.8, 60.4, 58.9, 57.4, 55.9, 54.4, 53.0, 51.8,
                             50.4, 48.9, 47.3, 45.8, 43.4, 42.5, 42.5, 42.5, 42.5, 42.7], name="main")
line.halt("Camp Halt", (-262, -250), side=-1)
line.halt("Overlook Halt", (-58, -144), side=-1)
line.tunnel("spur", (8, -133), (80, -140))
# the ravine viaduct spans exactly where the ground is under the formation (no hill over its ends)
_y = line._profile(h)
_g = np.array([L.sample(h, a, b) for a, b in zip(line.x, line.z)])
_low = np.nonzero(_g < _y - 0.8)[0]
_low = _low[(line.s[_low] > 400) & (line.s[_low] < 480)]
_end = _low[np.nonzero(np.diff(_low) > 1)[0][0]] if np.any(np.diff(_low) > 1) else _low[-1]   # the first run only
line.viaduct("ravine", float(line.s[_low[0]]) + 1.0, float(line.s[_end]) - 1.0)
line.halt("Quarry Halt", (192, -122), side=1)
line.marker("shore", (240, -10))
line.viaduct("causeway", (245, 6), (246, 300), span=5.5, parapet=0.35)
line.marker("causeway", (246, 30))
line.halt("Lake Halt", (246, 172), side=1, length=10, piers=True)
line.marker("lintel", (246, 232))
line.halt("Far Halt", (246, 318), side=-1)
h = line.cut(h)

# ---- a footpath from Overlook Halt out to the cliff-top lookout: the knob between the line and the lake
# is levelled to the cess so the walk out from the platform's foot is flat
_kd = L.dist([(-48.5, -134.6), (-45, -127), (-43, -118)])
# the kit's ramps are built level with the halt, so on a 3.7 % grade the downhill (east) ramp ends ~0.5 m over
# the cess: the ground beside its last metres is raised to meet it, and the path to the lookout runs at that
# level, kept clear of the ballast
_near = [(float(a), float(b)) for a, b, ss in zip(line.x, line.z, line.s) if 220 < ss < 310][::4]
_clear = smooth(3.2, 4.4, L.dist(_near))
LK = 59.45
_w = (1 - smooth(4, 12, _kd)) * _clear
h = h * (1 - _w) + LK * _w
h = L.path(h, [(-48.5, -134.6), (-45, -127), (-43, -118)], width=2.2, falloff=2.5, floor=LK, name="overlook path", paint=1.2)
L.mark("Lookout", -42, -114)
L.mark("Door", 246, 232)

# sightlines (printed): from the camp and the lookout to the doorway's middle (y ~ 56)
for nm, a in (("camp", (-258, -256, 69.3)), ("lookout", (-42, -114, 60.5)), ("quarry", (196, -112, 51.5))):
    print(f"sightline {nm} -> door: {'clear' if L.sees(h, a, (246, 232, 58)) else 'BLOCKED'}")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.85, 1.3, grad)
outcrop = smooth(0.55, 0.8, L.noise(14, seed=12, octaves=3)) * smooth(0.45, 0.9, grad)
rock = np.maximum(rock, outcrop)
rock = np.maximum(rock, smooth(150, 230, h) * smooth(0.2, 0.45, grad))
qfloor = ((x > qx0 - 2) & (x < qx1 + 2) & (z > qz0 - 2) & (z < qz1 + 6) & (np.abs(h - QF) < 0.6)).astype(np.float32)
shorez = 1 - smooth(LAKE + 0.3, LAKE + 1.6, h)
cover = L.cover(base=0.45, edge=1.0, edge_m=4.0) * (1 - smooth(0.75, 1.1, grad)) * (1 - shorez) * line.bare * (1 - qfloor)
heather = np.clip(0.35 + 0.9 * L.noise(45, seed=13, octaves=4) + 0.35 * L.noise(9, seed=15, octaves=2), 0, 1)
line.save(h)
L.save(h, rock=np.maximum(rock, qfloor * 0.0), worn=np.maximum(shorez * 0.85, qfloor * 0.9), heather=heather,
       cover=np.clip(cover, 0, 1))
