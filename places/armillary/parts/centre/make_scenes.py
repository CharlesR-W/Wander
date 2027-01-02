#!/usr/bin/env python3
"""Lays out sun_hall.tscn, deck.tscn and the bench places/arm-centre in polar coordinates (a .tscn cannot).
Run from the repo root after changing a position here. Geometry itself is in the .gd files beside this."""
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
ARM = "res://places/armillary/"
CEN = ARM + "parts/centre/"
AMB = "res://assets/shared/audio/ambience/"


def P(b, r, y=0.0):
    a = math.radians(b)
    return (round(r * math.sin(a), 4), round(y, 4), round(-r * math.cos(a), 4))


def V(p): return "Vector3(%s)" % ", ".join(f"{x:.5g}" for x in p)


def gd(v):
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return f"{v:.6g}" if isinstance(v, float) else str(v)
    if isinstance(v, str): return v if v.startswith(("Vector", "Color", "Packed", "ExtResource", "SubResource", "[", "{", "&")) else '"%s"' % v
    if isinstance(v, tuple): return V(v)
    if isinstance(v, list): return "[%s]" % ", ".join(gd(x) for x in v)
    if isinstance(v, dict): return "{%s}" % ", ".join(f"{gd(k)}: {gd(x)}" for k, x in v.items())
    raise TypeError(v)


class Scene:
    def __init__(s, name, note, **root):
        s.ext, s.sub, s.body, s.name, s.note, s.root, s.names = {}, [], [], name, note, root, set()

    def res(s, path, kind="Script"):
        if path not in s.ext: s.ext[path] = (kind, f"e{len(s.ext) + 1}")
        return f'ExtResource("{s.ext[path][1]}")'

    def node(s, name, type=None, parent=".", scene=None, script=None, groups=None, **kw):
        head = f'[node name="{name}"' + (f' type="{type}"' if type else "") + f' parent="{parent}"'
        if groups: head += " groups=[" + ", ".join(f'"{g}"' for g in groups) + "]"
        if scene: head += f" instance={s.res(scene, 'PackedScene')}"
        out = [head + "]"]
        pos = kw.pop("position", None); rot = kw.pop("rotation", None)
        if pos: out.append(f"position = {V(pos)}")
        if rot: out.append(f"rotation_degrees = {V(rot)}")
        if script: out.append(f"script = {s.res(script)}")
        s.body.append("\n".join(out + [f"{k} = {gd(v)}" for k, v in kw.items()]))

    def box(s, size):
        s.sub.append(f'[sub_resource type="BoxShape3D" id="b{len(s.sub)}"]\nsize = {V(size)}')
        return f'SubResource("b{len(s.sub) - 1}")'

    def zone(s, name, parent, stream, db, boxes, fade=2.0):
        s.node(name, "Area3D", parent, script="res://core/kit/ambient_zone.gd", stream=s.res(stream, "AudioStream"), volume_db=db, fade_time=fade)
        for i, (pos, yaw, size) in enumerate(boxes):
            s.node(f"Box{i}", "CollisionShape3D", f"{parent}/{name}" if parent != "." else name, position=pos, rotation=(0, yaw, 0), shape=s.box(size))

    def write(s, path):
        root = [f'[node name="{s.name}" type="Node3D"]'] + [f"{k} = {gd(v)}" for k, v in s.root.items()]
        ext = [f'[ext_resource type="{k}" path="{p}" id="{i}"]' for p, (k, i) in s.ext.items()]
        path.write_text("\n".join(["[gd_scene format=3]", "", "; " + s.note, *ext, "", "\n\n".join(s.sub), "", "\n".join(root), "", "\n\n".join(s.body), ""]))


LAMPS = ARM + "parts/lamps/"
NOTE = "Written by make_scenes.py (polar placement); edit there, or here if you stop using it."


# ------------------------------------------------------------------ the Sun
def sun():
    s = Scene("SunHall", NOTE)
    s.root["script"] = s.res(CEN + "sun_hall.gd")
    s.node("Lamps", "Node3D")
    warm = "Color(1, 0.85, 0.69, 1)"
    s.node("Corona", "OmniLight3D", "Lamps", position=(0, 2.9, 0), light_color=warm, light_energy=9.0, light_size=0.25, omni_range=19.0, omni_attenuation=1.15, shadow_enabled=True, shadow_bias=0.06, shadow_blur=1.5)
    for k in range(6):
        s.node(f"CoronaGlobe{k}", "OmniLight3D", "Lamps", position=P(30 + 60 * k, 3.7, 3.0), light_color=warm, light_energy=1.1, omni_range=9.0, omni_attenuation=1.4, shadow_enabled=False)
    for k in range(8):                       # under the gallery: pools between the cabinet ranks and the glass
        b = 30 + 45 * k
        s.node(f"Under{k}", None, "Lamps", LAMPS + "pendant_green.tscn", position=P(b, 10.9, -0.13), drop=0.75, energy=2.4, light_range=6.5, shadows=k % 2 == 0)
    for k, b in enumerate((22.5, 67.5, 112.5, 172.5, 217.5, 262.5, 307.5, 337.5)):   # low bulkheads on the gallery
        s.node(f"Gallery{k}", None, "Lamps", LAMPS + "bulkhead_caged.tscn", position=P(b, 12.5, 1.95), rotation=(0, 180 - b, 0), energy=1.0, light_range=5.5, shadows=False)
    for k in range(5):                       # the lower globe glows too
        s.node(f"Keel{k}", "OmniLight3D", "Lamps", position=P(72 * k, 6.0, -7.4), light_color=warm, light_energy=3.5, omni_range=9.5, shadow_enabled=False)
    s.node("Indoors", "Node3D", script="res://core/kit/indoors.gd", position=(0, -13.4, 0), size=(27.0, 26.8, 27.0), daylight=0.5, base_ambient="Color(0.66, 0.6, 0.52, 1)", base_ambient_energy=0.13, clear_fog=False, storm_cast=0.1)
    s.node("Shelter", "Node3D", script=ARM + "parts/storm/storm_shelter.gd", shape=2, size=(25.9, 25.9, 25.9))
    s.zone("Hum", ".", AMB + "arctic_plant_thrum.ogg", -19.0, [((0, 0, 0), 0, (24, 14, 24))])
    s.zone("Air", ".", AMB + "arctic_hvac_large.ogg", -22.0, [((0, 0, 0), 0, (24, 14, 24))])
    s.write(HERE / "sun_hall.tscn")


# ------------------------------------------------------------------ the Deck
ROOMS = [
    dict(name="library", **{"from": 102.5, "to": 167.5}, inner="oooooooodwooo"[:13], outer="SGGGGGGGGGGGS", floor="boards"),
    dict(name="desk", **{"from": 42.5, "to": 102.5}, inner="ccccccooccco", outer="SGGGGGGGGGGG", floor="cork"),
    dict(name="north", **{"from": -22.5, "to": 42.5}, inner="ggggggdgggggg", outer="G" * 13, floor="lane", gallery=True),
    dict(name="west", **{"from": 302.5, "to": 337.5}, inner="g" * 7, outer="G" * 7, floor="lane", gallery=True),
    dict(name="kitchen", **{"from": 222.5, "to": 302.5}, inner="sccssscccccwdwss", outer="SGGSHHHHHHHGGGGS", floor="lino"),
    dict(name="coffee", **{"from": 167.5, "to": 222.5}, inner="oowwdwwoooo", outer="GGGGGGGGGGS", floor="cork"),
]
ROOMS[0]["inner"] = "ooooooooowdwo"[:9] + "dwoo"     # door in the bay centred at 150
TONES = dict(library=("arctic_room_quiet", -17.0), desk=("room_tone", -18.0), north=("arctic_wind_muffled", -16.0),
             west=("arctic_wind_muffled", -18.0), kitchen=("arctic_hvac_soft", -19.0), coffee=("arctic_room_quiet", -19.0))
AMBIENT = dict(library=.08, desk=.065, north=.065, west=.065, kitchen=.1, coffee=.075)


def deck():
    s = Scene("Deck", NOTE)
    for r in ROOMS:
        n = round((r["to"] - r["from"]) / 5)
        assert len(r["inner"]) == n == len(r["outer"]), (r["name"], n, len(r["inner"]), len(r["outer"]))
    s.root["script"] = s.res(CEN + "deck_ring.gd")
    s.root["rooms"] = ROOMS
    s.root["partitions"] = [dict(at=a, kind=k, r=c, w=w) for a, k, c, w in (
        (42.5, "steel", 37.75, 2.0), (102.5, "oak", 37.7, 2.4), (167.5, "oak", 37.7, 2.4),
        (222.5, "oak", 37.8, 2.2), (302.5, "steel", 37.75, 2.0), (337.5, "steel", 37.75, 2.0))]
    s.root["stair_wells"] = "PackedFloat32Array(190)"
    s.root["door_widths"] = {10.0: 1.3, 190.0: 1.3}
    lamp = lambda name, kind, parent, pos, rot, **kw: s.node(name, None, parent, LAMPS + kind + ".tscn", position=pos, rotation=rot, **kw)
    for r in ROOMS:
        nm = r["name"].capitalize(); a, b = r["from"], r["to"]
        s.node(nm, "Node3D")
        c = a + 7.5                          # every other bay, mid-bay: in a rib's own plane a lamp leaves the rib black
        k = 0
        if not r.get("gallery"):
            lamp("EndLamp", "bulkhead_caged", nm, P(a + 2.0, 37.55, 3.0), (-90, -a, 0), energy=0.9, light_range=5.0, shadows=False)
            while c < b - 2:
                lamp(f"Pendant{k}", "pendant_green", nm, P(c, 37.55, 3.02), (0, -c, 0), drop=0.55, energy=2.7, light_range=7.5, spill=0.8)
                k += 1; c += 10.0
        else:                                # night galleries: low lamps on the dado, the glass left dark
            c = a + 7.5 if nm == "North" else a + 10.0
            while c < b - 2:
                if not (r["inner"][int((c - a) / 5)] == "d"):
                    lamp(f"Low{k}", "bulkhead_caged", nm, P(c, 35.46, 0.36), (0, -c, 0), energy=1.1, light_range=5.5, shadows=False)
                k += 1; c += 10.0
        if nm == "North": lamp("OverDoor", "bulkhead_caged", nm, P(10, 35.95, 2.49), (-90, -10, 0), energy=0.9, light_range=5.0, shadows=False)
        n = round((b - a) / 20); w = (b - a) / n
        boxes = []
        for i in range(n):
            c = a + w * (i + 0.5)
            size = (round(2 * 41.5 * math.tan(math.radians(w / 2)), 2), 4.3, 7.0)
            s.node(f"Indoors{i}", "Node3D", nm, script="res://core/kit/indoors.gd", position=P(c, 37.9, -0.6), rotation=(0, -c, 0), size=size, daylight=0.5,
                   base_ambient="Color(0.64, 0.6, 0.54, 1)", base_ambient_energy=AMBIENT[r["name"]], storm_cast=0.12)
            boxes.append((P(c, 37.9, 1.5), -c, size))
        t = TONES[r["name"]]
        s.zone("Tone", nm, AMB + t[0] + ".ogg", t[1], boxes)
    s.node("Shelter", "Node3D", script=ARM + "parts/storm/storm_shelter.gd", position=(0, 1.0, 0), shape=3, size=(76.0, 4.0, 5.3))

    # gangways to the Sun
    passage = CEN + "passage.gd"
    for nm, b in (("GangwayLibrary", 150), ("GangwayKitchen", 285)):
        s.node(nm, "Node3D", script=passage, **{"from": P(b, 13.1), "to": P(b, 35.28)}, width=2.0, height=2.5, bay=1.85)
        for i, r in enumerate((16.9, 24.2, 31.6)):
            lamp(f"Lamp{i}", "bulkhead_caged", nm, P(b, r, 2.47), (-90, -b, 0), energy=1.1, light_range=6.0, shadows=i == 1)
        s.node("Indoors", "Node3D", nm, script="res://core/kit/indoors.gd", position=P(b, 24.2, -0.5), rotation=(0, -b, 0), size=(3.2, 3.8, 22.8), daylight=0.6, base_ambient_energy=0.04, storm_cast=0.15)
        s.zone("Wind", nm, AMB + "arctic_wind_muffled.ogg", -15.0, [(P(b, 24.2, 1.3), -b, (2, 2.6, 22))])

    # the enclosed stairs to the drums
    def stair(nm, b0, b1, turn, y1, end, y2, mid=None):
        s.node(nm, "Node3D")
        s.node("LegA", "Node3D", nm, script=passage, **{"from": P(b0, 35.28), "to": P(b0, turn, y1)})
        if mid:
            s.node("LegB", "Node3D", nm, script=passage, **{"from": P(b1, turn, y1), "to": P(b1, mid[0], mid[1])})
            s.node("LegC", "Node3D", nm, script=passage, **{"from": P(b1, mid[0], mid[1]), "to": P(b1, end, y2), **({"top_flat": 0.48, "top_lift": 0.35} if y2 > y1 else {})})
        c = (b0 + b1) / 2; off = turn * math.sin(math.radians((b1 - b0) / 2))
        s.node("Landing", "Node3D", nm, script=CEN + "landing.gd", position=P(c, turn - 0.87, y1), rotation=(0, 180 - c, 0), size=(round(2 * off + 1.9, 2), 2.35, 1.7), legs=[-off, off])
        lamp("LampLanding", "bulkhead_caged", nm, P(c, turn - 0.87, y1 + 2.33), (-90, -c, 0), energy=1.2, light_range=6.0)
        lo, hi = sorted((0, y1))
        s.node("IndoorsA", "Node3D", nm, script="res://core/kit/indoors.gd", position=P(c, (turn - 1.7 + 35.4) / 2, lo - 0.5), rotation=(0, -c, 0), size=(round(2 * off + 3, 2), hi - lo + 3.6, 35.4 - turn + 2.4), daylight=0.6, base_ambient_energy=0.05, storm_cast=0.15)
        boxes = [(P(c, (turn - 1.7 + 35.4) / 2, (lo + hi) / 2 + 1.2), -c, (2 * off + 2, hi - lo + 2.5, 35.4 - turn + 1.8))]
        return boxes
    bx = stair("StairStores", 10.0, 14.036, 30.1, 3.3, 39.835, 6.17, (34.9, 3.3))
    lamp("LampA", "bulkhead_caged", "StairStores", P(10, 32.8, 1.62 + 2.3), (-60, -10, 0), energy=1.0, light_range=5.0, shadows=False)
    lamp("LampC", "bulkhead_caged", "StairStores", P(14.036, 36.5, 6.55), (-90, -14.036, 0), energy=1.1, light_range=5.5, shadows=False)
    s.node("IndoorsC", "Node3D", "StairStores", script="res://core/kit/indoors.gd", position=P(14.036, 37.75, 2.9), rotation=(0, -14.036, 0), size=(2.6, 6.3, 6.1), daylight=0.6, base_ambient_energy=0.05, storm_cast=0.15)
    s.zone("Wind", "StairStores", AMB + "arctic_wind_muffled.ogg", -13.0, bx + [(P(14.036, 37.6, 5.95), -14.036, (1.8, 5.2, 4.7))])
    bx = stair("StairLong", 190.0, 194.036, 27.9, -4.4, 39.675, -9.17, (35.5, -9.17))
    lamp("LampA", "bulkhead_caged", "StairLong", P(190, 32.2, -1.87 + 2.3), (-90, -190, 0), energy=1.0, light_range=5.0, shadows=False)
    lamp("LampB", "bulkhead_caged", "StairLong", P(194.036, 32.0, -6.97 + 2.3), (-90, -194.036, 0), energy=1.0, light_range=5.0, shadows=False)
    lamp("LampC", "bulkhead_caged", "StairLong", P(194.036, 37.6, -9.17 + 2.32), (-90, -194.036, 0), energy=1.1, light_range=5.0, shadows=False)
    s.node("IndoorsB", "Node3D", "StairLong", script="res://core/kit/indoors.gd", position=P(194.036, 34.05, -9.78), rotation=(0, -194.036, 0), size=(2.6, 8.5, 13.3), daylight=0.6, base_ambient_energy=0.05, storm_cast=0.15)
    s.zone("Wind", "StairLong", AMB + "arctic_wind_muffled.ogg", -13.0, bx + [(P(194.036, 33.8, -6.85), -194.036, (1.8, 4.9, 11.8))])
    s.write(HERE / "deck.tscn")


# ------------------------------------------------------------------ the bench
def bench():
    s = Scene("ArmCentre", "Bench for parts/centre: the Sun hall and the Deck together. " + NOTE)
    s.root.update(script=s.res("res://core/place.gd"), title="Centre bench")
    s.root["metadata/nav_partition"] = 2
    mk = "res://core/kit/markers.gd"
    s.node("Storm", scene=ARM + "parts/storm/storm.tscn", groups=["nav_skip"], ship_every="Vector2(0, 0)")
    s.node("Sun", scene=CEN + "sun_hall.tscn")
    s.node("Deck", scene=CEN + "deck.tscn")
    s.node("Stores", scene=ARM + "parts/drum/drum_stores.tscn", position=(9.79, 7.09, -39.18), doors=[{"floor": 0, "side": "S", "at": 0, "leaf": False}, {"floor": 2, "side": "W", "at": 27.13, "leaf": False}])
    s.node("Long", scene=ARM + "parts/drum/drum_long.tscn", position=(-9.79, -7.09, 39.18), doors=[{"floor": 0, "side": "S", "at": 0, "leaf": False}, {"floor": 2, "side": "E", "at": 27.3, "leaf": False}])
    for nm, p in (("LampStores", P(14.036, 41.6, 8.2)), ("LampLong", P(194.036, 41.6, -7.1))):
        s.node(nm, "OmniLight3D", position=p, light_color="Color(1, 0.85, 0.69, 1)", light_energy=1.5, omni_range=7.0)
    s.node("StandIns", "Node3D")
    for i, b in enumerate((20, 75, 130, 185, 335)):      # the computer, only to judge the hall's scale
        s.node(f"Rank{i}", None, "StandIns", ARM + "props/sun/rank_of_nine.tscn", position=P(b, 8.81, -4), rotation=(0, 180 - b, 0))
    wps = [("Hall", P(210, 3.0, -4)), ("StairFoot", P(292, 8.5, -4)), ("StairHead", P(237, 8.5)), ("GalleryEast", P(60, 11.0)), ("GangwayLib", P(150, 24)),
           ("Library", P(130, 38)), ("Desk", P(75, 38)), ("NorthEast", P(30, 38)), ("StoresLanding", P(12, 29.3, 3.3)), ("StoresDoor", P(14.036, 39.8, 6.17)),
           ("NorthBack", P(5, 38)), ("West", P(320, 38)), ("Kitchen", P(265, 38)), ("Coffee", P(205, 38)), ("LongLanding", P(192, 27.1, -4.4)), ("LongDoor", P(194.036, 39.6, -9.17)),
           ("CoffeeBack", P(180, 38)), ("LibraryEnd", P(155, 38)), ("RingClosed", P(145, 38)), ("KitchenAgain", P(283, 38)), ("GangwayKit", P(285, 24)), ("HallAgain", P(0, 0.9, -4))]
    for i, (n, p) in enumerate(wps):
        s.node("Wp" + n, "Marker3D", position=p, script=mk, kind="waypoint", order=i + 1)
    s.node("Spawn", "Marker3D", position=P(180, 5.5, -4), script=mk, kind="spawn", aim=True, aim_at=(0, -2, 0))
    E = 1.62
    shots = [("HallUp", P(200, 6.0, -4 + E), P(20, 6, 3.0)), ("HallAcross", P(250, 7.2, -4 + E), P(60, 8, -2.2)), ("GalleryDown", P(222, 8.3, E), P(50, 5, -3.0)),
             ("GalleryRound", P(100, 11.2, E), P(160, 11.0, 1.3)), ("StairFoot", P(304, 6.3, -4 + E), P(262, 8.8, -1.8)), ("UnderGallery", P(40, 10.9, -4 + E), P(85, 10.9, -2.6)),
             ("Gangway", P(150, 34.6, E), P(150, 12, 1.5)), ("Library", P(108, 37.2, E), P(135, 37.6, 1.2)), ("LibraryBack", P(163, 38.6, E), P(138, 37.2, 1.2)), ("Desk", P(98, 37.2, E), P(70, 38.0, 1.2)),
             ("North", P(38, 37.8, E), P(12, 38.2, 1.3)), ("NorthOut", P(20, 37.0, E), P(26, 46, 0.6)), ("West", P(306, 37.8, E), P(330, 38.2, 1.3)), ("Kitchen", P(227, 37.4, E), P(255, 37.9, 1.2)),
             ("Coffee", P(218, 37.2, E), P(190, 38.0, 1.2)), ("StairUp", P(10, 36.6, E), P(10, 30, 3.9)), ("StairDown", P(190, 36.6, E), P(190, 29, -2.5)), ("LandingUp", P(10.6, 28.9, 3.3 + E), P(14.2, 34, 4.6)), ("LandingDown", P(191.2, 26.7, -4.4 + E), P(194.2, 32, -5.2)), ("DoorOak", P(112, 38.6, E), P(95, 37.6, 1.2)), ("DoorSteel", P(49, 37.0, E), P(36, 38.2, 1.2)), ("GangwayDoor", P(141, 38.4, E), P(152, 35, 1.2)),
             ("SunFromDeck", P(0, 37.0, E), P(0, 0, 1.0)), ("Court", P(120, 30.0, 5.0), P(165, 20, -1.0)), ("Outside", P(70, 75, 22), (0, 0, 0))]
    for n, p, a in shots:
        s.node("Shot" + n, "Marker3D", position=p, script=mk, kind="shot", aim=True, aim_at=a)
    s.write(ROOT / "places/arm-centre/place.tscn")


sun(); deck(); bench()
