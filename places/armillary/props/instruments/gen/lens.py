"""The Lens room: the downward survey camera and everything its plates pass through."""
from common import *
GHOST = [(-.5, 0), (-.43, .05), (-.38, .04), (-.31, .15), (-.27, .14), (-.2, .30), (-.165, .29), (-.09, .49), (-.06, .47), (-.01, .62), (.02, .585), (.07, .44), (.10, .46), (.16, .27), (.2, .29), (.27, .13), (.33, .15), (.42, .03), (.5, 0)]
def ghost(im, cx, cy, w, hs=1.0, skew=0, c=(196, 40, 30), cross=False, width=None):
    """the same missing summit, outlined in chinagraph; a wax line, broken and doubled"""
    d = ImageDraw.Draw(im); W_, H_ = im.size; wd = width or max(3, int(W_*.010)); g = np.random.default_rng(int(cx*999)); P_ = [(cx*W_+(x+skew*y)*w*W_, cy*H_-y*w*W_*hs*.62) for x, y in GHOST]
    for a, b in zip(P_, P_[1:]):
        n = max(2, int(math.dist(a, b)/6))
        for i in range(n):
            if g.random() < .1: continue
            t, u = i/n, (i+1)/n; j = g.normal(0, wd*.18, 4); d.line([(a[0]+(b[0]-a[0])*t+j[0], a[1]+(b[1]-a[1])*t+j[1]), (a[0]+(b[0]-a[0])*u+j[2], a[1]+(b[1]-a[1])*u+j[3])], fill=c, width=wd)
def label(im, t, px=.03, xy=(.5, .975), c=PENCIL, a="ms"): ImageDraw.Draw(im).text((im.width*xy[0], im.height*xy[1]), t, font=font("hand", im.height*px*1.3), fill=c, anchor=a); return im

def survey_camera():
    p = Prop("survey_camera", "The Lens room's great instrument: a downward plate camera on a fork over the floor glass, guide telescope with an elbow eyepiece at eye height, engraved depression arc and azimuth ring, step, kneeling pad at the rim. The ring is open: set the room's floor glass inside it (r 0.80).", "Lens room, glass end")
    p.lathe("green", [(.80, 0), (1.10, 0), (1.115, .01), (1.115, .17), (1.10, .185), (.84, .185), (.82, .175), (.80, .15), (.80, 0)], 96); p.lathe("nickel", [(.80, .10), (.785, .10), (.785, .155), (.80, .155)], 96); p.ring("rubber", .80, .012, (0, .04, 0), seg=96)
    with p.at(0, .1856, 0, rx=-90):
        for q in range(8): arcstrip(p, strip(.78, .06, q*45, (q+1)*45, 5, 1, 1500, mid=5, fmt=lambda v: f"{v:03.0f}"), 1.0, 1.065, 90-q*45, 90-(q+1)*45, 0)
    for i in range(24): a = i*math.pi/12+.13; p.cyl("nickel", (.90*math.cos(a), .185, .90*math.sin(a)), (.90*math.cos(a), .193, .90*math.sin(a)), .011, seg=6, bev=0)
    ty = 1.47; ax = .50
    for s in (-1, 1):       # fork arms, cast: a tapering web with a hole
        with p.at(s*.60, .185, 0): p.box("green", s*.27, 0, 0, .26, .05, .62, .01) if False else p.box("green", s*.28, 0, 0, .22, .06, .62, .012)
        with p.at(s*.88, 0, 0, ry=90):
            poly = [(-.27, .235), (.27, .235), (.24, .30), (.105, ty-.05), (.10, ty+.08), (.06, ty+.13), (-.06, ty+.13), (-.10, ty+.08), (-.105, ty-.05), (-.24, .30)]
            p.prism("green", poly, -.035, .035, hole=[(-.15, .36), (.15, .36), (.15, .36), (.07, 1.08), (.07, 1.08), (.03, 1.08), (-.03, 1.08), (-.07, 1.08), (-.07, 1.08), (-.15, .36)]) if True else None
            for z in (-.05, .05): p.prism("green", [(-.03, 1.08), (.03, 1.08), (.03, ty), (-.03, ty)], min(z, z*.6), max(z, z*.6))
        p.cyl("green", (s*.80, ty, 0), (s*.96, ty, 0), .115, seg=40); p.cyl("nickel", (s*.95, ty, 0), (s*.985, ty, 0), .075, seg=36); p.cyl("steel", (s*.40, ty, 0), (s*.82, ty, 0), .055, seg=28)
        p.screws([], 0); [p.cyl("nickel", (s*.958, ty+.095*math.cos(a), .095*math.sin(a)), (s*.968, ty+.095*math.cos(a), .095*math.sin(a)), .009, seg=6, bev=0) for a in np.linspace(0, 2*math.pi, 8, endpoint=False)]
    tilt = 23
    with p.at(0, ty, 0, rx=tilt):        # the tube: local y up towards the plate
        p.lathe("black", [(.262, -1.06), (.30, -1.07), (.305, -1.06), (.285, -.80), (.262, -.80), (.262, -1.06)], 64); p.ring("nickel", .292, .012, (0, -.79, 0), w=.05, seg=64)
        with p.at(0, -.86, 0): p.lathe("lens", [(0, -.055), (.10, -.047), (.18, -.030), (.262, .0)], 56)
        p.lathe("cream", [(.285, -.77), (.30, -.765), (.36, -.24), (.36, -.20)], 64); p.ring("cream", .352, .012, (0, -.5, 0), w=.001) if False else None
        p.lathe("green", [(.36, -.21), (.395, -.20), (.40, -.19), (.40, .19), (.395, .20), (.34, .21)], 64); [p.ring("nickel", .385, .012, (0, y, 0), w=.018, seg=64) for y in (-.215, .215)]
        for s in (-1, 1): p.cyl("green", (s*.37, 0, 0), (s*.46, 0, 0), .12, .10, seg=36)
        p.lathe("cream", [(.335, .22), (.335, .46), (.33, .465), (.28, .465)], 64); [p.box("nickel", .0, .30, .334, .09, .07, .006, .002), p.cyl("brass", (0, .335, .334), (0, .335, .352), .018)]
        z = [(.27 if i % 2 else .315, .465+i*.016) for i in range(15)]; p.lathe("rubber", z, 48)          # bellows
        for a in (45, 135, 225, 315): a = math.radians(a); x, zz = .36*math.cos(a), .36*math.sin(a); p.cyl("steel", (x, .25, zz), (x, .73, zz), .011, seg=12); p.cyl("cream", (x*.97, .25, zz*.97), (x*.97, .29, zz*.97), .026)
        p.box("cream", 0, .69, 0, .66, .09, .66, .014); p.box("mahog", 0, .78, 0, .56, .05, .58, .006); p.box("void", 0, .792, .29, .44, .026, .004, 0)
        p.box("black", 0, .795, .05, .42, .02, .64, .003); p.tube("nickel", [(-.06, .805, .37), (-.05, .805, .41), (.05, .805, .41), (.06, .805, .37)], .007)     # the dark slide, in
        p.box("black", 0, .83, 0, .50, .03, .52, .006); p.box("green", 0, .86, -.07, .36, .17, .30, .012); p.cyl("black", (0, 1.03, -.07), (0, 1.09, -.07), .06, .075, seg=32); p.ring("rubber", .07, .010, (0, 1.095, -.07))
        im = plate("PLATE  300 × 300    INFINITY ONLY", .015); p.art(im, 0, .735, .3308, im.mw, im.mh)
        # guide telescope with an elbow at eye height
        with p.at(.13, 0, .45):
            p.cyl("cream", (0, -.62, 0), (0, .18, 0), .042, seg=32); p.cyl("black", (0, -.72, 0), (0, -.60, 0), .052, .048, seg=32); p.cyl("lens", (0, -.7205, 0), (0, -.7215, 0), .042, seg=28); p.cyl("brass", (0, .18, 0), (0, .225, 0), .034, seg=28); p.box("black", 0, .215, 0, .085, .085, .085, .010)
            with p.at(0, .258, .04, rx=-tilt*.35): p.cyl("brass", (0, 0, 0), (0, 0, .07), .022, seg=28); p.ring("brass", .025, .004, (0, 0, .045), (0, 0, 1), w=.014); p.cyl("black", (0, 0, .065), (0, 0, .10), .026, .032, seg=32); p.ring("rubber", .027, .006, (0, 0, .102), (0, 0, 1)); p.cyl("lens", (0, 0, .1005), (0, 0, .1015), .016)
            for y in (-.42, .10): p.ring("green", .046, .008, (0, y, 0), w=.03, seg=32); p.box("green", 0, y-.02, -.08, .03, .04, .09, .004)
            p.knob(.046, .05, 0, .013) if False else p.cyl("black", (.03, .05, 0), (.075, .05, 0), .015, seg=20)
        # depression arc fixed to the tube at the right trunnion, read at the arm
        with p.at(.755, 0, 0, ry=90):
            p.lathe  # silvered sector facing outwards (+x)
            s0 = strip(.46, .05, 0, 90, 10, 1, 2600, mid=5, fmt=lambda v: f"{v:g}°")
        with p.at(.44, 0, 0, ry=90): arcstrip(p, s0, .225, .29, 195, 285, .0115); p.prism("brass", [(.30*math.cos(t), .30*math.sin(t)) for t in np.radians(np.linspace(192, 288, 26))]+[(.205*math.cos(t), .205*math.sin(t)) for t in np.radians(np.linspace(288, 192, 12))], 0, .010)
        p.tube("rubber", [(-.28, .70, .18), (-.42, .55, .16), (-.5, .2, .13), (-.62, -.1, .10)], .010)
    p.box("nickel", .47, ty-.33, .0, .012, .12, .016, .002)
    # slow-motion wheel, control box
    with p.at(.915, 1.02, .0, ry=90): p.box("green", 0, -.06, .0, .16, .15, .07, .010); wheel(p, 0, .015, .035, .115, rim=.011, spokes=3)
    p.cyl("steel", (.86, 1.1, 0), (.80, ty-.12, 0), .010)
    with p.at(-.90, 1.02, .16, ry=-18):
        p.box("cream", 0, -.15, 0, .24, .32, .10, .012); z = .05; p.dial(A.meter("SECONDS", "exposure", 0, 30, 6, .055), 0, .095, z, .05, -28); [p.knob(x, -.02, z, .013, a) for x, a in ((-.06, -40), (.06, 30))]; p.cyl("red", (0, -.02, z), (0, -.02, z+.012), .013, seg=24); im = plate("OPEN          SHUTTER          WIND", .011); p.art(im, 0, -.06, z+.001, im.mw, im.mh); p.lamp(-.06, -.105, z); p.lamp(.06, -.105, z, mat="red"); p.box("green", 0, -.02, -.09, .05, .05, .1)
        p.tube("rubber", [(0, -.15, 0), (0, -.35, .02), (.04, -.6, .04), (.05, -.80, .05)], .010); im = plate("SURVEY  LENS\nf/5.6   f 1200 mm", .012, f="serif", bg=(176, 146, 88), fg=(44, 32, 18)); p.art(im, 0, .152, z+.001, im.mw, im.mh) if False else None
    # exposure card on a clip on the arm
    cd = A.note("Plate 4416   range, N. flank\nPlate 4417   sky\nPlate 4418   sky\nPlate 4419   sky, 31 xii\n\nFound the col by the\ncoil at 11:52. Opened\non it 20 s. Sky.\nNo fog on the plate.", .15, .20, .0142)
    with p.at(.9285-.0, 1.30, .0, ry=90, rz=2): pass
    with p.at(.925, .62, .0, ry=90): p.box("oak", 0, -.11, 0, .17, .24, .008, .002); p.art(cd, 0, 0, .0092, .15, .20); p.box("nickel", 0, .088, .008, .05, .03, .006, .002)
    p.note("ExposureCard", "Plate 4416: range, north flank.\nPlate 4417: sky.  4418: sky.  4419: sky, 31 xii.\n\nFound the col by the coil at 11:52. Opened on it 20 s.\nSky. No fog on the plate.", .95, .62, 0, .06, .26, .2)
    # step and kneeling pad
    with p.at(0, 0, 1.36): p.box("oak", 0, .17, .02, .74, .03, .36, .005); [p.box("oakv", s*.34, 0, .02, .025, .17, .32, .004) for s in (-1, 1)]; p.box("rubber", 0, .2, .02, .66, .004, .28, .001)
    with p.at(-.72, .187, .70, ry=-46): p.soft("navy", 0, 0, 0, .46, .07, .26, 5, .1)
    p.omni("DialGlow", (-.95, 1.25, .5), .06, .8); 
    for s in (-1, 1): p.col(s*.89, 0, 0, .24, 1.7, .6)
    for i in range(12): a = i*math.pi/6; p.col(.96*math.cos(a), 0, .96*math.sin(a), .30, .19, .52, -math.degrees(a))
    p.col(0, .3, -.2, .7, 2.1, 1.1); p.col(0, 0, 1.38, .74, .2, .36); return p.finish()

def sky(n):  return n % 7 in (0, 2, 3, 5)
def plate_rack():
    p = Prop("plate_rack", "Oak rack of numbered dark slides, one drawn half out; most of the newer spines say only 'sky'. On top, a glass negative leaned to the light.", "Lens room")
    W, D, Ht = 1.14, .40, 1.36; t = .022
    for s in (-1, 1): p.box("oakv", s*(W/2-t/2), 0, 0, t, Ht, D, .003)
    p.box("oakv", 0, .08, -D/2+.008, W-2*t, Ht-.1, .010, 0); ys = [.08, .50, .92]
    for y in ys+[Ht-t]: p.box("oak", 0, y-t, 0, W-2*t, t, D-.004, .002)
    p.box("oak", 0, Ht, .005, W+.04, .025, D+.03, .006); p.box("oakv", 0, .0, -.02, W-.06, .06, D-.06); n = 4419-52; g = np.random.default_rng(4)
    for r, y in enumerate(ys[::-1]):
        x = -W/2+t+.014
        for i in range(19):
            if x > W/2-t-.05: break
            gap = (r, i) in ((0, 11), (1, 5), (2, 15), (2, 16)); out = (r, i) == (0, 7)
            if not gap:
                z = .02+g.uniform(-.006, .006)+(.13 if out else 0); ln = math.radians(g.normal(0, .5)+(5 if (r, i+1) in ((0, 11), (1, 5)) else 0))
                with p.at(x+.018, y, z, rz=-math.degrees(ln)):
                    p.box("black", 0, 0, 0, .030, .335, .32, .003); p.box("nickel", 0, .30, .160, .014, .022, .004, .001)
                    lb = new(.026, .13, (222, 212, 186), 2600); d = ImageDraw.Draw(lb); tx = Image.new("RGB", (lb.height, lb.width), (222, 212, 186)); dd = ImageDraw.Draw(tx); w = "sky" if (n > 4385 and sky(n)) else ("range" if n % 3 else "ice"); dd.text((14, 31), f"{n}", font=font("sans", 44), fill=INK, anchor="lm"); dd.text((138, 27), w, font=font("hand", 72), fill=(150, 40, 30) if w == "sky" else PENCIL, anchor="lm"); lb = tx.rotate(90, expand=True)
                    p.art(lb, 0, .16, .1605, .026, .13)
            n += 1; x += .0535
    im = photo("summit_b", .30, .30, 1800, (.2, 0, .87, 1), .02); im = ImageChops.invert(im.convert("L")).convert("RGB")
    with p.at(.28, Ht+.025, -.05, rx=-14, ry=-8): p.art(im, 0, .15, 0, .30, .30, mat="art"); p.box("glass", 0, 0, .002, .305, .305, .003, .0005)
    with p.at(-.30, Ht+.025, .02): p.box("black", 0, 0, 0, .33, .03, .33, .004); p.box("leather", .0, .03, .02, .22, .03, .16, .004); [p.box("cotton", -.02+.0, .06, .01, .12, .012, .10, .004)]
    im = plate("DARK SLIDES.   EXPOSED TO THE RIGHT.", .016, bg=(52, 42, 28), fg=(206, 184, 130)); p.art(im, 0, Ht+.0125, .2208, im.mw, im.mh); p.col(0, 0, 0, W, Ht, D); return p.finish()

def heights(n=900):
    yy, xx = np.mgrid[0:n, 0:n]/n; g = np.random.default_rng(6); z = np.zeros((n, n))
    for cx, cy, h, s in [(.5, .42, 1.0, .13), (.36, .6, .55, .10), (.66, .62, .6, .09), (.72, .28, .45, .1), (.25, .3, .4, .09), (.5, .8, .3, .12)]: z += h*np.exp(-(((xx-cx)**2+(yy-cy)**2)/(2*s*s))**.72)
    for o in range(2, 6): q = Image.fromarray(g.normal(0, 1, (2**o+2, 2**o+2)).astype("float32")).resize((n, n), Image.BICUBIC); z += np.asarray(q)*.16/2**(o-1)*1.3
    return z
def contour(w, h, k=1900):
    im = paper(w, h, (230, 223, 202), k); d = np.asarray(im).astype(float).copy(); H_, W_ = d.shape[:2]; n = min(H_, W_)-160; z = np.asarray(Image.fromarray(heights(700).astype("float32")).resize((n, n), Image.BICUBIC)); done = np.add.outer(np.arange(n)*.35, np.arange(n)) < n*.98
    for st, c, a in ((.06, (112, 66, 40), 1.0), (.30, (96, 58, 40), 1.0)):
        q = np.floor(z/st); e = np.zeros_like(z, bool); e[1:] |= q[1:] != q[:-1]; e[:, 1:] |= q[:, 1:] != q[:, :-1]
        if st > .1: e |= np.roll(e, 1, 0) | np.roll(e, 1, 1)
        e &= done; sub = d[80:80+n, 80:80+n]; sub[e] = sub[e]*(1-a)+np.array(c)*a
    im = Image.fromarray(d.clip(0, 255).astype("uint8")); dd = ImageDraw.Draw(im); dd.rectangle([78, 78, 82+n, 82+n], outline=(80, 76, 76), width=2); return im
def stereo_comparator():
    p = Prop("stereo_comparator", "Stereo comparator: a pair of back-lit plates of the same ice taken a mile apart, merged in a binocular microscope, heights read off a parallax drum. Beside it the contour sheet they are becoming, half drawn. With stool.", "Lens room, a flat terrace")
    W, D, Ht = 1.62, .78, .70; table(p, W, D, Ht, "oak", .075, .10, .035)
    im0 = Image.open(H/"src/vertical.png").convert("L"); S = 560; A0 = np.asarray(im0.resize((640, 640))).astype(float); z = np.asarray(Image.fromarray(heights(640).astype("float32")))
    def view(s): xx = np.clip(np.arange(640)[None]+s*(z*22), 0, 639).astype(int); return Image.fromarray(np.take_along_axis(A0, xx, 1)[40:600, 40:600].astype("uint8"))
    with p.at(-.28, Ht, -.03):
        p.box("green", 0, 0, 0, .98, .07, .56, .014); p.box("green", 0, .07, -.225, .98, .05, .09, .010); [p.cyl("steel", (-.47, .09, z_), (.47, .09, z_), .011, seg=14) for z_ in (-.13, .19)]
        for s, n in ((-1, "4402"), (1, "4403")):
            x = s*.235; p.box("cream", x, .10, .03, .34, .03, .34, .007); p.box("black", x, .13, .03, .30, .008, .30, .002); v_ = view(s*.5).convert("RGB"); v_ = Image.fromarray((np.asarray(v_)*np.array([.96, .97, .9])).astype("uint8")); dd = ImageDraw.Draw(v_); dd.text((14, 536), n, font=font("sans", 24), fill=(250, 250, 240), anchor="lm"); [dd.line([(280+a, 280+b), (280+a*.3, 280+b*.3)], fill=(255, 250, 230), width=2) for a, b in ((16, 0), (-16, 0), (0, 16), (0, -16))]; flat(p, v_, x, .1385, .03, .262, .262, mat="lit"); p.box("glass", x, .139, .03, .27, .003, .27, .001)
            for q in (-.1, .1): p.cyl("nickel", (x+q, .14, .165), (x+q, .147, .165), .010)
            # optical arm: objective over the plate, tube in to the head
            p.cyl("black", (x, .165, .03), (x, .215, .03), .018, .026, seg=28); p.cyl("cream", (x, .215, .03), (x, .30, .03), .032, seg=32); p.box("cream", x-s*.0, .285, .03, .075, .065, .075, .012); p.cyl("cream", (x-s*.03, .318, .03), (s*.045, .318, .03), .023, seg=28); p.ring("nickel", .025, .004, (x-s*.05, .318, .03), (1, 0, 0), w=.012)
        p.prism("green", [(-.055, .10), (.055, .10), (.04, .30), (-.04, .30)], -.24, -.17); p.box("green", 0, .29, -.09, .09, .055, .26, .012); p.box("cream", 0, .28, .035, .13, .085, .10, .014)
        for s in (-1, 1):
            with p.at(s*.032, .325, .075, rx=-38): p.cyl("black", (0, 0, 0), (0, 0, .10), .019, seg=26); p.cyl("nickel", (0, 0, .055), (0, 0, .063), .0205, seg=26); p.cyl("rubber", (0, 0, .10), (0, 0, .128), .018, .023, seg=26); p.cyl("lens", (0, 0, .1275), (0, 0, .1285), .013)
        with p.at(-.34, .04, .28): wheel(p, 0, 0, 0, .07, rim=.008); 
        with p.at(.34, .04, .28): wheel(p, 0, 0, 0, .07, rim=.008)
        with p.at(.06, .035, .28): p.cyl("nickel", (-.06, 0, .03), (.06, 0, .03), .028, seg=36); im = strip(.17, .03, 0, 50, 10, 1, 3600, mid=5); th = np.linspace(-1.6, 1.6, 14); p.sheet(im, [[(-.045+.09*b, .0284*math.sin(-t), .03+.0284*math.cos(t)) for t in th] for b in (0, 1)], back=None) if False else p.sheet(im.rotate(0), [[(-.05+.1*u, .0284*math.sin(t), .03+.0284*math.cos(t)) for u in np.linspace(0, 1, 5)] for t in (.5, .25, 0, -.25, -.5)], back=None); p.cyl("black", (.06, 0, .03), (.085, 0, .03), .024, seg=28); platef(p, "PARALLAX", -.0, .043, .0005, .009)
        im = plate("STEREOCOMPARATOR", .013, f="serif", bg=(176, 146, 88), fg=(44, 32, 18)); p.art(im, -.15, .036, .2808, im.mw, im.mh); p.lamp(.20, .035, .28)
        p.omni("PlateGlow", (0, .42, .05), .12, .8, "Color(1, 0.95, 0.82, 1)")
    cs = contour(.44, .50); flat(p, cs, .53, Ht, .02, .44, .50, -5, curl=.004); pencil(p, .60, Ht+.001, .12, 130); pencil(p, .57, Ht+.001, .17, 118, .13, "red"); p.box("slate", .36, Ht, -.19, .05, .022, .05, .004); p.box("slate", .70, Ht, -.215, .05, .022, .05, .004)
    nt = A.note("4402 / 4403  ground: fuses,\nheights good to 4 m.\n\n4418 / 4419  sky: two clean\nplates fuse to one clean\nsky. Parallax nil, because\nthere is nothing to have\nany.", .15, .17, .0132, bg=(226, 212, 160)); flat(p, nt, .68, Ht+.0015, .285, .15, .17, 9, curl=.006)
    p.note("Notes", "4402 / 4403, ground: fuses. Heights good to 4 m.\n\n4418 / 4419, sky: two clean plates fuse to one clean sky.\nParallax nil, because there is nothing to have any.", .68, Ht+.02, .285, .16, .05, .18)
    with p.at(-.20, 0, .72, ry=20): stool(p)
    p.col(0, 0, 0, W, Ht+.3, D); p.col(-.2, 0, .72, .36, .5, .36); return p.finish()
def stool(p, h=.50):
    for a in np.radians((45, 135, 225, 315)): p.tube("green", [(.20*math.cos(a), 0, .20*math.sin(a)), (.17*math.cos(a), .03, .17*math.sin(a)), (.05*math.cos(a), .20, .05*math.sin(a)), (.03*math.cos(a), .28, .03*math.sin(a))], .012); p.cyl("rubber", (.20*math.cos(a), 0, .20*math.sin(a)), (.20*math.cos(a), .012, .20*math.sin(a)), .018)
    p.cyl("green", (0, .16, 0), (0, h-.14, 0), .034, seg=28); p.cyl("steel", (0, h-.14, 0), (0, h-.05, 0), .016); p.cyl("green", (0, h-.07, 0), (0, h-.05, 0), .12, .15, seg=36); p.cyl("oak", (0, h-.05, 0), (0, h-.03, 0), .17, seg=44); p.soft("leather", 0, h-.035, 0, .34, .05, .34, 2.6)

def bottle(p, x, z, h=.20, r=.04, lab="", y=0, mat="leather", lc=(226, 218, 196)):
    with p.at(x, y, z):
        p.lathe("amberg", [(0, 0), (r*.95, 0), (r, .005), (r, h*.62), (r*.85, h*.72), (r*.38, h*.82), (r*.34, h*.93), (r*.42, h*.94), (r*.42, h*.96), (0, h*.96)], 32); p.cyl("black", (0, h*.95, 0), (0, h*1.03, 0), r*.46, seg=20)
        if lab:
            im = new(.06, .055, lc, 3200); d = ImageDraw.Draw(im); d.rectangle([5, 5, im.width-6, im.height-6], outline=INK, width=3); l = lab.split("\n"); text(d, (im.width/2, im.height*.32), l[0], font("sans", 30)); [scribble(d, 16, int(im.height*(.48+.22*i)), q, 38) for i, q in enumerate(l[1:])]; a = .03/(r+.0006); p.sheet(im, [[((r+.0006)*math.sin(t), v, (r+.0006)*math.cos(t)) for t in np.linspace(-a, a, 9)] for v in (h*.60, h*.60-.055)], back=None)
def darkroom_corner():
    p = Prop("darkroom_corner", "Darkroom corner under a ruby lamp: enlarger, three enamel trays with a summit coming up in the first, tongs, bottles, a clock, a blackout curtain on a rail. Turn the nearby white lamps down.", "Lens room, upper landing or a corner")
    W, D, Ht = 1.75, .62, .90; cabinet(p, W, D, Ht-.03, "green", ((3, .26), (3, .74)), pull="nickel"); p.box("slate", 0, Ht-.03, .01, W+.03, .03, D+.03, .005)
    p.box("cream", 0, Ht, -D/2+.01, W, 1.06, .02, .003); [p.box("oak", 0, y, -D/2+.10, W-.1, .02, .16, .004) for y in (Ht+.62,)]; [p.box("green", x, Ht+.50, -D/2+.08, .02, .12, .12, .003) for x in (-.7, 0, .7)]
    pic = photo("summit_c", .24, .18, 2400, None, .05, .42)
    for i, (lab, liq) in enumerate((("DEVELOPER", "void"), ("STOP", "void"), ("FIX", "void"))):
        with p.at(-.06+i*.325, Ht, .07, ry=(-2, 1, 3)[i]):
            a, b, h = .30, .36, .05; p.box("cream", 0, 0, 0, a-.04, .006, b-.04, .002)
            for s in (-1, 1):
                with p.at(s*(a/2-.014), 0, 0, rz=-s*12): p.box("cream", 0, 0, 0, .006, h, b-.012, .002)
                with p.at(0, 0, s*(b/2-.014), rx=s*12): p.box("cream", 0, 0, 0, a-.012, h, .006, .002)
            p.tube("navy", [(-a/2+.01, h, -b/2+.01), (a/2-.01, h, -b/2+.01), (a/2-.01, h, b/2-.01), (-a/2+.01, h, b/2-.01), (-a/2+.01, h, -b/2+.01)], .0042, 8, False); p.box("glass" if i == 0 else "glass", 0, .006, 0, a-.03, .016, b-.03, 0)
            if i == 0: flat(p, pic, .0, .0235, .01, .24, .18, 84)
            if i == 2: q = photo("summit_d", .24, .18, 2400); flat(p, q, .0, .018, .0, .24, .18, 96)
            for s in (-1, 1): p.cyl("nickel", (.13+s*.006, .058, .02), (.05+s*.006, .03, -.10), .0028, seg=8)
            im = plate(lab, .016); p.art(im, 0, .024, b/2+.0052, im.mw, im.mh) if False else None
    for i, t in enumerate(("DEV", "STOP", "FIX")): im = plate(t, .018); flat(p, im, -.06+i*.325, Ht, .278, im.mw, im.mh)
    with p.at(-.62, Ht, -.02):        # enlarger
        p.box("mahog", 0, 0, .02, .40, .025, .46, .005); p.box("cream", 0, .025, .06, .27, .006, .22, .001); p.cyl("nickel", (0, .025, -.16), (0, .84, -.16), .016, seg=24); p.box("black", 0, .47, -.10, .05, .09, .16, .008)
        p.cyl("black", (0, .53, .03), (0, .80, .03), .072, seg=40); p.lathe("black", [(.072, .80), (.06, .83), (.03, .85), (0, .855)][::1], 40) ; [p.ring("void", .0725, .002, (0, .74+i*.012, .03)) for i in range(4)]; p.box("nickel", 0, .505, .03, .17, .012, .15, .003); z = [(.05-.018*i/8+(0 if i % 2 else .008), .50-i*.011) for i in range(9)][::-1]
        with p.at(0, 0, .03): p.lathe("rubber", z, 32)
        p.cyl("nickel", (0, .385, .03), (0, .415, .03), .024, .028, seg=28); p.cyl("red", (.0, .365, .03), (.0, .369, .03), .026, seg=28); p.cyl("black", (.05, .515, -.10), (.075, .515, -.10), .02); p.tube("rubber", [(0, .85, .03), (.02, .93, -.06), (.06, .8, -.22), (.08, .3, -.26), (.09, .02, -.26)], .005)
    y = Ht+.64
    for x, h, r, t in ((-.72, .24, .05, "DEVELOPER\nmixed 29 xii"), (-.60, .24, .05, "FIX\ngood"), (-.49, .20, .042, "STOP"), (-.395, .15, .034, "TONER\nlast of it")): bottle(p, x, -D/2+.11, h, r, t, y)
    p.cyl("glass", (-.28, y, -.21), (-.28, y+.16, -.21), .034, seg=28, bev=0); [p.box("paper", .0+i*.01, y+.022*i, -.205, .26, .021, .15, .002) for i in range(3)]; p.art(plate("BROMIDE  GRADE 3", .014, bg=(150, 110, 50), fg=(30, 20, 10)), .01, y+.03, -.128, .14, .018)
    with p.at(.36, y, -.20): p.box("black", 0, 0, 0, .15, .17, .07, .012); c = A.circle(.06, 60, 5, lambda i: str(i or 60), 3600, size=.10); d = ImageDraw.Draw(c); o = c.width/2; d.line([(o, o), (o+o*.5, o-o*.62)], fill=(150, 20, 16), width=7); p.disc(c, 0, .088, .0362, .06); p.ring("nickel", .062, .004, (0, .088, .036), (0, 0, 1))
    with p.at(.08, Ht+.40, -D/2+.02):    # the safelamp
        p.box("black", 0, 0, .06, .20, .20, .12, .012); p.box("red", 0, .03, .121, .15, .13, .006, .003); p.box("black", 0, .20, .07, .22, .012, .16, .004); p.cyl("black", (0, .212, .05), (0, .235, .05), .03, .022)
    p.node("SafeLamp", "SpotLight3D", (.08, Ht+.49, -D/2+.17), rx=-52, light_color=Raw("Color(1, 0.08, 0.03, 1)"), light_energy=3.0, spot_range=2.6, spot_angle=66.0, spot_attenuation=.9, shadow_enabled=True); p.omni("SafeBounce", (.08, Ht+.5, .35), .5, 1.9, "Color(1, 0.07, 0.03, 1)")
    nt = A.note("20 s, no more. I keep\nleaving it in to see if\nsomething comes.", .15, .085, .0155); 
    with p.at(.36, Ht+.45, -D/2+.021, rz=-3): p.art(nt, 0, 0, .0006, .15, .085); p.cyl("brass", (0, .034, 0), (0, .034, .006), .004)
    p.note("Note", "20 s, no more.\nI keep leaving it in to see if something comes.", .36, Ht+.45, -D/2+.03, .16, .1, .03)
    # curtain: rail out from the wall on the right, drawn back
    rx = W/2+.12; p.cyl("nickel", (rx, 2.08, -D/2), (rx, 2.08, 1.0), .011, seg=14); p.ball("nickel", (rx, 2.08, 1.01), .018); u = np.linspace(0, 1, 120); P_ = []
    for v in np.linspace(0, 1, 14): P_.append([(rx+.045*math.sin(a*2*math.pi*9)*(1-.25*v)+.012*math.sin(a*23+v*3), 2.05-v*2.02, -D/2+.03+a*(.86+.06*v)) for a in u])
    p.grid("felt", P_, two=True); [p.ring("nickel", .016, .0022, (rx, 2.07, -D/2+.05+i*.10), (0, 0, 1)) for i in range(9)]
    p.col(0, 0, 0, W, Ht+1.06, D); p.col(rx, 0, .03, .12, 2.1, .7); return p.finish()

def drying_line():
    p = Prop("drying_line", "A line of drying summit prints, pegged and curling. On each clean sky the same missing summit has been drawn in red wax pencil, from wherever the camera stood. Hangs from two brackets, wall at z=0; prints at 1.5 to 1.75 m.", "Lens room, along a landing")
    L = 2.5; y0 = 1.93
    for s in (-1, 1): p.box("green", s*L/2, y0-.05, .006, .05, .11, .012, .003); p.cyl("brass", (s*L/2, y0, .01), (s*L/2, y0, .20), .006); p.ball("brass", (s*L/2, y0, .20), .010)
    sag = lambda x: y0-.075*(1-(2*x/L)**2); zl = .19; p.tube("cotton", [(x, sag(x), zl) for x in np.linspace(-L/2, L/2, 17)], .0018, 6); g = np.random.default_rng(8)
    spec = [("summit_a", None, (.42, .30, .34), "3 xi.  41 km.  should stand here"), ("summit_b", None, (.55, .28, .30), "9 xi.  from the south"), None, ("summit_c", None, (.40, .30, .42), "17 xi.  closer.  clear as gin"), ("summit_d", None, (.60, .32, .36), "2 xii"), ("summit_a", (.0, .0, .8, .8), (.52, .36, .5), "19 xii.  30 km, coil at full scale"), ("summit_c", (.2, 0, 1, .8), (.5, .40, .62), "31 xii.  over it")]
    x = -L/2+.19; w, h = .27, .19
    for i, q in enumerate(spec):
        if q is None:
            for dx in (-.03, .02): peg(p, x-.03+dx, sag(x), zl)
            x += .16; continue
        im = photo(q[0], w, h, 2400, q[1], .05, .075); ghost(im, *q[2], c=(176, 14, 10)); label(im, q[3], .062, (.5, .972))
        yy = sag(x)-.004; c = g.uniform(.25, .6); tw = g.uniform(-9, 9); n = 9; u = np.linspace(-1, 1, n); v = np.linspace(0, 1, 8)
        with p.at(x, yy, zl, ry=tw, rz=math.degrees(math.atan2(sag(x+.1)-sag(x-.1), .2))): p.sheet(im, [[(a*w/2*(1-.03*c*b*b), -b*h, .035*c*b*b*a*a*1.6+.018*c*b*b) for a in u] for b in v], back="paper"); [peg(p, s*w*.36, .004, .0) for s in (-1, 1)]
        x += w+.055+g.uniform(0, .02)
    return p.finish()
def peg(p, x, y, z):
    with p.at(x, y, z):
        for s in (-1, 1):
            with p.at(0, -.03, s*.0035, rx=s*5): p.box("oakv", 0, 0, 0, .009, .07, .005, .001)
        p.ring("steel", .004, .001, (0, -.004, 0), (1, 0, 0))
if __name__ == "__main__": run([survey_camera, plate_rack, stereo_comparator, darkroom_corner, drying_line])
