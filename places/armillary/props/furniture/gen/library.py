"""Reading tables, bookcases for a ring wall (5 degree facets), a revolving case and the lectern."""
from fkit import *
from desks import leather_inset, specs
from lamps import WARM
TAN = math.tan(math.radians(2.5)); COV = ("navy", "lox", "lgreen", "ltan", "lox", "ogreen", "parchb", "mah")
def spines(m, x0, x1, y, z, seed, h=(.19, .25), d=.15, lean=True, gapat=None):
    """books on a shelf as plain boxes with gilt bands: spines at z facing +z. Cheap: about 30 triangles each"""
    g = np.random.default_rng(seed); x = x0; k = int(g.integers(0, 8)); run = 0
    while True:
        t = float(g.uniform(.016, .040)); H = float(g.uniform(*h)); dd = d * float(g.uniform(.85, 1))
        if x + t > x1 - .02: break
        if run == 0: k = int(g.integers(0, 8)); run = int(g.integers(1, 5)); hh = H; tt = t
        run -= 1; H = hh; t = tt
        if x + t > x1: break
        a = float(-g.uniform(7, 12)) if lean and g.random() < .09 and x + t + .06 < x1 else 0
        with m.at((x + t / 2 + (H * math.sin(math.radians(-a)) / 2 if a else 0), y + H / 2 * math.cos(math.radians(a)) + (t / 2 * math.sin(math.radians(-a)) if a else 0), z - dd / 2 - float(g.uniform(0, .008))), (0, 0, a)):
            m.box(COV[k], (0, 0, 0), (t - .001, H, dd), .0015, edge=0); m.quad("paper", (0, H / 2 - .0008 + .001, -.004), t - .006, dd - .014, (-90, 0, 0), n=1)
            for q in (.30, .22, -.36): m.quad("gilt", (0, H * q, dd / 2 + .0006), t - .004, .0022, n=1)
        x += t + (H * math.sin(math.radians(-a)) if a else 0)
    return x

def table_reading_long():
    p = FP("table_reading_long"); m = p.m; W, D, H = 2.6, 1.0, .75
    for z in (-.335, 0, .335): m.bx("oak", (-W / 2 + .11, H - .044, z - .165), (W / 2 - .11, H, z + .165), .0025)
    for s in (-1, 1): m.bx("oak", (s * (W / 2 - .11), H - .046, -D / 2), (s * W / 2, H + .001, D / 2), .006); [peg(m, (s * (W / 2 - .055), H + .001, z), "y", .006) for z in (-.38, -.13, .13, .38)]; nosing(m, "oak", (s * W / 2, D / 2), (s * W / 2, -D / 2), H - .046, H + .001, .006, out=s)
    for s in (-1, 1): nosing(m, "oak", (-W / 2, s * D / 2), (W / 2, s * D / 2), H - .046, H + .001, .010, out=-s)
    for x in (-.62, .05, .71):                                  # butterfly keys across the one board that moved
        o = [(x - .045, .147), (x, .158), (x + .045, .147), (x + .045, .187), (x, .176), (x - .045, .187)]; m.slab("mah", o, H - .004, H + .0006, .0003)
    for x, a in ((-.62, 1), (.60, .8)): m.wear((x, H - .01, D / 2), (.26, .05, .05), a); m.wear((x, H - .01, -D / 2), (.22, .05, .05), a * .6)
    for s in (-1, 1):                                           # trestles: shaped plank, sledge foot, bearer, through tenon and wedge
        x = s * .93; half = [(.27, 0), (.25, .05), (.17, .16), (.15, .26), (.17, .36), (.255, .46), (.29, .50)]; o = [(a, b) for a, b in half] + [(-a, b) for a, b in half[::-1]]; m.at((x, .11, 0), (0, 90, 0)).__enter__(); m.pad("oak", dens(o, .06), .062, .006, 0, rings=(.8, .4, 0), nr=3); m.stack.pop()
        m.bx("oak", (x - .05, .02, -.43), (x + .05, .115, .43), .012); [m.bx("oak", (x - .055, 0, q - .07), (x + .055, .03, q + .07), .005) for q in (-.37, .37)]; m.bx("oak", (x - .045, H - .125, -.42), (x + .045, H - .044, .42), .010); m.bx("oak", (x + s * .03, .30, -.022), (x + s * .135, .40, .022), .003)
        m.box("mah", (x + s * .065, .35, 0), (.026, .17, .016), .002, (0, 0, -s * 5)); m.wear((x, .11, .35), (.08, .05, .16), .9); m.wear((x, .11, -.35), (.08, .05, .16), .8)
    m.bx("oak", (-.93, .285, -.03), (.93, .415, .03), .006)
    # book trough down the middle, reached from either side; one end still empty
    t0, t1 = -.50, .50; m.bx("oak", (t0, H, -.115), (t1, H + .014, .115), .003); m.bx("oak", (t0, H + .014, -.006), (t1, H + .20, .006), .002)
    for s in (-1, 1): m.at((s * .507, H, 0), (0, 90, 0)).__enter__(); m.pad("oak", dens([(-.125, 0), (.125, 0), (.125, .10), (.10, .165), (.05, .215), (0, .228), (-.05, .215), (-.10, .165), (-.125, .10)], .05), .018, .005, 0, rings=(.8, .4, 0), nr=3); m.stack.pop()
    spines(m, t0 + .004, .27, H + .014, .112, 5, (.17, .22), .10)
    with m.at((0, 0, 0), (0, 180, 0)): spines(m, t0 + .004, .46, H + .014, .112, 12, (.17, .22), .10)
    label(p, (0, H + .005, .1185), None, .01, .008) if 0 else None
    for x, z, a in ((-.86, -.06, 180), (.86, .06, 0)): p.inst("Lamp", PT + "lamps/desk_brass.tscn", (x, H + .001, z), (0, a, 0))
    p.book("open", (-.74, H + .001, .27), (0, 6, 0), (.17, .034, .25), 9, TX + "pages_whistler.jpg", split=.45); p.book("closed", (.44, H + .001, .33), (0, -22, 0), (.15, .030, .22), 21); m.quad("card", (-.60, H + .0355, .27), .03, .12, (-88, 0, 4), n=1)
    paper(m, (-.38, H + .001, .33), .15, .21, -8, "pg_log", .004, seed=2, uv=(0, 0, .5, 1)); pencil(m, (-.29, H + .001, .32), 76)
    p.solid((0, H - .04, 0), (W, .10, D)); [p.solid((s * .93, .36, 0), (.12, .72, .84)) for s in (-1, 1)]; p.solid((0, .35, 0), (1.8, .14, .07)); p.save("Oak refectory table, its stretcher held by wedges; butterfly keys across a board that moved; a book trough down the middle")

def table_reading_drum():
    p = FP("table_reading_drum"); m = p.m; H = .76; R = .625 / math.cos(math.pi / 8); T = math.tan(math.pi / 8)
    m.prism("mah", [(0, H - .034), (R - .012, H - .034), (R, H - .024), (R, H - .008), (R - .008, H), (0, H)], 8)
    r2 = R - .075; ri = np.linspace(0, r2, 9); th = np.linspace(0, 2 * np.pi, 9) + np.pi / 8; fine = np.concatenate([np.linspace(0, 1, 7)[:-1] + k for k in range(8)] + [[8]]); cs = np.stack([np.interp(fine, range(9), np.cos(th)), np.interp(fine, range(9), np.sin(th))], 1)
    G = np.stack([np.outer(ri, cs[:, 0]), np.full((9, len(cs)), H + .0008), np.outer(ri, cs[:, 1])], 2); m.gridm("lox", G, flip=True, uv=G[:, :, [0, 2]].reshape(-1, 2))
    for q, w in ((r2 - .012, .0022), (r2 - .019, .0009)): m.gridm("gilt", np.stack([np.stack([k * np.cos(th), 0 * th + H + .0014, k * np.sin(th)], 1) for k in (q - w, q)]), flip=True)
    for k in range(8): a = math.radians(45 * k); m.wear((.625 * math.cos(a), H - .01, .625 * math.sin(a)), (.13, .04, .13), .9 if k in (1, 2, 3) else .35)
    m.wear((.1, H, .36), (.24, .03, .14), .5)
    r = R - .05; ap = r * math.cos(math.pi / 8); w = 2 * ap * T; y0, y1 = H - .27, H - .034                 # the drum: drawers at the four points, book niches between
    m.prism("mah", [(0, y0 - .022), (r + .006, y0 - .022), (r + .012, y0 - .012), (r + .006, y0), (0, y0)], 8); m.prism("dark_in", [(r - .19, y0), (r - .19, y1)], 8)
    for k in range(8):
        a = math.radians(45 * k + 22.5); m.cyl("mah", .016, y0, y1, ((r - .014) * math.cos(a), 0, (r - .014) * math.sin(a)), sides=10)
        with m.at((0, 0, 0), (0, 45 * k, 0)):
            if k % 2: spines(m, -w / 2 + .03, w / 2 - (.03 if k != 3 else .16), y0, ap - .012, 30 + k, (.15, .20), .13, lean=k == 5)
        if k % 2 == 0:
            L = "SENW"[k // 2] if 0 else {0: "S", 2: "E", 4: "N", 6: "W"}[k]
            with m.at((0, 0, 0), (0, 45 * k, 0)): out = .035 if k == 2 else 0; drawer(p, (0, (y0 + y1) / 2, ap), w - .036, y1 - y0 - .008, "ring", None, out, "mah")
            R_ = rotm((0, 45 * k, 0)); p.text(L, R_ @ V(0, (y0 + y1) / 2 + .050, ap + out + .0012), (0, 45 * k, 0), .042, (.83, .66, .36), SERIF)
    m.turn("mah", [(.085, .17), (.09, .20), (.06, .22), (.052, .25), (.075, .31), (.088, .36), (.07, .42), (.06, .44), (.13, .466)], sides=28); m.lathe("brassd", [(.0605, .225), (.063, .231), (.0605, .237)], sides=28)
    for k in range(4):
        a = 45 + 90 * k
        with m.at((0, 0, 0), (0, a, 0)): m.tube("mah", spline([(.05, .25, 0), (.17, .235, 0), (.30, .13, 0), (.42, .065, 0)], 16), np.linspace(.036, .022, 16), 10, flat=1.0); m.cyl("brassd", .023, -.004, .028, (.425, .062, 0), "x", 14); castor(m, (.44, 0, 0), .020, 30 * k); m.wear((.34, .12, 0), (.12, .05, .05), .8)
    p.inst("Atlas", PR + "charting/books/journals_tied.tscn", (-.30, H + .001, -.24), (0, 24, 0)); p.book("open", (.05, H + .001, .23), (0, -7, 0), (.19, .036, .27), 4, TX + "pages_novel.jpg", split=.3); cup(m, .39, H + .001, .10, 30, .2); ring(m, .36, H + .0012, -.02); specs(m, (-.28, H + .002, .18), -35)
    p.solid((0, H - .135, 0), (1.12, .27, 1.12)); p.solid((0, .22, 0), (.34, .44, .34)); p.save("Octagonal mahogany drum table, ox-blood leather; a drawer for each compass point, books in the niches between")

def ringcase(name, W, D, H, sign, build, note):
    """a case for one 5 degree facet; sign +1 = on the inner wall (front wider), -1 = on the outer wall (front narrower)"""
    p = FP(name); m = p.m; k = sign * TAN
    for s in (-1, 1):                                        # sides stand square to the wall behind them, so neighbours meet without a wedge of daylight
        with m.at((s * W / 2, 0, 0), (0, s * sign * 2.5, 0)): m.bx("oak", (0, 0, 0), (-s * .030, H, D), .002)
    build(p, m, lambda z: W + 2 * z * k); return p.save(note)
def bookcase_ring_inner():
    W, D, H, d2 = 2.96, .42, 2.26, .27; B = .68
    def build(p, m, w):
        m.bx("oak", (-W / 2 + .01, .03, 0), (W / 2 - .01, H - .02, .012), .001); wf = w(D) - .05; b = wf / 3
        m.bx("dark_in", (-wf / 2, 0, D - .07), (wf / 2, .09, D - .055), 0); m.bx("oak", (-wf / 2, .08, .01), (wf / 2, .10, D - .02), .002)
        for i in range(3):                                   # cupboards; the middle one is ajar
            x = (i - 1) * b
            for s in (-1, 1):
                a = 0 if (i, s) != (1, 1) else 24; c = V(x + s * (b / 2 - .006), .095, D - .004)
                with m.at(c, (0, s * a, 0)):
                    with m.at((-s * (b / 4 - .004), 0, 0)): framed(m, "oak", b / 2 - .010, B - .10 - .035, 1, 1, .05, .022); knob(m, (-s * (b / 4 - .03), .33, 0), .010)
            if i: m.bx("oak", (x - b / 2 - .012, .09, .01), (x - b / 2 + .012, B - .03, D - .004), .002)
        m.bx("oak", (-wf / 2 - .02, B - .036, .01), (wf / 2 + .02, B, D + .006), .003); nosing(m, "oak", (-wf / 2 - .02, D + .006), (wf / 2 + .02, D + .006), B - .036, B, .012, out=-1); m.wear((.1, B, D + .01), (.35, .04, .05), .9); m.wear((-1.0, B, D + .01), (.2, .04, .05), .6)
        wu = w(d2) - .05; b = wu / 3; ys = (.74, 1.11, 1.48, 1.85)
        m.bx("oak", (-wu / 2, .705, .01), (wu / 2, .74, d2), .003)
        for s in (-1, 1): m.bx("oak", (s * (w(0) / 2 - .006), B, .005), (s * (w(0) / 2 - .05), H, d2 + .004), .002)
        for x in (-b / 2, b / 2): m.bx("oak", (x - .013, B, .01), (x + .013, H - .06, d2 + .002), .002); [m.bx("oak", (x - .003 + q, B + .03, d2 + .002), (x + .003 + q, H - .1, d2 + .005), .001) for q in (-.007, .007)]
        for y in ys[1:]: m.bx("oak", (-wu / 2, y - .024, .01), (wu / 2, y, d2 - .006), .002); m.wear((-.9, y, d2), (.3, .03, .02), .6)
        for y in ys:                                         # the ship tilts: a brass bar across every shelf
            m.tube("brassd", [(-wu / 2, y + .055, d2 - .001), (wu / 2, y + .055, d2 - .001)], .0045, 8)
            for x in (-b / 2, b / 2): m.cyl("brassd", .009, d2 + .003, d2 + .010, (x, y + .055, 0), "z", 10)
        m.bx("oak", (-wu / 2 - .03, H - .09, .005), (wu / 2 + .03, H - .03, d2 + .008), .003); m.bx("oak", (-wu / 2 - .045, H - .035, .002), (wu / 2 + .045, H, d2 + .034), .012)
        for i, t in enumerate(("FIELD", "FORCE", "FLOUR")): label(p, ((i - 1) * b, H - .060, d2 + .008), t, .13, .030)
        g = -wu / 2 + .012
        for i, r in enumerate((("books_science", "books_science_2", "s", "s"), ("s", "j", "books_personal", "s"), ("books_personal", "s", "s", "books_science_2"))):
            x0 = (i - 1) * b - b / 2 + .018
            for y, q in zip(ys, r):
                if q == "s": spines(m, x0, x0 + b - (.05 if (i + int(y * 10)) % 3 else .30), y, d2 - .03, int(y * 100) + i, (.19, .29), .17)
                elif q == "j": p.inst("Journals", PR + "charting/books/journals_tied.tscn", (x0 + .14, y, .13), (0, 4, 0)); p.inst("Journals", PR + "charting/books/journals_tied.tscn", (x0 + .38, y, .13), (0, -7, 0)); spines(m, x0 + .55, x0 + b - .04, y, d2 - .03, 77, (.2, .26), .17)
                else: wd = {"books_science": .86, "books_science_2": .55, "books_personal": .73}[q]; p.inst("Books", PR + f"charting/books/{q}.tscn", (x0 + wd / 2 + .004, y, .135)); (b - wd > .2) and spines(m, x0 + wd + .03, x0 + b - .04, y, d2 - .03, 5 + i, (.2, .27), .17)
        p.book("open", (-.62, B + .002, .345), (0, 3, 0), (.11, .020, .16), 14, TX + "pages_log.jpg", split=.5); p.solid((0, B / 2, D / 2), (W + .02, B, D)); p.solid((0, H / 2, d2 / 2), (W + .01, H, d2))
    ringcase("bookcase_ring_inner", W, D, H, 1, build, "Bookcase for one 5-degree facet of a ring's inner wall: cupboards, a ledge to read at, four shelves with brass bars against the tilt")
def bookcase_ring_outer():
    W, D, H = 3.36, .36, .60
    def build(p, m, w):
        m.bx("oak", (-W / 2 + .01, .03, 0), (W / 2 - .01, H - .02, .012), .001); wf = w(D) - .055; n = 4; b = wf / n
        m.bx("dark_in", (-wf / 2, 0, D - .06), (wf / 2, .07, D - .045), 0); m.bx("oak", (-wf / 2 - .01, .06, .01), (wf / 2 + .01, .085, D - .004), .002); m.bx("oak", (-wf / 2, .385, .01), (wf / 2, .405, D - .004), .002)
        for i in range(1, n): x = (i - n / 2) * b; m.bx("oak", (x - .012, .07, .01), (x + .012, H - .03, D - .002), .002)
        m.bx("oak", (-wf / 2 - .03, H - .034, .0), (wf / 2 + .03, H, D + .008), .003); nosing(m, "oak", (-wf / 2 - .03, D + .008), (wf / 2 + .03, D + .008), H - .034, H, .012, out=-1); [m.wear((x, H, D + .01), (.24, .04, .06), a) for x, a in ((-.9, 1), (.35, .9), (1.3, .5))]
        m.tube("brassd", [(-wf / 2, .145, D - .006), (wf / 2, .145, D - .006)], .0045, 8)
        for i in range(n):
            x0 = (i - n / 2) * b + .016; x1 = x0 + b - .032
            if i == 1: p.inst("Books", PR + "charting/books/books_personal.tscn", (x0 + .37, .085, .22))
            else: spines(m, x0, x1 - (.0, 0, .24, .06)[i], .085, D - .035, 60 + i, (.21, .285), .20)
            g = np.random.default_rng(i)                     # sheets lying flat above
            for k in range((5, 9, 3, 7)[i]): m.box(("card", "chartroll", "paper", "kraft", "card")[int(g.integers(0, 5))], ((x0 + x1) / 2 + g.uniform(-.02, .02), .408 + .0075 * k, .18 + g.uniform(0, .018)), (b - .10, .006, .30), .0006, (0, g.uniform(-1, 1), 0))
            if i == 2: [roll(m, (x0 + .05, .458, .10 + k * .06), (x1 - .03, .458, .10 + k * .06), .024) for k in range(3)]
            label(p, ((x0 + x1) / 2, .395, D - .002), ("0 - 90", "90 - 180", "180 - 270", "270 - 360")[i], .10, .018)
        p.solid((0, H / 2, D / 2), (W - .02, H, D))
    ringcase("bookcase_ring_outer", W, D, H, -1, build, "Low case for a facet of the outer wall, under the glass: books, flat sheets by quadrant, a top to lean on")
def bookcase_ring_post():
    p = FP("bookcase_ring_post"); m = p.m; H, D = 2.26, .43; w0, w1 = .13, .13 + 2 * D * TAN * 0 + .015
    m.bx("oak", (-w0 / 2, 0, 0), (w0 / 2, H - .03, D - .02), .002); m.bx("oak", (-w1 / 2 - .012, 0, .01), (w1 / 2 + .012, .12, D + .012), .005); m.bx("oak", (-w1 / 2 - .014, H - .09, .01), (w1 / 2 + .014, H, D + .02), .010); m.bx("oak", (-w1 / 2 - .006, .67, .01), (w1 / 2 + .006, .70, D + .008), .006)
    with m.at((0, .70, D)): framed(m, "oak", w1, H - .79, 1, 1, .034, .020)
    with m.at((0, .12, D)): framed(m, "oak", w1, .55, 1, 1, .034, .020)
    m.turn("brassd", [(.014, 0), (.014, .004), (.006, .008), (.005, .03), (.009, .036), (.008, .044), (0, .046)], (0, 1.62, D), "z", 14); m.tube("string", [(0, 1.622, D + .030), (-.012, 1.56, D + .012), (0, 1.535, D + .010), (.012, 1.56, D + .012), (0, 1.622, D + .030)], .001, 5)
    m.box("card", (0, 1.455, D + .008), (.088, .16, .0012), 0, (-3, 0, 2)); p.text("OUT ON LOAN\\n\\nVol. 9, day 60:\\nbed\\nVol. 3, day 81:\\nbath (drying)\\nVol. 9, day 101:\\nstill bed", (0, 1.455, D + .0095), (-3, 0, 2), .0125, (.16, .16, .24), width=None); m.wear((0, 1.3, D), (.1, .2, .05), .5)
    p.solid((0, H / 2, D / 2), (w0, H, D)); p.save("Pilaster that closes the wedge over a rib between two inner bookcases; the loans list hangs on it")

def bookcase_revolving():
    p = FP("bookcase_revolving"); m = p.m; S, H = .52, .98; yaw = 17
    for k in range(2): m.at((0, 0, 0), (0, 90 * k + 45, 0)).__enter__(); m.bx("mah", (-.30, .035, -.032), (.30, .085, .032), .010); [castor(m, (s * .27, 0, 0), .017, 40 * s) for s in (-1, 1)]; m.stack.pop()
    m.turn("mah", [(.075, .08), (.08, .10), (.05, .12), (.045, .15), (.07, .165)], sides=22); m.cyl("brassd", .062, .165, .178, sides=24)
    with m.at((0, 0, 0), (0, yaw, 0)):
        for y in (.18, .555, .93): m.bx("mah", (-S / 2, y, -S / 2), (S / 2, y + .024, S / 2), .006)
        board_top(m, "mah", S + .04, S + .04, H, .028, r=.009); leather_inset(m, -S / 2 + .03, S / 2 - .03, -S / 2 + .03, S / 2 - .03, H); m.wear((.15, H, S / 2 + .02), (.14, .04, .05), 1); m.bx("dark_in", (-.095, .2, -.095), (.095, .93, .095), 0)
        for k in range(4):
            with m.at((0, 0, 0), (0, 90 * k, 0)):
                for j in range(4): x = S / 2 - .018 - j * .036; m.bx("mah", (x - .011, .19, S / 2 - .012), (x + .011, .94, S / 2 - .003), .002)   # slatted corner
                for t, y in enumerate((.204, .579)): spines(m, -S / 2 + .012, S / 2 - .165, y, S / 2 - .016, 40 + k * 3 + t, (.19, .30), .15, lean=True)
    R_ = rotm((0, yaw, 0)); p.inst("Globe", PR + "personal/find_stones.tscn", R_ @ V(-.11, H + .001, -.14), (0, yaw, 0)); p.book("face_down", R_ @ V(.05, H + .001, .10), (0, yaw + 31, 0), (.125, .024, .19), 23, TX + "pages_novel.jpg", split=.35)
    p.solid((0, .57, 0), (.58, .85, .58)); p.save("Revolving bookcase, left part-turned; leather top, slatted corners, a novel face down")

def lectern():
    p = FP("lectern"); m = p.m; w, d = .60, .46
    m.bx("oak", (-.30, 0, -.26), (.30, .045, .24), .008); m.bx("oak", (-.265, .045, -.225), (.265, .075, .205), .010); m.wear((0, .05, -.26), (.2, .05, .05), 1)
    for s in (-1, 1):
        with m.at((s * .20, .075, 0), (0, 90 * s, 0)): framed(m, "oak", .30, .93, 1, 2, .05, .022)
    with m.at((0, .075, .15)): framed(m, "oak", .40, .93, 2, 2, .05, .022, rails=[0, .40, .93])
    m.bx("oak", (-.198, .075, -.13), (.198, .095, .13), .001); m.bx("oak", (-.198, .56, -.13), (.198, .58, .13), .001); m.bx("dark_in", (-.19, .08, .122), (.19, 1.0, .126), 0)
    spines(m, -.19, .10, .095, 0, 3, (.2, .28), .15) if 0 else None
    with m.at((0, 0, 0), (0, 180, 0)): spines(m, -.172, .02, .095, .118, 9, (.22, .30), .16); roll(m, (-.15, .607, .09), (.16, .607, .07), .026); roll(m, (-.15, .607, .03), (.12, .607, .03), .026); m.soft("leather", (.10, .135, .04), (.13, .08, .15), .02, step=.06)
    # a slope: high toward the audience, a ledge at the speaker's side, a flat shelf for the water
    hy, ly, zb, zf = 1.205, 1.045, .20, -.235; a = math.degrees(math.atan2(hy - ly, zb - zf)); L = math.hypot(hy - ly, zb - zf); cen = V(0, (hy + ly) / 2, (zb + zf) / 2)
    for s in (-1, 1): m.at((s * .285, 0, 0), (0, 90, 0)).__enter__(); m.pad("oak", dens([(-.215, .985), (.245, .985), (.245, ly - .012), (-.205, hy - .012)], .08), .018, .003, 0, rings=(.5, 0), nr=2); m.stack.pop()
    m.bx("oak", (-.29, .985, -.24), (.29, 1.005, .21), .004); m.bx("oak", (-.285, 1.0, .192), (.285, hy - .01, .208), .002)
    with m.at(cen, (-a, 0, 0)): m.box("oak", (0, -.010, 0), (w, .022, L + .02), .004); leather_inset(m, -.262, .262, -L / 2 + .035, L / 2 - .02, .0012); m.box("oak", (0, .012, -L / 2 + .004), (w, .030, .014), .004); m.wear((0, .02, -L / 2), (.20, .04, .05), 1)
    R_ = rotm((-a, 0, 0)); nrm = R_ @ V(0, 1, 0)
    m.bx("oak", (-.29, hy - .012, .185), (.29, hy + .008, .300), .005); m.tube("brassd", spline([(-.27, hy + .035, .20), (-.27, hy + .035, .285), (.27, hy + .035, .285), (.27, hy + .035, .20)], 30) if 0 else [(-.275, hy + .035, .20), (-.275, hy + .035, .285), (.275, hy + .035, .285), (.275, hy + .035, .20)], .0042, 8); [m.cyl("brassd", .0035, hy + .005, hy + .035, (x, 0, .285), sides=8) for x in (-.275, 0, .275)]
    with m.at(cen + nrm * .003, (-a, 0, 0)): paper(m, (.118, 0, .01), .215, .30, 180 - 1.5, "pg_log", .010, uv=(0, 0, .5, 1), seed=1); paper(m, (-.110, 0, .008), .215, .30, 180 + 2, "pg_log", .012, uv=(.5, 0, 1, 1), seed=4); pencil(m, (.02, .002, -L / 2 + .05), 3)
    gx = .20; m.lathe("glass_ware", [(0, .001), (.027, .001), (.030, .004), (.034, .105), (.032, .105), (.0285, .010), (0, .008)], (-gx, hy + .008, .242), sides=28); m.lathe("water", [(0, .0095), (.0285, .0100), (.0305, .068), (0, .068)], (-gx, hy + .008, .242), sides=24)
    with m.at((-.085, hy + .013, .238), (0, 170, 0)):           # the watch, lid up against the rail
        m.lathe("brass_aged", [(0, -.005), (.020, -.005), (.0245, 0), (.0245, .005), (.022, .008)], sides=32); m.lathe("porcelain", [(.022, .0072), (0, .0072)], sides=28); [m.box("dark_in", (.0175 * math.sin(q), .0076, .0175 * math.cos(q)), (.0012, .0004, .005), 0, (0, math.degrees(q), 0)) for q in np.linspace(0, 2 * np.pi, 13)[:-1]]; m.box("dark_in", (.004, .0079, .005), (.0012, .0004, .014), 0, (0, 40, 0)); m.box("dark_in", (-.006, .0079, .003), (.0009, .0004, .018), 0, (0, -65, 0)); m.tube("brass_aged", arc((0, .003, .031), .006, 0, 360, 15, "xz")[:-1], .0012, 5, True)
        m.tube("brass_aged", spline([(0, .002, .036), (.03, -.003, .045), (.05, -.003, .025), (.075, -.003, .035), (.09, -.003, .02)], 20), .0011, 4)
    # a brass strip lamp on two stems, light down the page
    for s in (-1, 1): m.tube("brassd", spline([(s * .11, hy + .0, .262), (s * .11, hy + .13, .262), (s * .11, hy + .19, .20), (s * .11, hy + .195, .13)], 14), .0042, 8)
    with m.at((0, hy + .188, .115), (-16, 0, 0)): strip_shade(m, .34, .038, 6, 174, "brassd", "shade_inner"); m.cyl("tube_lit", .009, -.13, .13, (0, .010, 0), "x", 12)
    label(p, (0, 1.10, .2085), "SPEAK UP", .16, .034)
    p.lamp((0, hy + .186, .112), .6, 2.4, .10, (0, -1, -.42), 62, shadows=False, bulb=.18); p.solid((0, .6, 0), (.58, 1.2, .46)); p.save("Lectern: the audience reads a brass plate, the speaker has a lamp, a glass of water, a watch and the minutes")
ALL = [table_reading_long, table_reading_drum, bookcase_ring_inner, bookcase_ring_outer, bookcase_ring_post, bookcase_revolving, lectern]
