"""Writes places/arm-props-rest/place.tscn: every ensemble in one long palette room, a wide and a close shot of each."""
import math, pathlib
P = pathlib.Path("places/arm-props-rest/place.tscn"); R = "res://places/armillary/props/rest/"; M = "res://places/armillary/materials/"
ext, nodes = {}, []
def res(t, p): ext.setdefault(p, (t, f"x{len(ext)}")); return f'ExtResource("{ext[p][1]}")'
def v(a): return "Vector3(" + ", ".join(f"{x:.3f}".rstrip("0").rstrip(".") for x in a) + ")"
def node(n, t=None, inst=None, parent=".", **k):
    nodes.append(f'[node name="{n}"' + (f' type="{t}"' if t else "") + f' parent="{parent}"' + (f" instance={res('PackedScene', inst)}" if inst else "") + "]\n" + "".join(f"{a} = {v(b) if isinstance(b, (tuple, list)) else 'true' if b is True else 'false' if b is False else b}\n" for a, b in k.items()))
def box(n, lo, hi, mat, col=False, rot=None):
    k = dict(position=[(a + b) / 2 for a, b in zip(lo, hi)], size=[b - a for a, b in zip(lo, hi)], material=res("Material", M + mat + ".tres"), use_collision=col)
    if rot: k["rotation_degrees"] = rot
    node(n, "CSGBox3D", **k)
def marker(n, pos, at=None, kind="shot", fov=60):
    k = dict(script=res("Script", "res://core/kit/markers.gd"), position=pos, kind=f'"{kind}"')
    if at: k.update(aim=True, aim_at=at)
    if kind == "shot": k["fov"] = float(fov)
    node(n, "Marker3D", **k)
N, S = 180, 0; HZ = 3.6
def place(name, x, z, yaw, wide, close, tag=None, fov2=46):
    """wide / close = (eye, target) in the ensemble's own frame, x right as you face it, z toward you"""
    tag = tag or name.replace("bed_", "").replace("coffee_", "").title().replace("_", ""); a = math.radians(yaw + 180); f = lambda p: (x + p[0] * math.cos(a) + p[2] * math.sin(a), p[1], z - p[0] * math.sin(a) + p[2] * math.cos(a))
    node(tag, None, R + name + ".tscn", position=(x, 0, z), rotation_degrees=(0, yaw, 0)); marker("Shot" + tag + "Wide", f(wide[0]), f(wide[1])); marker("Shot" + tag + "Close", f(close[0]), f(close[1]), fov=fov2)
exec((pathlib.Path(__file__).parent / "layout.py").read_text())
head = '[gd_scene format=3]\n\n' + "".join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for p, (t, i) in ext.items())
P.write_text(head + "\n" + "\n".join(nodes)); print(len(nodes), "nodes")
