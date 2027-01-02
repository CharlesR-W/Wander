from build import *
SCI, OWN = PRINT["sci"], PRINT["own"]
def row(p, L, x, y=0, z=0, seed=1, gap=.0008, jit=.008):
    """books standing side by side from x; returns the end x"""
    r = random.Random(seed)
    for e in L: p.book(e, (x, y, z + r.uniform(-jit, 0))); x += e[5] + gap + r.uniform(0, .0012)
    return x
def lean(p, e, x, y=0, z=0, a=12): p.book(e, (x + e[5] * 0, y + e[5] * math.sin(math.radians(a)) * 0, z), rz=a); return x
def flat(p, L, x, y, z=0, seed=2):
    """pile lying on the sides, spines out"""
    r = random.Random(seed)
    for e in L:
        with p.at((x, y, z), ry=r.uniform(-7, 7)): p.book(e, (-e[4] / 2, e[5], 0), rz=-90)
        y += e[5] + .001
    return y
@prop
def books_science():
    p = Prop("books_science"); x = row(p, SCI[:6], -.62, seed=1, jit=.003); x = row(p, SCI[6:12], x + .002, seed=2, jit=.004); e = SCI[14]; x = row(p, SCI[12:17], x + .002, seed=3); x = row(p, [SCI[19], SCI[22]], x, seed=4); e = SCI[18]; a = 13; p.book(e, (x + .004 + e[4] * math.sin(math.radians(a)), 0, -.006), rz=a); x += .004 + e[4] * math.sin(math.radians(a)) + e[5] + .05
    p.save("books/")
@prop
def books_science_2():
    p = Prop("books_science_2"); x = row(p, SCI[17:24], -.34, seed=6); y = flat(p, [SCI[21], SCI[15], SCI[16]], x + .17, 0); 
    with p.at((x + .15, y, -.10), ry=14): p.journal(1, (0, 0, 0), 90)
    p.save("books/")
@prop
def books_personal():
    p = Prop("books_personal"); x = row(p, OWN[11:14], -.48, seed=1); x = row(p, [OWN[5], OWN[19], OWN[1], OWN[17], OWN[0]], x + .001, seed=2, jit=.02); x = row(p, OWN[2:5], x + .001, seed=3, jit=.012); x = row(p, [OWN[16], OWN[14], OWN[18]], x, seed=4, jit=.02)
    a = 16; e = OWN[21]; p.book(e, (x + .004 + e[4] * math.sin(math.radians(a)), 0, -.01), rz=a); x += .004 + e[4] * math.sin(math.radians(a)) + .05
    y = flat(p, [OWN[20], OWN[8], OWN[15], OWN[6]], x + .12, 0, -.01); y = flat(p, [OWN[7], OWN[9]], x + .11, y, -.015, 5); p.mug((x + .10, y, -.08), 60, fill=.15); p.save("books/")
@prop
def journals_tied():
    p = Prop("journals_tied", 3); y = 0; h, w = .24, .1712
    for i in range(9): t = p.r.uniform(.009, .014); p.journal((0, 2, 3, 1)[i % 4], (p.r.uniform(-.003, .003), y, p.r.uniform(-.003, .003)), p.r.uniform(-2, 2), t=t); y += t + .0006
    e = .0055
    for a, b in ((w / 2 + e, 0), (0, h / 2 + e)): z = .0 if a else 0; pts = [(-a, y / 2, -b), (-a * .93, y + .002, -b * .93), (0, y + .003, 0), (a * .93, y + .002, b * .93), (a, y / 2, b), (a * .93, .0, b * .93)]; p.tube("string", [(-a, .002, -b), (-a, y, -b), (-a * .95, y + .003, -b * .95), (0, y + .0035, 0), (a * .95, y + .003, b * .95), (a, y, b), (a, .002, b)], .0014, 6)
    for k in (-1, 1): p.curve("string", [(0, y + .004, 0), (k * .022, y + .016, .010), (k * .044, y + .008, .020), (k * .030, y + .005, .004), (0, y + .005, 0)], .0014, 6); p.curve("string", [(0, y + .004, 0), (k * .018, y + .006, .030), (k * .035, y + .004, .052)], .0013, 6)
    p.save("books/")
@prop
def reading_desk():
    p = Prop("reading_desk"); W, D, H = 1.56, .78, .76; z0, z1 = -D / 2, D / 2
    p.b("oak_joinery_h", (-W / 2, H - .034, z0), (W / 2, H, z1), .006); p.b("leather", (-.52, H - .001, -.22), (.52, H + .0015, z1 - .05), .001)
    for a, b in (((-.525, -.225), (.525, -.221)), ((-.525, z1 - .049), (.525, z1 - .045)), ((-.525, -.225), (-.521, z1 - .045)), ((.521, -.225), (.525, z1 - .045))): p.box("brass", (a[0], H, a[1]), (b[0], H + .0008, b[1]))
    for k in (-1, 1):
        for z in (z0 + .05, z1 - .05): x = k * (W / 2 - .06); p.b("oak_joinery_v", (x - .034, H - .16, z - .034), (x + .034, H - .034, z + .034), .004); p.lathe("oak_joinery_v", [(.016, .0), (.020, .03), (.027, .07), (.022, .09), (.025, .30), (.032, .56), (.026, .585), (.033, .60)], 20, (x, 0, z), cap_top=False)
    p.b("oak_joinery_h", (-W / 2 + .09, H - .145, z0 + .03), (W / 2 - .09, H - .034, z0 + .052)); [p.b("oak_joinery_h", (k * (W / 2 - .06) - .011, H - .145, z0 + .08), (k * (W / 2 - .06) + .011, H - .034, z1 - .08)) for k in (-1, 1)]; p.b("oak_joinery_h", (-W / 2 + .09, H - .145, z1 - .05), (W / 2 - .09, H - .034, z1 - .034))
    for x in (-.44, 0, .44): p.b("oak_joinery_h", (x - .205, H - .137, z1 - .035), (x + .205, H - .042, z1 - .024)); p.lathe("brass", [(.006, 0), (.006, .008), (.012, .014), (.010, .022)], 14, (0, 0, 0)) if False else None
    for x in (-.44, 0, .44):
        with p.at((x, H - .09, z1 - .024), rx=90): p.lathe("brass", [(.007, 0), (.006, .010), (.013, .016), (.011, .025)], 16)
    for x in (-.44, .44): p.b("dark", (x - .0015, H - .066, z1 - .0245), (x + .0015, H - .058, z1 - .0235), 0)
    # the evening's reading: the sketchbook open at the same view twice, the list, one book face down
    y = H + .0015
    with p.at((-.02, y, .13), ry=3):
        p.b("leather", (-.262, 0, -.098), (.262, .005, .098), .001); p.b("paper", (-.254, .005, -.090), (-.002, .016, .090), .002); p.b("paper", (.002, .005, -.090), (.254, .014, .090), .002)
        with p.at((0, .0, 0), rx=-90): p.img("sketchbook", (-.256, -.0913, .0155), (.512, 0, 0), (0, .1826, 0), nx=40, ny=2, dz=lambda a, b: .009 * math.exp(-(abs(a - .5) - .07) ** 2 / .004) - .010 * math.exp(-abs(a - .5) / .012) + .001)
        p.pencil((.10, .0275, .045), 24, "wood", .14)
    p.lay("labels", (.40, y + .001, .17), .125, .179, -11, reg=(LAB["list"], (LAB["w"], LAB["h"])), curl=(0, .012, 0, 0), n=6)
    yy = flat(p, [SCI[17], SCI[20]], -.585, H, -.10, 3); flat(p, [OWN[2]], -.585, yy, -.12, 8); x = .62
    with p.at((.64, 0, -.12), ry=-8): flat(p, [OWN[12], OWN[19]], 0, H, 0, 4)
    p.mug((.60, H, .17), -40, .35); p.journal(0, (-.40, y, .20), 12); p.journal(2, (-.395, y + .0125, .205), 5)
    p.put("res://places/armillary/parts/lamps/desk_brass.tscn", (.02, H, -.24), ry=180, name="DeskLamp"); p.put("res://assets/library/models/round_spectacles/round_spectacles.gltf", (-.395, H + .046, .25), ry=24, name="Spectacles")
    p.solid((-W / 2, 0, z0), (W / 2, H, z1)); p.save()
@prop
def ladder_rail():
    """3 m of rail on brackets at 2.30 m, ladder hooked on it; the ladder is a separate mesh so it can be slid along x"""
    p = Prop("ladder_rail"); y = 2.30; L = 3.0; p.cyl("brass", (-L / 2, y, .075), (L / 2, y, .075), .0135, 18); [p.ball("brass", (k * L / 2, y, .075), .020, 16) for k in (-1, 1)]
    for x in (-1.3, -.43, .43, 1.3): p.cyl("brass", (x, y - .02, 0), (x, y - .02, .075), .007); p.cyl("brass", (x, y - .02, .075), (x, y, .075), .007); p.cyl("brass", (x, y - .02, 0), (x, y - .02, .006), .024, 18)
    p.put(RES + "library_ladder.tscn", (-.55, 0, 0), name="Ladder"); p.save()
@prop
def library_ladder():
    p = Prop("library_ladder"); Ht, zt, zb = 2.24, .118, .62; d = np.array([0, Ht - .06, zt - zb]); Ln = np.linalg.norm(d); a = math.degrees(math.atan2(zb - zt, Ht - .06))
    with p.at((0, .06, zb), rx=-a):
        for k in (-1, 1): x = k * .205; p.b("oak_joinery_v", (x - .014, -.01, -.036), (x + .014, Ln + .12, .036), .006); p.b("brass", (x - .016, Ln - .05, -.038), (x + .016, Ln + .02, .038), .002)
        for i in range(8): 
            yy = .20 + i * .265
            with p.at((0, yy, 0), rx=a): p.b("oak_joinery_h", (-.192, -.012, -.052), (.192, .012, .052), .004); p.b("brass", (-.186, .006, .050), (.186, .0135, .0545), .001)
    for k in (-1, 1):
        x = k * .205; p.curve("steel_rib", [(x, Ht - .02, zt + .01), (x, Ht + .04, zt - .005), (x, Ht + .078, zt - .043), (x, Ht + .055, zt - .066), (x, Ht + .038, zt - .068)], .006, 8); p.cyl("brass", (x - .010, Ht + .060 + .032, .075), (x + .010, Ht + .060 + .032, .075), .0185, 18); p.cyl("bakelite", (x - .012, .035, zb), (x + .012, .035, zb), .035, 22); p.cyl("brass", (x - .016, .035, zb), (x + .016, .035, zb), .009); p.b("steel_rib", (x - .019, .03, zb - .012), (x - .015, .12, zb + .012), .001); p.b("steel_rib", (x + .015, .03, zb - .012), (x + .019, .12, zb + .012), .001)
    # left on the fourth step: a book, face down
    y4 = .06 + math.cos(math.radians(a)) * (.20 + 3 * .265) + .0135; z4 = zb - math.sin(math.radians(a)) * (.20 + 3 * .265)
    with p.at((.02, y4, z4 + .05), ry=90 + 6): e = OWN[11]; p.book(e, (-.04, e[5], .10), rz=-90)
    p.solid((-.22, 0, .1), (.22, 1.9, .66)); p.save()
@prop
def card_index():
    p = Prop("card_index"); c, r = 5, 4; cw, chh = .188, .150; W = c * cw + .05; D = .46; y0 = .56; H = y0 + r * chh + .05; z1 = D / 2
    p.b("oak_joinery_h", (-W / 2 - .015, H - .028, -D / 2), (W / 2 + .015, H, z1 + .015), .005); p.b("oak_joinery_h", (-W / 2, y0 - .028, -D / 2), (W / 2, y0, z1), .004); [p.b("oak_joinery_v", (k * W / 2 - (0 if k < 0 else .025), y0, -D / 2), (k * W / 2 + (.025 if k < 0 else 0), H - .028, z1)) for k in (-1, 1)]; p.box("oak_boards_x", (-W / 2, y0, -D / 2), (W / 2, H - .03, -D / 2 + .01))
    for k in (-1, 1):
        for z in (-D / 2 + .035, z1 - .035): x = k * (W / 2 - .035); p.tube("oak_joinery_v", [(x, 0, z), (x, y0 - .028, z)], [.017, .027], 4)
    p.b("oak_joinery_h", (-W / 2 + .05, y0 - .10, z1 - .05), (W / 2 - .05, y0 - .028, z1 - .03)); p.b("oak_joinery_h", (-W / 2 + .03, .16, -D / 2 + .03), (W / 2 - .03, .18, z1 - .03)); 
    for i in range(1, c): x = -W / 2 + .025 + i * cw; p.box("oak_joinery_v", (x - .005, y0, z1 - .05), (x + .005, H - .028, z1 - .003))
    for j in range(1, r): yy = y0 + .011 + j * (chh - .001); p.box("oak_joinery_h", (-W / 2 + .025, yy - .005, z1 - .05), (W / 2 - .025, yy + .005, z1 - .003))
    for i in range(c * r):
        a, b = i % c, i // c; x = -W / 2 + .025 + (a + .5) * cw; y = y0 + .016 + (r - 1 - b) * (chh - .001); o = .30 if i == 9 else (.02 if i == 19 else 0); zf = z1 + o; w = cw / 2 - .007; h = chh - .014; p.b("oak_joinery_h", (x - w, y, zf - .016), (x + w, y + h, zf), .0025); p.holder(f"c{i}", (x, y + h * .68, zf), .072, 190 / 80)
        with p.at((x, y + h * .26, zf), rx=90): p.lathe("brass", [(.008, 0), (.006, .010), (.012, .016), (.010, .024)], 14)
        if o > .1:
            p.b("oak_joinery_h", (x - w + .004, y + .003, zf - .36), (x - w + .012, y + h * .62, zf - .016)); p.b("oak_joinery_h", (x + w - .012, y + .003, zf - .36), (x + w - .004, y + h * .62, zf - .016)); p.box("oak_boards_x", (x - w + .01, y + .003, zf - .36), (x + w - .01, y + .010, zf - .016))
            for q in range(56):
                zz = zf - .030 - q * .0052; 
                if .11 < zf - zz < .135: continue
                tab = q % 9 == 4; hh = .094 + p.r.uniform(-.002, .002); p.box("paper" if not tab else "yellow", (x - .070, y + .010, zz - .0006), (x + .070, y + .010 + hh, zz)); 
                if tab: t = x - .05 + .02 * (q // 9); p.box("yellow", (t - .012, y + .104, zz - .0006), (t + .012, y + .113, zz))
            with p.at((x + .004, y + .078, zf - .122), rx=-10, rz=-3): p.lab("card", (-.072, 0, 0), (.144, 0, 0), (0, .0864, 0)); p.box("paper", (-.072, 0, -.0008), (.072, .0864, -.0003))
    p.journal(3, (-.28, H, -.02), 8); p.journal(1, (-.275, H + .0125, -.015), -4); flat(p, [OWN[10]], .26, H, .10, 7); p.solid((-W / 2, 0, -D / 2), (W / 2, H, z1)); p.save()
@prop
def atlas_stand():
    p = Prop("atlas_stand"); W, D = .92, .60; yf, a = .98, 20
    for k in (-1, 1):
        x = k * (W / 2 - .05); p.b("oak_joinery_v", (x - .022, .05, -.03 - .03), (x + .022, 1.06, .05), .006); p.b("oak_joinery_h", (x - .030, 0, -.28), (x + .030, .065, .28), .014)
        with p.at((x, 1.06, 0), rx=a): p.b("oak_joinery_h", (-.022, -.03, -D / 2 + .05), (.022, .012, D / 2 - .05), .004)
    p.b("oak_joinery_h", (-W / 2 + .07, .26, -.20), (W / 2 - .07, .285, .20), .005); p.b("oak_joinery_h", (-W / 2 + .07, .62, -.015), (W / 2 - .07, .70, .012), .005); 
    x = row(p, [SCI[15], SCI[0], SCI[1], SCI[9]], -.27, .285, .14, 5); y = flat(p, [SCI[4], SCI[21]], .17, .285, .15, 6)
    with p.at((0, 1.075, 0), rx=-(90 - a)):
        p.b("oak_boards_x", (-W / 2, -D / 2, 0), (W / 2, D / 2, .020), .004); p.b("oak_joinery_h", (-W / 2, -D / 2 - .016, 0), (W / 2, -D / 2, .052), .005)
        w, h = .78, .51; p.b("leather", (-w / 2 - .008, -h / 2 - .028, .0205), (w / 2 + .008, h / 2 - .012, .0255), .001); oy = -.020
        for s, t in ((-1, .020), (1, .026)): p.b("paper", (min(0, s * w / 2), -h / 2 + oy + .003, .0255), (max(0, s * w / 2), h / 2 + oy - .003, .0255 + t - .004), .002)
        f = lambda u, v: (.020 if u < .5 else .026) - abs(.006 * (u > .5)) * max(0, 1 - (u - .5) / .1) * (u > .5) + .013 * math.exp(-(abs(u - .5) - .075) ** 2 / .0045) - .015 * math.exp(-abs(u - .5) / .011) - .004 * (abs(u - .5) * 2) ** 6
        p.img("atlas_spread", (-w / 2, -h / 2 + oy, .0255), (w, 0, 0), (0, h, 0), nx=60, ny=3, dz=f); p.b("string_red", (.012, -h / 2 + oy - .035, .046), (.020, h / 2 + oy, .0470), 0) if False else p.tube("string_red", [(.0, h / 2 + oy, .046), (.03, .05, .063), (.035, -.18, .062), (.05, -h / 2 + oy - .006, .056), (.055, -h / 2 + oy - .035, .054), (.055, -.335, .03)], .0022, 6)
    p.put("res://assets/library/models/magnifying_glass_01/magnifying_glass_01.gltf", (.14, 1.148 - .030, .14), rx=-90 + a, ry=0, rz=0, scale=.8, name="Glass"); p.solid((-W / 2, 0, -.3), (W / 2, 1.2, .3)); p.save()
def heights():
    import maps
    from PIL import Image
    return {k: np.asarray(Image.fromarray(maps.Z(k, 2.0)).resize((240, 160), Image.BOX)) for k in "HG"}
@prop
def glass_relief():
    """plaster: the range as seen. eight sheets of glass above it: the range as felt, one contour to a sheet"""
    p = Prop("glass_relief"); w, h = .90, .60; Z = heights(); k = .225 / 1900; y0 = .86; a = Z["H"]; lo = a.min(); ny, nx = a.shape; P = [[(-w / 2 + w * i / (nx - 1), y0 + .012 + (a[j, i] - lo) * k * 1.0, -h / 2 + h * j / (ny - 1)) for i in range(nx)] for j in range(ny)]
    F = []; U = [(i / (nx - 1), 1 - j / (ny - 1)) for j in range(ny) for i in range(nx)]
    for j in range(ny - 1):
        for i in range(nx - 1): q = j * nx + i; F += [(q, q + nx, q + nx + 1), (q, q + nx + 1, q + 1)]
    p._patch("tex:relief", [v for r in P for v in r], U, F)
    for L in (P[-1], P[0][::-1], [r[0] for r in P], [r[-1] for r in P][::-1]): p.grid("plaster", [[(x, y0, z) for x, y, z in L], L], smooth=False)
    p.b("oak_joinery_h", (-w / 2 - .05, y0 - .03, -h / 2 - .05), (w / 2 + .05, y0, h / 2 + .05), .006); top = y0 + .012 + (a.max() - lo) * k; g0, st = top + .055, .030; E = .016
    for i in range(8):
        y = g0 + i * st; c, r = (i % 2) * 1020, (i // 2) * 680; p.img("plates", (-w / 2, y, h / 2), (w, 0, 0), (0, 0, -h), (c + 2, r + 2, 1016, 676), (2040, 2720)); W, D = w / 2 + E, h / 2 + E
        for lo_, hi_ in (((-W, D - .002), (W, D)), ((-W, -D), (W, -D + .002)), ((-W, -D), (-W + .002, D)), ((W - .002, -D), (W, D))): p.box("glass_edge", (lo_[0], y - .004, lo_[1]), (hi_[0], y, hi_[1]))
    yt = g0 + 7 * st + .012
    for x in (-1, 1):
        for z in (-1, 1):
            X, Zz = x * (w / 2 + .030), z * (h / 2 + .030); p.cyl("brass", (X, y0, Zz), (X, yt, Zz), .0065); p.ball("brass", (X, yt + .008, Zz), .013)
            for i in range(8): y = g0 + i * st - .004; p.cyl("brass", (X, y - .006, Zz), (X, y, Zz), .011, 12); p.b("brass", (X - x * .030, y - .004, Zz - z * .030) if x * z > 0 else (X - x * .030, y - .004, Zz - z * .030), (X, y - .0005, Zz), .0005)
            p.b("oak_joinery_v", (x * (w / 2 - .01) - .024, 0, z * (h / 2 - .01) - .024), (x * (w / 2 - .01) + .024, y0 - .03, z * (h / 2 - .01) + .024), .006)
    for z in (-1, 1): p.b("oak_joinery_h", (-w / 2, y0 - .13, z * (h / 2 - .01) - .011), (w / 2, y0 - .03, z * (h / 2 - .01) + .011)); p.b("oak_joinery_v", (z * (w / 2 - .01) - .011, y0 - .13, -h / 2), (z * (w / 2 - .01) + .011, y0 - .03, h / 2)); p.b("oak_joinery_h", (z * (w / 2 - .01) - .012, .17, -h / 2), (z * (w / 2 - .01) + .012, .22, h / 2))
    p.b("oak_boards_x", (-w / 2, .205, -h / 2 + .04), (w / 2, .222, h / 2 - .04), .004); [p.lab(t, (x - .066, y0 - .0985, h / 2 + .0018), (.132, 0, 0), (0, .037, 0)) for t, x in (("SEEN", -.12),)]; p.b("brass", (-.189, y0 - .1005, h / 2), (-.051, y0 - .0595, h / 2 + .0014), .0005); p.lab("FELT", (.054, y0 - .0985, h / 2 + .0018), (.132, 0, 0), (0, .037, 0)); p.b("brass", (.051, y0 - .1005, h / 2), (.189, y0 - .0595, h / 2 + .0014), .0005)
    p.roll((-.30, .25, .08), (.34, .25, .12), .028, band="string"); p.b("oak_joinery_h", (-.36, .222, -.20), (-.10, .36, -.02), .004); p.solid((-w / 2 - .05, 0, -h / 2 - .05), (w / 2 + .05, yt, h / 2 + .05)); p.save()
@prop
def slate_globe():
    p = Prop("slate_globe"); R = .30; yc = 1.02; N, M = 64, 32; tl = 23
    with p.at((0, yc, 0), rz=-tl):
        with p.at((0, 0, 0), ry=52):
            P, U, F = [], [], []
            for j in range(M + 1):
                la = math.pi / 2 - math.pi * j / M
                for i in range(N + 1): lo = 2 * math.pi * i / N; P.append((R * math.cos(la) * math.cos(lo), R * math.sin(la), -R * math.cos(la) * math.sin(lo))); U.append((i / N, 1 - j / M))
            for j in range(M):
                for i in range(N): q = j * (N + 1) + i; F += [(q, q + N + 1, q + N + 2), (q, q + N + 2, q + 1)]
            p._patch("tex:globe", P, U, F); p.surf["tex:globe"][1][-len(P):] = [tuple((np.array(p.w(v)) - np.array(p.w((0, 0, 0)))) / R) for v in P]
        p.cyl("brass", (0, -R - .05, 0), (0, -R + .005, 0), .008); p.cyl("brass", (0, R - .005, 0), (0, R + .05, 0), .008); p.lathe("brass", [(.030, 0), (.028, .004), (.010, .006)], 20, (0, R, 0)); p.ball("brass", (0, R + .052, 0), .013)
        p.arc("brass", R + .014, R + .036, 0, 360, -.005, .005, 72); [p.b("dark", (-.0006, .0, .0048), (.0006, .0, .0049), 0) if False else None for _ in (0,)]
        for d in range(0, 360, 10): 
            with p.at((0, 0, 0), rz=d): p.b("dark", (R + .0235, -.0006, .0046), (R + .035, .0006, .0054), 0)
    p.arc("x", 1, 2, 0, 1, 0, 1, 1) if False else None
    with p.at((0, yc, 0), rx=-90): p.arc("oak_joinery_h", R + .045, R + .125, 0, 360, -.018, .006, 64); p.arc("brass", R + .045, R + .049, 0, 360, .006, .0075, 64)
    for k in range(4): a = math.radians(45 + 90 * k); q = lambda r, y: (r * math.cos(a), y, r * math.sin(a)); p.tube("oak_joinery_v", [q(R + .085, yc - .018), q(R + .085, yc - .30), q(R + .03, .32), q(R + .07, .0)], [.024, .020, .022, .016], 14); p.cyl("oak_joinery_h", q(0, .33), q(R + .03, .33), .014, 10)
    p.lathe("oak_joinery_v", [(.05, .30), (.06, .315), (.06, .345), (.03, .37), (.03, .46), (.045, .48)], 20, (0, 0, 0), cap_bottom=True); p.tube("brass", [(0, .47, 0), (0, yc - R - .036, 0)], .012, 14); p.b("brass", (-.02, yc - R - .045, -.012), (.02, yc - R - .012, .012), .003)
    p.chalk((.29, yc + .0075, .285), 40, "y"); p.chalk((.24, yc + .0075, .325), 20, "w", .03); p.solid((-.42, 0, -.42), (.42, yc + .1, .42)); p.save()
@prop
def copper_plate():
    """stands on a table top: origin on the table"""
    p = Prop("copper_plate"); p.lathe("leather", [(.075, .001), (.108, .012), (.112, .026), (.092, .042), (.03, .050), (.001, .051)], 28, (0, 0, 0), cap_top=False)
    with p.at((0, .0535, .0), rx=-82, ry=0): p.sheet("copper", (0, 0, 0), .45, .32, 2, bow=0, n=1); 
    with p.at((0, .0535, .0), rx=-82, rz=0):
        with p.at((0, 0, 0), rz=2): p.b("steel_rib", (-.2252, -.1602, -.0026), (.2252, .1602, -.0004), .0004)
    def burin(c, t):
        with p.at(c, ry=t): p.tube("steel_bright", [(.05, .008, 0), (.12, .004, 0)], [.0024, .0016], 4); p.tube("oak_joinery_h", [(-.012, .014, 0), (.0, .014, 0), (.014, .013, 0), (.034, .010, 0), (.052, .008, 0)], [.008, .0135, .012, .006, .005], 12)
    burin((.26, 0, .16), 155); burin((.30, 0, .10), 168); burin((.20, 0, .205), 176)
    for i in range(16): x, z = p.r.gauss(.02, .07), .175 + abs(p.r.gauss(0, .03)); p.curve("brass", [(x, .001, z), (x + .004, .004, z + .002), (x + .006, .001, z + .005)], .0005, 4, 4)
    p.lay("map_02_felt", (-.40, .001, -.02), .27, .192, 7, curl=(.01, 0, 0, .012)); p.b("wool_oat", (-.32, 0, .13), (-.20, .012, .22), .005); p.b("wool_oat", (-.305, .011, .14), (-.215, .020, .205), .005); p.bottle((.30, 0, -.13), "b2", "ink_black", turn=-20)
    p.put("res://assets/library/models/magnifying_glass_01/magnifying_glass_01.gltf", (.215, .004, -.02), rx=-90, rz=-30, scale=.75, name="Glass"); p.save()
@prop
def ink_shelf():
    p = Prop("ink_shelf"); W = 1.02; y = 1.42; p.b("oak_joinery_h", (-W / 2, y - .024, 0), (W / 2, y, .16), .004); p.b("oak_joinery_h", (-W / 2, y - .15, 0), (W / 2, y - .024, .02)); [p.b("oak_joinery_v", (k * (W / 2 - .03) - .011, y - .13, .02), (k * (W / 2 - .03) + .011, y - .024, .13), .004) for k in (-1, 1)]; p.cyl("brass", (-W / 2 + .03, y + .016, .148), (W / 2 - .03, y + .016, .148), .0035, 8); [p.cyl("brass", (x, y, .148), (x, y + .018, .148), .0035, 8) for x in (-W / 2 + .03, 0, W / 2 - .03)]
    for i, (k, ink, lv, rr) in enumerate((("b2", "ink_black", .6, .036), ("b1", "ink_violet", .22, .040), ("b7", "ink_pink", .8, .032), ("b3", "ink_blue", .55, .034), ("b4", "ink_sepia", .66, .034), ("b5", "ink_red", .14, .034), ("b6", "ink_clear", .7, .030), ("b8", "ink_moss", .8, .034))): p.bottle((-.44 + i * .124 + (0, .012, 0, 0, -.006, .004, 0, .004)[i], y, .07 + .012 * math.sin(i * 2.3)), k, ink, rr, rr * 2.5, turn=(4, -6, 8, 2, -5, 10, -3, 24)[i], level=lv)
    # under the shelf on pegs: T-square, set square, a straightedge
    for x in (-.36, .02, .30): p.cyl("brass", (x, y - .085, .02), (x, y - .085, .052), .004); p.ball("brass", (x, y - .085, .053), .006)
    with p.at((-.36, y - .085, .030), rz=1.5): p.b("oak_joinery_v", (-.024, -.74, -.002), (.024, .012, .003), .0008); p.b("oak_joinery_h", (-.13, -.79, -.004), (.13, -.735, .010), .002); p.b("steel_bright", (.0225, -.73, -.002), (.0250, .0, .0035), .0003)
    with p.at((.02, y - .085, .030), rz=-2):
        A, B, C = np.array([-.0, .018]), np.array([-.0, -.40]), np.array([.22, -.40]); I = (A + B + C) / 3; s = .62; a, b, c = (I + (q - I) * s for q in (A, B, C))
        for q, r, r2, q2 in ((A, B, b, a), (B, C, c, b), (C, A, a, c)): p.plate("oak_joinery_v", [tuple(q), tuple(r), tuple(r2), tuple(q2)], -.002, .0015)
    with p.at((.30, y - .085, .030)): p.b("steel_bright", (-.019, -.62, -.001), (.019, .016, .001), .0003); [p.b("dark", (.019 - (.014 if i % 5 == 0 else .007), -.60 + i * .01, .001), (.019, -.5992 + i * .01, .0013), 0) for i in range(60)]
    p.save()
@prop
def stereo_stand():
    """mirror stereoscope on a small stand: two photographs of the same empty ice, and the eye makes a mountain"""
    p = Prop("stereo_stand"); H = .98; p.b("oak_joinery_h", (-.36, H - .026, -.21), (.36, H, .21), .006); p.b("oak_joinery_h", (-.32, H - .09, -.17), (.32, H - .026, .17), .004); p.lathe("steel_greygreen", [(.060, .03), (.056, .06), (.034, .09), (.030, .5), (.026, H - .13), (.07, H - .09)], 22, (0, 0, 0))
    for k in range(3):
        a = math.radians(90 + 120 * k); p.tube("steel_greygreen", [(0, .07, 0), (.14 * math.cos(a), .055, .14 * math.sin(a)), (.29 * math.cos(a), .022, .29 * math.sin(a))], [.030, .024, .018], 12); p.lathe("bakelite", [(.022, 0), (.022, .014)], 14, (.29 * math.cos(a), 0, .29 * math.sin(a)))
    for k, t in ((-1, "photo_l"), (1, "photo_r")): p.lay(t, (k * .165, H + .0012, -.01), .225, .225, -.8 * k, bow=.0006, curl=(.004, 0, 0, .003), n=8); [p.b("steel_bright", (k * .165 + q * .095 - .008, H, -.10 + r * .0), (k * .165 + q * .095 + .008, H + .003, -.070), .0008) for q in (-1, 1) for r in (0,)]
    y = H + .235
    for k in (-1, 1):
        for z in (-.055, .055): p.cyl("steel_rib", (k * .225, H, z), (k * .155, y, z * .55), .0045, 10)
        with p.at((k * .165, y + .01, 0), rz=-45 * k): p.b("bakelite", (-.060, -.006, -.050), (.060, .000, .050), .002); p.b("steel_bright", (-.055, -.0068, -.045), (.055, -.006, .045), 0)
        with p.at((k * .030, y + .008, 0), rz=-45 * k): p.b("steel_bright", (-.022, -.002, -.020), (.022, .002, .020), .0005)
        p.lathe("brass", [(.019, 0), (.019, .020), (.022, .022), (.022, .036)], 22, (k * .032, y + .032, 0), cap_top=False); p.lathe("bakelite", [(.022, .034), (.027, .040), (.027, .048), (.016, .050)], 22, (k * .032, y + .032, 0), cap_top=False); p.disc("lens", (k * .032, y + .078, 0), .018, (0, 1, 0), 20)
    p.b("steel_greygreen", (-.17, y + .012, -.030), (.17, y + .034, .030), .006); p.cyl("brass", (-.008, y + .05, 0), (.008, y + .05, 0), .012, 18); p.pencil((.02, H, .175), 4, "red"); p.solid((-.36, 0, -.21), (.36, H + .28, .21)); p.save()
@prop
def shelf_oak():
    """open bay 1.00 wide, 2.24 high; shelf tops at .09 .44 .79 1.14 1.49 1.84"""
    p = Prop("shelf_oak"); W, D = 1.0, .28
    for k in (-1, 1): p.b("oak_joinery_v", (k * W / 2 - (.026 if k > 0 else 0), 0, 0), (k * W / 2 + (.026 if k < 0 else 0), 2.24, D))
    for y in (.09, .44, .79, 1.14, 1.49, 1.84): p.b("oak_joinery_h", (-W / 2 + .026, y - .024, .01), (W / 2 - .026, y, D - .006), .002)
    p.b("oak_joinery_h", (-W / 2 - .02, 2.24, 0), (W / 2 + .02, 2.28, D + .02), .006); p.box("oak_boards_x", (-W / 2 + .02, 0, 0), (W / 2 - .02, 2.24, .010)); p.b("oak_joinery_h", (-W / 2 + .026, 0, D - .04), (W / 2 - .026, .066, D - .02)); p.solid((-W / 2, 0, 0), (W / 2, 2.28, D)); p.save()
if __name__ == "__main__":
    for a in (sys.argv[1:] or ALL): ALL[a]()
