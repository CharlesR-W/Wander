#!/usr/bin/env python3
"""Writes places/arctic-station/wings/commons.tscn (authoring helper; the .tscn is the artifact)."""
import math, sys

OUT = "/home/crw/Programming/Wander/places/arctic-station/wings/commons.tscn"

ext = []   # (type, path, id)
def E(typ, path, id_):
    ext.append((typ, path, id_)); return id_

M = "res://places/arctic-station/materials/"
LIB = "res://assets/library/models/"
E("Script", "res://core/kit/room.gd", "room")
E("Script", "res://core/kit/fixture.gd", "fixture")
E("Script", "res://core/kit/markers.gd", "marker")
E("Script", "res://core/kit/indoors.gd", "indoors")
E("Script", "res://core/kit/door.gd", "door")
E("Script", "res://core/kit/ambient_zone.gd", "zone")
E("Script", "res://core/kit/snow_drift.gd", "drift")
E("Script", "res://core/kit/env_zone.gd", "envzone")
E("PackedScene", "res://assets/shared/props/light_switch.tscn", "switch")
E("PackedScene", "res://places/arctic-station/props/cm_dining_chair.tscn", "chair")
for n in ["wall_plaster", "ceiling", "laundry_wall", "oak_floor", "worktop", "tiles", "curtain", "cladding",
          "steel", "rug", "unit_paint", "door_paint", "enamel", "dark", "shade_green", "roof", "trim", "steel_grey"]:
    E("Material", M + f"cm_{n}.tres", n)
E("Material", "res://assets/shared/materials/white_steel.tres", "wsteel")
E("Material", "res://assets/shared/materials/glass_clear.tres", "glass")
E("Material", "res://assets/shared/materials/snow.tres", "snow")
E("Material", "res://assets/library/textures/Tiles002/Tiles002.tres", "floortile")
E("Material", "res://places/arctic-station/materials/fr_galv.tres", "galv")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_hvac_soft.ogg", "hvac")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_fridge_hum.ogg", "fridgehum")
E("AudioStream", "res://assets/shared/audio/ambience/room_tone.ogg", "tone")
E("AudioStream", "res://assets/shared/audio/ambience/clock_tick.ogg", "tick")
for m in ["electric_stove", "wall_clock", "arctic_reading_armchair", "side_table_01", "potted_plant_02",
          "arctic_electric_kettle", "arctic_moka_pot", "arctic_white_mug", "arctic_white_plate",
          "arctic_cooking_pot", "arctic_washing_machine", "arctic_dryer", "arctic_laundry_basket",
          "arctic_folded_textile", "arctic_book_row", "arctic_soup_bowl", "arctic_sofa", "arctic_floor_lamp",
          "coffee_table_round_01", "desk_lamp_arm_01", "metal_office_desk", "arctic_coat_hooks", "arctic_winter_jacket",
          "arctic_laptop", "arctic_handheld_radio", "binoculars", "arctic_table_lamp", "potted_plant_01"]:
    E("PackedScene", LIB + f"{m}/{m}.gltf", m)
E("PackedScene", "res://assets/shared/props/book_closed.tscn", "book")
E("PackedScene", "res://assets/shared/props/book_stack.tscn", "bookstack")
E("PackedScene", "res://assets/shared/props/filing_cabinet.tscn", "filing")
E("Material", M + "cm_chair_wood.tres", "chairwood")
E("Texture2D", "res://places/arctic-station/art/cm_fjord_photo.png", "phototex")
E("Texture2D", "res://places/arctic-station/art/cm_ice_map.png", "maptex")
E("Texture2D", "res://places/arctic-station/art/cm_boathouse_print.png", "printtex")
E("Texture2D", "res://places/arctic-station/art/cm_calendar.png", "caltex")

subs = []
def S(text):
    subs.append(text)

nodes = []
def v3(v): return "Vector3(%s)" % ", ".join(f"{x:.4g}" for x in v)
def node(name, typ, parent=".", props=None, groups=None, instance=None):
    head = f'[node name="{name}"'
    if typ: head += f' type="{typ}"'
    head += f' parent="{parent}"'
    if instance: head += f' instance=ExtResource("{instance}")'
    if groups: head += " groups=[" + ", ".join(f'"{g}"' for g in groups) + "]"
    head += "]"
    lines = [head]
    for k, v in (props or {}).items():
        lines.append(f"{k} = {v}")
    nodes.append("\n".join(lines))
    return (name if parent == "." else f"{parent}/{name}")

def box(name, parent, pos, size, mat, rot=None, op=None, col=False):
    p = {"position": v3(pos)}
    if rot: p["rotation_degrees"] = v3(rot)
    if op: p["operation"] = op
    if col: p["use_collision"] = "true"
    p["size"] = v3(size); p["material"] = f'ExtResource("{mat}")'
    return node(name, "CSGBox3D", parent, p)

def cyl(name, parent, pos, r, h, mat, rot=None, sides=12, op=None):
    p = {"position": v3(pos)}
    if rot: p["rotation_degrees"] = v3(rot)
    if op: p["operation"] = op
    p.update({"radius": r, "height": h, "sides": sides, "material": f'ExtResource("{mat}")'})
    return node(name, "CSGCylinder3D", parent, p)

def comb(name, parent=".", col=False, pos=None):
    p = {}
    if pos: p["position"] = v3(pos)
    if col: p["use_collision"] = "true"
    return node(name, "CSGCombiner3D", parent, p)

def inst(name, res, parent=".", pos=(0, 0, 0), rot=None, scale=None):
    p = {"position": v3(pos)}
    if rot: p["rotation_degrees"] = v3(rot)
    if scale is not None: p["scale"] = v3((scale, scale, scale) if not isinstance(scale, tuple) else scale)
    return node(name, None, parent, p, instance=res)

_sb = [0]
def static_box(name, parent, pos, size, rot=None):
    _sb[0] += 1
    sid = f"shape_{name}_{_sb[0]}"
    S(f'[sub_resource type="BoxShape3D" id="{sid}"]\nsize = {v3(size)}')
    p = {"position": v3(pos)}
    if rot: p["rotation_degrees"] = v3(rot)
    b = node(name, "StaticBody3D", parent, p)
    node("Shape", "CollisionShape3D", b, {"shape": f'SubResource("{sid}")'})
    return b

# --------------------------------------------------------------------------------------------
# Rooms
nodes.append("""[node name="Commons" type="Node3D"]""")

T = 0.3
WIN_W, WIN_H, SILL = 1.2, 1.3, 0.9
node("Room", "Node3D", ".", {
    "script": 'ExtResource("room")',
    "size": "Vector3(14, 3.2, 10)", "thickness": T,
    "openings": '[{"wall": "e", "at": 0.0, "w": 1.84, "h": 2.42, "frame": false}, '
                '{"wall": "s", "at": 3.5, "w": 0.9, "h": 2.1}, '
                '{"wall": "w", "at": 2.5, "w": 0.9, "h": 2.1}, '
                '{"wall": "n", "at": 5.7, "w": 1.1, "h": 2.1}, '
                f'{{"wall": "s", "at": -5.5, "w": {WIN_W}, "h": {WIN_H}, "sill": {SILL}}}, '
                f'{{"wall": "s", "at": -2.5, "w": {WIN_W}, "h": {WIN_H}, "sill": {SILL}}}, '
                f'{{"wall": "w", "at": -2.5, "w": {WIN_W}, "h": {WIN_H}, "sill": {SILL}}}]',
    "floor_material": 'ExtResource("oak_floor")', "wall_material": 'ExtResource("wall_plaster")',
    "ceiling_material": 'ExtResource("ceiling")', "trim_material": 'ExtResource("trim")',
    "baseboard_height": 0.12, "frame_width": 0.07, "footstep": '"wood"'})

node("Laundry", "Node3D", ".", {
    "script": 'ExtResource("room")', "position": "Vector3(-9.3, 0, 2.5)",
    "size": "Vector3(4, 2.7, 4)", "thickness": T, "skip_walls": '"e"',
    "floor_material": 'ExtResource("floortile")', "wall_material": 'ExtResource("laundry_wall")',
    "ceiling_material": 'ExtResource("ceiling")', "trim_material": 'ExtResource("trim")',
    "baseboard_height": 0.1, "footstep": '"tile"', "has_ceiling": "false"})
# The laundry's own ceiling: the kit's slab spans the skipped east wall and its end face sat flush
# with the commons' west wall face (a z-fighting white stripe above the laundry door).
lc = comb("LaundryCeiling", col=True)
box("Slab", lc, (-9.451, 2.85, 2.5), (4.298, 0.3, 4.6), "ceiling")

# Library portal (T4): white steel lining of the 1.84 x 2.42 cut -> clear 1.8 x 2.4
p = comb("LibraryPortal")
box("JambN", p, (7.15, 1.21, -0.91), (0.3, 2.42, 0.02), "steel_grey")
box("JambS", p, (7.15, 1.21, 0.91), (0.3, 2.42, 0.02), "steel_grey")
box("Head", p, (7.15, 2.41, 0), (0.3, 0.02, 1.84), "steel_grey")
box("FaceN", p, (6.99, 1.25, -0.96), (0.024, 2.5, 0.1), "steel_grey")
box("FaceS", p, (6.99, 1.25, 0.96), (0.024, 2.5, 0.1), "steel_grey")
box("FaceHead", p, (6.99, 2.46, 0), (0.024, 0.1, 2.02), "steel_grey")

# Thresholds (plates over the back-to-back floor joins; the door owner lays them)
th = comb("Thresholds", col=True)
box("T4", th, (7.25, -0.097, 0), (0.5, 0.206, 1.8), "steel")
box("T2", th, (3.5, -0.097, 5.15), (0.9, 0.206, 0.3), "worktop")
box("T3", th, (-7.15, -0.097, 2.5), (0.3, 0.206, 0.9), "worktop")
box("T5", th, (5.7, -0.097, -5.15), (1.1, 0.206, 0.3), "steel")

# Coving round the wall heads
cv = comb("Coving")
for nm, pos, size in (("N", (0, 3.15, -4.96), (14.0, 0.1, 0.08)), ("S", (0, 3.15, 4.96), (14.0, 0.1, 0.08)),
                      ("E", (6.96, 3.15, 0), (0.08, 0.1, 10.0)), ("W", (-6.96, 3.15, 0), (0.08, 0.1, 10.0))):
    box(nm, cv, pos, size, "trim")

# Steel beams across the ceiling (white structure showing through the domestic finish)
for i, bx in enumerate([-3.5, 0.0, 3.5]):
    b = comb(f"Beam{i}")
    box("TopFlange", b, (bx, 3.188, 0), (0.18, 0.024, 10.0), "steel_grey")
    box("Web", b, (bx, 3.02, 0), (0.016, 0.32, 10.0), "steel_grey")
    box("BotFlange", b, (bx, 2.852, 0), (0.18, 0.024, 10.0), "steel_grey")
    for s, zz in (("N", -4.99), ("S", 4.99)):
        box(f"Plate{s}", b, (bx, 2.98, zz), (0.26, 0.44, 0.016), "steel_grey")
        for bxo in (-0.08, 0.08):
            for byo in (-0.13, 0.13):
                cyl(f"Bolt{s}{bxo>0:d}{byo>0:d}", b, (bx + bxo, 3.0 + byo, zz + (0.012 if s == "N" else -0.012)),
                    0.011, 0.012, "steel_grey", rot=(90, 0, 0), sides=6)
# --------------------------------------------------------------------------------------------
# Windows: glass, casement bars, curtain rail, curtains, radiator
CURTAIN = ("PackedVector2Array(0.0000, 0.0000, 0.0100, 0.0169, 0.0200, 0.0279, 0.0300, 0.0292, 0.0400, 0.0204, "
 "0.0500, 0.0045, 0.0600, -0.0130, 0.0700, -0.0260, 0.0800, -0.0299, 0.0900, -0.0235, 0.1000, -0.0088, 0.1100, 0.0088, "
 "0.1200, 0.0235, 0.1300, 0.0299, 0.1400, 0.0260, 0.1500, 0.0130, 0.1600, -0.0045, 0.1700, -0.0204, 0.1800, -0.0292, "
 "0.1900, -0.0279, 0.2000, -0.0169, 0.2100, 0.0000, 0.2200, 0.0169, 0.2300, 0.0279, 0.2400, 0.0292, 0.2500, 0.0204, "
 "0.2600, 0.0045, 0.2700, -0.0130, 0.2800, -0.0260, 0.2900, -0.0299, 0.3000, -0.0235, 0.3100, -0.0088, 0.3200, 0.0088, "
 "0.3300, 0.0235, 0.3400, 0.0299, 0.3500, 0.0260, 0.3600, 0.0130, 0.3700, -0.0045, 0.3800, -0.0204, 0.3900, -0.0292, "
 "0.4000, -0.0279, 0.4100, -0.0169, 0.4200, 0.0000, 0.4200, 0.0120, 0.4100, -0.0049, 0.4000, -0.0159, 0.3900, -0.0172, "
 "0.3800, -0.0084, 0.3700, 0.0075, 0.3600, 0.0250, 0.3500, 0.0380, 0.3400, 0.0419, 0.3300, 0.0355, 0.3200, 0.0208, "
 "0.3100, 0.0032, 0.3000, -0.0115, 0.2900, -0.0179, 0.2800, -0.0140, 0.2700, -0.0010, 0.2600, 0.0165, 0.2500, 0.0324, "
 "0.2400, 0.0412, 0.2300, 0.0399, 0.2200, 0.0289, 0.2100, 0.0120, 0.2000, -0.0049, 0.1900, -0.0159, 0.1800, -0.0172, "
 "0.1700, -0.0084, 0.1600, 0.0075, 0.1500, 0.0250, 0.1400, 0.0380, 0.1300, 0.0419, 0.1200, 0.0355, 0.1100, 0.0208, "
 "0.1000, 0.0032, 0.0900, -0.0115, 0.0800, -0.0179, 0.0700, -0.0140, 0.0600, -0.0010, 0.0500, 0.0165, 0.0400, 0.0324, "
 "0.0300, 0.0412, 0.0200, 0.0399, 0.0100, 0.0289, 0.0000, 0.0120)")
S('[sub_resource type="QuadMesh" id="pane"]\nsize = Vector2(%g, %g)' % (WIN_W, WIN_H))

def window(name, centre_along, wall):
    # local frame: a Node3D at the window's centre on the inner wall face, +Z into the room, X along the wall
    if wall == "s":
        pos, ry = (centre_along, 0, 5.0), 180
    else:  # w
        pos, ry = (-7.0, 0, centre_along), 90
    w = node(name, "Node3D", ".", {"position": v3(pos), "rotation_degrees": v3((0, ry, 0))})
    node("Glass", "MeshInstance3D", w, {"position": v3((0, SILL + WIN_H / 2, -0.17)), "mesh": 'SubResource("pane")',
         "surface_material_override/0": 'ExtResource("glass")', "cast_shadow": "0"})
    f = comb("Bars", w)
    box("Mullion", f, (0, SILL + WIN_H / 2, -0.17), (0.05, WIN_H, 0.06), "trim")
    box("Transom", f, (0, SILL + 1.0, -0.17), (WIN_W, 0.045, 0.06), "trim")
    box("Stop", f, (0, SILL + WIN_H / 2, -0.17), (WIN_W + 0.02, WIN_H + 0.02, 0.03), "trim")
    box("StopCut", f, (0, SILL + WIN_H / 2, -0.17), (WIN_W - 0.08, WIN_H - 0.08, 0.2), "trim", op=2)
    box("Board", f, (0, SILL - 0.02, 0.06), (WIN_W + 0.3, 0.03, 0.14), "trim")
    ln = comb("Lining", w)
    for sx in (-1, 1):
        box(f"Jamb{sx>0:d}", ln, (sx * (WIN_W / 2 - 0.01), SILL + WIN_H / 2, -0.15), (0.02, WIN_H, 0.3), "steel_grey")
    box("Head", ln, (0, SILL + WIN_H - 0.01, -0.15), (WIN_W, 0.02, 0.3), "steel_grey")
    box("Sill", ln, (0, SILL + 0.01, -0.15), (WIN_W, 0.02, 0.3), "steel_grey")
    # curtain rail + brackets
    r = comb("Rail", w)
    cyl("Rod", r, (0, 2.4, 0.09), 0.011, WIN_W + 0.9, "galv", rot=(0, 0, 90), sides=8)
    for s in (-1, 1):
        box(f"Bracket{s>0:d}", r, (s * (WIN_W / 2 + 0.38), 2.4, 0.05), (0.02, 0.025, 0.09), "galv")
        cyl(f"Finial{s>0:d}", r, (s * (WIN_W / 2 + 0.455), 2.4, 0.09), 0.018, 0.03, "galv", rot=(0, 0, 90), sides=8)
    # curtains: drawn back either side, floor length, from the rail
    for s in (-1, 1):
        x0 = s * (WIN_W / 2 + 0.02) if s > 0 else -(WIN_W / 2 + 0.44)
        node(f"Curtain{s>0:d}", "CSGPolygon3D", w, {
            "position": v3((x0, 0.015, 0.09)), "rotation_degrees": v3((90, 0, 0)),
            "polygon": CURTAIN, "depth": 2.37, "material": 'ExtResource("curtain")'})
    # radiator under the window
    rd = comb("Radiator", w)
    box("Body", rd, (0, 0.42, 0.06), (1.0, 0.5, 0.07), "enamel")
    for i in range(16):
        box(f"Groove{i}", rd, (-0.45 + i * 0.06, 0.42, 0.095), (0.012, 0.44, 0.012), "enamel", op=2)
    box("Top", rd, (0, 0.675, 0.06), (1.0, 0.01, 0.09), "enamel")
    for s in (-1, 1):
        box(f"Bracket{s>0:d}", rd, (s * 0.42, 0.42, 0.012), (0.03, 0.08, 0.025), "dark")
        cyl(f"Pipe{s>0:d}", rd, (s * 0.53, 0.09, 0.06), 0.011, 0.16, "enamel", sides=8)
    cyl("Valve", rd, (0.53, 0.2, 0.06), 0.02, 0.06, "enamel", sides=10)
    static_box("RadiatorBody", w, (0, 0.42, 0.06), (1.0, 0.5, 0.08))
    return w

window("WindowSW", -5.5, "s")
window("WindowSE", -2.5, "s")
window("WindowW", -2.5, "w")

# --------------------------------------------------------------------------------------------
# Doors (domestic leaves; the hinge node's origin is on the hinge line at floor level)
def door_leaf(name, hinge, base_ry, open_angle, width, slab_z, mat="door_paint", start_open=False, panel=True):
    d = node(name, "Node3D", ".", {"position": v3(hinge), "rotation_degrees": v3((0, base_ry, 0)),
             "script": 'ExtResource("door")', "open_angle": open_angle, "start_open": "true" if start_open else "false"})
    body = node("Body", "AnimatableBody3D", d, {"sync_to_physics": "false"})
    sid = f"shape_{name}"
    S(f'[sub_resource type="BoxShape3D" id="{sid}"]\nsize = {v3((width, 2.08, 0.045))}')
    node("Shape", "CollisionShape3D", body, {"position": v3((width / 2, 1.045, slab_z)), "shape": f'SubResource("{sid}")'})
    c = comb("Leaf", body)
    box("Slab", c, (width / 2, 1.045, slab_z), (width, 2.08, 0.045), mat)
    if panel:
        for zs in (-1, 1):
            zf = slab_z + zs * 0.0225
            box(f"PanelTop{zs>0:d}", c, (width / 2, 1.55, zf), (width - 0.24, 0.8, 0.008), mat, op=2)
            box(f"PanelBot{zs>0:d}", c, (width / 2, 0.55, zf), (width - 0.24, 0.8, 0.008), mat, op=2)
    for zs in (-1, 1):
        zf = slab_z + zs * 0.045
        box(f"Rose{zs>0:d}", c, (width - 0.07, 1.0, slab_z + zs * 0.026), (0.035, 0.13, 0.008), "steel")
        box(f"Lever{zs>0:d}", c, (width - 0.12, 1.06, zf + zs * 0.02), (0.12, 0.018, 0.018), "steel")
        box(f"Neck{zs>0:d}", c, (width - 0.07, 1.06, slab_z + zs * 0.04), (0.018, 0.018, 0.035), "steel")
    return d

# T2 commons -> boot room: hinge on the west jamb, opens north into the commons, left open.
door_leaf("DoorBootRoom", (3.06, 0, 5.0), 0, 90.0, 0.88, 0.0225, start_open=True)
# T3 commons -> laundry: hinge on the north jamb, opens west into the laundry, left open.
door_leaf("DoorLaundry", (-7.255, 0, 2.06), -90, -90.0, 0.88, 0.0225, start_open=True)
# T5 commons -> L-1 stair: hinge on the west jamb, opens south into the commons, shut.
door_leaf("DoorStair", (5.16, 0, -5.0), 0, -92.0, 1.08, -0.0225, mat="enamel", panel=False)

# --------------------------------------------------------------------------------------------
# Kitchen run along the north wall (wall face z = -5.0), x -7.0 .. -1.0
k = comb("KitchenUnits", col=True)
# fridge-freezer
box("Fridge", k, (-6.68, 0.925, -4.675), (0.6, 1.85, 0.65), "enamel")
box("FridgeGap", k, (-6.68, 0.78, -4.35), (0.62, 0.008, 0.02), "dark", op=2)
for i, (y0, y1) in enumerate(((0.12, 0.7), (0.9, 1.7))):
    box(f"FridgeHandle{i}", k, (-6.42, (y0 + y1) / 2, -4.33), (0.02, y1 - y0, 0.025), "steel")
box("FridgeKick", k, (-6.68, 0.03, -4.36), (0.56, 0.06, 0.02), "dark")
# base carcass + plinth (stove slot -5.7..-5.1 left open)
for nm, x0, x1 in (("BaseW", -6.36, -5.7), ("BaseE", -5.1, -1.0)):
    cx, w = (x0 + x1) / 2, x1 - x0
    box(nm, k, (cx, 0.48, -4.73), (w, 0.76, 0.54), "unit_paint")
    box(nm + "Back", k, (cx, 0.48, -4.455), (w, 0.76, 0.01), "dark")
    box(nm + "Plinth", k, (cx, 0.05, -4.75), (w, 0.1, 0.5), "dark")
    box(nm + "Top", k, (cx, 0.88, -4.69), (w + (0.02 if nm == "BaseE" else 0), 0.04, 0.62), "worktop")
box("EndPanel", k, (-0.99, 0.45, -4.7), (0.02, 0.9, 0.6), "unit_paint")
# fronts (x0, x1, kind) kind: d=door, dr=drawers
fronts = [(-6.36, -5.7, "dr"), (-5.1, -4.5, "d"), (-4.5, -3.9, "dr"), (-3.9, -3.45, "d"), (-3.45, -3.0, "d"),
          (-3.0, -2.4, "d"), (-2.4, -1.6, "dd"), (-1.6, -1.0, "dr")]
fi = 0
def front(x0, x1, y0, y1, z=-4.44, handle="top"):
    global fi
    g = 0.0025
    box(f"Front{fi}", k, ((x0 + x1) / 2, (y0 + y1) / 2, z), (x1 - x0 - 2 * g, y1 - y0 - 2 * g, 0.018), "unit_paint")
    hx = (x0 + x1) / 2
    hy = y1 - 0.045 if handle == "top" else y0 + 0.05
    box(f"Handle{fi}", k, (hx, hy, z + 0.022), (min(0.16, (x1 - x0) * 0.5), 0.012, 0.012), "steel")
    fi += 1
for x0, x1, kind in fronts:
    if kind == "d":
        front(x0, x1, 0.1, 0.86)
    elif kind == "dd":
        m = (x0 + x1) / 2
        front(x0, m, 0.1, 0.86); front(m, x1, 0.1, 0.86)
    else:
        front(x0, x1, 0.66, 0.86); front(x0, x1, 0.38, 0.66); front(x0, x1, 0.1, 0.38)
# sink: steel liner under the worktop, two bowls cut through both
box("SinkLiner", k, (-3.45, 0.79, -4.70), (0.82, 0.2, 0.46), "steel")
box("SinkRim", k, (-3.45, 0.902, -4.70), (0.86, 0.004, 0.5), "steel")
box("BowlL", k, (-3.65, 0.81, -4.70), (0.36, 0.2, 0.38), "steel", op=2)
box("BowlR", k, (-3.24, 0.81, -4.70), (0.3, 0.2, 0.38), "steel", op=2)
# splashback tiles
box("Splash", k, (-3.66, 1.175, -4.995), (5.32, 0.55, 0.012), "tiles")
# wall cupboards (x -6.32..-5.7 and -5.1..-2.4, then open shelves -2.4..-1.0)
for nm, x0, x1 in (("WallW", -6.32, -5.7), ("WallE", -5.1, -2.4)):
    cx, w = (x0 + x1) / 2, x1 - x0
    box(nm, k, (cx, 1.8, -4.835), (w, 0.7, 0.33), "unit_paint")
    box(nm + "Back", k, (cx, 1.8, -4.668), (w, 0.7, 0.004), "dark")
    n = max(1, round(w / 0.45))
    for i in range(n):
        a = x0 + w * i / n; b = x0 + w * (i + 1) / n
        front(a, b, 1.45, 2.15, z=-4.66, handle="bottom")
# open shelves
for i, y in enumerate((1.5, 1.85, 2.15)):
    box(f"Shelf{i}", k, (-1.7, y, -4.86), (1.4, 0.025, 0.28), "worktop")
box("ShelfSideE", k, (-1.0, 1.825, -4.86), (0.02, 0.68, 0.28), "worktop")
# hood over the cooker
box("Hood", k, (-5.4, 1.56, -4.79), (0.6, 0.1, 0.42), "steel")
box("HoodLip", k, (-5.4, 1.505, -4.585), (0.6, 0.012, 0.02), "dark")
# tap
cyl("TapBase", k, (-3.45, 0.93, -4.93), 0.025, 0.06, "steel")
cyl("TapStem", k, (-3.45, 1.08, -4.93), 0.012, 0.3, "steel", sides=8)
cyl("TapSpout", k, (-3.45, 1.22, -4.8), 0.011, 0.26, "steel", rot=(90, 0, 0), sides=8)
cyl("TapNose", k, (-3.45, 1.18, -4.68), 0.011, 0.08, "steel", sides=8)
cyl("TapLever", k, (-3.37, 1.0, -4.93), 0.008, 0.1, "steel", rot=(0, 0, 70), sides=6)

inst("Cooker", "electric_stove", ".", (-5.4, 0, -4.68))
# cooking pot on the hob, kettle etc. on worktops
inst("Pot", "arctic_cooking_pot", ".", (-5.52, 0.86, -4.8), scale=0.09)
inst("Cookbooks", "arctic_book_row", ".", (-6.1, 0.9, -4.88), rot=(0, 90, 0), scale=0.11)
# chopping board leaning on the splashback, a bowl, a dish rack of plates
cb = comb("Counter")
box("Board", cb, (-4.55, 1.08, -4.93), (0.42, 0.3, 0.02), "worktop", rot=(-12, 0, 0))
box("Rack", cb, (-2.8, 0.95, -4.75), (0.42, 0.1, 0.3), "steel")
box("RackCut", cb, (-2.8, 0.97, -4.75), (0.38, 0.1, 0.26), "steel", op=2)
for i in range(5):
    cyl(f"RackPlate{i}", cb, (-2.95 + i * 0.07, 1.06, -4.75), 0.11, 0.008, "enamel", rot=(0, 0, 90), sides=16)
box("Towel", cb, (-4.8, 0.74, -4.405), (0.22, 0.32, 0.012), "curtain")
cyl("TowelRail", cb, (-4.8, 0.87, -4.39), 0.008, 0.4, "steel", rot=(0, 0, 90), sides=6)
cyl("Soap", cb, (-3.1, 0.99, -4.93), 0.03, 0.18, "shade_green", sides=10)
inst("Bowl", "arctic_soup_bowl", ".", (-4.2, 0.9, -4.75), scale=0.9)
# crockery on the open shelves
for i in range(4):
    inst(f"ShelfMug{i}", "arctic_white_mug", ".", (-2.25 + i * 0.13, 1.5126, -4.86), rot=(0, 30 + i * 15, 0), scale=0.006)
for i in range(3):
    inst(f"ShelfPlate{i}", "arctic_white_plate", ".", (-1.45, 1.872 + i * 0.016, -4.86))
inst("ShelfBooks", "arctic_book_row", ".", (-1.75, 2.163, -4.86), rot=(0, 90, 0), scale=0.1)

# --------------------------------------------------------------------------------------------
# Dining table and chairs
TX, TZ = -2.3, -0.3   # south of the peninsula; the pendant hangs 1.2 m clear of Beam0 (x -3.5)
t = comb("Table")
box("Top", t, (TX, 0.73, TZ), (1.8, 0.035, 0.9), "worktop")
box("Apron", t, (TX, 0.66, TZ), (1.62, 0.1, 0.72), "worktop")
box("ApronCut", t, (TX, 0.66, TZ), (1.58, 0.12, 0.68), "worktop", op=2)
for sx in (-1, 1):
    for sz in (-1, 1):
        box(f"Leg{sx>0:d}{sz>0:d}", t, (TX + sx * 0.8, 0.356, TZ + sz * 0.35), (0.055, 0.712, 0.055), "worktop")
static_box("TableBody", ".", (TX, 0.375, TZ), (1.8, 0.75, 0.9))
inst("ChairN1", "chair", ".", (TX - 0.42, 0, TZ - 0.62), rot=(0, 0, 0))
inst("ChairN2", "chair", ".", (TX + 0.42, 0, TZ - 0.6), rot=(0, 0, 0))
inst("ChairS1", "chair", ".", (TX - 0.4, 0, TZ + 0.62), rot=(0, 180, 0))
inst("ChairS2", "chair", ".", (TX + 0.55, 0, TZ + 0.95), rot=(0, 167, 0))   # pulled out: the one in use
# one place set, at the pulled-out chair
inst("Plate", "arctic_white_plate", ".", (TX + 0.5, 0.757, TZ + 0.2))
inst("Mug", "arctic_white_mug", ".", (TX + 0.78, 0.7497, TZ + 0.12), rot=(0, 200, 0), scale=0.006)
inst("TableBook", "book", ".", (TX + 0.05, 0.748, TZ + 0.1), rot=(0, 12, 0))

# pendant over the table
pd = comb("Pendant")
cyl("Canopy", pd, (TX, 3.18, TZ), 0.05, 0.03, "enamel", sides=16)
cyl("Cord", pd, (TX, 2.53, TZ), 0.005, 1.3, "dark", sides=4)
S('[sub_resource type="CylinderMesh" id="shade"]\ntop_radius = 0.05\nbottom_radius = 0.2\nheight = 0.17\nradial_segments = 24\nrings = 1\ncap_top = true\ncap_bottom = false')
node("PendantShade", "MeshInstance3D", ".", {"position": v3((TX, 1.79, TZ)), "mesh": 'SubResource("shade")',
     "surface_material_override/0": 'ExtResource("shade_green")', "cast_shadow": "0"})

# --------------------------------------------------------------------------------------------
# Two plain chairs by the south windows, a small side table between
inst("WindowChairW", "arctic_reading_armchair", ".", (-6.05, 0, 3.55), rot=(0, 220, 0))
static_box("WindowChairWBody", ".", (-6.05, 0.37, 3.55), (0.72, 0.75, 0.66), rot=(0, 220, 0))
inst("SideTable", "side_table_01", ".", (-6.55, 0, 4.45))
inst("SideBook", "book", ".", (-6.55, 0.45, 4.45), rot=(0, -20, 0))

# --------------------------------------------------------------------------------------------
# Zoning. A stub wall under the middle beam (x 0) closes the kitchen on the east; a peninsula on
# its south side separates it from the dining table; a dropped ceiling (soffit, underside 2.45)
# over the whole kitchen lowers it and carries the worktop downlights.
zn = comb("Zoning", col=True)
box("Partition", zn, (0, 1.42, -3.675), (0.15, 2.84, 2.65), "wall_plaster")       # z -5 .. -2.35, up to the beam
for s_ in (-1, 1):
    box(f"PartSkirt{s_>0:d}", zn, (s_ * 0.081, 0.06, -3.675), (0.012, 0.12, 2.65), "trim")
box("PartSkirtEnd", zn, (0, 0.06, -2.344), (0.174, 0.12, 0.012), "trim")
box("PartBead", zn, (0, 1.42, -2.347), (0.16, 2.84, 0.006), "trim")
box("Soffit", zn, (-3.5375, 2.825, -3.675), (6.925, 0.75, 2.65), "ceiling")
box("SoffitLip", zn, (-3.5375, 2.455, -2.352), (6.925, 0.02, 0.012), "trim")
# extract duct from the hood up into the soffit
box("Duct", zn, (-5.4, 2.03, -4.84), (0.26, 0.86, 0.26), "steel")
# things kept on top of the wall cupboards
box("TopBoxA", zn, (-4.6, 2.26, -4.84), (0.4, 0.22, 0.3), "roof")
box("TopBoxB", zn, (-4.25, 2.22, -4.86), (0.26, 0.14, 0.24), "curtain")
cyl("TopPot", zn, (-2.9, 2.27, -4.84), 0.16, 0.24, "steel", sides=16)

# peninsula: base units facing the kitchen (north), open shelves facing the table (south)
pn = comb("Peninsula", col=True)
PZ = -2.65
PX0, PX1 = -4.6, -0.075
PC, PW = (PX0 + PX1) / 2, PX1 - PX0
box("Carcass", pn, (PC, 0.48, PZ), (PW, 0.76, 0.58), "unit_paint")
box("Plinth", pn, (PC, 0.05, PZ), (PW - 0.02, 0.1, 0.52), "dark")
box("Top", pn, (PC - 0.02, 0.88, PZ), (PW + 0.04, 0.04, 0.64), "worktop")
box("EndPanel", pn, (PX0 - 0.01, 0.45, PZ), (0.02, 0.9, 0.62), "unit_paint")
for i in range(7):
    a = PX0 + i * PW / 7; b = a + PW / 7
    box(f"Front{i}", pn, ((a + b) / 2, 0.48, PZ - 0.299), (PW / 7 - 0.005, 0.755, 0.018), "unit_paint")
    box(f"Handle{i}", pn, ((a + b) / 2, 0.81, PZ - 0.32), (0.16, 0.012, 0.012), "steel")
bays = ((-4.05, 0.95), (-3.0, 0.95), (-1.95, 0.95), (-0.9, 0.95))
for i, (cx_, w_) in enumerate(bays):
    box(f"Bay{i}", pn, (cx_, 0.49, PZ + 0.15), (w_, 0.7, 0.3), "chairwood", op=2)
    box(f"BayShelf{i}", pn, (cx_, 0.49, PZ + 0.13), (w_, 0.02, 0.26), "worktop")
inst("PenBooks0", "arctic_book_row", ".", (-4.25, 0.14, PZ + 0.14), rot=(0, 90, 0), scale=0.1)
inst("PenBooks1", "arctic_book_row", ".", (-2.8, 0.5, PZ + 0.14), rot=(0, 90, 0), scale=0.1)
inst("PenBasket", "arctic_laundry_basket", ".", (-1.95, 0.14, PZ + 0.1), rot=(0, 5, 0), scale=0.28)
inst("PenTextile", "arctic_folded_textile", ".", (-3.85, 0.5, PZ + 0.12), rot=(0, 3, 0), scale=1.3)
for i in range(3):
    cyl(f"Jar{i}", pn, (-1.12 + i * 0.16, 0.6, PZ + 0.12), 0.05, 0.2, "glass", sides=12)
inst("PenStack", "bookstack", ".", (-0.9, 0.14, PZ + 0.1))
inst("PenBooks2", "arctic_book_row", ".", (-3.1, 0.14, PZ + 0.14), rot=(0, 90, 0), scale=0.1)
# on top: a bowl, a jug, a folded newspaper, a plant at the partition end
inst("PenBowl", "arctic_soup_bowl", ".", (-2.3, 0.9, PZ + 0.05), scale=1.2)
cyl("Jug", pn, (-1.8, 0.99, PZ - 0.1), 0.055, 0.18, "enamel", sides=14)
box("Paper", pn, (-3.4, 0.905, PZ + 0.08), (0.3, 0.01, 0.4), "enamel", rot=(0, 14, 0))
inst("PenPlant", "potted_plant_02", ".", (-0.4, 0.9, PZ))

# --------------------------------------------------------------------------------------------
# Dresser on the west wall between the window and the laundry door (plates, cups, tins)
DZ = -0.55
dr = comb("Dresser", col=True)
box("Base", dr, (-6.78, 0.44, DZ), (0.44, 0.78, 1.5), "chairwood")
box("BasePlinth", dr, (-6.8, 0.04, DZ), (0.38, 0.08, 1.46), "dark")
box("BaseTop", dr, (-6.77, 0.85, DZ), (0.48, 0.03, 1.56), "chairwood")
for i, z0 in enumerate((-1.3, -0.55)):
    box(f"Drawer{i}", dr, (-6.555, 0.72, z0 + 0.375), (0.016, 0.16, 0.72), "chairwood")
    box(f"DrawerPull{i}", dr, (-6.54, 0.72, z0 + 0.375), (0.014, 0.018, 0.12), "steel")
    box(f"Door{i}", dr, (-6.555, 0.36, z0 + 0.375), (0.016, 0.5, 0.72), "chairwood")
    box(f"DoorKnob{i}", dr, (-6.54, 0.5, z0 + (0.68 if i == 0 else 0.07)), (0.014, 0.05, 0.02), "steel")
box("RackBack", dr, (-6.985, 1.5, DZ), (0.02, 1.3, 1.5), "chairwood")
for i, z in enumerate((DZ - 0.74, DZ + 0.74)):
    box(f"RackSide{i}", dr, (-6.89, 1.5, z), (0.22, 1.3, 0.025), "chairwood")
for i, y in enumerate((1.25, 1.6, 1.95)):
    box(f"RackShelf{i}", dr, (-6.89, y, DZ), (0.2, 0.022, 1.46), "chairwood")
    box(f"PlateRail{i}", dr, (-6.8, y + 0.05, DZ), (0.012, 0.02, 1.46), "chairwood")
box("Cornice", dr, (-6.87, 2.17, DZ), (0.27, 0.05, 1.54), "chairwood")
# plates stood on the two upper shelves, leaning back on the rack
for row, y in ((0, 1.6), (1, 1.95)):
    for i in range(6):
        cyl(f"DPlate{row}{i}", dr, (-6.9, y + 0.12, DZ - 0.6 + i * 0.24), 0.11 if row == 0 else 0.09, 0.012, "enamel",
            rot=(0, 0, 78), sides=18)
for i in range(5):
    inst(f"DMug{i}", "arctic_white_mug", ".", (-6.86, 1.2626, DZ - 0.55 + i * 0.26), rot=(0, 20 * i, 0), scale=0.006)
cyl("DTin0", dr, (-6.75, 0.95, DZ - 0.5), 0.07, 0.17, "shade_green", sides=16)
cyl("DTin1", dr, (-6.78, 0.93, DZ - 0.32), 0.05, 0.13, "roof", sides=16)
inst("DBooks", "arctic_book_row", ".", (-6.75, 0.865, DZ + 0.35), rot=(0, 0, 0), scale=0.1)

# --------------------------------------------------------------------------------------------
# Sitting area in the south-west: the sofa faces the two south windows (the weather), rug and
# coffee table between, the window armchair turned in, a floor lamp at the sofa's east end.
SX, SZ = -4.25, 2.42
inst("Sofa", "arctic_sofa", ".", (SX, 0.41, SZ), rot=(0, 0, 0), scale=2.3)
static_box("SofaBody", ".", (SX, 0.41, SZ), (2.31, 0.82, 0.89))
inst("SofaThrow", "arctic_folded_textile", ".", (SX - 0.85, 0.45, SZ - 0.1), rot=(0, 80, 0), scale=1.8)
sa = comb("Sitting")
box("Rug", sa, (SX, 0.004, 3.5), (2.6, 0.008, 2.0), "rug")
inst("CoffeeTable", "coffee_table_round_01", ".", (SX, 0, 3.6), scale=0.7)
static_box("CoffeeTableBody", ".", (SX, 0.17, 3.6), (0.8, 0.34, 0.8))
inst("CTMug", "arctic_white_mug", ".", (SX + 0.18, 0.3437, 3.5), rot=(0, 70, 0), scale=0.006)
inst("CTBook", "book", ".", (SX - 0.12, 0.343, 3.65), rot=(0, -30, 0))
inst("CTBinoculars", "binoculars", ".", (SX + 0.05, 0.343, 3.85), rot=(0, 120, 0))
inst("FloorLamp", "arctic_floor_lamp", ".", (-2.75, 0, 2.55))
static_box("FloorLampBody", ".", (-2.75, 0.8, 2.55), (0.3, 1.6, 0.3))
# low bookcase east of the sofa (under the boot-door switch)
lb = comb("LowBookcase", col=True)
LBX0, LBX1 = -1.3, 1.3
box("Top", lb, ((LBX0 + LBX1) / 2, 0.84, 4.82), (LBX1 - LBX0, 0.03, 0.34), "worktop")
for i, y in enumerate((0.06, 0.44)):
    box(f"Shelf{i}", lb, ((LBX0 + LBX1) / 2, y, 4.82), (LBX1 - LBX0 - 0.04, 0.022, 0.32), "worktop")
for i, x in enumerate((LBX0 + 0.011, LBX1 - 0.011)):
    box(f"Side{i}", lb, (x, 0.42, 4.82), (0.022, 0.84, 0.34), "worktop")
box("Back", lb, ((LBX0 + LBX1) / 2, 0.44, 4.985), (LBX1 - LBX0, 0.8, 0.01), "worktop")
box("Divider", lb, (0, 0.42, 4.82), (0.022, 0.8, 0.32), "worktop")
for i, (x, y, sc) in enumerate(((-0.95, 0.072, 0.1), (-0.4, 0.072, 0.095), (0.45, 0.072, 0.1), (-0.8, 0.452, 0.1), (0.75, 0.452, 0.1))):
    inst(f"LBBooks{i}", "arctic_book_row", ".", (x, y, 4.84), rot=(0, 90, 0), scale=sc)
inst("LBStack", "bookstack", ".", (0.2, 0.452, 4.82))
inst("LBStack2", "bookstack", ".", (-0.2, 0.855, 4.8), rot=(0, 25, 0))
inst("LBPlant", "potted_plant_01", ".", (1.0, 0.855, 4.8), scale=0.55)
inst("LBBowl", "arctic_soup_bowl", ".", (-0.85, 0.855, 4.82), scale=0.9)
# a framed print over the bookcase (the old photograph moves here too)
S('[sub_resource type="StandardMaterial3D" id="print_mat"]\nalbedo_texture = ExtResource("printtex")\nroughness = 0.5\ntexture_filter = 5')
S('[sub_resource type="QuadMesh" id="print_q"]\nsize = Vector2(0.56, 0.42)')
pf = comb("PrintFrame")
box("Frame", pf, (-0.5, 1.55, 4.988), (0.56, 0.42, 0.02), "dark")
node("Print", "MeshInstance3D", ".", {"position": v3((-0.5, 1.55, 4.975)), "rotation_degrees": v3((0, 180, 0)),
     "mesh": 'SubResource("print_q")', "surface_material_override/0": 'SubResource("print_mat")'})

# --------------------------------------------------------------------------------------------
# Station desk on the north wall east of the partition: where the paperwork gets done
DX = 2.2
inst("Desk", "metal_office_desk", ".", (DX, 0, -4.62), scale=(0.8, 0.95, 0.8))
static_box("DeskBody", ".", (DX, 0.375, -4.62), (1.6, 0.75, 0.76))
DY = 0.749
inst("DeskChair", "chair", ".", (DX - 0.1, 0, -3.8), rot=(0, 192, 0))
inst("Laptop", "arctic_laptop", ".", (DX - 0.15, DY, -4.72), rot=(0, 186, 0), scale=0.24)
inst("DeskLamp", "desk_lamp_arm_01", ".", (DX + 0.6, DY + 0.088, -4.82), rot=(0, 150, 0))
dk = comb("DeskThings")
box("PapersA", dk, (DX + 0.32, DY + 0.006, -4.5), (0.21, 0.012, 0.297), "enamel", rot=(0, -8, 0))
box("PapersB", dk, (DX + 0.36, DY + 0.014, -4.52), (0.21, 0.004, 0.297), "enamel", rot=(0, 5, 0))
for i, (c, w_) in enumerate((("shade_green", 0.06), ("dark", 0.05), ("door_paint", 0.07), ("dark", 0.06))):
    box(f"Binder{i}", dk, (DX - 0.72 + i * 0.075, DY + 0.16, -4.86), (w_, 0.31, 0.25), c)
inst("Logbook", "book", ".", (DX - 0.45, DY, -4.45), rot=(0, 8, 0))
inst("DeskMug", "arctic_white_mug", ".", (DX + 0.6, DY + 0.0007, -4.45), rot=(0, 140, 0), scale=0.006)
# filing cabinet with the handheld radio on it; a shelf of binders over it
inst("Filing", "filing", ".", (3.62, 0, -4.68))
static_box("FilingBody", ".", (3.62, 0.66, -4.68), (0.46, 1.32, 0.62))
inst("Radio2", "arctic_handheld_radio", ".", (3.7, 1.32 + 0.116, -4.75), rot=(0, 160, 0), scale=0.0005)
sh2 = comb("BinderShelf")
box("Board", sh2, (3.75, 1.9, -4.875), (1.2, 0.025, 0.25), "worktop")
for i, z in enumerate((3.3, 4.2)):
    box(f"Bracket{i}", sh2, (z, 1.85, -4.95), (0.02, 0.1, 0.1), "galv")
for i in range(9):
    c = ("dark", "shade_green", "door_paint", "roof")[i % 4]
    box(f"Binder{i}", sh2, (3.25 + i * 0.075 + (0.3 if i > 5 else 0), 2.07, -4.88), (0.06, 0.32, 0.24), c,
        rot=((0, 0, -12) if i == 8 else None))
# wall calendar on the partition's east face, beside the desk
S('[sub_resource type="StandardMaterial3D" id="cal_mat"]\nalbedo_texture = ExtResource("caltex")\nroughness = 0.8\ntexture_filter = 5')
S('[sub_resource type="QuadMesh" id="cal_q"]\nsize = Vector2(0.3, 0.45)')
node("Calendar", "MeshInstance3D", ".", {"position": v3((0.078, 1.55, -4.1)), "rotation_degrees": v3((0, 90, 0)),
     "mesh": 'SubResource("cal_q")', "surface_material_override/0": 'SubResource("cal_mat")'})

# --------------------------------------------------------------------------------------------
# Coffee corner on the east wall, north of the library door
CX = 6.77
cc = comb("CoffeeCounter", col=True)
box("Top", cc, (CX, 0.885, -2.8), (0.46, 0.03, 1.6), "worktop")
box("Bottom", cc, (CX, 0.08, -2.8), (0.44, 0.025, 1.56), "worktop")
box("Mid", cc, (CX, 0.46, -2.8), (0.44, 0.022, 1.56), "worktop")
for i, z in enumerate((-3.59, -2.8, -2.01)):
    box(f"Side{i}", cc, (CX, 0.44, z), (0.44, 0.87, 0.022), "worktop")
box("Back", cc, (6.99, 0.47, -2.8), (0.012, 0.8, 1.56), "worktop")
box("ShelfUp", cc, (6.88, 1.52, -2.8), (0.22, 0.025, 1.1), "worktop")
for i, z in enumerate((-3.25, -2.35)):
    box(f"ShelfBracket{i}", cc, (6.94, 1.47, z), (0.1, 0.1, 0.02), "galv")
inst("Kettle", "arctic_electric_kettle", ".", (6.75, 0.889, -2.35), rot=(0, -110, 0), scale=0.016)
inst("Moka", "arctic_moka_pot", ".", (6.78, 0.9, -2.85), rot=(0, -80, 0), scale=0.07)
inst("CoffeeMug1", "arctic_white_mug", ".", (6.68, 0.8997, -3.15), rot=(0, 40, 0), scale=0.006)
inst("CoffeeMug2", "arctic_white_mug", ".", (6.62, 0.8997, -3.32), rot=(0, 160, 0), scale=0.006)
ccp = comb("CoffeeThings")
cyl("Tin", ccp, (6.84, 0.98, -3.45), 0.055, 0.16, "shade_green", sides=16)
cyl("TinLid", ccp, (6.84, 1.065, -3.45), 0.057, 0.012, "steel", sides=16)
cyl("Grinder", ccp, (6.86, 1.0, -3.12), 0.045, 0.2, "steel", sides=12)
cyl("GrinderTop", ccp, (6.86, 1.11, -3.12), 0.03, 0.02, "dark", sides=12)
for i in range(4):
    inst(f"UpMug{i}", "arctic_white_mug", ".", (6.88, 1.5326, -3.3 + i * 0.12), rot=(0, 70 + 20 * i, 0), scale=0.006)
inst("CoffeeBooks", "arctic_book_row", ".", (6.8, 0.0925, -3.4), scale=0.1)
inst("CoffeeTextile", "arctic_folded_textile", ".", (6.78, 0.471, -2.4), scale=1.6)
# wall lamp over the counter (a personal, warm one)
wl = comb("WallLamp")
box("Plate", wl, (6.985, 1.95, -2.5), (0.02, 0.12, 0.07), "dark")
cyl("Arm", wl, (6.86, 1.97, -2.5), 0.008, 0.26, "dark", rot=(0, 0, 90), sides=6)
node("WallLampShade", "MeshInstance3D", ".", {"position": v3((6.72, 1.92, -2.5)), "rotation_degrees": v3((0, 0, 12)),
     "mesh": 'SubResource("shade2")', "surface_material_override/0": 'ExtResource("dark")'})
S('[sub_resource type="CylinderMesh" id="shade2"]\ntop_radius = 0.035\nbottom_radius = 0.09\nheight = 0.14\nradial_segments = 16\nrings = 1\ncap_top = true\ncap_bottom = false')

# --------------------------------------------------------------------------------------------
# East side dressing: cupboard on the north wall, clock, noticeboard, extinguisher, plant
ed = comb("EastDressing", col=True)
box("Cupboard", ed, (-0.53, 1.0, -4.72), (0.9, 2.0, 0.56), "unit_paint")
box("CupboardSplit", ed, (-0.53, 1.0, -4.44), (0.006, 1.98, 0.02), "dark", op=2)
for s in (-1, 1):
    box(f"CupboardKnob{s>0:d}", ed, (-0.53 + s * 0.04, 1.05, -4.435), (0.012, 0.12, 0.016), "steel")

box("Board", ed, (6.99, 1.45, 2.4), (0.02, 0.8, 1.2), "worktop")
box("Cork", ed, (6.978, 1.45, 2.4), (0.006, 0.72, 1.12), "roof")
for i, (z, y, w, h) in enumerate(((2.05, 1.6, 0.21, 0.3), (2.35, 1.55, 0.21, 0.3), (2.7, 1.62, 0.15, 0.2), (2.55, 1.25, 0.3, 0.21))):
    box(f"Sheet{i}", ed, (6.973, y, z), (0.004, h, w), "enamel", rot=(i * 2 - 3, 0, 0))
# sideboard on the south wall east of the boot-room door: lamp, radio, a dish for keys; clock over it
sb = comb("Sideboard", col=True)
SBX0, SBX1, SBZ = 4.6, 6.6, 4.77
SBC = (SBX0 + SBX1) / 2
box("Carcass", sb, (SBC, 0.46, SBZ), (SBX1 - SBX0, 0.72, 0.44), "chairwood")
box("Plinth", sb, (SBC, 0.05, SBZ + 0.02), (SBX1 - SBX0 - 0.06, 0.1, 0.38), "dark")
box("Top", sb, (SBC, 0.835, SBZ - 0.01), (SBX1 - SBX0 + 0.03, 0.03, 0.47), "chairwood")
for i in range(4):
    a = SBX0 + i * 0.5
    box(f"Door{i}", sb, (a + 0.25, 0.46, SBZ - 0.229), (0.495, 0.7, 0.018), "chairwood")
    box(f"Knob{i}", sb, (a + (0.44 if i % 2 == 0 else 0.06), 0.62, SBZ - 0.245), (0.018, 0.05, 0.014), "steel")
box("Radio", sb, (5.05, 0.945, 4.85), (0.32, 0.19, 0.12), "dark")
box("RadioFace", sb, (5.05, 0.945, 4.788), (0.3, 0.17, 0.004), "galv")
cyl("RadioDial", sb, (5.14, 0.945, 4.784), 0.025, 0.01, "dark", rot=(90, 0, 0), sides=12)
box("RadioGrille", sb, (4.99, 0.945, 4.784), (0.13, 0.12, 0.004), "roof")
cyl("RadioAerial", sb, (5.17, 1.115, 4.88), 0.003, 0.32, "steel", rot=(0, 0, -25), sides=4)
inst("KeyDish", "arctic_soup_bowl", ".", (5.6, 0.85, 4.7), scale=0.8)
inst("SBLamp", "arctic_table_lamp", ".", (6.2 - 14.46, 0.85 - 2.197, 4.8 - 5.79))
inst("SBPlant", "potted_plant_02", ".", (4.78, 0.85, 4.8))
inst("Clock", "wall_clock", ".", (5.6, 1.7, 4.99), rot=(0, 180, 0))
# photograph over the bookcase, beside the print
S('[sub_resource type="StandardMaterial3D" id="photo_mat"]\nalbedo_texture = ExtResource("phototex")\nroughness = 0.35\ntexture_filter = 5')
S('[sub_resource type="StandardMaterial3D" id="map_mat"]\nalbedo_texture = ExtResource("maptex")\nroughness = 0.8\ntexture_filter = 5')
S('[sub_resource type="QuadMesh" id="photo_q"]\nsize = Vector2(0.4, 0.5)')
S('[sub_resource type="QuadMesh" id="map_q"]\nsize = Vector2(1.2, 0.8)')
box("PhotoBack", ed, (0.45, 1.58, 4.988), (0.44, 0.54, 0.02), "dark")
node("Photo", "MeshInstance3D", ".", {"position": v3((0.45, 1.58, 4.977)), "rotation_degrees": v3((0, 180, 0)),
     "mesh": 'SubResource("photo_q")', "surface_material_override/0": 'SubResource("photo_mat")'})
# survey map over the desk
box("MapFrame", ed, (DX, 1.72, -4.99), (1.24, 0.84, 0.02), "galv")
node("Map", "MeshInstance3D", ".", {"position": v3((DX, 1.72, -4.979)), "mesh": 'SubResource("map_q")',
     "surface_material_override/0": 'SubResource("map_mat")'})
# coats on the east wall by the boot-room door
inst("CoatHooks", "arctic_coat_hooks", ".", (7.061, 1.54, 4.55), rot=(0, -90, 0))
cb2 = comb("Coats")
box("Scarf", cb2, (6.88, 1.35, 4.42), (0.012, 0.75, 0.16), "shade_green")
box("Fleece", cb2, (6.87, 1.3, 3.95), (0.07, 0.72, 0.5), "rug", rot=(3, 0, 0))
box("FleeceSleeve", cb2, (6.83, 1.26, 3.95), (0.05, 0.6, 0.56), "rug")
box("FleeceCollar", cb2, (6.88, 1.68, 3.95), (0.08, 0.06, 0.22), "rug")
box("Bag", cb2, (6.86, 1.3, 4.72), (0.08, 0.38, 0.3), "roof", rot=(0, 0, 4))
# radiator on the east wall between the coffee corner and the library door
rr = comb("RadiatorE")
box("Body", rr, (6.93, 0.42, -1.45), (0.07, 0.5, 0.64), "enamel")
for i in range(10):
    box(f"Groove{i}", rr, (6.895, 0.42, -1.72 + i * 0.06), (0.012, 0.44, 0.012), "enamel", op=2)
cyl("Pipe", rr, (6.93, 0.09, -1.8), 0.011, 0.16, "enamel", sides=8)
static_box("RadiatorEBody", ".", (6.93, 0.42, -1.45), (0.08, 0.5, 0.64))
# heating flow and return: up the north-east corner and along the north wall under the ceiling
pp = comb("Pipes")
for i, (x, z) in enumerate(((6.9, -4.91), (6.8, -4.94))):
    cyl(f"Riser{i}", pp, (x, 1.6, z), 0.021, 3.2, "enamel", sides=10)
for i, y in enumerate((2.98, 3.06)):
    cyl(f"Run{i}", pp, (3.47, y, -4.93), 0.021, 6.8, "enamel", rot=(0, 0, 90), sides=10)
for i, x in enumerate((0.6, 2.2, 4.6, 6.2)):
    box(f"Clip{i}", pp, (x, 3.02, -4.97), (0.03, 0.15, 0.06), "dark")
for i, y in enumerate((0.6, 1.8)):
    box(f"RClip{i}", pp, (6.85, y, -4.97), (0.15, 0.03, 0.06), "dark")

# --------------------------------------------------------------------------------------------
# Laundry contents (interior x -11.3..-7.3, z 0.5..4.5, ceiling 2.7)
inst("Washer", "arctic_washing_machine", ".", (-10.9, 0, 0.85), rot=(0, 0, 0), scale=0.073)
inst("Dryer", "arctic_dryer", ".", (-10.2, 0, 0.85), rot=(0, 0, 0), scale=0.0011)
static_box("WasherBody", ".", (-10.55, 0.42, 0.85), (1.35, 0.84, 0.66))
lw = comb("LaundryFit", col=True)
box("Worktop", lw, (-10.55, 0.87, 0.85), (1.45, 0.03, 0.68), "worktop")
for i, y in enumerate((1.45, 1.8)):
    box(f"Shelf{i}", lw, (-11.15, y, 2.6), (0.3, 0.025, 1.6), "worktop")
    for j, z in enumerate((1.95, 3.25)):
        box(f"Bracket{i}{j}", lw, (-11.25, y - 0.05, z), (0.1, 0.1, 0.02), "galv")
cyl("Line", lw, (-9.3, 2.2, 4.0), 0.006, 3.9, "galv", rot=(0, 0, 90), sides=6)
for i in range(3):
    box(f"Hung{i}", lw, (-10.4 + i * 0.75, 1.95, 4.0), (0.5, 0.5, 0.006), "curtain")
# drying rack (airer) as thin bars
ar = comb("Airer", pos=(-1.3, 0, 0.1))
for s in (-1, 1):
    box(f"LegA{s>0:d}", ar, (-9.0 + s * 0.3, 0.45, 2.6), (0.015, 0.95, 0.015), "galv", rot=(0, 0, s * 20))
    box(f"LegB{s>0:d}", ar, (-9.0 + s * 0.3, 0.45, 3.4), (0.015, 0.95, 0.015), "galv", rot=(0, 0, s * 20))
for i in range(6):
    cyl(f"Bar{i}", ar, (-9.2 + i * 0.08, 0.9, 3.0), 0.005, 0.8, "galv", rot=(90, 0, 0), sides=4)
box("SheetA", ar, (-9.12, 0.74, 3.0), (0.006, 0.34, 0.72), "curtain", rot=(0, 0, -14))
box("SheetB", ar, (-8.98, 0.74, 3.0), (0.006, 0.34, 0.72), "curtain", rot=(0, 0, 14))
static_box("AirerBody", ".", (-10.3, 0.45, 3.1), (0.6, 0.9, 0.9))
inst("Basket", "arctic_laundry_basket", ".", (-8.2, 0, 1.0), rot=(0, 15, 0), scale=0.5)
for i in range(3):
    inst(f"Folded{i}", "arctic_folded_textile", ".", (-11.15, 1.4625 + i * 0.07, 2.0 + 0.0 * i), rot=(0, 90 + i * 7, 0), scale=1.4)
for i in range(2):
    inst(f"FoldedB{i}", "arctic_folded_textile", ".", (-11.15, 1.4625 + i * 0.07, 2.4), rot=(0, 85 + i * 9, 0), scale=1.4)

# --------------------------------------------------------------------------------------------
# Exterior: cladding, roof, coping, snow
ex = comb("Exterior")
def clad(nm, pos, size):
    box(nm, ex, pos, size, "cladding")
# south face of the commons, x -7.34..1.2 and 5.8..7.34 (the boot room covers 1.2..5.8)
clad("South", (-3.07, 1.75, 5.32), (8.54, 3.5, 0.04))
clad("SouthE", (6.57, 1.75, 5.32), (1.54, 3.5, 0.04))
for x in (-5.5, -2.5):
    box(f"SouthWin{x}", ex, (x, SILL + WIN_H / 2, 5.32), (WIN_W + 0.02, WIN_H + 0.02, 0.1), "cladding", op=2)
clad("North", (-1.62, 1.75, -5.32), (11.44, 3.5, 0.04))
clad("WestN", (-7.32, 1.75, -2.57), (0.04, 3.5, 5.54))
clad("WestS", (-7.32, 1.75, 5.07), (0.04, 3.5, 0.54))
box("WestWin", ex, (-7.32, SILL + WIN_H / 2, -2.5), (0.1, WIN_H + 0.02, WIN_W + 0.02), "cladding", op=2)
clad("EastN", (7.32, 1.75, -4.795), (0.04, 3.5, 1.09))
clad("EastS", (7.32, 1.75, 4.795), (0.04, 3.5, 1.09))
# laundry: x -11.6..-7.3, z 0.2..4.8, roof at 3.0
clad("LaundryW", (-11.62, 1.5, 2.5), (0.04, 3.0, 4.64))
clad("LaundryN", (-9.45, 1.5, 0.18), (4.3, 3.0, 0.04))
clad("LaundryS", (-9.45, 1.5, 4.82), (4.3, 3.0, 0.04))
# external window reveals in white steel
for nm, pos, size in (("RevealSW", (-5.5, SILL + WIN_H / 2, 5.37), (WIN_W + 0.16, WIN_H + 0.16, 0.06)),
                      ("RevealSE", (-2.5, SILL + WIN_H / 2, 5.37), (WIN_W + 0.16, WIN_H + 0.16, 0.06)),
                      ("RevealW", (-7.37, SILL + WIN_H / 2, -2.5), (0.06, WIN_H + 0.16, WIN_W + 0.16))):
    r = comb(nm)
    box("Frame", r, pos, size, "wsteel")
    cut = tuple(s - 0.16 if s > 0.1 else 0.3 for s in size)
    box("Cut", r, pos, cut, "wsteel", op=2)
# roofs: membrane slab, coping round the edge, flat compacted snow on top
rf = comb("Roof", col=True)
box("Commons", rf, (0, 3.53, 0), (14.68, 0.06, 10.68), "roof")
box("Laundry", rf, (-9.47, 3.03, 2.5), (4.34, 0.06, 4.68), "roof")
for nm, pos, size in (("CopN", (0, 3.6, -5.32), (14.72, 0.2, 0.08)), ("CopS", (0, 3.6, 5.32), (14.72, 0.2, 0.08)),
                      ("CopE", (7.32, 3.6, 0), (0.08, 0.2, 10.72)), ("CopW", (-7.32, 3.6, 0), (0.08, 0.2, 10.72)),
                      ("LCopN", (-9.47, 3.1, 0.18), (4.34, 0.2, 0.08)), ("LCopS", (-9.47, 3.1, 4.82), (4.34, 0.2, 0.08)),
                      ("LCopW", (-11.62, 3.1, 2.5), (0.08, 0.2, 4.72))):
    box(nm, rf, pos, size, "wsteel")
box("RoofSnow", rf, (0, 3.6, 0), (14.56, 0.12, 10.56), "snow")
box("LaundrySnow", rf, (-9.47, 3.09, 2.5), (4.24, 0.1, 4.56), "snow")
# weather mast on the commons roof (north-west corner)
wm = comb("WeatherMast")
cyl("Pole", wm, (-6.4, 5.1, -4.4), 0.03, 3.0, "galv", sides=8)
cyl("Base", wm, (-6.4, 3.68, -4.4), 0.12, 0.06, "galv", sides=8)
cyl("Cross", wm, (-6.4, 6.4, -4.4), 0.012, 0.9, "galv", rot=(0, 0, 90), sides=6)
for i, a in enumerate((0, 120, 240)):
    ax = -6.75 + 0.07 * math.cos(math.radians(a)); az = -4.4 + 0.07 * math.sin(math.radians(a))
    cyl(f"CupArm{i}", wm, (-6.75 + 0.035 * math.cos(math.radians(a)), 6.62, -4.4 + 0.035 * math.sin(math.radians(a))),
        0.004, 0.07, "galv", rot=(0, -a, 90), sides=4)
    node(f"Cup{i}", "CSGSphere3D", wm, {"position": v3((ax, 6.62, az)), "radius": 0.025, "radial_segments": 8, "rings": 4,
         "material": 'ExtResource("galv")'})
cyl("CupHub", wm, (-6.75, 6.52, -4.4), 0.008, 0.2, "galv", sides=6)
cyl("VanePost", wm, (-6.05, 6.55, -4.4), 0.008, 0.3, "galv", sides=6)
box("Vane", wm, (-5.95, 6.7, -4.4), (0.28, 0.1, 0.006), "galv")
box("Logger", wm, (-6.4, 4.4, -4.33), (0.22, 0.3, 0.1), "enamel")

# snow banked against the walls (sits on the Snowfield in the assembled place)
def drift(nm, pos, ry, length, reach, height, taper, seed):
    node(nm, "Node3D", ".", {"position": v3(pos), "rotation_degrees": v3((0, ry, 0)), "script": 'ExtResource("drift")',
         "length": length, "reach": reach, "height": height, "taper": taper, "seed": seed})
drift("DriftNorth", (-1.6, 0, -5.34), 180, 11.3, 3.6, 1.8, 4.0, 11)
drift("DriftSouth", (-3.05, 0, 5.34), 0, 8.4, 2.6, 0.7, 1.7, 12)
drift("DriftWest", (-7.34, 0, -2.55), -90, 5.5, 2.6, 0.8, 1.8, 13)
drift("DriftLaundryW", (-11.64, 0, 2.5), -90, 4.6, 2.6, 0.9, 2.0, 14)
drift("DriftLaundryS", (-9.45, 0, 4.84), 0, 4.2, 2.0, 0.55, 1.3, 15)

# --------------------------------------------------------------------------------------------
# Lights (every one with a visible fitting) and switches
NEUTRAL = "Color(1, 0.94, 0.86, 1)"
WARM = "Color(1, 0.8, 0.58, 1)"
def fixture(nm, pos, kind, color, energy, rng, shadows, group, extra=None, rot=None):
    p = {"position": v3(pos)}
    if rot: p["rotation_degrees"] = v3(rot)
    p.update({"script": 'ExtResource("fixture")', "kind": f'"{kind}"', "color": color, "energy": energy,
              "light_range": rng, "shadows": "true" if shadows else "false"})
    p.update(extra or {})
    return node(nm, "Node3D", ".", p, groups=[group])
# Night reads as pools: worktop downlights in the soffit, the pendant over the table, the sofa's floor
# lamp, the desk lamp, the coffee lamp and the sideboard lamp. Two dim opal domes light the hall
# between the doors. Only the pendant and the floor lamp cast shadows (no dome shadows: their wide
# cones put dotted PCF and beam shadows on the ceiling).
KWARM = "Color(1, 0.88, 0.72, 1)"
for i, (x, z) in enumerate(((-6.0, -4.3), (-4.45, -4.3), (-2.9, -4.3), (-1.4, -4.3), (-3.5, -2.65), (-1.2, -2.65))):
    fixture(f"Downlight{i}", (x, 2.45, z), "dome", KWARM, 0.3 if z < -3 else 0.22, 3.2, False, "commons_lights",
            {"dome_diameter": 0.1, "source_glow": 0.45})
fixture("DomeHallN", (1.75, 3.2, -1.2), "dome", NEUTRAL, 0.45, 6.0, False, "commons_lights", {"dome_diameter": 0.36, "source_glow": 0.7})
fixture("DomeHallS", (5.25, 3.2, 1.8), "dome", NEUTRAL, 0.4, 6.0, False, "commons_lights", {"dome_diameter": 0.36, "source_glow": 0.7})
fixture("PendantLight", (TX, 1.735, TZ), "dome", WARM, 2.0, 5.0, True, "commons_lights", {"dome_diameter": 0.3, "source_glow": 0.35})
fixture("FloorLampLight", (-2.75, 1.47, 2.55), "lamp", WARM, 0.9, 4.5, False, "commons_lights", {"source_glow": 0.5})
fixture("DeskLampLight", (DX + 0.45, DY + 0.64, -4.58), "bulb", WARM, 0.45, 2.6, False, "commons_lights", {"cord": 0.01, "source_glow": 0.3})
fixture("SideboardLampLight", (6.2, 1.25, 4.8), "bulb", WARM, 0.4, 3.5, False, "commons_lights", {"cord": 0.01, "source_glow": 0.3})
fixture("CoffeeLamp", (6.72, 1.9, -2.5), "bulb", WARM, 0.5, 3.0, False, "commons_lights", {"cord": 0.01, "source_glow": 0.3})
fixture("LaundryLight", (-9.3, 2.7, 2.6), "panel", NEUTRAL, 0.45, 4.5, True, "laundry_lights",
        {"panel_size": "Vector2(0.12, 1.2)", "source_glow": 0.8})

def switch(nm, pos, ry, group):
    node(nm, None, ".", {"position": v3(pos), "rotation_degrees": v3((0, ry, 0)), "fixture_group": f'&"{group}"'},
         instance="switch")
switch("SwitchBootDoor", (2.78, 1.2, 4.99), 180, "commons_lights")
switch("SwitchLibraryDoor", (6.99, 1.2, 1.25), -90, "commons_lights")
switch("SwitchLaundry", (-7.31, 1.2, 3.2), -90, "laundry_lights")

# --------------------------------------------------------------------------------------------
# Weather interiors and sound
node("CommonsIndoors", "Node3D", ".", {"script": 'ExtResource("indoors")', "size": "Vector3(14, 3.2, 10)", "daylight": 0.3, "reflections": "false",
     "base_ambient": "Color(0.95, 0.9, 0.82, 1)", "base_ambient_energy": 0.12})
node("LaundryIndoors", "Node3D", ".", {"position": "Vector3(-9.3, 0, 2.5)", "script": 'ExtResource("indoors")',
     "size": "Vector3(4, 2.7, 4)", "daylight": 0.1, "reflections": "false",
     "base_ambient": "Color(0.95, 0.93, 0.88, 1)", "base_ambient_energy": 0.15})
S('[sub_resource type="BoxShape3D" id="zone_commons"]\nsize = Vector3(14, 3.2, 10)')
S('[sub_resource type="BoxShape3D" id="zone_laundry"]\nsize = Vector3(4, 2.7, 4)')
z = node("CommonsTone", "Area3D", ".", {"script": 'ExtResource("zone")', "stream": 'ExtResource("hvac")', "volume_db": -20.0})
node("Shape", "CollisionShape3D", z, {"position": "Vector3(0, 1.6, 0)", "shape": 'SubResource("zone_commons")'})
# Inside the house: no sky reflections (with the Indoors probes off, every surface reflected the bright
# blizzard sky and the room washed out) and no volumetric haze (~7 ms). Outside views keep depth fog.
z = node("CommonsEnv", "Area3D", ".", {"script": 'ExtResource("envzone")',
         "overrides": '{"volumetric_fog_enabled": false, "reflected_light_source": 1}'})
node("Shape", "CollisionShape3D", z, {"position": "Vector3(0, 1.6, 0)", "shape": 'SubResource("zone_commons")'})
node("ShapeLaundry", "CollisionShape3D", z, {"position": "Vector3(-9.3, 1.35, 2.5)", "shape": 'SubResource("zone_laundry")'})
z = node("LaundryTone", "Area3D", ".", {"position": "Vector3(-9.3, 0, 2.5)", "script": 'ExtResource("zone")',
         "stream": 'ExtResource("tone")', "volume_db": -18.0})
node("Shape", "CollisionShape3D", z, {"position": "Vector3(0, 1.35, 0)", "shape": 'SubResource("zone_laundry")'})
node("FridgeHum", "AudioStreamPlayer3D", ".", {"position": "Vector3(-6.68, 1.0, -4.6)", "stream": 'ExtResource("fridgehum")',
     "volume_db": -14.0, "unit_size": 1.5, "max_distance": 12.0, "autoplay": "true"})
node("ClockTick", "AudioStreamPlayer3D", ".", {"position": "Vector3(5.6, 1.7, 4.95)", "stream": 'ExtResource("tick")',
     "volume_db": -22.0, "unit_size": 1.0, "max_distance": 8.0, "autoplay": "true"})

# --------------------------------------------------------------------------------------------
# Markers (wing frame = master frame here)
def shot(nm, pos, at, note):
    node(nm, "Marker3D", ".", {"position": v3(pos), "script": 'ExtResource("marker")', "aim": "true",
         "aim_at": v3(at), "note": f'"{note}"'})
def wp(nm, pos, order):
    node(nm, "Marker3D", ".", {"position": v3(pos), "script": 'ExtResource("marker")', "kind": '"waypoint"', "order": order})
shot("CmShotEntry", (3.75, 1.62, 3.9), (-1.5, 1.2, -5.0), "entering from the boot room: hall, desk and kitchen beyond, library door on the right")
shot("CmShotVault", (3.0, 1.62, -2.2), (25.0, 2.2, 3.2), "first sight of the vault through the library doorway")
shot("CmShotKitchen", (1.4, 1.62, 1.9), (-4.0, 1.0, -4.2), "dining table, peninsula and the kitchen under its soffit")
shot("CmShotWest", (5.0, 1.62, -3.2), (-5.5, 1.1, 3.8), "across the room to the sitting area and the south windows")
shot("CmShotCoffee", (4.4, 1.62, -0.6), (7.0, 1.2, -2.9), "coffee corner by the library door")
shot("CmShotWindow", (-4.0, 1.2, 2.5), (-4.0, 1.25, 6.0), "from the sofa: the two south windows and the weather")
shot("CmShotSitting", (-1.2, 1.62, -1.3), (-5.2, 0.7, 3.8), "from the table over the sofa to the windows")
shot("CmShotDesk", (4.3, 1.62, -1.6), (1.4, 1.0, -5.0), "the station desk under the map, the partition and the calendar")
shot("CmShotLaundry", (-7.7, 1.62, 3.9), (-10.7, 0.8, 0.9), "laundry from its door")
shot("CmShotLookBack", (12.0, 1.62, 0.3), (-6.0, 1.3, -1.5), "from the library back into the commons")
wp("CmWp201", (3.5, 0, 3.6), 201)
wp("CmWp202", (-9.3, 0, 2.3), 202)
wp("CmWp203", (-2.0, 0, -3.6), 203)
wp("CmWp204", (6.4, 0, 0.0), 204)
wp("CmWp701", (3.0, 0, -1.0), 701)
wp("CmWp702", (5.7, 0, -4.3), 702)

# --------------------------------------------------------------------------------------------
hdr = """; Commons wing (2026-12-06): the station's shared room and the laundry off its west side.
; Frame: wing origin = master (0, 0, 0) (MASTER_PLAN 2.2); local = master. +X east, -Z north.
; Commons interior x -7..7, z -5..5, floor 0, ceiling 3.2, walls 0.3 (owns all four walls).
; Laundry interior x -11.3..-7.3, z 0.5..4.5, ceiling 2.7, skip_walls "e".
; Openings (MASTER_PLAN 3): T4 east -> library 1.8 x 2.4 clear (cut 1.84 x 2.42, lined with 20 mm
; white steel), T2 south x 3.5 -> boot room, T3 west z 2.5 -> laundry, T5 north x 5.7 -> L-1 shaft.
; This wing lays the threshold plates at T2-T5 and hangs the leaves at T2, T3, T5.
; Windows: south x -5.5 and -2.5, west z -2.5; 1.2 x 1.3 at sill 0.9.
; Authoring helper (not needed to edit): the agent's gen_commons.py; edit this file directly."""
out = [hdr, f"[gd_scene format=3]", ""]
for typ, path, id_ in ext:
    out.append(f'[ext_resource type="{typ}" path="{path}" id="{id_}"]')
out.append("")
for s in subs:
    out.append(s); out.append("")
for n in nodes:
    out.append(n); out.append("")
open(OUT, "w").write("\n".join(out))
print("wrote", OUT, len(nodes), "nodes")
