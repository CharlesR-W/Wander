"""The bench place arm-props-sun.  python3 gen/bench.py"""
from sunkit import *
ITEMS, SHOTS, LAMPS, WP = [], [], [], []
exec((HERE/"gen/bench_layout.py").read_text())
M = "res://places/armillary/materials/"; L = "res://places/armillary/parts/lamps/"
ext = {}
def e(t, p):
    if p not in ext: ext[p] = (t, f"x{len(ext)+1}")
    return f'ExtResource("{ext[p][1]}")'
mat = lambda n: e("Material", M+n+".tres"); mk = e("Script", "res://core/kit/markers.gd"); N = []
W, H, D = ROOM
N.append(f'[node name="ArmPropsSun" type="Node3D"]\nscript = {e("Script", "res://core/place.gd")}\ntitle = "Bench: machines of the Sun hall"')
N.append(f'[node name="WorldEnvironment" type="WorldEnvironment" parent="."]\nenvironment = {e("Environment", M+"look_interior.tres")}')
N.append(f'[node name="Hall" type="Node3D" parent="."]\nscript = {e("Script", "res://core/kit/room.gd")}\nsize = Vector3({W}, {H}, {D})\nthickness = 0.2\nfloor_material = {mat("lino")}\nwall_material = {mat("steel_cream")}\nceiling_material = {mat("steel_greygreen")}\ntrim_material = {mat("steel_rib")}\nfootstep = "concrete"')
for i, x in enumerate([-W/2+W/8*q for q in range(1, 8)]):
    for s in (-1, 1): N.append(f'[node name="Rib{i}{"ab"[s > 0]}" type="CSGBox3D" parent="."]\nposition = Vector3({x}, {H/2}, {s*(D/2-.08)})\nsize = Vector3(0.14, {H}, 0.16)\nmaterial = {mat("steel_rib")}')
    N.append(f'[node name="Beam{i}" type="CSGBox3D" parent="."]\nposition = Vector3({x}, {H-.12}, 0)\nsize = Vector3(0.14, 0.24, {D})\nmaterial = {mat("steel_rib")}')
for s in (-1, 1): N.append(f'[node name="Dado{"ab"[s > 0]}" type="CSGBox3D" parent="."]\nposition = Vector3(0, 0.6, {s*(D/2-.015)})\nsize = Vector3({W}, 1.2, 0.03)\nmaterial = {mat("steel_greygreen")}')
N.append(f'[node name="Probe" type="ReflectionProbe" parent="."]\nposition = Vector3(0, 2, 0)\nsize = Vector3({W+.4}, {H+.4}, {D+.4})\nbox_projection = true\ninterior = true\nambient_mode = 0\nintensity = 0.9')
for i, (x, z, drop, en, sh) in enumerate(LAMPS): N.append(f'[node name="Pendant{i}" parent="." instance={e("PackedScene", L+"pendant_green.tscn")}]\nposition = Vector3({x}, {H}, {z})\ndrop = {drop}\nenergy = {en}\nlight_range = 8.0\nshadows = {str(sh).lower()}')
for name, scene, pos, ry, kv in ITEMS:
    p = scene if scene.startswith("res:") else RES+scene+".tscn"
    if not (ROOT/p[6:]).exists(): print("missing", p); continue
    N.append(f'[node name="{name}" parent="." instance={e("PackedScene", p)}]\nposition = {V(pos)}\nrotation_degrees = Vector3(0, {ry}, 0)'+"".join(f"\n{k} = {v}" for k, v in kv.items()))
N.append(f'[node name="Spawn" type="Marker3D" parent="."]\nposition = {V(SPAWN)}\nscript = {mk}\nkind = "spawn"')
for name, p, a, *fov in SHOTS: N.append(f'[node name="{name}" type="Marker3D" parent="."]\nposition = {V(p)}\nscript = {mk}\naim = true\naim_at = {V(a)}'+(f"\nfov = {fov[0]}" if fov else ""))
for i, p in enumerate(WP): N.append(f'[node name="Wp{i}" type="Marker3D" parent="."]\nposition = {V(p)}\nscript = {mk}\nkind = "waypoint"')
(ROOT/"places/arm-props-sun/place.tscn").write_text("[gd_scene format=3]\n\n"+"\n".join(f'[ext_resource type="{t}" path="{p}" id="{i}"]' for p, (t, i) in ext.items())+"\n\n"+"\n\n".join(N)+"\n")
