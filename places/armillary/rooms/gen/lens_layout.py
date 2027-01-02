"""Writes rooms/lens.tscn (furnishing of the Lens room) and the bench's markers, places/arm-room-lens/route.tscn.
Run from the repo root: python3 places/armillary/rooms/gen/lens_layout.py
Every floor has its own frame: x across (+ = east), d = metres north (toward -Z) of the floor's centre, h = height above it.
"""
import math, pathlib
ROOT = pathlib.Path("places/armillary")
Y = [1.1, 4.2, 7.3, 10.4, 13.5, 16.6, 19.7, 22.8]                       # floor levels
C = [0.0, 2.373, 3.853, 5.332, 6.820, 8.307, 9.787, 11.27]              # floor centres, metres of run
LEAN = 64.43
ext, body, tail = {}, [], []
def P(f, x, d, h=0.0): return f"Vector3({x:.3f}, {Y[f-1]+h:.3f}, {-(C[f-1]+d):.3f})"
def use(path, kind="PackedScene"):
    i = pathlib.Path(path).stem.replace("-", "_") + ("_s" if kind == "Script" else "")
    ext[i] = (kind, path if path.startswith("res://") else f"res://places/armillary/{path}")
    return i
def put(name, path, f, x, d, h=0.0, yaw=0.0, scale=None, **kw):
    s = f'[node name="{name}" parent="." instance=ExtResource("{use(path + ".tscn")}")]\nposition = {P(f, x, d, h)}\n'
    if yaw: s += f"rotation_degrees = Vector3(0, {yaw}, 0)\n"
    if scale: s += f"scale = Vector3({scale}, {scale}, {scale})\n"
    for k, v in kw.items(): s += f"{k} = {v}\n"
    body.append(s)
def pendant(name, f, x, d, top=2.66, drop=0.6, energy=3.0, rng=5.0, spill=0.025, **kw):
    put(name, "parts/lamps/pendant_green", f, x, d, top, drop=drop, energy=energy, light_range=rng, spill=spill, **kw)
def note(s): body.append("; ---- " + s + "\n")
def child(path, **kw):                                                   # override inside an instanced scene
    p, n = path.rsplit("/", 1)
    tail.append(f'[node name="{n}" parent="{p}"]\n' + "".join(f"{k} = {v}\n" for k, v in kw.items()))
def raw(s): body.append(s.strip("\n") + "\n")

exec(compile((pathlib.Path(__file__).parent / "lens_floors.py").read_text(), "lens_floors.py", "exec"))

# ---- air, rain, sound: one tilted box per pair of floors, along the axis
sh = use("parts/storm/storm_shelter.gd", "Script"); ind = use("res://core/kit/indoors.gd", "Script")
def axis(s, down=0.0):                                                   # point s metres along the axis, `down` below it
    a = math.radians(LEAN)
    return f"Vector3(0, {s*math.sin(a) - down*math.cos(a):.3f}, {-(s*math.cos(a) + down*math.sin(a)):.3f})"
# The two door landings outside the drum (floor 1 and floor 8): without these they show the storm's teal.
for nm, pos, size in [("Low", (5.2, 1.1, 0.0), (2.9, 2.9, 1.9)), ("High", (5.3, 22.8, -11.5), (3.1, 2.9, 1.9))]:
    p_ = "Vector3(%g, %g, %g)" % pos; s_ = "Vector3(%g, %g, %g)" % size
    raw(f'''[node name="ShelterLanding{nm}" type="Node3D" parent="."]
position = {"Vector3(%g, %g, %g)" % (pos[0], pos[1] + 1.45, pos[2])}
script = ExtResource("storm_shelter_s")
size = {s_}

[node name="IndoorsLanding{nm}" type="Node3D" parent="."]
position = {p_}
script = ExtResource("indoors_s")
size = {s_}
daylight = 0.2
base_ambient = Color(0.62, 0.6, 0.6, 1)
base_ambient_energy = 0.085
storm_cast = 0.1
exposure = 1.15
saturation = 0.95
reflections = false
probe_blend = 0.05
''')
raw(f'''[node name="ShelterDrum" type="Node3D" parent="."]
position = {axis(14.8)}
rotation_degrees = Vector3({LEAN-90:.2f}, 0, 0)
script = ExtResource("{sh}")
shape = 1
size = Vector3(7.5, 31, 7.5)''')
n = 4; L = 30.6 / n
for k in range(n):
    raw(f'''[node name="Indoors{k+1}" type="Node3D" parent="."]
position = {axis(-0.4 + L*(k+0.5), 3.8)}
rotation_degrees = Vector3({LEAN}, 0, 0)
script = ExtResource("{ind}")
size = Vector3(7.6, 7.6, {L+0.4:.2f})
daylight = 0.2
base_ambient = Color(0.62, 0.6, 0.6, 1)
base_ambient_energy = {AMBIENT}
storm_cast = 0.1
exposure = 1.15
saturation = 0.95
reflections = false
probe_blend = 0.05''')
for f in range(1, 9):
    h = 2.9 if f < 8 else 4.5
    raw(f'''[node name="Probe{f}" type="ReflectionProbe" parent="."]
position = {P(f, 0, 0, h/2)}
size = Vector3(7.4, {h+0.3}, 8.2)
origin_offset = Vector3(0.1, 0.15, 0.6)
box_projection = true
interior = true
ambient_mode = 0
intensity = 0.8''')
if SOUND: raw(SOUND())

res = "".join(f'[ext_resource type="{k}" path="{p}" id="{i}"]\n' for i, (k, p) in ext.items())
(ROOT / "rooms/lens.tscn").write_text("[gd_scene format=3]\n\n" + res + "\n" + "\n".join(SUBS) + '''
; Furnishing of the Lens room drum, in the drum's own frame: point = (across, level, -run). Written by rooms/gen/lens_layout.py.
[node name="LensRoom" type="Node3D"]

''' + "\n".join(body) + ("\n" + "\n".join(f'[editable path="{e}"]' for e in EDITABLE) + "\n" if EDITABLE else ""))
if tail:
    t = (ROOT / "rooms/lens.tscn").read_text().split("\n[editable")
    (ROOT / "rooms/lens.tscn").write_text(t[0] + "\n" + "\n".join(tail) + "".join("\n[editable" + x for x in t[1:]))

r = ['[gd_scene format=3]\n\n[ext_resource type="Script" path="res://core/kit/markers.gd" id="marker"]\n\n; written by rooms/gen/lens_layout.py\n[node name="Route" type="Node3D"]\n']
for name, f, x, d, h, f2, x2, d2, h2, *fov in SHOTS:
    r.append(f'[node name="{name}" type="Marker3D" parent="."]\nposition = {P(f, x, d, h)}\nscript = ExtResource("marker")\nkind = "shot"\naim = true\naim_at = {P(f2, x2, d2, h2)}\n' + (f"fov = {float(fov[0])}\n" if fov else ""))
for k, (f, x, d) in enumerate(WAY):
    r.append(f'[node name="W{k+1:02d}" type="Marker3D" parent="."]\nposition = {P(f, x, d)}\nscript = ExtResource("marker")\nkind = "waypoint"\n')
pathlib.Path("places/arm-room-lens/route.tscn").write_text("\n".join(r))
