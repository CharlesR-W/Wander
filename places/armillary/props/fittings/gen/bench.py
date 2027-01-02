"""Lays the pieces out in places/arm-props-fittings (a bench, so its scene is written from layout.py)."""
import math, pathlib
R = pathlib.Path(__file__).resolve().parents[5]; PR = "res://places/armillary/props/fittings/"; IN = "res://places/armillary/props/instruments/"; M = "res://places/armillary/materials/"; LA = "res://places/armillary/parts/lamps/"
ext = {}; nodes = []
def e(path, t):
    if path not in ext: ext[path] = (f"e{len(ext)}", t)
    return f'ExtResource("{ext[path][0]}")'
mat = lambda n: e(M+n+".tres", "Material")
def node(name, typ=None, parent=".", inst=None, **k):
    h = f'[node name="{name}"'+(f' type="{typ}"' if typ else "")+f' parent="{parent}"'+(f' instance={e(inst, "PackedScene")}' if inst else "")+"]"; nodes.append("\n".join([h]+[f"{a} = {b}" for a, b in k.items()]))
v = lambda *a: "Vector3(%s)" % ", ".join("%.4g" % q for q in a)
def box(name, x, y, z, w, h, d, m, col="true"): node(name, "CSGBox3D", position=v(x, y+h/2, z), size=v(w, h, d), material=mat(m), use_collision=col)
at = {}
def put(name, x, z, ry=0, y=0, as_=None, src=PR, **k):
    if not (R/src[6:]/f"{name}.tscn").exists(): print("missing", name); return
    at[as_ or name] = (x, y, z, ry); node("P_"+(as_ or name).title().replace("_", ""), inst=src+name+".tscn", position=v(x, y, z), rotation_degrees=v(0, ry, 0), **k)
def shot(label, name, eye, aim, fov=60):
    """eye, aim in the prop's own axes"""
    if name not in at: return
    x, y, z, ry = at[name]; c, s = math.cos(math.radians(ry)), math.sin(math.radians(ry)); w = lambda p: (x+c*p[0]+s*p[2], y+p[1], z-s*p[0]+c*p[2])
    node("View"+label, "Marker3D", script=e("res://core/kit/markers.gd", "Script"), position=v(*w(eye)), aim="true", aim_at=v(*w(aim)), fov=fov)
def lamp(kind, name, x, y, z, **k): node(name, inst=LA+kind+".tscn", position=v(x, y, z), **k)
W, H, D = 13, 3.4, 18
S = e("res://core/kit/markers.gd", "Script")
node("WorldEnvironment", "WorldEnvironment", environment=e(M+"look_interior.tres", "Environment")); node("Spawn", "Marker3D", script=S, position=v(0, 0, 8.2), kind='"spawn"')
node("Room", "Node3D", script=e("res://core/kit/room.gd", "Script"), size=v(W, H, D), thickness=.15, footstep='"wood"', openings='[{"wall": "w", "at": 3.4, "w": 1.0, "h": 2.1, "frame": false}]', floor_material=mat("cork"), wall_material=mat("steel_cream"), ceiling_material=mat("steel_cream"), trim_material=mat("steel_rib"))
for i, z in enumerate((-6, -3, 0, 3, 6)): box(f"Beam{i}", 0, H-.14, z, W, .14, .12, "steel_rib", "false")
node("Probe", "ReflectionProbe", position=v(0, 1.7, 0), size=v(W, H, D), box_projection="true", ambient_mode=0, intensity=.8)
exec((pathlib.Path(__file__).parent/"layout.py").read_text())
head = ['[gd_scene format=3]\n', '[ext_resource type="Script" path="res://core/place.gd" id="place"]']+[f'[ext_resource type="{t}" path="{p}" id="{i}"]' for p, (i, t) in ext.items()]
root = '[node name="ArmPropsFittings" type="Node3D"]\nscript = ExtResource("place")\ntitle = "Armillary fittings bench"\nvfog_grid = Vector2i(64, 64)'
(R/"places/arm-props-fittings/place.tscn").write_text("\n".join(head)+"\n\n"+"\n\n".join([root]+nodes)+"\n")
