E_, N_ = W/2, -D/2
# --- north end: the Lens room ---
put("floor_glass", -4.4, -6.2); shot("GlassWide", "floor_glass", (.9, 1.62, 2.3), (0, .3, 0)); shot("GlassDown", "floor_glass", (.1, 1.62, .95), (0, .05, .05)); shot("GlassCard", "floor_glass", (.75, 1.35, 1.45), (.72, .62, .68))
put("survey_camera", -.9, -6.2, src=IN); put("floor_glass_insert", -.9, -6.2); put("floor_glass_rail", -.9, -6.2); shot("RailWide", "floor_glass_rail", (1.6, 1.62, 3.0), (0, .7, 0)); shot("InsertDown", "floor_glass_insert", (.62, 1.55, 1.1), (.15, .05, .1))
put("eyepiece_station", 2.2, -7.6); shot("EyeWide", "eyepiece_station", (1.1, 1.62, 1.9), (.1, .85, 0)); shot("EyeClose", "eyepiece_station", (.35, 1.5, .75), (.12, 1.05, -.2)); shot("EyeDesk", "eyepiece_station", (.45, 1.42, .45), (.47, .8, -.1))
# --- the Helm ---
put("forty_dials", 4.9, -4.6, -62); shot("DialsWide", "forty_dials", (.5, 1.62, 3.0), (0, 1.25, .1)); shot("DialsSeat", "forty_dials", (0, 1.3, 1.5), (0, 1.45, 0)); shot("DialsMiddle", "forty_dials", (-.25, 1.6, 1.05), (-.55, 1.62, .05)); shot("DialsTape", "forty_dials", (.13, 1.25, .62), (.12, 1.1, -.03)); shot("DialsDesk", "forty_dials", (.05, 1.5, .85), (.05, .85, .1))
CH = "res://places/armillary/props/charting/"
# --- the Chart loft, east wall ---
put("sink_draining", E_-.285, .2, -90); shot("SinkWide", "sink_draining", (.7, 1.62, 2.0), (0, .95, .2)); shot("SinkClose", "sink_draining", (-.1, 1.6, .95), (.1, .9, .25))
put("engraving_bench", E_-.62, 2.5, -90); shot("EngraveWide", "engraving_bench", (.7, 1.62, 1.9), (0, .85, 0)); shot("EngraveClose", "engraving_bench", (.1, 1.45, .7), (0, .88, 0))
put("light_table", E_-.55, 4.5, -90); shot("LightTable", "light_table", (.6, 1.62, 1.7), (0, .8, 0)); shot("LightSheet", "light_table", (0, 1.6, .55), (0, .88, 0))
put("proofing_press", 2.9, .6, -60); shot("PressWide", "proofing_press", (.9, 1.62, 2.0), (0, .85, 0)); shot("PressClose", "proofing_press", (.3, 1.5, .8), (0, .9, 0))
# --- the Listening room, west wall ---
WX = -E_; put("weather_door", WX-.015, 3.4, 90); put("weather_platform", WX-.015, 3.4, 90); put("storm_coat", WX, 4.95, 90)
shot("WeatherWide", "weather_door", (.7, 1.62, 3.2), (-.5, 1.1, 0)); shot("DoorClose", "weather_door", (.25, 1.5, 1.25), (0, 1.2, 0)); shot("Coat", "storm_coat", (.35, 1.55, 1.7), (0, 1.15, .1)); shot("Platform", "weather_platform", (.25, 1.62, -.30), (-.1, .7, -1.6), 75)
node("OutLight", "OmniLight3D", position=v(WX-1.1, 2.7, 3.7), light_color="Color(1, 0.85, 0.69, 1)", light_energy=5.0, omni_range=5.0)
# --- a landing, along the south wall ---
SZ = D/2; L = lambda n, x, y=0, **k: put(n, x, SZ, 180, y, **k)
L("landing_bench", -4.4); L("landing_hook", -3.35); L("car_indicator_middle", -4.75, 1.62); L("car_indicator_inner", -4.15, 1.62); L("call_lever", -2.62, 1.2); L("landing_shelf", -2.15); L("landing_timetable", -5.55, 1.5)
shot("LandingWide", "landing_bench", (-.9, 1.62, 3.0), (-.7, 1.1, 0)); shot("Indicators", "car_indicator_middle", (-.3, .02, .85), (-.3, 0, 0)); shot("Hook", "landing_hook", (.15, 1.5, 1.35), (0, 1.25, .05)); shot("LeverShelf", "call_lever", (-.25, .25, .95), (-.25, 0, 0)); shot("Timetable", "landing_timetable", (0, .05, .75), (0, 0, 0))
for i, k in enumerate(("stores", "long_room", "chart_loft", "lens_room", "helm", "listening_room")): L("plate_"+k, -.95+.56*(i%3)-.0, 1.72-.28*(i//3))
shot("Plates", "plate_long_room", (0, -.1, 1.1), (0, -.14, 0))
# --- a car, same wall ---
L("car_handle", 1.55, 1.25); L("car_lamp", 2.05, 1.35); L("car_shelf", 2.75, .78); L("car_net", 3.6, 1.55); put("car_strap", 3.6, SZ-.45, 180, 2.35); put("car_rug", 2.8, SZ-.95, 180); box("StrapBar", 3.6, 2.35, SZ-.45, .8, .03, .1, "steel_rib", "false")
shot("CarWide", "car_shelf", (-.2, .84, 2.7), (0, .2, 0)); shot("CarShelf", "car_shelf", (.15, .62, .75), (0, .08, .1)); shot("CarRug", "car_rug", (0, 1.62, 1.1), (0, 0, 0)); shot("CarNet", "car_net", (-.1, .05, 1.1), (0, .1, 0)); shot("CarLamp", "car_lamp", (.45, .1, .7), (.05, -.02, .1))
# --- the rest ---
put("map_frame", -3.9, -2.6, 20); c20, s20 = math.cos(math.radians(20)), math.sin(math.radians(20)); put("hanging_maps", -3.9+.03*s20, -2.6+.03*c20, 20, src=CH); shot("MapFrame", "map_frame", (.5, 1.62, 3.2), (0, 1.2, 0))
put("board_feet", -3.3, .9, 35); c35, s35 = math.cos(math.radians(35)), math.sin(math.radians(35)); put("board_skin", -3.3, .9, 35, src=CH); put("board_lamp", -3.3-.03*s35*0, .9, 35, 2.22); shot("BoardLamp", "board_feet", (.7, 1.62, 2.4), (0, 1.35, 0))
put("lectern", -.7, -2.0, 20); shot("Lectern", "lectern", (.25, 1.62, 1.15), (0, 1.0, 0)); shot("LecternWide", "lectern", (.8, 1.62, 1.9), (0, .7, 0))
put("standard_lamp", 5.9, 6.6, -90); put("two_altimeters", E_, 7.4, -90, 1.5); put("picture_lamp", E_, 7.4, -90, 1.84); shot("Altimeters", "two_altimeters", (-.1, .05, .95), (0, .03, 0)); shot("StandardLamp", "standard_lamp", (-.1, 1.5, 2.0), (0, .9, 0))
for i, (x, z, d) in enumerate(((-3.1, -4.4, .9), (-5.7, -7.6, .9), (.4, -4.3, .8), (1.0, -7.8, .8), (3.2, -6.4, .9), (2.6, -3.0, 1.0), (5.6, .2, .9), (5.4, 2.6, 1.0), (2.7, 1.2, 1.0), (-4.6, 4.2, .8), (-4.3, 7.5, .8), (-2.4, 7.5, .8), (.2, 7.4, .8), (2.9, 7.4, .9), (-1.2, -.8, .9), (-3.0, -.6, .8))): lamp("pendant_green", f"PendN{i}", x, H, z, drop=d)
for i, (x, z) in enumerate(((-.8, 6.4), (-4.6, 5.9), (-4.6, 3.3), (-1.2, 2.6), (1.0, -1.4), (2.6, -4.6), (-2.6, -4.2), (1.2, 2.6), (4.2, 3.2), (3.4, 6.8))): node(f"Way{i+1}", "Marker3D", script=S, position=v(x, 0, z), kind='"waypoint"', order=i+1)
