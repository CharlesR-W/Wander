"""Typeset and hand-written artwork for the personal props -> ../art/*.png.  uv run --with pillow --with numpy python textures.py"""
import math, random, pathlib
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = pathlib.Path(__file__).resolve().parent.parent; ART = H/"art"; F = H.parents[3]/"assets/shared/fonts"
PEN = (38, 52, 96); PENCIL = (88, 86, 84); INK = (40, 36, 32); RED = (150, 44, 36)
def font(n, s, wght=None):
    f = ImageFont.truetype(str(F/{"hand": "Caveat.ttf", "serif": "EBGaramond.ttf", "ital": "EBGaramond-Italic.ttf", "sans": "routed-gothic.ttf",
                                 "narrow": "routed-gothic-narrow.ttf", "bold": "IBMPlexSansCondensed-SemiBold.ttf"}[n]), s)
    if wght:
        try: f.set_variation_by_axes([wght])
        except OSError: pass
    return f
def paper(w, h, c=(236, 228, 206), seed=0, amp=5):
    r = np.random.default_rng(seed); n = r.normal(0, 1, (h, w))
    lo = np.asarray(Image.fromarray(r.normal(128, 40, (h//64+2, w//64+2)).clip(0, 255).astype("uint8")).resize((w, h), 3), float)-128
    return Image.fromarray((np.array(c)[None, None]+(n*amp*.5+lo*.10)[..., None]).clip(0, 255).astype("uint8"))
def hand(d, xy, t, size, col=PEN, w=500, seed=0, anchor="la"):
    """Hand-written line: each word nudged a little."""
    rnd = random.Random(t+str(seed)); f = font("hand", size, w); x, y = xy
    if anchor[0] == "m": x -= d.textlength(t, f)/2
    for word in t.split(" "):
        d.text((x, y+rnd.uniform(-.03, .03)*size), word, col, f); x += d.textlength(word+" ", f)
def line(d, a, b, col, w=3, j=1.5, seed=0):
    r = random.Random(str(a)+str(b)+str(seed)); n = 8
    d.line([(a[0]+(b[0]-a[0])*i/n+r.uniform(-j, j), a[1]+(b[1]-a[1])*i/n+r.uniform(-j, j)) for i in range(n+1)], col, w, joint="curve")
def save(im, n): im.convert("RGB").save(ART/f"{n}.png")

MOVES = "e4 e5 Nf3 Nc6 Bc4 Bc5 b4 Bxb4 c3 Ba5 d4 exd4 O-O d3 Qb3 Qf6 e5 Qg6 Re1 Nge7 Ba3 b5 Qxb5 Rb8 Qa4 Bb6 Nbd2 Bb7 Ne4 Qf5 Bxd3 Qh5 Nf6+ gxf6 exf6 Rg8 Rad1 Qh3".split()
MSG = {19: ("18 JAN", "THE BOOK SAYS I TAKE THE KNIGHT AND LOSE BEAUTIFULLY.", "QH3 INSTEAD. MATE ON G2 UNLESS YOU OBJECT."),
       18: ("12 JAN", "ROOK G8. YOUR PAWN ON F6 IS VERY RUDE.", "WIND HERE 50 KNOTS. GENERATOR HAS A COUGH."),
       17: ("6 JAN", "G TAKES F6. HAD TO. SAW IT AN HOUR AFTER I SENT.", "COOK HAS TAKEN YOUR SIDE."),
       16: ("31 DEC", "QUEEN H5. HAPPY NEW YEAR.", "WE HAD TINNED PEACHES. WHAT DID YOU HAVE.")}
def radiogram(n):
    im = paper(1000, 660, (226, 214, 176), n); d = ImageDraw.Draw(im); g = (74, 92, 78)
    d.rectangle((24, 24, 976, 636), outline=g, width=4); d.text((500, 62), "R A D I O G R A M", g, font("bold", 44), anchor="mm")
    d.line((24, 100, 976, 100), g, 3); d.line((24, 176, 976, 176), g, 3)
    for x, a, b in ((40, "FROM", "Q7TL"), (290, "TO", "Q2AR"), (520, "DATE", MSG[n][0]), (790, "MOVE", str(n))):
        d.text((x, 108), a, g, font("sans", 20)); d.text((x+72, 124), b, INK, font("narrow", 44))
        if x > 40: d.line((x-14, 100, x-14, 176), g, 2)
    mv = MOVES[2*n-1].upper(); d.text((52, 196), f"{n} ... {mv}", INK, font("narrow", 104))
    for i, t in enumerate(MSG[n][1:]):
        words, l, y = t.split(), "", 340+i*128
        for w in words+[None]:
            if w is None or d.textlength(l+" "+w, font("narrow", 48)) > 890:
                d.text((52, y), l.strip(), INK, font("narrow", 48)); y += 54; l = ""
            l += " "+(w or "")
    hand(d, (760, 560), {19: "hm.", 18: "ha!", 17: "ha!!", 16: "a lemon"}[n], 72, PEN)
    d.ellipse((488, 30, 512, 54), fill=(60, 50, 40)) if n < 19 else None
    save(im, f"radiogram_{n}")
def pad():
    im = paper(700, 1000, (240, 234, 214), 3); d = ImageDraw.Draw(im)
    for y in range(120, 1000, 60): d.line((0, y, 700, y), (186, 200, 210), 2)
    L = ["move 20, white (me)", "", "g×h3?? pinned. ha.", "B×h7 — Q×f3", "B×e7 — Q×g2 mate", "Bf1 — Qf5, then?", "   and Bd3 again...", "", "sleep on it", "sleep on it", "Bf1 ?"]
    for i, t in enumerate(L): hand(d, (60, 64+60*i), t, 64, PENCIL, 500, i)
    for i in (2, 3, 4): line(d, (50, 104+60*i), (440, 98+60*i), PENCIL, 4)
    line(d, (60, 606), (300, 612), PENCIL, 3); d.ellipse((40, 660, 270, 738), outline=PENCIL, width=4); save(im, "chess_pad")
def calendar():
    im = paper(1400, 1900, (238, 232, 214), 5); d = ImageDraw.Draw(im)
    d.text((700, 90), "WINTER", INK, font("serif", 110), anchor="mm"); d.line((90, 165, 1310, 165), RED, 5)
    notes = {("JAN", 14): "lemon!", ("NOV", 19): "last sun", ("DEC", 25): "peaches", ("SEP", 6): "door shut", ("FEB", 2): "sun?", ("OCT", 11): "first lemon flower", ("DEC", 21): "half way"}
    for k, (mn, nd, st) in enumerate((("SEP", 30, 4), ("OCT", 31, 6), ("NOV", 30, 2), ("DEC", 31, 4), ("JAN", 31, 0), ("FEB", 28, 3))):
        ox, oy = 90+(k % 2)*640, 210+(k//2)*550; cw, ch = 82, 72
        d.text((ox+287, oy+30), dict(SEP="September", OCT="October", NOV="November", DEC="December", JAN="January", FEB="February")[mn], INK, font("serif", 56), anchor="mm")
        for i, c in enumerate("SMTWTFS"): d.text((ox+cw*i+41, oy+84), c, RED if i == 0 else (120, 112, 100), font("sans", 28), anchor="mm")
        for n in range(1, nd+1):
            i, j = (st+n-1) % 7, (st+n-1)//7; x, y = ox+cw*i, oy+108+ch*j
            d.rectangle((x, y, x+cw, y+ch), outline=(176, 166, 146), width=2)
            d.text((x+10, y+6), str(n), RED if i == 0 else INK, font("serif", 36))
            done = mn in ("SEP", "OCT", "NOV", "DEC") or (mn == "JAN" and n <= 18)
            if done: line(d, (x+12, y+ch-10), (x+cw-10, y+10), PEN, 5, 2, n)
            if (mn, n) in notes: d.ellipse((x+4, y+3, x+cw-4, y+ch-3), outline=PEN, width=5)
        for q, t in [(q, t) for (m, q), t in notes.items() if m == mn]:
            hand(d, (ox+150 if (st+nd-1)//7 == 4 else ox+(190 if mn == "OCT" else 120), oy+108+ch*((st+nd-1)//7+1)-(4 if (st+nd-1)//7 == 4 or mn != "OCT" else 66)), f"{q}: "+t, 44, PEN); break
    save(im, "calendar")
def dial(name, label, n24=False):
    S = 900; im = paper(S, S, (240, 234, 216), 7, 3); d = ImageDraw.Draw(im); c = S/2; N = 24 if n24 else 12
    for r in (430, 396): d.ellipse((c-r, c-r, c+r, c+r), outline=INK, width=4)
    for i in range(N*5 if not n24 else 96):
        M = N*5 if not n24 else 96; a = 2*math.pi*i/M; big = i % (M//N) == 0; r0 = 396-(0 if not big else 26)
        d.line((c+r0*math.sin(a), c-r0*math.cos(a), c+430*math.sin(a), c-430*math.cos(a)), INK, 10 if big else 4)
    for i in range(1, N+1):
        a = 2*math.pi*i/N; r = 325 if n24 else 312; d.text((c+r*math.sin(a), c-r*math.cos(a)), str(i), INK, font("serif", 62 if n24 else 104, 600), anchor="mm")
    d.text((c, c+120), label, INK, font("sans", 40), anchor="mm"); save(im, "dial_"+name)
TXT = ("The harbour fair opened on Saturday in fine weather and closed on Sunday in worse. Attendance was good and the brass band was heard as far as the lighthouse, whose keeper has written to us about it. "
 "Growers report the best lemon crop in eleven years and expect prices to fall by the spring. The ferry will run on alternate days while the new boiler is fitted. Passengers are asked to bring something to read. "
 "The library has received a gift of four hundred volumes, chiefly concerning bees. A cat answering to no name in particular has been found at the post office and is being paid in fish. "
 "The long survey in the south continues. A message received last month reports all well, snow, and no further news. ").split()
def newspaper():
    W, Hh = 1500, 2200; im = paper(W, Hh, (214, 204, 178), 9, 8); d = ImageDraw.Draw(im); K = (52, 48, 44)
    d.text((W/2, 110), "The Evening Tide", K, font("serif", 170, 700), anchor="mm"); d.line((60, 210, 1440, 210), K, 4); d.line((60, 262, 1440, 262), K, 4)
    d.text((70, 218), "No. 8,114", K, font("serif", 34)); d.text((1430, 218), "Price three pence", K, font("serif", 34), anchor="ra")
    f = font("serif", 27); i = 0; heads = {0: ("LEMON CROP", "BEST IN YEARS"), 1: ("FAIR BLOWN", "OUT TO SEA"), 2: ("FERRY LATE,", "THEN LATER"), 3: ("SURVEY WELL;", "SNOW CONTINUES")}
    for c in range(4):
        x = 70+c*345; y = 290
        for t in heads[c]: d.text((x+155, y+26), t, K, font("serif", 32, 700), anchor="mm"); y += 44
        y += 12
        while y < Hh-80:
            if c in (0, 2) and 900 < y < 940 or c == 1 and 1500 < y < 1540:
                d.rectangle((x, y, x+310, y+230), outline=K, width=5); d.text((x+155, y+70), {0: "TEA", 1: "BOOTS", 2: "ROPE"}[c], K, font("serif", 92, 700), anchor="mm"); d.text((x+155, y+160), "of all kinds", K, font("ital", 44), anchor="mm"); y += 252
            l = TXT[i % len(TXT)]; i += 1
            while d.textlength(l+" "+TXT[i % len(TXT)], f) < 312: l += " "+TXT[i % len(TXT)]; i += 1
            d.text((x, y), l, K, f); y += 31
        if c: d.line((x-18, 290, x-18, Hh-80), K, 2)
    save(im, "newspaper")
def music():
    im = paper(1700, 1150, (238, 230, 206), 11); d = ImageDraw.Draw(im); r = random.Random(4); K = INK
    hand(d, (425, 26), "Slow air for a tilting floor", 70, PEN, anchor="ma")
    for pg in (0, 1):
        for st in range(7 if pg else 6):
            x0, y0 = 70+pg*850, (110 if pg else 180)+st*142
            for k in range(5): d.line((x0, y0+k*13, x0+720, y0+k*13), K, 2)
            hand(d, (x0+4, y0-24), "&", 88, K, 700)
            for b in range(1, 5): d.line((x0+b*180, y0, x0+b*180, y0+52), K, 3)
            if pg and st == 5: continue
            if pg and st == 6: hand(d, (x0+150, y0+48), "(finish this)", 56, PENCIL); continue
            p = 4
            for b in range(4):
                for q in range(r.choice((2, 3, 3, 4))):
                    n = 3; p = max(0, min(8, p+r.choice((-2, -1, -1, 1, 1, 2)))); x = x0+(70 if b == 0 else 24)+b*180+q*(28 if b == 0 else 38); y = y0+52-p*6.5
                    d.ellipse((x-9, y-7, x+9, y+7), fill=K); up = p < 4
                    d.line((x+8, y, x+8, y-44) if up else (x-8, y, x-8, y+44), K, 3)
    line(d, (1100, 250), (1180, 262), RED, 4); hand(d, (1190, 232), "slower", 46, RED); hand(d, (330, 430), "deck tilts here", 44, PENCIL)
    d.line((850, 0, 850, 1150), (196, 184, 156), 5); save(im, "sheet_music")
LET = {"a": "My sister,\non the hill", "b": "The keeper\nof the lighthouse", "c": "Whoever has\nmy bicycle", "d": "The library\n(re: bees)", "e": "You,\nwhen I'm back"}
def envelopes():
    for k, t in LET.items():
        im = paper(900, 600, {"a": (236, 228, 206), "b": (206, 214, 214), "c": (232, 222, 190), "d": (226, 216, 196), "e": (240, 236, 222)}[k], ord(k)); d = ImageDraw.Draw(im)
        for i, l in enumerate(t.split("\n")): hand(d, (250+40*i, 250+96*i), l, 96, PEN)
        d.rectangle((740, 50, 850, 180), outline=(170, 160, 140), width=3); save(im, "envelope_"+k)
def finds():
    # coffee rings, treated as a problem
    im = paper(1000, 720, (240, 234, 214), 21); o = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(o); r = random.Random(3)
    # Johnson's theorem, so it is true: three equal circles through one point P; their other three crossings lie on a fourth equal circle.
    P = (430, 380); R = 165; C = [(P[0]+R*math.cos(q), P[1]+R*math.sin(q), R) for q in (3.35, 5.75, 1.25)]
    for x, y, R in C:
        for a in range(0, 360, 2):
            w = 5+4*math.sin(math.radians(a*2+x))+r.random()*2; q = math.radians(a); d.ellipse((x+R*math.cos(q)-w, y+R*math.sin(q)-w, x+R*math.cos(q)+w, y+R*math.sin(q)+w), fill=(112, 66, 30, 120))
    im = Image.alpha_composite(im.convert("RGBA"), o.filter(ImageFilter.GaussianBlur(1.6))).convert("RGB"); d = ImageDraw.Draw(im)
    X = [(C[i][0]+C[j][0]-P[0], C[i][1]+C[j][1]-P[1]) for i, j in ((0, 1), (1, 2), (2, 0))]; O = tuple(sum(c[k] for c in C)-2*P[k] for k in (0, 1))
    d.ellipse((O[0]-R, O[1]-R, O[0]+R, O[1]+R), outline=PENCIL, width=4)
    for (x, y), n in zip(X+[P], "ABCP"): d.ellipse((x-7, y-7, x+7, y+7), fill=PENCIL); hand(d, (x+12, y-44), n, 50, PENCIL, 600)
    hand(d, (40, 20), "Three cups, one mug, all through P.", 52, PENCIL); hand(d, (650, 250), "then A, B, C", 50, PENCIL); hand(d, (650, 306), "lie on a fourth", 50, PENCIL); hand(d, (650, 362), "the same size!", 50, PENCIL); hand(d, (600, 620), "q.e.d. (more coffee)", 50, PENCIL); save(im, "coffee_rings")
    # tilt plate: the plumb bob's wanderings
    im = paper(1000, 1000, (238, 232, 212), 22); d = ImageDraw.Draw(im)
    for R in (110, 220, 330, 440): d.ellipse((500-R, 500-R, 500+R, 500+R), outline=(120, 116, 110), width=3); hand(d, (505+R*.7, 470-R*.7), f"{R//110}°", 46, PENCIL)
    d.line((40, 500, 960, 500), (120, 116, 110), 2); d.line((500, 40, 500, 960), (120, 116, 110), 2); x = y = 0; p = None
    for i in range(70):
        x = x*.86+r.gauss(0, 48); y = y*.86+r.gauss(0, 30); q = (500+x, 500+y)
        if p: d.line((*p, *q), (150, 148, 146), 2)
        d.ellipse((q[0]-5, q[1]-5, q[0]+5, q[1]+5), fill=PENCIL); p = q
    d.ellipse((846, 250, 860, 264), fill=RED); hand(d, (720, 262), "the big one", 50, RED); hand(d, (60, 50), "where down was", 64, PEN); save(im, "tilt_plate")
    # strips: pencil stubs, stones, darts log, tree ruler, tags
    im = paper(1400, 300, (232, 222, 196), 23); d = ImageDraw.Draw(im)
    for i, t in enumerate("Sep 2|Sep 21|Oct 8|Oct 30|Nov 14|Dec 3|Dec 22|Jan 9".split("|")): hand(d, (60+165*i, 214), t, 44, PENCIL)
    save(im, "pencil_card")
    im = paper(1400, 260, (232, 222, 196), 24); d = ImageDraw.Draw(im)
    for i, t in enumerate("61 04 S|67 31 S|70 12 S|74 48 S|78 20 S".split("|")): d.text((140+280*i, 190), t, INK, font("sans", 40), anchor="mm")
    hand(d, (1130, 20), "best skimmer", 40, PENCIL); save(im, "stone_card")
    im = paper(600, 820, (240, 234, 214), 25); d = ImageDraw.Draw(im); hand(d, (40, 30), "Darts, long gallery", 64, PEN)
    for i, t in enumerate(["I     6.2 m", "II    9.8", "III   4.1 (lamp)", "IV   14.35", "V    14.40 !", "VI   11.0", "VII  not found"]): hand(d, (50, 140+84*i), t, 60, PENCIL)
    line(d, (50, 542), (330, 548), RED, 5); save(im, "dart_log")
    im = paper(120, 1600, (226, 196, 140), 26); d = ImageDraw.Draw(im)
    for i in range(81): d.line((0, 1600-i*20, 50 if i % 5 == 0 else 26, 1600-i*20), INK, 4 if i % 5 == 0 else 2)
    for y, t in tuple((529+o, t) for o, t in ((196, "Sep"), (150, "Oct"), (102, "Nov"), (48, "Dec"), (0, "Jan"))): d.line((0, y, 120, y), RED, 5); hand(d, (52, y-46), t, 44, PEN)
    save(im, "tree_ruler")
    im = paper(700, 520, (232, 222, 196), 31); d = ImageDraw.Draw(im); hand(d, (40, 26), "Seen from this window", 62, PEN)
    for i, (a, b) in enumerate((("ships", "0"), ("birds", "1 (lost?)"), ("suns", "0, resting"), ("clouds shaped", ""), ("   like coasts", "212"))): hand(d, (50, 130+72*i), a, 56, PENCIL); hand(d, (390, 130+72*i), b, 56, PENCIL)
    save(im, "sightings")
    im = paper(400, 260, (238, 230, 204), 27); d = ImageDraw.Draw(im); hand(d, (30, 20), "4 lemons.", 80, PEN); hand(d, (30, 120), "1 is for", 62, PEN); hand(d, (30, 180), "the first visitor", 58, PEN); save(im, "lemon_tag")
    S = 1024; yy, xx = np.mgrid[:S, :S]-S/2; R = np.hypot(xx, yy)/(S/2); g = 20+6*np.sin(R*520)+4*np.sin(R*90); a = np.arctan2(yy, xx); g += 26*np.abs(np.cos(a))**24*(R > .36)
    g[np.abs((R*24) % 6-.1) < .06] = 9; im = np.stack([g]*3, -1); lab = R < .33; im[lab] = (146, 60, 42); im = Image.fromarray(im.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im)
    d.ellipse((512-150, 512-150, 512+150, 512+150), outline=(226, 206, 160), width=3); d.text((512, 430), "WALTZES", (230, 212, 168), font("serif", 58, 700), anchor="mm"); d.text((512, 600), "side two", (230, 212, 168), font("ital", 44), anchor="mm"); save(im, "record")
for n in MSG: radiogram(n)
pad(); calendar(); dial("ship", "SHIP"); dial("home", "HOME"); dial("stars", "THE STARS", True); newspaper(); music(); envelopes(); finds()
