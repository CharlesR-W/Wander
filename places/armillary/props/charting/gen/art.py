"""Flat art that is not a map or a board: book spines and covers, cards and labels, the glass plates, the slate globe,
the copper plate, the sketchbook and atlas spreads. Each atlas writes a .json of pixel regions. Run: art.py [name ...]"""
import json, sys
from maplib import *
from maps import Z, PW, PH, X0, Y0, SEEN, GHOST, K
from boards import B, H2
import chalk
import os
OUT = os.path.join(ranges.HERE, "../tex/"); ART = os.path.join(ranges.HERE, "../../../../arm-props-charting/art/")
CLOTH = dict(navy=(.13, .17, .27), green=(.14, .25, .20), red=(.42, .13, .11), brown=(.30, .19, .12), black=(.11, .11, .12), grey=(.40, .41, .40), buff=(.72, .62, .44), blue=(.27, .38, .48), ochre=(.62, .45, .20), plum=(.30, .15, .24), cream=(.82, .76, .63), teal=(.16, .32, .34))
GOLD = (.80, .65, .36); DARK = (.13, .11, .10); PALE = (.90, .86, .76)
# title, cloth, height m, thickness m, style (gilt bands / label / plain), foot text
SCI = [(f"Proceedings of the|Polar Magnetic Survey", "navy", .272, .046, "band", r) for r in ("I", "II", "III", "IV", "V", "VI")] + [("Annals of|Geomagnetism", "green", .255, .036, "label", str(y)) for y in (1931, 1932, 1933, 1934, 1936, 1937)] + [
 ("Interpretation of|Aeromagnetic Maps", "blue", .262, .030, "plain", ""), ("Potential Theory", "red", .238, .034, "band", ""), ("Partial Differential|Equations of Physics", "black", .245, .044, "band", ""), ("Seven-Figure|Logarithms", "brown", .265, .050, "label", ""), ("Theory of Errors", "grey", .225, .024, "plain", ""), ("Inverse Problems", "teal", .232, .027, "plain", ""), ("Spherical Harmonics", "plum", .240, .030, "band", ""), ("Glacier Flow", "blue", .250, .026, "plain", ""), ("Waves in|Layered Media", "ochre", .246, .037, "label", ""), ("Manual of|Map Reproduction", "buff", .270, .032, "plain", ""), ("The Earth’s Field", "green", .228, .039, "band", ""), ("Iron and|its Alloys", "grey", .242, .043, "label", "")]
OWN = [("Mushrooms of the|Northern Woods", "ochre", .205, .026, "label", ""), ("Bread", "cream", .212, .021, "plain", ""), ("Death at the|Tide Table", "red", .178, .019, "plain", "3′6"), ("The Fourth|Semaphore", "green", .178, .021, "plain", "3′6"), ("Murder by|Triangulation", "green", .178, .018, "plain", "3′6"), ("A Short History|of Lighthouses", "navy", .222, .030, "band", ""), ("Patience, and Other|Card Games for One", "plum", .182, .016, "plain", ""), ("Knots & Splices", "buff", .190, .014, "plain", ""), ("Teach Yourself|Portuguese", "ochre", .178, .020, "label", ""), ("Poems", "grey", .172, .013, "plain", ""), ("Sea Ballads", "teal", .196, .022, "band", ""), ("The House at|Low Water", "brown", .198, .040, "band", "I"), ("The House at|Low Water", "brown", .198, .042, "band", "II"), ("The House at|Low Water", "brown", .198, .038, "band", "III"), ("A Garden|in Winter", "green", .215, .023, "label", ""), ("Chess Endings", "black", .188, .019, "plain", ""), ("Concertina Tutor", "red", .240, .010, "plain", ""), ("Cooking with|One Pan", "cream", .208, .024, "plain", ""), ("Letters to a Niece", "blue", .186, .025, "label", ""), ("The Moon:|a Description", "navy", .235, .036, "band", ""), ("A History of Fog", "buff", .190, .020, "label", ""), ("Woodcarving|for the Patient", "brown", .214, .018, "plain", "")]
def spines():
    W = 2048; H = 2048; P = 2000; s = Sheet(W, H, 7, (.5, .5, .5), 0); reg = {}; x = 4; y = 4; rowh = 640; s.im[:] = .2; n1 = noise(H, W, 5, 3, 2); n2 = noise(H, W, 120, 5, 3)
    for grp, L in (("sci", SCI), ("own", OWN)):
        reg[grp] = []
        for t, cl, h, d, st, foot in L:
            w, hh = int(d * P), int(h * P)
            if x + w + 4 > W: x = 4; y += rowh; rowh = 560 if grp == "sci" else 500
            col = np.array(CLOTH[cl]) * (1 + s.r.gauss(0, .06)); sl = (slice(y, y + hh), slice(x, x + w)); u = np.linspace(-1, 1, w)[None, :, None]; worn = np.exp(-np.minimum(np.arange(hh), np.arange(hh)[::-1]) / 12.)[:, None, None]; s.im[sl] = col * (1.06 - .30 * u ** 4) * (.86 + .16 * n1[sl][..., None] + .14 * n2[sl][..., None]) + .10 * worn * n1[sl][..., None]
            lt = cl in ("buff", "cream", "ochre", "grey"); ink = DARK if lt else GOLD; lines = t.split("|"); f = "serifb"; c = s.c; lab = st == "label"
            k0 = None
            if lab: c.set_source_rgba(.88, .83, .70, .96); c.rectangle(x + 4, y + hh * .14, w - 8, hh * .54); c.fill(); s.rect(x + 7, y + hh * .14 + 4, w - 14, hh * .54 - 8, 1.3, DARK, .8); ink = DARK
            if st == "band": [s.line([(x, y + hh * q), (x + w, y + hh * q)], 2.4, ink, .9) for q in (.05, .065, .12, .76, .935, .95)]
            if len(lines) > 1 and w < 56 and not lab: lines = [" ".join(lines)]
            k = min(hh * (.50 if lab else .60) / max(font(f).width(q, 1) for q in lines), (w - (12 if lab else 2)) / (len(lines) * .90)); k = min(k, 46)
            if cl == "blue" and not lab: ink = PALE
            for i, q in enumerate(lines): s.text(x + w / 2 + ((len(lines) - 1) / 2 - i) * k * 1.0 - k * .30, y + hh * (.41 if lab else .44), q, k, f, ink, .95, align="c", angle=90)
            if foot: s.text(x + w / 2, y + hh * .86 + 10, foot, min(34, w * .62 / max(.5, font(f).width(foot, 1))), f, GOLD if not lt else DARK, .95, align="c")
            reg[grp].append([x, y, w, hh, h, d, [round(float(v), 3) for v in col]]); x += w + 6
        
    s.flush(); y += rowh - 60; y = 1640; x = 4
    # page edges, then plain cloth swatches for the boards, then journal covers
    e = noise(64, 400, 6, 9, 2, 1)[:1].repeat(300, 0); s.im[y:y + 300, 4:404] = np.array([.84, .78, .64]) * (.72 + .32 * e[:300, :400, None]); reg["pages"] = [8, y + 4, 392, 292]; x = 420; reg["cloth"] = {}
    for k, col in CLOTH.items():
        s.im[y:y + 90, x:x + 90] = np.array(col) * (.85 + .2 * n1[y:y + 90, x:x + 90, None]); reg["cloth"][k] = [x + 4, y + 4, 82, 82]; x += 96
    reg["cover"] = []
    for i, (cl, no) in enumerate((("buff", "Vol. 14, No. 2"), ("blue", "Vol. 14, No. 3"), ("grey", "Vol. 15, No. 1"), ("cream", "Vol. 15, No. 2"))):
        x = 420 + i * 222; y = 1740; w, h = 214, 300; s.im[y:y + h, x:x + w] = (np.array(CLOTH[cl]) * .6 + .33) * (.9 + .1 * n2[y:y + h, x:x + w, None] + .05 * n1[y:y + h, x:x + w, None]); s.rect(x + 12, y + 12, w - 24, h - 24, 1.5, DARK); [s.text(x + w / 2, y + 62 + j * 26, q, 24, "serif", DARK, align="c") for j, q in enumerate(("QUARTERLY", "of the", "POLAR SURVEY"))]; s.text(x + w / 2, y + 250, no, 17, "ital", DARK, align="c"); s.line([(x + 60, y + 150), (x + w - 60, y + 150)], 1.5, DARK); reg["cover"].append([x, y, w, h])
    s.flush(); s.save(OUT + "print.jpg"); json.dump(dict(w=W, h=H, **reg), open(OUT + "print.json", "w"))
def labels():
    """cards, drawer labels, bottle labels; 4000 px/m for small things"""
    W = 2048; H = 2700; s = Sheet(W, H, 9, (.915, .875, .77), .9); reg = {}; x = y = 6; row = 0
    def cell(k, w, h, tone=None, edge=True):
        nonlocal x, y, row
        if x + w + 6 > W: x = 6; y += row + 8; row = 0
        r = [x, y, w, h]; reg[k] = r; row = max(row, h)
        if tone is not None: s.im[y:y + h, x:x + w] *= np.asarray(tone, np.float32) / np.array([.915, .875, .77])
        x += w + 8; return r
    INKB = (.10, .13, .30)
    for k, L, col in (("n1", ["If both are right,", "then the fault is", "in the word ‘where’."], INKB), ("n2", ["What would I", "accept as proof?"], RED), ("n3", ["line 42. bigger", "line 43. it is there", "line 43 again. there"], INKB), ("n4", ["Not the instrument.", "Changed the", "instrument."], INKB), ("n5", ["Do not correct the", "right-hand sheet to", "please the left."], INKB), ("n6", ["ask: does it have", "weather?"], INKB), ("n7", ["the Saddle", "the Saddle", "the Saddle"], PENCIL)):
        a, b, w, h = cell(k, 440, 300, (.93, .90, .82)); [s.line([(a + 10, b + 62 + j * 44), (a + w - 10, b + 62 + j * 44)], 1, BLUE, .25) for j in range(6)]; hh = s.hand(col, .92); [hh.text(a + 24, b + 92 + j * 62, t, 55) for j, t in enumerate(L)]
    for k, L in (("d1", ["Range, seen"]), ("d2", ["Range, felt"]), ("d3", ["Differences"]), ("d4", ["Soundings 36–55"]), ("d5", ["Photographs"]), ("d6", ["Spoiled"]), ("d7", ["Coast"]), ("d8", ["Blank"])):
        a, b, w, h = cell(k, 300, 100, (.93, .89, .78)); s.rect(a + 6, b + 6, w - 12, h - 12, 2, INK, .8); s.hand(INKB, .95).text(a + w / 2, b + 66, L[0], 46, align="c")
    for k, t, sub in (("b1", "GHOST VIOLET", "No. 3"), ("b2", "CARBON BLACK", "waterproof"), ("b3", "GLACIER BLUE", "No. 1"), ("b4", "ROCK SEPIA", "No. 2"), ("b5", "CORRECTION RED", "use sparingly"), ("b6", "DOUBT", "dilute before use"), ("b7", "GHOST VIOLET", "No. 2, too pink"), ("b8", "MOSS", "never needed")):
        a, b, w, h = cell(k, 250, 190, (.90, .86, .74)); s.rect(a + 8, b + 8, w - 16, h - 16, 3, INK, .85); s.rect(a + 14, b + 14, w - 28, h - 28, 1.2, INK, .8); q = t.split(" "); [s.text(a + w / 2, b + 66 + j * 40 - (0 if len(q) > 1 else -18), u, 38 if len(u) < 9 else 31, "serifb", INK, align="c", track=.02) for j, u in enumerate(q)]; s.hand(INKB, .95).text(a + w / 2, b + 158, sub, 34, align="c")
    for i, t in enumerate(("Aa–Al", "Am–Az", "B", "Ca–Co", "Cr–D", "E", "F–G", "H", "Ice", "Ice", "Ice", "I–K", "L", "M", "N–O", "P–R", "S", "T–V", "W", "unfiled")):
        a, b, w, h = cell(f"c{i}", 190, 80, (.92, .89, .80)); s.hand(INKB, .95).text(a + w / 2, b + 55, t, 46, align="c")
    a, b, w, h = cell("card", 500, 300, (.94, .91, .83)); s.line([(a, b + 66), (a + w, b + 66)], 2, RED, .6); [s.line([(a, b + 66 + j * 36), (a + w, b + 66 + j * 36)], 1, BLUE, .35) for j in range(1, 7)]; hh = s.hand(INKB, .95); hh.text(a + 20, b + 54, "Ice, sound of", 50); [hh.text(a + 20, b + 96 + j * 36, t, 36) for j, t in enumerate(("under load: see Creak", "at night: see Night", "like a door: no reference", "like a cello: see Wind"))]
    for k, t in (("SEEN", "SEEN"), ("FELT", "FELT")):
        a, b, w, h = cell(k, 300, 84); s.im[b:b + h, a:a + w] = np.array([.66, .52, .28]); s.text(a + w / 2, b + 60, t, 58, "serifb", (.10, .07, .04), align="c", track=.14); s.rect(a + 5, b + 5, w - 10, h - 10, 2, (.10, .07, .04))
    for k, L in (("t1", ["41–46"]), ("t2", ["coast, old"]), ("t3", ["NOT this one"]), ("t4", ["spare"])):
        a, b, w, h = cell(k, 260, 110, (.80, .66, .44)); s.hand(INKB, .95).text(a + w / 2 + 14, b + 70, L[0], 50 if len(L[0]) < 11 else 43, align="c"); s.c.arc(a + 18, b + h / 2, 7, 0, 7); s.c.set_source_rgba(.2, .15, .1, 1); s.c.fill()
    a, b, w, h = cell("list", 420, 600, (.93, .90, .82)); hh = s.hand(INKB, .92); [hh.text(a + 26, b + 62 + j * 52, t, 50) for j, t in enumerate(("to take back:", "the long novel, vol. II", "anything about moss", "tables, vol. 3", "", "to read again:", "the lighthouse one", "", "to read at last:", "the letters"))]
    a, b, w, h = cell("calc", 420, 600, (.93, .90, .82)); hh = s.hand(PENCIL, .92); [hh.math(a + 24, b + 70 + j * 84, t, 52) for j, t in enumerate((r"1579 - 1561 = 18", r"\sqrt{x^2 + y^2} = 2217", r"2217 / 1900 = 1.17", r"\theta = 31°", r"31° again"))]; hh.circle(a + 120, b + 400, 105, 3, 42); hh.text(a + 120, b + 540, "(always 31)", 46)
    s.flush(grain=.2); s.save(OUT + "labels.jpg"); json.dump(dict(w=W, h=H, **reg), open(OUT + "labels.json", "w")); print("labels used to y", y + row)
def plates():
    """The felt range as eight glass plates: each carries one 200 m contour (and the 100 m one below it, fine) in violet ink"""
    q = .48; w, h = 1020, 680; A = np.zeros((h * 4, w * 2, 4), np.float32); z = np.asarray(Image.fromarray(Z("G", 2.5)).resize((w, h), Image.BICUBIC))
    for i in range(8):
        lv = 300 + i * 200; sf = cairo.ImageSurface(cairo.FORMAT_A8, w, h); c = cairo.Context(sf); g = contourpy.contour_generator(z=z)
        for v, lw in ((lv, 3.4), (lv + 100, 1.5)):
            for ln in g.lines(v):
                if len(ln) < 20: continue
                c.set_line_width(lw); c.new_path(); c.move_to(*ln[0]); [c.line_to(*p) for p in ln[1:]]; c.stroke()
        m = chalk.arr(sf); fill = ndi.gaussian_filter((z > lv).astype(np.float32), 1) * (.5 + .5 * np.exp(-ndi.distance_transform_edt(z > lv) / 22)); a = np.clip(m * .95 + fill * .20 + .012, 0, 1); y, x = (i // 2) * h, (i % 2) * w; t = (m / np.maximum(a, 1e-3))[..., None].clip(0, 1); A[y:y + h, x:x + w, :3] = np.array([.25, .12, .42]) * t + np.array([.50, .36, .70]) * (1 - t); A[y:y + h, x:x + w, 3] = a
    Image.fromarray((A * 255).astype(np.uint8)).save(OUT + "plates.png"); imp(OUT + "plates.png")
def relief_tex():
    z = Z("H", 2); i = np.clip(ndi.gaussian_filter((np.hypot(*np.gradient(ndi.gaussian_filter(z, 4), 7.03)) < .30).astype(np.float32), 4), 0, 1)[..., None]; s = Sheet(PW, PH, 3, (.80, .77, .70), .4); s.im = s.im * (i * np.array([.80, .84, .90]) + (1 - i) * np.array([.44, .41, .38])); s.contours(z, 0, 0, 100, 5, (1.2, 2.4), (.28, .2, .16), a=.55); s.flush(); s.save(OUT + "relief.jpg")
def globe():
    b = B(200, 100, 21, 1200); g = b.ghost(.6, 8); g.text(40, 60, "or the other way", 9); h = b.hand("w", .07); y = b.hand("y"); r = b.hand("r"); h.k = y.k = r.k = 1
    for k in range(12): h.line((k * 200 / 12, 4), (k * 200 / 12, 96), .18)
    for k in range(1, 6): h.line((0, k * 100 / 6), (200, k * 100 / 6), .18 if k != 3 else .4)
    # lines of force over a tilted dipole: curves of constant magnetic longitude, as they cross the globe
    for m in range(16):
        L = []
        for t in np.linspace(-82, 82, 40):
            la, lo = np.radians(t), np.radians(m * 22.5); v = np.array([np.cos(la) * np.cos(lo), np.cos(la) * np.sin(lo), np.sin(la)]); q = np.radians(24); v = np.array([v[0] * np.cos(q) + v[2] * np.sin(q), v[1], -v[0] * np.sin(q) + v[2] * np.cos(q)]); L.append((np.degrees(np.arctan2(v[1], v[0])) % 360 / 360 * 200, 50 - np.degrees(np.arcsin(v[2])) / 180 * 100))
        seg = [L[0]]
        for a, c in zip(L, L[1:]):
            if abs(a[0] - c[0]) > 90: 
                if len(seg) > 1: y.stroke(seg, .32)
                seg = [c]
            else: seg.append(c)
        if len(seg) > 1: y.stroke(seg, .32)
    q = 24 / 180 * 100
    
    r.circle(112, 60, 2.2, .4); r.text(116, 61.5, "here", 6.5); r.text(116, 67.5, "(by dead reckoning)", 4.2); h.text(20, 24, "ice", 7); h.text(62, 44, "ice", 7); h.text(150, 38, "sea?", 7); h.text(30, 80, "never been", 6); b.save("globe")
def copper():
    """Sheet 2 engraved in copper: mirror-wise, as a plate must be"""
    z = Z("G", 2.2)[:, ::-1]; s = Sheet(PW, PH, 4, (.80, .50, .34), .5); n = noise(PH, PW, 300, 3, 4, 3)[..., None]; s.im *= .86 + .3 * n; done = 1400
    s.contours(z, 0, 0, 50, 5, (1.6, 3.0), (.16, .07, .04), a=.9, label=None); a = np.ndarray((s.h, s.w, 4), np.uint8, s.s.get_data()); yy, xx = np.mgrid[0:PH, 0:PW]; lim = PW - 1500 + 50 * np.sin(yy / 90.); a[(xx < lim)] = 0; s.flush()
    sf = Sheet(PW, PH, 5); sf.im[:] = 1
    for x, y, t in GHOST: sf.text(x * K + 10, y * K - 8, t, 34, "ital", (0, 0, 0), 1)
    sf.text(PW - 40, PH - 40, "THE RANGE AS FELT", 54, "serif", (0, 0, 0), 1, align="r"); sf.flush(); m = (1 - sf.im[:, ::-1, 0])[..., None] * (xx > lim)[..., None]; s.im = s.im * (1 - m * .85); s.line([(6, 6), (PW - 6, 6), (PW - 6, PH - 6), (6, PH - 6)], 5, (.85, .5, .32), .8, close=True); s.flush(); s.save(OUT + "copper.jpg")
def spreads():
    a = Image.open(ART + "sketch_seen.png").convert("RGB").resize((1290, 860), 3); b = Image.open(ART + "sketch_unseen.png").convert("RGB").resize((1290, 860), 3); s = Sheet(2580, 920, 2, (.95, .90, .80), .7); A, Bq = (np.asarray(i, np.float32) / 255 for i in (a, b)); s.im[0:860, :1290] = A * s.im[0:860, :1290] / .88; s.im[0:860, 1290:] = Bq * s.im[0:860, 1290:] / .88; h = s.hand(); h.text(700, 850, "the Anvil, moon, from the long window", 42); h.text(1960, 812, "the same hour, same chair.", 42); h.text(1960, 856, "from the figures, eyes shut", 42); d = np.abs(np.arange(2580) - 1290); s.im *= (1 - .5 * np.exp(-d / 26.))[None, :, None]; s.flush(grain=.3); s.save(OUT + "sketchbook.jpg")
    a = Image.open(ART + "atlas_plate.png").convert("RGB"); s = Sheet(2600, 1700, 6, (.90, .85, .72), 1.2); L = a.resize((1200, 800), 3); s.im[170:970, 50:1250] = np.asarray(L, np.float32) / 255; s.text(650, 120, "THE COMPARATIVE HEIGHTS OF MOUNTAINS", 44, "serif", align="c", track=.05)
    names = ["A hill one may see from a kitchen", "The Comb", "The Usher", "Anvil", "The Nave", "The Absentee (not observed)"]; 
    for i, t in enumerate(names): s.text(110 + (i % 2) * 560, 1060 + (i // 2) * 56, f"{i + 1}.  {t}", 36, "ital")
    s.text(650, 1290, "With a balloon, to show the scale of a person’s reach.", 34, "ital", align="c"); s.hand().text(160, 1420, "no. 6 added by me, in pencil", 52, angle=-2); R2 = Image.open(OUT + "map_06_needle.jpg").resize((1200, 853), 3); s.im[170:1023, 1350:2550] = np.asarray(R2, np.float32) / 255; s.text(1950, 120, "THE LIE OF THE NEEDLE", 44, "serif", align="c", track=.05)
    for j in range(9): s.text(1400, 1110 + j * 46, ["The free needle, carried over a mountain, does not", "point to the north but to the mountain; and carried", "over a mountain that is not there, as the reader may", "find, it does so none the less. The mariner is advised", "to trust the needle, and the mountaineer the mountain.", "", "To the surveyor no advice can be given. It is usual", "at this place in the text to leave a margin, for the", "reader’s own remarks."][j], 42, "serif")
    d = np.abs(np.arange(2600) - 1300); s.im *= (1 - .5 * np.exp(-d / 30.))[None, :, None]; s.flush(); s.save(OUT + "atlas_spread.jpg")
def ring():
    q = 256; yy, xx = np.mgrid[-1:1:q * 1j, -1:1:q * 1j]; d = np.hypot(xx, yy); g = noise(q, q, 90, 4); an = np.arctan2(yy, xx); m = np.exp(-((d - .82) / .035) ** 2) * (.4 + .6 * g) * np.clip(.75 + .5 * np.cos(an - 1), 0, 1) + .12 * (d < .82) * g; im = np.zeros((q, q, 4)); im[..., :3] = (.035, .018, .008); im[..., 3] = np.clip(m * 1.7, 0, .9); Image.fromarray((im * 255).astype(np.uint8)).save(OUT + "ring.png"); imp(OUT + "ring.png")
ALL = dict(spines=spines, labels=labels, plates=plates, relief=relief_tex, globe=globe, copper=copper, spreads=spreads, ring=ring)
if __name__ == "__main__":
    for a in (sys.argv[1:] or ALL): ALL[a](); print(a, flush=True)
