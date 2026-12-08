"""lm_chapel_spire: a small stone parish church whose spire is seen across the moor.

West tower (4.6 m square, parapet at 13.5 m, corner pinnacles, louvred belfry lancets on all four faces, quoins,
string courses, angle buttresses) carrying an octagonal needle spire to ~25 m (two bands, four lucarnes, ball and
cross); nave 16 x 8.6 m, eaves 5.2 m, 50 deg slate roof with 0.35 m overhang, ridge tiles, coped east gable;
lower chancel 7 x 6.4 m (eaves 4.4 m) with its own roof, a big lancet east window and a cross finial; stepped
buttresses; three lancets per nave side, one per chancel side; west door in the tower (pointed surround, shut oak
planks, two steps); a dozen leaning headstones on the -X side. One nave window on the +X side glows (emissive only).
Local frame: tower at -Z, chancel at +Z, origin at the middle of the 27.6 m footprint. Run: python3 -I gen_chapel_spire.py
"""
import math
import random

from lmkit import LIB, MOD, Landmark, RES, add, cross, dot, mul, obox, sub  # noqa: F401

NAME = "lm_chapel_spire"
MATDIR = __import__("pathlib").Path(__file__).resolve().parent.parent / "materials"


def local_copy(src, out, color, ext_lines=""):
    """Copy a library .tres into landmarks/materials with an albedo tint."""
    root = __import__("pathlib").Path(__file__).resolve().parents[5]
    txt = (root / "assets/library/textures" / src / f"{src}.tres").read_text()
    txt = txt.replace("[resource]\n", f"[resource]\nalbedo_color = Color({color[0]}, {color[1]}, {color[2]}, 1)\n{ext_lines}", 1)
    (MATDIR / out).write_text(txt)
    return f"{RES}/materials/{out}"


MATS = {
    "wall": local_copy("old_stone_wall", "lm_chapel_wall.tres", (0.5, 0.56, 0.66)),
    "dressed": MOD("stone_ashlar"),
    "dark": MOD("stone_ashlar_dark"),
    "slate": local_copy("RoofingTiles013B", "lm_chapel_slate.tres", (1.5, 1.62, 1.9)),
    "door": MOD("stone_door_planks"),
    "head": f"{RES}/materials/lm_chapel_head.tres",
    "pane": (0.035, 0.04, 0.05),
    "void": (0.02, 0.018, 0.016),
    "wood": (0.12, 0.09, 0.065),
    "iron": (0.06, 0.06, 0.07),
    "glow": (1.0, 0.66, 0.28, 3.2),
}
T50 = math.tan(math.radians(50))
UP = (0.0, 1.0, 0.0)

# footprint (local): tower z -13.8..-9.2 (x +-2.3), nave z -9.2..6.8 (x +-4.3), chancel z 6.8..13.8 (x +-3.2)
TZ0, TZ1, TC = -13.8, -9.2, -11.5
NHW, NZ0, NZ1, NEAVE = 4.3, -9.2, 6.8, 5.2
CHW, CZ1, CEAVE = 3.2, 13.8, 4.4
TOWER_TOP, PARAPET_TOP = 12.6, 13.45


# ---------------------------------------------------------------------------- geometry helpers
def _cen(P):
    return tuple(sum(p[i] for p in P) / len(P) for i in range(3))


def oq(m, mat, q, away=None, toward=None):
    """A quad whose normal points away from / toward a reference point."""
    a, b, c, d = q
    n = cross(sub(b, a), sub(d, a))
    cen = _cen(q)
    ok = dot(n, sub(cen, away)) >= 0 if away is not None else dot(n, sub(toward, cen)) >= 0
    m.quad(mat, tuple(q) if ok else tuple(q)[::-1])


def otri(m, mat, a, b, c, away):
    n = cross(sub(b, a), sub(c, a))
    if dot(n, sub(_cen((a, b, c)), away)) < 0:
        b, c = c, b
    m.raw(mat, [a, b, c], [(0, 1, 2)], smooth=False)


def ext(m, mat, pts, org, a, b, e, e0, e1, tf=None):
    """Extrude the convex 2D polygon pts (coords along a, b from org) along e from e0 to e1."""
    def P(p, d):
        q = add(org, add(mul(a, p[0]), add(mul(b, p[1]), mul(e, d))))
        return tf(q) if tf else q
    F = [P(p, e1) for p in pts]
    B = [P(p, e0) for p in pts]
    C = _cen(F + B)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        oq(m, mat, (F[i], F[j], B[j], B[i]), away=C)
    for i in range(1, n - 1):
        otri(m, mat, F[0], F[i], F[i + 1], C)
        otri(m, mat, B[0], B[i], B[i + 1], C)


def fbox(m, mat, face, x0, x1, y0, y1, d0, d1):
    org, u, n = face
    ext(m, mat, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], org, u, UP, n, d0, d1)


def lanc(w, hs, nseg):
    """Convex lancet outline (equilateral pointed arch), base centred at 0."""
    pts = [(-w / 2, 0.0), (w / 2, 0.0)]
    for k in range(nseg + 1):
        ph = math.radians(60 * k / nseg)
        pts.append((-w / 2 + w * math.cos(ph), hs + w * math.sin(ph)))
    for k in range(1, nseg + 1):
        ph = math.radians(120 + 60 * k / nseg)
        pts.append((w / 2 + w * math.cos(ph), hs + w * math.sin(ph)))
    return pts


def opening(m, face, s, base, w, hs, f, depth, nseg, pane="pane", far=False, pane_d=0.03, shrink=0.0):
    """Stone lancet surround proud of the wall by `depth`, frame width f, a dark pane near the wall plane.
    Returns the inner outline function (for louvres). face = (origin, u, outward normal)."""
    org, u, n = face

    def P(pt, d, dy=0.0):
        return add(org, add(mul(u, s + pt[0]), add((0, base + dy + pt[1], 0), mul(n, d))))
    wi, hi = w - 2 * f, hs - 0.42 * f
    inner = lanc(wi - 2 * shrink, hi - shrink, nseg) if shrink else lanc(wi, hi, nseg)
    dyi = f + shrink * 0.5
    behind = P((0, hs / 2), -1.0)
    if not far:
        outer = lanc(w, hs, nseg)
        inn = lanc(wi, hi, nseg)
        ctr = P((0, hs / 2), depth / 2)
        N = len(outer)
        for i in range(N):
            j = (i + 1) % N
            oq(m, "dressed", (P(outer[i], depth), P(outer[j], depth), P(inn[j], depth, f), P(inn[i], depth, f)), away=behind)
            oq(m, "dressed", (P(outer[i], 0), P(outer[j], 0), P(outer[j], depth), P(outer[i], depth)), away=ctr)
            oq(m, "dressed", (P(inn[i], depth, f), P(inn[j], depth, f), P(inn[j], pane_d, f), P(inn[i], pane_d, f)), toward=ctr)
    cp = P((0, hi / 2), pane_d, dyi)
    pp = [P(p, pane_d, dyi) for p in inner]
    for i in range(1, len(pp) - 1):
        otri(m, pane, pp[0], pp[i], pp[i + 1], behind)
    return wi, hi


def stage_buttress(m, mat, base_pt, n, width, stages):
    """Stepped buttress; base_pt on the wall at ground, n the outward horizontal normal, stages [(proud, y0, y1)]."""
    u = (-n[2], 0.0, n[0])
    for proud, y0, y1 in stages:
        pts = [(0.0, y0), (proud, y0), (proud, y1), (0.0, y1 + 0.4)]
        ext(m, mat, pts, base_pt, n, UP, u, -width / 2, width / 2)


def gable_roof(m, z0, z1, hw, y_eave, over=0.35, t=0.15, far=False):
    """Two slate slabs on a 50 deg pitch plus a ridge tile; returns (ridge y, slope length)."""
    a = math.radians(50)
    W = hw + over
    ye = y_eave - over * T50
    yr = ye + W * T50
    s = W / math.cos(a)
    zc, zl = (z0 + z1) / 2, z1 - z0
    for sg in (-1, 1):
        n = (-sg * math.sin(a), math.cos(a))
        mid = (sg * -W / 2, (ye + yr) / 2)
        c = (mid[0] - n[0] * t / 2, mid[1] - n[1] * t / 2, zc)
        obox(m, "slate", c, (s + 0.16, t, zl), roll=(50.0 if sg == -1 else -50.0))
    obox(m, "dark", (0, yr + 0.02, zc), (0.3, 0.3, zl + 0.02), roll=45.0)
    return yr, s


def coping(m, z, hw, y_eave, over=0.35):
    """Stone coping along both slopes of a gable edge at depth z."""
    a = math.radians(50)
    W = hw + over
    ye = y_eave - over * T50
    yr = ye + W * T50
    s = W / math.cos(a)
    for sg in (-1, 1):
        n = (-sg * math.sin(a), math.cos(a))
        mid = (sg * -W / 2, (ye + yr) / 2)
        c = (mid[0] + n[0] * 0.07, mid[1] + n[1] * 0.07, z)
        obox(m, "dressed", c, (s + 0.1, 0.17, 0.34), roll=(50.0 if sg == -1 else -50.0))


def cross_at(m, base, h=0.7, arm=0.34, th=0.1, mat="dressed", z=None):
    x, y, zz = base
    m.box(mat, (x - th / 2, y, zz - th / 2), (x + th / 2, y + h, zz + th / 2))
    m.box(mat, (x - arm / 2, y + h * 0.62, zz - th / 2), (x + arm / 2, y + h * 0.62 + th, zz + th / 2))


def headstone(m, x, z, yaw, lean, hgt, w, seed):
    rnd = random.Random(seed)
    th = 0.06
    r = w / 2
    arc = [(-r + 2 * r * k / 6, hgt - r + math.sqrt(max(0.0, r * r - (-r + 2 * r * k / 6) ** 2)) * 0.55) for k in range(7)]
    pts = [(-r, -0.2), (r, -0.2)] + list(reversed(arc))
    la, ya = math.radians(lean), math.radians(yaw)

    def tf(p):
        px, py, pz = p[0], p[1], p[2]
        px, py = px * math.cos(la) - py * math.sin(la), px * math.sin(la) + py * math.cos(la)
        return (x + px * math.cos(ya) + pz * math.sin(ya), py - 0.1, z - px * math.sin(ya) + pz * math.cos(ya))
    # slab in the YZ plane (width along local Z), thin along local X
    ext(m, "head", [(p[0], p[1]) for p in pts], (0, 0, 0), (0, 0, 1), UP, (1, 0, 0), -th, th, tf=tf)


def build():
    L = Landmark(NAME, MATS, far_tint={"slate": 1.0, "wall": 1.0})
    glow = L.new_mesh()
    lit = {}
    for far in (False, True):
        m = L.far if far else L.near
        ns = 2 if far else 5
        # ------------------------------------------------------------------ tower
        m.box("wall", (-2.3, -0.5, TZ0), (2.3, TOWER_TOP, TZ1))
        m.box("dressed", (-2.42, -0.5, TZ0 - 0.12), (2.42, 0.55, TZ1 + 0.0))          # plinth
        if not far:
            m.box("dressed", (-2.42, 0.55, TZ0 - 0.12), (2.42, 0.62, TZ1))
            for yb in (4.6, 8.7):                                                        # string courses
                m.box("dressed", (-2.40, yb, TZ0 - 0.1), (2.40, yb + 0.14, TZ1 + 0.1))
        m.box("dressed", (-2.5, TOWER_TOP - 0.34, TC - 2.5), (2.5, TOWER_TOP, TC + 2.5))  # corbel table
        # parapet (outer 2.5, thickness 0.34)
        for (x0, x1, z0, z1) in [(-2.5, 2.5, TC - 2.5, TC - 2.16), (-2.5, 2.5, TC + 2.16, TC + 2.5),
                                 (-2.5, -2.16, TC - 2.16, TC + 2.16), (2.16, 2.5, TC - 2.16, TC + 2.16)]:
            m.box("wall", (x0, TOWER_TOP, z0), (x1, PARAPET_TOP - 0.1, z1))
            m.box("dressed", (x0 - 0.04, PARAPET_TOP - 0.1, z0 - 0.04), (x1 + 0.04, PARAPET_TOP, z1 + 0.04))
        # quoins
        if not far:
            for sx in (-1, 1):
                for sz in (-1, 1):
                    cx, cz = 2.3 * sx, TC + 2.3 * sz
                    k = 0
                    y = 0.7
                    while y < TOWER_TOP - 0.4:
                        h = 0.36
                        if k % 2 == 0:
                            xa, xb = sorted((cx - sx * 0.62, cx + sx * 0.04))
                            za, zb = sorted((cz - sz * 0.3, cz + sz * 0.04))
                        else:
                            xa, xb = sorted((cx - sx * 0.3, cx + sx * 0.04))
                            za, zb = sorted((cz - sz * 0.62, cz + sz * 0.04))
                        m.box("dressed", (xa, y, za), (xb, y + h - 0.02, zb))
                        y += h
                        k += 1
        # pinnacles
        for sx in (-1, 1):
            for sz in (-1, 1):
                cx, cz = 2.22 * sx, TC + 2.22 * sz
                m.box("dressed", (cx - 0.27, PARAPET_TOP, cz - 0.27), (cx + 0.27, PARAPET_TOP + 0.75, cz + 0.27))
                m.lathe("dressed", [(0.39, PARAPET_TOP + 0.75), (0.01, PARAPET_TOP + 1.5)], sides=4, center=(cx, 0, cz),
                        phase=math.pi / 4, cap_top=False, smooth=False)
        # belfry lancets, all four faces
        faces = [((0, 0, TZ0), (1, 0, 0), (0, 0, -1)), ((0, 0, TZ1), (1, 0, 0), (0, 0, 1)),
                 ((2.3, 0, TC), (0, 0, 1), (1, 0, 0)), ((-2.3, 0, TC), (0, 0, 1), (-1, 0, 0))]
        for face in faces:
            for s in (0.0,):
                wi, hi = opening(m, face, s, 9.8, 0.95, 1.55, 0.17, 0.16, ns, pane="void", far=far, pane_d=0.02)
                if not far:
                    y = 9.8 + 0.17 + 0.12
                    while y < 9.8 + 0.17 + hi - 0.2:
                        fbox(m, "wood", (add(face[0], mul(face[1], s)), face[1], face[2]), -wi / 2 + 0.02, wi / 2 - 0.02, y, y + 0.05, 0.02, 0.09)
                        y += 0.17
        # west door
        dface = ((0, 0, TZ0), (1, 0, 0), (0, 0, -1))
        if not far:
            opening(m, dface, 0.0, 0.30, 1.5, 1.75, 0.26, 0.22, ns, pane="door", pane_d=0.05)
            for yy in (0.8, 1.6, 2.4):
                fbox(m, "iron", dface, -0.52, 0.52, 0.30 + yy - 0.05, 0.30 + yy + 0.05, 0.05, 0.085)
            fbox(m, "wood", dface, -0.014, 0.014, 0.30 + 0.26, 0.30 + 2.2, 0.05, 0.075)
            m.box("iron", (0.12, 1.25, TZ0 - 0.1), (0.2, 1.33, TZ0 - 0.05))
            # steps
            m.box("dressed", (-1.3, -0.5, TZ0 - 1.1), (1.3, 0.15, TZ0 - 0.2))
            m.box("dressed", (-1.15, -0.5, TZ0 - 0.55), (1.15, 0.30, TZ0 + 0.0))
        else:
            m.box("dressed", (-1.3, -0.5, TZ0 - 1.1), (1.3, 0.15, TZ0 - 0.2))
            m.box("dressed", (-1.15, -0.5, TZ0 - 0.55), (1.15, 0.30, TZ0 + 0.0))
        # tower angle buttresses (west corners)
        if not far:
            st = [(0.62, -0.5, 3.0), (0.5, 3.0, 5.8), (0.36, 5.8, 8.0)]
            for sx in (-1, 1):
                stage_buttress(m, "wall", (2.25 * sx, 0, TZ0), (0, 0, -1), 1.3, st)
                stage_buttress(m, "wall", (2.3 * sx, 0, TZ0 + 0.35), (sx, 0, 0), 0.7, st)
        else:
            for sx in (-1, 1):
                m.box("wall", (min(1.6 * sx, 2.9 * sx), -0.5, TZ0 - 0.6), (max(1.6 * sx, 2.9 * sx), 5.5, TZ0))
        # ------------------------------------------------------------------ spire (octagonal needle)
        sides = 8
        y0, y1 = TOWER_TOP, 24.15
        R0 = 2.06
        prof = []
        bands = [0.3, 0.63]
        for t in [0, 0.06, 0.14, 0.25, 0.3, 0.4, 0.5, 0.63, 0.74, 0.84, 0.92, 0.97, 1.0]:
            R = R0 * (1 - t) ** 1.05 + 0.1 * t
            y = y0 + t * (y1 - y0)
            if t in bands and not far:
                prof += [(R, y - 0.1), (R + 0.09, y - 0.08), (R + 0.09, y + 0.06), (R, y + 0.1)]
            else:
                prof.append((R, y))
        if far:
            prof = [(R0, y0), (R0 * 0.55, y0 + 0.45 * (y1 - y0)), (R0 * 0.2, y0 + 0.82 * (y1 - y0)), (0.1, y1)]
        m.lathe("dark", prof, sides=sides, center=(0, 0, TC), phase=math.pi / 8, cap_top=False, smooth=False)
        m.lathe("dark", [(0.1, y1), (0.14, y1 + 0.12), (0.07, y1 + 0.26), (0.01, y1 + 0.3)], sides=6 if far else 10,
                center=(0, 0, TC), cap_top=False)
        cross_at(m, (0, y1 + 0.28, TC), h=0.75, arm=0.38, th=0.06, mat="iron")
        if not far:
            # lucarnes on the four cardinal faces
            ly = 17.4
            tt = (ly - y0) / (y1 - y0)
            ap = (R0 * (1 - tt) ** 1.05 + 0.1 * tt) * math.cos(math.pi / 8)
            for n in ((1, 0, 0), (-1, 0, 0), (0, 0, 1), (0, 0, -1)):
                u = (-n[2], 0.0, n[0])
                org = (n[0] * (ap + 0.22), 0, TC + n[2] * (ap + 0.22))
                fc = (org, u, n)
                fbox(m, "dark", fc, -0.27, 0.27, ly, ly + 0.9, -0.45, 0.0)
                ext(m, "dark", [(-0.34, ly + 0.9), (0.34, ly + 0.9), (0, ly + 1.4)], org, u, UP, n, -0.45, 0.05)
                opening(m, fc, 0.0, ly + 0.14, 0.4, 0.38, 0.07, 0.04, 3, pane="void", pane_d=0.01)
        # ------------------------------------------------------------------ nave
        m.box("wall", (-NHW, -0.5, NZ0), (NHW, NEAVE, NZ1))
        ext(m, "wall", [(-NHW, NEAVE), (NHW, NEAVE), (0, 10.08)], (0, 0, 0), (1, 0, 0), UP, (0, 0, 1), 6.2, NZ1)
        m.box("dressed", (-NHW - 0.07, -0.5, NZ0), (NHW + 0.07, 0.5, NZ1 + 0.0))         # plinth
        if not far:
            m.box("dressed", (-NHW - 0.07, 0.5, NZ0), (NHW + 0.07, 0.56, NZ1))
            m.box("dressed", (-NHW - 0.08, NEAVE - 0.22, NZ0), (NHW + 0.08, NEAVE, NZ1 + 0.0))   # eaves course
        yr, _ = gable_roof(m, NZ0, NZ1 + 0.28, NHW, NEAVE, far=far)
        if not far:
            coping(m, NZ1 + 0.12, NHW, NEAVE)
        # windows: three bays per side
        bays = [-6.53, -1.2, 4.13]
        for sx in (-1, 1):
            face_base = ((sx * NHW, 0, 0), (0, 0, 1), (sx, 0, 0))
            for zb in bays:
                if sx == 1 and abs(zb - bays[1]) < 1e-6:
                    lw, lh = opening(m, face_base, zb, 1.45, 1.05, 2.0, 0.2, 0.17, ns, pane="pane", far=far)
                    lit = dict(face=face_base, s=zb, base=1.45, w=1.05, hs=2.0, f=0.2)
                else:
                    opening(m, face_base, zb, 1.45, 1.05, 2.0, 0.2, 0.17, ns, pane="pane", far=far)
            # buttresses between bays and at the east corner
            if not far:
                st = [(0.85, -0.5, 2.5), (0.55, 2.5, 4.0)]
                for zb in (-3.87, 1.47):
                    stage_buttress(m, "wall", (sx * NHW, 0, zb), (sx, 0, 0), 0.8, st)
                stage_buttress(m, "wall", (sx * NHW, 0, NZ1 - 0.25), (sx, 0, 0), 1.2, st)
            else:
                for zb in (-3.87, 1.47):
                    m.box("wall", (min(sx * NHW, sx * (NHW + 0.85)), -0.5, zb - 0.4), (max(sx * NHW, sx * (NHW + 0.85)), 3.4, zb + 0.4))
                m.box("wall", (min(sx * NHW, sx * (NHW + 0.85)), -0.5, NZ1 - 0.85), (max(sx * NHW, sx * (NHW + 0.85)), 3.4, NZ1 + 0.35))
        # ------------------------------------------------------------------ chancel
        m.box("wall", (-CHW, -0.5, NZ1 - 0.1), (CHW, CEAVE, CZ1))
        ext(m, "wall", [(-CHW, CEAVE), (CHW, CEAVE), (0, 8.0)], (0, 0, 0), (1, 0, 0), UP, (0, 0, 1), 13.2, CZ1)
        m.box("dressed", (-CHW - 0.07, -0.5, NZ1), (CHW + 0.07, 0.5, CZ1 + 0.07))
        if not far:
            m.box("dressed", (-CHW - 0.07, 0.5, NZ1), (CHW + 0.07, 0.56, CZ1 + 0.07))
            m.box("dressed", (-CHW - 0.08, CEAVE - 0.22, NZ1), (CHW + 0.08, CEAVE, CZ1))
        cyr, _ = gable_roof(m, NZ1 - 0.1, CZ1 + 0.28, CHW, CEAVE, far=far)
        if not far:
            coping(m, CZ1 + 0.12, CHW, CEAVE)
        cross_at(m, (0, cyr + 0.2, CZ1 + 0.08), h=0.85, arm=0.42, th=0.12)
        eface = ((0, 0, CZ1), (1, 0, 0), (0, 0, 1))
        opening(m, eface, 0.0, 1.25, 1.5, 2.35, 0.24, 0.2, ns, pane="pane", far=far)
        if not far:
            for sx in (-1, 1):
                opening(m, ((sx * CHW, 0, 0), (0, 0, 1), (sx, 0, 0)), 10.3, 1.4, 0.9, 1.8, 0.18, 0.16, ns)
                stage_buttress(m, "wall", (sx * CHW, 0, CZ1 - 0.4), (sx, 0, 0), 0.8, [(0.8, -0.5, 2.3), (0.5, 2.3, 3.6)])
                stage_buttress(m, "wall", (sx * (CHW - 0.4), 0, CZ1), (0, 0, 1), 0.8, [(0.8, -0.5, 2.3), (0.5, 2.3, 3.6)])
        else:
            for sx in (-1, 1):
                m.box("wall", (min(sx * CHW, sx * (CHW + 0.8)), -0.5, CZ1 - 0.8), (max(sx * CHW, sx * (CHW + 0.8)), 3.0, CZ1 + 0.8))
        # ------------------------------------------------------------------ headstones (-X side)
        if not far:
            rnd = random.Random(11)
            spots = []
            for i in range(12):
                row = i % 3
                x = -6.7 - row * 1.75 + rnd.uniform(-0.3, 0.3)
                z = -7.4 + (i // 3) * 4.3 + row * 1.2 + rnd.uniform(-0.5, 0.5)
                spots.append((x, z))
            for i, (x, z) in enumerate(spots):
                headstone(m, x, z, rnd.uniform(-14, 14), rnd.uniform(-8, 8) if i % 3 else rnd.uniform(-3, 3),
                          rnd.uniform(0.8, 1.0), rnd.uniform(0.52, 0.66), 40 + i)

    # ---------------------------------------------------------------- finder: one lit nave window (emissive only)
    f = lit
    org, u, n = f["face"]
    wi, hi = f["w"] - 2 * f["f"], f["hs"] - 0.42 * f["f"]
    opening(glow, f["face"], f["s"], f["base"], f["w"], f["hs"], f["f"], 0.17, 5, pane="glow", pane_d=0.085, shrink=0.035)
    L.add_part(glow, "glow", parent=".", node="LitWindow", props={"cast_shadow": "0"})

    # ---------------------------------------------------------------- colliders
    L.box_collider((0, 6.4, TC), (4.7, 13.8, 4.7), name="Tower")
    L.box_collider((0, 4.9, (NZ0 + NZ1) / 2), (8.7, 10.8, NZ1 - NZ0), name="Nave")
    L.box_collider((0, 3.9, (NZ1 + CZ1) / 2), (6.5, 8.8, CZ1 - NZ1), name="Chancel")
    L.box_collider((0, -0.175, TZ0 - 0.65), (2.6, 0.65, 0.9), name="Step1")
    L.box_collider((0, -0.1, TZ0 - 0.27), (2.3, 0.8, 0.55), name="Step2")
    for sx in (-1, 1):
        for zb in (-3.87, 1.47):
            L.box_collider((sx * (NHW + 0.4), 1.0, zb), (0.85, 3.0, 0.8), name=f"Butt{sx}_{zb}")
        L.box_collider((sx * (NHW + 0.4), 1.0, NZ1 - 0.25), (0.85, 3.0, 1.2), name=f"ButtE{sx}")
        L.box_collider((sx * (2.3 + 0.35), 1.5, TZ0 + 0.35), (0.7, 4.0, 0.7), name=f"TowerButtS{sx}")
        L.box_collider((sx * 2.25, 1.5, TZ0 - 0.3), (1.3, 4.0, 0.65), name=f"TowerButtW{sx}")
    rnd = random.Random(11)
    for i in range(12):
        row = i % 3
        x = -6.7 - row * 1.75 + rnd.uniform(-0.3, 0.3)
        z = -7.4 + (i // 3) * 4.3 + row * 1.2 + rnd.uniform(-0.5, 0.5)
        yaw = rnd.uniform(-14, 14)
        rnd.uniform(-8, 8) if i % 3 else rnd.uniform(-3, 3)
        rnd.uniform(0.8, 1.0); rnd.uniform(0.52, 0.66)
        L.box_collider((x, 0.38, z), (0.14, 0.76, 0.58), yaw=yaw, name=f"Grave{i}")
    L.write(
        summary=("Stone parish church with a west tower and needle spire, 27.6 x 22 x 25 m: tower 4.6 m square, parapet "
                 "at 13.5 m, octagonal spire to 25 m with a cross; nave 16 x 8.6 m with a steep slate roof, lower "
                 "chancel with a cross finial, buttresses, lancet windows, shut oak west door with two steps, a dozen "
                 "headstones on the -X side; stone_wall + stone_ashlar (module palette), RoofingTiles013B (CC0); box "
                 "colliders; one lit nave window on the +X side (emissive only). Tower at -Z, chancel at +Z."),
        pad=(22.0, 34.0),
        root_meta={"radius": 15.0, "front": "-Z (tower and west door)", "spire_height": 25.0})


if __name__ == "__main__":
    build()
