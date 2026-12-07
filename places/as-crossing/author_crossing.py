#!/usr/bin/env python3
"""Writes places/arctic-station/wings/crossing.tscn (the crossing wing) from the numbers below.

Offline authoring only: the output is an ordinary hand-editable scene of kit nodes and CSG. Re-run
after changing a number here; small tweaks can also be made in the .tscn directly (then stop
re-running this, or port them back).

Wing frame = master - (0, 0, -116), translation only (MASTER_PLAN §1).
"""
import math, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "places/arctic-station/wings/crossing.tscn")

# ---- interface numbers (wing frame) -------------------------------------------------------
# NEAR END: the one number to change when the observatory's dock moves (observatory v2). It is the
# wing-frame z of the near dock's outer face (the wall the car's A end parks against). Everything at
# the near end (car parking, travel, girder and truss ends, abutment, floodlight, call box A,
# waypoints) follows from it. v1 collar: 26.0 (master z -90.0).
NEAR_DOCK_FACE = 26.0     # observatory v2 collar outer face, master z -90.0 (OBSERVATORY_V2.md)
NEAR_GAP = 0.05           # A-end envelope (1.861) to the dock face (v2: 5 cm clear)
NEAR_CALLBOX = None       # v2: the observatory owns call box A (Observatory/CallBoxA); else (x, z behind the face, yaw)
DOCK_PLANE = -25.0        # far room south wall, outer face (master z -141.0)
HEADWALL_FACE = -24.997   # our concrete, 3 mm proud of the far room's face
CAR_Y = 15.0 / 17.0        # car floor, v2: +0.8824 (5 station risers), was +3.0
CAR_A = NEAR_DOCK_FACE - 1.861 - NEAR_GAP   # car origin at dock A: 24.089, master -91.911
CAR_B = -23.12            # car origin at dock B (master -139.12): corner posts 1.6 cm off the headwall
TRAVEL = CAR_B - CAR_A    # -47.209
DURATION = 130.0

RAIL_X = 0.88
RAIL_TOP = CAR_Y - 0.40   # wheels' running surface (car frame y -0.40)
G_IN, G_OUT = 0.68, 1.08  # box girder faces (|x|); the slot |x| < 0.68 stays open
G_TOP = RAIL_TOP - 0.16   # rail 0.14 + sole plate 0.02
G_BOT = G_TOP - 1.20      # a 1.2 m girder over a 50 m span (slender on purpose)
# girder ends: far end on the corbel; near end stops 5 cm short of the collar face (v2: the collar's
# foundation block fills x -1.2..2.4, z -90.0..-89.0 under it)
G_N, G_S = HEADWALL_FACE, NEAR_DOCK_FACE - 0.05

ABUT_FACE = NEAR_DOCK_FACE - 0.8   # near abutment's north face, where the truss lands
NP = 8                    # truss panels
CH_END = G_BOT - 2.24     # truss bottom chord at its ends (on the abutment face / headwall)
CH_SAG = 2.4              # extra sag of the chord at mid-span (fish-belly)

# far room outer box (v4: outside x -4.4..4.4, y -0.3..4.1, south wall 0.3 thick)
FR_X0, FR_X1, FR_Y0, FR_Y1 = -4.4, 4.4, CAR_Y - 0.3, CAR_Y + 4.1
FR_WALL = 0.3
# the portal grew from the plan's x -2.6..5.6, y -1.5..7.0 to take far room v4's whole south face
# (same numbers as places/as-far-room/place.tscn)
# (same numbers as places/as-far-room/place.tscn, which gave them for a floor at +3.0: y -1.5..7.6)
PORTAL = {"x0": -4.9, "x1": 4.9, "y0": CAR_Y - 4.5, "y1": CAR_Y + 4.6, "z": DOCK_PLANE}

lines = []
ext = []
subs = []


def E(kind, path, id_):
    ext.append(f'[ext_resource type="{kind}" path="{path}" id="{id_}"]')


def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def V(x, y, z):
    return f"Vector3({f(x)}, {f(y)}, {f(z)})"


def node(name, typ=None, parent=".", inst=None, **props):
    head = f'[node name="{name}"'
    if typ:
        head += f' type="{typ}"'
    head += f' parent="{parent}"'
    if inst:
        head += f' instance=ExtResource("{inst}")'
    head += "]"
    lines.append("")
    lines.append(head)
    for k, v in props.items():
        lines.append(f"{k} = {v}")


def box(name, parent, c, s, mat, rot=None):
    p = {"position": V(*c), "size": V(*s), "material": f'ExtResource("{mat}")'}
    if rot:
        p["rotation_degrees"] = V(*rot)
    node(name, "CSGBox3D", parent, **p)


def euler_y_to(d):
    """rotation_degrees (YXZ order) that turns local +Y onto direction d (yaw kept 0)."""
    L = math.sqrt(sum(c * c for c in d))
    dx, dy, dz = (c / L for c in d)
    r = math.asin(max(-1, min(1, -dx)))
    cr = math.cos(r)
    p = math.atan2(dz / cr, dy / cr) if cr > 1e-6 else 0.0
    return (math.degrees(p), 0.0, math.degrees(r))


def member(name, parent, a, b, mat, w=None, r=None, sides=8):
    """A box (w x w) or cylinder (radius r) from point a to point b."""
    c = tuple((a[i] + b[i]) / 2 for i in range(3))
    d = tuple(b[i] - a[i] for i in range(3))
    L = math.sqrt(sum(x * x for x in d))
    rot = euler_y_to(d)
    if r:
        node(name, "CSGCylinder3D", parent, position=V(*c), rotation_degrees=V(*rot),
             radius=f(r), height=f(L), sides=sides, material=f'ExtResource("{mat}")')
    else:
        node(name, "CSGBox3D", parent, position=V(*c), rotation_degrees=V(*rot),
             size=V(w, L, w), material=f'ExtResource("{mat}")')


# ---- resources ------------------------------------------------------------------------------
E("Script", "res://core/kit/ice_crevasse.gd", "crevasse")
E("Script", "res://core/kit/markers.gd", "marker")
E("Script", "res://core/kit/fixture.gd", "fixture")
E("Script", "res://core/kit/indoors.gd", "indoors")
E("Script", "res://places/arctic-station/wings/crossing_ride.gd", "ride")
E("Material", "res://assets/shared/materials/ice_crevasse.tres", "icecrev")
E("Material", "res://assets/shared/materials/snow.tres", "snow")
E("Material", "res://places/arctic-station/materials/cr_concrete.tres", "concrete")
E("Material", "res://places/arctic-station/materials/cr_girder.tres", "girder")
E("Material", "res://places/arctic-station/materials/cr_rail.tres", "rail")
E("Material", "res://places/arctic-station/materials/cr_galv.tres", "galv")
E("Material", "res://places/arctic-station/materials/cr_marker_lamp.tres", "lamp")
E("Material", "res://places/arctic-station/materials/cr_frost.tres", "frost")
E("Texture2D", "res://places/arctic-station/materials/cr_grime.png", "grime")
E("PackedScene", "res://assets/shared/props/rail_car.tscn", "car")
E("PackedScene", "res://assets/shared/props/rail_call_box.tscn", "callbox")
E("PackedScene", "res://places/arctic-station/props/fr_beacon.tscn", "beacon")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_blizzard_field.ogg", "wind")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_hail_on_glass.ogg", "hail")

subs.append('[sub_resource type="QuadMesh" id="frost_quad"]\nsize = Vector2(2.71, 1.49)')
subs.append('[sub_resource type="StandardMaterial3D" id="lens"]\n'
            'albedo_color = Color(0.85, 0.9, 1, 1)\nemission_enabled = true\n'
            'emission = Color(0.85, 0.92, 1, 1)\nemission_energy_multiplier = 6.0')

lines.append('[node name="Crossing" type="Node3D"]')

# ---- crevasse with the north ice cliff ---------------------------------------------------------
node("Crevasse", "Node3D", script='ExtResource("crevasse")', length="260.0", width="50.0",
     width_variation="2.0", depth="45.0", zigzag="0.0", rim_width="3.0", ridge_height="9.5",
     ridge_plateau="14.0", ridge_back="25.0",
     portals="[{" + ", ".join(f'"{k}": {f(v)}' for k, v in PORTAL.items()) + "}]",
     wall_material='ExtResource("icecrev")', rim_material='ExtResource("snow")')

# Seam where the crevasse's rim meets the snowfield: the rim's outer edge is at y 0, the snowfield's
# hole edge sinks below it (flat_height -0.03, and the far skirt sinks with distance), so you looked
# under the rim's edge at the sky: a white line. A snow apron tucked under the edge closes it.
RX0, RX1, RZ0, RZ1 = -155.0, 155.0, -66.0, 30.0   # rim_rect() with the cliff on (local)
node("RimApron", "CSGCombiner3D")
ap_w, ap_t, ap_drop = 1.6, 0.05, 0.55
ang = math.degrees(math.atan2(ap_drop, ap_w))
for nm, cx, cz, sx, sz, rot in [
        ("S", 0.0, RZ1 + ap_w / 2 - 0.1, RX1 - RX0 + 2 * ap_w, ap_w, (ang, 0, 0)),
        ("N", 0.0, RZ0 - ap_w / 2 + 0.1, RX1 - RX0 + 2 * ap_w, ap_w, (-ang, 0, 0)),
        ("E", RX1 + ap_w / 2 - 0.1, (RZ0 + RZ1) / 2, ap_w, RZ1 - RZ0, (0, 0, -ang)),
        ("W", RX0 - ap_w / 2 + 0.1, (RZ0 + RZ1) / 2, ap_w, RZ1 - RZ0, (0, 0, ang))]:
    box(nm, "RimApron", (cx, -ap_drop / 2 - 0.01, cz), (sx, ap_t, sz), "snow", rot)

# The pinched ends leave a slit (the two walls stop 0.1 m apart at x = +-130 with nothing across
# them), which showed the sky as a white sliver at each end of the crevasse. Plug both tips.
node("EndPlugs", "CSGCombiner3D")
for s_, sx in (("W", -1), ("E", 1)):
    box(f"Upper{s_}", "EndPlugs", (sx * 130.6, 0.5, 0), (1.4, 17.0, 3.0), "icecrev")
    box(f"Lower{s_}", "EndPlugs", (sx * 130.6, -27.0, 0), (1.4, 38.0, 3.0), "icecrev")   # a dark box read as a post

# The storm's fog is lit by the sky everywhere, so the crevasse read as white haze all the way down.
# Below the lips a dark-albedo fog volume swallows light instead: the gap reads dark through the floor
# glass and from the observatory, deepening with depth (only where volumetric fog is on).
# (removed 2026-12-06: a dark FogVolume ends in a hard ellipse at the volumetric-fog range and reads
# as a black blob in the lull; the depth wants a darker deep-ice material in the kit instead)
# subs.append('[sub_resource type="FogMaterial" id="chasm_fog"]\ndensity = 0.45\nalbedo = Color(0.02, 0.03, 0.05, 1)\nheight_falloff = 0.0\nedge_fade = 0.6')
# node("ChasmDark", "FogVolume", position=V(0, -26.0, 0), size=V(250, 40, 50), shape="1",
#      material='SubResource("chasm_fog")')

# A few ice ledges down the walls near the line, embedded 2 m into the fluted walls (lips at z ~ +25
# and -25, +-1 m), so the haze has something to swallow and the drop has a scale.
LEDGES = [  # (x0, x1, y, wall sign: +1 south / -1 north, reach out of the wall)
    (-16, -3, -8.5, 1, 1.3), (5, 21, -16.0, 1, 1.0), (-9, 2, -27.0, 1, 1.6),
    (-22, -7, -11.5, -1, 1.2), (8, 17, -6.5, -1, 0.9), (2, 13, -21.0, -1, 1.4), (-30, -18, -32.0, -1, 1.5)]
node("Ledges", "CSGCombiner3D")
for i, (x0, x1, y, w, reach) in enumerate(LEDGES):
    face = w * (25.0 - 1.0 - reach)   # inner edge, ~1 m inside the nominal lip line
    zc = face + w * (reach + 2.0 + 1.0) / 2
    box(f"Ledge{i}", "Ledges", ((x0 + x1) / 2, y - 0.35, zc), (x1 - x0, 0.7, reach + 3.0), "icecrev")
    box(f"Lip{i}", "Ledges", ((x0 + x1) / 2, y - 0.75, zc + w * 0.3), (x1 - x0 - 1.0, 0.5, reach + 2.4), "icecrev", rot=(w * 12, 0, 0))

# ---- guideway ---------------------------------------------------------------------------------
GL = G_S - G_N
GC = (G_S + G_N) / 2
node("Guideway", "CSGCombiner3D")
for s, sx in (("W", -1), ("E", 1)):
    xc = sx * (G_IN + G_OUT) / 2
    box(f"Web{s}", "Guideway", (xc, (G_TOP + G_BOT) / 2, GC), (G_OUT - G_IN, G_TOP - G_BOT - 0.06, GL), "girder")
    box(f"TopFl{s}", "Guideway", (xc, G_TOP - 0.015, GC), (0.52, 0.03, GL), "girder")
    box(f"BotFl{s}", "Guideway", (xc, G_BOT + 0.015, GC), (0.52, 0.03, GL), "girder")
    # web stiffeners on the outer face every half panel
    n = int(GL / 3.0)
    for k in range(n + 1):
        z = G_N + 0.3 + k * (GL - 0.6) / n
        box(f"Stiff{s}{k}", "Guideway", (sx * (G_OUT + 0.035), (G_TOP + G_BOT) / 2, z), (0.07, G_TOP - G_BOT - 0.06, 0.025), "girder")

node("Rails", "CSGCombiner3D")
for s, sx in (("W", -1), ("E", 1)):
    box(f"Rail{s}", "Rails", (sx * RAIL_X, RAIL_TOP - 0.07, GC), (0.07, 0.14, GL), "rail")
    box(f"Sole{s}", "Rails", (sx * RAIL_X, G_TOP + 0.01, GC), (0.30, 0.02, GL), "rail")

# truss panel points: from the abutment face to the headwall
zs = [ABUT_FACE + (HEADWALL_FACE - ABUT_FACE) * i / NP for i in range(NP + 1)]
ys = [CH_END - CH_SAG * 4 * (i / NP) * (1 - i / NP) for i in range(NP + 1)]
zs[-1] = HEADWALL_FACE - 0.0   # lands on the headwall
node("Truss", "CSGCombiner3D")
node("Rods", "CSGCombiner3D")
for s, sx in (("W", -1), ("E", 1)):
    x = sx * RAIL_X
    for i in range(NP):
        member(f"Chord{s}{i}", "Truss", (x, ys[i], zs[i]), (x, ys[i + 1], zs[i + 1]), "girder", r=0.11, sides=10)
    for i in range(NP + 1):
        top = G_BOT
        member(f"Post{s}{i}", "Truss", (x, ys[i], zs[i]), (x, top, zs[i]), "girder", w=0.16)
        box(f"Gusset{s}{i}", "Truss", (x, ys[i], zs[i]), (0.04, 0.42, 0.42), "girder")
    for i in range(NP):
        if i < NP // 2:   # Pratt: diagonals fall toward mid-span
            a, b = (x, G_BOT, zs[i]), (x, ys[i + 1], zs[i + 1])
        else:
            a, b = (x, G_BOT, zs[i + 1]), (x, ys[i], zs[i])
        member(f"Diag{s}{i}", "Rods", a, b, "galv", r=0.035, sides=6)
# lateral ties between the two chords, and cross-frames between the girders
for i in range(1, NP):
    member(f"ChordTie{i}", "Truss", (-RAIL_X, ys[i], zs[i]), (RAIL_X, ys[i], zs[i]), "girder", r=0.06, sides=8)
    z = zs[i]
    box(f"XTop{i}", "Guideway", (0, G_TOP - 0.14, z), (2 * G_IN, 0.12, 0.12), "girder")
    box(f"XBot{i}", "Guideway", (0, G_BOT + 0.10, z), (2 * G_IN, 0.14, 0.14), "girder")
    member(f"XDiagA{i}", "Rods", (-G_IN, G_BOT + 0.17, z), (G_IN, G_TOP - 0.2, z), "galv", r=0.025, sides=6)
    member(f"XDiagB{i}", "Rods", (G_IN, G_BOT + 0.17, z), (-G_IN, G_TOP - 0.2, z), "galv", r=0.025, sides=6)
    # lower lateral bracing in the chord plane (a light X between ties)
    if i < NP - 1:
        a = (-RAIL_X, ys[i], zs[i]); b = (RAIL_X, ys[i + 1], zs[i + 1])
        member(f"LatA{i}", "Rods", a, b, "galv", r=0.02, sides=6)
        a = (RAIL_X, ys[i], zs[i]); b = (-RAIL_X, ys[i + 1], zs[i + 1])
        member(f"LatB{i}", "Rods", a, b, "galv", r=0.02, sides=6)
# end diaphragms over the bearings
box("DiaphN", "Guideway", (0, (G_TOP + G_BOT) / 2, G_N + 0.15), (2 * G_IN, G_TOP - G_BOT - 0.1, 0.03), "girder")
box("DiaphS", "Guideway", (0, (G_TOP + G_BOT) / 2, ABUT_FACE + 0.6), (2 * G_IN, G_TOP - G_BOT - 0.1, 0.03), "girder")

# marker lamps (emissive only): outer faces for the view from the sphere, inner faces for the floor glass
node("MarkerLamps", "CSGCombiner3D")
for i in range(1, NP):
    for s, sx in (("W", -1), ("E", 1)):
        box(f"Out{s}{i}", "MarkerLamps", (sx * (G_OUT + 0.08), G_BOT + 0.75, zs[i]), (0.05, 0.09, 0.09), "lamp")
        box(f"In{s}{i}", "MarkerLamps", (sx * (G_IN - 0.03), G_BOT + 0.75, zs[i]), (0.05, 0.07, 0.07), "lamp")

# ---- near abutment (on the south lip, under the collar) ----------------------------------------
node("Abutment", "CSGCombiner3D", use_collision="true")
AB_BOT = G_BOT - 3.84   # abutment footing, down the cliff face
box("Block", "Abutment", (0, (AB_BOT + G_BOT - 0.10) / 2, (ABUT_FACE + G_S) / 2), (2.9, G_BOT - 0.10 - AB_BOT, G_S - ABUT_FACE), "concrete")
box("Chamfer", "Abutment", (0, G_BOT - 0.12, ABUT_FACE + 0.05), (3.0, 0.2, 0.2), "concrete", rot=(45, 0, 0))
for s, sx in (("W", -1), ("E", 1)):
    box(f"Bearing{s}", "Abutment", (sx * RAIL_X, G_BOT - 0.05, (ABUT_FACE + G_S) / 2 + 0.1), (0.6, 0.1, 0.5), "rail")
    box(f"Plinth{s}", "Abutment", (sx * RAIL_X, G_BOT - 0.08, (ABUT_FACE + G_S) / 2 + 0.1), (0.8, 0.06, 0.6), "concrete")
node("AbutmentSteel", "CSGCombiner3D")
for s, sx in (("W", -1), ("E", 1)):
    box(f"FacePlate{s}", "AbutmentSteel", (sx * RAIL_X, (CH_END + G_BOT) / 2, ABUT_FACE + 0.02), (0.5, G_BOT - CH_END + 0.3, 0.04), "rail")

# ---- far headwall and portal frame --------------------------------------------------------------
node("Headwall", "CSGCombiner3D", use_collision="true")
hx0, hx1, hy0, hy1 = PORTAL["x0"] - 0.1, PORTAL["x1"] + 0.1, PORTAL["y0"] - 0.1, PORTAL["y1"] + 0.1
box("Slab", "Headwall", ((hx0 + hx1) / 2, (hy0 + hy1) / 2, HEADWALL_FACE - 0.4), (hx1 - hx0, hy1 - hy0, 0.8), "concrete")
node("FarRoomFace", "CSGBox3D", "Headwall", operation="2",
     position=V((FR_X0 + FR_X1) / 2, (FR_Y0 + FR_Y1) / 2, HEADWALL_FACE - 0.4),
     size=V(FR_X1 - FR_X0 - 0.02, FR_Y1 - FR_Y0 - 0.02, 1.0), material='ExtResource("concrete")')
# corbel carrying the girder ends
CB = G_BOT - 0.74   # corbel underside
box("Corbel", "Headwall", (0, (CB + G_BOT - 0.1) / 2, HEADWALL_FACE + 0.35), (3.4, G_BOT - 0.1 - CB, 0.7), "concrete")
box("CorbelChamfer", "Headwall", (0, CB, HEADWALL_FACE + 0.02), (3.4, 0.98, 0.98), "concrete", rot=(45, 0, 0))
node("HeadwallSteel", "CSGCombiner3D")
for s, sx in (("W", -1), ("E", 1)):
    box(f"Bearing{s}", "HeadwallSteel", (sx * RAIL_X, G_BOT - 0.05, HEADWALL_FACE + 0.35), (0.6, 0.1, 0.6), "rail")
    box(f"FacePlate{s}", "HeadwallSteel", (sx * RAIL_X, (CH_END + G_BOT) / 2, HEADWALL_FACE + 0.02), (0.5, G_BOT - CH_END + 0.3, 0.04), "rail")

# steel portal frame round the opening, standing proud of the ice plane
pz = DOCK_PLANE + 0.2
node("PortalFrame", "CSGCombiner3D", use_collision="true")
colh = PORTAL["y1"] - PORTAL["y0"] + 1.0
for s, x in (("W", PORTAL["x0"]), ("E", PORTAL["x1"])):
    box(f"Col{s}", "PortalFrame", (x, (PORTAL["y0"] + PORTAL["y1"]) / 2, pz), (0.36, colh, 0.40), "girder")
    box(f"Flange{s}", "PortalFrame", (x, (PORTAL["y0"] + PORTAL["y1"]) / 2, pz + 0.21), (0.56, colh, 0.03), "girder")
    box(f"FlangeB{s}", "PortalFrame", (x, (PORTAL["y0"] + PORTAL["y1"]) / 2, pz - 0.19), (0.56, colh, 0.03), "girder")
wspan = PORTAL["x1"] - PORTAL["x0"] + 0.56
xm = (PORTAL["x0"] + PORTAL["x1"]) / 2
for s, y in (("Head", PORTAL["y1"]), ("Sill", PORTAL["y0"])):
    box(f"Beam{s}", "PortalFrame", (xm, y, pz), (wspan, 0.44, 0.40), "girder")
    box(f"BeamFl{s}", "PortalFrame", (xm, y, pz + 0.21), (wspan, 0.58, 0.03), "girder")
for s, sx, x in (("W", 1, PORTAL["x0"]), ("E", -1, PORTAL["x1"])):
    a = (x + sx * 0.18, PORTAL["y1"] - 1.3, pz)
    b = (x + sx * 1.3, PORTAL["y1"] - 0.22, pz)
    member(f"Knee{s}", "PortalFrame", a, b, "girder", w=0.22)

# portal lamps: two downlights on the headwall either side of the car (cool, unshadowed)
for s, x in (("W", -2.6), ("E", 2.6)):
    y = 7.2
    node(f"PortalLamp{s}", "Node3D", position=V(x, y, HEADWALL_FACE), rotation_degrees=V(0, 180, 180),
         script='ExtResource("fixture")', kind='"sconce"', color="Color(0.84, 0.91, 1, 1)",
         energy="2.2", light_range="13.0", shadows="false", source_glow="1.2")
    node(f"PortalLampHood{s}", "CSGCombiner3D")
    box("Plate", f"PortalLampHood{s}", (x, y + 0.02, HEADWALL_FACE + 0.01), (0.34, 0.30, 0.02), "girder")
    box("Hood", f"PortalLampHood{s}", (x, y + 0.11, HEADWALL_FACE + 0.08), (0.30, 0.03, 0.16), "girder")
    for k, dx in enumerate((-0.07, 0.07)):
        box(f"Bar{k}", f"PortalLampHood{s}", (x + dx, y, HEADWALL_FACE + 0.13), (0.012, 0.20, 0.012), "rail")

# near-end floodlight on the abutment, throwing light out along the guideway into the storm
node("FloodHead", "CSGCombiner3D")
fl = (1.55, G_TOP + 0.30, ABUT_FACE + 0.35)   # on a post off the abutment, beside the east girder
box("Bracket", "FloodHead", (fl[0], (G_BOT - 0.1 + fl[1] - 0.1) / 2, fl[2]), (0.12, fl[1] - 0.1 - G_BOT + 0.1, 0.12), "rail")
node("Body", "CSGCylinder3D", "FloodHead", position=V(*fl), rotation_degrees=V(-80, 0, 0),
     radius="0.16", height="0.28", sides="14", material='ExtResource("girder")')
node("FloodLens", "MeshInstance3D", position=V(fl[0], fl[1] + 0.024, fl[2] - 0.142),
     rotation_degrees=V(-80, 0, 0), mesh='SubResource("lens_mesh")', material_override='SubResource("lens")',
     cast_shadow="0")
subs.append('[sub_resource type="CylinderMesh" id="lens_mesh"]\ntop_radius = 0.135\nbottom_radius = 0.135\nheight = 0.01\nradial_segments = 16')
node("Flood", "SpotLight3D", position=V(fl[0], fl[1] + 0.03, fl[2] - 0.18), rotation_degrees=V(-6, 4, 0),
     light_color="Color(0.85, 0.91, 1, 1)", light_energy="5.0", light_volumetric_fog_energy="1.6",
     spot_range="38.0", spot_angle="16.0", spot_angle_attenuation="0.7", shadow_enabled="false")

# outline beacons (cool, steady; read from the sphere and the far room's windows through the storm)
node("BeaconNear", None, inst="beacon", position=V(-1.3, G_TOP + 0.12, ABUT_FACE + 0.1))
node("BeaconFar", None, inst="beacon", position=V(PORTAL["x0"] + 0.05, PORTAL["y1"] + 0.38, DOCK_PLANE + 0.3))

# ---- the rail car ---------------------------------------------------------------------------
node("RailCar", None, inst="car", position=V(0, CAR_Y, CAR_A), travel=V(0, 0, TRAVEL),
     duration=f(DURATION), landing_a='NodePath("../../Observatory/ObsLandingA")')
node("CabinLight", None, "RailCar", color="Color(0.82, 0.9, 1, 1)", energy="0.5", source_glow="0.35")
# Indoors' probe blends its ambient override out over 0.25 m, so sized to the cabin it barely
# reached the walls (the cabin stayed as bright as the snow), and oversized it blacked out the car's
# outside. A second probe with no blend, just inside the shell's inner faces (walls |x| 1.095, ends
# |z| 1.737, floor 0, ceiling 2.41), gives the cabin its own dim cool ambient and leaves the outside alone.
node("CarIndoors", "Node3D", "RailCar", script='ExtResource("indoors")', size=V(2.3, 2.45, 3.5), daylight="0.3")
node("CabinAmbient", "ReflectionProbe", "RailCar", position=V(0, 1.21, 0), size=V(2.3, 2.5, 3.56),
     origin_offset=V(0, 0.4, 0), box_projection="true", interior="true", blend_distance="0.0",
     update_mode="0", ambient_mode="2", ambient_color="Color(0.62, 0.7, 0.8, 1)", ambient_color_energy="0.22",
     intensity="0.5")
node("RideSound", "Node3D", "RailCar", script='ExtResource("ride")', light='NodePath("../CabinLight")')
node("Wind", "AudioStreamPlayer3D", "RailCar/RideSound", position=V(0, 1.4, 0), stream='ExtResource("wind")',
     volume_db="-60.0", unit_size="4.0", max_distance="40.0")
node("Hail", "AudioStreamPlayer3D", "RailCar/RideSound", position=V(0, 2.2, 0), stream='ExtResource("hail")',
     volume_db="-60.0", unit_size="3.0", max_distance="30.0")
for s, x, yaw in (("W", -1.125, 90), ("E", 1.125, -90)):
    node(f"Frost{s}", "MeshInstance3D", "RailCar", position=V(x, 1.355, 0), rotation_degrees=V(0, yaw, 0),
         mesh='SubResource("frost_quad")', material_override='ExtResource("frost")', cast_shadow="0")
for s, z, yaw in (("A", 1.25, 180), ("B", -1.25, 0)):
    node(f"Grime{s}", "Decal", "RailCar", position=V(0, 0.05, z), rotation_degrees=V(0, yaw, 0),
         size=V(2.25, 0.3, 1.1), texture_albedo='ExtResource("grime")', albedo_mix="0.85",
         upper_fade="0.3", lower_fade="0.3", cull_mask="1")

# shots from inside the car (they ride with it; set CROSS_P in the dev place to park it mid-span)
car_shots = [
    ("CrossShotCarWest", (0.55, 1.62, 0.25), (-8, 90, 0), "west through the side glass: the crevasse wall running away"),
    ("CrossShotCarEast", (-0.55, 1.62, -0.25), (-8, -90, 0), "east through the side glass"),
    ("CrossShotCarFloor", (0.0, 1.62, 0.7), (-68, 0, 0), "down through the floor glass into the slot between the girders"),
    ("CrossShotCarFwd", (-0.8, 1.62, 1.25), (-4, -38, 0), "forward-right: the B bulkhead and the forward edge of the east glass"),
    ("CrossShotCarBack", (0.8, 1.62, -1.25), (-4, 142, 0), "back-left: the A bulkhead and the rear edge of the west glass"),
]
for name, pos, rot, note in car_shots:
    node(name, "Marker3D", "RailCar", position=V(*pos), rotation_degrees=V(*rot), script='ExtResource("marker")',
         note=f'"{note}"')

# ---- call boxes ---------------------------------------------------------------------------
if NEAR_CALLBOX: node("CallA", None, inst="callbox", position=V(NEAR_CALLBOX[0], CAR_Y + 1.15, NEAR_DOCK_FACE + NEAR_CALLBOX[1]), rotation_degrees=V(0, NEAR_CALLBOX[2], 0),
     car='NodePath("../RailCar")', dock='"A"')
node("CallB", None, inst="callbox", position=V(-1.25, CAR_Y + 1.15, DOCK_PLANE - FR_WALL), rotation_degrees=V(0, 180, 0),
     car='NodePath("../RailCar")', dock='"B"')

# ---- walk route ---------------------------------------------------------------------------
wps = [
    ("CrossWp1000Board", (0, CAR_Y, CAR_A + 0.15), 1000, True),
    ("CrossWp1001Arrive", (0.3, CAR_Y, DOCK_PLANE - 0.7), 1001, False),
    ("CrossWp1200Board", (0, CAR_Y, CAR_B - 0.15), 1200, True),
    ("CrossWp1201Arrive", (0.6, CAR_Y, NEAR_DOCK_FACE + 1.3), 1201, False),
]
for name, pos, order, ride in wps:
    props = {"position": V(*pos), "script": 'ExtResource("marker")', "kind": '"waypoint"', "order": str(order)}
    if ride:
        props["metadata/ride_car"] = 'NodePath("../RailCar")'
    node(name, "Marker3D", **props)

# ---- static shots -------------------------------------------------------------------------
shots = [
    ("CrossShotFromSphere", (4.2, CAR_Y + 1.62, 29.6), (-0.6, CAR_Y + 0.2, 12), "from the dome floor: the car at its dock, the guideway going out into the storm"),
    ("CrossShotSpan", (24, 1.4, 29), (0, -2.0, 2), "from the south rim: the span, slender over the gap"),
    ("CrossShotAbutment", (3.6, 1.0, 24.0), (0, -1.6, 18), "the near abutment, girders and the first truss panel"),
    ("CrossShotPortal", (6.5, CAR_Y + 1.8, -11.0), (1.0, CAR_Y + 0.5, -25), "the far portal from mid-span: headwall, frame, the far room's face"),
    ("CrossShotDown", (2.6, CAR_Y + 1.2, 2.0), (0.4, -24, -3), "down past the truss into the crevasse"),
    ("CrossShotCliffEast", (1.4, CAR_Y + 1.62, 0), (60, 1, -20), "along the crevasse east from mid-span (R16: cliff wraps the end)"),
]
for name, pos, aim, note in shots:
    node(name, "Marker3D", position=V(*pos), script='ExtResource("marker")', aim="true", aim_at=V(*aim),
         note=f'"{note}"')

header = f"""; Crossing wing (2026-12-06): crevasse with its north ice cliff, the guideway (twin box girders over
; an underslung fish-belly truss, slot between the girders open), near abutment, far headwall and steel
; portal round the far room's face, the rail car and its ride sound, call boxes, waypoints and shots.
; Frame: master - (0, 0, -116), translation only. Written by places/as-crossing/author_crossing.py.
; Car: origin dock A z {CAR_A} (master {CAR_A - 116:.2f}), dock B z {CAR_B} (master {CAR_B - 116:.2f}),
; travel {TRAVEL:.2f} m in {DURATION:.0f} s. Rail head y {RAIL_TOP}, girders |x| {G_IN}..{G_OUT}, y {G_BOT}..{G_TOP}.
; landing_a points at ../../Observatory/ObsLandingA (the observatory wing instanced as "Observatory").
"""
nsteps = len(ext) + len(subs) + 1
out = [header + f"[gd_scene load_steps={nsteps} format=3]", ""] + ext + [""]
out += [s + "\n" for s in subs]
out += lines
with open(OUT + ".tmp", "w") as fh:
    fh.write("\n".join(out) + "\n")
os.replace(OUT + ".tmp", OUT)
print("wrote", OUT, "nodes:", sum(1 for l in lines if l.startswith("[node")))
