# adv-glacier: the glacier kit's valley (tools/wander/landforms/glacier.py) made into a journey.
# A long outwash plain to start on; the west lateral moraine climbing to a refuge hut on its shoulder and
# the diggers' camp where the path steps onto the ice; the marked line north up the tongue into a rock
# gate, over a crevasse that runs gate to gate in front of the ice step; the ice step 41 m high with the
# ship in it (the cave props/glacier_cave.tscn owns everything inside REGION: cliff, crevasse, mouth,
# passage, the hall against the hull). X east, Z south; the glacier flows south (+Z).
L = Land(size=1536, res=1.0, walk=600, water=None)
x, z = L.x, L.z

# ---- the glacier: centre line (listed against the flow, north to south), width and surface
AXIS = [(44, -800), (38, -240), (34, -62), (30, 40), (27, 130), (26, 190)]
ax_x = np.interp(z, [p[1] for p in AXIS], [p[0] for p in AXIS])
d = x - ax_x                                                   # across the flow (m, + east)
da = np.abs(d)
HW_Z = [-800, -300, -160, -135, -24, 4, 40, 110, 130]
HW_W = [140, 95, 60, 35, 35, 48, 54, 52, 52]                   # narrow (35) through the gate, to z -24
hw = np.interp(z, HW_Z, HW_W)
tip = np.clip((z - 130) / 46.0, 0, 1)                         # the snout: a rounded tongue ending at z 176
hw_ice = hw * np.sqrt(np.clip(1 - tip * tip, 0, 1))
FACE_Z = -62.0                                                 # the ice step (the cave face)
wig = 2.0 * L.noise(14, seed=41, octaves=2)
G_low = np.interp(z, [-62, -46, -24, 0, 60, 120, 150, 168, 176, 190], [40.6, 39.6, 37.0, 31, 22, 13, 9, 6, 0.5, -1.5])
G_up = np.interp(z, [-800, -400, -240, -120, -62], [235, 150, 110, 87, 82])      # a 41 m ice step
step = smooth(FACE_Z - 1.5, FACE_Z + 1.5, z + wig)            # 0 behind (north of) the face, 1 in front
Gc = G_up * (1 - step) + G_low * step                          # centre height
bulge = np.interp(z, [-300, -62, 0, 176], [1.0, 1.5, 3.0, 2.0])
dn = d / np.maximum(hw_ice, 1.0)
G = Gc + bulge * np.clip(1 - dn * dn, -2, 1) + 0.5 * L.noise(60, seed=7, octaves=2)
# signed distance to the ice edge (+ inside), from the outline polygon
zs = np.concatenate([np.linspace(-800, 130, 60), 130 + 46 * np.sin(np.linspace(0, np.pi / 2, 10)[1:])])
hz = np.interp(zs, HW_Z, HW_W)
hz = hz * np.sqrt(np.clip(1 - np.clip((zs - 130) / 46.0, 0, 1) ** 2, 0, 1))
axz = np.interp(zs, [p[1] for p in AXIS], [p[0] for p in AXIS])
poly = [(a - b, c) for a, b, c in zip(axz, hz, zs)] + [(a + b, c) for a, b, c in zip(axz[::-1], hz[::-1], zs[::-1])]
e = L.sdist(poly) + 2.5 * L.noise(30, seed=23, octaves=2)    # a ragged edge

GATE_E = smooth(-150, -135, z) * (1 - smooth(-26, -18, z)) * (1 - smooth(hw + 30, hw + 90, np.abs(x - ax_x)))
# ---- the ground beside it: moraines, valley walls, the rock gate at the step, the hut's shoulder
F_out = np.interp(z, [150, 176, 240, 400, 800], [5, 1.5, 0, -3, -10])     # outwash plain below the snout
# away from the ice the land does not know about the ice step: ease it over ~200 m (else a 41 m scarp runs
# straight across both valley walls at FACE_Z)
Gc_far = G_up * (1 - smooth(FACE_Z - 140, FACE_Z + 70, z)) + G_low * smooth(FACE_Z - 140, FACE_Z + 70, z)
far_w = smooth(hw + 12, hw + 70, da) * (1 - GATE_E)
Gc_land = Gc * (1 - far_w) + np.minimum(Gc_far, Gc + 60) * far_w
base = np.where(z > 150, np.maximum(Gc_land, F_out), Gc_land)
hw_v = np.maximum(hw, 52 * (z > 130))                          # the valley keeps its width past the snout
Hm = np.interp(z, [-160, -62, -30, 0, 20, 50, 120, 165, 200], [2, 3, 5, 5, 7, 10, 10, 6, 0])   # moraine crest above the ice
moraine = Hm * (smooth(hw_v, hw_v + 12, da) - 0.7 * smooth(hw_v + 14, hw_v + 32, da))
moraine += 0.8 * L.noise(9, seed=12, octaves=2) * smooth(hw_v - 2, hw_v + 4, da)   # hummocky till
wall = 135 * np.tanh(np.maximum(da - hw_v - 36, 0) / 160) * (1 + 0.25 * L.noise(90, seed=6, octaves=3))
wall += 35 * smooth(250, 520, da) * L.noise(80, seed=9, octaves=3)
# rock gate where the ice steps down: it must stand above the cliff top beside the face (the cave's sides
# are buried in it) and runs on in front of the step to z -24 so the crevasse ends in rock
GATE = smooth(-150, -135, z) * (1 - smooth(-26, -18, z))
gate_h = np.interp(z, [-150, -72, -60, -48, -36, -18], [22, 22, 50, 46, 36, 28])
gate = GATE * (gate_h * smooth(hw - 1, hw + 9, da) + 10 * smooth(hw + 9, hw + 40, da)) * (1 - smooth(hw + 50, hw + 110, da))
gate *= 1 + 0.2 * L.noise(12, seed=3, octaves=2)
ground = base + 0.3 * Hm + moraine + wall + gate
HUT = (-52.0, 34.0)                        # on a spur of the west wall beside the moraine path
r_hut = np.hypot(x - HUT[0], z - HUT[1])
ground += 8 * np.exp(-(r_hut / 24.0) ** 2) * (1 - smooth(-62, -44, x))
ring = (r_hut > 10) & (r_hut < 26)
hut_y = float(ground[ring].mean())
flat = 1 - smooth(9, 22, r_hut)
ground = ground * (1 - flat) + hut_y * flat
CAMP = (-27.0, 6.0)                        # the diggers' camp on the moraine where the path steps onto the ice
r_camp = np.hypot(x - CAMP[0], z - CAMP[1])
camp_y = float(np.mean(ground[(r_camp < 9)]))
fc = 1 - smooth(5, 11, r_camp)
ground = ground * (1 - fc) + camp_y * fc
# under the ice: 4 m below the surface (hidden); the edge meets the moraine
t_ice = smooth(-0.5, 3.0, e)
h = ground * (1 - t_ice) + (G - 4.0) * t_ice

# ---- the cave site: the massif (props/glacier_cave.tscn) owns REGION; carve the terrain under it
CAVE = (34.0, -62.0)                       # mouth on the face line; the cave runs north (-Z)
REGION = (-44.0, 44.0, -56.0, 40.0)        # the cave's region x0, x1, z0, z1 (local), must match it
cave_y = L.sample(G, CAVE[0], CAVE[1] + 7.0) - 0.1   # mouth floor = the forecourt ice, so the mouth has no step
lx, lz = x - CAVE[0], z - CAVE[1]
in_region = (lx > REGION[0] + 2) & (lx < REGION[1] - 2) & (lz > REGION[2] + 2) & (lz < REGION[3] - 2) & (t_ice > 0.6) & (da < hw - 1.5)
h = np.where(in_region, np.minimum(h, cave_y - 22.0), h)       # below the crevasse floor too

# ---- paths: outwash -> onto the west moraine crest -> north along it -> past the hut -> the camp -> the ice
def crest_x(zz):
    return float(np.interp(zz, [p[1] for p in AXIS], [p[0] for p in AXIS]) - np.interp(zz, HW_Z, HW_W) - 12)
ICE_IN = (-9.0, -2.0)                      # first step on the ice
main = [(-20, 285), (-26, 250), (-38, 205), (-44, 160), (crest_x(110), 110), (crest_x(70), 70),
        (crest_x(44), 44), (crest_x(22), 22), (CAMP[0] + 4, CAMP[1] - 1), ICE_IN]
ra, rb = main[-2], main[-1]
d_r, t_r = L._seg(ra, rb)
ramp = L.sample(h, *ra) * (1 - t_r) + (L.sample(G, *rb) - 0.05) * t_r
w_r = (1 - smooth(3.0, 7.0, d_r)) * smooth(0.0, 0.25, t_r)
h = h * (1 - w_r) + np.minimum(h, ramp) * w_r
h = L.path(h, main, width=2.4, name="moraine")
h = L.path(h, [(crest_x(34) - 1, 34), (HUT[0] + 7, HUT[1])], width=1.6, name="hut")
h = L.river(h, [(27, 178), (24, 205), (14, 245), (2, 290), (-6, 330), (-30, 420)], width=4.0, depth=0.35, name="meltwater")
# the marked line on the ice (no crevasses within ROUTE_W m): from the camp north up the tongue to the mouth;
# inside REGION the cave's own surface (and its crevasse, bridged) takes over
ROUTE = [ICE_IN, (4, -14), (16, -26), (26, -36), (CAVE[0], -46), (CAVE[0], CAVE[1] + 5)]
ROUTE_W = 7.0
CREV_Z = -43.5                             # the crevasse across the gate (world z), bridged at x = CAVE x

# ---- ground paint
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
high = smooth(95, 160, h)
rock = np.maximum(smooth(0.9, 1.4, grad), high * smooth(0.25, 0.6, grad))
rock = np.maximum(rock, GATE * smooth(hw + 1, hw + 5, da) * (1 - smooth(hw + 30, hw + 45, da)))
rock = rock * (e < 0)
young = smooth(60, 25, -e) * (e < 0)                            # bare young moraine near the ice: no cover
cover = L.cover(base=0.25, edge=0.6, edge_m=6.0) * (1 - smooth(0.6, 1.0, grad)) * (1 - young) * (1 - high) * (e < -2)
cover *= 0.4 + 0.6 * smooth(-0.2, 0.4, L.noise(25, seed=33, octaves=2))
L.mark("Spawn", -20, 285)
L.mark("Hut", *HUT)
L.mark("Camp", *CAMP)
L.mark("Cave", *CAVE)
L.mark("Crevasse", CAVE[0], CREV_Z)
L.save(h, rock=rock, worn=smooth(-3.0, 0.0, e), cover=np.clip(cover, 0, 1))

# ---- the glacier for GlacierSurface: bbox over the ice (+ margin), 1 m grid
X0, X1, Z0, Z1 = -150.0, 230.0, -766.0, 200.0   # inside the 1536 m map
i0, i1 = int((X0 + L.size / 2) / L.res), int((X1 + L.size / 2) / L.res)
j0, j1 = int((Z0 + L.size / 2) / L.res), int((Z1 + L.size / 2) / L.res)
sl = (slice(j0, j1), slice(i0, i1))
Gs = G[sl].astype(np.float32)
lo, hi = float(Gs.min()), float(Gs.max())
(L._dir / "glacier.r16").write_bytes(np.round((Gs - lo) / (hi - lo) * 65535).astype("<u2").tobytes())
route_d = L.dist(ROUTE)
crev = np.interp(z, [-780, -400, -240, -140, -120, -62, -40, 100, 150, 176], [0.5, 0.7, 1.0, 1.0, 0.6, 0.6, 0.45, 0.8, 1.0, 1.0])
crev = crev * smooth(1.0, 8.0, e) * smooth(ROUTE_W / 2, ROUTE_W / 2 + 6, route_d)
dirt = 0.85 * (1 - smooth(0, 14, e)) + 0.6 * np.exp(-((d + 14) / 3.5) ** 2) * smooth(-60, 0, z)   # margins, a medial moraine
dirt = dirt + 0.3 * smooth(150, 176, z) + 0.25 * smooth(0.2, 0.8, L.noise(18, seed=19, octaves=3))
blocky = np.maximum(smooth(135, 165, z), smooth(-130, -150, z) * (1 - smooth(-260, -300, z)))
ice = smooth(-8.0, -3.0, e)
paint = np.stack([crev, np.clip(dirt, 0, 1), ice, blocky], -1)[sl]
(L._dir / "glacier_paint.rgba8").write_bytes(np.round(np.clip(paint, 0, 1) * 255).astype(np.uint8).tobytes())
import json as _json
meta = {"px_x": i1 - i0, "px_z": j1 - j0, "res": L.res, "x0": X0 + L.res / 2, "z0": Z0 + L.res / 2, "min": lo, "max": hi,
        "paint": "glacier_paint.rgba8", "axis": AXIS, "half_width": 50.0, "route": ROUTE, "route_width": ROUTE_W,
        "crevasse": {"spacing": 8.0, "depth": 4.5, "width": 3.2, "chevron": 0.55, "ridge": 1.2, "pinch": 0.22,
                     "block_spacing": 9.0, "seed": 3}, "firn_line": 120.0,
        "hide": [[CAVE[0] + REGION[0], CAVE[1] + REGION[2], CAVE[0] + REGION[1], CAVE[1] + REGION[3]]], "hide_drop": 95.0}
(L._dir / "glacier.json").write_text(_json.dumps(meta, indent=1) + "\n")
print(f"glacier: {i1 - i0} x {j1 - j0} px, ice {lo:.1f}..{hi:.1f} m")
print(f"cave [[prop]]: pos = [{CAVE[0]}, {cave_y:.2f}, {CAVE[1]}]  (hut shoulder at {hut_y:.1f} m, camp at {camp_y:.1f} m)")
print("ice heights on ROUTE: " + ", ".join(f"[{px}, {L.sample(G, px, pz):.2f}, {pz}]" for px, pz in ROUTE))
print(f"crevasse: ice at the bridge lips z {CREV_Z + 4}: {L.sample(G, CAVE[0], CREV_Z + 4):.2f}, z {CREV_Z - 4}: {L.sample(G, CAVE[0], CREV_Z - 4):.2f}")
for nm, (px, pz) in {"ICE_IN": ICE_IN, "camp": CAMP, "hut": HUT}.items():
    print(f"  {nm}: ground {L.sample(h, px, pz):.2f}, ice {L.sample(G, px, pz):.2f}")
