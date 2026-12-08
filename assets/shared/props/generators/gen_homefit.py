"""Generated fittings for the home_* modules: hall table, kitchen run, fridge, hood, radiator, wardrobe,
bathroom (tub, toilet, basin, mirror cabinet, towel on a rail, shower curtain) and the dining tablecloth.

Everything is a gen_furniture.Mesh (chamfered boxes that catch a highlight, rounded boxes) plus a few extras
defined here (lathe, tube, smooth grid, flat quads). One OBJ per prop in assets/shared/props/home/mesh/, one
StaticBody3D scene per prop in assets/shared/props/home/ with box colliders. Front is -Z unless the note says
"front +Z" (kitchen cabinets, fridge, hood, tub, radiator are authored facing +Z so they drop into the modules
unrotated). Origin: floor under the centre of the footprint.

Run:  python3 assets/shared/props/generators/gen_homefit.py [name ...]     (no names = everything)
The tablecloth needs numpy (cloth sim from gen_cloth.drape) and takes ~20 s.
"""
import math
import os
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(__file__))
import gen_furniture as gf  # noqa: E402
from tscn import Scene  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
HOME = os.path.join(ROOT, "assets", "shared", "props", "home")
MESHDIR = os.path.join(HOME, "mesh")
MOD = "res://assets/shared/modules/source/materials"
HM = "res://assets/shared/props/home/materials"

MATS = {
    "walnut": "res://assets/shared/materials/furniture_walnut.tres",
    "oak": "res://assets/shared/materials/furniture_oak.tres",
    "paint": f"{MOD}/home_cabinet_paint.tres",
    "top": f"{MOD}/home_counter_top.tres",
    "steel": f"{MOD}/home_steel_sink.tres",
    "chrome": f"{MOD}/home_chrome.tres",
    "enamel": f"{MOD}/home_enamel_white.tres",
    "ceramic": f"{MOD}/home_ceramic.tres",
    "mirror": f"{MOD}/home_mirror.tres",
    "knob": "res://assets/shared/materials/knob.tres",
    "brass": f"{HM}/brass_hook.tres",
    "fridge": f"{HM}/fridge_cream.tres",
    "dark": f"{HM}/seam_dark.tres",
    "paper": f"{HM}/paper_note.tres",
    "towel": f"{HM}/towel_terry.tres",
    "towel_band": f"{HM}/towel_band.tres",
    "shower": f"{HM}/shower_curtain_pleated.tres",
    "gingham": f"{HM}/gingham_red.tres",
    "glass": "res://assets/shared/materials/glass_clear.tres",
    "radiator": f"{HM}/radiator_enamel.tres",
}


# ---------------------------------------------------------------- small vector helpers

def sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def unit(v):
    l = math.sqrt(dot(v, v))
    return (v[0] / l, v[1] / l, v[2] / l) if l > 1e-12 else (0.0, 1.0, 0.0)


def dist(a, b):
    return math.sqrt(dot(sub(a, b), sub(a, b)))


QUAD = ((0, 1, 2), (0, 2, 3))


class M(gf.Mesh):
    """gf.Mesh + smooth grids, lathe, tube, flat quads."""

    def surf(self, mat, rows, close=False, ref=None, flip=False, uv=None, flat_rows=0):
        """rows[j][i] points (j along v, i along u). Smooth normals from central differences. ref=(row, [inside
        point per row]) orients the normals to point away from the inside points at that row (closed shapes);
        flip reverses them (open sheets)."""
        g = self._g(mat)
        nv, nu = len(rows), len(rows[0])
        ncol = nu + (1 if close else 0)

        def P(j, i):
            j = min(max(j, 0), nv - 1)
            i = i % nu if close else min(max(i, 0), nu - 1)
            return rows[j][i]

        pts, nrm, uvs = [], [], []
        vlen = [0.0] * ncol
        for j in range(nv):
            ul = 0.0
            for i in range(ncol):
                p = P(j, i)
                if i:
                    ul += dist(P(j, i - 1), p)
                if j:
                    vlen[i] += dist(P(j - 1, i), p)
                du = sub(P(j, i + 1), P(j, i - 1))
                dv = sub(P(j + 1, i), P(j - 1, i))
                n = unit(cross(du, dv))
                pts.append(p)
                nrm.append(n)
                uvs.append(uv[j][i % nu] if uv else (ul, vlen[i]))
        sign = -1.0 if flip else 1.0
        if ref is not None:
            rj, inside = ref
            p = pts[rj * ncol]
            n = nrm[rj * ncol]
            sign = 1.0 if dot(n, sub(p, inside[rj])) >= 0 else -1.0
        if sign < 0:
            nrm = [(-n[0], -n[1], -n[2]) for n in nrm]
        for j in range(flat_rows):
            for i in range(ncol):
                nrm[j * ncol + i] = (0.0, 1.0, 0.0)
        for j in range(nv - 1):
            for i in range(ncol - 1):
                a, b, c, d = j * ncol + i, j * ncol + i + 1, (j + 1) * ncol + i + 1, (j + 1) * ncol + i
                ps = [pts[a], pts[b], pts[c], pts[d]]
                if len({tuple(round(x, 6) for x in p) for p in ps}) < 3:
                    continue
                self._tris(g, ps, [nrm[a], nrm[b], nrm[c], nrm[d]], [uvs[a], uvs[b], uvs[c], uvs[d]],
                           (0, 0, 0), 0, 0, QUAD)

    def lathe(self, mat, prof, center=(0, 0, 0), sides=14, sx=1.0, sz=1.0, axis="y", phase=0.0):
        """Profile [(r, h)] revolved about an axis through `center` (y, or z, or x). sx/sz make it elliptical."""
        rows, inside = [], []
        for r, h in prof:
            ring = []
            for k in range(sides):
                a = 2 * math.pi * k / sides + phase
                u, v = r * math.cos(a) * sx, r * math.sin(a) * sz
                if axis == "y":
                    ring.append((center[0] + u, center[1] + h, center[2] + v))
                elif axis == "z":
                    ring.append((center[0] + u, center[1] + v, center[2] + h))
                else:
                    ring.append((center[0] + h, center[1] + u, center[2] + v))
            rows.append(ring)
            c = {"y": (0, h, 0), "z": (0, 0, h), "x": (h, 0, 0)}[axis]
            inside.append((center[0] + c[0], center[1] + c[1], center[2] + c[2]))
        rj = max(range(len(prof)), key=lambda j: prof[j][0])
        self.surf(mat, rows, close=True, ref=(rj, inside))

    def tube(self, mat, path, r, sides=8):
        rows, inside = [], []
        ref = (0.0, 1.0, 0.0)
        for i, p in enumerate(path):
            t = unit(sub(path[min(i + 1, len(path) - 1)], path[max(i - 1, 0)]))
            if abs(dot(t, ref)) > 0.95:
                ref = (1.0, 0.0, 0.0)
            u = unit(cross(t, ref))
            v = cross(u, t)
            ref = v
            rr = r[i] if isinstance(r, (list, tuple)) else r
            rows.append([(p[0] + rr * (u[0] * math.cos(2 * math.pi * k / sides) + v[0] * math.sin(2 * math.pi * k / sides)),
                          p[1] + rr * (u[1] * math.cos(2 * math.pi * k / sides) + v[1] * math.sin(2 * math.pi * k / sides)),
                          p[2] + rr * (u[2] * math.cos(2 * math.pi * k / sides) + v[2] * math.sin(2 * math.pi * k / sides)))
                         for k in range(sides)])
            inside.append(p)
        self.surf(mat, rows, close=True, ref=(len(path) // 2, inside))
        # flat end caps
        for idx, d in ((0, sub(path[0], path[1])), (-1, sub(path[-1], path[-2]))):
            ring = rows[idx]
            c = path[idx]
            g = self._g(mat)
            n = unit(d)
            for k in range(sides):
                a, b = ring[k], ring[(k + 1) % sides]
                self._tris(g, [c, a, b], [n] * 3, [(0, 0), (0.01, 0), (0, 0.01)], (0, 0, 0), 0, 0, ((0, 1, 2),))

    def quad(self, mat, p0, p1, p2, p3, ref):
        """Flat quad; normal faces away from `ref` point."""
        n = unit(cross(sub(p1, p0), sub(p3, p0)))
        c = tuple((p0[k] + p1[k] + p2[k] + p3[k]) / 4 for k in range(3))
        if dot(n, sub(c, ref)) < 0:
            n = (-n[0], -n[1], -n[2])
        e = unit(sub(p1, p0))
        f = cross(n, e)
        uvs = [(dot(sub(p, p0), e), dot(sub(p, p0), f)) for p in (p0, p1, p2, p3)]
        self._tris(self._g(mat), [p0, p1, p2, p3], [n] * 4, uvs, (0, 0, 0), 0, 0, QUAD)

    def frustum(self, mat, cx, cz, bw, bd, tw, td, y0, y1, tdz=0.0):
        """Rectangular frustum (legs, hoods). tdz shifts the top centre in z."""
        b = [(cx - bw / 2, y0, cz - bd / 2), (cx + bw / 2, y0, cz - bd / 2), (cx + bw / 2, y0, cz + bd / 2), (cx - bw / 2, y0, cz + bd / 2)]
        t = [(cx - tw / 2, y1, cz + tdz - td / 2), (cx + tw / 2, y1, cz + tdz - td / 2),
             (cx + tw / 2, y1, cz + tdz + td / 2), (cx - tw / 2, y1, cz + tdz + td / 2)]
        ref = (cx, (y0 + y1) / 2, cz + tdz / 2)
        for k in range(4):
            j = (k + 1) % 4
            self.quad(mat, b[k], b[j], t[j], t[k], ref)
        self.quad(mat, b[0], b[1], b[2], b[3], ref)
        self.quad(mat, t[0], t[1], t[2], t[3], ref)

    def invert_rbox(self, mat, center, size, r, seg=3):
        """Rounded box seen from inside (basins): normals reversed, so the top face is back-face culled from above."""
        tmp = gf.Mesh()
        tmp.rbox(mat, (0, 0, 0), size, r, seg=seg)
        g = self._g(mat)
        for tri in tmp.groups[mat]:
            ps = [(p[0] + center[0], p[1] + center[1], p[2] + center[2]) for p, n, t in tri]
            ns = [(-n[0], -n[1], -n[2]) for p, n, t in tri]
            us = [t for p, n, t in tri]
            self._tris(g, ps, ns, us, (0, 0, 0), 0, 0, ((0, 1, 2),))


# ---------------------------------------------------------------- scene writing

def write_prop(name, root, mesh, colliders, note, mats=None, extra=None):
    os.makedirs(MESHDIR, exist_ok=True)
    mesh.write_obj(os.path.join(MESHDIR, f"{name}.obj"), name)
    pts = [v[0] for m in mesh.order for tri in mesh.groups[m] for v in tri]
    lo = [min(p[k] for p in pts) for k in range(3)]
    hi = [max(p[k] for p in pts) for k in range(3)]
    s = Scene()
    msh = s.ext_res("ArrayMesh", f"res://assets/shared/props/home/mesh/{name}.obj", "mesh")
    slots = {k: s.ext_res("Material", (mats or {}).get(k, MATS[k]), k) for k in mesh.order}
    props = {f"surface_material_override/{i}": slots[k] for i, k in enumerate(mesh.order)}
    size = [hi[k] - lo[k] for k in range(3)]
    summary = f"{note}. {size[0]:.2f}x{size[2]:.2f}x{size[1]:.2f} m (w x d x h), gen_homefit.py, box collider"
    s.node(root, "StaticBody3D", None, metadata__summary=f'"{summary}"')
    s.node("Mesh", "MeshInstance3D", ".", mesh=msh, **props)
    if extra:
        extra(s)
    for k, (c, sz) in enumerate(colliders):
        s.node(f"Collision{k or ''}", "CollisionShape3D", ".", position=tuple(c), shape=s.shape_box(tuple(round(v, 3) for v in sz)))
    with open(os.path.join(HOME, f"{name}.tscn"), "w") as fh:
        fh.write(s.text())
    print(f"{name}: {sum(len(mesh.groups[m]) for m in mesh.order)} tris, {size[0]:.2f} x {size[1]:.2f} x {size[2]:.2f} m")


# ---------------------------------------------------------------- shared parts

def knob(m, x, y, z, mat="knob", direction=1):
    """Round cabinet knob, axis along z; direction=+1 points toward +Z."""
    prof = [(0.002, 0.0), (0.0055, 0.0), (0.0055, 0.013), (0.013, 0.016), (0.0165, 0.024), (0.0125, 0.032), (0.002, 0.034)]
    prof = [(r, h * direction) for r, h in prof]
    m.lathe(mat, prof, center=(x, y, z), sides=12, axis="z")


def shaker_door(m, mat, cx, cy, w, h, zf, t=0.02, fw=0.058, ch=0.0025, dz=1):
    """Frame-and-panel door whose front face is at z=zf (dz=+1: slab spans zf-t..zf; dz=-1: zf..zf+t)."""
    zc = zf - dz * t / 2
    fw = min(fw, w * 0.3, h * 0.3)
    m.cbox(mat, (cx - w / 2 + fw / 2, cy, zc), (fw, h, t), ch)
    m.cbox(mat, (cx + w / 2 - fw / 2, cy, zc), (fw, h, t), ch)
    m.cbox(mat, (cx, cy + h / 2 - fw / 2, zc), (w - 2 * fw, fw, t), ch)
    m.cbox(mat, (cx, cy - h / 2 + fw / 2, zc), (w - 2 * fw, fw, t), ch)
    m.cbox(mat, (cx, cy, zf - dz * 0.0125), (w - 2 * fw + 0.014, h - 2 * fw + 0.014, 0.008), 0.0012)


# ================================================================ hall table

def hall_table():
    m = M()
    W, D, H = 0.95, 0.27, 0.80
    m.cbox("walnut", (0, H - 0.0175, 0), (W, 0.035, D), 0.0045, grain=0)
    m.cbox("walnut", (0, 0.72, 0.005), (W - 0.1, 0.09, D - 0.05), 0.002, grain=0)
    m.cbox("walnut", (0, 0.72, -D / 2 + 0.0165), (0.36, 0.07, 0.012), 0.0025, grain=0)     # drawer front, proud
    m.cbox("walnut", (-0.3, 0.72, -D / 2 + 0.0165), (0.2, 0.07, 0.012), 0.0025, grain=0)
    m.cbox("walnut", (0.3, 0.72, -D / 2 + 0.0165), (0.2, 0.07, 0.012), 0.0025, grain=0)
    knob(m, 0, 0.72, -D / 2 + 0.0105, "brass", -1)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.frustum("walnut", sx * (W / 2 - 0.045), sz * (D / 2 - 0.04), 0.04, 0.04, 0.026, 0.026, 0.0, 0.675)
    m.cbox("walnut", (0, 0.2, 0), (W - 0.1, 0.02, D - 0.07), 0.003, grain=0)
    for sx in (-1, 1):                                                        # side stretchers under the shelf
        m.cbox("walnut", (sx * (W / 2 - 0.045), 0.2, 0), (0.02, 0.02, D - 0.07), 0.002)
    write_prop("hall_table", "HallTable", m, [((0, 0.41, 0), (W, 0.82, D))],
               "Slim walnut hall table: chamfered top, drawer front with brass knob, tapered legs, lower shelf (front -Z)")


# ================================================================ kitchen cabinets (front +Z)

CAB_D = 0.58


def _worktop(m, W, sink_x=None, hole=(0.48, 0.36), hole_z=-0.02):
    y0, y1 = 0.84, 0.88
    zb, zf = -CAB_D / 2, CAB_D / 2 + 0.04     # overhang: door 0.02 + 0.02
    if sink_x is None:
        m.cbox("top", (0, (y0 + y1) / 2, (zb + zf) / 2), (W, 0.04, zf - zb), 0.003, grain=0)
        return
    hw, hd = hole
    hx0, hx1 = sink_x - hw / 2, sink_x + hw / 2
    hz0, hz1 = hole_z - hd / 2, hole_z + hd / 2
    ch = 0.002
    m.cbox("top", ((-W / 2 + hx0) / 2, 0.86, (zb + zf) / 2), (hx0 + W / 2, 0.04, zf - zb), ch, grain=0)
    m.cbox("top", ((hx1 + W / 2) / 2, 0.86, (zb + zf) / 2), (W / 2 - hx1, 0.04, zf - zb), ch, grain=0)
    m.cbox("top", (sink_x, 0.86, (zb + hz0) / 2), (hw, 0.04, hz0 - zb), ch, grain=0)
    m.cbox("top", (sink_x, 0.86, (hz1 + zf) / 2), (hw, 0.04, zf - hz1), ch, grain=0)


def base_cabinet(W, doors=2, drawer=False, sink=False):
    m = M()
    D = CAB_D
    m.cbox("paint", (0, 0.47, 0), (W, 0.74, D), 0.002)                              # carcass 0.10..0.84
    m.cbox("paint", (0, 0.05, -0.03), (W - 0.012, 0.1, D - 0.06), 0.002)            # recessed toe kick
    m.cbox("dark", (0, 0.05, D / 2 - 0.058), (W - 0.016, 0.098, 0.004), 0.0)        # kick shadow
    m.cbox("dark", (0, 0.47, D / 2 - 0.001), (W - 0.01, 0.736, 0.004), 0.0)         # shadow behind door gaps
    zf = D / 2 + 0.02
    gap = 0.004
    inner = W - 0.012
    dh_top, dh_bot = 0.835, 0.105
    if drawer:
        dw = inner
        dh = 0.145
        shaker_door(m, "paint", 0, dh_top - dh / 2, dw, dh, zf)
        knob(m, 0, dh_top - dh / 2, zf, "knob")
        dh_top -= dh + gap
    dw = (inner - gap * (doors - 1)) / doors
    ch = dh_top - dh_bot
    for k in range(doors):
        cx = -inner / 2 + dw / 2 + k * (dw + gap)
        shaker_door(m, "paint", cx, (dh_top + dh_bot) / 2, dw, ch, zf)
        edge = 1 if (doors == 1 or k < doors / 2) else -1
        if doors == 1:
            kx = cx + dw / 2 - 0.05
        else:
            kx = cx + (dw / 2 - 0.04) * (1 if k % 2 == 0 else -1)
        knob(m, kx, dh_top - 0.07, zf, "knob")
    sink_x = None
    if sink:
        sink_x = 0.06
        _worktop(m, W, sink_x)
        # stainless bowl dropped into the hole, plus flange
        m.invert_rbox("steel", (sink_x, 0.835, -0.02), (0.46, 0.18, 0.34), 0.05)
        for dx, dz, sx_, sz_ in ((0, 0.19, 0.5, 0.02), (0, -0.23, 0.5, 0.02), (-0.25, -0.02, 0.02, 0.38), (0.25, -0.02, 0.02, 0.38)):
            m.cbox("steel", (sink_x + dx, 0.883, dz - 0.0), (sx_, 0.006, sz_), 0.0015)
        m.lathe("dark", [(0.002, 0.0), (0.022, 0.0)], center=(sink_x, 0.746, -0.02), sides=12)
        # draining board grooves
        for k in range(7):
            m.cbox("steel", (-0.31 + k * 0.0, 0.8835, -0.16 + k * 0.05), (0.26, 0.002, 0.014), 0.0005)
        # taps: swan neck + cross-head handles
        tx, tz = sink_x, -0.25
        m.lathe("chrome", [(0.03, 0.88), (0.03, 0.885), (0.015, 0.9), (0.011, 0.93), (0.011, 0.97)], center=(tx, 0, tz), sides=12)
        path = [(tx, 0.97, tz)]
        for a in range(0, 100, 15):
            ang = math.radians(a)
            path.append((tx, 0.97 + 0.07 * math.sin(ang), tz + 0.07 * (1 - math.cos(ang)) + 0.0))
        path += [(tx, 1.04, tz + 0.15), (tx, 1.02, tz + 0.16), (tx, 0.99, tz + 0.165)]
        m.tube("chrome", path, 0.0105, sides=8)
        for hx in (-0.085, 0.085):
            m.lathe("chrome", [(0.016, 0.88), (0.014, 0.9), (0.009, 0.92), (0.009, 0.93), (0.02, 0.94), (0.02, 0.95), (0.002, 0.953)],
                    center=(tx + hx, 0, tz + 0.02), sides=10)
    else:
        _worktop(m, W)
    return m


def kitchen_base_sink():
    m = base_cabinet(1.1, doors=2, sink=True)
    write_prop("kitchen_base_sink", "KitchenBaseSink", m, [((0, 0.44, 0.02), (1.1, 0.88, 0.62))],
               "Kitchen sink base: two shaker doors, steel inset sink, draining board, worktop with overhang, swan-neck tap (front +Z)")


def kitchen_base_two():
    m = base_cabinet(0.62, doors=2, drawer=True)
    write_prop("kitchen_base_two", "KitchenBaseTwo", m, [((0, 0.44, 0.02), (0.62, 0.88, 0.62))],
               "Kitchen base cabinet 0.62 m: drawer over two shaker doors, knobs, worktop with overhang (front +Z)")


def kitchen_base_one():
    m = base_cabinet(0.42, doors=1)
    write_prop("kitchen_base_one", "KitchenBaseOne", m, [((0, 0.44, 0.02), (0.42, 0.88, 0.62))],
               "Kitchen base cabinet 0.42 m: one shaker door, knob, worktop with overhang (front +Z)")


def upper_cabinet(W, doors):
    m = M()
    H, D = 0.62, 0.32
    m.cbox("paint", (0, H / 2, 0), (W, H, D), 0.002)
    m.cbox("paint", (0, H + 0.012, -0.005), (W + 0.012, 0.024, D + 0.012), 0.002)       # cornice
    m.cbox("paint", (0, 0.012, 0.0), (W + 0.012, 0.024, D + 0.01), 0.002)                 # light rail under
    m.cbox("dark", (0, H / 2, D / 2 - 0.001), (W - 0.01, H - 0.01, 0.004), 0.0)
    zf = D / 2 + 0.02
    gap = 0.004
    inner = W - 0.012
    dw = (inner - gap * (doors - 1)) / doors
    for k in range(doors):
        cx = -inner / 2 + dw / 2 + k * (dw + gap)
        shaker_door(m, "paint", cx, H / 2, dw, H - 0.012, zf, fw=0.05)
        kx = cx + (dw / 2 - 0.04) * (1 if (doors == 1 or k % 2 == 0) else -1) if doors > 1 else cx + dw / 2 - 0.05
        knob(m, kx, 0.075, zf, "knob")
    return m


def kitchen_upper_wide():
    m = upper_cabinet(0.7, 2)
    write_prop("kitchen_upper_wide", "KitchenUpperWide", m, [((0, 0.31, 0.01), (0.72, 0.64, 0.36))],
               "Wall cabinet 0.70 m, two shaker doors with knobs, cornice and light rail (front +Z, origin at the bottom)")


def kitchen_upper_narrow():
    m = upper_cabinet(0.42, 1)
    write_prop("kitchen_upper_narrow", "KitchenUpperNarrow", m, [((0, 0.31, 0.01), (0.44, 0.64, 0.36))],
               "Wall cabinet 0.42 m, one shaker door with knob (front +Z, origin at the bottom)")


def kitchen_hood():
    m = M()
    # canopy: wide at the bottom, narrowing to the flue; origin at the bottom centre, wall at z=-0.24
    m.frustum("fridge", 0, 0.0, 0.6, 0.42, 0.26, 0.18, 0.0, 0.18, tdz=-0.12)
    m.cbox("steel", (0, 0.004, 0.0), (0.52, 0.006, 0.34), 0.001)                       # filter plate
    m.cbox("dark", (0, 0.001, 0.0), (0.54, 0.002, 0.36), 0.0)
    for k in range(3):
        m.cbox("chrome", (-0.07 + k * 0.07, 0.04, 0.213), (0.03, 0.012, 0.01), 0.001)  # buttons
    m.cbox("fridge", (0, 0.1, 0.213), (0.6, 0.02, 0.008), 0.0015)
    m.cbox("fridge", (0, 0.665, -0.16), (0.22, 1.0, 0.16), 0.003)                       # flue up to the ceiling
    write_prop("kitchen_hood", "KitchenHood", m, [((0, 0.09, 0), (0.6, 0.18, 0.42)), ((0, 0.665, -0.16), (0.22, 1.0, 0.16))],
               "Cooker hood: tapered canopy, filter plate, buttons and a flue to the ceiling; origin at the canopy bottom, wall at z -0.24 (front +Z)",
               mats={"fridge": MATS["enamel"]})


def kitchen_fridge():
    m = M()
    W, D = 0.74, 0.70
    m.cbox("dark", (0, 0.03, 0.0), (W - 0.06, 0.06, D - 0.1), 0.002)                      # plinth
    m.rbox("fridge", (0, 0.06 + 0.57, 0.0), (W, 1.14, D), 0.032, seg=3)                  # lower door/body
    m.rbox("fridge", (0, 1.21 + 0.23, 0.0), (W, 0.46, D), 0.032, seg=3)                   # freezer
    m.cbox("dark", (0, 1.205, D / 2 - 0.002), (W - 0.02, 0.012, 0.004), 0.0)              # seam shadow
    m.cbox("chrome", (-0.2, 1.55, D / 2 + 0.0015), (0.12, 0.028, 0.004), 0.001)           # badge
    for hy, hh in ((1.43, 0.2), (0.9, 0.42)):                                             # handles on standoffs
        x = 0.3
        m.tube("chrome", [(x, hy - hh / 2, D / 2 + 0.04), (x, hy + hh / 2, D / 2 + 0.04)], 0.011, sides=10)
        for yy in (hy - hh / 2 + 0.02, hy + hh / 2 - 0.02):
            m.tube("chrome", [(x, yy, D / 2 - 0.002), (x, yy, D / 2 + 0.04)], 0.007, sides=8)
    m.cbox("paper", (-0.12, 1.05, D / 2 + 0.003), (0.14, 0.18, 0.003), 0.0008, rx=0.0)
    m.lathe("knob", [(0.002, 0.0), (0.013, 0.0), (0.014, 0.004), (0.009, 0.01), (0.002, 0.011)], center=(-0.12, 1.12, D / 2 + 0.005), sides=10, axis="z")
    write_prop("kitchen_fridge", "KitchenFridge", m, [((0, 0.84, 0), (W, 1.68, D + 0.04))],
               "Fridge-freezer with rounded corners, door seam, chrome handles, magnet and note (front +Z)")


# ================================================================ radiator (front +Z)

def radiator(name="radiator_column", W=1.0, H=0.5):
    m = M()
    pitch = 0.055
    n = int(round(W / pitch))
    pitch = W / n
    R = pitch * 0.47
    depth = 0.045
    ys = [0.045, 0.06, 0.09, H - 0.09, H - 0.06, H - 0.045]
    f = lambda y: 0.0 if y <= 0.047 or y >= H - 0.047 else min(1.0, (y - 0.045) / 0.045, (H - 0.045 - y) / 0.045)
    rows = []
    for y in ys:
        row = []
        for s in range(n):
            x0 = -W / 2 + s * pitch + pitch / 2
            for k in range(-4, 5):
                t = k / 4.0
                z = depth * math.sqrt(max(0.0, 1 - t * t)) ** 0.8 * math.sqrt(f(y))
                row.append((x0 + t * R, y, 0.0 + z))
        rows.append(row)
    m.surf("radiator", rows, flip=True)
    m.cbox("radiator", (0, 0.025, 0.012), (W, 0.05, 0.075), 0.007)
    m.cbox("radiator", (0, H - 0.025, 0.012), (W, 0.05, 0.075), 0.007)
    m.cbox("radiator", (0, H / 2, -0.012), (W - 0.01, H - 0.06, 0.012), 0.002)
    # valve and feed pipe at one end
    vx = W / 2 - 0.035
    m.lathe("chrome", [(0.012, 0.0), (0.015, 0.012), (0.02, 0.02), (0.02, 0.04), (0.01, 0.052)], center=(vx, -0.05, 0.02), sides=10)
    m.tube("radiator", [(vx, -0.06, 0.02), (vx, 0.0, 0.02)], 0.009, sides=8)
    write_prop(name, "RadiatorColumn", m, [((0, H / 2, 0.01), (W, H, 0.09))],
               "Column radiator, cream enamel, top and bottom manifolds and a valve, origin at the bottom centre, wall at z -0.02 (front +Z)")


# ================================================================ wardrobe (front -Z)

def wardrobe():
    m = M()
    W, D = 1.1, 0.55
    m.cbox("walnut", (0, 0.04, 0.0), (W - 0.04, 0.08, D - 0.05), 0.003, grain=0)
    m.cbox("walnut", (0, 1.04, 0.0), (W, 1.92, D), 0.003, grain=1)
    m.cbox("walnut", (0, 2.04, 0.0), (W + 0.03, 0.04, D + 0.03), 0.004, grain=0)
    m.cbox("walnut", (0, 2.075, 0.0), (W + 0.06, 0.03, D + 0.06), 0.004, grain=0)
    m.cbox("dark", (0, 1.03, -D / 2 + 0.001), (W - 0.01, 1.9, 0.004), 0.0)
    zf = -D / 2 - 0.02
    dw = (W - 0.016) / 2 - 0.002
    for sx in (-1, 1):
        cx = sx * (dw / 2 + 0.002)
        shaker_door(m, "walnut", cx, 1.03, dw, 1.88, zf, t=0.02, fw=0.075, dz=-1, ch=0.003)
        knob(m, sx * 0.04, 1.0, zf, "brass", -1)
        m.cbox("brass", (sx * 0.04, 0.93, zf - 0.002), (0.014, 0.04, 0.003), 0.0008)
    write_prop("wardrobe_panelled", "WardrobePanelled", m, [((0, 1.04, 0), (W + 0.06, 2.09, D + 0.06))],
               "Panelled walnut wardrobe: plinth, two frame-and-panel doors with brass knobs, stepped crown (front -Z)")


# ================================================================ bathroom

def bath_tub():
    m = M()
    L, Dp, H = 1.7, 0.7, 0.56
    ch = "enamel"
    # rim ring (rolled)
    m.rbox(ch, (0, H - 0.028, Dp / 2 - 0.045), (L, 0.056, 0.09), 0.024, seg=3)
    m.rbox(ch, (0, H - 0.028, -Dp / 2 + 0.045), (L, 0.056, 0.09), 0.024, seg=3)
    for sx in (-1, 1):
        m.rbox(ch, (sx * (L / 2 - 0.045), H - 0.028, 0), (0.09, 0.056, Dp - 0.18), 0.024, seg=3)
    # panelled front and ends
    m.cbox(ch, (0, 0.27, Dp / 2 - 0.02), (L - 0.02, 0.5, 0.03), 0.003)
    m.cbox(ch, (-L / 2 + 0.015, 0.27, 0), (0.03, 0.5, Dp), 0.003)
    m.cbox(ch, (L / 2 - 0.015, 0.27, 0), (0.03, 0.5, Dp), 0.003)
    m.cbox(ch, (0, 0.27, -Dp / 2 + 0.01), (L - 0.02, 0.5, 0.02), 0.003)
    m.cbox("dark", (0, 0.014, 0), (L - 0.06, 0.028, Dp - 0.08), 0.002)                    # plinth shadow
    m.cbox("paint", (0, 0.285, Dp / 2 + 0.002), (L - 0.3, 0.3, 0.006), 0.002)             # raised panel on the front
    m.cbox(ch, (0, 0.285, Dp / 2 + 0.004), (L - 0.34, 0.26, 0.004), 0.002)
    m.invert_rbox(ch, (0, 0.30, 0), (L - 0.16, 0.46, Dp - 0.14), 0.17, seg=4)             # inner basin, top at 0.53
    m.lathe("chrome", [(0.002, 0.0), (0.03, 0.0), (0.032, 0.004)], center=(-0.55, 0.085, 0), sides=14)
    # wall-end taps and shower riser; back wall at z=-0.35
    bz = -Dp / 2 + 0.02
    m.cbox("chrome", (0.35, 0.74, bz), (0.19, 0.05, 0.05), 0.012)
    for dx in (-0.1, 0.1):
        m.lathe("chrome", [(0.02, 0.0), (0.02, 0.02), (0.01, 0.03), (0.002, 0.034)], center=(0.35 + dx, 0.74, bz + 0.0), sides=10, axis="z")
    m.tube("chrome", [(0.35, 0.72, bz + 0.03), (0.35, 0.69, bz + 0.1), (0.35, 0.665, bz + 0.16)], 0.012, sides=8)
    m.tube("chrome", [(0.7, 0.8, bz), (0.7, 1.82, bz)], 0.011, sides=8)
    m.tube("chrome", [(0.7, 1.82, bz), (0.7, 1.9, bz + 0.05), (0.7, 1.93, bz + 0.12)], 0.011, sides=8)
    m.lathe("chrome", [(0.002, 0.0), (0.075, 0.0), (0.08, 0.012), (0.03, 0.03), (0.002, 0.036)], center=(0.7, 1.935, bz + 0.12), sides=14)
    write_prop("bath_tub", "BathTub", m, [((0, 0.28, 0), (L, 0.56, Dp))],
               "Bathtub: rolled enamel rim, panelled front and ends, inner basin, drain, wall mixer, shower riser and head (front +Z, origin at the floor under the centre; back wall at z -0.35)")


def toilet():
    m = M()
    cz = -0.08
    # pedestal and bowl outside / inside as one lathe profile (x radius .18, z radius .22)
    prof = [(0.002, 0.0), (0.075, 0.0), (0.09, 0.03), (0.1, 0.12), (0.14, 0.24), (0.172, 0.34), (0.18, 0.395),
            (0.19, 0.41), (0.188, 0.425), (0.17, 0.428), (0.15, 0.42), (0.12, 0.34), (0.07, 0.28), (0.002, 0.27)]
    m.lathe("ceramic", prof, center=(0, 0, cz), sides=24, sz=1.2)
    m.rbox("ceramic", (0, 0.2, 0.14), (0.34, 0.4, 0.2), 0.07, seg=3)                       # back of the bowl
    m.rbox("ceramic", (0, 0.66, 0.2), (0.4, 0.42, 0.2), 0.03, seg=3)                       # cistern
    m.rbox("ceramic", (0, 0.88, 0.2), (0.42, 0.03, 0.22), 0.012, seg=3)                    # cistern lid
    # seat ring and closed lid
    seat = [(0.125, 0.43), (0.125, 0.45), (0.145, 0.462), (0.18, 0.462), (0.192, 0.45), (0.192, 0.432), (0.175, 0.425), (0.125, 0.43)]
    m.lathe("enamel", seat, center=(0, 0, cz), sides=24, sz=1.2)
    lid = [(0.19, 0.452), (0.194, 0.468), (0.18, 0.485), (0.12, 0.494), (0.002, 0.497)]
    m.lathe("enamel", lid, center=(0, 0, cz), sides=24, sz=1.2)
    for sx in (-1, 1):
        m.cbox("chrome", (sx * 0.12, 0.465, 0.115), (0.03, 0.02, 0.03), 0.003)              # hinges
    m.cbox("chrome", (-0.14, 0.89, 0.13), (0.07, 0.014, 0.014), 0.003)                       # flush lever
    write_prop("toilet_home", "ToiletHome", m, [((0, 0.45, 0.03), (0.42, 0.9, 0.6))],
               "Close-coupled toilet: lathe bowl, seat and closed lid, cistern with lever (front -Z; origin at the floor under the bowl, wall at z +0.30)")


def basin():
    m = M()
    # bowl: outer wall, rolled rim, inside, as one lathe profile; x radius .26, z radius .22
    prof = [(0.05, 0.69), (0.1, 0.73), (0.19, 0.78), (0.245, 0.83), (0.262, 0.86), (0.258, 0.875), (0.246, 0.878),
            (0.23, 0.872), (0.2, 0.84), (0.15, 0.805), (0.08, 0.784), (0.002, 0.78)]
    m.lathe("ceramic", prof, center=(0, 0, 0.0), sides=28, sz=0.85)
    m.rbox("ceramic", (0, 0.905, 0.2), (0.5, 0.1, 0.04), 0.02, seg=3)                     # splashback
    m.lathe("ceramic", [(0.07, 0.0), (0.07, 0.02), (0.056, 0.05), (0.052, 0.69)], center=(0, 0, 0.12), sides=16)
    m.lathe("ceramic", [(0.002, 0.0), (0.09, 0.0), (0.09, 0.015), (0.07, 0.025)], center=(0, 0, 0.12), sides=16)
    m.lathe("dark", [(0.002, 0.781), (0.022, 0.781)], center=(0, 0, 0.0), sides=12)
    # tap: swan spout + cross-head handles on the back edge
    tz = 0.14
    m.lathe("chrome", [(0.028, 0.865), (0.026, 0.88), (0.012, 0.9), (0.012, 0.93)], center=(0, 0, tz), sides=12)
    m.tube("chrome", [(0, 0.93, tz), (0, 0.955, tz - 0.01), (0, 0.96, tz - 0.05), (0, 0.945, tz - 0.075), (0, 0.925, tz - 0.08)], 0.01, sides=8)
    for sx in (-1, 1):
        m.lathe("chrome", [(0.018, 0.865), (0.012, 0.9), (0.008, 0.91), (0.02, 0.918), (0.02, 0.93), (0.002, 0.934)], center=(sx * 0.1, 0, tz), sides=10)
    # glass shelf on brackets above the wall, below the mirror cabinet
    m.cbox("glass", (0, 0.99, 0.165), (0.4, 0.012, 0.1), 0.001)
    for sx in (-1, 1):
        m.cbox("chrome", (sx * 0.18, 0.975, 0.19), (0.016, 0.03, 0.05), 0.002)
    write_prop("basin_pedestal", "BasinPedestal", m, [((0, 0.45, 0.04), (0.54, 0.9, 0.5))],
               "Pedestal basin: lathe bowl with rolled rim, splashback, swan tap and cross-head handles, glass shelf (front -Z; origin at the floor under the bowl, wall at z +0.22)")


def mirror_cabinet():
    m = M()
    W, H, D = 0.54, 0.74, 0.12
    m.cbox("enamel", (0, 0, 0.0), (W, H, D), 0.004)
    m.cbox("enamel", (0, 0, -D / 2 - 0.004), (W - 0.02, H - 0.02, 0.008), 0.003)            # door frame, proud
    m.cbox("mirror", (0, 0, -D / 2 - 0.0085), (W - 0.1, H - 0.1, 0.002), 0.0)
    m.cbox("chrome", (W / 2 - 0.02, 0.0, -D / 2 - 0.016), (0.012, 0.1, 0.01), 0.002)
    write_prop("mirror_cabinet", "MirrorCabinet", m, [((0, 0, 0), (W, H, D))],
               "Wall-hung bathroom mirror cabinet with a framed mirror door and a pull (front -Z; origin at the centre, back at z +0.06)")


def towel_rail():
    m = M()
    W = 0.56
    m.tube("chrome", [(-W / 2, 0, 0), (W / 2, 0, 0)], 0.011, sides=10)
    for sx in (-1, 1):
        m.tube("chrome", [(sx * (W / 2 - 0.01), 0, 0), (sx * (W / 2 - 0.01), 0, 0.06)], 0.009, sides=8)
        m.cbox("chrome", (sx * (W / 2 - 0.01), 0, 0.062), (0.04, 0.04, 0.004), 0.001)
    # towel folded over the rail: cross-section path in (y, z), waved a little along x
    tw = 0.5
    nx = 25
    # build explicitly: front hang (y -0.5..0), arc over the top, back hang (y 0..-0.34)
    path = []
    for k in range(11):
        path.append((-0.5 + 0.5 * k / 10, -0.027))
    for k in range(1, 12):
        a = math.pi * k / 12
        path.append((0.027 * math.sin(a), -0.027 * math.cos(a)))
    for k in range(1, 9):
        path.append((-0.34 * k / 8, 0.027))
    def rows_for(lo, hi):
        rows = []
        for (y, z) in path[lo:hi]:
            row = []
            for i in range(nx):
                x = -tw / 2 + tw * i / (nx - 1)
                wave = 0.006 * math.sin(i * 0.75 + y * 7) * (1.0 if y < -0.05 else 0.3) * (1 if z < 0 else -1)
                sag = 0.006 * math.sin(i * 0.6 + 1.0) * max(0.0, -y) * (1 if z > 0 else 1.2)
                row.append((x, y + (0.0 if y > -0.02 else 0.0), z + wave + (0.008 * (-y) if z < 0 else 0.004 * (-y)) * 0.6 * (1 if z < 0 else 1)))
            rows.append(row)
        return rows
    split = 11 + 11 + 8
    m.surf("towel", rows_for(0, 28), flip=True)
    m.surf("towel", rows_for(27, split), flip=True)
    # coloured hem band on the front, below the fold line
    rows = []
    for k in range(5):
        y = -0.43 - 0.012 * k
        row = []
        for i in range(nx):
            x = -tw / 2 + tw * i / (nx - 1)
            row.append((x, y, -0.027 - 0.008 * (-y) * 0.6 - 0.0015 + 0.006 * math.sin(i * 0.75 + y * 7)))
        rows.append(row)
    m.surf("towel_band", rows, flip=True)
    write_prop("towel_rail", "TowelRail", m, [((0, -0.25, 0.0), (0.56, 0.6, 0.12))],
               "Chrome towel rail with a terry towel folded over it (front -Z; origin at the rail centre, wall at z +0.062)")


def shower_curtain():
    m = M()
    # rail 1.7 m long along x, curtain gathered at the +x end, rings every 6 cm; origin at the rail centre
    L = 1.7
    m.tube("chrome", [(-L / 2, 0, 0), (L / 2, 0, 0)], 0.012, sides=10)
    x0, x1 = 0.28, 0.80
    nx = 56
    ny = 14
    hang = 1.46
    rows = []
    for j in range(ny):
        v = j / (ny - 1)
        y = -0.04 - hang * v
        row = []
        for i in range(nx):
            u = i / (nx - 1)
            x = x0 + (x1 - x0) * u
            amp = 0.022 + 0.016 * v
            z = amp * math.sin(2 * math.pi * (x - x0) / 0.115 + 0.4 * v) + 0.004 * math.sin(11 * x + 5 * v)
            yy = y - 0.02 * v * math.sin(2 * math.pi * (x - x0) / 0.115 + 1.0)  # hem scallops slightly
            row.append((x, yy, z))
        rows.append(row)
    m.surf("shower", rows, flip=True)
    nring = int((x1 - x0) / 0.06) + 1
    for k in range(nring):
        x = x0 + k * (x1 - x0) / (nring - 1)
        z = 0.022 * math.sin(2 * math.pi * (x - x0) / 0.115 + 0.0)
        m.tube("chrome", [(x, 0.012, 0.0), (x, -0.025, z * 0.3), (x, -0.042, z)], 0.003, sides=4)
    write_prop("shower_curtain", "ShowerCurtain", m, [((0.54, -0.75, 0.0), (0.56, 1.5, 0.12))],
               "Chrome shower rail 1.7 m with a pleated curtain on rings, gathered at one end; origin at the rail centre (symmetric in z)")


# ================================================================ tablecloth (cloth sim)

def _rrect(a, b, r, n_arc=7, n_side=12):
    """Rounded-rect outline, counter-clockwise from above: [(x, z, nx, nz)] with outward normals."""
    r = max(min(r, a - 0.001, b - 0.001), 0.002)
    pts = []
    corners = [(a - r, b - r, 0), (-(a - r), b - r, 90), (-(a - r), -(b - r), 180), (a - r, -(b - r), 270)]
    for ci, (cx, cz, a0) in enumerate(corners):
        for k in range(n_arc + 1):
            ang = math.radians(a0 + 90.0 * k / n_arc)
            nx, nz = math.cos(ang), math.sin(ang)
            pts.append((cx + r * nx, cz + r * nz, nx, nz))
        # straight run to the next corner
        nxt = corners[(ci + 1) % 4]
        ex, ez = (nxt[0] - r * math.cos(math.radians(nxt[2])), nxt[1] - r * math.sin(math.radians(nxt[2])))
        sx, sz = pts[-1][0], pts[-1][1]
        nx, nz = pts[-1][2], pts[-1][3]
        for k in range(1, n_side):
            f = k / n_side
            pts.append((sx + (ex - sx) * f, sz + (ez - sz) * f, nx, nz))
    return pts


def tablecloth_dining():
    """Analytic draped tablecloth (no sim): flat top, rolled edge, hanging skirt with soft folds, fuller corners."""
    a, b = 1.54 / 2 + 0.05, 0.86 / 2 + 0.05     # library dining_table top at the kitchen scale (0.75, 0.95, 0.75)
    H, cz = 0.75, -0.0075
    r = 0.07
    m = M()
    rows = []
    top = H + 0.014
    n_in = 6
    for k in range(n_in):                          # flat top, rings shrinking to the centre line
        d = b * k / (n_in - 1)
        ring = _rrect(max(a - d, 0.003), max(b - d, 0.003), r - d if r - d > 0.003 else 0.003)
        rows.append([(p[0], top, p[1] + cz) for p in ring])
    ring0 = _rrect(a, b, r)
    n = len(ring0)
    rows.append([(p[0], top, p[1] + cz) for p in ring0])
    roll = 0.014
    for k in range(1, 5):                          # rolled edge
        th = math.pi / 2 * k / 4
        rows.append([(p[0] + p[2] * roll * math.sin(th), top - roll * (1 - math.cos(th)), p[1] + p[3] * roll * math.sin(th) + cz) for p in ring0])
    # perimeter arc length for fold phase, and corner weight
    s = [0.0]
    for i in range(1, n + 1):
        q0, q1 = ring0[i - 1], ring0[i % n]
        s.append(s[-1] + math.hypot(q1[0] - q0[0], q1[1] - q0[1]))
    corner = []
    for p in ring0:
        corner.append(1.0 if (abs(p[0]) > a - r - 1e-6 and abs(p[1]) > b - r - 1e-6) else 0.0)
    nrows = 12
    hang_base = 0.23
    for v in range(1, nrows + 1):
        f = v / nrows
        row = []
        for i, p in enumerate(ring0):
            ph = 2 * math.pi * s[i] / 0.24
            amp = (0.010 + 0.014 * corner[i] + 0.004 * math.sin(s[i] * 5.1)) * f ** 0.8
            fold = amp * math.sin(ph + 0.8 * f) + 0.5 * amp * math.sin(2.3 * ph + 1.7)
            hang = hang_base + 0.045 * corner[i] + 0.012 * math.sin(ph * 1.0 + 0.5)
            out = roll + 0.004 * f + fold
            y = top - roll - hang * f - 0.008 * f * math.sin(ph + 1.9)
            row.append((p[0] + p[2] * out, y, p[1] + p[3] * out + cz))
        rows.append(row)
    inside = [(0, 0.3, cz)] * len(rows)
    # planar UVs on the top, perimeter x height on the skirt (metres)
    uv = []
    for j, row in enumerate(rows):
        if j <= n_in + 0:
            uv.append([(p[0], p[2]) for p in row])
        else:
            uv.append([(s[i], -row[i][1] * 1.0 + 0.3 * math.sin(i * 0.0)) for i in range(len(row))])
    m.surf("gingham", rows, close=True, ref=(2, inside), uv=uv, flat_rows=n_in + 1)
    write_prop("tablecloth_dining", "TableclothDining", m, [], "Gingham tablecloth draped over the dining table, 0.25 m skirt with soft folds and fuller corners; origin = table origin")


# ================================================================ textures and materials

def _png(path, w, h, rows):
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    raw = b"".join(b"\x00" + bytes(r) for r in rows)
    with open(path, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)) +
                 chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def write_materials():
    os.makedirs(os.path.join(HOME, "materials"), exist_ok=True)
    # gingham texture: one period = 2 stripes
    N = 64
    rows = []
    for y in range(N):
        r = []
        for x in range(N):
            a, b = (x // 32) % 2 == 0, (y // 32) % 2 == 0
            if a and b:
                c = (150, 52, 48)
            elif a or b:
                c = (216, 164, 150)
            else:
                c = (240, 232, 214)
            # a little cotton weave
            k = ((x * 7 + y * 13) % 5) - 2
            r += [max(0, min(255, c[0] + k * 2)), max(0, min(255, c[1] + k * 2)), max(0, min(255, c[2] + k * 2))]
        rows.append(r)
    _png(os.path.join(HOME, "materials", "gingham_red.png"), N, N, rows)
    files = {
        "gingham_red.tres": '''[gd_resource type="StandardMaterial3D" load_steps=2 format=3]

[ext_resource type="Texture2D" path="res://assets/shared/props/home/materials/gingham_red.png" id="tex"]

[resource]
albedo_texture = ExtResource("tex")
texture_filter = 5
cull_mode = 2
uv1_scale = Vector3(25, 25, 1)
roughness = 0.95
''',
        "fridge_cream.tres": '''[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.84, 0.82, 0.72, 1)
roughness = 0.35
''',
        "seam_dark.tres": '''[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.12, 0.115, 0.105, 1)
roughness = 0.85
''',
        "paper_note.tres": '''[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.92, 0.9, 0.8, 1)
roughness = 0.9
''',
        "towel_terry.tres": '''[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.82, 0.6, 0.42, 1)
roughness = 1.0
cull_mode = 2
''',
        "towel_band.tres": '''[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.9, 0.86, 0.76, 1)
roughness = 1.0
cull_mode = 2
''',
        "shower_curtain_pleated.tres": '''[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.7, 0.8, 0.82, 1)
roughness = 0.8
cull_mode = 2
''',
        "radiator_enamel.tres": '''[gd_resource type="StandardMaterial3D" format=3]

[resource]
albedo_color = Color(0.86, 0.85, 0.8, 1)
roughness = 0.38
''',
    }
    for n, t in files.items():
        with open(os.path.join(HOME, "materials", n), "w") as fh:
            fh.write(t)


PROPS = {f.__name__: f for f in (hall_table, kitchen_base_sink, kitchen_base_two, kitchen_base_one, kitchen_upper_wide,
                                  kitchen_upper_narrow, kitchen_hood, kitchen_fridge, radiator, wardrobe, bath_tub,
                                  toilet, basin, mirror_cabinet, towel_rail, shower_curtain, tablecloth_dining)}

if __name__ == "__main__":
    write_materials()
    os.makedirs(MESHDIR, exist_ok=True)
    for n in (sys.argv[1:] or PROPS):
        PROPS[n]()
