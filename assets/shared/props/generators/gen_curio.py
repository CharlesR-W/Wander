"""Curio / instrument props for assets/shared/props/curio/ (Myst-like studies, lighthouses, stone islands).

Makes: orrery, armillary_sphere, sextant, dial_box, rotary_phone (+ rotary_phone_cream), and wraps the Poly Haven
Lantern_01 model as lantern_lit / lantern_unlit.

Meshes are generated with meshkit.py (OBJ in curio/mesh/, one surface per material, smooth normals, UVs in metres),
materials are written to curio/materials/, the dial face is drawn with PIL into curio/materials/dial_face.png,
scenes go to curio/<name>.tscn. Every scene: origin at base centre (y = 0 on the table), front toward -Z,
`metadata/summary` for `./wander catalog`. Tabletop props carry no collider.

Run: python3 assets/shared/props/generators/gen_curio.py     (then ./wander check pk-curio)
"""
import math
import os
import random
import sys
from contextlib import contextmanager

sys.path.insert(0, os.path.dirname(__file__))
from meshkit import Mesh, add, sub, mul, cross, dot, norm  # noqa: E402
from tscn import Scene, v3, f  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "assets", "shared", "props", "curio")
MESH = os.path.join(OUT, "mesh")
MATD = os.path.join(OUT, "materials")
RES = "res://assets/shared/props/curio"
for d in (OUT, MESH, MATD):
    os.makedirs(d, exist_ok=True)


# ------------------------------------------------------------------ mesh helpers

def _rot(p, rot):
    """Euler degrees, applied x then y then z (extrinsic)."""
    x, y, z = p
    a = math.radians(rot[0]); c, s = math.cos(a), math.sin(a); y, z = y * c - z * s, y * s + z * c
    a = math.radians(rot[1]); c, s = math.cos(a), math.sin(a); x, z = x * c + z * s, -x * s + z * c
    a = math.radians(rot[2]); c, s = math.cos(a), math.sin(a); x, y = x * c - y * s, x * s + y * c
    return (x, y, z)


class M(Mesh):
    """Mesh + a transform stack (with M.at(pos, rot): ...) and a few more primitives."""

    def __init__(self, order):
        super().__init__(order)
        self.xf = []  # list of (pos, rot); applied innermost first

    @contextmanager
    def at(self, pos=(0, 0, 0), rot=(0, 0, 0)):
        self.xf.append((pos, rot))
        try:
            yield
        finally:
            self.xf.pop()

    def _w(self, p):
        for pos, rot in reversed(self.xf):
            p = add(_rot(p, rot), pos)
        return p

    def _patch(self, mat, P, U, tris, smooth=True):
        if self.xf:
            P = [self._w(p) for p in P]
        super()._patch(mat, P, U, tris, smooth)

    # -- primitives
    def sphere(self, mat, c, r, seg=12, rings=8):
        prof = [(r * math.sin(math.pi * i / rings), c[1] - r * math.cos(math.pi * i / rings)) for i in range(rings + 1)]
        self.lathe(mat, prof, sides=seg, center=(c[0], 0, c[2]), cap_top=False)

    def torus(self, mat, R, r, major=24, minor=6, center=(0, 0, 0)):
        """Ring about the y axis: major radius R, tube radius r."""
        rows = []
        for j in range(minor + 1):
            a = 2 * math.pi * (j % minor) / minor
            rr, yy = R + r * math.cos(a), r * math.sin(a)
            rows.append([(center[0] + rr * math.cos(2 * math.pi * k / major), center[1] + yy,
                          center[2] + rr * math.sin(2 * math.pi * k / major)) for k in range(major)])
        self.grid(mat, rows, close_u=True, flip=False)

    def band(self, mat, R, w, t, sides=36, y=0.0, center=(0, 0, 0)):
        """Flat rectangular-section ring about y: mid radius R, radial width w, thickness t (vertical)."""
        ro, ri, y0, y1 = R + w / 2, R - w / 2, y - t / 2, y + t / 2
        c = center
        self.lathe(mat, [(ro, y0), (ro, y1)], sides, center=c, cap_top=False)      # outer: up -> outward
        self.lathe(mat, [(ri, y1), (ri, y0)], sides, center=c, cap_top=False)      # inner: down -> inward
        self.lathe(mat, [(ro, y1), (ri, y1)], sides, center=c, cap_top=False)      # top: r decreasing -> up
        self.lathe(mat, [(ri, y0), (ro, y0)], sides, center=c, cap_top=False)      # bottom

    def sq(self, mat, c, ex, ey, hw, hh):
        """Rectangle centred c, half extents hw along unit ex and hh along unit ey; faces cross(ex, ey)."""
        a = sub(sub(c, mul(ex, hw)), mul(ey, hh))
        b = sub(add(c, mul(ex, hw)), mul(ey, hh))
        cc = add(add(c, mul(ex, hw)), mul(ey, hh))
        d = add(sub(c, mul(ex, hw)), mul(ey, hh))
        self.quad(mat, (a, b, cc, d))

    def rod(self, mat, a, b, r, sides=6):
        self.tube(mat, [a, b], r, sides=sides, caps=True)

    def loft(self, mat, rows, sides=28, cap_top=True):
        """rows: [(y, hx, zlo, zhi, rad)] bottom->top; each a rounded rectangle (superellipse corners)."""
        rings = []
        for y, hx, zlo, zhi, rad in rows:
            cz, hz = (zlo + zhi) / 2, (zhi - zlo) / 2
            pts = []
            for k in range(sides):
                a = 2 * math.pi * k / sides
                ca, sa = math.cos(a), math.sin(a)
                n = 4.0  # superellipse exponent from corner radius ratio
                n = 2.0 + 6.0 * (1 - min(1.0, rad / max(1e-6, min(hx, hz))))
                px = hx * math.copysign(abs(ca) ** (2 / n), ca)
                pz = hz * math.copysign(abs(sa) ** (2 / n), sa)
                pts.append((px, y, cz + pz))
            rings.append(pts)
        self.grid(mat, rings, close_u=True, flip=True)
        if cap_top:
            y, hx, zlo, zhi, rad = rows[-1]
            self.disc(mat, (0, y, (zlo + zhi) / 2), 1.0, (0, 1, 0), sides)  # replaced below by explicit fan
        return rings


def loft_cap(m, mat, ring, up=True):
    """Triangle fan closing a ring of points (flat-shaded), facing +y if up else -y."""
    cx = sum(p[0] for p in ring) / len(ring)
    cy = sum(p[1] for p in ring) / len(ring)
    cz = sum(p[2] for p in ring) / len(ring)
    P = [(cx, cy, cz)] + list(ring)
    n = len(ring)
    T = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    a, b, c = T[0]
    if (dot(cross(sub(P[b], P[a]), sub(P[c], P[a])), (0, 1 if up else -1, 0))) < 0:
        T = [(a, c, b) for a, b, c in T]
    m._patch(mat, P, [(p[0], p[2]) for p in P], T, smooth=False)


def loft(m, mat, rows, sides=28, cap_top=True):
    rings = []
    for y, hx, zlo, zhi, rad in rows:
        cz, hz = (zlo + zhi) / 2, (zhi - zlo) / 2
        n = 2.0 + 6.0 * (1 - min(1.0, rad / max(1e-6, min(hx, hz))))
        pts = []
        for k in range(sides):
            a = 2 * math.pi * k / sides
            ca, sa = math.cos(a), math.sin(a)
            pts.append((hx * math.copysign(abs(ca) ** (2 / n), ca), y, cz + hz * math.copysign(abs(sa) ** (2 / n), sa)))
        rings.append(pts)
    m.grid(mat, rings, close_u=True, flip=True)
    if cap_top:
        loft_cap(m, mat, rings[-1], up=True)
    return rings


def spline(pts, per=8):
    """Catmull-Rom through pts."""
    out = []
    P = [pts[0]] + list(pts) + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(per):
            t = j / per
            t2, t3 = t * t, t * t * t
            out.append(tuple(0.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * t + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * t2 +
                                    (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * t3) for k in range(3)))
    out.append(pts[-1])
    return out


def coil(path, radius, pitch, per_turn=5):
    """Helix wound around a polyline (parallel-transport frame); returns the helix points."""
    # resample at equal arc length
    ds = pitch / per_turn
    pts = [path[0]]
    acc = 0.0
    for a, b in zip(path, path[1:]):
        seg = math.dist(a, b)
        while acc + seg >= ds:
            t = (ds - acc) / seg
            a = tuple(a[k] + (b[k] - a[k]) * t for k in range(3))
            pts.append(a)
            seg = math.dist(a, b)
            acc = 0.0
        acc += seg
    out = []
    ref = (0, 1, 0)
    for i, p in enumerate(pts):
        d = norm(sub(pts[min(i + 1, len(pts) - 1)], pts[max(i - 1, 0)]))
        if abs(dot(d, ref)) > 0.9:
            ref = (1, 0, 0)
        u = norm(cross(d, ref)); v = cross(u, d); ref = v
        a = 2 * math.pi * i / per_turn
        out.append(add(p, add(mul(u, radius * math.cos(a)), mul(v, radius * math.sin(a)))))
    return out


# ------------------------------------------------------------------ materials

def mat(name, body, ext=None):
    ext = ext or {}
    head = f'[gd_resource type="StandardMaterial3D" load_steps={len(ext) + 1} format=3]\n\n'
    head += "".join(f'[ext_resource type="Texture2D" path="{p}" id="{k}"]\n' for k, p in ext.items())
    open(os.path.join(MATD, f"{name}.tres"), "w").write(head + "\n[resource]\n" + body.strip() + "\n")
    return f"{RES}/materials/{name}.tres"


def make_pngs():
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    rng = np.random.default_rng(7)
    # brass roughness variation: low-frequency blotches + fine scratches (grey, mid = base roughness)
    n = 128
    base = rng.normal(0.5, 0.04, (n, n))
    blot = np.kron(rng.normal(0, 0.1, (8, 8)), np.ones((16, 16)))
    for _ in range(3):
        base += 0.0
    arr = np.clip(base + blot, 0, 1)
    Image.fromarray((arr * 255).astype("uint8"), "L").save(os.path.join(MATD, "brass_rough.png"))

    # dial face: cream card, 270 deg scale 0..10 with ticks, odd sub-scale and a red 'danger' arc
    S = 1024
    im = Image.new("RGB", (S, S), (216, 204, 168))
    px = np.array(im).astype("float")
    px += rng.normal(0, 3, px.shape)   # paper grain
    yy, xx = np.mgrid[0:S, 0:S]
    rr = np.hypot(xx - S / 2, yy - S / 2) / (S / 2)
    px *= (1 - 0.18 * np.clip(rr - 0.75, 0, 1) / 0.25)[..., None]  # age toward the rim
    im = Image.fromarray(np.clip(px, 0, 255).astype("uint8"))
    d = ImageDraw.Draw(im)
    ink = (38, 30, 24)
    red = (140, 36, 26)
    cx = cy = S / 2
    try:
        font = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif-Bold.ttf", 54)
        small = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif.ttf", 30)
        tiny = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif.ttf", 22)
    except OSError:
        font = small = tiny = ImageFont.load_default()
    # angles: 0 at the bottom-left (-135 deg from up) sweeping clockwise 270 deg
    def pt(r, deg):
        a = math.radians(deg)
        return (cx + r * math.sin(a), cy - r * math.cos(a))
    a0, sweep = -135.0, 270.0
    d.ellipse([cx - 468, cy - 468, cx + 468, cy + 468], outline=ink, width=4)
    d.ellipse([cx - 455, cy - 455, cx + 455, cy + 455], outline=ink, width=2)
    # red arc over the last two units
    d.arc([cx - 430, cy - 430, cx + 430, cy + 430], a0 + sweep * 0.8 - 90, a0 + sweep - 90, fill=red, width=16)
    for i in range(0, 101):
        a = a0 + sweep * i / 100
        if i % 10 == 0:
            d.line([pt(330, a), pt(412, a)], fill=ink, width=7)
            lab = str(i // 10)
            tw = d.textlength(lab, font=font)
            x, y = pt(268, a)
            d.text((x - tw / 2, y - 30), lab, fill=red if i >= 80 else ink, font=font)
        elif i % 5 == 0:
            d.line([pt(350, a), pt(412, a)], fill=ink, width=5)
        else:
            d.line([pt(380, a), pt(412, a)], fill=ink, width=2)
    # inner sub-scale: a half ring of odd-looking marks and a Greek legend
    d.arc([cx - 170, cy - 170, cx + 170, cy + 170], 180, 360, fill=ink, width=3)
    for i in range(0, 13):
        a = -90 + 180 * i / 12
        d.line([pt(150, a), pt(176, a)], fill=ink, width=3)
    for txt, ang, r in (("Φ", -70, 110), ("Δ", 0, 110), ("Ω", 70, 110)):
        x, y = pt(r, ang)
        tw = d.textlength(txt, font=small)
        d.text((x - tw / 2, y - 18), txt, fill=ink, font=small)
    label = "TENSION"
    tw = d.textlength(label, font=small)
    d.text((cx - tw / 2, cy + 190), label, fill=ink, font=small)
    label = "Nº 4 · PHASE II"
    tw = d.textlength(label, font=tiny)
    d.text((cx - tw / 2, cy + 236), label, fill=ink, font=tiny)
    im.save(os.path.join(MATD, "dial_face.png"))

    # phone dial card: cream, small ring of numerals is skipped (hidden under the finger plate) -> plain card + number
    S = 256
    im = Image.new("RGB", (S, S), (222, 214, 188))
    d = ImageDraw.Draw(im)
    d.ellipse([20, 20, S - 20, S - 20], outline=(60, 50, 44), width=3)
    f2 = ImageFont.truetype("/usr/share/fonts/TTF/DejaVuSerif.ttf", 34) if os.path.exists("/usr/share/fonts/TTF/DejaVuSerif.ttf") else ImageFont.load_default()
    for t, y in (("555", 96), ("0142", 136)):
        tw = d.textlength(t, font=f2)
        d.text((S / 2 - tw / 2, y), t, fill=(60, 50, 44), font=f2)
    im.save(os.path.join(MATD, "phone_card.png"))


def materials():
    make_pngs()
    m = {}
    m["brass"] = mat("curio_brass", f"""
albedo_color = Color(0.88, 0.64, 0.28, 1)
metallic = 0.78
metallic_specular = 0.6
roughness = 0.4
roughness_texture = ExtResource("rough")
uv1_scale = Vector3(8, 8, 1)
""", {"rough": f"{RES}/materials/brass_rough.png"})
    m["brass_dull"] = mat("curio_brass_dull", """
albedo_color = Color(0.66, 0.5, 0.2, 1)
metallic = 0.75
roughness = 0.5
""")
    m["sun"] = mat("curio_sun_gold", """
albedo_color = Color(0.9, 0.58, 0.14, 1)
metallic = 0.6
roughness = 0.45
emission_enabled = true
emission = Color(1, 0.42, 0.05, 1)
emission_energy_multiplier = 0.7
""")
    m["wood"] = "res://assets/shared/materials/furniture_walnut.tres"
    m["wood_dark"] = mat("curio_wood_dark", """
albedo_color = Color(0.5, 0.42, 0.37, 1)
albedo_texture = ExtResource("alb")
uv1_scale = Vector3(1.6, 1.6, 1)
roughness = 0.42
texture_filter = 5
""", {"alb": "res://assets/shared/materials/furniture_walnut_diff.jpg"})
    m["glass"] = mat("curio_mirror", """
albedo_color = Color(0.035, 0.04, 0.05, 1)
metallic = 0.9
roughness = 0.07
""")
    m["ink"] = mat("curio_ink", """
albedo_color = Color(0.045, 0.04, 0.035, 1)
roughness = 0.8
""")
    m["bakelite"] = mat("curio_bakelite", """
albedo_color = Color(0.03, 0.03, 0.034, 1)
roughness = 0.3
metallic_specular = 0.7
""")
    m["phone_black"] = mat("phone_plastic_black", """
albedo_color = Color(0.045, 0.045, 0.05, 1)
roughness = 0.24
metallic_specular = 0.8
""")
    m["phone_cream"] = mat("phone_plastic_cream", """
albedo_color = Color(0.72, 0.66, 0.5, 1)
roughness = 0.3
metallic_specular = 0.6
""")
    m["steel"] = mat("curio_steel", """
albedo_color = Color(0.62, 0.63, 0.64, 1)
metallic = 0.85
roughness = 0.35
""")
    m["dial_face"] = mat("curio_dial_face", """
albedo_texture = ExtResource("tex")
roughness = 0.65
texture_filter = 5
""", {"tex": f"{RES}/materials/dial_face.png"})
    m["phone_card"] = mat("phone_dial_card", """
albedo_texture = ExtResource("tex")
roughness = 0.7
texture_filter = 5
""", {"tex": f"{RES}/materials/phone_card.png"})
    m["lamp"] = mat("curio_lamp_amber", """
albedo_color = Color(1, 0.6, 0.18, 1)
roughness = 0.2
emission_enabled = true
emission = Color(1, 0.5, 0.12, 1)
emission_energy_multiplier = 0.55
emission_operator = 1
""")
    m["ivory"] = mat("curio_enamel_ivory", """
albedo_color = Color(0.78, 0.72, 0.58, 1)
roughness = 0.35
""")
    m["blue"] = mat("curio_enamel_blue", """
albedo_color = Color(0.16, 0.3, 0.46, 1)
roughness = 0.32
""")
    m["red"] = mat("curio_enamel_red", """
albedo_color = Color(0.5, 0.16, 0.12, 1)
roughness = 0.35
""")
    m["lantern_glass"] = mat("lantern_glass_clear", """
transparency = 1
cull_mode = 2
albedo_color = Color(0.75, 0.82, 0.8, 0.12)
metallic_specular = 0.8
roughness = 0.04
""")
    m["lantern_glass_lit"] = mat("lantern_glass_lit", """
transparency = 1
cull_mode = 2
albedo_color = Color(1, 0.72, 0.38, 0.3)
roughness = 0.05
emission_enabled = true
emission = Color(1, 0.5, 0.14, 1)
emission_energy_multiplier = 1.1
""")
    m["flame"] = mat("curio_flame", """
shading_mode = 0
albedo_color = Color(1, 0.78, 0.4, 1)
emission_enabled = true
emission = Color(1, 0.65, 0.25, 1)
emission_energy_multiplier = 6.0
""")
    # soft round halo for the lit lantern (additive billboard)
    m["halo"] = f"{RES}/materials/lantern_halo.tres"
    open(os.path.join(MATD, "lantern_halo.tres"), "w").write("""[gd_resource type="StandardMaterial3D" load_steps=3 format=3]

[sub_resource type="Gradient" id="g"]
offsets = PackedFloat32Array(0, 0.35, 1)
colors = PackedColorArray(1, 0.62, 0.28, 0.9, 1, 0.5, 0.2, 0.28, 1, 0.4, 0.15, 0)

[sub_resource type="GradientTexture2D" id="gt"]
gradient = SubResource("g")
width = 64
height = 64
fill = 1
fill_from = Vector2(0.5, 0.5)
fill_to = Vector2(1, 0.5)

[resource]
transparency = 1
blend_mode = 1
shading_mode = 0
cull_mode = 2
disable_fog = true
billboard_mode = 1
no_depth_test = false
albedo_texture = SubResource("gt")
""")
    return m


# ------------------------------------------------------------------ scene helpers

def mesh_scene(name, summary, mesh, M_, slot_map, extra=None):
    """Write OBJ + scene. slot_map: mesh slot name -> material key in M_ (surface order from the OBJ)."""
    p = os.path.join(MESH, f"{name}.obj")
    used = mesh.write(p)
    print(f"  {name}.obj {mesh.tris()} tris, surfaces {used}")
    s = Scene()
    mid = s.ext_res("ArrayMesh", f"{RES}/mesh/{name}.obj", "mesh")
    ids = {}
    for k in used:
        key = slot_map.get(k, k)
        ids[k] = s.ext_res("Material", M_[key], f"m_{k}")
    s.node(name.title().replace("_", ""), "Node3D", None, metadata__summary=f'"{summary}"')
    props = {"mesh": mid}
    for i, k in enumerate(used):
        props[f"surface_material_override/{i}"] = ids[k]
    s.node("Mesh", "MeshInstance3D", ".", **props)
    if extra:
        extra(s)
    open(os.path.join(OUT, f"{name}.tscn"), "w").write(s.text())
    return mesh.tris()


# ------------------------------------------------------------------ 1. orrery

def orrery(M_):
    m = M(["wood", "brass", "brass_dull", "ivory", "blue", "red", "ink", "sun"])
    # turned base
    m.lathe("wood", [(0.0, 0.0), (0.205, 0.0), (0.208, 0.006), (0.2, 0.012), (0.2, 0.02), (0.192, 0.026), (0.19, 0.032),
                     (0.17, 0.036), (0.1, 0.04), (0.07, 0.046), (0.062, 0.056), (0.066, 0.064), (0.058, 0.07), (0.054, 0.078)],
            sides=40, cap_top=False)
    # brass gear drum with a rim
    m.lathe("brass", [(0.054, 0.078), (0.06, 0.08), (0.06, 0.098), (0.054, 0.1), (0.04, 0.102), (0.036, 0.106), (0.016, 0.108)], sides=32,
            cap_bottom=False)
    # crank: short rod out of the drum with a wooden knob
    m.rod("brass", (0.06, 0.088, 0.0), (0.105, 0.088, 0.0), 0.004, 8)
    m.sphere("wood", (0.113, 0.088, 0.0), 0.011, 10, 6)
    # graduated ring flat on the base, with tick marks
    m.band("brass", 0.152, 0.03, 0.004, sides=64, y=0.041)
    n_t = 72
    for i in range(n_t):
        a = 2 * math.pi * i / n_t
        L = 0.011 if i % 6 == 0 else 0.006
        w = 0.0012
        c = (0.152 * math.cos(a) + 0.0, 0.0432, 0.152 * math.sin(a))
        ex = (math.cos(a), 0, math.sin(a)); ey = (0, 0, 0)
        # radial tick: rectangle along radial direction, normal +y
        er = (math.cos(a), 0, math.sin(a)); et = (-math.sin(a), 0, math.cos(a))
        cc = (er[0] * (0.152 + 0.011 - L / 2 + 0.002), 0.0432, er[2] * (0.152 + 0.011 - L / 2 + 0.002))
        m.sq("ink", cc, et, er, w, L / 2)  # normal = cross(et, er) -> up
    # central column with collars
    m.lathe("brass", [(0.014, 0.106), (0.011, 0.116), (0.011, 0.38)], sides=16, cap_top=False)
    for y in (0.125, 0.2, 0.275, 0.35):
        m.lathe("brass", [(0.011, y - 0.006), (0.019, y - 0.004), (0.019, y + 0.004), (0.011, y + 0.006)], sides=16, cap_top=False)
    # sun and finial
    m.sphere("sun", (0, 0.41, 0), 0.042, 20, 12)
    for k in range(10):  # a few short rays so the sun reads as a sun at distance
        a = 2 * math.pi * k / 10
        m.rod("sun", (0.04 * math.cos(a), 0.41, 0.04 * math.sin(a)), (0.06 * math.cos(a), 0.41, 0.06 * math.sin(a)), 0.0034, 4)
    m.lathe("brass", [(0.011, 0.37), (0.009, 0.372), (0.004, 0.45)], sides=8, cap_top=True)
    # planet arms: (height, arm length, angle deg, planet radius, mat, extras)
    arms = [
        (0.125, 0.085, 20, 0.015, "ivory", None),
        (0.2, 0.125, 105, 0.022, "blue", "moon"),
        (0.275, 0.165, 205, 0.019, "red", None),
        (0.35, 0.2, 290, 0.026, "ivory", "ring"),
        (0.205 + 0.0, 0.205, 345, 0.016, "blue", None),
    ]
    for h, L, ang, pr, pm, ex in arms:
        a = math.radians(ang)
        d = (math.cos(a), 0, math.sin(a))
        y1 = h + 0.0
        # arm: slight upward bend toward its planet, pivots on the column collar
        path = [(d[0] * 0.015, y1, d[2] * 0.015), (d[0] * L * 0.5, y1 + 0.004, d[2] * L * 0.5),
                (d[0] * (L - pr * 0.5), y1 + 0.012, d[2] * (L - pr * 0.5))]
        m.tube("brass", spline(path, 4), 0.0028, 5, caps=False)
        pc = (d[0] * L, y1 + 0.012, d[2] * L)
        m.sphere(pm, pc, pr, 14, 9)
        if ex == "moon":
            m.rod("brass", pc, (pc[0] + 0.0, pc[1] + 0.024, pc[2]), 0.0014, 4)
            m.sphere("ivory", (pc[0] + 0.012, pc[1] + 0.03, pc[2] + 0.0), 0.006, 8, 5)
        if ex == "ring":
            with m.at(pc, (0, 0, 24)):
                m.band("brass_dull", pr * 1.65, pr * 0.7, 0.0018, sides=28)
    # a thin brass orbit hoop for the outermost arm to make the machine read
    m.band("brass", 0.205, 0.003, 0.003, sides=64, y=0.217)
    return mesh_scene("orrery", "Tabletop brass orrery on a turned walnut base: sun, five planets (one ringed, one with a moon), graduated ring. 0.43 x 0.43 x 0.45 m, generated, no collider",
                      m, M_, {"wood": "wood"})


# ------------------------------------------------------------------ 2. armillary sphere

def armillary(M_):
    m = M(["wood", "brass", "brass_dull", "ivory", "ink"])
    # turned stand: foot, ogee stem, brass cup
    m.lathe("wood", [(0.0, 0.0), (0.115, 0.0), (0.118, 0.006), (0.112, 0.014), (0.09, 0.02), (0.05, 0.03), (0.032, 0.045), (0.026, 0.06),
                     (0.03, 0.07), (0.022, 0.08), (0.02, 0.11)], sides=40, cap_top=False)
    m.lathe("brass", [(0.02, 0.108), (0.03, 0.112), (0.03, 0.128), (0.02, 0.132), (0.0, 0.133)], sides=24, cap_top=False)
    cy = 0.31   # sphere centre
    R = 0.17   # meridian ring radius (bottom touches the cup at 0.14)
    # horizon ring (wood) with struts down to the stem
    m.band("wood", 0.19, 0.022, 0.012, sides=48, y=cy)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        m.rod("brass", (0.022 * math.cos(a), 0.125, 0.022 * math.sin(a)), (0.185 * math.cos(a), cy - 0.006, 0.185 * math.sin(a)), 0.0035, 5)
    # meridian ring (XY plane), wide band with a tick scale
    with m.at((0, cy, 0), (90, 0, 0)):
        m.band("brass", R, 0.016, 0.004, sides=64)
    n_t = 90
    for i in range(n_t):
        a = 2 * math.pi * i / n_t
        L = 0.007 if i % 5 == 0 else 0.004
        er = (math.cos(a), math.sin(a), 0); et = (-math.sin(a), math.cos(a), 0)
        rc = R + 0.0045 - L / 2 + 0.0
        m.sq("ink", (rc * er[0], cy + rc * er[1], -0.0023), et, er, 0.0007, L / 2)   # normal -z
    # polar frame: tilted 38 degrees about z (north pole leans right and up)
    tilt = -38.0
    with m.at((0, cy, 0), (0, 0, tilt)):
        # axis rod through to the meridian ring
        m.rod("brass", (0, -R - 0.012, 0), (0, R + 0.012, 0), 0.0035, 6)
        for sgn in (-1, 1):
            m.sphere("brass", (0, sgn * (R + 0.016), 0), 0.006, 8, 5)
        # equator (horizontal in this frame), ecliptic tilted 23.4 about x, colures vertical
        m.band("brass", R * 0.94, 0.014, 0.003, sides=56)
        with m.at((0, 0, 0), (23.4, 0, 0)):
            m.band("brass", R * 0.9, 0.012, 0.003, sides=56)
            # little ecliptic studs
            for k in range(12):
                a = 2 * math.pi * k / 12
                m.sphere("brass_dull", (R * 0.9 * math.cos(a), 0, R * 0.9 * math.sin(a)), 0.0042, 6, 4)
        for az in (0, 90):
            with m.at((0, 0, 0), (90, az + 25, 0)):
                m.band("brass", R * (0.97 if az == 0 else 0.925), 0.008, 0.003, sides=56)
        m.sphere("ivory", (0, 0, 0), 0.026, 16, 10)           # the little earth
        for k in range(3):                                      # tiny globe markings are enough as bands
            pass
        with m.at((0, 0, 0), (0, 0, 0)):
            m.band("ink", 0.0262, 0.0022, 0.0022, sides=20)
    # finial ball at the top of the meridian ring
    m.sphere("brass", (0, cy + R + 0.01, 0), 0.007, 8, 5)
    # fix up: the placeholder tick quads above are replaced by proper ones on the ring face
    return m


def armillary_scene(M_):
    m = armillary(M_)
    return mesh_scene("armillary_sphere", "Tabletop armillary sphere on a turned walnut stand: brass meridian, equator, ecliptic (23 deg), two colures, polar axis, tiny earth. 0.4 x 0.4 x 0.5 m, generated, no collider",
                      m, M_, {"wood": "wood"})


# ------------------------------------------------------------------ 3. sextant

def sextant(M_):
    m = M(["brass", "wood", "glass", "ink", "steel"])  # steel: tangent screw
    y0 = 0.045          # underside of the frame plate (raised on feet + handle)
    t = 0.004
    yp = y0 + t / 2
    apex = (0.0, 0.0, 0.14)
    Ro = 0.26
    half = math.radians(30)

    def P(r, ang, y=yp):
        # angle 0 = straight toward -z
        return (apex[0] + r * math.sin(ang), y, apex[2] - r * math.cos(ang))

    def flat_bar(mat, a, b, w, y=yp, th=t):
        d = sub(b, a); L = math.hypot(d[0], d[2])
        ex = (d[0] / L, 0, d[2] / L)
        mid = ((a[0] + b[0]) / 2, y, (a[2] + b[2]) / 2)
        with m.at(mid, (0, math.degrees(math.atan2(-ex[2], ex[0])), 0)):
            m.box(mat, (-L / 2, -th / 2, -w / 2), (L / 2, th / 2, w / 2))

    # arc limb: sector band (annular wedge) drawn as a flat strip of quads
    def arc_strip(mat, r0, r1, a0, a1, n, y, th, grad=False):
        a_ = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        top = [[P(r0, x, y + th / 2), P(r1, x, y + th / 2)] for x in a_]
        bot = [[P(r0, x, y - th / 2), P(r1, x, y - th / 2)] for x in a_]
        # top (+y), bottom, outer wall, inner wall
        for rows, flip in ((top, False), (bot, True)):
            m.grid(mat, [[p for p in r] for r in rows], smooth=False, flip=flip)
        m.grid(mat, [[P(r1, x, y - th / 2), P(r1, x, y + th / 2)] for x in a_], smooth=False)
        m.grid(mat, [[P(r0, x, y + th / 2), P(r0, x, y - th / 2)] for x in a_], smooth=False)

    arc_strip("brass", Ro - 0.032, Ro, -half, half, 24, yp, t)
    arc_strip("brass", Ro - 0.095, Ro - 0.087, -half, half, 24, yp, t)   # inner brace arc
    arc_strip("brass", Ro - 0.17, Ro - 0.162, -half * 0.99, half * 0.99, 20, yp, t)
    # radial bars
    for ang in (-half, half):
        flat_bar("brass", P(0.0, 0), P(Ro, ang), 0.012)
    flat_bar("brass", P(0.02, 0), P(Ro - 0.032, 0), 0.008)               # centre brace
    # apex plate
    with m.at((apex[0], yp, apex[2])):
        m.lathe("brass", [(0.032, -t / 2), (0.032, t / 2)], sides=20, cap_top=False)
        m.lathe("brass", [(0.032, t / 2), (0.0, t / 2)], sides=20, cap_top=False)
    # degree ticks on the limb (every 2 deg), longer every 10
    for i in range(-30, 31, 2):
        a = math.radians(i)
        L = 0.012 if i % 10 == 0 else 0.007
        rr = Ro - 0.032 + 0.002 + L / 2
        er = (math.sin(a), 0, -math.cos(a)); et = (math.cos(a), 0, math.sin(a))
        m.sq("ink", (apex[0] + rr * er[0], yp + t / 2 + 0.0004, apex[2] + rr * er[2]), et, er, 0.0007, L / 2)
    # index arm: from pivot out past the limb, with vernier block and tangent screw
    ia = math.radians(-8)
    m_tip = P(Ro + 0.02, ia, yp + t)
    flat_bar("brass", P(0.0, ia, yp + t), m_tip, 0.009, y=yp + t, th=t)
    with m.at(P(Ro - 0.016, ia, yp + 0.0035)):
        with m.at((0, 0, 0), (0, math.degrees(-ia), 0)):
            m.box("brass", (-0.011, 0.0, -0.01), (0.011, 0.006, 0.01))
    m.rod("steel", P(Ro + 0.0, ia, yp + 0.01), P(Ro + 0.026, ia + 0.0, yp + 0.01), 0.0025, 5)
    # index mirror on the pivot: dark glass plate standing on the arm, facing along the arm
    with m.at(P(0.02, ia, yp + t + 0.012), (0, math.degrees(-ia), 0)):
        m.box("brass", (-0.014, -0.012, -0.013), (0.014, -0.004, 0.013))          # frame foot
        m.box("glass", (-0.012, -0.004, -0.0125), (-0.008, 0.026, 0.0125))        # mirror plate (vertical)
    # horizon mirror on the left bar near the arc end
    la = -half
    with m.at(P(Ro * 0.7, la * 0.98, yp + t * 0.5 + 0.0), (0, math.degrees(-la), 0)):
        m.box("brass", (-0.012, 0.0, -0.011), (0.012, 0.008, 0.011))
        m.box("glass", (-0.0035, 0.008, -0.0125), (0.0035, 0.034, 0.0125))
    # telescope: tube on a post at the right bar, parallel to the bar
    ra = half
    base = P(Ro * 0.3, ra * 0.55, yp)
    post_top = (base[0], yp + 0.026, base[2])
    m.rod("brass", base, post_top, 0.005, 6)
    # tube axis = parallel to the right bar, pointing outward
    dirv = (math.sin(ra), 0, -math.cos(ra))
    t0 = (post_top[0] - dirv[0] * 0.07 + 0, post_top[1] + 0.012, post_top[2] - dirv[2] * 0.07)
    t1 = (post_top[0] + dirv[0] * 0.07, post_top[1] + 0.012, post_top[2] + dirv[2] * 0.07)
    m.tube("ink", [t0, add(t0, mul(dirv, 0.01)), add(t0, mul(dirv, 0.014)), add(t0, mul(dirv, 0.14))], [0.007, 0.007, 0.0105, 0.0105], 14, caps=True)
    # brass collar and objective cup
    with m.at(add(t0, mul(dirv, 0.14)), (0, math.degrees(math.atan2(-dirv[2], dirv[0])) , 90)):
        pass
    for off, rr in ((0.05, 0.0122), (0.138, 0.0125)):
        c0 = add(t0, mul(dirv, off))
        m.tube("brass", [sub(c0, mul(dirv, 0.005)), add(c0, mul(dirv, 0.005))], rr, 14, caps=True)
    # handle: turned wood grip under the apex; feet under the arc ends
    with m.at((apex[0], 0, apex[2] - 0.045)):
        m.lathe("wood", [(0.0, 0.0), (0.015, 0.0), (0.017, 0.006), (0.014, 0.02), (0.017, 0.035), (0.02, y0 + 0.0)], sides=14, cap_top=False)
    for ang in (-half, half):
        p = P(Ro - 0.03, ang * 0.9, 0)
        m.lathe("brass", [(0.0, 0.0), (0.008, 0.0), (0.007, 0.02), (0.006, y0)], sides=8, center=(p[0], 0, p[2]), cap_top=False)
    return mesh_scene("sextant", "Brass sextant lying on its feet: 60 deg arc frame, index arm, mirrors, telescope, wood grip. 0.26 x 0.3 x 0.08 m, generated, no collider",
                      m, M_, {})


# ------------------------------------------------------------------ 4. dial box

def dial_box(M_):
    m = M(["wood", "brass", "dial_face", "glass", "ink", "bakelite", "lamp", "steel"])
    W, D, H = 0.4, 0.3, 0.35
    hx, hz = W / 2, D / 2
    b = 0.006   # chamfer

    def bevel_box(mat, lo, hi, b):
        x0, y0, z0 = lo; x1, y1, z1 = hi
        # six inset faces + 12 edge strips + 8 corner tris, flat shaded
        xs = (x0, x0 + b, x1 - b, x1); ys = (y0, y0 + b, y1 - b, y1); zs = (z0, z0 + b, z1 - b, z1)
        faces = []
        # core faces
        m.sq(mat, ((x0 + x1) / 2, (y0 + y1) / 2, z0), (-1, 0, 0), (0, 1, 0), (x1 - x0) / 2 - b, (y1 - y0) / 2 - b)    # front (-z)
        m.sq(mat, ((x0 + x1) / 2, (y0 + y1) / 2, z1), (1, 0, 0), (0, 1, 0), (x1 - x0) / 2 - b, (y1 - y0) / 2 - b)     # back
        m.sq(mat, (x0, (y0 + y1) / 2, (z0 + z1) / 2), (0, 0, 1), (0, 1, 0), (z1 - z0) / 2 - b, (y1 - y0) / 2 - b)     # left -x
        m.sq(mat, (x1, (y0 + y1) / 2, (z0 + z1) / 2), (0, 0, -1), (0, 1, 0), (z1 - z0) / 2 - b, (y1 - y0) / 2 - b)    # right
        m.sq(mat, ((x0 + x1) / 2, y1, (z0 + z1) / 2), (1, 0, 0), (0, 0, -1), (x1 - x0) / 2 - b, (z1 - z0) / 2 - b)    # top
        m.sq(mat, ((x0 + x1) / 2, y0, (z0 + z1) / 2), (1, 0, 0), (0, 0, 1), (x1 - x0) / 2 - b, (z1 - z0) / 2 - b)     # bottom

    # body: lower box and a slightly proud lid with a visible seam
    def poly_quad(mat, a, b_, c, d):
        m.quad(mat, (a, b_, c, d))

    # build the chamfered carcass as one hull of rows (loft of rounded rects with tiny radius) is overkill:
    # a plain box plus four chamfer strips on the vertical edges and the top edges reads fine.
    m.box("wood", (-hx, 0.0, -hz), (hx, H, hz))
    # lid seam: darker thin groove band
    m.box("ink", (-hx - 0.0005, 0.285, -hz - 0.0005), (hx + 0.0005, 0.2875, hz + 0.0005))
    # bevel look: proud top moulding and base plinth in wood (slightly bigger)
    m.box("wood", (-hx - 0.008, 0.0, -hz - 0.008), (hx + 0.008, 0.022, hz + 0.008))
    m.box("wood", (-hx - 0.006, H - 0.016, -hz - 0.006), (hx + 0.006, H, hz + 0.006))
    m.box("ink", (-hx - 0.008, 0.022, -hz - 0.008), (hx + 0.008, 0.0235, hz + 0.008))
    zf = -hz - 0.0   # front plane
    # simpler corner plates: for each vertical corner, an L of two strips (front/back face and side face)
    for sx in (-1, 1):
        for sz in (-1, 1):
            x = sx * hx; z = sz * hz
            for (ylo, yhi) in ((0.03, 0.095), (H - 0.095, H - 0.022)):
                # strip along the front/back face, 0.045 wide
                xs0, xs1 = sorted((x, x - sx * 0.045))
                zs0, zs1 = (z, z + sz * 0.0016) if sz > 0 else (z + sz * 0.0016, z)
                m.box("brass", (xs0, ylo, zs0), (xs1, yhi, zs1))
                # strip along the side face
                zz0, zz1 = sorted((z, z - sz * 0.045))
                xx0, xx1 = (x, x + sx * 0.0016) if sx > 0 else (x + sx * 0.0016, x)
                m.box("brass", (xx0, ylo, zz0), (xx1, yhi, zz1))
                # rivets
                for q in (0.012, 0.03):
                    for yy in (ylo + 0.008, yhi - 0.008):
                        m.sphere("brass", (x - sx * q, yy, z + sz * 0.0016), 0.0028, 6, 4)
    # top carry handle: brass strap arch with end brackets
    arch = [(-0.07 + 0.14 * t_ / 12, H + 0.045 * math.sin(math.pi * t_ / 12) ** 0.7, 0.0) for t_ in range(13)]
    m.tube("brass", arch, 0.0065, 6, caps=True)
    for sx in (-1, 1):
        m.box("brass", (sx * 0.07 - 0.012, H, -0.016), (sx * 0.07 + 0.012, H + 0.004, 0.016))
    # --- front panel features
    zf = -hz
    cy = 0.205
    # dial: brass rim (lathe about z), cream face, glass-like dark bezel ring
    with m.at((0, cy, zf), (90, 0, 0)):
        # lathe is about +y, rotate so +y -> -z: rotation about x by -90 maps y->-z
        pass
    with m.at((0, cy, zf), (-90, 0, 0)):
        m.lathe("brass", [(0.118, 0.0), (0.118, 0.006), (0.108, 0.012), (0.108, 0.016), (0.1, 0.018)], sides=48, cap_top=False)   # outer rim
        m.lathe("brass", [(0.1, 0.006), (0.1, 0.012)], sides=48, cap_top=False)
    # the face disc (UV 0..1), recessed slightly behind the rim
    fz = zf - 0.0095
    pts = [(0, cy, fz)] + [(0.102 * math.cos(2 * math.pi * k / 48), cy + 0.102 * math.sin(2 * math.pi * k / 48), fz) for k in range(48)]
    U = [(0.5, 0.5)] + [(0.5 - 0.5 * math.cos(2 * math.pi * k / 48), 0.5 + 0.5 * math.sin(2 * math.pi * k / 48)) for k in range(48)]  # Godot flips OBJ v  # seen from -z, +x is on the viewer's left
    T = [(0, 1 + k, 1 + (k + 1) % 48) for k in range(48)]
    a_, b_, c_ = T[0]
    if dot(cross(sub(pts[b_], pts[a_]), sub(pts[c_], pts[a_])), (0, 0, -1)) < 0:
        T = [(a, c, b) for a, b, c in T]
    m.raw("dial_face", pts, T, U, smooth=False)
    # needle: dark tapered blade + brass hub + short counterweight tail, pointing to ~ 0.62 of the scale
    ang = math.radians(-135 + 270 * 0.62)   # clockwise from up
    ex = (math.sin(ang), math.cos(ang), 0)
    with m.at((0, cy, fz - 0.003)):
        # blade as two triangles + thickness via a thin box rotated about z
        with m.at((0, 0, 0), (0, 0, -math.degrees(ang))):
            m.box("ink", (-0.0035, -0.03, -0.0015), (0.0035, 0.0, 0.0015))
            m.raw("ink", [(-0.0035, 0.0, -0.0015), (0.0035, 0.0, -0.0015), (0.0, 0.088, -0.0015)], [(0, 2, 1)] if False else [(0, 1, 2)], None, smooth=False)
            m.raw("ink", [(-0.0035, 0.0, -0.0015), (0.0035, 0.0, -0.0015), (0.0, 0.088, -0.0015)], [(0, 2, 1)], None, smooth=False)
    with m.at((0, cy, fz - 0.004), (-90, 0, 0)):
        m.lathe("brass", [(0.013, 0.0), (0.013, 0.003), (0.008, 0.007), (0.0, 0.008)], sides=16, cap_top=False)
    # two knobs (bakelite with brass cap) and a toggle in the lower row
    for kx in (-0.125, 0.125):
        with m.at((kx, 0.062, zf), (-90, 0, 0)):
            m.lathe("brass", [(0.024, 0.0), (0.024, 0.003)], 24, cap_top=False)
            m.lathe("bakelite", [(0.02, 0.003), (0.022, 0.012), (0.02, 0.026), (0.016, 0.03), (0.0, 0.031)], sides=24, cap_top=False)
            # pointer notch on the knob
        # knob pointer: a small brass dash on the knob face
        k_ang = math.radians(40 if kx < 0 else -30)
        c0 = (kx, 0.062, zf - 0.0312)
    # toggle switch: brass bushing, steel lever angled up-right
    with m.at((0, 0.062, zf), (-90, 0, 0)):
        m.lathe("brass", [(0.016, 0.0), (0.016, 0.004), (0.01, 0.007), (0.006, 0.01), (0.006, 0.016)], sides=16, cap_top=False)
    lever_base = (0, 0.062, zf - 0.016)
    m.rod("steel", lever_base, (0.012, 0.075, zf - 0.044), 0.0025, 6)
    m.sphere("bakelite", (0.012, 0.075, zf - 0.046), 0.0055, 10, 6)
    # amber indicator lamp: brass bezel + emissive dome
    lx, ly = 0.155, 0.298
    with m.at((lx, ly, zf), (-90, 0, 0)):
        m.lathe("brass", [(0.016, 0.0), (0.016, 0.004), (0.012, 0.008), (0.011, 0.012)], sides=20, cap_top=False)
        m.lathe("lamp", [(0.009, 0.004), (0.0095, 0.009), (0.007, 0.0125), (0.003, 0.0145), (0.0, 0.015)], sides=14, cap_top=False)
    # tiny engraved plates: two small brass tags with ink slots (suggest labels under the knobs)
    for kx in (-0.125, 0.125):
        m.box("brass", (kx - 0.02, 0.12 - 0.0, zf - 0.0015), (kx + 0.02, 0.1235 - 0.0, zf))
    # feet
    for sx in (-1, 1):
        for sz in (-1, 1):
            p = (sx * (hx - 0.03), 0, sz * (hz - 0.03))
    return mesh_scene("dial_box", "Strange instrument: dark walnut box with brass corners, cream dial with needle, two knobs, toggle, amber indicator lamp. 0.4 x 0.3 x 0.35 m, generated, no collider",
                      m, M_, {"wood": "wood_dark"})


# ------------------------------------------------------------------ 5. rotary phone

def rotary_phone(M_, variant="black"):
    pl = "phone_black" if variant == "black" else "phone_cream"
    m = M(["body", "dial_card", "steel", "ink", "brass", "cord"])
    # body loft: (y, half-width, z_front, z_back, corner radius); the front face is one 30 degree slope that carries the dial
    rows = [
        (0.0, 0.113, -0.098, 0.098, 0.03),
        (0.012, 0.115, -0.1, 0.1, 0.034),
        (0.02, 0.113, -0.094, 0.098, 0.036),
        (0.036, 0.106, -0.0666, 0.095, 0.04),
        (0.049, 0.098, -0.0443, 0.092, 0.04),
        (0.062, 0.09, -0.022, 0.088, 0.04),
        (0.07, 0.082, 0.0, 0.082, 0.034),
        (0.074, 0.076, 0.008, 0.074, 0.03),
    ]
    loft(m, "body", rows, sides=40, cap_top=True)
    m.box("ink", (-0.108, 0.0, -0.092), (0.108, 0.004, 0.092))      # rubber foot plate
    # cradle: two prongs and the hook plunger
    for sx in (-1, 1):
        m.box("body", (sx * 0.088 - 0.017, 0.07, 0.014), (sx * 0.088 + 0.017, 0.082, 0.07))
    m.lathe("ink", [(0.0045, 0.07), (0.0045, 0.0825)], 10, center=(0, 0, 0.042), cap_top=True)
    # dial on the slope: plane through (z -0.094, y .02) and (z -0.022, y .062), centred at z -0.057
    sl = math.degrees(math.atan2(0.042, 0.072))   # ~30 deg
    dc = (0.0, 0.02 + (0.094 - 0.057) * 0.5833 + 0.002, -0.057)
    with m.at(dc, (-sl, 0, 0)):
        m.lathe("steel", [(0.038, -0.004), (0.038, 0.002), (0.0355, 0.0035)], 40, cap_top=False)     # bezel
        m.lathe("steel", [(0.0345, 0.0), (0.0345, 0.0042)], 40, cap_top=False)                         # finger plate edge
        m.lathe("steel", [(0.0345, 0.0042), (0.0148, 0.0042)], 40, cap_top=False)                      # finger plate top
        m.disc("dial_card", (0, 0.0044, 0), 0.0148, (0, 1, 0), 24)
        for i in range(10):
            a = math.radians(-50 + 29 * i)
            c = (0.0252 * math.sin(a), 0.0046, 0.0252 * math.cos(a))
            m.disc("ink", c, 0.0054, (0, 1, 0), 14)
        sa = math.radians(-75)                                                                         # finger stop
        m.box("steel", (0.0355 * math.sin(sa) - 0.002, 0.0, 0.0355 * math.cos(sa) - 0.004),
              (0.0355 * math.sin(sa) + 0.002, 0.01, 0.0355 * math.cos(sa) + 0.004))
    # handset
    hy = 0.108
    hp = []
    n = 14
    for i in range(n + 1):
        t = i / n
        x = -0.088 + 0.176 * t
        y = hy + 0.007 * math.sin(math.pi * t) - 0.0
        hp.append((x, y, 0.042))
    m.tube("body", hp, [0.0105] * (n + 1), 12, caps=False)
    # ear and mouth pieces: flared cups at each end
    for sx in (-1, 1):
        cxz = (sx * 0.088, 0.042)
        m.lathe("body", [(0.0, 0.0825), (0.0285, 0.0825), (0.0285, 0.0865), (0.0245, 0.0905), (0.019, 0.1005), (0.016, 0.1165), (0.0, 0.1175)],
                sides=24, center=(cxz[0], 0, cxz[1]), cap_top=False)
        # speaker / mouthpiece holes as a dark disc on the underside
        m.disc("ink", (cxz[0], 0.0822, cxz[1]), 0.02, (0, -1, 0), 14)
    # coiled cord: from the earpiece end, down the side of the body, a slack loop on the table, back into the body
    start = (-0.1075, 0.1, 0.042)
    way = [start, (-0.132, 0.085, 0.045), (-0.147, 0.055, 0.05), (-0.144, 0.022, 0.065), (-0.158, 0.006, 0.09),
           (-0.19, 0.004, 0.12), (-0.185, 0.004, 0.17), (-0.145, 0.004, 0.185), (-0.11, 0.006, 0.15), (-0.108, 0.02, 0.105)]
    base_path = spline(way, 10)
    cp = coil(base_path, 0.0042, 0.0072, per_turn=5)
    m.tube("cord", cp, 0.0012, 4, caps=False)
    # strain-relief sleeve where the cord enters the body
    s_mats = {"body": pl, "cord": pl if variant != "cream" else "phone_cream"}
    name = "rotary_phone" if variant == "black" else "rotary_phone_cream"
    mats = dict(M_)
    mats["cord"] = M_["phone_black"] if variant == "black" else M_["phone_cream"]
    mats["body"] = M_[pl]
    return mesh_scene(name, f"1960s-70s rotary desk telephone ({variant} plastic) with handset on the cradle and coiled cord. 0.23 x 0.2 x 0.12 m (cord loop extends to x -0.2, z 0.19), generated, no collider",
                      m, mats, {"dial_card": "phone_card"})


# ------------------------------------------------------------------ 6. lanterns (wrapped Poly Haven model)

def lanterns(M_):
    LIB = "res://assets/library/models/Lantern_01/Lantern_01.gltf"
    for lit in (False, True):
        name = "lantern_lit" if lit else "lantern_unlit"
        s = Scene()
        mdl = s.ext_res("PackedScene", LIB, "model")
        summary = ("Poly Haven Lantern_01 (CC0), lit: warm flame + glow card, one dim unshadowed OmniLight3D (range 2.5, energy 0.5). 0.12 x 0.29 x 0.1 m, no collider"
                   if lit else "Poly Haven Lantern_01 (CC0), unlit, plain model. 0.12 x 0.29 x 0.1 m, no collider")
        s.node("LanternLit" if lit else "LanternUnlit", "Node3D", None, metadata__summary=f'"{summary}"')
        s.node("Model", None, ".", instance=mdl)
        gmat = s.ext_res("Material", M_["lantern_glass_lit" if lit else "lantern_glass"], "glassmat")
        s.node("Lantern_01_glass", None, "Model", material_override=gmat)
        if lit:
            flame = M(["flame"])
            flame.lathe("flame", [(0.0, 0.0), (0.0045, 0.003), (0.006, 0.01), (0.0045, 0.019), (0.0018, 0.027), (0.0, 0.033)], sides=10, cap_top=False)
            s2 = os.path.join(MESH, "lantern_flame.obj")
            flame.write(s2)
            fm = s.ext_res("ArrayMesh", f"{RES}/mesh/lantern_flame.obj", "flame")
            fmat = s.ext_res("Material", M_["flame"], "flamemat")
            hmat = s.ext_res("Material", M_["halo"], "halomat")
            s.sub_res("QuadMesh", "halo_quad", "size = Vector2(0.22, 0.22)")
            s.node("Flame", "MeshInstance3D", ".", position=(0, 0.075, 0), mesh=fm, surface_material_override__0=fmat, cast_shadow=0)
            s.node("Halo", "MeshInstance3D", ".", position=(0, 0.09, 0), mesh='SubResource("halo_quad")', material_override=hmat, cast_shadow=0)
            s.node("Glow", "OmniLight3D", ".", position=(0, 0.1, 0), light_color="Color(1, 0.66, 0.32, 1)", light_energy=0.5,
                   omni_range=2.5, shadow_enabled=False)
        s.nodes.append('[editable path="Model"]\n')
        open(os.path.join(OUT, f"{name}.tscn"), "w").write(s.text())
        print("wrote", name)


# ------------------------------------------------------------------ run

if __name__ == "__main__":
    M_ = materials()
    out = []
    out.append(("orrery", orrery(M_)))
    out.append(("armillary_sphere", armillary_scene(M_)))
    out.append(("sextant", sextant(M_)))
    out.append(("dial_box", dial_box(M_)))
    out.append(("rotary_phone", rotary_phone(M_, "black")))
    out.append(("rotary_phone_cream", rotary_phone(M_, "cream")))
    lanterns(M_)
    print(out)
