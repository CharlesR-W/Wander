"""lm_wind_turbine: a modern three-blade horizontal-axis wind turbine, the scale giant of the set.

Tubular tower 4.2 m -> 2.6 m across, hub height 80 m; rounded-box nacelle 11 x 3.6 x 3.8 m with a yaw ring, roof
mast and a blinking red aviation lamp (with a beacon_halo.tscn glow); spinner; three tapered, twisted aerofoil blades of 43 m (rotor 90 m
across), rotor plane 5 m in front of the tower axis, shaft tilted 5 deg up, turning at 12 rpm (72 deg/s)
near and far (FarExtraRotor). Concrete foundation 16 m across with a sloped apron, a door with a small steel
stair, a transformer cabinet. Flat off-white colours. Front (rotor, door) is -Z.
Run: python3 gen_wind_turbine.py
"""
import math

from lmkit import Landmark, LIB, RES, obox, add, sub, mul, norm, cross, dot, ff, v3  # noqa: F401

NAME = "lm_wind_turbine"
TILT = 5.0
HUBH = 80.2
HUBZ = -5.0
RPM_DPS = -72.0           # clockwise seen from the front
R_TIP = 45.0
R_ROOT = 1.6
def _conc():
    import pathlib
    root = pathlib.Path(__file__).resolve().parents[5]
    t = (root / "assets/library/textures/Concrete046/Concrete046.tres").read_text()
    t = t.replace("[resource]\n", "[resource]\nalbedo_color = Color(0.55, 0.55, 0.54, 1)\n", 1)
    (root / "assets/shared/prefabs/landmarks/materials/lm_wind_turbine_concrete.tres").write_text(t)
    return f"{RES}/materials/lm_wind_turbine_concrete.tres"


CONC = _conc()
MATS = {
    "tower": (0.80, 0.81, 0.80), "dirt1": (0.66, 0.67, 0.66), "dirt2": (0.72, 0.73, 0.72), "dirt3": (0.77, 0.78, 0.77),
    "blade": (0.84, 0.85, 0.84), "nacelle": (0.82, 0.83, 0.82), "dark": (0.16, 0.17, 0.18),
    "concrete": CONC, "door": (0.5, 0.55, 0.58), "steel": (0.5, 0.52, 0.53),
    "cabinet": (0.46, 0.53, 0.47), "warn": (0.8, 0.62, 0.1),
}


def tower_r(y):
    return 2.1 - 0.8 * y / 78.0


def bar(m, mat, p0, p1, w, h, up=(0, 1, 0)):
    t = norm(sub(p1, p0))
    vh = sub(up, mul(t, dot(up, t)))
    if dot(vh, vh) < 1e-6:
        vh = sub((1, 0, 0), mul(t, t[0]))
    vh = norm(vh)
    vw = cross(t, vh)
    c = [(a, b) for a in (-1, 1) for b in (-1, 1)]
    P = {}
    for end, p in ((0, p0), (1, p1)):
        for i, (a, b) in enumerate(c):
            P[(end, i)] = add(p, add(mul(vw, a * w / 2), mul(vh, b * h / 2)))
    mid = mul(add(p0, p1), 0.5)
    ring = [0, 1, 3, 2]
    faces = [[P[(0, i)] for i in ring], [P[(1, i)] for i in ring]]
    for k in range(4):
        a, b = ring[k], ring[(k + 1) % 4]
        faces.append([P[(0, a)], P[(0, b)], P[(1, b)], P[(1, a)]])
    for q in faces:
        cen = mul(add(add(q[0], q[1]), add(q[2], q[3])), 0.25)
        n = cross(sub(q[1], q[0]), sub(q[3], q[0]))
        if dot(n, sub(cen, mid)) < 0:
            q = [q[0], q[3], q[2], q[1]]
        m.quad(mat, q)


def grid_out(m, mat, rows, close_u=True, smooth=True):
    s = 0.0
    for j in range(len(rows) - 1):
        n = len(rows[j])
        cen = [sum(p[i] for p in rows[j]) / n for i in range(3)]
        a, b, c = rows[j][0], rows[j][1 % n], rows[j + 1][1 % n]
        s += dot(cross(sub(b, a), sub(c, a)), sub(a, cen))
    m.grid(mat, rows, close_u=close_u, smooth=smooth, flip=(s > 0))


def fan(m, mat, row, outward):
    """Close an end row with a triangle fan, facing `outward`."""
    n = len(row)
    c = tuple(sum(p[i] for p in row) / n for i in range(3))
    P = [c] + list(row)
    T = [(0, 1 + k, 1 + (k + 1) % n) for k in range(n)]
    a, b, d = T[0]
    if dot(cross(sub(P[b], P[a]), sub(P[d], P[a])), outward) < 0:
        T = [(x, z, y) for x, y, z in T]
    m.raw(mat, P, T, smooth=False)


def interp(tab, x):
    if x <= tab[0][0]:
        return tab[0][1]
    for (x0, y0), (x1, y1) in zip(tab, tab[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return tab[-1][1]


CHORD = [(1.6, 2.9), (3.5, 3.0), (7, 3.45), (10, 3.2), (15, 2.7), (22, 2.1), (30, 1.55), (38, 1.05), (43, 0.72), (45, 0.3)]
TWIST = [(1.6, 22), (5, 18), (9, 13), (15, 8), (25, 4), (35, 2), (45, 0.5)]
TC = [(1.6, 1.0), (3.5, 0.85), (7, 0.40), (14, 0.25), (25, 0.18), (45, 0.14)]


def naca_t(x, t):
    return 5 * t * (0.2969 * math.sqrt(max(x, 0)) - 0.126 * x - 0.3516 * x * x + 0.2843 * x ** 3 - 0.1036 * x ** 4)


def blade(m, mat, th, far):
    """One blade in the rotor frame: rotor plane XZ, +Y toward the front (shaft axis)."""
    er = (math.cos(th), 0.0, math.sin(th))
    et = (-math.sin(th), 0.0, math.cos(th))
    ey = (0.0, 1.0, 0.0)
    npts = 10 if far else 24                       # points round each section
    radii = ([1.6, 3.5, 8, 16, 26, 36, 43, 45.0] if far else
             [1.6, 2.2, 3.0, 4.2, 6.0, 8.5, 12, 16, 21, 26, 31, 36, 40, 43, 44.6, 45.0])
    rows = []
    for r in radii:
        ch = interp(CHORD, r)
        tw = math.radians(interp(TWIST, r))
        tc = interp(TC, r)
        blend = 1.0 if r <= 3.5 else max(0.0, 1 - (r - 3.5) / 5.0)
        cv = add(mul(et, -math.cos(tw)), mul(ey, -math.sin(tw)))     # leading -> trailing edge
        nv = add(mul(ey, math.cos(tw)), mul(et, -math.sin(tw)))
        row = []
        for i in range(npts):
            phi = 2 * math.pi * i / npts
            c = (1 - math.cos(phi)) / 2
            sgn = 1.0 if i < npts / 2 else -1.0
            yt_air = naca_t(c, tc)
            yt_cir = math.sqrt(max(c * (1 - c), 0.0))
            yt = (1 - blend) * yt_air + blend * yt_cir * 1.0
            s = (c - 0.3) * ch
            p = add(mul(er, r), add(mul(cv, s), mul(nv, sgn * yt * ch)))
            row.append(p)
        rows.append(row)
    grid_out(m, mat, rows, close_u=True)
    fan(m, mat, rows[-1], er)


def rotor(m, far):
    """Spinner + three blades + blade root bearings, in the rotor frame (+Y forward)."""
    sides = 14 if far else 32
    prof = [(1.0, -0.7), (1.62, -0.45), (1.78, 0.0), (1.76, 0.7), (1.56, 1.6), (1.15, 2.5), (0.7, 3.2), (0.32, 3.7), (0.0, 3.95)]
    if far:
        prof = [(1.0, -0.7), (1.78, 0.0), (1.7, 1.0), (1.1, 2.5), (0.0, 3.95)]
    m.lathe("blade", prof, sides=sides, cap_top=False)
    for k in range(3):
        blade(m, "blade", math.radians(120 * k + 90), far)


def build():
    L = Landmark(NAME, MATS, far_tint={"concrete": 1.0})
    rot_n, rot_f = L.new_mesh(), L.new_mesh()
    ax = (0.0, math.sin(math.radians(TILT)), -math.cos(math.radians(TILT)))

    for far in (False, True):
        m = L.far if far else L.near
        sides = 12 if far else 36
        # tower, with the dirty foot as stacked bands (stepped grey -> off white)
        cuts = [(-0.8, "dirt1"), (2.2, "dirt1"), (2.2, "dirt2"), (4.2, "dirt2"), (4.2, "dirt3"), (7.0, "dirt3"), (7.0, "tower")]
        bands = [(-0.8, 2.2, "dirt1"), (2.2, 4.2, "dirt2"), (4.2, 7.0, "dirt3"), (7.0, 78.0, "tower")]
        for y0, y1, key in bands:
            ys = [y0 + (y1 - y0) * i / (1 if (far or y1 - y0 < 10) else 8) for i in range(2 if (far or y1 - y0 < 10) else 9)]
            m.lathe(key, [(tower_r(y), y) for y in ys], sides=sides, cap_top=False)
        # yaw ring + top flange
        m.lathe("dark", [(tower_r(78) + 0.02, 77.2), (tower_r(78) + 0.28, 77.4), (tower_r(78) + 0.28, 78.3), (tower_r(78) - 0.1, 78.5)],
                sides=sides, cap_top=False)
        if not far:
            for y in (26.0, 52.0):
                r = tower_r(y)
                m.lathe("tower", [(r, y - 0.2), (r + 0.06, y - 0.12), (r + 0.06, y + 0.12), (r, y + 0.2)], sides=sides, cap_top=False, smooth=False)
        # nacelle: rounded box, 11 long (z -4 .. 7), 3.6 wide, 3.8 high, centre y 80.2
        nz = 12 if far else 22
        ns = 12 if far else 28
        rows = []
        for k in range(nz + 1):
            t = -1.0 + 2.0 * k / nz
            s = max(1 - abs(t) ** 5, 0.0) ** (1 / 5)
            s = max(s, 0.002)
            z = 1.5 + 5.5 * t
            row = []
            for i in range(ns):
                a = 2 * math.pi * i / ns
                ca, sa = math.cos(a), math.sin(a)
                x = 1.8 * s * math.copysign(abs(ca) ** 0.4, ca)
                y = 80.2 + 1.9 * s * math.copysign(abs(sa) ** 0.4, sa)
                row.append((x, y, z))
            rows.append(row)
        grid_out(m, "nacelle", rows)
        # nose collar between nacelle and spinner
        # roof: mast with anemometer + vane, hatch, lamp socket
        if not far:
            bar(m, "dark", (0.0, 82.0, 5.3), (0.0, 83.9, 5.3), 0.09, 0.09)
            bar(m, "dark", (-0.45, 83.9, 5.3), (0.45, 83.9, 5.3), 0.07, 0.07)
            for sx in (-0.45, 0.45):
                m.lathe("dark", [(0.0, 83.95), (0.12, 84.0), (0.12, 84.14), (0.0, 84.14)], sides=8, center=(sx, 0, 5.3), cap_top=False)
            bar(m, "dark", (0.0, 83.2, 5.1), (0.0, 83.2, 6.1), 0.03, 0.4)
            bar(m, "nacelle", (-0.7, 82.0, 1.0), (0.7, 82.12, 3.0), 1.4, 0.2)
            bar(m, "steel", (-0.18, 82.0, 5.6), (-0.18, 82.0, 6.8), 0.05, 0.05)
            # cooling fins along the rear flanks
            for sx in (-1.0, 1.0):
                for i in range(6):
                    z = 3.6 + i * 0.5
                    bar(m, "dark", (sx * 1.7, 79.6, z), (sx * 1.7, 80.7, z), 0.05, 0.28, up=(sx, 0, 0))
        # blinking lamp pedestal
        bar(m, "dark", (0, 82.0, 5.85), (0, 82.2, 5.85), 0.5, 0.5)

    # ---- foundation, door, stair, transformer (ground detail, near only except the foundation)
    for far in (False, True):
        m = L.far if far else L.near
        sides = 16 if far else 48
        m.lathe("concrete", [(9.4, -1.0), (9.4, -0.12), (8.7, 0.0), (8.0, 0.3), (7.9, 0.32), (2.6, 0.33)], sides=sides, cap_top=True)
        if far:
            continue
        # bolt flange ring at the tower foot
        m.lathe("steel", [(2.3, 0.3), (2.42, 0.34), (2.42, 0.62), (2.3, 0.7)], sides=sides, cap_top=False, smooth=False)
        # door, on the -Z face: frame, leaf, handle, hinge; threshold at y = 1.45
        zf = -(tower_r(2.4) + 0.03)
        m.box("steel", (-0.62, 1.4, zf - 0.1), (0.62, 3.58, zf + 0.15))
        m.box("door", (-0.5, 1.5, zf - 0.17), (0.5, 3.5, zf - 0.04))
        m.box("dark", (0.3, 2.45, zf - 0.21), (0.4, 2.65, zf - 0.17))
        for y in (1.8, 3.2):
            m.box("steel", (-0.52, y, zf - 0.2), (-0.4, y + 0.14, zf - 0.17))
        for k in range(3):                        # louvre slots
            m.box("dark", (-0.3, 3.0 + k * 0.1, zf - 0.19), (0.3, 3.03 + k * 0.1, zf - 0.17))
        # landing 1.5 m wide at y=1.4, stairs running +X, rail posts
        lz = zf - 0.62
        m.box("steel", (-1.0, 1.3, lz - 0.62), (1.0, 1.4, lz + 0.62))
        for sx in (-1.0, 1.0):
            bar(m, "warn", (sx, 1.4, lz - 0.6), (sx, 2.45, lz - 0.6), 0.05, 0.05)
        bar(m, "warn", (-1.0, 2.4, lz - 0.6), (1.0, 2.4, lz - 0.6), 0.05, 0.05)
        bar(m, "warn", (-1.0, 2.4, lz - 0.6), (-1.0, 2.4, lz + 0.6), 0.05, 0.05)
        bar(m, "warn", (-1.0, 1.95, lz - 0.6), (1.0, 1.95, lz - 0.6), 0.04, 0.04)
        nst = 7
        for i in range(nst):
            x = 1.0 + 0.28 * (i + 0.5)
            y = 1.4 - 0.15 * (i + 1) + 0.0
            m.box("steel", (x - 0.14, y - 0.06, lz - 0.5), (x + 0.14, y, lz + 0.5))
        for sz in (-0.5, 0.5):                    # stringers
            bar(m, "steel", (1.0, 1.4, lz + sz), (1.0 + 0.28 * nst, 0.3, lz + sz), 0.05, 0.28, up=(0, 1, 0))
        # transformer cabinet on its own pad
        cx, cz = 4.6, -5.0
        m.box("concrete", (cx - 1.1, -0.4, cz - 0.8), (cx + 1.1, 0.12, cz + 0.8))
        m.box("cabinet", (cx - 0.9, 0.12, cz - 0.6), (cx + 0.9, 2.0, cz + 0.6))
        m.box("cabinet", (cx - 0.95, 2.0, cz - 0.65), (cx + 0.95, 2.1, cz + 0.65))
        m.box("dark", (cx - 0.01, 0.2, cz - 0.62), (cx + 0.01, 1.9, cz - 0.6))
        for sx in (-0.45, 0.45):
            m.box("steel", (cx + sx - 0.08, 1.0, cz - 0.66), (cx + sx - 0.02, 1.15, cz - 0.6))
        m.box("warn", (cx - 0.25, 1.45, cz - 0.62), (cx + 0.25, 1.85, cz - 0.6))
        for i in range(5):
            m.box("dark", (cx - 0.7, 0.3 + i * 0.07, cz - 0.62), (cx - 0.2, 0.33 + i * 0.07, cz - 0.6))
        # cable duct from the cabinet to the tower base
        bar(m, "dark", (cx - 0.9, 0.15, cz), (2.4, 0.4, -2.0), 0.14, 0.1)

    # ---- rotor (own mesh, own spin node)
    rotor(rot_n, False)
    rotor(rot_f, True)
    hub_xyz = (0.0, HUBH, HUBZ)
    hub_rot = f"rotation_degrees = Vector3({-(90 - TILT)}, 0, 0)\n"
    L.ext_extra.append('[ext_resource type="Script" path="res://assets/shared/modules/source/out_tower_beam.gd" id="spin"]')
    L.ext_extra.append('[ext_resource type="Script" path="res://assets/shared/prefabs/outdoor/blink.gd" id="blink"]')
    L.add_node(f'[node name="Hub" type="Node3D" parent="Near"]\nposition = {v3(hub_xyz)}\n{hub_rot}')
    L.add_node(f'[node name="Spin" type="Node3D" parent="Near/Hub"]\nscript = ExtResource("spin")\ndegrees_per_second = {RPM_DPS}\n')
    L.add_part(rot_n, "rotor", parent="Near/Hub/Spin", node="Rotor")
    L.add_node(f'[node name="FarExtraRotor" type="Node3D" parent="."]\nposition = {v3(hub_xyz)}\n{hub_rot}')
    L.add_node(f'[node name="Spin" type="Node3D" parent="FarExtraRotor"]\nscript = ExtResource("spin")\ndegrees_per_second = {RPM_DPS}\n')
    L.add_part(rot_f, "rotor_far", parent="FarExtraRotor/Spin", node="Rotor", far=True)

    # ---- finder: red aviation lamp on the nacelle roof, blinking, emissive only
    L.sub_extra.append('[sub_resource type="SphereMesh" id="lampm"]\nradius = 0.3\nheight = 0.42\nradial_segments = 12\nrings = 6\n')
    L.sub_extra.append('[sub_resource type="StandardMaterial3D" id="lampmat"]\nalbedo_color = Color(0.6, 0.02, 0.02, 1)\n'
                       'shading_mode = 0\nemission_enabled = true\nemission = Color(1, 0.06, 0.04, 1)\n'
                       'emission_energy_multiplier = 8.0\n')
    # node_paths makes `lamp` resolve (without it blink.gd got null and the lamp burned steadily); the halo
    # (beacon_halo.tscn) keeps the lamp a few pixels wide from 500 m+ and pulses with it
    L.ext_extra.append(f'[ext_resource type="PackedScene" path="{RES}/beacon_halo.tscn" id="halo"]')
    L.add_node('[node name="Beacon" type="Node3D" parent="." node_paths=PackedStringArray("lamp")]\nposition = Vector3(0, 82.5, 5.85)\n'
               'script = ExtResource("blink")\nlamp = NodePath("Lamp")\nperiod = 1.5\non_time = 0.7\nlamp_energy = 14.0\n')
    L.add_node('[node name="Lamp" type="MeshInstance3D" parent="Beacon"]\ncast_shadow = 0\n'
               'mesh = SubResource("lampm")\nmaterial_override = SubResource("lampmat")\n')
    L.add_node('[node name="Halo" parent="Beacon" instance=ExtResource("halo")]\n')

    # ---- colliders
    L.cyl_collider((0, 14.5, 0), 2.05, 30.0, name="TowerLow")
    L.cyl_collider((0, 54.0, 0), 1.7, 50.0, name="TowerHigh")
    L.cyl_collider((0, -0.35, 0), 8.0, 1.3, name="Foundation")
    # sloping apron so the 0.3 m lip can be walked up: a convex frustum
    pts = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        pts.append((9.6 * math.cos(a), -0.6, 9.6 * math.sin(a)))
        pts.append((7.9 * math.cos(a), 0.3, 7.9 * math.sin(a)))
    L.sub_extra.append('[sub_resource type="ConvexPolygonShape3D" id="apron"]\npoints = PackedVector3Array('
                       + ", ".join(f"{p[0]:.3f}, {p[1]:.3f}, {p[2]:.3f}" for p in pts) + ')\n')
    L.add_node('[node name="Apron" type="CollisionShape3D" parent="Body"]\nshape = SubResource("apron")\n')
    L.box_collider((0, 1.35, -2.73), (2.0, 0.1, 1.24), name="Landing")
    L.box_collider((1.98, 0.87, -2.73), (2.22, 0.08, 1.0), roll=-math.degrees(math.atan2(1.05, 1.96)), name="StairRamp")
    L.box_collider((4.6, 1.05, -5.0), (1.9, 1.9, 1.3), name="Transformer")
    L.write(
        summary=("Modern 3-blade wind turbine, 90 m rotor on an 80 m hub height (tower 4.2 m to 2.6 m across, white-grey "
                 "tapered tube, rounded-box nacelle 11 x 3.6 x 3.8 m with a blinking red aviation lamp, three twisted "
                 "aerofoil blades of 43 m turning at 12 rpm, rotor 5 m in front of the tower, shaft tilted 5 deg up; "
                 "foundation 19 m with sloped apron, door with steel stair, transformer cabinet); flat colours, "
                 "Concrete046 (CC0); cylinder colliders"),
        pad=(30.0, 30.0), near_end=150.0,
        root_meta={"radius": 45.0, "front": "-Z", "rotor_rpm": 12.0})


if __name__ == "__main__":
    build()
