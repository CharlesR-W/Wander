"""The car kit. All light, nothing deeper than 0.25 m; origins at the fixing point unless it stands on the floor."""
from base import *
def car_handle():
    p = Prop("car_handle", "Grab handle, turned brass with a leather grip worn on one side.", "car, each side of the doorway, centre 1.2 m up"); L = .46
    for s in (-1, 1):
        with p.at(0, s*L/2, 0, rx=90): p.lathe("brass", [(0, 0), (.026, 0), (.026, .004), (.014, .012), (.010, .03), (.012, .052), (.0155, .060), (.0155, .074), (0, .080)], 24); 
        [p.cyl("steel", (q*.018, s*L/2, .003), (q*.018, s*L/2, .0055), .0035, seg=10) for q in (-1, 1)]
    with p.at(0, -L/2-.02, .064): p.lathe("brass", [(0, 0), (.008, .002), (.011, .010), (.008, .020), (.0105, .034), (.0105, .09), (.0135, .096), (.0135, .104), (.0115, .11), (.0115, L+.04-.11), (.0135, L+.04-.104), (.0135, L+.04-.096), (.0105, L+.04-.09), (.0105, L+.04-.034), (.008, L+.04-.02), (.011, L+.04-.01), (.008, L+.038), (0, L+.04)], 20); p.cyl("hide", (0, .112, 0), (0, L+.04-.112, 0), .0138, seg=20); [p.ring("leather", .0138, .0012, (0, .13+.022*k, 0), seg=18) for k in range(11)]
    return finish(p)
def car_shelf():
    p = Prop("car_shelf", "Folding shelf on brass stays, let down, with a flask, a sandwich tin and a cup that will not slide.", "car side wall under the sill, shelf top 0.68 m, 0.24 m deep"); W, D = .46, .23; p.box("oak", 0, -.085, .008, W, .09, .016, .003); p.box("oak", 0, -.018, .016+D/2, W, .018, D, .004)
    p.cyl("brass", (-W/2+.04, -.008, .016), (W/2-.04, -.008, .016), .0045)
    for s in (-1, 1): p.cyl("brass", (s*.18, -.07, .018), (s*.18, -.016, .15), .0045); p.cyl("brass", (s*.18-.008, -.07, .018), (s*.18+.008, -.07, .018), .008); p.cyl("brass", (s*.18-.008, -.018, .15), (s*.18+.008, -.018, .15), .008); p.cyl("brass", (s*(W/2-.01), 0, D), (s*(W/2-.01), .028, D), .0035)
    p.cyl("brass", (-W/2+.01, .026, D), (W/2-.01, .026, D), .0035); p.ring("brass", .044, .003, (.06, .004, .10), w=.008)
    with p.at(-.13, 0, .10): p.cyl("green", (0, 0, 0), (0, .19, 0), .038, seg=28); p.cyl("nickel", (0, .19, 0), (0, .21, 0), .038, .028, seg=28); p.cyl("creamd", (0, .205, 0), (0, .262, 0), .030, .028, seg=28); p.ring("nickel", .0385, .003, (0, .012, 0), w=.018); p.tube("nickel", [(.037, .17, 0), (.062, .15, 0), (.062, .07, 0), (.037, .05, 0)], .0035)
    cup(p, .06, 0, .10, .036, .07)
    with p.at(.165, 0, .125, ry=82): p.box("nickel", 0, 0, 0, .15, .045, .10, .010); p.box("nickel", 0, .040, 0, .154, .010, .104, .004); im = new(.09, .035, (222, 210, 180), 3200); d = ImageDraw.Draw(im); text(d, (im.width/2, im.height/2), "cheese (good)", font("hand", .019*3200), PENCIL); flat(p, im, .0, .050, 0, .09, .035, 90 if False else 0)
    return finish(p)
def car_lamp():
    p = Prop("car_lamp", "Reading lamp on a stiff neck, shade dented on the side nearest the door.", "car wall beside the seat, 1.35 m up, or any wall by a chair")
    with p.at(0, 0, 0, rx=90): p.lathe("brass", [(0, 0), (.038, 0), (.038, .006), (.026, .016), (.014, .022), (0, .024)], 28)
    p.ball("black", (0, -.022, .020), .006); N = [(0, 0, .02), (0, .03, .06), (.02, .085, .10), (.06, .105, .15), (.085, .085, .185)]; p.tube("brass", N, .0062, 10)
    with p.at(.088, .078, .192, rx=-32, rz=14): p.lathe("green", [(.060, -.055), (.062, -.053), (.056, -.022), (.036, .004), (.018, .014), (.014, .030), (0, .032)], 36); p.lathe("white", [(.013, .012), (.034, .002), (.054, -.023), (.0595, -.054)], 36); p.ball("warm", (0, -.018, 0), .017); p.ring("brass", .061, .0018, (0, -.054, 0))
    p.nodes.append('[node name="Lamp" type="SpotLight3D" parent="."]\ntransform = Transform3D(1, 0, 0, 0, 0.342, 0.94, 0, -0.94, 0.342, 0.1, 0.05, 0.205)\nlight_color = Color(1, 0.85, 0.69, 1)\nlight_energy = 1.1\nspot_range = 2.2\nspot_angle = 50.0\nspot_angle_attenuation = 0.8\nshadow_enabled = false\n'); p.omni("Spill", (.1, .03, .21), .10, .9); return finish(p)
def car_rug():
    p = Prop("car_rug", "Flat-woven rug in the colours of the charts, trodden thin where the door is.", "car floor, the long way; also a landing or a berth side"); W, D = 1.50, .84; k = 1100; w, h = int(W*k), int(D*k); NV, RU, CR, OC, GR = (38, 46, 66), (122, 50, 34), (202, 190, 160), (164, 122, 56), (62, 78, 64); im = Image.new("RGB", (w, h), NV); d = ImageDraw.Draw(im); st = 11; snap = lambda v: int(v//st*st)
    def dia(cx, cy, rx, ry, c): 
        for y in range(-ry, ry, st): a = snap(rx*max(0, 1-abs(y+st/2)/ry)); d.rectangle([cx-a, cy+y, cx+a, cy+y+st-1], fill=c)
    def teeth(x, c, flip, n=12):
        t = h/n
        for i in range(n):
            for j in range(0, int(t), st): a = snap(44*max(0, 1-abs(j+st/2-t/2)/(t/2))); d.rectangle([x-(a if flip else 0), i*t+j, x+(0 if flip else a), i*t+j+st-1], fill=c)
    for x0, x1, c in ((0, .035, RU), (.035, .05, CR), (.05, .16, OC), (.16, .175, CR), (.825, .84, CR), (.84, .95, OC), (.95, .965, CR), (.965, 1, RU)): d.rectangle([w*x0, 0, w*x1, h], fill=c)
    teeth(w*.05, RU, False); teeth(w*.95, RU, True); teeth(w*.16, NV, True); teeth(w*.84, NV, False)
    for i in range(4): cx = int(w*(.26+.16*i)); dia(cx, h//2, 118, 330, [RU, GR, RU, GR][i]); dia(cx, h//2, 88, 250, CR); dia(cx, h//2, 66, 190, [NV, RU, NV, RU][i]); dia(cx, h//2, 32, 92, OC)
    for i in range(3): cx = int(w*(.34+.16*i)); dia(cx, int(h*.1), 44, 78, OC); dia(cx, int(h*.9), 44, 78, OC)
    d.ellipse([w*.58, h*.28, w*.585, h*.285], fill=CR); a = np.asarray(im).astype(float); r = np.random.default_rng(3); yy, xx = np.mgrid[0:h, 0:w]; a *= (.90+.10*np.sin(yy*2*np.pi/5.5))[..., None]*r.normal(1, .06, (h, w))[..., None]*(1+np.repeat(r.normal(0, .05, (1, w//4+1)), 4, 1)[:, :w])[..., None]; wear = np.exp(-(((xx/w-.86)/.16)**2+((yy/h-.5)/.28)**2)); a = a*(1-.30*wear[..., None])+np.array((168, 156, 132))*.30*wear[..., None]; im = Image.fromarray(a.clip(0, 255).astype("uint8"))
    u = np.linspace(-1, 1, 40); v = np.linspace(-1, 1, 20); z = lambda a, b: .006+.0035*max(0, math.sin(a*7+b*2))*abs(a)**3+.010*max(0, a*b-.80)/.2; p.sheet(im, [[(a*W/2, z(a, b), b*D/2+.006*math.sin(a*5)) for a in u] for b in v], "art", "jute")
    for s in (-1, 1): [p.cyl("sheet", (s*W/2, .005, b*D/2+.006*math.sin(s*5)), (s*(W/2+.055+.008*math.sin(b*50)), .002, b*D/2+.010*math.sin(b*80)), .0032, .0022, seg=5) for b in np.linspace(-.985, .985, 42)]
    return finish(p)
def car_net():
    p = Prop("car_net", "Luggage net with a book, gloves and an apple in it.", "car, over the windows or the blind end, rail 1.95 m up; 0.24 m deep"); W, D = .74, .22
    for s in (-1, 1): p.tube("brass", [(s*W/2, .03, .0), (s*W/2, .012, .10), (s*W/2, .025, D)], .006); p.cyl("brass", (s*W/2, .03, 0), (s*W/2, .03, .006), .018); p.tube("brass", [(s*W/2, -.10, .004), (s*W/2, -.06, .05), (s*W/2, .012, .10)], .0045); p.ball("brass", (s*W/2, .026, D+.002), .011)
    p.cyl("brass", (-W/2, .025, D), (W/2, .025, D), .0065); p.cyl("brass", (-W/2, .03, .004), (W/2, .03, .004), .0045); f = lambda a, b: (-W/2+W*a, .027-.075*math.sin(math.pi*b)*(.55+.45*math.sin(math.pi*a)), .004+(D-.004)*b)
    for k in range(-5, 24):
        for sg in (1, -1):
            pts = [f(a, b) for b in np.linspace(0, 1, 7) for a in [(k+sg*b*5+(0 if sg > 0 else 5))/23] if -1e-6 <= a <= 1.0001]
            if len(pts) > 1: p.tube("cotton", pts, .0013, 4, smooth=False)
    with p.at(-.16, -.008, .115, rz=-4, rx=3): book(p, 0, 0, 0, .19, .13, .03, "redtag", 3)
    with p.at(.06, -.030, .11): [p.soft("leather", .0+.03*i, .012*i, 0, .10, .022, .085, 3) for i in range(2)]; [p.soft("leather", -.055-.012*(j % 2), .004, -.030+.02*j, .07, .018, .018, 3, n=6) for j in range(4)]
    with p.at(.24, -.012, .115): p.ball("redtag", (0, 0, 0), .034, .92); p.cyl("dark", (0, .026, 0), (.006, .044, 0), .0018, seg=6)
    return finish(p)
def car_strap():
    p = Prop("car_strap", "Two hanging straps on a brass rod, one shortened with a knot to suit a single height.", "car ceiling, rod 0.10 m below it"); L = .62
    p.cyl("brass", (-L/2, -.10, 0), (L/2, -.10, 0), .011)
    for s in (-1, 1):

        with p.at(s*(L/2-.03), 0, 0): p.cyl("brass", (0, -.10, 0), (0, 0, 0), .008); p.cyl("brass", (0, -.006, 0), (0, 0, 0), .030); p.ball("brass", (s*.03, -.10, 0), .016)
    for x, l in ((-.13, .34), (.14, .26)):
        th = np.linspace(0, np.pi*2, 30); pts = [(x, -.10+.016*math.cos(a), .016*math.sin(a)) for a in np.linspace(-2.2, 2.2, 9)]; pts = pts[::1]; z = .013; path = [(x, -.10-l, .002)]+[(x, -.15, .010)]+[(x, -.10+.0145*math.sin(a), .0145*math.cos(a)) for a in np.linspace(-.4, np.pi+.4, 9)]+[(x, -.15, -.010), (x, -.10-l, -.002)]
        p.grid("leather", [[(a+w, b, c) for w in (-.017, .017)] for a, b, c in path], two=True); p.box("brass", x, -.19, .0, .044, .030, .024, .003)
        with p.at(x, -.10-l-.045, 0): 
            p.cyl("oakv", (-.050, -.030, 0), (.050, -.030, 0), .0125); [p.tube("brass", [(s*.052, -.030, 0), (s*.050, .0, 0), (s*.020, .040, 0), (0, .046, 0)], .0045) for s in (-1, 1)]
        if x > 0: p.ball("leather", (x, -.27, 0), .027, .7); p.tube("leather", [(x-.024, -.262, .006), (x-.01, -.258, .024), (x+.012, -.272, .025), (x+.027, -.285, .008)], .0075); p.tube("leather", [(x+.02, -.255, .01), (x+.045, -.262, .012), (x+.055, -.285, .010)], .0065)
    return finish(p)
if __name__ == "__main__": run([car_handle, car_shelf, car_lamp, car_rug, car_net, car_strap])
