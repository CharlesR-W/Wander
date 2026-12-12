
# ---------------------------------------------------------------- v5 terrace: a mezzanine deck against the west glass, the helix surfacing in it
# Body (green, under the deck) is the rectangle x < TX1, TZ0 < z < TZ1 inside the plinth; the oak deck overhangs it by OV on
# the three faces that meet the maze, and bookshelves line those faces under the overhang (see the maze section).
comb("Terrace", ".", True, extra=['metadata/footstep = "wood"'])
box("Body", "Terrace", ((TXW + TX1) / 2, (RING + TER - 0.12) / 2, (TZ0 + TZ1) / 2), (TX1 - TXW, TER - 0.12 - RING + 0.02, TZ1 - TZ0), "green")
box("Deck", "Terrace", ((TXW + TX1 + OV) / 2, TER - 0.06, (TZ0 + TZ1) / 2), (TX1 + OV - TXW, 0.12, TZ1 - TZ0 + 2 * OV), "oak")
box("StairNotch", "Terrace", (TX1 + 0.2, TER - 0.06, (SZ0 + SZ1) / 2), (0.4 + 0.02, 0.4, SZ1 - SZ0 + 0.04), "oak", op=SUB)
cyl("DomeClip", "Terrace", (DC[0], (RING + TER) / 2, DC[2]), PL_IN + 0.01, TER - RING + 0.4, "green", op=INT, sides=128)
# the hatch cut is 5 cm wider than the drum bore, hidden inside its concrete: at the same radius the
# two faces z-fought and the green terrace streaked down the drum wall (task G item 11, 2026-12-08)
cyl("Hatch", "Terrace", (0, (RING + TER) / 2, HZ), 1.5, TER - RING + 0.6, "green", op=SUB, sides=48)
# the stair: one straight flight down the maze's axis passage, rails both sides (the shelf walls flank its upper part)
node("TerraceStair", ".", "Node3D", props=[f"position = {v(TX1 + SRUN, RING, (SZ0 + SZ1) / 2)}", "rotation_degrees = Vector3(0, 90, 0)", 'script = ExtResource("stairs")',
     f"rise = {TER - RING:.4f}", f"run = {SRUN}", f"width = {SZ1 - SZ0:.2f}", "step_height = 0.17647", 'material = ExtResource("tread")', 'footstep = "wood"'])
for k, zr in enumerate((SZ0 + 0.03, SZ1 - 0.03)):
    pts = [(0.0, 0.0, 0.0), (-SRUN, TER - RING, 0.0), (-SRUN - 0.25, TER - RING, 0.0)]
    node(f"StairRail{k}", ".", "Node3D", props=[f"position = {v(TX1 + SRUN + 0.1, RING, zr)}", 'script = ExtResource("railing")',
        "points = PackedVector3Array(" + ", ".join(f"{p[0]:.4f}, {p[1]:.4f}, {p[2]:.4f}" for p in pts) + ")",
        "height = 0.92", "mid_rails = 1", "toe_board = false", "post_spacing = 1.4", 'material = ExtResource("framedark")'])
    # oak handrail capping the dark steel rail: a sloped bar over the flight, a short level one at the top
    ang_ = math.degrees(math.atan2(TER - RING, SRUN)); Ls = math.hypot(TER - RING, SRUN)
    box(f"StairCap{k}", ".", (TX1 + 0.1 + SRUN / 2, (RING + TER) / 2 + 0.935, zr), (Ls + 0.04, 0.045, 0.075), "oak",
        extra=[f"rotation_degrees = Vector3(0, 0, {-ang_:.2f})"])
    box(f"StairCapTop{k}", ".", (TX1 + 0.1 - 0.125, TER + 0.935, zr), (0.27, 0.045, 0.075), "oak")
# balustrade on the deck edge (a 1.76 m drop): green kerb, glass panes, steel posts, oak handrail; open at the stair, clipped by the glass
PH = 1.0
EDGE = [((TX1 + OV - 0.05, TZ0 - OV + 0.05), (TX1 + OV - 0.05, SZ0)), ((TX1 + OV - 0.05, SZ1), (TX1 + OV - 0.05, TZ1 + OV - 0.05)),
        ((TXW, TZ0 - OV + 0.05), (TX1 + OV - 0.05, TZ0 - OV + 0.05)), ((TXW, TZ1 + OV - 0.05), (TX1 + OV - 0.05, TZ1 + OV - 0.05))]
comb("Parapet", ".", True)
for k, ((x0, z0), (x1, z1)) in enumerate(EDGE):
    L = math.hypot(x1 - x0, z1 - z0); cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    along_x = abs(z1 - z0) < 1e-6
    sz = lambda t, l: (l, t[1], t[0]) if along_x else (t[0], t[1], l)
    box(f"Kerb{k}", "Parapet", (cx, TER + 0.06, cz), sz((0.1, 0.12), L + 0.05), "green")
    box(f"Pane{k}", "Parapet", (cx, TER + 0.55, cz), sz((0.02, 0.86), L), "glass")
    box(f"Rail{k}", "Parapet", (cx, TER + PH - 0.025, cz), sz((0.12, 0.05), L + 0.06), "oak")
    n = max(1, round(L / 1.3))
    for m in range(n + 1):
        t = m / n; px, pz = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
        box(f"P{k}_{m}", "Parapet", (px, TER + 0.55, pz), (0.04, 0.86, 0.04), "framedark")
cyl("DomeClip", "Parapet", (DC[0], TER + 0.5, DC[2]), PL_IN - 0.02, 2.0, "green", op=INT, sides=128)
node("GlassClip", "Parapet", "CSGSphere3D", props=[f"position = {v(*DC)}", f"radius = {RG - 0.08}", "radial_segments = 64", "rings = 32", f"operation = {INT}", 'material = ExtResource("glass")'])
# window seat along the terrace's glass edge (oak, 0.45 high, r 9.6..10.15 about the dome centre, where a seated person
# still has 1 m or more under the glass), and behind it a low green ledge with an oak top out to the plinth, clipped by the glass
comb("WindowSeat", ".", True, extra=['metadata/footstep = "wood"'])
cyl("O", "WindowSeat", (DC[0], TER + 0.225, DC[2]), SEAT_R1, 0.45, "oak", sides=128)
cyl("I", "WindowSeat", (DC[0], TER + 0.225, DC[2]), SEAT_R0, 0.6, "oak", op=SUB, sides=128)
box("T", "WindowSeat", ((TX1 - 0.15 - 8.0) / 2, TER + 0.225, (TZ0 + TZ1) / 2), (TX1 - 0.15 + 8.0, 0.8, TZ1 - TZ0 - 0.3), "oak", op=INT)
kx_, kz_ = dir_dc(KB, KR + 0.3)
box("Kitchen", "WindowSeat", (kx_, TER + 0.3, kz_), (2.6, 1.0, 1.6), "oak", op=SUB, extra=[f"rotation_degrees = Vector3(0, {KB + 90:.1f}, 0)"])
comb("Ledge", ".", True)
cyl("O", "Ledge", (DC[0], TER + 0.275, DC[2]), PL_IN + 0.01, 0.55, "green", sides=128)
cyl("I", "Ledge", (DC[0], TER + 0.275, DC[2]), SEAT_R1, 0.7, "green", op=SUB, sides=128)
cyl("Top", "Ledge", (DC[0], TER + 0.565, DC[2]), PL_IN + 0.01, 0.03, "oak", sides=128)
cyl("TopI", "Ledge", (DC[0], TER + 0.565, DC[2]), SEAT_R1 - 0.02, 0.1, "oak", op=SUB, sides=128)
box("T", "Ledge", ((TX1 - 0.15 - 8.0) / 2, TER + 0.3, (TZ0 + TZ1) / 2), (TX1 - 0.15 + 8.0, 0.9, TZ1 - TZ0 - 0.3), "green", op=INT)
node("GlassClip", "Ledge", "CSGSphere3D", props=[f"position = {v(*DC)}", f"radius = {RG - 0.06}", "radial_segments = 64", "rings = 32", f"operation = {INT}", 'material = ExtResource("green")'])
# ---------------------------------------------------------------- dock: a door in the curved skin wall, a glazed porch outside, landing A
# The porch is glass apart from its floor, the curved wall with the door, and a light steel frame, so from the
# terrace you see the car's box through it (an opaque porch roof at +3.68 would hide the car from terrace eye height).
PX0, PX1, PZ0, PZ1 = -1.2, 2.5, -6.0, -2.4
comb("Porch", ".", True, extra=['metadata/footstep = "metal"'])

for i, (x0, x1, z0, z1, y0, y1) in enumerate([
        (PX0, PX1, PZ0, PZ0 + 0.1, RING + 2.68, RING + 2.8), (PX0, PX0 + 0.1, PZ0, PZ1, RING + 2.68, RING + 2.8), (PX1 - 0.1, PX1, PZ0, PZ1, RING + 2.68, RING + 2.8),   # roof edge beams
        (PX0, PX0 + 0.1, PZ0, PZ0 + 0.1, RING, RING + 2.7), (PX1 - 0.1, PX1, PZ0, PZ0 + 0.1, RING, RING + 2.7),                                                     # corner posts
        (PX0, -0.84, PZ0, PZ0 + 0.1, RING, RING + 0.12), (PX0, PX0 + 0.1, PZ0, PZ1, RING, RING + 0.12), (PX1 - 0.1, PX1, PZ0, PZ1, RING, RING + 0.12),          # glazing kerb
        (0.84, PX1, PZ0, PZ0 + 0.1, RING, RING + 0.12)]):          # (the north kerb stops either side of the 1.68 m airlock opening at landing A: no sill to trip on)
    box(f"F{i}", "Porch", ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), "frame")
dcx, dcz = dir_dc(DOOR_B, PL_IN - 0.1); DTHETA = DOOR_B - 90
# the skin wall is glass except a narrow steel door panel, kept below terrace eye height (+3.38) so the car shows over it
# the dome sphere is subtracted before the door panel is added: the other way round it carved the panel away
# below 2.65 m and left the oak door frame standing free in the porch (task G item 10, 2026-12-08)
node("Dome", "Porch", "CSGSphere3D", props=[f"position = {v(*DC)}", f"radius = {RG - 0.03}", "radial_segments = 96", "rings = 48", f"operation = {SUB}", 'material = ExtResource("steel")'])
comb("DoorPanel", "Porch", False)
cyl("O", "Porch/DoorPanel", (DC[0], RING + 1.15, DC[2]), PL_IN, 2.3, "steel", sides=128)
cyl("I", "Porch/DoorPanel", (DC[0], RING + 1.15, DC[2]), PL_IN - 0.2, 2.5, "steel", op=SUB, sides=128)
box("Clip", "Porch/DoorPanel", (dcx, RING + 1.15, dcz), (1.45, 2.3, 1.0), "steel", op=INT, extra=[f"rotation_degrees = Vector3(0, {DTHETA:.2f}, 0)"])
box("Door", "Porch", (dcx, RING + 1.05, dcz), (0.95, 2.15, 0.7), "steel", op=SUB, extra=[f"rotation_degrees = Vector3(0, {DTHETA:.2f}, 0)"])
comb("PorchFloor", ".", True, extra=['metadata/footstep = "metal"'])     # the floor runs in under the door panel to the plinth's inner line
box("Floor", "PorchFloor", ((PX0 + PX1) / 2, RING - 0.1, (PZ0 + PZ1) / 2), (PX1 - PX0, 0.2, PZ1 - PZ0), "plate")
cyl("Dome", "PorchFloor", (DC[0], RING, DC[2]), PL_IN - 0.02, 1.0, "plate", op=SUB, sides=128)
comb("PorchGlass", ".", True)
box("W", "PorchGlass", (PX0 + 0.05, RING + 1.4, (PZ0 + PZ1) / 2), (0.03, 2.56, PZ1 - PZ0), "glass")
box("E", "PorchGlass", (PX1 - 0.05, RING + 1.4, (PZ0 + PZ1) / 2), (0.03, 2.56, PZ1 - PZ0), "glass")
box("N", "PorchGlass", ((PX0 + PX1) / 2, RING + 1.4, PZ0 + 0.05), (PX1 - PX0, 2.56, 0.03), "glass")
box("Roof", "PorchGlass", ((PX0 + PX1) / 2, RING + 2.74, (PZ0 + PZ1) / 2), (PX1 - PX0, 0.03, PZ1 - PZ0), "glass")
box("Airlock", "PorchGlass", (0, RING + 1.22, PZ0 + 0.05), (1.68, 2.44, 0.3), "glass", op=SUB)
comb("Arc", "PorchGlass", False)
cyl("O", "PorchGlass/Arc", (DC[0], RING + 1.4, DC[2]), PL_IN - 0.08, 2.8, "glass", sides=128)
cyl("I", "PorchGlass/Arc", (DC[0], RING + 1.4, DC[2]), PL_IN - 0.11, 3.0, "glass", op=SUB, sides=128)
box("Clip", "PorchGlass/Arc", PORCH_OUT[0], PORCH_OUT[1], "glass", op=INT)
node("Dome", "PorchGlass", "CSGSphere3D", props=[f"position = {v(*DC)}", f"radius = {RG - 0.03}", "radial_segments = 96", "rings = 48", f"operation = {SUB}", 'material = ExtResource("glass")'])
box("Panel", "PorchGlass", (dcx, RING + 1.15, dcz), (1.45, 2.3, 1.0), "glass", op=SUB, extra=[f"rotation_degrees = Vector3(0, {DTHETA:.2f}, 0)"])
annulus_sector("ArcHead", "Porch", DCP, PL_IN - 0.14, PL_IN - 0.04, RING + 2.68, RING + 2.8, DOOR_B - 16, DOOR_B + 16, "frame")
box("PorchFooting", ".", ((PX0 + PX1) / 2, (RING - 0.2 - 0.3) / 2, (PZ0 + PZ1) / 2), (PX1 - PX0, RING - 0.2 + 0.3, PZ1 - PZ0), "concrete", extra=["use_collision = true"])
box("CollarFooting", ".", (0.6, (0.68 - 0.3) / 2, -5.5), (3.6, 0.68 + 0.3, 1.0), "concrete", extra=["use_collision = true"])
ex = dir_(DTHETA)
node("PorchDoor", ".", "Node3D", props=[f"position = {v(dcx - 0.45 * ex[0], RING, dcz - 0.45 * ex[1])}", f"rotation_degrees = Vector3(0, {DTHETA:.2f}, 0)",
                                        'script = ExtResource("door")', 'prompt = "Open"', "open_angle = 95.0", "duration = 1.1"])
node("Leaf", "PorchDoor", "AnimatableBody3D", props=["sync_to_physics = false"])
node("Slab", "PorchDoor/Leaf", None, inst="doorslab", props=[f"position = {v(0.45, 0, 0)}"])
S('[sub_resource type="BoxShape3D" id="porch_door_shape"]\nsize = Vector3(0.9, 2.1, 0.06)')
node("Shape", "PorchDoor/Leaf", "CollisionShape3D", props=[f"position = {v(0.45, 1.05, 0)}", 'shape = SubResource("porch_door_shape")'])
fx, fz = dir_dc(DOOR_B, PL_IN - 0.22)
comb("DoorFrame", ".", False)
box("F", "DoorFrame", (fx, RING + 1.14, fz), (1.17, 2.28, 0.05), "oak", extra=[f"rotation_degrees = Vector3(0, {DTHETA:.2f}, 0)"])
box("H", "DoorFrame", (fx, RING + 1.0, fz), (0.95, 2.3, 0.3), "oak", op=SUB, extra=[f"rotation_degrees = Vector3(0, {DTHETA:.2f}, 0)"])
cx_, cz_ = dir_dc(DOOR_B + 7.0, PL_IN - 0.2)
node("CallBoxA", ".", None, inst="callbox", props=[f"position = {v(cx_, RING + 1.2, cz_)}", f"rotation_degrees = Vector3(0, {DOOR_B + 7.0 - 90:.2f}, 0)", 'dock = "A"'])
lx_, lz_ = dir_dc(DOOR_B, PL_IN - 0.21)
node("DoorLamp", ".", "Node3D", props=[f"position = {v(lx_, RING + 2.42, lz_)}", f"rotation_degrees = Vector3(0, {DOOR_B + 90:.2f}, 0)",
    'script = ExtResource("fixture")', 'kind = "sconce"', "color = Color(1, 0.8, 0.56, 1)", "energy = 0.45", "light_range = 2.5", "shadows = false"])
node("ObsLandingA", ".", None, inst="airlock", props=[f"position = {v(0, DOCK, -5.9)}", "locked = true", "auto_close = 0.0"])

# ---------------------------------------------------------------- snow apron: fills the corners of the snowfield's rectangular hole up to the plinth
comb("SnowApron", ".", True, extra=['metadata/footstep = "snow"'])
box("Slab", "SnowApron", (DC[0], -0.19, DC[2]), (2 * PL_OUT + 0.1, 0.42, 2 * PL_OUT + 0.1), "obs_snow")
cyl("Hole", "SnowApron", (DC[0], -0.2, DC[2]), PL_OUT - 0.31, 1.0, None, op=SUB, sides=128)

# ---------------------------------------------------------------- outline beacons (cool, steady; seen from the far room)
for name, p in [("BeaconCrown", (DC[0], DC[1] + R + 0.12, DC[2])),
                ("BeaconWest", (DC[0] - math.sqrt(R * R - (2.5 - DC[1]) ** 2) - 0.1, 2.5, DC[2])),
                ("BeaconEast", (DC[0] + math.sqrt(R * R - (2.5 - DC[1]) ** 2) + 0.1, 2.5, DC[2]))]:
    node(name, ".", None, inst="beacon", props=[f"position = {v(*p)}"])
node("UndergroundLayer", ".", "Node3D", props=['script = ExtResource("underground")'])
