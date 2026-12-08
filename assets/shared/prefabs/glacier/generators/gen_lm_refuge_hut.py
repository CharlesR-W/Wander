"""lm_refuge_hut: a small alpine stone refuge on a rocky shoulder, seen from the glacier 200-400 m below.

Hut 8.6 x 6.2 m of grey granite rubble (old_stone_wall tinted grey) on a battered footing, walls 3 m to the eaves,
dressed corner quoins, lintels and sills (Rock014), a low 23 deg dark corrugated-steel gable roof (ridge along X,
0.55 m eaves and 0.45 m verge overhangs, timber soffit, barge boards, ridge flashing, snow bars), a stone chimney
with a slab cap on the +X end of the ridge, a radio mast on the -X gable, a solar panel on the front slope.
Small deep-set windows (0.32 m reveals, timber frames with a cross bar, plank shutters hooked open), a plank door
under a big lintel with a threshold stone. In front (-Z, downhill) a flagged terrace held by a battered rubble
retaining wall (down to -2.6 m, so it still reads on falling ground) with a coped parapet, open at the -X end
for the path; a bench under the front window, a table, a flagpole with a limp red flag, a yellow trail sign at
the entry and a woodpile against the +X gable. Two windows glow warm (emissive part, drawn at every distance):
the front window right of the door and the low window in the -X gable.
Local frame: origin at the centre of the hut + terrace group, door and terrace toward -Z.

Writes into assets/shared/prefabs/glacier/ (lmkit's LM / RES globals are overridden; the scene still uses
the shared landmarks/landmark.gd). Run: python3 gen_lm_refuge_hut.py
"""
import math
import sys
from pathlib import Path

from PIL import Image  # noqa: F401  (lmkit's palette needs PIL)

HERE = Path(__file__).resolve().parent
GL = HERE.parent                                   # assets/shared/prefabs/glacier
ROOT = GL.parents[3]
sys.path.insert(0, str(ROOT / "assets/shared/prefabs/landmarks/generators"))
import lmkit  # noqa: E402
from lmkit import LIB, MOD, Landmark, add, cross, dot, mul, sub  # noqa: E402

LM_RES = lmkit.RES                                 # where landmark.gd lives
lmkit.LM = GL
lmkit.RES = RES = "res://assets/shared/prefabs/glacier"

NAME = "lm_refuge_hut"
MD = GL / "materials"
UP = (0.0, 1.0, 0.0)

# ---------------------------------------------------------------------------- dimensions
HX = 4.3                       # hut half length (x), outer face
ZF, ZB = -1.0, 5.2             # front / back outer faces
ZC = (ZF + ZB) / 2
HZ = (ZB - ZF) / 2             # 3.1
T = 0.6                        # wall thickness
EAVE = 3.0
PITCH = math.radians(23)
TANP = math.tan(PITCH)
RIDGE = EAVE + HZ * TANP       # roof underside at the ridge (~4.32)
OE, OG = 0.55, 0.45            # eaves / verge overhang
RT = 0.16                      # roof slab thickness
BASE = -0.8                    # wall base below ground
TZ = -5.0                      # terrace front (retaining wall top, outer face)
TX0, TX1 = -5.0, 5.0           # terrace x extent
GAP = -3.75                    # parapet opening from TX0 to GAP (the path comes in at the -X end)
CHX = 3.25                     # chimney centre x

# openings: (wall, centre along the wall, width, sill/bottom y, height, kind, lit)
#   wall: "F" (-Z face, u = x), "B" (+Z, u = x), "W" (-X gable, u = z), "E" (+X gable, u = z)
OPEN = [
    ("F", -2.7, 0.72, 1.05, 0.92, "win", False),
    ("F", -0.55, 0.92, 0.14, 2.0, "door", False),
    ("F", 1.75, 0.72, 1.05, 0.92, "win", True),
    ("B", -2.0, 0.62, 1.2, 0.76, "win", False),
    ("B", 2.3, 0.62, 1.2, 0.76, "win", False),
    ("W", ZC + 0.9, 0.66, 1.1, 0.86, "win", True),
    ("W", ZC, 0.46, EAVE + 0.32, 0.5, "attic", False),
    ("E", ZC + 1.2, 0.62, 1.15, 0.8, "win", False),
]


def local_tres(src, out, color=None, scale=None, extra="", triplanar=True):
    """A tinted / rescaled copy of a library .tres in glacier/materials."""
    txt = (ROOT / "assets/library/textures" / src / f"{src}.tres").read_text()
    head = "[resource]\n"
    if color:
        head += f"albedo_color = Color({color[0]}, {color[1]}, {color[2]}, 1)\n"
    head += extra
    txt = txt.replace("[resource]\n", head, 1)
    if scale:
        txt = txt.replace("uv1_scale = Vector3(0.5, 0.5, 0.5)", f"uv1_scale = Vector3({scale}, {scale}, {scale})")
        txt = txt.replace("uv1_scale = Vector3(2, 2, 2)", f"uv1_scale = Vector3({scale}, {scale}, {scale})")
    txt = txt.replace("metallic = 1.0", "metallic = 0.55")
    if not triplanar:
        txt = txt.replace("uv1_triplanar = true", "uv1_triplanar = false").replace(
            "uv1_world_triplanar = true", "uv1_world_triplanar = false")
    (MD / out).write_text(txt)
    return f"{RES}/materials/{out}"


def prep():
    MD.mkdir(parents=True, exist_ok=True)
    (GL / "mesh").mkdir(exist_ok=True)
    (MD / "lm_hut_pane.tres").write_text(
        '[gd_resource type="StandardMaterial3D" format=3]\n\n[resource]\n'
        "albedo_color = Color(0.025, 0.03, 0.035, 1)\nroughness = 0.12\nmetallic_specular = 0.7\n")
    (MD / "lm_hut_solar.tres").write_text(
        '[gd_resource type="StandardMaterial3D" format=3]\n\n[resource]\n'
        "albedo_color = Color(0.05, 0.07, 0.13, 1)\nroughness = 0.18\nmetallic = 0.3\n")
    (MD / "lm_hut_glow.tres").write_text(
        '[gd_resource type="StandardMaterial3D" format=3]\n\n[resource]\n'
        "albedo_color = Color(0.16, 0.1, 0.05, 1)\nroughness = 0.3\nemission_enabled = true\n"
        "emission = Color(1, 0.56, 0.22, 1)\nemission_energy_multiplier = 1.6\n")
    return {
        "wall": local_tres("old_stone_wall", "lm_hut_wall.tres", (0.86, 0.97, 1.16), scale=0.34),
        "block": local_tres("Rock014", "lm_hut_block.tres", (1.55, 1.55, 1.58), scale=0.6),
        "flag": MOD("stone_flag"),
        "roof": local_tres("CorrugatedSteel009", "lm_hut_roof.tres", (0.42, 0.43, 0.46), triplanar=False),
        "wood": local_tres("rough_wood", "lm_hut_wood.tres", (0.78, 0.74, 0.7), scale=1.0),
        "door": MOD("stone_door_planks"),
        "pane": f"{RES}/materials/lm_hut_pane.tres",
        "solar": f"{RES}/materials/lm_hut_solar.tres",
        "iron": (0.09, 0.09, 0.1),
        "galv": (0.42, 0.43, 0.45),
        "red": (0.55, 0.06, 0.05),
        "white": (0.82, 0.8, 0.76),
        "yellow": (0.85, 0.66, 0.08),
        "glow": f"{RES}/materials/lm_hut_glow.tres",
    }


# ---------------------------------------------------------------------------- geometry helpers
def _cen(P):
    return tuple(sum(p[i] for p in P) / len(P) for i in range(3))


def oq(m, mat, q, away):
    a, b, c, d = q
    n = cross(sub(b, a), sub(d, a))
    m.quad(mat, tuple(q) if dot(n, sub(_cen(q), away)) >= 0 else tuple(q)[::-1])


def otri(m, mat, a, b, c, away):
    if dot(cross(sub(b, a), sub(c, a)), sub(_cen((a, b, c)), away)) < 0:
        b, c = c, b
    m.raw(mat, [a, b, c], [(0, 1, 2)], smooth=False)


def ext(m, mat, pts, org, a, b, e, e0, e1):
    """Extrude the convex 2D polygon pts (coords along a, b from org) along e from e0 to e1."""
    def P(p, d):
        return add(org, add(mul(a, p[0]), add(mul(b, p[1]), mul(e, d))))
    F = [P(p, e1) for p in pts]
    B = [P(p, e0) for p in pts]
    C = _cen(F + B)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        oq(m, mat, (F[i], F[j], B[j], B[i]), C)
    for i in range(1, n - 1):
        otri(m, mat, F[0], F[i], F[i + 1], C)
        otri(m, mat, B[0], B[i], B[i + 1], C)


def face(m, mat, pts, outward, uv):
    n = cross(sub(pts[1], pts[0]), sub(pts[2], pts[0]))
    idx = list(range(len(pts)))
    if dot(n, outward) < 0:
        idx.reverse()
    m.raw(mat, [pts[i] for i in idx], [(0, i, i + 1) for i in range(1, len(pts) - 1)], [uv[i] for i in idx], smooth=False)


def bx(m, mat, lo, hi):
    m.box(mat, tuple(min(a, b) for a, b in zip(lo, hi)), tuple(max(a, b) for a, b in zip(lo, hi)))


class Wall:
    """A wall face: point(u, y, d) with u along the wall, d outward from the outer face (negative = into the wall)."""

    def __init__(self, key):
        self.key = key
        if key == "F":
            self.o, self.u, self.n, self.span = (0, 0, ZF), (1, 0, 0), (0, 0, -1), (-HX, HX)
        elif key == "B":
            self.o, self.u, self.n, self.span = (0, 0, ZB), (1, 0, 0), (0, 0, 1), (-HX, HX)
        elif key == "W":
            self.o, self.u, self.n, self.span = (-HX, 0, 0), (0, 0, 1), (-1, 0, 0), (ZF + T, ZB - T)
        else:
            self.o, self.u, self.n, self.span = (HX, 0, 0), (0, 0, 1), (1, 0, 0), (ZF + T, ZB - T)

    def p(self, u, y, d):
        return add(self.o, add(mul(self.u, u), add((0, y, 0), mul(self.n, d))))

    def box(self, m, mat, u0, u1, y0, y1, d0, d1):
        bx(m, mat, self.p(u0, y0, d0), self.p(u1, y1, d1))


def wall_with_holes(m, w, holes, y0, y1):
    """Solid wall slab of thickness T between y0 and y1 minus rectangular holes [(u0, u1, ya, yb)]."""
    ys = sorted({y0, y1} | {v for h in holes for v in (h[2], h[3]) if y0 < v < y1})
    for ya, yb in zip(ys, ys[1:]):
        cuts = sorted((h[0], h[1]) for h in holes if h[2] < yb - 1e-6 and h[3] > ya + 1e-6)
        u = w.span[0]
        for a, b in cuts + [(w.span[1], w.span[1])]:
            if a - u > 1e-3:
                w.box(m, "wall", u, a, ya, yb, -T, 0.0)
            u = max(u, b)


# ---------------------------------------------------------------------------- build
def window(m, w, c, wd, y0, ht, lit, far):
    """Reveal furniture of one window: lintel, sill, frame, cross bar, pane (unless lit), open shutters."""
    u0, u1, y1 = c - wd / 2, c + wd / 2, y0 + ht
    if far:
        return
    w.box(m, "block", u0 - 0.22, u1 + 0.22, y1, y1 + 0.24, -T + 0.05, 0.035)          # lintel
    w.box(m, "block", u0 - 0.1, u1 + 0.1, y0 - 0.08, y0, -0.3, 0.07)                   # sill
    dp, f = -0.3, 0.06                                                                  # frame plane, width
    for (a, b, ya, yb) in ((u0, u0 + f, y0, y1), (u1 - f, u1, y0, y1), (u0, u1, y0, y0 + f), (u0, u1, y1 - f, y1)):
        w.box(m, "wood", a, b, ya, yb, dp - 0.08, dp)
    w.box(m, "wood", c - 0.02, c + 0.02, y0, y1, dp - 0.06, dp - 0.01)                  # mullion
    w.box(m, "wood", u0, u1, y0 + ht * 0.55 - 0.02, y0 + ht * 0.55 + 0.02, dp - 0.06, dp - 0.01)
    if not lit:
        w.box(m, "pane", u0 + f, u1 - f, y0 + f, y1 - f, dp - 0.06, dp - 0.04)
    # shutters hooked open flat against the wall, one leaf each side
    lw = wd / 2 + 0.03
    for sgn in (-1, 1):
        a = u0 - 0.04 - lw if sgn < 0 else u1 + 0.04
        b = a + lw
        w.box(m, "wood", a, b, y0 - 0.02, y1 + 0.02, 0.02, 0.06)
        for yy in (y0 + 0.14, y1 - 0.18):                                               # battens
            w.box(m, "wood", a + 0.03, b - 0.03, yy, yy + 0.08, 0.06, 0.085)
        hk = a + 0.05 if sgn < 0 else b - 0.05                                          # hook
        w.box(m, "iron", hk - 0.01, hk + 0.01, y0 + ht * 0.5, y0 + ht * 0.5 + 0.02, 0.0, 0.1)


def door(m, w, c, wd, y0, ht, far):
    u0, u1, y1 = c - wd / 2, c + wd / 2, y0 + ht
    w.box(m, "door", u0, u1, y0, y1, -0.28, -0.22)
    if far:
        return
    w.box(m, "block", u0 - 0.32, u1 + 0.32, y1, y1 + 0.32, -T + 0.05, 0.04)            # lintel
    for sgn in (-1, 1):                                                                 # jamb stones
        a = u0 - 0.26 if sgn < 0 else u1
        y = y0
        k = 0
        while y < y1 - 0.05:
            h = min(0.38, y1 - y)
            ww = 0.26 if k % 2 == 0 else 0.18
            aa, bb = (u0 - ww, u0) if sgn < 0 else (u1, u1 + ww)
            w.box(m, "block", aa, bb, y, y + h - 0.02, -0.05, 0.025)
            y += h
            k += 1
    w.box(m, "block", u0 - 0.25, u1 + 0.25, -0.3, y0, -0.22, 0.42)                     # threshold
    for yy in (y0 + 0.35, y1 - 0.4):                                                    # strap hinges
        w.box(m, "iron", u0 + 0.04, u0 + 0.62, yy, yy + 0.06, -0.22, -0.205)
    w.box(m, "iron", u1 - 0.14, u1 - 0.1, y0 + 0.95, y0 + 1.1, -0.22, -0.16)           # latch
    w.box(m, "iron", u1 - 0.16, u1 - 0.06, y0 + 1.02, y0 + 1.04, -0.18, -0.15)


def quoins(m, far):
    if far:
        return
    for sx in (-1, 1):
        for sz in (-1, 1):
            cx, cz = sx * HX, (ZF if sz < 0 else ZB)
            y, k = 0.12, 0
            while y < EAVE - 0.2:
                h = 0.34 if k % 3 else 0.42
                la, lb = (0.62, 0.34) if k % 2 == 0 else (0.34, 0.62)     # length along x / along z
                x0, x1 = sorted((cx - sx * la, cx + sx * 0.03))
                z0, z1 = sorted((cz - sz * lb, cz + sz * 0.03))
                bx(m, "block", (x0, y, z0), (x1, y + h - 0.025, z1))
                y += h
                k += 1


def roof(m, far):
    sa, ca = math.sin(PITCH), math.cos(PITCH)
    xs = (-HX - OG, HX + OG)
    t1 = (HZ + OE) / ca
    for s in (-1, 1):
        d = (0.0, -sa, s * ca)
        n = (0.0, ca, s * sa)
        p0 = (0.0, RIDGE, ZC)
        under = [add(p0, add(mul(d, t), (x, 0, 0))) for (x, t) in ((xs[0], 0), (xs[1], 0), (xs[1], t1), (xs[0], t1))]
        top = [add(p, mul(n, RT)) for p in under]
        ctr = _cen(under + top)
        face(m, "roof", top, n, uv=[(0, xs[0]), (0, xs[1]), (t1, xs[1]), (t1, xs[0])])
        oq(m, "wood", tuple(under), ctr)                                                  # soffit boards
        for a, b in ((1, 2), (2, 3), (3, 0)):                                             # verge + eaves edges
            oq(m, "wood", (under[a], under[b], top[b], top[a]), ctr)
        if far:
            continue
        # barge boards (both verges) and eaves fascia
        for xv in xs:
            pts = [(0.0, RT + 0.03), (t1, RT + 0.03), (t1, -0.2), (0.0, -0.2)]
            sg = 1 if xv > 0 else -1
            ext(m, "wood", pts, add(p0, (xv, 0, 0)), d, n, (1, 0, 0),
                -0.02 if sg > 0 else -0.03, 0.03 if sg > 0 else 0.02)
        fe = add(p0, mul(d, t1))
        ext(m, "wood", [(-0.02, RT + 0.03), (0.03, RT + 0.03), (0.03, -0.18), (-0.02, -0.18)], fe, d, n, (1, 0, 0),
            xs[0] - 0.03, xs[1] + 0.03)
        # snow bar: a galvanised tube on brackets 0.7 m up the slope from the eaves
        tb = t1 - 0.75
        pa = add(add(p0, mul(d, tb)), mul(n, RT + 0.16))
        m.tube("galv", [(xs[0] + 0.25, pa[1], pa[2]), (xs[1] - 0.25, pa[1], pa[2])], 0.025, sides=5, caps=False)
        for xb in [xs[0] + 0.5 + i * (xs[1] - xs[0] - 1.0) / 5 for i in range(6)]:
            q = add(add(p0, mul(d, tb)), mul(n, RT))
            bx(m, "galv", (xb - 0.015, q[1], q[2] - 0.02), (xb + 0.015, pa[1] + 0.02, q[2] + 0.02))
    # ridge roll over the apex (covers the notch between the slab tops), then a flashing strip down each side
    yr = RIDGE + RT / math.cos(PITCH)
    m.tube("galv", [(xs[0] - 0.03, yr - 0.02, ZC), (xs[1] + 0.03, yr - 0.02, ZC)], 0.075, sides=4 if far else 6)
    for s in (-1, 1):
        d = (0.0, -sa, s * ca)
        n = (0.0, ca, s * sa)
        p0 = add((0.0, RIDGE, ZC), mul(n, RT + 0.012))
        a = add(p0, mul(n, 0.0))
        q = [add(a, (xs[0] - 0.02, 0, 0)), add(a, (xs[1] + 0.02, 0, 0)),
             add(add(a, mul(d, 0.28)), (xs[1] + 0.02, 0, 0)), add(add(a, mul(d, 0.28)), (xs[0] - 0.02, 0, 0))]
        face(m, "galv", q, n, uv=[(0, 0)] * 4)
        if not far:
            # the strip's lower edge
            q2 = [q[3], q[2], add(q[2], mul(n, -0.05)), add(q[3], mul(n, -0.05))]
            face(m, "galv", q2, d, uv=[(0, 0)] * 4)


def gable_tri(m, x0, x1, far):
    ext(m, "wall", [(ZF, EAVE), (ZB, EAVE), (ZC, RIDGE + 0.02)], (0, 0, 0), (0, 0, 1), UP, (1, 0, 0), x0, x1)


def chimney(m, far):
    x0, x1, z0, z1 = CHX - 0.42, CHX + 0.42, ZC - 0.36, ZC + 0.36
    top = RIDGE + RT + 1.25
    bx(m, "wall", (x0, EAVE, z0), (x1, top, z1))
    bx(m, "block", (x0 - 0.05, top, z0 - 0.05), (x1 + 0.05, top + 0.1, z1 + 0.05))           # top course
    if not far:
        for sx in (x0 + 0.03, x1 - 0.18):
            for sz in (z0 + 0.03, z1 - 0.18):
                bx(m, "block", (sx, top + 0.1, sz), (sx + 0.15, top + 0.32, sz + 0.15))      # corner stones
        bx(m, "iron", (x0 + 0.2, top + 0.1, z0 + 0.2), (x1 - 0.2, top + 0.3, z1 - 0.2))     # flue mouth (dark)
    else:
        bx(m, "iron", (x0 + 0.05, top + 0.1, z0 + 0.05), (x1 - 0.05, top + 0.32, z1 - 0.05))
    bx(m, "block", (x0 - 0.2, top + 0.32, z0 - 0.2), (x1 + 0.2, top + 0.44, z1 + 0.2))       # slab cap


def terrace(m, far):
    # battered retaining wall along the front (z = TZ) and both sides, from -2.6 m up to the terrace level
    yb = -2.6
    prof = [(TZ - 0.32, yb), (TZ + 0.55, yb), (TZ + 0.45, 0.0), (TZ, 0.0)]
    ext(m, "wall", prof, (0, 0, 0), (0, 0, 1), UP, (1, 0, 0), TX0 - 0.32, TX1 + 0.32)
    for sx in (-1, 1):
        xe = TX1 if sx > 0 else TX0
        pr = [(xe + sx * 0.32, yb), (xe - sx * 0.55, yb), (xe - sx * 0.45, 0.0), (xe, 0.0)]
        if sx < 0:
            pr = pr[::-1]
        ext(m, "wall", pr if sx > 0 else pr, (0, 0, 0), (1, 0, 0), UP, (0, 0, 1), TZ, ZF - 0.02)
    # flagged floor
    bx(m, "flag", (TX0 + 0.02, -0.35, TZ + 0.02), (TX1 - 0.02, 0.07, ZF))
    # parapet: front from GAP to TX1, +X side; coped with block slabs
    pw = 0.42
    runs = [((GAP, TZ), (TX1, TZ + pw)), ((TX1 - pw, TZ), (TX1, ZF))]
    for (xa, za), (xb, zb) in runs:
        bx(m, "wall", (xa, 0.0, za), (xb, 0.46, zb))
        bx(m, "block", (xa - 0.04, 0.46, za - 0.04), (xb + 0.04, 0.56, zb + 0.04))
    if not far:
        # a few coping joints so the slabs read as separate stones
        x = GAP + 0.9
        while x < TX1 - 0.4:
            bx(m, "wall", (x, 0.5, TZ - 0.045), (x + 0.02, 0.565, TZ + pw + 0.045))
            x += 0.9


def bench(m, x0, x1, z, far):
    """A plank bench on two stone blocks, back toward +Z (against the front wall)."""
    if far:
        return
    for xx in (x0 + 0.15, x1 - 0.35):
        bx(m, "block", (xx, 0.0, z - 0.16), (xx + 0.2, 0.41, z + 0.16))
    bx(m, "wood", (x0, 0.41, z - 0.2), (x1, 0.47, z + 0.2))


def table(m, cx, cz, far):
    if far:
        return
    bx(m, "wood", (cx - 0.85, 0.72, cz - 0.38), (cx + 0.85, 0.78, cz + 0.38))
    for sx in (-1, 1):
        x = cx + sx * 0.65
        for sz in (-1, 1):
            bx(m, "wood", (x - 0.04, 0.0, cz + sz * 0.3 - 0.04), (x + 0.04, 0.72, cz + sz * 0.3 + 0.04))
        bx(m, "wood", (x - 0.03, 0.2, cz - 0.3), (x + 0.03, 0.26, cz + 0.3))
    # a bench on the downhill side
    bx(m, "wood", (cx - 0.8, 0.42, cz - 0.86), (cx + 0.8, 0.46, cz - 0.6))
    for sx in (-1, 1):
        bx(m, "wood", (cx + sx * 0.6 - 0.04, 0.0, cz - 0.8), (cx + sx * 0.6 + 0.04, 0.42, cz - 0.66))


def flagpole(m, far, cx=4.55, cz=TZ + 0.21):
    h = 6.6
    m.lathe("white", [(0.07 if far else 0.05, 0.5), (0.06 if far else 0.035, h)], sides=4 if far else 8,
            center=(cx, 0, cz), cap_top=True)
    if not far:
        m.lathe("galv", [(0.06, h), (0.06, h + 0.08)], sides=8, center=(cx, 0, cz))
    # limp flag: hangs from the top on the -X side, two panels with a slight fold
    fw, fh = 0.95, 0.62
    top = h - 0.12
    p = [(cx - 0.05, top, cz), (cx - 0.05 - fw * 0.55, top - 0.05, cz + 0.07), (cx - 0.05 - fw, top - 0.12, cz)]
    for i in range(2):
        a, b = p[i], p[i + 1]
        q = [a, b, (b[0] + 0.03, b[1] - fh, b[2]), (a[0], a[1] - fh, a[2])]
        face(m, "red", q, (0, 0, -1), uv=[(0, 0)] * 4)
        face(m, "red", q, (0, 0, 1), uv=[(0, 0)] * 4)
    if not far:
        # white cross on both faces (Swiss style), as thin plates just off the cloth
        cxm = cx - 0.05 - fw * 0.5
        cym = top - 0.08 - fh * 0.5
        for dz in (-0.012, 0.012):
            zz = cz + 0.035 + dz * 4
            for (w_, h_) in ((0.3, 0.09), (0.09, 0.3)):
                bx(m, "white", (cxm - w_ / 2, cym - h_ / 2, zz - 0.004), (cxm + w_ / 2, cym + h_ / 2, zz + 0.004))
    # a stone socket at its foot
    if not far:
        bx(m, "block", (cx - 0.18, 0.4, cz - 0.18), (cx + 0.18, 0.62, cz + 0.18))


def signpost(m, far, cx=-5.55, cz=-3.2):
    """A yellow trail sign at the terrace entry: galvanised post, two arrow boards (up and down the path)."""
    if far:
        return
    bx(m, "galv", (cx - 0.04, -0.3, cz - 0.04), (cx + 0.04, 2.35, cz + 0.04))
    for yy, sg in ((2.05, 1), (1.78, -1)):
        z0 = cz + sg * 0.05
        z1 = z0 + sg * 0.62
        bx(m, "yellow", (cx - 0.05, yy, min(z0, z1)), (cx + 0.05, yy + 0.2, max(z0, z1)))
        ext(m, "yellow", [(z1, yy), (z1 + sg * 0.14, yy + 0.1), (z1, yy + 0.2)], (0, 0, 0), (0, 0, 1), UP, (1, 0, 0),
            cx - 0.05, cx + 0.05)
        zs = sorted((z0 + sg * 0.1, z1 - sg * 0.05))
        for dx in (-0.052, 0.052):                                                      # black lettering band
            bx(m, "iron", (cx + dx - 0.003, yy + 0.07, zs[0]), (cx + dx + 0.003, yy + 0.13, zs[1]))
    bx(m, "red", (cx - 0.045, 2.35, cz - 0.045), (cx + 0.045, 2.43, cz + 0.045))
    bx(m, "white", (cx - 0.045, 2.43, cz - 0.045), (cx + 0.045, 2.5, cz + 0.045))


def woodpile(m, far):
    x0, x1 = HX + 0.05, HX + 0.62
    z0, z1 = ZF + 0.9, ZF + 3.2
    if far:
        bx(m, "wood", (x0, 0.0, z0), (x1, 1.3, z1))
        return
    bx(m, "wood", (x0, 0.0, z0), (x1 - 0.06, 1.3, z1))
    r = 0.085
    rows = 7
    for j in range(rows):
        y = 0.09 + j * 0.172
        n = int((z1 - z0 - 0.1) / (2 * r + 0.012))
        off = (j % 2) * (r + 0.006)
        for i in range(n - (j % 2)):
            zz = z0 + 0.06 + r + off + i * (2 * r + 0.012)
            rr = r * (0.85 + 0.3 * ((i * 7 + j * 3) % 5) / 5)
            m.tube("wood", [(x1 - 0.1, y, zz), (x1 + 0.01 * ((i + j) % 3), y, zz)], min(rr, 0.095), sides=6, caps=True)
    # a slab on top against the rain
    bx(m, "block", (x0, 1.3, z0 - 0.05), (x1 + 0.05, 1.38, z1 + 0.05))


def mast(m, far):
    """A short radio mast on the -X gable apex (two-section pipe, a crossbar)."""
    cx, cz = -HX - 0.12, ZC - 0.95
    y0 = EAVE - 0.1
    m.lathe("galv", [(0.06 if far else 0.04, y0), (0.06 if far else 0.04, RIDGE + 2.6)], sides=4 if far else 6,
            center=(cx, 0, cz), cap_top=True)
    if not far:
        m.lathe("galv", [(0.025, RIDGE + 2.6), (0.015, RIDGE + 3.4)], sides=5, center=(cx, 0, cz), cap_top=True)
        bx(m, "galv", (cx - 0.02, RIDGE + 2.2, cz - 0.55), (cx + 0.02, RIDGE + 2.24, cz + 0.55))
        for dz in (-0.5, 0.5):
            bx(m, "galv", (cx - 0.015, RIDGE + 1.95, cz + dz - 0.015), (cx + 0.015, RIDGE + 2.5, cz + dz + 0.015))
        for yb in (EAVE + 0.1, RIDGE - 0.75):                                                  # wall brackets
            bx(m, "iron", (cx - 0.04, yb, cz - 0.05), (-HX + 0.01, yb + 0.06, cz + 0.05))


def solar(m, far):
    """A PV panel on the front slope, near the -X end."""
    sa, ca = math.sin(PITCH), math.cos(PITCH)
    d = (0.0, -sa, -ca)
    n = (0.0, ca, -sa)
    p0 = (0.0, RIDGE, ZC)
    xa, xb, ta, tb = -2.9, -1.3, 0.9, 1.9
    lift = RT + (0.07 if not far else 0.03)
    q = [add(add(p0, mul(d, t)), add(mul(n, lift), (x, 0, 0))) for (x, t) in ((xa, ta), (xb, ta), (xb, tb), (xa, tb))]
    face(m, "solar", q, n, uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    if not far:
        # aluminium frame edges and two feet
        for (x0, x1, t0, t1) in ((xa - 0.03, xb + 0.03, ta - 0.03, ta), (xa - 0.03, xb + 0.03, tb, tb + 0.03),
                                 (xa - 0.03, xa, ta, tb), (xb, xb + 0.03, ta, tb)):
            qq = [add(add(p0, mul(d, t)), add(mul(n, lift + 0.005), (x, 0, 0))) for (x, t) in ((x0, t0), (x1, t0), (x1, t1), (x0, t1))]
            face(m, "galv", qq, n, uv=[(0, 0)] * 4)
        cmid = add(add(p0, mul(d, (ta + tb) / 2)), mul(n, RT))
        for x in (xa + 0.2, xb - 0.2):
            bx(m, "galv", (x - 0.02, cmid[1] - 0.25, cmid[2] - 0.35), (x + 0.02, cmid[1] + 0.06, cmid[2] + 0.35))


def build():
    mats = prep()
    L = Landmark(NAME, mats, far_tint={"roof": 0.9, "wall": 1.0})
    walls = {k: Wall(k) for k in "FBWE"}
    for far in (False, True):
        m = L.far if far else L.near
        # footing course (battered look: a slightly proud band that runs into the ground)
        bx(m, "wall", (-HX - 0.1, -1.3, ZF - 0.1), (HX + 0.1, 0.14, ZB + 0.1))
        for k, w in walls.items():
            holes = []
            for (wk, c, wd, y0, ht, kind, lit) in OPEN:
                if wk != k:
                    continue
                if far and not lit and kind != "door":
                    continue
                if far and kind == "door":
                    continue
                holes.append((c - wd / 2, c + wd / 2, y0, y0 + ht))
            wall_with_holes(m, w, holes, 0.14, EAVE)
            if far:
                # back of the lit reveals so the far hut is not see-through
                for (wk, c, wd, y0, ht, kind, lit) in OPEN:
                    if wk == k and lit:
                        w.box(m, "wall", c - wd / 2, c + wd / 2, y0, y0 + ht, -T, -0.4)
        for (wk, c, wd, y0, ht, kind, lit) in OPEN:
            w = walls[wk]
            if kind == "attic":                     # in the solid gable triangle: a proud frame and pane
                if not far:
                    u0, u1, y1 = c - wd / 2, c + wd / 2, y0 + ht
                    w.box(m, "block", u0 - 0.14, u1 + 0.14, y1, y1 + 0.16, -0.1, 0.04)
                    w.box(m, "block", u0 - 0.06, u1 + 0.06, y0 - 0.07, y0, -0.1, 0.06)
                    for (aa, bb, ya, yb) in ((u0, u0 + 0.06, y0, y1), (u1 - 0.06, u1, y0, y1),
                                             (u0, u1, y0, y0 + 0.06), (u0, u1, y1 - 0.06, y1)):
                        w.box(m, "wood", aa, bb, ya, yb, -0.05, 0.05)
                    w.box(m, "wood", c - 0.02, c + 0.02, y0, y1, -0.05, 0.04)
                    w.box(m, "pane", u0 + 0.06, u1 - 0.06, y0 + 0.06, y1 - 0.06, -0.05, 0.02)
                continue
            if far and not lit:
                if kind == "door" or ht > 0.6:
                    # solid wall carries a dark pane / door patch for the far read
                    mat = "door" if kind == "door" else "pane"
                    w.box(m, mat, c - wd / 2, c + wd / 2, y0, y0 + ht, -0.02, 0.01)
                continue
            if kind == "door":
                door(m, w, c, wd, y0, ht, far)
                if not far:
                    # dark interior behind the door reveal is never seen (door leaf fills it)
                    pass
            else:
                window(m, w, c, wd, y0, ht, lit, far)
                if not far:
                    w.box(m, "wall", c - wd / 2, c + wd / 2, y0, y0 + ht, -T, -0.55)   # back of the reveal
        for sx in (-1, 1):
            gable_tri(m, (HX - T) if sx > 0 else -HX, HX if sx > 0 else (-HX + T), far)
        quoins(m, far)
        roof(m, far)
        chimney(m, far)
        terrace(m, far)
        bench(m, -3.55, -1.75, ZF - 0.24, far)
        table(m, 2.1, -2.75, far)
        flagpole(m, far)
        signpost(m, far)
        woodpile(m, far)
        mast(m, far)
        solar(m, far)

    # ---------------------------------------------------------------- two lit windows (emissive, every distance)
    glow = L.new_mesh()
    for (wk, c, wd, y0, ht, kind, lit) in OPEN:
        if lit:
            w = walls[wk]
            w.box(glow, "glow", c - wd / 2 + 0.02, c + wd / 2 - 0.02, y0 + 0.02, y0 + ht - 0.02, -0.38, -0.36)
    L.add_part(glow, "glow", parent=".", node="LitWindows", props={"cast_shadow": "0"})

    # ---------------------------------------------------------------- colliders
    L.box_collider((0, 1.4, ZC), (2 * HX + 0.2, 4.0, ZB - ZF + 0.2), name="Hut")
    L.box_collider((0, RIDGE + 0.2, ZC), (2 * HX + 2 * OG, 1.6, ZB - ZF + 2 * OE), name="Roof")
    L.box_collider(((TX0 + TX1) / 2, -0.15, (TZ + ZF) / 2), (TX1 - TX0, 0.44, ZF - TZ), name="Terrace")
    L.box_collider(((TX0 + TX1) / 2, -1.3, TZ + 0.1), (TX1 - TX0 + 0.64, 2.6, 0.8), name="RetainFront")
    for sx in (-1, 1):
        xe = TX1 if sx > 0 else TX0
        L.box_collider((xe, -1.3, (TZ + ZF) / 2), (0.8, 2.6, ZF - TZ), name=f"RetainSide{sx}")
    L.box_collider(((GAP + TX1) / 2, 0.6, TZ + 0.21), (TX1 - GAP + 0.08, 1.2, 0.5), name="ParapetFront")
    L.box_collider((TX1 - 0.21, 0.6, (TZ + ZF) / 2), (0.5, 1.2, ZF - TZ), name="ParapetSide")
    L.box_collider((-2.65, 0.25, ZF - 0.24), (1.8, 0.5, 0.42), name="Bench")
    L.box_collider((2.1, 0.4, -2.92), (1.75, 0.8, 1.15), name="Table")
    L.box_collider((-5.55, 1.2, -3.2), (0.12, 2.4, 0.12), name="Sign")
    L.box_collider((HX + 0.35, 0.7, ZF + 2.05), (0.62, 1.4, 2.4), name="Woodpile")
    L.write(
        summary=("Small alpine stone refuge, 11 x 11 m with its terrace: grey granite rubble hut 8.6 x 6.2 m, "
                 "walls 3 m to the eaves, low dark corrugated-steel gable roof (ridge 4.5 m) with a slab-capped stone "
                 "chimney (top 5.9 m), radio mast and solar panel; small deep-set windows with timber frames and open "
                 "plank shutters, plank door with a big lintel; flagged terrace on a battered retaining wall (to -2.6 m) "
                 "with a parapet, bench, table, flagpole with a limp red flag, yellow trail sign at the -X entry, "
                 "woodpile on +X. old_stone_wall/Rock014/CorrugatedSteel009/rough_wood (CC0). Two warm lit windows "
                 "(front right of the door, low -X gable; emissive only). Door and terrace toward -Z."),
        pad=(14.0, 13.0),
        root_meta={"radius": 7.5, "front": "-Z (door and terrace; path enters the terrace from -X)",
                   "ridge_height": round(RIDGE + RT, 2)})
    # the scene must still use the shared landmark.gd
    tscn = GL / f"{NAME}.tscn"
    txt = tscn.read_text().replace(f'path="{RES}/landmark.gd"', f'path="{LM_RES}/landmark.gd"')
    tscn.write_text(txt)


if __name__ == "__main__":
    build()
