"""The ancestor and the recording instruments."""
from common import *

def earth_inductor():
    p = Prop("earth_inductor", "Earth inductor (Delezenne's circle, c. 1868): a silk-wound coil in a mahogany hoop, turning in a hinged mahogany frame on a base; crank, belt, split-ring commutator, silvered quadrant. Under glass on a mahogany stand.", "Lens room or Sun")
    table(p, .84, .56, .80, "mahog", apron=.10); W, D = .78, .50; p.box("mahog", 0, .80, 0, W+.03, .035, D+.03, .008); p.box("felt", 0, .835, 0, W-.03, .003, D-.03, .001)
    caseglass(p, W, D, .66, .835, .013, "brass")
    with p.at(0, .838, -.01):
        lev(p, [(-.27, .15), (.27, .15), (0, -.16)], .03)
        with p.at(0, .03, 0): p.box("mahog", 0, 0, 0, .60, .028, .36, .006); p.box("mahog", 0, .028, 0, .56, .008, .32, .003)
        y = .068
        # two cheeks carrying the hinge pins
        for s in (-1, 1): p.box("mahogv", s*.262, y-.002, -.12, .022, .06, .05, .004); p.cyl("brass", (s*.25, y+.04, -.12), (s*.285, y+.04, -.12), .012)
        tilt = 62
        with p.at(0, y+.04, -.12, rx=90-tilt):     # the hinged frame: local y runs up the frame
            fw, fh, b = .46, .46, .034
            for s in (-1, 1): p.box("mahogv", s*(fw/2-b/2), -.02, 0, b, fh, .03, .004)
            for yy in (-.02, fh-.02-b): p.box("mahog", 0, yy, 0, fw-2*b, b, .03, .004)
            for s in (-1, 1):
                for yy in (-.005, fh-.035): p.cyl("brass", (s*(fw/2-b/2), yy, .015), (s*(fw/2-b/2), yy, .0175), .005, seg=12)
            cy = fh/2-.02; R = .165
            # axle runs up the frame, top and bottom bearings
            p.cyl("brass", (0, -.05, 0), (0, cy-R+.002, 0), .005); p.cyl("brass", (0, cy+R-.002, 0), (0, fh+.0, 0), .005)
            for yy in (b-.02, fh-.02-b-.006): p.cyl("brass", (0, yy, 0), (0, yy+.006, 0), .014)
            with p.at(0, cy, 0, ry=38):             # the coil, turned out of the frame's plane
                with p.at(rx=90): p.ring("mahog", R, .012, w=.052, seg=72); p.ring("mahog", R+.012, .018, (0, .021, 0), w=.010, seg=72); p.ring("mahog", R+.012, .018, (0, -.021, 0), w=.010, seg=72); p.ring("wire", R+.011, .014, w=.032, seg=72)
                for s in (-1, 1): p.cyl("brass", (0, s*(R-.012), 0), (0, s*(R-.03), 0), .010, .006)
                p.tube("wire", [(.012, -R+.0, .012), (.014, -R-.012, .008), (.006, -R-.022, .004)], .0016, 6)
            # split-ring commutator and brushes at the foot of the axle
            p.cyl("black", (0, b-.012, 0), (0, b+.030, 0), .012)
            for s in (-1, 1):
                with p.at(0, b+.0, 0): p.lathe("brass", [(.0123, 0), (.0145, .001), (.0145, .021), (.0123, .022)], 12, sweep=(90*s-80+38, 90*s+80+38))
                p.tube("brass", [(s*.06, b+.010, 0), (s*.035, b+.012, .004), (s*.0155, b+.011, 0)], .0022, 6); post(p, s*.062, b-.005, 0, .03, .005)
            p.cyl("brass", (0, -.052, 0), (0, -.040, 0), .020); p.ring("dark", .020, .002, (0, -.046, 0))
        # quadrant: silvered arc standing beside the frame
        q = Image.new("RGB", (900, 900), SILVER); d = ImageDraw.Draw(q)
        for i in range(91):
            a = math.radians(i); R1 = 880; l = 60 if i % 10 == 0 else 42 if i % 5 == 0 else 26; d.line([(math.cos(a)*R1, 900-math.sin(a)*R1), (math.cos(a)*(R1-l), 900-math.sin(a)*(R1-l))], fill=INK, width=3)
            if i % 10 == 0: text(d, (math.cos(a)*(R1-90)+(8 if i > 80 else 0), 900-math.sin(a)*(R1-90)-(14 if i < 5 else 0)), str(i), font("serif", 46))
        with p.at(.262, y+.04, -.12, ry=90):        # x now runs toward +... -z of the case; mirror so 0 lies forward
            th = np.linspace(0, math.pi/2, 31); r0, r1 = .17, .20
            k = len(p.imgs); p.imgs.append(q); pts = []; uv = []
            for r in (r0, r1): pts.append([(-r*math.cos(t), r*math.sin(t), .004) for t in th]); uv.append([(r/r1*math.cos(t), 1-r/r1*math.sin(t)) for t in th])
            p.grid("brass", [[(-r*math.cos(t), r*math.sin(t), .0) for t in th] for r in (r0-.004, r1+.004)], two=True); p.grid(f"art#{k}", pts, uv=np.array(uv)*1.0, N=np.tile([0, 0, 1.], (2, 31, 1)))
            p.box("brass", -.185, -.03, 0, .03, .034, .006); p.box("brass", 0, .165, 0, .012, .04, .006)
        # crank and driving wheel on the base, cord to the pulley
        with p.at(-.20, y-.004, .10):
            p.box("mahogv", 0, 0, 0, .03, .075, .03, .003); p.cyl("brass", (-.03, .055, 0), (.035, .055, 0), .005); p.cyl("mahog", (-.030, .055, 0), (-.018, .055, 0), .046, seg=40); p.ring("brass", .044, .004, (-.024, .055, 0), (1, 0, 0))
            p.box("brass", .036, .05, .022, .005, .010, .06, .002); p.cyl("mahogv", (.038, .055, .045), (.072, .055, .045), .008, .006)
        p.tube("cotton", [(-.224, y+.096, .10), (-.15, y+.10, .0), (-.03, y+.022, -.12-.02)], .0013, 6); p.tube("cotton", [(-.224, y+.005, .10), (-.14, y+.0, .0), (-.02, y+.008, -.12)], .0013, 6)
        for x in (.19, .225): post(p, x, y-.004, .125, .034, .007)
        p.tube("wire", [(.19, y+.012, .125), (.15, y+.004, .06), (.07, y+.012, -.08)], .0016, 6); p.tube("wire", [(.225, y+.012, .125), (.235, y+.004, .03), (.09, y+.03, -.10)], .0016, 6)
        im = plate("EARTH INDUCTOR\nafter Delezenne, about 1868\nA coil turned by hand in the Earth’s field.", .0125, 5200, (52, 38, 20), (176, 146, 88), "serif", 1.0, .7, True)
        with p.at(.0, .036, .212, rx=-58): p.box("brass", 0, -im.mh/2-.004, -.003, im.mw+.008, im.mh+.008, .003, .001); p.art(im, 0, 0, .001, im.mw, im.mh)
    p.box("brass", 0, 1.492, .18, .5, .016, .03, .003); p.box("warm", 0, 1.487, .18, .46, .005, .02, .001)
    p.node("CaseLight", "SpotLight3D", (0, 1.48, .17), rx=-64, light_color=Raw("Color(1, 0.86, 0.68, 1)"), light_energy=1.1, spot_range=1.3, spot_angle=62.0, spot_attenuation=.6)
    p.col(0, 0, 0, .86, 1.5, .58); return p.finish()

def strip_recorder():
    p = Prop("strip_recorder", "Three-pen strip-chart recorder for the three loops' currents, running: ink starts under the nibs, paper falls into an oak tray. Floor console, green and cream enamel.", "Sun, Listening room, Lens room")
    W, D = .62, .52; p.box("dark", 0, 0, -.01, W-.06, .07, D-.06); p.box("green", 0, .07, 0, W, .68, D, .012); p.box("green", 0, .09, D/2, W-.05, .64, .012, .005)
    for s in (-1, 1): p.box("nickel", s*.05, .40, D/2+.006, .012, .09, .012, .003)
    for y in np.arange(.13, .30, .025): p.box("void", 0, y, D/2+.0075, .34, .008, .0012, 0)

    with p.at(ry=90): p.prism("green", [(-.176, .75), (-.086, 1.325), (-.080, 1.345), (.24, 1.345), (.24, .75)], -W/2, W/2)
    with p.at(0, .76, .18, rx=-9):
        p.box("cream", 0, 0, 0, W-.03, .565, .016, .006); z = .008; p.screws([(s*(W/2-.03), y) for s in (-1, 1) for y in (.015, .285, .55)], z)
        ms = [A.meter(n, "mA", -5, 5, 4, .046) for n in ("HALO", "MIDDLE", "INNER")]
        for i, (m, a) in enumerate(zip(ms, (14, -22, 6))): p.dial(m, (i-1)*.17, .475, z, .046, a)
        for i in range(3): p.knob((i-1)*.17-.03, .385, z, .011, -30+i*40); p.knob((i-1)*.17+.03, .385, z, .011, 20-i*30)
        for i, t in enumerate(("GAIN          ZERO",)*3): platef(p, t, (i-1)*.17, .408, z, .008)
        p.box("black", 0, .025, z, .38, .315, .012, .004); p.box("void", 0, .036, z+.010, .345, .296, .004, 0)
        for i in range(3):
            with p.part(f"Pen{i}", ((i-1)*.1, .318, z+.030), script=None, mat_black=RES+f"materials/pen{i}.tres") as q:
                p.box("black", 0, -.12, 0, .003, .12, .0025, .0008); p.cyl("black", (0, -.118, .001), (0, -.1205, -.005), .0016, .0005, seg=8)
            p.cyl("brass", ((i-1)*.1, .318, z+.014), ((i-1)*.1, .318, z+.036), .007); p.cyl("nickel", ((i-1)*.1+.014, .322, z+.012), ((i-1)*.1+.014, .322, z+.028), .008)   # ink well
        p.box("black", 0, .306, z+.011, .34, .024, .010, .003)
        platef(p, "LOOP CURRENTS", 0, .012, z, .011); p.lamp(-.24, .05, z); p.knob(.24, .06, z, .016, 40); platef(p, "PAPER  240 mm/min", .24, .025, z, .0065)
        T = lambda y, zz: p.R@P([0, y, zz])+p.T; top = T(.300, z+.022); bot = T(.030, z+.022)
        p.cyl("steel", (-.165, .304, z+.017), (.165, .304, z+.017), .006); p.cyl("steel", (-.165, .030, z+.014), (.165, .030, z+.014), .0075)
    # paper: one path in world space: down the window, over the bar, falling to folds in a tray
    path = [top+(bot-top)*t for t in np.linspace(0, 1, 12)]; tray_y = .30; zf = D/2+.17
    path += [P([0, .775, .215]), P([0, .74, .262]), P([0, .69, .300]), P([0, .60, .335]), P([0, .48, .36]), P([0, .38, .385]), P([0, .322, .42])]
    y = .318
    for k in range(7):
        a, b = (.50, .33) if k % 2 == 0 else (.33, .50); y2 = .306+.006*(k % 2); path += [P([0, y2+.006, a+(b-a)*.15]), P([0, y2+.001*k, (a+b)/2]), P([0, y2+.006, b-(b-a)*.1]), P([0, y2+.012, b])]
    path = path[:12+7+10]; Q = []
    pts = P(path)
    Z = np.vstack([2*pts[0]-pts[1], pts, 2*pts[-1]-pts[-2]])
    for i in range(1, len(Z)-2):
        for t in np.linspace(0, 1, 6, endpoint=False): a, b, c, d = Z[i-1:i+3]; Q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    Q = P(Q); G = np.stack([Q+P([x, 0, 0]) for x in np.linspace(-.15, .15, 3)], 1)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]
    with p.part("Paper", mat_paper=RES+"materials/strip.tres", cast_shadow=0): p.grid("paper", G, flip=True, uv=np.stack(np.meshgrid([0, .15, .3], L), 2), N=None); 
    n = np.cross(np.gradient(G, axis=0), np.gradient(G, axis=1)); p.grid("paper", G-np.sign(1)*n/np.linalg.norm(n, axis=2, keepdims=True)*.0006, N=-n/np.linalg.norm(n, axis=2, keepdims=True))
    p.box("oak", 0, .27, .42, .36, .012, .25, .003); [p.box("oak", s*.182, .27, .42, .012, .07, .25, .003) for s in (-1, 1)]; p.box("oak", 0, .27, .548, .376, .055, .012, .003); [p.box("brass", s*.15, .24, .32, .016, .035, .12, .003) for s in (-1, 1)]
    # top shelf: a cup ring, pencil, and the note
    p.box("green", 0, 1.345, -.05, W+.01, .02, D-.12, .006); im = A.note("Strikes show on all three\nat once. Anything that shows\non ONE is mine: kettle,\nlamp, left shoe.", .13, .085, .0125); 
    with p.at(.215, 1.02, .2105, rx=-9, rz=-3): p.art(im, .0, .0, .0012, .0, .0) if False else None
    flat(p, im, -.17, 1.366, -.03, .13, .085, 8, curl=.006); pencil(p, -.06, 1.366, -.02, 60); p.note("Note", "Strikes show on all three at once.\nAnything that shows on ONE is mine: kettle, lamp, left shoe.", -.17, 1.37, -.03, .14, .03, .1)
    p.omni("DialGlow", (0, 1.2, .36), .10, .9); p.col(0, 0, .02, W, 1.37, D); p.col(0, .24, .42, .38, .1, .26); return p.finish()

def galvanometer_bench():
    p = Prop("galvanometer_bench", "Reflecting galvanometer on a slate slab, with its lamp and a translucent half-metre scale across the bench: the line of light drifts, kicks and settles.", "Sun, Lens room")
    W, D, Ht = 1.5, .55, .80; table(p, W, D, Ht, "oak"); sc = new(.52, .05, (222, 210, 176), 3600); d = ImageDraw.Draw(sc)
    for i in range(501):
        x = (.01+i*.001)*3600; l = .30 if i % 10 == 0 else .22 if i % 5 == 0 else .14; d.line([(x, 0), (x, sc.height*l)], fill=INK, width=2)
        if i % 20 == 0: text(d, (x, sc.height*.47), str(abs(i-250)), font("sans", sc.height*.17))
    text(d, (sc.width*.5, sc.height*.8), "m  i  l  l  i  m  e  t  r  e  s", font("serif", sc.height*.17)); sc.save(H/"art/galvo_scale.png"); imp(H/"art/galvo_scale.png")
    with p.at(-.50, Ht, -.06):           # Thomson's pattern: brass drum, glass front, on ebonite with three screws
        p.box("cork", 0, 0, 0, .30, .008, .30, .002); p.box("slate", 0, .008, 0, .28, .03, .28, .003)
        with p.at(0, .038, 0, ry=35):
            lev(p, [(-.085, .06), (.085, .06), (0, -.09)], .028); p.cyl("black", (0, .026, 0), (0, .040, 0), .115, seg=48)
            for s in (-1, 1): p.cyl("brass", (s*.045, .04, 0), (s*.045, .085, 0), .009); p.cyl("brass", (s*.045, .165, 0), (s*.045, .20, 0), .006)
            with p.at(0, .125, 0, rx=90):
                p.lathe("brass", [(0, -.045), (.060, -.045), (.066, -.040), (.066, .030), (.072, .034), (.072, .046), (.060, .048), (.056, .040), (.055, .0), (.0, .0)], 56); p.lathe("wire", [(.018, .002), (.052, .002), (.052, .022), (.018, .022), (.018, .002)], 48); p.cyl("glass", (0, .043, 0), (0, .045, 0), .056, seg=40, bev=0)
            p.cyl("mirror", (0, .125, .018), (0, .125, .0205), .006, seg=20); p.cyl("brass", (0, .185, 0), (0, .31, 0), .007); p.cyl("glass", (0, .19, 0), (0, .31, 0), .012, bev=0); p.cyl("brass", (0, .31, 0), (0, .33, 0), .014); p.cyl("brass", (0, .33, 0), (0, .345, 0), .007); p.ring("brass", .012, .002, (0, .34, 0))
            p.tube("steel", [(0, .33, -.02), (-.02, .29, -.06), (.0, .25, -.085), (.03, .22, -.07)], .004)      # the curved control magnet
            for s in (-1, 1): post(p, s*.08, .04, .05)
        p.tube("wire", [(.05, .085, .10), (.09, .05, .16), (.20, .006, .20), (.34, .003, .12), (.45, .003, -.14), (.43, .02, -.2)], .0022, 6); p.tube("wire", [(.10, .085, 0), (.15, .05, .02), (.21, .006, .1), (.33, .003, .04), (.44, .003, -.16), (.46, .02, -.2)], .0022, 6)
        im = A.plate("DO NOT LEAN ON BENCH", .012, bg=(120, 24, 18)); p.art(im, .0, .0235, .1408, im.mw, im.mh)
    with p.at(.36, Ht, .09, ry=-24):     # lamp and scale
        p.box("oak", 0, 0, 0, .58, .018, .11, .004); [p.box("oakv", s*.255, .018, 0, .022, .20, .03, .003) for s in (-1, 1)]; p.box("black", 0, .205, .005, .56, .012, .02, .003); p.box("black", 0, .143, .005, .56, .010, .02, .003)
        with p.part("Scale", (0, .178, .008), mat_paper=RES+"materials/spot.tres", cast_shadow=0): p.grid("paper", [[(-.26, .025, 0), (.26, .025, 0)], [(-.26, -.025, 0), (.26, -.025, 0)]], uv=[[(0, 0), (1, 0)], [(0, 1), (1, 1)]], N=np.tile([0, 0, 1.], (2, 2, 1)))
        p.art(Image.fromarray(np.full((20, 200, 3), 205, "uint8")), 0, .178, -.001, .001, .001)
        with p.at(0, .018, -.15):        # lamp house behind the scale, slit forward
            p.box("black", 0, 0, 0, .11, .02, .11); p.cyl("black", (0, .02, 0), (0, .17, 0), .045, seg=32); p.cyl("black", (0, .17, 0), (0, .20, 0), .03, .018); [p.cyl("void", (.0455*math.cos(a), .155, .0455*math.sin(a)), (.046*math.cos(a), .155, .046*math.sin(a)), .005, seg=10, bev=0) for a in np.linspace(0, 6.28, 12, endpoint=False)]
            p.cyl("brass", (0, .10, -.04), (0, .10, -.085), .016); p.cyl("warm", (0, .10, -.0855), (0, .10, -.086), .012, seg=20)
        p.tube("cotton", [(.0, .03, -.20), (.12, .004, -.24), (.28, .003, -.20), (.33, -.02, -.33), (.33, -.3, -.34)], .003, 6)
    with p.at(.0, Ht, -.18):             # resistance box: plugs
        p.box("mahog", 0, 0, 0, .24, .075, .13, .004); p.box("black", 0, .075, 0, .225, .006, .115, .001)
        for i in range(7):
            x = -.09+i*.03
            for z in (-.028, .028): p.box("brass", x, .081, z, .026, .009, .024, .002); i % 3 != 1 and p.cyl("black", (x+.015, .09, z), (x+.015, .108, z), .007, .006)
        im = plate("OHMS  1  2  2  5  10  20  50", .009); flat(p, im, 0, .0812, 0, im.mw, im.mh)
    im = A.note("Zero 23:40   −0.4\nStrike 23:52, off both ends\nback on scale after 71 s\nZero 00:10   −0.4   good.", .16, .11, .0135); flat(p, im, .02, Ht, .15, .16, .11, 9, curl=.005); pencil(p, .14, Ht, .17, 75); slide_rule(p, -.20, Ht, .18, -6)
    p.note("Note", "Zero 23:40   −0.4\nStrike 23:52. Off both ends; back on scale after 71 s.\nZero 00:10   −0.4   good.", .02, Ht+.02, .15, .17, .04, .12)
    p.omni("ScaleGlow", (.36, 1.02, .28), .07, .9); p.col(0, 0, 0, W, Ht, D); return p.finish()

def drum_recorder():
    p = Prop("drum_recorder", "Slow drum recorder under glass: one turn an hour, a day to a sheet; tonight's strikes ring down round the cylinder. On an oak cabinet of past sheets.", "Lens room, Long room, Sun")
    W, D, Ht = .74, .46, .86; cabinet(p, W, D, Ht, "oak", ((1, .2), (1, .2), (1, .2), (2, .4)))
    L, r = .34, .095; w, h = L, 2*math.pi*r; im = paper(w, h, (226, 219, 198), 2400); d = ImageDraw.Draw(im); n = 24; done = 17
    for i in range(0, 61, 5): d.line([(0, im.height*i/60), (im.width, im.height*i/60)], fill=(150, 172, 160), width=2)
    rg = np.random.default_rng(12); ev = [(rg.uniform(0, done), rg.uniform(.3, 1)) for _ in range(16)]
    px = []
    for i in range(done*2400):
        t = i/2400; a = .05*math.sin(i*.9)+.04*math.sin(i*.37+1)
        for e, m in ev:
            dt = t-e
            if 0 <= dt < .25: a += m*3.1*math.exp(-dt*22)*math.sin(dt*760)
        px.append((im.width*(.03+.94*(t+.5)/n)+a*im.width*.94/n*.5, im.height*(t % 1)))
    for a, b in zip(px, px[1:]):
        if b[1] > a[1]: d.line([a, b], fill=(34, 30, 66), width=3)
    for i in range(0, done, 1): text(d, (im.width*(.03+.94*(i+.5)/n), 26), f"{(i+6)%24:02d}", font("hand", 30), (60, 60, 64))
    y = Ht
    p.box("mahog", 0, y, 0, .62, .03, .38, .006); caseglass(p, .60, .36, .30, y+.03, .012, "mahog")
    with p.at(0, y+.03, 0):
        for s in (-1, 1): p.box("brass", s*.205, 0, 0, .012, .145, .05, .003)
        p.cyl("brass", (-.25, .125, 0), (.25, .125, 0), .006); p.box("green", -.25, 0, 0, .065, .17, .13, .005)
        with p.part("Drum", (0, .125, 0), rz=-90, script="spin.gd", deg_per_s=6.0):
            p.cyl("nickel", (0, -L/2, 0), (0, L/2, 0), r-.0006, seg=56); th = np.linspace(0, 2*np.pi, 65); p.sheet(im, [[(r*math.sin(t), -L/2+L*u, r*math.cos(t)) for u in (0, 1)] for t in th], back=None)
        x = -L/2+L*(.03+.94*(done+.5)/n); p.cyl("steel", (-.19, .24, .10), (.19, .24, .10), .004); p.cyl("steel", (-.19, .215, .12), (.19, .215, .12), .003); p.box("brass", x, .205, .11, .03, .045, .035, .003)
        with p.part("Pen", (x, .212, .115), script="sway.gd", axis=(0, 1, 0), degrees=1.1, period=1.7): p.rod("nickel", (0, 0, 0), (0, -.045, -.008), (0, -.066, -.0195), r=.0013, seg=8)
    im2 = plate("ONE SHEET, ONE DAY", .011, bg=(176, 146, 88), fg=(50, 36, 20), f="serif"); p.art(im2, 0, y+.015, .1905, im2.mw, im2.mh)
    p.col(0, 0, 0, W, Ht+.33, D); return p.finish()

def barograph():
    p = Prop("barograph", "Barograph in a bevelled oak and glass case: stacked aneroid capsules, a long pen arm, a week on the drum, and the fall that has not stopped since Thursday. Table-top.", "anywhere: Helm, Deck, Lens room")
    W, D = .36, .22; p.box("oak", 0, .01, 0, W, .05, D, .008); [p.box("oak", s*W*.42, 0, z, .03, .012, .03) for s in (-1, 1) for z in (-.08, .08)]; caseglass(p, W-.02, D-.02, .15, .06, .012, "oak", None); p.box("brass", 0, .03, D/2+.001, .05, .02, .003, .001)
    y = .062; p.box("brass", -.01, y, 0, .30, .005, .15, .0015)
    for i in range(8):
        with p.at(-.10, y+.008+i*.0085, .0): p.lathe("brass", [(0, 0), (.030, .0012), (.032, .0035), (.030, .0058), (0, .007)], 32)
    p.cyl("steel", (-.10, y, 0), (-.10, y+.088, 0), .002); p.rod("brass", (-.10, y+.085, 0), (-.06, y+.088, 0), r=.0022); p.box("brass", -.055, y+.005, .0, .008, .09, .012)
    L, r = .088, .045; im = paper(2*math.pi*r, L, (226, 219, 198), 4200); d = ImageDraw.Draw(im); wd, ht = im.size
    for i in range(13): d.line([(0, ht*(i+.5)/13), (wd, ht*(i+.5)/13)], fill=(188, 130, 110), width=3 if i % 2 == 0 else 1)
    for i in range(29): d.line([(wd*i/28, 0), (wd*i/28, ht)], fill=(188, 130, 110), width=3 if i % 4 == 0 else 1)
    for i, q in enumerate(("MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN")): text(d, (wd*(i+.5)/7, ht*.045), q, font("sans", ht*.06), (150, 80, 60))
    f = [ht*(.30+.03*math.sin(t*13)+.02*math.sin(t*31)+.62*max(0, t-.52)**1.0+.012*math.sin(t*170)*(t > .5)) for t in np.linspace(0, .84, 600)]; d.line([(wd*t, v) for t, v in zip(np.linspace(0, .84, 600), f)], fill=(40, 30, 80), width=5)
    with p.at(.09, y+.006, 0, ry=-36): p.cyl("brass", (0, 0, 0), (0, .096, 0), r-.0006, seg=40); p.sheet(im, [[(r*math.sin(t), v, r*math.cos(t)) for t in np.linspace(.84*-2*np.pi, .16*2*np.pi, 49)] for v in (.004+L, .004)], back=None)
    yp = y+.01+L*(1-f[-1]/ht); q = (.09-.0*r, yp, r+.001); p.rod("nickel", (-.055, y+.088, .0), (-.055, y+.088, .035), (.05, yp+.001, .049), (.0645+.0, yp, .0445), r=.0012, seg=6)
    return p.finish()

def magnetometer_pier():
    p = Prop("magnetometer_pier", "Unifilar magnetometer (Kew pattern) on a sandstone pier: suspended magnet in a glazed box, silk fibre in a glass tube, divided circle, telescope, deflection bar. A painted line on the floor: no iron inside.", "Sun, Lens room")
    p.box("stone", 0, 0, 0, .46, .12, .46, .012); p.box("stone", 0, .12, 0, .38, .86, .38, .010); p.box("stone", 0, .98, 0, .46, .08, .46, .010); y = 1.06
    im = plate("No iron\ninside the line", .030, 2400, (70, 62, 50), (158, 149, 131), "serif", .5, .72); p.art(im, 0, .80, .1908, im.mw, im.mh)
    with p.at(0, y, 0, ry=18):
        lev(p, [(-.13, .085), (.13, .085), (0, -.15)], .034); [p.box("brass", 0, 0, 0, .001, .001, .001)]
        with p.at(0, .032, 0):
            for a in (0, 120, 240):
                with p.at(ry=a-90): p.box("brass", .075, 0, 0, .15, .012, .024, .003)
            p.lathe("brass", [(0, 0), (.135, 0), (.14, .004), (.14, .014), (.128, .018), (.0, .018)], 72); c = A.circle(.128, 360, 10); 
            with p.at(0, .0185, 0, rx=-90): p.disc(c, 0, 0, 0, .127, seg=72)
            p.cyl("brass", (0, .018, 0), (0, .05, 0), .05, .035, seg=40)
            with p.at(0, .05, 0, ry=-25):
                p.box("brass", 0, 0, 0, .40, .008, .05, .002); bx = .13
                p.box("mahog", 0, .008, 0, bx, .010, .11, .002); p.box("mahog", 0, .098, 0, bx, .010, .11, .002); [p.box("mahogv", s*(bx/2-.006), .018, z, .012, .08, .012, .001) for s in (-1, 1) for z in (-.049, .049)]
                for z in (-.049, .049): p.box("glass", 0, .018, z, bx-.024, .08, .002, 0)
                with p.part("Magnet", (0, .058, 0), script="sway.gd", axis=(0, 1, 0), degrees=.9, period=5.2): p.cyl("steel", (-.045, 0, 0), (.045, 0, 0), .0055, seg=16); p.box("brass", 0, -.004, 0, .010, .016, .014, .001); p.cyl("cotton", (0, .012, 0), (0, .26, 0), .0005, seg=5, bev=0); p.cyl("mirror", (0, -.002, .008), (0, -.002, .0095), .006)
                p.cyl("brass", (0, .108, 0), (0, .125, 0), .022, .016); p.cyl("glass", (0, .125, 0), (0, .315, 0), .013, seg=24, bev=0); p.cyl("brass", (0, .315, 0), (0, .335, 0), .019, seg=32); p.cyl("brass", (0, .335, 0), (0, .345, 0), .026, seg=40); p.cyl("brass", (0, .345, 0), (0, .365, 0), .009); p.ring("brass", .007, .0016, (0, .372, 0), (0, 0, 1))
                with p.at(0, .0, .0):   # telescope and counterweight
                    p.box("brass", 0, .008, .15, .02, .045, .014, .002); p.box("brass", 0, .0, .10, .024, .008, .16, .002); p.box("brass", 0, 0, -.10, .024, .008, .14, .002); p.cyl("brass", (0, .004, -.16), (0, .004, -.19), .018)
                    with p.at(0, .062, .15): p.cyl("brass", (0, 0, -.075), (0, 0, .07), .0115); p.cyl("brass", (0, 0, -.085), (0, 0, -.07), .0145); p.cyl("brass", (0, 0, .065), (0, 0, .10), .009); p.cyl("black", (0, 0, .098), (0, 0, .112), .012, .009); p.cyl("lens", (0, 0, -.0852), (0, 0, -.086), .011); p.ring("brass", .0125, .003, (0, 0, .0), (0, 0, 1), w=.012)
                # deflection bar, divided, with its carriage
                b = new(.52, .014, SILVER, 3600); dd = ImageDraw.Draw(b)
                for i in range(0, 521, 5): dd.line([(i*3.6, 0), (i*3.6, b.height*(.5 if i % 50 else .7))], fill=INK, width=2)
                p.box("brass", .0, -.012, -.030, .56, .012, .016, .001); flat(p, b, 0, .0004, -.030, .52, .014)
                p.box("brass", .2, -.003, -.030, .03, .018, .022, .002); p.cyl("steel", (.155, .022, -.030), (.245, .022, -.030), .0055)
    with p.part("FloorLine", (0, .0, 0), cast_shadow=0): p.ring("ivory", 1.2, .035, (0, .0009, 0), w=.0012, seg=96)
    p.col(0, 0, 0, .46, 1.3, .46); return p.finish()

def iron_tray():
    p = Prop("iron_tray", "Where the pockets are emptied before the magnetometer: an oak stand and green baize tray with keys, penknife, tie clip, spectacles, a stopped watch, and one teaspoon nobody can explain.", "beside magnetometer_pier, or at the Sun's inner door")
    Ht = 1.0; p.box("oak", 0, 0, 0, .30, .03, .30, .006); p.box("oak", 0, .03, 0, .16, .025, .16, .006); p.lathe("oakv", [(0, .055), (.035, .055), (.026, .10), (.020, .30), (.018, .6), (.022, .88), (.032, .93), (.0, .935)], 24); y = .935
    p.box("oak", 0, y, 0, .38, .012, .27, .003); [p.box("oak", s*.185, y+.012, 0, .012, .032, .27, .003) for s in (-1, 1)]; [p.box("oak", 0, y+.012, s*.129, .358, .032, .012, .003) for s in (-1, 1)]; p.box("felt", 0, y+.012, 0, .356, .002, .244, 0); y += .014
    p.ring("nickel", .017, .0012, (-.11, y+.0015, .04))
    for i, a in enumerate((20, 62, 100)):
        with p.at(-.11, y+.002+i*.002, .04, ry=-a): p.ring("steel", .007, .002, (.026, 0, 0)); p.cyl("steel", (.033, 0, 0), (.072-i*.008, 0, 0), .0018, seg=8); p.box("steel", .064-i*.008, -.001, .004, .011, .002, .008, .0004)
    with p.at(.0, y, .065, ry=14): p.box("mahog", 0, .0, 0, .085, .012, .018, .005); [p.box("nickel", s*.037, -.0005, 0, .014, .013, .019, .004) for s in (-1, 1)]; p.box("steel", .0, .010, 0, .07, .004, .003, .0008)
    with p.at(.06, y, .03, ry=-30): p.box("nickel", 0, 0, 0, .055, .005, .008, .0015)      # tie clip
    with p.at(.10, y, -.04, ry=22):    # wrist watch on a strap
        p.soft("leather", -.055, 0, 0, .07, .005, .018, 6); p.soft("leather", .055, 0, 0, .07, .005, .018, 6); p.cyl("nickel", (0, 0, 0), (0, .009, 0), .018, seg=36); f = A.circle(.016, 60, 5, lambda i: str(i//5 or 12), 9000, (222, 214, 190), size=.10); d = ImageDraw.Draw(f); o = f.width/2
        for a, l, w in ((318, .5, 7), (102, .74, 5)): d.line([(o, o), (o+math.sin(math.radians(a))*o*l, o-math.cos(math.radians(a))*o*l)], fill=INK, width=w)
        with p.at(0, .0092, 0, rx=-90): p.disc(f, 0, 0, 0, .016)
    with p.at(-.02, y, -.07, ry=-12): p.soft("steel", -.055, .0, 0, .042, .007, .028, 2.3); p.tube("steel", [(-.036, .004, 0), (.0, .008, 0), (.05, .004, 0), (.07, .003, 0)], .0025, 8)
    
    with p.at(-.055, y+.021, .005, ry=158):
        for s in (-1, 1): p.ring("nickel", .021, .0011, (s*.033, 0, 0), (0, 0, 1)); p.cyl("glass", (s*.033, 0, -.0005), (s*.033, 0, .0005), .0205, seg=28, bev=0); p.tube("nickel", [(s*.054, .006, 0), (s*.060, .006, -.004), (s*.061, .004, -.07), (s*.060, -.012, -.108), (s*.059, -.0195, -.118)], .0011, 6)
        p.tube("nickel", [(-.0125, .005, 0), (0, .009, .002), (.0125, .005, 0)], .0011, 6)
    im = A.note("everything iron, here.\nbelt too.", .11, .05, .0165, (30, 30, 50), lines=False); 
    with p.at(0, .972, .1362): p.art(im, 0, -.012, .0012, .11, .05); p.cyl("brass", (-.045, .006, .001), (-.045, .006, .005), .004); p.cyl("brass", (.045, .006, .001), (.045, .006, .005), .004)
    p.col(0, 0, 0, .38, .98, .28); return p.finish()

def gravimeter():
    p = Prop("gravimeter", "Spring gravimeter on its levelling dish, on a stool beside its open padded case, with a field book that admits the ship's own speed drowns the reading.", "Lens room")
    with p.at(0, 0, 0):
        table(p, .80, .42, .52, "oak", .045, .07); y = .52
        with p.at(-.16, y, 0):
            p.cyl("green", (0, 0, 0), (0, .012, 0), .13, .125, seg=48); lev(p, [(-.09, .06), (.09, .06), (0, -.1)], .03); p.cyl("dark", (0, .030, 0), (0, .042, 0), .115, seg=48)
            p.lathe("cream", [(0, .042), (.088, .042), (.092, .048), (.092, .285), (.086, .292), (0, .292)], 56); p.ring("nickel", .092, .004, (0, .07, 0), w=.012); p.ring("nickel", .092, .004, (0, .262, 0), w=.012); p.lathe("black", [(0, .292), (.084, .292), (.084, .304), (.078, .309), (0, .309)], 56)
            p.cyl("nickel", (-.03, .309, -.02), (-.03, .36, -.02), .012); p.cyl("black", (-.03, .358, -.02), (-.03, .376, -.02), .016, .013); p.cyl("lens", (-.03, .376, -.02), (-.03, .3765, -.02), .007)
            dd = A.circle(.030, 100, 10, None, 5200, (224, 217, 196), size=.12)
            p.cyl("nickel", (.032, .309, .012), (.032, .320, .012), .034, seg=40)
            with p.at(.032, .3203, .012, rx=-90): p.disc(dd, 0, 0, 0, .0305)
            p.cyl("black", (.032, .320, .012), (.032, .340, .012), .012); p.tube("nickel", [(.032, .338, .012), (.055, .340, .012)], .003)
            for (a, b, c) in ((-.03, .03, 0), (-.05, .0, 90)):
                with p.at(a+.01, .309, b+.012, ry=c): p.box("nickel", 0, 0, 0, .04, .008, .012, .002); p.cyl("glass", (-.015, .010, 0), (.015, .010, 0), .004, bev=0); p.cyl("amber", (-.003, .010, 0), (.003, .010, 0), .003)
            p.tube("leather", [(-.095, .24, 0), (-.13, .30, 0), (-.10, .42, 0), (0, .455, 0), (.10, .42, 0), (.13, .30, 0), (.095, .24, 0)], .006)
            im = plate("GRAVITY METER  No. 31\n1 div = 0.0093 mGal", .011, bg=(24, 22, 22)); th = im.mw/.0925/2
            p.sheet(im, [[(.0928*math.sin(t), v, .0928*math.cos(t)) for t in np.linspace(-th, th, 9)] for v in (.17+im.mh/2, .17-im.mh/2)], back=None)
        bk = A.note("78° N  hdg 090  80 m/s\nEötvös corr.   +342 mGal\nghost range, expected   0.0\nnoise (rain, me walking)  9\n\nIt weighs my speed and\nnothing else. A mountain\nwith no weight. Good.", .15, .20, .0135)
        with p.at(.15, y, .03, ry=-10): p.box("navy", 0, 0, 0, .31, .004, .21, .001); p.box("paper", -.076, .004, 0, .148, .010, .20, .003); p.box("paper", .076, .004, 0, .148, .007, .20, .003); flat(p, bk, .076, .0112, 0, .146, .198)
        b2 = A.note("drift  −0.02 / hr\n  06:00   4471.20\n  09:00   4471.14\n  12:00   4471.09\n  15:00   4471.02\n  18:00   4470.97", .146, .198, .0135); 
        with p.at(.15, y, .03, ry=-10): flat(p, b2, -.076, .0142, 0, .146, .198)
        pencil(p, .25, y+.011, .06, 80); p.note("Book", "78° N, heading 090, 80 m/s.\nEötvös correction +342 mGal.\nGhost range, expected: 0.0.  Noise (rain, me walking): 9.\n\nIt weighs my speed and nothing else.\nA mountain with no weight. Good.", .15, y+.02, .03, .32, .05, .22)
    with p.at(.68, 0, .02, ry=-16):   # carrying case, lid back
        p.box("leather", 0, 0, 0, .34, .40, .30, .012); p.box("navy", 0, .395, 0, .30, .008, .26, .003); p.cyl("void", (0, .400, 0), (0, .4045, 0), .10, seg=40, bev=0)
        for s in (-1, 1): p.box("brass", s*.11, .33, .151, .025, .05, .004, .001)
        with p.at(0, .40, -.152, rx=-100): p.box("leather", 0, 0, .05, .34, .30, .10, .012); p.box("navy", 0, .02, .102, .29, .26, .006, .002)
        p.tube("leather", [(-.07, .25, .155), (-.06, .22, .175), (.06, .22, .175), (.07, .25, .155)], .008)
    p.col(0, 0, 0, .8, .82, .42); p.col(.68, 0, .02, .36, .42, .34, -16); return p.finish()

def navigators_table():
    p = Prop("navigators_table", "Two chronometers in gimbals (one keeps the far side of the world's time), a sextant in its fitted box, three slide rules worn to different degrees, a sight form.", "Helm, Deck desk, Chart loft")
    W, D, Ht = 1.15, .58, .78; cabt = table(p, W, D, Ht, "oak", apron=.11); p.box("brass", 0, Ht-.10, D/2-.03+.0, .06, .028, .004, .001)
    def chrono(x, z, ry, hh, mm, lab, open_=True):
        with p.at(x, Ht, z, ry=ry):
            s = .175; p.box("mahog", 0, 0, 0, s, .012, s, .002); [p.box("mahog", 0, .012, k*(s/2-.006), s, .088, .012, .002) for k in (-1, 1)]; [p.box("mahogv", k*(s/2-.006), .012, 0, .012, .088, s-.024, .002) for k in (-1, 1)]
            for a in (-1, 1):
                for b in (-1, 1): p.box("brass", a*(s/2-.008), .078, b*(s/2-.008), .018, .0225, .018, .001)
            p.box("brass", 0, .05, s/2+.0005, .024, .03, .002, .0006); p.ring("brass", .072, .004, (0, .088, 0), w=.010); p.cyl("brass", (-.082, .088, 0), (-.070, .088, 0), .004); p.cyl("brass", (.070, .088, 0), (.082, .088, 0), .004)
            p.cyl("brass", (0, .035, 0), (0, .094, 0), .060, .063, seg=48); p.ring("brass", .061, .008, (0, .096, 0), w=.008)
            f = A.circle(.057, 60, 5, lambda i: ("XII I II III IV V VI VII VIII IX X XI".split())[i//5], 7000, (226, 223, 210), size=.085); d = ImageDraw.Draw(f); o = f.width/2; text(d, (o, o*.62), lab, font("ital", o*.10)); 
            d.ellipse([o*.78, o*1.28, o*1.22, o*1.72], outline=INK, width=3); [d.line([(o+math.sin(a)*o*.22, o*1.5-math.cos(a)*o*.22), (o+math.sin(a)*o*.18, o*1.5-math.cos(a)*o*.18)], fill=INK, width=2) for a in np.linspace(0, 2*math.pi, 12, endpoint=False)]
            for a, l, w in (((hh % 12+mm/60)*30, .45, 12), (mm*6, .74, 8)): a = math.radians(a); d.line([(o, o), (o+math.sin(a)*o*l, o-math.cos(a)*o*l)], fill=(40, 44, 84), width=w)
            d.ellipse([o*.96, o*.96, o*1.04, o*1.04], fill=(120, 96, 50))
            with p.at(0, .0955, 0, rx=-90): p.disc(f, 0, 0, 0, .0575)
            with p.part(f"Seconds{len(p.parts)}", (0, .0965, .0275), script="spin.gd", deg_per_s=-6.0): p.box("black", 0, 0, -.005, .0008, .0006, .014, 0)
            p.cyl("glass", (0, .0995, 0), (0, .101, 0), .0575, seg=40, bev=0)
            with p.at(0, .1, -s/2, rx=-104): p.box("mahog", 0, 0, .007, s, s, .014, .002); p.box("glass", 0, .02, .008, s-.04, s-.04, .0155, 0)
    chrono(-.42, -.13, 9, 3, 52, "Here"); chrono(-.20, -.15, -4, 9, 14, "There"); im = A.note("There = where the\nstroke was. South,\nother end of the line.", .10, .062, .0135); flat(p, im, -.30, Ht, .035, .10, .062, -7, curl=.004)
    with p.at(.24, Ht, -.12, ry=-6):   # sextant box
        w, d = .31, .29; p.box("mahog", 0, 0, 0, w, .012, d, .002); [p.box("mahog", 0, .012, k*(d/2-.006), w, .07, .012, .002) for k in (-1, 1)]; [p.box("mahogv", k*(w/2-.006), .012, 0, .012, .07, d-.024, .002) for k in (-1, 1)]; p.box("felt", 0, .012, 0, w-.024, .003, d-.024, 0)
        with p.at(0, .082, -d/2, rx=-106): p.box("mahog", 0, 0, .014, w, d, .028, .002); p.box("felt", 0, .012, .0285, w-.024, d-.024, .002, 0); ce = plate("Certificate of examination\nIndex error  +0′ 20″\nCentring error, nil to 60°", .012, 4200, (50, 44, 40), (222, 212, 184), "ital", 1.2, .8, True); p.art(ce, 0, d/2, .032, ce.mw, ce.mh)
        p.node("Sextant", None, (0, .022, .0), ry=12, inst="res://assets/shared/props/curio/sextant.tscn"); [p.box("brass", k*.09, .045, d/2+.001, .018, .03, .003, .001) for k in (-1, 1)]
    for a in ((.02, .13, 5, .30), (.06, .20, -3, .28), (-.02, .245, 1.5, .15)): slide_rule(p, a[0], Ht, a[1], a[2], a[3])
    with p.at(.43, Ht, .13, ry=-14):
        fm = paper(.21, .28, (222, 214, 190), 2400); d = ImageDraw.Draw(fm); wd, hh = fm.size; text(d, (wd/2, hh*.05), "SIGHT REDUCTION", font("sans", 34)); rows = [("Body", "none visible"), ("Date", "31 xii"), ("Chron. time", "03 52 11"), ("Chron. error", "+ 4"), ("Sextant alt.", "—"), ("Index corr.", "+ 0′.3"), ("Dip", "?"), ("Observed alt.", "—"), ("Result", "cloud. 41st day.")]
        for i, (a, b) in enumerate(rows): yy = hh*(.12+i*.09); d.line([(wd*.06, yy+46), (wd*.94, yy+46)], fill=(120, 110, 96), width=2); text(d, (wd*.07, yy+28), a, font("serif", 30), a="lm"); text(d, (wd*.46, yy+24), b, font("hand", 44), PENCIL, "lm")
        flat(p, fm, 0, 0, 0, .21, .28, curl=.006); pencil(p, .03, .0, .03, 50); p.note("Form", "SIGHT REDUCTION\nBody: none visible.   Date: 31 xii.   Chron. time 03 52 11\nResult: cloud. 41st day.", 0, .02, 0, .22, .04, .28)
    p.col(0, 0, 0, W, Ht+.1, D); return p.finish()

def dip_circle():
    p = Prop("dip_circle", "Dip circle: a needle free to point straight into the Earth, in a glazed brass drum over a divided circle. This far north it stands almost upright. Table-top.", "Sun, Chart loft, Lens room")
    lev(p, [(-.09, .06), (.09, .06), (0, -.1)], .03); p.cyl("brass", (0, .028, 0), (0, .040, 0), .11, seg=56)
    with p.at(0, .0405, 0, rx=-90): p.disc(A.circle(.10, 360, 10), 0, 0, 0, .10, seg=64)
    p.cyl("brass", (0, .04, 0), (0, .07, 0), .03, .022); [p.cyl("brass", (s*.085, .065, 0), (s*.085, .20, 0), .006) for s in (-1, 1)]; p.box("brass", 0, .062, 0, .20, .010, .05, .003); cy = .205
    with p.at(0, cy, 0, rx=90): p.ring("brass", .122, .008, w=.055, seg=72)
    c = A.circle(.116, 360, 10, lambda i: str([i, 180-i, i-180, 360-i][i//90] if i else 0), 3400, SILVER); c = c.rotate(90); p.disc(c, 0, cy, -.018, .1175, seg=72); [p.cyl("glass", (0, cy, z), (0, cy, z+.0015), .117, seg=56, bev=0) for z in (-.026, .025)]
    p.box("brass", 0, cy-.006, -.012, .22, .012, .004, .001); p.cyl("amber" if False else "nickel", (0, cy, -.016), (0, cy, .012), .003)
    with p.part("Needle", (0, cy, .002), rz=4.0, script="sway.gd", axis=(0, 0, 1), degrees=.7, period=3.4): p.prism("steel", [(0, .103), (-.0065, 0), (0, -.103), (.0065, 0)], -.0008, .0008)
    p.ring("brass", .012, .003, (0, cy+.139, 0), (0, 0, 1)); im = plate("DIP  86°", .013, bg=(176, 146, 88), fg=(50, 36, 20), f="serif"); 
    with p.at(0, .049, .0885, rx=-60): p.art(im, 0, 0, .004, im.mw, im.mh)
    return p.finish()

def filings_frames():
    p = Prop("filings_frames", "Four framed sheets of iron filings fixed in lacquer, hung in order: one magnet, two, a ring, and one marked only with a question mark: a range that is not there. Wall piece, back at z=0, hung from 1.15 to 1.85 m.", "Sun, Lens room, Deck")
    S = 760; yy, xx = np.mgrid[0:S, 0:S]; X = (xx/S-.5)*2; Y = -(yy/S-.5)*2
    def poles(L): return sum(q*(X-a)/((X-a)**2+(Y-b)**2+.004)**1.0 for a, b, q in L), sum(q*(Y-b)/((X-a)**2+(Y-b)**2+.004) for a, b, q in L)
    sets = [[(-.3, 0, 1), (.3, 0, -1)], [(-.55, .0, 1), (-.18, 0, -1), (.18, 0, -1), (.55, 0, 1)], [(.42*math.cos(t), .42*math.sin(t), math.cos(t)) for t in np.linspace(0, 2*np.pi, 24, endpoint=False)], [(x, h-.75, (1 if k % 2 else -.55)*(.4+h)) for k, (x, h) in enumerate([(-.75, .2), (-.5, .55), (-.28, .35), (-.02, .9), (.22, .45), (.45, .7), (.72, .25)])]]
    caps = ["one", "two, disagreeing", "a loop", "?"]
    for i, L in enumerate(sets):
        bx, by = poles(L); m = np.hypot(bx, by)+1e-9; ux, uy = bx/m, -by/m; g = np.random.default_rng(i); nz = np.asarray(Image.fromarray((g.random((S//2, S//2))*255).astype("uint8")).resize((S, S), Image.BICUBIC)).astype(float)
        acc = nz.copy()                      # line integral convolution: noise smeared along the field, as filings chain up
        for sgn in (-1, 1):
            px, py = xx.astype(float), yy.astype(float)
            for _ in range(13): jx, jy = px.astype(int).clip(0, S-1), py.astype(int).clip(0, S-1); px = px+sgn*1.5*ux[jy, jx]; py = py+sgn*1.5*uy[jy, jx]; acc += nz[py.astype(int).clip(0, S-1), px.astype(int).clip(0, S-1)]
        acc = (acc-acc.mean())/acc.std(); dens = np.clip(.15+.42*np.log1p(m*.9), 0, 1.15); ink = 1/(1+np.exp(-(acc-(1.25-1.5*dens))*4.5)); base = np.asarray(paper(.24, .24, (226, 219, 200), S/.24, 5).resize((S, S))).astype(float); im = Image.fromarray((base*(1-ink[..., None]*.84)).clip(0, 255).astype("uint8"))
        x = (i-1.5)*.42; y = 1.50; f = .36; mt = paper(f-.04, f-.04, (206, 198, 176), 1800, 3); dd = ImageDraw.Draw(mt); text(dd, (mt.width/2, mt.height*.93), caps[i], font("hand", 40), PENCIL); a = mt.width; r = int(.25*1800); mt.paste(im.resize((r, r), Image.LANCZOS), ((a-r)//2, int(a*.10)))
        for s in (-1, 1): p.box("oakv", x+s*(f/2-.009), y-f/2, .012, .018, f, .024, .003); p.box("oak", x, y+(f/2-.018 if s > 0 else -f/2), .012, f-.036, .018, .024, .003)
        p.art(mt, x, y, .012, f-.034, f-.034); p.box("glass", x, y-f/2+.018, .018, f-.036, f-.036, .001, 0)
        p.tube("cotton", [(x-.11, y+f/2-.02, .003), (x, y+f/2+.10, .003), (x+.11, y+f/2-.02, .003)], .0011, 5, False); p.cyl("brass", (x, y+f/2+.10, 0), (x, y+f/2+.10, .008), .004)
    return p.finish()
run([earth_inductor, strip_recorder, galvanometer_bench, drum_recorder, barograph, magnetometer_pier, iron_tray, gravimeter, navigators_table, dip_circle, filings_frames])
