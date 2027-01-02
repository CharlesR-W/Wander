"""Second half of the personal props (imported by build.py): time and distance, music and idleness, small finds."""
import os
from build import *
ART = os.path.join(os.path.dirname(__file__), "../art/")
BOOTS = ("rubber_boots_dirty_l", "rubber_boots_dirt_r")
# ---------------------------------------------------------------- 4. time and distance
def pin(m, c, mat="brass"): 
    with m.at(c, rx=90): m.turn(mat, [(.001, 0), (.0015, .003), (.005, .004), (.0055, .006), (.003, .0085)], sides=12)
@prop("WALL. The winter on one sheet, crossed off in one pen, which hangs beside it. Origin: wall, sheet centre (hang at 1.5).")
def calendar(p, m):
    m.box("oak", (0, .318, .009), (.47, .022, .018), .004); m.box("oak", (0, -.318, .009), (.47, .022, .018), .004); m.page("t_calendar", (0, 0, .006), .455, .618, rx=90, back="paper"); m.tube("string", [(-.19, .33, .01), (0, .41, .004), (.19, .33, .01)], .0012, 5); pin(m, (0, .41, 0))
    m.tube("string", smooth([(.225, .32, .018), (.262, .20, .012), (.266, .0, .012), (.262, -.13, .012)], 5), .0011, 5)
    with m.at((.262, -.2, .012), rx=90): pencil(m, (0, -.0037, 0), .14, "navy", 0, .0045)
    p.read("Sheet", (0, 0, .03), (.46, .64, .06), "WINTER\n\n6 September: door shut\n11 October: first lemon flower\n19 November: last sun\n21 December: half way\n25 December: peaches\n14 January: lemon!\n2 February: sun?\n\n(crossed off to 31 December)", "Look")
@prop("WALL. Ship's time, home time and the stars' time, all running. Origin: wall, board centre (hang at 1.9).")
def clocks(p, m):
    m.box("oak", (0, 0, .012), (1.0, .36, .024), .006); m.box("oak", (0, .186, .018), (1.03, .02, .036), .005); m.box("oak", (0, -.186, .018), (1.03, .02, .036), .005)
    for i, (n, t) in enumerate((("Ship", "ship"), ("Home", "home"), ("Stars", "stars"))):
        x = (i-1)*.318
        with m.at((x, 0, .024), rx=90): m.turn("brass", [(.137, 0), (.14, .006), (.139, .03), (.133, .037), (.126, .036), (.1235, .028), (.1235, .008)], sides=56, cap_top=False); m.disc("glass", (0, .031, 0), .125, (0, 1, 0), 48)
        P = [(x, 0, .033)]+[(x+.1245*math.cos(q), .1245*math.sin(q), .033) for q in np.linspace(0, 2*math.pi, 57)[:-1]]; m._patch(f"t_dial_{t}", P, [(.5+(a-x)/.25*.96, .5+b/.25*.96) for a, b, _ in P], [(0, 1+k, 1+(k+1) % 56) for k in range(56)], False)
        for h, L, w, z, mt in (("Hour", .066, .0055, .039, "graphite"), ("Minute", .104, .004, .042, "graphite"), ("Second", .108, .0012, .045, "red_wool")):
            q = p.part(n+h, (x, 0, z)); q.box(mt, (0, L*.5-.008, 0), (w*2, L+.016, .0012), .0004)
            if h != "Second": q.box(mt, (0, L*.72, 0), (w*3.4, L*.16, .0012), .0004, rz=0)
            with q.at((0, 0, 0), rx=90): q.turn(mt, [(w*1.9, -.001), (w*1.9, .0012)], sides=16)
    p.s.nodes[0] = p.s.nodes[0].rstrip()+f'\nscript = {p.res("Script", RES+"clocks.gd")}\n'
@prop("WALL or desk. Letters written and not sent. Origin: back, base centre.")
def letter_rack(p, m):
    m.box("oak", (0, .125, .008), (.34, .25, .014), .004); m.box("oak", (0, .007, .055), (.34, .014, .11), .003)
    for q in (-1, 1): m.box("oakv", (q*.165, .07, .055), (.01, .14, .11), .003)
    for z, h in ((.06, .12), (.106, .075)): m.box("oak", (0, h/2, z), (.33, h, .009), .003)
    for k, x, y, z, rz, rx in (("a", -.05, .158, .022, 3, 84), ("d", .07, .140, .032, -5, 82), ("c", -.06, .122, .072, -3, 80), ("e", .06, .112, .084, 4, 78)):
        with m.at((x, y, z), rx=rx-90, rz=rz): m.box("paper", (0, 0, 0), (.165, .11, .0035), .001); m.page(f"t_envelope_{k}", (0, 0, .0021), .165, .11, rx=90)
    m.box("paper", (.10, .019, .18), (.165, .0035, .11), .001, ry=-14); m.page("t_envelope_b", (.10, .0211, .18), .165, .11, ry=-14)
    with m.at((-.10, .0, .17)): m.turn("glass", [(.022, 0), (.024, .004), (.024, .034), (.012, .040), (.012, .05)], sides=20); m.turn("navy", [(.021, .003), (.021, .02)], sides=20); m.turn("brass", [(.013, .046), (.013, .058)], sides=20)
    for q in (.10,): m.box("oak", (0, .0085, .17), (.36, .017, .13), .004); 
    p.read("Letters", (0, .12, .05), (.34, .26, .11), "FIVE LETTERS, SEALED, NO POST UNTIL SPRING\n\nTo my sister, on the hill\nI can report that the quiet has a sound, and it is mostly the kettle.\n\nTo whoever has my bicycle\nKeep it. But oil it.\n\nTo the library (re: bees)\nVolume six is overdue. I have it here. It is excellent.\n\nTo you, when I'm back\nYou will have forgotten how good the light was. It was very good.")
@prop("WALL. A postcard of somewhere warm, pinned beside a window. Origin: wall, card centre.")
def postcard(p, m):
    m.page("t_postcard", (0, 0, .006), .148, .0985, .006, "paper", n=6, rx=90, ry=0, rz=0); pin(m, (.002, .041, .002))
    p.read("Card", (0, 0, .01), (.16, .11, .04), "On the back:\n\nTwenty-eight degrees and not a cloud. The lemons here are the size of your head. We have kept you a chair in the shade.\n\n(below, in another ink: lemons disputed. See tree.)")
@prop("WALL. Framed photograph: the survey instrument on a summit, a coat hung on it. Nobody in it. Origin: wall, frame centre.")
def photo_summit(p, m):
    W, Hh = .40, .28
    for s in (-1, 1): m.box("walnut", (0, s*(Hh/2), .011), (W+.022, .022, .022), .004); m.box("walnut", (s*(W/2), 0, .011), (.022, Hh, .022), .004)
    m.box("paper", (0, 0, .005), (W, Hh, .004), 0); m.page("t_photo_ridge", (0, 0, .0078), .315, .21, rx=90)
# ---------------------------------------------------------------- 5. music and idleness
@prop("Cabinet gramophone, lid up, a record on it, sleeves leaning on the leg. Set `playing` on the Record node to spin it.")
def gramophone(p, m):
    W, D, T = .50, .44, .80
    for sx in (-1, 1):
        for sz in (-1, 1): m.tube("oakv", [(sx*(W/2-.03), 0, sz*(D/2-.03)), (sx*(W/2-.03), .30, sz*(D/2-.03))], [.018, .03], 4)
    m.box("oak", (0, .305, 0), (W, .03, D), .005)
    for sx in (-1, 1): m.box("oakv", (sx*(W/2-.01), .54, 0), (.02, .45, D), .004)
    m.box("oakv", (0, .54, -D/2+.01), (W-.02, .45, .02), .003); m.box("oak", (0, .74, D/2-.012), (W-.03, .05, .02), .003); m.box("oak", (0, .335, D/2-.012), (W-.03, .03, .02), .003); m.box("oat", (0, .53, D/2-.035), (W-.04, .36, .006), 0)
    for i in range(9): m.box("oakv", (-.2+.05*i, .53, D/2-.016), (.009, .37, .014), .003)
    m.box("oak", (0, T-.03, 0), (W+.02, .016, D+.02), .005); m.box("felt", (0, T-.021, 0), (W-.05, .004, D-.05), 0)
    for s in (-1, 1): m.box("oakv", (s*(W/2-.005), T-.008, 0), (.018, .034, D), .003); m.box("oak", (0, T-.008, s*(D/2-.005)), (W, .034, .018), .003)
    with m.at((0, T+.012, -D/2), rx=-82):   # lid
        m.box("oak", (0, .03, D/2), (W+.01, .012, D+.01), .004); [m.box("oakv", (s*(W/2-.005), .01, D/2), (.016, .04, D), .003) for s in (-1, 1)]; [m.box("oak", (0, .01, z), (W, .04, .016), .003) for z in (.01, D-.002)]
    m.rod("brass", (W/2-.04, T, -.03), (W/2-.04, T+.17, -D/2+.06), .004, 8)
    pc = (-.045, T-.012, .015); m.turn("bright", [(.13, 0), (.133, .006), (.13, .012)], pc, 48)
    rec = p.part("Record", mk.add(pc, (0, .0125, 0)), script="turntable.gd"); rec.turn("graphite", [(.1265, 0), (.1275, .0015), (.1265, .003)], sides=64, cap_bottom=True); P = [(0, .0032, 0)]+[(.1265*math.cos(q), .0032, .1265*math.sin(q)) for q in np.linspace(0, 2*math.pi, 65)[:-1]]
    rec._need("t_record"); rec._patch("t_record", P, [(.5+x/.255, .5-z/.255) for x, _, z in P], [(0, 1+(k+1) % 64, 1+k) for k in range(64)], False)
    m.turn("bright", [(.003, 0), (.003, .022), (.001, .024)], pc, 10)
    ax, az = .185, -.135; m.turn("brass", [(.026, 0), (.028, .008), (.02, .02), (.017, .05), (.02, .06), (.004, .066)], (ax, T-.018, az), 24)
    m.tube("brass", smooth([(ax, T+.032, az), (ax+.01, T+.046, az+.07), (.15, T+.046, .07), (.085, T+.03, .088)], 8), [.014-.006*i/24 for i in range(25)], 12)
    with m.at((.072, T+.021, .086), rz=-62, ry=18): m.turn("brass", [(.024, -.006), (.026, -.003), (.026, .005), (.022, .008), (.008, .010)], sides=28, cap_bottom=True)
    m.rod("bright", (.063, T+.006, .088), (.060, T+.0045, .088), .0008)
    m.tube("bright", [(W/2, .69, -.04), (W/2+.06, .69, -.04), (W/2+.07, .68, -.03), (W/2+.07, .60, .04)], .006, 10); m.rod("oak", (W/2+.066, .598, .042), (W/2+.13, .598, .042), .012, 14)
    with m.at((.20, T-.018, .165)): m.turn("bright", [(.022, 0), (.022, .006), (.001, .006)], sides=20, cap_top=False); [m.rod("brass", (-.012+.006*i, .007, -.008), (-.01+.005*i, .009, .01), .0008, 4) for i in range(5)]
    for i, (k, z, a) in enumerate((("c", .245, 76), ("b", .285, 72), ("a", .33, 67))):
        with m.at((-.10+.03*i, .158 if i < 2 else .153, z+.03), rx=a-90, rz=(-2, 3, -1)[i]): m.box("card", (0, 0, 0), (.312, .312, .004), .001); m.page(f"t_sleeve_{k}", (0, 0, .0024), .312, .312, rx=90)
    p.solid((0, .41, 0), (.52, .84, .46)); p.solid((-.07, .16, .31), (.36, .32, .16))
VI = [(0, 0), (.032, .001), (.068, .009), (.094, .034), (.104, .07), (.098, .103), (.078, .124), (.0745, .130), (.066, .137), (.057, .155), (.0545, .175), (.057, .197), (.066, .211), (.0735, .215), (.0785, .224), (.084, .25), (.082, .283), (.063, .318), (.032, .345), (0, .353)]
def violin(m):
    """Lies on its back: body base at z = 0, scroll toward -Z, top face up."""
    hf = smooth(VI, 2); o = [(x, -y) for x, y in hf]+[(-x, -y) for x, y in hf[::-1][1:-1]]; cz = -.176; m.grid("varnish", [[(x*.97, .004, (z-cz)*.985+cz) for x, z in o], [(x*.97, .034, (z-cz)*.985+cz) for x, z in o]], close_u=True)
    for top in (1, 0):
        rows = []
        for q, h in ((1, 0), (1, .003), (.97, .0042), (.9, .0055), (.75, .0115), (.55, .0155), (.3, .0175), (.02, .018)): rows.append([(x*q, (.033+h) if top else .005-h*.3, (z-cz)*q+cz) for x, z in o])
        m.grid("varnish", rows, close_u=True, flip=not top)
    n = len(o); i0 = list(range(n))+[0]; m.tube("graphite", [(o[i][0]*.955, .0382, (o[i][1]-cz)*.965+cz) for i in i0], .0007, 4, False)
    for s in (-1, 1):
        m.tube("graphite", smooth([(s*.030, .0485, -.198), (s*.036, .0475, -.192), (s*.0335, .0482, -.176), (s*.0415, .0458, -.158), (s*.049, .0432, -.150), (s*.045, .0445, -.145)], 5), .0016, 5); m.disc("graphite", (s*.030, .0502, -.197), .0032, (0, 1, 0), 10); m.disc("graphite", (s*.0465, .0464, -.147), .0042, (0, 1, 0), 10)
    with m.at((0, 0, 0)):
        m.tube("varnish", [(0, .034, -.335), (0, .036, -.47), (0, .032, -.50)], [.015, .011, .010], 12)
        m.grid("ebony", [[(-w, y-.005, z), (-w, y, z), (-w*.5, y+.003, z), (0, y+.004, z), (w*.5, y+.003, z), (w, y, z), (w, y-.005, z)] for w, y, z in ((.0205, .066, -.215), (.0115, .047, -.475))], flip=False)
        slab(m, "varnish", [(-.0115, -.475), (.0115, -.475), (.009, -.56), (-.009, -.56)], .022, .044)
        for s, z in ((1, -.495), (-1, -.505), (1, -.525), (-1, -.535)): m.rod("ebony", (-s*.008, .035, z), (s*.027, .035, z), .0028, 8); m.disc("ebony", (s*.032, .035, z), .0075, (0, 1, 0), 12); m.disc("ebony", (s*.032, .034, z), .0075, (0, -1, 0), 12)
        m.tube("varnish", [(0, .034+.018*(1-i/26)*math.cos(i*.55-1.2)-.006, -.572-.018*(1-i/26)*math.sin(i*.55-1.2)) for i in range(24)], [.0085-.0002*i for i in range(24)], 10)
        m.box("boxwood", (0, .066, -.158), (.042, .03, .003), .001); slab(m, "ebony", [(-.022, -.115), (.022, -.115), (.012, -.012), (-.012, -.012)], .056, .063)
        for i in range(4): x = (i-1.5); m.tube("bright", [(x*.008, .0625, -.11), (x*.0115, .083, -.158), (x*.0055, .0535, -.475)], .00045, 4, False)
        m.turn("ebony", [(.027, .052), (.029, .060), (.024, .060), (.016, .056), (.001, .055)], (-.05, 0, -.035), 24, cap_top=False, cap_bottom=True)
@prop("Music stand with a slow air, unfinished, and a violin in its open case on a bench.")
def music_corner(p, m):
    X = -.50
    for a in (90, 210, 330): q = math.radians(a); e = (X+.27*math.cos(q), .008, .27*math.sin(q)); m.tube("lattice", [(X, .30, 0), (X+.03*math.cos(q), .27, .03*math.sin(q)), e], .006, 8); m.rod("rubber", e, mk.add(e, (.012*math.cos(q), -.002, .012*math.sin(q))), .008)
    m.rod("lattice", (X, .2, 0), (X, .78, 0), .010, 12); m.rod("brass", (X, .76, 0), (X, 1.10, -.01), .0065, 12); m.turn("brass", [(.014, 0), (.015, .03), (.011, .034)], (X, .75, 0), 14)
    with m.at((X, 1.16, 0), rx=68):
        for z in (-.13, -.065, 0, .065, .13): m.box("lattice", (0, 0, z), (.50, .003, .014), .001)
        for x in (-.245, -.12, 0, .12, .245): m.box("lattice", (x, -.002, 0), (.014, .003, .30), .001)
        m.box("lattice", (0, .014, .155), (.50, .036, .004), .001)
        for s in (-1, 1): m.page("t_sheet_music", (s*.118, .009, -.005), .235, .318, -.006, "paper", (0 if s < 0 else .5, 0, .5 if s < 0 else 1, 1), 6, rz=s*2)
        pencil(m, (.13, .012, .142), .13, "pencil_a", 84)
    table(m, 1.0, .40, .44, .045, (.40, 0), apron=.06)
    with m.at((.40, .44, .03)):   # case, lid hinged at the back
        L, W = .82, .26
        for q in (-1, 1): m.box("leather", (0, .035, q*W/2), (L, .07, .012), .004); m.box("leather", (q*L/2, .035, 0), (.012, .07, W), .004)
        m.box("felt", (0, .008, 0), (L-.01, .012, W-.01), 0); [m.box("felt", (0, .038, q*(W/2-.008)), (L-.012, .058, .004), 0) for q in (-1, 1)]
        m.box("felt", (.265, .03, 0), (.06, .045, W-.02), .012); m.box("felt", (-.30, .03, -.07), (.2, .045, .11), .006); m.box("brass", (-.30, .055, -.07), (.012, .006, .02), .001)
        with m.at((-.275, .013, .022), ry=-86.5): violin(m)
        with m.at((0, .070, -W/2), rx=-100): 
            m.box("leather", (0, -.022, W/2), (L, .010, W), .004); m.box("felt", (0, -.0155, W/2), (L-.02, .003, W-.02), 0); [m.box("leather", (0, -.004, z), (L, .034, .01), .003) for z in (.005, W-.005)]; [m.box("leather", (q*(L/2-.005), -.004, W/2), (.01, .034, W), .003) for q in (-1, 1)]
            m.tube("horn", smooth([(-.36, .004, .10), (0, -.005, .10), (.36, .006, .10)], 8), .0035, 8); m.box("string", (0, .009, .10), (.68, .001, .008), 0); m.box("ebony", (-.33, .004, .10), (.045, .014, .011), .003); [m.box("brass", (x, .008, .10), (.012, .02, .016), .002) for x in (-.2, .24)]
        m.box("horn", (-.30, .065, -.03), (.03, .015, .022), .004)
    p.solid((X, .6, 0), (.5, 1.2, .4)); p.solid((.4, .28, 0), (1.0, .56, .40))
    p.read("Score", (X, 1.17, .02), (.5, .32, .16), "Slow air for a tilting floor\n\n(pencil, bar 11: deck tilts here)\n(red, bar 25: slower)\n(last two lines empty: finish this)", "Look")
@prop("Half-done jigsaw: the edge complete, the town done, the sky sorted by shape into exact rows; one piece kept apart on a saucer.")
def jigsaw_table(p, m):
    T = .71; table(m, 1.12, .80, T); p.solid((0, T/2, 0), (1.12, T, .80)); NX, NY = 24, 18; W, Hh = .60, .45; sx, sy = W/NX, Hh/NY; ox, oz = -.20, .10; r = random.Random(8); V = {(i, j): r.choice((-1, 1)) for i in range(NX+1) for j in range(NY)}; Ho = {(i, j): r.choice((-1, 1)) for i in range(NX) for j in range(NY+1)}
    def edge(a, b, s):
        if s == 0: return [a]
        t = (b[0]-a[0], b[1]-a[1]); n = (t[1]*s, -t[0]*s); return [a]+[(a[0]+t[0]*u+n[0]*v, a[1]+t[1]*u+n[1]*v) for u, v in ((.36, 0), (.42, .045), (.34, .14), (.40, .225), (.5, .25), (.60, .225), (.66, .14), (.58, .045), (.64, 0))]
    def jig(i, j, pos, rot=0, face=True, lift=0, rx=0):
        """corner coords in puzzle metres, centred on the piece"""
        h, k = sx/2, sy/2; e = []
        e += edge((-h, -k), (h, -k), 0 if j == 0 else Ho[i, j]); e += edge((h, -k), (h, k), 0 if i == NX-1 else V[i+1, j]); e += edge((h, k), (-h, k), 0 if j == NY-1 else -Ho[i, j+1]); e += edge((-h, k), (-h, -k), 0 if i == 0 else -V[i, j])
        cx, cz = (i+.5)*sx, (j+.5)*sy; P = [(0, .0021, 0)]+[(x*.992, .0021, z*.992) for x, z in e]; n = len(e)
        with m.at((pos[0], T+lift, pos[1]), ry=rot, rx=rx):
            m._patch("t_jigsaw" if face else "card", P, [((x+cx)/W, 1-(z+cz)/Hh) for x, _, z in P], [(0, 1+(q+1) % n, 1+q) for q in range(n)], False); m.grid("card", [[(a[0], .0021, a[2]) for a in P[1:]], [(a[0], 0, a[2]) for a in P[1:]]], close_u=True, flip=False)
    loose = []
    for i in range(NX):
        for j in range(NY):
            b = i in (0, NX-1) or j in (0, NY-1); d = j > 6+2.0*math.sin(i*.55)+1.2*math.sin(i*1.7) and not (abs(i-15) < 2.3 and abs(j-11) < 1.6)
            if b or d: jig(i, j, (ox-W/2+(i+.5)*sx, oz-Hh/2+(j+.5)*sy))
            else: loose.append((i, j))
    from PIL import Image; im = np.asarray(Image.open(ART+"jigsaw.png").convert("RGB").resize((NX*8, NY*8)), float); cell = lambda q: im[q[1]*8:q[1]*8+8, q[0]*8:q[0]*8+8]
    isky = lambda q: q[1] < 8 and (cell(q)[..., 2] > cell(q)[..., 0]+50).mean() > .97 and cell(q).std((0, 1)).max() < 14; sky = [q for q in loose if isky(q)]; rest = [q for q in loose if not isky(q)]; knobs = lambda i, j: (Ho[i, j] > 0)+(V[i+1, j] > 0)+(Ho[i, j+1] < 0)+(V[i, j] < 0); sky.sort(key=lambda q: knobs(*q)); last = sky.pop(); rows = {}
    for q in sky: rows.setdefault(knobs(*q), []).append(q)
    z = -.335; x0 = .175
    for k in sorted(rows):
        L = rows[k]
        for a in range(0, len(L), 9):
            for b, q in enumerate(L[a:a+9]): jig(*q, (x0+.039*b, z), 0)
            z += .041
        z += .016
    for a, q in enumerate(rest): jig(*q, (-.165+.041*(a % 8)+r.uniform(-.003, .003), -.345+.041*(a//8)+r.uniform(-.003, .003)), r.uniform(0, 360), r.random() < .75)
    print("sky", len(sky), "town", len(rest))
    with m.at((.44, T, .31)): m.turn("porcelain", [(.03, 0), (.034, .004), (.058, .013), (.06, .015), (.056, .0145), (.033, .006), (.001, .006)], sides=32, cap_top=False, cap_bottom=True)
    jig(*last, (.44, .31), 24, True, .0065)
    with m.at((-.37, T+.125, -.335), rx=-14): m.box("card", (0, 0, 0), (.33, .25, .034), .002); m.page("t_jigsaw", (0, 0, .0175), .326, .246, rx=90)
    p.read("Saucer", (.44, T+.02, .31), (.13, .05, .13), "One piece, kept apart on a saucer.\n\nIt is sky. There is no hurry.", "Look")
@prop("Brass telescope on an oak tripod, aimed up and away from you (-Z), its cap hanging on a string.")
def telescope(p, m):
    A = (0, 1.28, 0)
    for a in (90, 210, 330):
        q = math.radians(a); e = (.44*math.cos(q), .02, .44*math.sin(q)); t = (.045*math.cos(q), 1.20, .045*math.sin(q)); s = (-math.sin(q)*.022, 0, math.cos(q)*.022); k = tuple(t[i]+(e[i]-t[i])*.55 for i in range(3))
        for g in (-1, 1): m.tube("oakv", [mk.add(t, mk.mul(s, g)), mk.add(k, mk.mul(s, g*.8))], .009, 4)
        m.tube("oakv", [tuple(t[i]+(e[i]-t[i])*.42 for i in range(3)), e], [.0125, .010], 4); m.rod("brass", e, (e[0]*1.02, 0, e[2]*1.02), .008, 10, .002); m.rod("brass", mk.add(k, mk.mul(s, -1.5)), mk.add(k, mk.mul(s, 1.5)), .008, 10); m.rod("brass", (0, .52, 0), tuple(t[i]+(e[i]-t[i])*.58 for i in range(3)), .004, 8)
    m.turn("brass", [(.05, 1.18), (.062, 1.19), (.062, 1.205), (.022, 1.215), (.02, 1.25)], sides=28, cap_bottom=True); m.box("brass", (-.045, 1.275, 0), (.006, .08, .03), .002); m.box("brass", (.045, 1.275, 0), (.006, .08, .03), .002); m.box("brass", (0, 1.238, 0), (.096, .008, .03), .002); m.rod("brass", (-.065, 1.29, 0), (.065, 1.29, 0), .006); [m.turn("brass", [(.012, 0), (.012, .01)], (s*.07-.005*0, 1.285, 0), 12) for s in (-1, 1)]
    with m.at((0, 1.29, 0), rx=-90+22):   # local +Y runs along the tube to the sky (-Z)
        m.turn("leather", [(.0375, -.26), (.0375, .34)], sides=36, cap_top=False); m.turn("brass", [(.030, -.36), (.0385, -.355), (.0385, -.26), (.0375, -.258)], sides=36, cap_top=False, cap_bottom=True); m.turn("brass", [(.0385, .34), (.0385, .42), (.046, .425), (.047, .53), (.049, .532), (.049, .54), (.043, .54), (.042, .51)], sides=36, cap_top=False); m.disc("lens", (0, .515, 0), .0425, (0, 1, 0), 32)
        m.turn("brass", [(.0265, -.46), (.0265, -.36)], sides=28, cap_bottom=True); m.turn("brass", [(.023, -.55), (.023, -.46)], sides=28, cap_bottom=True); m.turn("black", [(.012, -.585), (.021, -.583), (.022, -.565), (.018, -.55)], sides=24, cap_bottom=True); m.turn("brass", [(.0395, -.02), (.0395, .03)], sides=36)
        m.rod("brass", (.02, -.33, .035), (.055, -.33, .035), .004); m.turn("brass", [(.001, 0), (.001, .001)], (0, 0, 0), 6); m.rod("brass", (0, -.24, -.052), (0, -.04, -.052), .008, 14); m.rod("brass", (0, -.22, -.03), (0, -.22, -.052), .004); m.rod("brass", (0, -.07, -.03), (0, -.07, -.052), .004)
    q = math.radians(22); tip = (0, 1.29+.5*math.sin(q)-.045, -.5*math.cos(q)); m.tube("string", [tip, mk.add(tip, (.004, -.11, 0)), mk.add(tip, (.002, -.2, .004))], .0009, 4)
    with m.at(mk.add(tip, (.002, -.245, .004)), rx=90, ry=34): m.turn("brass", [(.047, -.008), (.049, -.006), (.049, .008), (.044, .011)], sides=32, cap_bottom=True)
    p.solid((0, .7, 0), (.5, 1.4, .5))
@prop("A strip of sill with binoculars and the tally of what has been seen from it. Origin: base centre of the sill.")
def binoculars_sill(p, m):
    m.box("oak", (0, .015, 0), (.80, .03, .22), .006); p.inst("Binoculars", "vintage_binocular", (-.18, .062, 0), (0, 24, 0)); m.page("t_sightings", (.16, .0308, .015), .155, .115, .003, "paper", n=4, ry=-9); pencil(m, (.27, .03, .02), .11, "pencil_c", 16)
    p.read("Tally", (.16, .05, .015), (.17, .05, .13), "Seen from this window\n\nships   0\nbirds   1 (lost?)\nsuns   0\nclouds shaped like coasts   212")
@prop("Oilskin, sou'wester and boots on a drip tray, for beside the heavy outer door. Origin: floor, at the wall.")
def oilskin_door(p, m):
    m.box("oak", (0, 1.76, .012), (.62, .10, .024), .005)
    for x in (-.2, .0, .2): m.tube("brass", smooth([(x, 1.765, .024), (x, 1.752, .055), (x, 1.768, .085), (x, 1.79, .088)], 4), .005, 8); m.turn("brass", [(.004, 0), (.009, .004), (.009, .010), (.003, .014)], (x, 1.788, .088), 12)
    garment(m, "oilskin", (-.2, 1.79, .035), 180, length=1.16, shoulder=.225, hem=.29, depth=.045, sleeve_len=.64, sleeve_r=.06, folds=.024, seed=12, lapel_end=.04, buttons=(.14, .3, .46, .62), button_mat="horn")
    with m.at((.2, 1.70, .105), rx=68, ry=0): m.turn("oilskin", [(.155, -.03), (.15, -.022), (.105, .0), (.098, .012), (.092, .06), (.07, .095), (.03, .11), (.002, .113)], sides=36, cap_top=False)
    m.tube("string", smooth([(.11, 1.68, .09), (.13, 1.5, .05), (.2, 1.42, .045), (.27, 1.5, .05), (.29, 1.68, .09)], 5), .0022, 5)
    for q in (-1, 1): m.box("grey", (0, .014, .22+q*.17), (.72, .028, .008), .002); m.box("grey", (q*.356, .014, .22), (.008, .028, .34), .002)
    m.box("grey", (0, .004, .22), (.71, .006, .34), 0); m.disc("water", (-.17, .0085, .2), .11, (0, 1, 0), 24, rx=.15); m.disc("water", (-.02, .0085, .28), .05, (0, 1, 0), 20, rx=.07)
    p.inst("Boots", "rubber_boots", (.49, .008, .2), (0, 0, 0), hide=BOOTS)
    p.solid((0, .9, .12), (.7, 1.8, .22)); p.solid((.18, .2, .22), (.34, .4, .32))
# ---------------------------------------------------------------- 6. small finds
@prop("FIND. A mountain in a bottle: a summit built from contour layers of card, a red pin at the top.")
def find_mountain_bottle(p, m):
    with m.at((0, .083, 0), rz=-90):
        m.turn("glass", [(.055, -.15), (.062, -.145), (.0635, -.13), (.0635, .05), (.055, .085), (.022, .115), (.0175, .13), (.0175, .165), (.021, .167), (.021, .176)], sides=40, cap_top=False, cap_bottom=True); m.turn("cork", [(.0145, .145), (.0165, .188)], sides=18)
    r = random.Random(3); ph = [r.uniform(0, 6.28) for _ in range(5)]
    for k in range(11):
        q = (1-k/11)**.85; o = []
        for i in range(48): a = 2*math.pi*i/48; s = 1+.16*math.sin(2*a+ph[0])+.11*math.sin(3*a+ph[1]+k*.12)+.06*math.sin(5*a+ph[2]-k*.1); o.append((-.045+.012*k*.5+.085*q*s*math.cos(a), .004*k*.3+.034*q*s*math.sin(a)))
        y = .035+.0078*k; slab(m, "chart" if k < 8 else "paper", o, y, y+.0066, "card")
    m.rod("brass", (.017, .118, .011), (.017, .134, .011), .0006, 5); m.torus("red_wool", (.017, .1345, .011), .0006, .0018, 10, 8)
    m.box("walnut", (-.03, .008, 0), (.27, .016, .10), .004)
    for x in (-.13, .05): [m.box("walnut", (x, .025, s*.035), (.014, .028, .02), .003, rx=s*-30) for s in (-1, 1)]
    p.read("Bottle", (-.01, .09, 0), (.34, .14, .13), "A mountain, in card, at one to eleven thousand.\n\nEvery layer went in through the neck.\n\nThe pin is red because that is where lunch was.", "Look")
def dart(m, c, ry=0, rx=0, rz=0, s=1, L=.21):
    with m.at(c, ry=ry, rx=rx, rz=rz, sc=s):
        n = (0, .03, -L/2); t = (0, .03, L/2); k = (0, 0, L*.46); nk = (0, .022, -L*.42)
        for g in (-1, 1):
            a = (g*.062, .040, L/2); b = (g*.006, .03, -L/2+.006); c0 = (g*.0025, .031, L/2)
            for T in ([n, a, c0], [n, c0, k], [n, (g*.045, .0385, L*.38), (g*.004, .0325, L*.49)]):
                P = [tuple(q) for q in T]
                for o, e in ((P, 0), (P[::-1], .0003)): m._patch("chart", [(x, y-e, z) for x, y, z in o], [(q[0], q[2]) for q in o], [(0, 1, 2)], False)
@prop("FIND. Paper darts folded from spoiled charts, parked in order of distance, with the record sheet.")
def find_darts(p, m):
    m.box("oak", (0, .009, 0), (.95, .018, .30), .004); r = random.Random(4)
    for i in range(5): dart(m, (-.37+.145*i, .0175, -.01), r.uniform(-4, 4))
    dart(m, (.245, .0175, .02), -24, 0, 24); m.page("t_dart_log", (.385, .0195, 0), .13, .178, .002, "paper", n=4, ry=-6)
    p.read("Log", (.385, .03, 0), (.14, .05, .19), "Darts, long gallery\n\nI   6.2 m\nII   9.8\nIII   4.1 (lamp)\nIV   14.35\nV   14.40 !\nVI   11.0\nVII   not found")
@prop("FIND. Eight pencils in the order they were used up, each dated.")
def find_pencils(p, m):
    m.box("oak", (0, .008, 0), (.37, .016, .25), .004); m.page("t_pencil_card", (0, .0166, .078), .35, .075)
    for i, L in enumerate((.022, .027, .031, .030, .036, .044, .061, .128)): pencil(m, (-.146+.0412*i, .0162, .050-L/2), L if L > .03 else .03, ("pencil_b", "pencil_a", "pencil_c")[i % 3], 0, .0042)
@prop("FIND. Five stones, labelled only by latitude, going south.")
def find_stones(p, m):
    m.box("oak", (0, .008, 0), (.40, .016, .15), .004); m.page("t_stone_card", (0, .0166, .038), .37, .0687)
    for i, (k, a, b, c) in enumerate((("stone_b", .024, .017, .02), ("stone_a", .022, .02, .018), ("stone_e", .026, .014, .021), ("stone_c", .019, .021, .019), ("stone_d", .027, .006, .022))):
        r = random.Random(i+2); K = [(r.uniform(.5, 1.3), r.uniform(.5, 1.3), r.uniform(0, 6), r.uniform(.03, .075)) for _ in range(5)]; rows = []
        for v in range(13):
            t = math.pi*v/12; row = []
            for u in range(22): q = 2*math.pi*u/22; n = (math.sin(t)*math.cos(q), -math.cos(t), math.sin(t)*math.sin(q)); s = 1+sum(w*math.sin(f1*n[0]*2+f2*n[2]*2+n[1]*f1+ph) for f1, f2, ph, w in K)*(.4 if i == 4 else 1); row.append((n[0]*a*s, n[1]*b*s, n[2]*c*s))
            rows.append(row)
        with m.at((-.148+.074*i, .0155+b*.96, -.022), ry=40*i): m.grid(k, rows, close_u=True, flip=True)
@prop("FIND. A navy sock being darned in red on a wooden mushroom; the needle is still in it.")
def find_darning(p, m):
    m.box("oat", (0, .003, 0), (.30, .006, .26), .002)
    with m.at((.02, .004, 0)):
        path = smooth([(-.15, .020, .06), (-.08, .024, .055), (-.02, .034, .03), (.0, .042, -.005), (.03, .030, -.05), (.06, .016, -.095), (.075, .012, -.115)], 7); n = len(path); rows = []
        for i, c in enumerate(path):
            t = i/(n-1); d = mk.norm(mk.sub(path[min(i+1, n-1)], path[max(i-1, 0)])); s = mk.norm(mk.cross(d, (0, 1, 0))); w = .044+.012*math.exp(-((t-.5)/.14)**2); w *= 1 if t < .88 else math.sqrt(max(.02, 1-((t-.88)/.125)**2)); h = min(c[1]*.95, .011+.024*math.exp(-((t-.5)/.13)**2)); rows.append([(c[0]+s[0]*w*math.cos(q), c[1]+h*math.sin(q)+.0008*math.sin(i*2.1), c[2]+s[2]*w*math.cos(q)) for q in np.linspace(0, 2*math.pi, 29)[:-1]])
        m.grid("navy", rows, close_u=True, flip=True); m.grid("navy", [[rows[0][k] for k in range(28)], [(rows[0][k][0]+.02, .020, rows[0][k][2]) for k in range(28)]], close_u=True)
        C = path[n//2]; top = C[1]+.035
        for i in range(9):
            q = -.016+.004*i; L = .018*math.sqrt(max(.05, 1-(q/.02)**2)); f3 = lambda x, z: top+.0012-.9*(x*x+z*z)/.1
            m.tube("red_wool", [(C[0]+q, f3(q, z)+.0007*(1 if (i+j) % 2 else -1), C[2]+z) for j, z in enumerate(np.linspace(-L, L, 7))], .0011, 5); m.tube("red_wool", [(C[0]+x, f3(x, q)+.0007*(-1 if (i+j) % 2 else 1), C[2]+q) for j, x in enumerate(np.linspace(-L, L, 7))], .0011, 5)
        m.rod("bright", (C[0]+.01, top+.001, C[2]+.022), (C[0]+.05, top+.010, C[2]+.032), .0007, 5, .0011); m.tube("red_wool", smooth([(C[0]+.05, top+.010, C[2]+.032), (C[0]+.085, .02, C[2]+.06), (.11, .004, .05), (.10, .004, .08), (-.01, .004, .105)], 7), .0009, 5)
    with m.at((-.10, .006, -.075)): m.turn("red_wool", [(.004, .0), (.018, .004), (.024, .018), (.018, .034), (.004, .038)], sides=18, cap_bottom=True); [m.torus("red_wool", (0, .019, 0), .022-.0022*abs(i), .0016, 24, 5) for i in (0,)]
    with m.at((.115, .006, -.06), rz=0, ry=30): m.turn("boxwood", [(.010, 0), (.012, .003), (.008, .03), (.009, .052), (.03, .060), (.036, .068), (.030, .082), (.014, .091), (.001, .093)], sides=28, cap_top=False, cap_bottom=True)
@prop("FIND. Coffee rings treated as a problem in geometry (Johnson's three circles, and it is true), with the mug and dividers.")
def find_coffee_rings(p, m):
    m.box("paper", (0, .002, 0), (.27, .004, .195), .001); m.page("t_coffee_rings", (0, .0044, 0), .27, .1944)
    mug(m, (.165, 0, .05), ry=40); pencil(m, (.03, .0044, .07), .12, "pencil_b", 70)
    with m.at((-.155, .004, .01), ry=12):
        for s in (-1, 1): m.tube("brass", [(0, 0.004, -.065), (s*.012, .004, 0), (s*.021, .003, .04)], [.0038, .0032, .0022], 8); m.rod("bright", (s*.021, .003, .04), (s*.026, .002, .068), .0016, 6, .0003)
        m.turn("brass", [(.007, -.003), (.007, .006), (.004, .008)], (0, .004, -.065), 16)
@prop("FIND. A plumb bob over a plate, with a pencil dot for everywhere 'down' has been. The bob really hangs true when the deck tilts.")
def find_tilt_bob(p, m):
    m.box("walnut", (0, .012, 0), (.34, .024, .34), .006); m.box("paper", (0, .0255, .0), (.29, .003, .29), 0); m.page("t_tilt_plate", (0, .0274, 0), .29, .29)
    m.rod("brass", (0, .024, -.158), (0, .50, -.158), .006, 14); m.turn("brass", [(.020, 0), (.020, .006), (.008, .010)], (0, .024, -.158), 20); m.tube("brass", smooth([(0, .49, -.158), (0, .525, -.14), (0, .53, -.07), (0, .53, .004)], 6), .005, 12)
    b = p.part("Bob", (0, .527, 0), script="plumb.gd"); b.rod("string", (0, 0, 0), (0, -.395, 0), .0009, 5); b.turn("brass", [(.0012, -.492), (.004, -.478), (.0165, -.445), (.019, -.425), (.016, -.41), (.006, -.404), (.005, -.394), (.002, -.39)], sides=28, cap_bottom=True)
    p.read("Plate", (0, .05, .02), (.3, .06, .28), "where down was\n\nA dot each morning. The rings are one degree apart.\n\n(red, outside the third ring: the big one)", "Look")
if __name__ == "__main__":
    for n in (sys.argv[1:] or list(ALL)): ALL[n]()
