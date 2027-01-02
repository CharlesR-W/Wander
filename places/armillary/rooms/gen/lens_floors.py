AMBIENT = 0.085
SUBS = ['[sub_resource type="CylinderShape3D" id="zone"]\nheight = 31.0\nradius = 3.9\n']
EDITABLE = []
I, FI, FU, CH, PE, RE, LA = "props/instruments/", "props/fittings/", "props/furniture/", "props/charting/", "props/personal/", "props/rest/", "parts/lamps/"
def lamp(name, kind, f, x, d, h, yaw, e, r, **k): put(name, LA + kind, f, x, d, h, yaw, energy=e, light_range=r, **k)

note("Floor 1: the floor glass, alone, and the ground under it")
put("FloorGlass", FI + "floor_glass", 1, 0.0, 0.08)
lamp("LampGlass", "bulkhead_caged", 1, 3.3, 0.75, 1.75, 90, 0.22, 3.6)

note("Floor 2: the survey camera over its own glass")
CAM = (-0.38, -0.62)
put("SurveyCamera", I + "survey_camera", 2, *CAM, yaw=180)
put("CameraGlass", FI + "floor_glass_insert", 2, *CAM, yaw=180)
lamp("LampCamera", "pendant_green", 2, 0.95, 0.9, 2.66, 0, 2.6, 4.6, drop=0.5, spill=0.03)
put("Gravimeter", I + "gravimeter", 2, 2.0, 2.4, yaw=-40)

note("Floor 3: the camera's eyepiece, and the plates it has taken")
put("Eyepiece", FI + "eyepiece_station", 3, 0.25, -1.9, yaw=180)
put("PlateRack", I + "plate_rack", 3, -0.55, 2.75, yaw=0)
lamp("LampNegative", "desk_brass", 3, -0.3, 2.9, 1.3, 0, 1.6, 2.5, spill=0.0)
lamp("LampPlates", "pendant_green", 3, -0.5, 1.7, 2.66, 0, 1.5, 3.8, drop=0.35, spill=0.03)
lamp("LampEyepiece", "pendant_green", 3, 0.1, -1.1, 2.66, 0, 1.9, 3.6, drop=0.8, spill=0.03)

note("Floor 4: the darkroom. Ruby light only")
put("Darkroom", I + "darkroom_corner", 4, 0.55, 2.35, yaw=0)

put("TieChair", PE + "tie_chair", 4, -1.0, -0.5, yaw=150)
put("Knock", "rooms/lens_card_knock", 4, 0.98, 1.6, 1.0, yaw=0)

note("Floor 5: the stereo comparator, and the prints drying behind it")
put("Comparator", I + "stereo_comparator", 5, 0.35, -0.9, yaw=0)
put("DryingFrame", FU + "display_frame_drying", 5, -0.6, 2.4, yaw=14)
lamp("LampComparator", "pendant_green", 5, 0.45, -0.5, 2.66, 0, 2.4, 3.6, drop=1.05, spill=0.03)
lamp("LampPrints", "pendant_green", 5, -0.35, 1.85, 2.66, 0, 1.7, 4.0, drop=0.35, spill=0.03)

note("Floor 6: a chair at the slot, for watching the rain go past")
put("Rug", PE + "rug", 6, -0.55, 1.7, 0.0, yaw=20)
put("Chair", FU + "armchair_wing", 6, -0.15, 1.2, yaw=205)
put("SideTable", FU + "side_table", 6, 0.75, 1.55, yaw=200)
put("LampTripod", FU + "lamp_tripod", 6, 0.75, 0.75, yaw=243, energy=2.6)
put("Footstool", FU + "footstool", 6, -0.6, 2.25, yaw=25)
put("Filings", I + "filings_frames", 6, 3.3, -0.2, 0.0, yaw=-90)

note("Floor 7: the navigator's table, and a bedroll under the stair")
put("NavTable", I + "navigators_table", 7, 0.2, -0.7, yaw=0)
put("NavStool", FU + "stool_drafting", 7, 0.1, 0.25, yaw=30)
lamp("LampNav", "pendant_green", 7, 0.2, -0.55, 2.66, 0, 2.3, 3.4, drop=1.05, spill=0.03)
put("Bedroll", RE + "bedroll_rolled", 7, -2.2, 2.4, yaw=80)
put("BedrollCrate", "props/stores/crate_small", 7, -1.55, 2.75, yaw=15)
lamp("LampBedroll", "desk_brass", 7, -1.55, 2.75, 0.28, 35, 1.2, 2.8, spill=0.0)

note("Floor 8: the wiped board; then flask and stones by the door to the Inner car")
put("Board", CH + "board_wiped", 8, -0.3, -1.4, yaw=180)
put("Easel", FU + "easel_small", 8, -0.3, -1.4, yaw=180)
put("LampBoard", FU + "lamp_blackboard", 8, -0.3, -1.4, 2.06, yaw=180, energy=1.3, spill=0.05)
put("Bench", FU + "bench_plain", 8, 1.25, 2.45, yaw=-15)
put("Stones", PE + "find_stones", 8, 1.6, 2.38, 0.47, yaw=-15)
put("Flask", RE + "coffee_flask", 8, 0.1, 2.5, yaw=10)
put("LampStandard", FU + "lamp_standard", 8, 2.3, 2.45, yaw=0, energy=1.2)

put("Umbrellas", FU + "umbrella_stand", 8, 2.75, -0.75)
put("Clocks", PE + "clocks", 7, 3.36, -0.35, 1.75, yaw=-90)
lamp("LampFilings", "pendant_green", 6, 2.3, -1.9, 2.66, 0, 1.2, 3.6, drop=0.3, spill=0.03)

note("Enamel plates, one per floor, on the wall over the stair you came up by")
put("Plate1", "rooms/lens_plate_1", 1, -3.3, 0.55, 1.75, yaw=90)
for f in range(2, 9):
    a = -1 if f % 2 == 0 else 1
    put(f"Plate{f}", f"rooms/lens_plate_{f}", f, a*3.38, 0.8, 1.75, yaw=-90*a)

note("Entrance: a lamp and a stool at the glass")
put("LampEntrance", FI + "standard_lamp", 1, 2.15, 0.72, yaw=200)
put("StoolGlass", FU + "stool_drafting", 1, 1.45, 0.72, yaw=20)

note("Something lit on the ledge at the top of each stair that comes up on the blind side")
L = (1.5, 3.36, 0.92, -29); Q = (1.95, 3.1, 0.92, -29)                    # the wainscot's wide ledge, north-east
for f, thing in ((3, I + "barograph"), (5, I + "dip_circle"), (7, PE + "find_coffee_rings")):
    put(f"Ledge{f}", thing, f, *L)
    lamp(f"LampArrive{f}", "desk_brass", f, *Q, 0.9, 2.4, spill=0.0)
put("Coat", FU + "coat_rail", 2, 0.3, 3.1)

# The lamps near the slot would show as bare white balls in the glass of the floor below: no highlights from them.
for n in ("LampPlates", "LampEyepiece", "LampPrints", "LampComparator", "LampNav"): EDITABLE.append(n); child(n + "/Head/Light/Pool", light_specular=0.0)
for n in ("LampNegative", "LampBedroll", "LampArrive3", "LampArrive5", "LampArrive7"): EDITABLE.append(n); child(n + "/Light/Pool", light_specular=0.0)

def SOUND():
    z = use("res://core/kit/ambient_zone.gd", "Script"); a = use("parts/storm/audio/inside_windward.ogg", "AudioStream"); c = use("res://assets/shared/audio/ambience/out_creak_mast.ogg", "AudioStream")
    return f'''[node name="StormBed" type="Area3D" parent="."]
position = {axis(14.8)}
rotation_degrees = Vector3({LEAN-90:.2f}, 0, 0)
script = ExtResource("{z}")
stream = ExtResource("{a}")
volume_db = -21.0

[node name="Shape" type="CollisionShape3D" parent="StormBed"]
shape = SubResource("zone")

[node name="Creak" type="AudioStreamPlayer3D" parent="."]
position = {P(4, 2.6, -1.0, 2.2)}
stream = ExtResource("{c}")
volume_db = -20.0
unit_size = 2.0
max_distance = 9.0
autoplay = true'''

# name, floor, x, d, h, aim floor, x, d, h, fov ; walk order is bottom to top
SHOTS = [
 ("01_floor_glass", 1, 1.25, -0.85, 1.62, 1, -0.1, 0.2, 0.0, 70),
 ("02_survey_camera", 2, 1.2, 2.6, 1.62, 2, -0.3, -0.8, 1.0, 65),
 ("03_eyepiece", 3, 1.2, 0.3, 1.62, 3, -0.4, -2.0, 0.8, 65),
 ("04_plates", 3, 0.7, 0.3, 1.62, 3, -0.6, 2.8, 1.2, 65),
 ("05_darkroom", 4, -0.7, -0.9, 1.62, 4, 0.5, 2.5, 1.1, 65),
 ("06_comparator", 5, -0.9, -2.4, 1.62, 5, 0.1, 1.5, 1.0, 70),
 ("07_slot_chair", 6, 1.2, -1.4, 1.62, 6, -0.6, 2.4, 1.0, 65),
 ("08_navigator", 7, 0.9, 2.5, 1.62, 7, 0.0, -1.0, 0.8, 65),
 ("09_bedroll", 7, -0.6, 1.3, 1.5, 7, -2.3, 2.5, 0.4, 60),
 ("10_board", 8, 0.5, 1.9, 1.62, 8, -0.4, -1.6, 1.4, 65),
 ("11_flask_stones", 8, -0.6, 0.6, 1.62, 8, 1.3, 2.7, 0.5, 65),
 ("20_well_down", 5, 2.1, -2.35, 1.62, 4, 2.0, 1.1, 0.3, 75),
 ("21_well_up", 1, -1.2, -1.5, 1.4, 2, -2.3, 1.6, 2.4, 75),
 ("23_arrive_7", 7, 1.0, 1.9, 1.62, 7, 1.7, 3.2, 1.0, 65),
 ("24_arrive_2", 2, -1.4, 1.3, 1.62, 2, 1.0, 3.0, 0.9, 70),
 ("22_arrival_plate", 5, 1.2, -0.6, 1.62, 5, 3.3, 1.0, 1.6, 70),
]
S = 1
WAY = [(1, 2.5, -1.15), (1, -0.3, -1.3), (1, -2.1, -1.35)]
for f in range(2, 9):
    a = -1 if f % 2 == 0 else 1                                          # side of arrival: west on even floors
    WAY += [(f, a*2.0, 2.3), (f, -a*1.25, -0.2 if f != 2 else 0.9)]
    if f < 8: WAY += [(f, -a*2.1, -2.15)]
WAY += [(8, 2.5, 0.3)]
