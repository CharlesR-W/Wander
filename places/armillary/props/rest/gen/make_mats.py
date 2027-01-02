"""Textures (tex/*) and materials for the rest/coffee/kitchen props. Run from the repo root:
uv run --with numpy --with pillow places/armillary/props/rest/gen/make_mats.py"""
import math, pathlib, shutil, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
H = pathlib.Path(__file__).resolve().parents[1]; T = H / "tex"; M = H / "materials"; R = "res://places/armillary/props/rest/"
FONTS = pathlib.Path("assets/shared/fonts"); ART = pathlib.Path("places/arm-props-rest/art"); rng = np.random.default_rng(5)
CAV, SERIF, ITAL, SANS = "Caveat.ttf", "GentiumBookPlus-Regular.ttf", "GentiumBookPlus-Italic.ttf", "IBMPlexSansCondensed-SemiBold.ttf"
def font(n, s): return ImageFont.truetype(str(FONTS / n), int(s))
def hexc(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def noise(w, h, f, amp):
    a = Image.fromarray((rng.random((max(2, h // f), max(2, w // f))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)
    return (np.asarray(a, float) / 255 - .5) * 2 * amp
def age(im, amp=.05):
    a = np.asarray(im.convert("RGB"), float); h, w = a.shape[:2]; n = noise(w, h, max(8, w // 6), amp) + noise(w, h, 4, amp * .5)
    return Image.fromarray(np.clip(a * (1 + n[..., None]), 0, 255).astype("uint8"))
def save(im, n): im.convert("RGB").save(T / n, quality=93)

# ---------------------------------------------------------------- cloth patterns (pixel size noted in metres)
def stripes_blanket(base, stripe, name, w=2.2, h=1.7, px=420):
    W, Hh = int(w * px), int(h * px); im = Image.new("RGB", (W, Hh), base); d = ImageDraw.Draw(im)
    for x0, x1 in ((.16, .215), (.235, .245), (.14, .148)):
        for a, b in ((x0, x1), (w - x1, w - x0)): d.rectangle([a * px, 0, b * px, Hh], fill=stripe)
    save(age(im, .05), name)
def stitched(base, yarn, name, w=2.2, h=1.7, px=420):
    W, Hh = int(w * px), int(h * px); im = Image.new("RGB", (W, Hh), base); d = ImageDraw.Draw(im); L = int(.018 * px)
    for x in range(4, W, int(.016 * px)): d.line([x, 0, x, L], fill=yarn, width=2); d.line([x, Hh - L, x, Hh], fill=yarn, width=2)
    for y in range(4, Hh, int(.016 * px)): d.line([0, y, L, y], fill=yarn, width=2); d.line([W - L, y, W, y], fill=yarn, width=2)
    d.rectangle([0, 0, W - 1, Hh - 1], outline=yarn, width=3); save(age(im, .05), name)
def plaid(sett, name, n=512):
    line = np.zeros((n, 3)); tot = sum(w for _, w in sett); x = 0
    for c, w in sett: line[int(x / tot * n):int((x + w) / tot * n) + 1] = hexc(c); x += w
    i, j = np.mgrid[0:n, 0:n]; tw = (((i + j) // 2) % 2)[..., None]; a = line[i] * tw + line[j] * (1 - tw)
    a = np.asarray(Image.fromarray(a.astype("uint8")).filter(ImageFilter.GaussianBlur(.8)), float); save(Image.fromarray(a.astype("uint8")), name)
def ticking(name, n=512):
    im = Image.new("RGB", (n, n), (214, 205, 184)); d = ImageDraw.Draw(im)
    for k in range(4):
        x = k * 128; d.rectangle([x + 40, 0, x + 52, n], fill=(58, 70, 98)); d.rectangle([x + 24, 0, x + 26, n], fill=(78, 90, 116)); d.rectangle([x + 66, 0, x + 68, n], fill=(78, 90, 116))
    save(im.filter(ImageFilter.GaussianBlur(.7)), name)
def patchwork(name, w=2.1, h=1.7, px=420):
    """quilt pieced from worn-out dress shirts"""
    W, Hh = int(w * px), int(h * px); im = Image.new("RGB", (W, Hh)); s = int(.15 * px); cols = ["d9d6cc", "c9d2dc", "aebfd0", "e0dccf", "b9c2c6", "d5c9b8", "8fa3ba", "ccd3cf", "d8c4bd"]
    for gy in range(Hh // s + 1):
        for gx in range(W // s + 1):
            b = hexc(cols[rng.integers(len(cols))]); t = Image.new("RGB", (s, s), b); d = ImageDraw.Draw(t); k = rng.integers(6); ink = tuple(int(c * .62) for c in b); st = int(rng.integers(5, 13))
            if k in (0, 1, 2):
                for x in range(0, s, st): d.line([x, 0, x, s], fill=ink, width=1 if k else 2)
            if k == 2:
                for y in range(0, s, st): d.line([0, y, s, y], fill=ink, width=1)
            if rng.random() < .5: t = t.rotate(90)
            if rng.random() < .07:                     # a placket with its button still on
                d = ImageDraw.Draw(t); d.rectangle([s // 2 - 7, 0, s // 2 + 7, s], outline=ink); d.ellipse([s // 2 - 3, s // 2 - 3, s // 2 + 3, s // 2 + 3], fill=(238, 234, 222), outline=(120, 116, 108))
            d = ImageDraw.Draw(t); d.rectangle([0, 0, s - 1, s - 1], outline=tuple(int(c * .55) for c in b)); d.rectangle([1, 1, s - 2, s - 2], outline=tuple(int(c * .8) for c in b)); im.paste(t, (gx * s, gy * s))
    save(age(im, .05), name)
def towel(name, w=.45, h=.75, px=900):
    W, Hh = int(w * px), int(h * px); im = Image.new("RGB", (W, Hh), (221, 213, 194)); d = ImageDraw.Draw(im)
    for a, b in ((.05, .062), (.068, .088), (.094, .106)):
        for y0, y1 in ((a, b), (h - b, h - a)): d.rectangle([0, y0 * px, W, y1 * px], fill=(146, 52, 44))
    for x in (.035, w - .04): d.rectangle([x * px, 0, (x + .005) * px, Hh], fill=(146, 52, 44))
    save(age(im, .04), name)
def burlap(name, n=512):
    i, j = np.mgrid[0:n, 0:n]; a = .62 + .16 * np.sin(i * 2 * np.pi * 64 / n + noise(n, n, 16, .7)) + .16 * np.sin(j * 2 * np.pi * 64 / n + noise(n, n, 16, .7)) + noise(n, n, 2, .12)
    save(Image.fromarray(np.clip(a[..., None] * np.array([196, 166, 122]), 0, 255).astype("uint8")), name)

# ---------------------------------------------------------------- paper
PAPER = (233, 226, 207)
def spread(w=1800, h=1200):
    a = np.ones((h, w, 3)) * PAPER; x = np.abs(np.linspace(-1, 1, w)); a *= (1 - .34 * np.exp(-x * 26) - .05 * np.exp(-(1 - x) * 30))[None, :, None]
    return Image.fromarray(a.astype("uint8"))
def log_tables():
    im = spread(); d = ImageDraw.Draw(im); f, b = font(SERIF, 21), font(SANS, 20); ink = (38, 34, 32)
    for pg in range(2):
        x0 = 90 + pg * 900; n0 = 4350 + pg * 50; d.text((x0 + 300, 40), f"{n0} — LOGARITHMS — {n0 + 49}", font=font(SERIF, 24), fill=ink)
        for k in range(10): d.text((x0 + 84 + k * 66 + (10 if k else 0), 84), str(k), font=b, fill=ink)
        d.line([x0, 112, x0 + 735, 112], fill=ink, width=2)
        for r in range(50):
            y = 118 + r * 20.3 + (r // 5) * 3; n = n0 + r; d.text((x0, y), str(n), font=b, fill=ink)
            for k in range(10):
                m = f"{math.log10(n + k / 10) % 1:.7f}"[2:]; d.text((x0 + 54 + k * 66 + (20 if k else 0), y), m if k == 0 else m[3:], font=f, fill=ink)
            if r == 17 and pg: d.line([x0 - 6, y + 22, x0 + 740, y + 22], fill=(150, 60, 50), width=2)
    save(im, "pages_log.jpg")
NOVEL = ("It had been raining since the second of the month, and by the ninth nobody at the survey hut remarked on it any more. They spoke of the weather as one speaks of a relation who has come to stay. "
 "The instruments were carried in at dusk and wiped with a chamois, one after the other, in the order in which they had been carried out. Then the lamp was lit, the door was bolted, though there was no one in that country to bolt it against, and the day's figures were read aloud and entered. "
 "It was the reading aloud that mattered. A number that has been spoken, he used to say, has been looked at twice. | On the tenth the mountain did not close. The triangle had been observed four times, and four times it came out eleven seconds wide, which was eleven seconds more than any mountain is entitled to. "
 "He suspected the instrument, and then the observer, and, after supper, the mountain. By the light of the small lamp the hill on the sheet looked perfectly reasonable. It had a height, and a name, and a spring on its southern side. It was only from outside, through the glass, that it declined to be where it was. | "
 "“Then there are two,” she said, without looking up from her mending. | “Two of what?” | “Two hills. One of them is standing where you can see it. I should measure the other.” | He laughed, and wrote down the time, and for some while there was no sound but the rain and the needle. "
 "But he lay awake a good part of that night in his blankets beside the map chest, and toward three o'clock he got up, and put on his coat over his nightshirt, and went out to look. ")
def novel():
    im = spread(1500, 1100); d = ImageDraw.Draw(im); f = font(SERIF, 27); ink = (44, 39, 36); words = []
    for p in (NOVEL * 2).split("|"): words += ["¶"] + p.split()
    i = 0
    for pg in range(2):
        x0, x1 = (105, 680) if pg == 0 else (820, 1395); y = 130; d.text(((x0 + x1) / 2, 72), "THE SECOND HILL" if pg else "84", font=font(SERIF, 20), fill=ink, anchor="mm")
        while y < 1000:
            x = x0; line = []
            if words[i] == "¶": i += 1; x += 34
            w = x
            while i < len(words) and words[i] != "¶":
                a = d.textlength(words[i], f)
                if w + a > x1: break
                line.append(words[i]); w += a + 7; i += 1
            full = i < len(words) and words[i] != "¶"; tot = sum(d.textlength(t, f) for t in line); g = (x1 - x - tot) / max(len(line) - 1, 1) if full else 7
            for t in line: d.text((x, y), t, font=f, fill=ink); x += d.textlength(t, f) + g
            y += 34
    save(im, "pages_novel.jpg")
def handpages():
    ink = (44, 52, 84); im = spread(1500, 1000); d = ImageDraw.Draw(im)
    for y in range(90, 980, 36): d.line([30, y, 1470, y], fill=(176, 190, 196))
    f = font(CAV, 40)
    for k, t in enumerate(["Whistlers, night watch", "", "01.12   one, falling, 2 s, clean", "01.40   pair, a third apart", "01.41   the echo of the pair, lower", "02.05   nothing. rain.", "02.31   long one! 6 s, down through", "           four octaves & off the piano", "02.33   echo", "02.36   echo of the echo", "", "stayed up for a fourth. slept", "through it or it never came."]): d.text((70, 62 + k * 72 - 10), t, font=f, fill=ink)
    d.text((820, 52), "the long one, as near as I can:", font=f, fill=ink)
    for s in range(3):                                # three staves with a falling run
        y0 = 190 + s * 250
        for l in range(5): d.line([800, y0 + l * 18, 1430, y0 + l * 18], fill=(70, 66, 64), width=2)
        d.text((808, y0 - 26), "𝄞" if False else "𝄢" if False else "", font=f, fill=ink)
        for n in range(11):
            x = 850 + n * 52; y = y0 - 14 + n * 9 + s * 4 + 4 * math.sin(n); d.ellipse([x - 10, y - 7, x + 10, y + 7], fill=ink); d.line([x + 9, y, x + 9, y - 52], fill=ink, width=3)
            if n < 10: d.line([x + 9, y - 52, x + 61, y - 52 + 9], fill=ink, width=6)
        d.text((1180, y0 + 96), ["presto, & dying", "8va bassa", "(below hearing)"][s], font=font(CAV, 36), fill=(150, 56, 48))
    save(im, "pages_whistler.jpg")
    # brew log: extraction time vs. strength, plotted as carefully as anything else aboard
    im = Image.new("RGB", (900, 1200), (236, 230, 212)); d = ImageDraw.Draw(im)
    for k in range(0, 1201, 30): w = 2 if k % 150 == 0 else 1; c = (150, 182, 164) if w == 2 else (196, 214, 200); d.line([0, k, 900, k], fill=c, width=w); d.line([k, 0, k, 1200], fill=c, width=w)
    d.line([150, 150, 150, 900], fill=ink, width=4); d.line([150, 900, 810, 900], fill=ink, width=4); pts = [(150 + t * 6.6, 900 - 690 * (1 - math.exp(-t / 26))) for t in range(0, 101, 2)]; d.line(pts, fill=ink, width=4)
    for t in (10, 20, 30, 40, 55, 70, 90): x, y = 150 + t * 6.6, 900 - 690 * (1 - math.exp(-t / 26)) + rng.normal(0, 16); d.line([x - 9, y, x + 9, y], fill=(150, 50, 44), width=3); d.line([x, y - 20, x, y + 20], fill=(150, 50, 44), width=3)
    d.rectangle([150 + 38 * 6.6, 210, 150 + 50 * 6.6, 900], outline=(150, 50, 44), width=3); f = font(CAV, 54)
    for xy, t in (((170, 50), "Extraction"), ((430, 920), "seconds above the boil"), ((500, 690), "bitter after this"), ((170, 1010), "44 s. Not 40. Not 48."), ((170, 1080), "Cup 611: perfect")): d.text(xy, t, font=f, fill=ink)
    save(im, "brew_log.jpg")
JARS = ["RICE", "LENTILS", "OATS", "SPLIT PEAS", "SUGAR", "SALT", "BARLEY", "RAISINS", "FLOUR", "BEANS", "DRIED EGG\n(last resort)", "TEA\n(Sundays)", "CLOVES", "PEPPER", "BAY", "JUNIPER", "LEMONS\nNov.", "LEMONS\nDec.", "MARMALADE\nno. 3", "MARMALADE\nno. 4 (burnt)", "HONEY", "STARTER\nWed. & Sat.", "MUSTARD", "CINNAMON"]
def labels():
    im = Image.new("RGB", (1536, 1024), (229, 220, 198)); d = ImageDraw.Draw(im)
    for k, t in enumerate(JARS):
        x, y = k % 6 * 256, k // 6 * 256; d.rectangle([x + 3, y + 3, x + 252, y + 252], outline=(120, 50, 44), width=5); d.rectangle([x + 13, y + 13, x + 242, y + 242], outline=(120, 50, 44), width=2)
        big = "\n" not in t; s = min(76, 1500 / max(map(len, t.split("\n"))) / (1 if big else 1)); s = min(s, 210 / max(d.textlength(l, font(CAV, 100)) for l in t.split("\n")) * 100); d.multiline_text((x + 128, y + 126), t.title() if big else t.split("\n")[0].capitalize() + "\n" + t.split("\n")[1], font=font(CAV, s * 1.06), fill=(40, 42, 62), anchor="mm", align="center", spacing=0)
    save(age(im, .05), "jar_labels.jpg")
def crates():
    """4 stencil panels, alpha: dark ink on bare wood"""
    im = Image.new("RGBA", (2048, 1024), (34, 32, 30, 0)); d = ImageDraw.Draw(im)
    P = [["COFFEE", "GREEN · 50 KG", "KEEP DRY"], ["THERMIONIC", "VALVES", "DO NOT SHAKE"], ["SHIP'S STORES", "TINNED MILK 48", "THIS SIDE UP ↑"], ["CHARTS", "UNREVISED", "DO NOT TRUST"]]
    for k, L in enumerate(P):
        x, y = k % 2 * 1024, k // 2 * 512
        for j, (t, s) in enumerate(zip(L, (150, 84, 74))): d.text((x + 512, y + 130 + j * 128), t, font=font(SANS, min(s, 900 / d.textlength(t, font(SANS, 100)) * 100)), fill=(36, 33, 30, 235), anchor="mm")
    a = np.asarray(im).copy(); wear = (noise(2048, 1024, 5, 1) + noise(2048, 1024, 40, .7)) > .55; a[..., 3][wear] = (a[..., 3][wear] * .25).astype("uint8"); Image.fromarray(a).save(T / "stencils.png")
def small():
    im = Image.new("RGB", (512, 320), (178, 148, 78)); d = ImageDraw.Draw(im); d.rectangle([14, 14, 497, 305], outline=(44, 54, 44), width=8); d.text((256, 110), "PHAROS", font=font(SERIF, 92), fill=(44, 54, 44), anchor="mm"); d.text((256, 200), "SAFETY MATCHES", font=font(SANS, 44), fill=(128, 44, 36), anchor="mm"); d.text((256, 258), "AVERAGE CONTENTS 50", font=font(SANS, 26), fill=(44, 54, 44), anchor="mm"); save(age(im), "matches.jpg")
    im = Image.new("RGB", (2000, 250), (232, 224, 200)); d = ImageDraw.Draw(im); ink = (36, 34, 34)          # slide rule: real log scales
    for y, dec, up in ((60, 2, 1), (84, 2, 0), (166, 1, 1), (190, 1, 0)):
        for dd in range(dec):
            for n in np.arange(1, 10, .1 if dec == 1 else .2):
                x = 60 + (dd + math.log10(n)) / dec * 1880; major = abs(n - round(n)) < .01; L = 22 if major else 11; d.line([x, y, x, y + (-L if up else L)], fill=ink, width=2)
                if major: d.text((x, y + (-36 if up else 34)), str(round(n)), font=font(SANS, 20), fill=ink, anchor="mm")
    d.line([0, 72, 2000, 72], fill=(90, 84, 74), width=3); d.line([0, 178, 2000, 178], fill=(90, 84, 74), width=3); save(im, "slide_rule.jpg")
    im = Image.new("RGB", (800, 1000), (226, 221, 205)); d = ImageDraw.Draw(im); ink = (40, 46, 78)
    for k, t in enumerate(["I have been trying to describe", "the rain to you for three pages", "and have given up. It is level.", "That is all. It goes past the", "window like a lecture.", "", "You ask what I do all day. I ask", "the sky a question and then I", "wait, and then I make coffee,", "and then I ask it again a little", "to the left.", "", "The second range is real. I have", "not seen it. I am as sure of it as", "I am of my own"]): d.text((60, 50 + k * 60), t, font=font(CAV, 58), fill=ink)
    save(age(im, .03), "letter.jpg")
    im = Image.new("RGB", (1024, 512), (222, 214, 190)); d = ImageDraw.Draw(im); ink = (40, 36, 32)           # receiver dial
    for r in (440, 380, 250): d.arc([512 - r, 520 - r, 512 + r, 520 + r], 200, 340, fill=ink, width=4)
    for k in range(57):
        a = math.radians(200 + k * 2.5); r1 = 440 - (36 if k % 7 == 0 else 18); d.line([512 + 440 * math.cos(a), 520 + 440 * math.sin(a), 512 + r1 * math.cos(a), 520 + r1 * math.sin(a)], fill=ink, width=4)
        if k % 7 == 0: d.text((512 + 350 * math.cos(a), 520 + 350 * math.sin(a)), str(k // 7 * 3 + 1), font=font(SANS, 40), fill=ink, anchor="mm")
    d.text((512, 400), "KILOCYCLES", font=font(SANS, 40), fill=(130, 46, 38), anchor="mm"); a = math.radians(247); d.line([512, 520, 512 + 430 * math.cos(a), 520 + 430 * math.sin(a)], fill=(150, 40, 32), width=7); save(im, "dial.jpg")
def crust():
    n = 512; a = .5 + noise(n, n, 60, .5) + noise(n, n, 12, .22) + noise(n, n, 3, .12); a = np.clip(a, 0, 1)[..., None]; c = np.array([120, 66, 30]) * (1 - a) + np.array([206, 146, 82]) * a
    fl = np.clip(noise(n, n, 40, 1) + noise(n, n, 3, .6) - .5, 0, 1)[..., None]; save(Image.fromarray((c * (1 - .7 * fl) + np.array([232, 220, 196]) * .7 * fl).astype("uint8")), "crust.jpg")
    a = .86 + noise(n, n, 30, .05) + noise(n, n, 5, .09); h = noise(n, n, 9, 1) > .72; a[h] *= .8; save(Image.fromarray(np.clip(a[..., None] * np.array([228, 204, 160]), 0, 255).astype("uint8")), "crumb.jpg")
    i, j = np.mgrid[0:n, 0:n]; a = .30 + noise(n, n, 6, .22) + noise(n, n, 3, .22); save(Image.fromarray(np.clip(a[..., None] * np.array([150, 96, 62]), 8, 255).astype("uint8")), "beans.jpg")
    a = .80 + noise(n, n, 90, .16) + noise(n, n, 7, .12); save(Image.fromarray(np.clip(a[..., None] * np.array([255, 255, 255]), 0, 255).astype("uint8")), "mottle.jpg")

# ---------------------------------------------------------------- materials
def std(name, color=(1, 1, 1), rough=.6, metal=0., spec=.5, tex=None, tile=None, extra="", normal=None, nscale=.5):
    """tex: image in tex/ ; tile = metres per copy (UV-mapped), None = the UVs are the picture's own 0..1"""
    ext = ""; body = ""
    if tex: ext += f'[ext_resource type="Texture2D" path="{R}tex/{tex}" id="a"]\n'; body += 'albedo_texture = ExtResource("a")\n' + (f"uv1_scale = Vector3({1 / tile:.4f}, {1 / tile:.4f}, 1)\n" if tile else "")
    if normal: ext += f'[ext_resource type="Texture2D" path="{normal}" id="n"]\n'; body += f'normal_enabled = true\nnormal_texture = ExtResource("n")\nnormal_scale = {nscale}\n'
    (M / f"{name}.tres").write_text(f'[gd_resource type="StandardMaterial3D" format=3]\n\n{ext}\n[resource]\ntexture_filter = 5\nalbedo_color = Color({color[0]}, {color[1]}, {color[2]}, 1)\nroughness = {rough}\nmetallic = {metal}\nmetallic_specular = {spec}\n{body}{extra}')
FAB = "res://assets/library/textures/Fabric034/Fabric034_1K-JPG_"
def cloth(name, tint=(1, 1, 1), back=None, pattern=None, size=(1, 1), tile=.3, depth=.8, nap=.25):
    b = back or tint; p = f'[ext_resource type="Texture2D" path="{R}tex/{pattern}" id="p"]\n' if pattern else ""
    (M / f"{name}.tres").write_text(f'[gd_resource type="ShaderMaterial" format=3]\n\n[ext_resource type="Shader" path="{R}materials/cloth.gdshader" id="s"]\n[ext_resource type="Texture2D" path="res://places/armillary/materials/tex/wool_grey.jpg" id="w"]\n[ext_resource type="Texture2D" path="{FAB}NormalGL.jpg" id="n"]\n{p}\n[resource]\nshader = ExtResource("s")\n'
        + ('shader_parameter/pattern = ExtResource("p")\n' if pattern else "") + f'shader_parameter/pattern_size = Vector2({size[0]}, {size[1]})\nshader_parameter/weave = ExtResource("w")\nshader_parameter/weave_normal = ExtResource("n")\nshader_parameter/weave_tile = {tile}\nshader_parameter/weave_depth = {depth}\n'
        f'shader_parameter/tint = Color({tint[0]}, {tint[1]}, {tint[2]}, 1)\nshader_parameter/back_tint = Color({b[0]}, {b[1]}, {b[2]}, 1)\nshader_parameter/nap = {nap}\nshader_parameter/rough = 0.95\n')
def art(src, dst, size=None):
    if (ART / src).exists():
        im = Image.open(ART / src).convert("RGB"); im.thumbnail((1400, 1400)); im.save(T / dst, quality=92)
    elif not (T / dst).exists(): Image.new("RGB", (512, 256), (120, 110, 90)).save(T / dst); print("missing art", src)

def main():
    T.mkdir(exist_ok=True); M.mkdir(exist_ok=True)
    stripes_blanket((178, 166, 142), (46, 54, 78), "blanket_oat.jpg"); stitched((60, 68, 88), (186, 176, 150), "blanket_navy.jpg"); stitched((98, 52, 44), (196, 184, 156), "blanket_madder.jpg")
    plaid([("2f4034", 20), ("23303c", 14), ("2f4034", 6), ("8a7a54", 2), ("2f4034", 6), ("23303c", 14), ("6d3530", 5), ("23303c", 6)], "plaid.jpg"); plaid([("8d3b32", 16), ("2c2b2e", 16)], "flannel.jpg")
    ticking("ticking.jpg"); patchwork("patchwork.jpg"); towel("towel.jpg"); burlap("burlap.jpg"); log_tables(); novel(); handpages(); labels(); crates(); small(); crust()
    for a in ("tin_coffee_a", "tin_coffee_b", "tin_milk", "tin_tomato", "tin_biscuit", "kilim", "book_atlas", "book_alpine"): art(a + ".png", a + ".jpg")
    cloth("c_oat", pattern="blanket_oat.jpg", size=(2.2, 1.7)); cloth("c_navy", pattern="blanket_navy.jpg", size=(2.2, 1.7)); cloth("c_madder", pattern="blanket_madder.jpg", size=(2.2, 1.7)); cloth("c_plaid", pattern="plaid.jpg", size=(.24, .24), tile=.25)
    cloth("c_patch", pattern="patchwork.jpg", size=(2.1, 1.7), tile=.12, depth=.35, nap=.08, back=(.8, .78, .7)); cloth("c_tick", pattern="ticking.jpg", size=(.16, .16), tile=.1, depth=.35, nap=.05)
    cloth("c_linen", tint=(.80, .78, .72), tile=.07, depth=.15, nap=.06); cloth("c_shirt", tint=(.84, .84, .82), tile=.05, depth=.15, nap=.05); cloth("c_shirt_blue", tint=(.62, .69, .76), tile=.05, depth=.15, nap=.05)
    cloth("c_canvas", tint=(.56, .51, .40), tile=.13, depth=.7, nap=.05); cloth("c_bag", tint=(.27, .30, .20), back=(1, 1, 1), tile=.1, depth=.3, nap=.05); cloth("c_flannel", pattern="flannel.jpg", size=(.12, .12), tile=.14, depth=.5)
    cloth("c_cush_green", tint=(.24, .31, .25), tile=.2); cloth("c_cush_rust", tint=(.43, .22, .14), tile=.2); cloth("c_cush_ochre", tint=(.55, .42, .22), tile=.2); cloth("c_cush_navy", tint=(.19, .22, .30), tile=.2); cloth("c_towel", pattern="towel.jpg", size=(.45, .75), tile=.07, depth=.5, nap=.05)
    cloth("c_sack", pattern="burlap.jpg", size=(.16, .16), tile=.2, depth=.9, nap=.05); cloth("c_kilim", pattern="kilim.jpg", size=(1.25, 1.85), tile=.12, depth=.6, nap=.15); cloth("c_tie", tint=(.10, .13, .19), tile=.04, depth=.2, nap=.05)
    for p in ("log", "novel", "whistler"): std("pg_" + p, tex=f"pages_{p}.jpg", rough=.9, spec=.2)
    for n in ("tin_coffee_a", "tin_coffee_b", "tin_milk", "tin_tomato", "tin_biscuit"): std(n, tex=n + ".jpg", rough=.42, spec=.5)
    for n in ("jar_labels", "brew_log", "letter", "matches"): std(n, tex=n + ".jpg", rough=.9, spec=.2, extra="cull_mode = 2\n" if n in ("letter", "brew_log") else "")
    std("slide_rule", tex="slide_rule.jpg", rough=.4); std("dial", tex="dial.jpg", rough=.4, extra=f'emission_enabled = true\nemission = Color(0.95, 0.72, 0.42, 1)\nemission_energy_multiplier = 0.9\nemission_operator = 1\nemission_texture = ExtResource("a")\n')
    std("stencil", tex="stencils.png", rough=.9, extra="transparency = 1\n"); std("crust", tex="crust.jpg", tile=.18, rough=.85); std("crumb", tex="crumb.jpg", tile=.1, rough=.95); std("beans", tex="beans.jpg", tile=.05, rough=.45)
    std("rim", (.035, .045, .085), .3); std("iron", (.085, .084, .083), .55, .25, tex=None); std("icing", (.90, .87, .80), .55); std("clear", (.9, .95, .93), .05, extra="transparency = 1\nalbedo_color = Color(0.9, 0.95, 0.93, 0.10)\n"); std("copper", (.80, .50, .36), .34, .65); std("coffee", (.030, .014, .007), .4, spec=.2); std("stain", (.20, .11, .055), .8)
    std("white", (.86, .85, .81), .22); std("alu", (.66, .66, .65), .42, .9); std("rubber", (.06, .055, .05), .8); std("redwood", (.30, .09, .06), .35); std("butter", (.88, .74, .38), .5); std("jam", (.55, .22, .04), .12); std("kraft", (.50, .38, .25), .9, tex="mottle.jpg", tile=.5)
    std("deal", (.62, .50, .36), .8, tex=None); std("rope", (.60, .52, .38), .95, tex="burlap.jpg", tile=.06); std("red_enamel", (.34, .055, .04), .25); std("flame", (.2, .35, 1), 1, extra="emission_enabled = true\nemission = Color(0.25, 0.45, 1, 1)\nemission_energy_multiplier = 2.2\n")
    std("ember", (.1, .03, .01), 1, extra="emission_enabled = true\nemission = Color(1, 0.32, 0.08, 1)\nemission_energy_multiplier = 2.6\n"); std("bulb", (1, .9, .75), 1, extra="emission_enabled = true\nemission = Color(1, 0.8, 0.55, 1)\nemission_energy_multiplier = 3.0\n")
    std("leaf", (.10, .22, .07), .45, extra="cull_mode = 2\n"); plaid([("d8d0bc", 10), ("8fa0ac", 10)], "gingham.jpg"); cloth("c_cloth", pattern="gingham.jpg", size=(.05, .05), tile=.08, depth=.3, nap=.05)
    for n, c in (("s_white", (.83, .80, .73)), ("s_lentil", (.42, .23, .12)), ("s_green", (.33, .36, .19)), ("s_oat", (.66, .55, .38)), ("s_dark", (.14, .08, .05)), ("s_lemon", (.72, .56, .12))): std(n, c, .9, tex="mottle.jpg", tile=.03)
    (M / "glass.tres").write_text(f'[gd_resource type="ShaderMaterial" format=3]\n\n[ext_resource type="Shader" path="{R}materials/glass_ware.gdshader" id="s"]\n\n[resource]\nrender_priority = 1\nshader = ExtResource("s")\n')
main()
