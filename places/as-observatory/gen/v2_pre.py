# One-off authoring helper: writes places/arctic-station/wings/observatory.tscn as plain data.
# Wing frame = master - (0, 0, -84). Hatch/drum centre (0, ., 2). v2: low glass dome, see docs/arctic-prep/OBSERVATORY_V2.md
import math, sys
OUT = sys.argv[1]

ext = []   # (type, path, id)
EDITABLE = []
def E(t, p, i): ext.append((t, p, i)); return i
E("Script", "res://core/kit/room.gd", "room")
E("Script", "res://core/kit/curved_stairs.gd", "cstairs")
E("Script", "res://core/kit/railing.gd", "railing")
E("Script", "res://core/kit/fixture.gd", "fixture")
E("Script", "res://core/kit/markers.gd", "marker")
E("Script", "res://core/kit/indoors.gd", "indoors")
E("Script", "res://core/kit/ambient_zone.gd", "ambient")
E("Material", "res://assets/shared/materials/white_steel.tres", "steel")
E("Material", "res://assets/shared/materials/birch_tread.tres", "tread")
E("Material", "res://places/arctic-station/materials/obs_glass_sphere.tres", "glass")
E("Material", "res://places/arctic-station/materials/obs_glass_floor.tres", "floorglass")
E("Material", "res://places/arctic-station/materials/obs_frame.tres", "frame")
E("Material", "res://places/arctic-station/materials/obs_ribbed_panel.tres", "ribbed")
E("Material", "res://places/arctic-station/materials/obs_rubber.tres", "rubber")
E("Material", "res://places/arctic-station/materials/obs_concrete.tres", "concrete")
E("Material", "res://places/arctic-station/materials/obs_galv.tres", "galv")
E("Material", "res://places/arctic-station/materials/obs_rug.tres", "rug")
E("Material", "res://places/arctic-station/materials/obs_felt.tres", "felt")
E("Material", "res://places/arctic-station/materials/obs_chair_wool.tres", "wool")
E("Material", "res://assets/library/textures/Concrete048/Concrete048.tres", "concfloor")
E("Material", "res://assets/library/textures/DiamondPlate003/DiamondPlate003.tres", "plate")
E("Material", "res://assets/shared/materials/birch_ply.tres", "birch")
E("Material", "res://assets/shared/materials/ice_white.tres", "ice")
E("PackedScene", "res://assets/shared/props/airlock_door.tscn", "airlock")
E("PackedScene", "res://assets/shared/props/light_switch.tscn", "switch")
E("PackedScene", "res://assets/library/models/arctic_reading_armchair/arctic_reading_armchair.gltf", "chair")
E("PackedScene", "res://assets/library/models/side_table_01/side_table_01.gltf", "sidetable")
E("PackedScene", "res://assets/library/models/arctic_floor_lamp/arctic_floor_lamp.gltf", "floorlamp")
E("PackedScene", "res://assets/shared/props/book_closed.tscn", "book")
E("Material", "res://places/arctic-station/materials/obs_oak_floor.tres", "oak")
E("Material", "res://places/arctic-station/materials/obs_paint_green.tres", "green")
E("Material", "res://places/arctic-station/materials/obs_stainless.tres", "stainless")
E("Script", "res://core/kit/stairs.gd", "stairs")
E("PackedScene", "res://places/arctic-station/props/fr_beacon.tscn", "beacon")
E("PackedScene", "res://assets/shared/props/door_slab.tscn", "doorslab")
E("PackedScene", "res://assets/shared/props/rail_call_box.tscn", "callbox")
E("Script", "res://core/kit/door.gd", "door")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_hvac_soft.ogg", "hvac")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_wind_muffled.ogg", "windmuff")
E("AudioStream", "res://assets/shared/audio/ambience/fluoro_hum.ogg", "hum")
E("Script", "res://places/arctic-station/wings/obs_underground.gd", "underground")

subs = []
def S(text): subs.append(text)
nodes = []
def N(text): nodes.append(text.strip("\n"))

def v(x, y, z): return f"Vector3({x:.4g}, {y:.4g}, {z:.4g})"
def node(name, parent=".", type_=None, inst=None, props=(), groups=None):
    head = f'[node name="{name}"'
    if type_: head += f' type="{type_}"'
    head += f' parent="{parent}"'
    if inst: head += f' instance=ExtResource("{inst}")'
    if groups: head += ' groups=[' + ", ".join(f'"{g}"' for g in groups) + ']'
    head += "]"
    N(head + "\n" + "\n".join(props))

def box(name, parent, c, size, mat=None, op=None, extra=()):
    p = [f"position = {v(*c)}", f"size = {v(*size)}"]
    if op: p.append(f"operation = {op}")
    if mat: p.append(f'material = ExtResource("{mat}")')
    node(name, parent, "CSGBox3D", props=p + list(extra))

def cyl(name, parent, c, r, h, mat=None, op=None, sides=32, extra=()):
    p = [f"position = {v(*c)}", f"radius = {r}", f"height = {h}", f"sides = {sides}"]
    if op: p.append(f"operation = {op}")
    if mat: p.append(f'material = ExtResource("{mat}")')
    node(name, parent, "CSGCylinder3D", props=p + list(extra))

def comb(name, parent=".", collision=False, extra=()):
    p = []
    if collision: p.append("use_collision = true")
    node(name, parent, "CSGCombiner3D", props=p + list(extra))

def marker(name, pos, kind="shot", aim=None, order=0, note="", fov=None):
    p = [f"position = {v(*pos)}", 'script = ExtResource("marker")']
    if kind != "shot": p.append(f'kind = "{kind}"')
    if aim is not None: p += ["aim = true", f"aim_at = {v(*aim)}"]
    if order: p.append(f"order = {order}")
    if fov: p.append(f"fov = {fov}")
    if note: p.append(f'note = "{note}"')
    node(name, ".", "Marker3D", props=p)

def bearing(r, b, y, cz=2.0):
    a = math.radians(b)
    return (r * math.cos(a), y, cz - r * math.sin(a))

SUB, INT = 2, 1
HZ = 2.0               # hatch / drum centre z (local)
SH = 9.0 / 51          # riser
DTH = 360.0 / 19       # degrees per riser
B0 = (290.0 - 49 * DTH) % 360.0   # v4: 49 risers, top step ends at bearing 290

