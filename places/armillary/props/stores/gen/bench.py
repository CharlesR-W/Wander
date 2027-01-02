"""Lays the props out in places/arm-props-stores/place.tscn: one hall, three sections, a wide and a close marker each."""
import json, math, os
from kit import HERE, RES, PAL, v3
S = {n: s for n, s, *_ in json.load(open(HERE + "/catalogue.json"))}; L = 30.; Dp = 7.; x0 = -L / 2
# name, x, side (N = against the north wall, S = south wall, M = free-standing), extra: y, z, yaw, close-shot distance, aim height
N, So = -Dp / 2, Dp / 2
P = [("crate_stack", -13.7, "N", {}), ("tins_wall", -11.0, "N", {"d": 2.3, "ay": 1.1}), ("drawer_wall", -8.5, "N", {}), ("valve_rack", -6.8, "N", {"ay": .95}), ("cable_rack", -5.1, "N", {"ay": 1.2}), ("cistern", -3.5, "N", {"ay": 1.2}), ("sacks", -1.6, "N", {}),
     ("coffee_roaster", -13.9, "S", {"ay": .9}), ("ledger_desk", -12.3, "S", {"ay": 1.0}), ("crate_open_woodwool", -10.7, "S", {"ay": .4}), ("frivolous_crate", -9.0, "S", {"ay": .6}), ("oil_drums", -7.3, "S", {"ay": .6}), ("stepladder", -5.9, "S", {"ay": 1.1}), ("sack_trolley", -4.7, "S", {}), ("crate_large", -3.4, "S", {}), ("crate_medium", -2.4, "S", {}), ("crate_small", -2.4, "S", {"y": .414, "yaw": 9, "shot": 0}),
     ("wall_bars", .9, "N", {"d": 2.4, "ay": 1.3}), ("tally_board", 3.1, "N", {"ay": 1.5, "d": 1.5}), ("clubs_and_bells", 5.0, "N", {"ay": .6}), ("coir_mat", 2.2, "M", {"z": -1.2, "shot": 0}), ("rings", 2.2, "M", {"z": -1.2, "ay": 1.9, "d": 1.6}), ("vaulting_horse", 1.2, "S", {"d": 1.9, "z": 2.5}), ("shirt_and_tie", 3.2, "S", {"ay": 1.05, "d": 1.9}), ("rowing_machine", 5.0, "S", {"yaw": 205, "z": 2.2, "d": 1.3, "ay": .4}), ("medicine_ball", 3.9, "M", {"z": -2.4, "d": .9}),
     ("instrument_board", 10.4, "M", {"z": -2.6, "ay": 1.0, "d": 1.5}), ("helm_controls", 10.4, "M", {"z": -1.5, "ay": .7, "d": 1.6}), ("pilot_chair", 10.4, "M", {"z": -.1, "yaw": 180, "ay": .6, "d": 1.7, "from": -62}), ("binnacle", 12.3, "M", {"z": -1.2, "ay": 1.0, "d": 1.0}), ("watch_table", 11.25, "M", {"z": .1, "ay": .55, "d": .9, "from": 20}), ("voice_pipe", 8.6, "M", {"z": -1.3, "ay": 1.2, "d": .9}), ("chart_desk", 9.3, "S", {"ay": .75, "d": 1.3}), ("barograph", 12.2, "S", {"y": .78, "ay": .15, "d": .8})]
ext, sub, body = [], [], []
e = lambda t, p, i: ext.append(f'[ext_resource type="{t}" path="{p}" id="{i}"]')
for i, p in (("place", "core/place.gd"), ("room", "core/kit/room.gd"), ("marker", "core/kit/markers.gd")): e("Script", f"res://{p}", i)
e("Environment", PAL + "/look_interior.tres", "look"); e("PackedScene", "res://places/armillary/parts/lamps/pendant_green.tscn", "lamp")
for i, p in (("cork", "cork"), ("cream", "steel_cream"), ("green", "steel_greygreen"), ("oak", "oak_joinery_h"), ("floor", "oak_boards_x")): e("Material", f"{PAL}/{p}.tres", i)
body.append('[node name="ArmPropsStores" type="Node3D"]\nscript = ExtResource("place")\ntitle = "Armillary props: Stores, exercise room, Helm"\n\n[node name="WorldEnvironment" type="WorldEnvironment" parent="."]\nenvironment = ExtResource("look")\n')
mk = lambda n, k, p, a, fov=60: body.append(f'[node name="{n}" type="Marker3D" parent="."]\nposition = {v3(p)}\nscript = ExtResource("marker")\nkind = "{k}"\nfov = {fov}.0\n' + (f"aim = true\naim_at = {v3(a)}\n" if a else ""))
mk("Spawn", "spawn", (-14, 0, 0), (0, 1.2, 0)); body.append(f'[node name="Hall" type="Node3D" parent="."]\nscript = ExtResource("room")\nsize = Vector3({L}, 3.0, {Dp})\nfloor_material = ExtResource("floor")\nwall_material = ExtResource("cream")\nceiling_material = ExtResource("cream")\ntrim_material = ExtResource("oak")\n')
for i, x in enumerate((-.25, 6.9)):
    for s in (-1, 1): body.append(f'[node name="Fin{i}{"N" if s < 0 else "S"}" type="CSGBox3D" parent="."]\nposition = Vector3({x}, 1.5, {s * (Dp / 2 - .8)})\nsize = Vector3(0.1, 3.0, 1.6)\nuse_collision = true\nmaterial = ExtResource("green")\n')
for i, x in enumerate(range(-13, 15, 3)):
    for s in (-1, 1): body.append(f'[node name="Lamp{i}{"N" if s < 0 else "S"}" parent="." instance=ExtResource("lamp")]\nposition = Vector3({x + .25}, 3.0, {s * 1.75})\nenergy = {2.2 if x > 7 else 5.0}\nlight_range = 6.0\ndrop = 0.62\n')
for i in range(3): body.append(f'[node name="Probe{i}" type="ReflectionProbe" parent="."]\nposition = Vector3({(-7.6, 3.3, 11)[i]}, 1.5, 0)\nsize = Vector3({(14.8, 7.1, 8.1)[i]}, 3.1, {Dp + .2})\nbox_projection = true\ninterior = true\nambient_mode = 0\n')
body.append('[node name="Stand" type="CSGBox3D" parent="."]\nposition = Vector3(12.2, 0.39, 3.15)\nsize = Vector3(0.6, 0.78, 0.5)\nuse_collision = true\nmaterial = ExtResource("oak")\n')
for n, x, side, o in P:
    w, h, d = S[n]; z = o.get("z", N + d / 2 + .03 if side == "N" else So - d / 2 - .03); yaw = o.get("yaw", 180 if side == "S" else 0)
    if n in ("wall_bars", "cable_rack", "tally_board", "shirt_and_tie"): z = {"wall_bars": N + .09, "cable_rack": N + .11, "tally_board": N + .03, "shirt_and_tie": So - .02}[n]
    e("PackedScene", f"{RES}/{n}.tscn", n); nm = "".join(q.capitalize() for q in n.split("_")); body.append(f'[node name="{nm}" parent="." instance=ExtResource("{n}")]\nposition = {v3((x, o.get("y", 0), z))}\nrotation_degrees = {v3((0, yaw, 0))}\n')
    if o.get("shot", 1):
        D = o.get("d", max(1.25, w * .95)) + d / 2 * (side != "M"); a = math.radians((0 if yaw in (0, 205) else yaw) + o.get("from", 12)) if n != "rowing_machine" else math.radians(140); ay = o.get("ay", h / 2) + o.get("y", 0); mk(nm.replace("And", "") + "Shot", "shot", (x + D * math.sin(a), max(ay + .15, 1.5), z + D * math.cos(a)), (x, ay, z), 52)
for n, p, a, f in (("LedgerRead", (-12.3, 1.62, 2.55), (-12.3, 1.02, 3.12), 50), ("LogRead", (9.55, 1.55, 2.5), (9.62, .8, 2.95), 50), ("ChartRead", (9.1, 1.5, 2.4), (9.05, .8, 3.0), 50), ("TinsRead", (-10.9, 1.5, -2.0), (-10.9, 1.35, -3.3), 45), ("GaugeRead", (10.4, 1.3, -1.75), (10.4, 1.05, -2.6), 55), ("RosterRead", (-13.6, 1.35, 2.3), (-13.9, .85, 3.0), 55), ("SundriesRead", (-9.1, 1.5, 2.1), (-9.0, .75, 3.1), 50), ("BlanketShot", (11.6, 1.35, -1.2), (10.6, .65, -.1), 45)): mk(n, "shot", p, a, f)
for n, p, a in (("WideStoresN", (-3.2, 1.62, 2.2), (-9.5, .9, -3)), ("WideStoresS", (-3.2, 1.62, -2.0), (-9.5, .8, 3)), ("WideGymN", (6.2, 1.62, 1.6), (2, 1.1, -3)), ("WideGymS", (6.2, 1.62, -2.2), (2.2, .8, 3)), ("WideHelm", (11.9, 1.7, 2.0), (10.1, .8, -2.2)), ("WideHelmB", (13.8, 1.62, -2.6), (9.4, .6, 2))): mk(n, "shot", p, a, 62)
for i, x in enumerate((-13, -7, 0, 6, 9, 13.5)): mk(f"Wp{i}", "waypoint", (x, 0, .45 if x < 9 else .9 if x < 10 else 1.2), None)
open(HERE + "/../../../../arm-props-stores/place.tscn", "w").write("[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n" + "\n".join(sub) + "\n" + "\n".join(body))
