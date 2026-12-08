"""lm_barn_silo: a working farmstead landmark, a large timber barn with a concrete-stave silo beside it.

Barn 22 x 11 m (eaves 5 m, ridge 9.5 m) in faded oxblood board-and-batten over a 0.8 m stone plinth, rusty
corrugated-steel gable roof (corrugations run down the slope: UVs are set per roof plane), white corner boards
and barge boards, a pair of sliding doors with a wicket on a track on the long -Z side, windows, a loft door
with hoist beam in the -X gable, an open lean-to along the +Z side with hay, a concrete apron in front.
Silo 5.5 m across, 17 m to the eaves, concrete staves with steel hoops, galvanised dome and vent, caged ladder,
a chute and a small elevator leg toward the barn. One warm lit window (emissive node, no light).
Origin: the group centre; barn centre at x = -4, silo at x = +12.5. Doors face -Z.
Run: python3 gen_barn_silo.py
"""
import math

from PIL import Image

from lmkit import Landmark, LIB, RES, LM, add, sub, mul, norm, cross, dot, obox

NAME = "lm_barn_silo"
MD = LM / "materials"
BX = -4.0                    # barn centre x
SX, SZ, SR = 12.5, 0.0, 2.75  # silo centre and radius
HX, HZ = 11.0, 5.5           # barn half extents
EAVE, RIDGE, PLINTH = 5.0, 9.5, 0.8
ALPHA = math.atan2(RIDGE - EAVE, HZ)
SIN, COS = math.sin(ALPHA), math.cos(ALPHA)
SLOPE = math.hypot(HZ, RIDGE - EAVE)
SILO_H = 17.0


def prep_textures():
    """Vertical-board and corrugated copies of the library textures (rotated images / local materials)."""
    MD.mkdir(exist_ok=True)
    src = LM.parents[3] / "assets/library/textures/WoodSiding009"
    for tag, f in (("albedo", "Color"), ("rough", "Roughness")):
        im = Image.open(src / f"WoodSiding009_2K-JPG_{f}.jpg").convert("RGB").transpose(Image.Transpose.ROTATE_90)
        im.save(MD / f"lm_barn_wall_{tag}.jpg", quality=92)
    (MD / "lm_barn_wall.tres").write_text(
        '[gd_resource type="StandardMaterial3D" load_steps=3 format=3]\n\n'
        f'[ext_resource type="Texture2D" path="{RES}/materials/lm_barn_wall_albedo.jpg" id="a"]\n'
        f'[ext_resource type="Texture2D" path="{RES}/materials/lm_barn_wall_rough.jpg" id="r"]\n\n'
        '[resource]\nalbedo_color = Color(0.36, 0.19, 0.15, 1)\nalbedo_texture = ExtResource("a")\n'
        'roughness_texture = ExtResource("r")\nroughness_texture_channel = 0\ntexture_filter = 5\n'
        'uv1_triplanar = true\nuv1_world_triplanar = true\nuv1_triplanar_sharpness = 4.0\nuv1_scale = Vector3(0.5, 0.5, 0.5)\n')
    s = (LM.parents[3] / "assets/library/textures/CorrugatedSteel009/CorrugatedSteel009.tres").read_text()
    s = s.replace("uv1_triplanar = true", "uv1_triplanar = false").replace("uv1_world_triplanar = true", "uv1_world_triplanar = false")
    s = s.replace("[resource]", "[resource]\nalbedo_color = Color(0.86, 0.66, 0.56, 1)")
    s = s.replace("metallic = 1.0", "metallic = 0.6")
    (MD / "lm_barn_roof.tres").write_text(s)
    c = (LM.parents[3] / "assets/library/textures/Concrete048/Concrete048.tres").read_text()
    (MD / "lm_barn_silo.tres").write_text(c.replace("[resource]", "[resource]\nalbedo_color = Color(0.62, 0.62, 0.62, 1)"))


MATS = {
    "board": f"{RES}/materials/lm_barn_wall.tres",
    "batten": (0.30, 0.12, 0.09),
    "door": (0.34, 0.15, 0.11),
    "trim": (0.5, 0.48, 0.43),
    "roof": f"{RES}/materials/lm_barn_roof.tres",
    "roofunder": (0.30, 0.17, 0.13),
    "stone": LIB("old_stone_wall"),
    "apron": f"{RES}/materials/lm_mast_concrete.tres",
    "silo": f"{RES}/materials/lm_barn_silo.tres",
    "hoop": (0.20, 0.20, 0.21),
    "galv": (0.50, 0.52, 0.52),
    "dark": (0.04, 0.045, 0.05),
    "timber": (0.28, 0.20, 0.14),
    "hay": (0.62, 0.50, 0.22),
}


def face(m, mat, pts, outward, uv=None):
    """A flat polygon facing `outward`."""
    n = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))
    uv = uv or [(p[0] + p[2], p[1]) for p in pts]
    idx = list(range(len(pts)))
    if dot(n, outward) < 0:
        idx.reverse()
    P = [pts[i] for i in idx]
    U = [uv[i] for i in idx]
    T = [(0, i, i + 1) for i in range(1, len(P) - 1)]
    m.raw(mat, P, T, U, smooth=False)


def bx(m, mat, c, s):
    m.box(mat, (c[0] - s[0] / 2, c[1] - s[1] / 2, c[2] - s[2] / 2), (c[0] + s[0] / 2, c[1] + s[1] / 2, c[2] + s[2] / 2))


def spans(lo, hi, cuts):
    """[lo, hi] minus the (a, b) intervals."""
    out = [(lo, hi)]
    for a, b in cuts:
        nxt = []
        for x0, x1 in out:
            if b <= x0 or a >= x1:
                nxt.append((x0, x1))
                continue
            if a > x0:
                nxt.append((x0, a))
            if b < x1:
                nxt.append((b, x1))
        out = nxt
    return [(x0, x1) for x0, x1 in out if x1 - x0 > 0.05]


# ---- roof planes -----------------------------------------------------------------------------------------
def roof_slab(m, far, s, x0, x1, t0, t1, p0, d, n, thick=0.12):
    """A corrugated slab: p0 + d*t along the slope (d down-slope, n up-normal), x in [x0, x1]."""
    c = add(add(p0, mul(d, (t0 + t1) / 2)), mul(n, thick / 2))
    c = (c[0] + (x0 + x1) / 2, c[1], c[2])
    pitch = math.degrees(math.asin(-d[1])) * (1 if d[2] > 0 else -1)
    obox(m, "roofunder", c, (x1 - x0, thick, t1 - t0), pitch=pitch)
    # the top plane, with the corrugation running down the slope: u = slope distance, v = along the ridge
    q = [add(add(p0, mul(d, t)), add(mul(n, thick + 0.003), (x, 0, 0))) for (x, t) in ((x0, t0), (x1, t0), (x1, t1), (x0, t1))]
    face(m, "roof", q, n, uv=[(t0, x0), (t0, x1), (t1, x1), (t1, x0)])


def barn(m, far):
    ox = BX
    P = lambda x, y, z: (x + ox, y, z)
    # plinth, walls, gables
    m.box("stone", P(-HX - 0.15, -0.5, -HZ - 0.15), P(HX + 0.15, PLINTH, HZ + 0.15))
    m.box("board", P(-HX, PLINTH, -HZ), P(HX, EAVE, HZ))
    for sx in (-1, 1):
        face(m, "board", [P(sx * HX, EAVE, -HZ), P(sx * HX, EAVE, HZ), P(sx * HX, RIDGE, 0)], (sx, 0, 0),
             uv=[(-HZ, EAVE), (HZ, EAVE), (0, RIDGE)])
    # roof (both slopes), overhang 0.55 down-slope and 0.5 at the gables
    for s in (-1, 1):
        d = (0.0, -SIN, s * COS)
        n = (0.0, COS, s * SIN)
        roof_slab(m, far, s, ox - HX - 0.5, ox + HX + 0.5, -0.1, SLOPE + 0.6, (ox * 0 + 0.0, RIDGE, 0.0), d, n)
    # slabs were built about x = 0: shift by the barn offset (done below by translating the points) -- see note
    # (roof_slab uses absolute x, so the call above already passes ox-based x0/x1)
    if far:
        return
    # ridge cap, eave fascia, barge boards, corner boards
    m.tube("trim", [P(-HX - 0.5, RIDGE + 0.14, 0), P(HX + 0.5, RIDGE + 0.14, 0)], 0.15, sides=6)
    for s in (-1, 1):
        d = (0.0, -SIN, s * COS)
        n = (0.0, COS, s * SIN)
        for sx in (-1, 1):
            c = add(add((ox + sx * (HX + 0.52), RIDGE, 0.0), mul(d, (SLOPE + 0.5) / 2)), mul(n, 0.04))
            obox(m, "trim", c, (0.05, 0.28, SLOPE + 0.5), pitch=s * math.degrees(ALPHA))
    for sx in (-1, 1):
        for sz in (-1, 1):
            bx(m, "trim", P(sx * (HX - 0.1), (PLINTH + EAVE) / 2, sz * (HZ - 0.1)), (0.22, EAVE - PLINTH, 0.22))
    # eave fascia (a thin trim board under each eave)
    for s in (-1, 1):
        bx(m, "trim", P(0, EAVE - 0.05, s * (HZ + 0.52)), (2 * HX + 1.0, 0.22, 0.05))
    # ---- openings (long -Z face): doors centred on x = 0, windows each side
    win = [(-7.2, 1.0, 1.0, 1.9), (-4.4, 1.0, 1.0, 1.9), (4.4, 1.0, 1.0, 1.9), (7.2, 1.0, 1.0, 1.9)]
    zf = -HZ
    # battens on the -Z face
    def battens(face_z, outward, cutx, wins, xmin=-HX + 0.2, xmax=HX - 0.2, step=0.48):
        x = xmin
        while x <= xmax:
            y_cuts = []
            for (a, b, y0, y1) in cutx:
                if a - 0.06 < x < b + 0.06:
                    y_cuts.append((y0 - 0.0, y1))
            for (wx, ww, y0, y1) in wins:
                if abs(x - wx) < ww / 2 + 0.08:
                    y_cuts.append((y0 - 0.1, y1 + 0.1))
            for a, b in spans(PLINTH, EAVE, y_cuts):
                bx(m, "batten", P(x, (a + b) / 2, face_z + outward * 0.014), (0.085, b - a, 0.03))
            x += step
    battens(zf, -1, [(-2.35, 2.35, 0.0, 4.05)], win)
    battens(HZ, 1, [], [(-6.0, 1.0, 1.9, 2.9), (6.0, 1.0, 1.9, 2.9)])
    # gable battens
    for sx in (-1, 1):
        z = -HZ + 0.25
        while z < HZ - 0.2:
            top = EAVE + (RIDGE - EAVE) * (1 - abs(z) / HZ) - 0.12
            cut = [(5.9, 7.9)] if (sx == -1 and abs(z) < 0.85) else []
            for a, b in spans(PLINTH, top, cut):
                bx(m, "batten", P(sx * (HX + 0.014), (a + b) / 2, z), (0.03, b - a, 0.085))
            z += 0.48
    # sliding doors on a track
    zd = zf - 0.13
    bx(m, "hoop", P(0, 4.2, zd - 0.06), (11.6, 0.14, 0.1))        # track
    bx(m, "hoop", P(0, 4.1, zd - 0.06), (11.6, 0.04, 0.16))
    for k in range(10):
        bx(m, "hoop", P(-5.2 + k * 1.15, 4.05, zd - 0.02), (0.07, 0.3, 0.05))
    for leaf, (xa, xb) in enumerate(((-2.4, 0.02), (-0.02, 2.4))):
        xc = (xa + xb) / 2
        w = xb - xa
        bx(m, "door", P(xc, 2.05, zd), (w, 4.1, 0.08))
        x = xa + 0.2
        while x < xb - 0.1:
            skip = leaf == 0 and -1.95 < x < -0.9
            if not skip:
                bx(m, "batten", P(x, 2.05, zd - 0.05), (0.09, 4.0, 0.035))
            x += 0.48
        # frame and Z-brace
        for y in (0.35, 3.8):
            bx(m, "timber", P(xc, y, zd - 0.07), (w, 0.2, 0.04))
        if leaf == 1:
            obox(m, "timber", P(xc, 2.05, zd - 0.075), (0.18, 4.0, 0.04), roll=22)
        else:
            obox(m, "timber", P(-1.95 + 1.1, 3.0, zd - 0.075), (0.18, 1.7, 0.04), roll=-35)
    # wicket door in the left leaf
    wx0, wx1, wy0, wy1 = -1.95, -0.9, 0.12, 1.95
    bx(m, "door", P((wx0 + wx1) / 2, (wy0 + wy1) / 2, zd - 0.06), (wx1 - wx0, wy1 - wy0, 0.05))
    for x in (wx0, wx1):
        bx(m, "trim", P(x, (wy0 + wy1) / 2, zd - 0.09), (0.09, wy1 - wy0 + 0.1, 0.04))
    for y in (wy0, wy1):
        bx(m, "trim", P((wx0 + wx1) / 2, y, zd - 0.09), (wx1 - wx0 + 0.1, 0.09, 0.04))
    for k in range(5):
        bx(m, "batten", P(wx0 + 0.15 + k * 0.2, 1.0, zd - 0.09), (0.07, wy1 - wy0 - 0.2, 0.03))
    bx(m, "hoop", P(wx1 - 0.14, 1.0, zd - 0.13), (0.06, 0.22, 0.04))
    # door jambs and header
    for x in (-2.52, 2.52):
        bx(m, "trim", P(x, 2.05, zf - 0.04), (0.16, 4.1, 0.1))
    bx(m, "trim", P(0, 4.5, zf - 0.04), (5.2, 0.16, 0.1))
    # windows
    def window(x, y, w, h, z, out, glass_dark=True):
        bx(m, "dark", P(x, y, z + out * 0.012), (w, h, 0.03))
        for sx in (-1, 1):
            bx(m, "trim", P(x + sx * (w / 2 + 0.05), y, z + out * 0.04), (0.1, h + 0.2, 0.09))
        for sy in (-1, 1):
            bx(m, "trim", P(x, y + sy * (h / 2 + 0.05), z + out * 0.04), (w + 0.2, 0.1, 0.09))
        bx(m, "trim", P(x, y, z + out * 0.035), (0.05, h, 0.05))
        bx(m, "trim", P(x, y, z + out * 0.035), (w, 0.05, 0.05))
        bx(m, "trim", P(x, y - h / 2 - 0.1, z + out * 0.09), (w + 0.3, 0.05, 0.14))
    for (wx, ww, wh, wy) in win:
        if wx != 4.4:  # 4.4 is the lit window (an extra node)
            window(wx, wy + 0.5, ww, wh, zf, -1)
    for wx in (-6.0, 6.0):
        window(wx, 2.4, 1.0, 1.0, HZ, 1)
    # loft door high in the -X gable and its hoist beam
    gx = -HX
    bx(m, "dark", P(gx - 0.012, 7.0, 0), (0.03, 1.6, 1.3))
    for z in (-0.33, 0.33):
        bx(m, "door", P(gx - 0.05, 7.0, z), (0.05, 1.6, 0.62))
        bx(m, "batten", P(gx - 0.08, 7.0, z), (0.03, 1.5, 0.09))
    for sz in (-1, 1):
        bx(m, "trim", P(gx - 0.07, 7.0, sz * 0.73), (0.1, 1.8, 0.1))
    for sy in (-1, 1):
        bx(m, "trim", P(gx - 0.07, 7.0 + sy * 0.85, 0), (0.1, 0.1, 1.55))
    obox(m, "timber", P(gx - 0.1, 6.95, 0), (0.04, 2.2, 0.06), roll=0)
    bx(m, "timber", P(gx - 1.05, 9.1, 0), (2.2, 0.2, 0.22))                  # hoist beam
    obox(m, "timber", P(gx - 0.55, 8.55, 0), (0.12, 1.2, 0.12), roll=48)      # brace
    m.tube("hoop", [P(gx - 2.05, 8.98, -0.13), P(gx - 2.05, 8.98, 0.13)], 0.05, sides=8)
    m.tube("dark", [P(gx - 2.05, 8.9, 0.0), P(gx - 2.05, 6.4, 0.0)], 0.012, sides=4, caps=False)
    bx(m, "hoop", P(gx - 2.05, 6.3, 0.0), (0.1, 0.12, 0.1))
    # sun over the doors: an eave lamp housing (the lit window is an extra node)
    bx(m, "hoop", P(-3.0, 4.75, zf - 0.2), (0.22, 0.18, 0.3))
    # lean-to on +Z
    lx0, lx1, lz1, lh0, lh1 = -9.4, 6.0, HZ + 3.8, 3.9, 2.7
    lean_to(m, ox, lx0, lx1, lz1, lh0, lh1)
    # gutter + downpipe at the +Z eave of the front
    m.tube("hoop", [P(-HX + 0.3, EAVE - 0.35, zf - 0.55), P(HX - 0.3, EAVE - 0.35, zf - 0.55)], 0.06, sides=6)
    m.tube("hoop", [P(HX - 0.35, EAVE - 0.35, zf - 0.55), P(HX - 0.35, 0.2, zf - 0.55)], 0.05, sides=6)


def lean_to(m, ox, lx0, lx1, lz1, lh0, lh1):
    P = lambda x, y, z: (x + ox, y, z)
    HZ_ = HZ
    # floor slab
    m.box("apron", P(lx0, -0.5, HZ_), P(lx1, 0.12, lz1))
    # end wall at -x, boards
    m.box("board", P(lx0 - 0.1, 0.12, HZ_), P(lx0, lh1 + 0.2, lz1))
    # posts
    xs = [lx0 + 0.2 + k * (lx1 - lx0 - 0.4) / 4 for k in range(5)]
    for x in xs:
        bx(m, "timber", P(x, (0.12 + lh1) / 2, lz1 - 0.15), (0.2, lh1 - 0.12, 0.2))
    bx(m, "timber", P((lx0 + lx1) / 2, lh1 - 0.05, lz1 - 0.15), (lx1 - lx0 + 0.2, 0.25, 0.2))
    # braces
    for x in xs[1:-1]:
        obox(m, "timber", P(x + 0.4, lh1 - 0.45, lz1 - 0.15), (0.1, 1.0, 0.1), roll=-40)
    # roof: single slope from the barn wall (high) to the post line (low)
    run = lz1 - HZ_ + 0.4
    drop = lh0 - lh1
    ang = math.atan2(drop, lz1 - HZ_)
    d = (0.0, -math.sin(ang), math.cos(ang))
    n = (0.0, math.cos(ang), math.sin(ang))
    p0 = (0.0, lh0, HZ_)
    L = math.hypot(drop, lz1 - HZ_) + 0.45
    c = add(add(p0, mul(d, L / 2 - 0.05)), mul(n, 0.06))
    obox(m, "roofunder", add(c, (ox + (lx0 + lx1) / 2, 0, 0)), ((lx1 - lx0) + 0.5, 0.12, L), pitch=math.degrees(ang))
    q = [add(add(p0, mul(d, t)), add(mul(n, 0.123), (ox + x, 0, 0))) for (x, t) in ((lx0 - 0.25, -0.05), (lx1 + 0.25, -0.05), (lx1 + 0.25, L - 0.05), (lx0 - 0.25, L - 0.05))]
    face(m, "roof", q, n, uv=[(-0.05, lx0), (-0.05, lx1), (L - 0.05, lx1), (L - 0.05, lx0)])
    # hay bales
    bales = [(-8.0, 0.0, 0.3), (-8.0, 0.5, 0.3), (-6.9, 0.0, 0.5), (-8.0, 0.0, 1.5), (-6.9, 0.45, 0.4), (-5.8, 0.0, 0.2)]
    for k, (x, y0, zz) in enumerate(bales):
        bx(m, "hay", P(x, 0.12 + y0 + 0.23, HZ_ + 0.8 + zz), (1.0, 0.46, 0.5))
        bx(m, "dark", P(x, 0.12 + y0 + 0.23, HZ_ + 0.8 + zz + 0.0), (0.03, 0.465, 0.505))


def silo(m, far):
    sides = 14 if far else 32
    c = (SX, 0, SZ)
    m.lathe("apron", [(SR + 0.35, -0.5), (SR + 0.25, 0.4), (SR + 0.12, 0.5)], sides=sides, center=c)
    m.lathe("silo", [(SR, 0.45), (SR, SILO_H)], sides=sides, center=c, cap_top=False)
    # dome and vent
    prof = [(SR + 0.14, SILO_H), (SR + 0.1, SILO_H + 0.2), (SR - 0.2, SILO_H + 0.85), (SR - 0.85, SILO_H + 1.55),
            (SR - 1.7, SILO_H + 2.1), (SR - 2.35, SILO_H + 2.35), (0.35, SILO_H + 2.42)]
    m.lathe("galv", prof, sides=sides, center=c)
    if far:
        m.lathe("galv", [(0.25, SILO_H + 2.4), (0.25, SILO_H + 3.0)], sides=6, center=c)
        return
    m.lathe("galv", [(0.28, SILO_H + 2.4), (0.28, SILO_H + 2.95), (0.5, SILO_H + 3.05), (0.12, SILO_H + 3.25)], sides=12, center=c)
    # hoops: close together low, wide apart high
    y = 0.7
    while y < SILO_H:
        m.lathe("hoop", [(SR + 0.035, y - 0.03), (SR + 0.035, y + 0.03)], sides=sides, center=c, cap_top=False)
        y += 0.5 + 0.55 * (y / SILO_H)
    # stave joints: vertical lines every 22.5 degrees are suggested by thin dark tubes
    for k in range(16):
        a = 2 * math.pi * (k + 0.5) / 16
        m.tube("hoop", [(SX + (SR + 0.01) * math.cos(a), 0.5, SZ + (SR + 0.01) * math.sin(a)),
                        (SX + (SR + 0.01) * math.cos(a), SILO_H, SZ + (SR + 0.01) * math.sin(a))], 0.012, sides=3, caps=False)
    # chute against the barn-side face (-x), with hatches
    cx = SX - SR - 0.3
    bx(m, "galv", (cx, SILO_H / 2 + 0.3, SZ), (0.6, SILO_H - 0.4, 0.95))
    bx(m, "galv", (cx, SILO_H + 0.45, SZ), (0.7, 0.3, 1.05))
    yy = 1.2
    while yy < SILO_H - 0.5:
        bx(m, "dark", (cx - 0.31, yy, SZ), (0.03, 0.62, 0.62))
        bx(m, "hoop", (cx - 0.33, yy, SZ), (0.03, 0.05, 0.7))
        yy += 1.9
    # elevator leg leaning from a pit hopper at the barn wall up to the chute head
    ex0, ez = BX + HX + 1.2, SZ
    hop = (ex0, 0.0, ez)
    bx(m, "galv", (ex0, 0.45, ez), (1.3, 0.9, 1.1))
    top = (cx - 0.05, SILO_H + 0.1, ez)
    base = (ex0, 0.9, ez)
    dx, dy = top[0] - base[0], top[1] - base[1]
    ln = math.hypot(dx, dy)
    roll = -math.degrees(math.atan2(dx, dy))
    obox(m, "galv", ((base[0] + top[0]) / 2, (base[1] + top[1]) / 2, ez), (0.5, ln, 0.55), roll=roll)
    for k in range(1, 8):
        t = k / 8
        obox(m, "hoop", (base[0] + dx * t, base[1] + dy * t, ez), (0.56, 0.06, 0.62), roll=roll)
    # stay braces from the leg to the barn gable
    for yb, t in ((6.0, 0.3), (12.5, 0.7)):
        px = base[0] + dx * ((yb - base[1]) / dy)
        m.tube("hoop", [(px - 0.2, yb, ez), (BX + HX + 0.02, yb - 1.2 if yb < 8 else 8.0, ez)], 0.03, sides=5)
    # caged ladder on the front (-Z) of the silo, from 0.9 m to the eaves
    lz = SZ - SR - 0.14
    for x in (-0.22, 0.22):
        m.tube("hoop", [(SX + x, 0.9, lz), (SX + x, SILO_H + 0.9, lz)], 0.022, sides=5)
    y = 1.1
    while y < SILO_H + 0.8:
        m.tube("hoop", [(SX - 0.22, y, lz), (SX + 0.22, y, lz)], 0.014, sides=4, caps=False)
        y += 0.3
    y = 1.5
    while y < SILO_H - 1.0:
        for x in (-0.22, 0.22):
            m.tube("hoop", [(SX + x, y, lz), (SX + x * 1.15, y, SZ - SR + 0.02)], 0.014, sides=4, caps=False)
        y += 3.0
    y = 3.3
    while y < SILO_H + 0.5:
        pts = []
        for k in range(11):
            ph = math.radians(-100 + 20 * k)
            pts.append((SX + 0.46 * math.sin(ph), y, lz - 0.46 * math.cos(ph) + 0.46 * 0.17))
        m.tube("hoop", pts, 0.012, sides=4, caps=False)
        y += 0.95
    for k in range(5):
        ph = math.radians(-80 + 40 * k)
        m.tube("hoop", [(SX + 0.46 * math.sin(ph), 3.3, lz - 0.46 * math.cos(ph) + 0.46 * 0.17),
                        (SX + 0.46 * math.sin(ph), SILO_H + 0.6, lz - 0.46 * math.cos(ph) + 0.46 * 0.17)], 0.012, sides=4, caps=False)
    # platform + door at the top of the ladder
    bx(m, "hoop", (SX, SILO_H + 0.05, lz - 0.02), (0.9, 0.05, 0.4))


def ground(m, far):
    # concrete apron in front of the barn and around the silo
    m.box("apron", (-16.2, -0.5, -13.0), (16.0, 0.12, -BX * 0 - 5.6 - 0.0))
    m.box("apron", (7.2, -0.5, -5.7), (17.6, 0.12, 4.6))
    if far:
        return
    # expansion joints
    for x in range(-14, 16, 5):
        m.box("dark", (x - 0.02, 0.12, -13.0), (x + 0.02, 0.125, -5.7))
    for z in (-9.3,):
        m.box("dark", (-16.2, 0.12, z - 0.02), (16.0, 0.125, z + 0.02))
    # a yard bollard and a trough for scale
    m.box("timber", (-12.0, 0.12, -11.6), (-9.2, 0.62, -10.9))
    m.box("dark", (-11.9, 0.55, -11.5), (-9.3, 0.62, -11.0))
    # a pair of stacked pallets
    for k in range(3):
        m.box("timber", (-2.0, 0.12 + k * 0.14, -11.8), (-0.8, 0.12 + k * 0.14 + 0.1, -10.6))


def build():
    prep_textures()
    L = Landmark(NAME, MATS, far_tint={"board": 1.05, "roof": 1.0, "silo": 0.92, "galv": 1.0, "apron": 1.0})
    for far in (False, True):
        m = L.far if far else L.near
        barn(m, far)
        silo(m, far)
        ground(m, far)
        if far:
            # doors read as a dark red-brown panel from afar
            m.box("door", (BX - 2.4, 0.12, -HZ - 0.15), (BX + 2.4, 4.1, -HZ - 0.05))
            lean_to(m, BX, -9.4, 6.0, HZ + 3.8, 3.9, 2.7)
    # colliders
    L.box_collider((BX, 4.6, 0), (22.3, 10.2, 11.3), name="Barn")
    L.box_collider((BX - 0.2, -0.2, 3.0), (31.0, 0.64, 17.4), name="BarnFloor") if False else None
    L.box_collider((0.0, -0.19, -9.3), (32.2, 0.62, 7.4), name="ApronFront")
    L.box_collider((12.4, -0.19, -0.5), (10.4, 0.62, 10.3), name="ApronSilo")
    L.cyl_collider((SX, 9.0, SZ), SR + 0.05, 18.5, name="Silo")
    L.box_collider((SX - SR - 0.3, 9.0, SZ), (0.6, 18.0, 0.95), name="Chute")
    L.box_collider((BX + HX + 1.2 + 0.4, 9.0, 0.0), (0.6, 18.0, 0.6), roll=-4.0, name="Elevator") if False else None
    L.box_collider((BX + HX + 1.2, 0.45, 0), (1.3, 0.9, 1.1), name="Hopper")
    ox = BX
    L.box_collider((ox - 9.45, 1.9, HZ + 1.9 + 0.0), (0.2, 3.8, 3.8), name="LeanEnd")
    L.box_collider((ox - 1.7, -0.19, HZ + 1.9), (15.4, 0.62, 3.8), name="LeanFloor")
    for k in range(5):
        L.box_collider((ox - 9.2 + k * (15.2 - 0.4) / 4 + 0.0, 1.3, HZ + 3.65), (0.2, 2.6, 0.2), name=f"Post{k}")
    L.box_collider((ox - 7.5, 0.6, HZ + 1.3), (3.6, 1.0, 1.7), name="Hay")
    # lit window (emissive only)
    L.sub_extra.append('[sub_resource type="StandardMaterial3D" id="lit_mat"]\nalbedo_color = Color(0.2, 0.12, 0.05, 1)\n'
                       'emission_enabled = true\nemission = Color(1.0, 0.68, 0.3, 1)\nemission_energy_multiplier = 1.6\n')
    L.sub_extra.append('[sub_resource type="BoxMesh" id="lit_mesh"]\nsize = Vector3(1.0, 1.0, 0.03)\n')
    L.add_node(f'[node name="LitWindow" type="MeshInstance3D" parent="."]\nposition = Vector3({BX + 4.4}, 2.4, {-HZ - 0.02})\n'
               'mesh = SubResource("lit_mesh")\nmaterial_override = SubResource("lit_mat")\ncast_shadow = 0\n')
    L.write(
        summary=("Farmstead landmark: timber barn 22 x 11 m (eaves 5 m, ridge 9.5 m, oxblood board-and-batten, rusty corrugated "
                 "steel roof, sliding doors on the -Z long side) with an open lean-to on +Z, and a 5.5 m x 17 m concrete-stave "
                 "silo with dome, caged ladder and chute 8.5 m east of the barn; concrete apron; one warm lit window (emissive "
                 "only); generated; colliders on barn, lean-to, silo, apron"),
        pad=(38.0, 26.0),
        root_meta={"radius": 24.0, "doors": "-Z"})


def lean_to_far(m):
    pass


if __name__ == "__main__":
    build()
