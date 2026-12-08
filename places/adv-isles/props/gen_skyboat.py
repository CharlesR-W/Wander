"""skyboat (adv-isles only): the mill's cargo sky-boat, moored. The shipwreck generator's 22 m schooner
hull (assets/shared/prefabs/landmarks/generators/gen_shipwreck.py: hull_pt, strake, breadth, gunwale),
built upright and whole: every strake from transom to stem, a transom, a planked deck with a rail,
hatch, sacks and crates (it was loaded), a stub mast with a furled sail, and above it a cigar-shaped
canvas gas envelope with leather bands, tail fins and rope rigging down to the gunwales; a small
propeller at the stern. Written with lmkit (near + palette far mesh, colliders) into this folder.
Origin = the deck at midships; bow toward +X. Run: python3 places/adv-isles/props/gen_skyboat.py
"""
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
GEN = ROOT / "assets" / "shared" / "prefabs" / "landmarks" / "generators"
sys.path.insert(0, str(GEN))
import lmkit  # noqa: E402
from lmkit import Landmark, LIB, obox, add, mul, sub, norm  # noqa: E402
import gen_shipwreck as W  # noqa: E402

OUT = HERE / "skyboat"
lmkit.LM = OUT
lmkit.RES = "res://places/adv-isles/props/skyboat"

MATS = {
    "wood": "res://assets/shared/prefabs/landmarks/materials/lm_wreck_wood.tres",
    "deck": LIB("rough_wood"),
    "canvas": (0.86, 0.81, 0.70),
    "band": (0.36, 0.24, 0.15),
    "rope": "res://assets/shared/prefabs/traversal/materials/trail_rope.tres",
    "iron": (0.16, 0.15, 0.14),
    "sack": (0.72, 0.63, 0.47),
    "paint": (0.30, 0.17, 0.12),
}
LEN, D = W.LEN, W.D
ENV_Y = 9.6      # envelope axis height above the deck origin
ENV_L = 27.0     # envelope length
ENV_R = 4.3      # envelope max radius


def deck_y(x):
    return W.gunwale(W.s_of(x)) - 0.12


def build_into(m, far, lift):
    nst = 6 if far else 9
    nl = 10 if far else 28
    for side in (1, -1):
        for k in range(nst):
            t0, t1 = k / nst, (k + 1) / nst
            W.strake(m, "wood", t0, t1, -LEN / 2, LEN / 2 - 0.02, side, nl)
            if not far:
                W.strake(m, "wood", t0, t1, -LEN / 2, LEN / 2 - 0.02, side, nl, inset=0.07)
        # a painted sheer strake band just under the gunwale
        if not far:
            W.strake(m, "paint", 0.9, 1.0, -LEN / 2 + 0.05, LEN / 2 - 0.4, side, nl)
    # transom: a panel across the stern between the two sides' sections
    xs = -LEN / 2 + 0.02
    n = 4 if far else 8
    rows = [[W.hull_pt(xs, t, s) for t in [i / n for i in range(n + 1)]] for s in (1, -1)]
    m.grid("wood", rows, smooth=False)
    m.grid("wood", rows, smooth=False, flip=True)
    # deck planking (both faces so it reads from below too)
    nx = 12 if far else 40
    drow = []
    for i in range(nx + 1):
        x = -LEN / 2 + 0.05 + (LEN - 0.6) * i / nx
        b = W.breadth(W.s_of(x)) * 0.97
        drow.append([(x, deck_y(x), -b), (x, deck_y(x), b)])
    m.grid("deck", drow, smooth=False)
    m.grid("deck", drow, smooth=False, flip=True)
    # rail along each gunwale on stanchions
    for side in (1, -1):
        path = [W.hull_pt(-LEN / 2 + 0.1 + (LEN - 0.8) * i / 16, 1.0, side) for i in range(17)]
        path = [(p[0], p[1] + 0.9, p[2] * 0.97) for p in path]
        m.tube("wood", path, 0.06, sides=4 if far else 6)
        if not far:
            for p in path[::2]:
                m.tube("wood", [(p[0], p[1] - 0.95, p[2]), p], 0.045, sides=5)
    # stem post rising above the bow
    stem = [W.hull_pt(LEN / 2 * (0.84 + 0.16 * k / 6) * 2 - LEN / 2, 0.0, 1) for k in range(7)]
    stem = [(p[0], p[1], 0.0) for p in stem] + [(LEN / 2 + 0.2, W.gunwale(1.0) + 0.7, 0.0)]
    m.tube("wood", stem, 0.17, sides=4 if far else 6)
    # keel
    obox(m, "wood", (-0.3, -D + 0.1, 0), (LEN - 1.2, 0.5, 0.36))
    # hatch, cabin box aft, stub mast with a furled sail on its yard
    obox(m, "wood", (2.0, deck_y(2.0) + 0.3, 0), (3.0, 0.6, 2.2))
    obox(m, "deck", (-7.6, deck_y(-7.6) + 1.1, 0), (3.2, 2.2, 3.4))
    obox(m, "band", (-7.6, deck_y(-7.6) + 2.25, 0), (3.6, 0.16, 3.8))
    m.tube("wood", [(4.6, deck_y(4.6), 0), (4.6, 6.2, 0)], [0.17, 0.12], sides=5 if far else 8)
    if not far:
        m.tube("wood", [(4.75, 4.9, -2.6), (4.75, 4.9, 2.6)], 0.07, sides=6)
        m.tube("canvas", [(4.85, 4.75, -2.4), (4.85, 4.75, 2.4)], 0.2, sides=8)
        # cargo: sacks and crates on deck
        for i, (x, z) in enumerate(((-1.6, -1.2), (-1.9, -0.4), (-1.3, 0.5), (-2.4, 1.2), (-1.0, -0.1), (-3.0, -0.9))):
            y = deck_y(x)
            m.lathe("sack", [(0.28, 0.0), (0.33, 0.2), (0.31, 0.45), (0.18, 0.62), (0.05, 0.7)], sides=7,
                    center=(x, y, z))
        for x, z, s in ((-4.2, 1.1, 0.8), (-4.2, 0.2, 0.8), (-4.0, 0.6, 0.7)):
            y = deck_y(x) + (0.8 if s == 0.7 else 0.0)
            obox(m, "deck", (x, y + s / 2, z), (s, s, s))
    # gas envelope: a lathe about the X axis (built about Y, then turned)
    prof = []
    k = 9 if far else 22
    for i in range(k + 1):
        f = i / k
        r = ENV_R * (math.sin(math.pi * f) ** 0.55) * (1.0 - 0.18 * f)
        prof.append((max(r, 0.05), -ENV_L / 2 + ENV_L * f))
    env = lmkit.Mesh(list(MATS))
    env.lathe("canvas", prof, sides=10 if far else 24, cap_top=True, cap_bottom=True)
    if not far:
        for f in (0.18, 0.36, 0.54, 0.72):
            r = ENV_R * (math.sin(math.pi * f) ** 0.55) * (1.0 - 0.18 * f) + 0.04
            env.lathe("band", [(r, -ENV_L / 2 + ENV_L * f - 0.12), (r, -ENV_L / 2 + ENV_L * f + 0.12)], sides=24,
                      cap_top=False)
    # turn the envelope: its +Y (nose) toward -X? No: nose toward +X (bow), centred over the hull
    for key in env.order:
        pos, nrm, uv, tri = env.surf[key]
        if not tri:
            continue
        P = [(p[1] + 0.6, p[0] + ENV_Y, p[2]) for p in pos]
        N = [(q[1], q[0], q[2]) for q in nrm]
        # swapping two axes mirrors the mesh: flip the winding back
        T = [(a, c, b) for a, b, c in tri]
        base = len(m.surf[key][0])
        m.surf[key][0].extend(P)
        m.surf[key][1].extend(N)
        m.surf[key][2].extend(uv)
        m.surf[key][3].extend([(a + base, b + base, c + base) for a, b, c in T])
    # tail fins (a cross of thin boards at the stern end of the envelope)
    tx = -ENV_L / 2 + 0.6 + 2.2
    obox(m, "canvas", (tx, ENV_Y + 2.6, 0), (3.6, 2.6, 0.12))
    obox(m, "canvas", (tx, ENV_Y - 2.6, 0), (3.6, 2.6, 0.12))
    obox(m, "canvas", (tx, ENV_Y, 2.6), (3.6, 0.12, 2.6))
    obox(m, "canvas", (tx, ENV_Y, -2.6), (3.6, 0.12, 2.6))
    # keel boom under the envelope and the rigging down to the gunwales
    m.tube("wood", [(-9.5, ENV_Y - ENV_R + 0.15, 0), (10.5, ENV_Y - ENV_R + 0.15, 0)], 0.12, sides=4 if far else 6)
    if not far:
        for x in (-8.0, -5.0, -2.0, 1.0, 4.0, 7.0, 9.5):
            g1 = W.hull_pt(x, 1.0, 1)
            g2 = W.hull_pt(x, 1.0, -1)
            top = (x * 0.98, ENV_Y - ENV_R + 0.2, 0.0)
            for g in (g1, g2):
                m.tube("rope", [(g[0], g[1] + 0.85, g[2] * 0.97), top], 0.025, sides=4, caps=False)
        # propeller on a shaft at the stern
        px = -LEN / 2 - 0.6
        m.tube("iron", [(-LEN / 2 + 0.3, -1.2, 0), (px, -1.2, 0)], 0.08, sides=6)
        for a in (0, 120, 240):
            ar = math.radians(a)
            tip = (px - 0.05, -1.2 + 1.1 * math.cos(ar), 1.1 * math.sin(ar))
            m.tube("wood", [(px, -1.2, 0), tip], [0.09, 0.05], sides=4)


def build():
    OUT.mkdir(exist_ok=True)
    L = Landmark("skyboat", MATS, far_tint={"wood": 0.85})
    build_into(L.near, False, 0.0)
    build_into(L.far, True, 0.0)
    # colliders: the deck (walkable), rails, the hull below, the cabin and hatch
    L.box_collider((0.0, -0.35, 0.0), (LEN - 2.0, 0.5, 5.2), name="Deck")
    L.box_collider((0.0, -2.0, 0.0), (LEN - 4.0, 2.8, 4.0), name="Hull")
    L.box_collider((-7.6, 1.0, 0.0), (3.2, 2.2, 3.4), name="Cabin")
    L.box_collider((2.0, 0.2, 0.0), (3.0, 0.6, 2.2), name="Hatch")
    L.box_collider((0.0, 0.6, 3.0), (LEN - 3.0, 1.4, 0.2), name="RailS")
    L.write(
        summary=("adv-isles sky-boat: the shipwreck hull upright and whole (22 m), deck with rail, hatch, cabin, "
                 "sacks and crates, stub mast with a furled sail, a 27 m cigar canvas gas envelope 9.6 m above "
                 "the deck with leather bands, fins and rope rigging; propeller astern. Origin = deck "
                 "amidships, bow +X. Port rail (-Z) open: board from a gangplank there."),
        pad=(24.0, 8.0),
        near_end=180.0,
        root_meta={"radius": 14.0})
    t = OUT / "skyboat.tscn"
    t.write_text(t.read_text().replace(f"{lmkit.RES}/landmark.gd", "res://assets/shared/prefabs/landmarks/landmark.gd"))


if __name__ == "__main__":
    build()
