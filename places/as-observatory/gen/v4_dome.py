E("Material", "res://places/arctic-station/materials/obs_snow_bowl.tres", "snowbowl")
E("Material", "res://places/arctic-station/materials/obs_frame_dark.tres", "framedark")

def dir_dc(b, r): d = dir_(b); return (DC[0] + r * d[0], DC[2] + r * d[1])
def rdc(x, z): return math.hypot(x - DC[0], z - DC[2])
def annulus_sector(name, parent, c, r0, r1, y0, y1, a0, a1, mat, collision=False, extra=(), sides=128, op=None):
    """Ring r0..r1 about c=(x,z), y0..y1, bearings a0..a1 (span <= 180)."""
    comb(name, parent, collision, extra=list(extra) + ([f"operation = {op}"] if op else []))
    p = f"{parent}/{name}" if parent != "." else name
    cyl("O", p, (c[0], (y0 + y1) / 2, c[1]), r1, y1 - y0, mat, sides=sides)
    if r0 > 0: cyl("I", p, (c[0], (y0 + y1) / 2, c[1]), r0, y1 - y0 + 0.2, mat, op=SUB, sides=sides)
    sector(p, c, a0, a1, y0 - 0.1, y1 + 0.1, mat=mat)

# ================================================================ v6: a white steel deck on a 3 m grid, glazed between the bookcases,
# hovering over a wind-scoured snow bowl; the plinth is a ring beam on posts with a glass skirt all round except at the door
DCP = (DC[0], DC[2])
GX0, GZ0, GS = 2.6, 1.7, 3.0          # deck / maze grid: lines at x = GX0 + GS*i, z = GZ0 + GS*j (shared with the maze)
TXW = -7.0                             # anything west of the dome
SNOW_Y = -0.4                          # floor of the scoured bowl under the deck
BEAM_D = 0.4                          # primary beam depth (underside at RING - BEAM_D)
SKG = 12.0                             # no skirt within +-SKG degrees of the door (solid plinth under the porch)
SK = [(DOOR_B + SKG, DOOR_B + SKG + 168.0), (DOOR_B + SKG + 168.0, DOOR_B + 360.0 - SKG)]
def in_mezz(x, z, m=0.0): return x < TX1 + m and TZ0 - m < z < TZ1 + m
def near_drum(x, z, m=0.0): return math.hypot(x, z - HZ) < 1.75 + m

comb("Plinth", ".", True, extra=['metadata/footstep = "concrete"'])
cyl("Outer", "Plinth", (DC[0], (PLINTH_Y - 0.6) / 2, DC[2]), PL_OUT, PLINTH_Y + 0.6, "concrete", sides=128)
cyl("Inner", "Plinth", (DC[0], (PLINTH_Y - 0.6) / 2, DC[2]), PL_IN, PLINTH_Y + 0.8, "concrete", op=SUB, sides=128)
box("PorchSlot", "Plinth", PORCH_OUT[0], PORCH_OUT[1], "concrete", op=SUB)
comb("SkirtCut", "Plinth", False, extra=[f"operation = {SUB}"])
for k, (a0, a1) in enumerate(SK):
    annulus_sector(f"S{k}", "Plinth/SkirtCut", DCP, 0, PL_OUT + 0.2, -0.9, RING - 0.06, a0, a1, "concrete")
for k, (a0, a1) in enumerate(SK):
    annulus_sector(f"GlassSkirt{k}", ".", DCP, PL_OUT - 0.32, PL_OUT - 0.3, -0.55, RING - 0.06, a0, a1, "glass")
comb("SkirtPosts", ".", False)
nps = 0
for (a0, a1) in SK:
    n = round((a1 - a0) / 8.0)
    for m in range(n + 1):
        x, z = dir_dc(a0 + (a1 - a0) * m / n, PL_OUT - 0.36)
        box(f"P{nps}", "SkirtPosts", (x, (RING - 0.06 - 0.6) / 2, z), (0.07, RING - 0.06 + 0.6, 0.07), "steel",
            extra=[f"rotation_degrees = Vector3(0, {a0 + (a1 - a0) * m / n:.2f}, 0)"])
        nps += 1

# glass deck (walkable): one slab over the whole floor, minus the mezzanine body, the forecourt plate and the drum
comb("DeckGlass", ".", True, extra=['metadata/footstep = "glass"'])
cyl("Slab", "DeckGlass", (DC[0], RING - 0.02, DC[2]), PL_IN + 0.02, 0.04, "floorglass", sides=128)
box("Mezz", "DeckGlass", ((TXW + TX1) / 2, RING, (TZ0 + TZ1) / 2), (TX1 - TXW - 0.02, 0.2, TZ1 - TZ0 - 0.02), "floorglass", op=SUB)
FC = (TXW, TX1 + 0.6, -9.0, TZ0)           # forecourt plate x0, x1, z0, z1 (clipped by the plinth): the door's landing
box("Fore", "DeckGlass", ((FC[0] + FC[1]) / 2, RING, (FC[2] + FC[3]) / 2), (FC[1] - FC[0] - 0.02, 0.2, FC[3] - FC[2] - 0.02), "floorglass", op=SUB)
comb("Forecourt", ".", True, extra=['metadata/footstep = "metal"'])
box("Plate", "Forecourt", ((FC[0] + FC[1]) / 2, RING - 0.15, (FC[2] + FC[3]) / 2), (FC[1] - FC[0], 0.3, FC[3] - FC[2]), "plate")
cyl("Clip", "Forecourt", (DC[0], RING - 0.15, DC[2]), PL_IN + 0.02, 0.4, "plate", op=INT, sides=128)
box("Edge", "Forecourt", (FC[1] - 0.04, RING - 0.16, (FC[2] + FC[3]) / 2), (0.08, 0.34, FC[3] - FC[2]), "steel")
box("EdgeS", "Forecourt", ((FC[0] + FC[1]) / 2, RING - 0.16, FC[3] - 0.04), (FC[1] - FC[0], 0.34, 0.08), "steel")
# the frame: primary beams on every grid line (the bookcases stand on them), light mullions on the half lines, a curb
comb("DeckFrame", ".", False)
comb("Beams", "DeckFrame", False)
L_ = 2 * PL_IN + 0.4
for i in range(-4, 8):
    x = GX0 + GS * i
    if abs(x - DC[0]) < PL_IN:
        box(f"BX{i}", "DeckFrame/Beams", (x, RING + 0.002 - BEAM_D / 2, DC[2]), (0.1, BEAM_D, L_), "steel")
for j in range(-4, 8):
    z = GZ0 + GS * j
    if abs(z - DC[2]) < PL_IN:
        box(f"BZ{j}", "DeckFrame/Beams", (DC[0], RING + 0.002 - BEAM_D / 2, z), (L_, BEAM_D, 0.1), "steel")
comb("Curb", "DeckFrame/Beams", False)
cyl("O", "DeckFrame/Beams/Curb", (DC[0], RING + 0.002 - 0.2, DC[2]), PL_IN + 0.02, 0.4, "steel", sides=128)
cyl("I", "DeckFrame/Beams/Curb", (DC[0], RING + 0.002 - 0.2, DC[2]), PL_IN - 0.1, 0.6, "steel", op=SUB, sides=128)
cyl("Clip", "DeckFrame", (DC[0], RING - 0.2, DC[2]), PL_IN + 0.02, 1.0, "steel", op=INT, sides=128)
box("Mezz", "DeckFrame", ((TXW + TX1) / 2, RING, (TZ0 + TZ1) / 2), (TX1 - TXW - 0.3, 1.0, TZ1 - TZ0 - 0.3), "steel", op=SUB)
cyl("Drum", "DeckFrame", (0, RING, HZ), 1.72, 1.2, "steel", op=SUB, sides=48)
# slim columns into the snow at alternate primary nodes
comb("Columns", ".", False)
cols = []
for i in range(-4, 8):
    for j in range(-4, 8):
        x, z = GX0 + GS * i, GZ0 + GS * j
        if (i + j) % 2 or rdc(x, z) > 11.8 or in_mezz(x, z, 0.3) or near_drum(x, z, 0.3) or (z < TZ0 and x < TX1 + 0.6): continue
        cols.append((x, z))
        cyl(f"C{len(cols)}", "Columns", (x, (SNOW_Y - 0.3 + RING - BEAM_D) / 2, z), 0.075, RING - BEAM_D - SNOW_Y + 0.3, "steel", sides=16)

# ---------------------------------------------------------------- the scoured bowl: banks up the skirt, ridges, tails behind the columns
E("Script", "res://core/kit/snow_drift.gd", "drift")
E("Material", "res://assets/shared/materials/snow.tres", "obs_snow")
E("Material", "res://places/arctic-station/materials/obs_strip_light.tres", "striplight")
comb("UnderSnow", ".", False)
cyl("Bowl", "UnderSnow", (DC[0], SNOW_Y - 0.25, DC[2]), PL_OUT - 0.3, 0.5, "snowbowl", sides=128)
cyl("Drum", "UnderSnow", (0, SNOW_Y, HZ), 1.72, 1.4, "snowbowl", op=SUB, sides=48)
def drift(name, x, z, rot, kind, length, reach, height, seed, rough=0.12, cell=0.18, taper=1.25):
    node(name, ".", "Node3D", props=[f"position = {v(x, SNOW_Y, z)}", f"rotation_degrees = Vector3(0, {rot:.2f}, 0)", 'script = ExtResource("drift")',
         f'kind = "{kind}"', f"length = {length:.2f}", f"reach = {reach:.2f}", f"height = {height:.2f}", f"taper = {taper}",
         f"roughness = {rough}", f"seed = {seed}", "sink = 0.04", f"cell = {cell}", 'material = ExtResource("snowbowl")', "follow_ground = false"])
nb = 0
NB = 28
for m in range(NB):
    b = DOOR_B + 360.0 * (m + 0.5) / NB
    x, z = dir_dc(b, PL_OUT - 0.33)
    reach = 2.4 + 0.3 * ((m * 5) % 3); h = [0.62, 0.85, 0.7, 0.92, 0.66, 0.8][m % 6]
    room = math.hypot(x, z - HZ) - 1.75 - 2.2                      # keep the bank (and its 2 m of length either side) out of the drum
    if room < reach:
        if room < 0.8: continue
        h *= room / reach; reach = room
    drift(f"UnderBank{nb}", x, z, b - 90, "bank", 3.4 + 0.5 * ((m * 7) % 3) / 2, reach, h, 31 + m)
    nb += 1
WIND = 28.0                                    # ridges run along this bearing (the prevailing wind through the skirt)
RIDGES = [(6.4, -3.9, 4.2, 0.9, 0.95), (11.8, -2.4, 3.6, 0.8, 0.62), (15.6, 1.2, 4.6, 0.9, 0.9), (9.4, 1.0, 3.2, 0.7, 0.45),
          (13.2, 7.4, 4.0, 0.85, 0.95), (17.6, 9.6, 3.4, 0.7, 0.55), (7.0, 9.4, 4.4, 0.9, 0.85), (10.8, 13.8, 3.8, 0.8, 0.7),
          (4.0, 13.6, 3.0, 0.7, 0.5), (15.2, 14.4, 3.2, 0.75, 0.8), (19.6, 4.0, 2.8, 0.6, 0.5), (1.2, -4.4, 2.6, 0.6, 0.4)]
for k, (x, z, L, rch, h) in enumerate(RIDGES):
    if rdc(x, z) > 12.2 or near_drum(x, z, 1.0) or in_mezz(x, z): continue
    drift(f"Ridge{k}", x, z, WIND + 14 * ((k % 3) - 1), "mound", L, max(rch, 2.2 * h), h, 120 + k, rough=0.1)
wd = dir_(WIND + 180)
for k, (x, z) in enumerate(cols):
    drift(f"Tail{k}", x + 0.75 * wd[0], z + 0.75 * wd[1], WIND, "mound", 1.6, 0.85, 0.24 + 0.06 * (k % 3), 200 + k, rough=0.06, cell=0.14)
print("bowl banks", nb, "ridges", len(RIDGES), "column tails", len(cols), "columns", len(cols), "skirt posts", nps)
# a cool strip on the plinth's inner face under the curb (the visible source) and a few weak fills beside it
for k, (a0, a1) in enumerate(SK):
    annulus_sector(f"UnderStrip{k}", ".", DCP, PL_IN + 0.0, PL_IN + 0.03, RING - 0.3, RING - 0.24, a0 + 1, a1 - 1, "striplight", sides=128)
for i in range(6):
    x, z = dir_dc(DOOR_B + 30 + 60 * i, PL_IN - 0.7)
    node(f"UnderGlow{i}", ".", "OmniLight3D", props=[f"position = {v(x, 0.1, z)}", "light_color = Color(0.72, 0.84, 1, 1)",
         "light_energy = 0.5", "omni_range = 7.0", "omni_attenuation = 1.6", "light_specular = 0.0"])
# the bowl's ambient and these fills follow the weather, so the snow darkens at night (lit by the lamps above, not from below)
E("Script", "res://places/arctic-station/wings/obs_storm_light.gd", "stormlight")
node("SnowStormLight", ".", "Node", props=['script = ExtResource("stormlight")', 'snow_material = ExtResource("snowbowl")', 'glass_material = ExtResource("floorglass")',
     "fills_range = 4.0", "fills_in_shader = " + ("false" if "realfills" in __import__("os").environ.get("OBS_VAR", "") else "true"),
     "fills = Array[NodePath]([" + ", ".join(f'NodePath("../UnderGlow{i}")' for i in range(6)) + "])"])

# ---------------------------------------------------------------- glass shell (collides: comes inside the plinth line above ~2 m)
comb("DomeGlass", ".", True, extra=["cast_shadow = 0"])
node("Outer", "DomeGlass", "CSGSphere3D", props=[f"position = {v(*DC)}", f"radius = {RG}", "radial_segments = 96", "rings = 48", 'material = ExtResource("glass")'])
node("Inner", "DomeGlass", "CSGSphere3D", props=[f"position = {v(*DC)}", f"radius = {RG - 0.02}", "radial_segments = 96", "rings = 48", f"operation = {SUB}", 'material = ExtResource("glass")'])
box("Below", "DomeGlass", (DC[0], PLINTH_Y - 6, DC[2]), (34, 12, 34), "glass", op=SUB)
box("Porch", "DomeGlass", *PORCH_OUT, "glass", op=SUB)
comb("PorchGasket", ".", False)
node("Out", "PorchGasket", "CSGSphere3D", props=[f"position = {v(*DC)}", f"radius = {RG + 0.1}", "radial_segments = 96", "rings = 48", 'material = ExtResource("frame")'])
node("In", "PorchGasket", "CSGSphere3D", props=[f"position = {v(*DC)}", f"radius = {RG - 0.12}", "radial_segments = 96", "rings = 48", f"operation = {SUB}", 'material = ExtResource("frame")'])
box("Box", "PorchGasket", PORCH_OUT[0], tuple(s + 0.16 for s in PORCH_OUT[1]), "frame", op=INT)
box("Hole", "PorchGasket", PORCH_OUT[0], tuple(s - 0.02 for s in PORCH_OUT[1]), "frame", op=SUB)
