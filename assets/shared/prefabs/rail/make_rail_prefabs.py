#!/usr/bin/env python3
"""Writes the rail kit's prefab scenes (docs/recipes/rail-ride.md). Edit the numbers here and re-run:
    python3 assets/shared/prefabs/rail/make_rail_prefabs.py
  inspection_car.tscn  the open motor inspection car (core/kit/rail/line_car.gd)
  halt.tscn            a halt (core/kit/rail/rail_halt.gd builds it from its exports)
  rail_line.tscn       an empty RailLine (set line_file)
  telegraph_pole.tscn  timber pole, crossarm, four insulators (the RailLine strings the wires)
  buffer_stop.tscn     timber beam on raked rail struts; the beam faces +Z
  signal.tscn          a semaphore signal, arm at danger, on a 5 m post
Origins: the car at its deck, the others on the track centre / ground as noted in each summary.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
RES = "res://assets/shared/prefabs/rail"
MAT = {k: f"{RES}/materials/{k}.tres" for k in (
    "car_paint", "car_rust", "car_timber", "black_iron", "timber", "white_paint", "red_paint", "rail_rust", "lamp_glass", "roof_iron")}
AUD = {k: f"{RES}/audio/{k}.ogg" for k in (
    "rail_engine_loop", "rail_roll_loop", "rail_clack", "rail_clack_b", "rail_brake", "rail_start", "rail_lever")}


class Scene:
    def __init__(self, root_name, root_type, script=None, meta=None):
        self.ext, self.sub, self.nodes = [], [], []
        self._ids = {}
        self.root = root_name
        head = f'[node name="{root_name}" type="{root_type}"]\n'
        if script:
            head += f'script = ExtResource("{self.res("Script", script)}")\n'
        for k, v in (meta or {}).items():
            head += f'metadata/{k} = {v}\n'
        self.nodes.append(head)

    def res(self, typ, path):
        if path not in self._ids:
            i = f"r{len(self._ids)}"
            self._ids[path] = i
            self.ext.append(f'[ext_resource type="{typ}" path="{path}" id="{i}"]')
        return self._ids[path]

    def sub_res(self, typ, props):
        i = f"s{len(self.sub)}"
        body = "".join(f"{k} = {v}\n" for k, v in props.items())
        self.sub.append(f'[sub_resource type="{typ}" id="{i}"]\n{body}')
        return f'SubResource("{i}")'

    def node(self, name, typ, parent=".", props=None):
        body = f'[node name="{name}" type="{typ}" parent="{parent}"]\n'
        for k, v in (props or {}).items():
            body += f"{k} = {v}\n"
        self.nodes.append(body)

    def mesh(self, name, kind, size, pos, mat, parent=".", rot=None, shadow=True):
        if kind == "box":
            m = self.sub_res("BoxMesh", {"size": v3(size)})
        else:   # cyl: size = (radius, height[, bottom radius])
            r, h = size[0], size[1]
            rb = size[2] if len(size) > 2 else r
            m = self.sub_res("CylinderMesh", {"top_radius": r, "bottom_radius": rb, "height": h, "radial_segments": 10, "rings": 1})
        props = {"position": v3(pos), "mesh": m, "material_override": mat if mat.startswith("SubResource") else f'ExtResource("{self.res("Material", mat)}")'}
        if rot:
            props["rotation_degrees"] = v3(rot)
        if not shadow:
            props["cast_shadow"] = 0
        self.node(name, "MeshInstance3D", parent, props)

    def box_col(self, name, size, pos, parent=".", rot=None, disabled=False):
        sh = self.sub_res("BoxShape3D", {"size": v3(size)})
        props = {"position": v3(pos), "shape": sh}
        if rot:
            props["rotation_degrees"] = v3(rot)
        if disabled:
            props["disabled"] = "true"
        self.node(name, "CollisionShape3D", parent, props)

    def audio(self, name, stream, pos, db, unit=4.0, extra=None):
        props = {"position": v3(pos), "stream": f'ExtResource("{self.res("AudioStream", stream)}")', "volume_db": db, "unit_size": unit}
        props.update(extra or {})
        self.node(name, "AudioStreamPlayer3D", ".", props)

    def write(self, fname):
        out = "[gd_scene format=3]\n\n" + "\n".join(self.ext) + "\n\n" + "\n".join(self.sub) + "\n" + "\n".join(self.nodes)
        (HERE / fname).write_text(out)
        print("wrote", HERE / fname)


def v3(t):
    return "Vector3(%s)" % ", ".join(f"{float(c):g}" for c in t)


def M(k):
    return MAT[k]


# ---------------------------------------------------------------- the car
def car():
    s = Scene("InspectionCar", "StaticBody3D", "res://core/kit/rail/line_car.gd", {
        "summary": '"Open motor inspection car for a RailLine (line_car.gd): 1.72 x 3.44 m deck 0.5 m over the rail head, '
                   'olive paint, canopy on four posts, rail-side gates that open toward a halt platform, levers at both ends '
                   '(Control = toward increasing s, ControlBack), engine/roll/joint/brake sounds, tunnel lamps. Origin = deck; set `line`."',
        "footstep": '"metal"'})
    W, L = 0.86, 1.72
    G = 0.8          # half-width of the side gates (1.6 m: the walk navmesh erodes 0.5 m each side)
    # collision: deck, end walls, side rails with gate gaps, gate blocks (toggled by the script)
    s.box_col("Deck", (2 * W, 0.12, 2 * L), (0, -0.06, 0))
    for e in (-1, 1):
        s.box_col("End" + ("F" if e < 0 else "B"), (2 * W, 1.05, 0.08), (0, 0.52, e * (L - 0.04)))
        for side, sd in (("L", -1), ("R", 1)):
            s.box_col(f"Side{side}{'F' if e < 0 else 'B'}", (0.08, 1.05, L - G), (sd * W, 0.52, e * (G + (L - G) / 2)))
    s.box_col("BlockL", (0.08, 1.05, 2 * G + 0.02), (-W, 0.52, 0))
    s.box_col("BlockR", (0.08, 1.05, 2 * G + 0.02), (W, 0.52, 0))
    s.box_col("Seat", (1.3, 0.6, 0.62), (0, 0.3, L - 0.39))
    # interaction areas
    for name, pos, size in (("Control", (0.42, 0.95, -L + 0.3), (0.34, 0.55, 0.34)),
                            ("ControlBack", (-0.45, 0.85, L - 0.42), (0.34, 0.5, 0.34)),
                            ("GateL", (-W, 0.95, 0), (0.25, 1.7, 2 * G - 0.05)),
                            ("GateR", (W, 0.95, 0), (0.25, 1.7, 2 * G - 0.05))):
        s.node(name, "Area3D", ".", {"position": v3(pos), "collision_layer": 1, "collision_mask": 0, "monitoring": "false"})
        s.box_col("Shape", size, (0, 0, 0), parent=name)
    # visuals under Body (it sways)
    s.node("Body", "Node3D")
    B = "Body"
    paint, rust, wood, iron = M("car_paint"), M("car_rust"), M("car_timber"), M("black_iron")
    s.mesh("Deck", "box", (2 * W, 0.06, 2 * L), (0, -0.03, 0), wood, B)
    for sd in (-1, 1):
        s.mesh(f"Solebar{sd}", "box", (0.1, 0.2, 2 * L + 0.06), (sd * (W - 0.05), -0.16, 0), paint, B)
    for e in (-1, 1):
        s.mesh(f"Headstock{e}", "box", (2 * W + 0.1, 0.24, 0.12), (0, -0.16, e * (L + 0.02)), paint, B)
        for sd in (-1, 1):
            s.mesh(f"Buffer{e}{sd}", "cyl", (0.06, 0.16), (sd * 0.55, -0.16, e * (L + 0.14)), iron, B, rot=(90, 0, 0))
        # wheelsets: wheels on the rails (+-0.528, rail head 0.5 below the deck), axle, axlebox
        z = e * 0.95
        s.mesh(f"Axle{e}", "cyl", (0.04, 1.2), (0, -0.24, z), iron, B, rot=(0, 0, 90))
        for sd in (-1, 1):
            s.mesh(f"Wheel{e}{sd}", "cyl", (0.26, 0.07), (sd * 0.53, -0.24, z), iron, B, rot=(0, 0, 90))
            s.mesh(f"Flange{e}{sd}", "cyl", (0.29, 0.02), (sd * 0.485, -0.24, z), iron, B, rot=(0, 0, 90))
            s.mesh(f"Axlebox{e}{sd}", "box", (0.12, 0.16, 0.2), (sd * 0.66, -0.24, z), paint, B)
        # end panels with a pipe rail on top
        s.mesh(f"Panel{e}", "box", (2 * W, 0.9, 0.05), (0, 0.47, e * (L - 0.03)), paint, B)
        s.mesh(f"PanelRail{e}", "cyl", (0.03, 2 * W + 0.04), (0, 0.98, e * (L - 0.03)), rust, B, rot=(0, 0, 90))
    # side railings: posts and two rails each side of the gate
    for sd in (-1, 1):
        for z in (-L + 0.04, -G - 0.02, G + 0.02, L - 0.04):
            s.mesh(f"Post{sd}{z:+.2f}", "cyl", (0.025, 1.0), (sd * W, 0.5, z), rust, B)
        for e in (-1, 1):
            for y in (0.98, 0.55):
                s.mesh(f"Rail{sd}{e}{y}", "cyl", (0.022, L - G), (sd * W, y, e * (G + (L - G) / 2)), rust, B, rot=(90, 0, 0))
    # gates: a two-bar swing gate hinged at the front post, raised 80 degrees when open
    for side, sd in (("L", -1), ("R", 1)):
        g = f"{B}/GateBar{side}"
        s.node(f"GateBar{side}", "Node3D", B, {"position": v3((sd * W, 0.98, -G - 0.02))})
        s.mesh("Top", "cyl", (0.024, 2 * G), (0, 0, G), M("red_paint"), g, rot=(90, 0, 0))
        s.mesh("Mid", "cyl", (0.02, 2 * G), (0, -0.43, G), rust, g, rot=(90, 0, 0))
        s.mesh("Stile", "cyl", (0.02, 0.45), (0, -0.215, 2 * G - 0.02), rust, g)
    # canopy on four posts
    for sd in (-1, 1):
        for e in (-1, 1):
            s.mesh(f"Stanchion{sd}{e}", "cyl", (0.03, 2.25), (sd * (W - 0.06), 1.125, e * (L - 0.1)), paint, B)
    s.mesh("Canopy", "box", (2 * W + 0.2, 0.05, 2 * L + 0.3), (0, 2.27, 0), M("roof_iron"), B)
    s.mesh("CanopyFrame", "box", (2 * W + 0.24, 0.1, 0.08), (0, 2.21, -L - 0.11), paint, B)
    s.mesh("CanopyFrameB", "box", (2 * W + 0.24, 0.1, 0.08), (0, 2.21, L + 0.11), paint, B)
    # engine box with the bench on it, at the +Z end
    s.mesh("EngineBox", "box", (1.3, 0.5, 0.6), (0, 0.25, L - 0.38), paint, B)
    s.mesh("Bench", "box", (1.36, 0.06, 0.66), (0, 0.53, L - 0.38), wood, B)
    s.mesh("Exhaust", "cyl", (0.035, 1.9), (0.72, 1.15, L - 0.2), iron, B)
    # levers: a quadrant and a handle at each end
    for nm, pos in (("Lever", (0.42, 0.0, -L + 0.3)), ("LeverB", (-0.45, 0.56, L - 0.42))):
        x, y, z = pos
        s.mesh(nm + "Stand", "box", (0.1, 0.75 if nm == "Lever" else 0.2, 0.1), (x, y + (0.375 if nm == "Lever" else 0.1), z), iron, B)
        s.mesh(nm + "Handle", "cyl", (0.02, 0.5), (x, y + (0.95 if nm == "Lever" else 0.42), z + 0.05), rust, B, rot=(-20, 0, 0))
        s.mesh(nm + "Knob", "cyl", (0.035, 0.1), (x, y + (1.19 if nm == "Lever" else 0.66), z + 0.13), M("red_paint"), B, rot=(70, 0, 0))
    # lamps: a lamp box at each end, glass shared and lit by the script
    glass = s.sub_res("StandardMaterial3D", {"resource_local_to_scene": "true", "albedo_color": "Color(1, 0.9, 0.7, 1)",
                                             "emission_enabled": "true", "emission": "Color(1, 0.8, 0.5, 1)",
                                             "emission_energy_multiplier": "0.15"})
    for nm, e in (("LampGlass", -1), ("LampGlassB", 1)):
        s.mesh(nm + "Box", "box", (0.2, 0.2, 0.14), (0, 0.72, e * (L + 0.05)), iron, B)
        s.mesh(nm, "cyl", (0.07, 0.02), (0, 0.72, e * (L + 0.125)), glass, B, rot=(90, 0, 0), shadow=False)
    s.node("HeadLamp", "SpotLight3D", ".", {"position": v3((0, 0.72, -L - 0.2)), "visible": "false", "light_color": "Color(1, 0.82, 0.58, 1)",
                                             "light_energy": 2.2, "spot_range": 34.0, "spot_angle": 24.0, "spot_attenuation": 0.8, "shadow_enabled": "false"})
    s.node("TailLamp", "SpotLight3D", ".", {"position": v3((0, 0.72, L + 0.2)), "rotation_degrees": v3((0, 180, 0)), "visible": "false",
                                             "light_color": "Color(1, 0.82, 0.58, 1)", "light_energy": 2.2, "spot_range": 34.0, "spot_angle": 24.0,
                                             "spot_attenuation": 0.8, "shadow_enabled": "false"})
    s.node("CabLamp", "OmniLight3D", ".", {"position": v3((0, 2.05, 0)), "visible": "false", "light_color": "Color(1, 0.78, 0.5, 1)",
                                            "light_energy": 0.9, "omni_range": 4.5, "shadow_enabled": "false"})
    s.mesh("CabBulb", "cyl", (0.05, 0.08), (0, 2.18, 0), glass, B, shadow=False)
    # sound
    s.audio("Engine", AUD["rail_engine_loop"], (0, 0.3, L - 0.4), -60.0, 5.0)
    s.audio("Roll", AUD["rail_roll_loop"], (0, -0.3, 0), -42.0, 6.0)
    s.audio("ClackF", AUD["rail_clack"], (0, -0.45, -0.95), -8.0, 5.0, {"max_polyphony": 2})
    s.audio("ClackR", AUD["rail_clack_b"], (0, -0.45, 0.95), -8.0, 5.0, {"max_polyphony": 2})
    s.audio("Brake", AUD["rail_brake"], (0, -0.3, 0), -6.0, 5.0)
    s.audio("Start", AUD["rail_start"], (0, 0.3, L - 0.4), -5.0, 5.0)
    s.audio("Lever", AUD["rail_lever"], (0, 0.9, 0), -6.0, 3.0)
    s.write("inspection_car.tscn")


def halt():
    s = Scene("Halt", "Node3D", "res://core/kit/rail/rail_halt.gd", {
        "summary": '"Rail halt (rail_halt.gd): platform on +X flush with the car deck, ramps or piers, shelter, name board, lamp, call post. '
                   'Normally placed by a RailLine from its halts."'})
    s.write("halt.tscn")


def line():
    s = Scene("RailLine", "Node3D", "res://core/kit/rail/rail_line.gd", {
        "summary": '"Narrow-gauge railway (rail_line.gd): rails, sleepers, ballast, viaducts, tunnels, halts, buffer stops, poles and '
                   'signals along a line from railbed.py (line_file) or explicit points. Keep it at the place origin."'})
    s.write("rail_line.tscn")


def pole():
    s = Scene("TelegraphPole", "Node3D", None, {
        "summary": '"Timber telegraph pole 6.6 m, crossarm across X at 6.25 m, four insulators at x +-0.25/+-0.55, y 6.36 (wires from '
                   'RailLine). Origin at the foot."', "scatter": "false"})
    s.mesh("Pole", "cyl", (0.09, 6.7, 0.12), (0, 3.3, 0), M("timber"))
    s.mesh("Arm", "box", (1.4, 0.09, 0.1), (0, 6.25, 0), M("timber"))
    s.mesh("Brace", "box", (0.05, 0.6, 0.04), (0.2, 6.0, 0.06), M("black_iron"), rot=(0, 0, 35))
    for x in (-0.55, -0.25, 0.25, 0.55):
        s.mesh(f"Ins{x:+.2f}", "cyl", (0.035, 0.12, 0.045), (x, 6.36, 0), M("white_paint"), shadow=False)
    s.node("Body", "StaticBody3D")
    s.box_col("Shape", (0.24, 6.6, 0.24), (0, 3.3, 0), parent="Body")
    s.write("telegraph_pole.tscn")


def buffer_stop():
    s = Scene("BufferStop", "Node3D", None, {
        "summary": '"Buffer stop: red-and-white timber beam (2 x 0.32 m at 0.34 m over the rail head) facing +Z on two raked rail '
                   'struts. Origin on the track centre at rail-head height."', "scatter": "false"})
    s.mesh("Beam", "box", (2.0, 0.32, 0.3), (0, 0.34, 0), M("red_paint"))
    for x in (-0.55, 0.0, 0.55):
        s.mesh(f"Stripe{x:+.2f}", "box", (0.18, 0.325, 0.305), (x, 0.34, 0), M("white_paint"), shadow=False)
    for sd in (-1, 1):
        s.mesh(f"Upright{sd}", "box", (0.1, 0.7, 0.1), (sd * 0.53, 0.0, -0.18), M("rail_rust"))
        s.mesh(f"Strut{sd}", "box", (0.09, 0.09, 2.0), (sd * 0.53, -0.1, -0.95), M("rail_rust"), rot=(-14, 0, 0))
    s.mesh("Sleeper", "box", (1.9, 0.14, 0.3), (0, -0.4, -1.9), M("timber"))
    s.node("Body", "StaticBody3D")
    s.box_col("Shape", (2.0, 1.0, 0.4), (0, 0.1, -0.05), parent="Body")
    s.write("buffer_stop.tscn")


def signal_():
    s = Scene("Signal", "Node3D", None, {
        "summary": '"Semaphore signal: 5.2 m white post, red arm with a white band at danger toward -X, lamp case, ladder, faces +Z. '
                   'Origin at the foot."', "scatter": "false"})
    s.mesh("Post", "cyl", (0.07, 5.2, 0.1), (0, 2.6, 0), M("white_paint"))
    s.mesh("Finial", "cyl", (0.0, 0.3, 0.08), (0, 5.35, 0), M("black_iron"))
    s.mesh("Arm", "box", (1.15, 0.22, 0.03), (-0.62, 4.6, 0.1), M("red_paint"))
    s.mesh("Band", "box", (0.12, 0.225, 0.032), (-0.95, 4.6, 0.1), M("white_paint"), shadow=False)
    s.mesh("Spectacle", "box", (0.35, 0.3, 0.03), (-0.1, 4.45, 0.1), M("black_iron"))
    s.mesh("Lamp", "box", (0.2, 0.3, 0.2), (0.0, 4.45, -0.08), M("black_iron"))
    s.mesh("LampGlass", "cyl", (0.05, 0.02), (0.0, 4.45, 0.03), M("lamp_glass"), rot=(90, 0, 0), shadow=False)
    for y in range(8):
        s.mesh(f"Rung{y}", "cyl", (0.012, 0.32), (0, 0.5 + y * 0.45, -0.25), M("black_iron"), rot=(0, 0, 90), shadow=False)
    for x in (-0.16, 0.16):
        s.mesh(f"Stile{x:+.2f}", "box", (0.03, 3.8, 0.03), (x, 2.2, -0.25), M("black_iron"), shadow=False)
    s.mesh("Base", "box", (0.5, 0.3, 0.5), (0, 0.1, 0), M("timber"))
    s.node("Body", "StaticBody3D")
    s.box_col("Shape", (0.3, 5.2, 0.3), (0, 2.6, 0), parent="Body")
    s.write("signal.tscn")


if __name__ == "__main__":
    car(); halt(); line(); pole(); buffer_stop(); signal_()
