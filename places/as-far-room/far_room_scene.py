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
# south windows (v2, open snow): (centre x, width, lights). West: the old two-light window. East: a
# three-light window over the pier the east pilaster stood on, x 1.3..3.8, through which the seated
# reader (table east of the door, facing south) sees the whole base past the docked car's east side.
WINS = [(-2.6, 1.5, 2), (2.55, 2.5, 3)]
WIN_X = tuple(x for x, _, _ in WINS)
WIN_W, SILL, HEAD = 1.5, 0.6, 3.1
TR_SILL = 2.45                            # door transom light 2.45..3.1
GLASS_Z = -0.1
FR = 0.05                                 # frame face width
FD = 0.07                                 # frame depth
LIGHT_COLOR = "Color(1, 0.93, 0.85, 1)"

HEADER = f"""; Far Room wing (v2 line / room v5, 2026-12-06; v1 = wings/_old/far_room_v1.tscn). Written by places/as-far-room/far_room_scene.py: edit that and re-run it.
; Frame: origin = centre of the dock doorway threshold on the OUTER face of the south wall (the
; docking plane), floor level; +X east, +Y up, the room extends toward -Z.
; Dock doorway: 1.8 w x 2.2 h at x = 0 through the {T} m south wall (z 0 .. -{T}), glazed transom over it.
; Interior: x {X0}..{X1}, z {ZS}..{ZN}, y 0..{IH} ({IW} x {ID} x {IH} m); outside {IW+2*T:.1f} x {ID+2*T:.1f} x {IH+2*T:.1f} (y -{T}..{IH+T}).
; South wall (v2): a two-light window 1.5 wide at x -2.6 and a three-light window 2.5 wide at x 2.55 (x 1.3..3.8),
; both {HEAD-SILL} high (sill {SILL}, head {HEAD}),
; storm glass (materials/fr_glass.gdshader: rime, frozen pellets, hail ticks). No other openings;
; the north wall is plain plaster and stays blank.
; v2 (open snow): clad in white steel on all sides and the roof, on a concrete plinth to the snow at wing
; y -0.8824, a drift half-burying the north and west sides, two beacons and a bulkhead lamp on the south.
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


def reparent(start, group):
    """Move the nodes made since index `start` under `group` (a Node3D made just before them)."""
    for k in range(start, len(nodes)):
        head, _, rest = nodes[k].partition("\n")
        a = head.index('parent="') + 8
        b = head.index('"', a)
        par = head[a:b]
        head = head[:a] + (group if par == "." else f"{group}/{par}") + head[b:]
        nodes[k] = head + ("\n" + rest if rest else "")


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
E("cookie_e", "Texture2D", "res://places/arctic-station/materials/fr_window_cookie_e.png")
E("beacon", "PackedScene", "res://places/arctic-station/props/fr_beacon.tscn")
E("concrete", "Material", M + "fr_concrete.tres")
E("halo", "Shader", "res://places/arctic-station/materials/fr_beacon_halo.gdshader")
E("drift", "Mesh", "res://places/arctic-station/props/fr_drift.obj")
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
for x, w, _ in WINS:
    openings.append({"wall": "s", "at": x, "w": w, "h": HEAD - SILL, "sill": SILL, "frame": False})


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
for i, (x, ww, _) in enumerate(WINS):
    box(f"Hole{i}", "Cladding", (x, (SILL + HEAD) / 2, 0), (ww, HEAD - SILL, 0.1), None, op="sub")
for i, (x, ww, _) in enumerate(WINS):
    hw = ww / 2
    box(f"RevealW{i}", "Cladding", (x - hw + 0.004, (SILL + HEAD) / 2, -0.035), (0.008, HEAD - SILL, 0.07), "steel")
    box(f"RevealE{i}", "Cladding", (x + hw - 0.004, (SILL + HEAD) / 2, -0.035), (0.008, HEAD - SILL, 0.07), "steel")
    box(f"RevealHead{i}", "Cladding", (x, HEAD - 0.004, -0.035), (ww, 0.008, 0.07), "steel")
    box(f"Flashing{i}", "Cladding", (x, SILL + 0.005, -0.01), (ww + 0.1, 0.01, 0.12), "steel")
for nm, (x, w) in {"TrW": (-0.896, 0.008), "TrE": (0.896, 0.008)}.items():
    box(nm, "Cladding", (x, (TR_SILL + HEAD) / 2, -0.035), (w, HEAD - TR_SILL, 0.07), "steel")

# ---- exterior for open snow (v2) ------------------------------------------------------------
# The room stands on the snow (snow level = wing y -SNOW_D): white steel cladding on all four faces and
# the roof, steel corner angles and a roof coping, a concrete plinth down into the snow, snow on the
# roof, a drift half-burying the north and west sides, two outline beacons on the south roof corners,
# and one cool bulkhead lamp over the transom: from the dome at night the room is one small lit thing at
# the end of the line (the windows themselves stay dark).
SNOW_D = 0.8824
OX, OZ, OT = IW / 2 + T, -(ID + 2 * T), IH + T          # outer half-width 4.4, north face -6.6, roof 4.1
combiner("Shell")
box("CladE", "Shell", (OX + 0.006, IH / 2, OZ / 2), (0.012, IH + 2 * T, -OZ), "steel")
box("CladW", "Shell", (-OX - 0.006, IH / 2, OZ / 2), (0.012, IH + 2 * T, -OZ), "steel")
box("CladN", "Shell", (0, IH / 2, OZ - 0.006), (2 * OX + 0.024, IH + 2 * T, 0.012), "steel")
box("Roof", "Shell", (0, OT + 0.006, OZ / 2), (2 * OX + 0.024, 0.012, -OZ + 0.012), "steel")
for nm, (cx, cz) in {"SE": (OX, 0), "SW": (-OX, 0), "NE": (OX, OZ), "NW": (-OX, OZ)}.items():
    box(f"Angle{nm}", "Shell", (cx, IH / 2, cz), (0.07, IH + 2 * T + 0.02, 0.07), "steel")
box("CopingS", "Shell", (0, OT + 0.06, 0.0), (2 * OX + 0.08, 0.12, 0.08), "steel")
box("CopingN", "Shell", (0, OT + 0.06, OZ), (2 * OX + 0.08, 0.12, 0.08), "steel")
box("CopingE", "Shell", (OX, OT + 0.06, OZ / 2), (0.08, 0.12, -OZ), "steel")
box("CopingW", "Shell", (-OX, OT + 0.06, OZ / 2), (0.08, 0.12, -OZ), "steel")
box("Plinth", "Shell", (0, (-SNOW_D - 0.1 - T) / 2, OZ / 2), (2 * OX + 0.1, SNOW_D + 0.1 - T, -OZ + 0.1), "concrete")
# horizontal panel seams on the cladding (scale from a distance), 1.2 m apart
for k, y in enumerate((0.9, 2.1, 3.3)):
    box(f"SeamE{k}", "Shell", (OX + 0.014, y, OZ / 2), (0.006, 0.025, -OZ), "frame")
    box(f"SeamW{k}", "Shell", (-OX - 0.014, y, OZ / 2), (0.006, 0.025, -OZ), "frame")
    box(f"SeamN{k}", "Shell", (0, y, OZ - 0.014), (2 * OX, 0.025, 0.006), "frame")
box("RoofSnow", "Shell", (0, OT + 0.07, OZ / 2 - 0.05), (2 * OX - 0.2, 0.1, -OZ - 0.3), "snow")

# the drift banked against the north and west walls: a smooth heightfield mesh written by
# make_drift.py (deepest ~3.3 m in the north-west corner, tailing out ~7 m; nothing on the south)
node("Drift", "MeshInstance3D", ".", {"mesh": 'ExtResource("drift")', "material_override": 'ExtResource("snow")'})

for nm, cx in {"BeaconSW": -OX + 0.15, "BeaconSE": OX - 0.15}.items():
    node(nm, None, ".", {"position": v3((cx, OT + 0.22, -0.15))}, instance="beacon")

# cool bulkhead lamp over the transom, a spot aimed out and down (it can't reach into the room)
subs.append('[sub_resource type="StandardMaterial3D" id="lamp_lens"]\nalbedo_color = Color(0.9, 0.94, 1, 1)\n'
            'emission_enabled = true\nemission = Color(0.84, 0.9, 1, 1)\nemission_energy_multiplier = 6.0')
combiner("Bulkhead", shadows=False)
box("Housing", "Bulkhead", (0, 3.62, 0.045), (0.34, 0.2, 0.09), "steel")
node("Lens", "CSGBox3D", "Bulkhead", {"position": v3((0, 3.6, 0.092)), "size": v3((0.26, 0.12, 0.012)),
                                      "material": 'SubResource("lamp_lens")'})
# its glow in the falling snow, the beacon's unfogged halo shader on a larger disc with a longer fade, so
# from the dome (~170 m) at night the room's end of the line shows as one small cool light under the beacons
subs.append('[sub_resource type="ShaderMaterial" id="lamp_halo_mat"]\nshader = ExtResource("halo")\n'
            'shader_parameter/color = Color(0.86, 0.91, 1, 1)\nshader_parameter/energy = 1.4\n'
            'shader_parameter/sharpness = 5.0\nshader_parameter/fade_distance = 320.0\nshader_parameter/near_fade = 40.0')
subs.append('[sub_resource type="QuadMesh" id="lamp_halo"]\nmaterial = SubResource("lamp_halo_mat")\nsize = Vector2(4.5, 4.5)')
node("DoorLampHalo", "MeshInstance3D", ".", {"position": v3((0, 3.6, 0.35)), "cast_shadow": "0",
                                              "mesh": 'SubResource("lamp_halo")'})
node("DoorLamp", "SpotLight3D", ".", {
    "position": v3((0, 3.56, 0.14)), "rotation_degrees": v3((-40, 180, 0)),
    "light_color": "Color(0.84, 0.9, 1, 1)", "light_energy": "3.0", "light_specular": "0.2",
    "spot_range": "9.0", "spot_angle": "62.0", "spot_attenuation": "1.2", "light_volumetric_fog_energy": "0.6"})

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
# (v2: the south wall keeps only the west one; the east pier is now the three-light window.)
combiner("Pilasters")
for j, (zw, d) in enumerate(((ZS, -1), (ZN, 1))):
    for i, x in enumerate((-1.375, 1.375)):
        if j == 0 and i == 1:
            continue
        k = f"{i}" if j == 0 else f"N{i}"
        box(f"Shaft{k}", "Pilasters", (x, IH / 2, zw + d * 0.03), (0.42, IH, 0.06), "ceiling")
        box(f"Base{k}", "Pilasters", (x, 0.07, zw + d * 0.04), (0.46, 0.14, 0.08), "terrazzo_dark")
        box(f"Cap{k}", "Pilasters", (x, IH - 0.24, zw + d * 0.045), (0.48, 0.06, 0.09), "ceiling")

# snow lodged on the outer sills
combiner("SillSnow", shadows=False)
for i, (x, ww, _) in enumerate(WINS):
    box(f"Bed{i}", "SillSnow", (x, SILL + 0.03, -0.02), (ww - 0.02, 0.04, 0.09), "snow")
    for j, (dx, r) in enumerate([(-0.52, 0.05), (-0.18, 0.035), (0.08, 0.055), (0.41, 0.04), (0.62, 0.05)]):
        cyl(f"Lump{i}{j}", "SillSnow", (x + dx * ww / 1.5 * (1 if i else -1), SILL + 0.045, -0.035), r, 0.22 + r,
            "snow", rot=(0, 0, 90), sides=8)

# ---- windows: frames, glass, sills, radiators ---------------------------------------------
combiner("WindowFrames")


def mullions(cx, w, n):
    """x of the n-1 mullions of an n-light window."""
    return [cx - w / 2 + w * k / n for k in range(1, n)]


def frame_rect(prefix, cx, y0, y1, w, mull=True, transom=None, n=2):
    hw = w / 2
    yc, h = (y0 + y1) / 2, y1 - y0
    box(f"{prefix}L", "WindowFrames", (cx - hw + FR / 2, yc, GLASS_Z), (FR, h, FD), "frame")
    box(f"{prefix}R", "WindowFrames", (cx + hw - FR / 2, yc, GLASS_Z), (FR, h, FD), "frame")
    box(f"{prefix}B", "WindowFrames", (cx, y0 + FR / 2, GLASS_Z), (w, FR, FD), "frame")
    box(f"{prefix}T", "WindowFrames", (cx, y1 - FR / 2, GLASS_Z), (w, FR, FD), "frame")
    if mull:
        for k, mx in enumerate(mullions(cx, w, n)):
            box(f"{prefix}M{k if k else ''}", "WindowFrames", (mx, yc, GLASS_Z), (0.04, h, FD * 0.9), "frame")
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
for i, (x, ww, n) in enumerate(WINS):
    tr = 2.38
    frame_rect(f"W{i}", x, SILL, HEAD, ww, transom=tr, n=n)
    hw = ww / 2
    edges = [x - hw + FR] + [m for mx in mullions(x, ww, n) for m in (mx - 0.02, mx + 0.02)] + [x + hw - FR]
    for side, (a, b) in enumerate(zip(edges[::2], edges[1::2])):
        pane(f"Pane{i}{side}L", a, b, SILL + FR, tr - 0.0225)
        pane(f"Pane{i}{side}U", a, b, tr + 0.0225, HEAD - FR)
frame_rect("Tr", 0, TR_SILL, HEAD, 1.8)
for side, (a, b) in enumerate([(-0.9 + FR, -0.02), (0.02, 0.9 - FR)]):
    pane(f"PaneTr{side}", a, b, TR_SILL + FR, HEAD - FR)

combiner("Sills")
for i, (x, ww, _) in enumerate(WINS):
    z0, z1 = GLASS_Z - FD / 2, ZS - 0.03
    box(f"Sill{i}", "Sills", (x, SILL, (z0 + z1) / 2), (ww + 0.1, 0.04, z0 - z1), "terrazzo_dark")

# radiators under the windows: slim enamelled panels on two pipes
combiner("Radiators")
for i, (x, ww, _) in enumerate(WINS):
    rz = ZS - 0.085
    rw = ww - 0.4                  # 1.1 under the west window, 2.1 under the east
    nr = int(round(rw / 0.11))
    box(f"Panel{i}", "Radiators", (x, 0.36, rz), (rw, 0.4, 0.05), "enamel")
    box(f"Grille{i}", "Radiators", (x, 0.563, rz), (rw - 0.02, 0.006, 0.045), "grey")
    for k in range(nr):
        box(f"Rib{i}{k}", "Radiators", (x - (nr - 1) * 0.055 + k * 0.11, 0.36, rz + 0.027), (0.05, 0.38, 0.006), "enamel")
    for j, dx in enumerate((-1, 1)):
        px = x + dx * (rw / 2 + 0.02)
        cyl(f"Pipe{i}{j}", "Radiators", (px, 0.09, rz), 0.011, 0.18, "enamel", sides=8)
        cyl(f"Tail{i}{j}", "Radiators", (px - dx * 0.02, 0.19, rz), 0.013, 0.04, "enamel", rot=(0, 0, 90), sides=8)
    cyl(f"Valve{i}", "Radiators", (x + rw / 2 + 0.02, 0.24, rz), 0.022, 0.07, "plastic", sides=12)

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
# placed for the furniture (over the table by the east window, in front of the counter on the west
# wall), not on the axis: centred on the north wall they framed it like a gallery wall
# the table pendant is the room's one real light (shadowed); the kitchen one is a dimmer companion
for i, (px, z, en, sh) in enumerate(((2.25, -2.05, 1.6, "false"), (-2.3, -3.3, 0.8, "false"))):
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
        # the table's shadow comes from a shadowed spot down out of the shade (one shadow-atlas slot)
        # rather than a shadowed omni: in the assembled station, with ~20 other shadowed lights, the
        # omni's cube shadow lost a face and blacked out a hard-edged sector of the room
        node("Down", "SpotLight3D", f"Pendant{i}", {"position": v3((0, -0.05, 0)), "rotation_degrees": v3((-90, 0, 0)),
             "light_color": LIGHT_COLOR, "light_energy": "1.2", "light_specular": "0.3", "shadow_enabled": "true",
             "shadow_blur": "1.5", "spot_range": "4.5", "spot_angle": "62.0", "spot_angle_attenuation": "1.5",
             "light_volumetric_fog_energy": "0.0"})
        node("Bounce", "OmniLight3D", f"Pendant{i}", {"position": v3((0, -2.5, 0)), "light_color": "Color(0.92, 0.88, 0.82, 1)",
                                                  "light_energy": "0.14", "light_specular": "0.0", "omni_range": "4.5",
                                                  "omni_attenuation": "0.8"})

# smoke detector
cyl("Detector", ".", (1.6, IH - 0.02, -3.3), 0.055, 0.04, "plastic", sides=16)

# ---- kitchenette (v2: on the WEST wall) -----------------------------------------------------
# Authored in east-wall coordinates as in v1, then the group is turned 180 degrees about a vertical axis
# at z -2.75 (x -> -x, z -> -5.5 - z): counter z -1.25..-4.25 with the fridge at the north end, sink and
# cupboard mid-way, whiteboard near the south-west corner. The east wall is the table's, by the window.
node("Kitchenette", "Node3D", ".", {"position": v3((0, 0, -5.5)), "rotation_degrees": v3((0, 180, 0))})
_k0 = len(nodes)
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

reparent(_k0, "Kitchenette")

# ---- east side: table and chair facing the east window, bookcase ----------------------------
# The one chair sits on the table's north side facing south: seated (eye ~(2.0, 1.2, -2.75)) the
# reader looks over the table through the three-light window, past the docked car's east side, at the
# whole base 180-300 m away (dome nearly due south, tower ~30 deg east of south, inside the east jamb).
TX, TZ = 2.25, -1.95
node("Table", None, ".", {"position": v3((TX, 0, TZ))}, instance="table")
node("Chair", None, ".", {"position": v3((2.0, 0, TZ - 0.64)), "rotation_degrees": v3((0, 180, 0))}, instance="chair")

# bookcase (v2: on the EAST wall, north of the table), authored against the west wall as in v1 and
# turned 180 degrees about a vertical axis through its own centre (z -5.2): reads as shelving, a
# handful of books
node("Shelf", "Node3D", ".", {"position": v3((0, 0, 2 * -5.2)), "rotation_degrees": v3((0, 180, 0))})
_b0 = len(nodes)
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

reparent(_b0, "Shelf")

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
for i, (x, ww, n) in enumerate(WINS):
    cookie, ang = ("cookie", "15.0") if n == 2 else ("cookie_e", "24.0")
    node(f"StormSun{i}", "SpotLight3D", ".", {
        "position": v3((x, 5.0, 1.0)), "rotation_degrees": v3((-64, 0, 0)),
        "light_color": "Color(0.8, 0.84, 0.9, 1)", "light_energy": "6.5", "light_specular": "0.15",
        "light_projector": f'ExtResource("{cookie}")', "spot_range": "8.0", "spot_angle": ang,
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
shot("FarShotCorner", (-3.6, 1.62, -6.0), (3.6, 1.1, -2.0), "across to the table and the east window")
shot("FarShotHeight", (0, 1.62, -1.0), (0, 2.7, ZN), "proportions: ceiling, cornice, north wall")
shot("FarShotWest", (3.0, 1.62, -6.0), (-3.6, 1.1, -2.4), "the kitchenette on the west wall, west window")
shot("FarShotWindow", (-2.35, 1.62, -1.3), (0, 4.0, 57.0), "through the west window to the base")
shot("FarShotBack", (0.4, 1.62, -6.0), (0, 1.7, 0), "the south wall: windows, transom, the car")
shot("FarShotKitchen", (-1.0, 1.62, -3.6), (X0, 1.3, -2.4), "sink, cupboard, mugs, whiteboard")
# look-back (the base is at about wing (60, 6, 232) on average: dome due south, tower 30 deg east)
shot("FarShotSeat", (2.0, 1.2, -2.75), (60, 6, 232), "seated at the table, through the east window to the base")
shot("FarShotEastWin", (2.4, 1.62, -1.0), (60, 6, 232), "standing at the east window, the base")
shot("FarShotPane", (2.85, 1.45, -0.95), (2.6, 1.25, 0), "storm glass close up")
wp("FarWpDock", (0, 0, -0.9), 1)
wp("FarWpBench", (-1.5, 0, -4.6), 2)
wp("FarWpNW", (-3.2, 0, -5.9), 3)
wp("FarWpKitchen", (-2.9, 0, -2.6), 4)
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
