E_ = W/2; 
# --- east wall, front to back: recording instruments ---
put("earth_inductor", E_-.45, 5.9, -90); shot("InductorWide", "earth_inductor", (.5, 1.62, 1.7), (0, 1.0, 0)); shot("InductorClose", "earth_inductor", (.12, 1.45, .75), (0, 1.08, 0))
put("filings_frames", E_-.005, 3.75, -90); shot("Filings", "filings_frames", (.3, 1.6, 1.3), (0, 1.5, 0))
put("strip_recorder", E_-.36, 1.9, -90); shot("StripWide", "strip_recorder", (.6, 1.62, 1.8), (0, .9, 0)); shot("StripClose", "strip_recorder", (.1, 1.5, .85), (0, 1.0, .2))
put("galvanometer_bench", E_-.38, .35-.6, -90); shot("GalvoWide", "galvanometer_bench", (.3, 1.62, 1.6), (0, .85, 0)); shot("GalvoClose", "galvanometer_bench", (-.1, 1.3, .75), (.05, .9, -.05))
put("drum_recorder", E_-.34, -1.75, -90); shot("DrumClose", "drum_recorder", (.15, 1.5, .85), (0, 1.0, 0))
put("barograph", E_-.34, -1.75, -90, y=5) if False else None
put("magnetometer_pier", 3.6, -4.2, -60); shot("MagnetWide", "magnetometer_pier", (.4, 1.62, 2.0), (0, .95, 0)); shot("MagnetClose", "magnetometer_pier", (.25, 1.55, .75), (0, 1.25, 0))
put("iron_tray", 4.95, -2.95, -90); shot("IronTray", "iron_tray", (.1, 1.5, .45), (0, .95, 0))
put("navigators_table", 2.9, 6.9, 180); shot("NavWide", "navigators_table", (.3, 1.62, 1.5), (0, .8, 0)); shot("NavClose", "navigators_table", (-.1, 1.35, .6), (-.1, .8, -.05)); shot("NavForm", "navigators_table", (.35, 1.3, .55), (.3, .8, 0))
put("gravimeter", 1.2, 6.95, 180); shot("Gravimeter", "gravimeter", (.2, 1.4, 1.1), (.15, .6, 0))
box("Shelf", 4.1, .78, 7.3, .9, .03, .3, "oak_joinery_h"); put("barograph", 3.95, 7.3, 180, y=.81); put("dip_circle", 4.33, 7.3, 180, y=.81); shot("BaroDip", "barograph", (-.15, .55, .8), (-.16, .1, 0))
for i, (x, z) in enumerate(((4.5, 5.9), (4.3, 2.6), (4.3, .6), (4.3, -1.6), (3.8, -4.0), (2.6, 6.3))): lamp("pendant_green", f"PendE{i}", x, H, z, drop=1.1)
# --- north end: the Lens room ---
N_ = -D/2
put("survey_camera", 0, -4.3, 0); node("GlassDark", "CSGCylinder3D", position=v(0, .012, -4.3), radius=.79, height=.02, sides=64, material=e(PR+"materials/lens.tres", "Material")); node("SkyGlow", "OmniLight3D", position=v(0, .25, -4.3), light_color="Color(0.55, 0.68, 0.85, 1)", light_energy=.5, light_specular=.0, omni_range=1.6)
shot("CameraWide", "survey_camera", (1.5, 1.62, 3.3), (0, 1.15, 0)); shot("CameraEyepiece", "survey_camera", (.55, 1.72, 1.35), (.05, 1.5, .2)); shot("CameraGlass", "survey_camera", (-1.3, 1.5, .95), (.1, .5, -.1)); shot("CameraArc", "survey_camera", (1.75, 1.62, .55), (.7, 1.2, 0))
put("darkroom_corner", -4.3, N_+.33, 0); shot("DarkroomWide", "darkroom_corner", (.6, 1.62, 2.1), (-.05, 1.15, 0)); shot("DarkroomClose", "darkroom_corner", (.1, 1.55, .75), (-.05, .95, 0)); shot("DarkroomEnlarger", "darkroom_corner", (-.3, 1.55, 1.0), (-.45, 1.3, -.1))
put("drying_line", -.55, N_, 0); shot("DryingWide", "drying_line", (.5, 1.62, 1.9), (0, 1.75, .1)); shot("DryingClose", "drying_line", (.55, 1.66, .85), (.75, 1.78, .19))
put("plate_rack", 2.0, N_+.21, 0); shot("RackWide", "plate_rack", (.4, 1.62, 1.7), (0, .9, 0)); shot("RackClose", "plate_rack", (-.1, 1.5, .75), (-.1, 1.05, 0))
put("stereo_comparator", -W/2+.42, -4.4, 90); shot("ComparatorWide", "stereo_comparator", (.9, 1.62, 1.7), (0, .8, 0)); shot("ComparatorClose", "stereo_comparator", (.0, 1.45, .6), (-.1, .85, 0)); shot("ComparatorSheet", "stereo_comparator", (.5, 1.4, .6), (.5, .7, .03))
for i, (x, z, d) in enumerate(((.9, -2.9, .8), (-.5, -6.6, .9), (2.2, -6.4, 1.0), (-4.4, -4.3, 1.2))): lamp("pendant_green", f"PendN{i}", x, H, z, drop=d)
# --- west side: the Listening room ---
X = -W/2
put("whistler_score", X+.22, -1.25, 90); shot("ScoreWide", "whistler_score", (.5, 1.62, 2.3), (.05, 1.2, 0)); shot("ScoreClose", "whistler_score", (.35, 1.62, .75), (.3, 1.62, -.19)); shot("ScoreRolls", "whistler_score", (-.3, 1.75, .8), (-.3, 1.78, -.19)); shot("ScoreKeys", "whistler_score", (-.15, 1.5, .85), (.05, .85, .05))
put("reel_shelves", X+.28, .75, 90); shot("ReelsWide", "reel_shelves", (.3, 1.62, 2.0), (0, 1.0, 0)); shot("ReelsClose", "reel_shelves", (-.2, 1.6, .7), (-.3, 1.4, .1))
put("tape_machine", X+.36, 2.2, 90); shot("TapeWide", "tape_machine", (.5, 1.62, 1.5), (0, .85, 0)); shot("TapeClose", "tape_machine", (0, 1.55, .62), (0, .95, 0))
put("spectrograph", X+.34, 3.25, 90); shot("SpectroWide", "spectrograph", (-.5, 1.62, 1.5), (0, .85, 0)); shot("SpectroClose", "spectrograph", (.05, 1.5, .55), (.05, .9, 0))
put("receiver_bank", X+.26, 4.95, 90); shot("ReceiverWide", "receiver_bank", (.4, 1.62, 2.1), (0, 1.1, 0)); shot("ReceiverClose", "receiver_bank", (.0, 1.62, .95), (0, 1.5, .2)); shot("ReceiverLog", "receiver_bank", (-.1, 1.45, .95), (-.1, .8, .3))
put("horn_speaker", -4.55, 6.85, 180); node("P_HornSpeakerB", inst=PR+"horn_speaker.tscn", position=v(-3.15, 0, 6.85), rotation_degrees=v(0, 180, 0)); shot("HornsWide", "horn_speaker", (-1.5, 1.62, 3.0), (-.6, 1.2, 0))
put("cabinet_speaker", -1.95, 7.2, 180); shot("Cabinet", "cabinet_speaker", (.4, 1.5, 1.4), (0, .65, 0))
box("GlobeTable", -.8, 0, 7.15, .7, .78, .6, "oak_joinery_v"); put("whistler_globe", -.8, 7.15, 180, y=.78); shot("Globe", "whistler_globe", (.15, .75, .85), (0, .30, 0), 50)
put("listening_chair", -1.9, 2.9, 180); shot("ChairWide", "listening_chair", (1.3, 1.62, 2.0), (.1, .5, .1)); shot("ChairSide", "listening_chair", (1.0, 1.4, .9), (.7, .6, .05))
for i, (x, z, d) in enumerate(((-4.1, -1.3, .8), (-4.0, .9, .9), (-4.1, 2.8, 1.0), (-3.9, 5.1, .9), (-2.6, 5.6, .8), (-.7, 6.5, .9))): lamp("pendant_green", f"PendW{i}", x, H, z, drop=d)
node("Sferics", "AudioStreamPlayer3D", position=v(-4.55, 1.5, 6.4), stream=e(PR+"audio/sferics.ogg", "AudioStream"), autoplay="true", volume_db=-12.0, unit_size=2.0, max_distance=12.0)
node("Chorus", "AudioStreamPlayer3D", position=v(-3.15, 1.5, 6.4), stream=e(PR+"audio/chorus.ogg", "AudioStream"), autoplay="true", volume_db=-14.0, unit_size=2.0, max_distance=12.0)
for i, (x, z) in enumerate(((-3.2, 4.6), (-3.4, 0), (-2.2, -2.2), (2.3, -2.6), (3.6, .6), (3.5, 4.8))): node(f"Way{i+1}", "Marker3D", script=S, position=v(x, 0, z), kind='"waypoint"', order=i+1)
