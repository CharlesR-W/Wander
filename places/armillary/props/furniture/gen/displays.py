"""Freestanding frames, 3.2 m wide, for the wide sheets and the drying line; feet for the wall blackboards.
Every piece here shares the origin of what it carries: put both at the same position and rotation."""
from fkit import *
X = 1.585
def frame(p, H, wheels=True):
    """two steel posts on oak sledge feet, a brass-capped top rail, a cross of wire behind"""
    m = p.m; z = -.045
    for s in (-1, 1):
        x = s * X; m.bx("ogreen", (x - .019, .05, z - .022), (x + .019, H, z + .022), .004); m.lathe("brassd", [(0, H + .030), (0, H + .030)][:0] or [(.012, H - .002), (.020, H + .006), (.021, H + .018), (.012, H + .030), (0, H + .032)], (x, 0, z), sides=18)
        o = [(-.40, .055), (.40, .055), (.40, .075), (.34, .095), (.10, .125), (-.10, .125), (-.34, .095), (-.40, .075)]; m.at((x, 0, z), (0, -90, 0)).__enter__(); m.pad("oak", dens(o, .07), .050, .006, 0, rings=(.5, 0), nr=3); m.stack.pop(); m.wear((x, .11, z + .25), (.05, .04, .14), .9)
        for q in (-.33, .33):
            if wheels: castor(m, (x, 0, z + q), .026, 20 * s + q * 90)
            else: m.cyl("brassd", .022, 0, .058, (x, 0, z + q), sides=18)
        for q in (-1, 1): m.tube("brassd", [(x, .42, z + q * .02), (x, .11, z + q * .26)], .006, 8); m.cyl("brassd", .010, -.024, .024, (x, .42, z), "x", 12)
        m.cyl("brassd", .016, -.006, .020 , (x, H - .16, z - .03), "z", 14)
    m.bx("ogreen", (-X, H - .055, z - .014), (X, H - .015, z + .014), .004); m.bx("oak", (-X + .02, .20, z - .012), (X - .02, .27, z + .012), .004); m.wear((.2, .27, z), (.4, .03, .03), .9)
    for s in (-1, 1): m.tube("steel_bright", [(s * (X - .03), .30, z - .02), (-s * (X - .03), H - .09, z - .02)], .0018, 5)
    m.cyl("brassd", .030, z - .026, z - .016, (0, (.30 + H - .09) / 2, 0), "z", 20)
    for s in (-1, 1): a = math.atan2(H - .39, 2 * (X - .03)); c = V(s * .55, (.30 + H - .09) / 2 - .55 * math.tan(a) * 1, z - .02); m.tube("brassd", [c - V(s * .05, -.05 * math.tan(a), 0), c + V(s * .05, -.05 * math.tan(a), 0)], .005, 8)
    for s in (-1, 1): p.solid((s * X, .07, z), (.06, .14, .82))
    p.solid((0, H / 2, z), (2 * X + .04, H, .05))
def bar(m, y, z=-.030, mat="oak"): m.bx(mat, (-X + .02, y - .024, z - .012), (X - .02, y + .024, z + .010), .004); [m.cyl("brassd", .011, 0, .006, (s * (X - .05), y, z + .010), "z", 12) for s in (-1, 1)]
def display_frame():
    p = FP("display_frame"); m = p.m; frame(p, 2.10); bar(m, 1.96)
    for i, x in enumerate((-1.30, -.78, -.26, .26, .78, 1.30)):        # bulldog clips on hooks, one sheet corner left in the third
        m.tube("brassd", [(x, 1.985, -.018), (x, 1.99, -.008), (x, 1.95, -.006), (x, 1.915, -.008)], .0022, 6); m.box("steel_bright", (x, 1.895, -.006), (.055, .034, .010), .003); m.cyl("steel_bright", .006, -.030, .030, (x, 1.915, -.006), "x", 10)
        if i == 2: m.slab("card", [(x - .035, 0), (x + .03, 0), (x - .004, .004)], 0, .001, 0) if 0 else m.add("card", [(x - .034, 1.885, -.005), (x + .034, 1.885, -.005), (x + .010, 1.835, .004), (x - .018, 1.850, .002)], [(0, 2, 1), (0, 3, 2), (0, 1, 2), (0, 2, 3)])
    p.save("Empty frame for sheets up to 3.1 m wide; one clip still holds the corner of whatever was taken down in a hurry")
def display_frame_maps():
    p = FP("display_frame_maps"); m = p.m; frame(p, 2.12); bar(m, 2.0); p.inst("Maps", PR + "charting/hanging_maps.tscn", (0, 0, 0)); m.bx("oak", (-.50, .235, -.02), (.50, .255, .10), .004); roll(m, (-.42, .285, .035), (.38, .285, .03), .030); roll(m, (-.34, .279, .078), (.30, .279, .075), .024, "card")
    p.save("The three hanging sheets on wheels: the wall map that can be walked round")
def display_frame_rejected():
    p = FP("display_frame_rejected"); m = p.m; frame(p, 2.40); m.bx("cork", (-X + .025, .60, -.022), (X - .025, 2.335, -.004), .001)
    for a, b, c, d in ((-X + .02, .575, X - .02, .612), (-X + .02, 2.325, X - .02, 2.36), (-X + .02, .575, -X + .050, 2.36), (X - .050, .575, X - .02, 2.36)): m.bx("oak", (a, b, -.026), (c, d, .004), .003)
    for x in (-.52, .52): m.bx("deal", (x - .03, .6, -.040), (x + .03, 2.34, -.022), .002)
    p.text("REJECTED\\nbut keep", (.0, 1.62, -.0722), (0, 180, 0), .11, (.72, .68, .55), SANS) if 0 else None
    p.inst("Rejected", PR + "charting/rejected_maps_wall.tscn", (0, 0, .0015)); m.box("card", (.0, 1.75, -.0415), (.34, .22, .0015), 0, (0, 0, 2)); p.text("BACK OF THE\\nREJECTED SHEETS\\n(nothing here to reject yet)", (0, 1.75, -.0432), (0, 180, -2), .030, (.16, .15, .2), SANS)
    p.save("Cork-faced frame carrying the nine rejected sheets; the back is labelled as well")
def display_frame_drying():
    p = FP("display_frame_drying"); m = p.m; frame(p, 2.08); bar(m, 1.965); p.inst("Line", PR + "instruments/drying_line.tscn", (0, 0, -.012)); m.bx("ocream", (-1.30, .275, -.10), (1.30, .283, .12), .003); [m.bx("ocream", a, b, .002) for a, b in (((-1.30, .28, -.10), (1.30, .315, -.094)), ((-1.30, .28, .114), (1.30, .315, .12)), ((-1.30, .28, -.10), (-1.294, .315, .12)), ((1.294, .28, -.10), (1.30, .315, .12)))]
    m.lathe("water", [(.07, .2846), (0, .2846)], (-.35, 0, .02), sides=20); m.lathe("water", [(.045, .2846), (0, .2846)], (.62, 0, .0), sides=18); p.save("The drying line on wheels, an enamel drip tray under the prints")

def screw(m, c): m.cyl("brassd", .012, 0, .010, c, "z", 14); m.tube("brassd", [V(*c) + V(-.022, 0, .010), V(*c) + V(.022, 0, .010)], .0045, 8)
def easel_wide():
    p = FP("easel_wide"); m = p.m; z = -.035; y0 = .97
    for s in (-1, 1):
        x = s * 1.12; m.bx("oak", (x - .032, .06, z - .028), (x + .032, 2.33, z + .028), .006); m.bx("oak", (x - .038, .035, z - .40), (x + .038, .10, z + .42), .014); [m.bx("oak", (x - .042, 0, z + q - .06), (x + .042, .04, z + q + .06), .006) for q in (-.33, .35)]; m.tube("oak", [(x, .09, z - .34), (x, .98, z - .03)], .018, 9)
        for y in (.28, .22): peg(m, (x - .015, y, z + .028)); peg(m, (x + .015, y, z + .028))
        m.bx("oak", (x - .045, y0 - .045, z - .02), (x + .045, y0 - .001, .085), .006); m.bx("oak", (x - .045, y0 - .01, .066), (x + .045, y0 + .012, .085), .004); m.bx("brassd", (x - .020, 2.235, z), (x + .020, 2.255, .055), .002); m.bx("brassd", (x - .020, 2.215, .046), (x + .020, 2.255, .055), .002); screw(m, (x, 2.29, z + .028))
        for k in range(6): m.cyl("dark_in", .006, 0, .001, (x, .52 + .07 * k, z + .0282), "z", 10)
        m.wear((x, .10, z + .30), (.06, .04, .12), 1); m.wear((x, 1.0, .08), (.06, .05, .03), .8); p.solid((x, .07, z), (.08, .14, .82)); p.solid((x, 1.15, z), (.07, 2.3, .06))
    m.bx("oak", (-1.12, .46, z - .016), (1.12, .55, z + .016), .005); m.bx("oak", (-1.12, 1.55, z - .030), (1.12, 1.62, z - .004), .005)
    m.soft("felt", (.72, .575, z), (.12, .045, .05), .012, step=.05); m.bx("oak", (.66, .598, z - .022), (.78, .618, z + .022), .005); p.solid((0, 1.6, z), (2.9, 1.3, .05)); p.save("Two oak trestles and a stretcher: feet for the 2.9 m blackboard")
def legs(p, x0, x1, y1, zt, L, y0):
    m = p.m; z = -.032
    for s in (-1, 1): a, b = V(s * x0, 0, z), V(s * x1, y1, z); d = b - a; w = math.degrees(math.atan2(-d[0], d[1])); m.at((a + b) / 2, (0, 0, w)).__enter__(); m.box("oak", (0, 0, 0), (.050, np.linalg.norm(d), .028), .005); [m.cyl("dark_in", .0055, 0, .001, (0, -np.linalg.norm(d) / 2 + .5 + .06 * k, .0142), "z", 10) for k in range(10)]; m.stack.pop(); m.wear(b * .22 + a * .78, (.05, .16, .04), .8); m.cyl("rubber", .020, 0, .02, a + V(0, 0, 0), sides=14)
    top = V(0, y1 - .02, z - .03); foot = V(0, 0, zt); m.tube("oak", [foot, top], [.019, .016], 10); m.cyl("brassd", .010, -x1 - .035, x1 + .035, (0, y1 - .035, z - .018), "x", 12); m.bx("oak", (-x1 - .03, y1 - .10, z - .014), (x1 + .03, y1 - .01, z + .016), .006); m.cyl("rubber", .020, 0, .02, foot, sides=14)
    w = lambda y: x0 + (x1 - x0) * y / y1; m.bx("oak", (-w(.42) - .03, .40, z - .030), (w(.42) + .03, .46, z - .012), .005); m.tube("string", spline([(0, .43, z - .03), (0, .33, (z + zt * .7) / 2), (0, .43, zt * .72)], 12), .0022, 5)
    m.bx("oak", (-L / 2, y0 - .030, z - .005), (L / 2, y0 - .001, .080), .005); m.bx("oak", (-L / 2, y0 - .012, .064), (L / 2, y0 + .012, .080), .003); [m.cyl("oakend", .009, z - .01, .05, (s * w(y0 - .045), y0 - .045, 0), "z", 10) for s in (-1, 1)]
    return w
def easel_mid():
    p = FP("easel_mid"); legs(p, .74, .22, 2.24, -.80, 1.52, 1.01); p.solid((0, .7, -.05), (1.1, 1.4, .08)); p.solid((0, .25, -.60), (.06, .5, .40)); m = p.m
    [m.cyl("chartroll" if k else "c_cush_ochre", .006, -.04, .035, (.30 + .1 * k, 1.018, .045), "x", 9) for k in (0, 1)]; p.save("A-frame easel with a pegged ledge, for the 1.6 m blackboard")
def easel_small():
    p = FP("easel_small"); m = p.m; z = -.040                       # a painter's studio easel: one toothed mast, a crank, a cross foot
    for s in (-1, 1): m.bx("mah", (s * .30 - .03, .03, -.42), (s * .30 + .03, .085, .30), .010); castor(m, (s * .30, 0, -.37), .018, 30); castor(m, (s * .30, 0, .25), .018, -10)
    m.bx("mah", (-.33, .085, z - .035), (.33, .135, z + .035), .008); m.bx("mah", (-.06, .13, z - .022), (-.022, 1.35, z + .022), .005); m.bx("mah", (.022, .13, z - .022), (.06, 1.35, z + .022), .005); m.bx("mah", (-.021, .30, z - .016), (.021, 2.16, z + .016), .004)
    [m.box("brassd", (.0, .55 + k * .028, z - .0185), (.014, .010, .005), .001, (18, 0, 0)) for k in range(26)]; m.bx("mah", (-.075, 1.28, z - .030), (.075, 1.36, z + .026), .006)
    for s in (-1, 1): m.tube("mah", [(s * .28, .11, z), (s * .05, .62, z)], .013, 8)
    m.tube("mah", [(0, .10, -.38), (0, .95, z - .03)], .014, 8); m.cyl("brassd", .030, -.016, .016, (0, .80, z - .05), "x", 20); m.tube("brassd", [(.016, .80, z - .05), (.085, .80, z - .05), (.085, .72, z - .05)], .0055, 8); m.cyl("mah", .012, .0, .055, (.085, .72, z - .05), "x", 12)
    for y0 in (1.03,): m.bx("mah", (-.52, y0 - .028, z + .005), (.52, y0 - .001, .085), .006); m.bx("mah", (-.52, y0 - .012, .068), (.52, y0 + .012, .085), .003); m.wear((.1, y0, .085), (.3, .03, .03), .9)
    m.bx("mah", (-.05, 2.052, z), (.05, 2.085, .060), .005); m.cyl("brassd", .012, .0, .018, (0, 2.12, z + .016), "z", 14); [m.box(c, (x, .99 + .045, .050), (.05, .009, .009), .002, (0, a, 0)) for c, x, a in (("chartroll", -.30, 8), ("c_cush_rust", -.22, -14))]
    p.solid((0, .07, -.06), (.66, .14, .72)); p.solid((0, 1.1, z), (.14, 2.1, .06)); p.save("Crank-up studio easel in mahogany, for the small blackboards")
ALL = [display_frame, display_frame_maps, display_frame_rejected, display_frame_drying, easel_wide, easel_mid, easel_small]
