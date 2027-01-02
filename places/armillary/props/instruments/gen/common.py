import sys, json, numpy as np, math
from kit import *; import art as A; from art import *
P = np.array
def table(p, w, d, h, mat="oak", leg=.055, apron=.09, top=.03, stretch=True, inset=.03, over=.0):
    p.box(mat, 0, h-top, 0, w, top, d, .005); m2 = {"oak": "oakv", "mahog": "mahogv"}.get(mat, mat)
    for sx in (-1, 1):
        for sz in (-1, 1): p.box(m2, sx*(w/2-inset-leg/2), 0, sz*(d/2-inset-leg/2), leg, h-top, leg, .004)
    for sz in (-1, 1): p.box(mat, 0, h-top-apron, sz*(d/2-inset-leg/2), w-2*inset-2*leg, apron, .022, .002)
    for sx in (-1, 1): p.box(mat, sx*(w/2-inset-leg/2), h-top-apron, 0, .022, apron, d-2*inset-2*leg, .002)
    if stretch:
        for sx in (-1, 1): p.box(mat, sx*(w/2-inset-leg/2), .13, 0, .03, .045, d-2*inset-2*leg, .003)
        p.box(mat, 0, .135, 0, w-2*inset-leg, .035, .03, .003)
def cabinet(p, w, d, h, mat="oak", rows=((1, .3),), kick=.07, top=.03, pull="brass", body=None, y0=0, label=True):
    """carcass with proud drawer/door fronts. rows = (columns, height share) from the top"""
    m2 = {"oak": "oakv", "mahog": "mahogv"}.get(mat, mat); topm = body or mat
    p.box("dark", 0, y0, -.01, w-.06, kick, d-.05, .002); p.box(m2, 0, y0+kick, 0, w, h-kick-top, d, .004); p.box(topm, 0, y0+h-top, .006, w+.02, top, d+.025, .005)
    H = h-kick-top-.03; y = y0+h-top-.015
    for n, sh in rows:
        hh = H*sh; cw = (w-.04)/n
        for i in range(n):
            x = -w/2+.02+cw*(i+.5); p.box(mat, x, y-hh+.008, d/2, cw-.016, hh-.016, .018, .003)
            z = d/2+.009
            if label: p.box(pull, x, y-hh*.42, z, .075, .034, .004, .001); p.box("paper", x, y-hh*.42+.006, z+.002, .06, .022, .002, .0004)
            with p.at(x, y-hh*.42-.022, z): p.tube(pull, [(-.034, 0, 0), (-.03, 0, .018), (.03, 0, .018), (.034, 0, 0)], .0035, 8)
        y -= hh
def caseglass(p, w, d, h, y, bar=.012, mat="brass", lid=None):
    """glazed case: bars, panes"""
    for sx in (-1, 1):
        for sz in (-1, 1): p.box(mat, sx*(w/2-bar/2), y, sz*(d/2-bar/2), bar, h, bar, .0015)
    for yy in (y, y+h-bar):
        for sz in (-1, 1): p.box(mat, 0, yy, sz*(d/2-bar/2), w, bar, bar, .0015)
        for sx in (-1, 1): p.box(mat, sx*(w/2-bar/2), yy, 0, bar, bar, d, .0015)
    for sz in (-1, 1): p.box("glass", 0, y+bar, sz*(d/2-bar/2), w-2*bar, h-2*bar, .002, 0)
    for sx in (-1, 1): p.box("glass", sx*(w/2-bar/2), y+bar, 0, .002, h-2*bar, d-2*bar, 0)
    if lid: p.box(lid, 0, y+h, 0, w+.02, .02, d+.02, .006)
    else: p.box("glass", 0, y+h-bar/2, 0, w-2*bar, .002, d-2*bar, 0)
def lev(p, pts, h=.03, r=.008, mat="brass"):
    """three levelling screws"""
    for x, z in pts: p.cyl(mat, (x, 0, z), (x, .006, z), r*1.8); p.cyl(mat, (x, 0, z), (x, h+.014, z), r*.45, seg=10); p.cyl(mat, (x, h*.45, z), (x, h*.45+.007, z), r*1.7, seg=24)
def post(p, x, y, z, h=.03, r=.006, mat="brass"):
    """binding post"""
    with p.at(x, y, z): p.lathe(mat, [(0, 0), (r*1.4, 0), (r*1.4, h*.15), (r*.6, h*.2), (r*.6, h*.45), (r, h*.5), (r*1.05, h*.8), (r*.7, h), (0, h)], 16)
def flat(p, img, x, y, z, w, h, ry=0, mat="art", lift=.0006, curl=0, back=None):
    """a sheet lying on a top: its head points away (-z). curl lifts the far and near edges"""
    with p.at(x, y+lift, z, rx=-90, rz=0, ry=ry):
        n = 9 if curl else 2; v = np.linspace(-1, 1, n); u = np.linspace(-1, 1, 5 if curl else 2)
        Q = [[(a*w/2, -b*h/2, curl*(max(0, abs(b)-.55)/.45)**2+curl*.35*(max(0, a*(1 if b > 0 else -1)-.5)/.5)**2) for a in u] for b in v]; p.sheet(img, Q, mat, back)
def platef(p, t, x, y, z, h=.014, **k): im = plate(t, h, **k); p.art(im, x, y, z+.0008, im.mw, im.mh); return im
def slide_rule(p, x, y, z, ry=0, L=.28):
    im = new(L, .036, (226, 220, 200), 4200); d = ImageDraw.Draw(im); HH, W = im.height, im.width
    for r0, dirn, yb in ((1, 1, .30), (1, -1, .36), (1, -1, .66), (1, 1, .72)):
        for dec in range(1, 10):
            for s in range(10):
                v = dec+s/10; xx = W*(.05+.9*math.log10(v)); l = .1 if s == 0 else (.075 if s == 5 else .05); d.line([(xx, HH*yb), (xx, HH*(yb-dirn*l))], fill=INK, width=2)
                if s == 0: text(d, (xx, HH*(yb-dirn*.155)), str(dec), font("sans", HH*.11))
    for yy in (.33, .69): d.line([(0, HH*yy), (W, HH*yy)], fill=(120, 110, 90), width=3)
    with p.at(x, y, z, ry=ry):
        p.box("mahog", 0, 0, 0, L, .009, .036, .0015); flat(p, im, 0, .0092, 0, L, .036); p.box("glass", .03, .0095, 0, .03, .002, .042, .0005)
        for sz in (-1, 1): p.box("nickel", .03, .002, sz*.0195, .032, .011, .0035, .0006)
def cup(p, x, y, z, r=.041, h=.085, coffee=True, mat="cream"):
    with p.at(x, y, z):
        p.lathe(mat, [(0, 0), (r*.92, 0), (r, .006), (r, h), (r-.003, h), (r-.004, .012), (0, .01)], 32); p.tube(mat, [(r-.002, h*.82, 0), (r+.026, h*.74, 0), (r+.026, h*.38, 0), (r-.002, h*.25, 0)], .0045)
        p.ring("dark", r-.001, .002, (0, h, 0)); coffee and p.cyl("leather", (0, .02, 0), (0, h*.55, 0), r-.005, seg=28)
def pencil(p, x, y, z, ry=0, L=.16, mat="green"):
    with p.at(x, y+.0036, z, ry=ry): p.cyl(mat, (-L/2, 0, 0), (L/2-.018, 0, 0), .0036, seg=6, bev=0); p.cyl("oak", (L/2-.018, 0, 0), (L/2-.003, 0, 0), .0036, .0008, seg=8, bev=0); p.cyl("black", (L/2-.004, 0, 0), (L/2, 0, 0), .0009, .0002, seg=6, bev=0)
def spool_labels(): pass
def run(fns):
    want = sys.argv[1:]; f = H/"gen/catalog.json"; c = json.loads(f.read_text()) if f.exists() else {}
    for fn in fns:
        if want and fn.__name__ not in want: continue
        r = fn(); c[r["name"]] = r
    f.write_text(json.dumps(c, indent=1))
def arcstrip(p, img, r0, r1, a0, a1, z=0, mat="art", n=32):
    """bend a strip image round an arc in the xy plane, facing +z; image left = a0 (deg, ccw from +x), image top = r1"""
    if not any(j is img for j in p.imgs): p.imgs.append(img)
    k = next(i for i, j in enumerate(p.imgs) if j is img); th = np.radians(np.linspace(a0, a1, n)); u = np.linspace(0, 1, n)
    p.grid(f"{mat}#{k}", [[(r*math.cos(t), r*math.sin(t), z) for t in th] for r in (r1, r0)], uv=[[(a, b) for a in u] for b in (0, 1)], N=np.tile([0, 0, 1.], (2, n, 1)))
def strip(L, h, lo, hi, major, minor, k=2600, bg=SILVER, fmt=lambda v: f"{v:g}", bottom=False, mid=None):
    """engraved straight scale from lo to hi"""
    im = new(L, h, bg, k); d = ImageDraw.Draw(im); W_, H_ = im.size; n = int(round(abs(hi-lo)/minor))
    for i in range(n+1):
        v = lo+(hi-lo)*i/n; x = W_*(.01+.98*i/n); big = abs(v/major-round(v/major)) < 1e-6; l = .42 if big else (.3 if mid and abs(v/mid-round(v/mid)) < 1e-6 else .2)
        d.line([(x, H_ if bottom else 0), (x, H_*(1-l) if bottom else H_*l)], fill=INK, width=max(1, int(H_*.02)))
        if big and 0 < i < n: text(d, (x, H_*(.3 if bottom else .72)), fmt(v), font("serif", H_*.36))
    return im
def wheel(p, x, y, z, R=.06, axis="z", rim=.006, mat="black", spokes=3, handle=True):
    """handwheel facing +z (axis z) or turned by the caller"""
    with p.at(x, y, z, rx=90):
        p.ring(mat, R, rim, (0, .022, 0), seg=40); p.cyl("nickel", (0, 0, 0), (0, .034, 0), R*.16+.004)
        for i in range(spokes):
            a = i*2*math.pi/spokes+.4; p.cyl("nickel", (0, .022, 0), (R*math.cos(a), .022, R*math.sin(a)), rim*.7, seg=8)
        if handle: p.cyl(mat, (R*.97, .026, 0), (R*.97, .026+R*.7, 0), rim*1.1, rim*1.5, seg=14)
def photo(n, w, h, k=2600, crop=None, border=.05, foot=0, tone=1.0, warm=(1, .97, .9)):
    im = Image.open(H/f"src/{n}.png").convert("L"); W_, H_ = im.size
    if crop: im = im.crop([int(crop[0]*W_), int(crop[1]*H_), int(crop[2]*W_), int(crop[3]*H_)])
    pw, ph = int(w*k), int(h*k); b = int(border*min(pw, ph)); a = np.asarray(im.resize((pw-2*b, ph-2*b-int(foot*ph)), Image.LANCZOS)).astype(float)/255; a = 1-(1-a)*tone
    out = np.ones((ph, pw))*.9; out[b:ph-b-int(foot*ph), b:pw-b] = .06+.86*a; return Image.fromarray((out[..., None]*np.array(warm)*255).clip(0, 255).astype("uint8"))
