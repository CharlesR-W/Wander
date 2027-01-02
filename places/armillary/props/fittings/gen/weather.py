"""Listening room: the weather door, the platform outside it, and what hangs beside it."""
from base import *
def rr(w, h, r, x=0, y=0, n=7):
    """rounded rectangle centred on x, underside y"""
    return [(x+sx*(w/2-r)+r*math.cos(q), y+h/2+sy*(h/2-r)+r*math.sin(q)) for sx, sy, q0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for q in np.radians(np.linspace(q0, q0+90, n))]
def weather_door():
    p = Prop("weather_door", "Weather door: steel, six dogs on one handwheel, a thick port, and a sill to keep the rain out. Opens into the room.", "Listening room, outer wall; the builder cuts a 1.00 x 2.10 m hole, sill at the floor"); W, H_, Y = .90, 1.94, .10
    p.prism("green", rr(1.20, 2.24, .20, 0, -.02), -.11, .035, rr(W, H_, .15, 0, Y)); p.prism("steel", rr(1.0, 2.04, .17, 0, .05), .035, .042, rr(W+.02, H_+.02, .155, 0, Y-.01)); p.prism("dark", rr(1.24, 2.28, .21, 0, -.04), -.125, -.11, rr(W, H_, .15, 0, Y))
    for x, y in rr(1.10, 2.14, .19, 0, .03, 4): p.cyl("steel", (x, y, .035), (x, y, .046), .012, seg=6)
    for y in (.5, 1.07, 1.64): [p.cyl("steel", (s*.55, y, .035), (s*.55, y, .046), .012, seg=6) for s in (-1, 1)]
    p.box("steel", 0, .085, -.03, .86, .018, .14, .004); [p.box("dark", -.36+.08*k, .1028, -.03, .05, .0015, .10, 0) for k in range(10)]
    HX = -W/2-.035
    with p.part("Hinge", (HX, 0, .05)):
        p.node("x") if False else None
    p.parts[-1].script = None
    hinge = p.parts[-1]
    with p.part("Leaf", (-HX-0, 0, -.05), parent="Hinge"):
        w, h = W-.02, H_-.02; p.prism("rubber", rr(w, h, .14, 0, Y+.01), -.036, .036); p.prism("greenl", rr(w+.05, h+.05, .16, 0, Y-.015), .034, .064); p.prism("greenl", rr(w-.05, h-.05, .12, 0, Y+.035), -.050, -.036)
        PY = 1.58; p.ring("green", .165, .05, (0, PY, .068), (0, 0, 1), w=.03); p.cyl("ceramic", (0, PY, .0645), (0, PY, .066), .145); p.ring("brass", .150, .016, (0, PY, .078), (0, 0, 1), w=.026)
        for i in range(12): a = i*math.pi/6; p.cyl("steel", (.176*math.cos(a), PY+.176*math.sin(a), .08), (.176*math.cos(a), PY+.176*math.sin(a), .09), .0085, seg=6)
        # what the port shows at night: rain on black
        im = Image.new("RGB", (620, 620), (7, 9, 12)); d = ImageDraw.Draw(im); r = np.random.default_rng(2)
        for _ in range(420): x, y, q = r.uniform(0, 620), r.uniform(0, 620), abs(r.normal(0, 3.2))+1; d.ellipse([x-q, y-q, x+q, y+q*1.2], fill=(20, 25, 30)); d.ellipse([x-q*.5, y-q*.7, x, y-q*.2], fill=(78, 86, 92))
        for _ in range(26): x, y = r.uniform(0, 620), r.uniform(0, 400); L = r.uniform(60, 240); d.line([(x, y), (x+r.uniform(4, 30), y+L*.5), (x+r.uniform(10, 50), y+L)], fill=(26, 32, 37), width=4); d.ellipse([x+20, y+L-6, x+34, y+L+10], fill=(60, 68, 74))
        p.disc(im, 0, PY, .067, .144); p.cyl("thin", (0, PY, .076), (0, PY, .080), .144, seg=40)
        for s in (-1, 1): p.rod("iron", (s*.05, PY-.18, .094), (s*.05, PY+.18, .094), r=.0065)
        # stiffening ribs, six dogs on rods to a centre gear
        for y in (.24, 1.27): p.box("greenl", 0, y, .066, w-.14, .04, .026, .006)
        CY = .96; p.cyl("green", (0, CY, .062), (0, CY, .098), .105, seg=40); bolts(p, "steel", .085, 8, 0, 0, 0) if False else [p.cyl("steel", (.086*math.cos(a), CY+.086*math.sin(a), .097), (.086*math.cos(a), CY+.086*math.sin(a), .104), .006, seg=6) for a in np.linspace(0, 2*np.pi, 8, endpoint=False)]
        for s in (-1, 1):
            for yy in (.42, .96, 1.80):
                xe = s*(w/2-.02); xs = s*.19; p.cyl("steel", (s*.10, CY+(.05 if yy > 1 else -.05 if yy < .9 else 0), .083), (xs, CY+(.09 if yy > 1 else -.09 if yy < .9 else 0), .083), .010) if yy != .96 else p.cyl("steel", (s*.10, CY, .083), (xe, CY, .083), .010)
                if yy != .96: X = s*.30; p.cyl("steel", (xs, CY+(.09 if yy > 1 else -.09), .083), (X, yy, .083), .009); p.cyl("steel", (X, yy, .083), (xe, yy, .083), .009); p.cyl("brass", (X, yy, .066), (X, yy, .098), .019)
                p.box("green", s*(w/2-.065), yy-.032, .078, .05, .064, .032, .005)
                with p.at(xe+s*.022, yy, .085, rz=s*-8): p.box("steel", 0, -.018, 0, .085, .036, .024, .006)
        nm = brass("WEATHER DOOR", .30, .085, .026, "knock, then listen, then turn"); p.box("brass", 0, 1.175, .064, .30, .085, .003, .001); p.art(nm, 0, 1.2175, .0677, .30, .085, "engr")
        nm = plate("OPEN ONLY BELOW 20 m/s\nAIR SPEED IS 80 m/s", .026, 2600, (236, 226, 204), (120, 26, 20), "rg", .7, .64); p.art(nm, 0, .52, .0648, nm.mw, nm.mh); p.box("rubber", 0, .14, .064, w-.12, .06, .006, .002)
        for y in (.34, 1.66): p.cyl("green", (HX, y-.07, .05) if False else (HX, y-.07, .05), (HX, y+.07, .05), .024); p.cyl("steel", (HX, y-.085, .05), (HX, y+.085, .05), .012); p.box("green", HX/2-.22*0-.19, y-.045, .068, .28, .09, .014, .004)
    with p.part("Wheel", (-HX, CY, .05), parent="Hinge"):
        p.cyl("steel", (0, 0, 0), (0, 0, .085), .022); p.ring("brass", .205, .0145, (0, 0, .075), (0, 0, 1)); p.cyl("brass", (0, 0, .06), (0, 0, .096), .040); p.cyl("redtag", (0, 0, .096), (0, 0, .099), .022)
        for i in range(5): a = i*2*math.pi/5+.3; p.cyl("brass", (.03*math.cos(a), .03*math.sin(a), .074), (.198*math.cos(a), .198*math.sin(a), .075), .0105, .0085)
        for i in range(10): a = i*math.pi/5; p.ball("brass", (.2055*math.cos(a), .2055*math.sin(a), .075), .018, seg=12)
    for k in hinge.props.copy(): pass
    hinge.props.update(script=Raw(p.e("Script", RES+"weather_door.gd")), open_angle=-100.0, duration=2.2, prompt="Turn the wheel", wheel=Raw('NodePath("Wheel")'))
    p.sub.append('[sub_resource type="BoxShape3D" id="leaf"]\nsize = Vector3(0.9, 1.95, 0.1)\n')
    p.nodes.append('[node name="Body" type="AnimatableBody3D" parent="Hinge"]\nsync_to_physics = false\n\n[node name="Shape" type="CollisionShape3D" parent="Hinge/Body"]\nposition = Vector3(%.3f, 1.07, 0)\nshape = SubResource("leaf")\n' % -HX)
    for s in (-1, 1): p.col(s*.53, 0, -.04, .15, 2.2, .16)
    p.col(0, 2.04, -.04, 1.2, .18, .16); r = finish(p); f = H/'weather_door.tscn'; f.write_text(f.read_text().replace(f"{r['size'][0]:.2f} x", '1.24 x', 1)); r['size'][0] = 1.24; return r      # the hinged leaf is measured off its own origin
def weather_platform():
    p = Prop("weather_platform", "The small platform outside the weather door: open grating, three rails, a rain gauge, a wind vane and a line to clip on to.", "outside the Listening room, same position and yaw as weather_door"); W, D = 1.50, 1.20; zc = -.14-D/2; p.cur.shadow = True
    for i in range(38): p.box("iron", -W/2+.03+i*(W-.06)/37, -.032, zc, .005, .032, D-.08, 0)
    for i in range(9): p.box("iron", 0, -.010, -.14-.06-i*(D-.12)/8, W-.06, .008, .006, 0)
    for s in (-1, 1): p.box("dark", s*(W/2-.012), -.10, zc, .024, .105, D, .004)
    for z in (-.14-.012, -.14-D+.012): p.box("dark", 0, -.10, z, W, .105, .024, .004)
    for s in (-1, 1): p.cyl("dark", (s*.6, -.06, -.14-D+.06), (s*.6, -.95, -.15), .028); p.box("dark", s*.6, -1.06, -.135, .14, .22, .03, .005); [p.cyl("steel", (s*.6+t, -1.02, -.15), (s*.6+t, -1.02, -.165), .011, seg=6) for t in (-.045, .045)]
    Z1 = -.14-D+.035; X1 = W/2-.035; posts = [(-X1, -.18), (-X1, (Z1-.18)/2), (-X1, Z1), (0, Z1), (X1, Z1), (X1, (Z1-.18)/2), (X1, -.18)]
    for x, z in posts: p.cyl("dark", (x, -.03, z), (x, 1.07, z), .019); p.cyl("steel", (x, 0, z), (x, .012, z), .034)
    for y, r, m in ((1.08, .024, "steel"), (.72, .012, "dark"), (.38, .012, "dark")): p.tube(m, [(-X1, y, -.16), (-X1, y, Z1+.10), (-X1+.03, y, Z1+.03), (-X1+.10, y, Z1), (X1-.10, y, Z1), (X1-.03, y, Z1+.03), (X1, y, Z1+.10), (X1, y, -.16)], r, 10)
    for s, a in ((-1, 90), (1, 90)): p.box("dark", s*(W/2-.02), 0, zc, .006, .10, D-.1, .001)
    p.box("dark", 0, 0, -.14-D+.02, W-.06, .10, .006, .001)
    # jackstay with a snap hook left on it
    p.rod("steel", (-.62, 1.32, -.165), (.62, 1.32, -.165), r=.007) if False else None
    p.tube("steel", [(X1, .96, -.20), (X1-.055, .955, -.5), (X1-.055, .955, Z1+.3), (X1, .96, Z1+.08)], .005); p.ring("brass", .022, .0045, (X1-.055, .93, -.62), (1, 0, .3)); p.tube("rope", [(X1-.055, .905, -.62), (X1-.07, .55, -.60), (X1-.05, .10, -.66), (X1-.2, .012, -.55), (X1-.34, .012, -.72), (X1-.18, .012, -.84), (X1-.10, .016, -.66)], .0065, 8)
    # rain gauge, vane with a little white arrow
    with p.at(-X1, 1.10, Z1+.02): p.cyl("copper", (0, 0, 0), (0, .24, 0), .048, seg=28); p.lathe("brass", [(.047, .235), (.056, .24), (.0585, .30), (.055, .30), (.050, .25), (.012, .215)], 32); p.box("thin", 0, .05, .049, .02, .15, .004, .001); lab(p, "RAIN", 0, .028, .050, .012)
    with p.at(X1, 1.08, Z1+.02):
        p.cyl("steel", (0, 0, 0), (0, .46, 0), .010); p.cyl("brass", (0, .44, 0), (0, .50, 0), .018)
        with p.part("Vane", (0, .48, 0), ry=8, script="flutter.gd"): p.cyl("steel", (0, .03, -.20), (0, .03, .17), .006); p.cyl("white", (0, .03, -.27), (0, .03, -.19), .0005, .020); p.box("white", 0, -.01, .15, .003, .08, .09, .001)
    im = plate("HEADING 072", .03, 2400, (226, 220, 200), (20, 20, 20), "rg")
    with p.at(0, .90, Z1+.022): p.box("dark", 0, 0, -.004, im.mw+.02, im.mh+.014, .006, .001); p.art(im, 0, im.mh/2+.007, .0003, im.mw, im.mh)
    p.col(0, -.10, zc, W, .10, D); p.col(0, 0, Z1, W, 1.1, .05); [p.col(s*X1, 0, zc, .05, 1.1, D) for s in (-1, 1)]; return finish(p)
def coat(p, x, y, z, m, L=1.15, w=1.0, lining="dark", collar=None, n=7, ph=0, sl=.60):
    """a long coat hung by its loop at (x,y,z)"""
    with p.at(x, y, z):
        s = [(-L, 0, .0, .265*w, .105, .13), (-L*.78, 0, 0, .245*w, .10, .12), (-L*.5, 0, 0, .215*w, .095, .09), (-.30, 0, 0, .205*w, .088, .05), (-.16, 0, 0, .20*w, .078, .025), (-.095, 0, -.005, .165*w, .066, .01), (-.045, 0, -.01, .085*w, .052, .0), (-.01, 0, -.012, .062*w, .046, 0)]; drape(p, m, s, n, 48, ph)
        for q in (-1, 1): sleeve(p, m, [(q*.105*w, -.150, 0), (q*.205*w, -.225, .012), (q*.245*w, -.42, .03), (q*.235*w, -.14-sl, .055)], .060, .052)
        p.grid(collar or m, [[(r*math.sin(t), yy, -.010+rz*math.cos(t)) for t in np.linspace(-2.7, 2.7, 25)] for r, rz, yy in ((.064*w, .048, -.02), (.070*w, .056, .035), (.088*w, .074, .005), (.108*w, .092, -.045))], two=True)
        zf = lambda yy: np.interp(yy, [-L, -L*.5, -.30, -.16, -.06], [.123, .112, .098, .086, .062]); ys = np.linspace(-L+.02, -.07, 14); p.grid(m, [[(u, v, zf(v)+.005-abs(u-.01)*.05) for u in (.05, .01, -.028)] for v in ys], two=True)
        return zf
def storm_coat():
    p = Prop("storm_coat", "Storm oilskin, sou'wester, harness and boots on their board, with the safety line flaked down beside them.", "Listening room, on the hinge side of the weather door"); W = 1.12
    p.box("oak", 0, 1.66, .012, W, .13, .024, .004); p.box("oak", 0, 1.95, .09, W, .024, .18, .003); [p.prism("oak", [(x-.012, 1.79), (x+.012, 1.79), (x+.012, 1.95), (x-.012, 1.95)], 0, .15) for x in (-.5, .5)]
    for x in (-.30, .10, .42): hook(p, x, 1.73, .024, "brass", 1.15)
    zf = coat(p, -.30, 1.745, .115, "oilskin", 1.22, 1.06, collar="woven", ph=.6)
    for k in range(5): y = 1.745-.16-.17*k; p.box("brass", -.285, y, .115+float(zf(-.16-.17*k))+.008, .046, .020, .006, .002); p.cyl("brass", (-.272, y+.01, .115+float(zf(-.16-.17*k))+.011), (-.272, y+.01, .115+float(zf(-.16-.17*k))+.022), .005)
    # sou'wester on the shelf
    with p.at(-.28, 1.975, .085, ry=20):
        p.lathe("oilskin", [(.085, .012), (.088, .05), (.075, .10), (.045, .125), (0, .130)], 40); t = np.linspace(0, 2*np.pi, 49); br = lambda k: np.stack([(.085+k*(.05+.045*np.maximum(0, np.sin(t))))*np.cos(t)*.95, .014-k*.010+.012*k*np.cos(2*t), -(.085+k*(.05+.045*np.maximum(0, np.sin(t))))*np.sin(t)], 1); p.grid("oilskin", [br(0), br(.5), br(1)], two=True)
    book(p, .12, 1.975, .085, .13, .17, .022, "navy", 80); p.cyl("nickel", (.34, 1.975, .09), (.34, 2.10, .09), .034); p.cyl("thin", (.34, 2.10, .09), (.34, 2.115, .09), .032); p.tube("nickel", [(.305, 2.09, .09), (.315, 2.18, .09), (.365, 2.18, .09), (.375, 2.09, .09)], .004)
    # harness: webbing loops, brass rings, two snap hooks
    def web(pts, w=.042, m="canvas"):
        P_ = np.array(pts, float); q = np.linspace(0, len(P_)-1, 24); C = np.stack([np.interp(q, range(len(P_)), P_[:, i]) for i in range(3)], 1); [C.__setitem__(slice(1, -1), (C[:-2]+2*C[1:-1]+C[2:])/4) for _ in range(3)]; T_ = np.gradient(C, axis=0); T_ /= np.linalg.norm(T_, axis=1, keepdims=True); S_ = np.cross(T_, [0, 0, 1.]); S_ /= np.maximum(np.linalg.norm(S_, axis=1, keepdims=True), 1e-6); p.grid(m, [[c-s_*w/2, c+s_*w/2] for c, s_ in zip(C, S_)], two=True)
    web([(.10, 1.75, .09), (.0, 1.58, .075), (-.02, 1.30, .07), (.07, 1.14, .08)]); web([(.10, 1.75, .09), (.20, 1.58, .08), (.22, 1.30, .075), (.13, 1.14, .085)]); web([(-.03, 1.34, .085), (.10, 1.31, .11), (.23, 1.34, .085)], .05, "leather"); web([(.07, 1.14, .09), (.02, .96, .08), (.10, .86, .10), (.17, .96, .085), (.13, 1.14, .095)], .036)
    p.ring("brass", .026, .0045, (.10, 1.315, .125), (0, .2, 1)); p.box("brass", .17, 1.30, .108, .05, .055, .006, .002); p.ring("brass", .02, .004, (.10, 1.135, .10), (0, 0, 1))
    # the line: a coil on the third hook, tail to a snap hook
    rg = np.random.default_rng(4)
    for k in range(7):
        t = np.linspace(0, 2*np.pi, 15); a = .105+rg.uniform(-.008, .008); b = .20+rg.uniform(-.012, .014); p.tube("rope", [(.42+a*math.sin(q), 1.76-b+b*math.cos(q), .068+.010*k+.008*math.sin(q*2+k)) for q in np.linspace(0, 2*np.pi, 25)], .0065, 6, smooth=False)
    p.tube("rope", [(.33+.20*(k/8), 1.475+.02*math.sin(k*1.2), .066+.075*abs(math.sin(k*math.pi/8*1.0))) for k in range(9)], .0065, 6); p.tube("rope", [(.50, 1.50, .13), (.52, 1.25, .12), (.50, 1.02, .11)], .0065, 7)
    with p.at(.50, .985, .11): p.ring("brass", .011, .003, (0, .022, 0), (0, 0, 1)); p.tube("brass", [(.008, .008, 0), (.022, -.02, 0), (.020, -.06, 0), (0, -.078, 0), (-.018, -.06, 0), (-.018, -.038, 0)], .005); p.cyl("steel", (-.018, -.038, 0), (-.006, .008, 0), .0034)
    im = card("Clip on before the wheel.\nCount to ten with the door open.\nCount again when it is shut.\nThe numbers should agree.", .24, .135, .0145, "THE LINE IS 6 m", "rgn")
    p.box("mahog", .30, .60, .009, .27, .165, .016, .003); p.art(im, .30, .6825, .0178, .24, .135)
    # boots in a drip tray
    p.box("copper", 0, 0, .19, .98, .006, .34, .002); [p.box("copper", 0, 0, .19+s*.168, .98, .035, .005, .001) for s in (-1, 1)]; [p.box("copper", s*.488, 0, .19, .005, .035, .34, .001) for s in (-1, 1)]
    for x, ry in ((-.22, 6), (-.05, -4)):
        with p.at(x, .006, .20, ry=ry):
            p.box("boot", 0, 0, .02, .088, .022, .27, .010); p.soft("boot", 0, .012, .065, .095, .095, .18, 2.6, .1); th = np.linspace(0, 2*np.pi, 25); p.grid("boot", [np.stack([rx*np.cos(th), np.full(25, y), zc-rz*np.sin(th)], 1) for y, rx, rz, zc in ((.012, .042, .058, -.045), (.08, .043, .060, -.042), (.14, .047, .056, -.048), (.24, .054, .060, -.052), (.34, .058, .064, -.050), (.36, .060, .066, -.050))], two="dark"); p.ring("cream", .0, .0, (0, 0, 0)) if False else None; p.box("cream", 0, .018, .157, .05, .006, .006, .001)
    p.soft("knit", .28, .036, .20, .22, .09, .14, 2.8, .3); p.col(0, 0, .12, W, 2.0, .24)
    p.note("LineNotice", "THE LINE IS SIX METRES\n\nClip on before the wheel.\nCount to ten with the door open.\nCount again when it is shut.\nThe numbers should agree.", .30, .6825, .03, .28, .18, .06); return finish(p)
if __name__ == "__main__": run([weather_door, weather_platform, storm_coat])
