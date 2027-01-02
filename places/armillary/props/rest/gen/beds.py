from parts import *
HB = "res://assets/library/models/"
LAMP = "res://places/armillary/parts/lamps/desk_brass.tscn"
TX = RES + "tex/"

def bed_window_ledge():
    p = Prop("bed_window_ledge"); m = p.m; W, D, H = 2.10, .88, .46
    panel_front(m, W, H - .035, D / 2 - .02, n=3); m.bx("oakh", (-W / 2 - .01, H - .035, -D / 2), (W / 2 + .01, H, D / 2), .006)
    for x in (-1, 1): m.bx("green", (x * W / 2, .07, -D / 2), (x * (W / 2 - .02), H - .035, D / 2 - .02))
    m.bx("oakh", (-W / 2, H, -D / 2), (W / 2, H + .075, -D / 2 + .15), .005)                    # sill behind the mattress
    for x in (-.95, 0, .95): m.tube("brass", [(x, H + .075, -D / 2 + .03), (x, .93, -D / 2 + .03)], .008, 8); m.cyl("brass", .018, H + .075, H + .081, (x, 0, -D / 2 + .03))
    m.tube("brass", [(-1.02, .93, -D / 2 + .03), (1.02, .93, -D / 2 + .03)], .011, 12); [m.ell("brass", (x, .93, -D / 2 + .03), .015, n=8) for x in (-1.02, 1.02)]
    my, mz = H + .06, .075; m.soft("c_tick", (0, my, mz), (2.0, .12, .68), .045, dent=.02, seed=1); m.pillow("c_linen", (-.74, H + .19, mz - .02), (.44, .17, .60), (0, 4, -9), .42, 3, piping="c_linen")
    m.pillow("c_cush_green", (-.90, H + .30, mz - .05), (.40, .15, .42), (0, 0, -62), .2, 7)
    S = [sbox((0, my, mz), (2.0, .12, .68), .045), sbox((0, H / 2, 0), (W + .02, H, D), .01), sell((-.74, H + .17, mz), (.24, .09, .31)), sbox((0, H + .03, -D / 2 + .075), (W, .09, .15), .005)]
    def init(U, Q): a, b, h = folded(U, Q, (1, -.34), -.50, .05); return np.stack([a * .86 + .16, H + .17 + h + ruck(a, b, .055, 4, 7, (8, 20)), b * .86 + .15], 1)
    c = drape("ledge", S, 2.2, 1.5, init, sp=.023, seed=3, steps=320, thick=.014, self_d=1.3); m.sheet("c_oat", c, "c_cush_navy", .0035)
    y = top(c, .28, .10, .09); p.book("face_down", (.28, y - .012, .10), (-3, 64, 2), (.125, .024, .19), 11, TX + "pages_novel.jpg", split=.6)
    sy = H + .075; cup(m, -.28, sy, -D / 2 + .09, 130, .35); ring(m, -.43, sy, -D / 2 + .085); p.inst("Binoculars", HB + "binoculars/binoculars.gltf", (.52, sy, -D / 2 + .085), (0, 24, 0))
    clip_lamp(p, (-.55, .93, -D / 2 + .03), (-.1, .62, .12), light=1.5)
    m.quad("paper", (.15, .862, -D / 2 + .047), .085, .115, (-4, 0, 3)); m.tube("rope", [(.15, .915, -D / 2 + .047), (.15, .945, -D / 2 + .03), (.15, .93, -D / 2 + .012)], .0015, 5)
    p.text("Window watch\n02.10 level\n02.40 level\n03.15 a light?\n03.16 me,\n  reflected", (.15, .863, -D / 2 + .0485), (-4, 0, 3), .0155)
    p.solid((0, .3, 0), (W, .6, D)); p.save("A panelled window ledge slept on: back edge goes under the slanted glass")

def drawerfront(m, w, h, z): m.box("oakh", (0, 0, z), (w, h, .018), .003)
def bed_map_chest():
    p = Prop("bed_map_chest"); m = p.m; W, D, H = 2.02, .86, .80
    m.bx("oakv", (-W / 2, .08, -D / 2), (-W / 2 + .03, H - .03, D / 2 - .004)); m.bx("oakv", (W / 2, .08, -D / 2), (W / 2 - .03, H - .03, D / 2 - .004)); m.bx("oakv", (-.015, .08, -D / 2), (.015, H - .03, D / 2 - .004)); m.bx("oakh", (-W / 2 - .015, H - .03, -D / 2), (W / 2 + .015, H, D / 2 + .015), .006)
    m.bx("oakh", (-W / 2 - .008, 0, -D / 2), (W / 2 + .008, .08, D / 2 + .006), .006); m.bx("rubber", (-W / 2 + .03, .08, -D / 2), (W / 2 - .03, H - .03, D / 2 - .30), 0); n = 5; dh = (H - .11) / n; g = np.random.default_rng(2)
    L = ["SHEETS 1-40", "41-80", "SECOND RANGE", "COASTS", "BLANK", "ERRATA", "TRACINGS", "SOUNDINGS", "ROUTES, FAILED", "STAR SHEETS"]
    for s in (-1, 1):
        for k in range(n):
            y = .08 + (k + .5) * dh; x = s * W / 4; out = .30 if (s < 0 and k == n - 1) else (.035 if (s > 0 and k == 1) else 0); z = D / 2 - .004 + out; w = W / 2 - .055
            m.box("oakh", (x, y, z), (w, dh - .008, .020), .003)
            for dx in (-.26, .26): m.lathe("brass", [(.0, .018), (.022, .016), (.030, .004), (.031, 0)], (x + dx, y - .012, z + .010), "z", 16); m.box("brass", (x + dx, y + .010, z + .0115), (.07, .006, .004), .001)
            m.box("brass", (x, y, z + .0105), (.096, .036, .002), .0005); m.quad("paper", (x, y, z + .0122), .086, .027); i = (0 if s < 0 else n) + n - 1 - k
            p.text(L[i], (x, y, z + .0127), (0, 0, 0), .0125, font="IBMPlexSansCondensed-SemiBold.ttf")
            if out > .1:
                m.bx("oakh", (x - w / 2 + .01, y - dh / 2 + .012, D / 2 - .30), (x + w / 2 - .01, y - dh / 2 + .020, z), 0); [m.bx("oakh", (x + q * (w / 2 - .01), y - dh / 2 + .012, D / 2 - .3), (x + q * (w / 2 - .022), y + dh / 2 - .025, z), .001) for q in (-1, 1)]
                dy = y - dh / 2 + .020; dz = D / 2 + .14; m.box("chart", (x + .05, dy + .004, dz - .02), (.62, .006, .24), 0, (0, 2, 0)); dy += .0075
    cup(m, -.76, dy, dz - .01, 200, .12); ring(m, -.655, dy, dz + .03); p.inst("Spectacles", HB + "round_spectacles/round_spectacles.gltf", (-.48, dy + .020, dz + .07), (0, 24, 0)); p.clear("Spectacles", "round_spectacles"); p.inst("AlarmClock", HB + "alarm_clock_01/alarm_clock_01.gltf", (-.25, dy, dz - .03), (0, -18, 0)); p.clear("AlarmClock", "alarm_clock_01")
    m.soft("c_tick", (0, H + .055, -.02), (1.96, .11, .78), .045, dent=.02, seed=5); m.pillow("c_linen", (-.72, H + .175, -.04), (.46, .18, .66), (0, -5, -8), .45, 5, piping="c_linen"); m.pillow("c_linen", (-.80, H + .30, -.02), (.42, .15, .56), (4, 6, -34), .25, 9)
    st = (.48, .0, D / 2 + .30)
    S = [sbox((0, H + .055, -.02), (1.96, .11, .78), .045), sbox((0, H / 2, .02), (W + .03, H, D + .06), .02), sell((-.72, H + .16, -.04), (.25, .09, .34)), sbox((-W / 4, H - .09, D / 2 + .15), (W / 2 - .05, .14, .32), .005), sbox((st[0], .13, st[2]), (.42, .26, .26), .01)]
    def init(U, Q): a, b, h = folded(U, Q, (1, .55), -.44, .06); return np.stack([a * .90 + .22, H + .18 + h + ruck(a, b, .045, 8, 7, (7, 18)), b * .90 + .20], 1)
    c = drape("chest", S, 2.1, 1.65, init, sp=.024, seed=5, steps=330, thick=.011, bend=.12); m.sheet("c_patch", c, "c_shirt_blue", .006)
    with m.at(st):                                   # step stool
        for x in (-.17, .17): m.bx("oakv", (x - .011, 0, -.11), (x + .011, .235, .11))
        m.bx("oakh", (-.21, .235, -.13), (.21, .26, .13), .005); m.bx("oakh", (-.17, .09, -.01), (.17, .13, .01))
    y = top(c, .15, -.12, .10); bk = (.17, y - .008, -.12); p.book("closed", bk, (0, -32, 0), (.15, .034, .215), 5, cover=TX + "book_alpine.jpg")
    with m.at(bk, (0, -32, 0)):                       # the dividers keeping the page
        for a in (-5, 5): m.tube("brass", [(.02, .019, -.06), (.02 + .03, .019, -.145)], .004, 7) if a < 0 else m.tube("brass", [(.05, .021, -.145), (.012, .021, -.05)], .003, 7)
        m.ell("brass", (.052, .020, -.15), .0085, n=8)
    m.tube("brass", [(-W / 2 + .03, H, -D / 2 + .03), (-W / 2 + .03, H + .44, -D / 2 + .03)], .010, 10); m.cyl("brass", .026, H, H + .008, (-W / 2 + .03, 0, -D / 2 + .03)); clip_lamp(p, (-W / 2 + .03, H + .44, -D / 2 + .035), (-.25, H + .1, .15), light=1.6)
    p.solid((0, .45, 0), (W, .9, D)); p.solid((st[0], .13, st[2]), (.42, .26, .26)); p.solid((-W / 4, .70, D / 2 + .15), (W / 2, .2, .32)); p.save("Plan chest as a bed, its top drawer as the bedside table")

def bed_hammock():
    p = Prop("bed_hammock"); m = p.m; X = 1.62; HY = 1.72
    for s in (-1, 1):                                # two ribs it is slung between
        m.bx("rib", (s * X, 0, -.07), (s * (X + .012), 2.35, .07)); m.bx("rib", (s * (X + .012), 0, -.006), (s * (X + .11), 2.35, .006)); m.bx("rib", (s * (X + .11), 0, -.07), (s * (X + .122), 2.35, .07)); m.bx("rib", (s * (X - .004), 0, -.11), (s * (X + .126), .014, .11))
        for y in np.arange(.15, 2.3, .15): [m.ell("rib", (s * (X - .001), y, z), (.005, .008, .008), n=6) for z in (-.05, .05)]
        m.tube("brass", spline([(s * X, HY, 0), (s * (X - .05), HY, 0), (s * (X - .065), HY + .03, 0)], 10), .007, 8); m.cyl("brass", .022, -.004, .004, (s * (X - .004), HY, 0), "x")
        m.tube("brass", arc((s * (X - .075), HY - .012, 0), .022, 0, 360, 21, "xy")[:-1], .004, 7, True)
    L, B = .98, .46; ybar = 1.30; sag = .46
    def surf(x, z): t = np.clip(x / L, -1, 1); return ybar - sag * (1 - t * t) + .14 * (1 - .75 * t * t) * (z / B) ** 2
    u, v = np.meshgrid(np.linspace(-L, L, 46), np.linspace(-1, 1, 20)); b = B * (1 - .16 * (1 - (u / L) ** 2)); z = v * b; y = surf(u, z) + .004 * np.sin(u * 24 + v * 3) * (1 - abs(v))
    m.sheet("c_canvas", (np.stack([u, y, z], 2).reshape(-1, 3), np.stack([u, v * B], 2).reshape(-1, 2), grid(20, 46)[:, [0, 2, 1]], 20, 46), "rope", .006)
    for s in (-1, 1):
        m.tube("oakh", [(s * L, ybar + .14 * .25 * 0 + .012, -B - .05), (s * L, ybar + .012, B + .05)], .015, 10)
        for k in np.linspace(-1, 1, 9): m.tube("rope", spline([(s * L, ybar + .014 + .035 * k * k, k * B), (s * (L + .25), ybar + .16, k * B * .46), (s * (X - .09), HY - .03, k * .004)], 9), .0028, 5)
    S = [lambda q: np.maximum(np.abs(q[:, 1] + .05 - surf(q[:, 0], q[:, 2])) * .86 - .055, np.maximum(np.abs(q[:, 2]) - B * .90, np.abs(q[:, 0]) - L))]
    m.pillow("c_linen", (-.66, surf(-.66, 0) + .10, 0), (.40, .15, .52), (0, 0, -33), .4, 2, piping="c_linen"); S.append(sell((-.66, surf(-.66, 0) + .09, 0), (.2, .08, .26)))
    def init(U, Q): a, bb, h = folded(U, Q, (1, -.25), -.62, .05); return np.stack([a * .84 + .20, surf(a * .84 + .20, bb * .7) + .10 + h + ruck(a, bb, .05, 12, 7, (8, 18)), bb * .80 + .15 + .22 * a], 1)
    c = drape("hammock", S, 2.0, 1.45, init, sp=.024, seed=7, steps=330, mu=.8, self_d=1.3); m.sheet("c_navy", c, "c_cush_ochre", .0035)
    # the book hangs open over the sleeper's face
    ly, bx, by = 2.05, -.34, 1.50; m.tube("rope", spline([(-X, ly + .03, 0), (bx, ly - .05, 0), (X, ly + .03, 0)], 30), .0035, 6); p.book("open", (bx, by, 0), (0, 90, 180), (.135, .03, .20), 21, TX + "pages_novel.jpg", split=.5)
    for a in (-1, 1):
        for q in (-1, 1): m.tube("brass", spline([(bx + a * .105, by + .006, q * .148), (bx + a * .105, by + .004, q * .165), (bx + a * .07, by + .17, q * .06), (bx, ly - .05, 0)], 16), .0017, 6)
        m.tube("brass", spline([(bx + a * .105, by + .006, -.15), (bx + a * .103, by - .036, -.05), (bx + a * .103, by - .036, .05), (bx + a * .105, by + .006, .15)], 16), .0017, 6)
    m.tube("brass", [(bx - .105, by + .012, 0), (bx + .105, by + .012, 0)], .0025, 6); m.tube("brass", [(bx, by + .012, -.15), (bx, by + .012, .15)], .0025, 6)
    m.ell("bulb", (0, -5, 0), .001, n=4)
    clip_lamp(p, (-X + .02, 1.02, .0), (bx, by - .05, 0), light=1.6, ang=17); m.bx("brass", (-X + .005, 1.0, -.012), (-X - .005, 1.04, .012))
    m.tube("rope", spline([(X - .01, 1.12, .05), (1.1, .96, .14), (.62, .98, .30), (.45, 1.02, .36)], 26), .005, 7); m.ell("oakh", (.44, 1.015, .365), (.012, .03, .012), n=8); m.tube("brass", arc((X - .006, 1.12, .05), .014, 0, 360, 15, "zy")[:-1], .0025, 6, True)
    slippers(m, (-.20, 0, .55), 168, "c_plaid"); p.book("closed", (-.62, 0, .42), (0, 24, 0), (.19, .045, .26), 9); p.book("closed", (-.62, .045, .42), (0, 12, 0), (.15, .03, .22), 14); cup(m, -.63, .0755, .42, 60, .3)
    for s in (-1, 1): p.solid((s * (X + .06), 1.15, 0), (.15, 2.3, .2))
    p.solid((0, .8, 0), (2 * L, .9, .9)); p.save("Hammock slung between two ribs, a book hung open over the sleeper")

def rug(m, mat, w, d, amp=.012, seed=1, c=(0, 0), yaw=0, fringe="rope"):
    nc, nr = int(w / .035), int(d / .035); U, Q = np.meshgrid(np.linspace(-w / 2, w / 2, nc), np.linspace(-d / 2, d / 2, nr)); y = .006 + np.maximum(ruck(U, Q, amp, seed, f=(4, 10)), 0)
    R = rotm((0, yaw, 0)); f = lambda a: a @ R.T + V(c[0], 0, c[1]); P = np.stack([U, y, Q], 2); m.add(mat, f(P.reshape(-1, 3)), grid(nr, nc)[:, [0, 2, 1]], np.stack([U, Q], 2).reshape(-1, 2)); g = np.random.default_rng(seed)
    if fringe:
        for s, row in ((-1, 0), (1, -1)):
            for x in np.arange(-w / 2 + .01, w / 2, .022): m.tube(fringe, f(np.array([(x, .006, s * d / 2), (x + g.normal(0, .004), .003, s * (d / 2 + .03)), (x + g.normal(0, .010), .002, s * (d / 2 + .055))])), .0022, 4, caps=False)
    for s in (-1, 1): m.tube(mat, f(P[:, 0 if s < 0 else -1]), .004, 5)
def slate(m, text=True):
    m.bx("slate", (-.15, .015, -.003), (.15, .225, .003), 0)
    for y in (.0, .225): m.bx("oakh", (-.17, y, -.008), (.17, y + .02, .008), .003)
    for x in (-.17, .15): m.bx("oakv", (x, 0, -.008), (x + .02, .245, .008), .003)
def bed_stair_nest():
    p = Prop("bed_stair_nest"); m = p.m; rug(m, "c_kilim", 1.9, 1.24, .012, 3, (0, .06), 0, None)
    m.soft("c_tick", (-.12, .07, -.12), (1.55, .11, .78), .05, dent=.02, seed=2)
    C = [("c_cush_green", (-.72, .27, -.46), (.56, .18, .46), (64, 14, 0)), ("c_cush_rust", (-.22, .28, -.48), (.50, .17, .48), (68, -6, 4)), ("c_kilim", (.24, .27, -.47), (.46, .17, .44), (62, -14, -5)), ("c_cush_ochre", (-.84, .22, -.05), (.44, .16, .42), (0, 10, -58)), ("c_cush_navy", (-.50, .22, -.28), (.46, .17, .40), (26, 28, -18)), ("c_cush_green", (.66, .16, -.34), (.48, .18, .46), (14, 32, 24)), ("c_linen", (-.40, .34, -.36), (.48, .16, .34), (48, 8, -6))]
    S = [sbox((-.12, .07, -.12), (1.55, .11, .78), .05), sbox((0, .3, -.62), (2, .6, .1), .01)]
    for k, (mt, c, d, r) in enumerate(C): m.pillow(mt, c, d, r, .3, k + 20, piping="rope" if mt != "c_linen" else "c_linen"); S.append(sbox(c, (d[0] * .8, d[1] * .62, d[2] * .8), .04, r))
    lx, lz = .80, .22; S.append(sbox((lx, .10, lz), (.28, .2, .36), .01)); S.append(sbox((0, .01, .06), (1.9, .030, 1.24), .005))
    def init(U, Q): a, b, h = folded(U, Q, (.8, .6), -.34, .05); return np.stack([a * .80 + .02, .50 + h + ruck(a, b, .07, 5, 7), b * .62 + .02], 1)
    c = drape("nest", S, 1.7, 1.3, init, sp=.023, seed=9, steps=330, mu=.75, thick=.014, self_d=1.3); m.sheet("c_madder", c, "c_cush_ochre", .0035)
    y = 0.012; g = np.random.default_rng(3)
    for k, (w, t, h) in enumerate(((.24, .05, .31), (.23, .042, .30), (.19, .05, .26), (.20, .034, .27), (.17, .04, .24))): p.book("closed", (lx + g.normal(0, .008), y, lz + g.normal(0, .008)), (0, float(g.normal(90, 9)), 0), (w, t, h), 30 + k); y += t
    cup(m, lx - .05, y, lz + .045, -30, .5); p.inst("Lamp", LAMP, (.76, .012, -.12), (0, 128, 0), energy=.34)
    y = top(c, -.02, .12, .1); p.book("open", (0., y - .012, .12), (-7, 12, 3), (.155, .05, .235), 44, TX + "pages_log.jpg", split=.47)
    with m.at((.03, y + .020, .10), (-7, 12 - 66, 3)):
        m.box("oakh", (0, .005, 0), (.27, .009, .036), .001); m.quad("slide_rule", (0, .0099, 0), .268, .0335, (-90, 0, 0)); m.box("glass", (.045, .0125, 0), (.022, .004, .042), .001); [m.box("nickel", (.045, .0125, z), (.024, .006, .003), 0) for z in (-.021, .021)]
    with m.at((-.52, .012, .46), (-17, 20, 0)): slate(m)
    p.text("∫ sin²θ dθ\n= ½θ − ¼ sin 2θ\n∴ 11″ too wide\n(still)", (-.5205, .135, .4845 - .038), (-17, 20, 0), .036, (.80, .80, .76)); m.tube("white", [(-.33, .018, .56), (-.27, .018, .575)], .005, 7)
    for x in (.0,): p.solid((0, .2, -.4), (1.9, .4, .5))
    p.save("Nest of cushions; everything under 1.05 m high, for the slope under a stair")

def bed_camp_cot():
    p = Prop("bed_camp_cot"); m = p.m; L, B, H = .97, .34, .43
    def surf(x, z): return H - .012 - .055 * (1 - (z / B) ** 2) * (1 - .3 * (x / L) ** 2)
    for s in (-1, 1):
        m.box("oakh", (0, H, s * B), (2 * L + .06, .038, .038), .008); [m.tube("nickel", arc((x, H, s * B), .021, 0, 360, 15, "zy")[:-1], .002, 5, True) for x in (-L, L, -.02)]
        m.tube("oakv", [(s * L, .40, -B), (s * L, .41, B)], .011, 8)
    for x in (-.72, 0, .72):
        for s in (-1, 1): m.tube("oakv", [(x + s * .012, 0.01, s * (B + .03)), (x + s * .012, H - .01, -s * (B - .01))], .0145, 8); m.cyl("rubber", .018, 0, .014, (x + s * .012, 0, s * (B + .03)))
        m.cyl("brass", .012, -.03, .03, (x, .22, 0), "x", 12)
    u, v = np.meshgrid(np.linspace(-L, L, 40), np.linspace(-1, 1, 16)); z = v * B; m.sheet("c_canvas", (np.stack([u, surf(u, z) + .004 * np.sin(9 * u) * (1 - v * v), z], 2).reshape(-1, 3), np.stack([u, z], 2).reshape(-1, 2), grid(16, 40)[:, [0, 2, 1]], 16, 40), None)
    S = [lambda q: np.maximum(np.abs(q[:, 1] + .05 - surf(q[:, 0], q[:, 2])) - .055, np.maximum(np.abs(q[:, 2]) - B, np.abs(q[:, 0]) - L)), scap((-L, H, B), (L, H, B), .02), scap((-L, H, -B), (L, H, -B), .02), sell((-.74, H + .05, 0), (.22, .075, .28))]
    m.pillow("c_linen", (-.74, H + .055, 0), (.42, .16, .56), (0, 6, -7), .48, 13, piping="c_linen")
    def init(U, Q): a, b, h = folded(U, Q, (1, -.5), -.38, .05); return np.stack([a * .84 + .22, H + .13 + h + ruck(a, b, .05, 15, 7, (8, 18)), b * .84 + .13], 1)
    c = drape("cot", S, 1.9, 1.45, init, sp=.023, seed=11, steps=330, self_d=1.3); m.sheet("c_plaid", c, "c_cush_navy", .003)
    # headphones on the pillow, still wired to the set
    hp = V(-.70, H + .125, .05)
    with m.at(hp, (-62, 28, 8)):
        for s in (-1, 1): m.lathe("bakelite", [(0, -.008), (.026, -.008), (.030, 0), (.030, .008), (.022, .014), (.010, .010), (0, .010)], (s * .068, -.055, 0), "x", 24) if s < 0 else m.lathe("bakelite", [(0, -.010), (.010, -.010), (.022, -.014), (.030, -.008), (.030, 0), (.026, .008), (0, .008)], (s * .068, -.055, 0), "x", 24)
        for k in (-.007, .007): m.tube("nickel", [(.074 * math.cos(a), -.052 + .105 * math.sin(a), k) for a in np.linspace(0, math.pi, 24)], .0016, 6)
        m.tube("leather", [(.075 * math.cos(a), -.05 + .106 * math.sin(a), 0) for a in np.linspace(1.0, 2.14, 12)], .0055, 8, flat=1.6)
    cx, cz = -1.28, .02
    with m.at((cx, 0, cz), (0, 6, 0)):
        crate(m, .52, .44, .40, False, stencil=1); y = .452
        with m.at((0, y, -.03)):                         # the receiver
            m.bx("green", (-.215, 0, -.13), (.215, .27, .12), .010); m.bx("cream", (-.20, .014, .118), (.20, .256, .124), .003); m.quad("dial", (-.055, .165, .1252), .22, .11); m.tube("nickel", [(-.168, .107, .126), (.058, .107, .126), (.058, .223, .126), (-.168, .223, .126)], .004, 6, True)
            for x, yy, r in ((.13, .18, .034), (-.14, .055, .019), (-.07, .055, .019), (0, .055, .019), (.13, .065, .024)): m.lathe("bakelite", [(r * 1.15, 0), (r * 1.15, .003), (r, .005), (r * .92, .024), (r * .8, .027), (0, .027)], (x, yy, .124), "z", 24); m.box("white", (x, yy + r * .6, .1512), (.002, r * .5, .0012), 0)
            m.ell("ember", (.065, .055, .128), .006, n=8); [m.bx("rubber", (-.15 + k * .03, .268, -.08), (-.135 + k * .03, .2712, .05), 0) for k in range(11)]
            for x in (-.19, .19): m.tube("brass", spline([(x, .15, -.05), (x * 1.18, .15, -.05), (x * 1.18, .15, .05), (x, .15, .05)], 12), .005, 7)
        cup(m, .20, y, .145, 20, .2); pencil(m, (-.03, y, .155), 8)
    with m.at((cx, 0, cz), (0, 6, 0)):
        o = V(-.14, .452 + .03, .14)
    R = rotm((0, 6, 0)); a = R @ V(.17, .50, .10) + V(cx, 0, cz); cord(m, [a, a + V(.07, -.10, .10), (-1.02, .40, .30), (-.93, H + .05, .25), (-.82, H + .11, .16), hp + V(-.05, -.02, .03)], .0022)
    cord(m, [R @ V(-.12, .72, -.10) + V(cx, 0, cz), (cx - .16, 1.1, -.16), (cx - .10, 1.75, -.20), (cx - .1, 2.1, -.22)], .0016, "copper"); m.ell("white", (cx - .1, 2.12, -.22), (.016, .022, .016), n=8)
    y = top(c, .16, .02, .1); p.book("open", (.16, y - .010, .02), (3, -14, -3), (.15, .016, .2), 8, TX + "pages_whistler.jpg", split=.5); pencil(m, (.19, y + .012, .04), 58)
    p.inst("Lamp", LAMP, (cx - .17, .722, .0), (0, -140, 0), energy=.36)
    p.node("DialGlow", "OmniLight3D", position=(cx + .05, .62, .36), light_color="Color(1, 0.72, 0.4, 1)", light_energy=.10, omni_range=.9, shadow_enabled=False)
    p.solid((0, .25, 0), (2.0, .5, .72)); p.solid((cx, .37, cz), (.55, .74, .44)); p.save("Camp cot beside the receiver, headphones left on the pillow")

def shirt(m, tie=True, mat="c_shirt", seed=3, L=.74):
    """dress shirt on an oak hanger: hook top at y = 0, hangs down; front +z"""
    g = np.random.default_rng(seed); m.tube("nickel", spline([(.018, -.035, 0), (.022, -.008, 0), (0, .0, 0), (-.018, -.022, 0), (0, -.05, 0), (0, -.085, 0)], 20), .0018, 6)
    m.tube("oakh", spline([(-.205, -.145, .01), (-.10, -.098, 0), (0, -.082, 0), (.10, -.098, 0), (.205, -.145, .01)], 24), .011, 8); n, k = 73, 34; P, U = [], []; ph = g.uniform(0, 6, 6)
    for i in range(k):
        t = i / (k - 1); y = -.088 - t * L; e = min(t / .11, 1); w = .055 + (.215 - .055) * (1 - (1 - e) ** 1.9) + .012 * t; d = .038 + .022 * e + .012 * t
        for a in np.linspace(0, 2 * np.pi, n):
            f = t ** .7 * .013 * (math.sin(5 * a + ph[0] + 1.5 * t) + .7 * math.sin(9 * a + ph[1] - 2 * t) + .4 * math.sin(14 * a + ph[2])); c, s = math.cos(a), math.sin(a)
            tail = .045 * math.cos(2 * a) * max(t - .9, 0) * 10; P.append((w * np.sign(c) * abs(c) ** .8 + f * c, y + tail - (.055 * abs(c) ** 1.2) * (1 - e) * 1.2, (d + f) * np.sign(s) * abs(s) ** .8)); U.append((a * .17, t * L))
    m.add(mat, P, grid(k, n), U)
    for s in (-1, 1):
        q = spline([(s * .195, -.155, 0), (s * .245, -.25, .012), (s * .262, -.46, .020), (s * .255, -.66, .016)], 26); r = [.052 + .004 * math.sin(i * 1.3 + s) - .0006 * i for i in range(26)]; m.tube(mat, q, r, 16, flat=.55); m.tube(mat, [q[-1] + V(0, .006, 0), q[-1] - V(0, .062, 0)], .044, 16, flat=.6); m.ell("white", q[-1] + V(s * .0, -.03, .0275), (.005, .005, .0015), n=6)
        # collar: stand and a turned-down leaf
        m.add(mat, [(0, -.050, -.050), (s * .058, -.055, -.02), (s * .052, -.078, .042), (s * .006, -.092, .060), (s * .004, -.088, -.064), (s * .070, -.092, -.028), (s * .066, -.112, .045), (s * .048, -.158, .070)], [(0, 1, 4), (1, 5, 4), (1, 2, 5), (2, 6, 5), (2, 3, 6), (3, 7, 6)])
    m.box(mat, (0, -.47, .0655), (.032, .68, .004), .001, (-1.2, 0, 0)); [m.ell("white", (0, -.20 - i * .095, .0655 + i * .0022), (.0055, .0055, .002), n=6) for i in range(6)]
    if tie:
        m.box("c_tie", (0, -.103, .067), (.034, .034, .020), .006); z = .072
        for a, b, c, d in ((.014, .030, -.12, -.40), (.030, .041, -.40, -.55)): m.add("c_tie", [(-a, c, z), (a, c, z), (b, d, z + .006), (-b, d, z + .006)], [(0, 2, 1), (0, 3, 2)], [(0, c), (.05, c), (.05, d), (0, d)])
        m.add("c_tie", [(-.041, -.55, z + .006), (.041, -.55, z + .006), (0, -.60, z + .006)], [(0, 2, 1)])
def shoe(m, mat="bakelite"):
    o = [(-.036, -.13), (-.040, -.06), (-.038, .03), (-.046, .09), (-.030, .15), (0, .165), (.034, .148), (.048, .085), (.034, .02), (.036, -.06), (.034, -.13), (0, -.145)]; o = spline(o, 40, True); m.slab("rubber", o, 0, .010); m.slab("rubber", [(a, b) for a, b in o if b < -.05], 0, .024)
    P = []; n = len(o); pr = [(1, .010), (1.0, .035), (.90, .058), (.62, .075)]
    for k, y in pr: P += [(a * k, y + (.045 if b < -.02 else .045 * max(0, 1 - (b + .02) / .10)) * (y / .075), b * (k * .3 + .7) - (1 - k) * .03) for a, b in o]
    m.add(mat, P, grid(4, n)); m.add("leather", [(a, b + .001, c) for a, b, c in P[-n:]] + [(0, .075, -.03)], [(n, (i + 1) % n, i) for i in range(n)])
def bed_pilot_bench():
    p = Prop("bed_pilot_bench"); m = p.m; W, D, H = 1.98, .62, .36
    panel_front(m, W, H, D / 2 - .03, n=4); m.bx("green", (-W / 2, .07, -D / 2), (W / 2, H, D / 2 - .05), 0)
    for k in range(3): m.soft("leather", (-W / 2 + (k + .5) * W / 3, H + .055, 0), (W / 3 - .008, .11, D), .035, dent=.018, seed=k); m.soft("leather", (-W / 2 + (k + .5) * W / 3, H + .33, -D / 2 - .02), (W / 3 - .008, .42, .10), .035, seed=k + 5); m.ell("brass", (-W / 2 + (k + .5) * W / 3, H + .34, -D / 2 + .034), (.009, .009, .004), n=8)
    m.bx("oakh", (-W / 2 - .02, H + .54, -D / 2 - .13), (W / 2 + .02, H + .57, -D / 2 + .05), .006); m.bx("green", (-W / 2, 0, -D / 2 - .09), (W / 2, H + .54, -D / 2 - .07), 0)
    m.pillow("c_linen", (-.72, H + .19, 0), (.42, .16, .54), (0, 7, -10), .45, 17, piping="c_linen")
    S = [sbox((0, H + .055, 0), (W, .11, D), .035), sbox((0, H / 2, -.02), (W, H, D - .03), .01), sbox((0, H + .3, -D / 2 - .05), (W, .6, .16), .02), sell((-.72, H + .17, 0), (.22, .08, .27))]
    def init(U, Q): a, b, h = folded(U, Q, (1, .5), -.42, .08); return np.stack([a * .84 + .20, H + .20 + h + ruck(a, b, .055, 22, f=(8, 18)), b * .74 + .07], 1)
    c = drape("bag", S, 1.95, 1.35, init, sp=.024, seed=13, steps=330, bend=.35, thick=.018, mu=.75, self_d=1.15); N = normals(c[0], c[2]); U = c[1]; puff = .010 * np.abs(np.sin(U[:, 0] * math.pi / .16)) ** .5
    m.add("c_bag", c[0] + N * (puff * .9)[:, None], c[2], U); m.add("c_flannel", c[0] - N * .007, c[2][:, ::-1], U); e = np.arange(c[3] * c[4]).reshape(c[3], c[4]); e = np.r_[e[0], e[1:, -1], e[-1, ::-1][1:], e[::-1, 0][1:-1]]; m.tube("c_bag", c[0][e], .008, 7, True); m.tube("brass", c[0][e[:c[4]]] + N[e[:c[4]]] * .009, .0022, 5)
    ry = H + .57; sz = -D / 2 - .04; cup(m, -.46, ry, sz, 70, .6); m.box("leather", (.20, ry + .005, sz + .012), (.24, .009, .17), .003, (0, 7, 0)); m.quad("letter", (.20, ry + .0105, sz + .012), .125, .155, (-90, 7 + 90, 0)); pencil(m, (.245, ry + .011, sz + .065), 24, .13, "bakelite"); p.inst("AlarmClock", HB + "alarm_clock_01/alarm_clock_01.gltf", (-.70, ry, sz), (0, 16, 0)); p.clear("AlarmClock", "alarm_clock_01")
    rr = 1.98; rz = -D / 2 + .12
    for x in (-.25, .95): m.tube("brass", spline([(x, rr + .22, -D / 2 - .05), (x, rr + .05, -D / 2), (x, rr, rz)], 10), .010, 9)
    m.tube("brass", [(-.25, rr, rz), (.95, rr, rz)], .0125, 12); m.bx("green", (-.34, rr + .2, -D / 2 - .09), (1.04, rr + .26, -D / 2 - .01), .004)
    with m.at((.62, rr + .016, rz), (0, 34, 0)): shirt(m)
    p.book("face_down", (-.36, H + .108, .12), (0, -28, 0), (.125, .026, .19), 27, TX + "pages_novel.jpg", split=.4)
    for s, a in ((-1, 4), (1, -9)):
        with m.at((-.62 + s * .065, 0, D / 2 + .15), (0, 180 + a, 0)): shoe(m)
    clip_lamp(p, (-.10, rr, rz), (-.35, H + .15, .05), light=1.9, rng=2.8)
    p.solid((0, .35, -.05), (W, .7, D + .1)); p.save("The pilot's bench: unzipped sleeping bag, tomorrow's shirt on the grab rail")

def bedroll_rolled():
    p = Prop("bedroll_rolled"); m = p.m; R = .145; L = .62; n = 160; th = np.linspace(0, 4.2 * 2 * np.pi, n); r = .03 + (R - .03) * th / th[-1]; g = np.random.default_rng(3); y0 = R + .004
    for mat, dr, fl in (("c_oat", 0, 1), ("c_linen", -.009, 0)):
        xs = np.linspace(-L / 2, L / 2, 22); P, U = [], []
        for x in xs:
            e = .008 * np.sin(th * 1.7 + dr * 90) * (abs(x) > L / 2 - .02); q = np.clip((.06 - np.minimum(abs(x - .16), abs(x + .16))) / .06, 0, 1) ** 2 * .012 * (r > R * .8)
            rr = r + dr - q + .002 * np.sin(x * 40 + th * 2); P.append(np.stack([np.full(n, x) + e, np.maximum(y0 + rr * np.sin(th) * .97, .004), rr * np.cos(th)], 1)); U.append(np.stack([np.full(n, x), r * th * .5], 1))
        m.add(mat, np.concatenate(P), grid(22, n), np.concatenate(U))
    for x in (-.16, .16):
        b = [(x, max(y0 + (R - .004) * math.sin(a), .003), (R - .004) * math.cos(a)) for a in np.linspace(0, 2 * np.pi, 41)[:-1]]; P = []
        for w in (-.014, .014): P += [(x + w, q[1] + .004 * math.sin(a), q[2] + .004 * math.cos(a)) for q, a in zip(b + b[:1], np.linspace(0, 2 * np.pi, 41))]
        m.add("leather", P, grid(2, 41)[:, [0, 2, 1]]); z, y = (R + .003) * math.cos(.7), y0 + (R + .003) * math.sin(.7)
        with m.at((x, y, z), (-40, 0, 0)): m.tube("brass", [(-.02, -.014, .003), (.02, -.014, .003), (.02, .014, .003), (-.02, .014, .003)], .0025, 6, True); m.tube("brass", [(0, -.014, .004), (0, .014, .006)], .0018, 5)
        m.box("leather", (x + .004, y - .07, z + .035), (.026, .10, .003), .001, (18, 0, 6))
    m.tube("leather", spline([(-.16, y0 + R, 0), (-.13, y0 + R + .045, 0), (.13, y0 + R + .045, 0), (.16, y0 + R, 0)], 20), .009, 8, flat=.5); p.solid((0, .15, 0), (L, .3, .3)); p.save("Spare blankets rolled and strapped")
BEDS = [bed_window_ledge, bed_map_chest, bed_hammock, bed_stair_nest, bed_camp_cot, bed_pilot_bench, bedroll_rolled]
