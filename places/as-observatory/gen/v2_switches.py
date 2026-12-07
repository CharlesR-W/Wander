# ---------------------------------------------------------------- switches
node("TunnelSwitchS", ".", None, inst="switch", props=[f"position = {v(-1.18, -4.8, 75.6)}", "rotation_degrees = Vector3(0, 90, 0)", 'fixture_group = &"obs_tunnel"'])
node("TunnelSwitchN", ".", None, inst="switch", props=[f"position = {v(-1.18, -4.8, 6.2)}", "rotation_degrees = Vector3(0, 90, 0)", 'fixture_group = &"obs_tunnel"'])
node("LobbySwitch", ".", None, inst="switch", props=[f"position = {v(-1.3, -4.8, 4.98)}", "rotation_degrees = Vector3(0, 180, 0)", 'fixture_group = &"obs_lobby"'])

# lobby lights: warm wall lights on E and W walls
for i, (x, rot) in enumerate([(-2.98, -90), (2.98, 90)]):
    node(f"LobbyLight{i}", ".", "Node3D", props=[
        f"position = {v(x, -4.0, 2.0)}", f"rotation_degrees = Vector3(0, {rot}, 0)", 'script = ExtResource("fixture")',
        'kind = "sconce"', "color = Color(1, 0.86, 0.7, 1)", "energy = 1.2", "light_range = 6.0",
        f"shadows = {'true' if i == 0 else 'false'}"], groups=["obs_lobby"])
for i, (x, z, sh) in enumerate([(-1.9, 4.0, True), (1.9, 0.0, False)]):
    node(f"LobbyDown{i}", ".", "Node3D", props=[
        f"position = {v(x, -3.0, z)}", 'script = ExtResource("fixture")', 'kind = "dome"', "color = Color(1, 0.88, 0.74, 1)",
        "energy = 1.0", "light_range = 5.0", f"shadows = {'true' if sh else 'false'}", "dome_diameter = 0.35"], groups=["obs_lobby"])
comb("LobbyBench", ".", True)
box("Seat", "LobbyBench", (-2.7, -5.55, 3.4), (0.4, 0.05, 1.6), "birch")
box("LegS", "LobbyBench", (-2.7, -5.79, 4.1), (0.34, 0.43, 0.05), "steel")
box("LegN", "LobbyBench", (-2.7, -5.79, 2.7), (0.34, 0.43, 0.05), "steel")

