"""Exact flat art for the Sun hall: the two maps, scope data, recorder strip, teleprinter sheet.
Run dump_field.mjs first.   uv run --with numpy,pillow,matplotlib,scipy gen/art.py <field dir>"""
import numpy as np, sys, pathlib, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.ndimage import gaussian_filter, zoom
F = pathlib.Path(sys.argv[1]); HERE = pathlib.Path(__file__).resolve().parents[1]; ART = HERE/"art"
FONTS = HERE.parents[3]/"assets/shared/fonts"
gothic = lambda s, k="": ImageFont.truetype(str(FONTS/f"routed-gothic{k}.ttf"), s)
hand = lambda s: ImageFont.truetype(str(FONTS/"Caveat.ttf"), s)
rd = lambda n: np.fromfile(F/f"{n}.f32", np.float32)
H, G = rd("H").reshape(256,256), rd("G").reshape(256,256)

# ---- the field at flight level from the ghost, then focused back down as the machine does it (em/SPEC.md section 3-4)
k1 = np.fft.fftfreq(256, 50.0)*2*np.pi; KX, KZ = np.meshgrid(k1, k1); K = np.hypot(KX, KZ)
T = K*np.exp(-K*1200); b = np.fft.ifft2(np.fft.fft2(G)*T).real
b += np.random.default_rng(3).normal(0, .004*np.abs(b).max(), b.shape)
mt = T.max(); est = np.fft.ifft2(np.fft.fft2(b)*T*np.exp(-(K*130)**2)/(T*T+(.03*mt)**2)).real
extra = gaussian_filter(G-np.roll(H,(-14,22),(0,1)), 3); pz, px = np.unravel_index(extra.argmax(), extra.shape)
# bring the ghost's extra peak (nothing optical there) to 30 % across, 42 % down
dx, dz = int(256*.30)-px, int(256*.40)-pz
H, est, Gr = [np.roll(a,(dz,dx),(0,1)) for a in (H, est, G)]
W, HH = 2560, 2048; rows = 205       # 1.40 x 1.12 m of paper, 12.8 x 10.2 km
up = lambda a: zoom(a[:rows], (HH/8/rows, W/8/256), order=3)

def ink(name, draw):
    fig = plt.figure(figsize=(W/200, HH/200), dpi=200); ax = fig.add_axes([0,0,1,1]); ax.axis("off"); ax.set_xlim(0,W/8); ax.set_ylim(HH/8,0)
    draw(ax); fig.savefig(ART/name, transparent=True); plt.close(fig)
    im = Image.open(ART/name).convert("RGBA"); a = np.array(im); m = np.zeros(a.shape[:2],bool); m[44:HH-44,44:W-44] = True; m[HH-330:,W-900:] = False; a[...,3][~m] = 0
    a[...,:3][a[...,3]==0] = (60,40,70) if "magnetic" in name else (43,33,24); Image.fromarray(a).save(ART/name)
h, e = up(H), up(est); e = (e-e.mean())/e.std()
def optical(ax):
    hs = gaussian_filter(h, 1.2)
    ax.contour(hs, levels=np.arange(40,900,40), colors="#2b2118", linewidths=.55)
    ax.contour(hs, levels=np.arange(200,900,200), colors="#1c140d", linewidths=1.35)
    gy, gx = np.gradient(hs); s = np.hypot(gx, gy); rng = np.random.default_rng(1)        # hachures on the steep flanks facing away from the light
    for _ in range(5200):
        y, x = rng.integers(4, h.shape[0]-4), rng.integers(4, h.shape[1]-4)
        if s[y,x] > 7 and gx[y,x]-gy[y,x]*.6 < 0:
            d = np.array([gx[y,x], gy[y,x]])/s[y,x]; l = 2.6; ax.plot([x, x-d[0]*l], [y, y-d[1]*l], color="#33261a", lw=.45)
def magnetic(ax):
    es = gaussian_filter(e, 1.2)
    ax.contour(es, levels=np.arange(.25,5,.25), colors="#4a2f9a", linewidths=.7)
    ax.contour(es, levels=np.arange(1,5,1), colors="#3a1f8e", linewidths=1.7)
    ax.contour(es, levels=np.arange(-3,0,.25), colors="#b2321f", linewidths=.7, linestyles="solid")
    ax.contour(es, levels=[0], colors="#6a5b55", linewidths=1.0, linestyles="dashed")
ink("map_optical_ink.png", optical); ink("map_magnetic_ink.png", magnetic)

def sheet(name, title, sub, notes, tint):
    """the printed form the plot is drawn on, and the cartographer's pencil (always visible)"""
    im = Image.new("RGB", (W,HH), (232,224,203)); n = np.random.default_rng(5).normal(0,1,(HH//8,W//8)); n = zoom(gaussian_filter(n,3),8,order=1)
    im = Image.fromarray(np.clip(np.array(im)+n[...,None]*16,0,255).astype(np.uint8)); d = ImageDraw.Draw(im, "RGBA")
    for i in range(0,129): d.line([(i*20,0),(i*20,HH)], fill=tint+((70,) if i%8==0 else (22,)), width=2)
    for j in range(0,103): d.line([(0,j*20),(W,j*20)], fill=tint+((70,) if j%8==0 else (22,)), width=2)
    d.rectangle([30,30,W-30,HH-30], outline=(40,32,26,255), width=5); d.rectangle([44,44,W-44,HH-44], outline=(40,32,26,255), width=2)
    bx = W-900; d.rectangle([bx,HH-330,W-46,HH-46], fill=(232,224,203,255), outline=(40,32,26,255), width=4)
    d.text((bx+30,HH-312), title, font=gothic(104), fill=(36,28,22,255)); d.text((bx+30,HH-196), sub, font=gothic(50), fill=(36,28,22,255)); d.text((bx+30,HH-128), "SHEET 31    RUN 214    1 : 9 000", font=gothic(50), fill=(36,28,22,255))
    for txt,x,y,s in notes: d.text((x,y), txt, font=hand(s), fill=(52,50,58,215))
    return im, d
def ring(d, cx, cy, r, col, seed):
    rr = random.Random(seed)
    for k in range(3):
        ph = rr.random()*6; pts = [(cx+(r+rr.random()*4+8*np.sin(a*2+ph))*np.cos(a), cy+(r*.86+rr.random()*4+8*np.cos(a+ph))*np.sin(a)) for a in np.linspace(ph, ph+6.6, 60)]; d.line(pts, fill=col, width=6)
cx, cy = int(W*.30), int(.40*256/rows*HH); pen = (60,56,66,190); red = (176,40,30,215)
im,d = sheet("o","OPTICAL","THE RANGE BELOW",[("nothing here.",cx-120,cy+215,118),("looked again 4:10, still nothing",cx-260,cy+318,76)],(70,110,120)); ring(d,cx,cy,185,pen,1); im.save(ART/"map_optical_sheet.png")
im,d = sheet("m","MAGNETIC","THE GHOST RANGE",[("800 m, at least",cx-130,cy+215,118)],(70,110,120)); ring(d,cx,cy,185,red,2); im.save(ART/"map_magnetic_sheet.png")

# relief pictures for the two comparator scopes
def relief(a): gy,gx = np.gradient(a); s = (-gx*.8+gy*.6); s = s/np.abs(s).max(); return np.clip(.16+.55*(a-a.min())/(np.ptp(a))+.9*s,0,1)
img = np.stack([relief(zoom(H,2)), np.clip(relief(zoom(est,2))*.9,0,1), np.zeros((512,512))],2); Image.fromarray((img*255).astype(np.uint8)).save(ART/"relief.png")

# ---- scopes: 128 angles across, 600 tenths of a second down; R, G, B = Inner, Middle, Halo; 0.5 = no charge
s = rd("scope").reshape(600,3,128).transpose(0,2,1); s = s/(np.abs(s)+.7); x = np.linspace(0,1,40)[:,None,None]; s[-40:] = s[-40:]*(1-x)+s[:40]*x; s = s[20:-20] if False else s[40:]
Image.fromarray(((s*.5+.5)*255).round().astype(np.uint8)).save(ART/"scope_data.png")

# ---- recorder strip: time runs down (newest at the top), 4 lanes
p = rd("pens").reshape(1200,4); x = np.linspace(0,1,150)[:,None]; p[-150:] = p[-150:]*(1-x)+p[:150]*x; p = p[150:]
SW, SH = 1024, 3072; im = Image.new("RGB",(SW,SH),(233,225,203)); d = ImageDraw.Draw(im,"RGBA")
for i in range(0,33): d.line([(i*32,0),(i*32,SH)], fill=(150,90,70,120 if i%8==0 else 46), width=2)
for j in range(0,97): d.line([(0,j*32),(SW,j*32)], fill=(150,90,70,110 if j%8==0 else 46), width=2)
cols = [(28,40,92),(150,32,26),(30,88,56),(58,46,40)]; names = ["Halo current: the lift","Middle Loop: sideways","Inner Loop: along the track","turn of the Halo"]
for k in range(4):
    v = p[:,k]; v = (v-v.mean())/(np.ptp(v)) ; yy = np.linspace(0,SH,len(v)); pts = [(256*k+128+200*a, y) for a,y in zip(v,yy)]; d.line(pts, fill=cols[k]+(255,), width=5, joint="curve")
    for q in (300,1836):
        t = Image.new("L",(620,70),0); ImageDraw.Draw(t).text((0,0),names[k],font=hand(60),fill=255); t = t.rotate(90,expand=True); im.paste(Image.new("RGB",t.size,cols[k]), (256*k+6,q), t)
im.save(ART/"recorder_strip.png")

# ---- teleprinter
TW, TH = 1024, 2048; im = Image.new("RGB",(TW,TH),(236,229,208)); d = ImageDraw.Draw(im,"RGBA"); mono = ImageFont.truetype("/usr/share/fonts/liberation/LiberationMono-Regular.ttf", 30); rr = random.Random(4)
y = 30; n = 0; P0 = rd("pens").reshape(1200,4)
while y < TH-40:
    if n % 24 == 0: t = f"RUN 214  LINE {9+n//24:02d}  TRACK 072  FOCUS 1200 M"
    elif n % 24 == 1: t = "  KM   HALO  MIDDLE INNER  TURN  HEIGHT"
    elif n % 24 in (2,23): t = ""
    else:
        q = P0[(n*9)%1200]; t = f"{n*.45:5.1f} {q[0]*10:6.2f} {q[1]*10:6.2f} {q[2]*10:6.2f} {np.degrees(q[3]):5.1f}  {abs(int(700*(1+np.sin(n*.31))/2+rr.randint(0,30))):4d}" + ("  ***" if n%24 in (14,15) else "")
    for i,c in enumerate(t): d.text((70+i*21, y+rr.choice((-1,0,0,0,1))), c, font=mono, fill=(44,38,66,rr.randint(170,250)))
    y += 36; n += 1
for yy in range(20,TH,40): d.ellipse([14,yy-7,28,yy+7],fill=(60,52,44,255)); d.ellipse([TW-28,yy-7,TW-14,yy+7],fill=(60,52,44,255))
im.save(ART/"teleprint.png")
