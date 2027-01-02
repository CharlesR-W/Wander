# What stands where in the Chart loft; read by chart_layout.py. put(name, prop, floor, x, n, yaw, height).
# +Z props: yaw 0 faces south, 180 north, -90 west, 90 east. Rest/sun props the other way round.
C, U, T, R, Q = "props/charting/", "props/furniture/", "props/fittings/", "props/rest/", "props/personal/"; M = "rooms/"
say("1, where I have been")
put("Lectern", T + "lectern", 1, .2, .75, 0); pend("LampLectern", 1, .2, .15, .8, 2.3)
put("StandIndex", M + "chart_stand", 1, .95, 2.45, -18); sheet("10_index", "Sheet10", 1, .95, 2.45, -18, lamp=True)
put("CardIndex", C + "card_index", 1, 2.72, .35, -92)
put("Shelf1", C + "shelf_oak", 1, 2.35, 2.1, -58)
for i, (b, x, h) in enumerate((("science", .0, .09), ("science_2", -.1, .44), ("science", .02, .79), ("personal", -.08, 1.14), ("science_2", .15, 1.49))):
    a_ = math.radians(-58); put(f"Books1{i}", C + "books/books_" + b, 1, 2.35 + x * math.cos(a_) + .15 * math.sin(a_), 2.1 + x * math.sin(a_) - .15 * math.cos(a_), -58, h)
put("Rack1", C + "chart_rack", 1, 2.68, -.85, -88); put("Atlas", C + "atlas_stand", 1, -.95, 2.35, 22)
put("Umbrellas", U + "umbrella_stand", 1, .55, -2.0, 0)

say("2, the same ground")
put("MapChest", C + "map_chest_open", 2, -.1, -1.6, 180); pend("LampChest", 2, -.1, -1.0, .8, 3.4)
put("StandPair", M + "chart_stand_pair", 2, -.1, -2.5, 180); sheet("07_wall", "Sheet07", 2, .42, -2.5, 180); sheet("08_valley", "Sheet08", 2, -.62, -2.5, 180)
put("LightTable", T + "light_table", 2, .7, 2.6, 0); put("Stool2", U + "stool_drafting", 2, .45, 1.75, 30)
put("Darts", Q + "find_darts", 2, -1.0, .35, 155); put("Rack2", C + "chart_rack", 2, -2.15, -2.0, 50)

put("Pile2", M + "chart_pile", 2, 1.1, -2.05, 160)
say("3, print shop")
put("Press", T + "proofing_press", 3, -.15, .45, 195); pend("LampPress", 3, -.1, .3, .7, 3.8)
put("Graver", T + "engraving_bench", 3, .45, -2.1, 180); put("Sink", T + "sink_draining", 3, .2, 2.95, 0)
put("LineSeps", M + "chart_line_seps", 3, -.1, -1.0, 180, 2.66)

say("4, mathematics")
put("Board", C + "board_two_ranges", 4, -.15, -2.15, 180); put("BoardEasel", U + "easel_wide", 4, -.15, -2.15, 180); put("BoardLamp", U + "lamp_blackboard", 4, -.15, -2.15, 180, 2.24)
put("Chair4", U + "armchair_campaign", 4, .2, .55, -12); put("Stool4", U + "stool_drafting", 4, -.85, -.85, 10)
put("SlateGlobe", C + "slate_globe", 4, .75, 2.3, 0); pend("LampGlobe", 4, .55, 1.95, .55, 4.2, 5)
put("Hoist", M + "chart_hoist", 4, 3.02, .9, 20, 5.9)

put("Bin4", M + "chart_bin", 4, -1.22, -1.75, 200); put("Journals4", C + "books/journals_tied", 4, .75, .85, 30); put("Books4", C + "books/books_science_2", 4, 1.0, .45, 200, .0)
say("5, rest")
put("Bed", R + "bed_map_chest", 5, .4, -1.95, 0); put("Coffee", R + "coffee_cloth", 5, .5, 2.95, 180)
put("Rug", Q + "rug", 5, .1, .35, 78); put("Wing", U + "armchair_wing", 5, -.55, .75, -150); put("LampWing", U + "lamp_tripod", 5, -1.25, .3, 118, energy=2.4, light_range=4.5)
over("Bed/Set", "LampBeam", light_energy=2.8); over("Bed/Set", "Glow", light_energy=.28, omni_range=2.0); pend("LampBed", 5, .1, -1.15, .85, 2.0, 5)
pend("LampCoffee", 5, .5, 2.5, .7, 1.6, 5)
put("Side5", U + "side_table", 5, -1.2, 1.5, 20); put("Footstool", U + "footstool", 5, -.95, 1.75, -150)

say("6, two ranges under glass")
put("Relief", C + "glass_relief", 6, 0, 0, 12); put("LampRelief", U + "lamp_tripod", 6, -1.05, -.15, 90, energy=2.6, light_range=4.0, spill=.04)
put("ChalkYes", M + "chart_chalk_yes", 6, -.1, 1.15, 180); put("ChalkNo", M + "chart_chalk_no", 6, 1.15, .1, 90)
pend("Lamp6", 6, .35, 1.9, .6, 1.5, 5)
put("Stereo", C + "stereo_stand", 6, -.9, -2.35, 165); put("Bench6", U + "bench_plain", 6, .5, 2.95, 180)

say("7, looking out")
put("HangMaps", C + "hanging_maps", 7, .1, -2.25, 180); put("HangCords", M + "chart_cords", 7, .1, -2.25, 180, 2.79); pend("LampMaps", 7, .1, -.7, .6, 3.2)
put("Absentee", M + "chart_absentee", 7, .1, -1.3, 30, 2.15)
put("Desk7", C + "reading_desk", 7, -.1, 2.6, 0)
put("Chair7", U + "armchair_campaign", 7, -.35, .55, 190); put("Lamp7", U + "lamp_standard", 7, -1.05, 1.0, 180); put("Darning", Q + "find_darning", 7, .3, .95, 20); put("Books7", C + "books/journals_tied", 7, .3, .45, 70); put("Dip", "props/instruments/dip_circle", 7, .45, 2.7, -12, .75)

say("8, the chart table and what it has cost")
put("Rejected", U + "display_frame_rejected", 8, .1, -1.95, 180); put("ChartTable", C + "chart_table", 8, .2, -.15, 180)
put("BoardLamp8", U + "lamp_blackboard", 8, .1, -1.95, 180, 2.4, energy=1.3); put("LineHigh", M + "chart_line_high", 8, 0, 2.8, 0, 3.05); pend("LampLong", 8, .75, 1.95, 2.3, 3.4, 6, top=4.5)
put("Table8", U + "table_reading_drum", 8, .75, 1.95, 20); put("Copper", C + "copper_plate", 8, .7, 1.85, 150, .78); put("Bin8", M + "chart_bin", 8, 2.6, -1.3, 40)
put("StripLamp", U + "lamp_picture", 8, -3.04, .3, 90, 1.98); put("Strip", M + "chart_strip", 8, -3.06, .3, 90, 4.05)

say("Sheets 1 to 6 climb beside the stairs")
for i, (k, nm) in enumerate((("01_seen", "Sheet01"), ("02_felt", "Sheet02"), ("03_difference", "Sheet03"), ("04_force", "Sheet04"), ("05_crossings", "Sheet05"), ("06_needle", "Sheet06"))):
    x, n, y = wall(i + 1, -1 if i % 2 == 0 else 1, .55, 2.55, .06); sheet(k, nm, i + 1, x, n, y, 1.1, lamp=True)

for f in range(1, 9):                                                             # odd floors: ahead of you as you arrive, north-east; even: passed on the last steps
    if f in (3, 5, 7): x, n, y = wall(f, 1, 2.75, 1.62, .05); put(f"Plate{f}", M + f"chart_plate_{f}", f, x, n, y, 1.62)
    else: put(f"Plate{f}", M + f"chart_plate_{f}", f, -3.3 if f == 1 else -3.36, -.4 if f == 8 else .0, 90, 1.75)
say("Something lit on the ledge where the stair comes up facing the wall")
for f, thing in ((3, C + "slate_hand"), (5, Q + "find_pencils"), (7, Q + "find_mountain_bottle")):
    put(f"Ledge{f}", thing, f, 1.66, 3.27, -29, .93); put(f"LedgeLamp{f}", "parts/lamps/desk_brass", f, 2.02, 3.1, -29, .92, energy=1.1, light_range=2.6)

say("A lit pinboard on the wall faced at each stair foot, and something on the ledge under it")
for f, (thing, yw) in enumerate(((C + "books/books_personal", 0), (C + "slate_hand", 8), (R + "item_tin_night", 20), (C + "books/journals_tied", 25), (R + "item_cup", 40), (C + "books/books_science_2", 0), (Q + "binoculars_sill", 0)), 1):
    sd = -1 if f % 2 else 1; x, n, h, y, rx = lie(f, sd, -2.05, 1.46, .1); put(f"Pins{f}", M + f"chart_pins_{f}", f, x, n, y, h, rx)
    c_ = .44; u = math.radians(rx); put(f"PinsLamp{f}", T + "picture_lamp", f, x + c_ * math.sin(u) * math.sin(math.radians(y)), n - c_ * math.sin(u) * math.cos(math.radians(y)), y, h + c_ * math.cos(u), rx)
    put(f"PinsLedge{f}", thing, f, x - .1 * math.sin(math.radians(y)), n + .1 * math.cos(math.radians(y)), y + yw, .925)

say("Sound")
sub.append('[sub_resource type="BoxShape3D" id="zone"]\nsize = Vector3(7.4, 7.4, 31)\n')
raw("StormBed", "Area3D", P(4, 0, 1.5, 3.1), (LEAN, 0, 0), "res://core/kit/ambient_zone.gd", stream=res(A + "parts/storm/audio/inside_windward.ogg", "AudioStream"), volume_db=-22.0)
body.append('[node name="Shape" type="CollisionShape3D" parent="StormBed"]\nshape = SubResource("zone")\n')
raw("Creak", "AudioStreamPlayer3D", P(6, 0, 0, 2.8), None, None, stream=res("res://assets/shared/audio/ambience/out_creak_mast.ogg", "AudioStream"), volume_db=-20.0, unit_size=2.0, max_distance=9.0, autoplay="true")

E_ = 1.62
SHOTS = [(f"X_Turn{f}", P(f, (1 if f % 2 == 0 else -1) * 1.2, -.75, E_), P(f, (1 if f % 2 == 0 else -1) * 2.45, -2.05, 1.35)) for f in range(1, 8)] + [("V_Arrive5", P(5, 2.1, 1.0, 1.1), P(5, 2.1, 3.4, 1.3)), ("W_Arrive7", P(7, 2.1, 1.9, E_), P(7, 1.8, 3.4, 1.2)), ("T_Stair1", P(1, -2.15, .2, 1.0 + E_), P(1, -3.0, 2.2, 2.9)), ("U_Stair4", P(4, 2.15, -.6, .5 + E_), P(4, 3.2, 1.2, 2.4)), ("A_Enter", P(1, 1.65, -2.5, E_), P(1, .3, 1.5, 1.2)), ("B_Index", P(1, -.9, -.6, E_), P(1, 1.6, 2.0, 1.1)),
 ("C_SameGround", P(2, -1.0, 2.5, E_), P(2, 0, -2.0, .95)), ("D_LightTable", P(2, -.3, .4, E_), P(2, .8, 2.7, .8)),
 ("E_Print", P(3, 1.5, 2.6, E_), P(3, -.3, -1.0, 1.1)), ("F_Graver", P(3, -.9, -1.4, E_), P(3, 1.4, -1.6, 1.1)),
 ("G_Maths", P(4, -1.1, 2.6, E_), P(4, .1, -2.0, 1.3)), ("H_Globe", P(4, -.9, .2, E_), P(4, 1.1, 2.6, .9)),
 ("I_Rest", P(5, 1.3, 2.3, E_), P(5, -.2, -1.6, .8)), ("J_Wing", P(5, 1.0, -.6, E_), P(5, -.8, 1.8, .9)),
 ("K_Glass", P(6, -1.3, 2.4, E_), P(6, .2, -.6, .9)), ("L_Out", P(7, .9, -.9, E_), P(7, -.3, 3.0, 1.0)), ("M_Maps", P(7, 1.1, 2.0, E_), P(7, -.1, -2.0, 1.3)),
 ("N_Chart", P(8, -1.2, 2.8, E_), P(8, .3, -1.2, 1.3)), ("O_Strip", P(8, -1.3, -1.5, E_), P(8, -3.0, .4, 1.6)), ("P_Back", P(8, 2.2, -1.2, E_), P(8, -.4, 2.6, 2.1)),
 ("Q_Up", P(7, -1.5, -2.0, E_), P(8, -2.8, .9, 1.3)), ("R_Down", P(8, -2.0, 2.75, E_), P(7, -2.3, -1.0, .2)), ("S_Hoist", P(5, 2.0, 2.75, E_), P(4, 2.7, .2, 1.0))]
WAY = [P(1, 1.65, -2.3), P(1, .9, -.4)]
for f in range(1, 9):
    s = 1 if f % 2 == 0 else -1                                                  # side of the stair going up
    if f > 1: WAY += [P(f, -s * 2.15, 2.6), P(f, -s * 1.25, 1.9 if f != 5 else 2.4), P(f, s * {5: 1.3, 7: 1.3, 8: 2.0}.get(f, 1.25), -.9)]
    if f < 8: WAY += [P(f, s * 2.15, -1.65)]
WAY += [P(8, 2.5, .6)]
