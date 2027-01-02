"""Writes places/arm-props-personal/place.tscn: every ensemble set out as found. python3 gen/bench.py"""
A = "res://places/armillary/"; P = A+"props/personal/"; L = "res://assets/library/models/"; ids = {}; N = []
def r(t, path):
    if path not in ids: ids[path] = (t, f"e{len(ids)}")
    return f'ExtResource("{ids[path][1]}")'
v = lambda t: "Vector3(%s)" % ", ".join("%g" % x for x in t)
def node(name, typ=None, parent=".", **k):
    inst = k.pop("inst", None); h = f'[node name="{name}"'+(f' type="{typ}"' if typ else "")+(f' parent="{parent}"' if parent else "")+(f' instance={r("PackedScene", inst)}' if inst else "")+"]"; N.append(h+"\n"+"\n".join(f"{a} = {b}" for a, b in k.items())+"\n")
def put(n, pos, ry=0, name=None): node(name or "".join(w.title() for w in n.split("_")), inst=P+n+".tscn", position=v(pos), rotation_degrees=v((0, ry, 0)))
def lib(n, pos, ry=0, name=None): node(name or n, inst=f"{L}{n}/{n}.gltf", position=v(pos), rotation_degrees=v((0, ry, 0)))
mat = lambda n: r("Material", A+f"materials/{n}.tres")
def csg(name, c, s, m): node(name, "CSGBox3D", position=v(c), size=v(s), material=mat(m), use_collision="true")
def table(name, x, z, w, d, h=.74):
    csg(name+"Top", (x, h-.02, z), (w, .04, d), "oak_joinery_h")
    for i, (a, b) in enumerate(((-1, -1), (1, -1), (-1, 1), (1, 1))): csg(f"{name}Leg{i}", (x+a*(w/2-.05), (h-.04)/2, z+b*(d/2-.05)), (.06, h-.04, .06), "oak_joinery_v")
def shot(name, pos, at, fov=None): node(name, "Marker3D", script=r("Script", "res://core/kit/markers.gd"), position=v(pos), kind='"shot"', aim="true", aim_at=v(at), **({"fov": fov} if fov else {}))
node("ArmPropsPersonal", "Node3D", None, script=r("Script", "res://core/place.gd"), title='"Armillary: personal things"', vfog_grid="Vector2i(64, 64)")
node("WorldEnvironment", "WorldEnvironment", environment=r("Environment", A+"materials/look_interior.tres"))
mk = r("Script", "res://core/kit/markers.gd"); node("Spawn", "Marker3D", script=mk, position=v((0, 0, 1.6)), kind='"spawn"')
X, Z, H = 13, 7, 2.75
node("Room", "Node3D", script=r("Script", "res://core/kit/room.gd"), size=v((X, H, Z)), thickness=.15, footstep='"wood"', floor_material=mat("cork"), wall_material=mat("steel_cream"), ceiling_material=mat("steel_cream"), trim_material=mat("steel_rib"), openings='[{"wall": "n", "at": -2.6, "w": 1.5, "h": 1.15, "sill": 0.98, "frame": true}]')
csg("Night", (-2.6, 1.5, -4.6), (5, 4, .05), "wool_navy")
for i, (x, z) in enumerate([(x, z) for x in (-5, -1.8, 1.6, 4.9) for z in (-1.7, 1.7)]): node(f"Lamp{i}", inst=A+"parts/lamps/pendant_green.tscn", position=v((x, H, z)))
for i, x in enumerate((-3.2, 3.2)): node(f"Probe{i}", "ReflectionProbe", position=v((x, 1.5, 0)), size=v((6.6, 3, 7.2)), box_projection="true", interior="true", ambient_mode=0, intensity=.9)
csg("SillBoard", (-2.6, .965, -3.38), (1.7, .03, .24), "oak_joinery_h")
put("rug", (-4.9, .0, .1), 90); put("chess_table", (-5, 0, .1), 90)
put("lemon_tree", (-5.4, 0, -2.75)); put("telescope", (-2.9, 0, -2.45), 12); put("binoculars_sill", (-2.3, .98, -3.38)); put("postcard", (-1.62, 1.55, -3.5))
put("gramophone", (-.35, 0, -3.15)); put("photo_summit", (-.35, 1.72, -3.5)); put("music_corner", (1.9, 0, -2.9)); put("jigsaw_table", (.9, 0, .1))
put("clocks", (4.3, 2.0, -3.5)); put("calendar", (3.2, 1.55, -3.5)); table("Desk", 4.3, -3.08, 1.5, .7); put("letter_rack", (4.75, .74, -3.3)); put("find_darning", (4.05, .74, -2.98))
put("oilskin_door", (6.5, 0, -1.6), -90); put("find_tilt_bob", (6.15, .74, .3), -90); table("Side", 6.15, .3, .6, .7)
put("wash_stand", (-5.9, 0, 3.15), 180); put("shirt_rail", (-4.3, 0, 3.15), 180); put("ironing_board", (-2.6, 0, 2.6), 168); put("tie_chair", (-1.2, 0, 2.9), 198); put("shoes_newspaper", (-.45, 0, 2.75), 172)
table("Finds", 3.6, 1.6, 2.6, .72); put("find_mountain_bottle", (2.55, .74, 1.55)); put("find_stones", (3.0, .74, 1.72), 4); put("find_pencils", (3.5, .74, 1.58), -3); put("find_coffee_rings", (4.05, .74, 1.66), 5); csg("Shelf", (3.6, 1.19, 3.35), (1.3, .03, .32), "oak_joinery_h"); put("find_darts", (3.6, 1.205, 3.35), 180)
S = [("Chess", (-3.7, 1.62, 1.6), (-5.05, .65, 0)), ("ChessClose", (-4.35, 1.22, .1), (-5.05, .74, .1)), ("Lemon", (-4.2, 1.62, -.9), (-5.45, .95, -2.8)), ("LemonClose", (-5.1, 1.45, -1.95), (-5.6, 1.1, -2.8)),
 ("Window", (-1.6, 1.62, -.4), (-2.9, 1.1, -3)), ("SillClose", (-2.0, 1.5, -2.75), (-2.2, 1.0, -3.4)), ("Music", (.9, 1.62, -.75), (.7, .75, -3.2)), ("GramClose", (-.1, 1.4, -2.3), (-.35, .8, -3.15)), ("ViolinClose", (2.1, 1.25, -2.15), (2.15, .5, -2.95)), ("ScoreClose", (1.4, 1.5, -2.35), (1.4, 1.15, -2.95)),
 ("Jigsaw", (1.9, 1.62, 1.3), (.9, .7, 0)), ("JigClose", (1.05, 1.3, .55), (.95, .7, .0)), ("Time", (4.0, 1.62, -1.2), (3.95, 1.4, -3.5)), ("LettersClose", (4.45, 1.35, -2.55), (4.5, .8, -3.3)), ("CalendarClose", (3.2, 1.6, -2.85), (3.2, 1.55, -3.5)), ("DarningClose", (4.05, 1.1, -2.65), (4.05, .76, -3)),
 ("Door", (4.6, 1.62, -.5), (6.4, .9, -1.6)), ("Shirts", (-3.6, 1.62, .9), (-3.9, .95, 3.2)), ("Wash", (-5.3, 1.6, 1.9), (-5.9, .95, 3.2)), ("Iron", (-1.9, 1.5, 1.4), (-2.6, .85, 2.7)), ("TieShoes", (-1.0, 1.5, 1.4), (-.85, .3, 2.9)),
 ("Finds", (3.6, 1.62, 2.9), (3.55, .74, 1.5)), ("FindsL", (2.75, 1.12, 2.05), (2.72, .78, 1.6)), ("FindsR", (3.8, 1.18, 2.05), (3.8, .74, 1.6)), ("Darts", (3.6, 1.62, 2.6), (3.6, 1.2, 3.35)), ("Tilt", (5.45, 1.35, .3), (6.15, .9, .3)), ("RoomW", (5.9, 1.62, 2.9), (-3, .7, -1))]
for s in S: shot('V_'+s[0], *s[1:])
open("/home/crw/Programming/Wander/places/arm-props-personal/place.tscn", "w").write("[gd_scene format=3]\n\n"+"\n".join(f'[ext_resource type="{t}" path="{p}" id="{i}"]' for p, (t, i) in ids.items())+"\n\n"+"\n".join(N))
