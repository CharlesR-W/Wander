"""lm_windmill: an English tower mill (Norfolk / Lincolnshire skyline).

Tarred black brick tower, 7.5 m across the base tapering to 5 m at the curb (14 m), on a stone plinth; a
white weatherboarded boat cap (4 m) with a finial; a fantail at the back; four lattice sails (22 m tip to tip)
on a windshaft tilted 10 degrees up, the sail plane ~1.5 m in front of the tower face. The sails turn at
30 deg/s (out_tower_beam.gd), near and far (FarExtraSails, same speed and start). Front (door, sails) is -Z.
Single finder: one lit window (always-drawn emissive quad). Run: python3 -I gen_windmill.py
"""
import math

from lmkit import Landmark, LIB, RES, obox, add, sub, mul, norm, cross, dot, ff, v3  # noqa: F401

NAME = "lm_windmill"
MATDIR = __import__("pathlib").Path(__file__).resolve().parent.parent / "materials"
TILT = 10.0            # windshaft tilt, degrees up
HUB = (0.0, 16.4, -4.7)
SAIL_R = 11.0
SPEED = 30.0


def local_copy(src_id, out, color, extra=""):
    """Copy a library .tres into landmarks/materials with an albedo tint."""
    txt = (__import__("pathlib").Path(__file__).resolve().parents[5] / "assets/library/textures" / src_id / f"{src_id}.tres").read_text()
    txt = txt.replace("[resource]\n", f"[resource]\nalbedo_color = Color({color[0]}, {color[1]}, {color[2]}, 1)\n{extra}", 1)
    (MATDIR / out).write_text(txt)
    return f"{RES}/materials/{out}"


def tower_r(y):
    return 3.75 - 1.25 * y / 14.0


def bar(m, mat, p0, p1, w, h, up=(0, 1, 0)):
    """A box from p0 to p1; cross-section w (wide axis) x h (along `up`, projected)."""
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
    # sides in ring order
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
    """m.grid with the winding chosen so normals point away from each row's centroid."""
    s = 0.0
    for j in range(len(rows) - 1):
        n = len(rows[j])
        cen = [sum(p[i] for p in rows[j]) / n for i in range(3)]
        a, b, c = rows[j][0], rows[j][1 % n], rows[j + 1][1 % n]
        s += dot(cross(sub(b, a), sub(c, a)), sub(a, cen))
    m.grid(mat, rows, close_u=close_u, smooth=smooth, flip=(s > 0))


def build():
    brick = local_copy("brick_wall_001", "lm_windmill_brick.tres", (0.2, 0.18, 0.17))
    board = local_copy("WoodSiding009", "lm_windmill_board.tres", (0.86, 0.86, 0.82))
    stone = local_copy("old_stone_wall", "lm_windmill_stone.tres", (0.5, 0.48, 0.45))
    plank = local_copy("Wood090A", "lm_windmill_plank.tres", (0.2, 0.17, 0.14))
    MATS = {
        "brick": brick, "stone": stone, "board": board, "plank": plank,
        "trim": (0.6, 0.58, 0.53), "iron": (0.07, 0.07, 0.08), "pane": (0.025, 0.03, 0.04),
        "sail": (0.62, 0.6, 0.54), "stock": (0.16, 0.11, 0.08),
    }
    L = Landmark(NAME, MATS, far_tint={"brick": 1.0, "board": 1.0})
    sails_n, sails_f = L.new_mesh(), L.new_mesh()

    # ---------------------------------------------------------------- tower + plinth
    for far in (False, True):
        m = L.far if far else L.near
        sides = 14 if far else 36
        prof = [(tower_r(y) + (0.03 if y < 0.6 else 0.0), y) for y in (-0.5, 0.55)]
        # tower: gently curved taper (entasis) via a few rows
        rows = [-0.5, 0.55, 3.0, 6.0, 9.0, 12.0, 13.9]
        prof = [(tower_r(y) - 0.04 * math.sin(math.pi * y / 14.0), y) for y in rows]
        m.lathe("brick", prof, sides=sides, cap_top=False)
        # plinth: stone ring with a chamfered top
        m.lathe("stone", [(4.15, -0.5), (4.15, 0.45), (3.95, 0.57), (3.7, 0.58)], sides=sides, cap_top=False)
        # curb: timber ring the cap sits on
        m.lathe("iron", [(2.62, 13.85), (2.72, 13.9), (2.72, 14.25), (2.5, 14.3)], sides=sides, cap_top=False)
        # brick string course just below the curb and mid tower (near only)
        if not far:
            for y in (4.8, 9.3):
                r = tower_r(y)
                m.lathe("stone", [(r - 0.05, y - 0.1), (r + 0.1, y - 0.08), (r + 0.12, y + 0.1), (r - 0.05, y + 0.12)],
                        sides=sides, cap_top=False, smooth=False)

    # ---------------------------------------------------------------- steps + door
    for far in (False, True):
        m = L.far if far else L.near
        m.box("stone", (-1.0, -0.5, -5.1), (1.0, 0.2, -4.4))
        m.box("stone", (-0.9, -0.5, -4.45), (0.9, 0.38, -3.9))
        if far:
            continue
        zf = -(tower_r(1.2) + 0.02)
        # frame, planks, ledges, strap hinges, stone lintel
        m.box("trim", (-0.66, 0.55, zf - 0.12), (-0.52, 2.35, zf + 0.25))
        m.box("trim", (0.52, 0.55, zf - 0.12), (0.66, 2.35, zf + 0.25))
        m.box("trim", (-0.66, 2.22, zf - 0.12), (0.66, 2.36, zf + 0.25))
        m.box("stone", (-0.95, 2.36, zf - 0.2), (0.95, 2.6, zf + 0.3))
        m.box("plank", (-0.52, 0.55, zf - 0.04), (0.52, 2.22, zf + 0.2))
        for x in [-0.34, -0.17, 0.0, 0.17, 0.34]:   # plank grooves
            m.box("iron", (x - 0.006, 0.56, zf - 0.052), (x + 0.006, 2.21, zf - 0.04))
        for y in (0.95, 1.8):
            m.box("iron", (-0.5, y, zf - 0.075), (0.5, y + 0.1, zf - 0.04))
        m.box("iron", (0.3, 1.35, zf - 0.09), (0.38, 1.5, zf - 0.04))     # latch
        m.box("stone", (-0.75, 0.55, zf - 0.2), (0.75, 0.62, zf + 0.2))   # threshold

    # ---------------------------------------------------------------- windows (surround boxes, dark pane)
    windows = [(4.4, 0, 0.62, 1.05), (7.0, 38, 0.56, 0.95), (7.0, -38, 0.56, 0.95), (9.6, 0, 0.56, 0.95),
               (11.9, 30, 0.5, 0.8), (11.9, -30, 0.5, 0.8), (5.6, 130, 0.56, 0.95), (8.6, 170, 0.56, 0.95)]
    LIT = (9.6, 0)
    lit_pos = None
    for (y, a, w, h) in windows:
        r = tower_r(y)
        rad = math.radians(a)
        c = (r * math.sin(rad), y, -r * math.cos(rad))
        islit = (y, a) == LIT
        for far in (False, True):
            if far and not (islit or a == 0):
                continue
            m = L.far if far else L.near
            yaw = -a
            def o(mat, off, size):
                # offset in the window's local frame (x across, y up, z outward = -Z local before yaw)
                p = (off[0], off[1], -off[2])
                yawr = math.radians(yaw)
                px = p[0] * math.cos(yawr) + p[2] * math.sin(yawr)
                pz = -p[0] * math.sin(yawr) + p[2] * math.cos(yawr)
                obox(m, mat, (c[0] + px, c[1] + p[1], c[2] + pz), size, yaw=yaw)
            d = 0.3
            if not islit:
                o("pane", (0, 0, 0.0), (w, h, 0.12))
            # surround: depth d outward, 0.11 thick frame in the trim colour; stone sill
            o("trim", (-(w / 2 + 0.05), 0, d / 2 - 0.02), (0.11, h + 0.22, d))
            o("trim", ((w / 2 + 0.05), 0, d / 2 - 0.02), (0.11, h + 0.22, d))
            o("trim", (0, h / 2 + 0.05, d / 2 - 0.02), (w + 0.22, 0.11, d))
            o("stone", (0, -(h / 2 + 0.07), d / 2 + 0.03), (w + 0.4, 0.13, d + 0.12))
            if not far:
                if not islit:
                    o("trim", (0, 0, 0.12), (w, 0.05, 0.05))     # transom
                    o("trim", (0, 0, 0.12), (0.05, h, 0.05))     # mullion
                else:
                    o("trim", (0, 0, 0.0), (w, h, 0.1))
        if islit:
            lit_pos = (c[0], c[1], c[2] - 0.0, tower_r(y))
    # ---------------------------------------------------------------- cap (boat shape), finial, curb collar
    def cap(m, far):
        y0 = 14.25
        nz = 12 if far else 26
        ns = 12 if far else 26
        rows = []
        for k in range(nz + 1):
            t = -1.0 + 2.0 * k / nz
            s = max(1 - abs(t) ** 3.2, 0.0) ** (1 / 3.2)
            s = max(s, 0.001)
            z = 3.9 * t
            row = []
            for i in range(ns):
                ph = math.pi * (i + 0.5) / ns        # half arch, left to right ... then closed by the base
                cx, cy = math.cos(ph), math.sin(ph)
                x = 3.05 * s * math.copysign(abs(cx) ** 0.75, cx)
                y = y0 + 4.0 * s * (abs(cy) ** 0.7)
                row.append((x, y, z))
            rows.append(row)
        # closed grid across u would join the two base edges: the base is hidden by the curb ring
        grid_out(m, "board", rows, close_u=False)
        # a cap rim in trim colour
        # finial: ball + spike on the ridge
        m.lathe("iron", [(0.0, 18.2), (0.22, 18.3), (0.28, 18.55), (0.22, 18.8), (0.06, 18.9), (0.06, 19.7), (0.0, 20.1)],
                sides=8 if far else 14, cap_top=False)
        m.lathe("iron", [(0.34, 18.05), (0.1, 18.2)], sides=8 if far else 14, cap_top=False)
    for far in (False, True):
        cap(L.far if far else L.near, far)

    # ---------------------------------------------------------------- windshaft, poll end, fantail
    d = (0.0, math.sin(math.radians(TILT)), -math.cos(math.radians(TILT)))
    for far in (False, True):
        m = L.far if far else L.near
        sh0 = add(HUB, mul(d, 3.4))
        m.tube("iron", [sh0, add(HUB, mul(d, -0.2))], 0.3 if far else 0.28, sides=8 if far else 14, caps=True)
        # neck collar where the shaft leaves the cap
        # fantail: tail frame from the cap's rear, a small wheel of 8 vanes seen mostly side-on
        fy, fz = 15.7, 7.4
        for sx in (-0.9, 0.9):
            bar(m, "board", (sx, 15.4, 3.0), (sx * 0.9, fy - 0.2, fz - 0.4), 0.2, 0.2)
        bar(m, "board", (0, 14.9, 3.3), (0, fy - 0.35, fz - 0.4), 0.16, 0.16)
        bar(m, "iron", (-0.95, fy, fz), (0.95, fy, fz), 0.12, 0.12)               # axle
        nv = 8
        for k in range(nv):
            th = 2 * math.pi * k / nv
            ey = (0, math.cos(th), math.sin(th))
            p0 = (0, fy + 0.2 * ey[1], fz + 0.2 * ey[2])
            p1 = (0, fy + 1.45 * ey[1], fz + 1.45 * ey[2])
            pitch = math.radians(28)
            ax = (1, 0, 0)
            up = add(mul(ax, math.cos(pitch)), mul(cross(ey, ax), math.sin(pitch)))
            bar(m, "trim", p0, p1, 0.4, 0.04, up=up)
            if not far:
                bar(m, "iron", p0, p1, 0.04, 0.04, up=ax)

    # ---------------------------------------------------------------- sails (own mesh, spun)
    def sail_mesh(sm, far):
        # hub canister along local Y (the shaft axis; +Y forward)
        sm.lathe("iron", [(0.15, -0.9), (0.75, -0.8), (0.8, -0.3), (0.62, 0.4), (0.35, 0.7), (0.0, 0.85)],
                 sides=10 if far else 18, cap_top=False)
        for k in range(4):
            th = math.radians(90 * k)
            er = (math.cos(th), 0.0, math.sin(th))
            et = (-math.sin(th), 0.0, math.cos(th))
            ey = (0, 1, 0)

            def tw(r):
                return math.radians(26 - 18 * min(max((r - 2.4) / 8.3, 0), 1))

            def P(r, w):
                t_ = tw(r)
                return add(add(mul(er, r), mul(et, -w * math.cos(t_))), mul(ey, -w * math.sin(t_)))
            sw = 2.25
            # stock through the middle, leading board
            bar(sm, "stock", P(0.5, 0), P(SAIL_R - 0.05, 0), 0.3 if far else 0.24, 0.22, up=ey)
            if far:
                bar(sm, "sail", P(2.4, sw), P(SAIL_R - 0.4, sw), 0.35, 0.16, up=ey)           # whip
                bar(sm, "sail", P(2.4, 0), P(2.4, sw), 0.35, 0.16, up=ey)
                bar(sm, "sail", P(SAIL_R - 0.4, 0), P(SAIL_R - 0.4, sw), 0.35, 0.16, up=ey)
                for i in range(1, 6):
                    r = 2.4 + i * (SAIL_R - 2.8) / 6
                    bar(sm, "sail", P(r, 0), P(r, sw), 0.32, 0.12, up=ey)
                continue
            bar(sm, "sail", P(2.4, sw), P(SAIL_R - 0.4, sw), 0.12, 0.1, up=ey)               # whip
            bar(sm, "sail", P(2.4, -0.35), P(SAIL_R - 0.4, -0.35), 0.1, 0.1, up=ey)          # leading rail
            for w in (0.55, 1.1, 1.65):                                                       # battens
                bar(sm, "sail", P(2.4, w), P(SAIL_R - 0.4, w), 0.05, 0.05, up=ey)
            for r in (2.4, SAIL_R - 0.4):                                                     # end rails
                bar(sm, "sail", P(r, -0.35), P(r, sw), 0.12, 0.1, up=ey)
            n = 20
            for i in range(1, n):                                                            # shutter bars
                r = 2.4 + i * (SAIL_R - 2.8) / n
                bar(sm, "sail", P(r, -0.3), P(r, sw), 0.07, 0.05, up=ey)
            for i in range(0, 6):                                                            # bearers
                r = 1.0 + i * 0.35
                bar(sm, "stock", P(r, -0.35), P(r, 0.5), 0.1, 0.12, up=ey)
    sail_mesh(sails_n, False)
    sail_mesh(sails_f, True)

    hub_node = (f'[node name="Hub" type="Node3D" parent="Near"]\nposition = {v3(HUB)}\n'
                f'rotation_degrees = Vector3({-(90 - TILT)}, 0, 0)\n')
    spin_scr = '[ext_resource type="Script" path="res://assets/shared/modules/source/out_tower_beam.gd" id="spin"]'
    L.ext_extra.append(spin_scr)
    L.add_node(hub_node)
    L.add_node(f'[node name="Spin" type="Node3D" parent="Near/Hub"]\nscript = ExtResource("spin")\ndegrees_per_second = {SPEED}\n')
    L.add_part(sails_n, "sails", parent="Near/Hub/Spin", node="Sails")
    L.add_node(f'[node name="FarExtraSails" type="Node3D" parent="."]\nposition = {v3(HUB)}\n'
               f'rotation_degrees = Vector3({-(90 - TILT)}, 0, 0)\n')
    L.add_node(f'[node name="Spin" type="Node3D" parent="FarExtraSails"]\nscript = ExtResource("spin")\ndegrees_per_second = {SPEED}\n')
    L.add_part(sails_f, "sails_far", parent="FarExtraSails/Spin", node="Sails", far=True)

    # ---------------------------------------------------------------- finder: one lit window (emissive quad)
    x, y, z, r = lit_pos
    L.sub_extra.append('[sub_resource type="QuadMesh" id="litq"]\nsize = Vector2(0.5, 0.9)\n')
    L.sub_extra.append('[sub_resource type="StandardMaterial3D" id="litm"]\nalbedo_color = Color(1, 0.68, 0.3, 1)\n'
                       'shading_mode = 0\nemission_enabled = true\nemission = Color(1, 0.6, 0.22, 1)\n'
                       'emission_energy_multiplier = 1.8\n')
    L.add_node(f'[node name="LitWindow" type="MeshInstance3D" parent="."]\nposition = {v3((x, y, z - 0.03))}\n'
               'rotation_degrees = Vector3(0, 180, 0)\ncast_shadow = 0\nmesh = SubResource("litq")\n'
               'surface_material_override/0 = SubResource("litm")\n')

    # ---------------------------------------------------------------- colliders
    L.cyl_collider((0, 3.2, 0), 4.1, 7.4, name="Plinth")
    L.cyl_collider((0, 9.2, 0), 3.0, 10.0, name="Tower")
    L.cyl_collider((0, 16.2, 0), 3.0, 4.0, name="Cap")
    L.box_collider((0, -0.15, -4.75), (2.0, 0.7, 0.7), name="Step1")
    L.box_collider((0, 0.0, -4.2), (1.8, 0.76, 0.6), name="Step2")
    L.write(
        summary=("English tower mill, 22 m tip-to-tip sails, 20 m tall (tarred brick tower 7.5 m at the base tapering to "
                 "5 m at the curb 14 m up, white boat cap with finial, fantail, four lattice sails turning at 30 deg/s "
                 "on a windshaft tilted 10 deg up, sail plane ~1.5 m in front of the tower); brick_wall_001 + "
                 "old_stone_wall (CC0, darkened local copy); cylinder colliders; one lit window"),
        pad=(24.0, 24.0),
        root_meta={"radius": 11.0, "front": "-Z", "sail_speed_dps": SPEED})


if __name__ == "__main__":
    build()
