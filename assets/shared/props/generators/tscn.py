"""Tiny helper for emitting Godot .tscn text."""


def f(v):
    s = f"{v:.4f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def v3(a):
    return f"Vector3({f(a[0])}, {f(a[1])}, {f(a[2])})"


class Scene:
    def __init__(self):
        self.ext = []
        self.sub = []
        self.nodes = []
        self._ids = set()

    def ext_res(self, typ, path, id_):
        self.ext.append(f'[ext_resource type="{typ}" path="{path}" id="{id_}"]')
        return f'ExtResource("{id_}")'

    def sub_res(self, typ, id_, body):
        assert id_ not in self._ids, id_
        self._ids.add(id_)
        self.sub.append(f'[sub_resource type="{typ}" id="{id_}"]\n{body.strip()}\n')
        return f'SubResource("{id_}")'

    def mesh_box(self, size):
        id_ = "box_" + "_".join(f(x).replace(".", "p").replace("-", "m") for x in size)
        if id_ not in self._ids:
            self.sub_res("BoxMesh", id_, f"size = {v3(size)}")
        return f'SubResource("{id_}")'

    def shape_box(self, size):
        id_ = "shape_" + "_".join(f(x).replace(".", "p") for x in size)
        if id_ not in self._ids:
            self.sub_res("BoxShape3D", id_, f"size = {v3(size)}")
        return f'SubResource("{id_}")'

    def quad(self, w, h):
        id_ = "quad_" + f(w).replace(".", "p") + "_" + f(h).replace(".", "p")
        if id_ not in self._ids:
            self.sub_res("QuadMesh", id_, f"size = Vector2({f(w)}, {f(h)})")
        return f'SubResource("{id_}")'

    def cyl(self, r, h, sides=16):
        id_ = "cyl_" + f(r).replace(".", "p") + "_" + f(h).replace(".", "p") + f"_{sides}"
        if id_ not in self._ids:
            self.sub_res("CylinderMesh", id_, f"top_radius = {f(r)}\nbottom_radius = {f(r)}\nheight = {f(h)}\nradial_segments = {sides}\nrings = 1")
        return f'SubResource("{id_}")'

    def node(self, name, typ, parent, **props):
        head = f'[node name="{name}"'
        if typ:
            head += f' type="{typ}"'
        if parent is not None:
            head += f' parent="{parent}"'
        inst = props.pop("instance", None)
        if inst:
            head += f" instance={inst}"
        groups = props.pop("groups", None)
        if groups:
            head += " groups=[" + ", ".join(f'"{g}"' for g in groups) + "]"
        head += "]"
        lines = [head]
        for k, val in props.items():
            k = k.replace("__", "/")
            if isinstance(val, tuple):
                val = v3(val)
            elif isinstance(val, bool):
                val = "true" if val else "false"
            elif isinstance(val, float):
                val = f(val)
            lines.append(f"{k} = {val}")
        self.nodes.append("\n".join(lines) + "\n")

    def text(self):
        return "[gd_scene format=3]\n\n" + "\n".join(self.ext) + "\n\n" + "\n".join(self.sub) + "\n" + "\n".join(self.nodes)


class CSG:
    """Collects CSG children under one CSGCombiner3D (one draw call per material)."""

    def __init__(self, scene, parent):
        self.s = scene
        self.parent = parent
        self.n = 0

    def box(self, mat, lo, hi, sub=False, name=None):
        size = tuple(abs(h - l) for l, h in zip(lo, hi))
        c = tuple((l + h) / 2 for l, h in zip(lo, hi))
        self.n += 1
        props = dict(position=c, size=size, material=mat)
        if sub:
            props["operation"] = 2
        self.s.node(name or f"b{self.n}", "CSGBox3D", self.parent, **props)

    def boxc(self, mat, c, size, rot=None, name=None):
        self.n += 1
        props = dict(position=c)
        if rot:
            props["rotation_degrees"] = rot
        props.update(size=size, material=mat)
        self.s.node(name or f"b{self.n}", "CSGBox3D", self.parent, **props)

    def cyl(self, mat, c, r, h, axis="y", sides=12, name=None):
        self.n += 1
        rot = {"y": None, "x": (0, 0, 90), "z": (90, 0, 0)}[axis]
        props = dict(position=c)
        if rot:
            props["rotation_degrees"] = rot
        props.update(radius=r, height=h, sides=sides, material=mat)
        self.s.node(name or f"c{self.n}", "CSGCylinder3D", self.parent, **props)
