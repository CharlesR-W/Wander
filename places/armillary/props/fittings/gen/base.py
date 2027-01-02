"""Fittings: reuses the mesh kit and art helpers of ../../instruments/gen and points them at this folder.
Run any module here with `uv run --with numpy,pillow python <file>.py [prop names]`. PNGs are written to a temp file and moved in."""
import sys, pathlib, os, tempfile, json, math
G = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(G.parents[1]/"instruments/gen"))
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import kit
_f = kit.font; RG = {"rg": "routed-gothic.ttf", "rgn": "routed-gothic-narrow.ttf", "rgi": "routed-gothic-half-italic.ttf"}
kit.font = lambda n, px: ImageFont.truetype(str(kit.FONTS/RG[n]), int(px)) if n in RG else _f(n, px)
import art, common                      # they read instruments/src, so import them before moving H
IH = kit.H; kit.H = G.parent; kit.RES = "res://places/armillary/props/fittings/"; H, RES = kit.H, kit.RES
from art import *; from common import *; from kit import Prop, Raw, MAT, PAL, rot, val, imp, ROOT
H, RES = kit.H, kit.RES      # again: the star imports bring the instruments' own paths with them
assert H.name == 'fittings' and 'fittings' in RES
font = kit.font; LAMPS = "res://places/armillary/parts/lamps/"
MAT.update({k: PAL+v+".tres" for k, v in dict(iron="iron_black", ware="glass_ware", thin="glass_thin", thick="glass_thick", canvas="canvas_local", white="enamel_white", ceramic="ceramic_black", jute="jute_local",
  sheet="cotton_white_local", copper="copper_local", brassa="brass_aged_local", creamd="enamel_cream_dim_local", greenl="enamel_green_light_local", papera="paper_aged_local", hide="leather_polished_local", card="card_dark_local", woven="cloth_woven_local", deal="deal_h_local").items()})
MAT.update({k: RES+f"materials/{k}.tres" for k in "crackle oilskin brolly opal needle well wellbig redtag ink violet wax rope knit boot water".split()})
_save = Image.Image.save
def save(s, fp, *a, **k):               # never let another agent's import see a half-written picture
    if str(fp).startswith(str(H)):
        t = pathlib.Path(tempfile.mkdtemp(prefix="fit_"))/pathlib.Path(str(fp)).name; _save(s, t, *a, **k); import shutil; n = str(fp)+".part"; shutil.copyfile(t, n); os.replace(n, fp)
    else: _save(s, fp, *a, **k)
Image.Image.save = save
BRASS = (186, 156, 104); DK = (30, 27, 24)
def finish(p, glow=1.0):
    """as kit.finish, plus a third picture material, engr#: engraved brass (metal)"""
    for q in p.parts: q.props.setdefault("mat_engr", RES+f"materials/engr_{p.name}.tres")
    used = any(k.startswith("engr#") for q in p.parts for k in q.surf); r = p.finish(glow); f = H/f"materials/engr_{p.name}.tres"
    if used: f.write_text(f'[gd_resource type="StandardMaterial3D" format=3]\n\n[ext_resource type="Texture2D" path="{RES}art/{p.name}.png" id="t"]\n\n[resource]\nalbedo_texture = ExtResource("t")\nroughness = 0.36\nmetallic = 0.8\ntexture_filter = 5\n')
    return r
def run(fns):
    want = sys.argv[1:]; f = G/"catalog.json"
    for fn in fns:
        if want and fn.__name__ not in want: continue
        r = fn()
        for q in (r if isinstance(r, list) else [r]): c = json.loads(f.read_text()) if f.exists() else {}; c[q["name"]] = q; f.write_text(json.dumps(c, indent=1))
def brass(t, w, h, size=None, sub=None, k=3000, f="rg", border=True, bg=BRASS):
    """engraved brass plate picture, black-filled letters"""
    im = new(w, h, bg, k); a = np.asarray(im).astype(float); r = np.random.default_rng(len(t)); a *= (1+np.repeat(r.normal(0, .018, (im.height, 1)), im.width, 1))[..., None]; im = Image.fromarray(a.clip(0, 255).astype("uint8")); d = ImageDraw.Draw(im); L = t.split("\n"); px = (size or h*.42/len(L))*k
    while max(d.textlength(l, font=font(f, px)) for l in L) > im.width*.86: px *= .96
    cy = im.height*(.42 if sub else .5)
    for i, l in enumerate(L): text(d, (im.width/2, cy+(i-(len(L)-1)/2)*px*1.25), l, font(f, px), DK)
    if sub: text(d, (im.width/2, im.height*.77), sub, font("rgi", min(px*.5, h*k*.16)), DK)
    if border: b = int(min(im.size)*.05); d.rectangle([b, b, im.width-b, im.height-b], outline=DK, width=max(2, int(b*.3)))
    return im
def lab(p, t, x, y, z, h=.012, f="rg", fg=(226, 220, 200), bg=(20, 19, 19), k=3400):
    im = plate(t, h, k, fg, bg, f, size=.66); p.art(im, x, y, z+.0008, im.mw, im.mh); return im
def gauge(name, unit, lo, hi, n, r=.085, sub=5, green=None, red=None, sweep=(-130, 130), k=2200, c=CREAM, fmt="{:g}"):
    """panel gauge. Returns (picture, value -> needle angle)"""
    S = int(2*r*k); im = Image.new("RGB", (S*2, S*2), c); d = ImageDraw.Draw(im); o = S; wide = sweep[1]-sweep[0] > 150; oy = o if wide else o*1.22; R = S*(.86 if wide else .98)
    a0, a1 = sweep; ang = lambda v: a0+(a1-a0)*(v-lo)/(hi-lo); P = lambda a, q: (o+math.sin(math.radians(a))*q, oy-math.cos(math.radians(a))*q)
    for rng_, col in ((green, (58, 106, 70)), (red, (150, 38, 30))):
        if rng_: q = R*1.03; w = int(S*.05); aa, bb = ang(rng_[0]), ang(rng_[1]); d.polygon([P(aa+(bb-aa)*t/40, q) for t in range(41)]+[P(bb+(aa-bb)*t/40, q-w) for t in range(41)], fill=col)
    for i in range(n*sub+1):
        a = a0+(a1-a0)*i/(n*sub); big = i % sub == 0; d.line([P(a, R), P(a, R*(.87 if big else .93))], fill=INK, width=max(2, int(S*(.022 if big else .011))))
        if big: text(d, P(a, R*.72), fmt.format(lo+(hi-lo)*i/(n*sub)).replace("-", "−"), font("rgn", S*.155))
    d.line([P(a0+(a1-a0)*t/90, R) for t in range(91)], fill=INK, width=max(2, int(S*.012)))
    nl = name.split("\n"); fs = S*(.118 if max(map(len, nl)) < 11 else .1)
    y0 = o*(1.40 if wide else 1.44)
    for i, l in enumerate(nl): text(d, (o, y0+i*fs*1.12), l, font("rgn", fs))
    text(d, (o, y0+len(nl)*fs*1.12+S*.02), unit, font("rgi", S*.1), (70, 64, 60)); return im.resize((S, S), Image.LANCZOS), ang
def card(t, w, h, px=.006, title=None, f="serif", bg=(222, 212, 188), k=3000, c=INK, border=True, lead=1.25):
    """printed card: title and lines; a tab in a line sets a right-hand column"""
    im = paper(w, h, bg, k); d = ImageDraw.Draw(im); q = px*k; y = q*1.9
    if border: b = int(q*.5); d.rectangle([b, b, im.width-b, im.height-b], outline=c, width=max(2, int(q*.07)))
    if title: text(d, (im.width/2, y), title, font("rg", q*1.15), c); y += q*.95; d.line([(im.width*.3, y), (im.width*.7, y)], fill=c, width=2); y += q*1.1
    for l in t.split("\n"):
        L = l.split("\t")
        if len(L) == 1: text(d, (im.width/2, y), l, font(f, q), c)
        else: text(d, (im.width*.09, y), L[0], font(f, q), c, "lm"); text(d, (im.width*.91, y), L[-1], font(f, q), c, "rm")
        y += q*lead
    return im
def drape(p, mat, secs, n=7, seg=56, ph=0, two=True):
    """hanging cloth: sections (y, cx, cz, rx, rz, fold) bottom to top; folds run down it"""
    S = np.array(secs, float); ys = np.linspace(0, len(S)-1, 3*(len(S)-1)+1); Q = np.stack([np.interp(ys, range(len(S)), S[:, i]) for i in range(6)], 1); th = np.linspace(0, 2*np.pi, seg+1); G_ = []
    for y, cx, cz, rx, rz, f in Q:
        k = 1+f*(.62*np.cos(n*th+ph+y*1.3)+.38*np.cos((n+4)*th+1.7*ph-y*2.1)); G_.append(np.stack([cx+rx*k*np.cos(th), np.full(seg+1, y), cz-rz*k*np.sin(th)], 1))
    p.grid(mat, G_, two=two)
def sleeve(p, mat, pts, r0, r1, cuff=None, fold=.06):
    P_ = np.array(pts, float); m = 15; t = np.linspace(0, len(P_)-1, m); C = np.stack([np.interp(t, range(len(P_)), P_[:, i]) for i in range(3)], 1); C[1:-1] = (C[:-2]+2*C[1:-1]+C[2:])/4; T = np.gradient(C, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); th = np.linspace(0, 2*np.pi, 21); G_ = []
    for i, (c, tt) in enumerate(zip(C, T)):
        F = kit.frame(tt); r = (r0+(r1-r0)*i/(m-1))*(1+fold*math.sin(i*2.3))*(1+fold*.6*np.cos(3*th+i)); G_.append(c+np.outer(r*np.cos(th), F[:, 0])+np.outer(r*np.sin(th), F[:, 2]))
    p.grid(mat, G_, two=True)
    if cuff: p.ring(cuff, r1, .004, C[-1], T[-1])
def bolts(p, mat, R, n, y, r=.008, h=.006, a0=0, c=(0, 0)):
    for i in range(n): a = math.radians(a0+360*i/n); x, z = c[0]+R*math.cos(a), c[1]+R*math.sin(a); p.cyl(mat, (x, y, z), (x, y+h, z), r, seg=6)
def book(p, x, y, z, w, h, t, mat, ry=0, title=None, fg=(190, 160, 100), bg=(40, 52, 44)):
    """lying flat, spine to -x"""
    with p.at(x, y, z, ry=ry):
        p.box(mat, 0, 0, 0, w, .003, h, .0008); p.box(mat, 0, t-.003, 0, w, .003, h, .0008); p.box("papera", .002, .003, 0, w-.008, t-.006, h-.008, .0005); p.box(mat, -w/2+.0015, 0, 0, .004, t, h, .0012)
        if title: im = plate(title, .018, 2600, fg, bg, "serif"); s = min(1, w*.8/im.mw); flat(p, im, 0, t, -h*.15, im.mw*s, im.mh*s)
def hook(p, x, y, z, mat="brass", s=1.0):
    with p.at(x, y, z):
        with p.at(0, 0, 0, rx=90): p.lathe(mat, [(0, 0), (.02*s, 0), (.02*s, .003), (.012*s, .008), (0, .008)], 20)
        p.tube(mat, [(0, 0, .004), (0, .004*s, .03*s), (0, .022*s, .062*s), (0, .05*s, .07*s)], .0048*s); p.ball(mat, (0, .054*s, .071*s), .009*s); p.tube(mat, [(0, -.01*s, .004), (0, -.034*s, .016*s), (0, -.04*s, .036*s), (0, -.02*s, .046*s)], .0042*s)
def lineart(w, h, seed, k=1800, bg=(226, 218, 198), ink=(44, 40, 44), rows=26, y0=.25, amp=.16):
    """ridge lines, one behind the other: a range seen from the air, in hachured profile"""
    im = paper(w, h, bg, k); d = ImageDraw.Draw(im); r = np.random.default_rng(seed); W, HH = im.size; x = np.linspace(0, 1, 420); base = np.zeros((rows, 420))
    for o in range(1, 7):
        f = 1.6*2**o
        for a in range(rows): base[a] += (1-np.abs(np.sin(x*f*1.3+a*.16*o+r.uniform(0, .25)+seed*o)))*.55**o
    for a in range(rows):
        q = a/(rows-1); env = math.exp(-((q-.45)/.3)**2)*(.35+.65*np.exp(-((x-.5-.12*math.sin(seed))/.27)**2)); Y = HH*(y0+(.94-y0)*q)-HH*amp*1.5*base[a]*env; pts = list(zip(W*(.06+.88*x), Y)); d.polygon(pts+[(W*.94, HH*.96), (W*.06, HH*.96)], fill=tuple(int(v) for v in np.array(bg)*.985)); d.line(pts, fill=ink, width=max(1, int(k*.0006)))
        for j in range(4, 418, 5):
            s_ = Y[j+2]-Y[j-2]
            if s_ > HH*.004: d.line([(W*(.06+.88*x[j]), Y[j]), (W*(.06+.88*x[j])+s_*.5, Y[j]+s_*1.6)], fill=ink, width=1)
    d.rectangle([W*.05, HH*.05, W*.95, HH*.95], outline=ink, width=2); return im
