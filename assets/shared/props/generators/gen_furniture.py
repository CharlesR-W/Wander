"""Emit the library furniture set: reading_table, reading_chair, reading_armchair.

Each prop is one OBJ mesh (assets/shared/props/furniture/<name>.obj, one surface per material, chamfered
timber, rounded leather cushions, smooth normals) wrapped in a StaticBody3D scene
(assets/shared/props/<name>.tscn) with a single BoxShape3D. Origin = floor under the centre (table) or under
the seat centre (chairs); chairs face -Z (sitter looks toward -Z, back rest at +Z).

Run: python3 assets/shared/props/generators/gen_furniture.py   (then ./wander check <a place using them>)
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from tscn import Scene

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
PROPS = os.path.join(ROOT, "assets", "shared", "props")
MESHDIR = os.path.join(PROPS, "furniture")

# material slot -> shared material (surface order = order of first use, so list every slot a prop uses first)
MATS = {
    "oak": "res://assets/shared/materials/furniture_oak.tres",        # UV-mapped, grain along u
    "leather": "res://assets/shared/materials/furniture_leather.tres",
}


# ---------------------------------------------------------------- geometry

def _rotx(p, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    x, y, z = p
    return (x, y * c - z * s, y * s + z * c)


def _roty(p, deg):
    a = math.radians(deg)
    c, s = math.cos(a), math.sin(a)
    x, y, z = p
    return (x * c + z * s, y, -x * s + z * c)


def _norm(v):
    l = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / l for c in v)


class Mesh:
    """Triangles grouped by material slot; positions, smooth/flat normals and UVs in metres.

    Timber parts get planar UVs per face with u along the part's grain axis (its longest side unless given),
    plus a per-part random offset, so the grain runs along every leg, rail and arm whatever its direction.
    """

    def __init__(self):
        self.groups = {}  # mat -> list of triangles [(p, n, uv) x3]
        self.order = []
        self.parts = 0

    def _g(self, mat):
        if mat not in self.groups:
            self.groups[mat] = []
            self.order.append(mat)
        return self.groups[mat]

    def _xf(self, p, center, rx, ry):
        if rx:
            p = _rotx(p, rx)
        if ry:
            p = _roty(p, ry)
        return (p[0] + center[0], p[1] + center[1], p[2] + center[2])

    def _xn(self, n, rx, ry):
        if rx:
            n = _rotx(n, rx)
        if ry:
            n = _roty(n, ry)
        return n

    def _offset(self):
        self.parts += 1
        i = self.parts
        fr = lambda x: x - math.floor(x)
        return (fr(math.sin(i * 12.9898) * 43758.5453) * 3.0, fr(math.sin(i * 78.233) * 12543.123) * 3.0)

    def _tris(self, g, ps, ns, uvs, center, rx, ry, idx):
        P = [self._xf(p, center, rx, ry) for p in ps]
        N = [self._xn(n, rx, ry) for n in ns]
        for tri in idx:
            a, b, c = (P[i] for i in tri)
            e1 = tuple(b[k] - a[k] for k in range(3))
            e2 = tuple(c[k] - a[k] for k in range(3))
            fn = (e1[1] * e2[2] - e1[2] * e2[1], e1[2] * e2[0] - e1[0] * e2[2], e1[0] * e2[1] - e1[1] * e2[0])
            avg = tuple(sum(N[i][k] for i in tri) for k in range(3))
            if sum(fn[k] * avg[k] for k in range(3)) < 0:
                tri = (tri[0], tri[2], tri[1])
            g.append([(P[i], N[i], uvs[i]) for i in tri])

    def cbox(self, mat, center, size, ch=0.003, rx=0.0, ry=0.0, grain=None):
        """Chamfered box (flat faces + 45-degree chamfer strips that catch a highlight)."""
        g = self._g(mat)
        h = [s / 2 for s in size]
        ch = min(ch, *(x * 0.45 for x in h))
        if grain is None:
            grain = max(range(3), key=lambda k: size[k])
        ou, ov = self._offset()

        def uv(p, a):
            others = [k for k in range(3) if k != a]
            if grain in others:
                uax = grain
                vax = others[0] if others[1] == grain else others[1]
            else:
                uax, vax = sorted(others, key=lambda k: -size[k])
            return (p[uax] + ou, p[vax] + ov)

        def V(s, a):
            return tuple(s[k] * (h[k] if k == a else h[k] - ch) for k in range(3))

        quad = ((0, 1, 2), (0, 2, 3))
        for a in range(3):
            for sa in (-1, 1):
                b, c = [k for k in range(3) if k != a]
                cs = []
                for sb, sc in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    s = [0, 0, 0]
                    s[a], s[b], s[c] = sa, sb, sc
                    cs.append(V(s, a))
                n = [0, 0, 0]
                n[a] = sa
                self._tris(g, cs, [tuple(n)] * 4, [uv(p, a) for p in cs], center, rx, ry, quad)
        if ch <= 0:
            return
        for c in range(3):
            a, b = [k for k in range(3) if k != c]
            for sa in (-1, 1):
                for sb in (-1, 1):
                    ps = []
                    for sc, ax in ((-1, a), (-1, b), (1, b), (1, a)):
                        s = [0, 0, 0]
                        s[a], s[b], s[c] = sa, sb, sc
                        ps.append(V(s, ax))
                    n = [0, 0, 0]
                    n[a], n[b] = sa, sb
                    n = _norm(n)
                    # map the strip with whichever neighbouring face shows long grain
                    fa = a if grain != a else b
                    self._tris(g, ps, [n] * 4, [uv(p, fa) for p in ps], center, rx, ry, quad)
        for s in ((sx, sy, sz) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)):
            ps = [V(s, 0), V(s, 1), V(s, 2)]
            n = _norm(s)
            fa = 0 if grain != 0 else 1
            self._tris(g, ps, [n] * 3, [uv(p, fa) for p in ps], center, rx, ry, ((0, 1, 2),))

    def rbox(self, mat, center, size, r, seg=4, rx=0.0, ry=0.0, sag=0.0):
        """Rounded box with smooth normals (cushions). sag dishes the top face (a sat-in cushion)."""
        g = self._g(mat)
        h = [s / 2 for s in size]
        r = min(r, *(x * 0.98 for x in h))
        inner = [x - r for x in h]
        ou, ov = self._offset()

        def samples(k):
            out = []
            for i in range(seg, -1, -1):
                out.append(-inner[k] - r * math.tan(math.radians(45.0 * i / seg)))
            mids = 4
            for i in range(1, mids):
                out.append(-inner[k] + 2 * inner[k] * i / mids)
            for i in range(0, seg + 1):
                out.append(inner[k] + r * math.tan(math.radians(45.0 * i / seg)))
            return out

        def surf(q):
            cl = [max(-inner[k], min(inner[k], q[k])) for k in range(3)]
            d = [q[k] - cl[k] for k in range(3)]
            n = _norm(d)
            p = [cl[k] + r * n[k] for k in range(3)]
            if sag and n[1] > 0:
                fx = max(0.0, 1 - (p[0] / h[0]) ** 2)
                fz = max(0.0, 1 - (p[2] / h[2]) ** 2)
                p[1] -= sag * fx * fz * n[1]
            return tuple(p), n

        quad = ((0, 1, 2), (0, 2, 3))
        for a in range(3):
            b, c = [k for k in range(3) if k != a]
            sb, sc = samples(b), samples(c)
            for sa in (-1, 1):
                grid = []
                for vb in sb:
                    row = []
                    for vc in sc:
                        q = [0, 0, 0]
                        q[a], q[b], q[c] = sa * h[a], vb, vc
                        p, n = surf(q)
                        row.append((p, n, (p[b] + ou, p[c] + ov)))
                    grid.append(row)
                for i in range(len(sb) - 1):
                    for j in range(len(sc) - 1):
                        cell = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
                        self._tris(g, [x[0] for x in cell], [x[1] for x in cell], [x[2] for x in cell],
                                   center, rx, ry, quad)

    def write_obj(self, path, name):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        lines = [f"# {name}: generated by assets/shared/props/generators/gen_furniture.py (do not hand-edit)",
                 f"mtllib {os.path.basename(path)[:-4]}.mtl", f"o {name}"]
        vi = 1
        vlines, flines = [], []
        for mat in self.order:
            flines.append(f"usemtl {mat}")
            for tri in self.groups[mat]:
                idx = []
                for p, n, t in tri:
                    vlines.append(f"v {p[0]:.5f} {p[1]:.5f} {p[2]:.5f}")
                    vlines.append(f"vt {t[0]:.5f} {t[1]:.5f}")
                    vlines.append(f"vn {n[0]:.4f} {n[1]:.4f} {n[2]:.4f}")
                    idx.append(vi)
                    vi += 1
                flines.append("f " + " ".join(f"{i}/{i}/{i}" for i in idx))
        with open(path, "w") as fh:
            fh.write("\n".join(lines + vlines + flines) + "\n")
        with open(path[:-4] + ".mtl", "w") as fh:
            for mat in self.order:
                fh.write(f"newmtl {mat}\nKd 0.6 0.45 0.3\n\n")


VARIANTS = {"": {}, "_walnut": {"oak": "res://assets/shared/materials/furniture_walnut.tres"}}


def _write_scene(name, root_name, mesh, coll_size, coll_center, note):
    """One OBJ per prop; a scene per timber variant (same mesh, different surface materials).
    The collision box is the mesh's bounding box (coll_size/coll_center are only a fallback)."""
    pts = [v[0] for mat in mesh.order for tri in mesh.groups[mat] for v in tri]
    if pts:
        lo = [min(p[k] for p in pts) for k in range(3)]
        hi = [max(p[k] for p in pts) for k in range(3)]
        coll_size = tuple(round(hi[k] - lo[k], 3) for k in range(3))
        coll_center = tuple(round((hi[k] + lo[k]) / 2, 4) for k in range(3))
    obj = os.path.join(MESHDIR, f"{name}.obj")
    mesh.write_obj(obj, name)
    for suffix, swap in VARIANTS.items():
        s = Scene()
        m = s.ext_res("ArrayMesh", f"res://assets/shared/props/furniture/{name}.obj", "mesh")
        mats = {k: s.ext_res("Material", swap.get(k, MATS[k]), k) for k in mesh.order}
        props = {f"surface_material_override/{i}": mats[k] for i, k in enumerate(mesh.order)}
        s.node(root_name, "StaticBody3D", None)
        s.node("Mesh", "MeshInstance3D", ".", mesh=m, **props)
        s.node("Collision", "CollisionShape3D", ".", position=coll_center, shape=s.shape_box(coll_size))
        head, rest = s.text().split("\n", 1)
        text = head + "\n; " + note + (" Walnut variant." if suffix else "") + "\n" + rest
        with open(os.path.join(PROPS, f"{name}{suffix}.tscn"), "w") as fh:
            fh.write(text)


# ---------------------------------------------------------------- props

def reading_table():
    """Arts-and-Crafts library reading table, honeyed oak. 1.90 x 0.88, top at 0.75, long axis X."""
    m = Mesh()
    L, W, H = 1.90, 0.88, 0.75
    T1, T2 = 0.034, 0.012          # top slab, stepped sub-lip under it (edge profile)
    LEG = 0.085
    lx, lz = 0.80, 0.31            # leg centres
    # top: slab with a bold chamfer + a set-back lip below it
    m.cbox("oak", (0, H - T1 / 2, 0), (L, T1, W), ch=0.007)
    m.cbox("oak", (0, H - T1 - T2 / 2, 0), (L - 0.04, T2, W - 0.04), ch=0.003)
    under = H - T1 - T2 + 0.003    # legs and aprons run 3 mm up into the top (no coplanar seam)
    # legs
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.cbox("oak", (sx * lx, under / 2, sz * lz), (LEG, under, LEG), ch=0.005)
    # aprons (set back 12 mm from the leg faces)
    ap_h, ap_t = 0.10, 0.028
    zf = lz + LEG / 2 - 0.012 - ap_t / 2
    for sz in (-1, 1):
        m.cbox("oak", (0, under - ap_h / 2, sz * zf), (2 * lx - LEG + 0.004, ap_h, ap_t), ch=0.003)
    xf = lx + LEG / 2 - 0.012 - ap_t / 2
    for sx in (-1, 1):
        m.cbox("oak", (sx * xf, under - ap_h / 2, 0), (ap_t, ap_h, 2 * lz - LEG + 0.004), ch=0.003)
    # small cove block under the apron line at each leg (reads as a moulding)
    # end stretchers (along Z) and the long central stretcher (along X): an H-frame
    st_y, st_h, st_t = 0.15, 0.075, 0.042
    for sx in (-1, 1):
        m.cbox("oak", (sx * lx, st_y, 0), (st_t, st_h, 2 * lz - LEG + 0.004), ch=0.004)
        # through-tenon ends proud of the legs
        for sz in (-1, 1):
            m.cbox("oak", (sx * lx, st_y, sz * (lz + LEG / 2 + 0.006)), (st_t * 0.55, st_h * 0.55, 0.014), ch=0.002)
    m.cbox("oak", (0, st_y + 0.01, 0), (2 * lx - st_t + 0.004, 0.06, 0.05), ch=0.004)
    # feet pads (slightly wider than the legs: a chunky, planted base)
    for sx in (-1, 1):
        for sz in (-1, 1):
            m.cbox("oak", (sx * lx, 0.012, sz * lz), (LEG + 0.016, 0.024, LEG + 0.016), ch=0.004)
    _write_scene("reading_table", "ReadingTable", m, (L, H, W), (0, H / 2, 0),
                 "Library reading table (generated by generators/gen_furniture.py). Origin = floor under the centre; "
                 "long axis X; 1.90 x 0.88 m, top at 0.75 m.")


def _post_frame(rake, pivot):
    """Point at distance s along a post raked back by `rake` degrees from `pivot` (y, z)."""
    a = math.radians(rake)
    return lambda s, x=0.0, dz=0.0: (x, pivot[0] + s * math.cos(a) - dz * math.sin(a), pivot[1] + s * math.sin(a) + dz * math.cos(a))


def reading_chair():
    """Mission-style library side chair: oak, slatted back, leather drop-in seat. Faces -Z."""
    m = Mesh()
    W = 0.48
    LEG = 0.044
    lx = W / 2 - LEG / 2
    zf, zb = -0.19, 0.19           # front / back leg centres
    seat_rail_top = 0.405
    # front legs
    for sx in (-1, 1):
        m.cbox("oak", (sx * lx, seat_rail_top / 2, zf), (LEG, seat_rail_top, LEG), ch=0.004)
    # back legs: vertical to the seat, then a raked post
    rake = 11.0
    post = _post_frame(rake, (seat_rail_top - 0.03, zb))
    for sx in (-1, 1):
        m.cbox("oak", (sx * lx, (seat_rail_top + 0.01) / 2, zb), (LEG, seat_rail_top + 0.01, 0.046), ch=0.004)
        plen = 0.53
        m.cbox("oak", post(plen / 2, sx * lx), (LEG, plen, 0.046), ch=0.004, rx=rake)
        # rounded-off post cap
        m.cbox("oak", post(plen + 0.006, sx * lx), (LEG - 0.006, 0.012, 0.04), ch=0.004, rx=rake)
    # seat rails
    rh, rt = 0.075, 0.022
    inner_x = 2 * lx - LEG + 0.004
    for z, t in ((zf, 0), (zb, 0)):
        m.cbox("oak", (0, seat_rail_top - rh / 2, z), (inner_x, rh, rt), ch=0.003)
    for sx in (-1, 1):
        m.cbox("oak", (sx * lx, seat_rail_top - rh / 2, (zf + zb) / 2), (rt, rh, zb - zf - LEG + 0.004), ch=0.003)
    # seat board (a lip proud of the rails) + leather drop-in cushion
    m.cbox("oak", (0, seat_rail_top + 0.008, (zf + zb) / 2 - 0.006), (W + 0.004, 0.016, zb - zf + LEG + 0.01), ch=0.004)
    m.rbox("leather", (0, 0.423, (zf + zb) / 2 - 0.004), (W - 0.03, 0.042, zb - zf + 0.012), 0.016,
           seg=3, sag=-0.006)
    # back: crest rail, lower rail, five slats
    bw = inner_x
    m.cbox("oak", post(0.47, 0.0), (bw, 0.085, 0.024), ch=0.004, rx=rake)
    m.cbox("oak", post(0.13, 0.0), (bw, 0.045, 0.022), ch=0.003, rx=rake)
    n, sw = 5, 0.042
    gap = (bw - n * sw) / (n + 1)
    for i in range(n):
        x = -bw / 2 + gap + sw / 2 + i * (sw + gap)
        m.cbox("oak", post(0.29, x), (sw, 0.25, 0.013), ch=0.002, rx=rake)
    # stretchers: sides low, front and back a little higher (staggered joints)
    for sx in (-1, 1):
        m.cbox("oak", (sx * lx, 0.15, (zf + zb) / 2), (0.026, 0.036, zb - zf - LEG + 0.004), ch=0.003)
    m.cbox("oak", (0, 0.21, zf), (inner_x, 0.036, 0.026), ch=0.003)
    m.cbox("oak", (0, 0.21, zb), (inner_x, 0.036, 0.026), ch=0.003)
    top = post(0.53 + 0.012)
    zmin, zmax = zf - LEG / 2, top[2] + 0.03
    _write_scene("reading_chair", "ReadingChair", m, (W, top[1], zmax - zmin), (0, top[1] / 2, (zmin + zmax) / 2),
                 "Library side chair (generated by generators/gen_furniture.py). Origin = floor under the seat centre; "
                 "sitter faces -Z (back at +Z); seat 0.45 m.")


def reading_armchair():
    """Morris-style library armchair: chunky oak frame, broad flat arms, slatted sides, leather cushions."""
    m = Mesh()
    LEG = 0.065
    lx = 0.325                      # leg centre x (outer face 0.36)
    zf, zb = -0.29, 0.31           # front / back leg centres
    arm_y = 0.625                  # arm top
    AT, AW = 0.038, 0.125          # arm thickness, width
    # legs up to the arms
    for sx in (-1, 1):
        for z in (zf, zb):
            m.cbox("oak", (sx * lx, (arm_y - AT) / 2, z), (LEG, arm_y - AT, LEG), ch=0.005)
    # arms: flat boards over the legs, overhanging the front, slightly outboard
    ax = lx + 0.012
    a0, a1 = zf - LEG / 2 - 0.05, zb + LEG / 2 + 0.015
    for sx in (-1, 1):
        m.cbox("oak", (sx * ax, arm_y - AT / 2, (a0 + a1) / 2), (AW, AT, a1 - a0), ch=0.007)
        # corbel under the arm's front overhang
        m.cbox("oak", (sx * lx, arm_y - AT - 0.06, zf - LEG / 2 - 0.012), (0.034, 0.12, 0.024), ch=0.003)
    # seat rails
    srt, srh, srt_t = 0.33, 0.10, 0.026
    inner_x = 2 * lx - LEG + 0.004
    inner_z = zb - zf - LEG + 0.004
    m.cbox("oak", (0, srt - srh / 2, zf), (inner_x, srh, srt_t), ch=0.004)
    m.cbox("oak", (0, srt - srh / 2, zb), (inner_x, srh, srt_t), ch=0.004)
    for sx in (-1, 1):
        m.cbox("oak", (sx * lx, srt - srh / 2, (zf + zb) / 2), (srt_t, srh, inner_z), ch=0.004)
        # upper side rail under the arm, and four slats between it and the seat rail
        m.cbox("oak", (sx * lx, arm_y - AT - 0.03, (zf + zb) / 2), (0.024, 0.06, inner_z), ch=0.003)
        n, sw = 4, 0.05
        span = inner_z
        gap = (span - n * sw) / (n + 1)
        h0, h1 = srt, arm_y - AT - 0.06
        for i in range(n):
            z = zf + LEG / 2 + gap + sw / 2 + i * (sw + gap)
            m.cbox("oak", (sx * lx, (h0 + h1) / 2, z), (0.016, h1 - h0, sw), ch=0.002)
    # low stretchers
    for sx in (-1, 1):
        m.cbox("oak", (sx * lx, 0.10, (zf + zb) / 2), (0.03, 0.05, inner_z), ch=0.004)
    m.cbox("oak", (0, 0.10, zf), (inner_x, 0.05, 0.03), ch=0.004)
    # back frame: raked posts between the arms, crest rail, lower rail, slats
    rake = 16.0
    post = _post_frame(rake, (srt - 0.04, zb - 0.07))
    bx = lx - LEG / 2 - 0.022 - 0.004   # back posts just inside the legs
    plen = 0.64
    for sx in (-1, 1):
        m.cbox("oak", post(plen / 2, sx * bx), (0.044, plen, 0.05), ch=0.004, rx=rake)
    bw = 2 * bx - 0.044 + 0.004
    m.cbox("oak", post(plen - 0.06, 0.0), (bw, 0.09, 0.028), ch=0.004, rx=rake)
    m.cbox("oak", post(0.16, 0.0), (bw, 0.05, 0.026), ch=0.003, rx=rake)
    n, sw = 5, 0.045
    gap = (bw - n * sw) / (n + 1)
    for i in range(n):
        x = -bw / 2 + gap + sw / 2 + i * (sw + gap)
        m.cbox("oak", post((0.185 + plen - 0.105) / 2, x, dz=0.004), (sw, plen - 0.105 - 0.185, 0.014), ch=0.002,
               rx=rake)
    # cushions: seat (on a sprung deck just below the rail tops) and back (leaning on the slats)
    seat_w = inner_x - 0.012
    seat_d = inner_z + 0.03
    m.rbox("leather", (0, srt + 0.025, (zf + zb) / 2 - 0.01), (seat_w, 0.13, seat_d), 0.04, seg=4, sag=0.018, rx=4.0)
    cush_len = 0.45
    m.rbox("leather", post(0.165 + cush_len / 2, 0.0, dz=-0.07), (bw - 0.01, cush_len, 0.11), 0.04, seg=4,
           rx=rake)
    top = post(plen)
    zmin, zmax = a0, max(a1, top[2] + 0.03)
    w = 2 * (ax + AW / 2)
    _write_scene("reading_armchair", "ReadingArmchair", m, (w, top[1], zmax - zmin), (0, top[1] / 2, (zmin + zmax) / 2),
                 "Library armchair (generated by generators/gen_furniture.py). Origin = floor under the seat centre; "
                 "sitter faces -Z (back at +Z); cushion top about 0.44 m, arms 0.625 m.")


if __name__ == "__main__":
    reading_table()
    reading_chair()
    reading_armchair()
    print("wrote reading_table, reading_chair, reading_armchair")
