"""Lays out the bench (three drums on one quay, lamps, markers) into place.tscn."""
import json, math, pathlib
M = json.load(open("places/arm-drum/tools/measure.json"))
T = json.load(open("places/armillary/parts/drum/stops.json"))
PL = {"stores": (0, 0.92), "helm": (30, 2.6), "chart": (-30, -T["chart/inner"]["landing"][1])}   # x, y so each way in is at 0
out, n = [], [0]
V = lambda p: "Vector3(%s)" % ", ".join("%g" % round(c, 3) for c in p)
def node(name, typ=None, inst=None, **kw):
    n[0] += 1
    out.append(f'\n[node name="{name}"' + (f' type="{typ}"' if typ else "") + ' parent="."' + (f' instance=ExtResource("{inst}")' if inst else "") + "]")
    for k, v in kw.items(): out.append(f"{k} = {v}")
def w(d, run, across, up): x, y = PL[d]; return (x + across, y + up, -run)
def shot(name, d, a, b, fov=60): node(name, "Marker3D", position=V(w(d, *a)), script='ExtResource("marker")', aim="true", aim_at=V(w(d, *b)), fov=float(fov))
order = [0]
def way(name, d, run, across, lvl):
    order[0] += 1
    node(name, "Marker3D", position=V(w(d, run, across, lvl)), script='ExtResource("marker")', kind='"waypoint"', order=order[0])
D = {d: ([{"floor": 0, "side": "S", "at": 0}] if d == "stores" else []) + [T[k]["door"] for k in T if k.startswith(d + "/")] for d in PL}      # in from_design.py's order
for d, (x, y) in PL.items():
    doors = [dict(q, leaf=False) for q in D[d]]
    node(d.capitalize(), None, f"d_{d}", position=V((x, y, 0)), rotation_degrees=V((0, 0, 0)), doors=json.dumps(doors))
    F = M[d]["floors"]
    for i, f in enumerate(F):
        for j, p in enumerate(f["lamps"]):
            node(f"Lamp{d.capitalize()}{i}{j}", None, "pendant", position=V((x + p[0], y + p[1], p[2])), drop=0.45 if d == "chart" else 0.6,
                 energy=2.6 if d != "chart" else 3.0, light_range=8.0)
        u0, u1 = f["run"]; h = min(f["head"], 4.2)
        node(f"Probe{d.capitalize()}{i}", "ReflectionProbe", position=V((x, y + f["y"] + 1.5, -(u0 + u1) / 2)), size=V((7.6, h + .4, u1 - u0 + .2)),
             origin_offset=V((0, 0, 0)), interior="true", ambient_mode=0, intensity=0.8)
def turn(z): return V((0, math.degrees(math.atan2(z[0], -z[1])), 0))
for key in ("stores/inner", "chart/middle"):              # not chart/inner: a landing's ring door stays shut until a car is there
    nm = "Station" + "".join(c.capitalize() for c in key.split("/"))
    d = key.split("/")[0]; x, y = PL[d]; o = T[key]["landing"]
    node(nm, None, "station", position=V((x + o[0], y + o[1], -o[2])), rotation_degrees=turn(T[key]["z"]))
for key in ("stores/inner", "chart/inner", "chart/middle", "helm/middle"):      # a length of each loop, to show how close it passes
    d = key.split("/")[0]; x, y = PL[d]; r = T[key]["ribbon"]; c = r["c"]
    ax, ot, al = ([v[0], v[1], -v[2]] for v in (r["across"], r["out"], r["along"]))
    det = sum(ax[i] * (ot[(i + 1) % 3] * al[(i + 2) % 3] - ot[(i + 2) % 3] * al[(i + 1) % 3]) for i in range(3))
    if det < 0: al = [-v for v in al]
    R = 77.4 if "inner" in key else 115.4
    for n_, off in enumerate((-12, 0, 12)):                        # three chords of the curve
        t = off / R; o2 = [ot[i] * math.cos(t) + al[i] * math.sin(t) for i in range(3)]; a2 = [al[i] * math.cos(t) - ot[i] * math.sin(t) for i in range(3)]
        pos = [x + c[0], y + c[1], -c[2]]; pos = [pos[i] + (o2[i] - ot[i]) * R for i in range(3)]
        m = [round(v, 5) for i in range(3) for v in (ax[i], o2[i], a2[i])]
        node(f"Loop{key.replace('/', '_')}{n_}", "CSGBox3D", transform="Transform3D(%s)" % ", ".join(map(str, m + pos)), size=V((r["width"], 1.2, 12.1)), material='ExtResource("loop")')
# quay joining the three entries (it stands in for the landings where you would step off the car)
def box(name, c, s, mat="deck", nav=True): node(name, "CSGBox3D", position=V(c), size=V(s), use_collision="true", material=f'ExtResource("{mat}")')
box("Quay", (-1, -.11, 5.2), (64, .2, 3)); box("QuayStores", (0, -.11, 2.2), (1.6, .2, 3.3)); box("QuayHelm", (31.3, -.11, 6.55), (3.7, .2, 2.7))
q = T["chart/inner"]; o, z = q["landing"], q["z"]; x, y = PL["chart"]
box("QuayChart", (-37.3, -.11, 6.6), (9.8, .2, 3.0))
node("QuayChartGangway", "CSGBox3D", position=V((x + o[0] - z[0] * 1.15, -.11, -(o[2] - z[1] * 1.15))), rotation_degrees=turn(z), size=V((1.1, .2, 2.4)), use_collision="true", material='ExtResource("deck")')
node("QuayChartLanding", "CSGBox3D", position=V((x + o[0] + z[0] * .98, -.11, -(o[2] + z[1] * .98))), rotation_degrees=turn(z), size=V((2.6, .2, 2.0)), use_collision="true", material='ExtResource("deck")')
# furniture for scale only
def prop(name, kind, d, run, across, lvl, yaw, size): 
    node(name, None, kind, position=V(w(d, run, across, lvl)), rotation_degrees=V((0, yaw, 0)))
prop("CrateA", "crate", "stores", 3.6, -2.4, -.92, 12, 0); prop("CrateB", "crate", "stores", 5.1, -2.5, -.92, -4, 0)
prop("ChairA", "arm", "stores", 14.3, 1.6, .81, 100, 0); prop("ChairH", "arm", "helm", 23.6, -1.4, -11.81, 30, 0); prop("ChairH2", "chair", "helm", 7.5, 1.4, -4.79, 200, 0)
prop("ChairC", "arm", "chart", 2.6, -.4, 7.3, 60, 0); prop("ChairC8", "chair", "chart", 12.6, 1.2, 22.8, 20, 0)
# views
shot("StoresEntry", "stores", (.9, .3, .8), (14, .6, 1.6)); shot("StoresSlot", "stores", (10.6, -1.5, .81 + 1.62), (17, 3.2, 1.9)); shot("StoresSeat", "stores", (14.3, 1.4, .81 + 1.2), (15.5, 6, 1.0))
shot("StoresGlass", "stores", (20.4, -1.2, 2.54 + 1.62), (30, .3, 3.9)); shot("StoresBack", "stores", (27.5, .8, 2.54 + 1.62), (8, -.8, 1.2)); shot("StoresRiser", "stores", (5.2, .8, .78), (9.9, -.6, 0.2))
shot("HelmEntry", "helm", (.7, -1.6, -2.6 + 1.62), (12, .4, -5.5)); shot("HelmSlot", "helm", (14.4, 1.3, -6.98 + 1.62), (12.5, -4, -7.4)); shot("HelmEdge", "helm", (14.7, -.8, -6.98 + 1.62), (24, -2, -12))
shot("HelmGlass", "helm", (21.3, 1.0, -11.81 + 1.62), (29, -.6, -11.6)); shot("HelmBack", "helm", (26, -1.5, -11.81 + 1.62), (12, .8, -6)); shot("HelmSeat", "helm", (19.6, -.9, -9.17 + 1.2), (19.6, -5, -9.2))
shot("ChartEntry", "chart", (-1.2, 1.2, 1.1 + 1.62), (4, -1.2, 2.4)); shot("ChartSlot", "chart", (5.9, 1.4, 7.3 + 1.62), (1.2, -1.6, 7.9)); shot("ChartClimb", "chart", (3.2, -2.15, 7.3 + 2.0), (7.5, -1.6, 9.8))
shot("ChartTop", "chart", (8.7, 1.0, 22.8 + 1.62), (14, -.6, 25.2)); shot("ChartDown", "chart", (13.9, -1.1, 22.8 + 1.62), (9.6, -2.6, 20.6)); shot("ChartMid", "chart", (9.7, 2.0, 13.5 + 1.62), (4.6, -1.6, 14.3))
for nm, a, b, fv in (("OutStores", (34, 6, -14), (0, 3.5, -15), 50), ("OutHelm", (-8, -12, -22), (30, -4, -14), 50), ("OutChart", (-58, 3, 12), (-31, 19, -7), 60)):
    node(nm, "Marker3D", position=V(a), script='ExtResource("marker")', aim="true", aim_at=V(b), fov=float(fv))
shot("StoresLobby", "stores", (27.1, -6.25, 2.54 + 1.62), (32.5, -5.9, 2.54 + 1.2)); shot("HelmPassage", "helm", (-5.6, 5.3, -2.6 + 1.62), (3.5, 5.2, -2.6 + 1.1)); shot("HelmIn", "helm", (3, 5.6, -2.6 + 1.62), (3.4, 0, -2.6 + 1.2))
def L(key, x, z, up):                                              # a point in a landing's own frame, as (run, across, level)
    q = T[key]; o, zz = q["landing"], q["z"]; xx = (-zz[1], zz[0]); return (o[2] + xx[1] * x + zz[1] * z, o[0] + xx[0] * x + zz[0] * z, o[1] + up)
def on(key, t, up, side=0):                                        # a point on a tower's stair: t metres from its low end
    f = T[key]["flight"]; a, b = f["a"], f["b"]; l = math.dist(a, b); d = [(b[i] - a[i]) / l for i in (0, 1)]; h = max(0, min(1, t / l))
    return (a[1] + d[1] * t - d[0] * side, a[0] + d[0] * t + d[1] * side, f["level"] + h * (f["top"] - f["level"]) + up)
for nm, key in (("Foot", "chart/inner"), ("Crown", "chart/middle")):
    l = math.dist(T[key]["flight"]["a"], T[key]["flight"]["b"])
    shot(nm + "StairUp", "chart", on(key, -.75, 1.62), on(key, l * .7, 1.5), 70); shot(nm + "StairDown", "chart", on(key, l + .5, 1.62), on(key, l * .4, 1.2), 70); shot(nm + "StairSide", "chart", on(key, l * .5, 1.62, -.3), on(key, l * .5 + 1.5, .9, 4))
shot("FootLobby", "chart", on("chart/inner", l + 4.1, 1.62), (1, 1.5, 1.1 + 1.2))
for nm, a, b, fv in (("OutStoresEnd", (-15, 7, -44), (-3, 4.4, -29), 55), ("OutChartFoot", (-22, 5, 22), (-34, 4, 6), 60), ("OutChartCrown", (-14, 32, -6), (-28, 29, -14), 60), ("OutHelmFoot", (44, 4, 11), (32, 1.5, 0), 60)):
    node(nm, "Marker3D", position=V(a), script='ExtResource("marker")', aim="true", aim_at=V(b), fov=float(fv))
# route
for nm, d, r, a, l in [("S1", "stores", 2, 0, -.92), ("S2", "stores", 12, 0, .81), ("S3", "stores", 28.4, 0, 2.54), ("SLobby", "stores", 29.5, -6.1, 2.54), ("SStation", "stores", 32.3, -4.4, 2.54), ("S0", "stores", 1.2, 0, -.92),
    ("HPassage", "helm", -2, 5.2, -2.6),
    ("H1", "helm", 1.2, 0, -2.6), ("H2", "helm", 8.6, 0, -4.79), ("H3", "helm", 12.6, 0, -6.98), ("H4", "helm", 19, 0, -9.17), ("H5", "helm", 26, 0, -11.81), ("H0", "helm", 3, 5.0, -2.6),
    ("C1", "chart", 1, 0, 1.1), ("C2", "chart", 4.9, 0, 4.2), ("C3", "chart", 2, 0, 7.3), ("C4", "chart", 7.8, 0, 10.4), ("C5", "chart", 6, 0, 13.5), ("C6", "chart", 10.6, 0, 16.6), ("C7", "chart", 9, 0, 19.7), ("C8", "chart", 13.6, 0, 22.8), ("CStation", "chart", *L("chart/middle", 0, .9, 0)), ("C0", "chart", 1, .4, 1.1), ("CFoot", "chart", *L("chart/inner", 0, .9, 0))]:
    way("Wp" + nm, d, r, a, l)
P = "res://places/armillary/parts/"
ext = [("Script", "res://core/place.gd", "place"), ("Script", "res://core/kit/markers.gd", "marker"), ("Environment", "res://places/arm-drum/look.tres", "look"), ("Material", "res://places/armillary/materials/ferrite_plain.tres", "deck"), ("Material", "res://places/armillary/materials/ferrite.tres", "loop")]
ext += [("PackedScene", P + f"drum/drum_{d}.tscn", f"d_{d}") for d in PL]
ext += [("PackedScene", P + "lamps/pendant_green.tscn", "pendant"), ("PackedScene", P + "gondola/gondola_station.tscn", "station")]
ext += [("PackedScene", f"res://assets/library/models/{m}/{m}.gltf", i) for m, i in (("wooden_crate_02", "crate"), ("ArmChair_01", "arm"), ("SchoolChair_01", "chair"))]
head = "[gd_scene format=3]\n\n" + "\n".join(f'[ext_resource type="{t}" path="{p}" id="{i}"]' for t, p, i in ext)
head += '''

[node name="ArmDrum" type="Node3D"]
script = ExtResource("place")
title = "Drum bench"
metadata/nav_cell = 0.05

[node name="WorldEnvironment" type="WorldEnvironment" parent="."]
environment = ExtResource("look")

[node name="Moon" type="DirectionalLight3D" parent="."]
rotation_degrees = Vector3(-34, 130, 0)
light_color = Color(0.62, 0.74, 0.95, 1)
light_energy = 0.15
shadow_enabled = false

[node name="Spawn" type="Marker3D" parent="."]
position = Vector3(0, 0, 4.6)
script = ExtResource("marker")
kind = "spawn"
'''
pathlib.Path("places/arm-drum/place.tscn").write_text(head + "\n".join(out) + "\n")
