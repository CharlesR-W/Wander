#!/usr/bin/env python3
"""Writes places/arctic-station/wings/far_room.tscn (far room v4). Edit this, then re-run:
    python3 places/as-far-room/far_room_scene.py
Hand edits to the .tscn are overwritten. Coordinates are in the wing frame (see HEADER)."""
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "arctic-station/wings/far_room.tscn"

# ---- dimensions (wing frame) ------------------------------------------------------------
IW, ID, IH, T = 8.2, 6.0, 3.8, 0.3       # interior width/depth/height, wall thickness
X0, X1 = -IW / 2, IW / 2                  # interior x
ZS, ZN = -T, -T - ID                      # interior south face z (-0.3), north face (-6.3)
ZC = (ZS + ZN) / 2                        # -3.3
WIN_X = (-2.6, 2.6)                       # window centres
WIN_W, SILL, HEAD = 1.5, 0.6, 3.1
TR_SILL = 2.45                            # door transom light 2.45..3.1
GLASS_Z = -0.1
FR = 0.05                                 # frame face width
FD = 0.07                                 # frame depth
LIGHT_COLOR = "Color(1, 0.93, 0.85, 1)"

HEADER = f"""; Far Room wing (v4, 2026-12-06). Written by places/as-far-room/far_room_scene.py: edit that and re-run it.
; Frame: origin = centre of the dock doorway threshold on the OUTER face of the south wall (the
; docking plane), floor level; +X east, +Y up, the room extends toward -Z.
; Dock doorway: 1.8 w x 2.2 h at x = 0 through the {T} m south wall (z 0 .. -{T}), glazed transom over it.
; Interior: x {X0}..{X1}, z {ZS}..{ZN}, y 0..{IH} ({IW} x {ID} x {IH} m); outside {IW+2*T:.1f} x {ID+2*T:.1f} x {IH+2*T:.1f} (y -{T}..{IH+T}).
; South wall: two windows {WIN_W} x {HEAD-SILL} (sill {SILL}, head {HEAD}) centred at x {WIN_X[0]} and {WIN_X[1]},
; storm glass (materials/fr_glass.gdshader: rime, frozen pellets, hail ticks). No other openings;
; the north wall is plain plaster and stays blank.
; The south outer face (white steel cladding) is exposed in the crevasse portal; everything else is buried.
; DockStub is a placeholder car vestibule (z 0..+1.5): delete it when the real rail car docks."""

ext = []      # (type, path, id)
subs = []     # text blocks
nodes = []    # text blocks


def E(id_, type_, path):
    ext.append((type_, path, id_))


def v3(v):
    return "Vector3(%s)" % ", ".join(_f(x) for x in v)


def _f(x):
    s = ("%.4f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def node(name, type_=None, parent=".", props=None, instance=None, groups=None):
    head = f'[node name="{name}"'
    if type_:
        head += f' type="{type_}"'
    head += f' parent="{parent}"' if parent is not None else ""
    if instance:
        head += f' instance=ExtResource("{instance}")'
    if groups:
        head += " groups=[%s]" % ", ".join(f'"{g}"' for g in groups)
    head += "]"
    lines = [head]
    for k, v in (props or {}).items():
        lines.append(f"{k} = {v}")
    nodes.append("\n".join(lines))


def box(name, parent, pos, size, mat, op=None, **kw):
    p = {"position": v3(pos)}
    if op == "sub":
        p["operation"] = "2"
    p["size"] = v3(size)
    if mat:
        p["material"] = f'ExtResource("{mat}")'
    p.update(kw)
    node(name, "CSGBox3D", parent, p)


def cyl(name, parent, pos, r, h, mat, rot=None, sides=12, op=None, **kw):
    p = {"position": v3(pos)}
    if rot:
        p["rotation_degrees"] = v3(rot)
    if op == "sub":
        p["operation"] = "2"
    p.update({"radius": _f(r), "height": _f(h), "sides": str(sides)})
    if mat:
        p["material"] = f'ExtResource("{mat}")'
    p.update(kw)
    node(name, "CSGCylinder3D", parent, p)


def combiner(name, parent=".", shadows=True, collision=False, pos=None):
    p = {}
    if pos:
        p["position"] = v3(pos)
    if not shadows:
        p["cast_shadow"] = "0"
    if collision:
        p["use_collision"] = "true"
    node(name, "CSGCombiner3D", parent, p)


def solid(name, parent, pos, size):
    """StaticBody3D with one box collider."""
    sid = f"shape_{name.lower()}"
    subs.append(f'[sub_resource type="BoxShape3D" id="{sid}"]\nsize = {v3(size)}')
    node(name, "StaticBody3D", parent, {"position": v3(pos)})
    node("Shape", "CollisionShape3D", f"{parent}/{name}" if parent != "." else name,
         {"shape": f'SubResource("{sid}")'})


# ---- resources ---------------------------------------------------------------------------
M = "res://places/arctic-station/materials/"
E("room", "Script", "res://core/kit/room.gd")
E("fixture", "Script", "res://core/kit/fixture.gd")
E("marker", "Script", "res://core/kit/markers.gd")
E("zone", "Script", "res://core/kit/ambient_zone.gd")
E("indoors", "Script", "res://core/kit/indoors.gd")
E("door", "Script", "res://core/kit/door.gd")
E("book", "Script", "res://core/kit/book_prop.gd")
E("hvac", "AudioStream", "res://assets/shared/audio/ambience/arctic_hvac_soft.ogg")
E("fridgehum", "AudioStream", "res://assets/shared/audio/ambience/arctic_fridge_hum.ogg")
E("hail", "AudioStream", "res://assets/shared/audio/ambience/arctic_hail_on_glass.ogg")
E("switch", "PackedScene", "res://assets/shared/props/light_switch.tscn")
E("chair", "PackedScene", "res://assets/shared/props/reading_chair.tscn")
E("table", "PackedScene", "res://assets/shared/props/reading_table.tscn")
E("stormlight", "Script", "res://places/arctic-station/props/fr_storm_light.gd")
E("cookie", "Texture2D", "res://places/arctic-station/materials/fr_window_cookie.png")
E("mug", "PackedScene", "res://assets/library/models/arctic_white_mug/arctic_white_mug.gltf")
E("steel", "Material", "res://assets/shared/materials/white_steel.tres")
E("car_floor", "Material", "res://assets/library/textures/Rubber001/Rubber001.tres")
E("snow", "Material", "res://assets/shared/materials/snow.tres")
E("terrazzo", "Material", M + "fr_terrazzo.tres")
E("terrazzo_dark", "Material", M + "fr_terrazzo_dark.tres")
E("plaster", "Material", M + "fr_plaster.tres")
E("ceiling", "Material", M + "fr_ceiling_plaster.tres")
E("oak", "Material", M + "fr_oak.tres")
E("frame", "Material", M + "fr_frame.tres")
E("glass", "Material", M + "fr_glass.tres")
E("lacquer", "Material", M + "fr_lacquer.tres")
E("ss", "Material", M + "fr_steel.tres")
E("board", "Material", M + "fr_whiteboard.tres")
E("cabglass", "Material", M + "fr_cab_glass.tres")
E("enamel", "Material", M + "fr_radiator.tres")
E("plastic", "Material", M + "fr_white_plastic.tres")
E("grey", "Material", M + "fr_grey_plastic.tres")
E("rubber", "Material", M + "fr_dark_gap.tres")
E("tread", "Material", M + "fr_tread.tres")
E("birch", "Material", M + "fr_birch.tres")

node("FarRoom", "Node3D", parent=None)

# ---- shell -------------------------------------------------------------------------------
openings = [{"wall": "s", "at": 0.0, "w": 1.8, "h": 2.2, "frame": False},
            {"wall": "s", "at": 0.0, "w": 1.8, "h": HEAD - TR_SILL, "sill": TR_SILL, "frame": False}]
for x in WIN_X:
    openings.append({"wall": "s", "at": x, "w": WIN_W, "h": HEAD - SILL, "sill": SILL, "frame": False})


def gd_dict(d):
    parts = []
    for k, v in d.items():
        if isinstance(v, bool):
            vs = "true" if v else "false"
        elif isinstance(v, str):
            vs = f'"{v}"'
        else:
            vs = _f(v)
        parts.append(f'"{k}": {vs}')
    return "{" + ", ".join(parts) + "}"


node("Room", "Node3D", ".", {
    "script": 'ExtResource("room")',
    "position": v3((0, 0, ZC)),
    "size": v3((IW, IH, ID)),
    "thickness": _f(T),
    "openings": "[" + ", ".join(gd_dict(o) for o in openings) + "]",
    "floor_material": 'ExtResource("terrazzo")',
    "wall_material": 'ExtResource("plaster")',
    "ceiling_material": 'ExtResource("ceiling")',
    "trim_material": 'ExtResource("terrazzo_dark")',
    "baseboard_height": "0.12",
    "frame_width": "0.05",
    "footstep": '"tile"',
})

# cornice: two plaster steps round the ceiling
combiner("Cornice", shadows=False)
for i, (h, d) in enumerate([(0.14, 0.045), (0.045, 0.1)]):
    y = IH - h / 2
    box(f"N{i}", "Cornice", (0, y, ZN + d / 2), (IW, h, d), "ceiling")
    box(f"S{i}", "Cornice", (0, y, ZS - d / 2), (IW, h, d), "ceiling")
    box(f"E{i}", "Cornice", (X1 - d / 2, y, ZC), (d, h, ID), "ceiling")
    box(f"W{i}", "Cornice", (X0 + d / 2, y, ZC), (d, h, ID), "ceiling")

# exterior: white steel cladding on the south face, with reveals and sills
combiner("Cladding")
box("Face", "Cladding", (0, IH / 2, 0.001), (IW + 2 * T, IH + 2 * T, 0.01), "steel")
box("HoleDoor", "Cladding", (0, 1.1, 0), (1.8, 2.2, 0.1), None, op="sub")
box("HoleTransom", "Cladding", (0, (TR_SILL + HEAD) / 2, 0), (1.8, HEAD - TR_SILL, 0.1), None, op="sub")
for i, x in enumerate(WIN_X):
    box(f"Hole{i}", "Cladding", (x, (SILL + HEAD) / 2, 0), (WIN_W, HEAD - SILL, 0.1), None, op="sub")
for i, x in enumerate(WIN_X):
    hw = WIN_W / 2
    box(f"RevealW{i}", "Cladding", (x - hw + 0.004, (SILL + HEAD) / 2, -0.035), (0.008, HEAD - SILL, 0.07), "steel")
    box(f"RevealE{i}", "Cladding", (x + hw - 0.004, (SILL + HEAD) / 2, -0.035), (0.008, HEAD - SILL, 0.07), "steel")
    box(f"RevealHead{i}", "Cladding", (x, HEAD - 0.004, -0.035), (WIN_W, 0.008, 0.07), "steel")
    box(f"Flashing{i}", "Cladding", (x, SILL + 0.005, -0.01), (WIN_W + 0.1, 0.01, 0.12), "steel")
for nm, (x, w) in {"TrW": (-0.896, 0.008), "TrE": (0.896, 0.008)}.items():
    box(nm, "Cladding", (x, (TR_SILL + HEAD) / 2, -0.035), (w, HEAD - TR_SILL, 0.07), "steel")

# terrazzo floor border: a darker 0.3 m band round the walls (3 mm proud, visual only)
combiner("FloorBorder", shadows=False)
BB = 0.3
box("BandN", "FloorBorder", (0, 0.0015, ZN + BB / 2), (IW, 0.003, BB), "terrazzo_dark")
box("BandS", "FloorBorder", (0, 0.0015, ZS - BB / 2), (IW, 0.003, BB), "terrazzo_dark")
box("BandE", "FloorBorder", (X1 - BB / 2, 0.0015, ZC), (BB, 0.003, ID - 2 * BB), "terrazzo_dark")
box("BandW", "FloorBorder", (X0 + BB / 2, 0.0015, ZC), (BB, 0.003, ID - 2 * BB), "terrazzo_dark")
box("DoorGap", "FloorBorder", (0, 0.0015, ZS - BB / 2), (1.8, 0.01, BB + 0.01), None, op="sub")

# pilasters on the south wall's inner piers (the bones of a loggia that was glazed in), white like the
# cornice, on terrazzo bases
# The north wall repeats them, so the blank wall reads as part of the same order (built, finished, left
# plain) rather than as a wall nobody got round to; no panel or feature between them.
combiner("Pilasters")
for j, (zw, d) in enumerate(((ZS, -1), (ZN, 1))):
    for i, x in enumerate((-1.375, 1.375)):
        k = f"{i}" if j == 0 else f"N{i}"
        box(f"Shaft{k}", "Pilasters", (x, IH / 2, zw + d * 0.03), (0.42, IH, 0.06), "ceiling")
        box(f"Base{k}", "Pilasters", (x, 0.07, zw + d * 0.04), (0.46, 0.14, 0.08), "terrazzo_dark")
        box(f"Cap{k}", "Pilasters", (x, IH - 0.24, zw + d * 0.045), (0.48, 0.06, 0.09), "ceiling")

# snow lodged on the outer sills
combiner("SillSnow", shadows=False)
for i, x in enumerate(WIN_X):
    box(f"Bed{i}", "SillSnow", (x, SILL + 0.03, -0.02), (WIN_W - 0.02, 0.04, 0.09), "snow")
    for j, (dx, r) in enumerate([(-0.52, 0.05), (-0.18, 0.035), (0.08, 0.055), (0.41, 0.04), (0.62, 0.05)]):
        cyl(f"Lump{i}{j}", "SillSnow", (x + dx * (1 if i else -1), SILL + 0.045, -0.035), r, 0.22 + r,
            "snow", rot=(0, 0, 90), sides=8)

# ---- windows: frames, glass, sills, radiators ---------------------------------------------
combiner("WindowFrames")


def frame_rect(prefix, cx, y0, y1, w, mull=True, transom=None):
    hw = w / 2
    yc, h = (y0 + y1) / 2, y1 - y0
    box(f"{prefix}L", "WindowFrames", (cx - hw + FR / 2, yc, GLASS_Z), (FR, h, FD), "frame")
    box(f"{prefix}R", "WindowFrames", (cx + hw - FR / 2, yc, GLASS_Z), (FR, h, FD), "frame")
    box(f"{prefix}B", "WindowFrames", (cx, y0 + FR / 2, GLASS_Z), (w, FR, FD), "frame")
    box(f"{prefix}T", "WindowFrames", (cx, y1 - FR / 2, GLASS_Z), (w, FR, FD), "frame")
    if mull:
        box(f"{prefix}M", "WindowFrames", (cx, yc, GLASS_Z), (0.04, h, FD * 0.9), "frame")
    if transom:
        box(f"{prefix}X", "WindowFrames", (cx, transom, GLASS_Z), (w, 0.045, FD * 0.9), "frame")


def pane(name, x0, x1, y0, y1):
    w, h = x1 - x0, y1 - y0
    mid = f"pane_{name.lower()}"
    subs.append(f'[sub_resource type="QuadMesh" id="{mid}"]\nsize = Vector2({_f(w)}, {_f(h)})')
    node(name, "MeshInstance3D", "Glass", {
        "position": v3(((x0 + x1) / 2, (y0 + y1) / 2, GLASS_Z)),
        "cast_shadow": "0",
        "instance_shader_parameters/pane_size": f"Vector2({_f(w)}, {_f(h)})",
        "mesh": f'SubResource("{mid}")',
        "surface_material_override/0": 'ExtResource("glass")',
    })


node("Glass", "Node3D")
for i, x in enumerate(WIN_X):
    tr = 2.38
    frame_rect(f"W{i}", x, SILL, HEAD, WIN_W, transom=tr)
    hw = WIN_W / 2
    for side, (a, b) in enumerate([(x - hw + FR, x - 0.02), (x + 0.02, x + hw - FR)]):
        pane(f"Pane{i}{side}L", a, b, SILL + FR, tr - 0.0225)
        pane(f"Pane{i}{side}U", a, b, tr + 0.0225, HEAD - FR)
frame_rect("Tr", 0, TR_SILL, HEAD, 1.8)
for side, (a, b) in enumerate([(-0.9 + FR, -0.02), (0.02, 0.9 - FR)]):
    pane(f"PaneTr{side}", a, b, TR_SILL + FR, HEAD - FR)

combiner("Sills")
for i, x in enumerate(WIN_X):
    z0, z1 = GLASS_Z - FD / 2, ZS - 0.03
    box(f"Sill{i}", "Sills", (x, SILL, (z0 + z1) / 2), (WIN_W + 0.1, 0.04, z0 - z1), "terrazzo_dark")

# radiators under the windows: slim enamelled panels on two pipes
combiner("Radiators")
for i, x in enumerate(WIN_X):
    rz = ZS - 0.085
    box(f"Panel{i}", "Radiators", (x, 0.36, rz), (1.1, 0.4, 0.05), "enamel")
    box(f"Grille{i}", "Radiators", (x, 0.563, rz), (1.08, 0.006, 0.045), "grey")
    for k in range(10):
        box(f"Rib{i}{k}", "Radiators", (x - 0.495 + k * 0.11, 0.36, rz + 0.027), (0.05, 0.38, 0.006), "enamel")
    for j, dx in enumerate((-0.6, 0.6)):
        cyl(f"Pipe{i}{j}", "Radiators", (x + dx * 0.95, 0.09, rz), 0.011, 0.18, "enamel", sides=8)
        cyl(f"Tail{i}{j}", "Radiators", (x + dx * 0.95 - (0.02 if dx > 0 else -0.02), 0.19, rz), 0.013, 0.04, "enamel", rot=(0, 0, 90), sides=8)
    cyl(f"Valve{i}", "Radiators", (x + 0.57, 0.24, rz), 0.022, 0.07, "plastic", sides=12)

# ---- dock doorway reveal (as v3, for the 0.3 wall) -----------------------------------------
combiner("DockReveal")
box("LinerW", "DockReveal", (-0.894, 1.1, -T / 2), (0.012, 2.2, T), "steel")
box("ArchW", "DockReveal", (-0.9215, 1.1275, -T - 0.01), (0.067, 2.255, 0.02), "steel")
box("SealW", "DockReveal", (-0.88, 1.1, -0.012), (0.018, 2.2, 0.024), "rubber")
box("LinerE", "DockReveal", (0.894, 1.1, -T / 2), (0.012, 2.2, T), "steel")
box("ArchE", "DockReveal", (0.9215, 1.1275, -T - 0.01), (0.067, 2.255, 0.02), "steel")
box("SealE", "DockReveal", (0.88, 1.1, -0.012), (0.018, 2.2, 0.024), "rubber")
box("LinerHead", "DockReveal", (0, 2.194, -T / 2), (1.8, 0.012, T), "steel")
box("ArchHead", "DockReveal", (0, 2.2275, -T - 0.01), (1.91, 0.055, 0.02), "steel")
box("SealHead", "DockReveal", (0, 2.18, -0.012), (1.78, 0.018, 0.024), "rubber")
box("Threshold", "DockReveal", (0, 0.003, -T / 2 - 0.01), (1.776, 0.006, T + 0.02), "tread")
box("TransomSill", "DockReveal", (0, TR_SILL, (GLASS_Z - FD / 2 + ZS - 0.02) / 2), (1.82, 0.03, (GLASS_Z - FD / 2) - (ZS - 0.02)), "terrazzo_dark")

# light switch on the pier east of the door, between the door trim (to 0.955) and the pilaster (from 1.165)
box("SwitchBox", ".", (1.03, 1.2, ZS - 0.016), (0.078, 0.1, 0.032), "grey")
node("Switch", None, ".", {"position": v3((1.03, 1.2, ZS - 0.032)), "rotation_degrees": v3((0, 180, 0)),
                           "fixture_group": '&"far_room_lights"'}, instance="switch")

# ---- light: two opal pendants on the room's axis ------------------------------------------
combiner("PendantRods", shadows=False)
# placed for the furniture (over the table, in front of the counter), not on the axis: centred on the
# north wall they framed it like a gallery wall
# the table pendant is the room's one real light (shadowed); the kitchen one is a dimmer companion
for i, (px, z, en, sh) in enumerate(((-2.55, -3.55, 1.6, "true"), (2.0, -3.4, 0.8, "false"))):
    yb = 3.03                 # dome sits up inside a white enamel cone shade (mouth at 2.95)
    cyl(f"Rod{i}", "PendantRods", (px, (yb + IH) / 2, z), 0.007, IH - yb, "frame", sides=8)
    node(f"Shade{i}", "CSGCylinder3D", "PendantRods", {"position": v3((px, 3.04, z)), "radius": "0.19",
         "height": "0.18", "sides": "24", "cone": "false", "material": 'ExtResource("lacquer")'})
    node(f"ShadeHollow{i}", "CSGCylinder3D", "PendantRods", {"position": v3((px, 3.025, z)), "operation": "2",
         "radius": "0.18", "height": "0.17", "sides": "24"})
    node(f"ShadeCap{i}", "CSGCylinder3D", "PendantRods", {"position": v3((px, 3.14, z)), "radius": "0.07",
         "height": "0.04", "sides": "16", "material": 'ExtResource("lacquer")'})
    cyl(f"Rose{i}", "PendantRods", (px, IH - 0.012, z), 0.06, 0.024, "ceiling", sides=16)
    node(f"Pendant{i}", "Node3D", ".", {
        "script": 'ExtResource("fixture")', "position": v3((px, yb, z)),
        "kind": '"dome"', "color": LIGHT_COLOR, "energy": str(en), "light_range": "5.0",
        "source_glow": "0.45", "shadows": sh, "dome_diameter": "0.3", "power_children": "true"},
         groups=["far_room_lights"])
    # floor bounce: the lit terrazzo throws a little warm-grey light back onto the walls
    if i == 0:
      node("Bounce", "OmniLight3D", f"Pendant{i}", {"position": v3((0, -2.5, 0)), "light_color": "Color(0.92, 0.88, 0.82, 1)",
                                                  "light_energy": "0.14", "light_specular": "0.0", "omni_range": "4.5",
                                                  "omni_attenuation": "0.8"})

# smoke detector
cyl("Detector", ".", (1.6, IH - 0.02, -3.3), 0.055, 0.04, "plastic", sides=16)

# ---- kitchenette on the east wall ---------------------------------------------------------
KX = X1 - 0.6            # counter front x (3.5)
FZ0, FZ1 = -1.25, -1.85  # fridge z span
CZ0, CZ1 = FZ1, -4.25    # counter z span: fridge, sink, four units
combiner("Kitchen", collision=True)
# base units
box("Plinth", "Kitchen", (X1 - 0.3, 0.05, (CZ0 + CZ1) / 2), (0.54, 0.1, CZ0 - CZ1), "rubber")
box("Units", "Kitchen", (X1 - 0.3, 0.48, (CZ0 + CZ1) / 2), (0.58, 0.76, CZ0 - CZ1 - 0.004), "lacquer")
ndoor = 4
dw = (CZ0 - CZ1) / ndoor
for k in range(1, ndoor):
    box(f"Gap{k}", "Kitchen", (X1 - 0.59, 0.48, CZ0 - k * dw), (0.03, 0.74, 0.005), "rubber", op="sub")
for k in range(ndoor):
    zc = CZ0 - (k + 0.5) * dw
    hz = zc + (dw / 2 - 0.05) * (1 if k % 2 else -1)
    box(f"Pull{k}", "Kitchen", (KX + 0.012, 0.8, hz), (0.024, 0.14, 0.012), "ss")
box("Top", "Kitchen", (X1 - 0.31, 0.88, (CZ0 + CZ1) / 2), (0.62, 0.04, CZ0 - CZ1), "oak")
box("Upstand", "Kitchen", (X1 - 0.006, 0.95, (CZ0 + CZ1) / 2), (0.012, 0.1, CZ0 - CZ1), "oak")
SZ = -2.5                # sink centre z
box("SinkCut", "Kitchen", (X1 - 0.3, 0.86, SZ), (0.4, 0.1, 0.5), None, op="sub")
box("SinkBowl", "Kitchen", (X1 - 0.3, 0.78, SZ), (0.42, 0.2, 0.52), "ss")
box("SinkHollow", "Kitchen", (X1 - 0.3, 0.81, SZ), (0.38, 0.2, 0.46), None, op="sub")
cyl("Drain", "Kitchen", (X1 - 0.3, 0.699, SZ), 0.03, 0.004, "rubber", sides=12)
# mixer tap
cyl("TapBase", "Kitchen", (X1 - 0.07, 0.915, SZ), 0.024, 0.03, "ss", sides=12)
cyl("TapStem", "Kitchen", (X1 - 0.07, 1.06, SZ), 0.014, 0.28, "ss", sides=12)
cyl("TapSpout", "Kitchen", (X1 - 0.17, 1.19, SZ), 0.011, 0.2, "ss", rot=(0, 0, 90), sides=12)
cyl("TapNose", "Kitchen", (X1 - 0.265, 1.165, SZ), 0.011, 0.05, "ss", sides=12)
box("TapLever", "Kitchen", (X1 - 0.07, 1.215, SZ + 0.04), (0.012, 0.012, 0.09), "ss")

# fridge: carcass with an empty white cavity; the door is a hinged door (door.gd) you can open
combiner("FridgeBody", collision=True)
FH = 1.78
box("Shell", "FridgeBody", (X1 - 0.33, FH / 2, (FZ0 + FZ1) / 2), (0.62, FH, FZ0 - FZ1), "lacquer")
box("Cavity", "FridgeBody", (X1 - 0.33 - 0.04, 0.12 + (FH - 0.2) / 2, (FZ0 + FZ1) / 2), (0.56, FH - 0.2, FZ0 - FZ1 - 0.08), "plastic", op="sub")
for k, y in enumerate((0.52, 0.9, 1.28)):
    box(f"Shelf{k}", "FridgeBody", (X1 - 0.36, y, (FZ0 + FZ1) / 2), (0.5, 0.008, FZ0 - FZ1 - 0.08), "cabglass")
    box(f"ShelfLip{k}", "FridgeBody", (KX - 0.0 + 0.04, y, (FZ0 + FZ1) / 2), (0.012, 0.02, FZ0 - FZ1 - 0.08), "plastic")
box("Crisper", "FridgeBody", (X1 - 0.36, 0.25, (FZ0 + FZ1) / 2), (0.48, 0.22, FZ0 - FZ1 - 0.1), "cabglass")
box("Lamp", "FridgeBody", (X1 - 0.1, FH - 0.14, (FZ0 + FZ1) / 2), (0.06, 0.02, 0.18), "plastic")
box("Kick", "FridgeBody", (KX - 0.02 + 0.015, 0.05, (FZ0 + FZ1) / 2), (0.01, 0.1, FZ0 - FZ1 - 0.02), "rubber")

subs.append('[sub_resource type="BoxMesh" id="fridge_door"]\nsize = Vector3(0.05, %s, %s)' % (_f(FH - 0.1), _f(FZ0 - FZ1 - 0.006)))
subs.append('[sub_resource type="BoxMesh" id="fridge_handle"]\nsize = Vector3(0.025, 0.42, 0.02)')
subs.append('[sub_resource type="BoxMesh" id="fridge_gasket"]\nsize = Vector3(0.012, %s, %s)' % (_f(FH - 0.14), _f(FZ0 - FZ1 - 0.05)))
subs.append('[sub_resource type="BoxShape3D" id="fridge_door_shape"]\nsize = Vector3(0.05, %s, %s)' % (_f(FH - 0.1), _f(FZ0 - FZ1 - 0.006)))
HX = X1 - 0.64          # door's inner face x (front of carcass)
node("FridgeDoor", "Node3D", ".", {"script": 'ExtResource("door")', "position": v3((HX, 0, FZ0 - 0.003)),
                                   "prompt": '"Open"', "open_angle": "105.0", "duration": "0.9"})
node("Leaf", "AnimatableBody3D", "FridgeDoor", {"sync_to_physics": "false"})
node("Mesh", "MeshInstance3D", "FridgeDoor/Leaf", {"position": v3((-0.025, 0.1 + (FH - 0.1) / 2, -(FZ0 - FZ1) / 2)),
                                                    "mesh": 'SubResource("fridge_door")', "surface_material_override/0": 'ExtResource("lacquer")'})
node("Gasket", "MeshInstance3D", "FridgeDoor/Leaf", {"position": v3((0.004, 0.1 + (FH - 0.1) / 2, -(FZ0 - FZ1) / 2)),
                                                      "mesh": 'SubResource("fridge_gasket")', "surface_material_override/0": 'ExtResource("grey")'})
node("Handle", "MeshInstance3D", "FridgeDoor/Leaf", {"position": v3((-0.065, 1.15, -(FZ0 - FZ1) + 0.06)),
                                                      "mesh": 'SubResource("fridge_handle")', "surface_material_override/0": 'ExtResource("ss")'})
node("Shape", "CollisionShape3D", "FridgeDoor/Leaf", {"position": v3((-0.025, 0.1 + (FH - 0.1) / 2, -(FZ0 - FZ1) / 2)),
                                                       "shape": 'SubResource("fridge_door_shape")'})
node("FridgeHum", "AudioStreamPlayer3D", ".", {"position": v3((X1 - 0.3, 0.3, (FZ0 + FZ1) / 2)),
                                               "stream": 'ExtResource("fridgehum")', "volume_db": "-17.0",
                                               "unit_size": "1.2", "max_distance": "10.0", "autoplay": "true"})

# wall cupboard over the sink: glazed doors, four mugs on the bottom shelf, the upper shelf empty
UZ0, UZ1 = SZ + 0.5, SZ - 0.5
UY0, UY1 = 1.45, 2.15
UD = 0.33
combiner("Cupboard")
box("Carcass", "Cupboard", (X1 - UD / 2, (UY0 + UY1) / 2, (UZ0 + UZ1) / 2), (UD, UY1 - UY0, UZ0 - UZ1), "lacquer")
box("Inside", "Cupboard", (X1 - UD / 2 - 0.03, (UY0 + UY1) / 2, (UZ0 + UZ1) / 2), (UD - 0.02, UY1 - UY0 - 0.036, UZ0 - UZ1 - 0.036), "birch", op="sub")
box("Shelf", "Cupboard", (X1 - UD / 2 + 0.01, 1.8, (UZ0 + UZ1) / 2), (UD - 0.04, 0.018, UZ0 - UZ1 - 0.03), "birch")
UX = X1 - UD - 0.01      # door plane
for k, (za, zb) in enumerate([(UZ0, (UZ0 + UZ1) / 2 + 0.002), ((UZ0 + UZ1) / 2 - 0.002, UZ1)]):
    zc, w = (za + zb) / 2, za - zb
    pre = f"Door{k}"
    for nm, pos, sz in [("L", (UX, (UY0 + UY1) / 2, za - 0.02), (0.02, UY1 - UY0, 0.04)),
                        ("R", (UX, (UY0 + UY1) / 2, zb + 0.02), (0.02, UY1 - UY0, 0.04)),
                        ("B", (UX, UY0 + 0.02, zc), (0.02, 0.04, w)),
                        ("T", (UX, UY1 - 0.02, zc), (0.02, 0.04, w))]:
        box(pre + nm, "Cupboard", pos, sz, "lacquer")
    box(pre + "Glass", "Cupboard", (UX + 0.002, (UY0 + UY1) / 2, zc), (0.004, UY1 - UY0 - 0.08, w - 0.08), "cabglass")
    box(pre + "Knob", "Cupboard", (UX - 0.018, UY0 + 0.07, zb + 0.05 if k == 0 else za - 0.05), (0.016, 0.016, 0.016), "ss")
for k in range(4):
    node(f"Mug{k}", None, ".", {"position": v3((X1 - 0.17, UY0 + 0.018 + 0.011 * 0.97, UZ0 - 0.2 - k * 0.2)),
                                "rotation_degrees": v3((0, 200, 0)), "scale": v3((0.011, 0.011, 0.011))}, instance="mug")

# whiteboard: over the far end of the worktop, so you would have to lean across 0.6 m to write
WBZ, WBW, WBH, WBY = -3.78, 0.9, 0.75, 1.62
combiner("Whiteboard", shadows=True)
box("Frame", "Whiteboard", (X1 - 0.012, WBY, WBZ), (0.024, WBH, WBW), "ss")
box("Face", "Whiteboard", (X1 - 0.02, WBY, WBZ), (0.012, WBH - 0.04, WBW - 0.04), "board")
box("Tray", "Whiteboard", (X1 - 0.04, WBY - WBH / 2 - 0.01, WBZ), (0.06, 0.02, WBW * 0.85), "ss")

# ---- west side: table, chair, bookcase ----------------------------------------------------
TX, TZ = -2.55, -3.55
# shared solid furniture (reading_table / reading_chair, honeyed oak): table long axis along Z, the
# one chair tucked in on its east side, facing west
node("Table", None, ".", {"position": v3((TX, 0, TZ)), "rotation_degrees": v3((0, 90, 0))}, instance="table")
node("Chair", None, ".", {"position": v3((TX + 0.64, 0, TZ + 0.2)), "rotation_degrees": v3((0, 90, 0))}, instance="chair")

# low bookcase against the west wall (reads as shelving, not as a door), a handful of books
BX0 = X0                     # back
BD, BW, BH = 0.32, 1.6, 1.5
BZ = -5.2                    # centre z
BF = BX0 + BD                # front x
combiner("Bookcase", collision=True)
box("SideS", "Bookcase", (BX0 + BD / 2, BH / 2, BZ + BW / 2 - 0.011), (BD, BH, 0.022), "oak")
box("SideN", "Bookcase", (BX0 + BD / 2, BH / 2, BZ - BW / 2 + 0.011), (BD, BH, 0.022), "oak")
box("Mid", "Bookcase", (BX0 + BD / 2, BH / 2, BZ), (BD, BH, 0.02), "oak")
box("Back", "Bookcase", (BX0 + 0.006, BH / 2, BZ), (0.012, BH, BW - 0.04), "oak")
box("Plinth", "Bookcase", (BX0 + BD / 2 - 0.01, 0.045, BZ), (BD - 0.04, 0.09, BW - 0.04), "oak")
BOARDS = [0.09, 0.44, 0.79, 1.14]
for k, y in enumerate(BOARDS):
    box(f"Board{k}", "Bookcase", (BX0 + BD / 2, y, BZ), (BD, 0.022, BW - 0.04), "oak")
box("Top", "Bookcase", (BX0 + BD / 2 + 0.005, BH - 0.013, BZ), (BD + 0.01, 0.026, BW + 0.01), "oak")
books_up = [(0.15, 0.03, 0.23, 3), (0.14, 0.022, 0.21, 17), (0.16, 0.035, 0.24, 41),
            (0.135, 0.02, 0.2, 58), (0.15, 0.028, 0.22, 90), (0.145, 0.024, 0.215, 64)]
z = BZ + BW / 2 - 0.024    # inner face of the south side, less 2 mm
yb = BOARDS[3] + 0.011
for k, (w, t, h, sd) in enumerate(books_up):
    # stood up (rotation 90 about X) a book's thickness runs from its origin toward +Z
    node(f"Book{k}", "MeshInstance3D", ".", {
        "position": v3((BF - 0.015 - w / 2, yb + h / 2, z - t)), "rotation_degrees": v3((90, 180, 0)),
        "script": 'ExtResource("book")', "seed": str(sd), "size": v3((w, t, h))})
    z -= t + 0.001
# three more in the north bay of the shelf below, against the middle division, the last leaning on them
z = BZ - 0.012
yb = BOARDS[2] + 0.011
for k, (w, t, h, sd) in enumerate([(0.16, 0.032, 0.245, 112), (0.15, 0.026, 0.23, 77), (0.14, 0.03, 0.215, 131)]):
    lean = 14 if k == 2 else 0            # the last leans back onto the others (top toward +Z)
    dz = (h / 2) * 0.242 if lean else 0.0
    node(f"BookB{k}", "MeshInstance3D", ".", {
        "position": v3((BF - 0.015 - w / 2, yb + h / 2 * (0.97 if lean else 1.0), z - t - dz)),
        "rotation_degrees": v3((90 + lean, 180, 0)),
        "script": 'ExtResource("book")', "seed": str(sd), "size": v3((w, t, h))})
    z -= t + 0.001
yb = BOARDS[1] + 0.011
y = yb
for k, (w, t, h, sd) in enumerate([(0.17, 0.03, 0.25, 7), (0.155, 0.025, 0.225, 23)]):
    node(f"BookFlat{k}", "MeshInstance3D", ".", {
        "position": v3((BF - 0.02 - w / 2, y, BZ - 0.25 - 0.006 * k)),
        "rotation_degrees": v3((0, 180 + 4 * k, 0)),
        "script": 'ExtResource("book")', "seed": str(sd), "size": v3((w, t, h))})
    y += t

# ---- interior climate, sound ---------------------------------------------------------------
# The box reaches past the walls (not past the south outer face): the probe's ambient blends out over
# its last 0.25 m, so a box flush with the interior lets the storm's sky ambient wash every wall.
node("Indoors", "Node3D", ".", {"script": 'ExtResource("indoors")', "position": v3((0, -T, (-0.04 + ZN - T) / 2)),
                                "size": v3((IW + 2 * T, IH + 2 * T, -0.04 - (ZN - T))), "daylight": "0.16", "reflections": "false",
                                "base_ambient": "Color(0.92, 0.9, 0.87, 1)", "base_ambient_energy": "0.03",
                                "storm_cast": "0.12", "contrast": "1.1"})
subs.append(f'[sub_resource type="BoxShape3D" id="zoneshape"]\nsize = {v3((IW, IH, ID))}')
node("RoomTone", "Area3D", ".", {"script": 'ExtResource("zone")', "position": v3((0, IH / 2, ZC)),
                                 "stream": 'ExtResource("hvac")', "volume_db": "-26.0"})
node("Shape", "CollisionShape3D", "RoomTone", {"shape": 'SubResource("zoneshape")'})
for i, x in enumerate(WIN_X):
    node(f"HailOnGlass{i}", "AudioStreamPlayer3D", ".", {
        "position": v3((x, 1.9, GLASS_Z)), "stream": 'ExtResource("hail")', "volume_db": "-16.0",
        "unit_size": "1.4", "max_distance": "14.0", "autoplay": "true"})

# grey storm light from the two windows, scaled with the weather (dark at night) by fr_storm_light.gd,
# which also dims the storm glass. An UNSHADOWED spot high outside each window (5 m up, 1 m out, steep,
# so the patch lands on the floor within ~2 m of the south wall and never reaches the north wall) whose
# projector cookie is the window and its bars as seen from the light, ray-traced and blurred by
# make_window_cookie.py: soft blizzard edges, and cheaper than the shadowed spots it replaced (whose
# bars were crisp). Keep its numbers in step with this light. Plus a cool bounce off the patch.
lights = []
for i, x in enumerate(WIN_X):
    node(f"StormSun{i}", "SpotLight3D", ".", {
        "position": v3((x, 5.0, 1.0)), "rotation_degrees": v3((-64, 0, 0)),
        "light_color": "Color(0.8, 0.84, 0.9, 1)", "light_energy": "6.5", "light_specular": "0.15",
        "light_projector": 'ExtResource("cookie")', "spot_range": "8.0", "spot_angle": "15.0",
        # Godot builds a spot's projector matrix only with shadows on: shadows on, but casting only from
        # render layer 19, which nothing uses (20 is the underground layer), so the cookie alone shapes the patch
        "shadow_enabled": "true", "shadow_caster_mask": "262144",
        "spot_attenuation": "0.5", "spot_angle_attenuation": "1.0", "light_volumetric_fog_energy": "0.0"})
    node(f"StormBounce{i}", "OmniLight3D", ".", {
        "position": v3((x, 0.35, ZS - 1.0)), "light_color": "Color(0.78, 0.81, 0.86, 1)",
        "light_energy": "0.35", "light_specular": "0.0", "omni_range": "4.0", "omni_attenuation": "1.2",
        "light_volumetric_fog_energy": "0.0"})
    lights += [f"StormSun{i}", f"StormBounce{i}"]
node("StormFollow", "Node", ".", {"script": 'ExtResource("stormlight")', "glass_material": 'ExtResource("glass")',
                                  "lights": "Array[NodePath]([%s])" % ", ".join(f'NodePath("../{n}")' for n in lights)})

# ---- dock stub (placeholder for the docked car) ----------------------------------------------
node("DockStub", "Node3D")
node("Vestibule", "Node3D", "DockStub", {
    "script": 'ExtResource("room")', "position": "Vector3(0, 0, 0.75)", "size": "Vector3(1.8, 2.2, 1.5)",
    "thickness": "0.1", "skip_walls": '"n"', "floor_material": 'ExtResource("car_floor")',
    "wall_material": 'ExtResource("steel")', "ceiling_material": 'ExtResource("steel")', "footstep": '"metal"'})
node("CarLight", "Node3D", "DockStub", {
    "script": 'ExtResource("fixture")', "position": "Vector3(0, 2.2, 0.85)", "kind": '"panel"',
    "color": "Color(0.92, 0.95, 1, 1)", "energy": "0.6", "light_range": "4.0", "shadows": "false",
    "panel_size": "Vector2(0.3, 1.0)", "source_glow": "1.6"})

# ---- markers ---------------------------------------------------------------------------------


def shot(name, pos, at, note):
    node(name, "Marker3D", ".", {"position": v3(pos), "script": 'ExtResource("marker")', "kind": '"shot"',
                                 "aim": "true", "aim_at": v3(at), "note": f'"{note}"'})


def wp(name, pos, order):
    node(name, "Marker3D", ".", {"position": v3(pos), "script": 'ExtResource("marker")', "kind": '"waypoint"',
                                 "order": str(order)})


shot("FarShotArrive", (0, 1.62, 0.6), (0, 1.45, ZN), "the first second off the car: along the axis to the blank wall")
shot("FarShotBench", (-1.2, 1.62, -5.6), (0.8, 1.5, 0), "from the table side, back toward the windows and the car")
shot("FarShotCorner", (-3.6, 1.62, -6.0), (3.6, 1.1, -2.2), "across to the kitchenette and whiteboard")
shot("FarShotHeight", (0, 1.62, -1.0), (0, 2.7, ZN), "proportions: ceiling, cornice, north wall")
shot("FarShotWest", (3.0, 1.62, -6.0), (-3.6, 1.1, -2.4), "table, chair, bookcase, west window")
shot("FarShotWindow", (-2.35, 1.62, -1.3), (0, 4.0, 57.0), "through the west window to the base")
shot("FarShotBack", (0.4, 1.62, -6.0), (0, 1.7, 0), "the south wall: windows, transom, the car")
shot("FarShotKitchen", (1.0, 1.62, -2.3), (X1, 1.3, -3.7), "sink, cupboard, mugs, whiteboard")
shot("FarShotPane", (2.85, 1.45, -0.95), (2.6, 1.25, 0), "storm glass close up")
wp("FarWpDock", (0, 0, -0.9), 1)
wp("FarWpBench", (-1.5, 0, -4.6), 2)
wp("FarWpNW", (-3.2, 0, -5.9), 3)
wp("FarWpKitchen", (2.9, 0, -3.4), 4)
wp("FarWpReturn", (0.4, 0, -1.0), 5)

# ---- write --------------------------------------------------------------------------------
out = [HEADER, "[gd_scene format=3]", ""]
for t, p, i in ext:
    out.append(f'[ext_resource type="{t}" path="{p}" id="{i}"]')
out.append("")
for s in subs:
    out += [s, ""]
for n in nodes:
    out += [n, ""]
tmp = OUT.with_suffix(".tscn.tmp")
tmp.write_text("\n".join(out))
tmp.replace(OUT)
print(f"wrote {OUT} ({len(nodes)} nodes)")
