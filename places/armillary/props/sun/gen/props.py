"""Console, chair, plotters, memory, tape, drum, teleprinter, spares, still point, ship model, recorder, comparator."""
from sunkit import *
GREEN, CREAM_, RIB, BK = "enamel_green", "enamel_cream", "steel_rib", "bakelite"
def pad(k, mat, c, w, h, d, n=3.2, seg=28):
    """Upholstered block: superellipse plan, rounded edge; standing on c, h tall."""
    def rim(q, y): return [(c[0]+w/2*q*math.copysign(abs(C(a))**(2/n), C(a)), c[1]+y, c[2]+d/2*q*math.copysign(abs(S(a))**(2/n), S(a))) for a in [2*PI*i/seg for i in range(seg)]]
    k.grid(mat, [rim(q, y*h) for q, y in ((.93, 0), (.985, .12), (1, .4), (.99, .7), (.94, .9), (.84, .98), (.5, 1.02), (.01, 1.03))], close_u=True, flip=True)
# ------------------------------------------------------------------ console
STEP, TAN, ZC = 26, math.tan(math.radians(13)), .85
def prof(k, mat, pts, flip=False):
    """Extrude (r, y) profile across one flat of the desk, which widens with r."""
    k.grid(mat, [[(-r*TAN, y, -r), (r*TAN, y, -r)] for r, y in pts], smooth=False, flip=flip)
def cap(k, mat, pts, side):
    P = [(side*r*TAN, y, -r) for r, y in pts]; T = [(0, i, i+1) for i in range(1, len(P)-1)]; k._patch(mat, P, [(0, 0)]*len(P), T+[t[::-1] for t in T], False)
def needle(r):
    k = K(); k.box("faces:#14100c", (-r*.014, -.1*r, 0), (r*.014, 1.02*r, .0012))
    with k.at(rx=90): k.cyl(BK, (0, 0, 0), r*.10, .004, 12)
    return k
def console():
    sc = Scene("console", "console.gd"); k = K()
    for i in range(5):
        with k.at(0, 0, ZC, ry=-(i-2)*STEP):
            prof(k, "oak_joinery_h", [(.70, .722), (.70, .752), (.712, .764), (1.15, .764)]); prof(k, "oak_joinery_h", [(1.15, .722), (.70, .722)])
            prof(k, CREAM_, [(1.15, .764), (1.165, .800), (1.40, 1.205)]); prof(k, GREEN, [(1.40, 1.205), (1.42, 1.222), (1.60, 1.222), (1.625, 1.20), (1.625, .09)])
            prof(k, GREEN, [(1.15, .09), (1.15, .722)]); prof(k, RIB, [(1.17, 0), (1.17, .09)]); prof(k, RIB, [(1.60, .09), (1.60, 0)])
            for s in (-1, 1): k.box(RIB, (s*1.28*TAN-.0015, .80, -1.172), (s*1.28*TAN+.0015, .801, -1.17))
            if i in (0, 4):                                                   # drawers
                prof(k, GREEN, [(.76, .09), (.76, .722)]); prof(k, RIB, [(.78, 0), (.78, .09)])
                for s in (-1, 1): cap(k, GREEN, [(.76, .09), (.76, .722), (1.15, .722), (1.15, .09)], s)
                for j in range(3):
                    y = .205+.200*j
                    with k.at(0, y, -.758): k.bar(CREAM_, (0, 0, .004), (.30, .180, .012), .004); k.bar("steel_bright", (0, .025, .022), (.10, .012, .012), .003); [k.bar("steel_bright", (a*.045, .025, .012), (.010, .012, .012), .002) for a in (-1, 1)]; k.plate(("LOGS 201 -", "CARDS", "FUSES, LAMPS")[j] if i == 0 else ("TRACINGS", "GLOVES, TORCH", "BISCUITS")[j], .085, .022, "cream", x=0, y=-.035)
            e = {0: -1, 4: 1}.get(i)
            if e:
                cap(k, CREAM_, [(1.15, .72), (1.15, .764), (1.165, .80), (1.40, 1.205), (1.42, 1.222), (1.60, 1.222), (1.625, 1.20), (1.625, .72)], e); cap(k, GREEN, [(1.15, .09), (1.15, .72), (1.625, .72), (1.625, .09)], e); cap(k, "oak_joinery_h", [(.70, .722), (.70, .764), (1.15, .764), (1.15, .722)], e)
            for q in range(7):                                                # cooling slots at the back
                w = 1.62*TAN*1.3; k.box("faces:#050505", (-w/2, .86+.035*q, -1.6262), (w/2, .872+.035*q, -1.6255))
    th = math.degrees(math.atan2(1.40-1.165, 1.205-.80)); rm, ym = 1.2825, 1.0025
    def panel(i, name, build):
        a = math.radians((i-2)*STEP); q = K(); build(q)
        p = sc.mesh("Panel"+name, q, pos=(rm*S(a), ym, ZC-rm*C(a)), rot=(-th, -(i-2)*STEP, 0)); return p
    def loop(name, title, what, ticks, unit, v, idx):
        def b(q):
            q.screws(.50, .40, .005)
            with q.at(0, .035):
                q.ring(BK, .128, .158, .034, 40, .006); q.ring("steel_bright", .124, .130, .030, 40); q.screws(.235, .235, .006)
                for a in range(0, 360, 30): q.box("faces:"+WHITE, (.1425*C(math.radians(a))-.0018, .1425*S(math.radians(a))-.0018, .034), (.1425*C(math.radians(a))+.0018, .1425*S(math.radians(a))+.0018, .0344))
            q.plate([title, what], .17, .042, y=-.158); q.meter(.063, title, unit, ticks, None, x=.228, y=.135); q.meter(.050, "FIELD", "TESLA", [0, 1, 2, 3], v*.8, x=-.232, y=.145)
            q.knob(.019, -30, x=-.222, y=.035, scale=knob_scale([0, 2, 4, 6, 8, 10], .042, minor=2), sr=.040); q.plate("TRIM", .05, .015, x=-.222, y=-.018)
            q.knob(.019, 50, x=.222, y=.022, scale=knob_scale([0, 2, 4, 6, 8, 10], .042, minor=2), sr=.040); q.plate("GAIN", .05, .015, x=.222, y=-.031)
            for n, t in enumerate(("HOLD", "AUTO", "HAND")): q.key(-.215+.034*n, -.110, (1, 0, -1)[n] if idx else 1, ("#8c2a1e", "#e8e0c8", "#2f4a3a")[n])
            for n in range(3): q.key(.150+.034*n, -.110, (n % 2)*2-1)
            q.lamp("#ff9a3c", -.108, -.158); q.lamp("#3a1a10", .108, -.158)
        p = panel({0: 1, 2: 2, 1: 3}[idx], name, b); s = K(); s.art_dome("scope", .126, .016)
        sc.mesh("Scope", s, p, (0, .035, .012), shadow=False, instance_shader_parameters__loop_index=idx); sc.mesh("Needle", needle(.063*.87*1.17*.9), p, (.228, .135-.45*.063*.87, .0085), shadow=False)
    loop("Inner", "INNER LOOP", "along the track", [-4, -2, 0, 2, 4], "MA", .42, 0); loop("Halo", "HALO", "the lift", [0, 4, 8, 12, 16], "MA", .68, 2); loop("Middle", "MIDDLE LOOP", "sideways", [-4, -2, 0, 2, 4], "MA", .36, 1)
    def depth(q):
        q.screws(.50, .40, .005); q.knob(.050, 12, x=-.02, y=.035, scale=knob_scale([400, 800, 1200, 1600, 2000, 2400], .125, minor=4, style="cream"), sr=.125); q.plate(["DEPTH OF FOCUS", "metres below the keel"], .19, .042, y=-.125)
        q.meter(.060, "GHOST FIELD", "MILLITESLA", [0, 20, 40, 60, 80], .62, x=.215, y=.140); q.meter(.050, "NOISE", "", [0, 2, 4, 6, 8], .2, (.7, 1), x=.212, y=-.005); q.lamp("#ff9a3c", -.14, -.125)
        for n in range(2): q.toggle(.16+.035*n, -.125, n == 0)
    def turn(q):
        q.screws(.50, .40, .005); q.meter(.125, "TURN OF THE HALO", "DEGREES", [-25, -15, -5, 5, 15, 25], None, x=.02, y=.055, red=(0, .1)); q.plate("SLOWLY", .11, .026, "red", y=-.120, x=.02)
        q.meter(.060, "CENTRE FIELD", "GAMMA", [-50, 0, 50], .5, x=-.215, y=.135); q.plate("reads nothing. good.", .115, .020, "cream", x=-.212, y=.045); q.lamp("#ff9a3c", -.10, -.120)
    panel(0, "Depth", depth); p = panel(4, "Turn", turn); sc.mesh("Needle", needle(.125*.87*1.17*.9), p, (.02, .055-.45*.125*.87, .0085), shadow=False)
    with k.at(0, 0, ZC, ry=-2*STEP):                                          # handwheel for the Halo, flat on the desk
        with k.at(.02, .764, -.96):
            k.cyl(BK, (0, 0, 0), .045, .030, 20, .006); k.cyl("steel_bright", (0, .03, 0), .012, .030, 12); R = .105
            k.tube("steel_bright", [(R*C(2*PI*a/32), .062, R*S(2*PI*a/32)) for a in range(33)], .0085, 8, caps=False)
            for a in (20, 140, 260): k.rod("steel_bright", (0, .056, 0), (R*C(math.radians(a)), .062, R*S(math.radians(a))), .006)
            k.lathe(BK, [(.011, 0), (.013, .02), (.010, .045), (.004, .050)], 12, (R*C(1), .066, R*S(1)))
            k.plate
    with k.at(0, .768, -.095, rx=7.5):                                        # writing slope, log, tools
        k.bar("oak_joinery_h", (0, .016, 0), (.50, .018, .34), .004); k.bar("oak_joinery_h", (0, .030, .166), (.50, .014, .012), .003); k.bar(BK, (0, .024, .0), (.47, .004, .31), .001)
        k.bar("leather", (-.01, .0285, -.005), (.44, .006, .296), .002)
        for s in (-1, 1):                                                     # open log: each page swells from the spine
            rows = []; n = 9
            for z, v in ((-.143, 0), (.133, 1)): rows.append([(-.01+s*.208*t/n, .034+.011*S(PI*min(1, (t/n)*1.15+.02))*(1-.4*t/n), z) for t in range(n+1)])
            P = rows[0]+rows[1]; U = [(.5+s*.5*t/n, v) for v in (0, 1) for t in range(n+1)]; T = []
            for t in range(n): a, b, c_, d = t, t+1, n+2+t, n+1+t; T += [(a, c_, b), (a, d, c_)] if s > 0 else [(a, b, c_), (a, c_, d)]
            k._patch("logbook", P, U, T)
            k.bar("paper", (-.01+s*.1045, .0325, -.005), (.206, .004, .276), 0)
        with k.at(.135, .043, .055, ry=63): k.rod("faces:#a8842c", (0, .002, 0), (0, .002, .15), .0036, 6); k.rod("faces:#c9a878", (0, .002, -.016), (0, .002, 0), .0022, 6)
    with k.at(0, 0, ZC, ry=-.95*STEP):
        with k.at(.05, .764, -.80, ry=12): k.bar("faces:#e6dfc4", (0, .006, 0), (.30, .010, .040), .001); k.bar("faces:#cfc6a6", (.03, .0085, 0), (.30, .008, .014), .0005); k.bar("steel_bright", (.02, .008, 0), (.028, .016, .046), .002); k.art; [k.box("faces:#15130f", (-.14+.0056*t, .0112, .012), (-.1394+.0056*t, .0115, .018+.002*(t % 5 == 0))) for t in range(50)]
    cz = lambda i, r, off=0: ((r*S(math.radians((i-2)*STEP))+off), ZC-r*C(math.radians((i-2)*STEP)))
    sc.mesh("Desk", k)
    x, z = cz(.35, .86); cup(sc, x, .764, z, 40)
    x, z = cz(1.05, .96); sc.node("Lamp", None, pos=(-.47, .764, -.03), rot=(0, -122, 0), inst="res://places/armillary/parts/lamps/desk_brass.tscn", light_range=2.2, energy=.30)
    g = K(); gl = K()                                                          # reading glasses, folded open on the margin
    for e in (-1, 1):
        g.tube("steel_bright", [(e*.034+.022*C(2*PI*a/24), .022+.021*S(2*PI*a/24), 0) for a in range(25)], .0014, 6, caps=False); g.cable("steel_bright", [(e*.056, .030, 0), (e*.064, .030, -.006), (e*.066, .027, -.06), (e*.064, .018, -.11), (e*.062, .002, -.135)], .0013, 6); gl.art_disc("glass_clear", (0, 0, 1, 1), .021, 0, e*.034, .022, 20)
    g.cable("steel_bright", [(-.013, .027, 0), (0, .032, .003), (.013, .027, 0)], .0013, 6); sc.mesh("Spectacles", g, pos=(.10, .812, .060), rot=(7.5, 24, 0)); sc.mesh("Lenses", gl, pos=(.10, .812, .060), rot=(7.5, 24, 0), shadow=False)
    sc.node("ScopeGlow", "OmniLight3D", pos=(0, 1.1, .1), light_color="Color(0.72, 0.5, 1, 1)", light_energy=.10, light_specular=0.0, omni_range=1.6)
    for i in range(5):
        a = math.radians((i-2)*STEP); r = 1.39 if i in (1, 2, 3) else 1.19; d = 1.625-1.15 if i in (1, 2, 3) else 1.625-.76
        sc.box((r*S(a), .61, ZC-r*C(a)), (.66 if i in (1, 2, 3) else .52, 1.22, d), (0, -(i-2)*STEP, 0))
    sc.box((0, .74, -.02), (.66, .05, .36)); sc.write()
def cup(sc, x, y, z, ry=0):
    k = K(); k.lathe("enamel_cream", [(.026, 0), (.036, .006), (.040, .040), (.042, .078), (.0405, .079), (.038, .070), (.036, .055)], 24, cap_top=False); k.disc("faces:#2a160c", (0, .058, 0), .037, (0, 1, 0), 24)
    k.cable("enamel_cream", [(.040, .064, 0), (.060, .066, 0), (.069, .048, 0), (.062, .026, 0), (.039, .020, 0)], .0045, 8); k.ring; k.tube("faces:#1d3a30", [(.0424*C(2*PI*a/24), .076, .0424*S(2*PI*a/24)) for a in range(25)], .0016, 5, caps=False)
    sc.mesh("Cup", k, pos=(x, y, z), rot=(0, ry, 0))
def chair():
    sc = Scene("operator_chair"); k = K()
    for i in range(5):
        with k.at(ry=72*i+10): k.cable("iron_dull", [(.03, .13, 0), (.14, .105, 0), (.27, .070, 0)], [.016, .016, .016, .016, .016, .014, .014, .013, .013, .012, .012][:11] if False else .014, 8, 4); k.cyl("iron_dull", (.265, .045, 0), .012, .03, 8); k.rod(BK, (.262, .026, -.014), (.262, .026, .014), .026, 14)
    k.cyl("iron_dull", (0, .09, 0), .030, .10, 16, .004); k.cyl("steel_bright", (0, .19, 0), .016, .18, 14); k.cyl("iron_dull", (0, .33, 0), .034, .07, 16, .004); k.bar("iron_dull", (0, .405, 0), (.26, .014, .24), .004)
    k.bar("oak_joinery_h", (0, .420, 0), (.43, .016, .41), .006); pad(k, "leather", (0, .428, 0), .45, .058, .43)
    for s in (-1, 1): k.cable("steel_bright", [(s*.10, .405, -.10), (s*.11, .42, -.22), (s*.115, .52, -.262), (s*.13, .76, -.275)], .0095, 8)
    def arc(y, t, r=.36, a=33): return [(r*S(math.radians(-a+2*a*i/14)), y, .085-(r+t)*C(math.radians(-a+2*a*i/14))) for i in range(15)]
    k.grid("leather", [arc(.66, .012), arc(.655, .0), arc(.665, -.020), arc(.72, -.030), arc(.79, -.024), arc(.815, -.006), arc(.81, .012)]); k.grid("oak_joinery_h", [arc(.81, .012), arc(.815, .022), arc(.655, .022), arc(.66, .012)])
    for s in (0, 1):
        ring_ = [arc(y, t)[s*14] for y, t in ((.655, .022), (.655, 0), (.665, -.02), (.72, -.03), (.79, -.024), (.815, -.006), (.815, .022))]; T = [(0, i, i+1) for i in range(1, 6)]; k._patch("leather", ring_, [(0, 0)]*7, T+[t[::-1] for t in T], False)
    with k.at(0, .50, .12, rx=-4, ry=-14): pass
    sc.mesh("Chair", k); sc.box((0, .25, 0), (.46, .50, .44)); sc.box((0, .66, -.27), (.42, .34, .08)); sc.write()
# ------------------------------------------------------------------ plotters
PW, PH = 1.40, 1.12
def plotters():
    sc = Scene("plotting_tables", "plotters.gd"); fr = K()
    for n, (sx, name, col) in enumerate(((-1, "Optical", "#2f5a3e"), (1, "Magnetic", "#5a3f8c"))):
        x = sx*.90; b = K(); W, D = 1.70, 1.40; b.bar(CREAM_, (0, -.045, 0), (W, .080, D), .012); b.bar("felt_green", (0, -.0035, 0), (PW+.08, .005, PH+.06), .001)
        for s in (-1, 1):
            b.bar(CREAM_, (0, .010, s*(D/2-.035)), (W, .034, .068), .006); b.bar(CREAM_, (s*(W/2-.03), .010, 0), (.058, .034, D), .006)
            b.rod("steel_bright", (-W/2+.02, .044, s*(D/2-.035)), (W/2-.02, .044, s*(D/2-.035)), .009, 10)
            for t in (-.8, -.27, .27, .8): b.bar("steel_rib", (t, .032, s*(D/2-.035)), (.022, .016, .026), .002)
            for t in range(57): b.box("faces:#15130f", (-PW/2+t*.025-.0006, .0272, s*(D/2-.060)-.004*(1+(t % 4 == 0))), (-PW/2+t*.025+.0006, .0276, s*(D/2-.060)+.004))
            b.bar("steel_bright", (s*(PW/2-.05), .004, -PH/2+.012), (.11, .004, .018), .001); b.bar("steel_bright", (s*(PW/2-.05), .004, PH/2-.012), (.11, .004, .018), .001)
        with b.at(0, -.045, D/2): b.plate(name.upper(), .30, .050, "black", .032, screws=True); b.knob(.018, 20, x=.30); b.knob(.018, -60, x=.38); b.lamp("#ff9a3c", -.28); b.toggle(-.33)
        bed = sc.mesh(name, b, pos=(x, .955, 0), rot=(13, 0, 0))
        p = K(); p._patch("plot_"+name.lower(), [(-PW/2, 0, PH/2), (PW/2, 0, PH/2), (PW/2, 0, -PH/2), (-PW/2, 0, -PH/2)], [(0, 1), (1, 1), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], False); sc.mesh("Paper", p, bed, (0, .0012, 0), shadow=False)
        g = K(); g.bar("steel_bright", (-.022, .070, 0), (.018, .026, D-.03), .003); g.bar("steel_bright", (.030, .070, 0), (.012, .018, D-.03), .003)
        for s in (-1, 1): g.bar(BK, (.004, .068, s*(D/2-.035)), (.105, .044, .062), .008); [g.rod("steel_bright", (a*.03+.004, .09, s*(D/2-.035)), (a*.03+.004, .096, s*(D/2-.035)), .011, 12) for a in (-1, 1)]
        with g.at(.004, .068, D/2-.003): g.plate("X", .02, .018)
        g.cable("cloth:#2a2622", [(.03, .09, -D/2+.05), (.06, .14, -D/2+.02), (.11, .10, -D/2-.03), (.13, -.02, -D/2-.03)], .006); gn = sc.mesh("Gantry", g, bed)
        c = K(); c.bar(BK, (.004, .096, 0), (.092, .028, .085), .007); c.bar("steel_bright", (.004, .111, 0), (.060, .006, .05), .002); c.rod("faces:"+col, (0, .035, 0), (0, .150, 0), .0085, 12); c.rod("steel_bright", (0, .003, 0), (0, .035, 0), .0035, 8); c.ring; c.cable("cloth:#6b2a20", [(.03, .11, -.03), (.05, .16, -.10), (.03, .15, -.22), (-.005, .085, -.32)], .0035, 5)
        sc.mesh("Pen", c, gn)
        for s in (-1, 1): fr.bar(GREEN, (x+s*.56, .44, 0), (.20, .74, .72), .010); fr.bar(RIB, (x+s*.56, .04, 0), (.24, .08, .80), .006); fr.bar(RIB, (x+s*.56, .835, 0), (.14, .05, .5), .004)
        fr.bar(GREEN, (x, .30, -.10), (.94, .30, .05), .006)
        with fr.at(x-sx*.56, .52, .36): fr.louvres(GREEN, .13, .16, 5)
        sc.box((x, .50, 0), (W, 1.0, D-.06))
    fr.cable("cloth:#4a2a1c", [(-.4, .40, -.2), (-.15, .18, -.25), (.15, .18, -.25), (.4, .40, -.2)], .014, 8)
    sc.mesh("Frame", fr); sc.write()
# ------------------------------------------------------------------ memory and tape
def cabinet(k, W, D, H, body=GREEN, plinth=.10):
    k.bar(RIB, (0, plinth/2, -.02), (W-.06, plinth, D-.08), .004)
    for s in (-1, 1): k.bar(body, (s*(W/2-.0125), (H+plinth)/2, 0), (.025, H-plinth, D), .005)
    k.bar(body, (0, H-.0125, 0), (W-.05, .025, D), .004); k.bar(body, (0, plinth+.0125, 0), (W-.05, .025, D), .004); k.box(body, (-W/2+.02, plinth, -D/2), (W/2-.02, H-.01, -D/2+.012))
def core_memory():
    sc = Scene("core_memory", "valve_bay.gd"); k = K(); W, D, H = .96, .60, 2.06; F = D/2; cabinet(k, W, D, H); N, p = 32, .020; yc = 1.40; w = N*p/2+.045
    c = K(); n = 8; ro, ri, h = .0084, .0050, .0030                         # one core: ring with its hole toward +Z after the twist below
    R = lambda r, x: [(x, r*S(2*PI*i/n), r*C(2*PI*i/n)) for i in range(n)]
    with c.at(ry=28): c.grid("ferrite_core", [R(ro, -h), R(ro, h)], True); c.grid("ferrite_core", [R(ri, h), R(ri, -h)], True); c.grid("ferrite_core", [R(ro, h), R(ri, h)], True); c.grid("ferrite_core", [R(ri, -h), R(ro, -h)], True)
    c.write(str(HERE/"mesh/core.obj")); print("core", c.tris())
    k.bar(CREAM_, (0, (yc+w+.03+H-.025)/2, F-.012), (W-.052, H-.025-yc-w-.03-.004, .022), .004); k.bar(CREAM_, (0, (.13+.62)/2, F-.012), (W-.052, .49, .022), .004)
    with k.at(0, .375, F-.001): k.louvres(CREAM_, .70, .34, 9); k.screws(W-.10, .45, .005)
    for s in (-1, 1): k.bar(CREAM_, (s*(w+(W/2-.026-w)/2), (.62+yc+w+.03)/2, F-.012), (W/2-.026-w, yc+w+.03-.624, .022), .004)
    k.bar(CREAM_, (0, (.62+yc-w)/2, F-.012), (2*w, yc-w-.624, .022), .004)
    for s in (-1, 1): k.bar(BK, (s*w, yc, F+.004), (.022, 2*w+.022, .020), .005); k.bar(BK, (0, yc+s*w, F+.004), (2*w, .022, .020), .005); [k.screw(s*(w), 0, .001)]
    with k.at(0, (yc+w+.03+H-.025)/2, F-.001): k.plate(["MAGNETIC MEMORY", "1024 places. It remembers with the current off."], .46, .070, screws=True); k.lamp(x=-.36); k.lamp("#3a1a10", .36)
    with k.at(0, (.62+yc-w)/2, F-.001):
        k.meter(.055, "READ", "MA", [0, 200, 400, 600], .6, x=-.28); k.meter(.055, "WRITE", "MA", [0, 200, 400, 600], .58, x=-.14)
        for i in range(10): k.lamp("#ff9a3c" if i in (1, 2, 5, 7) else "#2a1810", .0+.036*i, .018, .008); k.art("faces", plate_face(str(2**(9-i)), .030, .012, size=.008), .030, .012, .0005, .036*i, -.012)
    z1 = F-.085; L = N*p/2+.022
    def weave(q, z, fine=True):
        for s in (-1, 1): q.bar(BK, (s*(L+.008), yc, z), (.016, 2*L+.032, .016), .002); q.bar(BK, (0, yc+s*(L+.008), z), (2*L, .016, .016), .002)
        for i in range(N):
            u = (i-(N-1)/2)*p
            q.tube("copper", [(u, yc-L, z), (u, yc+L, z)], .0013, 5, False); q.tube("copper", [(-L, yc+u, z), (L, yc+u, z)], .0013, 5, False)
            for s in (-1, 1): q.box("brass", (u-.0025, yc+s*(L+.008)-.006, z+.008), (u+.0025, yc+s*(L+.008)+.006, z+.0105)); q.box("brass", (s*(L+.008)-.006, yc+u-.0025, z+.008), (s*(L+.008)+.006, yc+u+.0025, z+.0105))
        if fine:                                                            # the sense wire, one long thread back and forth on the diagonal
            e = (N-1)/2*p
            for i in range(-N+2, N-1, 2):
                o = i*p; a = (max(-e, -e+o), max(-e, -e-o)); b = (min(e, e+o), min(e, e-o)); q.tube("faces:#d8c9a0", [(a[0], yc+a[1], z+.0022), (b[0], yc+b[1], z+.0022)], .0006, 4, False)
    q = K(); weave(q, z1)
    for a in (-1, 1):
        for b in (-1, 1): q.rod("steel_bright", (a*(L+.008), yc+b*(L+.008), z1-.24), (a*(L+.008), yc+b*(L+.008), z1+.02), .005)
        for i in range(8): u = (i-3.5)*.075; q.cable("cloth:#7a6a48", [(a*(L+.016), yc+u, z1), (a*(L+.045), yc+u-.01, z1-.02), (a*(L+.05), yc+u-.05, z1-.10), (a*(L+.045), yc+u-.05, z1-.22)], .004, 5)
    q.art("lit_card", (0, 0, 1, 1), 2*L+.02, 2*L+.02, z1-.075, 0, yc); sc.mesh("Case", k); sc.mesh("Weave", q)
    for j in range(1): sc.node(f"Cores{j}", "MultiMeshInstance3D", pos=(0, yc, z1-.09*j), script="core_plane.gd", side=N, pitch=p, cast_shadow=0)
    g = K(); g.art("glass_clear", (0, 0, 1, 1), 2*w, 2*w, F+.002, 0, yc); sc.mesh("Glass", g, shadow=False)
    sc.glow(1, (0, yc, F+.30), .22, 2.2, "Color(1, 0.72, 0.45, 1)"); sc.box((0, H/2, 0), (W, H, D)); sc.write()
def reel(r, full, col="tape"):
    k = K(); z = .018
    with k.at(rx=90):
        k.lathe(col, [(r*full, -.007), (r*full, .007)], 48, cap_top=True, cap_bottom=False)
        for y0, y1 in ((.009, .0105),):
            a0 = [2*PI*i/72 for i in range(72)]
            for i in range(72):                                              # front flange: rim, hub, three broad spokes
                spoke = (i % 24) < 9; b0, b1 = a0[i], a0[(i+1) % 72]+(2*PI if i == 71 else 0)
                for q0, q1 in (((.34, .999),) if spoke else ((.34, .44), (.90, .999))): k._patch("reel", [(r*q*C(b), y1, r*q*S(b)) for q, b in ((q0, b0), (q1, b0), (q1, b1), (q0, b1))], [(0, 0)]*4, [(0, 2, 1), (0, 3, 2)], False)
        k.lathe("reel", [(r, .007), (r, .0105)], 48, cap_top=False); k.lathe("reel", [(r, -.0105), (r, -.007)], 48, cap_top=True, cap_bottom=True)
        k.lathe(BK, [(r*.34, .009), (r*.34, .018), (r*.30, .021), (r*.12, .021), (r*.10, .034), (.001, .035)], 24, cap_top=False)
    for a in (90, 210, 330): k.box("faces:"+WHITE, (r*.24*C(math.radians(a))-.004, r*.24*S(math.radians(a))-.004, .021), (r*.24*C(math.radians(a))+.004, r*.24*S(math.radians(a))+.004, .0222))
    return k
def tape_unit():
    sc = Scene("tape_unit", "turning.gd", rpm=14.0, run_time=7.0, wait_time=3.0); k = K(); W, D, H = .82, .66, 1.98; F = D/2; cabinet(k, W, D, H); c = CREAM_; y0 = .74
    k.bar("steel_greygreen", (0, (y0+H)/2-.01, F-.09), (W-.05, H-y0-.03, .02), .002)                 # deck plate, set back behind the glass
    k.bar(c, (0, (.128+y0)/2, F-.012), (W-.052, y0-.136, .022), .004)
    with k.at(0, (.128+y0)/2, F-.001): k.screws(W-.10, y0-.19, .005); k.louvres(c, .56, .24, 7, y=-.13); k.plate(["TAPE 2", "RUNS 180 TO 214"], .26, .060, x=-.20, y=.20, screws=True); [k.key(.06+.045*i, .20, (1, -1, 0, -1)[i], ("#2f4a3a", "#e8e0c8", "#e8e0c8", "#8c2a1e")[i]) for i in range(4)]; k.lamp(x=.28, y=.20); k.plate("LOAD  RUN  BACK  STOP", .19, .017, "cream", x=.127, y=.155)
    zz = F-.08; ry = 1.66
    with k.at(0, 0, zz):
        for s in (-1, 1):                                                    # slack columns
            k.bar(BK, (s*.19, 1.035, .010), (.105, .48, .020), .004); k.box("faces:#b9a67c", (s*.19-.040, .81, .0202), (s*.19+.040, 1.26, .0206)); L = .93 if s < 0 else 1.05
            P = [(s*.19-.036, 1.27, .030), (s*.19-.036, L+.03, .030)]+[(s*.19-.036*C(t*PI/6), L+.03-.036*S(t*PI/6), .030) for t in range(1, 6)]+[(s*.19+.036, L+.03, .030), (s*.19+.036, 1.27, .030)]
            k.grid("tape", [[(x, y, .022) for x, y, _ in P], [(x, y, .034) for x, y, _ in P]]); k.grid("tape", [[(x, y, .034) for x, y, _ in P], [(x, y, .022) for x, y, _ in P]])
        roll = [(-.154, 1.30, .020), (.154, 1.30, .020), (-.226, 1.30, .020), (.226, 1.30, .020), (-.07, 1.36, .016), (.07, 1.36, .016)]
        for x, y, r in roll:
            with k.at(x, y, 0, rx=90): k.lathe("steel_bright", [(r, 0), (r, .012), (r*.85, .013), (r*.85, .034), (r, .035), (r, .040), (r*.4, .043)], 16)
        k.bar(CREAM_, (0, 1.335, .022), (.095, .075, .044), .006); k.bar("steel_bright", (0, 1.378, .024), (.060, .014, .030), .003); k.plate("HEADS", .07, .018, y=1.33, z=0) if False else None
        def strip(a, b): k.grid("tape", [[(*a, .018), (*b, .018)], [(*a, .031), (*b, .031)]]); k.grid("tape", [[(*a, .031), (*b, .031)], [(*a, .018), (*b, .018)]])
        strip((-.07, 1.377), (.07, 1.377)); strip((-.14, 1.316), (-.082, 1.372)); strip((.082, 1.372), (.14, 1.316)); strip((-.243, 1.31), (-.318, ry-.06)); strip((.243, 1.31), (.300, ry-.03))
        k.cyl; k.plate(["IF IT SINGS, CLEAN THE HEADS"], .24, .020, "cream", y=.785)
    for s, n, f in ((-1, "ReelA", .86), (1, "ReelB", .58)): sc.mesh(n, reel(.155, f), pos=(s*.185, ry, zz+.022))
    sc.mesh("Case", k); d = K(); w2 = W-.056; h0, h1 = y0+.004, H-.03; st = .05
    for s in (-1, 1): d.bar(c, (s*(w2/2-st/2), (h0+h1)/2, F-.008), (st, h1-h0, .024), .005); d.bar(c, (0, (h0+h1)/2+s*((h1-h0)/2-st/2), F-.008), (w2-2*st, st, .024), .005)
    with d.at(w2/2-st/2, 1.25, F+.004): d.handle(.14)
    sc.mesh("Door", d); g = K(); g.art("glass_clear", (0, 0, 1, 1), w2-2*st, h1-h0-2*st, F-.006, 0, (h0+h1)/2); sc.mesh("Glass", g, shadow=False)
    sc.node("Glow1", "OmniLight3D", pos=(0, 1.88, F-.02), light_color="Color(1, 0.78, 0.52, 1)", light_energy=.16, omni_range=1.3); sc.box((0, H/2, 0), (W, H, D)); sc.write()
def drum_store():
    sc = Scene("drum_store", "turning.gd", rpm=40.0, parts='PackedStringArray("Body/Drum")', axis="Vector3(0, 1, 0)"); k = K(); W, D, H = 1.06, .70, .78; cabinet(k, W, D, H)
    k.bar(CREAM_, (0, .44, D/2-.012), (W-.052, .60, .022), .004); k.bar("iron_dull", (0, H+.02, 0), (W, .04, D), .008)
    with k.at(0, .44, D/2-.001): k.screws(W-.11, .54, .005); k.louvres(CREAM_, .5, .24, 7, x=-.18, y=-.10); k.plate(["DRUM STORE", "never stop it in flight"], .32, .068, x=-.27, y=.18, screws=True); k.meter(.075, "SPEED", "REV/MIN", [0, 1000, 2000, 3000], .8, (.9, 1), x=.30, y=.12); k.knob(.022, 40, x=.30, y=-.10, scale=knob_scale([0, 2, 4, 6, 8, 10], .046, minor=2), sr=.046); k.lamp(x=.12, y=.18)
    yc, R, L = H+.30, .185, .62
    for s in (-1, 1): k.bar("iron_dull", (s*.395, H+.17, 0), (.060, .27, .30), .012); k.rod("iron_dull", (s*.355, yc, 0), (s*.44, yc, 0), .085, 24); k.rod("steel_bright", (s*.44, yc, 0), (s*.452, yc, 0), .050, 18); k.bar("brass", (s*.395, yc+.10, 0), (.026, .03, .026), .004)
    for a, m in ((62, 20), (118, 20), (10, 20)):                             # head bars lying along the drum
        with k.at(0, yc, 0, rx=-(90-a)):
            k.bar("steel_bright", (0, R+.045, 0), (.74, .014, .034), .003)
            for i in range(m): x = (i-(m-1)/2)*.030; k.bar(BK, (x, R+.022, 0), (.016, .036, .022), .002); k.rod("brass", (x, R+.052, 0), (x, R+.064, 0), .004, 6)
    rng = random.Random(9)
    for i in range(20): x = (i-9.5)*.030; k.cable(("cloth:#8a7c5a", "cloth:#6b2a20", "cloth:#2c3a30")[i % 3], [(x, yc+.225, -.11), (x+rng.uniform(-.006, .006), yc+.26, -.19), (x*.9, yc+.10, -.295), (x*.8, H+.03, -.30)], .0032, 5, 4)
    d = K(); d.lathe("copper", [(R, -L/2), (R, L/2)], 48, cap_top=True, cap_bottom=True); [d.tube("tape", [(R*C(2*PI*a/40), (i-9.5)*.030, R*S(2*PI*a/40)) for a in range(41)], .0024, 4, caps=False) for i in range(20)]
    for a in range(6): d.rod("iron_dull", (.11*C(a*PI/3), L/2, .11*S(a*PI/3)), (.11*C(a*PI/3), L/2+.006, .11*S(a*PI/3)), .012, 8)
    d.box("faces:#e8e0c8", (R-.002, -L/2, -.006), (R+.0015, L/2, .006)); sc.mesh("Case", k); sc.mesh("Drum", d, pos=(0, yc, 0), rot=(0, 0, 90))
    g = K(); w, h, e = .99, .58, .63; y = H+.04+h/2
    for s in (-1, 1): g.art("glass_clear", (0, 0, 1, 1), w, h, s*e/2, 0, y); g._patch("glass_clear", [(s*w/2, H+.04, e/2), (s*w/2, H+.04, -e/2), (s*w/2, H+.04+h, -e/2), (s*w/2, H+.04+h, e/2)], [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], False)
    g._patch("glass_clear", [(-w/2, H+.04+h, e/2), (w/2, H+.04+h, e/2), (w/2, H+.04+h, -e/2), (-w/2, H+.04+h, -e/2)], [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], False); sc.mesh("Glass", g, shadow=False)
    b = K()
    for a in (-1, 1):
        for c in (-1, 1): b.bar("steel_bright", (a*w/2, y, c*e/2), (.012, h+.01, .012), .002)
        b.bar("steel_bright", (0, y+h/2, a*e/2), (w, .012, .012), .002); b.bar("steel_bright", (a*w/2, y+h/2, 0), (.012, .012, e), .002)
    sc.mesh("Edges", b); sc.glow(1, (0, H+.50, .05), .18, 1.5, "Color(1, 0.8, 0.55, 1)"); sc.box((0, (H+.64)/2, 0), (W, H+.64, D)); sc.write()
def teleprinter():
    sc = Scene("teleprinter"); k = K(); W, D = .58, .50
    k.bar(GREEN, (0, .36, -.03), (.46, .66, .36), .012); k.bar(RIB, (0, .02, -.02), (.54, .04, .46), .006); k.bar(RIB, (0, .705, 0), (W, .03, D), .006)
    def side(pts, x0, x1, mat):                                               # case: profile in z, y extruded across x
        k.grid(mat, [[(x0, y, z), (x1, y, z)] for z, y in pts], smooth=False, flip=True)
        for x, f in ((x0, 0), (x1, 1)): P = [(x, y, z) for z, y in pts]; T = [(0, i, i+1) for i in range(1, len(P)-1)]; k._patch(mat, P, [(0, 0)]*len(P), T+[t[::-1] for t in T], False)
    side([(-.22, .72), (-.22, .96), (-.19, .985), (-.06, .985), (.02, .935), (.045, .84), (.24, .775), (.25, .76), (.25, .72)], -W/2, W/2, GREEN)
    with k.at(0, .8085, .1435, rx=-71.6):                                     # keyboard on the slope
        k.bar(BK, (0, 0, .001), (.44, .165, .004), .001)
        for r, row in enumerate(("1234567890", "QWERTYUIOP", "ASDFGHJKL", "ZXCVBNM.,")):
            for i, ch in enumerate(row):
                x, y = (i-4.5)*.0385+.010*r-.012, .058-.036*r
                with k.at(x, y, .003, rx=90): k.lathe(BK, [(.0055, 0), (.0055, .010), (.0135, .012), (.0135, .0165)], 12)
                k.art_disc("faces", plate_face(ch, .020, .020, "cream", .013), .0120, .0199, x, y, 12)
        k.bar(BK, (0, -.092, .010), (.20, .018, .014), .005)
    k.box("faces:#08080a", (-.235, .9855, -.155), (.235, .9862, -.075)); k.rod(BK, (-.255, .990, -.115), (.255, .990, -.115), .030, 20)
    for s in (-1, 1): k.rod(BK, (s*.29, .955, -.115), (s*.325, .955, -.115), .030, 20); k.bar("steel_bright", (s*.17, 1.022, -.113), (.012, .008, .05), .002)
    with k.at(0, .892, .0335, rx=-14.7): k.plate("RUN LISTING", .15, .024, y=.0); k.lamp(x=.20); k.lamp("#3a1a10", -.20)
    pw = .108*2; P = [(.985, -.083), (1.04, -.079), (1.13, -.085), (1.24, -.115), (1.315, -.185), (1.325, -.270), (1.25, -.345), (1.08, -.385), (.85, -.400), (.60, -.405), (.38, -.410), (.20, -.43)]
    s = 0; U, Q = [], []
    dense = []
    for i in range(len(P)-1): dense += [tuple(P[i][a]+(P[i+1][a]-P[i][a])*t/4 for a in (0, 1)) for t in range(4)]
    dense += [P[-1]]
    for z in range(3): dense = [dense[0]]+[tuple((dense[i-1][a]+2*dense[i][a]+dense[i+1][a])/4 for a in (0, 1)) for i in range(1, len(dense)-1)]+[dense[-1]]
    fold = [(.20, -.43), (.165, -.50), (.150, -.60), (.165, -.66), (.185, -.60), (.185, -.48), (.20, -.43), (.222, -.52), (.215, -.63), (.235, -.67), (.250, -.56), (.245, -.46)]   # heap in the basket
    for i in range(len(fold)-1): dense += [tuple(fold[i][a]+(fold[i+1][a]-fold[i][a])*t/3 for a in (0, 1)) for t in range(1, 4)]
    rng = random.Random(2)
    for i, (y, z) in enumerate(dense):
        s += math.dist(dense[i], dense[i-1]) if i else 0; sk = .012*S(s*2.2)*(s > 1.0)
        for a in (-1, 1): Q.append((a*pw+sk*3, y+a*sk, z)); U.append((.5+a*.5, .97-s/(2*pw)*.5))
    T = [];  [T.extend([(2*i, 2*i+1, 2*i+3), (2*i, 2*i+3, 2*i+2)]) for i in range(len(dense)-1)]; k._patch("teleprint", Q, [(u, v % 1 if False else v) for u, v in U], T)
    b = K()                                                                    # wicker basket, made to fit the paper
    wv = A.put("wicker", w=256, h=128, draw=lambda d, w, h: (d.rectangle((0, 0, w, h), fill="#3c2814"), [d.rounded_rectangle((x+(y % 2)*w/32-w/40, y*h/12+1, x+(y % 2)*w/32+w/20, (y+.86)*h/12), h/40, fill=random.Random(y*97+int(x)).choice(("#a67c46", "#b88e56", "#94693a"))) for y in range(12) for x in [q*w/16 for q in range(-1, 17)]]))
    n = 40; u0, v0, u1, v1 = wv; ell = lambda q, y: [((.29*q)*math.copysign(abs(C(2*PI*i/n))**.7, C(2*PI*i/n)), y, -.565+(.155*q)*math.copysign(abs(S(2*PI*i/n))**.7, S(2*PI*i/n))) for i in range(n+1)]
    for f in (0, 1):
        for i in range(n):
            lo, hi = ell(.86-.02*f, .005), ell(1-.02*f, .30); t = i % 4; uv = [(u0+(u1-u0)*t/4, v1), (u0+(u1-u0)*(t+1)/4, v1), (u0+(u1-u0)*(t+1)/4, v0), (u0+(u1-u0)*t/4, v0)]
            b._patch("faces", [lo[i], lo[i+1], hi[i+1], hi[i]], uv, [(0, 2, 1), (0, 3, 2)] if not f else [(0, 1, 2), (0, 2, 3)], False)
    b.tube("cloth:#94693a", ell(1, .302), .010, 7, caps=False); b.tube("cloth:#7a5630", ell(.86, .010), .009, 6, caps=False)
    sc.mesh("Machine", k); sc.mesh("Basket", b); sc.box((0, .5, 0), (W, 1.0, D)); sc.box((0, .15, -.565), (.56, .30, .31)); sc.write()
def spare_valves():
    sc = Scene("spare_valves"); k = K(); W, D, H = 1.20, .36, 1.94; ok, ov = "oak_joinery_h", "oak_joinery_v"; f = D/2
    for s in (-1, 1): k.bar(ov, (s*(W/2-.012), H/2, 0), (.024, H, D), .003)
    k.bar(ok, (0, H-.012, 0), (W-.04, .024, D), .003); k.box(ov, (-W/2+.02, .05, -f), (W/2-.02, H-.02, -f+.008)); k.bar(RIB, (0, .03, -.01), (W-.05, .06, D-.05), .003)
    ys = [.62, .93, 1.21, 1.47, 1.69]
    for y in ys: k.bar(ok, (0, y, 0), (W-.045, .022, D-.01), .003)
    for r in range(3):                                                        # drawers
        for c in range(4):
            x, y = (c-1.5)*.286, .155+.180*r
            k.bar(ok, (x, y, f-.012), (.278, .172, .020), .003)
            with k.at(x, y, f-.002): k.plate([["6SN7", "6L6", "5U4", "OA2", "ECC82", "EF91", "12AU7", "2D21", "866A", "4X150", "SOCKETS", "FUSES"][r*4+c]], .10, .030, "cream", y=.03); k.rod("brass", (0, -.030, 0), (0, -.030, .012), .006, 10); k.rod("brass", (0, -.030, .012), (0, -.030, .024), .012, 14)
    def tray(y, lab): 
        k.bar(ok, (0, y+.030, f-.022), (W-.05, .038, .012), .002)
        with k.at(0, y+.030, f-.016): k.plate(lab, .30, .024, "black", x=-.38)
    tray(ys[1]+.011, "TESTED GOOD"); tray(ys[2]+.011, "TESTED GOOD"); tray(ys[3]+.011, "SMALL"); k.bar(ok, (0, ys[3]+.026, .0), (W-.06, .030, .28), .002)
    for i in range(9):                                                        # cartons, one open
        x = -.49+.085*i; h = .135+.012*((i*7) % 3); k.bar(("faces:#a9803f", "faces:#7c2f22", "faces:#c6b68a")[(i*5) % 3], (x, ys[4]+.011+h/2, .03), (.074, h, .074), .0015)
        with k.at(x, ys[4]+.011+h*.55, .0673): k.art("faces", plate_face(["VALVE", "one"], .056, .050, "cream"), .056, .050, .0005)
    with k.at(.44, ys[4]+.011, .02): k.bar("faces:#a9803f", (0, .050, 0), (.20, .10, .12), .002); k.plate("RETURN TO MAKER", .15, .030, "cream", y=.05) if False else None
    dead = ["ran 11 004 h", "went out laughing", "dropped. my fault", "first one, 14 Mar", "9 211 h", "never worked", "lit the whole night", "gone blue"]
    for i, t in enumerate(dead):                                               # the kept dead, each on its own label
        x = -.49+.14*i
        k.bar(ok, (x, ys[0]+.022, .05), (.095, .024, .095), .003)
        def draw(d, w, h, t=t): d.rectangle((0, 0, w, h), fill="#e0d3ab"); words = t.split(" "); m = (len(words)+1)//2; [d.text((w/2, h*(.3+.4*j)), " ".join(q), font=hand(h*.56), fill="#182440", anchor="mm") for j, q in enumerate((words[:m], words[m:]))]
        k.art("faces", A.put("dead"+t, w=300, h=132, draw=draw), .128, .056, .115, x, ys[0]+.040)
    with k.at(0, H-.045, f): k.bar(ok, (0, 0, -.008), (W-.05, .046, .014), .003); k.plate("SPARE VALVES", .30, .030, y=0)
    sc.mesh("Rack", k); sc.bank("Good", "st", (12, 1, 3), (.088, .28, .088), (0, ys[1]+.011, .095), level=0.0, dead=0.0); sc.bank("Power", "power", (10, 1, 2), (.108, .28, .115), (0, ys[2]+.011, .075), level=0.0, dead=0.0, random_seed=4); sc.bank("Small", "small", (26, 1, 6), (.042, .28, .042), (0, ys[3]+.041, .110), level=0.0, dead=0.0, random_seed=5)
    sc.bank("Dead", "power", (8, 1, 1), (.14, .28, .1), (0, ys[0]+.034, .045), level=0.0, dead=0.0, random_seed=6)
    sc.box((0, H/2, 0), (W, H, D)); sc.write()
# ------------------------------------------------------------------ the still point
def still_point():
    sc = Scene("still_point"); k = K(); q = 1.30
    for r, w, m in ((q, .012, "brass"), (q-.05, .004, "brass")): k.grid(m, [[((r+a)*C(2*PI*i/96), .0022, (r+a)*S(2*PI*i/96)) for i in range(97)] for a in (-w/2, w/2)], flip=False); k.grid(m, [[((r+a)*C(2*PI*i/96), .0022, (r+a)*S(2*PI*i/96)) for i in range(97)] for a in (w/2, -w/2)])
    def legend(d, w, h): d.rectangle((0, 0, w, h), fill="#a88a52"); ctext(d, w/2, h/2, "NO IRON PAST THIS LINE", gothic(h*.62), INK)
    with k.at(0, .0035, q+.10, rx=-90): k.bar("brass", (0, 0, -.001), (.52, .060, .003), .001); k.art("faces", A.put("noiron", w=900, h=100, draw=legend), .50, .050, .0008); k.screws(.49, .036, .004, "brass")
    # plinth: a stone drum on two steps
    k.lathe("stone", [(.36, 0), (.36, .055), (.352, .063)], 48); k.lathe("stone", [(.30, .063), (.30, .115), (.292, .123)], 48)
    k.lathe("stone", [(.232, .123), (.222, .145), (.215, .18), (.212, .80), (.216, .835), (.235, .865), (.255, .875), (.255, .915), (.249, .922)], 48)
    top = .922; k.lathe("slate_board", [(.215, top), (.215, top+.014), (.209, top+.020)], 48); y = top+.020
    for a in (90, 210, 330): a = math.radians(a); k.cyl("brass", (.19*C(a), y, .19*S(a)), .012, .010, 14, .002); k.cyl("brass", (.19*C(a), y+.010, .19*S(a)), .005, .010, 10)
    k.lathe("brass", [(.166, y), (.166, y+.007), (.160, y+.010), (.150, y+.010)], 48, cap_top=False)     # seat for the jar
    def ringf(d, w, h):                                                          # silvered circle, zero toward the reader
        d.rectangle((0, 0, w, h), fill="#b9b6aa"); c = w/2; pt = lambda a, r: (c+c*r*S(math.radians(a)), c+c*r*C(math.radians(a)))
        for a in range(360):
            o = a if a < 180 else a-360; d.line((pt(a, .97), pt(a, .90 if o % 10 == 0 else .925 if o % 5 == 0 else .945)), fill=INK, width=5 if o % 10 == 0 else 3)
        for a in range(0, 360, 10): o = a if a < 181 else 360-a; ctext(d, *pt(a, .845), str(o), gothic(c*.052), INK)
        d.ellipse((c*.24, c*.24, c*1.76, c*1.76), outline=INK, width=3); d.ellipse((c*.27, c*.27, c*1.73, c*1.73), fill="#9c988a"); d.line((pt(0, .72), pt(0, .60)), fill=INK, width=6); d.line((pt(180, .72), pt(180, .60)), fill=INK, width=6)
    with k.at(0, y+.030, 0, rx=-90): k.art_disc("faces", A.put("silver", w=700, h=700, draw=ringf), .132, 0, sides=64)
    k.lathe("brass", [(.134, y), (.134, y+.032), (.131, y+.0325)], 64, cap_top=False)
    hy = y+.44                                                                   # two pillars and the torsion head
    for s in (-1, 1): k.cyl("brass", (s*.112, y+.028, 0), .0042, hy-y-.030, 12); k.lathe("brass", [(.009, 0), (.009, .006), (.0045, .012)], 14, (s*.112, y+.030, 0))
    k.bar("brass", (0, hy, 0), (.240, .009, .016), .003); k.cyl("brass", (0, hy+.0045, 0), .020, .008, 24, .001); k.cyl(BK, (0, hy+.0125, 0), .015, .010, 24, .002); k.cyl("brass", (0, hy+.022, 0), .004, .010, 10)
    ny = y+.060; k.tube("faces:#cfc6a8", [(0, ny, 0), (0, hy, 0)], .0008, 5, False)
    k.cyl("brass", (0, ny-.006, 0), .0035, .020, 10); k.cyl("faces:#e9eef0", (0, ny+.013, 0), .0005, .001, 6)
    for s, m in ((1, "blued"), (-1, "steel_bright")): k._patch(m, [(0, ny+.0016, s*.118), (.0085, ny+.0016, 0), (0, ny+.0042, 0), (-.0085, ny+.0016, 0), (0, ny, 0)], [(0, 0)]*5, [(0, 1, 2), (0, 2, 3), (0, 4, 1), (0, 3, 4)] if s > 0 else [(0, 2, 1), (0, 3, 2), (0, 1, 4), (0, 4, 3)], False)
    with k.at(0, ny+.022, 0): k.box("mercury", (-.007, -.007, -.0008), (.007, .007, .0008)); k.box("brass", (-.0015, -.014, -.0006), (.0015, -.006, .0006))
    # lamp and scale: a beam from the lamp to the mirror and back to a curved opal scale; the spot sits on nought
    k.lathe("brass", [(.030, y), (.030, y+.006), (.008, y+.010)], 24, (.0, 0, .0)) if False else None
    with k.at(0, 0, 0):
        L = .262; yy = y+.150
        def scale(d, w, h):
            d.rectangle((0, 0, w, h), fill="#efe6cc")
            for i in range(-50, 51): x = w/2+i*w*.0092; d.line((x, h*.02, x, h*(.40 if i % 10 == 0 else .30 if i % 5 == 0 else .20)), fill=INK, width=4 if i % 10 == 0 else 3)
            for i in range(-50, 51, 10): ctext(d, w/2+i*w*.0092, h*.62, str(abs(i)), gothic(h*.34), INK)
        f = A.put("lampscale", w=900, h=110, draw=scale); u0, v0, u1, v1 = f; n = 24; P, U = [], []
        for v, h in ((v1, yy-.016), (v0, yy+.016)):
            for i in range(n+1): a = math.radians(-34+68*i/n); P.append((L*S(a), h, -L*C(a)+0)); U.append((u0+(u1-u0)*i/n, v))
        T = [];  [T.extend([(i, i+1, n+2+i), (i, n+2+i, n+1+i)]) for i in range(n)]; k._patch("faces_lit", P, U, T)
        k.grid("brass", [[(1.008*p[0], p[1]+(-.004 if j == 0 else .004), 1.008*p[2]) for p in P[j*(n+1):(j+1)*(n+1)]] for j in (1, 0)])
        for s in (-30, 30): a = math.radians(s); k.rod("brass", (.244*S(a), top-.004, -.244*C(a)), (L*1.01*S(a), yy-.018, -L*1.01*C(a)), .0045, 8)
        k.cyl; b = K(); b.box("arc", (-.0016, yy-.013, -L+.0012), (.0016, yy+.0155, -L+.0022))                                          # the spot: a hairline of light on 0
        sc.mesh("Spot", b, shadow=False)
        with k.at(.262, top, -.045): pass
        with k.at(.232, top+.0, .02):                                            # little lamp house at the side
            k.cyl("brass", (0, -.002, 0), .026, .006, 20, .002); k.cyl("brass", (0, .004, 0), .005, .135, 10)
            with k.at(0, .160, 0, rz=90): k.lathe(BK, [(.017, -.045), (.020, -.040), (.020, .030), (.016, .036), (.011, .062), (.009, .062)], 20, cap_top=False, cap_bottom=True); k.disc("faces_lit:#ffd9a0", (0, .050, 0), .010, (0, 1, 0), 14)
            k.cable("cloth:#4a2a1c", [(.045, .160, 0), (.075, .15, 0), (.085, .05, .01), (.060, -.20, .01), (.045, -.55, .01), (.06, -.80, .01), (.11, -.915, .02), (.30, -.916, .05), (.9, -.917, .02), (1.02, -.917, .0)], .0038, 6)
    # the zeros: a card in a brass frame on the plinth's face
    Z = [("3 Mar", "0"), ("19 Apr", "0"), ("7 Jun", "0"), ("21 Jun", "0  storm"), ("2 Aug", "0"), ("30 Sep", "0"), ("14 Nov", "0  ghost"), ("25 Dec", "0"), ("31 Dec", "0")]
    def zeros(d, w, h):
        d.rectangle((0, 0, w, h), fill="#e9dfc2"); ctext(d, w/2, h*.075, "DEVIATION AT CENTRE", gothic(h*.060), INK); d.line((w*.08, h*.13, w*.92, h*.13), fill=INK, width=4)
        for i, (a, b_) in enumerate(Z): yy_ = h*(.20+.086*i); d.text((w*.10, yy_), a, font=hand(h*.085), fill="#22304e", anchor="lm"); d.text((w*.46, yy_), b_, font=hand(h*.095), fill="#22304e", anchor="lm"); d.line((w*.08, yy_+h*.042, w*.92, yy_+h*.042), fill="#b8ad8e", width=2)
    with k.at(0, .56, .2145): k.bar("brass", (0, 0, .001), (.176, .246, .010), .002); k.art("faces", A.put("zeros", w=440, h=620, draw=zeros), .160, .230, .0066)
    for s in (-1, 1): k.box("brass", (s*.06-.006, .56-.1, .195), (s*.06+.006, .56+.1, .2145))
    sc.mesh("Plinth", k); j = K(); J = [(.157, y+.008), (.157, y+.36), (.152, y+.42), (.135, y+.475), (.10, y+.512), (.05, y+.530), (.012, y+.534)]; j.lathe("bell_glass", J, 48, cap_top=False); j.lathe("bell_glass", [(.012, y+.534), (.009, y+.545), (.016, y+.556), (.018, y+.566), (.012, y+.577), (.001, y+.580)], 20, cap_top=False); sc.mesh("Jar", j, shadow=False)
    sc.node("Light", "SpotLight3D", pos=(0, 2.3, .55), rot=(-68, 0, 0), light_color="Color(1, 0.86, 0.68, 1)", light_energy=4.5, spot_range=3.6, spot_angle=17.0, spot_angle_attenuation=1.4, shadow_enabled="true", light_size=.02)
    for a in (0, 45): sc.box((0, .5, 0), (.44, 1.0, .44), (0, a, 0))
    sc.box((0, 1.22, 0), (.30, .56, .30)); sc.write()
    # what was left outside the ring
    sc = Scene("iron_tray_stand"); k = K()
    for i in range(3):
        with k.at(ry=120*i+30): k.cable("oak_joinery_v", [(.02, .30, 0), (.07, .17, 0), (.17, .07, 0), (.215, .012, 0)], .013, 8)
    k.lathe("oak_joinery_v", [(.018, .22), (.026, .28), (.019, .36), (.017, .62), (.024, .70), (.040, .735)], 20); k.lathe("oak_joinery_h", [(.19, .735), (.195, .745), (.195, .757), (.190, .762), (.178, .762), (.174, .755)], 40, cap_top=False); k.disc("oak_joinery_h", (0, .755, 0), .175, (0, 1, 0), 40); k.disc("felt_green", (0, .7556, 0), .168, (0, 1, 0), 40)
    t = .756
    with k.at(-.055, t, .035, ry=25):                                            # wristwatch, off and lying on its side strap
        k.cyl("steel_bright", (0, .001, 0), .019, .009, 24, .002); k.disc("faces:#ece5d0", (0, .0104, 0), .0158, (0, 1, 0), 24); k.box("faces:#15130f", (-.0006, .0105, -.012), (.0006, .0109, 0)); k.box("faces:#15130f", (0, .0105, -.0006), (.008, .0109, .0006)); k.rod("steel_bright", (.019, .0055, 0), (.0225, .0055, 0), .0022, 8)
        for s in (-1, 1): k.grid("leather", [[(x, .006+.007*S(min(1, i/7)*PI*.9)+.0002, s*(.017+.0105*i)) for x in (-.0085+.0002*i, .0085-.0002*i)] for i in range(8)]); k.grid("leather", [[(x, .006+.007*S(min(1, i/7)*PI*.9), s*(.017+.0105*i)) for x in (.0085-.0002*i, -.0085+.0002*i)] for i in range(8)])
    with k.at(.06, t, .055):                                                     # keys on a ring
        k.tube("steel_bright", [(.017*C(2*PI*a/20), .002, .017*S(2*PI*a/20)) for a in range(21)], .0011, 5, caps=False)
        for a, l in ((200, .046), (235, .052), (275, .040)):
            with k.at(.017*C(math.radians(a)), .003, .017*S(math.radians(a)), ry=-a): k.bar("brass" if l > .05 else "steel_bright", (.010, 0, 0), (.022, .0022, .018), .001); k.bar("brass" if l > .05 else "steel_bright", (.02+l/2, 0, 0), (l, .0022, .005), .0008); k.bar("steel_bright", (.014+l, 0, .005), (.009, .002, .008), .0006)
    with k.at(.035, t, -.065, ry=-20): k.bar("faces:#5a1d16", (0, .006, 0), (.088, .011, .018), .004); k.bar("steel_bright", (-.046, .006, 0), (.006, .010, .017), .002); k.bar("steel_bright", (.03, .0065, -.011), (.055, .0014, .009), .0006)
    with k.at(-.06, t, -.06): k.tube("steel_bright", [(-.02, .0015, .0), (.02, .0015, .004)], .0011, 5); k.tube("steel_bright", [(-.016, .0015, .014), (.022, .0015, .006)], .0011, 5); k.cyl("brass", (.0, 0, .035), .011, .0018, 20); k.cyl("steel_bright", (.016, 0, .042), .010, .0016, 20)
    sc.mesh("Stand", k); sc.box((0, .38, 0), (.34, .76, .34)); sc.write()
# ------------------------------------------------------------------ the ship, 1:512
AX = [norm(a) for a in ((.351, .902, .251), (.906, -.395, .155), (.239, .173, -.956))]
def ship():
    sc = Scene("ship_model", "ship_model.gd"); k = K(); s = 1/512; cy = .335; o = (0, cy, 0); n = 96
    def frame(a): t = norm(cross(a, (0, 1, 0) if abs(a[1]) < .9 else (1, 0, 0))); return t, cross(a, t)
    def P(a, r, h, th): t, b = frame(a); return tuple(r*C(th)*t[i]+r*S(th)*b[i]+h*a[i] for i in range(3))
    def loop(m, a, r, w, th, flat, c=(0, 0, 0), mat="model_black", nn=n):
        """Ring about axis a: section th by w; flat = washer."""
        x, y = (w/2, th/2) if flat else (th/2, w/2); sec = [(-x, -y), (x, -y), (x, y), (-x, y)]
        for i in range(4): p, q = sec[i], sec[(i+1) % 4]; m.grid("brass" if i == 3 and mat == "model_black" else mat, [[add(c, P(a, r+e[0], e[1], 2*PI*j/nn)) for j in range(nn+1)] for e in (p, q)], flip=True)
    a1, a2, a3 = AX; body = K(); T = .0030
    for a, r, w in ((a2, 77.4*s, 4.5*s), (a3, 115.4*s, 5*s)): loop(body, a, r, w, T, False)
    loop(body, (0, 1, 0), 38*s, 3.4*s, .0026, True)
    for a, r0, r1, e0, e1 in ((a3, 41, 71, 38, 77.4), (a1, 79, 109, 77.4, 115.4), (a2, 117, 147, 115.4, 147)):   # drums on the pivots; a pin joins each to its loops
        for g in (-1, 1):
            p, q = (mul(a, g*r0*s), mul(a, g*r1*s)); body.tube("model_black", [p, add(p, mul(a, g*.002)), sub(q, mul(a, g*.002)), q], [3.3*s, 4*s, 4*s, 3.3*s], 20); body.tube("brass", [mul(a, g*e0*s), mul(a, g*e1*s)], .9*s, 10)
            for f in (.28, .5, .72): u = mul(a, g*(r0+(r1-r0)*f)*s); body.tube("brass", [sub(u, mul(a, .0004)), add(u, mul(a, .0004))], 4.12*s, 20, caps=False)
    halo = K(); loop(halo, a1, 144*s, 6*s, .0030, True)
    for g in (-1, 1): loop(halo, a2, 5.2*s, 6*s, .0022, False, mul(a2, g*144*s), nn=28)
    body.lathe("gold", [(13*s*C(t), 13*s*S(t)) for t in [-PI/2+PI*i/20+(.001 if i == 0 else 0) for i in range(21)]], 36, cap_top=False)
    for i in range(7): t = 2*PI*i/7+.3; body.lathe("brass", [(.0005, -.0034), (.0024, -.002), (.0024, .001), (.0008, .0026)], 10, (38*s*C(t), -.0045, 38*s*S(t)))
    sc.mesh("Ship", body, pos=o); sc.mesh("Halo", halo, pos=o)
    k.lathe("model_black", [(.128, 0), (.128, .010), (.118, .016), (.112, .026), (.050, .034), (.018, .040), (.008, .052)], 48); k.tube("brass", [(0, .045, 0), (0, cy-13*s+.002, 0)], [.0042, .0026], 12); k.lathe("brass", [(.1288, .0035), (.1288, .0065)], 48, cap_top=False)
    with k.at(0, .0285, .083, rx=-82): k.bar("brass", (0, 0, .0), (.084, .026, .002), .0006); k.art("faces", plate_face("1 : 512", .080, .022, "cream", .014), .080, .022, .0012)
    sc.mesh("Base", k); sc.box((0, .30, 0), (.30, .60, .30)); sc.write()
    sc = Scene("model_pedestal"); k = K(); H = .92; k.bar("oak_joinery_v", (0, H/2, 0), (.36, H-.10, .36), .006); k.bar(RIB, (0, .035, 0), (.40, .07, .40), .005); k.bar("oak_joinery_h", (0, H-.022, 0), (.44, .044, .44), .008); k.bar("slate_board", (0, H+.004, 0), (.38, .008, .38), .002)
    for g in (-1, 1): k.bar("oak_joinery_v", (g*.165, H/2, .182), (.03, H-.12, .010), .003); k.bar("oak_joinery_h", (0, H/2+g*.37, .182), (.30, .05, .010), .003)
    sc.mesh("Pedestal", k); sc.box((0, H/2, 0), (.44, H, .44)); sc.write()
# ------------------------------------------------------------------ two of my own
def recorder():
    sc = Scene("loop_recorder"); k = K(); W, D, H = .66, .56, 1.02; cabinet(k, W, D, H); k.bar(CREAM_, (0, .53, D/2-.012), (W-.052, .80, .022), .004)
    with k.at(0, .53, D/2-.001): k.screws(W-.11, .73, .005); k.louvres(CREAM_, .44, .26, 8, y=-.20); k.plate(["FOUR PENS", "the lift, the two sides, and the turn"], .34, .062, y=.29, screws=True); [k.knob(.017, a, x=-.18+.12*i, y=.14, scale=knob_scale([0, 2, 4, 6, 8, 10], .038, minor=1), sr=.036) for i, a in enumerate((-40, 20, 70, -10))]; [k.lamp(("#4a6ad0", "#d04030", "#50a868", "#e8c890")[i], -.18+.12*i, .205, .006) for i in range(4)]
    for s in (-1, 1): P = [(s*(W/2-.012), y, z) for y, z in ((H, .28), (H+.05, .28), (H+.42, -.16), (H+.42, -.27), (H, -.27))]; k.tube; T = [(0, i, i+1) for i in range(1, 4)]; [k._patch(GREEN, [(p[0]+e, p[1], p[2]) for p in P], [(0, 0)]*5, T+[t[::-1] for t in T], False) for e in (-.011, .011)]; k.grid(GREEN, [[(p[0]-.011, p[1], p[2]), (p[0]+.011, p[1], p[2])] for p in P[1:4]], smooth=False, flip=True)
    k.box(GREEN, (-W/2+.02, H, -.27), (W/2-.02, H+.42, -.26)); k.bar(GREEN, (0, H+.415, -.215), (W-.02, .014, .12), .003)
    a = math.degrees(math.atan2(.44, .37)); ang = -(90-a)                       # chart bed leans back
    with k.at(0, H+.235, .06, rx=ang):
        k.bar("steel_greygreen", (0, 0, -.020), (W-.05, .56, .012), .002); w = .40; L = .50
        k._patch("recorder", [(-w/2, -L/2, -.012), (w/2, -L/2, -.012), (w/2, L/2, -.012), (-w/2, L/2, -.012)], [(0, L/1.2), (1, L/1.2), (1, 0), (0, 0)], [(0, 1, 2), (0, 2, 3)], False)
        for s in (-1, 1): k.rod(BK, (-w/2-.02, s*(L/2+.012), -.004), (w/2+.02, s*(L/2+.012), -.004), .020, 18); [k.rod("steel_bright", (e*(w/2+.02), s*(L/2+.012), -.004), (e*(w/2+.045), s*(L/2+.012), -.004), .010, 12) for e in (-1, 1)]
        k.bar("steel_bright", (0, L/2-.075, .016), (w+.10, .020, .010), .002)
        for i, c in enumerate(("#1d2c6a", "#8c2018", "#205c34", "#1c1a18")):
            x = (-.38+.25*i)*w; k.rod("steel_bright", (x, L/2-.072, .018), (x+.006, L/2-.005, .030), .003, 6); k.bar("faces:"+c, (x, L/2-.090, .012), (.012, .030, .020), .003); k.rod("steel_bright", (x, L/2-.104, .008), (x, L/2-.112, -.011), .0016, 6)
    for i in range(1): k.cable("paper_chart", [(0, 0, 0), (0, 0, .001)], .0001, 3, 1)
    with k.at(0, H+.002, .262): pass
    sc.mesh("Recorder", k); sc.node("Glow1", "OmniLight3D", pos=(0, H+.50, .22), light_color="Color(1, 0.85, 0.66, 1)", light_energy=.16, omni_range=1.1); sc.box((0, .55, 0), (W, 1.10, D)); sc.box((0, 1.2, -.14), (W, .46, .26)); sc.write()
def comparator():
    sc = Scene("comparator", "comparator.gd"); k = K(); W, D, H = 1.16, .60, .96; cabinet(k, W, D, H); k.bar(CREAM_, (0, .53, D/2-.012), (W-.052, .80, .022), .004)
    with k.at(0, .53, D/2-.001): k.screws(W-.11, .73, .005); k.louvres(CREAM_, .70, .24, 7, y=-.22)
    th = 24; y0 = H+.02
    for s in (-1, 1): P = [(s*(W/2-.012), y, z) for y, z in ((H, .29), (H+.06, .29), (H+.56, .07), (H+.56, -.28), (H, -.28))]; T = [(0, i, i+1) for i in range(1, 4)]; [k._patch(GREEN, [(p[0]+e, p[1], p[2]) for p in P], [(0, 0)]*5, T+[t[::-1] for t in T], False) for e in (-.011, .011)]; k.grid(GREEN, [[(p[0]-.011, p[1], p[2]), (p[0]+.011, p[1], p[2])] for p in P[1:4]], smooth=False, flip=True)
    k.box(GREEN, (-W/2+.02, H, -.28), (W/2-.02, H+.55, -.27)); k.bar(GREEN, (0, H+.553, -.105), (W-.02, .014, .35), .004)
    with k.at(0, H+.31, .168, rx=-math.degrees(math.atan2(.22, .50))):
        k.bar(CREAM_, (0, 0, -.012), (W-.05, .535, .022), .004); k.screws(W-.09, .49, .005)
        for s, t in ((-1, "WHAT IS THERE"), (1, "THE GHOST")):
            with k.at(s*.245, .035):
                for q, m, z in ((.186, BK, .030), (.170, "steel_bright", .022)):
                    n = 48; R = lambda r, zz: [(r*(C(2*PI*i/n))/((abs(C(2*PI*i/n))**4+abs(S(2*PI*i/n))**4)**.25), r*S(2*PI*i/n)/((abs(C(2*PI*i/n))**4+abs(S(2*PI*i/n))**4)**.25), zz) for i in range(n)]
                    k.grid(m, [R(q, 0), R(q, z), R(q-.008, z+.004), R(q-.018, z), R(q-.022, .0)], close_u=True)
                k.plate(t, .19, .030, y=-.225)
        k.bar(BK, (0, -.20, .002), (.075, .075, .006), .002); k.plate("BLINK", .065, .018, y=-.2475)
        for i in range(2): k.knob(.018, 30-70*i, x=(-.497+.994*i), y=.15); k.knob(.018, -20+70*i, x=(-.497+.994*i), y=.06); k.lamp(x=-.497+.994*i, y=-.05)
    al = -math.degrees(math.atan2(.22, .50)); r = rot(al); loc = lambda x, y, z: tuple(a+b for a, b in zip((0, H+.31, .168), tuple(sum(r[i][j]*(x, y, z)[j] for j in range(3)) for i in range(3))))
    for i, s in enumerate((-1, 1)): t = K(); t.art_dome("relief", .168, .020, 40, sq=4); sc.mesh(f"Tube{i}", t, pos=loc(s*.245, .035, .004), rot=(al, 0, 0), shadow=False, instance_shader_parameters__channel=i)
    l = K(); l.rod("steel_bright", (0, 0, 0), (0, .045, .020), .005, 8); l.lathe(BK, [(.006, 0), (.010, .006), (.010, .018), (.005, .024)], 12, (0, .043, .020)); sc.mesh("Lever", l, pos=loc(0, -.20, .006), rot=(al, 0, 28))
    k.bar(RIB, (0, H+.005, .29), (W, .016, .05), .004); sc.mesh("Case", k); sc.node("Glow1", "OmniLight3D", pos=loc(-.24, .03, .25), light_color="Color(0.5, 1, 0.65, 1)", light_energy=.10, light_specular=0.0, omni_range=1.3); sc.node("Glow2", "OmniLight3D", pos=loc(.24, .03, .25), light_color="Color(0.62, 0.5, 1, 1)", light_energy=.12, light_specular=0.0, omni_range=1.3)
    sc.box((0, .55, 0), (W, 1.10, D)); sc.box((0, 1.3, -.08), (W, .44, .40)); sc.write()
def build(): console(); chair(); plotters(); core_memory(); tape_unit(); drum_store(); teleprinter(); spare_valves(); still_point(); ship(); recorder(); comparator()
if __name__ == "__main__": build()
