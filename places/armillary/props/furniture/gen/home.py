"""Things the ring room is lived in with: coats, crockery, a bed beside the telescope, supper, and the eighth coffee."""
from fkit import *
from beds import shoe
from kitchen import plate, bowl, fork, knife
def slim(m, f=.6):
    """fewer sides on the small turned things of a crowded piece"""
    L, T = m.lathe, m.tube
    m.lathe = lambda mat, prof, o=(0, 0, 0), ax="y", sides=32, **k: L(mat, prof, o, ax, max(8, int(sides * f)), **k)
    m.tube = lambda mat, pts, r, seg=10, *a, **k: T(mat, pts if len(pts) < 24 or np.ndim(r) else pts[::2], r, max(4, int(seg * .75)), *a, **k)
from desks import leather_inset, specs
from seating import bun, strap, buckle
from lamps import WARM, tag

def coat(m, L=1.12, mat="w_coat", lin="w_lining", seed=2):
    """a greatcoat on its loop: loop at y = 0, hangs down, front +z. Open down the front by a hand, lining showing."""
    g = np.random.default_rng(seed); n, k = 52, 20; ph = g.uniform(0, 6, 5); A = np.radians(np.linspace(8, 346, n)); G = np.zeros((k, n, 3))
    for i, t in enumerate(np.linspace(0, 1, k)):
        e = min(t / .16, 1); w = .070 + .165 * (1 - (1 - e) ** 2) + .050 * t; d = .045 + .035 * e + .040 * t; y = -.02 - t * L
        for j, a in enumerate(A):
            f = .020 * t ** .8 * (math.sin(6 * a + ph[0] + t) + .6 * math.sin(10 * a + ph[1] - t) + .35 * math.sin(15 * a + ph[2])); s, c = math.sin(a), math.cos(a)
            G[i, j] = (w * np.sign(s) * abs(s) ** .85 + f * s, y - .05 * abs(s) ** 1.5 * (1 - e) - .01 * math.sin(3 * a) * t, (d + f) * np.sign(c) * abs(c) ** .8 + .02)
    m.gridm(mat, G); C = G.mean(1, keepdims=True); m.gridm(lin, C + (G - C) * (.965, 1, .93), flip=True)
    for s in (-1, 1):                                        # sleeves, collar leaf, pocket flap
        q = spline([(s * .165, -.085, .01), (s * .232, -.20, .025), (s * .262, -.42, .050), (s * .262, -.66, .075)], 18); m.tube(mat, q, np.linspace(.068, .056, 18), 14, flat=.72); m.tube(lin, [q[-1] + (0, .002, 0), q[-1] - (0, .0015, 0)], .048, 12); m.tube(mat, [q[-3], q[-2]], .062, 14, flat=.74)
        m.at((s * .145, -.70, .128), (4, s * 30, s * 2)).__enter__(); m.box(mat, (0, 0, 0), (.15, .060, .010), .004); m.stack.pop()
        th = np.linspace(0, 1, 10); R_ = np.stack([np.stack([s * (.018 + .085 * np.sin(th * 1.57)), -.045 - .155 * th ** 1.2, .088 + .035 * np.sin(th * 2.4)], 1), np.stack([s * (.070 + .090 * np.sin(th * 1.9) * (1 - th * .55)), -.030 - .145 * th, .060 + .062 * np.sin(th * 2.2)], 1)]); m.gridm("w_hat", R_, flip=s > 0); m.gridm("w_hat", R_ - (0, 0, .003), flip=s < 0)
    m.tube("w_hat", spline([(-.085, -.045, .065), (-.085, -.010, -.005), (0, .012, -.035), (.085, -.010, -.005), (.085, -.045, .065)], 22), .021, 9, flat=.7)
    for y in (-.33, -.46, -.59, -.72):
        for x in (-.055, .085): m.lathe("brassd", [(.0125, 0), (.0125, .003), (.008, .0055), (0, .006)], (x, y, .118 - .03 * y), "z", 14)
def hat(m, pos, rot, mat="w_hat"):
    with m.at(pos, rot):
        n = 41; a = np.linspace(0, 2 * np.pi, n); rows = []
        for r, y, k in ((.090, .012, 0), (.094, .045, 0), (.092, .080, 0), (.086, .105, .2), (.072, .122, .6), (.045, .122, 1), (.012, .118, 1)): rows.append(np.stack([r * .86 * np.cos(a) * (1 - .18 * k * (np.sin(a) > .2) * np.sin(a)), y - .030 * k * np.exp(-(r * np.cos(a) / .028) ** 2), r * 1.10 * np.sin(a)], 1))
        m.gridm(mat, np.array(rows), flip=True); br = [np.stack([r * .88 * np.cos(a), .012 + q * np.cos(a) ** 2 - .010 * (r - .09) / .06 * np.maximum(np.sin(a), 0), r * 1.08 * np.sin(a)], 1) for r, q in ((.090, 0), (.115, .002), (.140, .010), (.152, .022))]; m.gridm(mat, np.array(br), flip=False); m.gridm("w_lining", np.array(br) - (0, .003, 0), flip=True); m.tube(mat, br[-1][:-1], .0026, 6, True)
        m.gridm("dark_in", np.stack([np.stack([.0925 * f * .88 * np.cos(a), y + 0 * a, .0925 * f * 1.12 * np.sin(a)], 1) for y, f in ((.014, 1), (.040, 1.025))]), flip=True)
def scarf(m, x, y, z, mat="w_scarf"):
    for dz, L, ph in ((.032, .74, 0), (-.018, .55, 2)):
        v = np.linspace(0, 1, 18); u = np.linspace(-.5, .5, 13); U, Q = np.meshgrid(u, v); w = .075 + .085 * Q; G = np.stack([x + U * w + .012 * Q * np.sin(3 * Q + ph), y - Q * L, z + dz + .014 * np.sin(U * 13 + ph + Q) * (.5 + Q)], 2); m.gridm(mat, G, flip=True, uv=np.stack([U * .17, Q * L], 2).reshape(-1, 2)); m.gridm(mat, G - (0, 0, .004), uv=np.stack([U * .17, Q * L], 2).reshape(-1, 2)); [m.tube(mat, [G[-1, j], G[-1, j] - (0, .045, 0)], .0022, 4) for j in range(0, 13)]
    m.tube(mat, [(x, y - .012, z + .032), (x, y + .016, z + .008), (x, y - .012, z - .018)], .036, 10, flat=.5)
def coat_rail():
    p = FP("coat_rail"); m = p.m; slim(m, .8); W = 1.50; y = 1.78; k = 6
    m.at((0, .0, .022)).__enter__(); framed(m, "oak", W, 1.90, 5, 1, .07, .022, rails=[0, 1.90]); m.stack.pop(); m.bx("oak", (-W / 2, y - .07, .020), (W / 2, y + .05, .046), .005); m.bx("oak", (-W / 2 - .02, 1.90, 0), (W / 2 + .02, 1.928, .235), .006); nosing(m, "oak", (-W / 2 - .02, .235), (W / 2 + .02, .235), 1.90, 1.928, .010, out=-1)
    for s in (-1, 1): m.at((s * (W / 2 - .05), 1.70, .046), (0, 90, 0)).__enter__(); m.pad("oak", dens([(0, .0), (-.02, .0), (-.10, .09), (-.175, .17), (-.175, .2), (0, .2)][::-1], .06), .024, .004, 0, rings=(.5, 0), nr=2); m.stack.pop()
    xs = [(-.5 + (i + .5) / k) * (W - .12) for i in range(k)]
    for i, x in enumerate(xs): m.cyl("brassd", .022, 0, .004, (x, y, .046), "z", 20); m.tube("brassd", spline([(x, y, .05), (x, y - .005, .085), (x, y + .030, .120), (x, y + .052, .122)], 14), .0062, 8); m.ell("brassd", (x, y + .056, .122), .0105, n=8); m.tube("brassd", spline([(x, y - .008, .05), (x, y - .050, .066), (x, y - .050, .098), (x, y - .030, .104)], 12), .0050, 7); m.ell("brassd", (x, y - .028, .104), .008, n=7)
    for i, t in enumerate(("WET", "DRY", "DRY", "HAT", "BEST", "")): t and label(p, (xs[i], y + .020 - .07 + .0, .0465), None, .01, .01) if 0 else None
    for i, t in enumerate(("WET", "DRY", "WARM", "HAT", "BEST", "SPARE")): label(p, (xs[i], 1.868, .0225), t, .080, .022)
    with m.at((xs[1], y - .020, .125), (0, 6, 0)): coat(m)
    hat(m, (xs[3], y - .055, .140), (62, 0, 8)); scarf(m, xs[2] + .06, y + .03, .125)
    # the bench below is for boots: an oak slat shelf over a zinc tray
    m.bx("oak", (-W / 2, .02, .03), (W / 2, .05, .36), .004); [m.bx("oak", (-W / 2, .34, .045 + i * .106), (W / 2, .365, .135 + i * .106), .004) for i in range(3)]; [m.bx("oak", (s * W / 2, 0, .022), (s * (W / 2 - .035), .36, .36), .005) for s in (-1, 1)]; m.wear((-.3, .365, .35), (.3, .03, .05), 1)
    for (x, a) in ((.30, 4), (.41, -5)):
        with m.at((x, .05, .19), (0, a, 0)): shoe(m, "ltan"); m.tube("ltan", spline([(0, .065, -.055), (0, .14, -.07), (0, .255, -.068)], 10), [.050, .047, .047, .048, .050, .052, .054, .055, .056, .057], 16, flat=1, caps=False); m.tube("dark_in", [(0, .24, -.068), (0, .2435, -.068)], .050, 14); m.tube("ltan", arc((0, .256, -.068), .057, 0, 360, 21, "xz")[:-1], .004, 6, True)
    m.soft("w_moss", (-.47, .388, .18), (.25, .045, .17), .020, (0, 9, 0), step=.07); m.soft("w_moss", (-.46, .425, .175), (.20, .035, .15), .016, (0, -6, 0), step=.07); m.tube("mah", spline([(.63, .05, .16), (.61, .6, .09), (.60, .97, .07), (.60, 1.03, .10), (.60, 1.0, .155)], 24), .0095, 9); m.cyl("brassd", .0115, .0, .05, (.632, .05, .162), sides=12)
    p.solid((0, .95, .03), (W, 1.9, .06)); p.solid((0, .2, .19), (W, .4, .36)); p.solid((xs[1], 1.2, .15), (.5, 1.1, .2)); p.save("Coat rail for the way out: greatcoat, hat, scarf, boots, and six labelled hooks for one wearer")

def jug(m, pos, h=.17, r=.055, mat="porcelain"):
    with m.at(pos): m.lathe(mat, [(0, .003), (r * .7, .003), (r * .74, 0), (r * .78, .004), (r, h * .35), (r * .95, h * .55), (r * .62, h * .82), (r * .72, h), (r * .68, h), (r * .58, h * .82), (r * .9, h * .5), (0, h * .4)], sides=30); m.tube(mat, spline([(-r * .68, h * .92, 0), (-r * 1.25, h * .86, 0), (-r * 1.35, h * .55, 0), (-r * .98, h * .36, 0)], 14), .005, 7, flat=.6); m.tube("bluering", arc((0, h * .9, 0), r * .655, 0, 360, 29, "xz")[:-1], .0015, 5, True); m.ell(mat, (r * .70, h * .97, 0), (.018, .012, .012), n=8)
def loaf(m, pos, yaw):
    a = np.linspace(0, 2 * np.pi, 26); xs = np.r_[-.095, -.090, np.linspace(-.075, .085, 6)]
    sec = lambda k: np.stack([(.052 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .6) * k, .048 + (.050 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** np.where(np.sin(a) > 0, .85, .35)) * (k if k < 1 else 1) + .012 * np.exp(-(np.cos(a) / .5) ** 2) * (np.sin(a) > 0) - .002], 1)
    with m.at(pos, (0, yaw, 0)):
        G = np.array([np.stack([0 * a + x + .002 * np.sin(3 * a), sec(k)[:, 1], sec(k)[:, 0]], 1) for x, k in zip(xs, (.80, .93, 1, 1, 1.01, 1, 1, 1))]); m.gridm("crust", G); m.gridm("crust", G, flip=True); c = G[-1]
        for f in (1,): P = [c.mean(0)] + list(c * (1, .965, .95) + (.0006, .002, 0)); m.add("crumb", P, [(0, i, i + 1) for i in range(1, len(a))] + [(0, i + 1, i) for i in range(1, len(a))], [(q[2], q[1]) for q in P])
        P = [G[0].mean(0)] + list(G[0]); m.add("crust", P, [(0, i, i + 1) for i in range(1, len(a))] + [(0, i + 1, i) for i in range(1, len(a))])
def kitchen_dresser():
    p = FP("kitchen_dresser"); m = p.m; slim(m); W, D, B, H = 1.50, .48, .88, 2.08
    m.bx("ogreen", (-W / 2 + .004, .09, 0), (W / 2 - .004, B - .035, D - .03), .001); m.bx("dark_in", (-W / 2 + .03, 0, .02), (W / 2 - .03, .09, D - .07), 0); m.bx("ogreen", (-W / 2, .075, 0), (W / 2, .10, D), .004); m.bx("oak", (-W / 2 - .02, B - .035, 0), (W / 2 + .02, B, D + .015), .003); nosing(m, "oak", (-W / 2 - .02, D + .015), (W / 2 + .02, D + .015), B - .035, B, .013, out=-1)
    for s in (-1, 1): m.at((s * W / 2, .10, D / 2), (0, 90 * s, 0)).__enter__(); framed(m, "ogreen", D, B - .14, 1, 1, .06, .020); m.stack.pop()
    b = W / 3
    for i in range(3):
        x = (i - 1) * b; o = .09 if i == 0 else 0; drawer(p, (x, B - .035 - .085, D), b - .020, .145, "cup", ("KNIVES", "STRING", "MISC.")[i], o, "ogreen")
        with m.at((x, .11, D - .004)): framed(m, "ogreen", b - .020, B - .035 - .165 - .115, 1, 1, .060, .022); knob(m, (b / 2 - .045, .38, 0), .012)
    # in the open drawer: cutlery laid in rows
    for k in range(5): fork(m, (-.60 + k * .035, B - .135, D + .015), 90); knife(m, (-.42 + k * .03, B - .135, D + .0), 90, .19, "nickel", "ltan")
    [m.wear((x, B, D + .02), (.22, .04, .06), a) for x, a in ((-.1, 1), (.5, .6))]; m.wear((0, .085, D), (.4, .03, .03), .7)
    # rack: boarded back, three shelves with grooves and a rail
    m.bx("ogreen", (-W / 2 + .03, B, .0), (W / 2 - .03, H - .03, .016), .001); [m.bx("dark_in", (x - .001, B + .01, .0155), (x + .001, H - .06, .0165), 0) for x in np.linspace(-W / 2 + .15, W / 2 - .15, 11)]
    prof = [(0, 0), (.27, 0), (.27, .03), (.225, .09), (.185, .19), (.185, H - B - .03), (0, H - B - .03)]
    for s in (-1, 1): m.at((s * (W / 2 - .030), B, 0), (0, -90, 0)).__enter__(); m.pad("ogreen", dens(prof, .1), .024, .004, 0, rings=(.5, 0), nr=2); m.stack.pop()
    m.bx("ogreen", (-W / 2 - .01, H - .035, 0), (W / 2 + .01, H, .225), .009); S = (B + .40, B + .74, B + 1.0)
    for y in S[:2]: m.bx("oak", (-W / 2 + .04, y - .022, .012), (W / 2 - .04, y, .185), .003); m.tube("brassd", [(-W / 2 + .04, y + .095, .150), (W / 2 - .04, y + .095, .150)], .004, 8); m.bx("oak", (-W / 2 + .04, y, .088), (W / 2 - .04, y + .007, .094), .001); m.wear((.1, y, .185), (.4, .03, .02), .8)
    def stand(x, y, r, body="white", lip="rim"):
        with m.at((x, y + r * .985 + .004, .100 - r * .22 + .020), (77, 0, 0)): plate(m, r, body, lip)
    for i, x in enumerate((-.56, -.32, -.08, .16, .40)): stand(x, S[0], .118, "porcelain", "bluering")
    for i, x in enumerate((-.60, -.41, -.22, -.03, .16, .35, .54)): i != 4 and stand(x, S[1], .090, "porcelain", "bluering")
    p.inst("Night", RR + "item_tin_night.tscn", (.56, S[0], .09), (0, 15, 0)); jug(m, (.37 + .19 - .19, B, .13)) if 0 else None
    for i, x in enumerate(np.linspace(-.58, .58, 7)):         # cups on hooks: seven hooks, five cups
        for y in (S[0] - .022,): m.tube("brassd", spline([(x, y, .145), (x, y - .016, .145), (x, y - .026, .156), (x, y - .018, .166)], 9), .0021, 6)
        if i in (2, 5): continue
        with m.at((x, S[0] - .022 - .026 - .046, .158), (0, 0, 0)): m.at((-.0, -.022, 0), (0, 0, 90 + 12 * (i % 2) - 14)).__enter__(); cup(m, -.040, -.066, 0, 0, 0, body="porcelain", lip="bluering", drip=False); m.stack.pop()
    # on the top: jug of spoons, bowls nested, board with the heel of a loaf, the list
    jug(m, (-.56, B, .15), .19, .060); [m.tube("deal", [(-.56 + .01 * k, B + .07, .15), (-.56 + .026 * (k - 1.5), B + .29 + .012 * (k % 2), .15 + .02 * (k % 3 - 1))], [.0045, .0055], 7) or m.ell("deal", (-.56 + .0285 * (k - 1.5), B + .315 + .012 * (k % 2), .15 + .022 * (k % 3 - 1)), (.019, .029, .006), (0, 30 * k, -5 * k + 8), n=9) for k in range(4)]
    for k in range(4): m.at((.55, B + .0175 * k, .17)).__enter__(); bowl(m, .082 - .0015 * k, .058); m.stack.pop()
    m.bx("deal", (-.30, B, .15), (.06, B + .020, .37), .006); loaf(m, (-.19, B + .020, .25), 6); knife(m, (-.02, B + .020, .30), 74, .25, "nickel", "mah"); g = np.random.default_rng(1); [m.box("crumb", (-.06 + g.normal(0, .03), B + .0215, .27 + g.normal(0, .03)), (.004, .003, .003), 0, (0, 40 * k, 0)) for k in range(9)]
    with m.at((.28, B, .28), (0, 0, 0)): plate(m, .118, "porcelain", "bluering"); fork(m, (.02, .010, .0), 62); m.ell("crumb", (-.02, .009, .02), (.008, .003, .006), n=6)
    m.box("card", (.02, B + .22, .020), (.15, .21, .0012), 0, (0, 0, -1.5)); m.ell("brassd", (.02, B + .315, .022), (.005, .005, .003), n=6); p.text("PLATES\\n\\nsix large\\nsix small\\none at a time", (.02, B + .215, .0212), (0, 0, -1.5), .024, (.16, .16, .24))
    p.solid((0, B / 2, D / 2), (W, B, D)); p.solid((0, 1.48, .1), (W, 1.2, .2)); p.save("Painted kitchen dresser: blue-ringed plates in a rack with one gap, cups on hooks, a loaf, the open knife drawer")

def bed_deck_settle():
    p = FP("bed_deck_settle"); m = p.m; W, D, H = 1.98, .80, .36; cx = -.38; m.at((cx, 0, 0)).__enter__()
    for s in (-1, 1):
        for z in (-D / 2 + .035, D / 2 - .035): m.turn("oak", [(.022, 0), (.030, .02), (.024, .05), (.030, .16), (.034, .20), (.034, .36), (.034, .58 if z < 0 else .56), (.024, .60), (.030, .625), (.018, .645), (0, .648)], (s * (W / 2 - .01), 0, z), sides=16)
        m.bx("oak", (s * (W / 2 - .025), .50, -D / 2 + .03), (s * (W / 2 + .005), .545, D / 2 - .03), .010); m.bx("oak", (s * (W / 2 - .025), H - .11, -D / 2 + .03), (s * (W / 2 + .005), H, D / 2 - .03), .005); [m.turn("oak", [(.008, H), (.013, H + .05), (.008, H + .09), (.010, .5)], (s * (W / 2 - .01), 0, z), sides=10) for z in np.linspace(-.24, .24, 5)]
    for z in (-D / 2 + .035, D / 2 - .035): m.bx("oak", (-W / 2, H - .11, z - .016), (W / 2, H, z + .016), .006)
    m.bx("oak", (-W / 2, .50, -D / 2 + .02), (W / 2, .555, -D / 2 + .05), .010); [m.turn("oak", [(.008, H), (.013, H + .05), (.008, H + .09), (.010, .5)], (x, 0, -D / 2 + .035), sides=9) for x in np.linspace(-.86, .86, 13)]; m.bx("deal", (-W / 2, H - .05, -D / 2 + .03), (W / 2, H - .03, D / 2 - .03), 0)
    m.wear((.1, H, D / 2 - .02), (.4, .05, .05), 1)
    # a canvas roll opened along it: ground flap over the foot, straps hanging, flannel turned down
    m.soft("c_canvas", (0, H + .035, .0), (1.90, .10, .70), .035, dent=.012, seed=4); m.soft("c_tick", (-.02, H + .105, .0), (1.82, .075, .64), .034, dent=.015, seed=2); m.pillow("c_linen", (-.70, H + .205, -.01), (.40, .15, .56), (0, 4, -12), .42, 5, piping="c_linen")
    S = [sbox((0, H + .07, 0), (1.90, .16, .70), .04), sell((.80, H + .20, 0), (.13, .12, .36)), sell((-.70, H + .18, 0), (.21, .08, .28)), sbox((0, H / 2, 0), (W + .03, H, D + .01), .01), sbox((0, .46, -D / 2 + .035), (W, .19, .05), .012), sbox((W / 2 - .01, .46, 0), (.05, .18, D), .01)]
    def init(U, Q): a, b, h = folded(U, Q, (1, -.42), -.52, .055); return np.stack([a * .84 - .04, H + .21 + h + ruck(a, b, .055, 9, 7, (8, 19)), b * .84 + .11], 1)
    c = drape("decksettle", S, 1.56, 1.45, init, sp=.036, seed=5, steps=320, thick=.014, self_d=1.25); m.sheet("c_madder", c, "c_cush_navy", .0035)
    th = np.linspace(0, 2 * np.pi * 2.3, 44); sp_ = np.stack([.80 + (.035 + .0055 * th) * np.cos(th), H + .205 + (.030 + .0055 * th) * np.sin(th)], 1)
    Gz = np.array([[(a, b + .004 * math.sin(9 * z + i), z) for i, (a, b) in enumerate(sp_)] for z in np.linspace(-.345, .345, 9)]); m.gridm("c_canvas", Gz); m.gridm("c_canvas", Gz * (1, 1, 1) - (0, .002, 0), flip=True)
    for z in (-.20, .20): m.tube("ltan", arc((.80, H + .205, z), .122, 0, 360, 27, "xy")[:-1], .012, 6, True, flat=1); buckle(m, (.80, H + .334, z)) if 0 else m.box("brassd", (.80, H + .333, z), (.034, .008, .034), .002)
    for x in (.52, .64):                                      # bedroll straps, undone
        q = spline([(x, H + .02, .36), (x + .006, H - .03, .395), (x - .01, H - .13, .402), (x + .012, H - .24, .408)], 14); m.tube("ltan", q, .013, 7, flat=.2)
        m.tube("brassd", [V(*q[-1]) + d for d in ((-.018, .01, .002), (.018, .01, .002), (.018, -.02, .002), (-.018, -.02, .002))], .0024, 6, True)
    y = top(c, .10, .16, .09); p.book("face_down", (cx + .10, y - .010, .16), (-2, -28, 1), (.13, .025, .195), 33, TX + "pages_novel.jpg", split=.55)
    # reading setup: a post at the head with a brass lamp on a joint, a swing shelf, a board of tonight's stars
    px, pz = -W / 2 - .07, .30; m.cyl("brassd", .012, 0, 1.52, (px, 0, pz), sides=14); m.lathe("brassd", [(0, 0), (.10, 0), (.10, .008), (.03, .022), (.014, .04)], (px, 0, pz), sides=28); m.ell("brassd", (px, 1.525, pz), .017, n=10)
    m.cyl("brassd", .020, .655, .715, (px, 0, pz), sides=16); m.tube("brassd", [(px, .68, pz), (px + .05, .68, pz + .10), (px + .14, .68, pz + .19)], .008, 8); m.stack.pop(); px += cx
    o = rrect(.38, .25, .03); m.slab("oak", [(a + px + .17, b + pz + .24) for a, b in o], .690, .708, .002); m.wear((px + .17, .70, pz + .36), (.12, .03, .03), 1)
    cup(m, px + .07, .708, pz + .20, 200, .45); ring(m, px + .15, .7082, pz + .17); specs(m, (px + .25, .7088, pz + .25), 200); pencil(m, (px + .20, .7085, pz + .31), 15); m.box("lox", (px + .29, .712, pz + .175), (.085, .008, .13), .002, (0, 12, 0))
    m.box("oak", (px + .012, 1.30, pz - .01), (.016, .30, .22), .003, (0, 0, 0)); m.quad("card", (px + .0215, 1.305, pz - .01), .19, .26, (0, 90, 0), n=1)
    p.text("TONIGHT, IF IT CLEARS\\n\\nCapella      21.40\\nAldebaran    22.15\\nthe Pole     any time\\n\\nIf it does not clear:\\nch. 9", (px + .0222, 1.305, pz - .01), (0, 90, 0), .0175, (.14, .14, .22), "Caveat.ttf")
    m.cyl("brassd", .019, 1.04, 1.09, (px, 0, pz), sides=16); clip_lamp(p, (px, 1.06, pz), (cx - .30, .66, .05), light=1.5, rng=2.4)
    # the telescope stands where a hand reaches it from the pillow's other end
    p.inst("Telescope", PR + "personal/telescope.tscn", (1.06, 0, .02), (0, -8, 0)); m.soft("c_cush_navy", (1.02, .035, .60), (.38, .07, .34), .03, (0, 20, 0), dent=.012)
    for s, a in ((-1, 5), (1, -12)):
        with m.at((cx - .45 + s * .065, 0, D / 2 + .17), (0, 180 + a, 0)): shoe(m, "ltan")
    p.solid((cx, .27, 0), (W, .54, D)); p.solid((1.06, .5, .02), (.5, 1.0, .5)); p.note("Lie on the left side and the eyepiece can be reached without getting up. Lie on the right and it cannot, but that is the side one sleeps on.", (px + .03, 1.305, pz - .01), (.06, .3, .24), "Read the star list"); p.save("Bed for the ring room: a canvas bedroll on an oak spindle settle, telescope at the foot, lamp, swing shelf and tonight's stars")

def coffee_drip():
    p = FP("coffee_drip"); m = p.m; B = .60; w = .17
    # low oak cabinet-stand with one drawer
    for s in (-1, 1):
        for z in (-1, 1): m.bx("oak", (s * .19 - .018, 0, z * .15 - .018), (s * .19 + .018, B - .025, z * .15 + .018), .004); m.cyl("brassd", .013, 0, .004, (s * .19, 0, z * .15), sides=12)
        m.bx("oak", (s * .19 - .010, B - .14, -.15), (s * .19 + .010, B - .025, .15), .002); m.bx("oak", (s * .19 - .010, .15, -.15), (s * .19 + .010, .18, .15), .003)
    m.bx("oak", (-.19, B - .14, -.160), (.19, B - .025, -.14), .002); m.bx("oak", (-.20, .165, -.155), (.20, .182, .155), .004); board_top(m, "oak", .46, .38, B, .025, r=.009); drawer(p, (0, B - .083, .160), .335, .108, "knob", "FILTERS", 0); m.wear((.05, B, .19), (.14, .03, .04), 1)
    p.inst("Mill", RR + "item_hand_mill.tscn", (-.08, .182, .0), (0, 25, 0)); [m.lathe("white", [(0, .001), (.045, .001), (.045, .012), (0, .012)], (.10, .182 + .0125 * k, -.02), sides=24) for k in range(3)]
    T = B; zc = -.055                                          # tower: two mahogany posts, brass collars, three rings of glass
    m.bx("mah", (-.155, T, zc - .10), (.155, T + .028, zc + .105), .007); [m.turn("mah", [(.016, .028), (.018, .04), (.0105, .055), (.0105, .46), (.014, .47), (.0105, .48), (.0105, .915), (.016, .925), (.010, .94), (0, .955)], (s * .128, T, zc), sides=14) for s in (-1, 1)]
    for y in (.300, .590, .805): m.bx("mah", (-.145, T + y - .008, zc - .020), (-.058, T + y + .008, zc + .020), .004); m.bx("mah", (.058, T + y - .008, zc - .020), (.145, T + y + .008, zc + .020), .004); m.lathe("brassd", [(.055, T + y - .006), (.063, T + y - .006), (.063, T + y + .006), (.055, T + y + .006), (.055, T + y - .006)], (0, 0, zc), sides=32); [m.cyl("brassd", .009, 0, .010, (s * .128, T + y, zc + .020), "z", 12) for s in (-1, 1)]
    G = "glass_ware"; gl = lambda pr, mt=G, s=32: m.lathe(mt, [(r, T + y) for r, y in pr], (0, 0, zc), sides=s)
    def globe(y0, r, neck, lo, hi): a = np.radians(np.linspace(lo, hi, 15)); return [(r * math.cos(q), y0 + r * math.sin(q)) for q in a]
    gl(globe(.845, .078, 0, -80, 68)); gl([(.029, .917), (.030, .945), (.034, .950)]); a = np.radians(np.linspace(-85, 8, 10)); gl([(.075 * math.cos(q), .845 + .075 * math.sin(q)) for q in a] + [(0, .8555)], "water"); m.lathe("mah", [(.027, T + .935), (.030, T + .95), (.022, T + .968), (0, T + .970)], (0, 0, zc), sides=20)
    g = np.random.default_rng(2); [m.box("clear", (g.uniform(-.045, .045), T + .855 + g.uniform(-.004, .012), zc + g.uniform(-.045, .045)), (.026, .022, .024), .004, tuple(g.uniform(-25, 25, 3))) for _ in range(6)]
    gl([(.012, .768), (.012, .735), (.0045, .720), (.0035, .700)], s=14); m.cyl("brassd", .010, -.020, .020, (0, T + .742, zc), "x", 14); m.tube("brassd", [(.018, T + .742, zc), (.034, T + .742, zc)], .0035, 8); m.box("brassd", (.040, T + .742, zc), (.006, .030, .012), .002)
    gl([(.010, .512), (.045, .535), (.050, .550), (.050, .668), (.053, .672)]); gl([(.006, .532), (.044, .541), (.047, .551), (.047, .628), (.020, .634), (0, .632)], "beans"); gl([(.046, .636), (0, .636)], "white", 24)    # the bed, paper on top
    th = np.linspace(0, 2 * np.pi * 5, 90); m.tube(G, np.stack([.030 * np.cos(th), T + .495 - .145 * th / th[-1], zc + .030 * np.sin(th)], 1), .0042, 7); m.tube("brew", np.stack([.030 * np.cos(th), T + .495 - .145 * th / th[-1], zc + .030 * np.sin(th)], 1), .0022, 5); m.tube(G, [(0, T + .513, zc), (.012, T + .500, zc), (.030, T + .495, zc)], .0042, 7); m.tube(G, [(.030, T + .350, zc), (.010, T + .340, zc), (0, T + .318, zc)], .0042, 7); gl([(.040, .334), (.040, .512)], s=26)
    gl([(0, .031), (.072, .031), (.080, .040), (.078, .060), (.030, .215), (.022, .235), (.022, .275), (.027, .281)]); gl([(0, .034), (.070, .034), (.0765, .042), (.0745, .060), (.0585, .125), (0, .125)], "brew"); [m.quad("porcelain", (.0, T + y, zc + .079 - (y - .06) * .31 * 1.0), .018, .0012, (-17, 0, 0), n=1) for y in (.075, .095, .115, .135, .155)]
    m.sub = None; p.sub2 = getattr(p, "sub2", "") + '[sub_resource type="SphereMesh" id="drop"]\nradius = 0.0032\nheight = 0.0078\nradial_segments = 10\nrings = 5\n\n'
    for nm, y, f, mt in (("DropWater", .697, .058, "water"), ("DropCoffee", .314, .185, "brew")): p.node(nm, "MeshInstance3D", position=V(0, T + y, zc), mesh='SubResource("drop")', script=p.res("Script", FR + "drip.gd"), fall=f, cast_shadow=0, surface_material_override__0=None)
    # what it is for: a slate that checks the chronometer against the coffee
    with m.at((.145, B + .0, .125), (-14, -16, 0)): m.box("oak", (0, .075, 0), (.125, .150, .010), .002); m.box("slate", (0, .075, .0052), (.105, .130, .001), 0)
    R_ = rotm((0, -16, 0)) @ rotm((-14, 0, 0)); p.text("drops      3 600\\nchronometer\\n           1 h 00 m 04 s\\n\\nThe coffee is right.", V(.145, B, .125) + R_ @ V(0, .078, .0062), euler(R_), .0125, (.85, .84, .78), "Caveat.ttf")
    cup(m, -.165, B, .125, 200, 0, body="porcelain", lip="bluering"); m.lathe("stain", [(.014, B + .0006), (0, B + .0006)], (-.07, 0, .135), sides=14)
    p.note("Cold drip. One drop a second, eight hours, one flask.\\n\\nI started it to have coffee in the morning. Then I counted it against the chronometer, for company, and the chronometer was four seconds out.\\n\\nThe chronometer has been corrected.", (.145, B + .08, .13), (.14, .17, .06), "Read the slate"); p.solid((0, B / 2, 0), (.46, B, .38)); p.solid((0, B + .45, zc), (.3, .9, .2)); p.save("The eighth coffee: a cold-drip tower of laboratory glass, one drop a second, used to check the chronometer")

def side_table():
    p = FP("side_table"); m = p.m; H = .62; r = .25; a = np.linspace(0, 2 * np.pi, 73); f = r * (1 + .022 * np.abs(np.cos(a * 6)) ** .5 * 1.0)
    rows = [(0, H - .022), (.9, H - .022), (1, H - .014), (1.0, H + .002), (.975, H + .007), (.95, H + .002), (.935, H - .004), (0, H - .004)]; m.gridm("mah", np.array([np.stack([f * k * np.cos(a), 0 * a + y, f * k * np.sin(a)], 1) for k, y in rows]), flip=False); m.wear((.1, H, .22), (.14, .03, .08), 1)
    m.turn("mah", [(.030, .20), (.040, .22), (.026, .25), (.020, .28), (.034, .35), (.036, .39), (.018, .45), (.016, .54), (.026, .555), (.05, .565)], sides=20); m.bx("mah", (-.06, H - .058, -.06), (.06, H - .022, .06), .005); m.box("brassd", (0, H - .034, .066), (.03, .014, .012), .003)
    for k in range(3):
        with m.at((0, 0, 0), (0, 90 + 120 * k, 0)): m.tube("mah", spline([(.02, .23, 0), (.10, .22, 0), (.18, .10, 0), (.225, .028, 0), (.265, .020, 0)], 18), np.linspace(.024, .013, 18), 9); m.ell("mah", (.262, .016, 0), (.026, .016, .018), n=9); m.wear((.25, .03, 0), (.05, .03, .04), .9)
    p.book("closed", (-.05, H - .004, -.03), (0, 20, 0), (.15, .034, .22), 41); p.book("closed", (-.045, H + .030, -.03), (0, 5, 0), (.13, .024, .19), 8); specs(m, (-.06, H + .0555, -.02), 30); cup(m, .125, H - .004, .09, 160, .3, body="porcelain", lip="bluering"); ring(m, .07, H - .0035, .15)
    p.solid((0, H - .02, 0), (.44, .05, .44)); p.solid((0, .25, 0), (.2, .5, .2)); p.save("Piecrust tilt-top table for the arm of a chair, two books and a cup")

def folding_screen():
    p = FP("folding_screen"); m = p.m; w, H = .62, 1.76; A = (28, -24, 30); c = V(-.84, 0, -.10); mats = (("map_03_tide", (.10, 0, .50, 1)), ("map_05_net", (.28, 0, .68, 1)), ("map_09_meridian", (.5, 0, .9, 1)))
    import glob
    have = [pathlib.Path(q).stem for q in sorted(glob.glob(str(PROPS / "charting/mat/map_*.tres")))]
    for i, a in enumerate(A):
        R_ = rotm((0, a, 0)); mid = c + R_ @ V(w / 2, 0, 0)
        with m.at(mid, (0, a, 0)):
            for s in (-1, 1): m.bx("mah", (s * w / 2, 0, -.013), (s * (w / 2 - .042), H, .013), .004)
            for y0, y1 in ((.10, .16), (.55, .595), (H - .055, H)): m.bx("mah", (-w / 2 + .04, y0, -.012), (w / 2 - .04, y1, .012), .004)
            m.bx("w_moss", (-w / 2 + .04, .16, -.005), (w / 2 - .04, .55, .005), 0); m.bx("c_linen", (-w / 2 + .04, .595, -.005), (w / 2 - .04, H - .055, .004), 0); k = have[(2, 5, 8)[i] % len(have)]; h = H - .055 - .595; u = (w - .084) / h / (2560 / 1820); m.quad(k, (0, .595 + h / 2, .0052), w - .084, h, uv=((.06, .30, .5)[i], 0, (.06, .30, .5)[i] + u, 1), n=1)
            nails_ = [(s * (w / 2 - .052), y) for s in (-1, 1) for y in np.arange(.625, H - .06, .09)]; [m.dome("brass_aged", (x, y, .0055), .0042, 2, 1, 5) for x, y in nails_]; m.wear((-w / 2 if i else w / 2, 1.05, 0), (.03, .16, .03), .9)
            if i < 2: [m.cyl("brassd", .007, y - .035, y + .035, (w / 2 + .003, 0, 0), sides=10) for y in (.25, 1.5)]
        c = c + R_ @ V(w + .006, 0, 0); p.solid(mid + (0, H / 2, 0), (w, H, .03), (0, a, 0))
    R_ = rotm((0, A[2], 0)); q = c - R_ @ V(w * .42, 0, 0)
    with m.at(q + (0, H, 0), (0, A[2], 0)):                   # a necktie let down over the top rail, both ends at the front of their own side
        path = [(-.34, -.018, .012), (-.10, -.018, .016), (-.004, -.016, .020), (.003, 0, .022), (-.004, .016, .024), (-.16, .019, .030), (-.44, .024, .041), (-.50, .026, .043)]
        for dx, rot in ((0, 0),): G = np.array([[(u * hw + .05 * abs(y) * (1 if z > 0 else -.6), y, z + .003 * (1 - u * u) * np.sign(z)) for u in (-1, -.5, 0, .5, 1)] for y, z, hw in path]); m.gridm("c_tie", G, flip=True); m.gridm("c_tie", G, flip=False)
        a, b, mid = G[-1][0], G[-1][-1], G[-1].mean(0) - (0, .045, 0); m.add("c_tie", [a, b, mid], [(0, 2, 1), (0, 1, 2)])
    p.save("Three-leaf screen papered with superseded charts, a necktie over the last leaf")

def umbrella_stand():
    p = FP("umbrella_stand"); m = p.m; w = .17
    for s in (-1, 1):
        for z in (-1, 1): m.bx("oak", (s * w - .014, 0, z * .12 - .014), (s * w + .014, .66, z * .12 + .014), .004); m.cyl("brassd", .010, .66, .672, (s * w, 0, z * .12), sides=12)
    for y in (.10, .60): [m.bx("oak", (-w, y, z * .12 - .009), (w, y + .035, z * .12 + .009), .003) for z in (-1, 1)]; [m.bx("oak", (s * w - .009, y, -.12), (s * w + .009, y + .035, .12), .003) for s in (-1, 0, 1)]
    m.bx("brassd", (-w + .01, .04, -.11), (w - .01, .048, .11), .002); [m.bx("brassd", a, b, .001) for a, b in (((-w + .01, .04, -.11), (w - .01, .075, -.106)), ((-w + .01, .04, .106), (w - .01, .075, .11)), ((-w + .01, .04, -.11), (-w + .014, .075, .11)), ((w - .014, .04, -.11), (w - .01, .075, .11)))]; m.wear((.05, .635, .12), (.1, .02, .02), 1)
    a, b = V(-.10, .05, .03), V(-.115, .88, .075); L = lambda t: a + (b - a) * t; n = 17; th = np.linspace(0, 2 * np.pi, n * 2 + 1)   # a rolled umbrella
    Gg = np.array([[L(t) + V(r * math.cos(q + 2.5 * t) * (1 + .22 * (i % 2)), 0, r * math.sin(q + 2.5 * t) * (1 + .22 * (i % 2))) for i, q in enumerate(th)] for t, r in zip(np.linspace(.10, .80, 12), (.006, .016, .021, .024, .026, .027, .027, .026, .023, .019, .015, .010))]); m.gridm("w_lining", Gg, flip=True); m.tube("mah", spline([L(0), L(.8), L(1.02), L(1.10) + (-.02, .0, .0), L(1.08) + (-.065, 0, 0), L(1.0) + (-.07, 0, 0)], 30), .0075, 9); m.tube("brassd", [L(.0), L(.09)], .004, 8); m.tube("brassd", [L(.82), L(.845)], .0095, 10)
    for x, z, lx, c_ in ((.10, -.04, .03, 0), (.06, .05, -.02, 1)):                                     # ranging poles, red and white
        q0, q1 = V(x, .05, z), V(x + lx, 1.62 - .1 * c_, z - .05); m.tube("steel_bright", [q0, q0 + (q1 - q0) * .05], [.002, .012], 9); [m.tube(("w_scarf", "ocream")[k % 2], [q0 + (q1 - q0) * (.05 + .95 * k / 6), q0 + (q1 - q0) * (.05 + .95 * (k + 1) / 6)], .0125, 11) for k in range(6)]
    m.tube("oak", spline([(-.05, .05, -.05), (-.07, .5, -.07), (-.085, .86, -.085), (-.085, .93, -.10), (-.085, .92, -.15)], 20), .0095, 9); roll(m, (.02, .05, -.06), (.045, 1.02, -.085), .030, "chartroll")
    tag(p, (-.17, .50, .136), "last used\\nday 1", 0, .058, .038, .0115, string=(-.170, .615, .135)); p.solid((0, .33, 0), (.37, .66, .27)); p.save("Stand for two ranging poles, a stick, a roll of chart, and an umbrella last used on day 1")

def supper_trolley():
    p = FP("supper_trolley"); m = p.m; W, D = .74, .46; ys = (.24, .72)
    for s in (-1, 1):
        for z in (-1, 1): m.cyl("brassd", .0095, .055, .80 if s < 0 else .80, (s * (W / 2 - .02), 0, z * (D / 2 - .02)), sides=12); m.cyl("rubber", .036, -.011, .011, (s * (W / 2 - .02), .036, z * (D / 2 - .02)), "x" if 0 else "z", 20); m.cyl("brassd", .016, -.013, .013, (s * (W / 2 - .02), .036, z * (D / 2 - .02)), "z", 14); m.ell("brassd", (s * (W / 2 - .02), .803, z * (D / 2 - .02)), .013, n=8)
    for y in ys:
        m.bx("mah", (-W / 2 + .005, y - .018, -D / 2 + .005), (W / 2 - .005, y, D / 2 - .005), .004); m.tube("brassd", [(-W / 2 + .02, y + .045, -D / 2 + .02), (W / 2 - .02, y + .045, -D / 2 + .02), (W / 2 - .02, y + .045, D / 2 - .02), (-W / 2 + .02, y + .045, D / 2 - .02)], .0045, 8, True)
    m.tube("brassd", spline([(-W / 2 + .02, .79, -D / 2 + .02), (-W / 2 - .05, .84, -D / 2 + .02), (-W / 2 - .09, .85, -D / 2 + .04)], 10), .0085, 10); m.tube("brassd", spline([(-W / 2 + .02, .79, D / 2 - .02), (-W / 2 - .05, .84, D / 2 - .02), (-W / 2 - .09, .85, D / 2 - .04)], 10), .0085, 10); m.cyl("mah", .014, -D / 2 + .035, D / 2 - .035, (-W / 2 - .09, .85, 0), "z", 16); m.wear((-W / 2 - .09, .85, .05), (.03, .03, .12), 1)
    y = ys[1]; m.slab("c_linen", [(-.33, -.19), (.33, -.19), (.33, .19), (-.33, .19)], y + .0005, y + .0025, .0005)
    with m.at((.05, y + .003, .01)): plate(m, .135, "porcelain", "bluering"); m.lathe("steel_bright", [(.112, .020), (.114, .024), (.113, .040), (.100, .085), (.070, .120), (.030, .137), (0, .140)], sides=44); m.turn("brassd", [(.006, .138), (.005, .150), (.012, .160), (.010, .170), (0, .173)], sides=14)
    fork(m, (-.135, y + .003, .03), 90); knife(m, (.235, y + .003, .02), 90, .21, "nickel", "ltan"); m.box("c_linen", (-.20, y + .009, .02), (.075, .012, .17), .004, (0, 4, 0)); m.tube("brassd", arc((-.20, y + .010, .02), .022, 0, 360, 17, "xy")[:-1], .003, 6, True)
    with m.at((.27, y + .003, -.13)): m.lathe("glass_ware", [(0, .001), (.032, .001), (.032, .003), (.005, .007), (.004, .070), (.018, .082), (.034, .110), (.035, .140), (.030, .170)], sides=28); m.lathe("lox", [(.004, .078), (.017, .084), (.031, .108), (0, .108)], sides=22)
    with m.at((-.28, ys[0], -.11)): m.lathe("glass_ware", [(0, .002), (.036, .002), (.038, .008), (.038, .175), (.030, .205), (.014, .225), (.0135, .290), (.016, .295)], sides=26); m.lathe("dark_in", [(.0355, .006), (.0355, .120), (0, .120)], sides=20); m.cyl("crust", .012, .285, .310, sides=12); m.quad("paper", (0, .10, .0386), .05, .06, n=3, bend=-.007)
    m.soft("c_towel", (.17, ys[0] + .02, .02), (.26, .035, .20), .014, (0, 5, 0), step=.07); m.soft("c_towel", (.165, ys[0] + .052, .02), (.24, .03, .19), .013, (0, -3, 0), step=.07); m.lathe("porcelain", [(.022, 0), (.024, .004), (.016, .03), (.019, .045), (.010, .055), (0, .056)], (-.05, y + .003, -.15), sides=18); m.lathe("porcelain", [(.022, 0), (.024, .004), (.016, .03), (.019, .045), (.010, .055), (0, .056)], (.005, y + .003, -.155), sides=18)
    m.box("card", (-.24, y + .038, -.14), (.10, .070, .0012), 0, (-16, 12, 0)); R_ = rotm((0, 12, 0)) @ rotm((-16, 0, 0)); p.text("SUPPER\\nDress: yes", V(-.24, y + .038, -.14) + R_ @ V(0, 0, .0012), euler(R_), .0165, (.15, .13, .12), SERIF)
    p.solid((0, .4, 0), (W, .8, D)); p.save("Two-tier supper trolley: one plate under a cover, one glass, a napkin in its ring, a card about dress")
ALL = [coat_rail, kitchen_dresser, bed_deck_settle, coffee_drip, side_table, folding_screen, umbrella_stand, supper_trolley]
