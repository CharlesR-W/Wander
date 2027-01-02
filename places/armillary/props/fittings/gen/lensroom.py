"""Floor glass (stand-alone and the insert under the survey camera), its rail, and the eyepiece on the floor above."""
from base import *
def rail(p, R, gap, h=.56, n=9, mat="brass"):
    """low guard rail, open by `gap` degrees at the front (+z)"""
    a0, a1 = gap/2, 360-gap/2; A_ = np.radians(np.linspace(a0, a1, n)); at = lambda a, y: (R*math.sin(a), y, R*math.cos(a)); th = np.radians(np.linspace(a0, a1, 73))
    for a in A_:
        x, _, z = at(a, 0)
        with p.at(x, 0, z): p.lathe("iron", [(0, 0), (.036, 0), (.036, .006), (.016, .016), (.012, .03), (.012, h*.5), (.017, h*.5+.012), (.012, h*.5+.024), (.011, h-.03), (.016, h-.018), (0, h)], 16)
    p.tube(mat, [at(t, h) for t in th], .017, 12, smooth=False); p.tube("iron", [at(t, h*.5+.012) for t in th], .006, 8, smooth=False)
    for a in (A_[0], A_[-1]): p.ball(mat, at(a, h), .026)
    return at, A_
def well(p, y, mat, R):
    with p.part("Well", (0, y, 0)):
        t = np.linspace(0, 2*np.pi, 73); p.grid(mat, [np.stack([0*t, 0*t, 0*t], 1), np.stack([R*.5*np.cos(t), 0*t, -R*.5*np.sin(t)], 1), np.stack([R*np.cos(t), 0*t, -R*np.sin(t)], 1)][::-1], N=np.tile([0, 1., 0], (3, 73, 1)))
    with p.part("Pane", (0, y, 0), visible=False): p.cyl("thick", (0, -.05, 0), (0, 0, 0), R, seg=72)
def rim(p, R, w, y, nb=24):
    """flat brass rim with its screws, degree-engraved"""
    p.lathe("brass", [(R-.012, y-.02), (R-.012, y+.004), (R-.006, y+.010), (R+w-.006, y+.010), (R+w, y+.004), (R+w, y-.03)], 72); bolts(p, "steel", R+w*.72, nb, y+.009, .0075, .004, 7.5)
def floor_glass():
    p = Prop("floor_glass", "Floor glass, 1.6 m: a round port to look down through, with a rail, two engraved timing bars and a drift sight over the middle.", "Lens room, floor 1, where no camera stands; the insert goes under the camera"); R = .80; Y = .085
    p.lathe("green", [(.86, 0), (1.03, 0), (1.03, .012), (1.0, .018), (.965, Y-.02), (.955, Y-.004), (.94, Y)], 72); p.lathe("rubber", [(1.028, 0), (1.045, 0), (1.045, .01), (1.028, .014)], 72); rim(p, R, .15, Y); well(p, Y+.001, "well", R)
    for z, n in ((-.32, "A"), (.32, "B")):       # the bars lie across the flight, 640 mm apart
        L = math.sqrt(R*R-z*z)-.02; p.box("ivory", 0, Y+.001, z, 2*L, .0012, .0032, 0)
        for i in range(-6, 7): p.box("ivory", i*.1, Y+.001, z+.012, .0018, .0012, .022 if i % 2 else .036, 0)
        for s in (-1, 1):
            im = brass(n, .05, .05, border=False); flat(p, im, s*(math.sqrt(.87**2-z*z)), Y+.0104, z, .05, .05, mat="engr")
    p.box("ivory", 0, Y+.001, 0, .0018, .0012, 1.56, 0); p.ring("ivory", .05, .002, (0, Y+.0016, 0), w=.0012); p.ring("ivory", .2, .0018, (0, Y+.0016, 0), w=.0012)
    im = brass("AHEAD", .13, .036, border=False); flat(p, im, 0, Y+.0104, -.872, .13, .036, mat="engr"); im = brass("GLASS 92 mm · NO HEELS · NO TRIPODS", .42, .026, border=False, f="rgn"); flat(p, im, 0, Y+.0104, .874, .42, .026, mat="engr")
    at, A_ = rail(p, .985, 64, .62)
    # drift sight: a peep ring one metre above the glass, on a swan-neck from the back of the rail
    p.tube("brass", [(0, .58, -.985), (0, .78, -.97), (0, .98, -.80), (0, 1.075, -.45), (0, 1.085, -.05)], .0125, 12); p.cyl("iron", (0, .56, -.985), (0, .66, -.985), .024); p.cyl("brass", (0, 1.07, -.45), (0, 1.11, -.45), .018)
    p.ring("brass", .034, .006, (0, 1.085, 0), w=.016); p.ring("rubber", .034, .0065, (0, 1.095, 0)); p.box("brass", 0, 1.081, 0, .056, .0012, .0012, 0); p.box("brass", 0, 1.081, 0, .0012, .0012, .056, 0)
    # table card on the right of the gap, stopwatch on a hook beside it
    a = A_[0]; x, _, z = at(a+.22, 0)
    with p.at(x, .62, z, ry=math.degrees(a+.22)):
        with p.at(0, .014, 0, rx=-38):
            p.box("mahog", 0, 0, 0, .25, .19, .012, .003); im = card("bar A to bar B\tover the ground\n3.2 s\t100 m/s\n3.6 s\t89 m/s\n4.0 s\t80 m/s\n4.6 s\t70 m/s\n5.3 s\t60 m/s\nAdd a tenth for a tired eye.", .228, .168, .0115, "CREVASSE TIMING · EYE AT THE RING · 500 m", "rgn"); p.art(im, 0, .095, .0066, .228, .168); p.screws([(-.117, .008), (.117, .008), (-.117, .182), (.117, .182)], .006, .003, "brass")
    x, _, z = at(a+.47, 0)
    with p.at(x, .62, z, ry=math.degrees(a+.47)):
        p.tube("steel", [(0, .015, .012), (0, .0, .024), (0, -.03, .026)], .0028); p.ring("steel", .009, .0018, (0, -.038, .026), (0, 0, 1)); p.cyl("nickel", (0, -.056, .026), (0, -.046, .026), .005)
        with p.at(0, -.088, .026): p.cyl("nickel", (0, 0, -.008), (0, 0, .004), .031); im, g = gauge("", "seconds", 0, 60, 12, .027, 5, sweep=(0, 360), k=6000); p.dial(im, 0, 0, .004, .0265, 24, "nickel")
    # kneeling pad left where the kneeling is done, chalk, a tally on the rim
    p.soft("leather", .0, .0, 1.19, .46, .055, .24, 5, .15); p.box("iron", 0, 0, 1.19, .43, .008, .21, .003)
    for i in range(3): p.cyl("paper", (.84+.016*i, Y+.012, .30+.02*i), (.875+.016*i, Y+.012, .33+.02*i), .0042, seg=8)
    for i in range(9): t = math.radians(32+296*(i+.5)/9); p.col(.985*math.sin(t), 0, .985*math.cos(t), .58, .64, .05, math.degrees(t))
    p.col(0, 0, 0, 1.5, .12, 1.5); p.omni("RimGlow", (0, .25, 0), .16, 1.5); return finish(p)
def floor_glass_insert():
    p = Prop("floor_glass_insert", "The same glass and well without curb or rail, to lie inside the survey camera's own ring.", "under props/instruments/survey_camera, same position"); rim(p, .745, .045, .03, 24); p.lathe("green", [(.79, 0), (.795, 0), (.795, .02)], 72); well(p, .031, "wellbig", .745)
    for a in (0, 90): 
        with p.at(0, .032, 0, ry=a): p.box("ivory", 0, 0, 0, 1.46, .001, .0016, 0)
    for r in (.15, .45): p.ring("ivory", r, .0018, (0, .0325, 0), w=.001, seg=72)
    return finish(p)
def floor_glass_rail():
    p = Prop("floor_glass_rail", "Low guard rail for the survey camera: open at the front for whoever is at the eyepiece, with a chain across.", "round props/instruments/survey_camera, same position"); R = 1.42; at, A_ = rail(p, R, 70, .62, 11)
    a, b = np.array(at(A_[0], .60)), np.array(at(A_[-1], .60)); n = 46
    for i in range(n):
        t = (i+.5)/n; c = a+(b-a)*t; c[1] -= .16*(1-(2*t-1)**2)
        with p.at(*c): p.ring("brass", .0125, .0026, (0, 0, 0), (0, 0, 1) if i % 2 else (0, 1, 0), seg=7)
    im = brass("CAMERA RUNNING\nSTEP SOFTLY", .17, .07); c = (a+b)/2; p.box("brass", 0, c[1]-.16-.092, c[2]-.002, .17, .07, .0025, .001); p.art(im, 0, c[1]-.16-.057, c[2]+.0006, .17, .07, "engr")
    for s in (-1, 1): p.rod("brass", (s*.06, c[1]-.16-.024, c[2]), (s*.06, c[1]-.155, c[2]), r=.0016, seg=6)
    for i in range(1, 12): t = math.radians(35+290*i/12); p.col(R*math.sin(t), 0, R*math.cos(t), .68, .64, .05, math.degrees(t))
    return finish(p)
def eyepiece_station():
    p = Prop("eyepiece_station", "Eyepiece station: the camera's light brought up through the floor to a seat, with focusing wheels, plate holder and a lit note desk.", "Lens room, floor 2, directly above the survey camera"); 
    ys = [(0, 0), (.20, 0), (.20, .014), (.185, .022), (.125, .03), (.118, .05), (.118, .62)]
    Z = -.28
    with p.at(0, 0, Z):
        p.lathe("green", ys, 40); bolts(p, "steel", .172, 10, .02, .009, .007); p.ring("brass", .121, .007, (0, .62, 0), w=.03); p.lathe("cream", [(.104, .62), (.104, 1.02)], 40); p.ring("nickel", .106, .006, (0, .70, 0), w=.012); p.ring("nickel", .106, .006, (0, .98, 0), w=.012)
        p.ring("rubber", .1185, .004, (0, .30, 0), w=.05); lab(p, "FROM THE CAMERA BELOW", 0, .47, .119, .017); lab(p, "FOCAL LENGTH 2.4 m · f/11", 0, .44, .119, .012)
        for y in (.12, .54): p.ring("nickel", .1195, .005, (0, y, 0), w=.014)
        # head casting: a squared box with a slanted face carrying the eyepiece
        prof = [(-.15, 1.02), (.14, 1.02), (.17, 1.06), (.17, 1.14), (.06, 1.33), (-.10, 1.33), (-.15, 1.28)]
        with p.at(0, 0, 0, ry=-90): p.prism("crackle", prof, -.135, .135)
        for s in (-1, 1): p.cyl("nickel", (s*.135, 1.19, 0), (s*.141, 1.19, 0), .062); p.cyl("crackle", (s*.14, 1.19, 0), (s*.144, 1.19, 0), .045); bolts_ = [p.cyl("nickel", (s*.141, 1.19+.053*math.sin(k), .053*math.cos(k)), (s*.1445, 1.19+.053*math.sin(k), .053*math.cos(k)), .004, seg=6) for k in np.linspace(0, 2*np.pi, 8, endpoint=False)]
        # eyepiece, square to the slanted face
        sl = math.degrees(math.atan2(.19, .11)); 
        with p.at(0, 1.245, .109, rx=90-30):
            p.cyl("brass", (0, 0, 0), (0, .03, 0), .058); p.cyl("cream", (0, .03, 0), (0, .115, 0), .042); p.ring("nickel", .043, .005, (0, .05, 0), w=.01); p.ring("brass", .045, .008, (0, .095, 0), w=.026)
            for i in range(18): a = i*math.pi/9; p.box("brass", .0495*math.cos(a), .083, .0495*math.sin(a), .003, .024, .003, 0)
            p.lathe("rubber", [(.036, .115), (.044, .118), (.048, .135), (.05, .158), (.044, .162), (.031, .140), (.026, .13)], 36); p.cyl("lens", (0, .11, 0), (0, .130, 0), .027)
            g = Image.new("RGB", (300, 300), (4, 4, 5)); d = ImageDraw.Draw(g); r_ = np.random.default_rng(8)
            for k in range(7): xs = np.arange(0, 301, 6); ys_ = 70+k*28+np.cumsum(r_.normal(0, 5, xs.size))*.6; d.line(list(zip(xs, ys_)), fill=(150-10*k, 140-8*k, 116-6*k), width=3)
            d.line([(150, 0), (150, 300)], fill=(190, 170, 120), width=2); d.line([(0, 150), (300, 150)], fill=(190, 170, 120), width=2)
            with p.at(0, .1315, 0, rx=-90): p.disc(g.filter(ImageFilter.GaussianBlur(2)), 0, 0, 0, .021, "lit")
        p.tube("iron", [(0, 1.33, -.05), (0, 1.43, -.03), (0, 1.455, .06)], .009); p.soft("leather", 0, 1.43, .085, .17, .055, .035, 4)                 # brow pad
        # focusing wheels: coarse right, fine left, each with a divided drum
        for s, nm, RR in ((1, "COARSE", .105), (-1, "FINE", .075)):
            with p.at(s*.104, .84, 0, ry=s*90):
                p.cyl("green", (0, 0, 0), (0, 0, .075), .036); p.cyl("nickel", (0, 0, .07), (0, 0, .088), .046); im = strip(.24, .016, 0, 48, 4, 1, 3000)
                th = np.linspace(-np.pi*.9, np.pi*.9, 40); p.sheet(im, [[(.0465*math.sin(t), .0465*math.cos(t), zz) for t in th] for zz in (.087, .071)], "art", None); wheel(p, 0, 0, .086, RR, rim=.009, mat="black", spokes=4)
            lab(p, nm, s*.17, .775, .047, .013); p.box("iron", s*.17, .768, .030, .07, .018, .030, .002)
        # plate holder: a mahogany slide in its gate, drawn a third out
        p.box("crackle", 0, 1.055, -.19, .25, .22, .07, .004); p.box("nickel", 0, 1.275, -.19, .2, .006, .05, .001); p.box("mahog", 0, 1.13, -.19, .20, .26, .020, .002); p.box("brass", 0, 1.39, -.19, .06, .014, .024, .002); p.ring("brass", .018, .003, (0, 1.415, -.19), (0, 0, 1)); lab(p, "14", -.07, 1.365, -.18, .018, "serif", INK, CREAM)
    # arm and note desk on the right
    p.cyl("iron", (.09, .68, Z), (.50, .68, Z+.05), .021); p.cyl("iron", (.50, .0, Z+.05), (.50, .77, Z+.05), .023); 
    with p.at(.50, 0, Z+.05): p.lathe("iron", [(0, 0), (.15, 0), (.15, .012), (.05, .03), (.03, .05), (.023, .08)], 28)
    with p.at(.50, .77, Z+.16, rx=12):
        p.box("oak", 0, 0, 0, .46, .02, .40, .004); p.box("brass", 0, .02, .194, .46, .012, .006, .001); p.box("oak", 0, .02, -.19, .46, .016, .02, .002)
        for s in (-1, 1): p.box("oak", s*.224, .02, 0, .012, .012, .38, .002)
        t = "day 117   23 40\nplate 14   exp 9 s\nground sharp at 2.6\nturns; so is the range.\nRange a hair lower\nthan 13. Not focus.\nAsk the other floor."
        im = note(t, .19, .26, .0235); flat(p, im, -.095, .02, .0, .19, .26, 3, curl=.006); im = card("cloud\tadd 2 turns\nbare rock\tas marked\nsnow\tless half\nthe range\tdo not touch", .15, .12, .0115, "FOCUS", "rgn"); flat(p, im, .115, .02, -.09, .15, .12, -4); pencil(p, .11, .02, .06, 62); slide_rule(p, .10, .02, .13, 8, .2)
    p.tube("brass", [(.70, .80, Z+.0), (.72, .98, Z-.02), (.69, 1.13, Z+.05), (.60, 1.165, Z+.13)], .0075)
    with p.at(.585, 1.155, Z+.145, rx=10, rz=18): p.lathe("green", [(.066, 0), (.068, .002), (.045, .038), (.022, .052), (.018, .066), (0, .07)], 32); p.lathe("white", [(.017, .05), (.044, .036), (.0665, .001)], 32); p.ball("warm", (0, .022, 0), .018)
    p.omni("DeskLamp", (.57, 1.11, Z+.18), .32, 1.1)
    # seat: saddle on a screw pillar
    with p.at(0, 0, .42):
        for i in range(4):
            with p.at(0, 0, 0, ry=45+90*i): p.tube("iron", [(0, .20, .02), (0, .14, .10), (0, .05, .20), (0, .018, .25)], .014); p.foot(0, .25, .026, .02)
        p.cyl("iron", (0, .1, 0), (0, .36, 0), .03); p.cyl("steel", (0, .30, 0), (0, .60, 0), .016); p.cyl("brass", (0, .345, 0), (0, .372, 0), .042); p.cyl("iron", (0, .585, 0), (0, .60, 0), .11); p.cyl("oak", (0, .60, 0), (0, .622, 0), .185, seg=36); p.soft("leather", 0, .615, 0, .37, .065, .36, 3, .2); p.ring("brass", .184, .003, (0, .63, 0), w=.006)
        p.tube("iron", [(0, .60, .10), (0, .66, .22), (0, .84, .245)], .010); p.soft("leather", 0, .80, .24, .30, .13, .045, 4)
    p.ring("iron", .17, .009, (0, .24, .42)); p.col(0, 0, Z, .36, 1.4, .46); p.col(.5, 0, Z+.15, .48, .85, .42); p.col(0, 0, .44, .4, .7, .44)
    p.note("DeskNote", "Day 117, 23 40. Plate 14, nine seconds.\n\nThe ground is sharp at 2.6 turns. So is the range, which ought not to be at the same distance. It is a hair lower than on plate 13. That is not focus.", .42, .86, Z+.18, .24, .12, .3); return finish(p, .9)
if __name__ == "__main__": run([floor_glass, floor_glass_insert, floor_glass_rail, eyepiece_station])
