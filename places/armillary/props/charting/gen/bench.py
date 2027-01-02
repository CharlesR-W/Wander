"""Writes places/arm-props-charting/place.tscn: every charting prop set out in one room, with a wide and a close marker each"""
from kit import *
S = Scene(); E = S.ext_res; M = {}
def mat(k): M[k] = M.get(k) or E("Material", PAL + k + ".tres", k); return M[k]
pl, rm, mk = (E("Script", f"res://core/{p}.gd", i) for p, i in (("place", "place"), ("kit/room", "room"), ("kit/markers", "marker"))); look = E("Environment", PAL + "look_interior.tres", "look")
S.node("ArmPropsCharting", "Node3D", None, script=pl, title='"Armillary: charting props"'); S.node("WorldEnvironment", "WorldEnvironment", ".", environment=look); S.node("Spawn", "Marker3D", ".", position=(0, 0, 3.4), script=mk, kind='"spawn"')
X, Z, HH = 8.2, 5.0, 3.0
S.node("Room", "Node3D", ".", script=rm, size=(2 * X, HH, 2 * Z), floor_material=mat("lino"), wall_material=mat("steel_cream"), ceiling_material=mat("steel_cream"), trim_material=mat("oak_joinery_h"), footstep='"carpet"')
S.node("Probe", "ReflectionProbe", ".", position=(0, 1.7, 0), size=(2 * X + .4, HH + .4, 2 * Z + .4), box_projection=True, interior=True, intensity="0.9", ambient_mode="0")
P = {}; n = 0
def put(name, x, z, ry=0, y=0, path=None, nm=None):
    global n
    p = path or RES + name + ".tscn"; P[p] = P.get(p) or E("PackedScene", p, f"p{len(P)}"); n += 1; S.node(nm or f"{name.split('/')[-1]}_{n}", None, ".", instance=P[p], position=(float(x), float(y), float(z)), rotation_degrees=(0, ry, 0))
N, So, Ea, W = -Z, Z, X, -X
for a in (("board_sash", -6.6, N), ("rejected_maps_wall", -3.4, N), ("board_lift", -.5, N), ("library_steps", .05, N + .75, -12), ("board_two_ranges", 2.3, N), ("board_skin", 4.9, N), ("board_house", 6.6, N),
          ("hanging_maps", 5.9, So, 180), ("ink_shelf", 3.4, So, 180), ("sheets/framed_01_seen", 2.1, So, 180), ("sheets/framed_02_felt", 1.08, So, 180), ("board_wiped", -1.0, So, 180), ("sheets/pinned_08_valley", -2.6, So, 180), ("sheets/pinned_10_index", -3.7, So, 180), ("sheets/pinned_06_needle", -4.8, So, 180), ("sheets/framed_05_crossings", -5.95, So, 180), ("sheets/pinned_03_difference", -7.1, So, 180),
          ("map_chest_open", W + .45, -1.6, 90), ("map_chest", W + .45, -.35, 90), ("chart_rack", W + .30, .75, 90),
          ("copper_plate", W + .45, -.35, 90, .96), ("slate_hand", W + .42, -.86, 70, .96),
          ("shelf_oak", X, 1.55, -90), ("shelf_oak", X, .55, -90), ("shelf_oak", X, -.45, -90), ("ladder_rail", X - .28, .55, -90), ("card_index", X - .25, -2.1, -90),
          ("chart_table", -4.4, -.2), ("stereo_stand", -6.15, .15, 12), ("glass_relief", -1.5, .1), ("slate_globe", .55, .2), ("board_rolling", 2.55, -.6), ("reading_desk", 5.2, .2), ("atlas_stand", 4.9, 2.6, -20), ("books/journals_tied", X - .15, 1.35, -90, 1.84)): put(*a)
for nm, z, y in (("books_science", 1.55, 1.49), ("books_science_2", 1.50, 1.14), ("books_personal", .55, 1.14), ("books_science", .55, 1.49), ("books_science_2", -.40, 1.49), ("books_personal", -.45, .79), ("books_science", 1.55, .79), ("books_science_2", .55, .79), ("books_science", -.45, 1.84), ("books_science_2", .55, 1.84), ("books_personal", 1.55, .44), ("books_science", .55, .44)): put("books/" + nm, X - .215 + .0, z, -90, y)
put("stool", -4.1, .95, 0, path="res://assets/library/models/metal_stool_01/metal_stool_01.gltf"); put("chair", 5.25, .85, 0, path="res://assets/shared/props/reading_chair_walnut.tscn")
for i, (x, z) in enumerate([(x, z) for x in (-6.6, -3.4, -.3, 2.8, 5.9) for z in (-3.1, 3.0)] + [(-1.5, .2), (2.5, .9), (7.0, .5), (-6.7, -.7)]): put("", x, z, 0, HH, LAMP + "pendant_green.tscn", f"Pendant{i}")
def shot(nm, a, b, note="", kind=None): S.node(nm, "Marker3D", ".", position=tuple(float(v) for v in a), script=mk, **(dict(aim=True, aim_at=tuple(float(v) for v in b)) if b else {}), **(dict(kind=f'"{kind}"') if kind else {}), **(dict(note=f'"{note}"') if note else {}))
for nm, a, b in (("RoomWest", (.6, 1.62, 3.6), (-5.5, 1.0, -2.2)), ("RoomEast", (-.4, 1.62, 3.9), (5.5, 1.1, -2.0)),
    ("TableWide", (-3.1, 1.62, 1.75), (-4.5, .95, -.3)), ("TableEye", (-4.55, 1.55, .72), (-4.35, .98, -.2)), ("TablePen", (-3.85, 1.50, .38), (-3.55, 1.02, -.25)), ("TableSeen", (-4.75, 1.58, .55), (-4.85, 1.0, -.05)), ("TableShelf", (-3.9, 1.45, .25), (-3.75, 1.2, -.6)), ("TableEnd", (-2.35, 1.25, .9), (-3.6, .75, -.2)),
    ("StereoStand", (-5.7, 1.60, 1.05), (-6.15, 1.05, .1)), ("RejectsWide", (-3.4, 1.62, -2.6), (-3.4, 1.45, N)), ("RejectsNear", (-3.1, 1.62, -3.9), (-3.4, 1.52, N)),
    ("LiftWide", (.3, 1.62, -1.9), (-.45, 1.4, N)), ("LiftLedge", (-1.0, 1.0, -4.0), (-.5, .55, N)), ("SashWide", (-6.2, 1.62, -2.3), (-6.6, 1.5, N)), ("TwoRanges", (2.1, 1.62, -3.2), (2.3, 1.55, N)), ("TwoRangesLedge", (1.55, 1.4, -4.35), (1.1, .99, N)), ("SkinHouse", (5.6, 1.62, -2.9), (5.7, 1.5, N)), ("RollingFace", (2.1, 1.62, 1.2), (2.55, 1.3, -.6)), ("RollingBack", (3.1, 1.62, -2.4), (2.55, 1.35, -.6)), 
    ("Chests", (-6.4, 1.62, .4), (W + .5, .75, -1.2)), ("ChestDrawer", (-6.75, 1.55, -1.35), (W + .85, .72, -1.6)), ("Copper", (W + 1.15, 1.45, -.2), (W + .45, .98, -.35)), ("Rack", (-6.5, 1.50, 1.1), (W + .3, .75, .75)),
    ("Hanging", (5.9, 1.62, 2.6), (5.9, 1.55, So)), ("InkShelf", (3.3, 1.60, 3.85), (3.4, 1.35, So)), ("FramedPair", (1.6, 1.62, 3.5), (1.6, 1.5, So)), ("SouthMaps", (-3.9, 1.62, 2.6), (-4.4, 1.45, So)), ("WipedBoard", (-.9, 1.62, 3.4), (-1.0, 1.5, So)),
    ("DeskWide", (6.1, 1.62, 1.75), (5.1, .8, .1)), ("DeskClose", (5.15, 1.35, .68), (5.2, .78, .2)), ("LibraryWall", (5.9, 1.62, -.6), (X, 1.25, .6)), ("BooksOwn", (X - .95, 1.5, .55), (X, 1.24, .55)), ("BooksScience", (X - .95, 1.6, 1.5), (X, 1.45, 1.55)), ("CardIndex", (6.75, 1.60, -1.6), (X - .4, .9, -2.0)), ("CardClose", (7.15, 1.50, -2.0), (X - .62, .95, -2.1)),
    ("Atlas", (4.6, 1.66, 3.3), (4.9, 1.05, 2.55)), ("ReliefWide", (-.5, 1.62, 1.5), (-1.5, 1.05, .1)), ("ReliefClose", (-1.45, 1.62, .75), (-1.5, 1.1, .1)), ("Globe", (1.15, 1.55, 1.25), (.55, .95, .2))): shot("Shot" + nm, a, b)
for i, (x, z) in enumerate(((-2.7, 2.0), (-7.2, 2.3), (-7.0, -.6), (-6.4, -2.6), (-3.4, -3.0), (.4, -3.0), (2.4, -2.6), (6.6, -3.0), (6.7, -.9), (6.9, 2.0), (3.0, 3.6), (0, 2.4))): shot(f"Wp{i:02d}", (x, 0, z), None, kind="waypoint")
open(ROOT + "/places/arm-props-charting/place.tscn", "w").write(S.text())
