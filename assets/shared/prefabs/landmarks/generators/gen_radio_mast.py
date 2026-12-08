"""lm_radio_mast: a guyed lattice radio mast on a hilltop, 55 m to the top of the whip.

Triangular lattice (1.2 m face width, tubular legs, girts and zig-zag diagonals every 1.5 m) in seven
alternating aviation-red and white bands, 51 m of lattice plus a 4 m whip; a service platform near the top
with panel antennas and two dishes, a caged-less climbing ladder and a feeder cable; three guy levels
(18, 36, 50 m) to three concrete anchor blocks 32 m out; a concrete pad, an equipment hut (4 x 3 x 2.6 m)
with a cable tray to the mast, and a red obstruction beacon that blinks (blink.gd, emissive only) with a beacon_halo.tscn glow so it reads
from 500 m at night; two lit hut windows and a lit door lamp (emissive nodes, no lights).
Run: python3 -I gen_radio_mast.py
"""
import math

from lmkit import Landmark, LIB, RES, add, sub, mul, norm, cross, dot, dist

NAME = "lm_radio_mast"
MATS = {
    "red": (0.60, 0.12, 0.09),
    "white": (0.80, 0.78, 0.73),
    "steel": (0.42, 0.44, 0.45),
    "dark": (0.07, 0.07, 0.075),
    "wire": (0.33, 0.35, 0.36),
    "concrete": f"{RES}/materials/lm_mast_concrete.tres",
    "hut": LIB("Concrete048"),
    "door": (0.24, 0.31, 0.27),
    "panel": (0.78, 0.78, 0.75),
}
H = 51.0          # lattice height
N = 34            # panels
R = 1.2 / math.sqrt(3)   # circumradius for a 1.2 m face
BASE = 0.3        # leg feet on the pier tops
LEG_A = [90.0, 210.0, 330.0]
GUY_H = [18.0, 36.0, 50.0]
GUY_R = 32.0
# hut window frames (lo, hi): -X wall (x 4.6) and +Z wall (z 1.0); the lit panes sit just outside them
WINDOWS = [((4.56, 1.25, -0.8), (4.62, 1.95, 0.0)), ((7.75, 1.25, 0.98), (8.45, 1.95, 1.04))]


def leg(i, y):
    a = math.radians(LEG_A[i])
    return (R * math.cos(a), y, R * math.sin(a))


def band_mat(y):
    return "red" if int(y / (H / 7.0)) % 2 == 0 else "white"


def dish(m, mat, c, axis, rad, depth, sides):
    """Shallow parabolic dish, concave side along `axis`, centre of the rim at c."""
    axis = norm(axis)
    t = norm(cross(axis, (0, 1, 0)))
    b = cross(axis, t)
    rows = []
    for r_f in (0.0, 0.3, 0.6, 0.85, 1.0):
        row = []
        for k in range(sides):
            ang = 2 * math.pi * k / sides
            d = depth * (1 - r_f * r_f)
            p = add(c, add(mul(axis, -d + 0.0), add(mul(t, rad * r_f * math.cos(ang)), mul(b, rad * r_f * math.sin(ang)))))
            row.append(p)
        rows.append(row)
    m.grid(mat, rows, close_u=True, smooth=True, flip=False)
    rows2 = [rows[-1], [add(p, mul(axis, 0.0)) for p in rows[-1]]]
    # back shell, offset a little so the dish has thickness
    back = [[add(p, mul(axis, -0.03)) for p in row] for row in rows]
    m.grid(mat, back, close_u=True, smooth=True, flip=True)


def obox(m, mat, c, s):
    m.box(mat, (c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2), (c[0] + s[0] / 2, c[1] + s[1] / 2, c[2] + s[2] / 2))


def mast(m, far):
    hs = H / N
    # legs, cut at the band boundaries
    cuts = [BASE] + [k * H / 7.0 for k in range(1, 7)] + [H]
    for i in range(3):
        for a, b in zip(cuts[:-1], cuts[1:]):
            mat = band_mat((a + b) / 2)
            if far:
                m.tube(mat, [leg(i, a), leg(i, b)], 0.10, sides=3, caps=False)
            else:
                m.tube(mat, [leg(i, a), leg(i, b)], 0.06, sides=8, caps=False)
    if far:
        # one thin ring of girts per band edge so the column keeps a solid body
        for k in range(1, 7):
            y = k * H / 7.0
            for i in range(3):
                m.tube(band_mat(y - 0.1), [leg(i, y), leg((i + 1) % 3, y)], 0.07, sides=3, caps=False)
        return
    for p in range(N + 1):
        y = BASE + (H - BASE) * p / N
        mat = band_mat(min(y, H - 0.01))
        for i in range(3):
            m.tube(mat, [leg(i, y), leg((i + 1) % 3, y)], 0.03, sides=5, caps=False)
    hp = (H - BASE) / N
    for p in range(N):
        y0 = BASE + p * hp
        y1 = y0 + hp
        mat = band_mat((y0 + y1) / 2)
        for i in range(3):
            j = (i + 1) % 3
            if p % 2 == 0:
                a, b = leg(i, y0), leg(j, y1)
            else:
                a, b = leg(j, y0), leg(i, y1)
            m.tube(mat, [a, b], 0.03, sides=5, caps=False)
    # gusset-ish node discs every 4th level for a bit of hardware
    for p in range(0, N + 1, 4):
        y = BASE + hp * p
        for i in range(3):
            m.tube("steel", [add(leg(i, y), (0, -0.04, 0)), add(leg(i, y), (0, 0.04, 0))], 0.07, sides=8, caps=True)


def hut_and_base(m, far):
    # pad: x -3..10.2, z -3.4..3.2
    m.box("concrete", (-3.0, -0.6, -3.4), (10.2, 0.12, 3.2))
    if not far:
        # leg piers + base plates
        for i in range(3):
            c = leg(i, 0)
            m.box("concrete", (c[0] - 0.32, 0.0, c[2] - 0.32), (c[0] + 0.32, 0.30, c[2] + 0.32))
            m.box("steel", (c[0] - 0.2, 0.30, c[2] - 0.2), (c[0] + 0.2, 0.34, c[2] + 0.2))
        # earthing bar + cable ladder foot
    hx0, hx1, hz0, hz1 = 4.6, 8.6, -2.0, 1.0
    m.box("hut", (hx0, -0.4, hz0), (hx1, 2.6, hz1))
    # roof slab with overhang, and a drip-edge strip
    m.box("hut", (hx0 - 0.15, 2.6, hz0 - 0.15), (hx1 + 0.15, 2.76, hz1 + 0.15))
    if far:
        return
    for (a, b) in (((hx0 - 0.17, hz0 - 0.17), (hx1 + 0.17, hz0 - 0.13)), ((hx0 - 0.17, hz1 + 0.13), (hx1 + 0.17, hz1 + 0.17)),
                   ((hx0 - 0.17, hz0 - 0.13), (hx0 - 0.13, hz1 + 0.13)), ((hx1 + 0.13, hz0 - 0.13), (hx1 + 0.17, hz1 + 0.13))):
        m.box("steel", (a[0], 2.70, a[1]), (b[0], 2.80, b[1]))
    # roof parapet-less: a vent cowl and a small roof hatch
    m.box("steel", (5.4, 2.76, -0.9), (6.2, 2.86, -0.1))
    m.lathe("steel", [(0.2, 2.76), (0.2, 3.0), (0.3, 3.08)], sides=10, center=(7.6, 0, -0.4))
    # steel door on the -Z face, with frame, handle and a step
    dx = 5.8
    m.box("steel", (dx - 0.55, 0.12, hz0 - 0.03), (dx + 0.55, 2.2, hz0 + 0.02))
    m.box("door", (dx - 0.47, 0.14, hz0 - 0.06), (dx + 0.47, 2.15, hz0 - 0.02))
    m.box("steel", (dx + 0.32, 1.0, hz0 - 0.1), (dx + 0.40, 1.12, hz0 - 0.06))
    for k in range(5):  # louvre slots on the door
        m.box("dark", (dx - 0.3, 1.5 + k * 0.07, hz0 - 0.065), (dx + 0.3, 1.53 + k * 0.07, hz0 - 0.055))
    m.box("concrete", (dx - 0.7, 0.0, hz0 - 0.75), (dx + 0.7, 0.28, hz0 - 0.03))
    # lamp over the door
    m.box("steel", (dx - 0.12, 2.28, hz0 - 0.2), (dx + 0.12, 2.42, hz0))
    # louvre grille on the +X wall, wall-mounted AC unit on the +Z wall
    for k in range(9):
        m.box("steel", (hx1, 1.1 + k * 0.1, -1.4), (hx1 + 0.05, 1.14 + k * 0.1, -0.4))
    m.box("steel", (hx1 - 0.0, 1.0, -1.45), (hx1 + 0.02, 2.1, -1.4))
    m.box("panel", (6.2, 1.2, hz1), (7.6, 2.0, hz1 + 0.35))
    m.box("dark", (6.3, 1.3, hz1 + 0.35), (7.5, 1.9, hz1 + 0.37))
    # two small windows (steel frames; the lit panes are an extra node, see build()): -X wall and +Z wall
    for (a, b) in WINDOWS:
        m.box("steel", a, b)
    # meter box and conduit
    m.box("steel", (4.3, 1.2, -1.5), (4.6, 1.8, -1.0))
    m.tube("steel", [(4.45, 1.8, -1.2), (4.45, 2.6, -1.2), (4.45, 3.1, -1.0)], 0.03, sides=6)
    # cable tray from the hut wall to the mast, on posts; U-section
    ty, tz = 2.35, leg(2, 0)[2] - 0.0
    m.box("steel", (0.55, ty, tz - 0.2), (hx0, ty + 0.03, tz + 0.2))
    m.box("steel", (0.55, ty + 0.03, tz - 0.2), (hx0, ty + 0.17, tz - 0.18))
    m.box("steel", (0.55, ty + 0.03, tz + 0.18), (hx0, ty + 0.17, tz + 0.2))
    for x in (1.8, 3.2):
        m.box("steel", (x - 0.04, 0.12, tz - 0.04), (x + 0.04, ty, tz + 0.04))
    # feeder cables up the leg-2/leg-0 face: a bundle on the ladder side
    m.tube("dark", [(0.72, ty + 0.1, tz - 0.12), (0.72, H - 3.0, tz - 0.12)], 0.04, sides=6)
    m.tube("dark", [(0.72, ty + 0.1, tz + 0.02), (0.72, H - 3.0, tz + 0.02)], 0.035, sides=6)
    # guard fence posts sketch left to the fence prefab


def top(m, far):
    y = H
    # platform ring at H-2.2, with rail
    py = H - 2.4
    if not far:
        for i in range(3):
            j = (i + 1) % 3
            a, b = leg(i, py), leg(j, py)
            # outward grating strips
            o = norm(add(a, b))
            for k in range(3):
                off = 0.18 + 0.15 * k
                m.tube("steel", [add(a, mul(o, off)), add(b, mul(o, off))], 0.018, sides=4, caps=False)
            for t in (0.0, 0.5):
                p = add(mul(a, 1 - t), mul(b, t))
                p = add(p, mul(o, 0.55))
                m.tube("steel", [add(p, (0, 0, 0)), add(p, (0, 1.1, 0))], 0.02, sides=5)
            a2, b2 = add(a, mul(o, 0.55)), add(b, mul(o, 0.55))
            m.tube("steel", [add(a2, (0, 1.1, 0)), add(b2, (0, 1.1, 0))], 0.02, sides=5, caps=False)
            m.tube("steel", [add(a2, (0, 0.55, 0)), add(b2, (0, 0.55, 0))], 0.015, sides=4, caps=False)
            m.tube("steel", [add(a2, (0, 0.0, 0)), add(b2, (0, 0.0, 0))], 0.02, sides=5, caps=False)
        # panel antennas
        for i in range(3):
            a = math.radians(LEG_A[i] + 60)
            c = (math.cos(a) * 1.15, H - 1.0, math.sin(a) * 1.15)
            ca, sa = math.cos(a), math.sin(a)
            # a slim upright box facing outward: build with 4 corner posts via quad
            ax = (ca, 0, sa); tx = (-sa, 0, ca)
            lo = -1.1; hi = 1.1
            corners = lambda yy, dd: add(add(c, (0, yy, 0)), add(mul(ax, dd), (0, 0, 0)))
            for yy in (0,):
                p = [add(add(c, mul(tx, s * 0.14)), (0, yy + t, 0)) for s, t in ((-1, lo), (1, lo), (1, hi), (-1, hi))]
                pf = [add(q, mul(ax, 0.09)) for q in p]
                m.quad("panel", [pf[0], pf[1], pf[2], pf[3]])
                m.quad("panel", [p[1], p[0], p[3], p[2]])
                for (u, v) in ((0, 1), (1, 2), (2, 3), (3, 0)):
                    m.quad("panel", [p[u], pf[u], pf[v], p[v]])
            m.tube("steel", [add(c, (0, -0.8, 0)), add(mul(leg(i, 0), 1.0), (c[1] and 0, H - 1.8, 0))], 0.015, sides=4, caps=False)
        # dishes
        dish(m, "panel", (math.cos(math.radians(155)) * 1.35, H - 9.0, math.sin(math.radians(155)) * 1.35),
             (math.cos(math.radians(155)), 0.0, math.sin(math.radians(155))), 0.6, 0.15, 14)
        dish(m, "panel", (math.cos(math.radians(280)) * 1.35, H - 15.0, math.sin(math.radians(280)) * 1.35),
             (math.cos(math.radians(280)), 0.05, math.sin(math.radians(280))), 0.45, 0.12, 12)
        # dish mounting pipes
        for ang, yy in ((155, H - 9.0), (280, H - 15.0)):
            a = math.radians(ang)
            m.tube("steel", [(math.cos(a) * 0.5, yy, math.sin(a) * 0.5), (math.cos(a) * 1.3, yy, math.sin(a) * 1.3)], 0.03, sides=6)
        # top cap, beacon housing
    m.tube("steel", [(0, y - 0.0, 0.0), (0, y + 0.35, 0.0)], 0.1 if not far else 0.18, sides=8 if not far else 4)
    for i in range(3):
        m.tube("steel", [leg(i, y - 0.1), (0, y + 0.35, 0)], 0.04 if not far else 0.1, sides=5 if not far else 3, caps=False)
    m.tube("steel", [(0, y + 0.35, 0), (0, y + 4.6, 0)], 0.022 if not far else 0.07, sides=5 if not far else 3)
    m.tube("steel", [(0, y + 0.35, 0), (0, y + 0.75, 0)], 0.16 if not far else 0.2, sides=10 if not far else 4)


def guys(m, far):
    if far:
        return
    for i in range(3):
        a = math.radians(LEG_A[i])
        anchor = (GUY_R * math.cos(a), 0.75, GUY_R * math.sin(a))
        for gh in GUY_H:
            start = leg(i, gh)
            n = 8
            L = dist(start, anchor)
            path = []
            for k in range(n + 1):
                t = k / n
                p = add(mul(start, 1 - t), mul(anchor, t))
                p = (p[0], p[1] - L * 0.004 * 4 * t * (1 - t), p[2])
                path.append(p)
            m.tube("wire", path, 0.03, sides=3, caps=False)
            # shackle / turnbuckle near the anchor
            q = add(mul(start, 0.04), mul(anchor, 0.96))
            m.tube("steel", [q, add(q, mul(sub(anchor, start), 0.01))], 0.03, sides=5)
            m.tube("steel", [start, add(start, (0, 0.0, 0))], 0.0001, sides=3, caps=False) if False else None
        # lugs at the leg
        for gh in GUY_H:
            c = leg(i, gh)
            m.tube("steel", [add(c, (0, -0.06, 0)), add(c, (0, 0.06, 0))], 0.09, sides=8)


def anchors(m, far):
    for i in range(3):
        a = math.radians(LEG_A[i])
        c = (GUY_R * math.cos(a), 0, GUY_R * math.sin(a))
        m.box("concrete", (c[0] - 0.9, -2.2, c[2] - 0.9), (c[0] + 0.9, 0.55, c[2] + 0.9))
        if not far:
            m.tube("steel", [(c[0], 0.5, c[2]), (c[0], 0.85, c[2])], 0.04, sides=6)
            m.tube("steel", [(c[0] - 0.12, 0.85, c[2]), (c[0] + 0.12, 0.85, c[2])], 0.03, sides=6)
            # a slim marker post and sleeve (aviation orange warning sleeve not modelled)


def ladder(m, far):
    if far:
        return
    # climbing ladder on the face between legs 1 and 2 (the -Z face), flush outside
    a, b = leg(1, 0), leg(2, 0)
    z = a[2] - 0.1
    xs = (-0.2, 0.2)
    top_y = H - 2.4
    for x in xs:
        m.tube("steel", [(x, 0.3, z), (x, top_y + 1.0, z)], 0.018, sides=5)
    y = 0.6
    while y < top_y + 0.9:
        m.tube("steel", [(xs[0], y, z), (xs[1], y, z)], 0.012, sides=4, caps=False)
        y += 0.3
    # standoffs every 3 m
    y = 1.0
    while y < top_y:
        for x in xs:
            m.tube("steel", [(x, y, z), (x, y, a[2])], 0.012, sides=4, caps=False)
        y += 3.0


def build():
    L = Landmark(NAME, MATS, far_tint={"red": 1.12, "white": 0.95, "steel": 1.0, "concrete": 1.0, "hut": 1.0})
    for far in (False, True):
        m = L.far if far else L.near
        mast(m, far)
        hut_and_base(m, far)
        top(m, far)
        guys(m, far)
        anchors(m, far)
        ladder(m, far)
    L.box_collider((6.6, 1.2, -0.5), (4.0, 3.2, 3.0), name="Hut")
    L.box_collider((3.6, -0.24, -0.1), (13.2, 0.72, 6.6), name="Pad")
    L.cyl_collider((0, 3.0, 0), 0.85, 6.0, name="MastBase")
    L.box_collider((5.8, 0.14, -2.4), (1.4, 0.28, 0.8), name="Step")
    for i in range(3):
        a = math.radians(LEG_A[i])
        L.box_collider((GUY_R * math.cos(a), -0.85, GUY_R * math.sin(a)), (1.8, 2.8, 1.8), name=f"Anchor{i}")
    # beacon: unshaded emissive sphere, blinking (long on, short off: an obstruction light that reads in a
    # still), with a camera-facing halo that keeps it 3-6 px wide from 500 m and pulses with it
    L.sub_extra.append('[sub_resource type="StandardMaterial3D" id="beacon_mat"]\nalbedo_color = Color(0.6, 0.02, 0.02, 1)\n'
                       'shading_mode = 0\nemission_enabled = true\nemission = Color(1, 0.08, 0.04, 1)\n'
                       'emission_energy_multiplier = 0.05\n')
    L.sub_extra.append('[sub_resource type="SphereMesh" id="beacon_mesh"]\nradius = 0.22\nheight = 0.44\nradial_segments = 12\nrings = 6\n')
    L.ext_extra.append('[ext_resource type="Script" path="res://assets/shared/prefabs/outdoor/blink.gd" id="blink"]')
    L.ext_extra.append(f'[ext_resource type="PackedScene" path="{RES}/beacon_halo.tscn" id="halo"]')
    L.add_node(f'[node name="Beacon" type="Node3D" parent="." node_paths=PackedStringArray("lamp")]\n'
               f'position = Vector3(0, {H + 0.97}, 0)\nscript = ExtResource("blink")\nlamp = NodePath("Lamp")\n'
               'period = 3.0\non_time = 2.4\nlamp_energy = 24.0\n')
    L.add_node('[node name="Lamp" type="MeshInstance3D" parent="Beacon"]\nmesh = SubResource("beacon_mesh")\n'
               'material_override = SubResource("beacon_mat")\ncast_shadow = 0\n')
    L.add_node('[node name="Halo" parent="Beacon" instance=ExtResource("halo")]\n')
    # lit hut windows and the bulkhead lamp over the door (emissive only, always drawn)
    L.sub_extra.append('[sub_resource type="StandardMaterial3D" id="lit_mat"]\nalbedo_color = Color(0.2, 0.18, 0.12, 1)\n'
                       'emission_enabled = true\nemission = Color(1.0, 0.86, 0.6, 1)\nemission_energy_multiplier = 1.5\n')
    L.sub_extra.append('[sub_resource type="BoxMesh" id="lit_x"]\nsize = Vector3(0.03, 0.62, 0.72)\n')
    L.sub_extra.append('[sub_resource type="BoxMesh" id="lit_z"]\nsize = Vector3(0.62, 0.62, 0.03)\n')
    L.sub_extra.append('[sub_resource type="BoxMesh" id="lit_lamp"]\nsize = Vector3(0.2, 0.06, 0.12)\n')
    L.add_node('[node name="LitWindowW" type="MeshInstance3D" parent="."]\nposition = Vector3(4.555, 1.6, -0.4)\n'
               'mesh = SubResource("lit_x")\nmaterial_override = SubResource("lit_mat")\ncast_shadow = 0\n')
    L.add_node('[node name="LitWindowN" type="MeshInstance3D" parent="."]\nposition = Vector3(8.1, 1.6, 1.045)\n'
               'mesh = SubResource("lit_z")\nmaterial_override = SubResource("lit_mat")\ncast_shadow = 0\n')
    L.add_node('[node name="DoorLamp" type="MeshInstance3D" parent="."]\nposition = Vector3(5.8, 2.25, -2.1)\n'
               'mesh = SubResource("lit_lamp")\nmaterial_override = SubResource("lit_mat")\ncast_shadow = 0\n')
    L.write(
        summary=("Guyed lattice radio mast, 55 m to the whip tip (51 m of triangular lattice, 1.2 m face, seven red/white "
                 "bands), three guy levels to anchor blocks 32 m out at 120 degrees, concrete pad, 4 x 3 x 2.6 m equipment hut "
                 "with cable tray, climbing ladder, two lit windows; blinking red beacon (blink.gd, emissive only) with a camera-facing "
                 "halo (beacon_halo.tscn) that reads from 500 m; generated; colliders "
                 "on mast base, hut, pad and anchors"),
        pad=(20.0, 12.0),
        root_meta={"radius": 34.0, "height": 55.0, "hut_door": "-Z"})


if __name__ == "__main__":
    build()
