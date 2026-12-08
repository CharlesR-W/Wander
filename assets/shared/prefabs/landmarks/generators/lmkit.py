"""Landmark kit: writes a landmark prefab (near mesh, merged far mesh, colliders, scene) from a build function.

A landmark generator (gen_<name>.py next to this file) does:

    from lmkit import Landmark, LIB, MOD
    L = Landmark("lm_ruin", {"stone": LIB("old_stone_wall"), "slate": LIB("RoofingTiles013B")})
    for far in (False, True):                       # same shapes twice; far = fewer sides, no small detail
        m = L.far if far else L.near
        m.lathe("stone", [(4, -0.5), (3.6, 14)], sides=10 if far else 24)
    L.box_collider((0, 7, 0), (8, 15, 8))
    L.write(summary="...", pad=(14, 14))

and gets, under assets/shared/prefabs/landmarks/:
  mesh/<name>.obj            near mesh, one surface per material key (UVs in metres; meshkit)
  mesh/<name>_far.obj        far mesh: every surface merged into ONE surface whose UVs point at a cell of
  materials/<name>_far.png   a small palette (each key's mean albedo, from its .tres albedo_color x the
  materials/<name>_far.tres  mean of its albedo texture), so the far version is one draw, one material
  <name>.tscn                root = landmark.gd (HLOD switch at `near_end`), Near/Mesh, Far, Body + shapes,
                             plus any `extra` node text; root metadata: summary, size, pad, tris, tris_far,
                             draws, landmark = true
Material keys map to a res:// .tres path, or to a colour tuple (r, g, b[, emission]) for a flat
sub-resource material. Moving parts must not use world-triplanar materials (they swim).

Parts with their own node (sails that turn, a beacon lens that blinks): build them in `L.new_mesh()`,
create pivots with `L.add_node('[node name="Hub" type="Node3D" parent="Near"]\nposition = ...')`, then
`L.add_part(mesh, "sails", parent="Near/Hub/Spin", node="Sails")` (near: one surface per key) or
`far=True` under a root child named `FarExtra<Something>` (palette-merged; landmark.gd gives every
FarExtra* child Far's distance range). A spinning pivot: a Node3D whose local Y is the axis, with
script res://assets/shared/modules/source/out_tower_beam.gd (`degrees_per_second`; rotates about its
parent's Y, so put it under a pivot oriented with Y along the axle). Extra ext/sub resources:
`L.ext_extra` / `L.sub_extra` (raw text lines).
"""
from __future__ import annotations

import math
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LM = HERE.parent
ROOT = LM.parents[3]
sys.path.insert(0, str(ROOT / "assets" / "shared" / "props" / "generators"))
from meshkit import Mesh, add, sub, mul, norm, cross, dot, dist  # noqa: E402,F401
from tscn import f as ff, v3  # noqa: E402,F401

RES = "res://assets/shared/prefabs/landmarks"


def LIB(tex_id: str) -> str:
    """A library texture material (world triplanar)."""
    return f"res://assets/library/textures/{tex_id}/{tex_id}.tres"


def MOD(name: str) -> str:
    """A module-palette material (assets/shared/modules/source/materials)."""
    return f"res://assets/shared/modules/source/materials/{name}.tres"


def SH(name: str) -> str:
    """A shared material (assets/shared/materials)."""
    return f"res://assets/shared/materials/{name}.tres"


def _disk(res: str) -> Path:
    return ROOT / res[len("res://"):]


_cache: dict[str, tuple] = {}


def mean_albedo(res: str) -> tuple[float, float, float]:
    """Linear mean albedo of a material: albedo_color x the mean of its albedo texture."""
    if res in _cache:
        return _cache[res]
    txt = _disk(res).read_text()
    col = (1.0, 1.0, 1.0)
    m = re.search(r"albedo_color = Color\(([^)]*)\)", txt)
    if m:
        c = [float(x) for x in m.group(1).split(",")[:3]]
        col = tuple(v ** 2.2 for v in c)
    tex = None
    m = re.search(r'albedo_texture = ExtResource\("([^"]+)"\)', txt)
    if m:
        m2 = re.search(r'\[ext_resource[^\]]*path="([^"]+)"[^\]]*id="%s"\]' % re.escape(m.group(1)), txt)
        if m2:
            tex = m2.group(1)
    if tex and tex.endswith((".jpg", ".png", ".jpeg", ".webp")):
        from PIL import Image
        im = Image.open(_disk(tex)).convert("RGB").resize((48, 48))
        px = im.tobytes()
        n = len(px) // 3
        t = [sum((px[i * 3 + k] / 255.0) ** 2.2 for i in range(n)) / n for k in range(3)]
        col = tuple(a * b for a, b in zip(col, t))
    _cache[res] = col
    return col


class Landmark:
    def __init__(self, name: str, mats: dict, far_tint: dict | None = None):
        """mats: key -> res path or (r, g, b[, emission_energy]) flat colour (sRGB 0..1).
        far_tint: key -> multiplier on that key's far colour (match the lit near look by eye)."""
        self.name = name
        self.mats = dict(mats)
        self.far_tint = far_tint or {}
        self.near = Mesh(list(mats))
        self.far = Mesh(list(mats))
        self.shapes: list[tuple] = []
        self.extra: list[str] = []
        self.ext_extra: list[str] = []
        self.sub_extra: list[str] = []
        self._mat_ext: list[str] = []
        self._mat_sub: list[str] = []
        self.part_tris = 0
        self.part_tris_far = 0
        self.part_surfaces = 0
        self.extra_far_draws = 0

    # ---- colliders (in the landmark's local space)
    def box_collider(self, c, size, yaw: float = 0.0, pitch: float = 0.0, roll: float = 0.0, name: str | None = None):
        self.shapes.append(("box", tuple(c), tuple(size), (pitch, yaw, roll), name))

    def cyl_collider(self, c, r: float, h: float, name: str | None = None):
        self.shapes.append(("cyl", tuple(c), (r, h), (0, 0, 0), name))

    # ---- output
    def _color(self, key) -> tuple[float, float, float]:
        v = self.mats[key]
        if isinstance(v, str):
            lin = mean_albedo(v)
        else:
            lin = tuple(c ** 2.2 for c in v[:3])
        k = self.far_tint.get(key, 1.0)
        return tuple(min(1.0, (c * k)) ** (1 / 2.2) for c in lin)

    def _palette(self) -> None:
        """One 4x4 px cell per material key (all keys, in `mats` order) + the far material."""
        from PIL import Image
        keys = list(self.mats)
        cell = 4
        img = Image.new("RGB", (cell * len(keys), cell))
        for i, k in enumerate(keys):
            c = tuple(int(round(255 * v)) for v in self._color(k))
            for x in range(cell):
                for y in range(cell):
                    img.putpixel((i * cell + x, y), c)
        img.save(LM / "materials" / f"{self.name}_far.png")
        (LM / "materials" / f"{self.name}_far.tres").write_text(
            '[gd_resource type="StandardMaterial3D" load_steps=2 format=3]\n\n'
            f'[ext_resource type="Texture2D" path="{RES}/materials/{self.name}_far.png" id="pal"]\n\n'
            "[resource]\ntexture_filter = 0\nalbedo_texture = ExtResource(\"pal\")\nroughness = 0.95\n")

    def _write_far_obj(self, mesh: Mesh, path: Path) -> int:
        """Every surface of `mesh` merged into one, UVs at the key's palette cell."""
        keys = list(self.mats)
        out = [f"# generated (lmkit); far mesh, palette {self.name}_far.png", f"o {path.stem}"]
        out += [f"vt {(i + 0.5) / len(keys):.5f} 0.5" for i in range(len(keys))]
        vi = 1
        tris = 0
        for k in mesh.order:
            pos, nrm, _, tri = mesh.surf[k]
            if not tri:
                continue
            vt = keys.index(k) + 1
            out += [f"v {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}" for p in pos]
            out += [f"vn {q[0]:.4f} {q[1]:.4f} {q[2]:.4f}" for q in nrm]
            out += [f"f {a + vi}/{vt}/{a + vi} {b + vi}/{vt}/{b + vi} {c + vi}/{vt}/{c + vi}" for a, b, c in tri]
            vi += len(pos)
            tris += len(tri)
        path.write_text("\n".join(out) + "\n")
        return tris

    def new_mesh(self) -> Mesh:
        """A fresh Mesh over the same material keys (for a part that gets its own node, e.g. sails)."""
        return Mesh(list(self.mats))

    def add_part(self, mesh: Mesh, suffix: str, parent: str, node: str, far: bool = False,
                 props: dict | None = None) -> None:
        """Write `mesh` as mesh/<name>_<suffix>.obj and add a MeshInstance3D `node` under `parent` (a node
        path in the scene, e.g. "Near/Hub/Spin" or "FarExtraSails/Spin"; create the parents with
        `add_node`). far=True writes it palette-merged with the far material (one draw).
        props: extra node properties as raw tscn values, e.g. {"cast_shadow": "0"}."""
        path = LM / "mesh" / f"{self.name}_{suffix}.obj"
        rid = f"part_{suffix}"
        self.ext_extra.append(f'[ext_resource type="ArrayMesh" path="{RES}/mesh/{path.name}" id="{rid}"]')
        txt = f'[node name="{node}" type="MeshInstance3D" parent="{parent}"]\n'
        for k, v in (props or {}).items():
            txt += f"{k} = {v}\n"
        txt += f'mesh = ExtResource("{rid}")\n'
        if far:
            self.part_tris_far += self._write_far_obj(mesh, path)
            self.extra_far_draws += 1
            txt += "cast_shadow = 0\n" if "cast_shadow" not in (props or {}) else ""
            txt += 'surface_material_override/0 = ExtResource("farmat")\n'
        else:
            keys = mesh.write(str(path))
            self.part_tris += mesh.tris()
            self.part_surfaces += len(keys)
            for i, k in enumerate(keys):
                txt += f"surface_material_override/{i} = {self._mat_ref(k)}\n"
        self.extra.append(txt)

    def add_node(self, text: str) -> None:
        """Raw tscn node text (a Node3D pivot, a light, a script node...). Parents before children."""
        self.extra.append(text if text.endswith("\n") else text + "\n")

    def _mat_ref(self, k: str) -> str:
        v = self.mats[k]
        if isinstance(v, str):
            ext = f'[ext_resource type="Material" path="{v}" id="m_{k}"]'
            if ext not in self._mat_ext:
                self._mat_ext.append(ext)
            return f'ExtResource("m_{k}")'
        sub = f'[sub_resource type="StandardMaterial3D" id="c_{k}"]\n'
        if len(v) > 4:
            sub += f"resource_name = \"{k}\"\n"
        sub += f"albedo_color = Color({ff(v[0])}, {ff(v[1])}, {ff(v[2])}, 1)\nroughness = 0.8\n"
        if len(v) > 3 and v[3] > 0:
            sub += (f"emission_enabled = true\nemission = Color({ff(v[0])}, {ff(v[1])}, {ff(v[2])}, 1)\n"
                    f"emission_energy_multiplier = {ff(v[3])}\n")
        if sub not in self._mat_sub:
            self._mat_sub.append(sub)
        return f'SubResource("c_{k}")'

    def write(self, summary: str, pad: tuple[float, float], near_end: float = 150.0, size=None,
              cast_far: bool = False, root_meta: dict | None = None) -> dict:
        """Write near + far meshes and the scene. Call add_part / add_node / colliders first."""
        (LM / "mesh").mkdir(exist_ok=True)
        (LM / "materials").mkdir(exist_ok=True)
        self._palette()
        near_keys = self.near.write(str(LM / "mesh" / f"{self.name}.obj"))
        tris_far = self._write_far_obj(self.far, LM / "mesh" / f"{self.name}_far.obj") + self.part_tris_far
        lo, hi = [1e9] * 3, [-1e9] * 3
        for k in near_keys:
            for p in self.near.surf[k][0]:
                for i in range(3):
                    lo[i] = min(lo[i], p[i]); hi[i] = max(hi[i], p[i])
        if size is None:
            size = (hi[0] - lo[0], max(hi[1], 0.0), hi[2] - lo[2])
        mi = '[node name="Mesh" type="MeshInstance3D" parent="Near"]\nmesh = ExtResource("near")\n'
        for i, k in enumerate(near_keys):
            mi += f"surface_material_override/{i} = {self._mat_ref(k)}\n"
        ext = [f'[ext_resource type="Script" path="{RES}/landmark.gd" id="lm"]',
               f'[ext_resource type="ArrayMesh" path="{RES}/mesh/{self.name}.obj" id="near"]',
               f'[ext_resource type="ArrayMesh" path="{RES}/mesh/{self.name}_far.obj" id="far"]',
               f'[ext_resource type="Material" path="{RES}/materials/{self.name}_far.tres" id="farmat"]']
        ext += self._mat_ext + self.ext_extra
        subs = list(self._mat_sub)
        shape_nodes = []
        for i, (kind, c, s, rot, nm) in enumerate(self.shapes):
            sid = f"shape{i}"
            if kind == "box":
                subs.append(f'[sub_resource type="BoxShape3D" id="{sid}"]\nsize = {v3(s)}\n')
            else:
                subs.append(f'[sub_resource type="CylinderShape3D" id="{sid}"]\nradius = {ff(s[0])}\nheight = {ff(s[1])}\n')
            node = f'[node name="{nm or f"S{i}"}" type="CollisionShape3D" parent="Body"]\nposition = {v3(c)}\n'
            if any(abs(r) > 1e-6 for r in rot):
                node += f"rotation_degrees = {v3(rot)}\n"
            node += f'shape = SubResource("{sid}")\n'
            shape_nodes.append(node)
        subs += self.sub_extra
        tris = self.near.tris() + self.part_tris
        meta = {
            "summary": summary,
            "landmark": True,
            "size": size,
            "pad": pad,
            "tris": tris,
            "tris_far": tris_far,
            "draws": f"near {len(near_keys) + self.part_surfaces} surfaces (+ shadow pass), far {1 + self.extra_far_draws}",
        }
        meta.update(root_meta or {})
        root = f'[node name="{self.name}" type="Node3D"]\nscript = ExtResource("lm")\nnear_end = {ff(near_end)}\n'
        for k, v in meta.items():
            root += f"metadata/{k} = {_val(v)}\n"
        nodes = [root, '[node name="Near" type="Node3D" parent="."]\n', mi]
        nodes.append('[node name="Far" type="MeshInstance3D" parent="."]\n'
                     + ("" if cast_far else "cast_shadow = 0\n")
                     + 'mesh = ExtResource("far")\nsurface_material_override/0 = ExtResource("farmat")\n')
        if shape_nodes:
            nodes.append('[node name="Body" type="StaticBody3D" parent="."]\n')
            nodes += shape_nodes
        nodes += self.extra
        text = "[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n" + "\n".join(subs) + "\n" + "\n".join(nodes)
        (LM / f"{self.name}.tscn").write_text(text)
        print(f"{self.name}: near {tris} tris ({len(near_keys) + self.part_surfaces} surfaces), far {tris_far} tris; "
              f"size {ff(size[0])} x {ff(size[2])} x {ff(size[1])} m; pad {pad}")
        return meta


def _val(v):
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int,)):
        return str(v)
    if isinstance(v, float):
        return ff(v)
    if isinstance(v, str):
        return '"' + v.replace("\\", "\\\\").replace('"', '\\"') + '"'
    if isinstance(v, (tuple, list)) and len(v) == 3:
        return v3(v)
    if isinstance(v, (tuple, list)) and len(v) == 2:
        return f"Vector2({ff(v[0])}, {ff(v[1])})"
    raise TypeError(v)


# ---- shape helpers shared by generators -------------------------------------------------------------
def ring(r: float, n: int, y: float = 0.0, phase: float = 0.0, cx: float = 0.0, cz: float = 0.0):
    return [(cx + r * math.cos(2 * math.pi * k / n + phase), y, cz + r * math.sin(2 * math.pi * k / n + phase)) for k in range(n)]


def rot_y(p, deg: float, about=(0.0, 0.0, 0.0)):
    a = math.radians(deg)
    x, y, z = p[0] - about[0], p[1], p[2] - about[2]
    return (about[0] + x * math.cos(a) + z * math.sin(a), y, about[2] - x * math.sin(a) + z * math.cos(a))


def obox(m: Mesh, mat: str, c, size, yaw: float = 0.0, pitch: float = 0.0, roll: float = 0.0):
    """An oriented box: centre c, size (x, y, z), rotated roll (Z), then pitch (X), then yaw (Y), degrees."""
    hx, hy, hz = size[0] / 2, size[1] / 2, size[2] / 2

    def tf(p):
        x, y, z = p
        a = math.radians(roll)
        x, y = x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)
        a = math.radians(pitch)
        y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
        a = math.radians(yaw)
        x, z = x * math.cos(a) + z * math.sin(a), -x * math.sin(a) + z * math.cos(a)
        return (x + c[0], y + c[1], z + c[2])

    P = [tf((sx * hx, sy * hy, sz * hz)) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)]
    # corners index: (sx, sy, sz) -> 4*ix + 2*iy + iz
    def C(ix, iy, iz):
        return P[4 * ix + 2 * iy + iz]
    faces = [(C(0, 0, 1), C(1, 0, 1), C(1, 1, 1), C(0, 1, 1)),   # +z
             (C(1, 0, 0), C(0, 0, 0), C(0, 1, 0), C(1, 1, 0)),   # -z
             (C(1, 0, 1), C(1, 0, 0), C(1, 1, 0), C(1, 1, 1)),   # +x
             (C(0, 0, 0), C(0, 0, 1), C(0, 1, 1), C(0, 1, 0)),   # -x
             (C(0, 1, 1), C(1, 1, 1), C(1, 1, 0), C(0, 1, 0)),   # +y
             (C(0, 0, 0), C(1, 0, 0), C(1, 0, 1), C(0, 0, 1))]   # -y
    for q in faces:
        m.quad(mat, q)


def prism(m: Mesh, mat: str, outline, y0: float, y1: float, cap_top=True, cap_bottom=False):
    """Vertical prism over an outline [(x, z)] (either winding; caps assume a convex or star-shaped outline)."""
    outline = list(outline)
    n = len(outline)
    area = sum(outline[i][0] * outline[(i + 1) % n][1] - outline[(i + 1) % n][0] * outline[i][1] for i in range(n))
    if area > 0:   # +x toward +z: faces would point inward
        outline.reverse()
    for i in range(n):
        a, b = outline[i], outline[(i + 1) % n]
        m.quad(mat, ((a[0], y0, a[1]), (b[0], y0, b[1]), (b[0], y1, b[1]), (a[0], y1, a[1])))
    if cap_top:
        P = [(x, y1, z) for x, z in outline]
        T = [(0, i, i + 1) for i in range(1, n - 1)]
        m.raw(mat, P, T, smooth=False)
    if cap_bottom:
        P = [(x, y0, z) for x, z in outline]
        T = [(0, i + 1, i) for i in range(1, n - 1)]
        m.raw(mat, P, T, smooth=False)
