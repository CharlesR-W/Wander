"""Small things shared by the ensembles. Each draws into a Mesh at the current frame, base at y = 0, front +z."""
from kit import *

def cup(m, x, y, z, yaw=40, fill=.25, r=.041, h=.078, body="white", lip="rim", drip=True):
    with m.at((x, y, z), (0, yaw, 0)):
        t = .0018; pr = [(0, .002), (r * .86, .002), (r * .90, 0), (r * .95, .004), (r, .012), (r, h), (r + .0016, h + .0015)]; m.lathe(body, pr, sides=36)
        m.lathe(body, [(r - t, h), (r - t, .012), (r * .9, .005), (0, .005)], sides=36); m.tube(lip, arc((0, h + .001, 0), r, 0, 360, 37, "xz")[:-1], .0019, 6, True)
        m.tube(body, spline([(r - .001, h * .84, 0), (r + .018, h * .84, 0), (r + .027, h * .62, 0), (r + .022, h * .34, 0), (r - .001, h * .20, 0)], 18), .0042, 8, flat=.55)
        if fill: m.lathe("coffee", [(r - t - .0004, .006 + h * .8 * fill), (0, .006 + h * .8 * fill)], sides=30)
        m.lathe("stain", [(r - t - .0004, .009 + h * .8 * min(fill + .28, .95)), (r - t - .0003, .006 + h * .8 * min(fill + .28, .95))], sides=30)
        if drip: m.tube("stain", [(r * .5, h + .001, r * .87), (r * .5 + .0012, h * .7, r * .87 + .0013), (r * .5 + .0012, h * .46, r * .87 + .0013)], [.0022, .0016, .0024], 5)
def ring(m, x, y, z, r=.038): m.lathe("stain", [(r + .002, y + .0006), (r - .0015, y + .0006)], (x, 0, z), sides=30, a0=20, a1=330)
def spoon(m, pos, yaw=0, mat="nickel", L=.13):
    with m.at(pos, (0, yaw, 0)):
        m.tube(mat, [(-L / 2, .003, 0), (0, .006, 0), (L / 2 - .03, .003, 0)], [.0035, .0018, .0022], 6, flat=.5); m.ell(mat, (L / 2 - .013, .004, 0), (.019, .004, .012), n=8)
def pencil(m, pos, yaw=0, L=.165, mat="redwood"):
    with m.at(pos, (0, yaw, 0)): m.cyl(mat, .0036, -L / 2, L / 2 - .018, (0, .0036, 0), "x", 6); m.lathe("deal", [(.0036, L / 2 - .018), (.0008, L / 2 - .002)], (0, .0036, 0), "x", 6); m.lathe("iron", [(.0009, L / 2 - .003), (0, L / 2)], (0, .0036, 0), "x", 5)
def grounds(m, x, y, z, r=.03, seed=1, n=26):
    g = np.random.default_rng(seed)
    m.lathe("beans", [(r, y), (r * .6, y + r * .10), (0, y + r * .18)], (x, 0, z), sides=14)
    for _ in range(n): a, q, s = g.uniform(0, 6.28), r * (1 + abs(g.normal(0, .7))), g.uniform(.0008, .002); m.box("coffee", (x + q * math.cos(a), y + s / 2, z + q * math.sin(a)), (s * 1.6, s, s), 0)
def beans(m, c, r, n=30, seed=1):
    g = np.random.default_rng(seed)
    for _ in range(n):
        a, q = g.uniform(0, 6.28), r * math.sqrt(g.random()); m.ell("beans", (c[0] + q * math.cos(a), c[1] + .003, c[2] + q * math.sin(a)), (.0055, .003, .004), (0, math.degrees(a * 3), 0), 5)
def tin(m, x, y, z, label, r=.052, h=.135, yaw=0, lid="nickel", open_=False):
    with m.at((x, y, z), (0, 90 + yaw, 0)):
        m.lathe(lid, [(0, .001), (r - .002, .001), (r + .001, 0), (r + .001, .003), (r, .004)], sides=32); m.lathe(label, [(r, .004), (r, h - .012)], sides=36, uvw=True)
        m.lathe(lid, [(r, h - .012), (r + .0012, h - .011), (r + .0012, h - .001), (r, h), (r - .006, h), (r - .007, h - .002), (0, h - .002)] if not open_ else [(r, h - .012), (r + .0008, h - .002), (r, h), (r - .001, h - .002), (r - .001, h * .55), (0, h * .55)], sides=32)
def books(m, *a): pass
def soft_ground(m): pass
def cord(m, pts, r=.003, mat="rubber", n=40): m.tube(mat, spline(pts, n), r, 6)

# ---------------------------------------------------------------- lamps
def clip_lamp(p, at, to, rail_r=.011, light=1.3, rng=2.4, green=True, ang=50):
    """small brass reading lamp on a gooseneck; `at` the clamp, `to` the thing being read"""
    m = p.m; at = V(*at); to = V(*to); d = to - at; flat = V(d[0], 0, d[2]); flat /= np.linalg.norm(flat) + 1e-9; head = at + flat * .15 + V(0, .16, 0)
    m.box("brass", at, (.03, .038, .038), .004); m.cyl("brass", .006, .015, .05, at, sides=12); ax = to - head; ax /= np.linalg.norm(ax); m.tube("brass", spline([at + V(0, .03, 0), at + V(0, .13, 0), at + flat * .05 + V(0, .205, 0), head - ax * .03], 24), .0042, 8)
    yaw = math.degrees(math.atan2(-ax[0], -ax[2])); pit = math.degrees(math.asin(ax[1]))
    with m.at(head, (pit, yaw, 0)):                  # local -z = beam
        with m.at((0, 0, 0), (-90, 0, 0)):           # local +y = beam... lathe along the beam
            pr = [(.012, -.035), (.016, -.03), (.017, .01), (.03, .03), (.048, .062), (.052, .085)]; m.lathe("enamelg" if green else "brass", pr, sides=32); m.lathe("white", [(.0505, .085), (.0465, .063), (.028, .032), (.012, .012), (0, .012)], sides=32); m.lathe("brass", [(.052, .083), (.0535, .085), (.0505, .087)], sides=32); m.ell("bulb", (0, .042, 0), .015, n=10)
    p.spot(head + ax * .075, to, light, rng, ang); p.glow(head + ax * .10, .10, 1.3)
def bullseye(m, yaw=0): pass

# ---------------------------------------------------------------- furniture
def crate(m, w=.5, h=.36, d=.38, open_top=True, lining=None, stencil=None, side="+z", gaps=.006):
    """slatted deal crate; stencil = panel index 0-3 on the front"""
    t = .014; n = max(2, round(h / .12)); s = h / n
    for k in range(n):
        y = (k + .5) * s
        for z in (-d / 2 + t / 2, d / 2 - t / 2): m.box("oakh", (0, y, z), (w, s - gaps, t), .002)
        for x in (-w / 2 + t / 2, w / 2 - t / 2): m.box("oakh", (x, y, 0), (t, s - gaps, d - 2 * t), .002)
    for x in (-1, 1):
        for z in (-1, 1): m.box("oakv", (x * (w / 2 - t - .014), h / 2, z * (d / 2 - t - .014)), (.028, h - .01, .028), .002)
        for z in (-1, 1): m.box("nickel", (x * (w / 2 - .012), h - .03, z * (d / 2 + .0006)), (.03, .05, .0014), 0)
    m.box("oakh", (0, .007, 0), (w - .03, .014, d - .03), .002)
    if not open_top: [m.box("oakh", (0, h + .006, -d / 2 + (k + .5) * d / 3), (w + .004, .013, d / 3 - gaps), .002) for k in range(3)]
    if stencil is not None: u, v = stencil % 2 * .5, stencil // 2 * .5; W = min(w * .8, h * 1.7); m.quad("stencil", (0, h * .5, d / 2 + .0012), W, W / 2, uv=(u, v, u + .5, v + .5))
def chair(m, seat_mat="oakh", cushion=None):
    """plain oak kitchen chair, seat .45, faces +z"""
    for x in (-1, 1): m.tube("oakv", [(x * .185, 0, .19), (x * .175, .43, .17)], [.013, .018], 10); m.tube("oakv", spline([(x * .19, 0, -.23), (x * .18, .43, -.18), (x * .185, .70, -.20), (x * .175, .90, -.26)], 16), [.013] * 2 + [.018] * 12 + [.013] * 2, 10); m.tube("oakv", [(x * .183, .17, .182), (x * .186, .2, -.205)], .009, 8)
    m.tube("oakh", [(-.18, .24, .18), (.18, .24, .18)], .009, 8); m.soft("oakh", (0, .445, 0), (.42, .035, .41), .016, dent=.006, seed=2)
    for y, z, h in ((.60, -.19, .035), (.72, -.205, .035), (.855, -.243, .07)): m.slab("oakh", [(x, z - .022 * (1 - (x / .18) ** 2) + k) for k, r in ((-.008, 1), (.008, -1)) for x in np.linspace(-.18, .18, 9)[::r]], y - h / 2, y + h / 2)
    if cushion: m.soft(cushion, (0, .475, .0), (.37, .04, .36), .019, dent=.012, seed=4)
def oak_top(m, w, d, y, t=.032, over=0): m.box("oakh", (0, y - t / 2, 0), (w, t, d), .004)
def table(m, w, d, h=.75, drawer=True):
    oak_top(m, w, d, h)
    for x in (-1, 1):
        for z in (-1, 1): m.box("oakv", (x * (w / 2 - .06), (h - .03) / 2, z * (d / 2 - .06)), (.055, h - .03, .055), .004)
        m.box("oakh", (x * (w / 2 - .055), h - .08, 0), (.02, .09, d - .16), .002)
    for z in (-1, 1): m.box("oakh", (0, h - .08, z * (d / 2 - .055)), (w - .16, .09, .02), .002)
    if drawer: m.box("oakh", (0, h - .08, d / 2 - .043), (.34, .075, .012), .003); m.ell("brass", (0, h - .08, d / 2 - .025), .012, n=8)
def stool(m, r=.16, h=.45):
    m.cyl("oakh", r, h - .03, h, ch=.006)
    for k in range(3): a = k * 2.094 + .5; m.tube("oakv", [(r * 1.05 * math.cos(a), 0, r * 1.05 * math.sin(a)), (r * .6 * math.cos(a), h - .03, r * .6 * math.sin(a))], [.012, .016], 9)
    m.tube("oakv", arc((0, h * .4, 0), r * .86, 0, 360, 25, "xz")[:-1], .006, 6, True)
def panel_front(m, w, h, z, y0=.07, n=3, mat="green", frame=.055):
    """recessed-panel carcase front facing +z at z"""
    m.bx(mat, (-w / 2, y0, z - .03), (w / 2, h, z - .018), 0); pw = (w - frame) / n
    for k in range(n + 1): m.bx(mat, (-w / 2 + k * pw, y0, z - .022), (-w / 2 + k * pw + frame, h, z), .003)
    for a, b in ((y0, y0 + frame), (h - frame, h)): m.bx(mat, (-w / 2, a, z - .022), (w / 2, b, z), .003)
    m.bx("rib", (-w / 2 + .02, 0, z - .07), (w / 2 - .02, y0, z - .055), 0)
    return [-w / 2 + k * pw + frame / 2 + pw / 2 for k in range(n)]
def pull(m, x, y, z, w=.07): m.tube("brass", spline([(x - w / 2, y, z), (x - w / 2, y - .003, z + .018), (x + w / 2, y - .003, z + .018), (x + w / 2, y, z)], 16), .004, 7); [m.cyl("brass", .008, 0, .003, (x + s * w / 2, y, z), "z", 12) for s in (-1, 1)]

# ---------------------------------------------------------------- cloth helpers
def folded(U, Q, n, c, lift=.05):
    """reflect the part of the cloth with n.(u,v) < c back over the rest"""
    n = np.asarray(n, float); n /= np.linalg.norm(n); s = U * n[0] + Q * n[1] - c; f = s < 0
    return np.where(f, U - 2 * s * n[0], U), np.where(f, Q - 2 * s * n[1], Q), np.where(f, lift + .1 * np.minimum(-s, .1), 0)
def top(cl, x, z, r=.07, pc=90):
    P = cl[0]; k = (abs(P[:, 0] - x) < r) & (abs(P[:, 2] - z) < r); return float(np.percentile(P[k, 1], pc)) if k.any() else 0.
def slippers(m, pos, yaw=0, mat="c_plaid", gap=.11, skew=12):
    for s in (-1, 1):
        with m.at(V(*pos) + rotm((0, yaw, 0)) @ V(s * gap / 2, 0, 0 if s < 0 else .03), (0, yaw + s * skew * (1 if s > 0 else .3), 0)):
            o = [(.045 * math.sin(t) * (1.0 if math.cos(t) > 0 else .82), .135 * math.cos(t)) for t in np.linspace(0, 2 * np.pi, 25)[:-1]]; m.slab("leather", o, 0, .009, .002); m.slab("c_cush_ochre", [(a * .96, b * .97) for a, b in o], .009, .016, .002)
            n = 14; t = np.linspace(-1, 1, n); v = np.linspace(0, 1, 9); P = []
            for b in v:                              # toe cap, open toward the heel
                z = .006 + b * .128; w = .045 * math.sqrt(max(1 - (z / .137) ** 2, 0)) + .003; h = .058 * (1 - b ** 2.2) + .012
                P += [(w * math.sin(a * 1.57), .012 + h * max(math.cos(a * 1.57), 0) ** .7, z) for a in t]
            m.add(mat, P, grid(9, n)); m.tube("c_cush_rust", P[:n], .0035, 6)
            b = [(.041 * math.sin(a), .012, .128 * math.cos(a)) for a in np.linspace(1.57, 4.71, 16)]; m.tube(mat, b, .0075, 7)
