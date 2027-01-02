"""Builds every personal prop: uv run --with numpy python gen/build.py [name ...]"""
import random, sys
from pkit import *
import gen_cloth as gc
ALL = {}
def prop(note):
    def deco(fn):
        def run(): p = Prop(fn.__name__, note); fn(p, p.m); p.save()
        ALL[fn.__name__] = run; return run
    return deco
# ---------------------------------------------------------------- shared shapes
def table(m, w, d, h, leg=.045, c=(0, 0), mat="oak", apron=.08, t=.026):
    x, z = c; m.box(mat, (x, h-t/2, z), (w, t, d), .004)
    for sx in (-1, 1):
        m.box("oakv", (x+sx*(w/2-.05), h-t-apron/2, z), (.02, apron, d-.1), .002)
        for sz in (-1, 1): m.tube("oakv", [(x+sx*(w/2-.05), 0, z+sz*(d/2-.05)), (x+sx*(w/2-.05), h-t-.001, z+sz*(d/2-.05))], [leg*.45, leg*.72], 4)
    for sz in (-1, 1): m.box(mat, (x, h-t-apron/2, z+sz*(d/2-.05)), (w-.1, apron, .02), .002)
def mug(m, c, mat="cream", r=.039, h=.085, full=True, ry=0):
    with m.at(c, ry=ry):
        m.turn(mat, [(r*.9, 0), (r, .006), (r, h-.002), (r-.0015, h), (r-.003, h-.002), (r-.003, .006), (.001, .005)], sides=28, cap_top=False, cap_bottom=True)
        m.turn("black", [(r+.0004, h-.005), (r+.0004, h-.0008), (r-.002, h+.0008)], sides=28, cap_top=False)
        m.torus(mat, (r, h*.5, 0), .026, .004, 14, 8, -90, 90, "z")
        if full: m.disc("ebony", (0, h*.78, 0), r-.003, (0, 1, 0), 28)
def pencil(m, c, L=.16, mat="pencil_b", ry=0, r=.0037, tip=True, **k):
    with m.at((c[0], c[1]+r, c[2]), ry=ry, **k):
        m.tube(mat, [(0, 0, L/2), (0, 0, -L/2+.018)], r, 6); m.tube("boxwood", [(0, 0, -L/2+.018), (0, 0, -L/2+.004)], [r, .0011], 8); m.tube("graphite", [(0, 0, -L/2+.004), (0, 0, -L/2)], [.0011, .0003], 6)
def leaf(m, mat, b, d, L=.09, W=.04, curl=.25, up=(0, 1, 0)):
    d = mk.norm(d); s = mk.norm(mk.cross(d, up) if abs(mk.dot(d, up)) < .97 else (1, 0, 0)); u = mk.cross(s, d); rows = []
    for i in range(6):
        t = i/5; w = W/2*math.sin(math.pi*min(1, t**.8*.97+.02)); drop = -curl*L*t*t
        c = [b[k]+d[k]*L*t+u[k]*drop for k in range(3)]; rows.append([tuple(c[k]+s[k]*w*q+u[k]*abs(q)*w*.3 for k in range(3)) for q in (-1, 0, 1)])
    m.grid(mat, rows)
def slab(m, mat, pts, y0, y1, side=None):
    """Extruded outline of (x, z) points."""
    n = len(pts); cx, cz = sum(p[0] for p in pts)/n, sum(p[1] for p in pts)/n; A = sum(pts[i][0]*pts[(i+1) % n][1]-pts[(i+1) % n][0]*pts[i][1] for i in range(n))
    if A > 0: pts = pts[::-1]
    for y, f2 in ((y1, False), (y0, True)):
        P = [(cx, y, cz)]+[(x, y, z) for x, z in pts]; T = [(0, 1+i, 1+(i+1) % n) for i in range(n)]; m._need(mat); m._patch(mat, P, [(p[0], p[2]) for p in P], [t[::-1] for t in T] if f2 else T, False)
    m.grid(side or mat, [[(x, y0, z) for x, z in pts], [(x, y1, z) for x, z in pts]], close_u=True)
def garment(m, mat, at, rot, buttons=(), button_mat="porcelain", cols=64, **k):
    g = gc.Mesh(); gc.hanging_garment(g, mat, (0, 0, -.02), buttons=buttons, button_mat=button_mat, cols=cols, **k)
    for q, (P, UV, N, F) in enumerate(g.parts[mat][:2]):   # even out the saw-toothed hem
        if len(P) % (cols+1): continue
        A = np.array(P).reshape(-1, cols+1, 3); Y = A[:, :-1, 1].copy(); mean = Y.mean(1, keepdims=True)
        for _ in range(14): Y = .5*Y+.25*np.roll(Y, 1, 1)+.25*np.roll(Y, -1, 1)
        Y = mean+(Y-mean)*.5; A[:, :-1, 1] = Y; A[:, -1, 1] = Y[:, 0]; g.parts[mat][q] = (A.reshape(-1, 3), UV, N, F)
    with m.at(at, ry=rot):
        for mt, parts in g.parts.items():
            for P, UV, N, F in parts: m.arr(mt, P, np.asarray(F), UV, N)
def hanger(m, at, rot, hook=.06):
    with m.at(at, ry=rot):
        m.tube("oak", smooth([(-.2, -.085, 0), (-.1, -.03, 0), (0, -.005, 0), (.1, -.03, 0), (.2, -.085, 0)], 4), .009, 8)
        m.tube("bright", [(0, 0, 0), (0, hook-.02, 0)], .002, 6); m.torus("bright", (0, hook, 0), .02, .002, 14, 6, -90, 150, "z")
# ---------------------------------------------------------------- 1. chess
CH = {}
def pieces():
    if CH: return CH
    for n, P, N, UV, F in gltf("chess_set", lambda n: n.startswith("piece_")):
        _, kind, col = n.split("_")[:3]; k = (kind, col)
        if k in CH: continue
        lo, hi = P.min(0), P.max(0); P = P-[(lo[0]+hi[0])/2, lo[1], (lo[2]+hi[2])/2]; CH[k] = (P*[-1, 1, -1], N*[-1, 1, -1], UV, F)
    return CH
KN = dict(p="pawn", r="rook", n="knight", b="bishop", q="queen", k="king")
def piece(m, ch, pos, sc, ry=0, mats=("boxwood", "ebony"), rx=0, rz=0):
    w = ch.isupper(); P, N, UV, F = pieces()[(KN[ch.lower()], "white" if w else "black")]
    with m.at(pos, ry=ry, rx=rx, rz=rz, sc=sc): m.arr(mats[0 if w else 1], P, F, UV, N)
def board(m, s, fen, psc, y=0., frame=.028, t=.018, seed=1):
    r = random.Random(seed); W = 8*s+2*frame
    for q in (-1, 1): m.box("walnut", (0, y+t/2, q*(4*s+frame/2)), (W, t, frame), .003); m.box("walnut", (q*(4*s+frame/2), y+t/2, 0), (frame, t, 8*s), .003)
    m.box("walnut", (0, y+t/2-.001, 0), (8*s, t-.002, 8*s), 0)
    for a in range(8):
        for b in range(8): m.box("boxwood" if (a+b) % 2 else "walnut", ((a-3.5)*s, y+t-.0015, (3.5-b)*s), (s-.0003, .003, s-.0003), 0)
    for i, row in enumerate(fen.split()[0].split("/")):
        a = 0
        for ch in row:
            if ch.isdigit(): a += int(ch); continue
            piece(m, ch, ((a-3.5)*s+r.gauss(0, s*.035), y+t, (i-3.5)*s+r.gauss(0, s*.035)), psc, r.gauss(0, 7)); a += 1
NOW = "1r2k1r1/pbppnp1p/1bn2P2/8/Q7/B1PB1N1q/P4PPP/3RR1K1"; PREV = "1r2k1r1/pbppnp1p/1bn2P2/7q/Q7/B1PB1N2/P4PPP/3RR1K1"
RG = {19: "RADIOGRAM  ·  Q7TL to Q2AR  ·  31 DEC\n\n19 ... QH3\n\nHAPPY NEW YEAR. THE BOOK SAYS I TAKE THE KNIGHT AND LOSE BEAUTIFULLY. QH3 INSTEAD. MATE ON G2 UNLESS YOU OBJECT.\n\n(in pen: hm.)",
      18: "RADIOGRAMS, newest on top, one every six days\n\n18 ... RG8   YOUR PAWN ON F6 IS VERY RUDE. WIND HERE 50 KNOTS. GENERATOR HAS A COUGH.\n17 ... GXF6   HAD TO. SAW IT AN HOUR AFTER I SENT. COOK HAS TAKEN YOUR SIDE.\n16 ... QH5   I GAVE IT A WHOLE EVENING. WE HAD TINNED PEACHES. WHAT DID YOU HAVE.\n\n(in pen: a lemon)"}
@prop("Correspondence chess: the game now, a travelling set one move behind, radiograms on a spike, a pad of candidates. White (at +Z) is to move and g2 is pinned.")
def chess_table(p, m):
    T = .72; table(m, 1.04, .68, T); p.solid((0, T/2, 0), (1.04, T, .68))
    with m.at((-.17, T, .02)): board(m, .047, NOW, .81)
    for i, c in enumerate("NPP"): piece(m, c, (-.465+.01*(i % 2), T, -.17+.05*i), .81, 40*i)
    for i, c in enumerate("ppp"): piece(m, c, (-.462-.008*(i % 2), T, .1+.045*i), .81)
    with m.at((.355, T, -.2), ry=-12):   # travelling set in its box lid: peg board, one move behind
        m.box("leather", (0, .008, 0), (.19, .016, .19), .004); m.box("leather", (0, .075, -.101), (.19, .15, .012), .004, rx=-12); m.box("felt", (0, .077, -.0935), (.176, .136, .002), 0, rx=-12)
        with m.at((0, .014, 0)): board(m, .0195, PREV, .32, frame=.006, t=.006, seed=3)
        for q in (-.05, .05): m.box("brass", (q, .009, .096), (.016, .009, .003), .001)
    with m.at((.2, T, -.22)):   # spike
        m.turn("lattice", [(.042, 0), (.042, .006), (.036, .010), (.006, .012)], sides=24); m.tube("brass", [(0, .01, 0), (0, .155, 0), (0, .165, 0)], [.0018, .0018, .0002], 8)
        r = random.Random(5)
        for i in range(17): m.page(f"t_radiogram_{16+i%2}" if i < 16 else "t_radiogram_18", (r.gauss(0, .002), .016+.0052*i, .044), .135, .09, .005+r.random()*.006, "paper", n=4, ry=r.gauss(0, 16) if i < 16 else 9)
    m.page("t_radiogram_19", (.285, T+.0012, .02), .172, .1135, .003, "paper", n=4, ry=7)
    m.box("paper", (.19, T+.004, .205), (.126, .008, .18), .001, ry=-8); m.page("t_chess_pad", (.19, T+.0086, .205), .126, .18, ry=-8); pencil(m, (.262, T, .2), .15, "pencil_a", 22)
    mug(m, (.43, T, .17), ry=-35)
    p.inst("Chair", "res://assets/shared/props/reading_chair.tscn", (-.14, 0, .58), (0, 12, 0))
    p.read("LastRadiogram", (.285, T+.02, .02), (.18, .04, .12), RG[19]); p.read("Spike", (.2, T+.08, -.17), (.13, .16, .11), RG[18])
    p.read("Pad", (.19, T+.02, .205), (.13, .05, .18), "20, White (me)\n\ngxh3??   pinned. ha.\nBxh7   Qxf3\nBxe7   Qxg2 mate\nBf1   Qf5, then? and Bd3 again...\n\nsleep on it\nsleep on it\nBf1 ?")
# ---------------------------------------------------------------- 2. the lemon tree
@prop("The one other living thing aboard: a lemon tree on a wheeled stand under a growing lamp, surveyed monthly; herbs beside it; fallen leaves swept up, one missed.")
def lemon_tree(p, m):
    r = random.Random(11); m.turn("oak", [(.25, .07), (.255, .075), (.255, .1), (.25, .105)], sides=32, cap_bottom=True)
    for q in range(4):
        a = math.radians(45+90*q); x, z = .19*math.cos(a), .19*math.sin(a); m.torus("rubber", (x, .028, z), .018, .010, 16, 8, axis="x"); m.box("brass", (x, .05, z), (.03, .04, .02), .002)
    p.inst("Tub", "wooden_bucket_02", (0, .105, 0), sc=.75); m.turn("soil", [(.19, .32), (.12, .332), (.02, .338)], sides=20)
    trunk = smooth([(0, .32, 0), (.012, .48, .01), (-.008, .64, 0), (.01, .78, -.008)]); m.tube("bark", trunk, [.017-.006*i/len(trunk) for i in range(len(trunk))], 9); top = trunk[-1]; tips = []
    for i in range(7):
        a = i*2.4; el = .5+.9*(i/6); L = .30-.06*(i/6); d = (math.cos(a)*math.cos(el), math.sin(el), math.sin(a)*math.cos(el)); b = trunk[-1-(6-i)] if i < 6 else top
        pts = smooth([b, mk.add(b, mk.mul(d, L*.5)), mk.add(mk.add(b, mk.mul(d, L)), (0, .05, 0))], 5); m.tube("bark", pts, [.009-.005*j/len(pts) for j in range(len(pts))], 6)
        for j in range(4):
            s = pts[4+j*2 if 4+j*2 < len(pts) else -1]; a2 = a+r.uniform(-1.5, 1.5); d2 = mk.norm((math.cos(a2), r.uniform(.1, 1.1), math.sin(a2))); e = mk.add(s, mk.mul(d2, r.uniform(.12, .2))); tw = smooth([s, mk.add(mk.mul(mk.add(s, e), .5), (0, .012, 0)), e], 4); m.tube("bark", tw, .0025, 5); tips.append(e)
            for k, q in enumerate(tw[2:]+[e, e]):
                for _ in range(2):
                    a3 = r.uniform(0, 6.28); leaf(m, "leaf_young" if k > 6 and r.random() < .5 else "leaf", q, (math.cos(a3)+d2[0]*.6, r.uniform(-.25, .5), math.sin(a3)+d2[2]*.6), r.uniform(.07, .115), r.uniform(.034, .05), r.uniform(.1, .5))
    low = sorted(tips, key=lambda t: t[1]-t[2]*.35)[:9]
    for i, t in enumerate((low[0], low[2], low[4], low[7])):
        m.tube("bark", [t, mk.add(t, (0, -.035, .01))], .0018, 5); p.inst(f"Lemon{i+1}", "lemon", mk.add(t, (0, -.083, .012)), (r.uniform(-12, 12), r.uniform(0, 360), 0), .95)
    t = low[1]; m.tube("string", [t, mk.add(t, (.004, -.07, .03))], .0008, 4); m.page("t_lemon_tag", mk.add(t, (.004, -.09, .032)), .062, .04, rx=84, ry=-8, back="paper")
    m.box("boxwood", (.10, .93, -.075), (.046, 1.2, .006), .001); m.page("t_tree_ruler", (.10, .93, -.0715), .044, 1.2, rx=90); m.torus("string", (.02, .6, -.03), .042, .0016, 16, 5)
    # growing lamp
    X, Z = -.44, -.26; m.turn("green", [(.15, 0), (.152, .012), (.13, .024), (.02, .034)], (X, 0, Z), 32); m.rod("green", (X, .03, Z), (X, 1.9, Z), .011); m.turn("brass", [(.017, 1.3), (.019, 1.31), (.019, 1.34), (.017, 1.35)], (X, 0, Z), 16)
    arm = smooth([(X, 1.88, Z), (X+.02, 1.99, Z+.01), (X+.2, 2.04, Z+.12), (-.03, 2.03, -.02), (0, 1.98, 0)], 6); m.tube("green", arm, .009, 10)
    with m.at((0, 1.83, 0)):
        m.turn("green", [(.20, 0), (.19, .03), (.12, .085), (.045, .12), (.03, .15), (.012, .16)], sides=36); m.turn("cream", [(.03, .11), (.115, .08), (.185, .028), (.197, .001)][::1], sides=36, cap_top=False); m.turn("bulb", [(.012, .1), (.03, .07), (.036, .045), (.025, .02), (.004, .01)][::-1], sides=18)
    p.s.node("Grow", "SpotLight3D", ".", position=(0, 1.86, 0), rotation_degrees=(-90, 0, 0), light_color="Color(1, 0.92, 0.76, 1)", light_energy=3.2, spot_range=2.6, spot_angle=50.0, spot_attenuation=.9, shadow_enabled=True, shadow_bias=.03)
    p.s.node("GrowSpill", "OmniLight3D", ".", position=(0, 1.72, 0), light_color="Color(1, 0.9, 0.72, 1)", light_energy=.35, omni_range=2.4)
    # herb bench
    B = (.72, -.02); table(m, .78, .34, .44, .04, B, apron=.05); bx, bz = B
    with m.at((bx-.14, .44, bz)):
        for q in (-1, 1): m.box("oak", (0, .03, q*.125), (.40, .06, .012), .002); m.box("oak", (q*.194, .03, 0), (.012, .06, .238), .002)
        m.box("soil", (0, .025, 0), (.376, .045, .238), 0)
        for a in range(6):
            for b in range(4):
                if (a, b) in ((4, 1), (5, 3)): continue
                x, z = -.155+.062*a, -.08+.054*b; h = (.018, .03, .05, .07)[b]*r.uniform(.8, 1.15); m.rod("leaf_young", (x, .045, z), (x, .05+h, z), .0009, 5)
                for k in range(2+b*2): a3 = k*2.4+r.random(); leaf(m, "leaf_young" if b < 3 else "leaf", (x, .05+h*(.55+.45*(k+1)/(2+b*2)), z), (math.cos(a3), .5, math.sin(a3)), .014+.006*b, .008+.003*b, .2)
        for b in range(4): m.box("boxwood", (-.18, .065, -.08+.054*b), (.002, .05, .012), 0)
    for i, (x, z, s) in enumerate(((.15, -.06, 1.), (.27, -.04, .85), (.2, .08, .7))):
        with m.at((bx+x, .44, bz+z), sc=s):
            m.turn("terracotta", [(.038, 0), (.052, .075), (.057, .076), (.058, .1), (.053, .1), (.05, .082), (.001, .081)], sides=24, cap_top=False, cap_bottom=True); m.disc("soil", (0, .084, 0), .05, (0, 1, 0), 20)
            for k in range(26):
                a = k*2.4; rr = .006+.03*math.sqrt(k/26); h = r.uniform(.07, .16) if i == 0 else r.uniform(.04, .1); b = (rr*math.cos(a), .084, rr*math.sin(a)); e = (b[0]*2.0, .084+h, b[2]*2.0); m.tube("leaf", [b, e], .0011, 4)
                for q in range(5 if i == 0 else 4): w = .35+.65*q/4; a4 = a+q*2.1; leaf(m, "leaf" if i != 1 else "leaf_young", tuple(b[t]+(e[t]-b[t])*w for t in range(3)), (math.cos(a4), .3, math.sin(a4)), .030 if i != 2 else .018, .008 if i == 0 else .02, .2)
    p.inst("WateringCan", "watering_can_metal_01", (.5, 0, .32), (0, 62, 0)); p.inst("Dustpan", "dustpan", (-.28, 0, .36), (0, 28, 0))
    for i in range(11): a = r.uniform(0, 6.28); leaf(m, "leaf_dry" if i % 3 else "leaf", (-.235+r.gauss(0, .04), .016+.003*i, .43+r.gauss(0, .032)), (math.cos(a), .05, math.sin(a)), .085, .038, r.uniform(-.2, .3))
    leaf(m, "leaf", (.16, .012, .44), (1, .0, .5), .09, .042, .05)
    p.solid((0, .25, 0), (.5, .5, .5)); p.solid((bx, .25, bz), (.78, .5, .34)); p.solid((X, .95, Z), (.14, 1.9, .14))
    p.read("Tag", mk.add(t, (0, -.09, .03)), (.09, .07, .05), "4 lemons.\n\n1 is for the first visitor.")
# ---------------------------------------------------------------- 3. the dress shirt
SH = dict(length=.76, shoulder=.215, hem=.235, depth=.021, sleeve_len=.60, sleeve_r=.046, folds=.007, lapel_end=.07, rows=30, cols=32, shoulder_drop=.13)
@prop("Six pressed white shirts on a rail, evenly spaced, and tomorrow's turned to face the room with its tie.")
def shirt_rail(p, m):
    Hh, W = 1.52, 1.15
    for q in (-1, 1): m.rod("brass", (q*W/2, .03, 0), (q*W/2, Hh, 0), .012, 14); m.rod("brass", (q*W/2, .03, -.2), (q*W/2, .03, .2), .012, 14); m.turn("brass", [(.012, 0), (.018, .008), (.016, .018), (.004, .024)], (q*W/2, Hh, 0), 16); [m.turn("rubber", [(.016, 0), (.016, .02)], (q*W/2, 0, z), 12) for z in (-.19, .19)]
    m.rod("brass", (-W/2, Hh, 0), (W/2, Hh, 0), .012, 14); m.rod("brass", (-W/2, .12, 0), (W/2, .12, 0), .008, 12)
    for i in range(6):
        x = -.47+.088*i; hanger(m, (x, Hh-.075, 0), 90, .075); garment(m, "cotton", (x-.02, Hh-.07, 0), 90, seed=i, buttons=(.2, .36, .52, .68), **SH)
    hanger(m, (.33, Hh-.075, .03), 0, .075); garment(m, "cotton", (.33, Hh-.07, .0), 180, seed=9, buttons=(.1, .24, .38, .52, .66, .8), **SH)
    with m.at((.33, Hh-.15, .083)):   # tie
        m.box("silk", (0, -.012, .004), (.036, .034, .018), .006); rows = [[((u)*w, y, .004*math.cos(u*2.6)+z) for u in (-1, -.5, 0, .5, 1)] for y, w, z in ((-.025, .013, .004), (-.06, .018, .007), (-.2, .027, .008), (-.38, .037, .006), (-.44, .039, .006), (-.475, .002, .006))]; m.grid("silk", rows, flip=True)
    p.solid((0, .76, 0), (W+.05, 1.52, .42))
@prop("Ironing board with the iron on its heel and a shirt half done.")
def ironing_board(p, m):
    T = .86; L = .62; pts = [(-L, -.17), (-L, .17)]+[(x, w) for x, w in ((.2, .165), (.42, .12), (.56, .065), (.62, .0))]+[(x, -w) for x, w in ((.56, .065), (.42, .12), (.2, .165))]
    slab(m, "oak", [(x*.985, z*.94) for x, z in pts], T-.035, T-.02); slab(m, "oat", pts, T-.022, T-.003); slab(m, "cotton", [(x*1.004, z*1.02) for x, z in pts], T-.016, T)
    for s, z in ((1, .1), (-1, .07)):
        for q in (-1, 1): m.box("oakv", (0, (T-.03)/2, q*z), (.03, 1.16, .02), .003, rz=s*44.5)
        m.rod("oakv", (-s*.40, .02, -.13), (-s*.40, .02, .13), .014)
    m.rod("brass", (0, .42, -.12), (0, .42, .12), .006)
    P, UV, F, nr, nc = gc.drape(gc.rbox((.06, T-.05, 0), (.9, .1, .33), .02), .62, .78, spacing=.024, start=(.12, T+.012, .05), yaw=3, steps=420, iters=10, thick=.006, ruck=.004, seed=4, pins=lambda u, v: abs(u) < .24 and -.15 < v < .03); m.arr("cotton", P, np.asarray(F), UV)
    # iron on its heel: modelled sole down, then stood up
    with m.at((-.47, T+.012, .02), ry=70, rz=0):
        with m.at((0, .004, 0), rx=90):
            o = [(0, -.2), (.018, -.17), (.038, -.12), (.05, -.06), (.053, 0), (0, .004), (-.053, 0), (-.05, -.06), (-.038, -.12), (-.018, -.17)]; slab(m, "bright", o, 0, .014); slab(m, "cream", [(x*.9, z*.95-.003) for x, z in o], .014, .042); slab(m, "cream", [(x*.62, z*.72-.02) for x, z in o], .042, .056)
            for z in (-.035, -.13): m.rod("bright", (0, .05, z), (0, .10, z), .007)
            m.tube("black", smooth([(0, .1, .0), (0, .112, -.04), (0, .112, -.12), (0, .098, -.16)], 5), .014, 12); m.turn("brass", [(.012, 0), (.012, .008)], (0, .056, -.082), 14)
    m.tube("black", smooth([(-.50, T+.06, .01), (-.58, T+.01, .05), (-.66, .6, .1), (-.68, .2, .14), (-.60, .01, .2), (-.45, .006, .24), (-.35, .006, .18), (-.45, .006, .15)], 8), .0035, 7)
    p.solid((0, T/2, 0), (1.24, T, .36))
@prop("Wash stand: enamel basin and jug, shaving mirror, brush and razor, towel.")
def wash_stand(p, m):
    T = .80; table(m, .62, .44, T, .045, apron=.07); m.box("oak", (0, .18, 0), (.53, .018, .36), .003); m.box("oak", (0, T+.06, -.21), (.62, .12, .016), .004)
    with m.at((-.05, T, .02)):
        m.turn("cream", [(.09, 0), (.095, .008), (.15, .06), (.178, .1), (.198, .106), (.2, .109), (.196, .111), (.176, .106), (.146, .064), (.09, .014), (.001, .012)], sides=44, cap_top=False, cap_bottom=True); m.turn("navy", [(.199, .1045), (.2035, .108), (.199, .1125)], sides=44, cap_top=False); m.disc("water", (0, .055, 0), .138, (0, 1, 0), 36)
    with m.at((0, .189, 0)):   # jug on the shelf
        m.turn("cream", [(.07, 0), (.095, .05), (.1, .1), (.085, .17), (.055, .22), (.056, .25), (.066, .27), (.063, .271), (.052, .25), (.05, .22)], sides=32, cap_top=False, cap_bottom=True); m.turn("navy", [(.065, .268), (.0685, .271), (.064, .274)], sides=32, cap_top=False); m.tube("cream", smooth([(.05, .24, 0), (.12, .25, 0), (.135, .18, 0), (.095, .09, 0)], 6), .007, 8)
    m.rod("brass", (.2, T, -.16), (.2, T+.44, -.16), .007, 12); m.turn("brass", [(.05, 0), (.052, .006), (.03, .014), (.008, .018)], (.2, T, -.16), 24)   # mirror on a post, tilted
    with m.at((.06, T+.43, -.13), rx=-6): m.torus("brass", (0, 0, 0), .115, .008, 40, 8, axis="z"); m.disc("mirror", (0, 0, .002), .113, (0, 0, 1), 40); m.disc("brass", (0, 0, -.003), .113, (0, 0, -1), 40); m.rod("brass", (.12, 0, 0), (.15, 0, -.03), .005)
    with m.at((.245, T, .08)): m.turn("porcelain", [(.03, 0), (.036, .004), (.036, .07), (.033, .07), (.032, .008), (.001, .007)], sides=24, cap_top=False, cap_bottom=True)
    with m.at((.25, T+.03, .07), rz=-14, rx=-6): m.turn("horn", [(.008, 0), (.013, .02), (.008, .04), (.015, .055)], sides=16, cap_bottom=True); m.turn("cotton_dark", [(.012, .055), (.017, .085), (.016, .1), (.006, .108)], sides=18)
    m.rod("brass", (.235, T+.008, .15), (.235, T+.008, .24), .005, 10)
    with m.at((.235, T+.006, .165), ry=35): m.rod("brass", (-.045, 0, 0), (.045, 0, 0), .005, 12); m.box("brass", (.05, .002, 0), (.022, .008, .042), .002)
    m.box("porcelain", (-.25, T+.008, -.12), (.1, .016, .07), .005); m.box("oat", (-.25, T+.022, -.12), (.065, .016, .04), .007)
    m.rod("brass", (-.345, .68, -.16), (-.345, .68, .16), .006); [m.rod("brass", (-.31, .68, z), (-.345, .68, z), .005) for z in (-.15, .15)]
    for s, L in ((-1, .36), (1, .30)): m.grid("cotton", [[(-.345+s*(.008+.004*math.sin(z*50)*min(1, t*3)), .687-L*t, z) for z in np.linspace(-.12, .12, 20)] for t in np.linspace(0, 1, 10)], flip=s < 0)
    m.grid("cotton", [[(-.345+.008*math.cos(a), .686+.004*math.sin(a), z) for z in np.linspace(-.12, .12, 8)] for a in np.linspace(0, math.pi, 7)], flip=False)
    for L, s in ((.30, -1), (.33, -1)): m.box("navy", (-.345+s*.0125, .687-L, 0), (.003, .012, .238), 0)
    p.solid((0, .42, 0), (.66, .84, .44))
def shoe(m, pos, ry, left):
    S = [(0, .027, .070), (.012, .033, .077), (.035, .036, .079), (.07, .036, .078), (.10, .037, .074), (.13, .040, .063), (.165, .046, .050), (.20, .049, .041), (.235, .047, .036), (.262, .039, .031), (.28, .027, .024), (.290, .012, .013)]
    f2 = 1 if left else -1; off = lambda z: f2*-.012*max(0, (z-.12)/.17)**1.5
    with m.at(pos, ry=ry):
        rows = [[(off(z)+w*math.copysign(abs(math.cos(a))**.72, math.cos(a)), .016+h*math.sin(a)**.62, z) for a in np.linspace(0, math.pi, 17)] for z, w, h in S]; rows = [[(x, y, .001) for x, y, z in rows[0]]]+rows; m.grid("shoe", rows, flip=True)
        m.disc("shoe", (0, .016+.03, .001), .03, (0, 0, -1), 16)
        ol = [(off(z)+(w+.005), z) for z, w, h in S]+[(off(.296), .297)]+[(off(z)-(w+.005), z) for z, w, h in S[::-1]]; slab(m, "sole", ol, .010, .018); hl = [(x, z) for x, z in ol if z < .075]; slab(m, "sole", [(x, min(z, .07)) for x, z in hl], 0, .012)
        # opening, tongue, laces, cap seam
        P = [(.0225*math.cos(a)*(1-.25*(z > .07)), .0175+np.interp(z, [q[0] for q in S], [q[2] for q in S]), z) for a in np.linspace(0, 2*math.pi, 29)[:-1] for z in [.065+.05*math.sin(a)]]; m._patch("graphite", [(0, .0955, .06)]+[(x, y+.0012, z) for x, y, z in P], [(0, 0)]*29, [(0, 1+(i+1) % 28, 1+i) for i in range(28)], False); m.tube("shoe", [(x, y+.001, z) for x, y, z in P+P[:2]], .003, 6, False)
        for k in range(4): z = .121+.0125*k; h = np.interp(z, [q[0] for q in S], [q[2] for q in S])+.0165; m.tube("lace", smooth([(-.016, h-.004, z), (0, h+.0005, z+.001), (.016, h-.004, z)], 3), .0017, 5)
        for s in (-1, 1): m.tube("lace", smooth([(0, .083, .118), (s*.018, .090, .124), (s*.030, .074, .128), (s*.012, .083, .12)], 5), .0014, 5)
        z = .222; w, h = np.interp(z, [q[0] for q in S], [q[1] for q in S]), np.interp(z, [q[0] for q in S], [q[2] for q in S]); m.tube("shoe", [(off(z)+(w+.0003)*math.copysign(abs(math.cos(a))**.72, math.cos(a)), .0165+h*math.sin(a)**.62, z+.006*math.sin(a)) for a in np.linspace(.05, math.pi-.05, 17)], .0013, 5)
@prop("Polished shoes on a sheet of newspaper, with tin, brush and rag.")
def shoes_newspaper(p, m):
    m.page("t_newspaper", (0, .003, 0), .46, .67, .004, "paper", n=6, ry=7); shoe(m, (-.055, .004, -.15), 4, True); shoe(m, (.065, .004, -.13), -5, False)
    with m.at((.165, .004, .22)): m.turn("black", [(.038, 0), (.039, .002), (.039, .018), (.036, .02)], sides=28); m.turn("shoe", [(.033, .0201), (.03, .0203)], sides=24)
    with m.at((.1, .004, .28), rx=0): m.turn("brass", [(.040, 0), (.040, .007), (.037, .009)], sides=28)
    with m.at((-.13, .004, .22), ry=58): m.box("oak", (0, .03, 0), (.16, .018, .046), .007); m.box("graphite", (0, .012, 0), (.15, .022, .038), .002)
@prop("A plain chair with the tie over its back and a folded jersey on the seat.")
def tie_chair(p, m):
    p.inst("Chair", "res://assets/shared/props/reading_chair.tscn", rot=(0, 180, 0))
    path = smooth([(0, .50, -.205), (0, .62, -.213), (0, .78, -.222), (0, .90, -.232), (0, .921, -.245), (0, .912, -.262), (0, .8, -.272), (0, .66, -.27)], 6); n = len(path); rows = []
    for i, (x, y, z) in enumerate(path): w = .004+.035*min(1, i/3)*(1-.45*i/n); rows.append([(.07+.006*math.sin(i*.3)+u*w, y, z+.003*(1-u*u)) for u in (-1, -.5, 0, .5, 1)])
    m.grid("silk", rows)
    for i, (w, y) in enumerate(((.33, .468), (.325, .490), (.32, .511))): m.box("navy", (.005*i, y, .02), (w, .024, .27), .011)
    m.box("navy", (0, .527, .05), (.16, .014, .2), .006)
@prop("Persian-style rug, 1.25 x 1.9 m.")
def rug(p, m):
    m.box("red_wool", (0, .005, 0), (1.25, .008, 1.9), .002); m.page("t_rug", (0, .0095, 0), 1.25, 1.9); r = random.Random(2)
    for s in (-1, 1):
        for i in range(84): x = -.615+i*1.23/83; m.tube("string", [(x, .006, s*.95), (x+r.gauss(0, .004), .003, s*(.99+r.random()*.01))], .0018, 4)
if __name__ == "__main__":
    for n in (sys.argv[1:] or list(ALL)): ALL[n]()
