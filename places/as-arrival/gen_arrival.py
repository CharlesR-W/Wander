# One-off authoring helper for places/arctic-station/wings/arrival.tscn (the output is a static,
# hand-editable scene; this script is scratch, not part of the project).
import math, subprocess, os, random

S = os.path.dirname(os.path.abspath(__file__))
GODOT = os.path.expanduser("~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64")
OUT = "/home/crw/Programming/Wander/places/arctic-station/wings/arrival.tscn"


def heights(pts):
    open(f"{S}/pts.txt", "w").write("\n".join(f"{x:.3f} {z:.3f}" for x, z in pts))
    subprocess.run([GODOT, "--headless", "--script", f"{S}/heights2.gd"], cwd=S, check=True,
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
    return [float(l.split()[2]) for l in open(f"{S}/hts.txt") if l.strip()]


def v3(x, y, z):
    return f"Vector3({x:.4g}, {y:.4g}, {z:.4g})"


def yrot_to(dx, dz):
    """rotation_degrees.y so that local -Z points along (dx, dz)."""
    return math.degrees(math.atan2(-dx, -dz))


def align_y(d):
    """rotation_degrees (x, y, 0) that turns local +Y onto direction d (YXZ order)."""
    l = math.sqrt(sum(c * c for c in d)); dx, dy, dz = (c / l for c in d)
    a = math.degrees(math.acos(max(-1, min(1, dy))))
    b = math.degrees(math.atan2(dx, dz))
    return a, b


nodes = []      # text blocks
subs = []       # sub_resource blocks


def node(name, typ, parent=".", props=None, script=None, instance=None):
    head = f'[node name="{name}"'
    if typ: head += f' type="{typ}"'
    head += f' parent="{parent}"'
    if instance: head += f' instance=ExtResource("{instance}")'
    head += "]"
    lines = [head]
    if script: lines.append(f'script = ExtResource("{script}")')
    for k, v in (props or {}).items():
        lines.append(f"{k} = {v}")
    nodes.append("\n".join(lines))


def sub(text):
    subs.append(text)


# ------------------------------------------------------------------ resources
EXT = [
    ("Script", "res://core/kit/room.gd", "room"),
    ("Script", "res://core/kit/fixture.gd", "fixture"),
    ("Script", "res://core/kit/markers.gd", "marker"),
    ("Script", "res://core/kit/snow_drift.gd", "drift"),
    ("Script", "res://core/kit/indoors.gd", "indoors"),
    ("Script", "res://core/kit/ambient_zone.gd", "tone"),
    ("Script", "res://places/arctic-station/props/arr_storm_door.gd", "door"),
    ("Script", "res://places/arctic-station/props/arr_wind_zone.gd", "wind"),
    ("PackedScene", "res://assets/shared/props/light_switch.tscn", "switch"),
    ("Material", "res://places/arctic-station/materials/arr_clad.tres", "clad"),
    ("Material", "res://places/arctic-station/materials/arr_hut_clad.tres", "hutclad"),
    ("Material", "res://places/arctic-station/materials/arr_door.tres", "leaf"),
    ("Material", "res://places/arctic-station/materials/arr_galv.tres", "galv"),
    ("Material", "res://places/arctic-station/materials/arr_rope.tres", "rope"),
    ("Material", "res://places/arctic-station/materials/arr_flag.tres", "flag"),
    ("Material", "res://places/arctic-station/materials/arr_black.tres", "black"),
    ("Material", "res://places/arctic-station/materials/arr_wet_mat.tres", "wetmat"),
    ("Material", "res://places/arctic-station/materials/arr_slush.tres", "slush"),
    ("Material", "res://places/arctic-station/materials/arr_wall.tres", "wall"),
    ("Material", "res://places/arctic-station/materials/arr_frost.tres", "frost"),
    ("Material", "res://places/arctic-station/materials/arr_bamboo.tres", "bamboo"),
    ("Material", "res://places/arctic-station/materials/arr_fleece.tres", "fleece"),
    ("Material", "res://places/arctic-station/materials/arr_white_plastic.tres", "plastic"),
    ("Material", "res://places/arctic-station/materials/arr_shell_red.tres", "shell"),
    ("Material", "res://assets/shared/materials/birch_ply.tres", "birch"),
    ("Material", "res://assets/shared/materials/white_steel.tres", "steel"),
    ("Material", "res://assets/library/textures/Rubber001/Rubber001.tres", "rubber"),
    ("Material", "res://assets/shared/materials/glass_clear.tres", "glass"),
    ("Texture2D", "res://places/arctic-station/materials/arr_prints_albedo.png", "prints_a"),
    ("Texture2D", "res://places/arctic-station/materials/arr_prints_normal.png", "prints_n"),
    ("AudioStream", "res://assets/shared/audio/ambience/arctic_blizzard_howl.ogg", "howl"),
    ("AudioStream", "res://assets/shared/audio/ambience/arctic_blizzard_field.ogg", "field"),
    ("AudioStream", "res://assets/shared/audio/ambience/arctic_wind_light.ogg", "breeze"),
    ("AudioStream", "res://assets/shared/audio/ambience/arctic_wind_muffled.ogg", "muffled"),
    ("AudioStream", "res://assets/shared/audio/ambience/arctic_hvac_soft.ogg", "hvac"),
    ("AudioStream", "res://assets/shared/audio/sfx/arctic_door_latch.ogg", "latch"),
    ("AudioStream", "res://assets/shared/audio/ambience/pc_fan.ogg", "fan"),
    ("AudioStream", "res://places/arctic-station/audio/fr_radiator_tick.ogg", "tick"),
    ("PackedScene", "res://assets/library/models/rubber_boots/rubber_boots.gltf", "wellies"),
    ("PackedScene", "res://assets/library/models/korean_fire_extinguisher_01/korean_fire_extinguisher_01.gltf", "extinguisher"),
]

# shared primitive meshes
sub('[sub_resource type="CylinderMesh" id="post_mesh"]\ntop_radius = 0.024\nbottom_radius = 0.024\nheight = 1.6\nradial_segments = 8\nrings = 1')
sub('[sub_resource type="CylinderMesh" id="pole_mesh"]\ntop_radius = 0.014\nbottom_radius = 0.018\nheight = 2.3\nradial_segments = 6\nrings = 1')
sub('[sub_resource type="QuadMesh" id="flag_mesh"]\nsize = Vector2(0.36, 0.24)\ncenter_offset = Vector3(0.18, 0, 0)')
sub('[sub_resource type="CylinderMesh" id="eye_mesh"]\ntop_radius = 0.04\nbottom_radius = 0.04\nheight = 0.03\nradial_segments = 8\nrings = 1')

# ------------------------------------------------------------------ boot room
node("Arrival", "Node3D", parent=None)
nodes[-1] = '[node name="Arrival" type="Node3D"]'

node("BootRoom", "Node3D", props={
    "position": v3(3.5, 0, 7.3), "size": v3(4, 2.7, 4), "thickness": "0.3", "skip_walls": '"n"',
    "openings": '[{"wall": "s", "at": -0.9, "w": 1.0, "h": 2.1}, {"wall": "s", "at": 1.1, "w": 1.2, "h": 1.0, "sill": 0.9}]',
    "floor_material": 'ExtResource("rubber")', "wall_material": 'ExtResource("wall")',
    "ceiling_material": 'ExtResource("wall")', "trim_material": 'ExtResource("galv")', "footstep": '"concrete"'}, script="room")
node("BootIndoors", "Node3D", props={"position": v3(3.5, 0, 7.3), "size": v3(4, 2.7, 4), "daylight": "0.15",
                                     "base_ambient": "Color(0.62, 0.58, 0.52, 1)"}, script="indoors")


def csg_box(name, parent, pos, size, mat, op=None, extra=None):
    p = {"position": v3(*pos), "size": v3(*size)}
    if op: p["operation"] = str(op)
    if mat: p["material"] = f'ExtResource("{mat}")'
    p.update(extra or {})
    node(name, "CSGBox3D", parent, p)


def box_between(name, parent, x0, x1, y0, y1, z0, z1, mat, op=None):
    csg_box(name, parent, ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), (x1 - x0, y1 - y0, z1 - z0), mat, op)


# --- exterior cladding: boot room, commons, laundry (the approach sees these faces)
node("ExteriorClad", "CSGCombiner3D", props={"use_collision": "true"})
P = "ExteriorClad"
T = 0.06
# boot room S, E, W
box_between("BootS", P, 1.14, 5.86, 0, 3.05, 9.6, 9.6 + T, "clad")
box_between("BootE", P, 5.8, 5.8 + T, 0, 3.05, 5.3, 9.66, "clad")
box_between("BootW", P, 1.2 - T, 1.2, 0, 3.05, 5.3, 9.66, "clad")
# commons S (both sides of the boot room), W (both sides of the laundry), N (to the L-1 shaft), E strips
box_between("ComS1", P, -7.36, 1.14, 0, 3.55, 5.3, 5.3 + T, "clad")
box_between("ComS2", P, 5.86, 7.36, 0, 3.55, 5.3, 5.3 + T, "clad")
box_between("ComW1", P, -7.3 - T, -7.3, 0, 3.55, -5.36, 0.2, "clad")
box_between("ComW2", P, -7.3 - T, -7.3, 0, 3.55, 4.8, 5.36, "clad")
box_between("ComN", P, -7.36, 4.1, 0, 3.55, -5.3 - T, -5.3, "clad")
box_between("ComE1", P, 7.3, 7.3 + T, 0, 3.55, 4.25, 5.36, "clad")
box_between("ComE2", P, 7.3, 7.3 + T, 0, 3.55, -5.36, -4.25, "clad")
# laundry S, W, N
box_between("LauS", P, -11.66, -7.36, 0, 3.05, 4.8, 4.8 + T, "clad")
box_between("LauW", P, -11.6 - T, -11.6, 0, 3.05, 0.14, 4.86, "clad")
box_between("LauN", P, -11.66, -7.36, 0, 3.05, 0.2 - T, 0.2, "clad")
# galvanised roof flashing and corner angles
F = 0.09
box_between("FlashBootS", P, 1.1, 5.9, 2.94, 3.1, 9.6, 9.6 + F, "galv")
box_between("FlashBootE", P, 5.8, 5.8 + F, 2.94, 3.1, 5.3, 9.69, "galv")
box_between("FlashBootW", P, 1.2 - F, 1.2, 2.94, 3.1, 5.3, 9.69, "galv")
box_between("FlashComS1", P, -7.39, 1.14, 3.42, 3.6, 5.3, 5.3 + F, "galv")
box_between("FlashComS2", P, 5.86, 7.39, 3.42, 3.6, 5.3, 5.3 + F, "galv")
box_between("FlashComW", P, -7.3 - F, -7.3, 3.42, 3.6, -5.39, 5.39, "galv")
box_between("FlashComN", P, -7.39, 4.1, 3.42, 3.6, -5.3 - F, -5.3, "galv")
box_between("FlashLauS", P, -11.69, -7.3, 2.94, 3.1, 4.8, 4.8 + F, "galv")
box_between("FlashLauW", P, -11.6 - F, -11.6, 2.94, 3.1, 0.11, 4.89, "galv")
box_between("FlashLauN", P, -11.69, -7.3, 2.94, 3.1, 0.2 - F, 0.2, "galv")
for i, (cx, cz) in enumerate([(1.14, 9.66), (5.86, 9.66), (-7.36, 5.36), (7.36, 5.36), (-11.66, 4.86), (-11.66, 0.14), (-7.36, -5.36)]):
    hgt = 3.05 if abs(cz) > 6 or cx < -8 else 3.55
    box_between(f"Corner{i}", P, cx - 0.045, cx + 0.045, 0, hgt, cz - 0.045, cz + 0.045, "galv")
# frames proud of the cladding round the door, the boot window and the commons windows
def frame(prefix, cx, cz, axis, w, y0, y1, depth=0.05, bar=0.07):
    # axis 'x': opening in a wall facing +-Z at z = cz; 'z': wall facing +-X at x = cx
    if axis == "x":
        box_between(prefix + "L", P, cx - w / 2 - bar, cx - w / 2, y0 - (bar if y0 > 0 else 0), y1 + bar, cz - depth, cz + depth, "galv")
        box_between(prefix + "R", P, cx + w / 2, cx + w / 2 + bar, y0 - (bar if y0 > 0 else 0), y1 + bar, cz - depth, cz + depth, "galv")
        box_between(prefix + "H", P, cx - w / 2 - bar, cx + w / 2 + bar, y1, y1 + bar, cz - depth, cz + depth, "galv")
        if y0 > 0:
            box_between(prefix + "B", P, cx - w / 2 - bar - 0.03, cx + w / 2 + bar + 0.03, y0 - bar, y0, cz - depth, cz + depth + 0.05, "galv")
    else:
        box_between(prefix + "L", P, cx - depth, cx + depth, y0 - bar, y1 + bar, cz - w / 2 - bar, cz - w / 2, "galv")
        box_between(prefix + "R", P, cx - depth, cx + depth, y0 - bar, y1 + bar, cz + w / 2, cz + w / 2 + bar, "galv")
        box_between(prefix + "H", P, cx - depth, cx + depth, y1, y1 + bar, cz - w / 2 - bar, cz + w / 2 + bar, "galv")
        box_between(prefix + "B", P, cx - depth - 0.05, cx + depth, y0 - bar, y0, cz - w / 2 - bar - 0.03, cz + w / 2 + bar + 0.03, "galv")


frame("DoorFrame", 2.6, 9.66, "x", 1.0, 0.0, 2.1)
frame("BootWinFrame", 4.6, 9.66, "x", 1.2, 0.9, 1.9)
frame("ComWinFrameA", -5.5, 5.36, "x", 1.2, 0.9, 2.1)
frame("ComWinFrameB", -2.5, 5.36, "x", 1.2, 0.9, 2.1)
frame("ComWinFrameW", -7.36, -2.5, "z", 1.2, 0.9, 2.1)
# openings (subtract last, so they cut every face they cross)
box_between("CutDoor", P, 2.1, 3.1, -0.1, 2.1, 9.4, 9.8, None, 2)
box_between("CutBootWin", P, 4.0, 5.2, 0.9, 1.9, 9.4, 9.8, None, 2)
box_between("CutComWinA", P, -6.1, -4.9, 0.9, 2.1, 5.0, 5.5, None, 2)
box_between("CutComWinB", P, -3.1, -1.9, 0.9, 2.1, 5.0, 5.5, None, 2)
box_between("CutComWinW", P, -7.5, -7.1, 0.9, 2.1, -3.1, -1.9, None, 2)
# threshold plate across the door's wall
csg_box("Threshold", ".", (2.6, 0.012, 9.5), (1.0, 0.024, 0.44), "galv", extra={"use_collision": "true"})

# --- exterior door T1 (hinge on the west jamb at the inner face; swings in to lie along the west side)
node("BootDoor", "Node3D", props={"position": v3(2.12, 0, 9.3), "prompt": '"Open"', "open_angle": "92.0",
                                  "duration": "1.1", "auto_close": "2.0", "draught": 'NodePath("../DoorDraught")',
                                  "draught_db": "-3.0", "open_sound": 'ExtResource("latch")', "close_sound": 'ExtResource("latch")',
                                  "doorway_offset": v3(0.48, 1.0, 0.15)}, script="door")
sub('[sub_resource type="BoxShape3D" id="leaf_shape"]\nsize = Vector3(0.96, 2.06, 0.08)')
sub('[sub_resource type="BoxMesh" id="leaf_mesh"]\nsize = Vector3(0.96, 2.06, 0.08)')
node("Body", "AnimatableBody3D", "BootDoor", {"sync_to_physics": "false"})
node("Shape", "CollisionShape3D", "BootDoor/Body", {"position": v3(0.5, 1.04, 0.06), "shape": 'SubResource("leaf_shape")'})
node("Leaf", "MeshInstance3D", "BootDoor/Body", {"position": v3(0.5, 1.04, 0.06), "mesh": 'SubResource("leaf_mesh")',
                                                  "surface_material_override/0": 'ExtResource("leaf")'})
node("Hardware", "CSGCombiner3D", "BootDoor/Body")
H = "BootDoor/Body/Hardware"
for i, y in enumerate([0.32, 1.72]):   # strap hinges, outside face
    csg_box(f"Strap{i}", H, (0.2, y, 0.11), (0.36, 0.07, 0.012), "galv")
    node(f"Knuckle{i}", "CSGCylinder3D", H, {"position": v3(0.0, y, 0.1), "radius": "0.018", "height": "0.12", "material": 'ExtResource("galv")'})
csg_box("LatchPlate", H, (0.84, 1.05, 0.105), (0.1, 0.42, 0.012), "galv")
csg_box("LatchBar", H, (0.84, 1.08, 0.135), (0.035, 0.3, 0.035), "galv")
csg_box("LatchStemT", H, (0.84, 1.2, 0.118), (0.03, 0.03, 0.03), "galv")
csg_box("LatchStemB", H, (0.84, 0.96, 0.118), (0.03, 0.03, 0.03), "galv")
csg_box("Kick", H, (0.5, 0.13, 0.104), (0.9, 0.24, 0.008), "galv")
csg_box("InnerLever", H, (0.79, 1.0, -0.005), (0.14, 0.025, 0.03), "black")
csg_box("Gasket", H, (0.5, 2.065, 0.06), (0.96, 0.012, 0.085), "black")
node("DoorDraught", "AudioStreamPlayer3D", props={"position": v3(2.6, 1.3, 10.0), "stream": 'ExtResource("field")',
                                                  "volume_db": "-60.0", "unit_size": "3.0", "max_db": "3.0"})

# --- window: frosted lower pane, clear upper pane, transom, sill, a lamp left on
sub('[sub_resource type="BoxMesh" id="pane_mesh"]\nsize = Vector3(1.16, 0.46, 0.012)')
node("PaneFrost", "MeshInstance3D", props={"position": v3(4.6, 1.145, 9.47), "mesh": 'SubResource("pane_mesh")',
                                           "surface_material_override/0": 'ExtResource("frost")', "cast_shadow": "0"})
node("PaneClear", "MeshInstance3D", props={"position": v3(4.6, 1.655, 9.47), "mesh": 'SubResource("pane_mesh")',
                                           "surface_material_override/0": 'ExtResource("glass")', "cast_shadow": "0"})
node("WinBits", "CSGCombiner3D")
csg_box("Transom", "WinBits", (4.6, 1.4, 9.47), (1.2, 0.05, 0.06), "steel")
csg_box("Sill", "WinBits", (4.6, 0.895, 9.15), (1.34, 0.03, 0.34), "birch")
# sill lamp: weighted base and stem under the Fixture's shade
node("LampBase", "CSGCylinder3D", "WinBits", {"position": v3(4.38, 0.925, 9.14), "radius": "0.065", "height": "0.03", "material": 'ExtResource("black")'})
node("LampStem", "CSGCylinder3D", "WinBits", {"position": v3(4.38, 1.03, 9.14), "radius": "0.009", "height": "0.2", "material": 'ExtResource("galv")'})
node("WindowLamp", "Node3D", props={"position": v3(4.38, 1.19, 9.14), "kind": '"lamp"', "color": "Color(1, 0.78, 0.52, 1)",
                                    "energy": "1.0", "light_range": "2.6", "shadows": "false", "power_children": "true",
                                    "clickable": "true"}, script="fixture")
node("Spill", "SpotLight3D", "WindowLamp", {"position": v3(0.22, 0.25, 0.66), "rotation_degrees": v3(-28, 180, 0),
                                            "light_color": "Color(1, 0.8, 0.56, 1)", "light_energy": "1.2",
                                            "light_volumetric_fog_energy": "2.0", "spot_range": "7.0", "spot_angle": "38.0",
                                            "spot_angle_attenuation": "0.7"})

# halo: a light that touches no geometry (cull mask = an unused layer) but lights the blowing snow
# round the window, so the window shows through the storm before the facade does
HALO_MASK = "131072"
# --- lights
node("DoorLamp", "Node3D", props={"position": v3(2.6, 2.42, 9.78), "rotation_degrees": v3(0, 180, 180), "kind": '"sconce"',
                                  "color": "Color(1, 0.76, 0.5, 1)", "energy": "3.0", "light_range": "13.0",
                                  "source_glow": "3.0"}, script="fixture")
node("DoorLampHood", "CSGCombiner3D")
node("Hood", "CSGCylinder3D", "DoorLampHood", {"position": v3(2.6, 2.53, 9.8), "radius": "0.2", "height": "0.05",
                                                "cone": "false", "material": 'ExtResource("galv")'})
sub('[sub_resource type="SphereMesh" id="lens_mesh"]\nradius = 0.085\nheight = 0.13\nradial_segments = 12\nrings = 6')
sub('[sub_resource type="StandardMaterial3D" id="lens_mat"]\nshading_mode = 0\nalbedo_color = Color(1, 0.8, 0.55, 1)\nemission_enabled = true\nemission = Color(1, 0.7, 0.4, 1)\nemission_energy_multiplier = 18.0')
# a visible cone down onto the doorstep and the track: the warm focal point through the storm
node("DoorCone", "SpotLight3D", props={"position": v3(2.6, 2.36, 9.86), "rotation_degrees": v3(-115, 0, 0),
                                       "light_color": "Color(1, 0.74, 0.46, 1)", "light_energy": "2.5",
                                       "light_volumetric_fog_energy": "4.0", "spot_range": "5.5", "spot_angle": "36.0",
                                       "spot_angle_attenuation": "0.8"})
node("LampLens", "MeshInstance3D", props={"position": v3(2.6, 2.44, 9.8), "mesh": 'SubResource("lens_mesh")', "surface_material_override/0": 'SubResource("lens_mat")', "cast_shadow": "0"})
node("HoodTop", "CSGCylinder3D", "DoorLampHood", {"position": v3(2.6, 2.58, 9.8), "radius": "0.08", "height": "0.06", "material": 'ExtResource("galv")'})
csg_box("HoodArm", "DoorLampHood", (2.6, 2.6, 9.72), (0.04, 0.04, 0.18), "galv")
for i, dx in enumerate([-0.07, 0.07]):
    csg_box(f"Cage{i}", "DoorLampHood", (2.6 + dx, 2.42, 9.8), (0.012, 0.16, 0.012), "black")

node("BootDome", "Node3D", props={"position": v3(3.5, 2.7, 7.4), "kind": '"dome"', "color": "Color(1, 0.86, 0.68, 1)",
                                  "energy": "1.1", "light_range": "5.0", "dome_diameter": "0.34"}, script="fixture")
node("BootSwitch", None, props={"position": v3(1.51, 1.2, 9.02), "rotation_degrees": v3(0, 90, 0),
                                "fixtures": 'Array[NodePath]([NodePath("../BootDome")])'}, instance="switch")

# --- boot-room lining: birch ply wainscot to the sill line with a galvanised cap
node("Lining", "CSGCombiner3D")
W = 0.015
segs = [  # (x0, x1, z0, z1)
    (1.5 + 0.02, 1.5 + 0.02 + W, 5.3, 9.3), (5.5 - 0.02 - W, 5.5 - 0.02, 5.3, 9.3),
    (1.5, 2.06, 9.3 - 0.02 - W, 9.3 - 0.02), (3.14, 5.5, 9.3 - 0.02 - W, 9.3 - 0.02),
    (1.5, 3.0, 5.3 + 0.02, 5.3 + 0.02 + W), (4.0, 5.5, 5.3 + 0.02, 5.3 + 0.02 + W)]
for i, (x0, x1, z0, z1) in enumerate(segs):
    box_between(f"Ply{i}", "Lining", x0, x1, 0.0, 0.9, z0, z1, "birch")
    ex = 0.012
    box_between(f"Cap{i}", "Lining", x0 - (ex if x1 - x0 < 0.1 else 0), x1 + (ex if x1 - x0 < 0.1 else 0), 0.9, 0.925,
                z0 - (ex if z1 - z0 < 0.1 else 0), z1 + (ex if z1 - z0 < 0.1 else 0), "galv")

# --- furniture: bench, hooks, shelf, boot tray, radiator, gloves, rope reel, mat, shovel, thermometer
node("Fit", "CSGCombiner3D", props={"use_collision": "true"})
F_ = "Fit"
box_between("BenchSeat", F_, 5.07, 5.46, 0.42, 0.46, 5.95, 8.15, "birch")
box_between("BenchShelf", F_, 5.1, 5.46, 0.1, 0.125, 5.95, 8.15, "birch")
for i, z in enumerate([6.0, 7.05, 8.1]):
    box_between(f"BenchLeg{i}", F_, 5.1, 5.13, 0, 0.42, z - 0.015, z + 0.015, "galv")
    box_between(f"BenchLegB{i}", F_, 5.42, 5.45, 0, 0.42, z - 0.015, z + 0.015, "galv")
    box_between(f"BenchRail{i}", F_, 5.1, 5.45, 0.38, 0.42, z - 0.015, z + 0.015, "galv")
# hook rail on the west wall: birch board with seven galvanised hooks, a hat shelf above
box_between("HookRail", F_, 1.535, 1.555, 1.6, 1.72, 5.75, 7.85, "birch")
box_between("HatShelf", F_, 1.535, 1.82, 1.94, 1.965, 5.75, 7.85, "birch")
for i in range(7):
    z = 5.95 + i * 0.3
    box_between(f"Hook{i}", F_, 1.555, 1.63, 1.655, 1.67, z - 0.007, z + 0.007, "galv")
    box_between(f"HookTip{i}", F_, 1.615, 1.63, 1.655, 1.71, z - 0.007, z + 0.007, "galv")
for i, (z, y, w) in enumerate([(5.85, 1.965, 0.22), (6.15, 1.965, 0.18)]):  # folded hats/neck gaiters on the shelf
    box_between(f"Folded{i}", F_, 1.56, 1.78, y, y + 0.07, z - w / 2, z + w / 2, "fleece")
box_between("BootTray", F_, 1.56, 1.98, 0.0, 0.03, 6.0, 7.7, "galv")
box_between("Radiator", F_, 4.1, 5.1, 0.15, 0.68, 9.18, 9.26, "steel")
for i in range(9):
    x = 4.15 + i * 0.112
    box_between(f"RadFin{i}", F_, x, x + 0.02, 0.17, 0.66, 9.155, 9.18, "steel")
box_between("RadValve", F_, 4.02, 4.08, 0.12, 0.2, 9.17, 9.23, "galv")
# rope reel on the west wall by the door: galvanised bracket, black flanges, orange rope
box_between("ReelBracket", F_, 1.53, 1.56, 0.9, 1.3, 8.35, 8.55, "galv")
box_between("ReelAxle", F_, 1.53, 1.78, 1.085, 1.115, 8.435, 8.465, "galv")
for i, x in enumerate([1.58, 1.76]):
    node(f"ReelFlange{i}", "CSGCylinder3D", F_, {"position": v3(x, 1.1, 8.45), "rotation_degrees": v3(0, 0, 90),
                                                  "radius": "0.2", "height": "0.015", "sides": "16", "material": 'ExtResource("black")'})
node("ReelRope", "CSGCylinder3D", F_, {"position": v3(1.67, 1.1, 8.45), "rotation_degrees": v3(0, 0, 90),
                                        "radius": "0.15", "height": "0.165", "sides": "16", "material": 'ExtResource("rope")'})
# thermometer dial between door and window
node("Thermo", "CSGCylinder3D", F_, {"position": v3(3.56, 1.55, 9.27), "rotation_degrees": v3(90, 0, 0),
                                      "radius": "0.075", "height": "0.025", "sides": "16", "material": 'ExtResource("black")'})
node("ThermoFace", "CSGCylinder3D", F_, {"position": v3(3.56, 1.55, 9.255), "rotation_degrees": v3(90, 0, 0),
                                          "radius": "0.063", "height": "0.006", "sides": "16", "material": 'ExtResource("plastic")'})
box_between("ThermoNeedle", F_, 3.555, 3.565, 1.55, 1.6, 9.249, 9.251, "flag")

# wet mat inside the door with slush on it (no collision needed: flat)
node("Mat", "CSGBox3D", props={"position": v3(2.62, 0.006, 8.8), "size": v3(1.0, 0.012, 0.7), "material": 'ExtResource("wetmat")'})
random.seed(4)
for i in range(7):
    x = 2.62 + random.uniform(-0.38, 0.38); z = 8.8 + random.uniform(-0.25, 0.28)
    r = random.uniform(0.025, 0.06)
    node(f"Slush{i}", "CSGSphere3D", "Mat", {"position": v3(x - 2.62, 0.008, z - 8.8), "scale": v3(1, 0.3, 1.3),
                                             "radius": f"{r:.3f}", "radial_segments": "8", "rings": "4", "material": 'ExtResource("slush")'})
# gloves drying on the radiator: two pairs of charcoal fleece mitts
for i, (x, rz) in enumerate([(4.3, 8), (4.45, -6), (4.75, 4), (4.88, -10)]):
    node(f"Mitt{i}", "CSGSphere3D", "Fit", {"position": v3(x, 0.7, 9.21), "rotation_degrees": v3(0, 0, rz),
                                           "scale": v3(0.55, 1.0, 0.32), "radius": "0.11", "radial_segments": "10", "rings": "6",
                                           "material": 'ExtResource("fleece")'})
# coats on the hooks: hanging shells (body, shoulders, a hood fallen back), not too many
for i, (z, h, c) in enumerate([(6.25, 0.82, "fleece"), (6.85, 0.92, "shell")]):
    node(f"Coat{i}", "CSGCylinder3D", "Fit", {"position": v3(1.68, 1.55 - h / 2, z), "scale": v3(0.5, 1, 1),
                                             "radius": "0.21", "height": f"{h}", "sides": "12", "material": f'ExtResource("{c}")'})
    node(f"Shoulder{i}", "CSGSphere3D", "Fit", {"position": v3(1.68, 1.55, z), "scale": v3(0.5, 0.42, 1),
                                               "radius": "0.21", "radial_segments": "12", "rings": "6", "material": f'ExtResource("{c}")'})
    node(f"Hood{i}", "CSGSphere3D", "Fit", {"position": v3(1.62, 1.62, z), "scale": v3(0.6, 0.8, 0.9),
                                           "radius": "0.12", "radial_segments": "10", "rings": "5", "material": f'ExtResource("{c}")'})
    for j, dz in enumerate([-0.2, 0.2]):
        node(f"Sleeve{i}{j}", "CSGCylinder3D", "Fit", {"position": v3(1.7, 1.2, z + dz), "rotation_degrees": v3(4 if dz > 0 else -4, 0, 0),
                                                      "radius": "0.06", "height": "0.62", "sides": "8", "material": f'ExtResource("{c}")'})
# snow shovel leaning between door and window
node("ShovelHandle", "CSGCylinder3D", "Fit", {"position": v3(3.32, 0.62, 9.12), "rotation_degrees": v3(-12, 0, 0),
                                               "radius": "0.016", "height": "1.15", "material": 'ExtResource("birch")'})
csg_box("ShovelBlade", "Fit", (3.32, 0.17, 9.0), (0.4, 0.34, 0.02), "black")

# boots on the tray (Poly Haven wellingtons; the set holds two pairs: keep it, it reads as two people's worth... see notes)
node("Wellies", None, props={"position": v3(1.78, 0.03, 6.85), "rotation_degrees": v3(0, 90, 0)}, instance="wellies")

# extinguisher in the north-east corner by the commons door
node("Extinguisher", "Node3D", props={"position": v3(5.3, 0, 5.52), "rotation_degrees": v3(0, -135, 0)})
node("Model", None, "Extinguisher", instance="extinguisher")

# --- boot-room sound: room tone, muffled wind, the radiator
sub('[sub_resource type="BoxShape3D" id="boot_box"]\nsize = Vector3(4, 2.7, 4)')
node("BootTone", "Area3D", props={"position": v3(3.5, 1.35, 7.3), "stream": 'ExtResource("hvac")', "volume_db": "-21.0",
                                  "fade_time": "1.0"}, script="tone")
node("Shape", "CollisionShape3D", "BootTone", {"shape": 'SubResource("boot_box")'})
node("BootWind", "Area3D", props={"position": v3(3.5, 1.35, 7.3), "streams": '{"default": ExtResource("muffled")}',
                                  "volumes": '{"blizzard": 0.0, "overcast_hail": -3.0, "clear": -9.0, "night": -9.0}',
                                  "volume_db": "-17.0", "fade_time": "1.0"}, script="wind")
node("Shape", "CollisionShape3D", "BootWind", {"shape": 'SubResource("boot_box")'})
node("RadiatorTick", "AudioStreamPlayer3D", props={"position": v3(4.6, 0.4, 9.15), "stream": 'ExtResource("tick")',
                                                   "volume_db": "-20.0", "unit_size": "1.5", "autoplay": "true", "max_distance": "8.0"})

# ------------------------------------------------------------------ instrument hut
node("Hut", "Node3D", props={"position": v3(-30, 0, 45), "size": v3(3, 2.4, 3), "thickness": "0.2",
                             "openings": '[{"wall": "n", "at": 0.0, "w": 0.9, "h": 2.0}, {"wall": "e", "at": -0.6, "w": 0.6, "h": 0.5, "sill": 1.2}]',
                             "floor_material": 'ExtResource("birch")', "wall_material": 'ExtResource("birch")',
                             "ceiling_material": 'ExtResource("birch")', "trim_material": 'ExtResource("galv")', "footstep": '"wood"'}, script="room")
node("HutIndoors", "Node3D", props={"position": v3(-30, 0, 45), "size": v3(3, 2.4, 3), "daylight": "0.3",
                                    "base_ambient": "Color(0.6, 0.57, 0.52, 1)"}, script="indoors")
node("HutClad", "CSGCombiner3D", props={"use_collision": "true"})
P = "HutClad"
T = 0.05
box_between("N", P, -31.75, -28.25, 0, 2.65, 43.3 - T, 43.3, "hutclad")
box_between("S", P, -31.75, -28.25, 0, 2.65, 46.7, 46.7 + T, "hutclad")
box_between("E", P, -28.3, -28.3 + T, 0, 2.65, 43.3, 46.7, "hutclad")
box_between("W", P, -31.7 - T, -31.7, 0, 2.65, 43.3, 46.7, "hutclad")
box_between("FlashN", P, -31.8, -28.2, 2.55, 2.7, 43.3 - 0.08, 43.3, "galv")
box_between("FlashS", P, -31.8, -28.2, 2.55, 2.7, 46.7, 46.78, "galv")
box_between("FlashE", P, -28.3, -28.22, 2.55, 2.7, 43.22, 46.78, "galv")
box_between("FlashW", P, -31.78, -31.7, 2.55, 2.7, 43.22, 46.78, "galv")
frame("DoorFrame", -30.0, 43.25, "x", 0.9, 0.0, 2.0)
frame("WinFrame", -28.25, 44.4, "z", 0.6, 1.2, 1.7)
box_between("CutDoor", P, -30.45, -29.55, -0.1, 2.0, 43.1, 43.4, None, 2)
box_between("CutWin", P, -28.4, -28.1, 1.2, 1.7, 44.1, 44.7, None, 2)
node("HutPane", "MeshInstance3D", props={"position": v3(-28.4, 1.45, 44.4), "rotation_degrees": v3(0, 90, 0),
                                         "mesh": 'SubResource("hutpane_mesh")', "surface_material_override/0": 'ExtResource("glass")', "cast_shadow": "0"})
sub('[sub_resource type="BoxMesh" id="hutpane_mesh"]\nsize = Vector3(0.58, 0.48, 0.01)')
csg_box("HutThreshold", ".", (-30.0, 0.012, 43.38), (0.9, 0.024, 0.34), "galv", extra={"use_collision": "true"})
# the snowfield sits ~7 cm below the hut floor here; a capsule treats that lip plus the plate as a wall,
# so an invisible ramp (collision only) carries the player up onto the threshold
node("HutStep", "StaticBody3D", props={"position": v3(-30.0, -0.097, 42.865), "rotation_degrees": v3(-11.5, 0, 0)})
node("Shape", "CollisionShape3D", parent="HutStep", props={"shape": 'SubResource("hutstep_shape")'})
sub('[sub_resource type="BoxShape3D" id="hutstep_shape"]\nsize = Vector3(1.0, 0.1, 0.75)')

# hut door T26: hinge on the west jamb at the inner face, swings in
node("HutDoor", "Node3D", props={"position": v3(-30.52, 0, 43.5), "prompt": '"Open"', "open_angle": "-92.0",
                                 "duration": "1.0", "auto_close": "2.5", "draught": 'NodePath("../HutDraught")', "draught_db": "-5.0",
                                 "open_sound": 'ExtResource("latch")', "close_sound": 'ExtResource("latch")',
                                 "doorway_offset": v3(0.52, 1.0, -0.1)}, script="door")
sub('[sub_resource type="BoxShape3D" id="hutleaf_shape"]\nsize = Vector3(0.88, 1.97, 0.07)')
sub('[sub_resource type="BoxMesh" id="hutleaf_mesh"]\nsize = Vector3(0.88, 1.97, 0.07)')
node("Body", "AnimatableBody3D", "HutDoor", {"sync_to_physics": "false"})
node("Shape", "CollisionShape3D", "HutDoor/Body", {"position": v3(0.52, 0.995, -0.055), "shape": 'SubResource("hutleaf_shape")'})
node("Leaf", "MeshInstance3D", "HutDoor/Body", {"position": v3(0.52, 0.995, -0.055), "mesh": 'SubResource("hutleaf_mesh")',
                                                 "surface_material_override/0": 'ExtResource("leaf")'})
node("Hardware", "CSGCombiner3D", "HutDoor/Body")
H = "HutDoor/Body/Hardware"
csg_box("Latch", H, (0.8, 1.0, -0.105), (0.035, 0.26, 0.035), "galv")
csg_box("Plate", H, (0.8, 1.0, -0.093), (0.09, 0.36, 0.01), "galv")
csg_box("InnerLever", H, (0.78, 1.0, 0.0), (0.12, 0.025, 0.03), "black")
node("HutDraught", "AudioStreamPlayer3D", props={"position": v3(-30, 1.2, 43.0), "stream": 'ExtResource("field")',
                                                 "volume_db": "-60.0", "unit_size": "2.5"})

# hut lights: a ceiling dome on a switch, a bulkhead over the door
node("HutDome", "Node3D", props={"position": v3(-30, 2.4, 45.3), "kind": '"dome"', "color": "Color(0.96, 0.97, 1, 1)",
                                 "energy": "0.8", "light_range": "4.0", "dome_diameter": "0.28"}, script="fixture")
node("HutSwitch", None, props={"position": v3(-29.4, 1.2, 43.51),
                               "fixtures": 'Array[NodePath]([NodePath("../HutDome")])'}, instance="switch")
node("HutDoorLamp", "Node3D", props={"position": v3(-30, 2.22, 43.18), "rotation_degrees": v3(0, 0, 180), "kind": '"sconce"',
                                     "color": "Color(1, 0.76, 0.5, 1)", "energy": "2.2", "light_range": "10.0", "source_glow": "2.5"}, script="fixture")
node("HutLampHood", "CSGCombiner3D")
node("Hood", "CSGCylinder3D", "HutLampHood", {"position": v3(-30, 2.33, 43.14), "radius": "0.17", "height": "0.04", "material": 'ExtResource("galv")'})
csg_box("Arm", "HutLampHood", (-30, 2.38, 43.2), (0.04, 0.04, 0.14), "galv")

# hut fit-out: logger rack, desk under the window, clipboard, stool, spare radiation shield
node("HutFit", "CSGCombiner3D", props={"use_collision": "true"})
F_ = "HutFit"
rx0, rx1, rz0, rz1 = -31.1, -30.5, 46.02, 46.46
for i, (x, z) in enumerate([(rx0, rz0), (rx1, rz0), (rx0, rz1), (rx1, rz1)]):
    box_between(f"RackPost{i}", F_, x - 0.015, x + 0.015, 0, 1.35, z - 0.015, z + 0.015, "galv")
for i, y in enumerate([0.15, 0.6, 1.05]):
    box_between(f"RackShelf{i}", F_, rx0, rx1, y, y + 0.02, rz0, rz1, "galv")
box_between("Battery", F_, -31.0, -30.62, 0.17, 0.45, 46.08, 46.4, "flag")        # red battery box (colour)
box_between("Logger", F_, -31.02, -30.6, 0.62, 0.86, 46.12, 46.42, "plastic")
box_between("Modem", F_, -30.95, -30.66, 1.07, 1.17, 46.15, 46.4, "black")
box_between("Desk", F_, -29.0, -28.5, 0.74, 0.77, 44.0, 45.6, "birch")
box_between("DeskLeg0", F_, -29.0, -28.97, 0, 0.74, 44.02, 44.06, "galv")
box_between("DeskLeg1", F_, -29.0, -28.97, 0, 0.74, 45.54, 45.58, "galv")
box_between("Clipboard", F_, -28.95, -28.73, 0.77, 0.776, 44.7, 45.02, "birch")
box_between("ClipPaper", F_, -28.94, -28.74, 0.776, 0.778, 44.72, 44.99, "plastic")
box_between("Clip", F_, -28.88, -28.8, 0.776, 0.79, 44.69, 44.73, "galv")
node("StoolSeat", "CSGCylinder3D", F_, {"position": v3(-29.25, 0.6, 45.35), "radius": "0.17", "height": "0.03", "material": 'ExtResource("birch")'})
for i, a in enumerate([0, 120, 240]):
    dx = 0.12 * math.cos(math.radians(a)); dz = 0.12 * math.sin(math.radians(a))
    box_between(f"StoolLeg{i}", F_, -29.25 + dx - 0.012, -29.25 + dx + 0.012, 0, 0.59, 45.35 + dz - 0.012, 45.35 + dz + 0.012, "galv")
box_between("ShieldBracket", F_, -31.5, -31.2, 1.4, 1.43, 45.47, 45.53, "galv")
for i in range(6):
    node(f"Shield{i}", "CSGCylinder3D", F_, {"position": v3(-31.2, 1.25 + i * 0.035, 45.5), "radius": "0.1", "height": "0.012",
                                             "sides": "12", "material": 'ExtResource("plastic")'})
node("LoggerHum", "AudioStreamPlayer3D", props={"position": v3(-30.8, 0.8, 46.2), "stream": 'ExtResource("fan")',
                                                "volume_db": "-26.0", "unit_size": "1.0", "autoplay": "true", "max_distance": "6.0"})
node("LoggerLED", "MeshInstance3D", props={"position": v3(-30.81, 0.8, 46.115), "mesh": 'SubResource("led_mesh")',
                                           "surface_material_override/0": 'SubResource("led_mat")'})
sub('[sub_resource type="SphereMesh" id="led_mesh"]\nradius = 0.006\nheight = 0.012\nradial_segments = 6\nrings = 3')
sub('[sub_resource type="StandardMaterial3D" id="led_mat"]\nshading_mode = 0\nalbedo_color = Color(0.3, 1, 0.4, 1)')

# hut sound: thin walls, louder muffled wind
sub('[sub_resource type="BoxShape3D" id="hut_box"]\nsize = Vector3(3, 2.4, 3)')
node("HutWind", "Area3D", props={"position": v3(-30, 1.2, 45), "streams": '{"default": ExtResource("muffled")}',
                                 "volumes": '{"blizzard": 0.0, "overcast_hail": -3.0, "clear": -8.0, "night": -8.0}',
                                 "volume_db": "-12.0", "fade_time": "1.0"}, script="wind")
node("Shape", "CollisionShape3D", "HutWind", {"shape": 'SubResource("hut_box")'})

# mast on the hut roof: anemometer, vane, radiation shield
def mast(prefix, base, height, parent="Masts"):
    bx, by, bz = base
    node(f"{prefix}Pipe", "CSGCylinder3D", parent, {"position": v3(bx, by + height / 2, bz), "radius": "0.03", "height": f"{height}",
                                                    "sides": "8", "material": 'ExtResource("galv")'})
    top = by + height
    box_between(f"{prefix}Arm", parent, bx - 0.45, bx + 0.45, top - 0.1, top - 0.07, bz - 0.015, bz + 0.015, "galv")
    # anemometer on the west end: hub, three cups
    node(f"{prefix}Hub", "CSGCylinder3D", parent, {"position": v3(bx - 0.45, top + 0.02, bz), "radius": "0.025", "height": "0.18", "material": 'ExtResource("black")'})
    for i in range(3):
        a = math.radians(i * 120 + 15)
        cx, cz = bx - 0.45 + 0.13 * math.cos(a), bz + 0.13 * math.sin(a)
        box_between(f"{prefix}Spoke{i}", parent, min(bx - 0.45, cx) - 0.006, max(bx - 0.45, cx) + 0.006, top + 0.1, top + 0.11,
                    min(bz, cz) - 0.006, max(bz, cz) + 0.006, "black")
        node(f"{prefix}Cup{i}", "CSGSphere3D", parent, {"position": v3(cx, top + 0.105, cz), "radius": "0.035", "radial_segments": "8",
                                                        "rings": "4", "material": 'ExtResource("black")'})
    # vane on the east end, tail pointing downwind (+X)
    node(f"{prefix}VanePost", "CSGCylinder3D", parent, {"position": v3(bx + 0.45, top + 0.05, bz), "radius": "0.012", "height": "0.2", "material": 'ExtResource("galv")'})
    box_between(f"{prefix}VaneBar", parent, bx + 0.25, bx + 0.75, top + 0.14, top + 0.155, bz - 0.006, bz + 0.006, "galv")
    box_between(f"{prefix}VaneFin", parent, bx + 0.6, bx + 0.78, top + 0.1, top + 0.22, bz - 0.003, bz + 0.003, "plastic")
    # radiation shield halfway up
    box_between(f"{prefix}ShArm", parent, bx, bx + 0.25, by + height * 0.55, by + height * 0.55 + 0.03, bz - 0.012, bz + 0.012, "galv")
    for i in range(6):
        node(f"{prefix}Sh{i}", "CSGCylinder3D", parent, {"position": v3(bx + 0.28, by + height * 0.55 - 0.2 + i * 0.035, bz), "radius": "0.1",
                                                         "height": "0.012", "sides": "12", "material": 'ExtResource("plastic")'})
    return top


node("Masts", "CSGCombiner3D")
mast("Hut", (-28.65, 2.6, 43.65), 3.4)
# weather mast on the commons roof (seen over the boot room on the approach), guyed
top = mast("Com", (-4.5, 3.5, -1.5), 6.0)
node("ComBeacon", "MeshInstance3D", props={"position": v3(-4.5, top + 0.32, -1.5), "mesh": 'SubResource("beacon_mesh")',
                                           "surface_material_override/0": 'SubResource("beacon_mat")'})
sub('[sub_resource type="SphereMesh" id="beacon_mesh"]\nradius = 0.05\nheight = 0.1\nradial_segments = 8\nrings = 4')
sub('[sub_resource type="StandardMaterial3D" id="beacon_mat"]\nshading_mode = 0\nalbedo_color = Color(0.82, 0.9, 1, 1)\nemission_enabled = true\nemission = Color(0.7, 0.84, 1, 1)\nemission_energy_multiplier = 14.0')
node("ComBeaconPost", "CSGCylinder3D", "Masts", {"position": v3(-4.5, top + 0.16, -1.5), "radius": "0.012", "height": "0.3", "material": 'ExtResource("galv")'})
gy = 3.5 + 4.6
for i, a in enumerate([30, 150, 270]):
    ax, az = -4.5 + 3.0 * math.cos(math.radians(a)), -1.5 + 3.0 * math.sin(math.radians(a))
    d = (ax - (-4.5), 3.55 - gy, az - (-1.5))
    L = math.sqrt(sum(c * c for c in d))
    rx, ry = align_y(d)
    node(f"Guy{i}", "CSGCylinder3D", "Masts", {"position": v3((ax - 4.5) / 2, (3.55 + gy) / 2, (az - 1.5) / 2),
                                               "rotation_degrees": v3(rx, ry, 0), "radius": "0.005", "height": f"{L:.3f}",
                                               "sides": "4", "material": 'ExtResource("galv")'})
# radome and two flues on the commons roof
node("RadomePost", "CSGCylinder3D", "Masts", {"position": v3(-1.6, 3.9, -3.2), "radius": "0.06", "height": "0.8", "material": 'ExtResource("galv")'})
node("Radome", "CSGSphere3D", "Masts", {"position": v3(-1.6, 4.72, -3.2), "radius": "0.42", "radial_segments": "16", "rings": "8",
                                        "material": 'ExtResource("plastic")'})
for i, (x, z, h) in enumerate([(-3.0, -4.3, 0.9), (2.2, -3.6, 0.7)]):
    node(f"Flue{i}", "CSGCylinder3D", "Masts", {"position": v3(x, 3.5 + h / 2, z), "radius": "0.09", "height": f"{h}", "material": 'ExtResource("galv")'})
    node(f"FlueCap{i}", "CSGCylinder3D", "Masts", {"position": v3(x, 3.5 + h + 0.08, z), "radius": "0.17", "height": "0.12", "cone": "true",
                                                   "material": 'ExtResource("galv")'})

# ------------------------------------------------------------------ snow: drifts and roof snow
def drift(name, pos, rot, kind="bank", **kw):
    p = {"position": v3(*pos)}
    if rot: p["rotation_degrees"] = v3(0, rot, 0)
    if kind != "bank": p["kind"] = f'"{kind}"'
    for k, v in kw.items():
        p[k] = ("true" if v else "false") if isinstance(v, bool) else (f"{v}" if not isinstance(v, str) else v)
    node(name, "Node3D", props=p, script="drift")


drift("DriftBootW", (1.14, 0, 7.5), -90, length=4.2, reach=5.0, height=2.4, taper=1.8, seed=11)
drift("DriftBootE", (5.86, 0, 7.5), 90, length=4.2, reach=5.5, height=2.6, taper=1.8, seed=12)
drift("DriftBootS", (4.55, 0, 9.66), 0, length=2.3, reach=2.4, height=0.8, taper=1.0, seed=13)
drift("DriftDoorW", (0.0, 0, 11.0), 0, kind="mound", length=3.0, reach=2.6, height=1.1, seed=27)
drift("DriftComS", (-3.1, 0, 5.36), 0, length=8.2, reach=4.5, height=1.25, taper=2.5, seed=14)
drift("DriftComSE", (6.6, 0, 5.36), 0, length=1.4, reach=5.0, height=2.2, taper=0.8, seed=28)
drift("DriftLauS", (-9.5, 0, 4.86), 0, length=4.1, reach=5.5, height=2.3, taper=1.6, seed=15)
drift("DriftLauW", (-11.66, 0, 2.5), -90, length=4.5, reach=5.0, height=1.4, taper=1.8, seed=16)
drift("DriftComW", (-7.36, 0, -2.6), -90, length=5.3, reach=5.0, height=1.3, taper=2.0, seed=17)
drift("DriftComN", (-1.6, 0, -5.36), 180, length=11.2, reach=8.0, height=2.8, taper=3.0, seed=18)
drift("DriftLauN", (-9.5, 0, 0.14), 180, length=4.1, reach=6.0, height=2.2, taper=1.6, seed=19)
drift("RoofCom", (0, 3.5, 0), 0, kind="mound", length=14.2, reach=5.1, height=0.45, sink=0.0, roughness=0.04, follow_ground=False, collision=False, seed=31)
drift("RoofBoot", (3.5, 3.0, 7.45), 0, kind="mound", length=4.5, reach=2.1, height=0.3, sink=0.0, roughness=0.04, follow_ground=False, collision=False, seed=32)
drift("RoofLau", (-9.45, 3.0, 2.5), 0, kind="mound", length=4.1, reach=2.2, height=0.35, sink=0.0, roughness=0.04, follow_ground=False, collision=False, seed=33)
drift("RoofHut", (-30, 2.6, 45), 0, kind="mound", length=3.4, reach=1.7, height=0.25, sink=0.0, roughness=0.04, follow_ground=False, collision=False, seed=34)
drift("DriftHutW", (-31.75, 0, 45), -90, length=3.3, reach=3.5, height=1.2, taper=1.2, seed=35)
drift("DriftHutE", (-28.25, 0, 45.4), 90, length=2.5, reach=4.0, height=0.9, taper=1.0, seed=36)
drift("DriftHutS", (-30, 0, 46.75), 0, length=3.3, reach=4.0, height=1.4, taper=1.2, seed=37)
drift("DriftHutNW", (-31.15, 0, 43.25), 180, length=1.1, reach=2.5, height=0.9, taper=0.5, seed=38)
# approach: dunes with their windward side to the west (rotation 90), clear of the old track
drift("Dune1", (-8, 0, 30), 90, kind="dune", length=16.0, reach=6.0, height=1.4, taper=5.0, seed=21)
drift("Dune2", (22, 0, 25), 90, kind="dune", length=14.0, reach=5.0, height=1.1, taper=5.0, seed=22)
drift("Dune3", (-3, 0, 52), 75, kind="dune", length=18.0, reach=7.0, height=1.0, taper=5.0, seed=23)
drift("Dune4", (27, 0, 48), 100, kind="dune", length=12.0, reach=5.0, height=0.9, taper=4.0, seed=24)
drift("Dune5", (-14, 0, 47), 90, kind="dune", length=12.0, reach=5.0, height=1.2, taper=4.0, seed=26)
drift("Mound1", (15, 0, 15), 0, kind="mound", length=8.0, reach=3.0, height=0.7, seed=25)

# ------------------------------------------------------------------ guide rope
A = (1.6, 10.6); B = (-29.0, 42.4)
NP = 12
posts = [(A[0] + (B[0] - A[0]) * i / (NP - 1), A[1] + (B[1] - A[1]) * i / (NP - 1)) for i in range(NP)]
# boundary poles (outdoor bounds x -45..45, z -20..75; the east side stops at the library glass)
def run(p0, p1, n):
    return [(p0[0] + (p1[0] - p0[0]) * i / n, p0[1] + (p1[1] - p0[1]) * i / n) for i in range(n + 1)]
sides = [run((-45, 75), (45, 75), 12), run((-45, -20), (-45, 75), 12), run((-45, -20), (45, -20), 12),
         run((45, -20), (45, -4.4), 2), run((45, 4.4), (45, 75), 9)]
# footprints: an old track from the spawn toward the door, gently wandering
tr = []
P0 = (13.0, 57.0); P1 = (2.75, 10.4)
L = math.hypot(P1[0] - P0[0], P1[1] - P0[1]); n = int(L / 1.45)
ux, uz = (P1[0] - P0[0]) / L, (P1[1] - P0[1]) / L
for i in range(n + 1):
    t = i / n
    off = 0.55 * math.sin(t * 5.1) + 0.25 * math.sin(t * 13.0 + 1)
    x = P0[0] + (P1[0] - P0[0]) * t - uz * off
    z = P0[1] + (P1[1] - P0[1]) * t + ux * off
    tr.append((x, z))
wp = [(8.0, 35.0), (-14.6, 27.7), (14.0, 62.0)]
allpts = posts + [p for s in sides for p in s] + tr + wp
hs = heights(allpts)
hp = hs[:NP]; k = NP
side_h = []
for s in sides:
    side_h.append(hs[k:k + len(s)]); k += len(s)
htr = hs[k:k + len(tr)]; k += len(tr)
hwp = hs[k:]

node("GuideRope", "Node3D")
for i, ((x, z), h) in enumerate(zip(posts, hp)):
    node(f"Post{i}", "MeshInstance3D", "GuideRope", {"position": v3(x, h + 0.35, z), "mesh": 'SubResource("post_mesh")',
                                                     "surface_material_override/0": 'ExtResource("galv")'})
    node(f"Eye{i}", "MeshInstance3D", "GuideRope", {"position": v3(x, h + 1.0, z), "mesh": 'SubResource("eye_mesh")',
                                                    "surface_material_override/0": 'ExtResource("black")'})


def curve(pts, sag):
    """Curve3D data through pts (x, y, z) with handles that make each span sag by `sag` m."""
    data = []
    for i, p in enumerate(pts):
        inn = (0, 0, 0); out = (0, 0, 0)
        if i > 0:
            q = pts[i - 1]; inn = ((q[0] - p[0]) / 3, -sag * 4 / 3, (q[2] - p[2]) / 3)
        if i < len(pts) - 1:
            q = pts[i + 1]; out = ((q[0] - p[0]) / 3, -sag * 4 / 3, (q[2] - p[2]) / 3)
        data += [*inn, *out, *p]
    return data


def rope_node(name, pts, sag, mat, radius):
    cid = f"curve_{name}"
    data = curve(pts, sag)
    sub(f'[sub_resource type="Curve3D" id="{cid}"]\n_data = {{"points": PackedVector3Array({", ".join(f"{c:.4f}" for c in data)}), '
        f'"tilts": PackedFloat32Array({", ".join("0" for _ in pts)})}}\npoint_count = {len(pts)}')
    node(f"{name}Path", "Path3D", "GuideRope" if name.startswith("Guide") else "Bounds", {"curve": f'SubResource("{cid}")'})
    poly = []
    for j in range(6):
        a = 2 * math.pi * j / 6
        poly.append(f"{radius * math.cos(a):.4f}, {radius * math.sin(a):.4f}")
    node(f"{name}", "CSGPolygon3D", "GuideRope" if name.startswith("Guide") else "Bounds",
         {"polygon": f"PackedVector2Array({', '.join(poly)})", "mode": "2", "path_node": f'NodePath("../{name}Path")',
          "path_interval_type": "0", "path_interval": "0.35", "path_rotation": "2", "path_local": "false",
          "smooth_faces": "true", "material": f'ExtResource("{mat}")'})


rope_node("GuideRopeLine", [(x, h + 1.0, z) for (x, z), h in zip(posts, hp)], 0.12, "rope", 0.011)

# ------------------------------------------------------------------ boundary: flagged poles, sagging rope, invisible wall
node("Bounds", "Node3D")
mm_pole, mm_flag = [], []
fy = -16.3
c, s_ = math.cos(math.radians(fy)), math.sin(math.radians(fy))
seen = set()
for si, (side, hh) in enumerate(zip(sides, side_h)):
    for (x, z), h in zip(side, hh):
        key = (round(x, 2), round(z, 2))
        if key in seen: continue
        seen.add(key)
        mm_pole += [1, 0, 0, x, 0, 1, 0, h + 0.75, 0, 0, 1, z]
        mm_flag += [c, 0, s_, x, 0, 1, 0, h + 1.72, -s_, 0, c, z]
    rope_node(f"BoundRope{si}", [(x, h + 1.0, z) for (x, z), h in zip(side, hh)], 0.22, "rope", 0.008)
def mm(id_, mesh, buf):
    sub(f'[sub_resource type="MultiMesh" id="{id_}"]\ntransform_format = 1\ninstance_count = {len(buf) // 12}\n'
        f'mesh = SubResource("{mesh}")\nbuffer = PackedFloat32Array({", ".join(f"{v:.4f}" for v in buf)})')
mm("poles_mm", "pole_mesh", mm_pole)
mm("flags_mm", "flag_mesh", mm_flag)
node("Poles", "MultiMeshInstance3D", "Bounds", {"multimesh": 'SubResource("poles_mm")', "material_override": 'ExtResource("bamboo")'})
node("Flags", "MultiMeshInstance3D", "Bounds", {"multimesh": 'SubResource("flags_mm")', "material_override": 'ExtResource("flag")', "cast_shadow": "0"})
# outline lights (user direction 2026-12-06 later): small steady cool-white obstruction lamps on the roof corners,
# so from far off the base reads only as a few cool points in the grey. Unshaded emissive lenses, no Light3D.
F2 = 0.09
corners = [(1.2 - F2, 3.1, 9.69), (5.89, 3.1, 9.69),                                  # boot room (S corners)
           (-7.39, 3.6, 5.39), (7.39, 3.6, 5.39), (-7.39, 3.6, -5.39), (7.39, 3.6, -5.39),  # commons
           (-11.69, 3.1, 4.89), (-11.69, 3.1, 0.11),                                  # laundry (W corners)
           (-31.78, 2.7, 43.22), (-28.22, 2.7, 43.22), (-31.78, 2.7, 46.78), (-28.22, 2.7, 46.78)]  # hut
mm_lens, mm_base = [], []
for x, y, z in corners:
    mm_base += [1, 0, 0, x, 0, 1, 0, y + 0.025, 0, 0, 1, z]
    mm_lens += [1, 0, 0, x, 0, 1, 0, y + 0.14, 0, 0, 1, z]
sub('[sub_resource type="SphereMesh" id="olens_mesh"]\nradius = 0.11\nheight = 0.22\nradial_segments = 10\nrings = 5')
sub('[sub_resource type="CylinderMesh" id="obase_mesh"]\ntop_radius = 0.045\nbottom_radius = 0.05\nheight = 0.05\nradial_segments = 8')
sub('[sub_resource type="StandardMaterial3D" id="olens_mat"]\nshading_mode = 0\nalbedo_color = Color(0.7, 0.84, 1, 1)\nemission_enabled = true\nemission = Color(0.55, 0.75, 1, 1)\nemission_energy_multiplier = 80.0')
mm("olens_mm", "olens_mesh", mm_lens)
mm("obase_mm", "obase_mesh", mm_base)
node("OutlineLights", "Node3D")
node("Lenses", "MultiMeshInstance3D", "OutlineLights", {"multimesh": 'SubResource("olens_mm")', "material_override": 'SubResource("olens_mat")', "cast_shadow": "0"})
node("Bases", "MultiMeshInstance3D", "OutlineLights", {"multimesh": 'SubResource("obase_mm")', "material_override": 'ExtResource("galv")'})
node("Wall", "StaticBody3D", "Bounds")
for i, (cx, cz, sx, sz) in enumerate([(0, 75, 90.4, 0.2), (-45, 27.5, 0.2, 95.4), (0, -20, 90.4, 0.2), (45, -12.0, 0.2, 16.0), (45, 39.5, 0.2, 71.0)]):
    sub(f'[sub_resource type="BoxShape3D" id="bound{i}"]\nsize = Vector3({sx}, 10, {sz})')
    node(f"S{i}", "CollisionShape3D", "Bounds/Wall", {"position": v3(cx, 3, cz), "shape": f'SubResource("bound{i}")'})

# ------------------------------------------------------------------ old footprints (decals), fading with distance
node("Track", "Node3D")
for i, ((x, z), h) in enumerate(zip(tr, htr)):
    if i < len(tr) - 1:
        nx, nz = tr[i + 1]
    else:
        nx, nz = x + (x - tr[i - 1][0]), z + (z - tr[i - 1][1])
    ry = yrot_to(nx - x, nz - z) + random.uniform(-4, 4)
    node(f"Prints{i}", "Decal", "Track", {"position": v3(x, h, z), "rotation_degrees": v3(0, ry, 0),
                                          "size": v3(0.5, 1.4, 1.5), "texture_albedo": 'ExtResource("prints_a")',
                                          "texture_normal": 'ExtResource("prints_n")', "upper_fade": "0.4", "lower_fade": "0.4",
                                          "distance_fade_enabled": "true", "distance_fade_begin": "28.0", "distance_fade_length": "8.0",
                                          "cull_mask": "1"})

# ------------------------------------------------------------------ outdoor wind (the outdoors minus every building)
node("OutdoorWind", "Area3D", props={"streams": '{"blizzard": ExtResource("howl"), "overcast_hail": ExtResource("field"), "default": ExtResource("breeze")}',
                                     "volumes": '{"blizzard": 0.0, "overcast_hail": -2.0, "clear": -3.0, "night": -5.0}',
                                     "volume_db": "-5.0", "fade_time": "1.0"}, script="wind")
boxes = [(-45, 45, 46.7, 75), (-45, -31.7, 43.3, 46.7), (-28.3, 45, 43.3, 46.7), (-45, 45, 9.6, 43.3),
         (-45, 1.2, 5.3, 9.6), (5.8, 45, 5.3, 9.6), (-45, -7.3, 4.8, 5.3), (7.3, 45, 4.2, 5.3),
         (-45, -11.6, -20, 4.8), (-11.6, -7.3, -20, 0.2), (-7.3, 4.1, -20, -5.3), (4.1, 7.3, -20, -13.0), (7.3, 45, -20, -4.2)]
for i, (x0, x1, z0, z1) in enumerate(boxes):
    sub(f'[sub_resource type="BoxShape3D" id="wind{i}"]\nsize = Vector3({x1 - x0 + 0.1:.2f}, 14, {z1 - z0 + 0.1:.2f})')
    node(f"Z{i}", "CollisionShape3D", "OutdoorWind", {"position": v3((x0 + x1) / 2, 5, (z0 + z1) / 2), "shape": f'SubResource("wind{i}")'})

# ------------------------------------------------------------------ markers
def marker(name, pos, aim=None, kind=None, order=None, note=None, fov=None):
    p = {"position": v3(*pos)}
    if kind: p["kind"] = f'"{kind}"'
    if aim: p["aim"] = "true"; p["aim_at"] = v3(*aim)
    if order: p["order"] = str(order)
    if fov: p["fov"] = str(fov)
    if note: p["note"] = f'"{note}"'
    node(name, "Marker3D", props=p, script="marker")


hs0 = hwp[2]
marker("ArrShotSpawn", (14, hs0 + 1.62, 62), (2.6, 2.3, 9.7), note="spawn view, 54 m out in the storm: the door lamp first")
marker("ArrShotApproach", (8.6, 0.9 + 1.62, 38), (3.4, 1.7, 9.4), note="30 m out: lamp, lit window, facade, library glowing to the right (concept r2-arrival-1)")
marker("ArrShotNear", (5.6, 1.62 + 0.25, 22), (3.0, 1.5, 9.5), note="12 m out: the door in its hollow between drifts, the window lamp")
marker("ArrShotDoor", (3.3, 1.62, 12.6), (2.6, 1.2, 9.5), note="at the door: lamp, latch, frosted window, rope post")
marker("ArrShotEnter", (2.75, 1.62, 8.9), (4.0, 1.1, 5.3), note="the boot room on entering: warm, small, bench, inner door")
marker("ArrShotBootBack", (3.6, 1.62, 5.75), (3.0, 1.1, 9.3), note="from the commons doorway back to the door, window and lamp")
marker("ArrShotHooks", (4.6, 1.5, 8.6), (1.5, 1.2, 6.6), note="hooks, coats, boots, reel")
marker("ArrShotTrack", (4.4, 1.62, 16.0), (3.0, 0.0, 11.5), note="the old, half-filled track to the door")
marker("ArrShotRope", (2.4, 1.62, 11.9), (-29, 1.0, 42.4), note="out along the guide rope into the storm")
marker("ArrShotHutApproach", (-21.5, 1.9, 35.5), (-30, 1.4, 43.4), note="the hut's lamp at the end of the rope")
marker("ArrShotHutIn", (-29.25, 1.55, 43.85), (-30.6, 0.8, 46.4), note="inside the hut: logger rack, desk, clipboard")
marker("ArrShotLookBack", (-29.4, 1.62, 41.6), (3, 2.0, 7), note="from the hut back toward the base")
marker("ArrWpApproach", (8.0, hwp[0], 35.0), kind="waypoint", order=101)
marker("ArrWpBoot", (3.6, 0, 7.4), kind="waypoint", order=102)
marker("ArrWpDoorOut", (3.4, 0, 11.6), kind="waypoint", order=103)
marker("ArrWpRope", (-14.6, hwp[1], 27.7), kind="waypoint", order=104)
marker("ArrWpHut", (-29.95, 0, 44.6), kind="waypoint", order=105)
marker("ArrWpBack", (3.4, 0, 11.8), kind="waypoint", order=106)
marker("ArrWpCommonsDoor", (3.5, 0, 6.0), kind="waypoint", order=107)

# ------------------------------------------------------------------ write
hdr = ["; Arrival wing (2026-12-06): the approach through the blizzard, the boot room, the guide rope, the",
       "; instrument hut, the outdoor bounds and the exterior faces the approach sees (cladding over the commons,",
       "; laundry and boot-room walls; the commons-roof weather mast). Wing origin = master (0, 0, 0), so",
       "; positions here are master coordinates. Generated once by a scratch helper, then edited by hand.",
       "; Global Weather, Snowfield and Spawn live in place.tscn (dev: places/as-arrival).",
       f"[gd_scene format=3]", ""]
for typ, path, id_ in EXT:
    hdr.append(f'[ext_resource type="{typ}" path="{path}" id="{id_}"]')
hdr.append("")
text = "\n".join(hdr) + "\n" + "\n\n".join(subs) + "\n\n" + "\n\n".join(nodes) + "\n"
open(OUT, "w").write(text)
print("wrote", OUT, len(nodes), "nodes; posts", [round(h, 2) for h in hp], "spawn h", round(hs0, 2), "wp", [round(h, 2) for h in hwp])
