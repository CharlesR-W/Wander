"""Writes places/arm-props-furniture/place.tscn: the set along two walls of a long oak-floored room, wide and close shots of each.
python bench.py [names...] writes only those pieces, for quick looks."""
import math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[5]; P = ROOT / "places/arm-props-furniture/place.tscn"; G = ROOT / "places/armillary/props/furniture"
FR = "res://places/armillary/props/furniture/"; M = "res://places/armillary/materials/"; PR = "res://places/armillary/props/"
ext, nodes = {}, []
def res(t, p): ext.setdefault(p, (t, f"x{len(ext)}")); return f'ExtResource("{ext[p][1]}")'
def v(a): return "Vector3(" + ", ".join(f"{x:.3f}".rstrip("0").rstrip(".") for x in a) + ")"
def node(n, t=None, inst=None, parent=".", **k):
    nodes.append(f'[node name="{n}"' + (f' type="{t}"' if t else "") + f' parent="{parent}"' + (f" instance={res('PackedScene', inst)}" if inst else "") + "]\n" + "".join(f"{a} = {v(b) if isinstance(b, (tuple, list)) else 'true' if b is True else 'false' if b is False else b}\n" for a, b in k.items()))
def marker(n, pos, at=None, kind="shot", fov=60):
    k = dict(script=res("Script", "res://core/kit/markers.gd"), position=pos, kind=f'"{kind}"')
    if at: k.update(aim=True, aim_at=at)
    if kind == "shot": k["fov"] = float(fov)
    node(n, "Marker3D", **k)
# name: width allowed along the wall, wide (eye, target), close (eye, target, fov), extras
V_ = {}
def view(n, w, we, wt, ce, ct, fov=45, row=0, extra=(), y=0., back=.35): V_[n] = (w, we, wt, ce, ct, fov, row, extra, y, back)
exec((pathlib.Path(__file__).parent / "views.py").read_text())
want = sys.argv[1:]; L = [n for n in V_ if (not want or n in want) and (G / f"{n}.tscn").exists()]
Z = 4.1; xs = [-1., -1.]; put = []
for n in L:
    w, we, wt, ce, ct, fov, row, extra, y, back = V_[n]
    x = xs[row] + w / 2; xs[row] += w + .5; put.append((n, x, row))
W = max(xs) + 2.2; cx = W / 2 - 1.
for n, x, row in put:
    w, we, wt, ce, ct, fov, row, extra, y, back = V_[n]; z = (-Z + back) if row == 0 else (Z - back); yaw = 0 if row == 0 else 180; s = 1 if row == 0 else -1
    T = "".join(q.title() for q in n.split("_")); node(T, None, FR + n + ".tscn", position=(x, y, z), rotation_degrees=(0, yaw, 0))
    for i, (pth, pos, r) in enumerate(extra): node(f"{T}With{i}", None, pth if pth.startswith("res") else PR + pth, position=(x + s * pos[0], pos[1], z + s * pos[2]), rotation_degrees=(0, yaw + r, 0))
    f = lambda p: (x + s * p[0], y + p[1], z + s * p[2]); marker(T + "Wide", f(we), f(wt)); marker(T + "Close", f(ce), f(ct), fov=fov)
head_nodes, nodes = nodes, []
node("WorldEnvironment", "WorldEnvironment", environment=res("Environment", M + "look_interior.tres"))
node("Room", "Node3D", script=res("Script", "res://core/kit/room.gd"), position=(cx, 0, 0), size=(W, 3.0, 2 * Z), thickness=.15, footstep='"wood"', floor_material=res("Material", M + "oak_boards_x.tres"), wall_material=res("Material", M + "steel_cream.tres"), ceiling_material=res("Material", M + "steel_cream.tres"), trim_material=res("Material", M + "oak_joinery_h.tres"))
k = max(1, round(W / 3.2))
for i in range(k):
    for j, z in enumerate((-2.0, 2.0)): node(f"Pendant{i}{'ab'[j]}", None, "res://places/armillary/parts/lamps/pendant_green.tscn", position=(-1 + (i + .5) * W / k, 3.0, z), energy=3.0, shadows=(i + j) % 2 == 0)
for i in range(max(1, round(W / 8))): node(f"Fill{i}", "OmniLight3D", position=(-1 + (i + .5) * W / max(1, round(W / 8)), 1.9, 0), light_color="Color(1, 0.86, 0.72, 1)", light_energy=.6, omni_range=8.0, shadow_enabled=False, light_specular=.2)
for i in range(max(1, round(W / 9))): node(f"Probe{i}", "ReflectionProbe", position=(-1 + (i + .5) * W / max(1, round(W / 9)), 1.5, 0), size=(W / max(1, round(W / 9)) + 1, 3.2, 2 * Z + .2), box_projection=True, interior=True, intensity=.8)
marker("Spawn", (-.4, 0, 0), (3, 1.4, 0), "spawn")
for i, x in enumerate([.6 + t * (W - 3.2) / 4 for t in range(5)]): marker(f"Way{i}", (x, 0, 0), None, "waypoint")
head = '[gd_scene format=3]\n\n'; root = f'[node name="ArmPropsFurniture" type="Node3D"]\nscript = {res("Script", "res://core/place.gd")}\ntitle = "Furniture: bench"\n'
P.write_text(head + "".join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for p, (t, i) in ext.items()) + "\n" + root + "\n" + "\n".join(nodes + head_nodes)); print(len(L), "pieces,", W, "m")
