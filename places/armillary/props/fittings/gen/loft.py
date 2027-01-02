"""Chart loft: etching press, engraving bench, deep sink with draining rack, light table."""
from base import *
def proofing_press():
    p = Prop("proofing_press", "Etching press for proofs, star-wheel driven, with a copper plate coming off the rollers and its proof half lifted.", "Chart loft, floor 3, 0.7 m clear at each end of the bed")
    BY = .84; ZF = .33
    for s in (-1, 1):
        z0 = s*ZF; 
        for a, b in (((-.34, .0), (-.10, .62)), ((.34, .0), (.10, .62))):
            sg = -1 if a[0] < 0 else 1; p.prism("green", [(a[0]-.05*sg*0-.05, 0), (a[0]+.05, 0), (b[0]+.055, .62), (b[0]-.055, .62)], z0-.022, z0+.022); p.box("green", a[0], 0, z0, .17, .035, .10, .006); p.cyl("steel", (a[0]-.055, .035, z0), (a[0]-.055, .047, z0), .011, seg=6); p.cyl("steel", (a[0]+.055, .035, z0), (a[0]+.055, .047, z0), .011, seg=6)
        p.box("green", 0, .28, z0, .50, .045, .036, .005)
        t = np.linspace(0, np.pi, 15); out = [(-.155, .60), (.155, .60), (.155, 1.17)]+[(.155*math.cos(q), 1.17+.07*math.sin(q)) for q in t[1:-1]]+[(-.155, 1.17)]; p.prism("green", out, z0-.03, z0+.03)
        p.box("steel", 0, .70, z0+s*.031, .12, .40, .006, .002); p.cyl("brass", (0, BY-.095, z0), (0, BY-.095, z0+s*.05), .045); p.cyl("brass", (0, BY+.095, z0), (0, BY+.095, z0+s*.05), .040)
        p.cyl("steel", (0, 1.20, z0), (0, 1.40, z0), .017); p.ring("steel", .0175, .0016, (0, 1.30, z0)); p.ring("steel", .0175, .0016, (0, 1.32, z0)); p.ring("steel", .0175, .0016, (0, 1.34, z0)); p.cyl("brass", (0, 1.235, z0), (0, 1.262, z0), .034); p.cyl("steel", (-.11, 1.385, z0), (.11, 1.385, z0), .009); p.ball("black", (-.115, 1.385, z0), .017); p.ball("black", (.115, 1.385, z0), .017)
        im = circle(.045, 60, 10, lambda i: str(i//10), 3600, SILVER, 5, .11)
        with p.at(0, 1.2415, z0, rx=-90): p.disc(im, 0, 0, .022, .044)
    for x in (-.31, .31): p.cyl("steel", (x, .16, -ZF), (x, .16, ZF), .016)
    p.cyl("steel", (0, BY-.095, -ZF), (0, BY-.095, ZF), .092, seg=44); p.cyl("steel", (0, BY+.092, -ZF), (0, BY+.092, ZF), .068, seg=44)
    nm = brass("PROOFS", .2, .05, .026, "one pull in three is right"); p.box("brass", 0, 1.085, ZF+.031, .2, .05, .002, .001); p.art(nm, 0, 1.11, ZF+.0336, .2, .05, "engr")
    # bed running left to right, drawn toward the right
    X = .12; p.box("steel", X, BY-.003, 0, 1.28, .018, .50, .002)
    for s in (-1, 1): p.box("green", X+s*.62, BY-.03, 0, .03, .05, .52, .004)
    T = BY+.015
    # blankets: over the plate under the roller, thrown back over the top on the left
    for k, m in ((0, "knit"), (1, "sheet"), (2, "oat")):
        r = .073+.006*k; th = np.linspace(-np.pi/2, np.pi*.62, 16); path = [(.10+.02*k, T+.004+.005*k)]+[(-r*math.cos(t) if False else -math.cos(t)*0-r*math.cos(t), BY+.095+r*math.sin(t)) for t in th]+[(.05+.14+.03*k, BY+.17-.02*k), (.22+.03*k, BY+.075+.012*k)]
        w = .205-.006*k; p.grid(m, [[(x, y, z) for z in (w, -w)] for x, y in path], two=True)
    # copper plate and the proof
    cop = lineart(.30, .22, 4, 2200, (150, 92, 62), (70, 36, 26), 22); p.box("copper", .46, T, 0, .30, .0022, .22, .0008); flat(p, cop.transpose(Image.FLIP_LEFT_RIGHT), .46, T+.002, 0, .30, .22, 0, "art", .0005)
    pr = lineart(.30, .22, 4, 2200, (228, 221, 204), (38, 35, 42), 22); sh = paper(.40, .31, (226, 219, 202), 2200); sh.paste(pr, (int(.05*2200), int(.045*2200)))
    u = np.linspace(0, 1, 16); P_ = [(.335+.17*t, T+.006+.20*t**2.3) for t in u]; L = .155
    p.sheet(sh, [[(.655-.40*(1-q)*(1-.10*(1-q))*1.0, T+.005+.19*(1-q)**2.4, zz) for q in u] for zz in (-L, L)], "art", "paper")
    # the star wheel in front
    zW = ZF+.135; p.cyl("steel", (0, BY-.095, ZF), (0, BY-.095, zW+.03), .019); p.cyl("iron", (0, BY-.095, zW-.03), (0, BY-.095, zW+.03), .052); R_ = .46
    for i in range(6):
        a = i*math.pi/3+.26; c, s = math.cos(a), math.sin(a); q = lambda r: (r*c, BY-.095+r*s, zW); p.cyl("iron", q(.045), q(R_*.72), .0125, .0105, seg=12); p.cyl("brass", q(R_*.71), q(R_*.735), .0135); p.cyl("oakv", q(R_*.735), q(R_*1.0), .0125, .0165, seg=14); p.ball("oakv", q(R_), .0165, seg=14)
    p.ring("iron", R_*.52, .009, (0, BY-.095, zW), (0, 0, 1))
    # lower shelf with ink, dabber, tarlatan, stack of damp paper
    p.box("oak", 0, .17, 0, .66, .022, .52, .003)
    for i, (x, m) in enumerate(((-.22, "dark"), (-.12, "dark"), (-.02, "grey"))): p.cyl(m, (x, .192, .10), (x, .262, .10), .043); p.cyl("steel", (x, .262, .10), (x, .270, .10), .044); lab(p, ["BLACK", "SEPIA", "INDIGO"][i], x, .225, .1432, .017, "serif", INK, CREAM)
    p.box("slate", .18, .192, .08, .22, .014, .24, .002); p.soft("ink", .18, .205, .10, .13, .004, .10, 3); p.cyl("leather", (.15, .206, .05), (.15, .245, .05), .034, .026); p.cyl("oakv", (.15, .245, .05), (.15, .33, .05), .012, .017); p.soft("canvas", -.14, .192, -.12, .24, .07, .17, 2.6)
    p.col(0, 0, 0, .8, 1.42, .72); p.col(.12, .8, 0, 1.3, .08, .52); return finish(p)
def engraving_bench():
    p = Prop("engraving_bench", "Engraver's bench: copper plate on a sandbag, burins, and a globe of water that gathers the lamp into one bright spot.", "Chart loft, floor 3, facing a wall or a window"); W, D, T = 1.25, .62, .80
    table(p, W, D, T, "oak", .06, .11, .032); p.box("leather", 0, T, .06, .62, .004, .44, .001); p.box("oak", 0, T, -D/2+.012, W, .07, .02, .003); [p.box("oak", s*(W/2-.01), T, -.12, .02, .05, .36, .003) for s in (-1, 1)]
    p.soft("hide", 0, T+.003, .07, .25, .062, .25, 2.3, .1)                                                # sandbag
    im = lineart(.27, .19, 9, 2600, (176, 108, 72), (62, 32, 24), 24); d = ImageDraw.Draw(im); hw, hh = im.size; d.rectangle([hw*.60, hh*.07, hw*.94, hh*.93], fill=(182, 113, 76)); [d.line([(hw*.61+k*hw*.03, hh*.55), (hw*.62+k*hw*.03, hh*(.55-.12*math.sin(k*.5)))], fill=(120, 70, 48), width=1) for k in range(10)]; a = np.asarray(im).astype(float)*np.random.default_rng(1).normal(1, .015, (im.height, im.width, 1)); im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    with p.at(0, T+.071, .07, rx=7, ry=-9, rz=0): p.box("copper", 0, 0, 0, .27, .0024, .19, .0008); flat(p, im, 0, .0024, 0, .27, .19, mat="engr")
    def burin(x, y, z, ry, L=.105, rx=0):
        with p.at(x, y, z, ry=ry, rx=rx): p.cyl("steel", (0, .006, 0), (0, .006, -L), .0021, .0019, seg=4, bev=0); p.cyl("brass", (0, .008, 0), (0, .008, .008), .0055)
        with p.at(x, y, z, ry=ry, rx=rx):
            with p.at(0, .010, .006, rx=90): p.lathe("mahogv", [(0, 0), (.0055, 0), (.0065, .018), (.012, .034), (.0135, .046), (.009, .054), (0, .056)], 16)
    burin(.085, T+.079, .07, 64)
    with p.at(-.36, T, .09, ry=14):                                              # rack of them
        p.box("oak", 0, 0, 0, .26, .018, .10, .003)
        for k in range(7): p.box("void", -.105+.035*k, .0178, -.01, .016, .0006, .08, 0); burin(-.105+.035*k, .014, .022, 0, .085+.006*(k % 3))
    # globe condenser: lamp, globe of water on a turned stand, paper shade frame
    gx, gz = .27, -.12
    with p.at(gx, T, gz): 
        p.lathe("mahogv", [(0, 0), (.072, 0), (.074, .006), (.055, .018), (.022, .032), (.014, .055), (.02, .075), (.013, .095), (.013, .20), (.03, .218), (.034, .232), (.028, .232), (0, .224)], 36); p.ball("water", (0, .315, 0), .088, seg=36); p.ball("ware", (0, .315, 0), .092, seg=36); p.cyl("ware", (0, .402, 0), (0, .432, 0), .016, .019); p.cyl("cork", (0, .418, 0), (0, .442, 0), .0145, .016)
    with p.at(gx+.20, T, gz-.10):
        p.lathe("brass", [(0, 0), (.06, 0), (.06, .008), (.02, .02), (.009, .035), (.009, .255), (.018, .262), (.018, .285), (0, .287)], 28); p.ball("warm", (0, .315, 0), .030); p.cyl("brass", (0, .28, 0), (0, .292, 0), .017)
        with p.at(.055, .32, -.03, ry=-60): p.sheet(Image.new("RGB", (8, 8), (216, 206, 182)), [[(.095*math.sin(t), y, -.095*math.cos(t)+.06) for t in np.linspace(-1.1, 1.1, 12)] for y in (.10, -.10)], "art", "white")
    d_ = np.array([gx, .315, gz])-np.array([gx+.2, .315, gz-.1]); 
    p.omni("Globe", (gx+.16, T+.34, gz-.04), .42, 1.6); p.node("Gathered", "SpotLight3D", (gx+.02, T+.42, gz+.02), rx=0, **{}) if False else None
    c = np.array([gx, T+.315, gz]); tt = np.array([.0, T+.075, .07]); f = (tt-c)/np.linalg.norm(tt-c); z_ = -f; x_ = np.cross([0, 1, 0], z_); x_ /= np.linalg.norm(x_); y_ = np.cross(z_, x_)
    p.nodes.append('[node name="Gathered" type="SpotLight3D" parent="."]\n'+kit.xf(np.stack([x_, y_, z_], 1), c+f*.1)+'\nlight_color = Color(1, 0.9, 0.74, 1)\nlight_energy = 1.5\nspot_range = 0.9\nspot_angle = 13.0\nspot_angle_attenuation = 0.6\nshadow_enabled = false\n')
    # lens on an arm, oilstone, bottle, burnisher, brush, loupe, reference drawing pinned to the back board
    p.cyl("brass", (-.14, T, -.19), (-.14, T+.02, -.19), .028); p.cyl("brass", (-.14, T, -.19), (-.14, T+.30, -.19), .006); p.tube("brass", [(-.14, T+.29, -.19), (-.12, T+.32, -.10), (-.06, T+.30, -.03)], .005); 
    with p.at(-.03, T+.285, .02, rx=14): p.ring("brass", .055, .005, (0, 0, 0), w=.012); p.cyl("thin", (0, -.003, 0), (0, .003, 0), .053, seg=36)
    with p.at(.42, T, .14, ry=-8): p.box("mahog", 0, 0, 0, .20, .016, .065, .003); p.box("slate", 0, .016, 0, .17, .014, .048, .002); p.cyl("amberg", (.0, .0, -.07), (0, .07, -.07), .019); p.cyl("amberg", (0, .07, -.07), (0, .09, -.07), .008); p.cyl("cork", (0, .088, -.07), (0, .1, -.07), .0085)
    with p.at(-.33, T, -.17): p.cyl("cream", (0, 0, 0), (0, .09, 0), .038); [p.cyl(["oakv", "green", "mahogv", "oakv"][k], (.01*math.cos(k*2), .02, .01*math.sin(k*2)), (.03*math.cos(k*2), .20+.01*k, .03*math.sin(k*2)), .0035, seg=8) for k in range(4)]
    im = note("Sheet 31, east half.\nCut the real ridge first.\nThe other, lighter:\none stroke to three.\n(It wants to be deeper.\nDon't let it.)", .17, .15, .0165); 
    with p.at(-.36, T+.077, -D/2+.03, rx=-10): p.art(im, 0, .066, 0, .17, .15, back="paper"); p.cyl("brass", (0, .134, 0), (0, .134, .005), .005)
    p.soft("sheet", .47, T, .02, .12, .03, .10, 2.5, .2); p.box("iron", 0, 0, .0, .01, .01, .01, 0) if False else None
    # round stool
    with p.at(0, 0, .52): 
        for i in range(3): 
            a = math.radians(30+120*i); p.cyl("oakv", (.17*math.cos(a), 0, .17*math.sin(a)), (.10*math.cos(a), .46, .10*math.sin(a)), .014, .018)
        p.cyl("oak", (0, .46, 0), (0, .49, 0), .17, seg=40); p.ring("oakv", .135, .008, (0, .18, 0)); p.soft("leather", 0, .482, 0, .31, .035, .31, 2.4, .2)
    p.col(0, 0, 0, W, T+.04, D); p.col(0, 0, .52, .32, .5, .32); p.note("PlateNote", "Sheet 31, east half.\n\nCut the real ridge first. The other, lighter: one stroke to three. It wants to be deeper. Don't let it.", -.36, T+.14, -D/2+.05, .2, .18, .06); return finish(p)
def sink_draining():
    p = Prop("sink_draining", "Deep sink and draining board for plates, trays and ink, with three taps: hot, cold and rain.", "Chart loft, floor 3, against a wall (plumbing at the back)"); T = .90; x0 = -.40
    for x in (-.78, -.02, .78):
        for z in (-.22, .22): p.box("green", x, 0, z, .045, T-.30 if x < .1 else T-.05, .045, .003)
    for z in (-.22, .22): p.box("green", 0, .20, z, 1.56, .035, .035, .003)
    for k in range(6): p.box("oak", 0, .235, -.19+.076*k, 1.5, .018, .062, .002)
    # the bowl: real inside
    w, d, h, t = .78, .52, .36, .035; y0 = T-h
    R_ = lambda a, b, r, y, n=6: [(x0+sx*(a/2-r)+r*math.cos(q), y, sz*(b/2-r)+r*math.sin(q)) for sx, sz, q0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in np.radians(np.linspace(q0, q0+90, n))]
    cl = lambda r: r+r[:1]
    for A, fl in (([cl(R_(w-.05, d-.05, .05, y0)), cl(R_(w, d, .05, y0+.05)), cl(R_(w, d, .05, T-.012)), cl(R_(w-.012, d-.012, .05, T))], 1), ([cl(R_(w-.012, d-.012, .05, T)), cl(R_(w-2*t+.012, d-2*t+.012, .05, T)), cl(R_(w-2*t, d-2*t, .05, T-.012)), cl(R_(w-2*t-.03, d-2*t-.03, .07, y0+.07)), cl(R_(w-2*t-.16, d-2*t-.16, .05, y0+.035)), cl(R_(.05, .05, .02, y0+.030))], 1)): p.grid("white", np.array(A), flip=True)
    p.cyl("nickel", (x0, y0+.030, 0), (x0, y0+.034, 0), .034); p.cyl("void", (x0, y0+.034, 0), (x0, y0+.0345, 0), .024)
    # stain that will not wash out: it is the shape of the range
    q = np.linspace(0, 1, 22); rg = np.random.default_rng(6); top = .13+.10*np.exp(-((q-.55)/.2)**2)+.02*np.cumsum(rg.normal(0, .35, 22)); zb = -(d-2*t)/2+.0125
    p.grid("violet", [[(x0-.27+.54*a, y0+.075, zb+.003) for a in q], [(x0-.27+.54*a, y0+.075+b, zb-.0+.003-.012*b/.28) for a, b in zip(q, np.maximum(top, .02))]])
    for x, y in ((-.16, .30), (.10, .31), (.19, .29)): p.box("violet", x0+x, y0+.20, zb-.002, .006, y-.20-.05, .0016, .0004)
    p.tube("brass", [(x0, y0, 0), (x0, y0-.12, 0), (x0+.05, y0-.17, -.05), (x0+.1, y0-.10, -.14), (x0+.1, y0-.08, -.24)], .022)
    # splashback, taps
    p.box("white", 0, T, -.265, 1.62, .42, .025, .004); p.box("oak", 0, T+.42, -.235, 1.64, .024, .11, .003); [p.box("grey", -.81+.1525*k*1.0, T+.005, -.2522, .002, .41, .0006, 0) for k in range(1, 11)]; [p.box("grey", 0, T+.14*k, -.2522, 1.61, .002, .0006, 0) for k in (1, 2)]
    for k, (nm, x, m) in enumerate((("HOT", -.18, "black"), ("COLD", 0, "ivory"), ("RAIN", .18, "brass"))):
        X = x0+x; Y = T+.19; p.cyl("brass", (X, Y, -.253), (X, Y, -.243), .024); p.cyl("brass", (X, Y, -.25), (X, Y, -.19), .012); p.cyl("brass", (X, Y-.012, -.195), (X, Y+.035, -.195), .014); p.tube("brass", [(X, Y, -.19), (X, Y+.01, -.14), (X, Y-.01, -.09), (X, Y-.05, -.085)], .009)
        for a in (0, 90):
            with p.at(X, Y+.045, -.195, ry=a+12*k): p.cyl("brass", (-.03, 0, 0), (.03, 0, 0), .0055); p.ball("brass", (-.03, 0, 0), .008); p.ball("brass", (.03, 0, 0), .008)
        p.cyl(m, (X, Y+.045, -.195), (X, Y+.056, -.195), .013); lab(p, nm, X, Y+.085, -.2518, .019, "rg", INK, (224, 220, 206))
    # draining board and rack
    with p.at(.42, T-.035, 0, rz=2.2):
        p.box("oak", 0, 0, 0, .80, .03, .52, .004); [p.box("dark", 0, .0298, -.2+.05*k, .74, .0008, .006, 0) for k in range(9)]; p.box("oak", 0, .03, -.25, .8, .02, .018, .003)
        for z in (-.13, .13): p.box("oakv", .06, .03, z, .56, .028, .022, .003); [p.cyl("oakv", (-.20+.047*k, .05, z), (-.20+.047*k, .17, z), .0048, seg=8) for k in range(12)]
        gh = Image.open(IH/"art/plate_rack.png") if False else None
        for k, (hh, m) in enumerate(((.30, "plate"), (.30, "plate"), (.24, "plate"), (.34, "tray"))):
            x = -.175+.094*k
            with p.at(x, .058, 0, rz=-7):
                if m == "plate":
                    p.box("thin", 0, 0, 0, .003, hh, .24, .0005); im = lineart(.24, hh, 20+k, 900, (58, 60, 62), (150, 150, 146), 16)
                    with p.at(-.0017, hh/2, 0, ry=-90): p.art(im, 0, 0, 0, .225, hh-.02, "art", None)
                    with p.at(.0017, hh/2, 0, ry=90): p.art(im, 0, 0, 0, .225, hh-.02, "art", None)
                else: p.box("white", 0, 0, 0, .006, hh, .26, .003); [p.box("white", .016, 0 if yy == 0 else hh-.006, 0, .034, .006, .26, .002) for yy in (0, 1)]; [p.box("white", .016, 0, s*.127, .034, hh, .006, .002) for s in (-1, 1)]
        p.cyl("ware", (.33, .03, .10), (.33, .21, .10), .032, seg=28); p.soft("woven", .33, .03, -.10, .11, .05, .07, 3, .2)
    # roller towel, soap, shelf things, notice, trays below
    p.cyl("oakv", (.42, T+.36, -.20), (.78, T+.36, -.20), .014); [p.box("oak", x, T+.32, -.225, .018, .07, .06, .003) for x in (.41, .79)]; ang = np.linspace(np.pi, 0, 9); pth = [(-.20-.016+.0, T+.36-.27)]+[(-.20+.0165*math.cos(a), T+.36+.0165*math.sin(a)) for a in ang]+[(-.178, T+.36-.20), (-.176, T+.36-.30)]; p.grid("sheet", [[(x+.004*math.sin(z*40+x*30), z, y) for x in np.linspace(.46, .73, 12)] for y, z in pth], two=True)
    for k, (x, m, hh) in enumerate(((-.70, "amberg", .16), (-.62, "amberg", .16), (-.53, "ware", .13), (-.44, "ceramic", .10))): p.cyl(m, (x, T+.444, -.235), (x, T+.444+hh, -.235), .032, seg=24); p.cyl(m, (x, T+.444+hh, -.235), (x, T+.444+hh+.03, -.235), .012, .010); p.ball("cork", (x, T+.444+hh+.036, -.235), .012); lab(p, ["NITRIC", "MORDANT", "VARNISH", "GUM"][k], x, T+.444+hh*.5, -.2035, .016, "serif", INK, CREAM)
    im = card("The stain in the basin is ink.\nIt has been scrubbed.\nIt has also moved a little to the left.", .25, .085, .0115, None, "ital"); p.art(im, .12, T+.285, -.2515, .25, .085, back=None); [p.cyl("brass", (.12+s*.115, T+.285, -.2515), (.12+s*.115, T+.285, -.248), .004) for s in (-1, 1)]
    for k in range(3): p.box("white", .36, .254+.035*k, 0, .42-.02*k, .03, .34, .006)
    p.cyl("steel", (-.55, .254, .02), (-.55, .50, .02), .12, .145, seg=32); p.tube("steel", [(-.69, .47, .02), (-.66, .58, .1), (-.55, .60, .14), (-.44, .58, .1), (-.41, .47, .02)], .004)
    p.col(0, 0, -.02, 1.62, T+.02, .54); p.note("StainNotice", "The stain in the basin is ink.\nIt has been scrubbed.\nIt has also moved a little to the left.", .12, T+.285, -.23, .27, .1, .05); return finish(p)
def light_table():
    p = Prop("light_table", "Light table with two sheets on register pins: the measured range and the other one, drawn over each other.", "Chart loft, floor 2 or 3, clear of the brightest pendants"); W, D, T = 1.36, .92, .86
    for sx in (-1, 1):
        for sz in (-1, 1): p.box("grey", sx*(W/2-.05), 0, sz*(D/2-.06), .05, T-.14, .05, .004); p.cyl("brass", (sx*(W/2-.05), 0, sz*(D/2-.06)), (sx*(W/2-.05), .05, sz*(D/2-.06)), .034, .03)
    p.box("grey", 0, .22, 0, W-.1, .03, .03, .003); [p.box("grey", s*(W/2-.05), .22, 0, .03, .03, D-.12, .003) for s in (-1, 1)]
    with p.at(0, T-.15, 0, rx=5):
        p.box("cream", 0, 0, 0, W, .135, D, .008); [p.box("void", -.30+.024*k, .05, D/2, .010, .05, .001, 0) for k in range(7)]
        for s in (-1, 1): p.box("oak", 0, .135, s*(D/2-.03), W, .016, .06, .003); p.box("oak", s*(W/2-.03), .135, 0, .06, .016, D-.12, .003)
        y = .143; p.box("opal", 0, .135, 0, W-.12, .008, D-.12, .001)
        k = 1700; w, h = 1.04, .70; im = Image.new("RGB", (int(w*k), int(h*k)), (236, 226, 200)); d = ImageDraw.Draw(im); Wp, Hp = im.size
        yy, xx = np.mgrid[0:Hp, 0:Wp]/k
        def fld(seed, dx, lowr):
            r = np.random.default_rng(seed); f = np.zeros_like(xx)
            for o in range(1, 6):
                for _ in range(3): a = r.uniform(-.5, .5); q = (xx+dx)*math.cos(a+1.1)*9*1.7**o*.35+yy*math.sin(a+1.1)*9*1.7**o*.35+r.uniform(0, 6); f += (1-np.abs(np.sin(q)))*.55**o/3
            return f+lowr*np.exp(-(((xx-.55-dx)/.24)**2+((yy-.33)/.17)**2))
        a = np.asarray(im).astype(float)
        for f, col, wt in ((fld(3, 0, .55), (44, 52, 66), 1), (fld(3, .035, .72), (158, 54, 36), .8)):
            g = f*26; fr = np.abs(g-np.round(g)); gx, gy = np.gradient(g); ln = np.clip(1.5-fr/np.maximum(np.hypot(gx, gy), .004)/1.1, 0, 1); big = (np.round(g) % 5 == 0); m = ln*np.where(big, .95, .5)*wt; edge = (xx > .05)&(xx < w-.05)&(yy > .05)&(yy < h-.05); a = a*(1-(m*edge)[..., None])+np.array(col)*(m*edge)[..., None]
        im = Image.fromarray(a.astype("uint8")); d = ImageDraw.Draw(im); d.rectangle([Wp*.048, Hp*.07, Wp*.952, Hp*.93], outline=INK, width=3); text(d, (Wp*.05, Hp*.968), "SHEET 31 · in blue-black, as sounded · in red, as charted from the field", font("rgi", .013*k), INK, "lm"); text(d, (Wp*.95, Hp*.968), "1 : 25 000", font("rgi", .013*k), INK, "rm"); text(d, (Wp*.5, Hp*.035), "they agree along the valley and nowhere else", font("hand", .024*k), (90, 84, 90))
        flat(p, im, -.04, y, .0, w, h, 0, "lit", .0016); ov = .0022
        for x in (-.50, .0, .42): p.cyl("brass", (x, y, -h/2+.016), (x, y+.010, -h/2+.016), .005); p.box("brass", x, y+.002, -h/2+.016, .05, .0012, .016, .0004)
        for x, z, r_ in ((-.48, .27, 20), (.42, .28, -15), (.43, -.20, 40)):
            with p.at(x, y+.002, z, ry=r_): p.soft("leather", 0, 0, 0, .10, .028, .05, 3, .2)
        with p.at(.10, y+.002, .04): p.cyl("black", (0, .018, 0), (0, .038, 0), .024, .020); p.cyl("thin", (0, 0, 0), (0, .018, 0), .023); p.cyl("lens", (0, .037, 0), (0, .039, 0), .016)
        with p.at(-.20, y+.002, .18, ry=-28): p.box("steel", 0, 0, 0, .006, .006, .15, .001); p.cyl("steel", (0, .003, -.075), (0, .003, -.10), .0028, .0005, seg=8); p.cyl("redtag", (0, .003, .03), (0, .003, .075), .0055)
        with p.at(.56, .0675, D/2): p.cyl("black", (0, 0, 0), (0, 0, .012), .02); p.knob(0, 0, .002, .018, 60); lab(p, "LAMPS", 0, .045, 0, .012)
    p.omni("TableGlow", (0, T+.28, 0), .38, 1.7, light_specular=.0); p.box("oak", 0, .25, 0, W-.14, .018, D-.16, .003)
    for k in range(5): p.cyl("paper", (-.55, .295+.0*k, -.26+.085*k), (.35, .295, -.26+.085*k), .034, seg=18); p.ring("brass", .0345, .001, (-.2+.1*k, .295, -.26+.085*k), (1, 0, 0), w=.014, seg=18); p.cyl("void", (.3502, .295, -.26+.085*k), (.3505, .295, -.26+.085*k), .027, seg=18)
    p.col(0, 0, 0, W, T+.02, D); return finish(p, .75)
if __name__ == "__main__": run([proofing_press, engraving_bench, sink_draining, light_table])
