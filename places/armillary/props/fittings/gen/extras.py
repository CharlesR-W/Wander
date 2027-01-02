"""Things the other groups' pieces were waiting for: frames, feet, lamps, a lectern; and two altimeters."""
from base import *
def map_frame():
    p = Prop("map_frame", "Freestanding oak frame with a brass rail and sliding hooks, for the 3.2 m maps and the drying line.", "Chart loft and Lens room; hang a wall piece with its back at z = 0.03"); W, H_ = 3.34, 2.36
    for s in (-1, 1):
        x = s*(W/2-.04); p.box("oakv", x, .05, 0, .075, H_-.05, .055, .006); p.box("oak", x, 0, 0, .09, .07, .74, .010); p.box("oak", x, .07, 0, .085, .03, .44, .008); p.box("brass", x, .10, .029, .05, .16, .003, .001); [p.cyl("brass", (x, y, .03), (x, y, .037), .008, seg=6) for y in (.13, .23)]
        for q in (-1, 1): p.cyl("iron", (x, .09, q*.31), (x, .78, q*.03), .009); p.cyl("iron", (x, .07, q*.315), (x, .10, q*.30), .016)
        for q in (-1, 1): p.cyl("iron", (x, 0, q*.33), (x, .012, q*.33), .03)
    p.box("oak", 0, H_-.07, 0, W+.06, .07, .062, .006); p.box("oak", 0, .20, 0, W-.15, .06, .035, .005); p.cyl("brass", (-W/2+.08, H_-.13, .042), (W/2-.08, H_-.13, .042), .011)
    for x in (-1.58, -.53, .53, 1.58): p.box("brass", x, H_-.145, .03, .022, .075, .012, .002)
    for x in (-1.45, -.95, -.35, .35, .95, 1.45): p.ring("brass", .018, .003, (x, H_-.137, .042), (1, 0, 0)); p.tube("steel", [(x, H_-.155, .042), (x, H_-.18, .050), (x, H_-.19, .038), (x, H_-.178, .030)], .0024)
    for a, b in (((-W/2+.1, .25), (W/2-.1, H_-.08)), ((-W/2+.1, H_-.08), (W/2-.1, .25))): p.rod("steel", (*a, -.012), (*b, -.012), r=.003, seg=6)
    p.cyl("brass", (0, (H_+.17)/2, -.018), (0, (H_+.17)/2, -.006), .030); [p.col(s*(W/2-.04), 0, 0, .1, H_, .74) for s in (-1, 1)]; p.col(0, .2, 0, W, H_-.2, .07); return finish(p)
def board_feet():
    p = Prop("board_feet", "A pair of cast feet with oak posts, to stand any wall blackboard on the floor at its own height.", "same position as a props/charting board; set Left.x and Right.x to 0.1 m inside the board's ends")
    for nm, s in (("Left", -1), ("Right", 1)):
        with p.part(nm, (s*.6, 0, 0)):
            with p.at(0, 0, 0, ry=-90): t = np.linspace(0, np.pi, 11); p.prism("green", [(-.28, 0), (-.20, 0)]+[(-.20*math.cos(a), .075*math.sin(a)) for a in t[1:-1]]+[(.20, 0), (.28, 0), (.27, .035), (.06, .15), (.045, .34), (-.045, .34), (-.06, .15), (-.27, .035)], -.019, .019)
            for q in (-1, 1): p.box("green", 0, .15, q*.040, .09, .20, .014, .004); p.cyl("brass", (0, .29, q*.045), (0, .29, q*.085), .006); p.box("brass", 0, .282, q*.085, .05, .016, .008, .002); p.soft("rubber", 0, .0, q*.25, .06, .014, .05, 4)
            p.box("oakv", 0, .14, -.036, .062, 1.96, .044, .004); p.cyl("brass", (0, 2.10, -.036), (0, 2.115, -.036), .018); [p.cyl("brass", (0, y, -.062), (0, y, -.056), .012, seg=6) for y in (1.12, 1.98)]
    p.col(-.6, 0, 0, .06, .34, .56); p.col(.6, 0, 0, .06, .34, .56); return finish(p)
def lectern():
    p = Prop("lectern", "Standing lectern with the big index open on it, and a shelf of finished volumes below.", "Long room or Chart loft, angled to the walker")
    p.box("oak", 0, 0, 0, .56, .06, .46, .008); p.box("oak", 0, .06, 0, .48, .03, .38, .006); p.box("oakv", 0, .09, -.10, .40, .86, .035, .004); [p.box("oakv", s*.205, .09, 0, .03, .86, .26, .004) for s in (-1, 1)]; [p.box("oak", 0, y, .0, .39, .022, .24, .003) for y in (.32, .66)]; p.box("oak", 0, .90, 0, .46, .03, .28, .006)
    for s in (-1, 1):
        with p.at(s*.205, 0, 0, ry=-90): p.prism("oakv", [(-.13, .93), (.13, .93), (.13, .965), (-.13, 1.081)], -.015, .015)
    rg = np.random.default_rng(2)
    for y in (.342, .09): 
        x = -.18
        while x < .15: t = rg.uniform(.026, .05); h = rg.uniform(.18, .22); m = ["navy", "green", "leather", "redtag", "card"][rg.integers(5)]; p.box(m, x+t/2, y, .01, t-.002, h, .17, .003); p.box("brass", x+t/2, y+h*.72, .0955, t*.7, .010, .001, 0); x += t
    with p.at(0, 1.02, .0, rx=24):
        p.box("oak", 0, 0, -.01, .66, .022, .48, .005); p.box("oak", 0, .022, .222, .66, .030, .016, .003); k = 1900; pg = []
        for q in (0, 1):
            im = paper(.27, .38, (226, 218, 198), k); d = ImageDraw.Draw(im); w, h = im.size
            if q == 0:
                text(d, (w/2, h*.07), "INDEX OF RANGES", font("rg", h*.032)); L = [("above the sea ice", "1–9"), ("that answer", "31"), ("that are also elsewhere", "12, 31"), ("climbed", "none"), ("heard before seen", "18, 40"), ("lower than last year", "7, 26"), ("seen by others", "see Letters"), ("which follow the ship", "44–51"), ("with a door", "61")]
                for i, (a, b) in enumerate(L): y = h*(.15+.082*i); text(d, (w*.08, y), a, font("serif", h*.036), INK, "lm"); text(d, (w*.92, y), b, font("serif", h*.036), INK, "rm"); d.line([(w*.08, y+h*.032), (w*.92, y+h*.032)], fill=(190, 180, 160), width=2)
            else: im.paste(lineart(.235, .22, 31, k), (int(.018*k), int(.05*k))); text(d, (w/2, h*.77), "SHEET 31", font("rg", h*.03)); text(d, (w/2, h*.83), "two ranges, one valley", font("ital", h*.034)); scribble(d, w*.10, h*.89, "see also under Echo", h*.045)
            pg.append(im)
        p.box("leather", 0, .022, 0, .57, .010, .40, .003); u = np.linspace(0, 1, 10)
        for s, im in ((-1, pg[0]), (1, pg[1])):
            f = lambda a: .032+.030*(math.sin(min(1, a*2.2)*math.pi/2)*(1-a*.72)); q = [(a, f(a)) for a in u]; q = q if s > 0 else q[::-1]; p.sheet(im, [[(s*(.002+.272*a), b, z) for a, b in q] for z in (-.19, .19)], "art", None)
            for z in (-.19, .19): p.grid("papera", [[(s*(.002+.272*a), b, z) for a, b in q], [(s*(.002+.272*a), .032, z) for a, b in q]], two=True)
            p.grid("papera", [[(s*.274, f(1), z) for z in (-.19, .19)], [(s*.274, .032, z) for z in (-.19, .19)]], two=True)
        p.grid("redtag", [[(.004+w_, .064-.10*max(0, v-.9)*0, -.19+.40*v) for w_ in (0, .012)] for v in np.linspace(0, 1, 5)], two=True)
    p.col(0, 0, 0, .58, 1.12, .48); p.note("Index", "INDEX OF RANGES\n\nabove the sea ice, 1–9\nthat answer, 31\nthat are also elsewhere, 12, 31\nclimbed, none\nheard before seen, 18, 40\nlower than last year, 7, 26\nseen by others, see Letters\nwhich follow the ship, 44–51\nwith a door, 61", 0, 1.08, 0, .6, .25, .45, "Read the index"); return finish(p)
def spot(p, name, pos, rx, en, rng, ang, ry=0, sh=False):
    p.node(name, "SpotLight3D", pos, rx=rx, ry=ry, light_color=Raw("Color(1, 0.85, 0.69, 1)"), light_energy=en, spot_range=rng, spot_angle=ang, spot_angle_attenuation=.7, shadow_enabled=sh)
def picture_lamp():
    p = Prop("picture_lamp", "Picture lamp: brass trough on a swan neck, 0.42 m.", "over a framed sheet; origin at the wall plate, trough 0.2 m out")
    with p.at(0, 0, 0, rx=90): p.lathe("brass", [(0, 0), (.034, 0), (.034, .005), (.014, .014), (0, .016)], 28)
    p.tube("brass", [(0, 0, .012), (0, .02, .06), (0, .075, .13), (0, .085, .19), (0, .06, .215)], .0058); t = np.linspace(-.35, math.pi+.05, 13); R_ = .030
    with p.at(0, .052, .215, rx=28): 
        p.grid("brass", [[(x, R_*math.sin(a), R_*math.cos(a)) for x in (-.21, .21)] for a in t], two="white"); [p.cyl("brass", (s*.21, 0, 0), (s*.214, 0, 0), .0305, seg=24) for s in (-1, 1)]; p.cyl("warm", (-.15, 0, 0), (.15, 0, 0), .010)
    spot(p, "Wash", (0, .06, .24), -66, 1.3, 1.7, 52); return finish(p)
def standard_lamp():
    p = Prop("standard_lamp", "Standard lamp: turned mahogany, parchment shade, a small table ring halfway up with a cup on it.", "beside an armchair or berth; 0.5 m across"); p.lathe("mahogv", [(0, 0), (.15, 0), (.155, .012), (.14, .03), (.07, .045), (.035, .07), (.026, .11), (.034, .14), (.022, .17), (.018, .30), (.023, .50), (.030, .60), (.030, .635), (.022, .65), (.017, .80), (.022, 1.10), (.016, 1.28), (.024, 1.31), (.012, 1.33), (0, 1.33)], 32); p.cyl("brass", (0, 1.33, 0), (0, 1.42, 0), .009); p.cyl("mahog", (0, .635, 0), (0, .653, 0), .165, seg=44); p.ring("brass", .163, .003, (0, .655, 0), w=.010)
    cup(p, .085, .653, .05, .036, .07); book(p, -.06, .653, .0, .12, .17, .02, "navy", 30); p.ball("warm", (0, 1.47, 0), .034); S0, S1, y0, y1 = .225, .125, 1.36, 1.63; th = np.linspace(0, 2*np.pi, 49); im = Image.new("RGB", (900, 300)); xx, yy = np.meshgrid(np.linspace(0, 1, 900), np.linspace(0, 1, 300)); g = np.exp(-((yy-.58)/.36)**2)*.62+.16; g *= 1+.05*np.sin(xx*46)*np.sin(yy*9+xx*20); im = Image.fromarray((np.array([226, 196, 140])*g[..., None]).clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im); [d.line([(900*i/12, 0), (900*i/12, 300)], fill=(96, 72, 44), width=5) for i in range(13)]
    p.sheet(im, [[(r*math.sin(a), y, r*math.cos(a)) for a in th] for r, y in ((S1, y1), (S0, y0))], "lit", "white"); p.ring("leather", S1, .004, (0, y1, 0), w=.012); p.ring("leather", S0, .004, (0, y0, 0), w=.014); [p.rod("brass", (0, 1.60, 0), (S1*math.cos(a), 1.625, S1*math.sin(a)), r=.002, seg=6) for a in (0, 2.09, 4.19)]; p.cyl("brass", (0, 1.50, 0), (0, 1.63, 0), .003); p.tube("brass", [(.02, 1.40, .0), (.04, 1.34, 0), (.04, 1.28, 0)], .0012); p.ball("brass", (.04, 1.275, 0), .006)
    p.omni("Glow", (0, 1.50, 0), 1.0, 3.6); p.col(0, 0, 0, .33, 1.3, .33); return finish(p, 1.0)
def board_lamp():
    p = Prop("board_lamp", "Blackboard lamp: a long green trough on two arms that lights the slate and not the reader.", "on the wall or a board's top rail, 0.35 m above the writing"); W = 1.05
    for s in (-1, 1): 
        with p.at(s*.34, 0, 0, rx=90): p.lathe("brass", [(0, 0), (.030, 0), (.030, .005), (.012, .012), (0, .014)], 24)
        p.tube("brass", [(s*.34, 0, .01), (s*.34, .05, .12), (s*.34, .075, .27), (s*.34, .05, .35)], .0075)
    with p.at(0, .03, .36, rx=32):
        t = np.linspace(-.25, math.pi+.25, 15); R_ = .052; p.grid("green", [[(x, R_*math.sin(a), R_*math.cos(a)) for x in (-W/2, W/2)] for a in t], two="white"); [p.cyl("green", (s*W/2, 0, 0), (s*(W/2+.004), 0, 0), .053, seg=28) for s in (-1, 1)]; p.cyl("warm", (-W/2+.08, .004, 0), (W/2-.08, .004, 0), .013); [p.cyl("brass", (s*(W/2-.08), .004, 0), (s*(W/2-.02), .004, 0), .016) for s in (-1, 1)]
    for s in (-1, 1): spot(p, f"Wash{'LR'[s > 0]}", (s*.28, .02, .37), -62, 4.0, 2.6, 58)
    return finish(p)
def two_altimeters():
    p = Prop("two_altimeters", "Two altimeters on one board: height over the rock, and height over the other range.", "Helm, Lens room or a stair; centre 1.5 m up"); p.box("mahog", 0, -.15, .011, .58, .30, .022, .005); rg = .105
    for x, t, v in ((-.145, "OVER ROCK", 1340), (.145, "OVER THE RANGE", 500)):
        im, a = gauge(t, "metres", 0, 2000, 10, rg, 5, None, None, (-150, 150), 2600); p.dial(im, x, .025, .022, rg, a(v), "brass")
    p.box("brass", 0, -.131, .022, .46, .030, .002, .0005); p.art(brass("BELIEVE THE LEFT ONE · STEER BY THE RIGHT", .45, .028, .0125, border=False, f="rg"), 0, -.116, .0247, .45, .028, "engr"); p.screws([(s*.272, t*.133) for s in (-1, 1) for t in (-1, 1)], .022, .006, "brass"); return finish(p)
if __name__ == "__main__": run([map_frame, board_feet, lectern, picture_lamp, standard_lamp, board_lamp, two_altimeters])
