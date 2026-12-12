#!/usr/bin/env python3
"""Writes places/as-crossing-v2/place.tscn: the dev place for rail line v2 (docs/arctic-prep/RAIL_V2.md).

Holds what the assembled place provides globally (Weather, one Snowfield reaching z -300) and every
surface wing at its master origin, so the far room's look-back to the whole base can be judged, plus
the far room at the end of the line with the car docked. Re-run after changing a number here.
Master frame throughout (the dev place root is at the master origin).
"""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from v2_numbers import *   # noqa: F401,F403  (line, far room and snowfield numbers shared with the wing generator)

OUT = os.path.join(HERE, "place.tscn")
W = "res://places/arctic-station/wings/"

ext, nodes, subs = [], [], []


def E(kind, path, id_):
    ext.append(f'[ext_resource type="{kind}" path="{path}" id="{id_}"]')


def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def V(*a):
    return "Vector3(" + ", ".join(f(x) for x in a) + ")"


def R(r):
    return "Rect2(" + ", ".join(f(x) for x in r) + ")"


def node(name, type_=None, parent=".", inst=None, **props):
    head = f'[node name="{name}"'
    if type_:
        head += f' type="{type_}"'
    head += f' parent="{parent}"' if parent is not None else ""
    if inst:
        head += f' instance=ExtResource("{inst}")'
    nodes.append(head + "]\n" + "".join(f"{k} = {v}\n" for k, v in props.items()))


E("Script", "res://core/place.gd", "place")
E("Script", "res://core/kit/markers.gd", "marker")
E("Script", "res://core/kit/weather.gd", "weather")
E("Script", "res://core/kit/snowfield.gd", "snowfield")
E("Material", "res://assets/shared/materials/snow.tres", "snow")
E("Material", "res://assets/shared/materials/white_steel.tres", "steel")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_wind_light.ogg", "wind_light")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_hail_on_glass.ogg", "hail")
E("AudioStream", "res://assets/shared/audio/ambience/arctic_blizzard_howl.ogg", "howl")
for id_, scn in (("arrival", "arrival"), ("commons", "commons"), ("library", "library"),
                 ("libc", "library_centre"), ("tower", "tower"), ("obs", "observatory"), ("farroom", "far_room")):
    E("PackedScene", W + scn + ".tscn", id_)
E("PackedScene", "res://assets/shared/props/rail_car.tscn", "car")
E("Script", "res://places/as-crossing-v2/far_cull.gd", "farcull")
if WITH_WING:
    E("PackedScene", W + "crossing.tscn", "crossing")
    E("Script", "res://places/as-crossing-v2/nav_sync.gd", "navsync")
    E("Script", "res://places/arctic-station/car_pose.gd", "pose")

node("AsCrossingV2", "Node3D", parent=None, script='ExtResource("place")',
     title='"Arctic Station: Crossing v2 (dev)"', **{"metadata/nav_partition": "2"})
node("Weather", "Node3D", script='ExtResource("weather")', state='"blizzard"',
     sound_clear='ExtResource("wind_light")', sound_overcast_hail='ExtResource("hail")',
     sound_blizzard='ExtResource("howl")', sound_night='ExtResource("wind_light")')

import json
rift = json.load(open(os.path.join(HERE, "rift.json"))) if WITH_WING else {"bands": []}
SNOW_HOLES = SNOW_HOLES + [tuple(b) for b in rift.get("holes", [])]
SNOW_FLAT = SNOW_FLAT + [(b[0] - 3, b[1] - 3, b[2] + 6, b[3] + 6) for b in rift["bands"]]
ox, oz = SNOW_ORIGIN
loc = lambda r: (r[0] - ox, r[1] - oz, r[2], r[3])
node("Snowfield", "Node3D", position=V(ox, 0, oz), script='ExtResource("snowfield")', size=f(SNOW_SIZE),
     cell=f(SNOW_CELL), dunes="0.8", hollows="1.0",
     flat_areas="Array[Rect2]([" + ", ".join(R(loc(r)) for r in SNOW_FLAT) + "])",
     holes="Array[Rect2]([" + ", ".join(R(loc(r)) for r in SNOW_HOLES) + "])",
     material='ExtResource("snow")')

# the base, every surface wing at its master origin (MASTER_PLAN §1)
node("Arrival", None, inst="arrival")
node("Commons", None, inst="commons")
node("Library", None, inst="library", position=V(79.5, 0, 0))
node("LibraryCentre", None, inst="libc", position=V(79.5, 0, 0))
node("Tower", None, inst="tower", position=V(154.6, 0, 0))
node("Observatory", None, inst="obs", position=V(0, 0, -84))
if WITH_WING:
    node("Crossing", None, inst="crossing", position=V(0, 0, WING_Z))
    node("CallBoxA", None, parent="Observatory", car='NodePath("../../Crossing/RailCar")')
    node("NavSync", "Node", script='ExtResource("navsync")')
    node("CarPose", "Node", script='ExtResource("pose")', car='NodePath("../Crossing/RailCar")')

    # walk (dev place only): start in the far room with the car docked at B (CROSS_P=1), ride B->A, then
    # A->B. The observatory's own route starts down in the L-1 tunnel, which this place doesn't have.
    node("CrossWp1200Board", None, parent="Crossing", order="950")
    node("CrossWp1201Arrive", None, parent="Crossing", order="951")
    # The base wings' own routes can't be reached from here (no L-1 tunnels): make their waypoints shots.
    import re
    for inst, scn in (("Arrival", "arrival"), ("Commons", "commons"), ("Library", "library"),
                      ("LibraryCentre", "library_centre"), ("Tower", "tower"), ("Observatory", "observatory")):
        t = open(os.path.join(HERE, f"../arctic-station/wings/{scn}.tscn")).read()
        for blk in t.split("\n[node ")[1:]:
            m = re.match(r'name="([^"]+)" type="Marker3D" parent="([^"]+)"\]', blk)
            if m and 'kind = "waypoint"' in blk:   # top-level or nested (Library/Tower keep theirs under Markers)
                par = inst if m.group(2) == "." else f"{inst}/{m.group(2)}"
                node(m.group(1), None, parent=par, kind='"shot"')
    if WALK_F5_WORKAROUND:
        # observatory v6: Porch/F5, a 0.12 m frame bar across the landing threshold (z -89.9..-90.0),
        # stops the player both ways (v1's walk fails there too). Reported; hidden here so the ride is tested.
        node("F5", None, parent="Observatory/Porch", visible="false")

if FAR_CULL:
    node("FarCull", "Node", script='ExtResource("farcull")', wings="Array[NodePath]([" + ", ".join(
        f'NodePath("../{n}")' for n in ("Arrival", "Commons", "Library", "LibraryCentre", "Observatory")) + "])")

if BEACON_STUDY:
    # stand-in outline beacons at the base's beacon positions (cr_far_halo, distance-growing), to find the
    # size/energy the base needs to read from the far room's east window in storm and at night
    E("Shader", "res://places/arctic-station/materials/cr_far_halo.gdshader", "farhalo")
    subs.append('[sub_resource type="ShaderMaterial" id="bs_halo"]\nshader = ExtResource("farhalo")\n'
                f'shader_parameter/color = {BS_COLOR}\nshader_parameter/energy = {BS_ENERGY}\n'
                'shader_parameter/sharpness = 7.0\nshader_parameter/fade_distance = %s\nshader_parameter/near_fade = 30.0\n'
                'shader_parameter/min_angle = %s\nshader_parameter/quad_size = 2.4\nshader_parameter/ring_dark = %s\n' % (BS_FADE, BS_ANGLE, BS_RING))
    subs.append('[sub_resource type="QuadMesh" id="bs_quad"]\nsize = Vector2(2.4, 2.4)\nmaterial = SubResource("bs_halo")\n')
    node("BeaconStudy", "Node3D")
    for nm, pos in (("DomeCrown", (8.6, 12.4, -77.8)), ("DomeW", (-4.72, 2.9, -77.8)), ("DomeE", (21.92, 2.9, -77.8)),
                    ("Mast", (-6.4, 7.3, -4.4)), ("VaultW", (7.5, 8.6, 0.0)), ("VaultC", (79.5, 8.6, 0.0)),
                    ("VaultE", (151.5, 8.6, 0.0)), ("Tower", (157.3, 22.7, -2.7))):
        node(nm, "MeshInstance3D", parent="BeaconStudy", position=V(*pos), mesh='SubResource("bs_quad")', cast_shadow="0")

# the far room at the end of the line (its DockStub out of the way: the real car docks there)
node("FarRoom", None, inst="farroom", position=V(0, CAR_Y, FAR_Z))
node("DockStub", None, parent="FarRoom", position=V(0, -200, 0), visible="false")

node("Proof", "CSGCombiner3D")   # stand-in plinth under the far room (its builder will do the exterior)
node("Plinth", "CSGBox3D", parent="Proof", position=V(0, (CAR_Y - 0.3 - 0.6) / 2, FAR_Z - 3.3),
     size=V(8.8, CAR_Y - 0.3 + 0.6, 6.6), material='ExtResource("steel")')
if not WITH_WING:
    # look-back proof only: the car docked at B and a guideway stub
    node("CarAtB", None, inst="car", position=V(0, CAR_Y, CAR_B))
    for s, sx in (("W", -1), ("E", 1)):
        node(f"Girder{s}", "CSGBox3D", parent="Proof", position=V(sx * 0.88, RAIL_TOP - 0.6, (NEAR_DOCK_FACE + FAR_Z) / 2),
             size=V(0.4, 1.2, FAR_Z - NEAR_DOCK_FACE), material='ExtResource("steel")')

# look-back markers: the far room's sitting and standing positions (far room local + origin)
fr = lambda x, y, z: (x, CAR_Y + y, FAR_Z + z)
BASE = (70.0, 7.0, -30.0)       # middle of the base, for aiming
DOME = (8.6, 8.0, -77.8)
TOWER = (154.6, 14.0, 0.0)
views = [
    ("LbChair", fr(-1.91, 1.2, -3.35), BASE, 60, "seated in the table chair, toward the base"),
    ("LbBench", fr(-1.2, 1.62, -5.6), BASE, 60, "standing at the bench / back of the room, toward the base"),
    ("LbWinW", fr(-2.6, 1.62, -0.8), BASE, 60, "standing at the west window, toward the base"),
    ("LbWinE", fr(2.6, 1.62, -0.8), BASE, 60, "standing at the east window, toward the base"),
    ("LbWinWZoom", fr(-2.6, 1.62, -0.8), DOME, 30, "west window, zoomed (right mouse), the dome"),
    ("LbWinEZoom", fr(2.6, 1.62, -0.8), (60.0, 7.0, -20.0), 30, "east window, zoomed, dome to tower"),
    ("LbOutside", fr(6.0, 1.62, 3.0), BASE, 60, "outside the far room's south-east corner (eye 1.6 above its floor): the open view"),
    ("BkDomeNE", (17.0, CAR_Y + 1.62, -86.0), (20.0, -6.0, -125.0), 60, "blockout: from the dome's north-east glass over the rift's south end"),
    ("BkHigh", (40.0, 30.0, -70.0), (0.0, 0.0, -190.0), 60, "blockout: high over the base's north edge, the whole line and rift"),
    ("BkHighN", (-30.0, 25.0, -300.0), (5.0, 0.0, -170.0), 60, "blockout: high from the north-west, back along the line to the base"),
    ("BkRimSpan1", (-12.0, 1.7, -140.0), (0.0, -8.0, -160.0), 60, "blockout: on the west rim at the first void span"),
    ("BkDown1", (2.5, CAR_Y + 1.2, -152.0), (0.5, -30.0, -158.0), 60, "blockout: down from beside the line at mid first span"),
    ("RideE1", (0.5, CAR_Y + 1.62, -120.0), (30.0, -3.0, -128.0), 60, "ride stand-in (no car): east over the rift's first bend"),
    ("RideDown2", (0.0, CAR_Y + 1.62, -152.0), (0.5, -30.0, -158.0), 60, "ride stand-in: straight down at the first void span"),
    ("RideW3", (0.0, CAR_Y + 1.62, -190.0), (-30.0, -5.0, -196.0), 60, "ride stand-in: west across the rift"),
    ("RideFwd4", (0.0, CAR_Y + 1.62, -215.0), (0.0, 1.0, -262.0), 60, "ride stand-in: forward over the second span to the far room"),
    ("RideBack5", (0.0, CAR_Y + 1.62, -245.0), (5.0, 1.0, -95.0), 60, "ride stand-in: back along the line to the base"),
    ("DepthRimW", (-13.0, 1.7, -146.0), (8.0, -15.0, -152.0), 60, "depth section: from the west rim across and down to the far wall"),
    ("DepthAlong", (16.5, 2.2, -112.0), (-2.0, -20.0, -158.0), 60, "depth section: along the rift from its first bend"),
    ("DepthLong", (22.0, 3.5, -112.0), (-12.0, -8.0, -200.0), 60, "depth section: far along the rift, across the fog-range boundary"),
    ("DepthRimE", (17.0, 1.7, -146.0), (-4.0, -20.0, -150.0), 60, "depth section: from the east rim down to the west wall and its ledges"),
    ("LbFromDome", (8.6, CAR_Y + 1.62, -91.0), (0.0, 3.0, FAR_Z), 30, "from the dome's north glass, zoomed: the far room at the line's end"),
]
for name, pos, aim, fov, note in views:
    node(name, "Marker3D", position=V(*pos), script='ExtResource("marker")', aim="true", aim_at=V(*aim),
         fov=f(fov), note=f'"{note}"')

node("Spawn", "Marker3D", position=V(*fr(0, 0, -1.5)), script='ExtResource("marker")', kind='"spawn"',
     aim="true", aim_at=V(*fr(0, 0, 3)))

text = ("; Dev place for rail line v2 (docs/arctic-prep/RAIL_V2.md). Written by author_place.py: edit that.\n"
        "[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n" + "\n".join(subs) + ("\n\n" if subs else "")
        + "\n".join(nodes))
tmp = OUT + ".tmp"
open(tmp, "w").write(text)
os.replace(tmp, OUT)
print("wrote", OUT)
