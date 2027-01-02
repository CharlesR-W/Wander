#!/usr/bin/env python3
"""Lays out places/armillary/rooms/deck.tscn (furnishing of the Deck ring) and this bench. Run from the repo root:
python3 places/arm-room-deck/layout.py. b = bearing, degrees clockwise from north (-Z); r = metres from the centre.
It also prints any piece that stands in the walking line, runs into another or goes through a wall (bounds.py)."""
import math, re, sys, os
sys.path.insert(0, os.path.dirname(__file__))
import bounds
ARM = "res://places/armillary/"; PR = ARM + "props/"

def P(b, r, y=0.0):
    a = math.radians(b); return (r * math.sin(a), y, -r * math.cos(a))
def num(x):
    s = f"{x:.4f}".rstrip("0").rstrip("."); return "0" if s in ("-0", "") else s
def V(p): return "Vector3(%s)" % ", ".join(num(x) for x in p)
def gd(v):
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return num(v)
    if isinstance(v, tuple): return V(v)
    if v.startswith(("ExtR", "SubR", "Color", "&", "NodePath", "Vector")): return v
    return '"%s"' % v.replace('"', '\\"')

class Scene:
    def __init__(s, name, note, script=None, **kw):
        s.ext = {}; s.sub = []; s.body = []; s.edit = []; s.note = note
        out = [f'[node name="{name}" type="Node3D"]']
        if script: out.append("script = " + s.res(script, "Script"))
        s.body.append("\n".join(out + [f"{k} = {gd(v)}" for k, v in kw.items()]))
    def res(s, path, kind):
        if path not in s.ext: s.ext[path] = (kind, f"e{len(s.ext) + 1}")
        return f'ExtResource("{s.ext[path][1]}")'
    def node(s, name, parent=".", type=None, scene=None, script=None, groups=None, pos=None, yaw=None, rot=None, **kw):
        h = f'[node name="{name}"' + (f' type="{type}"' if type else "") + f' parent="{parent}"'
        if groups: h += f' groups=["{groups}"]'
        if scene: h += " instance=" + s.res(scene, "PackedScene")
        out = [h + "]"]
        if pos: out.append("position = " + V(pos))
        if yaw is not None: rot = (0, (yaw + 180) % 360 - 180, 0)
        if rot: out.append("rotation_degrees = " + V(rot))
        if script: out.append("script = " + s.res(script, "Script"))
        s.body.append("\n".join(out + [f"{k} = {gd(v)}" for k, v in kw.items()]))
    def over(s, name, parent, **kw):      # override inside an instance; pair with editable()
        s.body.append(f'[node name="{name}" parent="{parent}"]\n' + "\n".join(f"{k} = {gd(v)}" for k, v in kw.items()))
    def editable(s, path): s.edit.append(f'[editable path="{path}"]')
    def write(s, path):
        e = "\n".join(f'[ext_resource type="{k}" path="{p}" id="{i}"]' for p, (k, i) in s.ext.items())
        open(path, "w").write(f"[gd_scene format=3]\n\n; {s.note}\n{e}\n\n" + "".join(x + "\n\n" for x in s.sub) + "\n\n".join(s.body + s.edit) + "\n")

s = Scene("DeckRoom", "Furnishing of the Deck: instance at the origin beside parts/centre/deck.tscn. Written by places/arm-room-deck/layout.py; do not edit by hand.")

# ---- placing. A piece's own +X runs toward higher bearings when it faces IN, toward lower ones when it faces OUT.
IN, OUT = "in", "out"                      # which way the front looks: toward the Sun, toward the storm
NEG = ("rest/", "sun/")                    # these sets have their front on -Z
placed = []
def yaw(b, face, turn=0.0): return (-b if face == IN else 180 - b) + turn
def put(name, room, prop, b, r, face=IN, turn=0.0, y=0.0, check=True, **kw):
    yw = yaw(b, face, turn) + (180 if prop.startswith(NEG) else 0)
    s.node(name, room, scene=(ARM if prop.startswith("rooms/") else PR) + prop + ".tscn", pos=P(b, r, y), yaw=yw, **kw)
    if check: placed.append((f"{room}/{name}", prop, P(b, r, y), yw))
def near(b, r, along, outward):            # point offset from (b, r): metres toward higher bearing, metres outward
    a = math.atan2(along, r + outward); return b + math.degrees(a), math.hypot(along, r + outward)
WALL = 35.53; RAIL = 40.38                 # backs go here

ROOMS = ["Library", "Desk", "North", "West", "Kitchen", "Coffee", "Lamps"]
for n in ROOMS: s.node(n, type="Node3D")
LAMP = ARM + "parts/lamps/pendant_green.tscn"
def spot(name, b, r, y, aim_b, aim_r, aim_y, energy, angle=30, rng=5.0, shadow=False):
    p = P(b, r, y); q = P(aim_b, aim_r, aim_y); d = [q[i] - p[i] for i in range(3)]
    yw = math.degrees(math.atan2(-d[0], -d[2])); pit = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
    s.node(name, "Lamps", type="SpotLight3D", pos=p, rot=(pit, yw, 0), light_color="Color(1, 0.86, 0.7, 1)", light_energy=energy,
           spot_range=rng, spot_angle=angle, spot_attenuation=.9, shadow_enabled=shadow)

# A ring bookcase with its own labels and gaps, so that no two are the same.
def case(name, b, labels, gaps=(), swap=False):
    put(name, "Library", "furniture/bookcase_ring_inner", b, WALL, OUT)
    p = f"Library/{name}"; s.editable(p)
    for w, t in zip(("Writing", "Writing2", "Writing3"), labels): s.over(w, p + "/Set", text=t)
    for g in gaps: s.over(g, p + "/Set", visible=False)
    if swap:
        s.over("Books", p + "/Set", position=(.87, 1.48, .135)); s.over("Books4", p + "/Set", position=(-1.02, .74, .135)); s.over("Books5", p + "/Set", position=(-.55, 1.85, .135))
def post(b): put(f"Post{str(b).replace('.', '_')}", "Library", "furniture/bookcase_ring_post", b, 35.56, OUT, check=False)
def pile(name, room, b, r, n, turn=0, y=0.0):
    for i in range(n): put(f"{name}{i}", room, "charting/books/journals_tied", b, r, IN, turn + (17, -12, 31, 5)[i], y + .132 * i, check=(i == 0))
def frames(room, tag, b, items, lamps=True, gap=1.08, h=0.0):
    for i, f in enumerate(items):
        bb, rr = near(b, WALL, (i - (len(items) - 1) / 2) * gap, 0)
        s.node(f"{tag}{i + 1}", room, scene=f"{PR}charting/sheets/framed_{f}.tscn", pos=P(b, WALL, h) if len(items) == 1 else tuple(P(b, WALL, h)[k] + ((i - (len(items) - 1) / 2) * gap) * (math.cos(math.radians(b)), 0, math.sin(math.radians(b)))[k] for k in range(3)), yaw=180 - b)
        if lamps:
            q = s.body[-1]; pos = re.search(r"position = Vector3\((.*?)\)", q)[1].split(","); pos = (float(pos[0]), 2.04 + h, float(pos[2]))
            s.node(f"{tag}Lamp{i + 1}", room, scene=PR + "furniture/lamp_picture.tscn", pos=pos, yaw=180 - b, energy=1.5)

# ================================================= LIBRARY, 167.5 down to 102.5 (walked from the gangway at 150)
put("Violin", "Library", "personal/music_corner", 161, 39.55, IN, -14)
frames("Library", "Pair", 165, ["01_seen", "02_felt"])
case("CaseA", 160, ("ROUTES", "RUIN", "RAILWAYS"), ("Journals2",), True)
put("Bench", "Library", "furniture/bench_plain", 155, 35.82, OUT)
case("CaseB", 145, ("FIELD", "FORCE", "FLOUR"))
case("CaseC", 140, ("ICE", "ICE", "ICE, OTHER"), ("Books3", "Journals"), True)
case("CaseD", 135, ("MAGNETS", "MOUNTAINS", "MANNERS"), ("Books5",))
post(142.5); post(137.5)
put("Ladder", "Library", "charting/library_ladder", 138.7, 35.78, OUT, 4, check=False)
frames("Library", "Wall", 130, ["07_wall", "08_valley"])
case("CaseE", 125, ("NOVELS", "NOVELS", "NOVELS, READ"), ("Journals", "Journals2"), True)
case("CaseF", 120, ("TIDES", "TIME", "TRIGONOMETRY"), ("Books2",))
post(122.5)
frames("Library", "Over", 115, ["03_difference", "06_needle"], False)
case("CaseG", 110, ("SNOW", "SILENCE", "SPECTRA"), ("Books4",), True)
put("Index", "Library", "charting/card_index", 105, 35.78, OUT)
# where one reads: wing chair, one lamp, a pile that has outgrown the table
put("WingRug", "Library", "personal/rug", 143.5, 39.05, IN, 78, check=False)
put("Wing", "Library", "furniture/armchair_wing", 144.3, 39.55, IN, -38)
put("WingStool", "Library", "furniture/footstool", 143.0, 38.95, IN, -50)
put("WingLamp", "Library", "furniture/lamp_tripod", 145.95, 39.65, IN, -60, energy=2.6)
put("WingBooks", "Library", "furniture/bookcase_revolving", 142.7, 39.7, IN, 20)
pile("WingPile", "Library", 145.1, 38.85, 3)
# where one looks things up
put("LongTable", "Library", "furniture/table_reading_long", 134.3, 38.9, IN, 90)     # end-on to the glass, so the way bends round it
put("LongChair", "Library", "furniture/armchair_campaign", 135.8, 39.2, IN, -78, check=False)
# chess by radiogram: the player faces the storm, and so does the empty side
put("ChessRug", "Library", "rooms/rug_indigo", 126, 39.25, IN, 90, check=False)
put("Chess", "Library", "personal/chess_table", 126, 39.55, IN)
put("ChessLamp", "Library", "fittings/standard_lamp", 127.35, 39.85, IN)
put("Atlas", "Library", "charting/atlas_stand", 119.5, 39.5, IN, 12)
put("LowA", "Library", "furniture/bookcase_ring_outer", 120, RAIL, IN)
put("LowB", "Library", "furniture/bookcase_ring_outer", 115, RAIL, IN)
# the sofa, which is slept on
put("Sofa", "Library", "furniture/sofa", 115, 36.05, OUT)
put("SofaTable", "Library", "furniture/side_table", 112.9, 36.0, OUT)
put("SofaLamp", "Library", "furniture/lamp_standard", 117.1, 35.95, OUT, energy=2.6)
pile("SofaPile", "Library", 113.0, 36.55, 2, 40)
put("Drum", "Library", "furniture/table_reading_drum", 107.5, 39.25, IN, 10)

# ================================================= MAIN DESK, 102.5 down to 42.5
put("Filings", "Desk", "instruments/filings_frames", 100, WALL, OUT, check=False)
put("FilingsLamp", "Desk", "furniture/lamp_picture", 100, WALL, OUT, y=1.98, check=False, energy=1.6)
put("LowC", "Desk", "furniture/bookcase_ring_outer", 95, RAIL, IN)
put("LowD", "Desk", "furniture/bookcase_ring_outer", 90, RAIL, IN)
put("Mill", "Desk", "rest/item_hand_mill", 91.2, 40.2, IN, 20, .6, check=False)
put("Moka", "Desk", "rest/item_moka", 90.7, 40.2, IN, 60, .6, check=False)
put("Cup", "Desk", "rest/item_cup", 90.35, 40.15, IN, 60, .6, check=False)
put("Rolls", "Desk", "charting/chart_rack", 86.5, 35.8, OUT)
put("MainDesk", "Desk", "furniture/desk_main_dressed", 77, 39.2, IN)
put("DeskChair", "Desk", "furniture/desk_chair", 76.85, 38.5, OUT, 16, check=False)
put("MapChest", "Desk", "charting/map_chest", 75, 36.05, OUT)
put("ChestLamp", "Desk", "furniture/lamp_picture", 75, WALL, OUT, y=2.05, check=False, energy=1.6)
put("Rejected", "Desk", "charting/rejected_maps_wall", 75, WALL, OUT, check=False)
put("Clocks", "Desk", "personal/clocks", 80, WALL, OUT, y=1.9, check=False)
put("Steps", "Desk", "charting/library_steps", 72.9, 35.95, OUT, 10)
def big(name, room, prop, b, r, turn, k):      # a rug, scaled flat
    put(name, room, prop, b, r, IN, turn, check=False, scale=(k, 1, k))
big("DeskRug", "Desk", "fittings/car_rug", 76.9, 38.35, 0, 1.75)
big("LookRug", "Desk", "fittings/car_rug", 52.7, 38.7, 0, 1.7)
put("ModelStand", "Desk", "sun/model_pedestal", 55.2, 39.2, IN)
put("Model", "Desk", "sun/ship_model", 55.2, 39.2, IN, 20, .928, check=False)
put("LowE", "Desk", "furniture/bookcase_ring_outer", 65, RAIL, IN)
put("Stereo", "Desk", "charting/stereo_stand", 50.4, 39.1, IN, -20)
put("LookBench", "Desk", "furniture/bench_plain", 52.8, 39.75, IN)

# ================================================= NORTH, 42.5 down to -22.5: nearly nothing
put("SeatA", "North", "furniture/window_seat", 25, 39.98, IN)
put("Globe", "North", "charting/slate_globe", -7.5, 39.1, IN, 15)

# ================================================= WEST, 337.5 down to 302.5: where the occupant sleeps
put("Bed", "West", "furniture/bed_deck_settle", 322.5, 39.5, IN)
put("BedRug", "West", "fittings/car_rug", 322.3, 38.65, IN, check=False)
put("Screen", "West", "furniture/folding_screen", 326.9, 39.25, IN, 68)
put("TieChair", "West", "personal/tie_chair", 319.2, 39.7, IN, 25)
put("BedPile", "West", "charting/books/journals_tied", 323.9, 38.75, IN, 20, check=False)

# ================================================= KITCHEN, 302.5 down to 222.5
put("WashLine", "Kitchen", "rest/rest_washing_line", 272.5, 39.0, IN)
put("SinkLamp", "Kitchen", "furniture/lamp_blackboard", 245, WALL, OUT, y=2.24, check=False, energy=3)
put("DresserLamp", "Kitchen", "furniture/lamp_picture", 250, 35.95, OUT, y=2.1, check=False, energy=1.6)
big("RangeRug", "Kitchen", "fittings/car_rug", 242.2, 36.95, 0, 1.25)
big("SettleRug", "Kitchen", "rooms/rug_moss", 291.6, 38.75, 90, 1.3)
put("Trolley", "Kitchen", "furniture/supper_trolley", 293.4, 38.6, IN, 50)
put("Calendar", "Kitchen", "personal/calendar", 225, WALL, OUT, y=1.5, check=False)
put("Range", "Kitchen", "rest/kitchen_range", 240.2, 35.9, OUT)
put("Pans", "Kitchen", "rest/kitchen_pans", 238.2, 35.6, OUT, check=False)
s.sub.append('[sub_resource type="CylinderMesh" id="collar"]\ntop_radius = 0.13\nbottom_radius = 0.15\nheight = 0.05\nradial_segments = 24')
s.node("FlueCollar", "Kitchen", type="MeshInstance3D", pos=(-30.85, 2.6, 18.08), rot=(-24, 180 - 239.6, 0), mesh='SubResource("collar")', material_override=s.res(PR + "rest/materials/iron.tres", "Material"))
put("Sacks", "Kitchen", "stores/sacks", 266.5, 35.9, OUT)
put("Crate", "Kitchen", "stores/crate_medium", 268.9, 35.85, OUT, 9)
put("HallBench", "Kitchen", "fittings/landing_bench", 280, 35.56, OUT)
put("Sink", "Kitchen", "rest/kitchen_sink", 246.15, 35.85, OUT)
put("Worktop", "Kitchen", "rest/kitchen_worktop", 243.75, 35.85, OUT)
put("Shelves", "Kitchen", "rest/kitchen_shelves", 243.75, 35.63, OUT, check=False)
put("Dresser", "Kitchen", "furniture/kitchen_dresser", 250, WALL, OUT)
put("Table", "Kitchen", "rest/kitchen_table", 250, 39.3, IN, 90)
put("Drip", "Kitchen", "furniture/coffee_drip", 260, 35.8, OUT)
put("Settle", "Kitchen", "furniture/settle", 292, 39.75, IN)
put("SettleTable", "Kitchen", "furniture/side_table", 290.3, 39.7, IN)

# ================================================= COFFEE, 222.5 down to 167.5
put("Urn", "Coffee", "rest/coffee_urn", 175, 35.82, OUT)
put("Gramophone", "Coffee", "personal/gramophone", 178.5, 39.6, IN, 10)
put("GramChair", "Coffee", "furniture/armchair_campaign", 181.0, 39.2, IN, -62)
put("GramStool", "Coffee", "furniture/footstool", 179.9, 38.6, IN, -70)
put("GramTable", "Coffee", "furniture/side_table", 182.0, 39.6, IN)
big("GramRug", "Coffee", "rooms/rug_indigo", 180.2, 38.85, 90, 1.35)
big("JigRug", "Coffee", "fittings/car_rug", 212.5, 38.9, 0, 1.6)
big("SofaRug", "Library", "rooms/rug_moss", 115, 37.0, 90, 1.3)
put("Lemon", "Coffee", "personal/lemon_tree", 209.3, 39.4, IN)
put("House", "Coffee", "charting/board_house", 205, WALL, OUT, check=False)
put("HouseLamp", "Coffee", "fittings/board_lamp", 205, WALL, OUT, y=2.2, check=False)
put("Jigsaw", "Coffee", "personal/jigsaw_table", 212.5, 39.35, IN)
put("JigChair", "Coffee", "personal/tie_chair", 212.2, 38.62, OUT, -12, check=False)
put("Cake", "Coffee", "rest/rest_birthday", 214.6, 39.5, IN)
frames("Coffee", "Wall", 212.5 - 2.5, ["09_horizon"])

# ================================================= lamps
def pend(name, b, r, h, energy, shadows=True, rng=5.0, y=2.86):
    s.node(name, "Lamps", scene=LAMP, pos=P(b, r, y), yaw=-b, drop=y - h, energy=energy, light_range=rng, shadows=shadows, spill=.05)
pend("Chess", 126, 38.95, 2.25, 3.6)
pend("Wing", 143.7, 38.7, 2.25, 3.2)
pend("Atlas", 119.3, 39.0, 2.25, 2.6, False)
pend("Model", 55.0, 38.8, 2.1, 4.5)
pend("Stereo", 50.4, 38.8, 2.2, 2.6, False)
pend("Globe", -7.0, 38.4, 2.3, 6.5)
pend("Settle", 291.6, 39.0, 2.25, 3.4)
pend("KitchenTable", 250.3, 39.1, 2.1, 4.2)
pend("Violin", 160.6, 38.9, 2.25, 3.2)
pend("Drum", 107.7, 38.8, 2.25, 2.8, False)
pend("Shirts", 272.0, 38.2, 2.4, 3.4, False)
for n, b in (("A", 160), ("C", 140), ("D", 135), ("F", 120)):      # brass lamps on the cornices of four bookcases
    s.node("Cornice" + n, "Lamps", scene=PR + "furniture/lamp_picture.tscn", pos=P(b, 35.95, 2.24), yaw=180 - b, energy=1.5)

pend("Jigsaw", 212.8, 39.0, 2.15, 3.8)
pend("Gramophone", 179.6, 38.9, 2.2, 3.6)
# lamps that come with a piece, turned up to carry their own corner
def lit(path, **nodes):
    top = path.split("/"); 
    s.editable(path)
    for n, e in nodes.items(): s.over(n.split("__")[-1], path + "/Set" + "".join("/" + q for q in n.split("__")[:-1]), **e)
lit("Library/LongTable", Lamp=dict(energy=2.6), Lamp2=dict(energy=2.6))
lit("Desk/MainDesk", Lamp=dict(energy=2.2))
lit("West/Bed", LampBeam=dict(light_energy=6, spot_range=3.4, spot_angle=62), Glow=dict(light_energy=.7, omni_range=2.6))
s.editable("Coffee/Lemon"); s.over("GrowSpill", "Coffee/Lemon", light_energy=.9)
spot("SofaWall", 115, 37.6, 2.75, 115, 35.5, 1.4, 1.2, 38)
s.write("places/armillary/rooms/deck.tscn")

# ================================================= shell lamps (also needed in the assembled place)
SHELL = {  # energy of each shell pendant, by bearing: lit beside a stop, switched off (0) between
    "Library": {110: .8, 120: 0, 130: 2.0, 140: 3.0, 150: 1.3, 160: 1.2},
    "Desk": {50: 0, 60: 0, 70: 0, 80: 2.6, 90: 0, 100: .8},
    "Kitchen": {230: .5, 240: 3.4, 250: 2.4, 260: 2.6, 270: 0, 280: 0, 290: 0, 300: 0},
    "Coffee": {175: 4.4, 185: 0, 195: .5, 205: 0, 215: 0},
}
AMBIENT = .05        # every Indoors box of the shell (.065 to .08 as built)
INDOORS = {'Library': 3, 'Desk': 3, 'North': 3, 'West': 2, 'Kitchen': 4, 'Coffee': 3}
def shell_over(sc, path):
    for room, d in SHELL.items():
        for i, (b, e) in enumerate(sorted(d.items())): sc.over(f"Pendant{i}", f"{path}/{room}", **(dict(energy=e, spill=.03) if e else dict(on=False)))
        sc.over("EndLamp", f"{path}/{room}", energy=.25)
    for room, n in INDOORS.items():
        for i in range(n): sc.over(f"Indoors{i}", f"{path}/{room}", base_ambient_energy=AMBIENT)

# ================================================= bench
MK = "res://core/kit/markers.gd"
b = Scene("ArmRoomDeck", "Bench for rooms/deck.tscn. Written by layout.py.", script="res://core/place.gd", title="Deck bench", **{"metadata/nav_partition": 2})
b.node("Storm", scene=ARM + "parts/storm/storm.tscn", groups="nav_skip", ship_every="Vector2(0, 0)", cloud_steps=40, speed=80)
b.node("Exterior", scene=ARM + "parts/exterior/exterior.tscn", groups="nav_skip", calm_brightness=1.1)
b.over("Sun", "Exterior", visible=False); b.over("Deck", "Exterior", visible=False)
b.node("SunHall", scene=ARM + "parts/centre/sun_hall.tscn")
b.over("Corona", "SunHall/Lamps", light_energy=2.3)
for i in range(6): b.over(f"CoronaGlobe{i}", "SunHall/Lamps", light_energy=.6)
for i in range(8): b.over(f"Under{i}", "SunHall/Lamps", energy=1.5, **({} if i % 2 else {"shadows": False}))
b.node("SunHallRoom", scene=ARM + "rooms/sun_hall.tscn")
b.node("Deck", scene=ARM + "parts/centre/deck.tscn")
shell_over(b, "Deck")
b.node("DeckRoom", scene=ARM + "rooms/deck.tscn")
EYE = 1.62
b.node("Spawn", type="Marker3D", script=MK, pos=P(150, 37.6), kind="spawn", aim=True, aim_at=P(140, 38.6, 1.4))
def shot(n, p, q): b.node("Shot" + n, type="Marker3D", script=MK, pos=p, kind="shot", aim=True, aim_at=q)
SHOTS = [
    ("LongLibrary", (151, 37.9, EYE), (131, 37.9, 1.25)), ("Violin", (156.5, 37.6, EYE), (161.5, 39.5, .8)), ("Wing", (140.2, 37.6, EYE), (144.4, 39.4, .75)),
    ("Cases", (143.5, 38.4, EYE), (137, 35.7, 1.25)), ("LongTable", (138.6, 37.3, EYE), (134.3, 39.1, .75)), ("Chess", (128.6, 37.7, EYE), (125.6, 39.5, .8)),
    ("ChessClose", (126.3, 38.75, 1.45), (126, 39.6, .74)), ("Sofa", (118.6, 38.6, EYE), (114.6, 36.0, .8)), ("Atlas", (122.5, 38.0, EYE), (118.5, 39.8, .8)),
    ("Drum", (111.2, 37.7, EYE), (106.5, 38.9, .7)), ("Filings", (97.6, 37.6, EYE), (100.5, 35.5, 1.4)),
    ("LongDesk", (92, 37.3, EYE), (72, 37.9, 1.15)), ("Desk", (80.2, 37.0, EYE), (76.6, 39.4, .8)), ("DeskSat", (76.9, 38.35, 1.3), (77.2, 39.9, .8)), ("Board", (77.5, 38.0, EYE), (76, 35.5, 1.55)),
    ("Model", (58.3, 37.6, EYE), (54, 39.3, 1.0)), ("Stereo", (47.6, 37.6, EYE), (51.3, 39.4, .9)),
    ("North", (34, 37.8, EYE), (17, 38.2, 1.1)), ("Globe", (0, 37.6, EYE), (-8.5, 39.3, 1.0)),
    ("LongWest", (335.5, 37.6, EYE), (318, 38.2, 1.1)), ("Bed", (318.0, 37.4, EYE), (323.3, 39.4, .6)), ("BedClose", (322, 38.0, 1.5), (323.5, 39.6, .6)),
    ("Globe2Sun", (320, 38.3, 1.5), (320, 5, .6)), ("Settle", (288.3, 37.4, EYE), (292.5, 39.4, .7)), ("Shirts", (277.5, 37.5, EYE), (271.5, 39.0, 1.3)),
    ("LongKitchen", (264, 38.0, EYE), (244, 37.5, 1.15)), ("Drip", (262.3, 37.7, EYE), (259.6, 35.7, 1.1)), ("Range", (246, 38.5, EYE), (241.5, 35.7, 1.1)), ("Dresser", (252.6, 38.2, EYE), (248.6, 35.6, 1.0)),
    ("Supper", (252.8, 37.7, EYE), (249.8, 39.5, .8)), ("Trolley", (295.6, 37.5, EYE), (292.6, 39.2, .7)), ("Jigsaw", (215.3, 37.7, EYE), (212.2, 39.5, .7)),
    ("House", (207, 37.9, EYE), (205, 35.5, 1.45)), ("Lemon", (206.2, 37.4, EYE), (210.2, 39.6, .9)), ("Urn", (177.6, 37.9, EYE), (174.8, 35.6, 1.1)), ("Gramophone", (183.8, 37.5, EYE), (179, 39.6, .75)),
]
for n, p, q in SHOTS: shot(n, P(*p), P(*q))
W = [(150, 37.6), (160, 37.9), (165, 37.7), (150, 37.6), (140, 38.0), (130, 37.9), (120, 37.9), (110, 37.9), (102.5, 37.7), (95, 37.9), (85, 37.6), (77, 36.9), (68, 37.6), (60, 37.8), (50, 37.8),
     (42.5, 37.75), (32, 37.8), (20, 37.8), (10, 37.3), (-8, 37.7), (-22.5, 37.75), (-32, 37.8), (-38, 37.8), (-50, 37.8), (-57.5, 37.75), (-68, 37.8), (-75, 37.3), (-88, 37.6), (-100, 37.8), (-110, 37.6),
     (-119, 37.5), (-128, 37.5), (-137.5, 37.8), (-147, 37.7), (-160, 37.6), (-170, 37.4), (-180, 37.7), (-192.5, 37.7), (-200, 37.8), (-210, 37.5)]
for i, (bb, r) in enumerate(W): b.node(f"Wp{i + 1:02}", type="Marker3D", script=MK, pos=P(bb, r), kind="waypoint", order=i + 1)
b.write("places/arm-room-deck/place.tscn")

# ================================================= checks: walking line, walls, overlaps
def corners(prop, p, yw):
    bb = bounds.scene(bounds._p(PR + prop + ".tscn")); out = []
    for i in (0, 3):
        for k in (2, 5):
            x, _, z = bounds.rot((bb[i], 0, bb[k]), (0, yw, 0)); out.append((p[0] + x, p[2] + z))
    return [out[0], out[1], out[3], out[2]], bb
def pr(c): return math.hypot(*c)
polys = []
for n, prop, p, yw in placed:
    c, bb = corners(prop, p, yw); e = [tuple(c[i][k] + (c[(i + 1) % 4][k] - c[i][k]) * t / 8 for k in (0, 1)) for i in range(4) for t in range(8)]
    rs = [pr(q) for q in e]; lo, hi = min(rs), max(rs); top = p[1] + bb[4]
    lim = 40.55 if top <= .95 else 40.3 if top < 1.9 else 40.0
    if lo < 35.42: print(f"  through inner wall: {n} r {lo:.2f}")
    if hi > lim: print(f"  through glass: {n} r {hi:.2f} top {top:.2f}")
    free = max(lo - 35.5, 40.4 - hi)
    if free < 2.0: print(f"  narrow: {n} leaves {free:.2f} m ({lo:.2f} to {hi:.2f})")
    polys.append((n, c))
def sep(a, b):
    for P_ in (a, b):
        for i in range(4):
            x, y = P_[(i + 1) % 4][0] - P_[i][0], P_[(i + 1) % 4][1] - P_[i][1]; L = math.hypot(x, y); nx, ny = -y / L, x / L
            A = [q[0] * nx + q[1] * ny for q in a]; B = [q[0] * nx + q[1] * ny for q in b]
            if max(A) < min(B) + .03 or max(B) < min(A) + .03: return True
    return False
for i in range(len(polys)):
    for j in range(i): 
        if not sep(polys[i][1], polys[j][1]): print("  overlap:", polys[j][0], "/", polys[i][0])
