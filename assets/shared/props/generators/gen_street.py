"""Street / lot-at-night prefabs for assets/shared/prefabs/outdoor/ (the motel-lot gap, GAPS.md R4).

Generated meshes (meshkit.py, OBJ in prefabs/outdoor/mesh/): cobra-head streetlight, conifers, puddles,
kerb verge, wheel stops. Wrapped Poly Haven models (assets/library/models/...): covered car, Victorian
street lamp, payphone (on a built post), chain-link fence run, fire hydrant.

Run: python3 assets/shared/props/generators/gen_street.py   (then ./wander check showroom-street)
Every scene: origin at base centre on the ground, front toward -Z, `metadata/summary` for `wander catalog`.
"""
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
from tscn import Scene, v3, f  # noqa: E402
from meshkit import Mesh  # noqa: E402

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
OUT = os.path.join(ROOT, "assets", "shared", "prefabs", "outdoor")
MESH = os.path.join(OUT, "mesh")
MATD = os.path.join(OUT, "materials")
RES = "res://assets/shared/prefabs/outdoor"
LIB = "res://assets/library"


def mat(name, body, ext=None):
    """Write a StandardMaterial3D .tres (body = property lines)."""
    ext = ext or {}
    head = f'[gd_resource type="StandardMaterial3D" load_steps={len(ext) + 1} format=3]\n\n'
    head += "".join(f'[ext_resource type="Texture2D" path="{p}" id="{k}"]\n' for k, p in ext.items())
    open(os.path.join(MATD, f"{name}.tres"), "w").write(head + "\n[resource]\nresource_name = \"" + name + "\"\n" + body.strip() + "\n")
    return f"{RES}/materials/{name}.tres"


def materials():
    m = {}
    m["galv"] = mat("street_galv", """
albedo_color = Color(0.46, 0.47, 0.46, 1)
metallic = 0.55
roughness = 0.5
""")
    m["lens"] = mat("street_lens_sodium", """
albedo_color = Color(1, 0.86, 0.66, 1)
roughness = 0.25
emission_enabled = true
emission = Color(1, 0.62, 0.3, 1)
emission_energy_multiplier = 4.0
""")
    m["housing"] = mat("street_housing", """
albedo_color = Color(0.34, 0.35, 0.34, 1)
metallic = 0.3
roughness = 0.45
""")
    m["paint"] = mat("lot_paint_white", """
albedo_color = Color(0.78, 0.77, 0.72, 1)
roughness = 0.55
""")
    m["paint_y"] = mat("lot_paint_yellow", """
albedo_color = Color(0.78, 0.62, 0.18, 1)
roughness = 0.55
""")
    open(os.path.join(MATD, "puddle_water.tres"), "w").write(
        '[gd_resource type="ShaderMaterial" load_steps=2 format=3]\n\n'
        f'[ext_resource type="Shader" path="{RES}/materials/puddle.gdshader" id="sh"]\n\n'
        '[resource]\nresource_name = "puddle_water"\nshader = ExtResource("sh")\n')
    m["puddle"] = f"{RES}/materials/puddle_water.tres"
    m["puddle_rim"] = mat("puddle_rim", """
transparency = 1
albedo_color = Color(0.06, 0.06, 0.06, 0.28)
roughness = 0.3
""")
    m["needles"] = mat("conifer_needles", """
cull_mode = 2
albedo_color = Color(0.06, 0.095, 0.07, 1)
roughness = 0.95
""")
    m["bark"] = mat("conifer_bark", """
albedo_color = Color(0.17, 0.12, 0.09, 1)
roughness = 0.95
""")
    m["steelpost"] = mat("street_post_green", """
albedo_color = Color(0.16, 0.24, 0.2, 1)
metallic = 0.4
roughness = 0.5
""")
    glow = """[gd_resource type="StandardMaterial3D" load_steps=3 format=3]

[sub_resource type="Gradient" id="g"]
offsets = PackedFloat32Array(0, 0.09, 0.2, 0.45, 1)
colors = PackedColorArray(0.55, 0.36, 0.22, 0, 0.55, 0.36, 0.22, 0.8, 0.45, 0.3, 0.22, 0.6, 0.22, 0.17, 0.17, 0.25, 0.1, 0.09, 0.11, 0)

[sub_resource type="GradientTexture2D" id="gt"]
gradient = SubResource("g")
width = 8
height = 128
fill_from = Vector2(0, 1)
fill_to = Vector2(0, 0)

[resource]
resource_name = "sky_glow"
transparency = 1
cull_mode = 2
shading_mode = 0
disable_fog = true
albedo_texture = SubResource("gt")
"""
    open(os.path.join(MATD, "sky_glow.tres"), "w").write(glow)
    m["glow"] = f"{RES}/materials/sky_glow.tres"
    m["concrete"] = f"{LIB}/textures/Concrete046/Concrete046.tres"
    m["grass"] = f"{LIB}/textures/Grass001/Grass001.tres"
    return m


def save_scene(name, s):
    eds = [n for n in s.nodes if n.startswith("[editable")]
    s.nodes = [n for n in s.nodes if not n.startswith("[editable")] + eds
    open(os.path.join(OUT, f"{name}.tscn"), "w").write(s.text())
    print("wrote", name)


def mesh_ext(s, name, mesh, id_="mesh"):
    p = os.path.join(MESH, f"{name}.obj")
    used = mesh.write(p)
    print(f"  {name}.obj {mesh.tris()} tris surfaces {used}")
    return s.ext_res("ArrayMesh", f"{RES}/mesh/{name}.obj", id_), used


def root(s, name, summary, typ="Node3D"):
    s.node(name, typ, None, metadata__summary=f'"{summary}"')


def collider(s, parent, shape_id, size, pos, body="Body"):
    sh = s.sub_res("BoxShape3D", shape_id, f"size = {v3(size)}")
    if body:
        s.node(body, "StaticBody3D", parent)
        parent = body if parent == "." else f"{parent}/{body}"
    s.node(f"Shape_{shape_id}", "CollisionShape3D", parent, position=pos, shape=sh)


def mesh_node(s, M, used, mext, name="Mesh", parent=".", **kw):
    props = dict(kw)
    props["mesh"] = mext
    for i, k in enumerate(used):
        props[f"surface_material_override/{i}"] = M[k]
    s.node(name, "MeshInstance3D", parent, **props)


# ------------------------------------------------------------------ streetlight (cobra head)

def street_light_cobra(mats):
    s = Scene(); M = {}
    for k in ("galv", "housing", "lens", "concrete"):
        M[k] = s.ext_res("Material", mats[k], k)
    m = Mesh(["concrete", "galv", "housing", "lens"])
    H = 7.6
    # concrete footing just above grade
    m.lathe("concrete", [(0.3, -0.05), (0.3, 0.06), (0.26, 0.1)], sides=16)
    m.lathe("galv", [(0.17, 0.1), (0.17, 0.13), (0.12, 0.15), (0.12, 0.42), (0.105, 0.48),
                     (0.07, H - 0.25), (0.062, H)], sides=18)
    # arm: rises out of the pole top and sweeps out toward -Z
    arm = []
    for i in range(17):
        t = i / 16
        p0, p1, p2 = (0, H - 0.45, 0), (0, H + 0.25, -0.15), (0, H + 0.2, -1.95)
        arm.append(tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2)))
    m.tube("galv", arm, [0.055 - 0.012 * i / 16 for i in range(17)], sides=10)
    # cobra head: lofted shell along -Z, flat underside with a lens
    z0, L, yc = -1.82, 0.78, H + 0.17
    rows, inner = [], []
    N = 14
    for i in range(N + 1):
        t = i / N
        w = 0.19 * math.sin(math.pi * (0.12 + 0.88 * t)) ** 0.55 + 0.02
        h = 0.16 * math.sin(math.pi * (0.06 + 0.8 * t)) ** 0.7 + 0.03
        z = z0 - L * t
        ring = []
        for k in range(13):
            a = math.pi * k / 12  # 0..pi over the top
            ring.append((w * math.cos(a), yc + h * math.sin(a) ** 0.8 - 0.06 * t * t, z))
        rows.append(ring)
    m.grid("housing", rows, flip=False)
    # underside plate + lens
    bottom = [[(r[0][0], r[0][1], r[0][2]), (r[-1][0], r[-1][1], r[-1][2])] for r in rows]
    for i in range(N):
        a, b = bottom[i], bottom[i + 1]
        m.quad("housing", (a[1], b[1], b[0], a[0]))
    lens = []
    for i in range(3, N - 1):
        t = i / N
        w = 0.13 * math.sin(math.pi * (t - 3 / N) / (1 - 4 / N)) ** 0.5
        lens.append([(-w, yc - 0.055 - 0.06 * t * t, z0 - L * t), (w, yc - 0.055 - 0.06 * t * t, z0 - L * t)])
    m.grid("lens", [[l[0] for l in lens], [l[1] for l in lens]], flip=True)
    mext, used = mesh_ext(s, "street_light_cobra", m)
    root(s, "StreetLightCobra", "Cobra-head streetlight: galvanised 7.6 m pole, arm reaching 2.2 m toward -Z, "
         "warm sodium SpotLight3D (shadowed, range 18 m); cylinder collider")
    mesh_node(s, M, used, mext)
    s.node("Light", "SpotLight3D", ".", position=(0, H + 0.04, -2.25), rotation_degrees=(-90, 0, 0),
           light_color="Color(1, 0.7, 0.42, 1)", light_energy=9.0, light_volumetric_fog_energy=1.5,
           shadow_enabled=True, shadow_blur=1.5, spot_range=18.0, spot_attenuation=0.9, spot_angle=62.0,
           spot_angle_attenuation=0.7)
    cyl = s.sub_res("CylinderShape3D", "pole", "radius = 0.17\nheight = 3.0")
    s.node("Body", "StaticBody3D", ".")
    s.node("Shape", "CollisionShape3D", "Body", position=(0, 1.5, 0), shape=cyl)
    save_scene("street_light_cobra", s)


# ------------------------------------------------------------------ conifers + lot edge

def conifer(seed, H, R):
    rnd = random.Random(seed)
    m = Mesh(["bark", "needles"])
    m.lathe("bark", [(0.16 * R / 2.2, -0.1), (0.13 * R / 2.2, 1.2), (0.05, H * 0.85)], sides=7, cap_top=False)
    tiers = rnd.randint(13, 16)
    y_lo = 0.35 + rnd.random() * 0.25
    for ti in range(tiers):
        t = ti / (tiers - 1)
        y = y_lo + (H - 0.6 - y_lo) * t ** 0.92
        rad = (R * (1 - t) ** 0.85 + 0.25) * (0.85 + 0.3 * rnd.random())
        k = rnd.randint(9, 13)
        top = (rnd.uniform(-0.05, 0.05), y + 0.25 + 0.5 * (1 - t), rnd.uniform(-0.05, 0.05))
        tilt = (rnd.uniform(-0.12, 0.12), rnd.uniform(-0.12, 0.12))
        ph = rnd.random() * math.tau
        ring_mid, ring_out = [], []
        for j in range(2 * k):
            a = ph + math.pi * j / k
            r = rad * (1.0 if j % 2 == 0 else rnd.uniform(0.55, 0.75)) * rnd.uniform(0.85, 1.1)
            droop = 0.45 * r + rnd.uniform(-0.08, 0.08)
            cx, cz = r * math.cos(a), r * math.sin(a)
            lean = tilt[0] * cx + tilt[1] * cz
            ring_mid.append((top[0] + 0.55 * cx, top[1] - 0.18 - 0.35 * droop + 0.55 * lean, top[2] + 0.55 * cz))
            ring_out.append((top[0] + cx, top[1] - 0.2 - droop + lean, top[2] + cz))
        rows = [[top] * (2 * k), ring_mid, ring_out]
        m.grid("needles", rows, close_u=True, flip=True)
    # spire
    m.lathe("needles", [(0.18, H - 0.9), (0.0, H)], sides=6, cap_top=False)
    return m


def conifers(mats):
    sizes = {"a": (11.0, 2.4, 3), "b": (8.5, 2.0, 7), "c": (13.5, 2.8, 11)}
    for v, (H, R, seed) in sizes.items():
        s = Scene(); M = {}
        for k in ("bark", "needles"):
            M[k] = s.ext_res("Material", mats[k], k)
        m = conifer(seed, H, R)
        mext, used = mesh_ext(s, f"tree_conifer_{v}", m)
        root(s, f"TreeConifer{v.upper()}", f"Spruce/fir silhouette tree, {H:g} m tall, {2 * R:.1f} m wide (generated, "
             f"{m.tris()} tris, drooping jagged tiers that read against a night sky); trunk collider")
        mesh_node(s, M, used, mext)
        cyl = s.sub_res("CylinderShape3D", "trunk", "radius = 0.35\nheight = 3.0")
        s.node("Body", "StaticBody3D", ".")
        s.node("Shape", "CollisionShape3D", "Body", position=(0, 1.5, 0), shape=cyl)
        save_scene(f"tree_conifer_{v}", s)


def sky_glow(mats):
    """A big curved card (UV v = height) for the horizon glow; colour comes from the material's gradient."""
    W, Hh, R, N = 210.0, 22.0, 70.0, 40
    arc = W / R
    with open(os.path.join(MESH, "sky_glow.obj"), "w") as fh:
        fh.write("# generated by gen_street.py\no sky_glow\n")
        for i in range(N + 1):
            a = -arc / 2 + arc * i / N
            x, z = R * math.sin(a), -R * math.cos(a) + R
            for y in (-2.0, Hh):
                fh.write(f"v {x:.3f} {y:.3f} {z:.3f}\n")
        for i in range(N + 1):
            for v in (0.0, 1.0):
                fh.write(f"vt {i / N:.4f} {v:.4f}\n")
        for i in range(N):
            a, b = 2 * i + 1, 2 * i + 3
            fh.write(f"f {a}/{a} {b}/{b} {b + 1}/{b + 1}\nf {a}/{a} {b + 1}/{b + 1} {a + 1}/{a + 1}\n")


def lot_edge(mats):
    """A 28 m run of conifers with undergrowth, for the dark edge of a lot or road."""
    s = Scene()
    ids = {v: s.ext_res("PackedScene", f"{RES}/tree_conifer_{v}.tscn", f"t{v}") for v in "abc"}
    shrub = s.ext_res("PackedScene", f"{RES}/veg_shrub_wide.tscn", "shrub")
    root(s, "LotEdgeConifers", "Dark lot/road edge: 9 generated conifers 8-14 m tall in a ragged 28 m row along X "
         "(depth 6 m toward -Z) with shrubs; trunk colliders. Put 15-30 m from the player")
    rnd = random.Random(5)
    x = -14.0
    i = 0
    while x <= 14.0:
        v = "abcab"[i % 5]
        z = -rnd.uniform(0.0, 5.0)
        sc = rnd.uniform(0.85, 1.15)
        s.node(f"Tree{i}", None, ".", instance=ids[v], position=(round(x, 2), 0, round(z, 2)),
               rotation_degrees=(0, rnd.randint(0, 359), 0), scale=(sc, sc, sc))
        x += rnd.uniform(2.6, 4.0)
        i += 1
    for j in range(5):
        s.node(f"Shrub{j}", None, ".", instance=shrub, position=(round(-12 + j * 6 + rnd.uniform(-1, 1), 2), 0, round(1.0 + rnd.uniform(0, 1.5), 2)),
               rotation_degrees=(0, rnd.randint(0, 359), 0))
    save_scene("lot_edge_conifers", s)


def horizon_glow_scene(mats):
    s = Scene()
    gm = s.ext_res("Material", mats["glow"], "glow")
    mesh = s.ext_res("ArrayMesh", f"{RES}/mesh/sky_glow.obj", "mesh")
    root(s, "HorizonGlow", "Night horizon glow: 210 m curved unfogged card, warm light-pollution gradient 0-22 m high, "
         "70 m from origin toward -Z; stand it behind tree lines so they read as silhouettes. No collider")
    s.node("Mesh", "MeshInstance3D", ".", mesh=mesh, surface_material_override__0=gm, cast_shadow=0, position=(0, 0, -70))
    save_scene("horizon_glow", s)


# ------------------------------------------------------------------ ground details

def puddles(mats):
    for v, (rx, rz, seed) in {"a": (1.1, 0.7, 2), "b": (1.9, 1.0, 9), "c": (0.6, 0.45, 4)}.items():
        rnd = random.Random(seed)
        s = Scene(); M = {}
        for k in ("puddle", "puddle_rim"):
            M[k] = s.ext_res("Material", mats[k], k)
        m = Mesh(["puddle_rim", "puddle"])
        N = 40
        harm = [(rnd.uniform(0.05, 0.16), rnd.randint(2, 5), rnd.random() * math.tau) for _ in range(4)]
        def rad(a, s_=1.0):
            return 1 + sum(h * math.sin(n * a + p) for h, n, p in harm)
        inner = [(rx * rad(math.tau * i / N) * math.cos(math.tau * i / N), 0.004, rz * rad(math.tau * i / N) * math.sin(math.tau * i / N)) for i in range(N)]
        outer = [(1.18 * p[0] + 0.05 * math.copysign(1, p[0]), 0.002, 1.18 * p[2] + 0.05 * math.copysign(1, p[2])) for p in inner]
        P = [(0, 0.004, 0)] + inner
        m.raw("puddle", P, [(0, 1 + (i + 1) % N, 1 + i) for i in range(N)], smooth=False)
        m.grid("puddle_rim", [outer, [(p[0], 0.003, p[2]) for p in inner]], close_u=True, smooth=False, flip=True)
        mext, used = mesh_ext(s, f"puddle_{v}", m)
        w, d = 2 * rx * 1.25, 2 * rz * 1.25
        root(s, f"Puddle{v.upper()}", f"Rain puddle, irregular {w:.1f} x {d:.1f} m, 4 mm proud of the ground: glossy dark "
             "water that catches lamp highlights, soft wet rim. No collider")
        mesh_node(s, M, used, mext, cast_shadow=0)
        save_scene(f"puddle_{v}", s)


def wheel_stop(m, cx, cz, length=1.8):
    """Precast concrete parking block: trapezoid section, chamfered ends."""
    prof = [(-0.11, 0.0), (0.11, 0.0), (0.075, 0.115), (-0.075, 0.115)]
    rows = []
    for x, sc in ((-length / 2, 0.82), (-length / 2 + 0.04, 1.0), (length / 2 - 0.04, 1.0), (length / 2, 0.82)):
        rows.append([(cx + x, y * (sc if y > 0 else 1), cz + z * sc) for z, y in prof])
    for j in range(len(rows) - 1):
        a, b = rows[j], rows[j + 1]
        for i in range(4):
            i2 = (i + 1) % 4
            m.quad("concrete", (a[i], b[i], b[i2], a[i2]))
    m.quad("concrete", tuple(rows[0]))
    m.quad("concrete", tuple(reversed(rows[-1])))


def lot_bays(mats):
    for name, n in (("lot_bay", 1), ("lot_bays_4", 4)):
        s = Scene(); M = {}
        for k in ("concrete", "paint"):
            M[k] = s.ext_res("Material", mats[k], k)
        m = Mesh(["concrete", "paint"])
        W, L = 2.7, 5.4
        x0 = -n * W / 2
        for i in range(n + 1):
            x = x0 + i * W
            m.box("paint", (x - 0.05, 0.0, -L / 2), (x + 0.05, 0.004, L / 2))
        for i in range(n):
            wheel_stop(m, x0 + (i + 0.5) * W, L / 2 - 0.55)
        mext, used = mesh_ext(s, name, m)
        root(s, "LotBay" if n == 1 else "LotBays4",
             f"Parking {'bay' if n == 1 else 'row of 4 bays'}: painted lines {W} m apart, {L} m long along Z, concrete wheel "
             f"stop at the +Z (kerb) end; total {n * W:.1f} x {L} m. Low colliders on the stops")
        mesh_node(s, M, used, mext)
        s.node("Body", "StaticBody3D", ".")
        sh = s.sub_res("BoxShape3D", "stop", "size = Vector3(1.8, 0.115, 0.22)")
        for i in range(n):
            s.node(f"Stop{i}", "CollisionShape3D", "Body", position=(x0 + (i + 0.5) * W, 0.0575, L / 2 - 0.55), shape=sh)
        save_scene(name, s)


def road_verge(mats):
    s = Scene(); M = {}
    for k in ("concrete", "grass"):
        M[k] = s.ext_res("Material", mats[k], k)
    m = Mesh(["concrete", "grass"])
    L = 4.0
    # section in (z, y): road side is -Z. gutter apron 0.3 m, kerb face 0.13 m with rounded nose, then verge.
    sec = [(-0.35, 0.0), (-0.02, 0.0), (0.0, 0.01), (0.015, 0.11), (0.03, 0.128), (0.055, 0.135), (0.16, 0.14), (0.18, 0.135)]
    xs = [-L / 2 + L * i / 8 for i in range(9)]
    joints = []
    rows = [[(x, y, z) for z, y in sec] for x in xs]
    m.grid("concrete", [list(r) for r in zip(*rows)], flip=True)
    # end caps
    for x, sgn in ((-L / 2, -1), (L / 2, 1)):
        pts = [(x, y, z) for z, y in sec] + [(x, 0.0, 0.18)]
        c = (x, 0.06, 0.0)
        P = [c] + pts
        T = [(0, i + 1, i + 2) if sgn > 0 else (0, i + 2, i + 1) for i in range(len(pts) - 1)]
        m.raw("concrete", P, T, U=[(p[2], p[1]) for p in P], smooth=False)
    # grass verge from z=0.18 to 2.2, slightly crowned, falling to y=0.02 at the far edge
    vz = [0.18 + 2.02 * j / 8 for j in range(9)]
    vrows = [[(x, 0.135 - 0.11 * ((z - 0.18) / 2.02) ** 2 + 0.02 * math.sin(3 * x + z), z) for x in xs] for z in vz]
    m.grid("grass", vrows, flip=False)
    mext, used = mesh_ext(s, "road_verge", m)
    root(s, "RoadVerge", "Road edge, 4 m run along X: concrete gutter apron (road side, -Z), 13 cm kerb, 2 m grass verge "
         "sloping back to ground; abut runs end to end. Kerb collider")
    mesh_node(s, M, used, mext)
    collider(s, ".", "kerb", (L, 0.135, 2.4), (0, 0.0675, 1.0))
    save_scene("road_verge", s)


# ------------------------------------------------------------------ wrapped Poly Haven models

def gltf(s, mid, id_="model"):
    return s.ext_res("PackedScene", f"{LIB}/models/{mid}/{mid}.gltf", id_)


def covered_car(mats):
    s = Scene()
    mdl = gltf(s, "covered_car")
    root(s, "CarCovered", "Car under a fitted grey dust cover, wheels showing, 4.4 x 1.8 x 1.4 m (Poly Haven covered_car); box collider")
    s.node("Model", None, ".", instance=mdl, position=(-0.05, 0, -0.02))
    collider(s, ".", "car", (1.75, 1.35, 4.35), (0, 0.68, 0))
    save_scene("car_covered", s)


def street_lamp_victorian(mats):
    s = Scene()
    mdl = gltf(s, "street_lamp_01")
    root(s, "StreetLampVictorian", "Victorian cast-iron street lamp, 3.9 m, lantern lit warm (one unshadowed OmniLight3D, range 9 m) "
         "(Poly Haven street_lamp_01); post collider")
    s.node("Model", None, ".", instance=mdl)
    s.node("Light", "OmniLight3D", ".", position=(0, 3.42, 0), light_color="Color(1, 0.76, 0.5, 1)", light_energy=1.6,
           light_volumetric_fog_energy=1.5, omni_range=9.0, omni_attenuation=1.2)
    cyl = s.sub_res("CylinderShape3D", "post", "radius = 0.16\nheight = 3.0")
    s.node("Body", "StaticBody3D", ".")
    s.node("Shape", "CollisionShape3D", "Body", position=(0, 1.5, 0), shape=cyl)
    save_scene("street_lamp_victorian", s)


def payphone(mats):
    s = Scene()
    mdl = gltf(s, "korean_public_payphone_01")
    pm = s.ext_res("Material", mats["steelpost"], "post")
    root(s, "PayphonePost", "Payphone on a steel post under a hood with a lit PHONE header, 0.6 x 0.45 x 2.15 m, handset at 1.3 m "
         "(Poly Haven korean_public_payphone_01 + built post); box collider")
    s.node("Post", "CSGCombiner3D", ".")
    s.node("Pole", "CSGBox3D", "Post", position=(0, 0.6, 0.17), size=(0.1, 1.2, 0.1), material=pm)
    s.node("Back", "CSGBox3D", "Post", position=(0, 1.42, 0.16), size=(0.56, 1.0, 0.03), material=pm)
    s.node("Hood", "CSGBox3D", "Post", position=(0, 1.95, 0.02), size=(0.6, 0.04, 0.34), material=pm)
    s.node("SideL", "CSGBox3D", "Post", position=(-0.285, 1.42, 0.02), size=(0.03, 1.0, 0.3), material=pm)
    s.node("SideR", "CSGBox3D", "Post", position=(0.285, 1.42, 0.02), size=(0.03, 1.0, 0.3), material=pm)
    s.node("Base", "CSGBox3D", "Post", position=(0, 0.02, 0.17), size=(0.24, 0.04, 0.24), material=pm)
    sign = s.sub_res("StandardMaterial3D", "signmat", """albedo_color = Color(0.85, 0.9, 0.95, 1)
emission_enabled = true
emission = Color(0.75, 0.85, 1, 1)
emission_energy_multiplier = 0.3""")
    s.node("Header", "CSGBox3D", "Post", position=(0, 2.06, 0.03), size=(0.6, 0.18, 0.3), material=sign)
    s.node("Label", "Label3D", ".", position=(0, 2.06, -0.125), text='"PHONE"', font_size=64, pixel_size=0.0022,
           modulate="Color(0.08, 0.16, 0.42, 1)", outline_size=0, double_sided=False)
    s.node("Phone", None, ".", instance=mdl, position=(-0.06, 1.02, 0.0), rotation_degrees=(0, 180, 0))  # Poly Haven fronts face +Z
    collider(s, ".", "pp", (0.6, 2.0, 0.42), (0, 1.0, 0.02))
    save_scene("payphone_post", s)


def hydrant(mats):
    s = Scene()
    mdl = gltf(s, "fire_hydrant")
    root(s, "FireHydrant", "Red street fire hydrant, 0.25 x 0.28 x 0.8 m, weathered (Poly Haven fire_hydrant, aged variant); cylinder collider")
    s.node("Model", None, ".", instance=mdl, position=(-0.3, 0, -0.02))
    for n in ("fire_hydrant", "fire_hydrant_cap_01", "fire_hydrant_cap_02", "fire_hydrant_cap_03", "fire_hydrant_chain", "fire_hydrant_chain_aged"):
        s.node(n, None, "Model", visible=False)
    cyl = s.sub_res("CylinderShape3D", "h", "radius = 0.16\nheight = 0.8")
    s.node("Body", "StaticBody3D", ".")
    s.node("Shape", "CollisionShape3D", "Body", position=(0, 0.4, 0), shape=cyl)
    s.nodes.append('[editable path="Model"]\n')
    save_scene("fire_hydrant", s)


FENCE_PARTS = ["modular_chainlink_fence_door_latch", "modular_chainlink_fence_door_gate", "modular_chainlink_fence_corner_outer",
               "modular_chainlink_fence_start_01_corner_01", "modular_chainlink_post_middle", "modular_chainlink_fence_end_01",
               "modular_chainlink_fence_end_02", "modular_chainlink_fence_door_frame", "modular_chainlink_fence_bar_bracket_01",
               "modular_chainlink_fence_post_bracket_02", "modular_chainlink_fence_bar_bracket_02", "modular_chainlink_fence_post_bracket_01",
               "modular_chainlink_fence_double", "modular_chainlink_fence", "modular_chainlink_fence_post_bracket_03",
               "modular_chainlink_fence_bar_bracket_03", "modular_chainlink_fence_post", "modular_chainlink_fence_corner_support",
               "modular_chainlink_fence_corner_inner", "modular_chainlink_fence_start_01_corner_02"]
FENCE_POS = {"modular_chainlink_fence_double": (0, 0, 0), "modular_chainlink_post_middle": (1, 0, -1),
             "modular_chainlink_fence_post": (-1, 0, -1), "modular_chainlink_fence_end_01": (0, 0, -1)}


def fence(mats):
    """6 m chain-link run along X: three 2 m double panels with posts between; origin at the run's centre."""
    s = Scene()
    mdl = gltf(s, "modular_chainlink_fence")
    root(s, "FenceChainlink6m", "Chain-link fence run 6 m along X, 2.4 m tall, galvanised posts every 2 m "
         "(Poly Haven modular_chainlink_fence); abut runs end to end. Thin box collider")
    def piece(name, keep, at):
        ox, oy, oz = FENCE_POS[keep]
        s.node(name, None, ".", instance=mdl, position=(at[0] - ox, at[1] - oy, at[2] - oz))
        for p in FENCE_PARTS:
            if p != keep:
                s.node(p, None, name, visible=False)
        s.nodes.append(f'[editable path="{name}"]\n')
    for i, x in enumerate((-2.0, 0.0, 2.0)):
        piece(f"Panel{i}", "modular_chainlink_fence_double", (x, 0, 0))
    for i, x in enumerate((-3.0, -1.0, 1.0, 3.0)):
        piece(f"Post{i}", "modular_chainlink_post_middle", (x, 0, 0))
    collider(s, ".", "fence", (6.0, 2.4, 0.12), (0, 1.2, 0))
    save_scene("fence_chainlink_6m", s)


def main():
    os.makedirs(MESH, exist_ok=True)
    mats = materials()
    street_light_cobra(mats)
    conifers(mats)
    sky_glow(mats)
    horizon_glow_scene(mats)
    lot_edge(mats)
    puddles(mats)
    lot_bays(mats)
    road_verge(mats)
    covered_car(mats)
    street_lamp_victorian(mats)
    payphone(mats)
    hydrant(mats)
    fence(mats)


if __name__ == "__main__":
    main()
