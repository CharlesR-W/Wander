
# ================================================================ v3 top: drum, helix (44 risers), dome with a west terrace
RING = 5 * SH            # lower ring floor = dock = car floor +0.8824
TER = 15 * SH            # terrace +2.6471 (10 risers above the lower floor); the helix surfaces here
ISL = TER
DOCK = RING
NRISE = 49
U_TOP = B0 + NRISE * DTH          # top step ends at bearing 290
DC = (8.6, -2.1, 6.2)             # v6 dome sphere centre (local): north edge kept at the crevasse lip (z -7.55)
R = 14.0                          # frame node radius (v6; was 12)
RG = 13.92                        # glass shell radius
PLINTH_Y = RING + 0.15
PL_IN, PL_OUT = 13.05, 13.75
TX1, TZ0, TZ1 = 2.6, -1.3, 7.7    # v6 mezzanine: x < 2.6, -1.3 < z < 7.7 (inside the plinth), on the 3 m maze grid lines
OV = 0.28                         # its deck overhangs the bookshelves lining its faces by this much
SZ0, SZ1 = 2.0, 3.4               # the straight stair (10 risers, 0.27 treads) drops east from x 3.2 to 5.9 between these z
SRUN = 2.7
SEAT_R0, SEAT_R1 = 11.9, 12.45   # mezzanine window seat (about DC); a low ledge fills r 12.45..PL_IN behind it
KB, KR = 181.0, 11.5              # kitchenette bearing and radius about DC (against the west glass)
DOOR_B = math.degrees(math.atan2(math.sqrt(PL_IN ** 2 - (0.2 - DC[0]) ** 2), 0.2 - DC[0]))   # door centre on the plinth's inner line at x 0.2
PORCH_OUT = ((0.65, RING + 1.3, -4.2), (3.7, 3.0, 3.6))   # porch outer box: x -1.2..2.5 (landing leaf slides to 2.07), y RING-0.2..RING+2.8, z -6.0..-2.4

def dir_(b):
    a = math.radians(b); return (math.cos(a), -math.sin(a))

def at(c, b, r): d = dir_(b); return (c[0] + r * d[0], c[1] + r * d[1])

def sector(parent, c, a0, a1, y0, y1, L=14.0, mat=None):
    """Two half-plane boxes (intersect) keeping bearings a0..a1 (CCW, span <= 180) about c=(x,z)."""
    h = y1 - y0; yc = (y0 + y1) / 2
    n0 = dir_(a0 + 90); n1 = dir_(a1 - 90)
    box("SecA", parent, (c[0] + n0[0] * L / 2, yc, c[1] + n0[1] * L / 2), (2 * L, h, L), mat, op=INT,
        extra=[f"rotation_degrees = Vector3(0, {a0}, 0)"])
    box("SecB", parent, (c[0] + n1[0] * L / 2, yc, c[1] + n1[1] * L / 2), (2 * L, h, L), mat, op=INT,
        extra=[f"rotation_degrees = Vector3(0, {a1}, 0)"])

# ---------------------------------------------------------------- drum, column
comb("Drum", ".", True, extra=['metadata/footstep = "concrete"'])
dh = TER - (-2.95)
cyl("Shell", "Drum", (0, -2.95 + dh / 2, HZ), 1.7, dh, "concrete", sides=48)
cyl("Bore", "Drum", (0, -2.95 + dh / 2, HZ), 1.45, dh + 0.4, "concrete", op=SUB, sides=48)
ctop = TER + 1.05
cyl("Column", ".", (0, (-6 + ctop) / 2, HZ), 0.24, ctop + 6, "steel", sides=20, extra=["use_collision = true"])
cyl("ColumnCap", ".", (0, ctop + 0.02, HZ), 0.27, 0.04, "steel", sides=20)

# ---------------------------------------------------------------- helix: three stacked CurvedStairs (15 + 15 + 14 risers)
acc = 0
for name, n in [("HelixH1", 17), ("HelixH2", 16), ("HelixH3", 16)]:
    rot = (B0 + acc * DTH) % 360.0
    node(name, ".", "Node3D", props=[
        f"position = {v(0, -6 + acc * SH, HZ)}", f"rotation_degrees = Vector3(0, {rot:.3f}, 0)", 'script = ExtResource("cstairs")',
        f"rise = {n * SH:.4f}", "inner_radius = 0.35", "width = 1.0", f"sweep = {n * DTH:.3f}", "step_height = 0.17647",
        'tread_material = ExtResource("tread")', 'steel_material = ExtResource("steel")',
        "rail_inner = false", "rail_outer = false", 'footstep = "wood"'])
    acc += n
# one continuous outer balustrade from the foot to below the hatch (no doubled posts at node joins)
pts = []
b = B0
while b <= U_TOP - 150.0 + 1e-6:
    y = SH * ((b - B0) / DTH + 1.0)
    pts.append(bearing(1.395, b, y, 0.0))
    b += 7.5
node("HelixRail", ".", "Node3D", props=[
    f"position = {v(0, -6, HZ)}", 'script = ExtResource("railing")',
    "points = PackedVector3Array(" + ", ".join(f"{p[0]:.4f}, {p[1]:.4f}, {p[2]:.4f}" for p in pts) + ")",
    "height = 0.95", "mid_rails = 2", "toe_board = false", "post_spacing = 1.3", "collision = false", 'material = ExtResource("steel")'])
# walking helicoid 5 cm above the nosings (the kit ramp is too steep near the newel), guard, newel keep-out
def yn(b, off): return -6 + SH * ((b - B0) / DTH + 1.0) + off
OFF = 0.05
b_lo = B0 - (SH + OFF) / SH * DTH
bs = [b_lo]
while bs[-1] < U_TOP + 60: bs.append(min(bs[-1] + 3.0, U_TOP + 60))
def P(r, b): x, y, z = bearing(r, b, min(max(yn(b, OFF), -6.0), TER), 0.0); return (x, y, z)
tri = []
for b0, b1 in zip(bs, bs[1:]):
    a, bq, c, d = P(0.55, b0), P(1.44, b0), P(1.44, b1), P(0.55, b1)
    tri += [a, c, bq, a, d, c]
S('[sub_resource type="ConcavePolygonShape3D" id="helix_walk"]\ndata = PackedVector3Array(' + ", ".join(f"{q[0]:.4f}, {q[1]:.4f}, {q[2]:.4f}" for q in tri) + ")")
gw = []
b = B0
while b < B0 + 258.3:
    b1 = min(b + 6.0, B0 + 258.3)
    y0, y1 = max(yn(b, OFF), -6.0), max(yn(b1, OFF), -6.0)
    p00 = bearing(1.43, b, y0 - 0.1, 0.0); p01 = bearing(1.43, b1, y1 - 0.1, 0.0)
    p10 = bearing(1.43, b, y0 + 1.2, 0.0); p11 = bearing(1.43, b1, y1 + 1.2, 0.0)
    gw += [p00, p01, p11, p00, p11, p10]
    b = b1
S('[sub_resource type="ConcavePolygonShape3D" id="helix_guard"]\nbackface_collision = true\ndata = PackedVector3Array(' + ", ".join(f"{q[0]:.4f}, {q[1]:.4f}, {q[2]:.4f}" for q in gw) + ")")
node("HelixWalk", ".", "StaticBody3D", props=[f"position = {v(0, 0, HZ)}", 'metadata/footstep = "wood"'])
node("Shape", "HelixWalk", "CollisionShape3D", props=['shape = SubResource("helix_walk")'])
node("Guard", "HelixWalk", "CollisionShape3D", props=['shape = SubResource("helix_guard")'])
S(f'[sub_resource type="CylinderShape3D" id="newel_keepout"]\nheight = {TER - 1.16 + 6:.3f}\nradius = 0.45')
node("NewelKeepOut", "HelixWalk", "CollisionShape3D", props=[f"position = {v(0, (-6 + TER - 1.16) / 2, 0)}", 'shape = SubResource("newel_keepout")'])
# top landing sector after the last step (225..285) inside the hatch opening
TL0 = U_TOP % 360.0
comb("TopLanding", ".", True, extra=['metadata/footstep = "metal"'])
comb("Disc", "TopLanding", False)
cyl("C", "TopLanding/Disc", (0, TER - 0.03, HZ), 1.45, 0.06, "plate", sides=48)
sector("TopLanding/Disc", (0, HZ), TL0, TL0 + 60, TER - 0.2, TER + 0.2)
# hatch ring flush with the terrace + railing with its gap at 305..345 (south-east)
comb("HatchRing", ".", True, extra=['metadata/footstep = "metal"'])
cyl("Band", "HatchRing", (0, TER - 0.03, HZ), 1.75, 0.06, "framedark", sides=48)
cyl("Hole", "HatchRing", (0, TER - 0.03, HZ), 1.44,  # a 1 cm lip over the bore's top edge, not coplanar with it
    0.2, "steel", op=SUB, sides=48)
g0, g1 = TL0 + 15, TL0 + 55
pts = [bearing(1.6, b, 0.0, 0.0) for b in range(int(g1), int(g0) + 361, 10)] + [bearing(1.6, g0 + 360, 0.0, 0.0)]
node("HatchRail", ".", "Node3D", props=[
    f"position = {v(0, TER, HZ)}", 'script = ExtResource("railing")',
    "points = PackedVector3Array(" + ", ".join(f"{p[0]:.4f}, {p[1]:.4f}, {p[2]:.4f}" for p in pts) + ")",
    "height = 1.05", "mid_rails = 2", "toe_board = true", "post_spacing = 1.2", 'material = ExtResource("framedark")'])
# drum sconces
for i, rel in enumerate([290.0, 400.0]):
    bu = B0 + rel
    ys = yn(bu, 0) + 1.95
    bb = bu % 360
    p = bearing(1.43, bb, ys)
    node(f"DrumLight{i}", ".", "Node3D", props=[
        f"position = {v(*p)}", f"rotation_degrees = Vector3(0, {bb + 90:.1f}, 0)", 'script = ExtResource("fixture")',
        'kind = "sconce"', "color = Color(0.93, 0.95, 1, 1)", "energy = 1.5", "light_range = 5.0",
        f"shadows = {'true' if i == 1 else 'false'}"])

