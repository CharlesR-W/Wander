"""The Helm."""
from parts import *
from kit import save, PAL
from gym import cloth
ROOM = "Helm"; G = np.random.default_rng(7); LAMPS = "res://places/armillary/parts/lamps"
def cushion(m, c, s, r, rad=.035, mat="leather"):
    P, U, F = cloth().rounded_box_mesh((0, 0, 0), s, rad, 4)
    P, F = np.asarray(P), np.asarray(F); fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); bad = (fn * P[F].mean(1)).sum(1) < 0; F[bad] = F[bad][:, [0, 2, 1]]
    with m.at(c, r): m.add(mat, P, F, None, P / (np.array(s) / 2) ** 2 * (np.abs(P) > np.array(s) / 2 - rad) + P * 1e-3)
def pilot_chair():
    m = Mesh()
    m.lathe("steel_greygreen", [(.34, 0), (.34, .018), (.325, .03), (.14, .05), (.085, .09), (.075, .16), (.075, .24)], 40, sharp=35); [m.cyl("steel_bright", (.28 * math.cos(a), .02, .28 * math.sin(a)), (.28 * math.cos(a), .04, .28 * math.sin(a)), .014, 6) for a in np.linspace(0, 6.283, 8, endpoint=False)]
    m.cyl("steel_bright", (0, .24, 0), (0, .34, 0), .052, 24); m.lathe("iron", [(.11, .33), (.12, .335), (.12, .365), (.11, .37)], 28); m.cyl("brass", (.06, .22, 0), (.17, .24, .0), .009, 8); m.ball("bakelite", (.185, .243, 0), .02, 12)
    m.box("oak_uv", (0, .39, .0), (.58, .05, .54), .008); cushion(m, (0, .452, .02), (.52, .10, .52), (0, 0, 0), .04)
    for x in (-.13, .13): m.cyl("leather", (x, .505, -.20), (x, .505, .24), .004, 6)
    for s in (-1, 1): m.box("oak_uv", (s * .27, .78, -.30), (.05, .86, .045), .007, (-13, 0, 0)); m.box("oak_uv", (s * .315, .565, .18), (.045, .33, .05), .006); m.box("oak_uv", (s * .315, .735, -.03), (.10, .03, .56), .009); cushion(m, (s * .315, .763, .0), (.085, .04, .40), (0, 0, 0), .018)
    with m.at((0, .86, -.285), (-13, 0, 0)):
        cushion(m, (0, -.07, .035), (.49, .58, .09), (0, 0, 0), .04); [m.cyl("leather", (x, -.32, .081), (x, .18, .081), .004, 6) for x in (-.13, 0, .13)]; m.box("oak_uv", (0, .0, -.02), (.52, .62, .02), .005); cushion(m, (0, .315, .035), (.36, .15, .09), (0, 0, 0), .04); m.box("oak_uv", (0, .30, -.02), (.58, .07, .03), .008)
    m.tube("steel_bright", [(-.2, .10, .08), (-.22, .13, .36), (-.20, .135, .44), (0, .135, .45), (.20, .135, .44), (.22, .13, .36), (.2, .10, .08)], .012, 10); m.cyl("rubber", (-.16, .135, .45), (.16, .135, .45), .018, 12)
    with m.at((.42, .47, .12)): m.torus("leather", .052, .006, (0, .13, 0), n=24, m=6); m.torus("leather", .052, .006, (0, .03, 0), n=24, m=6); m.box("leather", (-.058, .09, 0), (.006, .20, .05), .002); m.box("leather", (0, -.005, 0), (.11, .006, .05), .002); flask(m, (0, 0, 0), .28, .046)
    # the blanket: folded once, thrown over the right arm (x < 0 is the sitter's right: they face +Z), inner end resting on the seat
    X0 = -.315; path = np.array([(.17, -.255), (.10, -.262), (.068, -.24), (.066, -.16), (.066, -.06), (.064, .008), (.040, .034), (0, .040), (-.040, .034), (-.060, .006), (-.066, -.08), (-.072, -.20), (-.078, -.32), (-.082, -.43)])
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(path, axis=0).T))]; s_ = np.linspace(0, L[-1], 70); nz = 40
    for lay, (dz, off, cut) in enumerate(((0, .0, 0), (.022, .009, .035))):
        z = np.linspace(-.19 + dz, .17 + dz * .3, nz); q = np.linspace(0, L[-1] - cut, 70); px, py = np.interp(q, L, path[:, 0]), np.interp(q, L, path[:, 1]); px, py = [np.convolve(np.pad(v, 3, "edge"), np.ones(7) / 7, "valid") for v in (px, py)]
        t = np.c_[np.gradient(px), np.gradient(py)]; t /= np.linalg.norm(t, axis=1, keepdims=True); n = np.c_[t[:, 1], -t[:, 0]]; fall = np.clip((q - L[7]) / (L[-1] - L[7]), 0, 1)[:, None]
        Z, _ = np.meshgrid(z, q); w = fall * (.016 * np.sin(Z * 34 + 1.2 + .8 * fall) + .007 * np.sin(Z * 71 + q[:, None] * 6)) + .003 * np.sin(Z * 20 + q[:, None] * 17); w = np.maximum(w, -.006)
        for sd in (1, -1):
            o = w + off + .004 + sd * .0035; P = np.dstack([X0 + px[:, None] + n[:, :1] * o, .754 + py[:, None] + n[:, 1:] * o, Z + fall * .02 * np.sin(q[:, None] * 5)])
            e = L[-1] - cut - q; stripe = ((e > .05) & (e < .09)) | ((e > .105) & (e < .12)); idx = np.flatnonzero(np.diff(stripe.astype(int))) + 1
            for r0, r1 in zip(np.r_[0, idx], np.r_[idx, 69]): m.grid("wool_navy" if stripe[r0] else "wool_oat", P[r0:r1 + 1], flip=sd < 0)
            if sd > 0: top = P
            else:
                for A, B in ((top[:, 0], P[:, 0]), (P[:, -1], top[:, -1]), (P[0], top[0]), (top[-1], P[-1])): m.grid("wool_oat", [A, B]); m.grid("wool_oat", [A, B], flip=True)
    save("pilot_chair", m, [((0, .30, 0), (.66, .60, .6)), ((0, .9, -.3), (.58, .7, .16)), ((0, .7, 0), (.74, .15, .56))], ROOM, "The one chair: oak and leather on a turning pedestal, foot rail, an oat blanket with navy bands left over the right arm and a flask in a leather holster on the left. The sitter faces +Z.")
def lever(m, x, knob, deg, plate):
    """lever in a brass quadrant; deg = lean away from the pilot"""
    with m.at((x, .78, -.02)):
        a = np.radians(np.linspace(-62, 62, 22))
        for s in (-1, 1):
            o = np.c_[.0 * a + s * .024, .17 * np.cos(a) - .055, .17 * np.sin(a)]; i = np.c_[.0 * a + s * .024, .115 * np.cos(a) - .055, .115 * np.sin(a)]; w = np.array([s * .005, 0, 0])
            for A, B in ((o, i), (i + w, o + w), (o + w, o), (i, i + w)): m.grid("brass", [A, B], flip=s > 0, smooth=False); m.grid("brass", [A, B], flip=s < 0, smooth=False)
            for q in range(-5, 6): b = math.radians(q * 11); m.cyl("iron", (s * .030, .145 * math.cos(b) - .055, .145 * math.sin(b)), (s * .0305, .145 * math.cos(b) - .055, .145 * math.sin(b)), .0035, 6)
        m.box("brass", (0, .004, 0), (.10, .008, .36), .002)
        with m.at((0, -.04, 0), (-deg, 0, 0)): m.cyl("steel_bright", (0, 0, 0), (0, .33, 0), .011, 12, .009); m.lathe(knob, [(.010, .32), (.019, .335), (.024, .365), (.023, .40), (.014, .42), (0, .424)], 20, sharp=70); m.box("steel_bright", (0, .20, .018), (.008, .16, .006), .002); m.box("steel_bright", (0, .285, .026), (.014, .05, .006), .002)
    pic(m, plate, (x, .7905, .135), .115, r=(-90, 0, 0))
def helm_controls():
    m = Mesh(); W, D = 1.62, .42
    for x, w in ((-.43, .66), (.43, .66)):
        m.box("oak_uv", (x, .40, 0), (w, .68, D - .06), .008); m.box("oak_uv", (x, .035, .0), (w + .03, .07, D - .03), .006)
        for s in (-1, 1): m.box("oak_uv", (x + s * (w / 2 - .05), .41, D / 2 - .025), (.10, .66, .018), .004)
        for y in (.10, .70): m.box("oak_uv", (x, y, D / 2 - .025), (w - .20, .07, .018), .004)
    m.box("oak_uv", (0, .40, -.12), (.24, .68, .03), .004); m.box("oak_uv", (0, .76, 0), (W, .045, D), .010); m.box("felt_green", (.43, .7835, 0), (.66, .003, D - .06), .001)
    with m.at((-.43, .54, D / 2 + .085)):                                      # the wheel that turns the outer loop
        with m.at((0, 0, 0), (90, 0, 0)):
            m.cyl("brass", (0, -.12, 0), (0, .03, 0), .028, 20); m.lathe("brass", [(.075, -.02), (.085, -.012), (.085, .012), (.05, .03), (.03, .05), (0, .055)], 28); m.torus("oak_uv", .355, .021, n=64, m=12); m.torus("brass", .333, .006, n=64, m=6)
            for k in range(8): a = k * math.pi / 4 + .2; m.cyl("brass", (.07 * math.cos(a), 0, .07 * math.sin(a)), (.338 * math.cos(a), 0, .338 * math.sin(a)), .012, 10, .008)
            a = .2 + math.pi * 1.25 + .4; m.cyl("brass", (.355 * math.cos(a), .0, .355 * math.sin(a)), (.355 * math.cos(a), .035, .355 * math.sin(a)), .008, 10); m.lathe("bakelite", [(.014, .03), (.020, .05), (.022, .09), (.016, .115), (0, .12)], 18, c=(.355 * math.cos(a), 0, .355 * math.sin(a)), sharp=60)
        m.cyl("brass", (0, 0, -.09), (0, 0, -.07), .07, 24)
    pic(m, "pl_halo", (-.43, .7835, .175), .14, r=(-90, 0, 0))
    with m.at((-.43, .84, -.04), (-50, 0, 0)):                                 # Halo bearing repeater
        m.cyl("brass", (0, 0, -.09), (0, 0, .012), .135, 44, ch=.006); disc(m, "d_halo", (0, 0, .0125), .12, seg=48); needle(m, .1, 48, .016); m.torus("brass", .125, .008, (0, 0, .015), (90, 0, 0), n=44, m=8)
    for x, k, d, p in ((.20, "bakelite", 14, "pl_drive"), (.43, "oak_uv", -6, "pl_trim"), (.66, "red_lead", 0, "pl_hold")): lever(m, x, k, d, p)
    with m.at((-.02, .785, .06), (-90, 8, 0)): pass
    with m.at((-.03, .782, -.10), (0, 10, 0)): pic(m, "auto", (0, .050, 0), .17, r=(-14, 0, 0)); m.box("brass", (0, .006, .0), (.12, .012, .03), .003)
    save("helm_controls", m, [((0, .39, 0), (W, .79, D)), ((-.43, .54, .3), (.76, .76, .1))], ROOM, "Everything there is to fly with: a big wheel that turns the outer loop, its bearing on a lit dial, and three levers (DRIVE, TRIM, HOLD). All of it under the sightline of someone seated. The card says 'She steers herself. Do not help.' Operator stands or sits at +Z.",
         [("DialGlow", "OmniLight3D", (-.43, .98, .12), (0, 0, 0), {"light_color": "Color(1, 0.84, 0.62, 1)", "light_energy": "0.12", "omni_range": "0.7"})])
def needle(m, L, deg, z, mat="iron"):
    with m.at((0, 0, z), (0, 0, -deg)): m.add(mat, [(-.004, -.2 * L, 0), (.004, -.2 * L, 0), (.0035, .3 * L, 0), (0, L, 0), (-.0035, .3 * L, 0)], [(0, 1, 2), (0, 2, 3), (0, 3, 4)], None, np.tile([0, 0, 1.], (5, 1))); m.cyl("brass", (0, 0, -.001), (0, 0, .004), .1 * L, 14)
def gauge(m, n, c, R, a, r=(0, 0, 0)):
    with m.at(c, r): m.cyl("brass", (0, 0, -.02), (0, 0, .016), R * 1.14, 40, ch=.004); disc(m, n, (0, 0, .0165), R); needle(m, R * .84, a, .020); m.torus("brass", R * 1.05, R * .07, (0, 0, .018), (90, 0, 0), n=40, m=8)
def binnacle():
    m = Mesh(); m.lathe("oak_uv", [(.25, 0), (.25, .05), (.235, .065), (.19, .08), (.18, .11), (.165, .55), (.17, .80), (.20, .84), (.215, .86), (.215, .90)], 8, sharp=8)
    m.lathe("brass", [(.19, .90), (.20, .905), (.20, 1.04), (.212, 1.05), (.212, 1.062), (.185, 1.066)], 44, sharp=35, caps=False); disc(m, "card", (0, 1.035, 0), .183, (-90, 72, 0), 64)
    m.cyl("brass", (0, 1.03, 0), (0, 1.047, 0), .008, 12, .003); m.box("iron", (0, 1.040, -.172), (.004, .004, .03), .0005)
    a = np.linspace(0, math.pi / 2, 9); m.lathe("glass", [(.187 * math.cos(t), 1.064 + .05 * math.sin(t)) for t in a], 40, sharp=80, caps=False)
    for s in (-1, 1): m.box("brass", (s * .235, .98, 0), (.09, .02, .05), .004); m.cyl("brass", (s * .27, .965, 0), (s * .27, 1.0, 0), .03, 16); m.ball("red_lead" if s < 0 else "enamel_green", (s * .27, 1.065, 0), .068, 24)
    with m.at((0, 1.06, 0)):                                                 # the hood: back half only, a lamp inside its crown
        th = np.linspace(math.radians(95), math.radians(265), 40)
        for rad, fl in ((.208, False), (.203, True)):
            P = [np.c_[rad * f * np.sin(th), np.full(40, y), rad * f * np.cos(th)] for f, y in ((1, 0), (1, .12), (.93, .19), (.74, .245), (.40, .275), (.0, .283))]; m.grid("brass", P, flip=fl)
        m.cyl("brass", (0, .27, -.03), (0, .31, -.03), .05, 20, .035); m.cyl("glow", (0, .225, -.06), (0, .255, -.06), .016, 10)
    m.cyl("brass", (0, .55, .170), (0, .55, .188), .030, 24); m.box("oak_uv", (0, .55, .176), (.13, .30, .012), .004); m.cyl("brass", (.045, .55, .18), (.045, .55, .196), .010, 12); pic(m, "pl_helm", (0, .655, .1826), .09)
    save("binnacle", m, [((0, .65, 0), (.46, 1.3, .44))], ROOM, "Octagonal oak binnacle, brass half-hood, compass card lit from inside under a glass dome, red and green iron spheres at the sides. Steering 072. Read it from +Z.",
         [("Lamp", "OmniLight3D", (0, 1.27, -.03), (0, 0, 0), {"light_color": "Color(1, 0.82, 0.58, 1)", "light_energy": "0.35", "omni_range": "0.8"})])
def clino(m, c, px, r=(0, 0, 0), a=46, lo=290, hi=800):
    pg, u0, v0, u1, v1, _ = UV["clino"]; t = np.radians(np.linspace(-a, a, 30)); R = np.linspace(hi, lo, 6)[:, None]; x, y = R * np.sin(t), R * np.cos(t)
    with m.at(c, r): m.grid(pg, np.dstack([x * px, -y * px, 0 * x]), uv=np.dstack([u0 + (u1 - u0) * (700 + x) / 1400, 1 - (v0 + (v1 - v0) * (y - 150) / 700)]))
def instrument_board():
    m = Mesh(); W, H, y = 1.56, .70, 1.02; m.box("oak_uv", (0, y, 0), (W, H, .03), .008)
    for s in (-1, 1): m.box("oak_uv", (s * .66, (y + .2) / 2, -.04), (.07, y + .2, .05), .006); m.box("oak_uv", (s * .66, .03, 0), (.09, .06, .38), .008); m.box("oak_uv", (0, y + s * (H / 2 - .015), .012), (W + .02, .05, .04), .008); m.box("oak_uv", (s * (W / 2 - .015), y, .012), (.05, H, .04), .008)
    m.tube("brass", [(-.5, y - .36, -.03), (-.5, .3, -.05), (-.46, .1, -.06), (-.3, .05, -.1)], .008, 8); m.tube("brass", [(-.44, y - .36, -.03), (-.44, .35, -.05), (-.40, .14, -.06), (-.24, .09, -.1)], .008, 8)
    for n, x, dy, a in (("d_air", -.54, .15, -140 + 280 * 155 / 200), ("d_wind", -.54, -.155, -140 + 280 * .58), ("d_height", .54, .15, -150 + 300 * 2.41 / 6), ("d_amp", .54, -.155, -60 + 120 * .71)): gauge(m, n, (x, y + dy, .03), .112, a)
    px = .36 / 800; py = y + .25
    with m.at((0, py, .018)):                                                 # the clinometer is bolted to the drum, 23 degrees down; its bob hangs true
        with m.at((0, 0, 0), (0, 0, -23)):
            t = np.radians(np.linspace(-50, 50, 26)); hi, lo = 860 * px, 250 * px; o = np.c_[hi * np.sin(t), -hi * np.cos(t), 0 * t]; i = np.c_[lo * np.sin(t), -lo * np.cos(t), 0 * t]; z = np.array([0, 0, .016]); m.grid("brass", [o + z, i + z], flip=False); m.grid("brass", [o, o + z], flip=False); m.grid("brass", [i + z, i], flip=False)
            for A, B in ((o[0], i[0]), (i[-1], o[-1])): m.grid("brass", [[A, B], [A + z, B + z]]); m.grid("brass", [[A, B], [A + z, B + z]], flip=True)
        clino(m, (0, 0, .0172), px, (0, 0, -23)); m.cyl("steel_bright", (0, 0, .024), (0, -.325, .024), .0022, 6); m.lathe("brass", [(.002, -.345), (.014, -.315), (.014, -.285), (.003, -.27)], 16, c=(0, 0, .026)); m.cyl("brass", (0, 0, 0), (0, 0, .034), .022, 20, ch=.003)
    with m.at((-.275, y + .20, .03)): gauge(m, "horizon", (0, 0, 0), .075, 90) if False else None
    for x, n in ((-.27, "d_halo"),): gauge(m, n, (x, y + .225, .026), .062, 48)
    with m.at((.27, y + .225, .026)): m.cyl("brass", (0, 0, -.02), (0, 0, .016), .071, 36, ch=.004); disc(m, "horizon", (0, 0, .0165), .062, k=.42); m.torus("brass", .0655, .0045, (0, 0, .018), (90, 0, 0), n=36, m=8); [m.box("red_lead", (s * .030, 0, .0185), (.026, .003, .001), .0003) for s in (-1, 1)]; m.ball("red_lead", (0, 0, .018), .003, 6)
    for s in (-1, 1): m.cyl("brass", (s * .2, y + H / 2 + .0, .02), (s * .2, y + H / 2 + .05, .05), .007, 8); m.cyl("enamel_green", (s * .2 - .09, y + H / 2 + .055, .07), (s * .2 + .09, y + H / 2 + .055, .07), .022, 16)
    save("instrument_board", m, [((0, .62, -.01), (W, 1.38, .12))], ROOM, "Six lit dials round a clinometer as long as a forearm. Its scale is bolted to the drum and so lies over at 23 degrees; its plumb bob hangs true and points to 23, NOSE DOWN. Set it on a level terrace, facing the chair.",
         [("Glow", "OmniLight3D", (0, 1.05, .45), (0, 0, 0), {"light_color": "Color(1, 0.84, 0.62, 1)", "light_specular": "0.0", "light_energy": "0.2", "omni_range": "1.3"})])
def chart_desk():
    m = Mesh(); W, D, y = 1.55, .88, .78
    for x in (-1, 1):
        for z in (-1, 1): m.box("oak_uv", (x * .70, .30, z * .36), (.07, .60, .07), .006)
        m.box("oak_uv", (x * .70, .10, 0), (.045, .05, .66), .004)
    m.box("oak_uv", (0, .10, 0), (1.36, .05, .045), .004); m.box("oak_uv", (0, .665, 0), (W - .06, .16, D - .06), .006); m.box("oak_uv", (0, y - .018, 0), (W, .036, D), .008)
    for k in range(3):
        for j in range(2): m.box("oak_pale_uv", ((k - 1) * .485, .628 + j * .072, D / 2 - .028), (.465, .062, .014), .003); [m.cyl("brass", ((k - 1) * .485 + s * .12, .628 + j * .072, D / 2 - .022), ((k - 1) * .485 + s * .12, .628 + j * .072, D / 2 - .004), .008, 10) for s in (-1, 1)]
    m.box("oak_uv", (0, y + .012, -D / 2 + .008), (W, .03, .014), .004); [m.box("oak_uv", (s * (W / 2 - .008), y + .012, 0), (.014, .03, D), .004) for s in (-1, 1)]
    pg, u0, v0, u1, v1, _ = UV["chart"]; u = np.linspace(0, 1, 30); cw, ch = .93, .62; lift = .004 + .05 * np.clip((u - .86) / .14, 0, 1) ** 2 + .002 * np.sin(u * 9)   # the chart, its right edge still curling
    with m.at((.24, y, -.02), (0, -3, 0)):
        x = (u - .5) * cw; P = [np.c_[x, lift, np.full(30, z)] for z in (ch / 2, -ch / 2)]; uv = np.array([np.c_[u0 + (u1 - u0) * u, np.full(30, 1 - q)] for q in (v1, v0)]); m.grid(pg, P, uv=uv)
        m.box("brass", (-.43, .019, -.25), (.05, .030, .05), .005); m.cyl("brass", (.33, .009, -.24), (.33, .034, -.24), .025, 20, ch=.003)
        with m.at((-.06, .008, .02), (0, 15, 0)):                              # parallel rule, opened along the course
            for s in (-1, 1): m.box("oak_uv", (.012 * s, .004, s * .035), (.42, .007, .042), .002); m.box("brass", (.012 * s - .17, .0078, s * .035), (.03, .001, .03), .0003)
            for q in (-.12, .12): m.box("brass", (q, .0095, 0), (.016, .002, .088), .0006, (0, 20, 0)); [m.cyl("brass", (q + s * .012, .008, s * .036), (q + s * .012, .013, s * .036), .006, 10) for s in (-1, 1)]
        for s in (-1, 1): m.cyl("steel_bright", (.20, .016, .12), (.20 + s * .018 + .05, .007, .245), .0042, 8, .0012)
        m.cyl("brass", (.20, .009, .118), (.20, .022, .118), .011, 12); m.cyl("red_lead", (.02, .010, .20), (.17, .010, .24), .0036, 6); m.cyl("deal_uv", (.02, .010, .20), (.009, .010, .197), .0034, 6, .0005)
    book_open(m, "logL", "logR", (-.43, y, .17), .285, .20, (0, 9, 0), "wool_navy", .026); m.cyl("bakelite", (-.34, y + .038, .2), (-.22, y + .038, .15), .0055, 10); m.cyl("brass", (-.34, y + .038, .2), (-.352, y + .036, .205), .004, 8, .0008)
    mug(m, (-.66, y, -.12), 200); m.torus("beans", .036, .0006, (-.63, y + .0008, .02), n=24, m=4)
    for k in range(4): m.cyl("paper_art" if False else "paper", (.30 + k * .0, .2 + 0, 0), (.30, .2, 0), .03) if False else None
    save("chart_desk", m, [((0, .39, 0), (W, .78, D))], ROOM, "Chart desk: the flight log open at yesterday (21.45, 'Still watching.') and today ('Rain, but a better sort.'), a parallel rule lying along the course, dividers, a brass-weighted chart whose free edge still curls. Log readable on [E].",
         [("Lamp", f"{LAMPS}/desk_brass.tscn", (-.44, y, -.28), (0, 25, 0), {})], [((-.43, y + .06, .17), (.60, .12, .24), "FLIGHT LOG, day 116.\\n\\n02.14   Strike on the Middle. Lamps dipped.\\n04.00   Ghost range abeam to port, 6 km.\\n08.00   Coffee. Nothing to do; did it thoroughly.\\n17.20   Second summit, higher than yesterday's.\\n20.00   Supper here. Sat and watched.\\n21.45   Still watching.\\n\\nDay 117.\\n\\n00.00   Rain.\\n04.00   Rain.\\n07.30   Rain, but a better sort.")])
def voice_pipe():
    m = Mesh(); m.cyl("steel_greygreen", (0, 0, -.02), (0, .012, -.02), .065, 24, ch=.003); m.tube("brass", [(0, 0, -.02), (0, .5, -.02), (0, 1.0, -.02), (0, 1.17, -.02), (0, 1.25, -.005), (0, 1.30, .045), (0, 1.325, .10)], .021, 18)
    d = np.array([0, .36, .93]); d /= np.linalg.norm(d); rx = -math.degrees(math.asin(d[1])) + 90
    with m.at((0, 1.322, .095), (rx, 0, 0)):
        prof = [(.022, 0), (.024, .03), (.033, .055), (.055, .075), (.062, .080)]; m.lathe("brass", prof, 32, sharp=60, caps=False); m.lathe("bakelite", [(.060, .0795), (.050, .070), (.030, .050), (.019, .02), (0, .0)], 32, sharp=60, caps=False); m.torus("brass", .0615, .003, (0, .080, 0), n=32, m=6)
    for y in (.45, 1.05): m.box("brass", (0, y, -.03), (.10, .035, .03), .004); [m.cyl("iron", (s * .04, y, -.014), (s * .04, y, -.010), .006, 6) for s in (-1, 1)]
    with m.at((.075, 1.19, .035), (18, 20, 12)): m.lathe("brass", [(.05, 0), (.056, .004), (.056, .014), (.03, .02), (.014, .035), (.014, .05), (0, .052)], 28)     # the whistle, out and hanging on its chain
    for t in np.linspace(0, 1, 18): m.ball("brass", (.02 + .055 * t, 1.24 - .0 * t - .03 * math.sin(math.pi * t) * 0 + .0 - .0 * t + (.0 if t < 1 else 0) - .004 * t, .01 + .03 * t), .0032, 5)
    tag_c = (-.0, 1.235, .035)
    with m.at(tag_c, (0, 0, -5)): pic(m, "kettle", (0, -.045, .006), .085); m.tube("cotton", [(0, -.024, .006), (-.018, .012, -.0), (0, .03, -.02), (.018, .012, -.0), (0, -.024, .006)], .001, 4)
    save("voice_pipe", m, [((0, .68, .0), (.14, 1.36, .16))], ROOM, "Brass voice pipe to the centre. Its whistle has been pulled and left hanging; the tag says why: 'leave open: kettle'.")
def watch_table():
    m = Mesh(); y = .56; m.cyl("oak_uv", (0, y - .024, 0), (0, y, 0), .25, 44, ch=.005); m.torus("oak_uv", .244, .008, (0, y + .004, 0), n=48, m=8); m.lathe("oak_uv", [(.045, .05), (.03, .12), (.028, .30), (.04, .42), (.06, y - .024)], 20, sharp=70)
    for a in (0, 120, 240):
        with m.at((0, 0, 0), (0, a, 0)): m.tube("oak_uv", [(0, .12, .02), (0, .09, .10), (0, .035, .19), (0, .018, .24)], [.026, .022, .018, .02], 10)
    flask(m, (-.13, y, -.08), .31, .046, "enamel_green", cup=False); m.lathe("steel_bright", [(.030, 0), (.038, .06), (.035, .06), (.0325, .03)], 20, c=(-.02, y, .05), caps=False); m.lathe("beans", [(.0335, .032), (0, .0321)], 20, c=(-.02, y, .05), caps=False)
    with m.at((-.15, y, .09), (0, 30, 0)): m.box("paper", (0, .002, 0), (.10, .001, .10), .0003); [m.box(("oak_pale_uv", "chocolate")[k % 2], (-.02 + k * .022, .008, .01 * (k % 2)), (.02, .011, .03), .003) for k in range(3)]
    save("watch_table", m, [((0, .28, 0), (.46, .56, .46))], ROOM, "What a long watch needs, within reach of the chair: flask and its cup, binoculars, a novel face down, three squares of something.",
         [("Binoculars", "res://assets/library/models/binoculars/binoculars.gltf", (.12, y + .01, -.03), (0, 30, 0), {}), ("Novel", "res://assets/shared/props/book_face_down.tscn", (.05, y, .13), (0, -62, 0), {"scale": "Vector3(0.62, 0.62, 0.62)"})])
def barograph():
    m = Mesh(); m.box("oak_uv", (0, .018, 0), (.38, .036, .24), .008); m.box("oak_uv", (0, .045, 0), (.34, .02, .20), .005); [m.ball("brass", (x * .15, .004, z * .09), .014, 10) for x in (-1, 1) for z in (-1, 1)]
    for x in (-1, 1):
        for z in (-1, 1): m.box("oak_uv", (x * .157, .145, z * .087), (.014, .18, .014), .003)
    m.box("oak_uv", (0, .242, 0), (.35, .018, .21), .005); m.box("oak_uv", (0, .256, 0), (.26, .012, .13), .004); m.tube("brass", [(-.05, .262, 0), (-.045, .285, 0), (.045, .285, 0), (.05, .262, 0)], .005, 8)
    m.cyl("brass", (.08, .055, 0), (.08, .062, 0), .062, 28); wrap(m, "baro", .055, .066, .168, 300, (.08, 0, 0), face=20, edge=True, seg=40); m.cyl("brass", (.08, .168, 0), (.08, .174, 0), .056, 28); m.cyl("brass", (.08, .17, 0), (.08, .195, 0), .008, 10)
    m.lathe("brass", [(.034 if k % 2 else .026, .062 + k * .0075) for k in range(11)], 24, c=(-.085, 0, .0), sharp=10); m.cyl("steel_bright", (-.085, .137, 0), (-.085, .165, 0), .004, 8); m.tube("steel_bright", [(-.085, .16, 0), (-.06, .158, .045), (.0, .14, .062), (.07, .125, .0585)], .0016, 5); m.cyl("steel_bright", (-.11, .16, -.02), (-.06, .16, .02), .003, 6)
    for s in (-1, 1): m.quad("glass", (0, .145, s * .087), .30, .18, r=(0, 0 if s > 0 else 180, 0)); m.quad("glass", (s * .157, .145, 0), .16, .18, r=(0, s * 90, 0))
    save("barograph", m, [((0, .14, 0), (.38, .28, .24))], ROOM, "Barograph under glass, pen on the week's sheet: a hard drop at the end of Wednesday, and up since. Table piece, origin at its base.")
ALL = [pilot_chair, helm_controls, binnacle, instrument_board, chart_desk, voice_pipe, watch_table, barograph]
