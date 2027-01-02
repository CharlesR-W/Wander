"""Lays out the Chart loft: writes rooms/chart.tscn and places/arm-room-chart/{place,route}.tscn.
Positions are (floor 1-8, x across, n = metres north of that floor's centre, height above it). From the repo root:
  python3 places/armillary/rooms/gen/chart_layout.py"""
import math
A = "res://places/armillary/"; LEAN = 64.43
def lv(f): return 1.1 + 3.1 * (f - 1)
def cu(f): return .4782 * lv(f) if f > 1 else .526
def P(f, x, n, h=0.0): return (x, lv(f) + h, -(cu(f) + n))
ext, body, names, sub, edit = {}, [], {}, [], []
def v3(p): return "Vector3(%s)" % ", ".join("%.4g" % (round(c, 3) + 0.0) if abs(c) < 10 else "%.5g" % c for c in p)
def res(path, typ="PackedScene"):
    k = path.split("/")[-1].split(".")[0]; ext.setdefault(path, (k, typ)); return f'ExtResource("{k}")'
def put(name, path, f, x, n, yaw=0, h=0.0, rx=0, rz=0, **kw):
    assert name not in names, name; names[name] = 1
    body.append(f'[node name="{name}" parent="." instance={res(A + path + ".tscn")}]\nposition = {v3(P(f, x, n, h))}\n' + (f"rotation_degrees = {v3((rx, yaw, rz))}\n" if yaw or rx or rz else "") + "".join(f"{k} = {v}\n" for k, v in kw.items()))
    k = path.split("/")[-1]                                                       # lamps would show as white dots in the slot glass
    if k == "picture_lamp": edit.append((name, "Wash", dict(light_specular=0.0)))
    elif k in ("lamp_tripod", "lamp_standard", "desk_brass", "lamp_picture"): edit.append((name + "/Light", "Pool", dict(light_specular=0.0)))
def say(s): body.append(f"; ---- {s}\n")
def over(path, name, typ="", **kw): edit.append((path, name, kw))
def pend(name, f, x, n, drop=.75, e=3.6, r=6.5, top=None, **kw):
    put(name, "parts/lamps/pendant_green", f, x, n, 0, top if top is not None else TOP[f], drop=drop, energy=e, light_range=r, spill=0.12, **kw)
    over(name + "/Head/Light", "Pool", light_specular=0.0)   # else each lamp is a white ball in the slot glass
TOP = {f: 2.80 for f in range(1, 8)} | {8: 2.69}
def sheet(k, name, f, x, n, yaw, h=0.0, lamp=None):
    put(name, f"props/charting/sheets/framed_{k}", f, x, n, yaw, h)
    if lamp:
        put(name + "Lamp", "props/fittings/picture_lamp", f, x + .005 * math.sin(math.radians(yaw)), n, yaw, h + 1.84)

def wall(f, side, n, h=1.5, off=.02):
    """x and yaw (+Z props) for a flat piece on the E (1) or W (-1) lining, its middle at height h"""
    v = n - .4782 * h; x = 3.5 * math.sqrt(1 - (v / 3.88) ** 2) - off; t = math.degrees(math.atan2(v / 3.88 ** 2, x / 3.5 ** 2))
    return side * x, n, -side * 90 + side * t
def lie(f, side, n, h, off):
    """position along n, and (yaw, rx), for a +Z piece lying on the lining with its tilt"""
    v = n - .4782 * h; x = 3.5 * math.sqrt(1 - (v / 3.88) ** 2); N = [-side * x / 12.25, .4782 * v / 15.05, v / 15.05]; l = math.hypot(*N); N = [c / l for c in N]   # inward, in (x, h, z = -n)
    return side * x + N[0] * off, n - N[2] * off, h + N[1] * off, math.degrees(math.atan2(N[0], N[2])), math.degrees(-math.asin(N[1]))
def raw(name, typ, pos, rot=None, script=None, **kw):
    body.append(f'[node name="{name}" type="{typ}" parent="."]\nposition = {v3(pos)}\n' + (f"rotation_degrees = {v3(rot)}\n" if rot else "") + (f'script = {res(script, "Script")}\n' if script else "") + "".join(f"{k} = {v}\n" for k, v in kw.items()))
exec(open(__file__.replace("chart_layout", "chart_plan")).read())

# ---- interior light, probes, shelter, sound
say("Interior light, one tilted box per floor")
IN = dict(daylight=.2, base_ambient="Color(0.62, 0.6, 0.6, 1)", base_ambient_energy=.06, storm_cast=.1, exposure=1.15, saturation=.95, reflections="false", probe_blend=.05)
a = math.radians(LEAN)                                                          # axis in the plane of (level, run)
for i in reversed(range(4)):                                                              # Indoors boxes lie along the axis: local -z = onward
    s = 7.5 * (i + .5); L = 7.9; c = (0, s * math.sin(a), -s * math.cos(a)); up = (0, math.cos(a), math.sin(a))
    raw(f"Indoors{i + 1}", "Node3D", [c[j] - 3.8 * up[j] for j in range(3)], (LEAN, 0, 0), "res://core/kit/indoors.gd", size=f"Vector3(7.6, 7.6, {L})", **IN)
for f in range(8, 0, -1):
    t = 2.95 if f < 8 else 6.5
    raw(f"Probe{f}", "ReflectionProbe", P(f, 0, .2 if f < 8 else .8, t / 2), size=v3((7.4, t + .1, 8.2)), origin_offset=v3((.25, .1 if f < 8 else -1.2, .3)), box_projection="true", interior="true", ambient_mode=0, intensity=.8)
raw("ShelterDrum", "Node3D", (0, 15 * math.sin(a), -15 * math.cos(a)), (LEAN - 90, 0, 0), A + "parts/storm/storm_shelter.gd", shape=1, size="Vector3(8.2, 30.4, 8.2)")

for w, c, z in (("Low", (1.65, 1.1, 4.6), "Vector3(1.9, 2.9, 2.9)"), ("High", (5.3, 22.8, -11.5), "Vector3(3.1, 2.9, 1.9)")):
    raw("IndoorsLanding" + w, "Node3D", c, None, "res://core/kit/indoors.gd", size=z, **IN)
    raw("ShelterLanding" + w, "Node3D", (c[0], c[1] + 1.45, c[2]), None, A + "parts/storm/storm_shelter.gd", size=z)

o = ["[gd_scene format=3]\n"] + [f'[ext_resource type="{t}" path="{p}" id="{k}"]' for p, (k, t) in ext.items()] + [""] + sub
o += ["; Furnishing of the Chart loft, in the drum's own frame: point = (across, level, -run). Written by gen/chart_layout.py from gen/chart_plan.py; see README.md.\n[node name=\"ChartRoom\" type=\"Node3D\"]\n"] + body
if edit:
    for r in dict.fromkeys(p.split("/")[0] for p, *_ in edit): o.append(f'[editable path="{r}"]')
    i = o.index(f'[editable path="{edit[0][0].split("/")[0]}"]'); o[i:i] = [f'[node name="{n}" parent="{p}"]\n' + "".join(f"{k} = {v}\n" for k, v in kw.items()) for p, n, kw in edit]
open("places/armillary/rooms/chart.tscn", "w").write("\n".join(o) + "\n")

# ---- bench
B = "places/arm-room-chart/"; POS = (27.73, 71.26, 19.83); YAW = -125.569
r = ['[gd_scene format=3]\n\n[ext_resource type="Script" path="res://core/kit/markers.gd" id="marker"]\n\n; markers in the drum\'s frame (aim_at too); written by rooms/gen/chart_layout.py\n[node name="Route" type="Node3D"]\n']
for name, c, t in SHOTS: r.append(f'[node name="{name}" type="Marker3D" parent="."]\nposition = {v3(c)}\nscript = ExtResource("marker")\nkind = "shot"\naim = true\naim_at = {v3(t)}\n')
for i, w in enumerate(WAY): r.append(f'[node name="W{i + 1:02d}" type="Marker3D" parent="."]\nposition = {v3(w)}\nscript = ExtResource("marker")\nkind = "waypoint"\norder = {i + 1}\n')
open(B + "route.tscn", "w").write("\n".join(r))
y = math.radians(YAW); sx, sy, sz = P(1, 1.5, -2.0); W = (POS[0] + sx * math.cos(y) + sz * math.sin(y), POS[1] + sy, POS[2] - sx * math.sin(y) + sz * math.cos(y))
inst = lambda n, rot: f'[node name="{n}" parent="." instance=ExtResource("{n.lower()}")]\nposition = {v3(POS)}\n' + (f"rotation_degrees = Vector3(0, {YAW}, 0)\n" if rot else "")
open(B + "place.tscn", "w").write(f'''[gd_scene format=3]

[ext_resource type="Script" path="res://core/place.gd" id="place"]
[ext_resource type="Script" path="res://core/kit/markers.gd" id="marker"]
[ext_resource type="PackedScene" path="{A}parts/drum/drum_chart.tscn" id="drum"]
[ext_resource type="PackedScene" path="{A}rooms/chart.tscn" id="room"]
[ext_resource type="PackedScene" path="{A}parts/storm/storm.tscn" id="storm"]
[ext_resource type="PackedScene" path="res://places/arm-room-chart/route.tscn" id="route"]

; The Chart loft at its real place and heading in the ship, so slot and glass see the same storm as they will there.
[node name="ArmRoomChart" type="Node3D"]
script = ExtResource("place")
title = "Chart loft bench"
metadata/nav_cell = 0.05

[node name="Spawn" type="Marker3D" parent="."]
position = {v3(W)}
rotation_degrees = Vector3(0, {YAW}, 0)
script = ExtResource("marker")
kind = "spawn"

{inst("Drum", 0)}
{inst("Room", 1)}
{inst("Route", 1)}
[node name="Storm" parent="." instance=ExtResource("storm")]
cloud_steps = 40
''')
print(len(names), "pieces")
