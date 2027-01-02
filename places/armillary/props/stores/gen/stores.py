"""The Stores."""
from parts import *
from kit import save, PAL
import itertools
ROOM = "Stores"; G = np.random.default_rng(5)
def tin(m, n, c, face, r=.037, h=.108):
    with m.at(c, (0, face, 0)):
        wrap(m, n, r, .004, h - .004, 132, edge=True, seg=9)
        for y in (0, h - .005): m.lathe("tinplate", [(r + .0012, y), (r + .0012, y + .005)], 14, sharp=40, caps=False)
        m.lathe("tinplate", [(r + .0012, h), (r - .003, h), (r - .003, h - .003), (0, h - .003)], 14, caps=False)
def tins_wall():
    m = Mesh(); W, D, cw = 2.72, .34, .26; ys = [.10, .46, .82, 1.18, 1.54]; L = [("milk", 4 / 120), ("soup", 31 / 72), ("peaches", 39 / 60), ("tomatoes", 26 / 72), ("oatmeal", 16 / 48)]
    for x in (-W / 2, W / 2): m.box("oak_uv", (x, 1.0, 0), (.035, 2.0, D), .004)
    m.box("oak_uv", (0, 1.985, .0), (W + .11, .035, D + .04), .005); m.box("oak_uv", (0, .04, -.02), (W - .03, .08, D - .06), .003)
    for x in np.arange(-W / 2 + .12, W / 2, .2): m.box("oak_uv", (x, 1.02, -D / 2 + .006), (.197, 1.9, .012), .002)
    for y, (n, used) in zip(ys, L):
        m.box("oak_uv", (0, y - .012, .004), (W - .03, .024, D - .01), .003)
        for k in range(10):
            x0 = -1.3 + cw * (k + .5)
            if k: m.quad("brass", (x0 - cw / 2, y - .012, D / 2 + .0012), .003, .024)
            pic(m, f"wk{k}", (x0, y - .012, D / 2 + .0008), .115)
            left = 12 - round(12 * min(1, max(0, used * 10 - k)))       # tins still in this thirty-day block: 3 wide, 2 high, 2 deep
            order = [(d, a, h) for d, h, a in itertools.product((0, 1), (0, 1), (2, 1, 0))]
            for d, a, h in order[:left]:
                if d == 1 and left == 12: pass
                if d == 0 and left == 12: continue                      # hidden behind a full front row
                tin(m, n, (x0 - .079 + a * .079 + G.uniform(-.0015, .0015), y + h * .1085, -.075 + d * .165 + (G.uniform(-.004, .004))), G.normal(0, 7))
    # the plumb line: a slide moved along one day at a time. Left of it should be bare, right of it full
    x = -1.3 + 117 / 300 * 2.6; z = D / 2 + .035
    m.cyl("brass", (-1.33, 1.955, z), (1.33, 1.955, z), .005, 8)
    for s in (-1.33, 0, 1.33): m.box("brass", (s, 1.96, z - .014), (.014, .02, .03), .002)
    m.box("brass", (x, 1.955, z), (.03, .026, .022), .003); m.cyl("red_lead", (x, .30, z), (x, 1.95, z), .0016, 5); m.lathe("brass", [(.002, .205), (.016, .262), (.016, .285), (.005, .295), (.005, .31)], 14, c=(x, 0, z))
    for j, (n, a) in enumerate((("marmalade", -9), ("marmalade", 12), ("syrup", 4), ("cocoa", 0), ("cocoa", -14), ("cocoa", 8))): tin(m, n, (.72 + j * .095, 2.004, .03), a, .042, .12)
    save("tins_wall", m, [((0, 1, 0), (W + .1, 2.0, D + .04))], ROOM, "A wall of tins that is also a graph: each shelf one food, each bay thirty days, and a red plumb line slid along to today. Bare to the left and full to the right would be on schedule; the peaches are far ahead of it, the condensed milk has hardly been touched.")
def small_crates():
    for nm, s, f, e, what in (("crate_large", (.95, .55, .62), [("s_prov", 0, .30, .62), ("up", -.34, .44, .1)], [("t23", 0, .36, .34)], "Large provisions crate, rope handles, count chalked on the end."),
                              ("crate_medium", (.62, .40, .44), [("s_books", 0, .21, .36)], [("s_gross", 0, .09, .3), ("t7", 0, .25, .24)], "Medium crate: BOOKS, HEAVY."),
                              ("crate_small", (.42, .26, .32), [("s_lamps", 0, .14, .22)], [("t13", 0, .15, .2)], "Small crate of lamps.")):
        m = Mesh(); crate(m, *s, f, e, handle=s[0] > .6); save(nm, m, [((0, s[1] / 2, 0), (s[0] + .02, s[1] + .014, s[2] + .03))], ROOM, what)
def crate_stack():
    m = Mesh()
    with m.at((-.33, 0, 0), (0, 2, 0)): crate(m, .95, .5, .6, [("s_prov", .03, .28, .62), ("up", -.33, .38, .1), ("t18", .2, .09, .24)], [("t18", 0, .3, .32)], handle=True)
    with m.at((.60, 0, .02), (0, -4, 0)): crate(m, .72, .42, .5, [("s_books", 0, .22, .4)], [("t7", 0, .22, .26)], handle=True)
    with m.at((-.45, .514, -.02), (0, -3, 0)): crate(m, .62, .38, .46, [("s_books2", 0, .2, .38)], [("s_gross", 0, .1, .3), ("t13", 0, .25, .3)])
    with m.at((.15, .514, .01), (0, 5, 0)): crate(m, .44, .3, .36, [("s_soap", 0, .16, .3)], [("t7", 0, .15, .2)])
    with m.at((.62, .434, .0), (0, 8, 0)): crate(m, .5, .34, .38, [("s_valves", .03, .18, .3), ("fragile", -.15, .07, .07)], [("fragile", 0, .17, .12)])
    with m.at((-.47, .908, -.03), (0, 7, 0)): crate(m, .48, .3, .36, [("s_paper", 0, .17, .32)], [("t31", 0, .15, .26)])
    with m.at((.62, .788, -.01), (0, -6, 0)): crate(m, .4, .24, .3, [("s_ink", 0, .12, .24)])
    with m.at((.17, .834, .02), (0, 14, 0)): m.box("iron", (0, .008, 0), (.42, .016, .02), .004); m.box("iron", (.215, .018, 0), (.03, .012, .045), .003, (0, 0, 38))
    save("crate_stack", m, [((-.33, .26, 0), (1.0, .53, .68)), ((.62, .4, 0), (.78, .8, .56)), ((-.3, .85, 0), (1.0, .72, .5))], ROOM, "Seven crates stacked by someone who reads the labels: BOOKS, HEAVY under BOOKS, ALSO HEAVY; counts in chalk, the crowbar left on top where it was last wanted.")
def strands(m, c, rx, rz, n, h=.03, mat="woodwool", seed=1, holes=(), mound=True):
    """wood wool: curled shavings over a low mound; holes = (x, z, radius) kept clear"""
    q = np.random.default_rng(seed)
    with m.at(c):
        r = np.linspace(1, 0, 5); th = np.linspace(0, 2 * math.pi, 20, endpoint=False); sq = lambda a: np.sign(a) * np.abs(a) ** .45
        if mound: m.grid(mat, np.stack([np.outer(r, sq(np.sin(th))) * rx, np.repeat((h * (1 - r ** 2) * .5)[:, None], 20, 1), np.outer(r, sq(np.cos(th))) * rz], 2), wrap=True)
        k = 0
        while k < n:
            x, z = q.uniform(-rx * .9, rx * .9), q.uniform(-rz * .88, rz * .88)
            if any(math.hypot(x - a, z - b) < e for a, b, e in holes): continue
            k += 1; a = q.uniform(0, 6.3); R = q.uniform(.012, .04); t = np.linspace(0, q.uniform(3, 9), 12); tilt = q.uniform(-1, 1); d = q.uniform(.004, .012)
            P = np.c_[R * np.cos(t + a) + d * t * math.cos(a), h * .55 + R * .45 * np.sin(t * tilt + a) + q.uniform(-.006, h * .5), R * np.sin(t + a) + d * t * math.sin(a)]
            P[:, 0] = np.clip(P[:, 0] + x, -rx, rx); P[:, 2] = np.clip(P[:, 2] + z, -rz, rz); m.tube(mat, P, .0013, 3)
def crate_open():
    m = Mesh(); crate(m, .8, .46, .56, [("s_inst", .03, .26, .4), ("fragile", -.27, .25, .12)], [("t13", 0, .28, .3)], lid=False, handle=True)
    strands(m, (0, .36, 0), .378, .258, 520, .05, holes=[(-.2, 0, .085), (.02, 0, .085), (.22, 0, .085)])
    for x in (-.2, .02):                                      # two big transmitting valves in their nests, the third nest empty
        with m.at((x, .385, .0), (-62, 12 * (x + .1) * 10, 0)): big_valve(m)
    m.torus("woodwool", .07, .02, (.22, .385, 0), n=18, m=6)
    for k in range(60):
        a = G.uniform(0, 6.3); t = np.linspace(0, 2.2, 8); R = .068 + G.uniform(-.018, .022); m.tube("woodwool", np.c_[.22 + R * np.cos(a + t), .395 + G.uniform(-.02, .02) + .008 * np.sin(3 * t), R * np.sin(a + t)], .0013, 3)
    strands(m, (.50, .0, .42), .13, .09, 34, .010, seed=4, mound=False)
    with m.at((-.47, .30, .06), (0, 90, 0)): lid_boards(m, .58, .72, (0, 0, 0), r=(-80, 0, 0), cleats=True)
    pic(m, "straw_tag", (.24, .395, .288), .12, r=(-8, 0, 4))
    save("crate_open_woodwool", m, [((0, .24, 0), (.84, .48, .6))], ROOM, "Instrument crate opened with care: two great transmitting valves in wood wool, and a third nest still holding the shape of the one that was taken.")
def big_valve(m):
    """400 W triode standing along +Y, 0.27 m"""
    m.lathe("steel_bright", [(.030, -.06), (.032, -.055), (.032, -.01), (.026, 0)], 18)
    for a in range(4): m.cyl("brass", (.017 * math.cos(a * 1.57), -.08, .017 * math.sin(a * 1.57)), (.017 * math.cos(a * 1.57), -.058, .017 * math.sin(a * 1.57)), .004, 6)
    m.cyl("iron", (0, .03, 0), (0, .115, 0), .026, 14); [m.box("iron", (0, .072, 0), (.072, .08, .002), .0005, (0, a, 0)) for a in (0, 60, 120)]
    m.lathe("glass", [(.026, -.005), (.034, .012), (.054, .05), (.058, .085), (.05, .125), (.03, .15), (.012, .162), (.009, .18)], 22, sharp=80, caps=False); m.cyl("steel_bright", (0, .172, 0), (0, .196, 0), .011, 12, ch=.002)
def valve_rack():
    m = Mesh(); nx, ny, c = 11, 6, .105; W, H, D, y0 = nx * c, ny * c, .24, .62
    for x in np.arange(nx + 1) * c - W / 2: m.box("oak_uv", (x, y0 + H / 2, 0), (.012, H, D), .002)
    for y in np.arange(ny + 1) * c + y0: m.box("oak_uv", (0, y, 0), (W + .012, .012, D - .004), .002)
    m.box("oak_uv", (0, y0 + H / 2, -D / 2 - .004), (W, H, .01), .001); m.box("oak_uv", (0, y0 + H + .03, 0), (W + .09, .032, D + .05), .006)
    for x in (-W / 2 - .025, W / 2 + .025): m.box("oak_uv", (x, (y0 + H + .02) / 2, 0), (.04, y0 + H + .02, D + .01), .005)
    m.box("oak_uv", (0, .30, -.06), (W + .02, .09, .025), .004); empty = {(3, 3), (4, 3), (5, 3), (8, 4), (9, 1), (2, 1)}; spent = (7, 2)
    for i, j in np.ndindex(nx, ny):
        x, y = (i + .5) * c - W / 2, y0 + (j + .5) * c; m.box("felt_green", (x, y - .036, .02), (.086, .004, D - .06), .001)
        if (i, j) in empty: continue
        with m.at((x, y - .002, -.07 + G.uniform(-.003, .003)), (0, 0, G.uniform(0, 360))): valve(m, spent=(i, j) == spent)
        if (i, j) == spent: tag(m, "tag_dead", (x + .01, y - .045, D / 2 + .004), 6)
    tag(m, "tag_in", ((4.5) * c - W / 2, y0 + 3.5 * c - .02, D / 2 + .004), -5)
    for j, x in enumerate((-.42, -.30, .36)): jar(m, (x, y0 + H + .046, .0), ("brass", "tinplate", "rubber")[j], .11, .036, .6)
    with m.at((.05, y0 + H + .046, .02), (0, 24, 0)): m.box("felt_green", (0, .006, 0), (.24, .008, .16), .003); [m.cyl("cotton", (-.07 + k * .05, .02, -.05), (-.07 + k * .05, .02, .05), .012, 8) for k in range(3)]
    save("valve_rack", m, [((0, .64, 0), (W + .1, 1.3, D + .05))], ROOM, "Spare valves laid down like wine, sixty in felt-lined cells, silvered domes outward. The gaps say where they went: one tag reads 'into the Sun, day 109', another only 'spent'.")
def tag(m, n, c, tilt=0, w=.07):
    with m.at(c, (0, 0, tilt)):
        _, h = pic(m, n, (0, -.03, 0), w); m.tube("cotton", [(0, -.03 + h / 2 - .004, .001), (.004, .012, .001), (0, .035, -.004)], .0009, 4)
def sacks():
    m = Mesh()
    with m.at((-.52, 0, -.05), (0, 8, 0)): sack(m, "jute", .46, .74, .36, 3, "tied", "s_coffee", .62)
    with m.at((-.02, 0, .0), (0, -6, 0)):
        S = sack(m, "jute", .46, .56, .38, 7, "open", "s_coffee", .62, (.34, .68)); th = np.linspace(0, 2 * math.pi, 28, endpoint=False); P = S(1., th)
        for k in range(3): m.tube("jute", P * [1 + .02 * (k != 1), 1, 1 + .02 * (k != 1)] + [0, -.018 * k + .008, 0], .017, 8, closed=True)
        m.grid("jute", [S(v, th) * [.985, 1, .985] for v in (.80, .87, .94, 1.)], wrap=True, flip=False); m.grid("jute", [S(v, th) * [.985, 1, .985] for v in (.80, .87, .94, 1.)], wrap=True, flip=True)
        beans(m, "green_beans", (0, .495, 0), .204, .166, 480, .045)
        with m.at((.05, .570, .03), (-20, 35, -14)): scoop(m)
    with m.at((.56, .0, -.04)):
        for k, (y, a, dx) in enumerate(((0, 3, 0), (.155, -5, .02), (.31, 8, -.02))):
            with m.at((dx, y + .085, 0), (0, a, 0)), m.at((.34, 0, 0), (0, 0, 90)), m.at((0, 0, 0), (0, 90, 0)): sack(m, "canvas", .40, .68, .18, 20 + k, "flat")
            with m.at((dx, y + .085, 0), (0, a, 0)): pic(m, "s_flour", (0, .0, .226), .24)
    for k in range(14): 
        with m.at((.12 + G.uniform(-.1, .12), .005, .26 + G.uniform(-.05, .08)), (0, G.uniform(0, 360), 0)): m.ball("green_beans", (0, 0, 0), .0055, 6, (1.35, .7, 1))
    save("sacks", m, [((-.28, .33, 0), (.95, .66, .42)), ((.56, .24, -.04), (.72, .5, .44))], ROOM, "Green coffee in jute and strong flour in canvas. The open sack has a scoop standing in the beans and a few spilt on the floor.")
def scoop(m):
    t = np.radians(np.linspace(-95, 95, 11)); P = [np.c_[.032 * np.sin(t), -.032 * np.cos(t), np.full(11, z)] for z in (-.05, .05)]; m.grid("tinplate", P); m.grid("tinplate", P, flip=True); m.cyl("tinplate", (0, -.002, -.05), (0, -.002, -.047), .032, 16); m.cyl("oak_uv", (0, 0, -.05), (0, .008, -.15), .011, 10, .013)
def ledger_desk():
    m = Mesh(); W, D, a = .80, .54, 11
    for x in (-1, 1):
        for z, h in ((-.22, 1.10), (.22, 1.02)): m.box("oak_uv", (x * .35, h / 2, z), (.05, h, .05), .005)
        m.box("oak_uv", (x * .35, .26, 0), (.03, .05, .42), .004); m.box("oak_uv", (x * .35, .96, 0), (.028, .17, .42), .004)
    m.box("oak_uv", (0, .26, .0), (.67, .05, .03), .004); m.box("oak_uv", (0, .955, .225), (.66, .13, .026), .004); m.box("oak_uv", (0, .98, -.225), (.66, .17, .026), .004)
    m.box("oak_uv", (0, .955, .241), (.5, .09, .012), .004); m.cyl("brass", (0, .955, .245), (0, .955, .266), .011, 12); note = None
    with m.at((0, 1.085, 0), (a, 0, 0)):
        m.box("oak_uv", (0, 0, 0), (W, .026, D), .005); m.box("oak_uv", (0, .024, D / 2 - .012), (W - .02, .022, .016), .004); m.box("leather", (0, .0135, .0), (W - .09, .003, D - .08), .001)
        book_open(m, "ledgerL", "ledgerR", (-.01, .015, .03), .34, .25 * 1.0, cover="leather")
        m.cyl("red_lead", (.19, .052, .11), (.33, .050, .03), .0036, 6); m.cyl("deal_uv", (.19, .052, .11), (.18, .0525, .1155), .0034, 6, .0006)
        m.box("wool_navy", (-.02, .047, .158), (.008, .001, .12), .0003)
    with m.at((0, 1.15, -.245)): m.box("oak_uv", (0, 0, 0), (W, .026, .10), .004); m.box("oak_uv", (0, .03, -.045), (W, .04, .012), .003)
    with m.at((-.30, 1.163, -.24)): m.lathe("glass", [(.024, 0), (.028, .004), (.028, .035), (.014, .044), (.014, .055)], 14); m.cyl("iron", (0, .003, 0), (0, .026, 0), .0245, 12)
    for k in range(4): m.cyl(("red_lead", "deal_uv", "steel_greygreen", "deal_uv")[k], (-.2, 1.167 + .0, -.262 + k * .009), (-.04, 1.167, -.258 + k * .009), .0036, 6)
    with m.at((.31, 1.163, -.24)): m.box("iron", (0, .012, 0), (.07, .024, .05), .006); m.cyl("brass", (0, .022, 0), (0, .05, 0), .012, 12, ch=.003)
    save("ledger_desk", m, [((0, .58, 0), (W, 1.16, D + .02))], ROOM, "Standing desk with the stores ledger open at day 117, every line extrapolated to the day it runs out. The right-hand page works out how much less coffee to drink, and answers it. Readable on [E].",
         [("Lamp", f"res://places/armillary/parts/lamps/desk_brass.tscn", (.22, 1.163, -.245), (0, 0, 0), {})], [((0, 1.16, .05), (.66, .14, .34), "STORES, day 117.\\n\\nCoffee, 30¾ kg left: lasts to day 240.\\nFlour, 55 kg left: lasts to day 300.\\nCondensed milk, 80 laid in, 76 left: lasts to day 2340.\\n\\nCoffee runs out 60 days before the flour does.\\nFlour is not what I am here for.\\n\\n30¾ kg ÷ 183 days = 0.168 kg a day. At present: 0.250.\\ni.e. I should drink two thirds of what I drink.\\n\\nNo.")])
def sack_trolley():
    m = Mesh()
    with m.at((0, .10, -.12), (-17, 0, 0)):
        for x in (-.19, .19):
            m.tube("steel_greygreen", [(x, -.06, .02), (x, .3, .02), (x, .9, .02), (x * .98, 1.06, .0), (x * .95, 1.13, -.05), (x * .95, 1.17, -.13)], .014, 10); m.cyl("leather", (x * .95, 1.145, -.075), (x * .95, 1.172, -.135), .0175, 10)
            m.cyl("steel_greygreen", (x, .32, .012), (x * 1.0, .04, -.10), .009, 8)
        for y in (.16, .42, .68, .94): m.box("oak_uv", (0, y, .03), (.40, .07, .02), .004); [m.cyl("iron", (x, y, .038), (x, y, .043), .008, 6) for x in (-.19, .19)]
        m.box("steel_greygreen", (0, -.06, .12), (.42, .008, .24), .002); m.box("iron", (0, -.02, .012), (.40, .08, .008), .002); m.cyl("iron", (-.27, .04, -.10), (.27, .04, -.10), .011, 10)
        for x in (-.25, .25): wheel(m, (x, .04, -.10), .125, rim=.03, spokes=6)
        with m.at((0, -.05, .175), (0, 0, 0)): sack(m, "canvas", .40, .70, .24, 31, "tied", "s_flour", .66, (.34, .58))
        m.box("leather", (0, .36, .165), (.45, .035, .27), .004)
    save("sack_trolley", m, [((0, .5, 0), (.56, 1.1, .6))], ROOM, "Sack trolley with a flour sack strapped on, leather-wrapped grips, leaning on its own wheels.")
def stepladder():
    m = Mesh(); H = 1.62; n = 6; fx = lambda y, s: s * (.27 - .07 * y / H); fz = lambda y: .46 - .42 * y / H; bz = lambda y: -.42 + .40 * y / H
    for s in (-1, 1):
        for f, w in ((fz, .075), (bz, .05)):
            a, b = np.array([fx(0, s), 0, f(0)]), np.array([fx(H, s), H, f(H)]); L = np.linalg.norm(b - a); tilt = math.degrees(math.atan2(b[2] - a[2], H)); lean = math.degrees(math.atan2(a[0] - b[0], H)); m.box("oak_pale_uv", (a + b) / 2, (.024, L, w), .004, (tilt, 0, lean))
        m.tube("rope", [(fx(.55, s) * 1.0, .55, fz(.55) - .03), (fx(.5, s), .505, 0), (fx(.55, s), .55, bz(.55) + .02)], .005, 6); m.cyl("brass", (fx(H, s) - s * .0, H - .03, .02), (fx(H, s) + s * .018, H - .03, .02), .02, 12)
    for k in range(1, n):
        y = k * H / n; m.box("oak_pale_uv", (0, y, fz(y)), (2 * fx(y, 1) - .02, .022, .10), .004)
    for y in (.35, .95): m.box("oak_pale_uv", (0, y, bz(y)), (2 * fx(y, 1), .05, .018), .003)
    m.box("oak_pale_uv", (0, H + .012, .03), (.44, .026, .24), .005); mug(m, (-.12, H + .025, .05), 150)
    with m.at((.08, H + .025, .04), (0, 14, 0)): m.box("oak_uv", (0, .004, 0), (.17, .006, .2), .002); pic(m, "roast", (0, .0078, 0), .15, r=(-90, 0, 0)); m.box("brass", (0, .012, -.09), (.06, .01, .02), .003)
    save("stepladder", m, [((0, .8, 0), (.54, 1.6, .9))], ROOM, "Oak stepladder on rope stays. Stock-taking has stopped for coffee: a mug and the clipboard sit on the top tread.")
def oil_drums():
    m = Mesh(); R, L = .20, .58; pos = [(-.225, .50, "steel_greygreen", "s_oil2"), (.225, .50, "steel_cream", "s_oil"), (0, .50 + .385, "red_lead", "s_oil3")]
    for z in (-.18, .18):
        for s in (-1, 1): m.box("oak_uv", (s * .45, .24, z), (.06, .48, .07), .005); m.box("oak_uv", (s * .405, .39, z), (.05, .10, .07), .01, (0, 0, s * -32))
        m.box("oak_uv", (0, .265, z), (.96, .07, .06), .005); m.box("oak_uv", (0, .33, z), (.12, .07, .06), .01)
    for s in (-1, 1): m.box("oak_uv", (s * .45, .10, 0), (.045, .05, .40), .004)
    for x, y, c, t in pos:
        with m.at((x, y, 0), (90, 0, 0)):
            m.lathe(c, [(R - .012, -L / 2 + .012), (R - .004, -L / 2 + .012), (R - .004, -L / 2), (R + .004, -L / 2), (R + .004, -L / 2 + .014), (R, -L / 2 + .018), (R, -.11), (R + .008, -.10), (R, -.09), (R, .09), (R + .008, .10), (R, .11), (R, L / 2 - .018), (R + .004, L / 2 - .014), (R + .004, L / 2), (R - .004, L / 2), (R - .004, L / 2 - .012), (R - .012, L / 2 - .012)], 36)
        pic(m, t, (x, y + .045, L / 2 - .0105), .26 if t != "s_oil3" else .25); tap(m, (x, y - .135, L / 2 - .012)); m.cyl("brass", (x + .09, y + .125, L / 2 - .012), (x + .09, y + .125, L / 2 + .008), .02, 6)
    m.box("tinplate", (0, .025, .40), (.86, .004, .24), .001); [m.box("tinplate", (0, .04, .40 + s * .12), (.86, .034, .004), .001) for s in (-1, 1)]; [m.box("tinplate", (s * .43, .04, .40), (.004, .034, .24), .001) for s in (-1, 1)]
    with m.at((.225, .027, .375)): m.lathe("tinplate", [(.06, 0), (.065, .1), (.061, .1), (.058, .05)], 18, caps=False); m.lathe("whisky", [(.058, .05), (0, .0501)], 18, caps=False); m.tube("tinplate", [(-.065, .1, 0), (-.045, .15, 0), (0, .17, 0), (.045, .15, 0), (.065, .1, 0)], .003, 5)
    with m.at((-.20, .03, .40)): m.lathe("copper", [(.008, 0), (.011, .07), (.06, .14), (.062, .15), (.058, .15), (.01, .075)], 18, caps=False)
    m.tube("cotton", [(.44, .40, .225), (.445, .33, .24), (.46, .20, .235)], [.012, .03, .018], 7)
    save("oil_drums", m, [((0, .55, 0), (.98, 1.1, .6)), ((0, .08, .40), (.88, .16, .25))], ROOM, "Three drums on an oak cradle: gear oil, lamp oil, paraffin; brass taps over a drip tray, one still dripping into a can, a copper funnel and the rag.")
def tap(m, c, drop=.05):
    with m.at(c):
        m.cyl("brass", (0, 0, 0), (0, 0, .055), .011, 10); m.cyl("brass", (0, 0, 0), (0, 0, .006), .02, 6); m.cyl("brass", (0, .004, .05), (0, -drop, .058), .010, 10, .009); m.cyl("brass", (0, 0, .045), (0, .04, .045), .008, 8); m.box("brass", (0, .044, .045), (.055, .008, .012), .003)
def cable_rack():
    m = Mesh(); W = 1.5
    for y in (1.72, 1.0): m.box("oak_uv", (0, y, -.06), (W, .11, .03), .005)
    for x in (-.70, 0, .70): m.box("oak_uv", (x, .98, -.085), (.07, 1.96, .03), .004)
    P = [(-.52, 1.75, "rubber", .15, .0075, 11, "tag_cab1"), (-.02, 1.75, "rope", .165, .0085, 11, "tag_rope"), (.50, 1.75, "red_lead", .14, .004, 16, "tag_cab3"), (-.30, 1.03, "cotton", .155, .006, 12, "tag_cab2"), (.30, 1.03, "steel_greygreen", .14, .0055, 13, "tag_cab4")]
    for i, (x, y, mat, R, r, n, t) in enumerate(P):
        m.cyl("oak_uv", (x, y - .03, -.05), (x, y + .012, .11), .014, 10); m.ball("oak_uv", (x, y + .014, .112), .019, 10); coil(m, mat, (x, y - .012, .03), R, r, n, .032, seed=i)
        for s in (-1, 1): m.torus("cotton", .038, .004, (x + s * R * .72, y - R * (1.72), .03), (0, 0, 90 - s * 40), n=12, m=5)
        tag(m, t, (x + .02, y - .07, .085), (-6, 5, 3, -4, 7)[i], .085)
    with m.at((-.28, .24, .02)):                # a wooden cable drum, half used
        for s in (-1, 1): m.cyl("deal_uv", (s * .14, 0, 0), (s * .165, 0, 0), .24, 32, ch=.003); m.cyl("iron", (s * .165, 0, 0), (s * .17, 0, 0), .035, 8)
        m.cyl("deal_uv", (-.14, 0, 0), (.14, 0, 0), .09, 20)
        t = np.linspace(0, 2 * math.pi * 17, 17 * 24); m.tube("bakelite", np.c_[np.linspace(-.13, .13, len(t)), .165 * np.cos(t), .165 * np.sin(t)], .0082, 6); m.cyl("bakelite", (-.138, 0, 0), (.138, 0, 0), .16, 24)
    pic(m, "s_num7", (-.28 + .1665, .36, .02), h=.07, r=(0, 90, 0))
    with m.at((.35, 0, .02)): crate(m, .42, .24, .3, [("c_empty", 0, .12, .2)], lid=False)
    save("cable_rack", m, [((0, .98, -.05), (W, 1.96, .14)), ((-.28, .24, .02), (.35, .48, .48)), ((.35, .12, .02), (.44, .25, .34))], ROOM, "Hanks of cable and manila on oak pegs, each tagged with its core and length, over a half-used cable drum. Back to the wall.")
def cistern():
    m = Mesh(); R, y0, H = .40, .46, 1.35
    for x in (-1, 1): m.box("oak_uv", (x * .27, .2, 0), (.09, .40, .70), .006)
    for z in (-.26, .26): m.box("oak_uv", (0, .42, z), (.86, .08, .09), .006)
    m.lathe("steel_cream", [(R - .05, y0), (R, y0 + .03), (R, y0 + H - .05), (R - .06, y0 + H), (.13, y0 + H + .035)], 44, sharp=40); m.cyl("steel_cream", (0, y0 + H + .03, 0), (0, y0 + H + .06, 0), .15, 28, ch=.006); m.torus("brass", .06, .008, (0, y0 + H + .085, 0), (90, 0, 0), n=16, m=6)
    for y in (y0 + .09, y0 + .66, y0 + 1.24):
        m.lathe("steel_greygreen", [(R + .001, y - .025), (R + .007, y - .023), (R + .007, y + .023), (R + .001, y + .025)], 44, caps=False)
        for a in np.linspace(0, 2 * math.pi, 40, endpoint=False): m.ball("steel_greygreen", ((R + .007) * math.cos(a), y, (R + .007) * math.sin(a)), .0065, 6)
    z = R + .045; lo, hi = y0 + .17, y0 + 1.17; lev = lo + (hi - lo) * 535 / 800                 # sight glass: what is left, seen
    for y in (lo - .03, hi + .03): m.cyl("brass", (.0, y, R - .01), (.0, y, z), .010, 10); m.cyl("brass", (.0, y - .022, z), (.0, y + .022, z), .017, 12)
    m.cyl("water", (0, lo - .01, z), (0, lev, z), .0085, 10); m.cyl("glass", (0, lo - .01, z), (0, hi + .01, z), .011, 12); m.ball("red_lead", (0, lev, z), .008, 8); [m.cyl("brass", (s * .018, lo, z + .006), (s * .018, hi, z + .006), .003, 6) for s in (-1, 1)]
    with m.at((.165, 0, R - .01), (0, 20, 0)):
        m.box("slate", (0, (lo + hi) / 2, -.002), (.20, 1.06, .012), .002); m.box("brass", (0, hi + .018, .006), (.05, .012, .006), .002); m.box("brass", (0, lo - .018, .006), (.05, .012, .006), .002)
        pg, u0, v0, u1, v1, _ = UV["c_water"]; h = (hi - lo) * 920 / 840; m.quad(pg, (.0, hi + 30 / 840 * (hi - lo) - h / 2, .0052), .19, h, (u0, v0, u1, v1))
    wrap(m, "p_cistern", R + .002, y0 + .80, y0 + .865, 42, face=-32); tap(m, (-.2, y0 + .06 + .09, .35), .05); m.box("steel_greygreen", (-.2, y0 - .0, .46), (.2, .02, .17), .004); m.cyl("steel_bright", (-.2, y0 + .01, .46), (-.2, y0 + .014, .46), .05, 20)
    mug(m, (-.245, y0 + .014, .47), 200, fill=None); c = [(-.29, y0 + .06, .45), (-.33, y0 + .05, .42), (-.34, y0 + .12, .33), (-.30, y0 + .2, .30)]
    for p, q in zip(c[:-1], c[1:]):
        for t in np.linspace(0, 1, 6): m.ball("brass", np.array(p) * (1 - t) + np.array(q) * t, .004, 5)
    m.tube("steel_bright", [(.0, y0 + H + .03, -.25), (.0, y0 + H + .2, -.25), (.0, y0 + H + .25, -.30), (.0, y0 + H + .26, -.42)], .02, 10)
    save("cistern", m, [((0, .95, 0), (.84, 1.9, .84)), ((-.2, .46, .46), (.22, .06, .2))], ROOM, "Riveted drinking-water cistern: a brass sight glass with a red float, and a slate beside it where the level is chalked. Mug on a chain under the tap.")
def frivolous_crate():
    m = Mesh(); m0 = .014
    with m.at((0, 0, 0), (0, 3, 0)): crate(m, .88, .40, .56, [("s_paper", 0, .21, .46)], [("t7", 0, .2, .26)], handle=True)
    with m.at((.0, .414, 0), (0, -2, 0)):
        w, h, d = .80, .34, .50; crate(m, w, h, d, [("s_misc", 0, .225, .46), ("c_sorry", .03, .075, .44)], [("t23", 0, .18, .26)], lid=False); m.box("deal_uv", (-.11, h / 2, 0), (.01, h - .03, d - .03), .001); m.box("deal_uv", (.14, h / 2, 0), (.01, h - .03, d - .03), .001)
        for k, x in enumerate((-.335, -.245, -.16)):                 # whisky, in straw sleeves
            for j, z in enumerate((-.13, 0, .13)):
                if (k, j) in ((2, 2), (1, 2), (2, 1)): strands(m, (x, .05, z), .035, .05, 8, .01, "straw", seed=k * 3 + j); continue
                with m.at((x, .02, z)):
                    m.lathe("straw", [(.044, 0), (.047, .02), (.046, .19), (.030, .25), (.022, .27)], 16, sharp=60, caps=False); [m.tube("straw", [((.046) * math.cos(a), .0, .046 * math.sin(a)), (.049 * math.cos(a), .1, .049 * math.sin(a)), (.047 * math.cos(a), .19, .047 * math.sin(a)), (.028 * math.cos(a + .1), .262, .028 * math.sin(a + .1))], .0024, 3) for a in np.linspace(0, 6.28, 20, endpoint=False)]
                    m.cyl("rope", (0, .12, 0), (0, .126, 0), .0495, 16); m.cyl("bottle_green", (0, .25, 0), (0, .318, 0), .0135, 10); m.cyl("foil", (0, .29, 0), (0, .322, 0), .0155, 10)
        for k in range(11): choc(m, (.015 + (k % 2) * .0 , .03 + (k // 2) * .015 + .14, -.12 + (k % 2) * .18), G.normal(0, 4))
        m.box("deal_uv", (.015, .09, 0), (.22, .14, d - .04), .002)
        for k in range(13):                                          # records, one pulled up
            up = .06 if k == 8 else 0; z = -.19 + k * .019; n = f"sleeve{k % 6}"
            with m.at((.265, .185 + up, z), (-9 + k * .6, G.normal(0, .6), 0)): m.box("paper", (0, 0, 0), (.215, .215, .004), .0006); pic(m, n, (0, 0, .0027), .213); [m.cyl("bakelite", (0, 0, -.0005), (0, 0, .0005), .1, 20) if up else None]
        with m.at((-.44, .17, .10), (0, 90, 0)): lid_boards(m, .52, .5, (0, .05, 0), r=(-78, 0, 0), cleats=True)
    with m.at((.26, .414, .10)): pass
    bottle(m, (-.30, .0, .42), "whisky", face=10); m.lathe("glass", [(.028, 0), (.031, .004), (.036, .08), (.034, .08), (.029, .012)], 16, c=(-.19, 0, .44), caps=False); m.lathe("whisky", [(.029, .012), (.0305, .028), (0, .0281)], 16, c=(-.19, 0, .44))
    choc(m, (.0, .006, .42), 24, open_=True)
    save("frivolous_crate", m, [((0, .38, 0), (.9, .76, .6))], ROOM, "The frivolous crate. Stencilled SUNDRIES, NOT BEFORE MIDWINTER; chalked underneath, 'opened day 61. sorry.' Whisky in straw sleeves, chocolate, and thirteen records: organ fugues, a dance band, bird song.")
def choc(m, c, yaw=0, open_=False):
    with m.at(c, (0, yaw, 0)):
        if not open_: m.box("foil", (0, 0, 0), (.164, .011, .078), .002); m.box("chocolate", (0, 0, 0), (.13, .0125, .0795), .002); pic(m, "choc", (0, .0066, 0), .13, .066, (-90, 0, 0)); return
        m.box("foil", (0, -.003, 0), (.19, .001, .1), .0003); [m.box("chocolate", (-.06 + i * .027, .003, -.022 + j * .024), (.0255, .009, .0225), .003) for i in range(4) for j in range(3) if (i, j) != (3, 2)]; m.box("foil", (.075, .004, -.002), (.04, .004, .09), .001, (4, 8, 12))
def coffee_roaster():
    m = Mesh()
    for x in (-.22, .22):
        for z in (-.16, .14): m.tube("iron", [(x * 1.25, 0, z * 1.25), (x * 1.1, .18, z * 1.1), (x, .5, z), (x, .68, z)], [.02, .015, .014, .018], 8); m.cyl("iron", (x * 1.25, 0, z * 1.25), (x * 1.25, .014, z * 1.25), .035, 12)
    m.box("iron", (0, .68, -.01), (.54, .03, .40), .008)
    with m.at((0, .93, -.02), (0, 0, 90)):                                     # casing round the turning drum, axis along X
        m.lathe("steel_greygreen", [(.15, -.25), (.205, -.245), (.21, -.235), (.21, .235), (.205, .245), (.15, .25)], 36); [m.lathe("brass", [(.2105, y - .012), (.2145, y - .012), (.2145, y + .012), (.2105, y + .012)], 36, caps=False) for y in (-.2, .2)]
    m.box("steel_greygreen", (0, .76, -.02), (.40, .16, .30), .01); m.box("iron", (.0, .76, .132), (.16, .10, .012), .004); [m.quad("glow", (-.045 + k * .03, .755, .1385), .012, .05) for k in range(4)]   # burner door, slots lit
    with m.at((0, .93, .19)):                                                  # front door with its window, trier and chute
        m.cyl("iron", (0, 0, -.02), (0, 0, .012), .115, 28, ch=.004); m.cyl("brass", (0, .035, .01), (0, .035, .02), .05, 24); m.cyl("beans", (0, .035, .0195), (0, .035, .0205), .041, 22); m.cyl("oak_uv", (.07, -.05, .0), (.07, -.05, .09), .011, 10); m.cyl("brass", (.07, -.05, .0), (.07, -.05, .03), .013, 10)
    m.add("iron", [(-.06, .84, .20), (.06, .84, .20), (.09, .70, .34), (-.09, .70, .34), (-.07, .87, .20), (.07, .87, .20), (.10, .73, .345), (-.10, .73, .345)], [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 4, 7), (0, 7, 3), (1, 6, 5), (1, 2, 6)], smooth=False)
    m.lathe("copper", [(.035, 1.12), (.035, 1.19), (.13, 1.33), (.135, 1.345), (.128, 1.345), (.03, 1.2)], 28, caps=False); m.box("brass", (.0, 1.155, .045), (.03, .008, .05), .002)
    beans(m, "green_beans", (0, 1.285, 0), .095, .095, 90, .02)
    with m.at((0, .60, .46)):                                                  # cooling tray, half full
        m.lathe("copper", [(.20, 0), (.232, .005), (.235, .085), (.241, .09), (.235, .095), (.228, .088), (.226, .03)], 40, caps=False); m.lathe("iron", [(0, .028), (.226, .028)], 30, caps=False); m.lathe("iron", [(.03, -.6), (.10, -.59), (.03, -.55), (.022, -.1), (.05, 0), (.2, 0)], 18); beans(m, "beans", (0, .04, 0), .222, .222, 560, .016, seed=8)
        m.cyl("brass", (0, .04, 0), (0, .12, 0), .014, 12); [m.box("brass", (.1 * math.cos(a), .085, .1 * math.sin(a)), (.2, .006, .016), .002, (0, -math.degrees(a), 0)) for a in (.5, 2.6, 4.7)]
    wheel(m, (.33, .93, -.02), .17, "iron", .024, .03, 5, "iron", .03); m.cyl("iron", (.24, .93, -.02), (.34, .93, -.02), .014, 10); m.cyl("oak_uv", (.35, 1.03, -.02), (.44, 1.03, -.02), .013, 10, .016)
    m.tube("iron", [(-.12, 1.12, -.10), (-.12, 1.32, -.10), (-.12, 1.42, -.13), (-.12, 1.47, -.22), (-.12, 1.49, -.34)], .035, 14)
    with m.at((-.17, 1.08, .145), (-22, -12, 0)): m.cyl("brass", (0, 0, -.03), (0, 0, .01), .05, 24, ch=.003); disc(m, "strokes", (0, 0, .0106), .044)
    with m.at((.15, 1.155, .11), (-20, 10, 3)): pic(m, "roast", (0, 0, 0), .12)
    with m.at((.12, 1.085, .12), (-20, 10, 0)): m.box("brass", (0, .03, -.004), (.02, .09, .003), .001)
    save("coffee_roaster", m, [((0, .7, -.02), (.6, 1.35, .48)), ((0, .35, .46), (.48, .7, .48))], ROOM, "A small drum roaster, flywheel and copper hopper, with the last batch cooling in the tray. The card gives three times: light, medium, and right.")
def drawer_wall():
    m = Mesh(); nx, ny, cw, ch, D = 6, 5, .245, .175, .36; W, H, y0 = nx * cw + .04, ny * ch + .03, .12; m.box("oak_uv", (0, .06, -.02), (W - .02, .12, D - .05), .003); k = 0; O = {(3, 2): .17, (1, 3): .05}
    for s in (-1, 1): m.box("oak_uv", (s * (W / 2 - .008), y0 + H / 2, 0), (.022, H, D), .003)
    m.box("oak_uv", (0, y0 + H + .012, .008), (W + .05, .03, D + .04), .006); m.box("oak_uv", (0, y0 + H / 2, -D / 2 + .005), (W, H, .01), .001)
    for j in range(ny + 1): m.box("oak_uv", (0, y0 + .015 + j * ch, -.002), (W - .03, .012, D - .01), .002)
    for i in range(1, nx): m.box("oak_uv", (-W / 2 + .02 + i * cw, y0 + H / 2, -.002), (.012, H - .02, D - .01), .002)
    for j, i in np.ndindex(ny, nx):
        x, y = -W / 2 + .02 + (i + .5) * cw, y0 + .015 + (ny - 1 - j + .5) * ch; o = O.get((i, ny - 1 - j), G.choice([0, 0, 0, .004])); z = D / 2 - .008 + o
        m.box("oak_pale_uv", (x, y, z), (cw - .018, ch - .018, .018), .004); pic(m, f"dr{k}", (x, y + .032, z + .0098), .105); m.box("brass", (x, y + .032, z + .0094), (.112, .038, .0006), .0002); k += 1
        a = np.radians(np.linspace(0, 90, 6)); P = [np.c_[np.full(6, x + sx * .036), y - .018 - .0 + .022 * np.cos(a) - .02, z + .009 + .022 * np.sin(a)] for sx in (-1, -.6, .6, 1)]; m.grid("brass", P, flip=True); m.grid("brass", P)
        if o > .1:
            for s in (-1, 1): m.box("oak_pale_uv", (x + s * (cw / 2 - .016), y - .012, z - .16), (.01, ch - .05, .32), .001)
            m.box("oak_pale_uv", (x, y - ch / 2 + .02, z - .16), (cw - .03, .006, .32), .001); m.box("felt_green", (x, y - .03, z - .15), (cw - .04, .002, .28), .0005)
            for q in range(26): t = np.linspace(0, G.uniform(2, 7), 10); R = G.uniform(.008, .02); cx, cz, a0 = x + G.uniform(-.07, .07), z - .03 - G.uniform(0, .13), G.uniform(0, 6); m.tube(["cotton", "rope", "red_lead"][q % 3], np.c_[cx + R * np.cos(t + a0), y - .025 + .02 * G.random() + .004 * np.sin(2 * t), cz + R * np.sin(t + a0)], .0013, 4)
    top = y0 + H + .027
    for q, (x, f) in enumerate(((-.62, "brass"), (-.52, "steel_bright"), (-.42, "rubber"), (-.33, "cotton"))): jar(m, (x, top, -.06 + .02 * (q % 2)), f, .13, .04, (.7, .35, .55, .8)[q])
    with m.at((.1, top, .02), (0, -12, 0)):                                   # mending in progress: a balance and a screwdriver
        m.box("felt_green", (0, .003, 0), (.34, .005, .22), .002); m.cyl("red_lead", (.04, .016, .05), (.13, .016, .03), .011, 10, .009); m.cyl("steel_bright", (-.06, .016, .072), (.04, .016, .05), .003, 6); [m.cyl("brass", (-.1 + k * .03, .005, -.04 + .01 * (k % 2)), (-.1 + k * .03, .012, -.04 + .01 * (k % 2)), .006, 8) for k in range(5)]
    oil_can(m, (.54, top, .0), 150)
    save("drawer_wall", m, [((0, .52, 0), (W + .05, 1.04, D + .04))], ROOM, "Thirty labelled drawers, from FUSES to CHALK, RED. STRING is shut; SHORT STRING is open, and is. KEYS, UNKNOWN is kept on principle.",
         [])
ALL = [tins_wall, small_crates, crate_stack, crate_open, valve_rack, sacks, ledger_desk, sack_trolley, stepladder, oil_drums, cable_rack, cistern, frivolous_crate, coffee_roaster, drawer_wall]
