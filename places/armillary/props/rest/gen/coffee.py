from parts import *
TX = RES + "tex/"
def handle(m, mat, pts, r=.008, n=20, flat=.7): m.tube(mat, spline(pts, n), r, 9, flat=flat)
def percolator(m, body="enamel", lip="rim"):
    """enamel percolator, base y 0, spout +x, 0.24 tall"""
    m.lathe(body, [(0, .002), (.066, .002), (.072, .008), (.074, .02), (.066, .09), (.054, .165), (.053, .172)], sides=40); m.tube(lip, arc((0, .172, 0), .0535, 0, 360, 37, "xz")[:-1], .0024, 6, True); m.tube(lip, arc((0, .006, 0), .071, 0, 360, 37, "xz")[:-1], .002, 6, True)
    m.lathe(body, [(.055, .173), (.053, .180), (.036, .193), (.018, .198), (.017, .199)], sides=36); m.lathe("nickel", [(.018, .198), (.019, .204), (.016, .206)], sides=24); m.lathe("glass", [(.015, .204), (.019, .214), (.019, .222), (.012, .232), (0, .234)], sides=24); m.lathe("coffee", [(.006, .2), (.006, .224), (0, .226)], sides=10)
    m.tube(body, spline([(.060, .075, 0), (.088, .094, 0), (.100, .130, 0), (.116, .158, 0)], 18), np.linspace(.019, .0085, 18), 14); m.tube(lip, arc((.116, .158, 0), .0088, 0, 360, 17, "xz")[:-1], .0016, 5, True)
    handle(m, body, [(-.054, .158, 0), (-.088, .166, 0), (-.104, .130, 0), (-.096, .075, 0), (-.067, .050, 0)], .0075); [m.ell("iron", p, r, n=6) for p, r in (((.0725, .03, .012), (.002, .007, .009)), ((.055, .040, .046), (.005, .006, .004)))]
def spirit_stove(m, lit=True):
    """brass spirit burner under an iron trivet; the pot stands at y .115"""
    m.lathe("brass", [(0, 0), (.040, 0), (.044, .004), (.046, .020), (.040, .032), (.020, .036), (.018, .046), (.021, .048), (.021, .052), (.015, .052)], sides=36); m.lathe("white", [(.014, .045), (.012, .054), (0, .056)], sides=14)
    if lit:
        for k in range(7): a = k * .9; m.lathe("flame", [(.0045, .054), (.0055, .062), (.003, .078), (0, .092)], (.013 * math.cos(a), 0, .013 * math.sin(a)), sides=8)
    m.tube("iron", arc((0, .110, 0), .060, 0, 360, 33, "xz")[:-1], .0035, 7, True)
    for k in range(3): a = k * 2.094 + .5; c, s = math.cos(a), math.sin(a); m.tube("iron", spline([(.020 * c, .1125, .020 * s), (.062 * c, .111, .062 * s), (.078 * c, .05, .078 * s), (.088 * c, .003, .088 * s)], 14), .0035, 7)
    m.lathe("brass", [(0, .0), (.022, 0), (.022, .016), (.018, .018), (0, .018)], (.11, 0, .05), sides=24)    # its snuffer cap
def matches(m, pos, yaw=0):
    with m.at(pos, (0, yaw, 0)): m.box("kraft", (0, .008, 0), (.056, .016, .036), .0005); m.quad("matches", (0, .0163, 0), .055, .035, (-90, 0, 0)); [m.box("deal", (.05 + k * .006, .0015, .02 - k * .012), (.042, .002, .002), 0, (0, 20 + k * 47, 0)) for k in range(2)]; m.ell("coffee", (.071, .002, .013), .0022, n=5)
def moka(m):
    """octagonal stove-top pot, .20 tall, spout +x"""
    m.prism("alu", [(0, 0), (.046, 0), (.048, .003), (.040, .062), (.036, .070)]); m.prism("alu", [(.038, .070), (.040, .073), (.040, .080), (.036, .084)], 24); m.prism("alu", [(.035, .084), (.047, .165), (.048, .168)]); m.prism("alu", [(.049, .168), (.048, .172), (.012, .186), (0, .187)]); m.add("alu", [(.030, .168, .018), (.030, .168, -.018), (.064, .172, 0), (.040, .128, 0)], [(0, 2, 3), (2, 1, 3), (0, 1, 2)][:2])
    m.lathe("bakelite", [(.005, .186), (.006, .192), (.011, .198), (.010, .208), (0, .211)], sides=10); m.tube("bakelite", spline([(-.044, .155, 0), (-.066, .163, 0), (-.088, .150, 0), (-.092, .105, 0), (-.088, .080, 0)], 16), np.linspace(.0075, .0095, 16), 8, flat=.8); m.lathe("brass", [(.0055, 0), (.005, .006), (0, .007)], (.026, .035, .034), "z", 6)
def hotplate(m, mat="cream"):
    """single electric ring, .24 sq, top at y .078"""
    m.box(mat, (0, .038, 0), (.23, .052, .23), .012); [m.cyl("rubber", .012, 0, .014, (x, 0, z)) for x in (-.09, .09) for z in (-.09, .09)]; m.lathe("nickel", [(.096, .064), (.094, .068), (.086, .068), (.085, .064)], sides=36); m.lathe("iron", [(.084, .064), (.083, .076), (.080, .078), (0, .078)], sides=36)
    for r in (.078, .060, .042, .024): m.tube("ember", arc((0, .0775, 0), r, 0, 360, 41, "xz")[:-1], .0022, 5, True)
    m.lathe("bakelite", [(.021, 0), (.021, .003), (.017, .006), (.015, .018), (0, .019)], (0, .036, .115), "z", 20); m.box("white", (0, .046, .1345), (.002, .010, .001), 0); m.ell("ember", (.07, .036, .1155), .004, n=7)
def vacuum_pot(m, hand=True):
    """glass siphon on a stand, .40 tall: lower globe holds the finished coffee"""
    m.lathe("oakh", [(0, 0), (.088, 0), (.092, .004), (.090, .014), (.078, .020), (0, .020)], sides=40); m.tube("nickel", [(-.072, .02, 0), (-.072, .27, 0)], .0055, 10); m.ell("bakelite", (-.072, .275, 0), .010, n=8); m.tube("nickel", [(-.072, .212, 0), (-.022, .212, 0)], .0045, 8); m.lathe("nickel", [(.022, .204), (.024, .204), (.024, .220), (.022, .220)], sides=24); handle(m, "bakelite", [(-.076, .214, 0), (-.105, .214, 0), (-.122, .17, 0), (-.118, .11, 0)], .0095)
    g = [(.056 * math.cos(a), .152 + .056 * math.sin(a)) for a in np.radians(np.linspace(-90, 66, 22))] + [(.020, .212), (.0205, .222)]; m.lathe("glass", g, sides=40)
    lv = .030; q = [(.0545 * math.cos(a), .152 + .0545 * math.sin(a)) for a in np.radians(np.linspace(-90, math.degrees(math.asin(.012 / .0545)), 14))] + [(0, .164)]; m.lathe("coffee", q, sides=32)
    m.lathe("rubber", [(.0195, .214), (.022, .226), (.021, .238), (.012, .240)], sides=20); m.lathe("glass", [(.006, .135), (.006, .24), (.012, .245), (.035, .262), (.050, .285), (.053, .310), (.051, .385), (.053, .390)], sides=40); m.lathe("glass", [(.0515, .390), (.0495, .385), (.0515, .31)], sides=40)
    m.ell("beans", (0, .262, 0), (.033, .013, .033), n=12); m.lathe("c_shirt", [(.026, .258), (.030, .262), (.024, .268)], sides=20)
    m.lathe("brass", [(0, .020), (.026, .020), (.028, .024), (.026, .044), (.010, .050), (.010, .056), (0, .056)], sides=24); m.lathe("white", [(.006, .056), (.005, .063), (0, .064)], sides=8)
def hand_mill(m, mat="oakh"):
    """box mill with a brass dome and crank, .25 tall; drawer faces +z and stands open"""
    for z in (-.055, .055): m.box("oakv", (0, .062, z), (.125, .10, .010), .002)
    for x in (-.0575, .0575): m.box("oakv", (x, .062, 0), (.010, .10, .10), .002)
    m.box("oakh", (0, .006, 0), (.142, .012, .136), .004); m.box("oakh", (0, .117, 0), (.142, .012, .136), .004); m.box("oakh", (0, .045, .095), (.098, .055, .012), .003); m.ell("brass", (0, .045, .106), .007, n=8); m.bx("oakh", (-.045, .020, .0), (.045, .024, .09), 0); [m.bx("oakh", (x - .002, .020, .0), (x + .002, .062, .09), 0) for x in (-.045, .045)]; m.lathe("beans", [(.04, .030), (.02, .044), (0, .048)], (0, 0, .055), sides=14)
    m.lathe("brass", [(.056, .123), (.056, .126), (.050, .150), (.034, .172), (.014, .180)], sides=36); m.lathe("nickel", [(.008, .18), (.008, .196), (0, .197)], sides=12)
    m.tube("nickel", spline([(0, .194, 0), (.05, .197, .02), (.10, .214, .045)], 12), .005, 7, flat=.5); m.lathe("oakv", [(.004, .214), (.010, .220), (.013, .236), (.009, .248), (0, .251)], (.10, 0, .045), sides=14)
def kettle(m, mat="white", lip="rim"):
    """round-bellied enamel kettle, spout +x, .23 to the top of the bail"""
    m.lathe(mat, [(0, .002), (.080, .002), (.088, .008), (.092, .030), (.084, .075), (.060, .108), (.044, .116)], sides=44); m.lathe(mat, [(.046, .116), (.044, .121), (.024, .132), (.006, .135)], sides=32); m.lathe(lip, [(.005, .134), (.010, .142), (.009, .150), (0, .153)], sides=14); m.tube(lip, arc((0, .1165, 0), .0455, 0, 360, 33, "xz")[:-1], .0022, 6, True)
    q = spline([(.078, .045, 0), (.110, .060, 0), (.120, .095, 0), (.148, .122, 0)], 20); m.tube(mat, q, np.linspace(.017, .0075, 20), 14); m.tube(lip, arc((.148, .122, 0), .0078, 0, 360, 15, "xz")[:-1], .0015, 5, True)
    for s in (-1, 1): m.ell(mat, (s * .062, .108, 0), (.008, .010, .005), n=8)
    m.tube("nickel", spline([(-.062, .112, 0), (-.066, .17, 0), (-.04, .215, 0), (.04, .215, 0), (.066, .17, 0), (.062, .112, 0)], 28), .003, 7); m.tube("oakh", [(-.036, .2165, 0), (.036, .2165, 0)], .009, 9); m.ell("iron", (.050, .024, .0765), (.008, .007, .003), n=7)
def urn(m, mat="enamel"):
    """big enamelled urn on legs, tap +z, .70 tall"""
    for k in range(3): a = k * 2.094 + math.pi / 2 + math.pi / 3; c, s = math.cos(a), math.sin(a); m.tube("iron", spline([(.10 * c, .14, .10 * s), (.135 * c, .10, .135 * s), (.145 * c, .03, .145 * s), (.165 * c, .005, .165 * s)], 12), [.013] * 4 + [.010] * 4 + [.014] * 4, 9)
    m.lathe(mat, [(0, .115), (.10, .115), (.130, .128), (.148, .16), (.152, .20), (.152, .50), (.146, .525)], sides=56); m.lathe("nickel", [(.147, .522), (.156, .524), (.156, .534), (.147, .536)], sides=56); m.lathe(mat, [(.150, .536), (.146, .545), (.10, .580), (.03, .598), (.01, .600)], sides=48); m.lathe("bakelite", [(.008, .598), (.010, .610), (.022, .618), (.020, .634), (0, .638)], sides=18); m.tube("rim", arc((0, .205, 0), .1525, 0, 360, 65, "xz")[:-1], .003, 6, True)
    for s in (-1, 1): m.tube("nickel", spline([(s * .150, .46, 0), (s * .185, .465, 0), (s * .195, .42, 0), (s * .185, .375, 0), (s * .150, .38, 0)], 18), .006, 8); m.tube("oakv", [(s * .1935, .445, 0), (s * .1935, .395, 0)], .011, 9)
    m.tube("brass", [(0, .185, .14), (0, .185, .205)], .011, 12); m.lathe("brass", [(.016, 0), (.016, .004), (.012, .008)], (0, .185, .151), "z", 16); m.tube("brass", spline([(0, .185, .20), (0, .182, .220), (0, .150, .224)], 10), .0095, 12); m.cyl("brass", .012, .168, .210, (0, 0, .196)); m.tube("brass", [(0, .212, .196), (0, .222, .196)], .005, 8); m.tube("bakelite", [(-.030, .226, .196), (.030, .226, .196)], .007, 8)
    m.tube("glass", [(.055, .215, .158), (.055, .46, .158)], .0065, 10); m.tube("coffee", [(.055, .215, .158), (.055, .325, .158)], .0045, 8); [m.box("brass", (.055, y, .152), (.022, .016, .026), .003) for y in (.21, .465)]; m.lathe("paper", [(.1526, .36), (.1526, .44)], sides=14, a0=98, a1=132)
def flask(m, mat="c_plaid", h=.27):
    m.lathe("nickel", [(0, .0), (.042, 0), (.045, .004), (.045, .022)], sides=32); m.lathe(mat, [(.0448, .022), (.0448, h - .05)], sides=32); m.lathe("nickel", [(.0452, h - .05), (.045, h - .04), (.030, h - .022), (.026, h - .018), (.026, h), (.023, h + .001), (.021, h - .01)], sides=32); m.lathe("cork", [(.021, h - .006), (.022, h + .014), (.018, h + .018), (0, h + .018)], sides=20); m.tube("leather", spline([(-.046, h - .07, 0), (-.085, h - .08, 0), (-.085, .07, 0), (-.046, .06, 0)], 16), .006, 8, flat=.6)
def wheel_mill(m):
    """cast-iron counter mill, two flywheels on an x axle, .56 tall, drawer +z"""
    m.box("oakh", (0, .015, 0), (.27, .03, .24), .006); m.box("red_enamel", (0, .085, 0), (.16, .11, .15), .014); m.box("red_enamel", (0, .085, .072), (.10, .07, .014), .004); m.ell("brass", (0, .085, .084), .009, n=8); m.lathe("red_enamel", [(.055, .14), (.040, .17), (.045, .23), (.062, .26), (.058, .30), (.035, .32)], sides=36); m.lathe("brass", [(.035, .318), (.042, .324), (.078, .40), (.085, .408), (.083, .411), (.074, .402)], sides=40); m.lathe("beans", [(.072, .392), (.03, .402), (0, .404)], sides=24)
    m.tube("nickel", [(-.155, .255, 0), (.155, .255, 0)], .009, 12)
    for s in (-1, 1):
        x = s * .140; R = .175; m.tube("red_enamel", arc((x, .255, 0), R, 0, 360, 57, "zy")[:-1], .0125, 12, True); m.ell("red_enamel", (x, .255, 0), (.018, .028, .028), n=12)
        for k in range(5): a = k * 1.2566 + .4; q = [(x, .255 + r * math.sin(a + b), r * math.cos(a + b)) for r, b in ((.02, 0), (.07, .16), (.12, .14), (R, 0))]; m.tube("red_enamel", spline(q, 10), np.linspace(.010, .0065, 10), 8)
        m.tube("brass", arc((x + s * .0125, .255, 0), R, 0, 360, 57, "zy")[:-1], .0016, 5, True)
    a = .9; m.tube("nickel", [(.15, .255 + .175 * math.sin(a), .175 * math.cos(a)), (.215, .255 + .175 * math.sin(a), .175 * math.cos(a))], .005, 8); m.lathe("oakh", [(.008, .165), (.013, .18), (.014, .21), (.009, .225), (0, .226)], (0, .255 + .175 * math.sin(a), .175 * math.cos(a)), "x", 14)
    [m.lathe("nickel", [(.011, .03), (.011, .036), (.007, .040), (0, .041)], (x, 0, z), sides=6) for x in (-.115, .115) for z in (-.1, .1)]
def sack(m, r=.19, h=.46, mat="c_sack", seed=1, fill="beans", stencil=0):
    g = np.random.default_rng(seed); ph = g.uniform(0, 6, 8); n, k = 72, 34; P, U = [], []
    prof = [(0.01, .006), (.72, .006), (.97, .03), (1.06, .12), (1.05, .24), (.98, .36), (.90, .43), (.93, .475), (1.01, .485), (1.05, .465), (1.03, .435), (.98, .425)]; q = spline([(a, b / .46 * h, 0) for a, b in prof], k)
    for i, (a, y, _) in enumerate(q):
        t = y / h
        for j in range(n):
            th = j / (n - 1) * 2 * np.pi; f = (.008 + .020 * t * t) * (math.sin(5 * th + ph[0] + 3 * t) * .6 + math.sin(9 * th + ph[1] - 4 * t) * .5 + .4 * math.sin(14 * th + ph[2])) * (a > .5)
            rr = r * a + f; P.append((rr * math.cos(th) * 1.06, y + (.012 * math.sin(2 * th + ph[3]) + f * .5) * t, rr * math.sin(th))); U.append((th * r, i / k * h * 1.4))
    m.add(mat, P, grid(k, n)[:, [0, 2, 1]], U); R = r * .93; m.lathe(fill, [(R, h * .90), (R * .7, h * .945), (R * .3, h * .965), (0, h * .97)], sides=30)
    if stencil is not None:
        u, v = stencil % 2 * .5, stencil // 2 * .5; P, U = [], []
        for y in np.linspace(.68, .30, 8):
            for a in np.linspace(-.62, .62, 16): i = int(np.argmin(abs(q[:24, 1] - y * h))); rr = r * q[i, 0] + .018; P.append((rr * math.sin(a) * 1.06, y * h, rr * math.cos(a))); U.append((u + (a + .62) / 1.24 * .5, v + (.68 - y) / .38 * .5))
        m.add("stencil", P, grid(8, 16)[:, [0, 2, 1]], U)
def scoop(m, pos, rot=(0, 0, 0)):
    with m.at(pos, rot): m.lathe("nickel", [(.028, 0), (.028, .085)], (0, .028, 0), "x", 20, a0=200, a1=520 - 180); m.lathe("nickel", [(0, 0), (.028, .001)], (0, .028, 0), "x", 20); m.tube("oakh", [(-.002, .03, 0), (-.085, .036, 0)], [.007, .010], 9)
def jug(m, r=.045, h=.12):
    m.lathe("glass", [(0, .002), (r * .9, .002), (r, .008), (r * 1.02, h * .5), (r * .8, h * .82), (r * .92, h)], sides=32); m.lathe("coffee", [(0, .005), (r * .9, .005), (r * .97, .01), (r * .985, h * .42), (0, h * .42)], sides=28); m.tube("glass", spline([(-r * .85, h * .85, 0), (-r * 1.5, h * .8, 0), (-r * 1.5, h * .35, 0), (-r, h * .28, 0)], 14), .005, 8)
def dripstand(m):
    """wire stand with a cloth sock over a jug, .36 tall"""
    m.lathe("oakh", [(0, 0), (.072, 0), (.075, .004), (.072, .016), (0, .016)], sides=32); m.tube("iron", spline([(0, .016, -.06), (0, .26, -.062), (0, .30, -.058), (0, .312, -.045)], 20), .004, 8); m.tube("iron", arc((0, .312, 0), .044, 0, 360, 33, "xz")[:-1], .003, 7, True)
    g = [(.0435, .315), (.0455, .309), (.043, .30), (.039, .265), (.028, .205), (.012, .165), (0, .160)][::-1]; m.lathe("c_linen", g, sides=28); m.lathe("stain", [(.0125, .1645), (.0288, .2045), (.0375, .25), (.0385, .256)], sides=28); m.lathe("beans", [(.040, .290), (0, .284)], sides=20)
    with m.at((0, .016, .004)): jug(m, .043, .115)
    m.ell("coffee", (0, .156, 0), (.0022, .0035, .0022), n=6)

def c_one(name, fn, size, note):
    def f():
        p = Prop(name); fn(p); p.solid((0, size[1] / 2, 0), size); p.save(note)
    f.__name__ = name; return f
COFFEE = [c_one("item_cup", lambda p: cup(p.m, 0, 0, 0), (.1, .08, .09), "enamel mug, a quarter left"), c_one("item_percolator", lambda p: percolator(p.m), (.2, .23, .15), "enamel percolator"), c_one("item_moka", lambda p: moka(p.m), (.15, .2, .1), "stove-top pot"), c_one("item_kettle", lambda p: kettle(p.m), (.24, .22, .18), "enamel kettle"),
          c_one("item_tin_night", lambda p: tin(p.m, 0, 0, 0, "tin_coffee_a"), (.1, .13, .1), "coffee tin"), c_one("item_tin_meridian", lambda p: tin(p.m, 0, 0, 0, "tin_coffee_b"), (.1, .13, .1), "coffee tin"), c_one("item_sack", lambda p: sack(p.m), (.4, .46, .4), "open sack of beans"), c_one("item_hand_mill", lambda p: hand_mill(p.m), (.15, .25, .15), "box mill")]

def coffee_percolator():
    p = Prop("coffee_percolator"); m = p.m
    with m.at((0, 0, 0), (0, 4, 0)): crate(m, .58, .46, .40, False, stencil=2)
    y = .473; m.soft("c_towel", (0, y + .003, 0), (.44, .006, .34), .003, (0, 9, 0))
    with m.at((-.06, y + .006, -.03), (0, -16, 0)):
        spirit_stove(m)
        with m.at((0, .114, 0)): percolator(m)
    p.glow((-.06, y + .085, .05), .05, .45, (.5, .62, 1)); cup(m, .15, y + .006, .08, 30, .55); ring(m, .205, y + .004, -.06); tin(m, .19, y, -.12, "tin_coffee_b", yaw=-14, open_=True); tin(m, -.235, y, -.13, "tin_milk", .037, .10, 12); [m.lathe("coffee", [(.0035, .1002), (0, .1003)], (-.235 + a, y, -.13 + b), sides=7) for a, b in ((.022, .012), (-.024, -.008))]
    matches(m, (-.20, y + .005, .09), 24); spoon(m, (.075, y + .007, .135), 12); grounds(m, .15, y + .005, -.03, .014, 4, 22); p.solid((0, .24, 0), (.6, .48, .42)); p.save("Percolator on a spirit burner, on a stores crate")
def coffee_vacuum():
    p = Prop("coffee_vacuum"); m = p.m; H = .74; m.cyl("oakh", .30, H - .026, H, ch=.006, sides=56); m.lathe("oakv", [(.15, .0), (.155, .02), (.05, .05), (.030, .10), (.036, .30), (.028, .55), (.05, .69), (.12, H - .026)], sides=28)
    with m.at((-.06, H, -.06), (0, 10, 0)): vacuum_pot(m)
    cup(m, .14, H, .09, 15, .8); ring(m, .03, H, .17); ring(m, .045, H, .155, .036)
    with m.at((-.13, H, .16), (0, 14, 0)): m.box("leather", (0, .003, 0), (.15, .006, .20), .001); m.box("paper", (.002, .0085, 0), (.143, .006, .192), .0005); m.quad("brew_log", (.002, .0118, 0), .140, .187, (-90, 0, 0)); pencil(m, (.052, .012, .03), 78)
    with m.at((.17, H, -.10), (0, -25, 0)):           # stop-watch, lid up
        m.lathe("nickel", [(0, 0), (.022, 0), (.026, .004), (.026, .010), (.023, .013)], sides=32); m.lathe("white", [(.023, .0125), (0, .0125)], sides=28); m.box("rubber", (.005, .0131, -.004), (.018, .0006, .0012), 0, (0, 35, 0)); m.cyl("nickel", .0035, .026, .036, (0, .007, 0), "x", 10); m.tube("nickel", arc((.043, .007, 0), .008, 0, 360, 19, "xz")[:-1], .0013, 5, True)
    m.lathe("glass", [(0, .002), (.030, .002), (.033, .006), (.033, .07), (.0335, .075)], (.05, H, -.20), sides=24); beans(m, (.05, H, -.20), .024, 50, 3); [beans(m, (.05, H + .005 * k, -.20), .026, 40, 3 + k) for k in range(1, 6)]; p.solid((0, .37, 0), (.5, .74, .5)); p.save("Glass vacuum pot, timed and logged, on a pedestal table")
def coffee_moka():
    p = Prop("coffee_moka"); m = p.m; y0 = .78                     # a wall bracket holding a gimbal: the plate stays level
    m.bx("green", (-.20, .0, -.20), (.20, .05, .14), .006); m.tube("green", [(0, .05, -.06), (0, .62, -.06)], .034, 20); m.lathe("green", [(.10, .05), (.05, .07), (.034, .12)], (0, 0, -.06), sides=28)
    m.tube("green", spline([(0, .58, -.06), (-.12, .62, -.06), (-.245, .70, -.02), (-.255, y0 + .01, 0)], 22), .016, 12); m.tube("green", spline([(0, .58, -.06), (.12, .62, -.06), (.245, .70, -.02), (.255, y0 + .01, 0)], 22), .016, 12)
    for s in (-1, 1): m.cyl("brass", .012, -.028, .028, (s * .235, y0, 0), "x", 16); m.cyl("brass", .019, -.006, .006, (s * .262, y0, 0), "x", 6)
    with m.at((0, y0, 0), (-7, 0, 0)):                # outer ring, tipped with the ship
        m.lathe("brass", [(.205, -.016), (.211, -.016), (.211, .016), (.205, .016), (.205, -.016)], sides=64); [m.cyl("brass", .009, -.03, .03, (0, 0, s * .195), "z", 14) for s in (-1, 1)]; [m.cyl("brass", .016, -.005, .005, (0, 0, s * .214), "z", 6) for s in (-1, 1)]
    with m.at((0, y0, 0), (0, 0, 2)):
        m.lathe("brass", [(.172, -.014), (.178, -.014), (.178, .014), (.172, .014), (.172, -.014)], sides=64); m.lathe("iron", [(.172, -.012), (0, -.012), (0, -.018), (.172, -.018)], sides=48, flip=True); m.cyl("iron", .05, -.10, -.02, ch=.012)
        with m.at((-.02, -.012, -.01), (0, 10, 0), .84):
            hotplate(m)
            with m.at((0, .078, 0), (0, -22, 0)): moka(m)
        cup(m, .125, -.012, .055, -40, .7, .034, .062)
    cord(m, [(-.06, y0 + .02, -.11), (-.10, y0 - .10, -.19), (-.05, .45, -.17), (-.10, .10, -.17), (-.16, .055, -.17)], .0035, "rope"); p.glow((0, y0 + .12, .10), .10, .7, (1, .45, .2))
    m.box("oakh", (.0, .30, .035), (.30, .020, .16), .004); [m.box("oakh", (0, y, z), (.30, .012, .008), .002) for y, z in ((.345, .112), (.345, -.04))]; [m.box("oakv", (x, .33, z), (.012, .05, .008), .001) for x in (-.144, .144) for z in (.112, -.04)]; tin(m, -.075, .31, .035, "tin_coffee_a", .045, .115, 10); tin(m, .06, .31, .03, "tin_coffee_a", .045, .115, -70, open_=True); scoop(m, (.045, .395, .03), (0, 30, 62)); p.solid((0, .45, 0), (.5, .9, .44)); p.save("Moka pot on a hotplate in a brass gimbal: level whatever the ship does")
def coffee_cloth():
    p = Prop("coffee_cloth"); m = p.m; W, D, H = .74, .40, .86; table(m, W, D, H, True); m.bx("oakh", (-W / 2 + .05, .20, -D / 2 + .05), (W / 2 - .05, .22, D / 2 - .05)); m.box("slate", (.19, H + .006, -.01), (.25, .012, .25), .002)
    with m.at((-.05, H, -.02), (0, 20, 0)): dripstand(m)
    with m.at((.19, H + .012, -.01), (0, 205, 0)): kettle(m)
    with m.at((-.25, H, -.03), (0, 14, 0)): hand_mill(m)
    cup(m, .0, H, .135, 60, .4); grounds(m, -.235, H, .125, .020, 6, 36); beans(m, (-.13, H, .15), .035, 11, 2); m.tube("nickel", [(-W / 2 + .03, H - .12, D / 2 - .008), (-W / 2 + .30, H - .12, D / 2 - .008)], .005, 8)
    for k, x in enumerate((-.27, -.17)):              # yesterday's filters, rinsed and hung
        m.tube("iron", arc((x, H - .165, D / 2 + .010), .032, 0, 360, 25, "xy")[:-1], .0022, 6, True); P = [(x + .030 * (1 - t ** 1.6) * s, H - .168 - t * .115, D / 2 + .012 + .006 * math.sin(s * 5 + k)) for t in np.linspace(0, 1, 9) for s in np.linspace(-1, 1, 9)]; m.add("c_linen", P, grid(9, 9), None); m.add("stain", [(a + 0, b, c + .0015) for a, b, c in P[27:]], grid(6, 9), None)
    with m.at((.08, .22, 0), (0, 4, 0)): sack(m, .13, .34, seed=4, stencil=None)
    tin(m, -.20, .22, .0, "tin_coffee_a", yaw=20); tin(m, -.20, .355, .0, "tin_coffee_b", yaw=-24); p.solid((0, .43, 0), (W, .86, D)); p.save("Hand mill, cloth filter and kettle; rinsed filters hung to dry")
def coffee_urn():
    p = Prop("coffee_urn"); m = p.m; W, D, H = 1.05, .46, .88; xs = panel_front(m, W, H - .03, D / 2, n=2); m.bx("green", (-W / 2, .07, -D / 2), (W / 2, H - .03, D / 2 - .02), .002); m.bx("nickel", (-W / 2 - .01, H - .03, -D / 2), (W / 2 + .01, H, D / 2 + .012), .006); [pull(m, x, .70, D / 2 - .016) for x in xs]; [m.quad("paper", (x, .62, D / 2 - .0175), .10, .03) for x in xs]
    p.text("CUPS (40)", (xs[0], .62, D / 2 - .017), (0, 0, 0), .014, font="IBMPlexSansCondensed-SemiBold.ttf"); p.text("CUPS (40)", (xs[1], .62, D / 2 - .017), (0, 0, 0), .014, font="IBMPlexSansCondensed-SemiBold.ttf")
    with m.at((-.18, H, -.03)): urn(m)
    a = math.radians(65); c = V(-.18, H + .40, -.03) + .1555 * V(math.cos(a) * -1 * -1 * 0 - math.cos(a), 0, math.sin(a)); p.text("serves 40", tuple(c), (0, -25, 0), .023)
    m.lathe("nickel", [(.06, .002), (.066, .002), (.068, .012), (.066, .014), (.064, .006), (0, .005)], (-.18, H, .185), sides=32); cup(m, -.18, H + .006, .185, 30, .5)
    m.bx("oakh", (-.50, H + .78, -D / 2), (.50, H + .86, -D / 2 + .018), .003); [m.tube("brass", spline([(x, H + .815, -D / 2 + .018), (x, H + .80, -D / 2 + .035), (x, H + .790, -D / 2 + .05), (x, H + .803, -D / 2 + .060)], 12), .0028, 6) for x in np.linspace(-.45, .45, 10)]
    for k, x in enumerate(np.linspace(-.45, .45, 10)): p.text(str(k + 1), (x, H + .845, -D / 2 + .0186), (0, 0, 0), .016, font="IBMPlexSansCondensed-SemiBold.ttf", color=(.2, .14, .08))
    with m.at((-.45 + .1 * 3, H + .740, -D / 2 + .052), (0, 90, 0)):
        with m.at((-.066, .0, 0), (0, 0, 0)): cup(m, 0, -.02, 0, 0, 0, drip=False)
    tin(m, .20, H, -.10, "tin_coffee_b", .085, .20, 8); tin(m, .36, H, -.08, "tin_biscuit", .07, .10, -12); m.ell("crust", (.30, H + .006, .09), (.032, .006, .032), (0, 0, 0), 12); m.ell("crust", (.345, H + .012, .10), (.032, .006, .032), (0, 0, 14), 12); grounds(m, .05, H, .12, .012, 9, 16); spoon(m, (.13, H, .13), -30)
    p.solid((0, .44, 0), (W, .88, D)); p.solid((-.18, 1.2, -.03), (.34, .6, .34)); p.save("The urn that serves forty; one cup on a rail for ten")
def coffee_flask():
    p = Prop("coffee_flask"); m = p.m; W, D, H = .44, .32, .30; crate(m, W, H, D, True, stencil=1)
    m.soft("felt", (-.02, .10, 0), (W - .06, .17, D - .05), .02, seed=3)
    for k in range(3): m.soft("felt", (-.15 + .13 * k * 1.15, .20, -.085), (.10, .08, .10), .03, seed=k)
    with m.at((-.055, .225, .025), (0, 12, 84)):
        with m.at((0, -.13, 0)): flask(m)
    with m.at((-.01, H + .19, -D / 2 - .02), (-96 + 180, 0, 0)): [m.box("oakh", (0, 0, -D / 2 + (k + .5) * D / 3), (W, .013, D / 3 - .006), .002) for k in range(3)]; m.soft("felt", (0, .018, 0), (W - .06, .024, D - .05), .011)
    for x in (-.13, .13): m.box("brass", (x, H + .005, -D / 2 - .004), (.04, .05, .004), .001)
    with m.at((.155, .222, .08)): cup(m, 0, 0, 0, 20, .65, .030, .052, "nickel", "nickel")
    with m.at((.10, .186, .10), (0, 24, 0)): m.box("kraft", (0, .010, 0), (.10, .020, .075), .004); m.soft("crust", (.008, .030, 0), (.082, .020, .062), .008, seed=3)
    m.tube("leather", spline([(-W / 2 - .003, .20, 0), (-W / 2 - .05, .19, .05), (-W / 2 - .09, .03, .16), (-.05, .008, .30), (.16, .007, .27), (.26, .03, .15), (W / 2 + .05, .17, .04), (W / 2 + .003, .20, 0)], 50), .009, 7, flat=.35); p.solid((0, .15, 0), (W, .3, D)); p.save("Flask in a crate padded for a valve: coffee for the far end of the ship")
def coffee_bench():
    p = Prop("coffee_bench"); m = p.m; W, D, H = 1.50, .58, .90; m.box("oakh", (0, H - .03, 0), (W, .06, D), .006)
    for x in (-1, 1):
        for z in (-1, 1): m.box("oakv", (x * (W / 2 - .09), (H - .06) / 2, z * (D / 2 - .07)), (.08, H - .06, .08), .005)
        m.box("oakh", (x * (W / 2 - .09), .18, 0), (.05, .07, D - .22), .004)
    m.bx("oakh", (-W / 2 + .06, .215, -D / 2 + .05), (W / 2 - .06, .24, D / 2 - .05)); m.bx("oakh", (-W / 2, H, -D / 2), (W / 2, H + .30, -D / 2 + .02), .003)
    with m.at((-.42, H, -.02), (0, 12, 0)): wheel_mill(m)
    with m.at((.44, .24, .02), (0, -8, 0)): sack(m, .19, .42, seed=2)
    with m.at((.02, .24, .02), (0, 10, 0)): sack(m, .17, .30, seed=7, stencil=None)
    tin(m, -.40, .24, .02, "tin_biscuit", .11, .16, 10)
    with m.at((.14, H, -.06)):                         # beam scale
        m.box("iron", (0, .012, 0), (.24, .024, .10), .006); m.tube("brass", [(0, .024, 0), (0, .17, 0)], .007, 10); m.ell("brass", (0, .175, 0), .011, n=8)
        with m.at((0, .155, 0), (0, 0, -6)): m.tube("brass", [(-.14, 0, 0), (0, .008, 0), (.14, 0, 0)], [.003, .006, .003], 8)
        for s, y in ((-1, .170), (1, .140)):
            [m.tube("brass", [(s * .139, y, 0), (s * .139 + .05 * math.cos(a), y - .11, .05 * math.sin(a))], .0009, 4, caps=False) for a in (.5, 2.6, 4.7)]; m.lathe("brass", [(0, -.008), (.035, -.006), (.054, .004), (.056, .005), (.053, .006), (.034, -.004), (0, -.006)], (s * .139, y - .112, 0), sides=32)
        m.lathe("beans", [(.045, 0), (.02, .012), (0, .015)], (-.139, .056, 0), sides=18); m.lathe("brass", [(0, 0), (.014, 0), (.014, .022), (.006, .026), (.008, .034), (0, .036)], (.139, .022, 0), sides=18)
    scoop(m, (.38, H, .12), (0, 150, 0)); beans(m, (.34, H, .15), .05, 16, 5); beans(m, (-.20, H, .16), .06, 14, 8); cup(m, -.14, H, .19, 30, .2); tin(m, .52, H, -.14, "tin_coffee_a", yaw=10); tin(m, .64, H, -.15, "tin_coffee_a", yaw=-22); tin(m, .58, H + .135, -.145, "tin_coffee_b", yaw=4)
    m.bx("slate", (-.05, H + .07, -D / 2 + .020), (.42, H + .27, -D / 2 + .026), .001); p.text("COFFEE\n卌".replace("卌", "") + "used  29¼ kg\nleft   30¾ kg\ndays  plenty", (.06, H + .17, -D / 2 + .0268), (0, 0, 0), .034, (.82, .82, .78), align=0)
    for k in range(4):
        for j in range(4): m.tube("white", [(.29 + k * .0 + j * .012 + (k % 2) * .065, H + .225 - (k // 2) * .06, -D / 2 + .0266), (.292 + j * .012 + (k % 2) * .065, H + .185 - (k // 2) * .06, -D / 2 + .0266)], .0011, 4)
        m.tube("white", [(.284 + (k % 2) * .065, H + .19 - (k // 2) * .06, -D / 2 + .0268), (.334 + (k % 2) * .065, H + .22 - (k // 2) * .06, -D / 2 + .0268)], .0011, 4)
    p.solid((0, .47, 0), (W, .94, D)); p.solid((-.42, 1.18, -.02), (.34, .5, .36)); p.save("Store bench: bolted flywheel mill, sacks, scale and the tally")
COFFEE += [coffee_percolator, coffee_vacuum, coffee_moka, coffee_cloth, coffee_urn, coffee_flask, coffee_bench]
