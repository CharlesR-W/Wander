# Events showroom (the events kit): the land only; the event props live in extras.tscn.
# `wander landform events-show`. X east, Z south (north = -Z), metres.
# South to north: a meadow (spawn) down to the Mere, a long narrow lake with a deep crossing at x = 0
# (stepping stones go there); the Hill (summit 40 m) climbed by a switchback with a bench for a bell;
# down its north face to the Pool, a shallow flat pool with a drowned causeway along x = 0; a door
# apron at its north shore, and a notch cut through the Scarp (12 m) up to the plateau beyond.
L = Land(size=768, res=1.0, walk=320, water=None)
x, z = L.x, L.z


def ellipse(cx, cz, rx, rz, n=96):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return [(cx + rx * np.cos(t), cz + rz * np.sin(t)) for t in a]


def smax(a, b, k):
    return 0.5 * (a + b + np.sqrt((a - b) ** 2 + k * k))


MERE_C, MERE_R, MERE_LVL = (0.0, 50.0), (36.0, 9.0), 10.0
POOL_C, POOL_R, POOL_LVL = (0.0, -88.0), (26.0, 16.0), 22.0
SUMMIT = (0.0, -40.0)
FOOT = -110.5        # scarp foot (and the door) at x = 0
APRON = 22.6

# ---- base: the meadow at ~12 in the south, rising behind the hill to a high hollow ~23.4 round the pool
h = 12.0 + 11.4 * smooth(8, -64, z)
h += L.noise(120, seed=1) * 0.7 + L.noise(30, seed=2, octaves=3) * 0.25
h += 16 * smooth(150, 330, z) * (1 + 0.3 * L.noise(140, seed=3))                    # far rims south
h += 13 * smooth(130, 320, np.abs(x)) * (1 + 0.3 * L.noise(150, seed=4))            # east, west
# low rolling ground beyond the route, so the far views aren't one flat plain (not on the plateau's notch corridor)
far = smooth(95, 190, np.hypot(x, z)) * (1 - (1 - smooth(40, 80, np.abs(x))) * smooth(-90, -120, z))
h += 7.0 * L.noise(90, seed=31, octaves=3) * far

# ---- the Hill: summit 40 at (0, -40), a domed top ~14 m across, a long south face, a steeper north face.
# Each face's profile is derived from its path, so the path climbs at an even grade (~30 %) on ground
# that already has about its height (the bench below then trims it exact, cutting little).
AX_S, AX_N = 1.6, 3.0                                         # contours stretched east-west (the north face most)
S_PATH = [(0, 39), (-6, 22), (-20, 4), (-26, -10), (-14, -26), (-4, -36), (0, -40)]
N_PATH = [(0, -40), (-3, -46), (12, -54.5), (-4, -63), (6, -68.5), (0, -72)]   # legs ~60 deg off the fall line
BX, BZ = -29.5, -10.0                                         # the bell bench: 8 x 8, its east edge on the path


def rmetric(px, pz, AX=AX_S):
    return np.sqrt(((np.asarray(px) - SUMMIT[0]) / AX) ** 2 + (np.asarray(pz) - SUMMIT[1]) ** 2)


def dense(pts, step=0.5):
    out = []
    for a, b in zip(pts[:-1], pts[1:]):
        n = max(1, int(math.dist(a, b) / step))
        out += [(a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n) for i in range(n)]
    out.append(pts[-1])
    px, pz = np.array([p[0] for p in out]), np.array([p[1] for p in out])
    return px, pz, np.concatenate([[0.0], np.cumsum(np.hypot(np.diff(px), np.diff(pz)))])


def target(pts, h0, h1):
    """Path heights rising evenly from h0 to h1, easing to a third of the grade on the bench and the top."""
    px, pz, s = dense(pts)
    w = np.ones_like(s)
    w[(np.abs(px - BX) < 4.5) & (np.abs(pz - BZ) < 4.5)] = 0.3
    w[rmetric(px, pz) < 6.5] = 0.3
    c = np.concatenate([[0.0], np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(s))])
    return px, pz, s, h0 + (h1 - h0) * c / c[-1]


def bench(h, pts, s_d, t_d, width=2.6, falloff=3.0):
    """Cut and fill a walkable bench along pts to the heights t_d (at path distances s_d)."""
    best = np.full_like(h, np.inf)
    tg = np.zeros_like(h)
    s0 = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        d, t = L._seg(a, b)
        sl = s0 + t * math.dist(a, b)
        m = d < best
        best = np.where(m, d, best)
        tg = np.where(m, np.interp(sl, s_d, t_d), tg)
        s0 += math.dist(a, b)
    k = 1.0 - smooth(width / 2, width / 2 + falloff, best)
    return h * (1 - k) + tg * k


S_TGT = target(S_PATH, 10.7, 40.0)
N_TGT = target(N_PATH, 40.0, 22.1)


def face(tgt, r_out, h_out, ax):
    px, pz, s, t = tgt
    r = rmetric(px, pz, ax)
    o = np.argsort(r)
    rr, hh = np.maximum.accumulate(r[o]), t[o]
    return np.concatenate([rr, r_out]), np.concatenate([hh, h_out])


rS, hS = face(S_TGT, [rmetric(0, 39) + 14, rmetric(0, 39) + 40], [8.5, 4.0], AX_S)
rN, hN = face(N_TGT, [rmetric(0, -72) + 8, rmetric(0, -72) + 30], [19.5, 14.0], AX_N)
dz = z - SUMMIT[1]
wN = smooth(0.2, -0.4, dz / np.maximum(np.hypot(x - SUMMIT[0], dz), 1.0))
H = np.interp(rmetric(x, z, AX_S), rS, hS) * (1 - wN) + np.interp(rmetric(x, z, AX_N), rN, hN) * wN
H += 0.5 * L.noise(25, seed=5, octaves=2) * smooth(4, 14, L.dist(S_PATH)) * smooth(4, 14, L.dist(N_PATH))
h = smax(h, H, 2.0)

# ---- the Scarp: ~12 m, foot near z -110, plateau ~34.5 behind (north)
SC = [(-400, -112), (-160, -119), (-90, -108), (-40, -114), (0, -114.8), (40, -116), (95, -107), (170, -114), (400, -110)]
h = L.scarp(h, SC, height=11.8, face=6.5, side=1, wander=6.0, scree=0.12, crest=0.5, seed=7)
# the scarp's height varies along it (9-15 m) away from the notch, so its top isn't one ruled line
h += 3.5 * L.noise(55, seed=21, octaves=3) * smooth(-2, 6, L.side(SC)) * smooth(16, 40, np.abs(x))
h += 32 * smooth(-200, -340, z) * (1 + 0.4 * L.noise(160, seed=8))                  # far hills north
# a buttress round the notch: the face stands sheer at the door line, a crag rising either side
but = smooth(FOOT + 0.3, FOOT - 1.2, z) * (1 - smooth(9, 18, np.abs(x)))
h = np.maximum(h, (34.6 + 0.4 * L.noise(8, seed=9, octaves=2)) * but)
crag = 3.5 * np.exp(-(x ** 2) / (2 * 13.0 ** 2) - ((z + 124) ** 2) / (2 * 11.0 ** 2)) * smooth(FOOT, FOOT - 3, z)
h += crag

# ---- shallow hollows: the ground runs down to each water's edge
d_mere = -L.sdist(ellipse(*MERE_C, *MERE_R))          # m outside the mere's outline
h = 10.45 + (h - 10.45) * smooth(0, 5 + 13 * smooth(42, 56, z), d_mere)
d_pool = -L.sdist(ellipse(*POOL_C, *POOL_R))
h = 22.55 + (h - 22.55) * smooth(-2, 12, d_pool) ** 0.8

# ---- the door apron (8 x 6 at 22.6, between the pool's north shore and the door)
ap = (1 - smooth(4.0, 6.5, np.abs(x))) * (1 - smooth(3.0, 5.0, np.abs(z + 107)))
h = h + (APRON - h) * ap

# ---- the bell bench beside the switchback at (-26, -10): flat 8 x 8 at the path's height there
hb = float(S_TGT[3][np.argmin(np.hypot(S_TGT[0] + 26, S_TGT[1] + 10))])
bm = 1 - smooth(4.0, 6.5, np.maximum(np.abs(x - BX), np.abs(z - BZ)))
h = h + (hb - h) * bm

# ---- paths: the two hill paths benched to their even profiles, then laid (painted, grades reported)
h = bench(h, S_PATH, S_TGT[2], S_TGT[3])
h = bench(h, N_PATH, N_TGT[2], N_TGT[3])
h = L.path(h, [(0, 104), (0, 95), (0, 78), (0, 61)], width=2.4, falloff=3, name="meadow")
h = L.path(h, S_PATH, width=2.4, falloff=2, smooth_m=6, name="switchback")
h = L.path(h, N_PATH, width=2.4, falloff=2, smooth_m=6, name="north face")
# the notch path: painted only (the notch below sets the floor), so its cut can't blunt the walls
_ = L.path(h, [(0, -104), (0, -112), (0, -140), (0, -150)], width=2.4, falloff=3, name="notch")

# ---- water: the Mere (deep crossing at x = 0) and the Pool (shallow, flat-bottomed)
h = L.lake(h, MERE_C, MERE_R, level=MERE_LVL, bottom=7.6, shelf=16.0, name="mere")
h = L.lake(h, POOL_C, POOL_R, level=POOL_LVL, bottom=19.6, name="pool")
# the pool's flat bottom (2.4 m down): gentle relief; drained to 20.75 about 1 m of water stays round the causeway
rp = np.sqrt(((x - POOL_C[0]) / POOL_R[0]) ** 2 + ((z - POOL_C[1]) / POOL_R[1]) ** 2)
rel = 0.16 * L.noise(9, seed=11, octaves=3) + 0.07 * L.noise(3, seed=12, octaves=2) + 0.12
h = h + rel * (1 - smooth(19.6, 20.3, h)) * (1 - smooth(0.9, 1.0, rp))
# the drowned causeway along x = 0: 4 m top at 21.0, steep sides down to the bed over ~1.7 m
cw = 21.0 + 0.04 * L.noise(2, seed=13, octaves=2) - 0.8 * np.maximum(np.abs(x) - 2.3, 0)
cw = np.where((z < -66) & (z > -110) & (np.abs(x) < 6), cw, -1e9)
h = np.maximum(h, cw)

# ---- the notch: a 4 m floor, flat to just inside the door, then climbing to the plateau; near-sheer walls
F = np.where(z > FOOT - 1.5, APRON, APRON + 0.34 * (FOOT - 1.5 - z))
wall = F + np.maximum(np.abs(x) - 2.0, 0) * 7.0
h = np.where(z < FOOT + 1.5, np.minimum(h, wall), h)
notch_floor = (1 - smooth(1.6, 2.4, np.abs(x))) * smooth(FOOT + 2, FOOT, z) * (h < F + 0.3)
L.paint_c *= 1 - notch_floor                                  # the floor is a path, not the scarp's rock

# ---- paint
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
hill_paths = np.minimum(L.dist(S_PATH), L.dist(N_PATH))
rock = (1 - notch_floor) * smooth(0.75, 1.2, grad) * smooth(3.0, 8.0, hill_paths) + smooth(1.5, 2.2, grad) * (1 - smooth(3.0, 8.0, hill_paths))
# (the switchback's cut banks stay earth and grass, not grey scars)
worn = 0.9 * (1 - smooth(0.95, 1.0, rp))                     # the pool bed: mud, not grass
rm = np.sqrt(((x - MERE_C[0]) / MERE_R[0]) ** 2 + ((z - MERE_C[1]) / MERE_R[1]) ** 2)
worn = np.maximum(worn, 0.5 * (1 - smooth(0.9, 1.08, rm)))   # the mere's stony shallows
cover = L.cover(base=0.5, edge=1.0, edge_m=6.0) * (1 - smooth(0.45, 0.85, grad))
for nm, mx, mz in [("Spawn", 0, 95), ("S shore", 0, 61), ("N shore", 0, 39), ("bench", -26, -10), ("summit", 0, -40),
                   ("pool S", 0, -72), ("door", 0, -110), ("notch", 0, -140), ("plateau", 0, -150)]:
    L.mark(nm, mx, mz)

# report: heights and depths the events need
P = lambda px, pz: L.sample(h, px, pz)
print("heights: " + ", ".join(f"({px:g},{pz:g}) {P(px, pz):.2f}" for px, pz in
      [(0, 61), (0, 59), (0, 57), (0, 50), (0, 43), (0, 41), (0, 39), (-26, -10), (-29.5, -10), (0, -40), (0, -46), (0, -72),
       (0, -88), (2, -88), (3, -88), (4, -88), (8, -88), (0, -104), (0, -107), (0, -110), (0, -112), (0, -125), (0, -140), (0, -150), (3, -112), (4, -112), (6, -125)]))
deep = [pz for pz in np.arange(64, 36, -0.5) if MERE_LVL - P(0, pz) >= 1.6]
print(f"mere at x=0: >=1.6 m deep from z {max(deep):.1f} to {min(deep):.1f} ({max(deep) - min(deep):.1f} m)")
inb = rp < 0.85
bed = h[inb & (np.abs(x) > 4)]
print(f"pool bed: {bed.min():.2f}..{bed.max():.2f}, under water when drained to 20.75: {(bed < 20.75).mean() * 100:.0f}%")
for nm, a in [("summit N edge -> pool centre", (0, -46, 1.62)), ("summit N edge -> door", (0, -46, 1.62)),
              ("summit centre -> door", (0, -40, 1.62))]:
    tgt = (0, -88, 21.0) if "pool" in nm else (0, -110, 25.0)
    print(f"sees {nm}: {L.sees(h, a, tgt)}")
L.save(h, rock=rock, worn=worn, cover=np.clip(cover, 0, 1))
