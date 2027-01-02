"""Lamps, each a parts/lamps/lamp.gd root with the bulb as a Fixture. Shades are brass-lipped enamel or parchment."""
from fkit import *
WARM = (1, .85, .69)
def tag(p, c, lines, yaw=0, w=.05, h=.03, size=.0085, string=None):
    """a luggage tag on a string"""
    m = p.m
    with m.at(c, (0, yaw, 0)): m.box("card", (0, 0, 0), (w, h, .0012), 0)
    p.text(lines, V(*c) + rotm((0, yaw, 0)) @ V(0, 0, .0012), (0, yaw, 0), size, (.2, .17, .2))
    if string is not None: m.tube("string", [V(*c) + V(0, h / 2, 0), (V(*c) + V(*string)) / 2 + V(.004, 0, .003), string], .0009, 5)

def lamp_desk_partners():
    p = FP("lamp_desk_partners"); m = p.m
    m.lathe("brassd", [(0, 0), (.098, 0), (.102, .004), (.100, .012), (.084, .018), (.050, .024), (.030, .036), (.020, .052), (.014, .06)], sides=40); m.lathe("felt", [(.095, -.0006), (0, -.0006)], sides=20)
    m.turn("brassd", [(.0125, .058), (.0105, .07), (.0105, .20), (.015, .206), (.018, .215), (.015, .224), (.0105, .23), (.0105, .405), (.016, .412), (.016, .440), (.008, .452), (.011, .462), (.006, .474), (0, .476)], sides=20)
    m.tube("brassd", spline([(-.29, .400, 0), (-.20, .425, 0), (0, .428, 0), (.20, .425, 0), (.29, .400, 0)], 24), .0065, 10)
    for s in (-1, 1):
        with m.at((s * .17, .395, 0)): strip_shade(m, .235, .058, 18, 198 if 0 else 162, "enamelg"); m.cyl("tube_lit", .011, -.085, .085, (0, .018, 0), "x", 12); m.cyl("brassd", .012, -.115, -.085, (0, .018, 0), "x", 12); m.cyl("brassd", .008, .052, .066, (0, 0, 0), sides=10)
        m.tube("brassd", [(s * .215, .398, .045), (s * .215, .32, .046)], .0011, 5); m.ell("brassd", (s * .215, .315, .046), (.0045, .006, .0045), n=6)
    m.tube("brassd", arc((0, .235, .022), .022, 0, 360, 19, "zy")[:-1], .0024, 6, True)   # where it is lifted
    p.lamp((-.17, .385, 0), .5, 3.2, .18, (0, -1, .08), 68, shadows=False, bulb=.2); p.spot((.17, .39, 0), (.17, 0, .03), .5, 3.2, 68, WARM, False); cord(m, [(0, .008, -.098), (.02, .004, -.17), (.10, .004, -.21), (.24, .004, -.20)], .003, "rubber", 16)
    p.save("Two-shade brass and green desk lamp for a desk worked from both sides, by one person")

def lamp_picture():
    p = FP("lamp_picture"); m = p.m
    m.box("brassd", (0, 0, .004), (.16, .034, .008), .003); [m.prism("steel_bright", [(.004, 0), (.004, .002), (0, .0025)], 6, (s * .06, 0, .008)) if 0 else m.ell("brassd", (s * .06, 0, .0085), (.005, .005, .002), n=6) for s in (-1, 1)]
    for s in (-1, 1): m.tube("brassd", spline([(s * .045, 0, .006), (s * .05, .045, .04), (s * .055, .10, .11), (s * .06, .105, .20)], 18), .0038, 8)
    with m.at((0, .095, .215), (28, 0, 0)): strip_shade(m, .46, .040, 8, 172, "brassd", "shade_inner"); m.cyl("tube_lit", .0095, -.19, .19, (0, .012, 0), "x", 12); [m.cyl("bakelite", .010, a, b, (0, .012, 0), "x", 12) for a, b in ((-.225, -.19), (.19, .225))]; m.cyl("brassd", .006, .228, .25, (0, .0, 0), "x", 10)
    m.tube("rubber", spline([(0, -.016, .005), (.004, -.05, .004), (0, -.10, .004)], 8), .0025, 6)
    p.lamp((0, .095, .212), .55, 2.6, .12, (0, -1, -.42), 62, shadows=False, bulb=.2); p.save("Brass picture lamp on two thin arms; hangs over a frame and lights down it")

def lamp_blackboard():
    p = FP("lamp_blackboard"); m = p.m; L = 1.6
    for s in (-1, 1):
        x = s * .56; m.box("ogreen", (x, -.02, .014), (.034, .11, .05), .003); m.cyl("brassd", .012, .039, .052, (x, -.045, 0), "z", 12); m.box("brassd", (x, -.045, .056), (.036, .008, .008), .002)
        m.tube("brassd", spline([(x, .02, .012), (x, .17, .02), (x, .27, .12), (x, .275, .30), (x, .255, .40)], 22), .0075, 10); m.cyl("brassd", .016, -.016, .016, (x, .252, .405), "x", 16); m.ell("brassd", (x + s * .024, .252, .405), (.010, .014, .014), n=8)
        m.tube("brassd", [(x, .10, .012), (x, .225, .16)], .0036, 6)
    with m.at((0, .235, .415), (24, 0, 0)):
        strip_shade(m, L, .060, 6, 174, "enamelg"); [m.cyl("tube_lit", .011, a - .17, a + .17, (0, .016, 0), "x", 12) for a in (-.57, -.19, .19, .57)]
        for a in (-.77, -.38, 0, .38, .77): m.cyl("bakelite", .012, a - .016, a + .016, (0, .016, 0), "x", 12)
        m.box("brassd", (0, .0585, .012), (.12, .002, .022), .0008, (-12, 0, 0))
    cord(m, [(.56, .0, .0), (.60, -.05, .003), (.585, -.25, .003), (.59, -.5, .003)], .003, "rubber", 18); m.tube("string", [(.70, .232, .46), (.70, .10, .462)], .0012, 5); m.ell("porcelain", (.70, .092, .462), (.008, .011, .008), n=8)
    p.lamp((-.42, .225, .41), .9, 3.2, .1, (0, -1, -.52), 74, shadows=False, bulb=.2); p.spot((.42, .225, .41), (.42, -.8, -.08), .9, 3.2, 74, WARM, False); p.save("Long shaded strip on two brass arms, clamped to a blackboard's top edge")

def lamp_standard():
    p = FP("lamp_standard"); m = p.m
    m.lathe("brassd", [(0, 0), (.145, 0), (.15, .006), (.146, .018), (.12, .028), (.06, .042), (.035, .065), (.022, .085)], sides=44)
    m.turn("mah", [(.020, .08), (.030, .10), (.034, .13), (.026, .165), (.021, .18), (.0195, .30), (.0185, .88), (.021, .90), (.028, .92), (.030, .94), (.021, .965), (.0175, .98), (.015, 1.30), (.020, 1.325), (.013, 1.34)], sides=24); m.lathe("brassd", [(.022, .885), (.0235, .89), (.022, .895)], sides=24)
    m.tube("brassd", [(0, 1.33, 0), (0, 1.52, 0)], .0075, 12); m.cyl("brassd", .019, 1.50, 1.55, sides=18); m.lathe("parch", [(.235, 1.46), (.205, 1.60), (.165, 1.745)], sides=44)
    for y, r in ((1.46, .2355), (1.745, .1655)): m.tube("tapered" if 0 else "brassd", arc((0, y, 0), r, 0, 360, 45, "xz")[:-1], .0028, 6, True)
    for k in range(3): a = k * 2.094; m.tube("brassd", [(0, 1.50, 0), (.233 * math.cos(a), 1.463, .233 * math.sin(a))], .002, 5)
    for k in range(24): a = k * 2 * math.pi / 24; m.tube("string", [(.235 * math.cos(a), 1.460, .235 * math.sin(a)), (.236 * math.cos(a), 1.425, .236 * math.sin(a))], .0016, 4)
    m.tube("brassd", [(.05, 1.50, .05), (.055, 1.30, .055)], .0011, 4); m.ell("brassd", (.055, 1.295, .055), (.006, .008, .006), n=7); m.wear((0, .93, .03), (.05, .09, .04), .9)
    cord(m, [(0, .012, -.145), (.03, .005, -.22), (.16, .005, -.27), (.34, .005, -.24)], .0032, "c_cush_rust", 18)
    p.lamp((0, 1.575, 0), 1.35, 4.5, .28, (0, -1, 0), 58); p.solid((0, .8, 0), (.12, 1.6, .12)); tag(p, (.03, 1.155, .018), "lamp 3\\nday 88", 20, .042, .032, .0095, string=(.012, 1.215, .01)); p.save("Standard lamp: mahogany column, fringed parchment shade, a tag for the day its bulb was changed")

def lamp_tripod():
    p = FP("lamp_tripod"); m = p.m; top = V(0, 1.16, 0)
    for k in range(3):
        a = math.radians(90 + 120 * k); f = V(.34 * math.cos(a), 0, .34 * math.sin(a)); t = top + V(.05 * math.cos(a), -.03, .05 * math.sin(a)); u = V(-math.sin(a), 0, math.cos(a)); mid = f + (t - f) * .42
        for s in (-1, 1): m.tube("oak", [t + u * s * .034, mid + u * s * .014], .0105, 8)
        m.tube("oak", [f + (t - f) * .05, f + (t - f) * .56], .0135, 8); m.tube("brassd", [f, f + (t - f) * .07], [.003, .0155], 10); [m.cyl("brassd", .022, -.011, .011, f + (t - f) * q, "y", 14) for q in (.42, .56)]; m.ell("brassd", mid + V(math.cos(a), 0, math.sin(a)) * .024, (.011, .014, .011), n=7); m.tube("string", [f + (t - f) * .25, V(0, .29, 0)], .0016, 4); m.wear(f + (t - f) * .5, .05, .6)
    m.cyl("oak", .078, 1.125, 1.155, ch=.005, sides=32); m.cyl("brassd", .066, 1.155, 1.170, sides=36); [m.cyl("brassd", .011, 1.168, 1.185, (.05 * math.cos(a), 0, .05 * math.sin(a)), sides=12) for a in (.5, 2.6, 4.7)]; m.cyl("brassd", .056, 1.185, 1.196, sides=36)
    m.cyl("brassd", .0095, 1.19, 1.62, sides=14); m.cyl("brassd", .018, 1.50, 1.535, sides=16); m.ell("brassd", (.022, 1.517, 0), (.010, .013, .013), n=8)
    arm = spline([(0, 1.517, .0), (0, 1.60, .10), (0, 1.63, .26), (0, 1.56, .39)], 22); m.tube("brassd", arm, .0065, 10)
    with m.at((0, 1.545, .405), (-26, 0, 0)):
        o = [(.018, .045), (.026, .030), (.05, .005), (.105, -.055), (.112, -.075)]; m.lathe("enamelg", o[::-1], sides=36, crease=180); m.lathe("shade_inner", [(a - .0016, b) for a, b in o[::-1]], sides=36, crease=180, flip=True); m.tube("brassd", arc((0, -.075, 0), .112, 0, 360, 37, "xz")[:-1], .0026, 6, True); m.cyl("brassd", .018, .035, .075, sides=16)
    m.tube("string", [(0, 1.125, 0), (0, .36, 0)], .0011, 4); m.turn("brassd", [(0, .285), (.004, .30), (.016, .335), (.017, .348), (.006, .356), (.004, .366), (0, .368)], sides=16)
    cord(m, [(0, 1.60, -.01), (0, 1.45, -.03), (.02, 1.12, -.10), (.05, .6, -.20), (.03, .02, -.30), (.12, .004, -.42)], .003, "rubber", 30)
    p.lamp((0, 1.515, .42), 1.1, 3.6, .12, (0, -1, .42), 56); p.solid((0, .6, 0), (.42, 1.2, .42)); p.save("Reading lamp made from a spare theodolite tripod; its plumb bob still hangs where the instrument stood")
ALL = [lamp_desk_partners, lamp_picture, lamp_blackboard, lamp_standard, lamp_tripod]
