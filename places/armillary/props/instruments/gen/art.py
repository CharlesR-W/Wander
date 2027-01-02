"""Flat artwork drawn with real fonts: dials, scales, plates, notes, spectrograms, staves, prints."""
import numpy as np, math, json
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from kit import H, font
K = 2400   # pixels per metre unless told otherwise
INK = (28, 26, 30); CREAM = (226, 218, 196); SILVER = (196, 194, 184); PENCIL = (82, 80, 82)
rng = np.random.default_rng(3)
def new(w, h, c=CREAM, k=K): return Image.new("RGB", (max(4, int(w*k)), max(4, int(h*k))), c)
def text(d, xy, t, f, c=INK, a="mm", **k): d.text(xy, t, font=f, fill=c, anchor=a, **k)
def paper(w, h, c=(232, 225, 206), k=K, age=6):
    im = new(w, h, c, k); n = Image.fromarray(rng.normal(128, 40, (max(2, im.height//60), max(2, im.width//60))).clip(0, 255).astype("uint8")).resize(im.size, Image.BICUBIC)
    a = np.asarray(im).astype(float)+(np.asarray(n).astype(float)[..., None]-128)/128*age+rng.normal(0, 2, (im.height, im.width, 1)); return Image.fromarray(a.clip(0, 255).astype("uint8"))
def meter(label, unit, lo, hi, n=5, r=.05, k=K, sub=5, a0=-60, a1=60, c=CREAM, face="serif", fine=True):
    """round meter face with an arc scale"""
    S = int(2*r*k); im = Image.new("RGB", (S*2, S*2), c); d = ImageDraw.Draw(im); o = S; R = S*.80
    P = lambda a, q: (o+math.sin(math.radians(a))*q, o*1.12-math.cos(math.radians(a))*q)
    for i in range(n*sub+1):
        a = a0+(a1-a0)*i/(n*sub); big = i % sub == 0; d.line([P(a, R), P(a, R*(.86 if big else .92))], fill=INK, width=max(1, int(S*(.03 if big else .016))))
        if big: v = lo+(hi-lo)*i/(n*sub); text(d, P(a, R*.69), f"{v:g}".replace("-", "−"), font("sans", S*.165))
    for q in (R, R*.975): d.line([P(a0+(a1-a0)*t/80, q) for t in range(81)], fill=INK, width=max(1, int(S*.014)))
    text(d, (o, o*1.42), unit, font(face, S*.2)); text(d, (o, o*1.68), label, font("sans", S*.125)); return im.resize((S, S), Image.LANCZOS)
def circle(r, n=360, step=10, lab=None, k=K, c=SILVER, sub5=5, size=.075, inner=.0):
    """full divided circle"""
    S = int(2*r*k); m = 2 if S < 1600 else 1; im = Image.new("RGB", (S*m, S*m), c); d = ImageDraw.Draw(im); o = S*m/2; R = o*.97; P = lambda a, q: (o+math.sin(a)*q, o-math.cos(a)*q)
    for i in range(n):
        a = 2*math.pi*i/n; l = .1 if i % step == 0 else (.07 if i % sub5 == 0 else .045); d.line([P(a, R), P(a, R*(1-l))], fill=INK, width=max(1, int(o*.004)))
        if i % step == 0:
            t = lab(i) if lab else str(i); g = Image.new("L", (int(o*.3), int(o*.14)), 0); ImageDraw.Draw(g).text((g.width/2, g.height/2), t, font=font("serif", o*size*1.3), fill=255, anchor="mm"); g = g.rotate(-math.degrees(a), expand=True, resample=Image.BICUBIC); q = P(a, R*.835); im.paste(INK, (int(q[0]-g.width/2), int(q[1]-g.height/2)), g)
    d.ellipse([o-R, o-R, o+R, o+R], outline=INK, width=max(1, int(o*.005)))
    return im.resize((S, S), Image.LANCZOS) if m > 1 else im
def plate(t, h=.014, k=3600, fg=(222, 214, 190), bg=(24, 22, 22), f="sans", pad=.6, size=.62, border=False):
    lines = t.split("\n"); px = h*k; F = font(f, px*size); d0 = ImageDraw.Draw(Image.new("L", (4, 4))); w = max(d0.textlength(l, font=F) for l in lines)+px*pad*2; im = Image.new("RGB", (int(w), int(px*(len(lines)*.86+.3))), bg); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines): text(d, (w/2, px*(.56+i*.86)), l, F, fg)
    if border: d.rectangle([2, 2, im.width-3, im.height-3], outline=fg, width=max(1, int(px*.03)))
    im.mw, im.mh = im.width/k, im.height/k; return im
def scribble(d, x, y, t, px, c=PENCIL, f="hand", lead=1.0, a="la"):
    for i, l in enumerate(t.split("\n")): d.text((x+rng.uniform(-.06, .06)*px, y+i*px*lead), l, font=font(f, px), fill=c, anchor=a)
def note(t, w, h, px=.011, c=PENCIL, bg=(232, 225, 206), k=K, lines=True):
    im = paper(w, h, bg, k); d = ImageDraw.Draw(im); p = px*k
    if lines:
        for y in np.arange(p*1.35, im.height-p*.3, p): d.line([(0, y+p*.72), (im.width, y+p*.72)], fill=(176, 188, 196), width=max(1, k//1600))
    scribble(d, p*.7, p*1.05, t, p, c); return im
def arcdial(w, h, title, bands, pos=.4, k=2200, glow=(238, 214, 160)):
    """big receiver tuning dial: nested arcs of frequency; the cursor is drawn in the mesh"""
    im = Image.new("RGB", (int(w*k*2), int(h*k*2)), glow); d = ImageDraw.Draw(im); W, HH = im.size; cx, cy = W/2, HH*1.02; d.rectangle([0, 0, W, HH], fill=glow)
    for b, (name, vals) in enumerate(bands):
        R = HH*(.90-.155*b); d.arc([cx-R, cy-R, cx+R, cy+R], 180+8, 360-8, fill=INK, width=max(2, int(HH*.010))); n = len(vals)-1
        for i in range(n*10+1):
            a = math.radians(-78+156*i/(n*10)); big = i % 10 == 0; q = R*(1-(.055 if big else .03 if i % 5 else .042)); d.line([(cx+math.sin(a)*R, cy-math.cos(a)*R), (cx+math.sin(a)*q, cy-math.cos(a)*q)], fill=INK, width=max(2, int(HH*(.014 if big else .007))))
            if big: text(d, (cx+math.sin(a)*R*.888, cy-math.cos(a)*R*.888), str(vals[i//10]), font("sans", HH*.074))
    text(d, (cx, HH*.80), title, font("serif", HH*.12)); text(d, (cx, HH*.90), "KILOCYCLES", font("sans", HH*.055)); return im.resize((int(w*k), int(h*k)), Image.LANCZOS)
# ---- the spectrogram: computed from audio/whistlers.ogg's own samples
def spectrogram(px_w=4096, px_h=860, fmax=8000):
    x = np.load(H/"src/whistlers.npy"); SR = 32000; n = len(x); win = 1024; hop = n/px_w; xx = np.r_[x[-win:], x, x[:win]]; w = np.hanning(win); out = np.zeros((win//2+1, px_w))
    for i in range(px_w): a = int(win+i*hop-win/2); out[:, i] = np.abs(np.fft.rfft(xx[a:a+win]*w))
    f = np.fft.rfftfreq(win, 1/SR); y = np.linspace(fmax, 60, px_h); r = np.stack([np.interp(y, f, out[:, i]) for i in range(px_w)], 1); db = 20*np.log10(r+1e-4); base = np.median(db, 1, keepdims=True); base = np.convolve(np.pad(base[:, 0], 20, mode="edge"), np.ones(41)/41, "valid")[:, None]
    v = np.clip((db-base-5)/20, 0, 1)**.8; return v
def rollpaper(v, c0=(198, 189, 164), c1=(30, 26, 30)):
    a = np.array(c0)*(1-v[..., None])+np.array(c1)*v[..., None]; a *= rng.normal(1, .03, v.shape)[..., None]*(1+.05*np.sin(np.arange(v.shape[1])*.9+rng.normal(0, .3, v.shape[1])))[None, :, None]; return Image.fromarray(a.clip(0, 255).astype("uint8"))
# ---- staves
def staff(d, x0, x1, y, g, c=(120, 116, 112)):
    for i in range(5): d.line([(x0, y+i*g), (x1, y+i*g)], fill=c, width=max(1, int(g*.07)))
CLEF = {"g": "\U0001D11E", "f": "\U0001D122"}; FLAT, SHARP = "♭", "♯"
STEP = {"C": 0, "D": 1, "E": 2, "F": 3, "G": 4, "A": 5, "B": 6}; NAMES = ["C", "D♭", "D", "E♭", "E", "F", "G♭", "G", "A♭", "A", "B♭", "B"]
def midi(f): return 69+12*math.log2(f/440)
def place(m):
    n = NAMES[int(round(m)) % 12]; return STEP[n[0]]+7*(int(round(m))//12-1), n[1:]
def nhead(d, x, ybot, g, m, dur=1, c=PENCIL, clef="g", stem=True, acc=True):
    """note at midi m; ybot = bottom line. treble bottom line E4, bass G2"""
    s, ac = place(m); base = STEP["E"]+7*4 if clef == "g" else STEP["G"]+7*2; p = s-base; y = ybot-p*g/2; j = rng.uniform(-.05, .05)*g
    for q in range(-2, p-1, -2): d.line([(x-g*.95, ybot-q*g/2), (x+g*.95, ybot-q*g/2)], fill=c, width=max(1, int(g*.09)))
    for q in range(10, p+1, 2): d.line([(x-g*.95, ybot-q*g/2), (x+g*.95, ybot-q*g/2)], fill=c, width=max(1, int(g*.09)))
    e = [(x+g*(.62*math.cos(t)*math.cos(.4)-.42*math.sin(t)*math.sin(.4)), y+j-g*(.62*math.cos(t)*math.sin(.4)+.42*math.sin(t)*math.cos(.4))) for t in np.linspace(0, 6.28, 24)]
    d.polygon(e, fill=c if dur <= 1 else None, outline=c); dur > 1 and d.line(e+e[:1], fill=c, width=max(1, int(g*.14)))
    if ac and acc: d.text((x-g*1.25, y), ac, font=font("music", g*2.3), fill=c, anchor="mm")
    if stem and dur < 4:
        up = p < 4; sx = x+(g*.55 if up else -g*.55); ye = y-(3.3*g if up else -3.3*g); d.line([(sx, y), (sx+j*.5, ye)], fill=c, width=max(1, int(g*.11)))
        if dur <= .5: d.line([(sx, ye), (sx+g*.7, ye+(g*1.1 if up else -g*1.1))], fill=c, width=max(1, int(g*.14)))
        return sx, ye
    return x, y
def clefs(d, x, ytop, g, flats=3, c=(70, 66, 64)):
    d.text((x, ytop+g*3), CLEF["g"], font=font("music", g*4), fill=c, anchor="ls")
    for i, (p) in enumerate((4, 7, 3)[:flats]): d.text((x+g*3.4+i*g*.95, ytop+4*g-p*g/2), FLAT, font=font("music", g*2.3), fill=c, anchor="mm")
