"""Builds every charting prop. Run: build.py [name ...]   (venv with numpy; the two relief pieces also need scipy and pillow)"""
import zlib
from kit import *
ALL = {}
def prop(f): ALL[f.__name__] = f; return f
T = 15.0   # tilt of the chart table's board, degrees
@prop
def chart_table():
    p = Prop("chart_table"); W, D = 2.44, .98; H0 = .90; zf = .56
    with p.at((0, H0, zf), rx=-(90 - T)):      # board space: x right, y up the board, z off the board
        p.b("oak_boards_x", (-W / 2, 0, -.032), (W / 2, D, 0), .004); p.b("oak_joinery_v", (-W / 2 - .035, -.02, -.05), (-W / 2, D + .01, .006)); p.b("oak_joinery_v", (W / 2, -.02, -.05), (W / 2 + .035, D + .01, .006)); p.b("oak_joinery_h", (-W / 2, D, -.05), (W / 2, D + .012, .006))
        # pencil gutter and lip
        p.b("oak_joinery_h", (-W / 2 - .035, -.075, -.05), (W / 2 + .035, 0, -.022)); p.b("oak_joinery_h", (-W / 2 - .035, -.090, -.05), (W / 2 + .035, -.075, .012), .004)
        cy = .455
        p.sheet("map_01_seen", (-.5, cy, .0006), .90, .64, bow=0, n=1)
        # left: under plate glass, finished. right: bare paper, still being drawn
        x0, x1, y0, y1 = -.5 - .47, -.5 + .47, cy - .34, cy + .34
        p.quad("glass_plate", [(x0, y0, .0075), (x1, y0, .0075), (x1, y1, .0075), (x0, y1, .0075)])
        for a, b in (((x0, y0), (x1, y0 + .002)), ((x0, y1 - .002), (x1, y1)), ((x0, y0), (x0 + .002, y1)), ((x1 - .002, y0), (x1, y1))): p.box("glass_edge", (*a, .0006), (*b, .0078))
        for x in (x0, x1):
            for y in (y0 + .10, y1 - .10): sg = 1 if x == x0 else -1; p.b("brass", (x - sg * .028, y - .016, 0), (x, y + .016, .006), .001); p.b("brass", (x - sg * .010, y - .012, .0062), (x + sg * .014, y + .012, .0095), .001); p.screw((x - sg * .017, y, .006), .006)
        p.sheet("map_02_felt", (.5, cy, .0012), .90, .64, bow=.0008, curl=(0, .012, 0, 0), n=14)
        # spline held by four weights along a contour of the felt range
        sp = [(.10, .262), (.25, .300), (.42, .285), (.58, .222), (.74, .205), (.90, .262)]; p.curve("wood", [(*q, .0045) for q in sp], .0028, 6, 8)
        for i, (x, y) in enumerate(sp[1:5]):
            with p.at((x, y - .078, .0016), rx=90): p.duck((0, 0, 0), 90 + (-6, 4, 12, -5)[i])
        # beam: two bright rails on rollers running up the sides; carriages for eye and pen, one metre apart
        by = .855
        for k in (-1, 1):
            p.b("steel_bright", (k * (W / 2 + .018) - .007, .06, .006), (k * (W / 2 + .018) + .007, .95, .013), .0015); p.b("steel_greygreen", (k * (W / 2 + .018) - .024, by - .060, .014), (k * (W / 2 + .018) + .024, by + .060, .066), .008)
            for q in (-.036, .036): p.cyl("brass", (k * (W / 2 + .046), by + q, .030), (k * (W / 2 + .040), by + q, .030), .014); 
            p.ball("bakelite", (k * (W / 2 + .018), by, .078), .014)
        for q in (-.026, .026): p.cyl("steel_bright", (-W / 2 - .018, by + q, .046), (W / 2 + .018, by + q, .046), .0085, 16)
        for x in np.arange(-1.1, 1.11, .1): p.b("brass", (x - .0008, by - .004, .0445), (x + .0008, by + .004, .0475), 0)
        p.b("brass", (-W / 2, by - .0045, .043), (W / 2, by + .0045, .0455), .0005)
        xl, xr, ty = -.5 + .29, .5 + .29, cy + .178; yy = by - .055
        for x in (xl, xr):
            p.b("brass", (x - .048, by - .046, .034), (x + .048, by + .046, .060), .004); [p.screw((x + a, by + b, .060), .005) for a in (-.036, .036) for b in (-.034, .034)]
            with p.at((x, by, .060), rx=90): p.lathe("bakelite", [(.008, 0), (.008, .006), (.019, .008), (.020, .018), (.015, .022)], 18)
            p.b("brass", (x - .010, ty, .050), (x + .010, by - .03, .057), .0015)
        for x in (xl, xr):
            with p.at((x, by + .046, .066), rx=90): p.lathe("brass", [(.009, -.012), (.009, .008), (.006, .012)], 14)
        p.cyl("steel_bright", (xl, by + .046, .070), (xr, by + .046, .070), .0042, 10); 
        # the eye: reading microscope over blank ice
        with p.at((xl, ty, 0), rx=90): p.lathe("brass", [(.013, .010), (.016, .012), (.016, .030), (.0125, .034), (.0125, .062), (.019, .064), (.019, .104), (.016, .108), (.016, .134), (.013, .137)], 22); p.lathe("bakelite", [(.014, .136), (.021, .141), (.021, .150), (.011, .153)], 22, cap_top=False); p.disc("lens", (0, .151, 0), .011, (0, 1, 0), 18); p.cyl("brass", (.016, .084, 0), (.034, .084, 0), .004); p.cyl("bakelite", (.030, .084, 0), (.040, .084, 0), .010, 16)
        # the hand: pen on a summit nobody has seen
        with p.at((xr, ty, 0), rx=90): p.tube("steel_bright", [(0, .0006, 0), (0, .016, 0)], [.0005, .0032], 10); p.lathe("brass", [(.0035, .016), (.007, .022), (.007, .040), (.012, .043), (.012, .058), (.007, .062), (.007, .080)], 16); p.lathe("ink_violet", [(.009, .080), (.0105, .083), (.0105, .110), (.008, .113)], 16); p.lathe("glass_bottle", [(.0118, .080), (.0118, .114)], 16); p.lathe("brass", [(.0125, .113), (.0125, .118), (.005, .121), (.005, .128)], 16); p.cyl("brass", (.007, .070, 0), (.045, .074, 0), .0022); p.ball("brass", (.047, .0745, 0), .007)
        for k, x in (("SEEN", -.5), ("FELT", .5)):
            with p.at((x, -.090, -.018), rx=90): p.lab(k, (-.066, -.0185, .002), (.132, 0, 0), (0, .037, 0)); p.b("brass", (-.069, -.0205, 0), (.069, .0205, .0014), .0006)
        for x, m, t in ((-.9, "red", 2), (-.66, "navy", -1), (-.13, "red", 3), (.10, "yellow", -2), (.95, "navy", 1)):
            with p.at((x, -.038, -.022), rx=90): p.pencil((0, 0, 0), t, m)
        with p.at((.36, -.038, -.022), rx=90): p.b("rubber", (-.025, 0, -.012), (.025, .013, .012), .003)
        # dividers stepping across the bare sheet from the Saddle
        a, b, c = (.93, .44, .0015), (.845, .375, .0015), (.935, .36, .017)
        for e in (a, b): d = np.array(e) - c; p.tube("steel_bright", [tuple(np.array(c) + d * .45), e], [.003, .0006], 8); p.tube("brass", [c, tuple(np.array(c) + d * .5)], [.0048, .0034], 8)
        p.ball("brass", c, .0085)
    with p.at((0, 0, 0)):
        # back shelf, level
        ys = H0 + D * math.sin(math.radians(T)) + .105; zb = zf - D * math.cos(math.radians(T)) - .028
        p.b("oak_boards_x", (-W / 2 - .035, ys - .028, zb - .25), (W / 2 + .035, ys, zb + .014), .005); p.b("oak_joinery_h", (-W / 2 - .02, ys - .15, zb - .012), (W / 2 + .02, ys - .028, zb + .004)); p.b("oak_joinery_h", (-W / 2 - .035, ys, zb - .25), (W / 2 + .035, ys + .05, zb - .236))
        for x in (-.88, .88):
            p.b("steel_greygreen", (x - .05, 0, -.64), (x + .05, .055, .46), .016); [p.lathe("steel_rib", [(.030, 0), (.030, .012)], 16, (x, 0, z)) for z in (.40, -.58)]
            p.lathe("steel_greygreen", [(.085, .05), (.082, .075), (.052, .105), (.045, .40), (.041, .74), (.056, .78), (.056, .84)], 24, (x, 0, 0)); p.b("steel_greygreen", (x - .038, .80, -.10), (x + .038, .965, .10), .012)
            p.tube("steel_greygreen", [(x, .05, -.56), (x, ys - .03, zb - .12)], [.032, .024], 16); [p.lathe("steel_greygreen", [(.040, 0), (.040, .02)], 16, (x, y, zb - .12 - (.56 + zb - .12) * (1 - y / ys) - .0)) for y in (ys - .05,)]
            sx = x + (.060 if x > 0 else -.072)
            with p.at((sx, .90, 0), ry=90): p.arc("brass", .135, .165, 200, 340, 0, .008); [p.b("dark", (.142 * math.cos(math.radians(a)) - .001, .142 * math.sin(math.radians(a)) - .003, .0078), (.142 * math.cos(math.radians(a)) + .001, .142 * math.sin(math.radians(a)) + .003, .0086), 0) for a in range(205, 340, 9)]; [p.b("brass", (q - .006, -.15, .0), (q + .006, .03, .006), .001) for q in (-.095, .095)]
        p.cyl("oak_joinery_h", (-.88, .30, 0), (.88, .30, 0), .024, 16); p.b("oak_boards_x", (-.84, .150, .20), (.84, .175, .36), .006); [p.b("steel_greygreen", (x - .025, .055, .24), (x + .025, .150, .32), .006) for x in (-.80, .80)]
        # handwheel for the tilt
        with p.at((.99, .80, 0), ry=90):
            p.tube("steel_rib", [(.11 * math.cos(a), .11 * math.sin(a), .03) for a in np.linspace(0, 2 * math.pi, 33)], .010, 10, caps=False); [p.cyl("steel_rib", (0, 0, .018), (.108 * math.cos(a), .108 * math.sin(a), .03), .007, 8) for a in np.radians((90, 210, 330))]; p.cyl("brass", (0, 0, -.06), (0, 0, .032), .017); p.cyl("oak_joinery_h", (.075, .075, .035), (.075, .075, .085), .011)
        # on the shelf
        for x, k, ink, lv in ((-.98, "b2", "ink_black", .7), (.86, "b1", "ink_violet", .35), (.945, "b7", "ink_pink", .72), (1.03, "b6", "ink_clear", .6)): p.bottle((x, ys, zb - .09 - .02 * abs(math.sin(x * 20))), k, ink, turn=-x * 14, level=lv)
        p.mug((-.36, ys, zb - .11), 40); p.lathe("steel_greygreen", [(.034, 0), (.034, .10), (.036, .102), (.032, .102), (.031, .02)], 20, (.62, ys, zb - .10), cap_top=False, cap_bottom=True)
        for i, m in enumerate(("red", "navy", "yellow", "steel_bright", "navy", "wood")): a = i * 1.05; p.tube(m, [(.62 + .012 * math.cos(a), ys + .01, zb - .10 + .012 * math.sin(a)), (.62 + .034 * math.cos(a), ys + .17 + .01 * (i % 3), zb - .10 + .034 * math.sin(a))], .0036, 6)
        p.roll((-.86, ys + .030, zb - .17), (-.48, ys + .030, zb - .15), .030); p.roll((.06, ys + .024, zb - .18), (.52, ys + .024, zb - .18), .024, "paper")
        with p.at((.30, ys - .069, zb + .008), rz=-2): p.sheet("labels", (0, 0, 0), .117, .080, reg=(LAB["n5"], (LAB["w"], LAB["h"])), curl=(.01, .016, 0, 0), n=6); p.pin(0, .031, .001, "red")
        # lamp on an arm, clamped to the shelf between the sheets
        zz = zb - .05; p.b("brass", (-.022, ys - .05, zz - .03), (.022, ys + .018, zz + .03), .004); p.cyl("brass", (0, ys, zz), (0, ys + .34, zz), .009); p.ball("brass", (0, ys + .34, zz), .017); el = (0, ys + .47, zz - .13); hd = (0, ys + .40, zz + .40); p.cyl("brass", (0, ys + .34, zz), el, .0065); p.ball("brass", el, .013); p.cyl("brass", el, hd, .0065); p.ball("brass", hd, .014)
        LT = (hd[0], hd[1] - .085, hd[2])
        with p.at((hd[0], hd[1] - .012, hd[2]), rx=8):
            p.lathe("enamel_green", [(.118, -.125), (.113, -.095), (.085, -.055), (.045, -.030), (.026, -.022), (.022, .004)], 36); p.lathe("lamp:shade_inner", [(.116, -.1245), (.111, -.095), (.083, -.057), (.043, -.033), (.01, -.030)], 36, cap_top=False); g = p.surf["lamp:shade_inner"]; g[3][:] = [(a, c, b) for a, b, c in g[3]]; g[1][:] = [tuple(-v for v in n) for n in g[1]]
        p.lights.append((LT, (8, 0, 0), .62, 4.0, 68))
        p.curve("dark", [(0, ys + .01, zz - .03), (.05, ys - .15, zb - .07), (.5, .7, zb - .09), (.82, .3, -.56), (.86, .02, -.68)], .003)
    p.solid((-W / 2 - .05, 0, -.68), (W / 2 + .05, 1.16, .64)); p.save()
@prop
def rejected_maps_wall():
    p = Prop("rejected_maps_wall"); y0 = .72; W, H = 3.0, 1.55; p.frame(W, H, .045, .035, y=y0); p.box("cork", (-W / 2, y0, 0), (W / 2, y0 + H, .016)); z = .0175
    S = [("rej_3_sign", -1.13, .42, .64, .455, -4.0), ("map_05_crossings", -.66, 1.20, .74, .526, -1.5), ("rej_2_shallow", -1.13, 1.20, .62, .441, 3.0), ("rej_4_stripes", -.66, .58, .66, .469, 2.5), ("rej_5_shift", 1.10, 1.22, .64, .455, -2.5), ("rej_7_mean", .62, 1.20, .62, .441, 4.0), ("rej_6_unfinished", 1.12, .46, .64, .455, 3.0), ("map_03_difference", .64, .40, .66, .469, -5.0)]
    for i, (t, x, y, w, h, a) in enumerate(S):
        y = min(max(y, h / 2 + .045), H - h / 2 - .045); zz = z + .0035 * (i % 4); p.sheet(t, (x, y0 + y, zz), w, h, a, curl=[(0, .035, .006, 0), (.03, 0, 0, .008), (.012, .028, 0, 0)][i % 3], bow=.003)
        for k in (-1, 1): r = math.radians(a); u, v = k * (w / 2 - .02), h / 2 - .018; p.pin(x + u * math.cos(r) - v * math.sin(r), y0 + y + u * math.sin(r) + v * math.cos(r), zz + .003, "brass" if (i + k) % 3 else "red")
    # the big one in the middle, struck through
    x, y = .0, .80; p.sheet("rej_1_deep", (x, y0 + y, z + .018), .96, .683, .8, curl=(.05, .02, 0, 0), bow=.004, n=18)
    for a in (-.465, .465): p.pin(x + a, y0 + y + .325, z + .021, "brass", .007)
    for k, (cx, cy, a) in dict(n1=(.03, 1.36, 1.5), n2=(.10, .30, -3), n3=(-.90, .84, 4), n4=(.90, .84, -4), n6=(1.36, .83, 6), n7=(-1.38, .80, -2)).items(): card(p, k, cx, y0 + cy, z + .026, .175, .119, a)
    card(p, "calc", -.22, y0 + .25, z + .028, .165, .236, 5)
    # red string: from the same summit on sheet after sheet, to the one place they agree
    hub = (.20, y0 + .97, z + .030); P = [(-1.02, y0 + 1.30, z + .024), (-1.0, y0 + .52, z + .024), (-.50, y0 + 1.36, z + .024), (1.24, y0 + 1.32, z + .024), (1.25, y0 + .56, z + .024), (.74, y0 + .47, z + .024)]
    p.pin(*hub, "red", .009)
    for i, q in enumerate(P): p.pin(*q, "red", .007); p.sag("string_red", (hub[0], hub[1], hub[2] + .004), (q[0], q[1], q[2] + .004), .012 + .006 * (i % 3), .0027)
    p.curve("string_red", [(hub[0], hub[1], hub[2] + .004), (hub[0] + .02, hub[1] - .2, hub[2] + .012), (hub[0] - .015, hub[1] - .46, hub[2] + .014), (hub[0] + .02, hub[1] - .66, hub[2] + .010)], .0027, 5)
    # lip with spare pins and a red pencil
    p.b("oak_joinery_h", (-.45, y0 - .065, 0), (.45, y0 - .045, .085)); p.b("oak_joinery_h", (-.45, y0 - .045, .077), (.45, y0 - .033, .085))
    p.pencil((-.1, y0 - .045, .05), 4); p.pencil((.02, y0 - .045, .045), -3, "navy", .11); p.lathe("brass", [(.028, 0), (.030, .004), (.030, .016), (.027, .016), (.026, .004)], 20, (.28, y0 - .045, .042), cap_top=False, cap_bottom=True); [p.ball("red" if i % 2 else "brass", (.28 + .015 * math.cos(i * 2.4), y0 - .037, .042 + .015 * math.sin(i * 2.4)), .005, 8) for i in range(7)]; p.lathe("string_red", [(.012, 0), (.022, .006), (.024, .016), (.022, .026), (.012, .032)], 16, (-.30, y0 - .045, .044))
    p.save()
def card(p, k, x, y, z, w, h, a, pin="brass"):
    p.sheet("labels", (x, y, z), w, h, a, reg=(LAB[k], (LAB["w"], LAB["h"])), curl=(.014, .008, 0, 0), n=6); r = math.radians(a); v = h / 2 - .010; p.pin(x - v * math.sin(r), y + v * math.cos(r), z + .001, pin)
def chest(name, op=None):
    p = Prop(name); W, D, H = 1.16, .80, .96; z0, z1 = -D / 2, D / 2; n = 8; dh = .096; b0 = .11
    p.b("oak_joinery_h", (-W / 2 - .02, H - .03, z0 - .01), (W / 2 + .02, H, z1 + .02), .005); p.b("oak_joinery_v", (-W / 2, 0, z0), (-W / 2 + .028, H - .03, z1)); p.b("oak_joinery_v", (W / 2 - .028, 0, z0), (W / 2, H - .03, z1)); p.b("oak_joinery_h", (-W / 2 + .028, 0, z0 + .02), (W / 2 - .028, b0 - .01, z1 - .03)); p.box("oak_boards_x", (-W / 2 + .028, b0, z0), (W / 2 - .028, H - .03, z0 + .012))
    for i in range(n):
        k = n - 1 - i; y = b0 + k * (dh + .004); o = op.get(i, 0) if op else 0; x = W / 2 - .032; zf = z1 + o - .004
        p.b("oak_joinery_h", (-x, y, zf - .020), (x, y + dh, zf), .0025); p.holder(f"d{i+1}", (0, y + dh * .66, zf), .10); [p.pull((a, y + dh * .46, zf)) for a in (-.33, .33)]
        if o > .05:
            p.box("oak_boards_x", (-x + .01, y + .004, z0 + .03 + o), (x - .01, y + .012, zf - .02)); [p.b("oak_joinery_h", (a, y + .004, z0 + .03 + o), (a + .012, y + dh - .018, zf - .02)) for a in (-x + .01, x - .022)]
            yy = y + .014
            for j, (t, a, dx) in enumerate((("map_10_index", 1, .01), ("map_07_wall", -1.5, -.02), ("map_08_valley" if i > 1 else "map_03_difference", .6, .0))): p.lay(t, (dx, yy + j * .004, zf - .02 - .335), .90, .64, a, curl=(.012 * j, .006 * j, 0, 0), bow=.002)
        elif op and i == 5: p.lay("paper_dummy", (0, 0, 0), .1, .1) if False else None
    p.solid((-W / 2 - .02, 0, z0), (W / 2 + .02, H, z1 + .02))
    return p, H
@prop
def map_chest(): chest("map_chest")[0].save()
@prop
def map_chest_open():
    p, H = chest("map_chest_open", {2: .40, 6: .02}); p.solid((-.55, .5, .40), (.55, .80, .80))
    p.lay("map_04_force", (-.06, H + .001, .0), .90, .64, 4, curl=(.03, 0, 0, .02)); p.duck((-.36, H + .004, .20), 30); p.duck((.24, H + .004, -.22), -60); p.roll((.38, H + .034, -.30), (.50, H + .034, .26), .034, band="string"); p.b("leather", (-.52, H, -.34), (-.36, H + .022, -.12), .004)
    with p.at((.28, H + .004, .18), ry=-28): p.b("brass", (-.15, 0, -.016), (.15, .0022, .016), .0008); [p.b("dark", (x - .0005, .0022, .006 if i % 5 else .0), (x + .0005, .0027, .0155), 0) for i, x in enumerate(np.arange(-.14, .141, .01))]
    p.save()
@prop
def chart_rack():
    p = Prop("chart_rack", 4); W, D = .74, .44; n = (4, 2)
    for y, h in ((.0, .05), (.34, .035), (.66, .035)):
        for z in (-D / 2, D / 2 - .022): p.b("oak_joinery_h", (-W / 2, y, z), (W / 2, y + h, z + .022))
        for x in (-W / 2, W / 2 - .022): p.b("oak_joinery_h", (x, y, -D / 2 + .022), (x + .022, y + h, D / 2 - .022))
        if y: [p.b("oak_joinery_h", (-W / 2 + W * i / 4 - .006, y, -D / 2 + .022), (-W / 2 + W * i / 4 + .006, y + h, D / 2 - .022)) for i in (1, 2, 3)]; p.b("oak_joinery_h", (-W / 2 + .022, y, -.006), (W / 2 - .022, y + h, .006))
    for x in (-W / 2 - .014, W / 2 - .024):
        for z in (-D / 2 - .008, D / 2 - .030): p.b("oak_joinery_v", (x, 0, z), (x + .038, .76, z + .038), .005); p.ball("brass", (x + .019, .772, z + .019), .016)
    p.box("oak_boards_x", (-W / 2, .03, -D / 2), (W / 2, .045, D / 2)); tags = {1: "t1", 2: "t3", 3: "t4", 0: "t2"}
    for i in range(4):
        for j in range(2):
            m = p.r.choice((1, 2, 2, 3)) if (i, j) != (2, 1) else 1
            for q in range(m):
                r = p.r.uniform(.020, .034); x = -W / 2 + W * (i + .5) / 4 + p.r.uniform(-.035, .035); z = -D / 4 + j * D / 2 + p.r.uniform(-.05, .05); L = p.r.choice((.70, .92, .98, 1.05)); t = (x + p.r.uniform(-.03, .03), .046 + L, z + p.r.uniform(-.035, .03)); p.roll((x, .05, z), t, r, p.r.choice(("paper_chart", "paper_chart", "paper")), p.r.choice((None, "string", "string_red")))
                if j == 1 and q == m - 1: 
                    k = tags[i]; w = .085; a = (t[0], t[1] - .10, t[2] + r + .002); p.tube("string", [(t[0], t[1] - .03, t[2] + r), (a[0] - w / 2 + .005, a[1] + .004, a[2] + .004)], .0009, 5)
                    with p.at((a[0], a[1], a[2] + .003), rz=-68 + 9 * i): p.lab(k, (-w / 2, -w * .21, 0), (w, 0, 0), (0, w * .423, 0))
    p.solid((-W / 2, 0, -D / 2), (W / 2, .95, D / 2)); p.save()
@prop
def hanging_maps():
    """three finished sheets drying from a brass rail"""
    p = Prop("hanging_maps"); y = 1.98; p.b("oak_joinery_h", (-1.55, y - .03, 0), (1.55, y + .05, .022)); p.cyl("brass", (-1.52, y, .075), (1.52, y, .075), .008)
    for x in (-1.48, 0, 1.48): p.cyl("brass", (x, y, .02), (x, y, .075), .006); p.ball("brass", (x, y, .075), .013); p.screw((x, y + .025, .022), .005)
    for i, t in enumerate(("map_04_force", "map_09_horizon", "map_07_wall")):
        x = -1.01 + 1.01 * i; c = y - .36 - .002; p.sheet(t, (x, c, .068), .90, .64, (0, .4, -.3)[i], bow=.010, curl=(.03, .012, 0, 0) if i else (.01, .035, 0, 0), n=18)
        for k in (-.34, 0, .34): p.b("oak_joinery_v", (x + k - .007, y - .068, .060), (x + k + .007, y + .014, .0715), .002); p.b("oak_joinery_v", (x + k - .007, y - .068, .0785), (x + k + .007, y + .014, .090), .002); p.cyl("steel_bright", (x + k - .009, y - .016, .075), (x + k + .009, y - .016, .075), .0055)
    p.save()
def framed(name, t, w=.90, h=.64, y=1.50, sub="sheets/"):
    p = Prop(name); y0 = y - h / 2; p.frame(w, h, .028, .026, y=y0); p.box("dark", (-w / 2, y0, 0), (w / 2, y0 + h, .006)); p.sheet(t, (0, y, .010), w, h, bow=0, n=1); p.quad("glass_plate", [(-w / 2, y0, .018), (w / 2, y0, .018), (w / 2, y0 + h, .018), (-w / 2, y0 + h, .018)]); p.save(sub)
@prop
def sheets():
    for f in sorted(os.listdir(CH + "/tex")):
        if f.startswith("map_") and f.endswith(".jpg"):
            n = f[:-4]; framed("framed_" + n[4:], n); p = Prop("pinned_" + n[4:], int(n[4:6])); a = p.r.uniform(-1, 1); p.sheet(n, (0, 1.5, .003), .90, .64, a, curl=(p.r.uniform(0, .04), p.r.uniform(0, .04), 0, .006), bow=.004); [p.pin(k * .43, 1.5 + .30 + k * .43 * math.sin(math.radians(a)), .006) for k in (-1, 1)]; p.save("sheets/")
def ledge(p, w, y, z=0, seed=1, ring=False, d=.085):
    r = random.Random(seed); p.b("oak_joinery_h", (-w / 2, y - .022, z), (w / 2, y, z + d)); p.b("oak_joinery_h", (-w / 2, y, z + d - .010), (w / 2, y + .010, z + d))
    for i in range(3 + int(w * 2)): p.chalk((r.uniform(-w / 2 + .08, w / 2 - .25), y, z + r.uniform(.03, .065)), r.uniform(-50, 50), r.choice("wwwyr"), r.uniform(.018, .07))
    p.eraser((w / 2 - .14, y, z + .040), r.uniform(-8, 8))
    if ring:
        x = -w / 2 + .16; s = .088; p.img("ring", (x - s / 2, y + .0012, z + .083), (s, 0, 0), (0, 0, -.078), (0, 14, 256, 228), (256, 256))
def wallboard(name, t, w, h, yc, seed=1, ring=False, fr=.05):
    p = Prop(name); y0 = yc - h / 2; p.frame(w, h, fr, .034, y=y0); p.b("slate", (-w / 2, y0, .0), (w / 2, y0 + h, .018), 0); p.sheet(t, (0, yc, .0188), w, h, bow=0, n=1); ledge(p, w + .06, y0 - fr - .001, 0, seed, ring)
    for k in (-1, 1):
        for q in (0, 1): p.screw((k * (w / 2 + fr / 2), y0 - fr / 2 + q * (h + fr), .034), .007)
    return p
@prop
def boards_wall():
    for a in (("board_two_ranges", "board_two_ranges", 2.8, 1.15, 1.62, 3, True), ("board_skin", "board_skin", 1.5, 1.0, 1.58, 5), ("board_wiped", "board_wiped", 1.2, .9, 1.55, 8)): wallboard(*a).save()
    p = wallboard("board_house", "board_house", .9, .6, 1.55, 9, fr=.035); p.tube("string", [(-.10, 1.27, .055), (-.10, 1.02, .055)], .0024, 6); p.tube("chalk_w", [(-.10, 1.025, .055), (-.10, .965, .055)], .006, 9); p.save()
@prop
def board_lift():
    """floor to ceiling; the ledge is at the floor, the top third needs the steps"""
    p = Prop("board_lift"); w, h = 1.9, 2.6; y0 = .12; p.frame(w, h, .055, .036, y=y0); p.b("slate", (-w / 2, y0, 0), (w / 2, y0 + h, .018), 0); p.sheet("board_lift", (0, y0 + h / 2, .0188), w, h, bow=0, n=1); ledge(p, w + .08, y0 - .056, 0, 11); [p.screw((k * (w / 2 + .027), y0 + q * h, .036), .008) for k in (-1, 1) for q in (.02, .33, .66, .98)]; p.save()
@prop
def library_steps():
    p = Prop("library_steps"); 
    for x in (-.23, .205):
        p.plate("oak_joinery_v", [(-.02, 0), (.48, 0), (.48, .0)], 0, .01) if False else None
        with p.at((x, 0, 0), ry=90): p.plate("oak_joinery_v", [(-.24, 0), (.24, 0), (.24, .44), (.02, .44)], 0, .025)
    for y, z in ((.20, .11), (.42, -.13)): p.b("oak_joinery_h", (-.25, y, z - .12), (.25, y + .025, z + .13), .006); p.b("lino", (-.20, y + .024, z - .09), (.20, y + .0275, z + .11), .001)
    p.cyl("oak_joinery_v", (.215, .43, -.20), (.215, 1.02, -.20), .016); p.ball("oak_joinery_v", (.215, 1.03, -.20), .026)
    p.chalk((-.10, .448, -.10), 30, "y", .03); p.solid((-.25, 0, -.25), (.25, .44, .24)); p.save()
@prop
def board_rolling():
    """turns over on a pivot: crossing a summit on the face, the depth formula on the back"""
    p = Prop("board_rolling"); w, h, yc = 1.8, 1.1, 1.42
    with p.at((0, yc, 0), rx=-7):
        p.frame(w, h, .048, .044, z=-.022, y=-h / 2); p.box("slate", (-w / 2, -h / 2, -.010), (w / 2, h / 2, .010)); p.sheet("board_induced", (0, 0, .0106), w, h, bow=0, n=1)
        with p.at((0, 0, 0), ry=180): p.sheet("board_focus", (0, 0, .0106), w, h, bow=0, n=1)
        ledge(p, w - .1, -h / 2 - .049, .022, 21, True, .075)
    X = w / 2 + .085
    for k in (-1, 1):
        x = k * X; p.b("oak_joinery_v", (x - .024, .10, -.032), (x + .024, yc + .09, .032), .006); p.b("oak_joinery_h", (x - .028, .075, -.34), (x + .028, .145, .34), .010); [p.tube("oak_joinery_v", [(x, .14, q * .28), (x, .46, q * .025)], .014, 8) for q in (-1, 1)]; p.cyl("brass", (x - k * .05, yc, 0), (x + k * .034, yc, 0), .012); p.cyl("bakelite", (x + k * .026, yc, 0), (x + k * .052, yc, 0), .030, 8)
        for q in (-.30, .30): p.cyl("steel_rib", (x, .03, q), (x, .078, q), .009); [p.b("steel_rib", (x + a - .002, .022, q - .012), (x + a + .002, .066, q + .030), .001) for a in (-.015, .015)]; p.cyl("bakelite", (x - .011, .030, q + .018), (x + .011, .030, q + .018), .030, 20)
    p.b("oak_joinery_h", (-X, .20, -.018), (X, .275, .018), .006); p.solid((-X - .05, 0, -.20), (X + .05, 2.05, .20)); p.save()
@prop
def board_sash():
    """two boards that counterweigh one another, like a window"""
    p = Prop("board_sash"); w, h = 2.2, .9; HT = 2.80
    for k in (-1, 1): x = k * (w / 2 + .095); p.b("oak_joinery_v", (x - .045, .0, 0), (x + .045, HT, .035)); p.b("oak_joinery_v", (x - .045 if k > 0 else x + .012, .5, .035), (x - .012 if k > 0 else x + .045, HT - .02, .135)) if False else None; p.b("oak_joinery_v", (x + k * .020, 0, .035), (x + k * .045, HT, .150)); [p.b("steel_bright", (x - .03, .55, z), (x + .01, HT - .1, z + .006), .001) for z in (.060, .112)]; 
    p.b("oak_joinery_h", (-w / 2 - .14, HT, 0), (w / 2 + .14, HT + .06, .155), .005)
    for t, yc, z, sd in (("board_servo", 2.22, .045, 31), ("board_delay", 1.18, .098, 32)):
        y0 = yc - h / 2
        with p.at((0, 0, z)): p.frame(w, h, .045, .032, y=y0); p.box("slate", (-w / 2, y0, .004), (w / 2, y0 + h, .016)); p.sheet(t, (0, yc, .0165), w, h, bow=0, n=1); [p.b("brass", (k * .9 - .05, y0 - .034, .032), (k * .9 + .05, y0 - .012, .046), .005) for k in (-1, 1)]
        for k in (-1, 1): x = k * (w / 2 + .03); p.cyl("string", (x, y0 + h + .045, z + .014), (x, HT - .045, z + .014), .0035, 6)
    for k in (-1, 1):
        x = k * (w / 2 + .03)
        for z in (.059, .112): p.cyl("brass", (x - .008, HT - .045, z + .03), (x + .008, HT - .045, z + .03), .032, 22); p.cyl("steel_rib", (x - .013, HT - .045, z + .03), (x + .013, HT - .045, z + .03), .008)
    ledge(p, w + .10, .62, .0, 33, True, .11); p.save()
@prop
def slate_hand():
    """small slate for carrying about: lies flat, origin under its middle"""
    p = Prop("slate_hand")
    with p.at((0, .012, 0), rx=-90): p.frame(.30, .21, .022, .016, z=-.010, y=-.105); p.box("slate", (-.15, -.105, -.007), (.15, .105, .002)); p.sheet("slate_hand", (0, 0, .0026), .30, .21, bow=0, n=1)
    p.chalk((.06, .020, .125), 12); p.curve("string", [(-.165, .018, -.118), (-.20, .004, -.10), (-.215, .003, -.02), (-.19, .003, .06), (-.205, .003, .12)], .0014, 5); p.b("rubber", (-.225, 0, .11), (-.185, .018, .14), .004); p.save()
