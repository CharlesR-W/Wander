"""The main desk of the Deck, bare and as it stands on day 117."""
from fkit import *
TOP = .76; RT = .69; X0, X1, Z0, Z1 = -1.2, 1.2, -.55, .55; RX0, RX1, RZ1 = .68, 1.2, 1.62; OFF = (0, 0, .5)
def leather_inset(m, x0, x1, z0, z1, y, wear=()):
    """a leather skiver let into a top, with a gilt line; cut fine enough for wear() to mark it"""
    nx, nz = int((x1 - x0) / .07) + 2, int((z1 - z0) / .07) + 2; x, z = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(z0, z1, nz)); m.gridm("ltop", np.stack([x, 0 * x + y + .0006, z], 2), flip=True, uv=np.stack([x, z], 2).reshape(-1, 2))
    for i, g in ((.016, .0022), (.024, .0009)):
        a, b, c, d = x0 + i, x1 - i, z0 + i, z1 - i
        for q in ((a, c, b, c + g), (a, d - g, b, d), (a, c, a + g, d), (b - g, c, b, d)): m.quad("gilt", ((q[0] + q[2]) / 2, y + .0011, (q[1] + q[3]) / 2), q[2] - q[0], q[3] - q[1], (-90, 0, 0), n=1)
def rule(p, x, z, y, L=1.0, yaw=0):
    """a brass metre let into the edge of the desk"""
    m = p.m; R = rotm((0, yaw, 0)); o = V(x, y, z)
    with m.at(o, (0, yaw, 0)):
        m.box("brassd", (0, .0002, 0), (L + .012, .0012, .016), 0); k = int(round(L * 100))
        for i in range(k + 1): h = .011 if i % 10 == 0 else .0075 if i % 5 == 0 else .0045; m.quad("dark_in", (-L / 2 + i * .01, .0011, -.0075 + h / 2), .0007 if i % 10 else .0011, h, (-90, 0, 0), n=1)
    for i in range(0, k + 1, 10): p.text(str(i), o + R @ V(-L / 2 + i * .01 + .006, .0013, .0045), (-90, yaw, 0), .0055, (.12, .1, .08), SANS)
def pedestal(p, x0, x1, z0, z1, h0, h1, cols=1):
    """oak carcase on a plinth: framed sides; leaves the front open for drawers"""
    m = p.m; m.bx("oak", (x0 + .012, 0, z0 + .012), (x1 - .012, h0, z1 - .02), .002); m.bx("oak", (x0, h0 - .012, z0), (x1, h0 + .012, z1 + .004), .005)
    for s, x in ((-1, x0), (1, x1)):
        with m.at((x, h0 + .012, (z0 + z1) / 2), (0, 90 * s, 0)): framed(m, "oak", z1 - z0, h1 - h0 - .012, 2, 1, .06, .022)
    with m.at(((x0 + x1) / 2, h0 + .012, z0), (0, 180, 0)): framed(m, "oak", x1 - x0 - .002, h1 - h0 - .012, 1, 1, .06, .022)
    m.bx("dark_in", (x0 + .022, h0 + .01, z1 - .03), (x1 - .022, h1, z1 - .028), 0)

def body(p):
    m = p.m; t = .034; b = .085
    # top: oak border round a leather field, rounded edge rubbed by sleeves
    board_top(m, "oak", X1 - X0, Z1 - Z0, TOP, t, r=.013); leather_inset(m, X0 + b + .02, X1 - b - .02, Z0 + .28, Z1 - b, TOP)
    for s in (-1, 1): m.bx("oak", (s * (X1 - b - .004), TOP - .001, Z0 + .01), (s * (X1 - b - .0025), TOP + .0003, Z1 - .01), 0, )
    rule(p, -.05, Z1 - .034, TOP)
    for x, a in ((-.28, .95), (.30, .8), (0, .5)): m.wear((x, TOP - .005, Z1 + .006), (.15, .05, .035), a)
    m.wear((-.05, TOP, .30), (.30, .03, .15), .42); m.wear((.42, TOP, .28), (.10, .03, .10), .3)
    # left pedestal: a shallow drawer for every month out, and one for the rest
    xl0, xl1, zf = -1.14, -.60, .50; pedestal(p, xl0, xl1, Z0 + .05, zf - .012, .08, TOP - t)
    dh = (TOP - t - .100) / 5
    for i, lab in enumerate(("SEPTEMBER", "OCTOBER", "NOVEMBER", "DECEMBER", "NOT YET")):
        y = TOP - t - .004 - (i + .5) * dh; o = .13 if i == 3 else .012 if i == 1 else 0; drawer(p, ((xl0 + xl1) / 2, y, zf), xl1 - xl0 - .012, dh - .003, "ring", None, o)
        label(p, ((xl0 + xl1) / 2, y, zf + o), lab, .105, .024)
        if i == 3: [paper(m, (-.87 + .004 * k, y + .036 + k * .0022, zf + .055 + .004 * k), .44, .15, (-1.2, .8, 0, 1.6)[k], ("map_04_force", "card", "map_02_felt", "card")[k], .002, uv=(.1, .5, .8, .8), seed=k, n=8) for k in range(4)]
    for i in range(6): m.bx("oak", (xl0 + .003, TOP - t - .004 - i * dh - .002, zf - .022), (xl1 - .003, TOP - t - .004 - i * dh + .002, zf - .002), .0005)
    # right pedestal: a door, mostly behind the return
    xr0, xr1 = .62, 1.14; pedestal(p, xr0, xr1, Z0 + .05, zf - .012, .08, TOP - t)
    with m.at(((xr0 + xr1) / 2, .092, zf)): framed(m, "oak", xr1 - xr0 - .01, TOP - t - .10, 1, 2, .065, .022)
    # kneehole: pen drawer, modesty panel set back, brass foot rail polished by two shoes
    drawer(p, (.01, TOP - t - .045, zf), 1.19, .078, "knob", None, 0); m.bx("oak", (-.60, TOP - t - .088, Z0 + .10), (.62, TOP - t - .080, zf - .01), .001)
    with m.at((.01, .10, Z0 + .09), (0, 180, 0)): framed(m, "oak", 1.22, TOP - t - .10, 3, 1, .07, .022)
    with m.at((.01, .10, Z0 + .112)): framed(m, "oak", 1.22, TOP - t - .10, 3, 1, .07, .022)
    m.tube("brassd", [(-.60, .14, -.12), (.62, .14, -.12)], .0135, 12); [m.cyl("brassd", .024, a, c, (0, .14, -.12), "x", 16) for a, c in ((-.60, -.592), (.612, .62))]
    # return, a hand lower, running back beside the chair
    m.bx("oak", (RX0, RT - .028, Z1 + .002), (RX1, RT, RZ1), .003); nosing(m, "oak", (RX0, Z1 + .002), (RX0, RZ1), RT - .028, RT, .010, out=-1); nosing(m, "oak", (RX0, RZ1), (RX1, RZ1), RT - .028, RT, .010, out=-1); nosing(m, "oak", (RX1, RZ1), (RX1, Z1), RT - .028, RT, .010, out=-1)
    leather_inset(m, RX0 + .06, RX1 - .06, Z1 + .05, RZ1 - .07, RT); m.wear((RX0, RT - .01, 1.02), (.03, .04, .20), .9)
    px0, px1, pz0, pz1 = RX0 + .03, RX1 - .03, 1.13, RZ1 - .03; m.bx("oak", (px0 + .012, 0, pz0 + .012), (px1 - .012, .08, pz1 - .012), .002)
    with m.at(((px0 + px1) / 2, .08, pz1)): framed(m, "oak", px1 - px0, RT - .108, 1, 1, .06, .022)
    with m.at(((px0 + px1) / 2, .08, pz0), (0, 180, 0)): framed(m, "oak", px1 - px0, RT - .108, 1, 1, .06, .022)
    with m.at((px1, .08, (pz0 + pz1) / 2), (0, 90, 0)): framed(m, "oak", pz1 - pz0, RT - .108, 1, 1, .06, .022)
    m.bx("dark_in", (px0 + .022, .08, pz0 + .02), (px0 + .024, RT - .03, pz1 - .02), 0); m.bx("oak", (px0, .068, pz0), (px1, .092, pz1), .004)
    q = FakeSide(p, (px0, 0, (pz0 + pz1) / 2), -90); dh = (RT - .028 - .092) / 3
    for i, lab in enumerate(("ANSWERED", "UNANSWERED", "GOOD PAPER")): q.drawer(RT - .030 - (i + .5) * dh, pz1 - pz0 - .01, dh - .004, lab, .02 if i == 1 else 0)
    # low gallery at the back: pigeonholes one side, a cradle of rolled charts the other, a brass rail between
    gx0, gx1, gz0, gz1, gh = -1.17, -.28, Z0 + .012, Z0 + .245, .225; n = 6; y = TOP
    for k in range(n + 1): x = gx0 + k * (gx1 - gx0 - .008) / n; m.bx("oak", (x, y, gz0), (x + (.012 if k in (0, n) else .007), y + gh, gz1), .0015)
    m.bx("oak", (gx0 - .006, y + gh, gz0 - .004), (gx1 + .010, y + gh + .012, gz1 + .006), .004); m.bx("oak", (gx0, y + gh * .5, gz0), (gx1, y + gh * .5 + .006, gz1 - .004), .001); m.bx("oak", (gx0, y, gz0), (gx1, y + gh, gz0 + .007), .0005); m.wear((gx0 + .3, y + gh + .01, gz1), (.2, .03, .03), .7)
    g = np.random.default_rng(4)
    for k in range(n):
        for j in (0, 1):
            c = gx0 + (k + .5) * (gx1 - gx0) / n; w = (gx1 - gx0) / n - .020; yy = y + .001 + j * (gh * .5 + .006); kd = (k * 2 + j * 3) % 5
            if kd == 0: continue                      # empty on purpose
            if kd in (1, 3):
                for i in range(int(g.integers(3, 8))): m.box(("card", "paper", "chartroll", "kraft")[int(g.integers(0, 4))], (c + g.normal(0, .002), yy + .004 + i * .0065, gz0 + .11 + g.uniform(0, .008)), (w, .0052, .20), .0008, (0, g.normal(0, .8), 0))
                if kd == 3: m.box("tapered", (c, yy + .03, gz1 - .012), (.006, .058, .002), 0)
            elif kd == 2: [roll(m, (c - w / 2 + .018 + i * .034, yy + .018, gz0 + .01), (c - w / 2 + .018 + i * .034, yy + .018, gz1 - .004 + .02 * i), .0155, tie=False) for i in range(3)]; roll(m, (c - .016, yy + .046, gz0 + .01), (c - .016, yy + .046, gz1 - .012), .0155, tie=False)
            else: [m.box(("navy" if i % 2 else "lox"), (c - w / 2 + .012 + i * .021, yy + .048, gz0 + .10), (.018, .096, .165), .002, (0, 0, -2 if i == 4 else 0)) for i in range(5)]
    for x in (.30, 1.15): o = dens([(-.20, 0), (.0, 0), (.0, .20), (-.02, .215), (-.05, .175), (-.085, .150), (-.12, .175), (-.15, .165), (-.20, .10)], .05); m.at((x, TOP, gz0 + .005), (0, 90, 0)).__enter__(); m.pad("oak", o, .020, .004, 0, rings=(.9, .5, 0), nr=3); m.stack.pop()
    for i, (dy, dz, r, a, c) in enumerate(((.034, .05, .032, .26, 1.19), (.032, .118, .030, .28, 1.10), (.034, .184, .033, .22, 1.22), (.086, .083, .028, .32, 1.17), (.088, .150, .030, .24, 1.02), (.136, .118, .029, .29, 1.21))): roll(m, (a, TOP + dy, gz0 + dz + .005), (c, TOP + dy, gz0 + dz + .002), r, ("chartroll", "paper", "card")[i % 3], True)
    m.tube("brassd", [(-.27, TOP + .07, gz0 + .01), (.29, TOP + .07, gz0 + .01)], .005, 8); [m.turn("brassd", [(.009, 0), (.005, .008), (.005, .06), (.008, .07), (.005, .08), (0, .082)], (x, TOP, gz0 + .01), sides=12) for x in (-.14, .01, .16)]
    p.solid((0, TOP - .05, 0), (X1 - X0, .10, Z1 - Z0)); [p.solid(((a + b) / 2, .37, 0), (b - a, .74, 1.0)) for a, b in ((-1.14, -.60), (.62, 1.14))]; p.solid((0, .4, Z0 + .1), (1.3, .7, .08)); p.solid(((RX0 + RX1) / 2, RT / 2, (Z1 + RZ1) / 2), (RX1 - RX0, RT, RZ1 - Z1)); p.solid((0, TOP + .11, Z0 + .13), (2.34, .22, .24))
class FakeSide:
    """drawers on a face that looks along -x: builds in a turned frame, moves the labels with it"""
    def __init__(s, p, o, yaw): s.p, s.o, s.yaw = p, V(*o), yaw
    def drawer(s, y, w, h, lab, out):
        p = s.p
        with p.m.at(s.o, (0, s.yaw, 0)): drawer(p, (0, y, 0), w, h, "cup", None, out); label(p, (0, y + h * .24, out), None, .10, .024)
        R = rotm((0, s.yaw, 0)); p.text(lab, s.o + R @ V(0, y + h * .24, out + .0014), (0, s.yaw, 0), .0145, (.16, .14, .13), SANS)

def desk_main(): p = FP("desk_main", OFF); body(p); p.save("The main desk: partner's desk in oak with a return; a drawer for each month, one for NOT YET; a brass metre let into the front edge")

def duck(m, c, yaw):
    """a lead weight that holds a draughtsman's spline down by its beak"""
    with m.at(c, (0, yaw, 0)): m.soft("lead", (0, .022, -.035), (.040, .040, .085), .018, step=.05); m.box("felt", (0, .001, -.035), (.036, .002, .08), 0); m.tube("brassd", spline([(0, .030, .004), (0, .034, .020), (0, .022, .032), (0, .010, .034)], 9), .0024, 6)
def specs(m, c, yaw=0):
    with m.at(c, (0, yaw, 0)):
        for s in (-1, 1): m.tube("brass_aged", arc((s * .031, .020, 0), .0215, 0, 360, 25)[:-1], .0011, 6, True); m.tube("brass_aged", spline([(s * .052, .026, 0), (s * .054, .025, -.05), (s * .046, .012, -.11), (s * .030, .0015, -.135)], 12), .0010, 5)
        m.tube("brass_aged", arc((0, .022, 0), .0098, 20, 160, 8), .0012, 5)
def dividers(m, c, yaw=0, a=16, L=.15):
    with m.at(c, (0, yaw, 0)):
        for s in (-1, 1): e = V(s * L * math.sin(math.radians(a)), .003, L * math.cos(math.radians(a))); m.tube("brassd", [(0, .005, 0), e * .62 + (0, .002, 0)], [.0042, .0030], 8); m.tube("steel_bright", [e * .60 + (0, .002, 0), e], [.0024, .0004], 7)
        m.cyl("brassd", .0075, .0005, .0105, sides=16); m.cyl("brassd", .004, .0, .006, (0, .006, -.018), "z", 10)
def desk_main_dressed():
    p = FP("desk_main_dressed", OFF); m = p.m; y = TOP + .0012; p.inst("Desk", FR + "desk_main.tscn", OFF); p.inst("Lamp", FR + "lamp_desk_partners.tscn", (-.02, TOP, -.17), (0, 4, 0)); p.inst("LetterRack", PR + "personal/letter_rack.tscn", (-1.0, TOP + .237, -.42), (0, 9, 0))
    # the sheet being drawn, held by three ducks along a bent spline
    paper(m, (-.03, y, .165), .97, .69, -1.5, "map_02_felt", .012, seed=3); paper(m, (.60, y - .0006, .12), .62, .44, 7, "map_01_seen", .012, seed=5); paper(m, (-.86, y - .0004, .22), .50, .36, -9, "rej_3_sign", .02, seed=8)
    s = spline([(-.40, y + .005, .02), (-.20, y + .005, .10), (.03, y + .005, .06), (.26, y + .005, .15), (.40, y + .005, .11)], 34); m.tube("oak", s, .0028, 6)
    for i, a in ((5, 150), (16, 175), (27, 160)): duck(m, s[i] * (1, 0, 1) + (.012, y, -.033), 0 + (a - 165) * .6)
    dividers(m, (.16, y, .29), 205); pencil(m, (-.12, y, .36), 12); pencil(m, (.34, y, .33), 68, .11, "bakelite"); m.box("rubber" if 0 else "c_cush_rust", (-.235, y + .006, .345), (.045, .012, .022), .003, (0, 24, 0)); specs(m, (-.56, y, .33), 24)
    with m.at((.46, y + .008, .20), (0, -24, 0)): m.tube("brassd", arc((0, 0, 0), .046, 0, 360, 37, "xz")[:-1], .0045, 8, True); m.tube("mah", [(.050, 0, 0), (.064, 0, 0), (.075, 0, 0), (.155, 0, 0)], [.004, .004, .0085, .0075], 12); m.cyl("clear", .044, -.002, .003, sides=30)
    # notebook, coffee on a saucer with its rings, the watch the month is kept by, stones from further south
    p.book("open", (-.84, y, .36 - .09), (0, 9, 0), (.135, .018, .20), 6, TX + "pages_log.jpg", split=.66); p.inst("Cup", RR + "item_cup.tscn", (.80, y + .0035, .30), (0, 150, 0)); m.lathe("porcelain", [(0, 0), (.040, 0), (.072, .010), (.073, .012), (.040, .003), (0, .003)], (.80, y, .30), sides=36, crease=180); ring(m, .655, y + .0008, .375); ring(m, .69, y + .0009, .41)
    with m.at((.30, TOP, .485), (0, 0, 0)): pass
    p.inst("Stones", PR + "personal/find_stones.tscn", (-.72, TOP + .2375, -.42), (0, -4, 0)); p.inst("Tin", RR + "item_tin_night.tscn", (-.36, TOP + .2375, -.43), (0, 30, 0)); [pencil(m, (-.30, TOP, -.25), 0) for _ in ()]
    for i, (a, t_) in enumerate(((0, 9), (70, 12), (150, 7), (220, 11), (290, 10), (330, 14))): d = rotm((0, a, 0)) @ V(0, 0, .022); e = rotm((0, a, 0)) @ V(0, 0, .034); m.tube(("redwood", "bakelite", "redwood", "deal", "navy", "red")[i], [V(.245, TOP + .004, -.28) + d * .6, V(.245, TOP + .165 + .004 * i, -.28) + e], .0037, 6)
    m.lathe("porcelain", [(0, .001), (.030, .001), (.033, .004), (.033, .098), (.0345, .101), (.031, .101), (.030, .006), (0, .006)], (.245, TOP, -.28), sides=28); m.tube("bluering", arc((.245, TOP + .088, -.28), .0333, 0, 360, 29, "xz")[:-1], .0013, 5, True)
    # the return: typed answers, a stamp, tomorrow's list
    paper(m, (.93, RT + .0012, .84), .21, .297, 86, "paper", .008, seed=2); paper(m, (.94, RT + .0022, .87), .21, .297, 93, "letter", .01, seed=4); p.book("closed", (.95, RT + .0006, 1.38), (0, 78, 0), (.17, .038, .24), 17); p.book("closed", (.945, RT + .039, 1.375), (0, 96, 0), (.15, .026, .21), 31); p.inst("Watch", PR + "personal/find_coffee_rings.tscn", (.95, RT + .0006, 1.14), (0, -90, 0))
    with m.at((0, 0, 0)): c = V(-.02, 0, .86 - .0); 
    # waste paper, and one that missed
    b = V(-.88, 0, .84); m.lathe("c_sack", [(0, .004), (.105, .004), (.11, .01), (.140, .30), (.143, .31), (.137, .31), (.106, .012), (0, .012)], b, sides=28, crease=70); [m.tube("rope", arc(b + V(0, h, 0), r, 0, 360, 29, "xz")[:-1], .005, 6, True) for h, r in ((.012, .112), (.16, .127), (.31, .141))]
    g = np.random.default_rng(8)
    for q in ((-.90, .27, .82), (-.84, .29, .89), (-.93, .30, .90), (-.87, .33, .83), (-.62, .034, .93)):
        t = np.radians(np.linspace(-90, 90, 9)); a = np.radians(np.linspace(0, 360, 15)); P = np.stack([np.outer(np.cos(t), np.cos(a)), np.repeat(np.sin(t)[:, None], 15, 1), np.outer(np.cos(t), np.sin(a))], 2); k = 1 + g.normal(0, .17, (9, 15, 1)); k[:, -1] = k[:, 0]; k[0] = k[0, 0]; k[-1] = k[-1, 0]; m.gridm("card" if q[1] < .1 else "paper", P * k * .038 + V(*q), True, flip=True)
    p.text("Ridge at 31 W does not agree with\\nitself. Measure again before breakfast.", (.94, RT + .0036, .87), (-90, 93, 0), .0001) if 0 else None
    p.note("31 December, day 117.\\n\\nFlattened the December sheets. Nothing in them is wrong, which is a pity, as something is wrong in January's and it must have begun somewhere.\\n\\nAsk the desk for a drawer after NOT YET.", (-.84, y + .03, .27), (.34, .06, .26), "Read the day book"); p.save("The main desk in use: the sheet being drawn held under a spline by lead ducks, coffee, spectacles, the day book, waste paper")
ALL = [desk_main, desk_main_dressed]
