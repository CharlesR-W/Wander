"""The Listening room, and the whistler score."""
from common import *
EV = json.loads((H/"src/events.json").read_text())
SP = None
def spec():
    global SP
    if SP is None: SP = rollpaper(spectrogram())
    return SP

def tag(t, w, h, k=3000):
    im = paper(w, h, (222, 212, 186), k); text(ImageDraw.Draw(im), (im.width/2, im.height/2), t, font("hand", h*k*.95), (40, 38, 44)); return im

def headphones(p):
    """lying/hanging: band in the xy plane, cups at y=0, top of band up"""
    p.tube("leather", [(.082*math.cos(a)*(1-.05*math.sin(a)), .03+.135*math.sin(a), 0) for a in np.linspace(.02, math.pi-.02, 15)], .006); p.tube("nickel", [(.088*math.cos(a), .03+.142*math.sin(a), 0) for a in np.linspace(.0, math.pi, 15)], .002)
    for s in (-1, 1): p.tube("nickel", [(s*.088, .035, 0), (s*.092, .01, 0), (s*.086, -.012, 0)], .003); p.cyl("black", (s*.080, -.012, 0), (s*.100, -.012, 0), .036, .030, seg=32); p.ring("rubber", .026, .010, (s*.072, -.012, 0), (1, 0, 0))

def receiver_bank():
    p = Prop("receiver_bank", "Three big receivers, one for each loop, with half-metre lit tuning arcs, magic eyes, a patch panel with its cords in, a log desk, and headphones on a hook. Dials glow; eyes flutter.", "Listening room, second terrace")
    U, D, Ht = .66, .46, 1.92; names = ("HALO", "MIDDLE", "INNER"); bands = [[("A", [3, 4, 5, 6, 8, 10, 13, 17]), ("B", [.5, .7, 1, 1.4, 2, 2.8, 4, 5.5]), ("C", ["·1", "·14", "·2", "·28", "·4", "·5", "·7", "1"])]]*3
    p.box("dark", 0, 0, -.02, 3*U-.04, .09, D-.06)
    for i, nm in enumerate(names):
        x = (i-1)*U; z = D/2+.006
        with p.at(x, 0, 0):
            p.box("green", 0, .09, 0, U-.008, Ht-.09, D, .014); p.box("cream", 0, 1.03, D/2-.006, U-.05, .84, .014, .005); z = D/2+.008
            for s in (-1, 1):
                p.screws([(s*(U/2-.045), y) for y in (1.05, 1.45, 1.85)], z, .006); p.tube("nickel", [(s*(U/2-.045), 1.53, z), (s*(U/2-.045), 1.54, z+.035), (s*(U/2-.045), 1.72, z+.035), (s*(U/2-.045), 1.73, z)], .006)
            im = A.arcdial(.46, .24, nm, bands[i]); p.box("black", 0, 1.535, z-.004, .50, .285, .020, .008); p.art(im, 0, 1.678, z+.0165, .46, .24, mat="lit")
            with p.at(0, 1.678-.1225, z+.019, rz=(24, -31, 9)[i]): p.box("red", 0, .02, 0, .0034, .205, .001, 0)
            p.cyl("black", (0, 1.562, z+.016), (0, 1.562, z+.024), .012); p.box("glass", 0, 1.557, z+.022, .462, .242, .0015, 0)
            # the big tuning knob
            p.knob(0, 1.335, z, .052, (20, -50, 80)[i], fl=36)
            with p.at(.030, 1.335+.006, z+.0): p.cyl("nickel", (0, 0, .045), (0, 0, .070), .007)
            p.dial(A.meter("SIGNAL", "dB", 0, 60, 6, .05), -.20, 1.37, z, .048, (-10, 22, -35)[i])
            p.cyl("black", (.20, 1.37, z), (.20, 1.37, z+.012), .038, seg=36)
            k = f"Eye{i}"
            with p.part(k, (.20, 1.37, z+.0125), cast_shadow=0, mat_lens=RES+"materials/eye.tres"):
                t = np.linspace(0, 2*np.pi, 33); p.raw("lens", np.r_[[[0, 0, 0]], np.c_[.028*np.cos(t), .028*np.sin(t), 0*t]], np.tile([0, 0, 1.], (34, 1)), np.r_[[[.5, .5]], np.c_[.5+.5*np.cos(t), .5-.5*np.sin(t)]], [[0, a, a+1] for a in range(1, 33)])
            for j, (t, a) in enumerate((("GAIN", 30), ("BAND", -60), ("TONE", 10), ("LIMIT", 75), ("VOL", -20))):
                xx = -.22+j*.11; p.knob(xx, 1.20, z, .016, a+i*23); im = plate(t, .013, fg=INK, bg=(206, 197, 172)); p.art(im, xx, 1.163, z+.0006, im.mw, im.mh)
            for j in range(3): p.cyl("nickel", (-.11+j*.11, 1.09, z), (-.11+j*.11, 1.09, z+.006), .009, seg=6, bev=0); p.cyl("nickel", (-.11+j*.11, 1.09, z+.006), (-.11+j*.11, 1.10 if j != i else 1.08, z+.026), .0035, .005)
            p.lamp(-.22, 1.09, z, .010); p.lamp(.22, 1.09, z, .010, "red" if i == 2 else "amber"); im = plate(f"{nm} LOOP", .026, f="serif", bg=(176, 146, 88), fg=(44, 32, 18)); p.art(im, 0, 1.885, D/2+.0012, im.mw, im.mh)
            for y in np.arange(.15, .62, .030): p.box("void", 0, y, D/2+.0005, .48, .010, .0015, 0)
    # patch panel right across, above the desk
    zp = D/2+.01; p.box("black", 0, .84, D/2, 3*U-.05, .15, .018, .004); g = np.random.default_rng(3)
    for r in range(2):
        for c in range(33): x = -.90+c*.05625; p.cyl("nickel", (x, .885+r*.06, zp-.002), (x, .885+r*.06, zp+.003), .0095, seg=14); p.cyl("void", (x, .885+r*.06, zp+.003), (x, .885+r*.06, zp+.0035), .0055, seg=10, bev=0)
    for (a, r1, b, r2, m, dr) in ((3, 0, 14, 1, "red", .13), (8, 1, 11, 0, "rubber", .07), (16, 0, 27, 1, "oat", .15), (20, 1, 23, 0, "rubber", .06), (29, 1, 31, 0, "red", .05)):
        A_, B_ = P([-.90+a*.05625, .885+r1*.06, zp]), P([-.90+b*.05625, .885+r2*.06, zp]); [p.cyl("black", tuple(q), tuple(q+P([0, 0, .05])), .0068, .0055) for q in (A_, B_)]; A_ = A_+P([0, 0, .05]); B_ = B_+P([0, 0, .05]); m_ = (A_+B_)/2+P([0, -dr, .05]); m_[1] = max(m_[1], .80)
        p.tube("red" if m == "redx" else ("mahog" if m == "red" else m), [A_, A_+P([0, -.012, .03]), (A_*.6+m_*.4)+P([0, -dr*.35, .035]), m_, (B_*.6+m_*.4)+P([0, -dr*.35, .035]), B_+P([0, -.012, .03]), B_], .0042, 8)
    # log desk
    p.box("oak", 0, .735, D/2+.17, 3*U, .03, .38, .006); [p.box("oak", x, .55, D/2+.11, .03, .19, .24, .005) for x in (-.9, 0, .9)]
    rows = ["23:52  8 kc  one, long, clean","23:58  5 kc  faint, two hops","00:07  —     kettle","00:21  6 kc  a pair. lovely.","00:40  3 kc  chorus, like starlings","01:15  6 kc  one. then nothing.","02:03  —     asleep, I think","02:50  6 kc  came back for me"]
    lg = A.note("\n".join(rows), .20, .27, .0178); flat(p, lg, -.28, .765, D/2+.20, .20, .27, 6, curl=.005); flat(p, A.note("\n".join(["30 xii","22:10  5 kc  one, short","22:31  —     wind in the wires","23:04  7 kc  three in a row","23:40  4 kc  falls and falls","01:12  6 kc  two hops, clear","01:50  —     shaved. why now","03:15  5 kc  last of the night"]), .20, .27, .0178), -.50, .765, D/2+.19, .20, .27, -4); pencil(p, -.14, .766, D/2+.20, 66); p.note("Log", "\n".join(rows), -.28, .78, D/2+.20, .22, .04, .28)
    with p.at(.40, .765+.034, D/2+.17, rx=-90, rz=25): headphones(p)
    with p.at(.18, .765, D/2+.20, ry=20): cup(p, 0, 0, 0)
    with p.at(3*U/2, 1.42, .10, ry=90): p.cyl("brass", (0, 0, -.004), (0, 0, .004), .018); p.tube("brass", [(0, 0, 0), (0, 0, .05), (0, .018, .062)], .004)
    with p.at(3*U/2+.040, 1.42-.155, .10, ry=90): headphones(p)
    p.tube("cotton", [(3*U/2+.05, 1.25, .01), (3*U/2+.07, 1.0, .04), (3*U/2+.06, .7, .10), (3*U/2+.08, .55, .16), (3*U/2+.04, .80, .24), (3*U/2-.03, .93, zp+.02)], .0032, 8)
    for i in range(3): p.omni(f"DialGlow{i}", ((i-1)*U, 1.66, D/2+.28), .09, 1.0, "Color(1, 0.82, 0.58, 1)")
    p.col(0, 0, 0, 3*U, Ht, D); p.col(0, .55, D/2+.17, 3*U, .22, .38); return p.finish(.6)

def horn_speaker():
    p = Prop("horn_speaker", "Great exponential horn on an oak bass cabinet, 2.2 m tall: the driver pot behind, the mouth 1.3 m across. Stand two side by side.", "Listening room, top terrace")
    W, D, Ht = 1.12, .74, .80; p.box("dark", 0, 0, 0, W-.06, .05, D-.06); p.box("oakv", 0, .05, 0, W, Ht-.05, D, .016); p.box("void", 0, .13, D/2-.001, W-.16, Ht-.22, .003, 0)
    for i in range(8): p.box("oak", 0, .135+i*.073, D/2+.005, W-.15, .038, .024, .010)
    im = plate("LOW  ·  40 – 300 CYCLES", .016, f="serif", bg=(176, 146, 88), fg=(44, 32, 18)); p.art(im, 0, Ht-.045, D/2+.0012, im.mw, im.mh)
    cy = 1.53; L = 1.02; zt = -.52; R = lambda t: .028*math.exp(math.log(.64/.028)*t**1.0)
    with p.at(0, cy, zt, rx=90):
        ts = np.linspace(0, 1, 40); pr = [(R(t), L*t) for t in ts]; lip = [(.64, L), (.664, L+.012), (.672, L-.004), (.655, L-.018)]
        p.lathe("cream", [(r, y) for r, y in pr][::-1], 96, 60); p.lathe("green", [(r+.010, y) for r, y in pr], 96, 60); p.lathe("green", [(.64, L), (.652, L+.012), (.668, L+.010), (.674, L-.004), (.664, L-.018), (.645, L-.02)][::-1], 96, 60)
        for t in (.45, .72): p.ring("green", R(t)+.032*t+.016, .010, (0, L*t, 0), w=.026, seg=72)
        p.cyl("green", (0, -.02, 0), (0, .05, 0), .075, .06, seg=40); p.lathe("black", [(0, -.24), (.11, -.24), (.125, -.225), (.125, -.06), (.11, -.045), (.05, -.02), (0, -.02)], 48); [p.ring("nickel", .126, .004, (0, y, 0), w=.012) for y in (-.20, -.08)]
    for z, h in ((.06, None), (-.34, None)):       # cradle
        t = (z-zt)/L; r = R(t)+.012; y0 = Ht; [p.prism("green", [(s*.20, y0), (s*.26, y0), (s*(r*.72+.02), cy-r*.70), (s*(r*.72-.02), cy-r*.70)], z-.018, z+.018) for s in (-1, 1)]; p.box("green", 0, y0, z, .56, .03, .07, .005)
    p.prism("green", [(-.05, Ht), (.05, Ht), (.03, cy-.11), (-.03, cy-.11)], -.72+.06, -.60) if False else None
    p.box("green", 0, Ht, -.30, .08, .03, .6, .004); p.tube("rubber", [(.06, cy-.05, -.72), (.12, 1.2, -.66), (.16, .95, -.45), (.18, .815, -.36), (.2, .5, -.385), (.2, .03, -.40)], .008)
    p.col(0, 0, 0, W, Ht, D); p.col(0, Ht, .2, 1.1, 1.3, .6); p.col(0, 1.2, -.4, .3, .6, .7); return p.finish()

def cabinet_speaker():
    p = Prop("cabinet_speaker", "Corner-rounded oak loudspeaker cabinet with a woven grille; a saucer has lived on top of it. For the near field.", "Listening room, by the chair; Stores")
    W, D, Ht = .74, .46, 1.12; r = .10; c = lambda cx, cz, a0: [(cx+r*math.cos(t), cz+r*math.sin(t)) for t in np.radians(np.linspace(a0, a0+90, 9))]
    out = c(W/2-r, D/2-r, 0)+c(-W/2+r, D/2-r, 90)+[(-W/2, -D/2), (W/2, -D/2)]
    with p.at(0, 0, 0, rx=-90):
        fl = [(x, -z) for x, z in out]; p.prism("dark", [(x*.95, z*.93) for x, z in fl], 0, .05); p.prism("oakv", fl, .05, Ht-.03); p.prism("oak", [(x*1.02, z*1.03) for x, z in fl], Ht-.03, Ht)
    z = D/2; 
    def rr(w, h, q, cy): return [(sx*(w/2-q)+q*math.cos(t), cy+sy*(h/2-q)+q*math.sin(t)) for sx, sy, a in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for t in np.radians(np.linspace(a, a+90, 8))]
    p.prism("oakv", rr(.56, .78, .12, .64), z-.002, z+.012, hole=rr(.51, .73, .10, .64)); p.prism("cloth", rr(.515, .735, .10, .64), z-.001, z+.003); [p.box("oakv", x, .28, z+.004, .012, .72, .012, .004) for x in (-.09, .09)]
    im = plate("15 INCH  ·  16 OHMS", .012, f="serif", bg=(176, 146, 88), fg=(44, 32, 18)); p.art(im, 0, .16, z+.001, im.mw, im.mh)
    with p.at(.12, Ht, .04): p.lathe("cream", [(0, 0), (.035, 0), (.04, .004), (.072, .014), (.071, .017), (.036, .007), (0, .006)], 40); p.ring("leather", .028, .0015, (.0, .0075, 0))
    p.col(0, 0, 0, W, Ht, D); return p.finish()

def reel(p, rt, mat="nickel", full=.118):
    """10.5 inch reel, axis y, hub at 0"""
    an = lambda r0, r1, y0, y1, n=56: p.lathe(mat, [(r0, y0), (r1, y0), (r1, y1), (r0, y1), (r0, y0)], n)
    for y in (0, .0085): an(.014, .050, y, y+.0015); an(.112, .133, y, y+.0015)
    for y in (0, .0085):
        for k in range(3):
            a = k*2*math.pi/3; q = [(r*math.cos(t), r*math.sin(t)) for r, t in [(.048, a-.55), (.114, a-.42), (.114, a-.2), (.114, a), (.114, a+.2), (.114, a+.42), (.048, a+.55), (.048, a+.2), (.048, a-.2)]]
            with p.at(0, y, 0, rx=-90): p.prism(mat, q, 0, .0015)
    p.lathe("tape", [(.050, .002), (rt, .002), (rt, .0082), (.050, .0082), (.05, .002)], 64, 20); p.cyl("black", (0, -.004, 0), (0, .016, 0), .0135, seg=24); [p.box("black", .016*math.cos(a), .009, .016*math.sin(a), .006, .004, .006, 0) for a in (0, 2.09, 4.19)]
def tape_machine():
    p = Prop("tape_machine", "Studio tape machine, running: ten-and-a-half-inch reels turning on a raked deck, two level meters, an edit block with a china marker, razor and a curl of off-cut tape.", "Listening room, third terrace")
    W, D = .78, .66; p.box("dark", 0, 0, 0, W-.06, .08, D-.06)
    with p.at(ry=90): p.prism("green", [(-D/2, .08), (-D/2, .80), (D/2-.16, 1.00), (D/2-.16, 1.30), (D/2-.13, 1.32), (D/2, 1.32), (D/2, .08)], -W/2, W/2)
    for s in (-1, 1): p.box("green", s*.19, .13, D/2, .35, .60, .012, .005); p.box("nickel", s*.05, .42, D/2+.006, .012, .09, .012, .003)
    ang = math.degrees(math.atan2(.20, D-.16))
    with p.at(0, .80, D/2, rx=ang):
        p.box("cream", 0, -.004, -.265, W-.05, .012, .50, .005); y = .008
        for s, rt, w in ((-1, .112, 105), (1, .072, 165)):
            p.cyl("black", (s*.155, y, -.345), (s*.155, y+.004, -.345), .05, seg=32)
            with p.part("Reel"+"LR"[s > 0], (s*.155, y+.010, -.345), script="spin.gd", deg_per_s=float(w)): reel(p, rt)
        # heads under a cover, capstan, tension arms, transport buttons
        p.box("green", 0, y, -.135, .17, .040, .075, .010); p.box("nickel", 0, y+.040, -.135, .12, .003, .045, .001); p.cyl("steel", (.115, y, -.125), (.115, y+.034, -.125), .005); p.cyl("rubber", (.115, y+.004, -.10), (.115, y+.024, -.10), .016, seg=28)
        for s in (-1, 1): p.cyl("nickel", (s*.20, y, -.165), (s*.20, y+.022, -.165), .013, seg=28); p.ring("black", .012, .003, (s*.2, y+.022, -.165))
        tp = lambda a, b: p.grid("tape", [[(a[0], y+.0125+h, a[1]), (b[0], y+.0125+h, b[1])] for h in (.0062, 0)], two=True)
        tp((-.155-.108, -.345+.03), (-.213, -.16)); tp((-.20, -.152), (-.085, -.152)); tp((.085, -.152), (.115, -.118)); tp((.115, -.118), (.20, -.152)); tp((.213, -.165), (.155+.066, -.345+.028))
        for i, (t, m) in enumerate((("WIND", "ivory"), ("PLAY", "amber"), ("STOP", "ivory"), ("REC", "red"))): x = -.11+i*.073; p.box("black", x, y, -.050, .055, .004, .036, .001); p.box(m, x, y+.003, -.050, .045, .010, .026, .003); im = plate(t, .010, fg=INK, bg=(206, 197, 172)); flat(p, im, x, y, -.021, im.mw, im.mh)
        p.box("nickel", -.285, y, -.055, .13, .012, .030, .002); p.box("void", -.285, y+.0115, -.055, .13, .001, .007, 0); p.box("nickel", -.27, y+.0125, -.040, .035, .0008, .012, 0); pencil(p, .28, y, -.06, 24, .12, "ivory")
        p.tube("tape", [(-.23+.02*math.cos(t)*(1+t*.09), y+.014+.001*t, -.09+.02*math.sin(t)*(1+t*.09)) for t in np.linspace(0, 9, 24)], .0011, 4)
    with p.at(0, 1.02, -(D/2-.16)+.0005):
        z = .0; p.box("cream", 0, .012, z, W-.05, .262, .010, .004); z = .0055
        for s, n_, a in ((-1, "HALO", -12), (1, "INNER", 14)): p.dial(A.meter(n_, "VU", -20, 3, 4, .07), s*.16, .165, z, .068, a)
        p.knob(0, .17, z, .022, 35); [p.knob(x, .052, z, .013, a) for x, a in ((-.3, 10), (-.2, -50), (.2, 30), (.3, 80))]; im = plate("7½  INCHES PER SECOND", .012); p.art(im, 0, .05, z+.001, im.mw, im.mh); p.lamp(-.32, .2, z); p.lamp(.32, .2, z, mat="red")
    nt = A.note("Strike 412 on the machine.\nLeave it running. If it\ncomes again I want the\nbeginning this time.", .15, .10, .0162, bg=(226, 212, 160)); flat(p, nt, .18, 1.32, -.26, .15, .10, -7, curl=.006); p.note("Note", "Strike 412 on the machine. Leave it running.\nIf it comes again I want the beginning this time.", .18, 1.34, -.26, .16, .04, .11)
    p.box("leather", -.2, 1.32, -.255, .27, .018, .11, .003)
    p.omni("MeterGlow", (0, 1.25, .05), .08, .7); p.col(0, 0, 0, W, .95, D); p.col(0, .9, -.25, W, .42, .16); return p.finish()

def reel_shelves():
    p = Prop("reel_shelves", "A year of strikes on tape: some 230 labelled boxes by month, thin in summer and crowding by December; one drawn out, one shelf kept for 'the good ones'.", "Listening room, third terrace")
    W, D, Ht = 1.66, .34, 1.98; t = .024; [p.box("oakv", x, 0, 0, t, Ht, D, .003) for x in (-W/2+t/2, 0, W/2-t/2)]; p.box("oakv", 0, .06, -D/2+.008, W-2*t, Ht-.08, .010, 0); p.box("oak", 0, Ht, .005, W+.03, .026, D+.03, .006); p.box("oakv", 0, 0, -.02, W-.06, .07, D-.06)
    step = .318; ys = [.07+step*i for i in range(6)]; [p.box("oak", sx*(W/4), y, 0, W/2-1.5*t, t, D-.004, .002) for y in ys for sx in (-1, 1)]; g = np.random.default_rng(11); mats = ["green", "navy", "leather", "oat", "grey", "cloth", "mahog", "slate"]
    months = [("i", 31), ("ii", 27), ("iii", 23), ("iv", 17), ("v", 9), ("vi", 4), ("vii", 3), ("viii", 8), ("ix", 19), ("x", 29), ("xi", 32)]; n = 1; k0 = None
    LW, LH = .0172, .105; kk = 3000; atlas = Image.new("RGB", (int(LH*kk)*6, int(LW*kk)*50), (226, 218, 196)); d = ImageDraw.Draw(atlas); slot = 0; cw, ch = int(LH*kk), int(LW*kk)
    def spine(x, y, z, txt, red=False):
        nonlocal slot
        c, r = slot//50, slot % 50; slot += 1; X, Y = c*cw, r*ch; d.rectangle([X, Y, X+cw-1, Y+ch-1], fill=tuple(int(q*g.uniform(.9, 1)) for q in (226, 218, 196)), outline=(120, 110, 96)); d.text((X+12, Y+ch*.45), txt, font=font("hand", ch*.82), fill=(150, 30, 24) if red else PENCIL, anchor="lm")
        if not any(j is atlas for j in p.imgs): p.imgs.append(atlas)
        i = next(i for i, j in enumerate(p.imgs) if j is atlas); a, b = X/atlas.width, Y/atlas.height; a1, b1 = (X+cw)/atlas.width, (Y+ch)/atlas.height
        p.grid(f"art#{i}", [[(x-LW/2, y+LH/2, z), (x+LW/2, y+LH/2, z)], [(x-LW/2, y-LH/2, z), (x+LW/2, y-LH/2, z)]], uv=[[(a1, b), (a1, b1)], [(a, b), (a, b1)]], N=np.tile([0, 0, 1.], (2, 2, 1)))
    cells = [(i, s) for i in range(5, -1, -1) for s in (-1, 1)]; cells = [(i, s) for i, s in cells if True]; tot = Ht-.05
    for (mname, cnt), (r, s) in zip(months+[("xii", 31)], cells):
        y = ys[r]+t; cx = s*W/4; w = W/2-1.5*t; x = cx-w/2+.018; free = ys[r]+step-y if r < 5 else Ht-y
        if free < .28: pass
        for j in range(cnt):
            dd = g.uniform(-.006, .006)+(.045 if (mname, j) == ("xi", 9) else 0); lean = 0; m = mats[int(g.integers(0, 8))] if g.random() < .5 else ("oat" if g.random() < .5 else "cloth"); big = g.random() < .86; hh = .272 if big else .182
            if j == cnt-1 and cnt < 28: lean = 9
            with p.at(x+.0115, y, .01+dd, rz=lean):
                p.box(m, 0 if not lean else .0, 0, 0, .0215, hh, .272, .0012); spine(0, hh*.56, .1365, f"{n}   {int(1+27*j/max(cnt-1, 1))} {mname}", red=(n in (88, 141, 203)))
            n += 1; x += .0222+(.0 if g.random() < .93 else .012)
        im = plate(mname, .024, bg=(222, 212, 186), fg=INK, f="serif"); p.box("brass", cx, ys[r]+.0005, D/2+.001, im.mw+.010, .023, .003, .0008); p.art(im, cx, ys[r]+.012, D/2+.003, im.mw, .020)
        if mname == "vi":
            for q in range(3): p.box(("green", "oat", "navy")[q], cx+.18, y+.0222*q, .0, .272, .0215, .272, .0012)
            im = tag("the good ones", .12, .034); p.box("paper", cx+.18, y+.0666, .05, .12, .036, .0012, 0); p.art(im, cx+.18, y+.085, .051, .12, .034)
        if mname == "vii": 
            with p.at(cx+.15, y, .02): cup(p, 0, 0, 0, coffee=False); [p.cyl(("green", "red", "oak")[q], (.008*math.cos(q*2), .012, .008*math.sin(q*2)), (.03*math.cos(q*2), .15, .03*math.sin(q*2)), .0036, seg=6) for q in range(3)]
    p.col(0, 0, 0, W, Ht, D); return p.finish()

def spectrograph():
    p = Prop("spectrograph", "Sound spectrograph, drawing: every whistler in the loudspeaker falls as a curve under the stylus (roll and audio/whistlers.ogg are in step). Raked writing deck, take-up roll, level meter.", "Listening room, second terrace")
    spec().save(H/"art/whistler_roll.png"); imp(H/"art/whistler_roll.png"); W, D = .98, .62; a = 24
    with p.at(ry=90): p.prism("green", [(-D/2, .10), (-D/2, .78), (D/2-.13, .985), (D/2-.13, 1.20), (D/2, 1.20), (D/2, .10)], -W/2, W/2)
    p.box("dark", 0, 0, 0, W-.06, .10, D-.06); [p.box("green", s*.24, .15, D/2, .44, .56, .012, .005) for s in (-1, 1)]; [p.box("nickel", s*.05, .42, D/2+.006, .012, .09, .012, .003) for s in (-1, 1)]
    ang = math.degrees(math.atan2(.205, D-.13))
    with p.at(0, .78, D/2, rx=ang):
        p.box("cream", 0, -.004, -.265, W-.05, .012, .50, .005); y = .008; cz = -.275; pw, ph = .56, .20
        p.box("black", 0, y, cz, .84, .010, ph+.06, .004); p.box("slate", 0, y+.010, cz, pw+.06, .003, ph+.02, .001)
        with p.part("Roll", (0, y+.0142, cz), script="spectro.gd", player=Raw('NodePath("../Player")'), mat_paper=RES+"materials/spectro.tres", cast_shadow=0): p.grid("paper", [[(-pw/2, 0, -ph/2), (pw/2, 0, -ph/2)], [(-pw/2, 0, ph/2), (pw/2, 0, ph/2)]], uv=[[(0, 1), (1, 1)], [(0, 0), (1, 0)]], N=np.tile([0, 1., 0], (2, 2, 1)))
        for s, r in ((-1, .036), (1, .025)):
            x = s*(pw/2+.055); p.cyl("paper", (x, y+.03, cz-ph/2), (x, y+.03, cz+ph/2), r, seg=36, bev=0); p.cyl("nickel", (x, y+.03, cz-ph/2-.02), (x, y+.03, cz+ph/2+.02), .006); [p.cyl("black", (x, y+.03, cz+q*(ph/2+.006)), (x, y+.03, cz+q*(ph/2+.010)), .042, seg=36) for q in (-1, 1)]; [p.box("nickel", x, y, cz+q*(ph/2+.022), .018, .04, .006, .001) for q in (-1, 1)]
            p.grid("paper", [[(s*pw/2, y+.0141, cz+q), (x-s*r*.3, y+.03+r*.95, cz+q)] for q in (-ph/2, ph/2)], two=True)
        sx = -pw/2+.9*pw; p.cyl("steel", (sx+.012, y+.034, cz-ph/2-.03), (sx+.012, y+.034, cz+ph/2+.03), .004); p.cyl("steel", (sx+.028, y+.034, cz-ph/2-.03), (sx+.028, y+.034, cz+ph/2+.03), .004); [p.box("black", sx+.02, y+.006, cz+q*(ph/2+.034), .045, .036, .012, .002) for q in (-1, 1)]
        with p.part("Stylus", (sx+.02, y+.034, cz+.02), script="sway.gd", axis=(1, 0, 0), degrees=3.0, period=.7): p.box("black", 0, -.006, 0, .034, .016, .03, .003); p.rod("nickel", (-.01, -.004, 0), (-.020, -.0185, 0), r=.0014, seg=8)
        im = strip(ph, .030, 8, 0, 1, .2, 3600, mid=.5, fmt=lambda v: f"{v:.0f}"); im = im.rotate(-90, expand=True) if False else im
        with p.at(-pw/2-.006, y+.0136, cz, ry=-90): flat(p, im, 0, 0, 0, ph, .030, lift=.0002)
        for i, (t, q) in enumerate((("LEVEL", 20), ("CONTRAST", -40), ("BAND", 60), ("PAPER", 0))):
            x = -.33+i*.115
            with p.at(x, y, -.055, rx=-90): p.knob(0, 0, 0, .017, q)
            im = plate(t, .011, fg=INK, bg=(206, 197, 172)); flat(p, im, x, y, -.020, im.mw, im.mh)
        pencil(p, .25, y, -.06, 8); im = plate("KILOCYCLES", .009); flat(p, im, -pw/2, y+.0101, cz+ph/2+.018, im.mw, im.mh)
    with p.at(0, .985, -(D/2-.13)+.0005): p.box("cream", 0, .012, 0, W-.05, .195, .010, .004); p.dial(A.meter("INPUT", "VU", -20, 3, 4, .06), -.32, .11, .0055, .056, 8); p.box("cloth", .24, .03, .002, .34, .155, .008, .003); [p.box("nickel", .24, .04+i*.028, .007, .33, .004, .003, .001) for i in range(5)]; im = plate("SOUND SPECTROGRAPH", .017, f="serif", bg=(176, 146, 88), fg=(44, 32, 18)); p.art(im, -.06, .13, .0062, im.mw, im.mh); p.lamp(-.06, .065, .0055)
    p.node("Player", "AudioStreamPlayer3D", (.24, 1.1, -.1), stream=Raw(p.e("AudioStream", RES+"audio/whistlers.ogg")), autoplay=True, unit_size=2.5, max_distance=14.0, volume_db=-3.0)
    p.omni("DeckGlow", (.05, 1.12, .10), .12, .7); p.col(0, 0, 0, W, .9, D); p.col(0, .9, -.24, W, .30, .14); return p.finish()

def club_chair(p):
    """deep leather club chair facing +z, 0.92 wide"""
    for x in (-.34, .34):
        for z in (-.34, .34): p.cyl("mahogv", (x, 0, z), (x, .09, z), .018, .026)
    p.box("leather", 0, .08, 0, .80, .20, .80, .03)
    for s in (-1, 1):
        p.soft("leather", s*.37, .09, .03, .21, .43, .84, 7); p.cyl("leather", (s*.375, .50, -.36), (s*.375, .50, .44), .105, seg=36, bev=.02); p.ring("brass", .088, .003, (s*.375, .50, .4405), (0, 0, 1), seg=36)
    with p.at(0, .26, -.30, rx=-13): p.soft("leather", 0, -.06, -.06, .84, .74, .20, 6); p.cyl("leather", (-.40, .62, -.04), (.40, .62, -.04), .10, seg=36, bev=.03); p.soft("leather", 0, .09, .07, .55, .50, .15, 4)
    p.soft("leather", 0, .245, .10, .54, .19, .66, 5); p.tube("leather", [(-.25, .345, .42), (.25, .345, .42)], .006)
def listening_chair():
    p = Prop("listening_chair", "The one chair: a deep leather club chair on a worn red rug, navy throw over the arm, a side table with coffee, headphones, a notebook and one lamp, slippers under the edge. Faces +Z: turn it to the glass.", "Listening room, fourth terrace")
    rg = Image.open(H/"src/rug.png").convert("RGB"); a = np.asarray(rg.resize((1500, 1000), Image.LANCZOS)).astype(float); g_ = a.mean(2, keepdims=True); a = (a*.72+g_*.28)*.66; rg = Image.fromarray(a.clip(0, 255).astype("uint8")); RW, RD = 2.25, 1.5
    p.box("cloth", .1, 0, .38, RW, .009, RD, .003); flat(p, rg, .1, .009, .38, RW-.01, RD-.01); g = np.random.default_rng(2)
    for s in (-1, 1):
        for i in range(90): z = .38-RD/2+RD*(i+.5)/90; p.cyl("oat", (.1+s*RW/2, .005, z), (.1+s*(RW/2+.045), .003, z+g.normal(0, .007)), .0035, .002, seg=5, bev=0)
    with p.at(0, .009, 0):
        club_chair(p)
        # throw over the left arm
        u = np.linspace(-1, 1, 24); prof = [(-.245, .26), (-.247, .38)]+[(-.375+.124*math.cos(a), .50+.124*math.sin(a)) for a in np.linspace(0, math.pi, 13)]+[(-.502, .36), (-.505, .22), (-.508, .10)]; Q = [[(x+(.004+.004*math.sin(k*9+y*8))*(1 if x > -.3 else -1 if x < -.45 else 0), y+.006*(1+math.sin(k*5)), .14+k*.21+.02*math.sin(y*9)) for k in u] for x, y in prof]; p.grid("navy", Q, two="navy"); [p.cyl("oat", (-.512, .10+.006*(1+math.sin(k*5)), .14+k*.21+.02*math.sin(.9)), (-.516, .055, .14+k*.215), .003, .0015, seg=5, bev=0) for k in u]
        with p.at(.14, .0, .78, ry=18):    # slippers
            for s in (-1, 1): 
                with p.at(s*.06, 0, s*.012, ry=s*6): p.soft("leather", 0, 0, 0, .09, .016, .26, 3); p.soft("navy", 0, .008, .05, .092, .065, .155, 2.6)
        with p.at(.76, 0, .10):
            p.cyl("mahog", (0, 0, 0), (0, .02, 0), .15, .14, seg=44); p.lathe("mahogv", [(0, .02), (.05, .02), (.03, .06), (.022, .2), (.028, .36), (.02, .46), (.05, .52), (0, .52)], 28); p.cyl("mahog", (0, .52, 0), (0, .545, 0), .25, seg=64, bev=.006); y = .545
            cup(p, .10, y, .12); p.ring("leather", .038, .0015, (-.02, y+.0004, .16)) if False else None
            with p.at(-.09, y+.034, .10, rx=-90, rz=-35): headphones(p)
            bk = A.note("They all end on E flat.\n620 cycles, near enough.\nAll of them. Every night.\n\nIt is only the filter.\nIt is only the filter.", .13, .18, .0155); 
            with p.at(-.13, y, -.06, ry=24): p.box("green", 0, 0, 0, .14, .014, .19, .002); flat(p, bk, 0, .014, 0, .13, .18)
            p.note("Book", "They all end on E flat. 620 cycles, near enough.\nAll of them. Every night.\n\nIt is only the filter.\nIt is only the filter.", -.13, y+.02, -.06, .15, .05, .2)
            p.node("Lamp", None, (.09, y, -.10), ry=-150, inst="res://places/armillary/parts/lamps/desk_brass.tscn")
            p.col(0, 0, 0, .46, .56, .46)
    p.col(0, 0, 0, .94, .62, .86); return p.finish()

# ------------------------------------------------------------------ the score
FL = {"E♭8": 99+12, "B♭7": 106, "G7": 103, "E♭7": 99, "B♭6": 94, "G6": 91, "E♭6": 87, "B♭5": 82, "G5": 79, "E♭5": 75}
hz = lambda m: 440*2**((m-69)/12)
def roll_sheet(t0, t1, w, h, tag, k=2000):
    R_ = spec(); W_ = R_.width; a = np.asarray(R_); i0, i1 = int(t0/48*W_), int(t1/48*W_); im = Image.fromarray(a[:, i0:i1]).resize((int(w*k), int(h*.86*k)), Image.LANCZOS); S = Image.new("RGB", (int(w*k), int(h*k)), (186, 177, 152)); S.paste(im, (0, int(h*.07*k))); S = Image.fromarray((np.asarray(S)*1.0).clip(0, 255).astype("uint8")); d = ImageDraw.Draw(S); X = lambda t: (t-t0)/(t1-t0)*S.width; Y = lambda f: h*.07*k+(8000-f)/7940*h*.86*k; red = (168, 26, 18); blue = (36, 52, 110); px = h*k*.055
    for f in (2000, 4000, 6000): d.line([(0, Y(f)), (14, Y(f))], fill=INK, width=3); text(d, (20, Y(f)), f"{f//1000}", font("sans", px*.6), a="lm")
    for j, e in enumerate(EV):
        if not t0-.5 < e["t"] < t1-1.5: continue
        D = e["D"]; pts = [(X(e["t"]+D/math.sqrt(f)), Y(f)) for f in np.geomspace(7600, 640, 60)]; last = 0
        d.line([(x+13, y-5) for x, y in pts], fill=blue, width=3)
        for nm, m in FL.items():
            x, y = X(e["t"]+D/math.sqrt(hz(m))), Y(hz(m))
            if not 0 < x < S.width-20: continue
            if x-last > px*1.15 or nm == "E♭5": d.ellipse([x-6, y-6, x+6, y+6], outline=red, width=4); d.text((x+px*.55, y-px*.42), nm[:-1], font=font("music", px*1.25), fill=red, anchor="lm") if False else d.text((x+18, y-px*.35), nm, font=font("sans", px*.72), fill=red, anchor="lm"); last = x
        xt = X(e["t"]); d.line([(xt, h*k*.05), (xt, h*k*.95)], fill=(120, 110, 96), width=2); d.ellipse([xt-px*.5, h*k*.94-px*.5, xt+px*.5, h*k*.94+px*.5], outline=blue, width=4); text(d, (xt, h*k*.94), str(j+1), font("hand", px*1.0), blue)
        xe = X(e["t"]+D/math.sqrt(620)); ye = Y(622); 0 < xe < S.width and d.ellipse([xe-px*.9, ye-px*.7, xe+px*.9, ye+px*.7], outline=red, width=4)
    d.text((S.width*.985, h*k*.055), tag, font=font("hand", px*1.3), fill=PENCIL, anchor="rt"); return S
def score_sheet(kind, w, h, k=2300):
    im = paper(w, h, (212, 203, 178), k); PENCIL = (44, 42, 48); d = ImageDraw.Draw(im); W_, H_ = im.size; g = w*k*.0125; hand = lambda x, y, t, s=1.0, c=PENCIL, a="la": d.text((x*W_, y*H_), t, font=font("hand", g*3.0*s), fill=c, anchor=a); red = (168, 26, 18); rows = 5; y = H_*.13; P_ = lambda m: int(round(m))
    hand(.06, .025, {"gliss": "Strikes 1 – 8.   Each one falls two octaves every time the time doubles.", "tune": "Pitch one second after the stroke, three octaves down.", "harm": "with a left hand under it"}[kind], .95)
    if kind == "gliss":
        for r in range(4):
            y0 = H_*(.17+r*.205); G = g*1.7; staff(d, W_*.05, W_*.95, y0, G, (70, 67, 66)); clefs(d, W_*.055, y0, G, c=PENCIL)
            for q in range(2):
                e = EV[r*2+q]; x0 = W_*(.20+.40*q); pts = []
                for i, m in enumerate((94, 91, 87, 82, 79, 75)):     # written an octave lower than it sounds
                    tau = e["D"]/math.sqrt(hz(m)); x = x0+W_*.34*(tau-e["D"]/math.sqrt(hz(94)))/2.0*1.3; s, ac = A.place(m-12); ny = y0+4*G-(s-(STEP_E))*G/2; pts.append((x, ny)); A.nhead(d, x, y0+4*G, G, m-12, .25 if i < 5 else 2, c=PENCIL, stem=i == 5)
                d.line([(x+G*.2, yy-G*1.6) for x, yy in pts], fill=red, width=max(2, int(G*.12))); text(d, (x0-G*1.4, y0-G*2.2), f"{r*2+q+1}", font("hand", g*3), (36, 52, 110)); d.line([(W_*(.575+.375*q), y0), (W_*(.575+.375*q), y0+4*G)], fill=PENCIL, width=3)
        hand(.95, .955, "all settle on E♭.  a glissando, not a scale".replace("♭", " flat"), 1.0, red, "ra")
    else:
        mel = [midi(e["D"]**2)-36 for e in EV]; gaps = [b["t"]-a["t"] for a, b in zip(EV, EV[1:])]+[11.5]; dur = [1 if q < 4.5 else 2 if q < 9 else 4 for q in gaps]
        for r in range(3 if kind == "tune" else 2):
            G = g*(1.7 if kind == "tune" else 1.45); y0 = H_*(.19+r*(.27 if kind == "tune" else .40)); staff(d, W_*.05, W_*.95, y0, G, (70, 67, 66)); clefs(d, W_*.055, y0, G, c=PENCIL); sh = (0, 0, 3)[r]
            if kind == "harm": yb = y0+G*9; staff(d, W_*.05, W_*.95, yb, G, (70, 67, 66)); d.text((W_*.055, yb+G*3.1), A.CLEF["f"], font=font("music", G*3.6), fill=(70, 66, 64), anchor="ls"); d.line([(W_*.05, y0), (W_*.05, yb+4*G)], fill=PENCIL, width=4)
            n0 = 4 if kind == "harm" else 8; seq = list(zip(mel, dur))[r*4:r*4+4] if kind == "harm" else list(zip(mel, dur)); xx = W_*.235
            for j, (m, du) in enumerate(seq):
                adv = W_*.72/(sum((1+.35*q) for _, q in seq))*(1+.35*du); mm = round(m)+sh if r == 2 else round(m); A.nhead(d, xx, y0+4*G, G, mm, du, c=PENCIL)
                if kind == "harm": [A.nhead(d, xx, yb+4*G, G, b, 2, c=PENCIL, clef="f", stem=False) for b in ((51, 58), (48, 55), (44, 56), (46, 53))[j]]
                xx += adv
                if j % 2 == 1: d.line([(xx-adv*.42, y0), (xx-adv*.42, (yb if kind == "harm" else y0)+4*G)], fill=PENCIL, width=3)
            if kind == "tune": hand(.06, .19+r*.27-.065, ("as measured", "again, nearest in E flat", "up a third?  no.")[r], .85, red if r == 2 else PENCIL)
            if kind == "tune" and r == 2: [d.line([(W_*.18, y0+G*a), (W_*.93, y0+G*b)], fill=PENCIL, width=7) for a, b in ((-1, 5), (5.4, -.6))]
        if kind == "tune": hand(.95, .955, "it nearly is one", 1.15, (36, 52, 110), "ra")
    return im
STEP_E = A.STEP["E"]+28
def harmonium(p):
    W, D = 1.16, .42; yk = .70
    p.box("mahog", 0, 0, -.02, W-.06, .05, D-.06); p.box("mahogv", 0, .05, -.03, W-.05, .60, D-.06, .004); [p.box("mahogv", s*(W/2-.02), 0, .0, .04, .94, D, .006) for s in (-1, 1)]; p.box("mahog", 0, .05, D/2-.065, W-.10, .05, .02, .003)
    p.prism("mahog", [(-.40, .13), (.40, .13), (.40, .60), (-.40, .60)], D/2-.062, D/2-.050, hole=[(-.35, .17), (.35, .17), (.35, .56), (-.35, .56)]); p.box("cloth", 0, .17, D/2-.062, .70, .39, .004, 0)
    p.box("mahog", 0, .65, .0, W-.08, .045, D-.01, .004); p.box("mahog", 0, .94, -.10, W+.02, .025, D-.18, .006)
    nw = 29; kw = (W-.16)/nw; x0 = -(W-.16)/2
    for i in range(nw): p.box("ivory", x0+kw*(i+.5), yk, .11-.0, kw-.0012, .018, .145, .0015)
    for i in range(nw-1):
        if (i+3) % 7 in (0, 1, 3, 4, 5): p.box("black", x0+kw*(i+1), yk+.012, .078, kw*.55, .020, .090, .002)
    p.box("felt", 0, yk+.014, .033, W-.10, .012, .006, 0); p.box("mahog", 0, yk-.002, .192, W-.08, .022, .018, .003); p.box("mahog", 0, yk+.0, .0, W-.08, .24, .05, .003); g_ = ["Diapason 8", "Flute 4", "Dulcet", "Vox", "Bourdon 16", "Swell"]
    for i, t in enumerate(g_):
        x = -.40+i*.16; out = .020 if i in (0, 3) else 0; p.cyl("black", (x, yk+.165, .025), (x, yk+.165, .060+out), .007); p.cyl("black", (x, yk+.165, .058+out), (x, yk+.165, .072+out), .021, seg=32); im = Image.new("RGB", (200, 200), (226, 219, 196)); dd = ImageDraw.Draw(im); [text(dd, (100, 78+44*q), l, font("serif", 46)) for q, l in enumerate(t.split(" "))]; p.disc(im, x, yk+.165, .0725+out, .017)
    with p.at(0, yk+.235, .02, rx=-76): p.box("mahog", 0, 0, 0, W-.085, .20, .016, .003)        # the lid, folded back against the case top
    for s in (-1, 1):
        with p.at(s*.13, .065, D/2-.02, rx=-24): p.box("mahog", 0, 0, 0, .21, .24, .018, .003); p.box("rubber", 0, .02, .0095, .18, .20, .003, .001); [p.box("brass", 0, y, .0115, .18, .006, .002, 0) for y in (.03, .205)]
    # music desk on top
    with p.at(0, .965, -.06, rx=-16): p.box("mahog", 0, 0, 0, .74, .26, .012, .003); p.box("mahog", 0, 0, .022, .74, .012, .035, .003)
    p.col(0, 0, 0, W, .96, D)
def whistler_score():
    p = Prop("whistler_score", "Looking for the tune: spectrograph rolls marked up like music, the same whistlers set on staves in pencil, a melody made from the pitch one second after each stroke, and a harmonium with its lid up to try it on. One roll runs off the desk and across the floor. The notation is computed from audio/whistlers.ogg's own strokes.", "Listening room, against a wall")
    with p.at(0, 0, .04): harmonium(p)
    bz = -.19; BW, BH, by = 1.80, 1.02, 1.64; p.box("cork", 0, by-BH/2, bz-.012, BW, BH, .014, .002)
    for s in (-1, 1): p.box("oakv", s*(BW/2+.012), by-BH/2-.025, bz-.008, .03, BH+.05, .03, .004); p.box("oak", 0, by+s*(BH/2+.012)-.015, bz-.008, BW, .03, .03, .004)
    z = bz+.004; g = np.random.default_rng(5)
    def pin(x, y, m="brass"): p.cyl(m, (x, y, z), (x, y, z+.008), .0055, seg=14)
    def up(im, x, y, w, h, rz=0, dz=0, c=.006, pins=((-1, 1), (1, 1))):
        with p.at(x, y, z+dz, rz=rz):
            p.sheet(im, [[(u*w/2, -v*h/2, .0008+c*max(0, v)**2*(.5+.5*abs(u))) for u in np.linspace(-1, 1, 7)] for v in np.linspace(-1, 1, 7)], back=None); [p.cyl("brass" if (a+b) else "red", (a*(w/2-.012), b*(h/2-.010), 0), (a*(w/2-.012), b*(h/2-.010), .008), .0055, seg=14) for a, b in pins]
    up(roll_sheet(0, 24, 1.62, .33, "31 xii.  before midnight"), .02, 1.945, 1.62, .33, .5); up(roll_sheet(24, 42, .86, .30, "31 xii.  after"), -.43, 1.60, .86, .30, -1.0)
    sg = score_sheet("gliss", .46, .50); up(sg, .27, 1.50, .46, .50, 1.0, .0015); up(score_sheet("tune", .36, .48), .695, 1.49, .36, .48, -1.8, .003)
    up(A.note("3 → 6   same again, lower\n\nD:  62 74 58 66\n      80 62 70 54\n\nnot a row. Not primes.\nNot the date.", .17, .17, .0155), -.76, 1.31, .17, .17, 2, .001); up(A.note("Whoever is calling has\nonly the one word, and\nsays it from the far side\nof the world.\n\n(Lightning. It is lightning.)", .22, .15, .0162, bg=(226, 212, 160)), -.50, 1.31, .22, .15, -3, .002)
    up(Image.fromarray(np.asarray(photo("summit_b", .20, .14, 2200))), -.235, 1.30, .20, .14, 4, .001)
    p.tube("red", [(-.60, 1.69, z+.011), (-.30, 1.655, z+.016), (.085, 1.665, z+.013)], .0011, 5)        # thread from a whistler to its staff
    # on the desk: working sheet, and a roll that runs over the keys to the floor
    with p.at(0, .965, -.02, rx=-16): hs = score_sheet("harm", .30, .235); p.sheet(hs, [[(.15+u*.15, .130-v*.1175, .0108+.004*u*u*(v < 0)) for u in np.linspace(-1, 1, 5)] for v in (-1, 0, 1)], back=None); ts = score_sheet("tune", .24, .235); p.sheet(ts, [[(-.17+u*.12, .130-v*.1175, .0102) for u in (-1, 0, 1)] for v in (-1, 1)], back=None)
    rs = roll_sheet(8, 30, 1.5, .24, "29 xii", 1500).rotate(-90, expand=True); path = P([(0, .905, .00), (0, .92, .06), (0, .84, .15), (0, .752, .19), (0, .735, .245), (0, .62, .285), (0, .35, .30), (0, .10, .32), (0, .012, .39), (0, .007, .50), (0, .010, .66), (0, .02, .75), (0, .008, .85)]); Z = np.vstack([2*path[0]-path[1], path, 2*path[-1]-path[-2]]); Q = []
    for i in range(1, len(Z)-2):
        for t in np.linspace(0, 1, 5, endpoint=False): a, b, c, d = Z[i-1:i+3]; Q.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    Q = P(Q); p.sheet(rs, [[q+P([.34+.12*u+.10*max(0, i/len(Q)-.55), 0, 0]) for u in (-1, 0, 1)] for i, q in enumerate(Q)]); e = Q[-1]; p.cyl("paper", (.34+.045-.12, .034, e[2]+.02), (.34+.045+.12, .034, e[2]+.02), .032, seg=32, bev=0)
    with p.at(-.36, .965, .02-.06): cup(p, -.14, 0, .05); [pencil(p, .0+i*.004, 0, .075+i*.011, 4+i*9, .17-.03*i, ("green", "red", "navy")[i]) for i in range(3)]
    with p.at(-.16, 0, .66, ry=8): p.box("mahog", 0, .44, 0, .52, .03, .32, .005); p.soft("felt", 0, .465, 0, .50, .045, .30, 5); [p.box("mahogv", a*.22, 0, b*.12, .04, .44, .04, .004) for a in (-1, 1) for b in (-1, 1)]; [p.box("mahog", 0, .36, b*.12, .40, .08, .02, .002) for b in (-1, 1)]
    p.col(-.16, 0, .66, .52, .5, .32, 8)
    for s in (-1, 1):       # candle-bracket lamps are wrong for 1950: two small shaded picture lights
        p.tube("brass", [(s*.45, by+BH/2+.02, bz), (s*.45, by+BH/2+.10, bz+.05), (s*.45, by+BH/2+.09, bz+.18)], .006); p.cyl("brass", (s*.45-.14, by+BH/2+.075, bz+.19), (s*.45+.14, by+BH/2+.075, bz+.19), .024, seg=28); p.box("warm", s*.45, by+BH/2+.049, bz+.19, .25, .004, .02, 0)
        p.node("BoardLight"+"LR"[s > 0], "SpotLight3D", (s*.45, by+BH/2+.05, bz+.24), rx=-72, light_color=Raw("Color(1, 0.86, 0.68, 1)"), light_energy=1.3, spot_range=2.0, spot_angle=66.0, spot_attenuation=.5, shadow_enabled=False)
    p.note("Score", "Strikes 1 to 8. Each falls two octaves every time the time doubles; all settle on E flat.\n\nPitch one second after the stroke, three octaves down: it nearly is a tune.", .28, 1.58, bz+.02, .46, .36, .03); p.note("Word", "Whoever is calling has only the one word,\nand says it from the far side of the world.\n\n(Lightning. It is lightning.)", -.5, 1.31, bz+.02, .23, .16, .03)
    return p.finish()

def whistler_globe():
    p = Prop("whistler_globe", "Globe on a mahogany stand with brass wires bent along the Earth's field: each joins a lightning stroke in the south (red pin) to where its whistler comes down. Paper tags give the travel time. The arcs are true dipole lines. Table-top, 0.9 m across the wires.", "Listening room, Chart loft")
    Wd, Hg = 2400, 1200; im = Image.new("RGB", (Wd, Hg), (154, 170, 158)); d = ImageDraw.Draw(im); X = lambda lo: (lo+180)/360*Wd; Y = lambda la: (90-la)/180*Hg
    for i in range(0, 360, 15): d.line([(X(i-180), 0), (X(i-180), Hg)], fill=(128, 146, 136), width=2)
    for i in range(-75, 90, 15): d.line([(0, Y(i)), (Wd, Y(i))], fill=(128, 146, 136), width=4 if i == 0 else 2)
    for f in json.loads((H/"src/land.geojson").read_text())["features"]:
        ge = f["geometry"]; PP = [ge["coordinates"]] if ge["type"] == "Polygon" else ge["coordinates"]
        for poly in PP: q = [(X(a), Y(b)) for a, b in poly[0]]; av = sum(b for a, b in poly[0])/len(poly[0]); c = (224, 220, 206) if (av < -65 or av > 72) else (206, 184, 138); d.polygon(q, fill=c, outline=(96, 76, 52)); d.line(q+q[:1], fill=(96, 76, 52), width=3)
    im = Image.fromarray((np.asarray(im)*np.random.default_rng(1).normal(1, .015, (Hg, Wd, 1))).clip(0, 255).astype("uint8")); r = .15; cy = .36
    p.lathe("mahog", [(0, 0), (.15, 0), (.155, .008), (.15, .025), (.10, .035), (.03, .06), (.022, .12), (.028, .15), (.02, cy-r-.035), (0, cy-r-.035)], 56); p.cyl("brass", (0, cy-r-.035, 0), (0, cy-r+.002, 0), .008)
    with p.at(0, cy, 0, rz=0):
        la = np.radians(np.linspace(90, -90, 41)); lo = np.radians(np.linspace(-180, 180, 73)); pt = lambda a, o, R_: P([R_*math.cos(a)*math.sin(o), R_*math.sin(a), R_*math.cos(a)*math.cos(o)])
        with p.at(ry=75):
            G = np.array([[pt(a, o, r) for o in lo] for a in la]); p.imgs.append(im); p.grid("art#0", G, uv=np.stack(np.meshgrid(np.linspace(0, 1, 73), np.linspace(0, 1, 41)), 2), N=G/r); p.cyl("brass", (0, r, 0), (0, r+.02, 0), .006)
            with p.part("Wires", cast_shadow=0):
             for lon, L, t in ((-75, 1.55, "0.7 s"), (-62, 2.0, "1.1 s"), (-88, 2.5, "1.6 s"), (20, 1.8, "0.9 s"), (-50, 2.9, "2.2 s")):
                lm = math.acos(1/math.sqrt(L)); o = math.radians(lon); arc = [pt(a, o, r*L*math.cos(a)**2) for a in np.linspace(-lm, lm, 25)]; p.tube("brass", arc, .0016, 8, False); p.ball("red", tuple(arc[0]), .0055); p.cyl("nickel", tuple(arc[-1]*.995), tuple(arc[-1]*1.03), .003)
                m = arc[15]
                with p.at(*m, ry=lon+0):
                    tg = tag(t, .050, .024); p.tube("cotton", [(0, 0, 0), (0, -.02, .002)], .0006, 5); p.art(tg, 0, -.032, .002, .050, .024, back="paper")
    return p.finish()
if __name__ == "__main__": run([receiver_bank, horn_speaker, cabinet_speaker, tape_machine, reel_shelves, spectrograph, listening_chair, whistler_score, whistler_globe])
