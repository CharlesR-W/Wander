# Alpine valley: a glacial U-valley running north-south. Lake on the floor (x ~0, z -45..125), outflow
# gorge to the south (bridge), headwall to the north. West wall carries the path to a shoulder.
L = Land(size=1536, res=1.0, walk=480, water=0.0)
x, z = L.x, L.z

# valley axis, drifting a little so it is not a ruled line
vline = [(0, 420), (0, 180), (-4, 0), (6, -140), (14, -300), (14, -520)]
dxs = L.dist(vline) + L.noise(60, seed=3, octaves=2) * 6
side = np.sign(x - 0)                                   # for wall asymmetry

# floor profile along z (m above the lake at y=0): rising to the headwall, near flat at the foot
# a glacial step (a riegel) across the valley head at z -345..-318: the waterfall's face
zz = z + 30 * L.noise(38, seed=41, octaves=3) * smooth(-200, -300, z)   # ragged lip of the step
floor = np.interp(zz, [-760, -420, -348, -318, -280, -130, -50, 100, 150, 400, 770], [330, 190, 125, 70, 62, 22, 6, 2.0, 1.2, 1.0, 0.6])
floor = floor + L.noise(50, seed=5, octaves=2) * 1.5 * smooth(-200, -50, z)
# lake basin: elongated ellipse, deepest in the middle
# (the lake itself is carved with L.lake after the walls, below)

# walls: steep rock rising out of the floor (tanh gives a U). Crests stay under ~0.35 x their distance
# from the floor path (about 20 degrees up), so the sky shows above them (LANDSCAPES.md "Recipes": the
# first walls, 400 m crests 560 m out, hid it in every view); the FarLand peaks beyond give the height
wall = 175 * np.tanh(np.maximum(dxs - 88, 0) / 220.0) * (1 + 0.28 * L.noise(90, seed=6, octaves=3))
wall += 45 * smooth(200, 560, dxs) * (0.5 + 0.5 * L.noise(130, seed=9))      # far crags, so walls are not planes
# the headwall closes the valley to the north
head = 110 * smooth(-300, -560, z) + 90 * smooth(-420, -700, z)
h = floor + wall + head * 0.5

# talus fan: soften the foot of the walls with a ramp so scree sits on a slope, not a corner
h += 9 * np.exp(-np.maximum(dxs - 58, 0) / 28) * smooth(60, 40, dxs) * 0

# outflow: a stream cut down the valley south of the lake, deeper into a gorge at the dam
dx0 = np.abs(x - np.interp(z, [150, 420], [0, 0]))
gorge_depth = np.interp(z, [140, 175, 235, 330, 770], [-1.0, -3.2, -3.0, -1.4, -1.0])
gw = np.interp(z, [140, 175, 235, 330], [4.5, 8, 7.5, 4.0])
chan = gorge_depth + np.maximum(dx0 - gw, 0) * 1.0
south = smooth(135, 160, z)
kc = south * (1 - smooth(gw + 2, gw + 16, dx0))
h = h * (1 - kc) + np.minimum(h, chan) * kc
# the moraine dam holds the lake: nothing but the stream goes below 0 south of z=125
h = np.where((z > 128) & (dx0 > gw + 4), np.maximum(h, 0.9), h)

# the lake: a proper basin on the floor, water at y 0 (layout.toml [[lake]] name = "tarn")
h = L.lake(h, (-2, 36), (38, 98), 0.0, name="tarn")

# bridge: layout.toml [[prop]] at = [0, 192], level = 2.8 (the scaffold pads both abutments at the deck)
BR = (0.0, 192.0)
L.mark("bridge", BR[0], BR[1])

# chapel knoll east of the lake: a small rounded rise on the east floor edge (pad for lm_chapel_spire)
CH = (86.0, 70.0)
h += 7 * np.exp(-((x - CH[0]) ** 2 + (z - CH[1]) ** 2) / (2 * 30 ** 2))
L.mark("chapel knoll", *CH)   # its pad: the scaffold, from lm_chapel_spire's metadata/pad

# barn on the flat at the lake's foot, west of the outflow
BA = (-42.0, 230.0)
L.mark("barn", *BA)

# standing stones on the shoulder bench (west wall, high)
ST = (-56.0, -222.0)

h = np.maximum(h, -14.0)
gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
rock = smooth(0.95, 1.7, grad)

# ---- paths (last). West shore up, switchbacks to the shoulder, over the headwall bench, east shore down,
# chapel spur, dam and bridge home.
h = L.path(h, [(-40, 190), (-40, 172), (-46, 150), (-50, 110), (-52, 60), (-50, 10), (-46, -40), (-38, -90), (-34, -130)],
           width=2.6, name="west shore")
h = L.path(h, [(-34, -130), (-62, -148), (-30, -168), (-64, -188), (-34, -206), (-56, -222)],
           width=2.4, smooth_m=30, name="switchbacks")
h = L.path(h, [(-38, -90), (0, -88), (44, -92)], width=2.6, name="crossing")
h = L.path(h, [(44, -92), (46, -50), (48, -10), (46, 30), (40, 110), (28, 150), (34, 176)],
           width=2.6, name="east shore")
h = L.path(h, [(40, 100), (58, 94), (74, 84), (84, 78)], width=2.2, name="chapel spur")
h = L.path(h, [(-40, 208), (-40, 190), (-27, 192)], width=2.6, floor=2.7, name="yard to bridge")
h = L.path(h, [(34, 176), (34, 192), (27, 192)], width=2.6, floor=2.7, name="bridge east")

# ---- water (after the paths, so the crossing becomes a ford). The stream from the valley head: a short
# river to the lip of the step (the fall goes there), then a brook from the foot down into the lake.
h = L.river(h, [(14, -480), (14, -430), (14, -390), (14, -350)], width=3.2, depth=0.3, name="head stream")
h = L.river(h, [(12, -312), (8, -270), (6, -215), (0, -160), (-3, -120), (-3, -90), (-2, -55)], width=2.8, depth=0.3, name="brook")
# the outflow, from the lake through the gorge under the bridge
h = L.river(h, [(0, 125), (0, 150), (0, 175), (0, 192), (0, 235), (0, 330), (0, 420)], width=5.0, depth=0.3,
            profile=lambda px, pz: np.interp(pz, [125, 150, 175, 235, 330, 420], [-0.2, -2.4, -3.2, -3.0, -1.4, -1.1]), name="outflow")

gz, gx = np.gradient(h)
grad = np.hypot(gx, gz)
outcrop = smooth(0.5, 0.75, L.noise(14, seed=12, octaves=3)) * smooth(0.5, 0.9, grad)
scree = np.clip(L.blur(rock, 6) * 1.5 - rock, 0, 1) * smooth(-0.2, 0.5, L.noise(9, seed=17, octaves=2))
high = smooth(170, 330, h)                 # above the grass: bare rock and talus take over
rock = np.maximum(rock, np.maximum(outcrop, scree * 0.8))
rock = np.maximum(rock, high * smooth(0.15, 0.4, grad) * 0.9)
rock = np.maximum(rock, high * 0.5 * (0.5 + 0.5 * L.noise(30, seed=21)))
flat = 1 - smooth(0.05, 0.2, grad)
peat = smooth(0.62, 0.85, L.noise(11, seed=11, octaves=3)) * flat * smooth(1.5, 4, h) * (1 - high)
heather = np.clip(0.2 + 0.5 * smooth(40, 160, h) + 0.4 * L.noise(60, seed=13, octaves=3), 0, 1)
cover = L.cover(base=0.35, edge=0.9, edge_m=10.0)
cover *= np.clip(0.8 + 0.5 * L.noise(14, seed=18, octaves=2), 0.25, 1.2)
cover *= (1 - peat * 0.6) * (1 - smooth(0.7, 1.15, grad)) * smooth(0.8, 3, h) * (1 - smooth(200, 330, h))
for nm, px, pz in [("Spawn", -40, 206), ("shoulder", -86, -196), ("stones", *ST)]:
    L.mark(nm, px, pz)
L.save(h, rock=rock, worn=peat, heather=heather, cover=np.clip(cover, 0, 1))
