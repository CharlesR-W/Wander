"""Valves, the five bays and a rank.  python3 gen/bays.py (or gen/all.py for everything and the atlas)"""
from sunkit import *
W, D, H = .84, .62, 2.34; F = D/2                      # F = front plane
# ---- valves: surface order base, anode, getter, glow, glass
def valve(kind):
    k = K(); k.order = []; [k.surf.__setitem__(m, ([], [], [], [])) or k.order.append(m) for m in ("valve_base", "valve_anode", "valve_getter", "valve_glow", "valve_glass")]
    if kind == "st":
        k.lathe("valve_base", [(.0175, 0), (.0185, .003), (.0185, .034)], 8)
        for s in (-1, 1): k.bar("valve_anode", (s*.0085, .078, 0), (.006, .052, .026), .002)
        k.box("valve_anode", (-.016, .105, -.014), (.016, .1065, .014))
        for z in (-.006, 0, .006): k.box("valve_glow", (-.0028, .047, z-.0014), (.0028, .109, z+.0014))
        k.lathe("valve_getter", [(.0172, .118), (.0172, .130), (.010, .1395), (.001, .1425)], 8, cap_top=False)
        k.lathe("valve_glass", [(.0165, .034), (.0255, .062), (.0262, .082), (.0185, .112), (.0182, .130), (.011, .1405), (.001, .1435)], 9, cap_top=False)
    elif kind == "small":
        k.lathe("valve_base", [(.0105, 0), (.0105, .008)], 6)
        for s in (-1, 1): k.box("valve_anode", (s*.0045-.0015, .016, -.005), (s*.0045+.0015, .040, .005))
        k.box("valve_glow", (-.0018, .011, -.003), (.0018, .045, .003)); k.lathe("valve_getter", [(.0088, .046), (.0078, .052), (.001, .057)], 6, cap_top=False)
        k.lathe("valve_glass", [(.0097, .008), (.0097, .046), (.0075, .054), (.001, .060)], 6, cap_top=False)
    else:
        k.lathe("valve_base", [(.026, 0), (.027, .004), (.027, .040)], 12)
        for s in (-1, 1): k.bar("valve_anode", (s*.014, .125, 0), (.009, .085, .044), .003)
        for y in (.080, .170): k.box("valve_anode", (-.027, y-.001, -.024), (.027, y+.001, .024))
        for z in (-.012, 0, .012): k.box("valve_glow", (-.004, .060, z-.002), (.004, .176, z+.002))
        k.lathe("valve_getter", [(.0275, .192), (.026, .210), (.014, .226), (.001, .230)], 12, cap_top=False)
        k.lathe("valve_glass", [(.025, .040), (.0385, .085), (.040, .125), (.029, .180), (.028, .205), (.015, .2275), (.001, .2315)], 14, cap_top=False)
    k.write(str(HERE/f"mesh/valve_{kind}.obj")); print("valve", kind, k.tris())

LOOM = ["cloth:#7a6a48", "cloth:#4a2a1c", "cloth:#8a7c5a", "cloth:#2c3a30", "cloth:#6b2a20", "cloth:#8a7c5a", "cloth:#2a2622"]
def carcass(k, code, title, meters, y0=.34, y1=2.0, depth=D):
    """Green case, cream frame round an opening y0..y1, header with plate, meters and lamp, tray of cable on top."""
    g, c = "enamel_green", "enamel_cream"
    k.bar("steel_rib", (0, .05, -.02), (W-.05, .10, D-.08), .004)
    for s in (-1, 1): k.bar(g, (s*(W/2-.0125), (H+.10)/2, 0), (.023, H-.10, D), .004)
    k.bar(g, (0, H-.011, 0), (W-.05, .022, D), .003); k.bar(g, (0, .111, 0), (W-.05, .022, D), .003); k.box("steel_rib", (-W/2+.02, .1, -F), (W/2-.02, H, -F+.01))
    # header
    hy = (y1+.035+H-.022)/2; hh = H-.022-y1-.035; k.bar(c, (0, hy, F-.012), (W-.052, hh-.006, .022), .004)
    with k.at(0, hy, F-.001):
        k.screws(W-.09, hh-.04, .005); n = len(meters)
        for i, m in enumerate(meters): k.meter(.062, *m, x=(i-(n-1)/2)*.15+.115)
        k.plate([title, code], .225, .066, x=-.265, y=.024, screws=True); k.lamp(x=-.345, y=-.052); k.toggle(-.30, -.052)
        k.knob(.014, -40, x=-.235, y=-.052)
    # louvred foot
    k.bar(c, (0, (y0+.122)/2-.004, F-.012), (W-.052, y0-.134, .022), .004)
    with k.at(0, (y0+.122)/2-.004, F-.001): k.louvres(c, .60, y0-.20, 6); k.screws(W-.09, y0-.17, .005)
    # tray and loom; ends meet the next bay's
    for s in (-1, 1): k.bar("steel_rib", (s*.25, H+.035, -.05), (.03, .07, .30), .003)
    for z in (-.20, .10): k.bar("steel_rib", (0, H+.075, z), (W, .05, .006), 0)
    rng = random.Random(code)
    for i, m in enumerate(LOOM*2):
        z = -.18+.036*(i % 7)+(.018 if i > 6 else 0); y = H+.088+(.022 if i > 6 else 0)
        k.tube(m, [(-W/2, y, z), (-.2, y+rng.uniform(-.005, .008), z+rng.uniform(-.006, .006)), (.2, y+rng.uniform(-.005, .008), z+rng.uniform(-.006, .006)), (W/2, y, z)], .0125, 6, caps=False)
    for j, z in enumerate((-.14, -.06, .02)): k.cable(LOOM[j*2], [(-.15+.12*j, H+.10, z), (-.06+.12*j, H+.125, z), (-.01+.12*j, H+.06, z+.01), (-.01+.12*j, H-.01, z+.01)], .012)
    for x in (-.36, .0, .36): k.bar("cloth:#b8a878", (x, H+.099, -.053), (.008, .052, .262), .002)

def doorframe(k, w, y0, y1, st=.052, glass=True, leaf=True):
    """Glazed leaf hinged at x = 0, reaching to +x; its face at z = 0."""
    h = y1-y0; c = "enamel_cream"
    for x in (st/2, w-st/2): k.bar(c, (x, (y0+y1)/2, -.011), (st, h, .024), .005)
    for y in (y0+st/2, y1-st/2): k.bar(c, (w/2, y, -.011), (w-2*st+.002, st, .024), .005)
    for x in (st+.004, w-st-.004): k.box("bakelite", (x-.004, y0+st, -.018), (x+.004, y1-st, -.002))
    for y in (y0+st+.004, y1-st-.004): k.box("bakelite", (st, y-.004, -.018), (w-st, y+.004, -.002))
    with k.at(w-st/2, (y0+y1)/2-.1, .001): k.handle(.16); k.bar("steel_bright", (0, -.13, .002), (.022, .05, .004), .001)
    for y in (y0+.18, y1-.18): k.rod("steel_bright", (-.002, y-.04, .002), (-.002, y+.04, .002), .007)
def glass_pane(w, y0, y1, st=.052):
    g = K(); g.art("glass_clear", (0, 0, 1, 1), w-2*st, y1-y0-2*st, -.010, w/2, (y0+y1)/2); return g

def chassis(k, y, n, rows, pitch, up, label, deck=.38, z=F-.045, lit=True, controls=True):
    """One pull-out: front strip with controls, deck, lit back plate up to the next deck. Deck top at y."""
    w = W-.07; k.bar("steel_greygreen", (0, y-.028, z), (w, .056, .012), .002)
    with k.at(0, y-.028, z+.006):
        k.plate(label, .10, .020, x=-w/2+.10)
        for s in (-1, 1): k.screw(s*(w/2-.022), 0, .008); 
        if controls:
            for i in range(n): k.lamp("#c8441c" if i == n-2 else "#3a1a10", x=(i-(n-1)/2)*.046+.06, y=.010, r=.005); k.screw((i-(n-1)/2)*.046+.06, -.012, .0055, "brass")
            for i in range(2): k.toggle(w/2-.09+.03*i, 0, i == 0, .016)
    m = "valve_lit" if lit else "chassis"; zz = z-.006; u = (w/2)/pitch; p = []
    k._patch(m, [(-w/2, y, zz), (w/2, y, zz), (w/2, y, zz-deck), (-w/2, y, zz-deck)], [(-u+.5*(n % 2 == 0)+n, .20), (u+.5*(n % 2 == 0)+n, .20), (u+.5*(n % 2 == 0)+n, .30), (-u+.5*(n % 2 == 0)+n, .30)], [(0, 1, 2), (0, 2, 3)], False)
    if lit: k._patch("valve_lit_dark", [(-w/2, y, zz-deck), (w/2, y, zz-deck), (w/2, y+up, zz-deck), (-w/2, y+up, zz-deck)], [(-u+.5*(n % 2 == 0)+n, 0), (u+.5*(n % 2 == 0)+n, 0), (u+.5*(n % 2 == 0)+n, 1), (-u+.5*(n % 2 == 0)+n, 1)], [(0, 1, 2), (0, 2, 3)], False)
def cans(k, y, xs, z, h=.07, r=.017, col="chassis"):
    for x in xs: k.cyl(col, (x, y, z), r, h, 10, .002)

def finish(sc, k, glow=((0, 1.15, F+.32),), e=.42, solid=True):
    sc.mesh("Case", k)
    for i, g in enumerate(glow): sc.glow(i+1, g, e, 3.0)
    if solid: sc.box((0, H/2, 0), (W, H, D))
DW = W-.056; Y0, Y1 = .345, 2.03
def arithmetic(name, opened):
    sc = Scene(name, "valve_bay.gd", **({"door_angle": 118.0} if opened else {})); k = K()
    carcass(k, "A 14" if opened else "A 12", "ARITHMETIC", [("PLATE", "VOLTS", [0, 100, 200, 300], .71), ("HEATER", "AMPS", [0, 50, 100, 150], .62)])
    n, p, up = 8, .088, .272; base = Y0+.10; out = 2 if opened else -1
    for j in range(6):
        y = base+j*up
        if j == out: continue
        chassis(k, y, n, 2, p, up-.056, f"ADDER {j+1}", deck=.36); cans(k, y, [(i-3)*p for i in range(7)], F-.335, .085)
    for s in (-1, 1): k.box("steel_rib", (s*(W/2-.03)-.008, Y0, F-.45), (s*(W/2-.03)+.008, Y1, F-.02))
    if opened:
        y = base+out*up; k.box("faces:"+BLACK, (-W/2+.03, y-.06, F-.42), (W/2-.03, y+up-.056, F-.415))
        for s in (-1, 1): k.bar("steel_bright", (s*(W/2-.045), y-.04, F+.02), (.012, .022, .80), .002)          # runners
        for i in range(5): k.cable(LOOM[i], [(-.25+.03*i, y+.02, F-.41), (-.26+.03*i, y-.03, F-.15), (-.22+.035*i, y-.055, F+.02), (-.2+.035*i, y+.0, F+.11)], .006)
        q = K(); w = W-.10                                                                                      # the chassis, tipped up on its pivots: underside to the front
        q.bar("chassis", (0, 0, -.0155), (w, .30, .003), .0005); q.art("chassis_under", (.02, .03, .98, .97), w-.02, .27, .0)
        for a in (-1, 1): q.bar("chassis", (0, a*.149, .012), (w, .003, .056), .0005); q.bar("chassis", (a*(w/2-.0015), 0, .012), (.003, .30, .056), .0005)
        q.bar("steel_greygreen", (0, -.157, .012), (w+.02, .012, .066), .002)
        rng = random.Random(4)
        for i in range(9): x = -.30+.075*i; q.cable(LOOM[i % 7], [(x, .09, .004), (x+rng.uniform(.0, .05), .05, .022), (x+rng.uniform(-.03, .05), -.02, .024), (x+.02, -.08, .004)], .0028, 5)
        for i in range(4): q.rod("faces:#6b2a20", (-.27+.17*i, .02, .014), (-.235+.17*i, .02, .014), .008, 8)
        q.cable("cloth:#c8bc98", [(.28, .145, .04), (.30, .12, .075), (.285, .10, .10), (.285, .085, .105)], .0012, 4)
        with q.at(.285, .045, .104, rz=4, rx=-4): q.art("faces", tag_face(), .085, .055)
        sc.mesh("Chassis", q, pos=(0, y+.10, F+.245), rot=(-38, 0, 0))
        sc.bank("Pulled", "st", (8, 1, 2), (p, .28, .115), (0, 0, 0), parent="Body/Chassis", level=0.0, dead=0.0, rotation_degrees="Vector3(-90, 0, 0)")
        sc.nodes[-1] = sc.nodes[-1].replace("position = Vector3(0, 0, 0)", "position = Vector3(0, 0.0575, -0.017)")
        sc.box((0, y+.06, F+.24), (W-.06, .40, .36))
    sc.bank("Valves", "st", (n, 6, 2), (p, up, .115), (0, base, F-.115), random_seed=3+opened, **({"skip_tiers": f"PackedInt32Array({out})"} if opened else {}))
    sc.node("Door", "Node3D", pos=(-DW/2, 0, F+.003)); d = K(); doorframe(d, DW, Y0, Y1)
    if opened:
        with d.at(DW/2, 1.28, -.024, ry=180): d.art("circuit", (.02, .01, .98, .985), .46, .66); d.screws(.43, .63, .006, "brass")
    else: d.plate("A 12", .08, .026, x=DW/2, y=Y1-.026)
    sc.mesh("Leaf", d, "Body/Door"); sc.mesh("Glass", glass_pane(DW, Y0, Y1), "Body/Door", shadow=False)
    if opened: sc.nodes[-1] += ""; sc.box((-DW/2-.19, (Y0+Y1)/2, F+.35), (.05, Y1-Y0, DW), (0, -28, 0))
    finish(sc, k); sc.write()
def tag_face():
    def draw(d, w, h):
        d.rectangle((0, 0, w, h), fill="#d9c79a"); d.ellipse((w*.46, h*.04, w*.54, h*.16), fill="#3a2c1c")
        for i, t in enumerate(("V9 gone soft.", "swapped 14 Nov", "listen to it again")): d.text((w*.5, h*(.34+.24*i)), t, font=hand(h*.27), fill="#22304e", anchor="mm")
    return A.put("tag1", w=230, h=150, draw=draw)
WAVES = "12.8 km,8.5,6.4,5.1,4.3,3.7,3.2,2.8,2.6,2.3,2.1,1.97,1.83,1.71,1.60,1.51,1.42,1.35,1.28,1.22,1.16,1.11,1.07,1.02".split(",")
def focus():
    sc = Scene("bay_focus", "valve_bay.gd"); k = K(); carcass(k, "F 3", "FOCUS", [("FIELD IN", "", [0, 2, 4, 6, 8, 10], .45), ("FIELD OUT", "", [0, 2, 4, 6, 8, 10], .68)])
    py0, py1 = Y0+.50, Y1+.03; k.bar("enamel_cream", (0, (py0+py1)/2, F-.012), (W-.052, py1-py0, .022), .004)
    with k.at(0, (py0+py1)/2, F-.001):
        k.screws(W-.09, py1-py0-.035, .005); k.plate(["GAIN AGAINST WAVELENGTH", "turn each up until the noise shows, then back two"], .44, .060, y=.535, size=None)
        for i, w in enumerate(WAVES):
            x, y = -.27+.18*(i % 4), .405-.178*(i//4); g = 132-(i*9.5)+(-7, 4, 9, -3, 0)[i % 5]                      # the curve of the knobs is the focusing filter: long waves need more
            k.knob(.027, max(-130, g), x=x, y=y, scale=knob_scale(list(range(0, 11, 2)), .060, minor=2, style="cream"), sr=.060); k.plate(w, .058, .017, x=x, y=y-.071)
    chassis(k, Y0+.10, 6, 1, .115, .40, "FILTER VALVES", deck=.30)
    for s in (-1, 1): k.bar("enamel_cream", (s*(W/2-.052), Y0+.25, F-.012), (.052, .50, .022), .004)
    sc.bank("Valves", "power", (6, 1, 1), (.112, .3, .1), (0, Y0+.10, F-.15), dead=0.0, random_seed=8)
    g = K(); g.art("glass_clear", (0, 0, 1, 1), W-.15, .50, F-.01, 0, Y0+.25); sc.mesh("Glass", g, shadow=False)
    finish(sc, k, ((0, .62, F+.28),), .36); sc.write()
CORD = ["cloth:#8c2a1e", "cloth:#b89a4a", "cloth:#2f4a3a", "cloth:#39435e", "cloth:#a89a78", "cloth:#1e1a18"]
def patch():
    sc = Scene("bay_patch", "valve_bay.gd"); k = K(); carcass(k, "P 7", "ROUTING", [("LINE", "VOLTS", [0, 20, 40, 60], .5), ("TEST", "", [0, 25, 50, 75, 100], .0)])
    py0, py1 = 1.02, 1.68; zc = F-.012; p = .088
    k.bar("bakelite", (0, (py0+py1)/2, zc), (W-.052, py1-py0, .022), .004)
    nx, ny, dx, dy = 20, 14, .0345, .0385; X = lambda i: (i-(nx-1)/2)*dx; Y = lambda j: (py0+py1)/2-.012+((ny-1)/2-j)*dy
    hole = A.put("jack", w=40, h=40, draw=lambda d, w, h: (d.rectangle((0, 0, w, h), fill=BLACK), d.ellipse((w*.06, h*.06, w*.94, h*.94), fill="#8d8a80"), d.ellipse((w*.24, h*.24, w*.76, h*.76), fill="#020202")))
    for i in range(nx):
        for j in range(ny): k.art("faces", hole, .016, .016, F, X(i), Y(j))
    for j in range(ny):
        if j % 2 == 0: k.art("faces", plate_face("ABCDEFG"[j//2], .016, .016, size=.011), .016, .016, F, -W/2+.045, Y(j))
    for i in range(0, nx, 2): k.art("faces", plate_face(str(i+1), .022, .012, size=.009), .022, .012, F, X(i), py1-.022)
    rng = random.Random(21); used = set()
    for n in range(26):
        while True:
            a = (rng.randrange(nx), rng.randrange(ny-5)); b = (min(nx-1, max(0, a[0]+rng.choice((-9, -6, -4, -3, 2, 3, 5, 7, 10)))), min(ny-1, a[1]+rng.randint(0, 7)))
            if a not in used and b not in used and a != b: break
        used |= {a, b}; A_, B_ = (X(a[0]), Y(a[1])), (X(b[0]), Y(b[1])); m = CORD[n % 6]; o = .055+.0028*(n % 9)
        for q in (A_, B_): k.rod("bakelite" if n % 3 else "faces:#7c2018", (*q, F), (*q, F+.034), .0072, 8); k.rod("steel_bright", (*q, F+.034), (*q, F+.040), .005, 6)
        L = abs(A_[0]-B_[0])+abs(A_[1]-B_[1]); s = .05+.28*L; lo = min(A_[1], B_[1])-s*.55; mx = (A_[0]+B_[0])/2
        k.cable(m, [(*A_, F+.036), (A_[0], A_[1]-.006, F+o*.95), (A_[0]*.75+mx*.25, lo+.35*(A_[1]-lo), F+o+.012), (mx, lo, F+o+.006), (B_[0]*.75+mx*.25, lo+.35*(B_[1]-lo), F+o+.004), (B_[0], B_[1]-.006, F+o*.9), (*B_, F+.036)], .0042, 6, 4)
    up = .285
    for j, y in enumerate((Y0+.10, Y0+.10+up)): chassis(k, y, 8, 2, p, up-.056, ("GATES 1", "GATES 2")[j], deck=.34)
    chassis(k, py1+.075, 8, 1, p, .25, "LINE OUT", deck=.34, controls=False)
    for y0, y1 in ((Y0, py0-.003), (py1+.003, Y1)):
        for s in (-1, 1): k.bar("enamel_cream", (s*(W/2-.046), (y0+y1)/2, F-.012), (.040, y1-y0, .022), .004)
        g = K(); g.art("glass_clear", (0, 0, 1, 1), W-.13, y1-y0, F-.01, 0, (y0+y1)/2); sc.mesh("GlassLow" if y0 == Y0 else "GlassHigh", g, shadow=False)
    sc.bank("Low", "st", (8, 2, 2), (p, up, .115), (0, Y0+.10, F-.115), random_seed=5); sc.bank("High", "st", (8, 1, 2), (p, up, .115), (0, py1+.075, F-.115), random_seed=6)
    finish(sc, k, ((0, .75, F+.28), (0, 1.9, F+.28)), .26); sc.write()
def register():
    sc = Scene("bay_register", "valve_bay.gd"); k = K(); carcass(k, "R 5", "REGISTER", [("PLATE", "VOLTS", [0, 50, 100, 150], .68), ("COUNT", "x 1000", [0, 2, 4, 6, 8, 10], .33)])
    n, t, p, up = 14, 12, .0505, .1335; w = W-.15
    for j in range(t):
        y = Y0+.085+j*up; k.bar("steel_greygreen", (0, y-.014, F-.050), (W-.07, .028, .008), .0015); u = w/2/p
        with k.at(0, y-.014, F-.046): k.plate(f"{2**(j):d}" if j < 12 else "", .05, .015, x=-w/2+.005); k.screw(w/2, 0, .006); [k.screw((i-(n-1)/2)*p, 0, .003, "brass") for i in range(1, n)]
        for z0, z1, y0, y1, v0, v1, m in ((F-.054, F-.22, y, y, .2, .3, "valve_lit"), (F-.13, F-.13, y, y+up-.03, 0, 1, "valve_lit_dark")):
            k._patch(m, [(-w/2-.04, y0, z0), (w/2+.04, y0, z0), (w/2+.04, y1, z1), (-w/2-.04, y1, z1)], [(-u-.3, v0), (u+.3, v0), (u+.3, v1), (-u-.3, v1)], [(0, 1, 2), (0, 2, 3)], False)
    sc.bank("Valves", "small", (n, t, 1), (p, up, .05), (0, Y0+.085, F-.088), random_seed=12, dead=.03)
    sc.node("Door", "Node3D", pos=(-DW/2, 0, F+.003)); d = K(); doorframe(d, DW, Y0, Y1); d.plate("R 5", .08, .026, x=DW/2, y=Y1-.026)
    sc.mesh("Leaf", d, "Body/Door"); sc.mesh("Glass", glass_pane(DW, Y0, Y1), "Body/Door", shadow=False)
    finish(sc, k); sc.write()
def power():
    sc = Scene("bay_power", "valve_bay.gd"); k = K(); carcass(k, "M 1", "MAIN SUPPLY", [("MAINS", "VOLTS", [0, 100, 200, 300, 400], .58), ("MAINS", "AMPS", [0, 50, 100, 150, 200], .41)])
    c = "enamel_cream"; yb0, yb1 = Y0, 1.16                                 # slate switchboard above, rectifier window below
    k.bar("slate_board", (0, (yb1+Y1+.03)/2, F-.012), (W-.052, Y1+.03-yb1, .030), .004)
    with k.at(0, yb1, F+.003):
        k.screws(W-.10, 0, .001)
        for i, (lab, t, v, red) in enumerate((("PLATE SUPPLY", ["0", "100", "200", "300", "400"], .74, (.85, 1)), ("RECTIFIER", ["0", "20", "40", "60", "80"], .55, (.8, 1)))): k.meter(.118, lab, ("VOLTS", "AMPS")[i], t, v, red, x=-.19+.38*i, y=.68)
        for i in range(3):
            x = -.235+.235*i; up = i != 1                                    # knife switches, two closed and one open
            for y in (.15, .345): k.bar("bakelite", (x, y, .006), (.11, .044, .012), .003); [k.bar("copper", (x+a*.03, y, .022), (.010, .026, .026), .002) for a in (-1, 1)]
            with k.at(x, .15, .030, rx=0 if up else 62):
                for a in (-1, 1): k.bar("copper", (a*.03, .105, 0), (.004, .225, .016), .001)
                k.bar("bakelite", (0, .226, .0), (.080, .020, .018), .004); k.rod("bakelite", (0, .226, .005), (0, .226, .075), .011, 10)
            k.plate(("HEATERS", "STAND-BY", "PLATES")[i], .10, .024, x=x, y=.445)
        k.plate("HEATERS FIRST. COUNT SIXTY. THEN PLATES.", .50, .034, "red", y=.052)
    for s in (-1, 1): k.bar(c, (s*(W/2-.062), (yb0+yb1)/2, F-.012), (.072, yb1-yb0-.004, .022), .004)
    for y in (yb0+.03, yb1-.03): k.bar(c, (0, y, F-.012), (W-.19, .056, .022), .004)
    k.box("faces:#0a0a0d", (-W/2+.03, yb0, -.20), (W/2-.03, yb1, -.19)); k.box("steel_rib", (-W/2+.03, yb0, -.2), (W/2-.03, yb0+.07, F-.03))
    with k.at(0, yb0+.20, .05):                                             # mercury-arc rectifier: bulb, six arms, pool
        G = "arc_bulb"; b = K()
        b.lathe(G, [(.045, -.05), (.06, -.02), (.105, .05), (.13, .14), (.135, .24), (.12, .34), (.08, .42), (.035, .46), (.001, .475)], 24, cap_top=False)
        for i in range(6):
            a = 2*PI*i/6+PI/6; ca, sa = C(a), S(a); pts = [(.10*ca, .10, .10*sa), (.16*ca, .11, .16*sa), (.205*ca, .15, .205*sa), (.215*ca, .21, .215*sa), (.215*ca, .30, .215*sa)]
            b.cable(G, pts, .026, 10, 3); k.rod("iron_dull", (.215*ca, .26, .215*sa), (.215*ca, .33, .215*sa), .018, 10); k.cable("cloth:#8a7c5a", [(.215*ca, .33, .215*sa), (.215*ca, .42, .215*sa), (.16*ca, .52, .16*sa), (.12*ca, .58, .10*sa-.06)], .005); k.rod("faces:#d8d0b8", (.215*ca, .285, .215*sa), (.215*ca, .305, .215*sa), .029, 12)
        k.lathe("mercury", [(.001, -.052), (.045, -.05), (.055, -.03)], 20, cap_top=False); k.disc("mercury", (0, -.032, 0), .055, (0, 1, 0), 20)
        k.lathe("arc", [(.012, -.03), (.016, -.02), (.009, .02), (.006, .10), (.001, .18)], 8, (.018, 0, .012), cap_top=False)
        k.cyl("bakelite", (0, -.13, 0), .05, .075, 16, .004)
    sc.mesh("Bulb", b, pos=(0, yb0+.20, .05), shadow=False); finish(sc, k, (), 0)
    sc.glow(1, (0, yb0+.34, .20), .55, 2.6, "Color(0.5, 0.52, 1, 1)")
    g = K(); g.art("glass_clear", (0, 0, 1, 1), W-.19, yb1-yb0-.11, F-.01, 0, (yb0+yb1)/2); sc.mesh("Glass", g, shadow=False); sc.write()
def rank(name, seq, R=8.5, lit=(1, 4, 7, 10)):
    """Bays on an arc of radius R (to their fronts), concave toward -Z; origin on the floor at the middle bay's base centre."""
    st = math.degrees(2*math.atan(W/2/R)); sc = Scene(name); sc.nodes.pop(); n = len(seq); seen = {}
    for i, b in enumerate(seq):
        a = (i-(n-1)/2)*st; r = math.radians(a); q = R+F; seen[b] = seen.get(b, 0)+1                                  # centre of the arc at z = -q
        sc.node(f"Bay{i+1}", None, ".", (q*S(r), 0, -q+q*C(r)), (0, a, 0), inst=RES+f"bay_{b}.tscn", lit=i in lit or b == "power", random_seed=i+2)
    sc.write()
def build():
    for v in ("st", "small", "power"): valve(v)
    arithmetic("bay_arithmetic", False); arithmetic("bay_arithmetic_open", True); focus(); patch(); register(); power()
    rank("rank_of_nine", ["register", "arithmetic", "focus", "arithmetic", "arithmetic_open", "patch", "register", "arithmetic", "power"])
if __name__ == "__main__": build(); A.save()
