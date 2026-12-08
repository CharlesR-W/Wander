"""lm_stone_bridge: a three-arch rubble-stone road bridge over a glen (walkable deck).

Span along X, 54 m between the abutment ends; deck (gravel) 4.2 m between parapets, flush with the
ground at both ends: **origin = the deck surface at the abutments, centre of the span**. Centre arch
13 m clear, side arches 10.6 m, semicircular, springing at y = -7.0 / -6.3; piers with pointed
cutwaters both sides, carried down to y = -16 (buried in a shallower glen). Dressed voussoir rings,
a string course at deck level, coped parapets. Banks should stand at y = 0 at x = +-21..+-27 (pads),
the glen floor anywhere between -6 and -14.
Run: python3 gen_stone_bridge.py
"""
import math

from lmkit import LIB, MOD, Landmark, obox, prism

NAME = "lm_stone_bridge"
MATS = {
    "rubble": LIB("old_stone_wall"),
    "dressed": MOD("stone_ashlar_dark"),
    "deck": LIB("gravel_ground_01"),
}

W = 2.6          # half width of the bridge body (outer faces at z = +-W)
DECK = 2.1       # half width between parapets
BOTTOM = -16.0
END = 27.0       # abutment ends at x = +-END
DECK_T = 0.55    # deck build-up above the arch crowns
RING = 0.65      # voussoir ring depth
# arches: (centre x, clear radius); springing y = -DECK_T - RING - r
ARCHES = [(-15.6, 5.3), (0.0, 6.5), (15.6, 5.3)]


def spring(r):
    return -DECK_T - RING - r


def face(m, mat, z, o, n):
    """One outer face (z = +-W): the rectangle [-END, END] x [BOTTOM, -DECK_T] minus the arch openings."""
    xs = sorted(ARCHES)
    top = -DECK_T

    def q(x0, y0, x1, y1, x2, y2, x3, y3):
        P = ((x0, y0, z), (x1, y1, z), (x2, y2, z), (x3, y3, z))
        m.quad(mat, P if o > 0 else (P[1], P[0], P[3], P[2]))
    left = -END
    for cx, r in xs:
        q(left, BOTTOM, cx - r, BOTTOM, cx - r, top, left, top)          # solid segment before the arch
        s = spring(r)
        for i in range(n):
            a0, a1 = math.pi - math.pi * i / n, math.pi - math.pi * (i + 1) / n
            x0, y0 = cx + r * math.cos(a0), s + r * math.sin(a0)
            x1, y1 = cx + r * math.cos(a1), s + r * math.sin(a1)
            q(x0, y0, x1, y1, x1, top, x0, top)
        left = cx + r
    q(left, BOTTOM, END, BOTTOM, END, top, left, top)


def ring_band(m, mat, z, o, cx, r, n, proud):
    """The dressed voussoir ring standing `proud` off the face, with its outer edge return."""
    s = spring(r)
    zz = z + o * proud
    for i in range(n):
        a0, a1 = math.pi - math.pi * i / n, math.pi - math.pi * (i + 1) / n
        pi0 = (cx + r * math.cos(a0), s + r * math.sin(a0), zz)
        pi1 = (cx + r * math.cos(a1), s + r * math.sin(a1), zz)
        po0 = (cx + (r + RING) * math.cos(a0), s + (r + RING) * math.sin(a0), zz)
        po1 = (cx + (r + RING) * math.cos(a1), s + (r + RING) * math.sin(a1), zz)
        Q = (pi0, pi1, po1, po0)
        m.quad(mat, Q if o > 0 else (Q[1], Q[0], Q[3], Q[2]))
        b0 = (po0[0], po0[1], z); b1 = (po1[0], po1[1], z)
        R = (po0, po1, b1, b0)
        m.quad(mat, R if o > 0 else (R[1], R[0], R[3], R[2]))


def barrel(m, mat, cx, r, n):
    """The arch soffit (intrados) from face to face, facing down/in, and the pier sides below the springing."""
    s = spring(r)
    rows = [[(cx + r * math.cos(math.pi * i / n), s + r * math.sin(math.pi * i / n), zc) for i in range(n + 1)]
            for zc in (-W, W)]
    m.grid(mat, rows, smooth=True, flip=True)
    for x, d in ((cx - r, 1), (cx + r, -1)):   # vertical pier faces into the opening
        P = ((x, BOTTOM, -W), (x, BOTTOM, W), (x, s, W), (x, s, -W))
        m.quad("rubble", P if d < 0 else (P[1], P[0], P[3], P[2]))


def build_into(m, far):
    n = 8 if far else 20
    for z, o in ((W, 1), (-W, -1)):
        face(m, "rubble", z, o, n)
        if not far:
            for cx, r in ARCHES:
                ring_band(m, "dressed", z, o, cx, r, n, 0.07)
    for cx, r in ARCHES:
        barrel(m, "dressed" if not far else "rubble", cx, r, n)
    for e in (-1, 1):   # end caps (mostly in the bank)
        P = ((e * END, BOTTOM, -W), (e * END, BOTTOM, W), (e * END, -DECK_T, W), (e * END, -DECK_T, -W))
        m.quad("rubble", P if e < 0 else (P[1], P[0], P[3], P[2]))
    xs = sorted(ARCHES)
    piers = [(c0 + r0, c1 - r1) for (c0, r0), (c1, r1) in zip(xs[:-1], xs[1:])]
    # cutwaters on the piers, both faces: triangular noses up to a pyramid cap
    for a, b in piers:
        c = (a + b) / 2
        hw = (b - a) / 2
        for o in (1, -1):
            nose = [(c - hw, o * W), (c + hw, o * W), (c, o * (W + 1.8))]
            prism(m, "rubble", nose, BOTTOM, -5.6, cap_top=False)
            apex = (c, -4.2, o * (W + 0.05))
            P = [(x, -5.6, z) for x, z in nose] + [apex]
            T = [(0, 3, 1), (1, 3, 2), (2, 3, 0)] if o > 0 else [(0, 1, 3), (1, 2, 3), (2, 0, 3)]
            m.raw("dressed", P, T, smooth=False)
    # string course at deck level, both faces, the whole length
    if not far:
        for o in (1, -1):
            obox(m, "dressed", (0, -DECK_T - 0.1, o * (W + 0.05)), (2 * END, 0.26, 0.14))
    # deck surface + parapets with coping
    m.quad("deck", ((-END, 0.0, DECK), (END, 0.0, DECK), (END, 0.0, -DECK), (-END, 0.0, -DECK)))
    for o in (1, -1):
        zc = o * (DECK + (W - DECK) / 2)
        obox(m, "rubble", (0, (1.0 - DECK_T) / 2, zc), (2 * END, 1.0 + DECK_T, W - DECK))
        obox(m, "dressed", (0, 1.08, zc), (2 * END + 0.1, 0.16, W - DECK + 0.16))
        if not far:
            for e in (-1, 1):   # end piers of the parapets where the bridge meets the bank
                obox(m, "dressed", (e * (END - 0.4), 0.75, zc), (0.8, 1.5, W - DECK + 0.3))


def build():
    L = Landmark(NAME, MATS, far_tint={"rubble": 0.92, "dressed": 0.9})
    build_into(L.near, far=False)
    build_into(L.far, far=True)
    # colliders: deck slab, parapets, piers and abutments
    L.box_collider((0, -0.3, 0), (2 * END, 0.6, 2 * W), name="Deck")
    for o in (1, -1):
        L.box_collider((0, 0.55, o * (DECK + (W - DECK) / 2)), (2 * END, 1.1, W - DECK), name=f"Parapet{'N' if o < 0 else 'S'}")
    xs = sorted(ARCHES)
    edges = [(-END, xs[0][0] - xs[0][1])] + [(c0 + r0, c1 - r1) for (c0, r0), (c1, r1) in zip(xs[:-1], xs[1:])] \
        + [(xs[-1][0] + xs[-1][1], END)]
    for i, (a, b) in enumerate(edges):
        top = -DECK_T - RING - 4.5 if 0 < i < len(edges) - 1 else -0.6
        L.box_collider(((a + b) / 2, (BOTTOM + top) / 2, 0), (b - a, top - BOTTOM, 2 * W + (3.2 if 0 < i < len(edges) - 1 else 0)),
                       name=f"Pier{i}")
    L.write(
        summary=("Three-arch rubble-stone road bridge, 54 x 5.2 m, deck 4.2 m between coped parapets, arches 13 m and "
                 "2 x 10.6 m clear, piers with cutwaters to 16 m below the deck; origin = deck surface at the abutments "
                 "(banks at y 0 for x = +-21..27, glen floor 6-14 m down); walkable gravel deck; generated "
                 "(old_stone_wall, stone_ashlar_dark, gravel_ground_01); no light"),
        pad=(54.0, 8.0),
        size=(54.0, 1.2, 9.0),
        root_meta={"radius": 27.0, "span_axis": "X", "deck_y": 0.0, "abutments_x": 21.0, "depth": 16.0,
                   "pads": "two 8 x 8 m pads at y 0, centred at x = +-25 (the abutments), and the glen between"})


if __name__ == "__main__":
    build()
