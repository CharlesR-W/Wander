"""Draws every piece of lettering for props/stores and packs it into art/{ink,paper_art,dial_lit}.png + uv.json.
ink = transparent (stencils, chalk); paper_art = opaque matte; dial_lit = opaque, glows (instrument faces).
Generated pictures (tin labels, record sleeves, chart) are cut from art/*_src.png."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
from kit import OUT
ROOT = os.path.abspath(OUT + "/../../../.."); FD = ROOT + "/assets/shared/fonts/"
rng = np.random.default_rng(3); PAGES = {"ink": {}, "paper_art": {}, "dial_lit": {}}
def font(k, s):
    f = ImageFont.truetype(FD + {"hand": "Caveat.ttf", "sans": "IBMPlexSansCondensed-SemiBold.ttf", "serif": "EBGaramond.ttf", "ital": "EBGaramond-Italic.ttf"}[k], int(s))
    if k == "hand": f.set_variation_by_axes([620])
    return f
PAPER = (232, 224, 202); INKC = (38, 37, 40); PEN = (52, 52, 60); RED = (150, 44, 36)
def noise(w, h, c):
    a = rng.random((max(2, h // c), max(2, w // c))) * 255
    return np.asarray(Image.fromarray(a.astype("uint8")).resize((w, h), Image.BICUBIC)).astype(float) / 255
def put(page, name, im): PAGES[page][name] = im
def chalk(w, h, draw, name, soft=.55):
    """draw(d) paints white on black; becomes dusty chalk"""
    m = Image.new("L", (w, h), 0); draw(ImageDraw.Draw(m)); a = np.asarray(m.filter(ImageFilter.GaussianBlur(.8))).astype(float) / 255
    dust = np.asarray(m.filter(ImageFilter.GaussianBlur(9))).astype(float) / 255
    a = a * (1 - soft * (noise(w, h, 2) > .62)) * (.75 + .25 * noise(w, h, 40)) * .93 + dust * .06
    put("ink", name, Image.merge("RGBA", [Image.new("L", (w, h), v) for v in (238, 236, 226)] + [Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8"))]))
def stencil(name, lines, size=90, col=(34, 32, 30), extra=None):
    """lines of stencilled capitals, each (text, scale)"""
    fs = [font("sans", size * s) for _, s in lines]; track = lambda f: f.size * .07
    wid = [sum(f.getlength(c) + track(f) for c in t) for (t, _), f in zip(lines, fs)]
    W = int(max(wid) + size * .6 + (extra or 0)); H = int(sum(f.size * 1.08 for f in fs) + size * .4); m = Image.new("L", (W, H), 0); y = size * .1
    for (t, _), f, w in zip(lines, fs, wid):
        x = (W - w) / 2
        for c in t:
            g = Image.new("L", (int(f.size * 1.1), int(f.size * 1.3)), 0); gd = ImageDraw.Draw(g); gd.text((4, 0), c, 255, f)
            if c in "ABDOPQR0468960SCGU&3":
                cx = 4 + f.getlength(c) / 2; b = f.size * .028; gd.rectangle((cx - b, 0, cx + b, g.size[1]), fill=0)
            m.paste(255, (int(x), int(y)), g); x += f.getlength(c) + track(f)
        y += f.size * 1.08
    a = np.asarray(m.filter(ImageFilter.GaussianBlur(1))).astype(float) / 255 * (.62 + .36 * noise(W, H, 5)) * (.8 + .2 * noise(W, H, 60))
    put("ink", name, Image.merge("RGBA", [Image.new("L", (W, H), v) for v in col] + [Image.fromarray((a * 255).astype("uint8"))]))
def tally(d, x, y, n, h, w=5, gap=None, fill=255):
    gap = gap or h * .2
    for k in range(n):
        g, i = divmod(k, 5); x0 = x + g * gap * 6.2
        if i < 4: d.line((x0 + i * gap + rng.uniform(-3, 3), y + rng.uniform(-3, 3), x0 + i * gap + rng.uniform(-4, 4), y + h + rng.uniform(-4, 4)), fill, w)
        else: d.line((x0 - gap * .7, y + h * .82, x0 + gap * 3.7, y + h * .2), fill, w)
    return x + math.ceil(n / 5) * gap * 6.2
def paper(w, h, tone=PAPER, grain=.05):
    n = (1 - grain + grain * noise(w, h, 3) + .05 * (noise(w, h, 90) - .5))[..., None]; return Image.fromarray(np.clip(np.array(tone) * n, 0, 255).astype("uint8"))
def label(name, text, w=420, h=120, size=None, f="sans", col=INKC, tone=PAPER, border=True, page="paper_art"):
    im = paper(w, h, tone); d = ImageDraw.Draw(im); ls = text.split("\n"); s = size or h * .62 / len(ls)
    while max(font(f, s).getlength(t) for t in ls) > w * .88: s *= .95
    if border: d.rectangle((7, 7, w - 8, h - 8), outline=col, width=3)
    for i, t in enumerate(ls): d.text((w / 2, h / 2 + (i - (len(ls) - 1) / 2) * s * 1.12), t, col, font(f, s), anchor="mm")
    put(page, name, im)
def table(w, h, x0, cols, heads, rows, top, pitch, fs, title=None, ink=PEN):
    """a ruled ledger sheet; cols = left edges in px; rows = lists, a leading '!' = red pencil"""
    im = paper(w, h); d = ImageDraw.Draw(im)
    y = top
    while y < h - 60: d.line((x0, y, w - 60, y), (150, 166, 176), 2); y += pitch
    for c in cols[1:]: d.line((c - 14, top - pitch, c - 14, h - 60), (196, 132, 122), 2)
    d.line((x0, top - pitch, w - 60, top - pitch), (90, 80, 80), 4)
    if title: d.text((x0, top - pitch * 1.25), title, INKC, font("serif", fs * .95), anchor="ls")
    for c, t in zip(cols, heads): d.text((c, top - pitch * .3), t, INKC, font("sans", fs * .5), anchor="ls")
    for i, r in enumerate(rows):
        for c, t in zip(cols, r):
            co = ink
            if t.startswith("!"): t, co = t[1:], RED
            d.text((c + rng.uniform(-3, 3), top + pitch * (i + .84) + rng.uniform(-2, 2)), t, co, font("hand", fs), anchor="ls")
    return im
def dial(name, title, a0, a1, labels, minor=5, page="dial_lit", needle=None, sub="", S=640, tone=(236, 226, 196), ink=(26, 28, 30), ring=True):
    """round face: labels spread a0..a1 degrees clockwise from the top"""
    im = Image.new("RGB", (S * 2, S * 2), tone); d = ImageDraw.Draw(im); c = S; R = S * .93
    p = lambda a, r: (c + r * math.sin(math.radians(a)), c - r * math.cos(math.radians(a))); n = len(labels) - 1
    for i in range(n * minor + 1):
        a = a0 + (a1 - a0) * i / (n * minor); big = i % minor == 0; d.line((*p(a, R), *p(a, R * (.84 if big else .91))), ink, 12 if big else 5)
        if big: d.text(p(a, R * .69), labels[i // minor], ink, font("sans", S * .17), anchor="mm")
    if ring: d.arc((c - R, c - R, c + R, c + R), a0 - 90, a1 - 90, ink, 6)
    d.text((c, c + S * .33), title, ink, font("sans", S * .105), anchor="mm")
    if sub: d.text((c, c + S * .47), sub, ink, font("sans", S * .075), anchor="mm")
    if needle is not None:
        a = a0 + (a1 - a0) * needle; d.polygon([p(a, R * .88), p(a + 90, S * .035), p(a + 180, S * .22), p(a - 90, S * .035)], fill=(20, 20, 22)); d.ellipse((c - 34, c - 34, c + 34, c + 34), fill=(60, 52, 40))
    put(page, name, im.resize((S, S), Image.LANCZOS))

# =================================================================== stores
TINS = "peaches tomatoes peas milk cocoa beef sardines oatmeal marmalade soup butter syrup".split()
def cut(src, cols, rows, names, size):
    p = f"{OUT}/art/{src}.png"
    if not os.path.exists(p): return
    im = Image.open(p).convert("RGB"); W, H = im.size
    for k, n in enumerate(names):
        i, j = k % cols, k // cols; m = 4
        t = im.crop((int(W * i / cols) + m, int(H * j / rows) + m, int(W * (i + 1) / cols) - m, int(H * (j + 1) / rows) - m)).resize(size, Image.LANCZOS)
        put("paper_art", n, ImageEnhance.Color(t).enhance(.9))
LEDGER = [  # article, laid in, used, left, lasts to (day 117; rates are used / 117)
    ("Coffee, green", "60 kg", "29¼", "30¾", "!240"), ("Flour", "90 kg", "35", "55", "300"), ("Oatmeal", "48 tins", "16", "32", "351"),
    ("Tomatoes", "72", "26", "46", "324"), ("Green peas", "48", "13", "35", "432"), ("Pea soup", "72", "31", "41", "271"), ("Corned beef", "60", "22", "38", "319"),
    ("Sardines", "96", "24", "72", "468"), ("Butter", "48", "13", "35", "432"), ("Marmalade", "24", "9", "15", "312"), ("Peaches", "60", "39", "21", "180"),
    ("Cond. milk", "80", "4", "76", "2340"), ("Chocolate", "40 bars", "29", "11", "!161"), ("Whisky", "6 btl", "1½", "4½", "468"), ("Valves", "144", "17", "127", "991")]
def stores():
    cut("labels_src", 4, 3, TINS, (512, 454)); cut("sleeves_src", 3, 2, [f"sleeve{k}" for k in range(6)], (512, 512))
    for n, l in {"s_prov": [("PROVISIONS", 1), ("24 TINS  KEEP DRY", .5)], "s_books": [("BOOKS", 1.3), ("HEAVY", .6)], "s_books2": [("BOOKS", 1.3), ("ALSO HEAVY", .6)],
                 "s_valves": [("VALVES", 1.1), ("GLASS  WITH CARE", .5)], "s_paper": [("CHART PAPER", .9), ("48 ROLLS", .6)], "s_soap": [("SOAP & MATCHES", .8)], "s_lamps": [("LAMPS", 1), ("110 V  60 W", .55)],
                 "s_inst": [("INSTRUMENT", .9), ("PARTS", .9)], "s_misc": [("SUNDRIES", 1), ("NOT BEFORE MIDWINTER", .5)], "s_ink": [("INK & CHALK", .9)], "s_coffee": [("COFFEE", 1.5), ("GREEN  15 KG", .7)],
                 "s_flour": [("STRONG FLOUR", 1), ("30 KG", .9)], "s_oil": [("LAMP OIL", 1)], "s_oil2": [("GEAR OIL", 1)], "s_oil3": [("PARAFFIN", 1)], "s_water": [("FRESH WATER", 1), ("800 LITRES", .6)], "s_gross": [("GROSS 31 KG", .6)], "s_num7": [("7", 1.6)], "s_num12": [("12", 1.6)], "s_num3": [("3", 1.6)]}.items():
        stencil(n, l)
    def arrows(d):
        for x in (60, 190): d.polygon([(x, 20), (x + 52, 90), (x + 18, 90), (x + 18, 210), (x - 18, 210), (x - 18, 90), (x - 52, 90)], fill=255)
        d.rectangle((8, 225, 242, 240), fill=255)
    chalk(252, 250, arrows, "up"); u = PAGES["ink"]["up"]; PAGES["ink"]["up"] = Image.merge("RGBA", [Image.new("L", u.size, 34)] * 3 + [u.split()[3]])
    def glass(d): d.polygon([(40, 20), (210, 20), (150, 130), (150, 200), (195, 228), (55, 228), (100, 200), (100, 130)], fill=255); d.line((120, 20, 105, 60, 130, 80), 0, 8)
    chalk(250, 250, glass, "fragile"); u = PAGES["ink"]["fragile"]; PAGES["ink"]["fragile"] = Image.merge("RGBA", [Image.new("L", u.size, 34)] * 3 + [u.split()[3]])
    for k, n in enumerate((7, 13, 18, 23, 31)): chalk(620, 190, lambda d: tally(d, 30, 30, n, 120, 8, 15), f"t{n}")
    chalk(560, 200, lambda d: d.text((20, 10), "empty", 255, font("hand", 150)), "c_empty")
    chalk(900, 200, lambda d: d.text((20, 10), "opened day 61. sorry.", 255, font("hand", 115)), "c_sorry")
    chalk(760, 180, lambda d: d.text((20, 10), "next, day 121", 255, font("hand", 120)), "c_next")
    def marks(d):
        for k in range(8):
            y = 30 + k * 120; d.line((10, y, 110, y), 255, 6); d.text((125, y), ("800 700 600 500 400 300 200 100".split())[k], 255, font("hand", 76), anchor="lm")
        d.line((0, 30 + 2.65 * 120, 300, 30 + 2.65 * 120), 255, 9); d.text((300, 30 + 2.65 * 120), "day 117", 255, font("hand", 84), anchor="lm")
    chalk(540, 920, marks, "c_water")
    L = table(1500, 1100, 70, [70, 560, 800, 980, 1180], ["ARTICLE", "LAID IN", "USED", "LEFT", "LASTS TO DAY"], LEDGER, 210, 55, 54, "STORES.   Day 117"); put("paper_art", "ledgerL", L)
    R = paper(1500, 1100); d = ImageDraw.Draw(R)
    for y in range(210, 1040, 55): d.line((70, y, 1430, y), (150, 166, 176), 2)
    for i, (t, c) in enumerate([("Coffee runs out 60 days before the flour does.", PEN), ("Flour is not what I am here for.", PEN), ("", PEN), ("   30¾ kg ÷ 183 days  =  0.168 kg a day", PEN), ("   at present:  0.250", PEN), ("   i.e. I should drink two thirds of what I drink.", PEN), ("No.", RED), ("", PEN),
                                ("Peaches: every third day, no exceptions. Kept so far.", PEN), ("Milk: 80 laid in, 76 left. I take it black.", PEN), ("Who ordered the milk?   (I did.)", PEN), ("Chocolate crate to be nailed shut again. Day 117.", PEN)]):
        d.text((90, 200 + 55 * i + 46), t, c, font("hand", 56), anchor="ls")
    d.line((84, 200 + 55 * 6 + 58, 180, 200 + 55 * 6 + 54), RED, 5); put("paper_art", "ledgerR", R)
    for n, t in {"tag_in": "into the Sun\nday 109", "tag_rope": "manila\n40 m", "tag_cab1": "7-core\n60 m", "tag_cab2": "screened\n25 m", "tag_cab3": "single\n110 m", "tag_dead": "spent", "tag_cab4": "earth\n30 m"}.items(): label(n, t, 260, 170, f="hand", col=PEN, tone=(214, 190, 142), border=False)
    for k, t in enumerate("FUSES;BELTS 5 mm;BELTS 8 mm;LAMPS;SPRINGS;WASHERS;SCREWS 4 BA;SCREWS 2 BA;PEN NIBS;CHART PENS;TERMINALS;SOLDER;RESISTORS;CONDENSERS;VALVE BASES;CRYSTALS;STRING;SHORT STRING;WICKS;KEYS, UNKNOWN;BRUSHES;CORKS;TAPE;GRAPHITE;ROSIN;HINGES;HOOKS;LENSES, ODD;CHALK, WHITE;CHALK, RED".split(";")): label(f"dr{k}", t, 340, 96)
    for k in range(10): label(f"wk{k}", f"DAYS {k * 30 + 1}-{k * 30 + 30}", 420, 72, border=False)
    label("choc", "PLAIN CHOCOLATE\n200 g", 512, 256, f="serif", col=(226, 204, 150), tone=(74, 40, 34)); label("whisky", "MALT WHISKY\nfifteen years old", 420, 420, f="serif", size=54)
    label("roast", "LIGHT 11 min\nMEDIUM 13 min\nRIGHT 14½ min", 420, 300, f="hand", col=PEN, border=False, size=78); label("straw_tag", "PACKED BY HAND\nUNPACK LIKEWISE", 420, 170)
    label("p_cistern", "DRINKING WATER", 512, 110, tone=(226, 220, 200))
# =================================================================== exercise room
def gym():
    def board(d):
        f = lambda s: font("hand", s); d.text((60, 30), "Daily", 255, f(150)); d.text((1400, 60), "day 117", 255, f(120))
        for i, (t, n) in enumerate((("1st month", 30), ("2nd", 30), ("3rd", 30), ("4th", 27))):
            y = 230 + i * 150; d.text((60, y), t, 255, f(92)); tally(d, 420, y + 5, n, 96, 7, 22)
        d.line((50, 850, 1950, 850), 255, 6)
        for i, (a, b) in enumerate((("rowed, 5 km a day", "585 km"), ("once round the Halo", "0.905 km"), ("so, times round", "646"))): d.text((60, 880 + i * 105), a, 255, f(98)); d.text((880, 880 + i * 105), b, 255, f(98))
        d.ellipse((1330, 890, 1830, 1190), outline=255, width=8); d.ellipse((1540, 1015, 1620, 1065), outline=255, width=6); d.line((1830, 1040, 1800, 1000), 255, 7); d.line((1830, 1040, 1862, 998), 255, 7); d.line((880, 1180, 1030, 1180), 255, 7)
    chalk(2000, 1250, board, "gymboard", .5)
    for n, t in {"kg5": "5", "kg8": "8", "kg12": "12"}.items(): stencil("i_" + n, [(t, 1)], 110, (206, 200, 184))
    dial("strokes", "STROKES", -150, 150, "0 2 4 6 8 10".split(), 5, "paper_art", .62, "x 100", 420); label("clubs", "CLUBS  1 kg", 340, 90)
# =================================================================== helm
LOG = [("00.00", "071", "58 NE", "2 410", "Rain. All three loops quiet."), ("02.14", "071", "61", "2 410", "Strike on the Middle. Lamps dipped."), ("04.00", "071", "55", "2 380", "Ghost range abeam to port, 6 km."),
       ("06.10", "074", "52 NE", "2 400", "Brought her round 3° to run along it."), ("08.00", "074", "54", "2 420", "Coffee. Nothing to do; did it thoroughly."), ("11.30", "074", "63", "2 450", "Halo turned 12° for the long section."),
       ("14.00", "074", "66", "2 440", "Ice on the lower panes, gone by 15.00."), ("17.20", "074", "59", "2 430", "Second summit, higher than yesterday's."), ("20.00", "074", "57", "2 410", "Supper here. Sat and watched."), ("21.45", "074", "57", "2 410", "Still watching.")]
def helm():
    put("paper_art", "logL", table(1500, 1050, 70, [70, 240, 380, 560, 740], ["TIME", "COURSE", "WIND kn", "HEIGHT m", "REMARKS"], [list(r) for r in LOG], 210, 76, 52, "FLIGHT LOG.   Day 116"))
    put("paper_art", "logR", table(1500, 1050, 70, [70, 240, 380, 560, 740], ["TIME", "COURSE", "WIND kn", "HEIGHT m", "REMARKS"], [["00.00", "072", "60 NE", "2 400", "Rain."], ["04.00", "072", "62", "2 420", "Rain."], ["07.30", "072", "58", "2 410", "Rain, but a better sort."]], 210, 76, 52, "FLIGHT LOG.   Day 117"))
    p = f"{OUT}/art/chart_src.png"
    if os.path.exists(p): put("paper_art", "chart", Image.open(p).convert("RGB").resize((1800, 1200), Image.LANCZOS))
    dial("d_air", "AIR SPEED", -140, 140, "0 40 80 120 160 200".split(), 4, sub="knots"); dial("d_height", "HEIGHT", -150, 150, "0 1 2 3 4 5 6".split(), 5, sub="km"); dial("d_halo", "HALO ANGLE", -120, 120, "30 20 10 0 10 20 30".split(), 5, sub="degrees")
    dial("d_wind", "WIND ON THE GLASS", -140, 140, "0 20 40 60 80 100".split(), 4, sub="knots"); dial("d_amp", "LOOP CURRENT", -60, 60, "0 2 4 6 8 10".split(), 5, sub="kiloamperes x 1400 turns")
    # compass card
    S = 1400; im = Image.new("RGB", (S, S), (238, 228, 198)); d = ImageDraw.Draw(im); c = S / 2; q = lambda a, r: (c + r * math.sin(math.radians(a)), c - r * math.cos(math.radians(a)))
    for a in range(360): d.line((*q(a, 690), *q(a, 640 if a % 10 == 0 else 662 if a % 5 == 0 else 674)), (26, 28, 30), 5 if a % 5 == 0 else 3)
    for a in range(0, 360, 10): 
        t = Image.new("L", (120, 60), 0); ImageDraw.Draw(t).text((60, 30), str(a), 255, font("sans", 46), anchor="mm"); t = t.rotate(-a, expand=True, resample=Image.BICUBIC); x, y = q(a, 600); im.paste((26, 28, 30), (int(x - t.size[0] / 2), int(y - t.size[1] / 2)), t)
    for k, (L, w) in enumerate(((250, 40), (340, 54), (440, 72))):
        for a in {0: range(22, 360, 45), 1: range(45, 360, 90), 2: range(0, 360, 90)}[k]:
            a += .5 if k == 0 else 0
            for s in (-1, 1): d.polygon([(c, c), q(a, L), q(a + s * 45 * (.5 if k == 0 else 1), w * 1.25)], fill=(30, 34, 36) if s > 0 else (206, 190, 150), outline=(30, 34, 36))
    for a, t in ((0, "N"), (90, "E"), (180, "S"), (270, "W")):
        g = Image.new("L", (140, 140), 0); ImageDraw.Draw(g).text((70, 70), t, 255, font("serif", 120), anchor="mm"); g = g.rotate(-a, resample=Image.BICUBIC); x, y = q(a, 510); im.paste(RED if t == "N" else (26, 28, 30), (int(x - 70), int(y - 70)), g)
    put("dial_lit", "card", im)
    # attitude ball face: pale above, dark below
    im = Image.new("RGB", (900, 900), (228, 220, 192)); d = ImageDraw.Draw(im); d.rectangle((0, 450, 900, 900), fill=(52, 64, 56)); d.line((0, 450, 900, 450), (20, 22, 24), 10)
    for k in range(1, 5):
        for s in (-1, 1):
            y = 450 - s * k * 80; w = 170 if k % 2 == 0 else 90; co = (26, 28, 30) if s > 0 else (228, 220, 192); d.line((450 - w, y, 450 + w, y), co, 7)
            if k % 2 == 0: d.text((450 + w + 45, y), str(k * 5), co, font("sans", 48), anchor="mm"); d.text((450 - w - 45, y), str(k * 5), co, font("sans", 48), anchor="mm")
    put("dial_lit", "horizon", im)
    # clinometer arc plate, +-40 degrees about straight down
    im = Image.new("RGB", (1400, 700), (236, 226, 196)); d = ImageDraw.Draw(im); q = lambda a, r: (700 + r * math.sin(math.radians(a)), -150 + r * math.cos(math.radians(a)))
    for a in range(-40, 41): d.line((*q(a, 770), *q(a, 690 if a % 10 == 0 else 725 if a % 5 == 0 else 742)), (26, 28, 30), 7 if a % 5 == 0 else 4)
    for a in range(-40, 41, 10): d.text(q(a, 640), str(abs(a)), (26, 28, 30), font("sans", 58), anchor="mm")
    d.text((700, 180), "DEGREES FROM LEVEL", (26, 28, 30), font("sans", 42), anchor="mm"); d.text((500, 330), "NOSE UP", (26, 28, 30), font("sans", 42), anchor="mm"); d.text((900, 330), "NOSE DOWN", (26, 28, 30), font("sans", 42), anchor="mm"); put("dial_lit", "clino", im)
    br = (176, 148, 96)
    for n, t in {"pl_halo": "HALO", "pl_trim": "TRIM", "pl_drive": "DRIVE", "pl_sun": "SUN", "pl_deck": "DECK", "pl_hold": "HOLD", "pl_helm": "HELM", "pl_easy": "AHEAD    EASY    HOLD    EASY    ASTERN"}.items(): label(n, t, 1100 if n == "pl_easy" else 340, 100, tone=br)
    label("kettle", "leave open:\nkettle", 360, 200, f="hand", col=PEN, tone=(226, 214, 180), border=False)
    label("auto", "She steers herself.\nDo not help.", 560, 300, f="hand", col=PEN, tone=(236, 230, 212), border=False)
    # barograph week sheet with a pen trace
    im = paper(1800, 560, (236, 230, 212)); d = ImageDraw.Draw(im)
    for k in range(57): d.line((k * 32, 40, k * 32, 520), (120, 150, 130), 4 if k % 8 == 0 else 1)
    for k in range(17): d.line((0, 40 + k * 30, 1800, 40 + k * 30), (120, 150, 130), 3 if k % 4 == 0 else 1)
    for k, t in enumerate("MON TUE WED THU FRI SAT SUN".split()): d.text((k * 256 + 128, 20), t, (60, 90, 70), font("sans", 30), anchor="mm")
    x = np.arange(0, 1290, 4); y = 200 + 90 * np.sin(x / 210) + 60 * np.sin(x / 97 + 1) + np.cumsum(rng.normal(0, 1.5, len(x))); y += 110 * np.exp(-((x - 760) / 40.) ** 2); d.line(list(zip(x, y)), (44, 38, 110), 5); put("paper_art", "baro", im)

def pack():
    uv = {}
    for pg, items in PAGES.items():
        W = 4096; pad = 8; x = y = rowh = 0; pos = {}
        for n, im in sorted(items.items(), key=lambda t: -t[1].size[1]):
            w, h = im.size[0] + pad * 2, im.size[1] + pad * 2
            if x + w > W: x, y, rowh = 0, y + rowh, 0
            pos[n] = (x + pad, y + pad); x += w; rowh = max(rowh, h)
        H = (y + rowh + 15) // 16 * 16
        A = Image.new("RGBA" if pg == "ink" else "RGB", (W, H), (0, 0, 0, 0) if pg == "ink" else PAPER)
        for n, im in items.items():
            (px, py), (w, h) = pos[n], im.size
            if pg != "ink": A.paste(im.resize((w + pad, h + pad)), (px - pad // 2, py - pad // 2))
            A.paste(im, (px, py)); uv[n] = (pg, (px + 1) / W, (py + 1) / H, (px + w - 1) / W, (py + h - 1) / H, w / h)
        A.save(f"{OUT}/gen/.{pg}.tmp", "PNG"); os.replace(f"{OUT}/gen/.{pg}.tmp", f"{OUT}/art/{pg}.png"); print(pg, W, H, len(items))
    json.dump(uv, open(f"{OUT}/gen/uv.json", "w"))
if __name__ == "__main__": stores(); gym(); helm(); pack()
