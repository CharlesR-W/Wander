# ---------------------------------------------------------------- root
N('[node name="Observatory" type="Node3D"]')

# ---------------------------------------------------------------- tunnel
node("Tunnel", ".", "Node3D", props=[
    f"position = {v(0, -6, 40.8)}", 'script = ExtResource("room")',
    f"size = {v(2.4, 2.8, 71.0)}", "thickness = 0.3", 'skip_walls = "ns"', "has_floor = false",
    'openings = [{"wall": "e", "at": 0.2, "w": 2.0, "h": 2.4, "frame": true}]',
    'wall_material = ExtResource("ribbed")', 'ceiling_material = ExtResource("steel")',
    'trim_material = ExtResource("galv")', "baseboard_height = 0.12", 'footstep = "tile"'])
comb("TunnelFloor", ".", True, extra=['metadata/footstep = "tile"'])
box("Slab", "TunnelFloor", (0, -6.15, 40.8), (2.4, 0.3, 71.0), "rubber")
# portal frames every 3 m (white steel), cable tray and conduit (galvanised)
comb("TunnelFrames", ".", False)
for k in range(24):
    z = 75.3 - 3 * k
    if 39.9 < z < 42.1: continue
    box(f"PostW{k}", "TunnelFrames", (-1.16, -4.65, z), (0.08, 2.7, 0.12), "steel")
    if not (39.5 < z < 42.5):
        box(f"PostE{k}", "TunnelFrames", (1.16, -4.65, z), (0.08, 2.7, 0.12), "steel")
    box(f"Head{k}", "TunnelFrames", (0, -3.26, z), (2.4, 0.12, 0.12), "steel")
comb("TunnelFelt", ".", False)
for side, x in (("W", -1.19), ("E", 1.19)):
    if side == "W":
        box("FeltW", "TunnelFelt", (x, -5.45, 40.8), (0.02, 1.1, 70.9), "felt")
    else:
        box("FeltE1", "TunnelFelt", (x, -5.45, 22.55), (0.02, 1.1, 34.5), "felt")
        box("FeltE2", "TunnelFelt", (x, -5.45, 59.25), (0.02, 1.1, 34.1), "felt")
    if side == "W": box("CapW", "TunnelFelt", (x * 1.003, -4.89, 40.8), (0.03, 0.03, 70.9), "galv")
    else:
        box("CapE1", "TunnelFelt", (x * 1.003, -4.89, 22.55), (0.03, 0.03, 34.5), "galv")
        box("CapE2", "TunnelFelt", (x * 1.003, -4.89, 59.25), (0.03, 0.03, 34.1), "galv")
comb("TunnelServices", ".", False)
box("Tray", "TunnelServices", (0.72, -3.42, 40.8), (0.42, 0.03, 70.6), "galv")
box("TrayLipW", "TunnelServices", (0.51, -3.38, 40.8), (0.02, 0.08, 70.6), "galv")
box("TrayLipE", "TunnelServices", (0.93, -3.38, 40.8), (0.02, 0.08, 70.6), "galv")
for i, (x, y) in enumerate([(-1.1, -3.55), (-1.1, -3.65)]):
    cyl(f"Conduit{i}", "TunnelServices", (x, y, 40.8), 0.022, 70.6, "galv", sides=8,
        extra=["rotation_degrees = Vector3(90, 0, 0)"])
# lights: a panel every 6 m between the frames
for k in range(12):
    z = 73.8 - 6 * k
    node(f"TunnelLight{k}", ".", "Node3D", props=[
        f"position = {v(0, -3.2, z)}", 'script = ExtResource("fixture")', "color = Color(0.92, 0.95, 1, 1)",
        "energy = 0.75", "light_range = 4.2", "panel_size = Vector2(0.22, 1.2)",
        f"shadows = {'true' if k in (0, 6, 11) else 'false'}", "source_glow = 0.8",
        ] + (['hum = ExtResource("hum")', "hum_db = -32.0"] if k == 5 else []), groups=["obs_tunnel"])
for k in range(12):
    pass
# halfway alcove (east, z 41 local = -43 master): bench + glazed panel onto raw ice
node("Alcove", ".", "Node3D", props=[
    f"position = {v(2.3, -6, 41.0)}", 'script = ExtResource("room")', f"size = {v(1.6, 2.4, 2.4)}",
    "thickness = 0.3", 'skip_walls = "w"',
    'openings = [{"wall": "e", "at": 0.0, "w": 1.6, "h": 1.5, "sill": 0.55, "frame": true}]',
    'floor_material = ExtResource("rubber")', 'wall_material = ExtResource("ribbed")',
    'ceiling_material = ExtResource("steel")', 'trim_material = ExtResource("galv")', 'footstep = "tile"'])
comb("AlcoveBench", ".", True)
box("Seat", "AlcoveBench", (2.62, -5.55, 41.0), (0.42, 0.05, 1.9), "birch")
box("LegN", "AlcoveBench", (2.62, -5.79, 40.2), (0.36, 0.43, 0.05), "steel")
box("LegS", "AlcoveBench", (2.62, -5.79, 41.8), (0.36, 0.43, 0.05), "steel")
# the ice beyond the glass: a raw face 0.35 behind the pane, lit from the reveal
box("IcePane", ".", (3.25, -4.7, 41.0), (0.02, 1.5, 1.6), "glass", extra=["use_collision = true"])
box("IceFace", ".", (3.95, -4.6, 41.0), (0.5, 2.4, 2.8), "ice")
node("AlcoveIceLamp", ".", "Node3D", props=[
    f"position = {v(3.55, -4.08, 41.0)}", 'script = ExtResource("fixture")',
    'kind = "bulb"', "cord = 0.08", "color = Color(0.85, 0.93, 1, 1)", "energy = 0.6", "light_range = 2.5", "shadows = false"])
node("AlcoveLight", ".", "Node3D", props=[
    f"position = {v(2.3, -3.6, 41.0)}", 'script = ExtResource("fixture")', 'kind = "dome"',
    "color = Color(1, 0.93, 0.82, 1)", "energy = 0.7", "light_range = 4.0", "shadows = false", "dome_diameter = 0.3"])
node("AlcoveVent", ".", "AudioStreamPlayer3D", props=[
    f"position = {v(1.25, -5.7, 43.5)}", 'stream = ExtResource("windmuff")', "volume_db = -14.0",
    "unit_size = 2.0", "max_distance = 14.0", "autoplay = true"])
box("AlcoveVentGrille", ".", (1.17, -5.7, 43.5), (0.02, 0.2, 0.5), "galv")

# ---------------------------------------------------------------- lobby
node("Lobby", ".", "Node3D", props=[
    f"position = {v(0, -6, 2)}", 'script = ExtResource("room")', f"size = {v(6, 3, 6)}", "thickness = 0.3",
    "has_ceiling = false",
    'openings = [{"wall": "s", "at": 0.0, "w": 2.0, "h": 2.4, "frame": true}]',
    'floor_material = ExtResource("concfloor")', 'wall_material = ExtResource("concrete")',
    'trim_material = ExtResource("galv")', 'footstep = "concrete"'])
comb("LobbyCeiling", ".", True)
box("Slab", "LobbyCeiling", (0, -2.85, 2), (6.6, 0.3, 6.6), "steel")
cyl("Hole", "LobbyCeiling", (0, -2.85, HZ), 1.5,  # wider than the drum bore: no coplanar faces
    0.5, "steel", op=SUB, sides=48)

