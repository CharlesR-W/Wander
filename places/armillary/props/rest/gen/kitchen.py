from coffee import *
from beds import shirt
LIB = "res://assets/library/models/"
def plate(m, r=.12, mat="white", lip="rim"):
    m.lathe(mat, [(0, .002), (r * .55, .002), (r * .6, 0), (r * .64, .003), (r, .016), (r + .0015, .018), (r - .001, .0195), (r * .66, .007), (r * .58, .005), (0, .005)], sides=44)
    if lip: m.tube(lip, arc((0, .0183, 0), r, 0, 360, 45, "xz")[:-1], .0016, 5, True)
def bowl(m, r=.075, h=.055, fill=None, lv=.6):
    m.lathe("white", [(0, .003), (r * .45, .003), (r * .5, 0), (r * .55, .004), (r * .85, h * .5), (r, h), (r - .003, h + .001), (r * .82, h * .5), (r * .5, .009), (0, .008)], sides=40); m.tube("rim", arc((0, h, 0), r - .001, 0, 360, 41, "xz")[:-1], .0017, 5, True)
    if fill: q = r * (.55 + .36 * lv); m.lathe(fill, [(q, h * lv), (0, h * lv)], sides=32)
def knife(m, pos, yaw=0, L=.21, mat="nickel", h="bakelite", t=0):
    with m.at(pos, (t, yaw, 0)): m.box(h, (-L * .30, .005, 0), (L * .40, .009, .015), .003); m.slab(mat, [(-L * .10, -.009), (L * .40, -.010), (L * .5, .002), (L * .44, .009), (-L * .10, .009)], .0035, .0055, .0004)
def fork(m, pos, yaw=0):
    with m.at(pos, (0, yaw, 0)): m.tube("nickel", [(-.09, .003, 0), (.02, .006, 0), (.045, .003, 0)], [.0045, .002, .004], 6, flat=.5); m.box("nickel", (.053, .0035, 0), (.014, .002, .020), .0008); [m.tube("nickel", [(.058, .0035, z), (.095, .005, z)], [.0015, .0009], 5) for z in np.linspace(-.0085, .0085, 4)]
def pot(m, r, h, mat="copper", handle_=None, lid=False, inner="alu", fill=None):
    """saucepan: handle +x when handle_ = length"""
    m.lathe(mat, [(0, 0), (r - .006, 0), (r, .006), (r, h), (r + .003, h + .003)], sides=44); m.lathe(inner, [(r + .002, h + .0035), (r - .003, h), (r - .003, .006), (0, .004)], sides=44)
    if fill: m.lathe(fill, [(r - .0035, h * .7), (0, h * .7)], sides=32)
    if handle_: m.tube("iron", spline([(r - .001, h * .72, 0), (r + .03, h * .78, 0), (r + handle_, h * .98, 0)], 12), np.linspace(.008, .0105, 12), 8, flat=.5); m.tube("iron", arc((r + handle_, h * .98, 0), .010, 0, 360, 13, "xy")[:-1], .003, 5, True); [m.ell("copper", (r + .003, h * y, z), (.003, .004, .004), n=6) for y in (.62, .82) for z in (-.01, .01)]
    else:
        for s in (-1, 1): m.tube("iron", spline([(s * r, h * .8, -.03), (s * (r + .028), h * .84, -.022), (s * (r + .028), h * .84, .022), (s * r, h * .8, .03)], 12), .005, 7)
    if lid: m.lathe(mat, [(r + .004, h + .003), (r + .004, h + .006), (r * .9, h + .014), (.012, h + .022)], sides=44); m.lathe("iron", [(.006, h + .02), (.006, h + .032), (.015, h + .038), (.012, h + .046), (0, h + .047)], sides=16)
def ladle(m, L=.30, r=.036): m.tube("nickel", spline([(0, 0, 0), (.006, .012, 0), (0, .02, 0), (0, .01, 0), (0, -L, 0), (.006, -L - .02, .004)], 26), .0035, 7); m.ell("nickel", (.006, -L - .022, .035), (r, r * .8, r), (20, 0, 0), 12, -90, 0); m.ell("nickel", (.006, -L - .0225, .035), (r * .95, r * .75, r * .95), (20, 0, 0), 12, -90, 0)
SEQ = ["s_white", "s_lentil", "s_oat", "s_green", "s_white", "s_white", "s_oat", "s_dark", "s_white", "s_lentil", "butter", "s_dark", "s_dark", "s_dark", "s_green", "s_dark", "s_lemon", "s_lemon", "jam", "coffee", "jam", "s_oat", "butter", "s_lentil"]
def jar(m, k, r=.048, h=.15, lv=.7, lid="cork", yaw=0, lab=True):
    """k = label index in jar_labels (see make_mats.JARS)"""
    with m.at((0, 0, 0), (0, yaw, 0)):
        m.lathe("glass", [(0, .003), (r * .9, .003), (r * .96, .001), (r, .007), (r, h * .80), (r * .92, h * .88), (r * .78, h * .92), (r * .78, h * .97), (r * .82, h * .98)], sides=36); m.lathe(SEQ[k], [(0, .005), (r * .90, .005), (r * .965, .010), (r * .965, h * .8 * lv), (r * .5, h * .8 * lv + .004), (0, h * .8 * lv + .002)], sides=30)
        if lid == "cork": m.lathe("cork", [(r * .75, h * .93), (r * .80, h * 1.06), (r * .76, h * 1.09), (0, h * 1.09)], sides=24)
        elif lid == "cloth": m.lathe("c_linen", [(r * 1.02, h * .84), (r * .95, h * .9), (r * .84, h * .95), (r * .84, h * .985), (r * .74, h), (0, h * 1.01)], sides=28); m.tube("rope", arc((0, h * .93, 0), r * .86, 0, 360, 29, "xz")[:-1], .0016, 5, True)
        elif lid == "metal": m.lathe("nickel", [(r * .86, h * .9), (r * .87, h * 1.02), (r * .84, h * 1.035), (0, h * 1.035)], sides=32)
        if lab:
            u, v = k % 6 / 6, k // 6 / 4; w = min(.062, r * 1.35); n = 9; P, U = [], []
            for a in (1, 0):
                for q in np.linspace(-.5, .5, n): t = q * w / r; P.append(((r + .0006) * math.sin(t), h * .36 + a * w, (r + .0006) * math.cos(t))); U.append((u + (q + .5) / 6, v + (1 - a) / 4))
            m.add("jar_labels", P, grid(2, n)[:, [0, 2, 1]], U)
def loaf(m):
    """round-topped loaf, cut face +x, .26 long with one slice off"""
    n = 30; xs = np.linspace(-.13, .07, 16); P = []
    sec = lambda s: [(.058 * s * np.sign(math.cos(a)) * abs(math.cos(a)) ** .7, .012 * (1 - s) + .048 * s + (.062 if math.sin(a) > 0 else .048) * s * np.sign(math.sin(a)) * abs(math.sin(a)) ** (.8 if math.sin(a) > 0 else .35)) for a in np.linspace(0, 2 * np.pi, n)]
    for x in xs: s = math.sqrt(max(1 - ((-x - .07) / .0605) ** 2, 0)) ** .6 if x < -.07 else 1; s = max(s, .02) * (1 + .012 * math.sin(x * 90)); P += [(x, y, z) for z, y in sec(s)]
    P = np.array(P); m.add("crust", P, grid(16, n), np.stack([P[:, 0] + P[:, 1], P[:, 2]], 1)); c = sec(1); Q = [(.07, .05, 0)] + [(.07, y, z) for z, y in c]; f = [(0, i, i + 1) for i in range(1, n)]; m.add("crumb", Q, [t[::-1] for t in f], [(q[1], q[2]) for q in Q]); 
def slice_(m, pos, rot, butter=False):
    with m.at(pos, rot):
        n = 30; o = [(.054 * np.sign(math.cos(a)) * abs(math.cos(a)) ** .7, (.058 if math.sin(a) > 0 else .046) * np.sign(math.sin(a)) * abs(math.sin(a)) ** (.8 if math.sin(a) > 0 else .35)) for a in np.linspace(0, 2 * np.pi, n)[:-1]]; m.slab("crust", o, 0, .012, .001); m.slab("crumb", [(a * .94, b * .94) for a, b in o], .0005, .0128, .0005)
        if butter: m.slab("butter", [(a * .8, b * .78 + .003 * math.sin(a * 200)) for a, b in o], .012, .0145, .001)
def sock(m, mat="c_oat", L=.30):
    q = spline([(0, 0, .010), (.002, -L * .5, .014), (0, -L * .85, .014), (.03, -L, .016), (.11, -L * 1.06, .016), (.145, -L * 1.06, .014)], 26); m.tube(mat, q, [.0125 if i < 14 else .0120 - .0002 * (i - 14) for i in range(25)] + [.007], 14, flat=2.9); m.tube(mat, [(0, .012, .010), (0, -.04, .012)], .0145, 14, flat=2.7); m.ell(mat, q[-1], (.03, .030, .012), n=8)
def hang_towel(m, mat="c_towel", w=.40, a=.36, b=.28, t=.004):
    """towel over a rail at the local origin (rail along x, radius .012)"""
    v = np.linspace(-b, a, 34); P, U = [], []
    for s in v:
        r = .0155; L = r * math.pi
        if s < -L / 2: y, z = s + L / 2, -r
        elif s > L / 2: y, z = -(s - L / 2), r
        else: y, z = r * math.cos(s / r), r * math.sin(s / r)
        for x in np.linspace(-w / 2, w / 2, 26): f = max(-y, 0) * .05 * math.sin(x * 42 + 1) ; P.append((x * (1 - max(-y, 0) * .12), y - .004 * abs(math.sin(x * 9)) * (y < 0), z + (f + max(-y, 0) * .03) * (1 if z > 0 else -.15))); U.append((x, s * .75 / (a + b) + .0))
    m.add(mat, P, grid(34, 26), U)

def kitchen_range():
    p = Prop("kitchen_range"); m = p.m; W, D, H = 1.06, .62, .84; Z = D / 2
    m.bx("iron", (-W / 2 + .03, 0, -Z), (W / 2 - .03, .08, Z - .05)); m.bx("enamel", (-W / 2, .08, -Z), (W / 2, H - .035, Z - .03), .012); m.bx("iron", (-W / 2 - .012, H - .035, -Z), (W / 2 + .012, H, Z), .006)
    for x0, x1, y0, y1, mt in ((-.50, -.19, .42, .76, "enamel"), (-.50, -.19, .12, .39, "enamel"), (-.15, .50, .42, .76, "enamel"), (-.15, .50, .12, .39, "enamel")):
        m.bx("iron", (x0 - .008, y0 - .008, Z - .031), (x1 + .008, y1 + .008, Z - .026), 0); m.bx(mt, (x0, y0, Z - .03), (x1, y1, Z - .006), .008); [m.cyl("nickel", .008, y - .025, y + .025, (x0 + .006, 0, Z - .004)) for y in (y0 + .06, y1 - .06)]
        m.box("nickel", (x1 - .045, (y0 + y1) / 2, Z + .002), (.030, .060, .010), .003); m.tube("nickel", spline([(x1 - .045, (y0 + y1) / 2, Z + .005), (x1 - .05, (y0 + y1) / 2, Z + .03), (x1 - .13, (y0 + y1) / 2 - .004, Z + .034)], 12), np.linspace(.006, .010, 12), 9)
    m.bx("rubber", (-.44, .50, Z - .008), (-.30, .60, Z - .004), 0); m.bx("ember", (-.435, .505, Z - .0045), (-.305, .545, Z - .0035), 0); [m.bx("iron", (x - .004, .50, Z - .006), (x + .004, .60, Z + .004), .001) for x in np.linspace(-.44, -.30, 7)]
    m.lathe("white", [(.036, .003), (0, .003)], (.10, .64, Z - .006), "z", 28); m.lathe("brass", [(.040, 0), (.042, .006), (.036, .007)], (.10, .64, Z - .006), "z", 28); m.box("redwood", (.104, .648, Z - .0015), (.004, .034, .001), 0, (0, 0, -20)); p.text("SLOW   QUICK", (.10, .625, Z - .0025), (0, 0, 0), .008, font="IBMPlexSansCondensed-SemiBold.ttf"); m.quad("paper", (-.055, .705, Z - .0055), .12, .042); p.text("runs hot\nback left", (-.055, .705, Z - .005), (0, 0, 0), .019)
    for x, r in ((-.34, .115), (-.04, .10)): m.lathe("iron", [(r + .01, H), (r + .008, H + .004), (r, H + .004), (r - .002, H + .001), (r * .55, H + .001), (r * .55 - .003, H + .003), (0, H + .003)], (x, 0, -.02), sides=44)
    for a, b in (((-W / 2 + .01, .045, -Z + .05), (-W / 2 + .01, .045, Z - .012)), ((-W / 2 + .01, .045, Z - .012), (W / 2 - .01, .045, Z - .012)), ((W / 2 - .01, .045, Z - .012), (W / 2 - .01, .045, -Z + .05))): m.tube("brass", [V(*a) + V(0, H, 0), V(*b) + V(0, H, 0)], .007, 9)
    for x in (-W / 2 + .01, 0, W / 2 - .01): m.tube("brass", [(x, H, Z - .012), (x, H + .05, Z - .012)], .006, 8); m.ell("brass", (x, H + .052, Z - .012), .009, n=8)
    ry = H - .10; m.tube("brass", [(-W / 2 - .01, ry, Z + .055), (W / 2 + .01, ry, Z + .055)], .012, 12); [m.tube("brass", [(x, ry, Z - .03), (x, ry, Z + .055)], .009, 9) for x in (-W / 2 + .03, W / 2 - .03)]
    with m.at((-.34, ry, Z + .055)): hang_towel(m, w=.26, a=.33)
    for x, y in ((.28, 0), (.36, 4)):                 # socks airing on the rail
        with m.at((x, ry - .01, Z + .071), (0, 14 + y * 3, y)): sock(m, "c_navy" if y == 0 else "c_navy")
        m.box("deal", (x, ry + .012, Z + .070), (.010, .05, .016), .002)
    m.lathe("iron", [(.095, H), (.095, H + .02), (.075, H + .05), (.070, H + .06)], (.36, 0, -.14), sides=32); m.tube("rib", [(.36, H + .05, -.14), (.36, 2.9, -.14)], .068, 28, caps=False); [m.lathe("rib", [(.069, y), (.074, y + .005), (.074, y + .035), (.069, y + .04)], (.36, 0, -.14), sides=28) for y in (1.25, 2.05)]; m.tube("brass", [(.30, 1.15, -.10), (.22, 1.15, -.05)], .005, 8); m.ell("brass", (.215, 1.15, -.047), .013, n=8); m.bx("enamel", (-W / 2, H, -Z), (W / 2, H + .42, -Z + .014), .003)
    with m.at((-.34, H + .003, -.02), (0, 150, 0)): kettle(m)
    with m.at((-.04, H + .003, -.02), (0, -38, 0)): pot(m, .088, .085, "white", .15, fill="s_lentil", inner="white")
    m.tube("oakh", [(-.06, H + .06, .03), (.06, H + .135, -.09)], .006, 7); [m.ell("s_green", (-.04 + a, H + .063, -.02 + b), (.010, .003, .007), (0, a * 3000, 0), 6) for a, b in ((.02, .03), (-.03, .01), (.01, -.04), (-.01, .05))]
    p.glow((-.37, .55, Z + .12), .07, .9, (1, .45, .2)); p.solid((0, .42, 0), (W, .84, D)); p.solid((.36, 1.9, -.14), (.15, 2, .15)); p.save("Solid range: fiddle rails so nothing slides, socks airing, lentils on")
def kitchen_sink():
    p = Prop("kitchen_sink"); m = p.m; W, D, H = 1.50, .58, .90; xs = panel_front(m, W, H - .04, D / 2 - .01, n=4); [pull(m, x, .74, D / 2 - .027) for x in xs]; m.bx("green", (-W / 2, .07, -D / 2), (W / 2, H - .22, D / 2 - .035), 0)
    for x in (-1, 1): m.bx("green", (x * W / 2, .07, -D / 2), (x * (W / 2 - .02), H - .04, D / 2 - .01))
    sx = .28; a, b = sx - .33, sx + .33; z0, z1 = -.20, .265
    m.bx("oakh", (-W / 2 - .01, H - .04, -D / 2), (a, H, D / 2 + .01), .005); m.bx("oakh", (b, H - .04, -D / 2), (W / 2 + .01, H, D / 2 + .01), .005); m.bx("oakh", (a, H - .04, -D / 2), (b, H, z0), .003)
    t = .028; h2 = H - .012; m.bx("white", (a, h2 - .23, z1 - t), (b, h2, z1 + .03), .012); m.bx("white", (a, h2 - .23, z0), (b, h2, z0 + t), .010); m.bx("white", (a, h2 - .23, z0), (a + t, h2, z1 + .02), .010); m.bx("white", (b - t, h2 - .23, z0), (b, h2, z1 + .02), .010); m.bx("white", (a, h2 - .24, z0), (b, h2 - .20, z1), .002); m.lathe("brass", [(.024, h2 - .1985), (.016, h2 - .1995), (0, h2 - .1995)], (sx, 0, .03), sides=20)
    for k in range(9): m.box("oakv", (-.60 + k * .055, H + .0005, .02), (.006, .002, .44), 0)
    for s in (-1, 1): x = sx + s * .09; m.cyl("brass", .019, H, H + .01, (x, 0, -.245)); m.tube("brass", [(x, H, -.245), (x, H + .13, -.245)], .011, 11); m.lathe("brass", [(.016, H + .10), (.018, H + .12), (.012, H + .14), (.005, H + .165), (0, H + .165)], (x, 0, -.245), sides=16); m.tube("brass", [(x - .035, H + .158, -.245), (x + .035, H + .158, -.245)], .0055, 8); m.tube("brass", [(x, H + .158, -.28), (x, H + .158, -.21)], .0055, 8)
    m.tube("brass", [(sx - .09, H + .11, -.245), (sx + .09, H + .11, -.245)], .010, 10); m.tube("brass", spline([(sx, H + .11, -.245), (sx, H + .27, -.245), (sx, H + .31, -.19), (sx, H + .29, -.13), (sx, H + .25, -.125)], 24), .0105, 11)
    with m.at((sx - .10, h2 - .198, .05), (0, 30, 0)): pot(m, .10, .07, "iron", .16, fill=None, inner="iron")
    with m.at((sx + .17, h2 - .165, .10), (52, 20, 0)): plate(m, .10)
    m.soft("butter", (-.02, H + .012, -.24), (.07, .024, .045), .010); m.tube("oakh", [(.66, H + .012, -.02), (.66, H + .02, .13)], .009, 9); m.ell("rope", (.66, H + .016, -.045), (.026, .016, .034), n=10)
    cup(m, -.47, H + .002, .14, 200, 0, drip=False); m.lathe("nickel", [(0, .002), (.03, .002), (.036, .05), (.038, .09), (.036, .09), (.034, .05), (0, .006)], (-.16, H, -.16), sides=24); [m.tube("nickel" if k % 2 else "oakh", [(-.16 + .01 * k - .01, H + .01, -.16), (-.18 + .035 * k, H + .19, -.17 + .01 * k)], .003, 6) for k in range(4)]
    # plate rack on the wall, one slot empty: that plate is on the table
    rw, y0, y1, z = .66, H + .42, H + .78, -D / 2 + .13; cx = -.38
    for s in (-1, 1): m.bx("oakv", (cx + s * rw / 2 - .009, y0 - .03, -D / 2), (cx + s * rw / 2 + .009, y1 + .04, -D / 2 + .25), .004)
    for y, zz in ((y0, z - .07), (y0, z + .07), (y1, z + .02), (y1, z - .11)): m.box("oakh", (cx, y, zz), (rw, .020, .020), .004)
    m.bx("oakh", (cx - rw / 2, y1 + .04, -D / 2), (cx + rw / 2, y1 + .058, -D / 2 + .25), .004); m.tube("brass", [(cx - rw / 2, y1 + .09, -D / 2 + .24), (cx + rw / 2, y1 + .09, -D / 2 + .24)], .004, 6)
    for k in range(9): x = cx - rw / 2 + .065 + k * .066; [m.tube("oakv", [(x - .033, y0, zz), (x - .033, y1, zz - .045)], .0055, 7) for zz in (z + .065, z - .068)]
    for k in range(8):
        if k == 5: continue
        with m.at((cx - rw / 2 + .060 + k * .066, y0 + .120, z - .01), (0, 0, 84)): plate(m, .118 if k < 6 else .09)
    for k, x in enumerate((-.24, -.12, .02)):
        with m.at((cx + x, y1 + .058, -D / 2 + .12), (180 if k < 2 else 0, 0, 0)):
            with m.at((0, -.056 if k < 2 else 0, 0)): bowl(m)
    px = cx + .22; tin(m, px, y1 + .058, -D / 2 + .12, "tin_milk", .038, .10, 10, open_=True); m.lathe("coffee", [(.036, .09), (0, .092)], (px, y1 + .058, -D / 2 + .12), sides=20); g = np.random.default_rng(5); st = spline([(px, y1 + .14, -D / 2 + .12), (px + .004, y1 + .22, -D / 2 + .125), (px - .006, y1 + .31, -D / 2 + .13)], 12); m.tube("s_green", st, .0018, 5)
    for k in range(9):                                # a lemon pip that took
        b = st[3 + k]; a = k * 2.4; d = V(math.cos(a), .35, math.sin(a)) * (.055 - .003 * k); n = V(-math.sin(a), 0, math.cos(a)) * .013; P = [b, b + d * .5 + n, b + d, b + d * .5 - n, b + d * .5 - V(0, .002, 0)]; m.add("leaf", P, [(0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)])
    p.text("pip, Nov. 3rd", (px, y1 + .09, -D / 2 + .1592), (0, 0, 0), .0105); m.quad("paper", (px, y1 + .09, -D / 2 + .1586), .055, .018)
    m.quad("paper", (.34, H + .62, -D / 2 + .006), .17, .235, (0, 0, -1.5)); [m.ell("brass", (.34 + s, H + .728, -D / 2 + .007), (.004, .004, .003), n=6) for s in (0,)]; p.text("WASHING UP\nMon    me\nTue    me\nWed   me\nThu    me (2nd warning)\nFri     me\nSat    me, late\nSun   me", (.262, H + .615, -D / 2 + .0068), (0, 0, -1.5), .019, align=0)
    p.solid((0, .45, 0), (W, .9, D)); p.save("Sink, drainer and plate rack, with a washing-up rota for one")
def kitchen_worktop():
    p = Prop("kitchen_worktop"); m = p.m; W, D, H = 1.30, .58, .90; m.bx("oakh", (-W / 2 - .01, H - .04, -D / 2), (W / 2 + .01, H, D / 2 + .01), .005); m.bx("green", (-W / 2, .07, -D / 2), (W / 2, H - .04, D / 2 - .035), 0); xs = panel_front(m, W, H - .22, D / 2 - .01, n=3); [pull(m, x, .58, D / 2 - .027) for x in xs]
    for k in range(3): x = (k - 1) * W / 3; m.box("green", (x, H - .13, D / 2 - .022), (W / 3 - .012, .155, .024), .005); pull(m, x, H - .125, D / 2 - .010, .08); m.quad("paper", (x, H - .088, D / 2 - .0094), .07, .018); p.text(["KNIVES, SHARP", "KNIVES, NOT", "STRING"][k], (x, H - .088, D / 2 - .0089), (0, 0, 0), .0105, font="IBMPlexSansCondensed-SemiBold.ttf")
    p.inst("Board", LIB + "wooden_cutting_board/wooden_cutting_board.gltf", (-.22, H, .05), (0, 8, 0)); by = H + .034
    with m.at((-.25, by, .03), (0, 14, 0)): loaf(m)
    slice_(m, (-.105, by, .06), (0, 30, 0)); knife(m, (-.17, by, .145), 8, .34, h="oakh"); g = np.random.default_rng(1); [m.box("crumb", (-.15 + g.normal(0, .06), by + .001, .08 + g.normal(0, .035)), (.003, .002, .003), 0, (0, g.uniform(0, 90), 0)) for _ in range(40)]
    with m.at((.13, H, .10), (0, -12, 0)): m.box("white", (0, .006, 0), (.16, .012, .10), .004); m.soft("butter", (-.01, .030, 0), (.10, .036, .058), .005); m.box("butter", (.052, .016, .012), (.012, .008, .03), .003)
    knife(m, (.12, H + .004, .185), -6, .19)
    with m.at((.28, H, .03)): jar(m, 18, .040, .105, .5, None, -10)
    spoon(m, (.345, H, .10), 50); m.lathe("nickel", [(.0335, 0), (.034, .012), (0, .0125)], (.36, H, -.01), sides=28)
    with m.at((.50, H, -.05)): jar(m, 21, .055, .19, .78, "cloth", -14); m.tube("redwood", arc((0, .085, 0), .0558, 0, 360, 37, "xz")[:-1], .0018, 5, True)
    for x, z, r in ((-.50, -.02, 20), (-.57, .07, 140), (-.48, .09, 250)): p.inst("Onion", LIB + "yellow_onion/yellow_onion.gltf", (x, H, z), (0, r, 0))
    for x, z, r in ((.50, .15, 20), (.56, .10, 130)): p.inst("Lemon", LIB + "lemon/lemon.gltf", (x, H + .035, z), (0, r, 20), .7)
    p.solid((0, .45, 0), (W, .9, D)); p.save("Worktop: bread and knife, butter, the marmalade open, a starter under cloth")
def kitchen_shelves():
    p = Prop("kitchen_shelves"); m = p.m; W, D = 1.24, .17; g = np.random.default_rng(6); Y = [1.38, 1.66, 1.94]
    for x in (-1, 1): m.bx("oakv", (x * W / 2, 1.30, -.085), (x * (W / 2 - .02), 2.20, .085), .004)
    for y in Y + [2.18]: m.bx("oakh", (-W / 2 + .02, y - .022, -.085), (W / 2 - .02, y, .085), .003)
    for y in Y: m.tube("brass", [(-W / 2 + .02, y + .045, .080), (W / 2 - .02, y + .045, .080)], .0035, 7); m.quad("paper", (0, y - .011, .0856), .001, .001)
    rows = [[(8, .056, .19, "metal"), (4, .050, .17, "metal"), (0, .050, .17, "cork"), (1, .046, .15, "cork"), (2, .054, .18, "metal"), (3, .046, .15, "cork"), (6, .048, .16, "cork"), (9, .050, .17, "cork"), (7, .042, .13, "cork"), (5, .040, .11, "cork")],
            [(18, .040, .12, "cloth"), (18, .040, .12, "cloth"), (18, .040, .12, "cloth"), (19, .040, .12, "cloth"), (16, .050, .17, "metal"), (17, .050, .17, "metal"), (20, .042, .13, "metal"), (22, .036, .10, "metal"), (10, .050, .17, "metal"), (11, .050, .15, "metal")],
            [(k, .027, .088, "cork") for k in (12, 13, 14, 15, 23, 12)]]
    for y, R in zip(Y, rows):
        tot = sum(2 * r for _, r, _, _ in R); w = W - .09 if len(R) > 7 else .42; gap = (w - tot) / (len(R) - 1); x = -W / 2 + .035
        for k, r, h, l in R:
            x += r
            with m.at((x, y, g.normal(0, .004))): jar(m, k, r, h, .2 if k == 11 else .97 if k == 10 else g.uniform(.35, .95), l, g.normal(0, 7))
            x += r + gap
    y = Y[2]; tin(m, .00, y, 0, "tin_tomato", .040, .11, 4); tin(m, .088, y, 0, "tin_tomato", .040, .11, -9); tin(m, .045, y + .11, 0, "tin_tomato", .040, .11, 12); tin(m, .19, y, 0, "tin_milk", .037, .09, 0); tin(m, .27, y, 0, "tin_milk", .037, .09, -14); tin(m, .375, y, 0, "tin_biscuit", .055, .13, 6); tin(m, .50, y, 0, "tin_coffee_b", .05, .13, -8); p.solid((0, 1.75, 0), (W, .9, D)); p.save("Jar shelves with fiddle rails; marmalade numbered by batch")
def kitchen_pans():
    p = Prop("kitchen_pans"); m = p.m; W = 1.32; y = 1.98; m.bx("oakh", (-W / 2, y - .05, -.05), (W / 2, y + .05, -.030), .004); [m.ell("brass", (x, y, -.029), (.007, .007, .003), n=8) for x in (-.52, -.18, .18, .52)]; m.tube("brass", [(-W / 2 + .03, y - .02, .02), (W / 2 - .03, y - .02, .02)], .009, 10); [m.tube("brass", [(x, y - .02, -.03), (x, y - .02, .02)], .007, 8) for x in (-W / 2 + .05, 0, W / 2 - .05)]
    x = -.53
    for k, (r, L, mt) in enumerate(((.125, .18, "iron"), (.105, .17, "copper"), (.088, .15, "copper"), (.088, .15, "gone"), (.070, .13, "copper"), (.055, .11, "copper"))):
        cy = y - .055 - L - r; out = [(x + (r + .008) * math.sin(a), cy + (r + .008) * math.cos(a), -.048) for a in np.linspace(.14, 2 * np.pi - .14, 50)]; o = [(x + .014, cy + r + L - .01, -.048)] + out + [(x - .014, cy + r + L - .01, -.048)]; m.tube("green", o, .006, 5, True, flat=.3)      # every pan has its outline painted on the wall
        m.tube("nickel", spline([(x, y - .008, .020), (x, y - .03, .036), (x, y - .06, .030), (x, y - .062, .020)], 12), .0028, 6)
        if mt != "gone":
            with m.at((x, cy, .050 if mt == "iron" else .075), (-90, 0, 0)):
                with m.at((0, 0, 0), (0, -90, 0)): pot(m, r, .035 if mt == "iron" else .06, mt, L, inner="alu" if mt == "copper" else "iron")
        x += r + [.105, .088, .088, .070, .055, 0][k] + .018
    for k, x2 in enumerate((.535, .605)):
        with m.at((x2, y - .035, .032)): ladle(m, .24 + .03 * k, .030) if k == 0 else (m.tube("nickel", [(0, 0, 0), (0, -.22, 0)], .0035, 7), m.ell("nickel", (0, -.27, 0), (.036, .05, .003), n=10))
    p.save("Pans by size, each with its outline painted on the wall; one is on the range")
def napkin(m): m.soft("c_towel", (0, .006, 0), (.085, .012, .17), .006, seed=2)
def kitchen_table():
    p = Prop("kitchen_table"); m = p.m; W, D, H = 1.04, .76, .75; table(m, W, D, H)
    w2, d2 = .74, .60; nc, nr = 30, 24; U, Q = np.meshgrid(np.linspace(-w2 / 2, w2 / 2, nc), np.linspace(-.28, .5, nr)); z = np.where(Q > D / 2 - .0, D / 2 + .004 + .004 * np.sin(U * 30), Q); y = np.where(Q > D / 2, H - (Q - D / 2), H) + .0025 + .0012 * np.sin(U * 21 + Q * 9); m.add("c_cloth", np.stack([U, y, z], 2).reshape(-1, 3), grid(nr, nc)[:, [0, 2, 1]], np.stack([U, Q], 2).reshape(-1, 2))
    T = H + .004
    with m.at((0, T, .16)): plate(m, .122); m.tube("s_dark", spline([(-.03, .0075, .02), (0, .0075, .04), (.04, .0075, .01)], 8), .002, 4)
    slice_(m, (-.01, T + .0075, .165), (0, 24, 0), True); m.ell("s_dark", (-.056, T + .010, .21), (.006, .003, .004), n=6); fork(m, (-.165, T, .165), 91 + 180); knife(m, (.160, T, .165), 88, .20)
    with m.at((-.24, T, .15), (0, 3, 0)): napkin(m); m.lathe("nickel", [(.022, -.014), (.0235, 0), (.022, .014)], (0, .016, 0), "z", 24)
    with m.at((-.20, T, -.06), (0, 0, 0)): bowl(m, .075, .055, "s_lentil"); spoon(m, (.045, .055, .02), 24)
    cup(m, .215, T, .02, -20, .7); ring(m, .29, T, .10)
    with m.at((.115, T, -.165), (0, 62, 0)): percolator(m)
    # the book, stood open against the pot, held by the salt and a fork's width of string
    p.book("open", (-.015, T + .098, -.055), (60, -7, 0), (.135, .032, .20), 33, TX + "pages_novel.jpg", split=.56); m.box("oakh", (-.015, T + .006, .012), (.24, .012, .016), .003, (0, -7, 0))
    m.lathe("white", [(0, 0), (.020, 0), (.022, .01), (.016, .045), (.017, .06), (.010, .068), (0, .069)], (.25, T, -.13), sides=20); m.lathe("redwood", [(0, 0), (.021, 0), (.018, .02), (.012, .045), (.019, .065), (.012, .085), (0, .088)], (.30, T, -.15), sides=20)
    with m.at((-.36, T, -.18), (0, 20, 0)): jar(m, 19, .040, .105, .8, "cloth")
    with m.at((.16, 0, .72), (0, 180 - 28, 0)): chair(m, cushion="c_madder")
    p.solid((0, .38, 0), (W, .76, D)); p.solid((.16, .45, .72), (.44, .9, .46), (0, -28, 0)); p.save("Laid for one, the book stood against the coffee pot, the only chair pulled out")
def rest_washing_line():
    p = Prop("rest_washing_line"); m = p.m; y = 2.12; X = 1.25; pts = spline([(-X, y + .05, 0), (-.5, y - .012, 0), (.5, y - .012, 0), (X, y + .05, 0)], 40); m.tube("rope", pts, .004, 6)
    for s in (-1, 1): m.tube("brass", arc((s * (X + .02), y + .05, 0), .022, 0, 360, 19, "xy")[:-1], .004, 6, True); m.box("brass", (s * (X + .05), y + .05, 0), (.02, .07, .05), .004)
    for k, x in enumerate((-.86, -.38, .10, .58)):
        with m.at((x, y + .004 + .03 * (abs(x) > .7), 0), (0, 52 - 9 * k + 4 * (k % 2), 0)): shirt(m, k == 3, "c_shirt" if k % 2 == 0 else "c_shirt_blue", 10 + k)
    p.text("", (0, 0, 0), (0, 0, 0))
    for k, x in enumerate((-.86, -.38, .10, .58)): m.quad("paper", (x - .0, y - .035, .03), .055, .032, (0, 0, 3 - 2 * k)); p.text(["MON", "TUE", "WED", "THU"][k], (x, y - .035, .0308), (0, 0, 3 - 2 * k), .018, font="IBMPlexSansCondensed-SemiBold.ttf"); m.box("deal", (x, y - .012, .026), (.009, .035, .012), .002)
    p.save("Four dress shirts drying, labelled by day")
def rest_ironing():
    p = Prop("rest_ironing"); m = p.m; H = .86; m.soft("c_linen", (0, H, 0), (1.15, .035, .34), .016); m.soft("c_oat", (0, H - .016, 0), (1.12, .025, .32), .010)
    for s in (-1, 1): m.tube("oakv", [(-.42 * s, .012, s * .15), (.36 * s, H - .03, s * .05)], .016, 9); m.tube("oakh", [(-.42 * s, .016, -.2), (-.42 * s, .016, .2)], .018, 9)
    m.cyl("brass", .012, -.12, .12, (0, .42, 0), "z")
    P, U = [], []
    for v in np.linspace(0, 1, 22):                   # the shirt being ironed, laid over the board
        for u in np.linspace(-1, 1, 40): z = (v - .42) * .75; k = max(abs(z) - .17, 0); P.append((-.02 + u * (.24 + .10 * v) , H + .024 + .007 * abs(math.sin(u * 6 + v * 2)) * (u > .0) - min(k, 1) * .96, np.sign(z) * min(abs(z), .17) + np.sign(z) * .010 * (k > 0) + .012 * math.sin(u * 9) * min(k * 4, 1))); U.append((u * .3, v * .75))
    m.add("c_shirt_blue", P, grid(22, 40)[:, [0, 2, 1]], U)
    q = spline([(-.20, H + .031, -.02), (-.34, H + .030, .03), (-.50, H + .030, .05)], 20); m.tube("c_shirt_blue", q, np.linspace(.068, .050, 20), 16, flat=.16); m.tube("c_shirt_blue", [(-.49, H + .031, .05), (-.555, H + .031, .057)], .054, 16, flat=.18); m.ell("white", (-.53, H + .0415, .085), (.005, .0015, .005), n=6)
    with m.at((.40, H + .018, 0), (0, 200, 0)):
        o = [(.085 * (1 - abs(t) ** 2.2) if q > 0 else -.065, t * .046) for q, t in [(1, a) for a in np.linspace(-1, 1, 21)]] + [(-.065, .046), (-.065, -.046)]; m.slab("nickel", o, .008, .020); m.slab("iron", [(a * .9, b * .88) for a, b in o], .020, .046, .006); m.tube("iron", spline([(-.05, .045, 0), (-.05, .085, 0), (.03, .09, 0), (.04, .045, 0)], 16), .005, 7); m.tube("oakh", [(-.045, .093, 0), (.03, .096, 0)], .013, 10); m.tube("iron", [(-.09, .004, .05), (.07, .004, .05), (.10, .004, 0), (.07, .004, -.05), (-.09, .004, -.05)], .004, 6, True)
    cord(m, [(.455, H + .09, .02), (.60, H + .06, .06), (.64, .45, .10), (.50, .05, .22), (.72, .008, .30)], .0035, "c_navy"); p.solid((0, .45, 0), (1.15, .9, .36)); p.save("Ironing, half done")
def rest_birthday():
    p = Prop("rest_birthday"); m = p.m; H = .70; stool(m, .20, H)
    m.lathe("white", [(0, 0), (.055, 0), (.050, .006), (.014, .02), (.012, .07), (.03, .085), (.122, .092), (.124, .098), (0, .098)], (0, H, 0), sides=44); y = H + .098; r, h = .098, .068; a0, a1 = 68, 376
    for mt, rr, hh in (("crust", r, h),): m.lathe(mt, [(rr, .001), (rr, hh)], (0, y, 0), sides=40, a0=a0, a1=a1)
    m.lathe("icing", [(r + .002, h * .74), (r + .005, h * .86), (r + .003, h + .004), (r - .006, h + .009), (0, h + .009)], (0, y, 0), sides=44, a0=a0, a1=a1); [m.tube("icing", [(r * math.cos(a), y + h * .78, r * math.sin(a)), ((r + .003) * math.cos(a), y + h * q, (r + .003) * math.sin(a))], [.006, .0045], 7) for a, q in ((1.6, .45), (2.2, .6), (2.9, .38), (3.6, .55), (4.4, .42), (5.3, .5), (6.1, .55))]
    for a, sg in ((a0, 1), (a1, -1)):
        t = math.radians(a); c, s = math.cos(t), math.sin(t)
        for mt, lo, hi, e in (("crumb", 0, h * .44, 0), ("jam", h * .44, h * .52, .0), ("crumb", h * .52, h, 0), ("icing", h, h + .009, 0)): P = [(0, y + lo, 0), (r * c, y + lo, r * s), (r * c, y + hi, r * s), (0, y + hi, 0)]; f = [(0, 1, 2), (0, 2, 3)]; m.add(mt, P, f if sg < 0 else [q[::-1] for q in f], [(0, lo), (r, lo), (r, hi), (0, hi)])
    m.cyl("white", .0032, y + h + .006, y + h + .050, (-.03, 0, -.02)); m.tube("iron", [(-.03, y + h + .05, -.02), (-.028, y + h + .058, -.02)], .0008, 4)
    for k in range(9): t = math.radians(95 + k * 30); m.ell("redwood", (.078 * math.cos(t), y + h + .013, .078 * math.sin(t)), .0055, n=8)
    with m.at((.14, H, .10), (0, 30, 0)): pass
    m.quad("paper", (-.10, H + .052, .145), .11, .075, (-14, 16, 0)); m.quad("paper", (-.10, H + .052, .128), .11, .075, (14, 196, 0)); p.text("One slice a day.\nNo exceptions.", (-.0998, H + .053, .1458), (-14, 16, 0), .020); matches(m, (.13, H, .11), 30)
    p.solid((0, .4, 0), (.4, .8, .4)); p.save("A small cake, one slice gone, one candle blown out")
def leaf_note(): pass
KITCHEN = [kitchen_range, kitchen_sink, kitchen_worktop, kitchen_shelves, kitchen_pans, kitchen_table, rest_washing_line, rest_ironing, rest_birthday]
