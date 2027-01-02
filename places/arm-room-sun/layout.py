#!/usr/bin/env python3
"""Lays out places/armillary/rooms/sun_hall.tscn (furnishing) and this bench in polar coordinates, which a .tscn cannot hold.
Run from the repo root: python3 places/arm-room-sun/layout.py. b = bearing, degrees clockwise from north (-Z); r = metres from the centre."""
import math
ARM = "res://places/armillary/"; SUN = ARM + "props/sun/"; F = -4.0

def P(b, r, y=F):
    a = math.radians(b); return (r * math.sin(a), y, -r * math.cos(a))
def num(x): return f"{x:.4f}".rstrip("0").rstrip(".").replace("-0", "0") if abs(x) < 5e-5 else f"{x:.4f}".rstrip("0").rstrip(".")
def V(p): return "Vector3(%s)" % ", ".join(num(x) for x in p)
def gd(v):
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return num(v)
    if isinstance(v, tuple): return V(v)
    if v.startswith(("ExtR", "SubR", "Color", "&", "NodePath")): return v
    return f'"{v}"'
def yaw_to(p, q):            # yaw that turns -Z from p toward q
    return math.degrees(math.atan2(-(q[0] - p[0]), -(q[2] - p[2])))

class Scene:
    def __init__(s, name, note, script=None, **kw):
        s.ext = {}; s.body = []; s.note = note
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
    def write(s, path):
        e = "\n".join(f'[ext_resource type="{k}" path="{p}" id="{i}"]' for p, (k, i) in s.ext.items())
        open(path, "w").write(f"[gd_scene format=3]\n\n; {s.note}\n{e}\n\n" + "\n\n".join(s.body) + "\n")

inn = lambda b: 180 - b      # a -Z-fronted prop faces the centre; +Z-fronted props use -b
s = Scene("SunHallRoom", "Furnishing of the Sun hall: instance at the origin beside parts/centre/sun_hall.tscn. Laid out by places/arm-room-sun/layout.py.")

# ---- the ring of machine, in walk order from the stair foot
s.node("Ring", type="Node3D")
def rank(name, b0, kinds, lit, seed):
    s.node(name, "Ring", type="Node3D")
    for i, k in enumerate(kinds):
        b = b0 + 5.75 * i; kw = {}
        if k == "arithmetic_open": kw["door_angle"] = 118.0
        s.node(f"Bay{i + 1}", f"Ring/{name}", scene=f"{SUN}bay_{k}.tscn", pos=P(b, 8.75), yaw=inn(b), lit=i in lit, random_seed=seed + i, **kw)
A, R, PA, FO = "arithmetic", "register", "patch", "focus"
rank("First", 317, [R, A, A, PA, R, A], {1, 4}, 11)
rank("Main", 5.5, [A, R, "arithmetic_open", PA, A, R, FO, A, R, A, FO, R, "power"], {2, 5, 8, 12}, 31)
s.node("Memory", "Ring", type="Node3D")
for n, k, b, kw in [("Core", "core_memory", 88, {}), ("TapeA", "tape_unit", 94.4, {}), ("TapeB", "tape_unit", 100, {"wait_time": 4.6}), ("Drum", "drum_store", 107, {})]:
    s.node(n, "Ring/Memory", scene=f"{SUN}{k}.tscn", pos=P(b, 8.75), yaw=inn(b), **kw)
rank("South", 122, [R, A, FO, A, R, PA, A, R, A], {1, 6}, 61)

# ---- where the work is done
s.node("Work", type="Node3D")
s.node("Plotters", "Work", scene=SUN + "plotting_tables.tscn", pos=P(338, 5.3), yaw=inn(338))
con = P(40, 5.75)
s.node("Console", "Work", scene=SUN + "console.tscn", pos=con, yaw=inn(40))
chair = P(33, 4.35)
s.node("Chair", "Work", scene=SUN + "operator_chair.tscn", pos=chair, yaw=-75)
cmp = P(67, 5.35)
s.node("Comparator", "Work", scene=SUN + "comparator.tscn", pos=cmp, yaw=yaw_to(cmp, P(40, 3.9)))
# The live survey map replaces the painted tubes here; children sit on the two glasses, +Z out of the glass.
s.node("LiveMapDisplay", "Work/Comparator", type="Node3D", rot=(0, 180, 0))
s.node("Optical", "Work/Comparator/LiveMapDisplay", type="Marker3D", pos=(-.245, 1.3036, .158), rot=(-23.749, 0, 0))
s.node("Magnetic", "Work/Comparator/LiveMapDisplay", type="Marker3D", pos=(.245, 1.3036, .158), rot=(-23.749, 0, 0))
s.node("Coffee", "Work", scene=ARM + "props/rest/coffee_vacuum.tscn", pos=P(13, 5.2), yaw=inn(13))
s.node("Steps", "Work", scene=ARM + "props/charting/library_steps.tscn", pos=P(13, 7.75), yaw=-13 + 180)
s.node("Recorder", "Work", scene=SUN + "loop_recorder.tscn", pos=P(81, 8.75), yaw=inn(81))

# ---- the still point: nothing of iron inside the brass ring (r 1.3)
s.node("Still", type="Node3D")
s.node("Needle", "Still", scene=SUN + "still_point.tscn", pos=(0, F, 0), yaw=-222)
s.node("PocketStand", "Still", scene=SUN + "iron_tray_stand.tscn", pos=P(252, 1.95), yaw=-252)

# ---- under the stair and the balcony
s.node("Rest", type="Node3D")
s.node("Bed", "Rest", scene=ARM + "props/rest/bed_stair_nest.tscn", pos=P(267, 8.55), yaw=inn(267))
BED_LAMP = '[node name="Lamp" parent="Rest/Bed/Set"]\nenergy = 1.3\nlight_range = 3.2'
s.node("Board", "Rest", scene=ARM + "props/charting/board_rolling.tscn", pos=P(240, 8.2), yaw=-240)
s.node("Jersey", "Rest", scene=ARM + "props/personal/tie_chair.tscn", pos=P(255.5, 8.0), yaw=-300)
s.node("Teleprinter", "Rest", scene=SUN + "teleprinter.tscn", pos=P(226, 8.7), yaw=inn(226))
s.node("Spares", "Rest", scene=SUN + "spare_valves.tscn", pos=P(214, 9.1), yaw=inn(214))

# ---- gallery
s.node("Gallery", type="Node3D")
s.node("Ancestor", "Gallery", scene=ARM + "props/instruments/earth_inductor.tscn", pos=P(180, 11.75, 0), yaw=-180)
s.node("BobStand", "Gallery", scene=SUN + "model_pedestal.tscn", pos=P(203, 7.98, 0), yaw=inn(203) + 180)
s.node("Bob", "Gallery", scene=ARM + "props/personal/find_tilt_bob.tscn", pos=P(203, 7.98, .93), yaw=-203 + 180)

# ---- lamps on long cords from the globe's ribs
s.node("Lamps", type="Node3D")
LAMP = ARM + "parts/lamps/pendant_green.tscn"
def cord(name, b, r, h, energy, shadows, rng=5.5):
    top = math.sqrt(12.5 ** 2 - r * r)
    s.node(name, "Lamps", scene=LAMP, pos=P(b, r, top), drop=top - (F + h), energy=energy, light_range=rng, shadows=shadows)
cord("PlotOptical", 328, 5.0, 2.5, .8, True)
cord("PlotMagnetic", 348, 5.0, 2.5, .8, False)
cord("Desk", 36, 4.7, 2.6, .8, True)
# one lamp on a cord from the crown of the globe, straight down the axis: the pool the needle stands in
cord("Centre", 0, 0, 3.05, 4.5, True, 4.8)
s.node("Board", "Lamps", scene=LAMP, pos=P(238, 7.7, -.35), drop=.55, energy=2.6, light_range=5, shadows=False)

# ---- sound: it comes from the machines and dies away before the centre
s.node("Sound", type="Node3D")
RA = ARM + "rooms/audio/"
for n, f, b, db, dist in [("HumFirst", "valve_hum", 331, -13, 7.6), ("HumMain", "valve_hum", 40, -11, 7.9), ("HumSouth", "valve_hum", 145, -13, 7.6),
                          ("RelaysMain", "relays", 22, -12, 8), ("RelaysMemory", "relays", 98, -13, 7.6)]:
    s.node(n, "Sound", type="AudioStreamPlayer3D", pos=P(b, 8.75, F + 1.4), stream=s.res(RA + f + ".ogg", "AudioStream"),
           volume_db=db, unit_size=3.0, max_distance=dist, autoplay=True)
s.body += [BED_LAMP, '[editable path="Rest/Bed"]']
s.write("places/armillary/rooms/sun_hall.tscn")

# ================================================= bench
MK = "res://core/kit/markers.gd"
b = Scene("ArmRoomSun", "Bench for rooms/sun_hall.tscn. Written by layout.py.", script="res://core/place.gd", title="Sun hall bench", **{"metadata/nav_partition": 2})
b.node("Storm", scene=ARM + "parts/storm/storm.tscn", groups="nav_skip", ship_every="@0", cloud_steps=40)
b.body[-1] = b.body[-1].replace('"@0"', "Vector2(0, 0)")
b.node("Outside", scene=ARM + "parts/exterior/exterior.tscn", groups="nav_skip")
b.body.append('[node name="Sun" parent="Outside"]\nvisible = false')
b.node("Shell", scene=ARM + "parts/centre/sun_hall.tscn")
DIM = {"Corona": 2.3, **{f"CoronaGlobe{i}": .6 for i in range(6)}}
for n, e in DIM.items(): b.body.append(f'[node name="{n}" parent="Shell/Lamps"]\nlight_energy = {num(e)}')
for i in (0, 2, 4, 6): b.body.append(f'[node name="Under{i}" parent="Shell/Lamps"]\nshadows = false')
for i in range(8): b.body[-4 + i // 2] += "\nenergy = 1.5" if i % 2 == 0 else ""
for i in (1, 3, 5, 7): b.body.append(f'[node name="Under{i}" parent="Shell/Lamps"]\nenergy = 1.5')
b.node("Room", scene=ARM + "rooms/sun_hall.tscn")
EYE = F + 1.62
def at(p, h): return (p[0], h, p[2])
b.node("Spawn", type="Marker3D", script=MK, pos=P(150, 11, 0), kind="spawn", aim=True, aim_at=P(200, 9, 1.4))
def shot(n, p, q): b.node("Shot" + n, type="Marker3D", script=MK, pos=p, kind="shot", aim=True, aim_at=q)
shot("Ancestor", P(171, 10.6, 1.62), P(180, 11.75, 1.1))
shot("Balcony", P(214, 8.0, 1.62), P(36, 4, -2.6))
shot("Bob", P(208, 8.75, 1.6), P(203, 7.9, 1.05))
shot("StairFoot", P(293, 7.9, EYE), P(20, 5.5, -2.6))
shot("Nest", P(258, 5.9, EYE), P(266, 8.6, -3.5))
shot("Plotters", P(325, 2.6, EYE), P(340, 5.6, -3.2))
shot("PlotClose", P(338, 4.25, EYE), P(338, 5.4, -3.1))
shot("Cockpit", P(20, 2.6, EYE), P(46, 6.2, -2.7))
shot("ConsoleClose", P(38, 4.75, EYE - .2), P(41, 6.0, -3.0))
shot("Maps", P(48, 4.2, EYE - .1), at(cmp, -2.75))
shot("OpenBay", P(20, 6.3, EYE), P(16.5, 8.75, -2.6))
shot("Memory", P(92, 5.6, EYE), P(97, 8.75, -2.8))
shot("Under", P(170, 3.0, EYE), P(243, 8.3, -2.6))
shot("Across", P(290, 7.0, EYE), P(110, 4, -1.6))
shot("Still", P(226, 3.6, EYE), P(40, 1.5, -2.55))
shot("StillClose", P(222, 1.15, EYE), (0, -2.85, 0))
shot("Up", P(200, 2.6, EYE), P(30, 5, 3.4))
shot("Gallery", P(60, 10.3, 1.62), P(235, 5, -2.4))
shot("Behind", P(1, 10.8, EYE), P(34, 10.9, -2.5))
W = [("Ancestor", P(178, 10.8, 0)), ("Balcony", P(217, 8.5, 0)), ("StairHead", P(237, 8.5, 0)), ("StairFoot", P(296, 8.3)), ("Plotters", P(335, 3.9)),
     ("Console", P(50, 4.1)), ("OpenBay", P(24, 7.6)), ("Memory", P(95, 6.9)), ("South", P(150, 6.5)), ("Board", P(238, 6.3)), ("Nest", P(262, 6.6)),
     ("StillPoint", P(222, 1.9)), ("BehindRanks", P(0, 10.9)), ("BehindEast", P(79, 10.9)), ("FootAgain", P(296, 8.3)), ("GalleryEast", P(75, 10.9, 0)), ("KitchenDoor", P(285, 10.9, 0))]
for i, (n, p) in enumerate(W): b.node("Wp" + n, type="Marker3D", script=MK, pos=p, kind="waypoint", order=i + 1)
b.write("places/arm-room-sun/place.tscn")
