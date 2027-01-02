"""Mesh + scene builder for the instruments. Everything is modelled facing +Z (front), x right, y up, metres.
Prop -> parts (separate meshes that can move) -> surfaces by material name; flat artwork is packed into one
atlas per prop. finish() writes mesh/<prop>_<part>.obj, art/<prop>.png and <prop>.tscn."""
import numpy as np, math, pathlib, contextlib
from PIL import Image, ImageDraw, ImageFont
H = pathlib.Path(__file__).resolve().parent.parent; ROOT = H.parents[3]; RES = "res://places/armillary/props/instruments/"
PAL = "res://places/armillary/materials/"; FONTS = ROOT/"assets/shared/fonts"
MAT = {k: PAL+v+".tres" for k, v in dict(cream="enamel_cream_local", green="enamel_green_local", grey="steel_greygreen_local", rib="steel_rib_local",
  ivory="steel_cream_local", black="bakelite_local", brass="brass_local", steel="steel_bright_local", dark="steel_lattice_local", oak="oak_joinery_h_local", oakv="oak_joinery_v_local",
  leather="leather_local", felt="felt_green_local", paper="paper_local", oat="wool_oat_local", navy="wool_navy_local", cork="cork_local", slate="slate_local").items()}
MAT |= {k: RES+f"materials/{k}.tres" for k in "amberg mahog mahogv wire glass lens void stone cloth warm red nickel rubber amber cotton mirror tape".split()}
GREY = (.5, .5, .5)
def font(name, px): return ImageFont.truetype(str({"hand": FONTS/"Caveat.ttf", "sans": FONTS/"IBMPlexSansCondensed-SemiBold.ttf", "serif": FONTS/"EBGaramond.ttf", "ital": FONTS/"EBGaramond-Italic.ttf", "music": pathlib.Path("/usr/share/fonts/noto/NotoMusic-Regular.ttf")}[name]), int(px))
def rot(rx=0, ry=0, rz=0):
    a, b, c = np.radians([rx, ry, rz]); ca, sa, cb, sb, cc, sc = np.cos(a), np.sin(a), np.cos(b), np.sin(b), np.cos(c), np.sin(c)
    return np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])@np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])@np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
def frame(d):
    """rotation taking +Y to direction d"""
    d = np.asarray(d, float); d = d/np.linalg.norm(d); a = np.array([0, 0, 1.]) if abs(d[2]) < .9 else np.array([1., 0, 0])
    x = np.cross(d, a); x /= np.linalg.norm(x); return np.stack([x, d, np.cross(x, d)], 1)
class Part:
    def __init__(s, name, pos=(0, 0, 0), script=None, parent=None, **props): s.name, s.pos, s.script, s.props, s.surf, s.parent, s.shadow = name, pos, script, props, {}, parent, True
class Prop:
    def __init__(s, name, summary, fit=""):
        s.name, s.summary, s.fit = name, summary, fit; s.R, s.T = np.eye(3), np.zeros(3); s.parts = [Part("Mesh")]; s.cur = s.parts[0]; s.imgs = []; s.cols = []; s.nodes = []; s.ext = {}; s.sub = []
    @contextlib.contextmanager
    def at(s, x=0, y=0, z=0, rx=0, ry=0, rz=0, R=None):
        o = s.R, s.T; s.T = s.T+s.R@np.array([x, y, z], float); s.R = s.R@(rot(rx, ry, rz) if R is None else R)
        try: yield s
        finally: s.R, s.T = o
    @contextlib.contextmanager
    def part(s, name, pos=(0, 0, 0), rx=0, ry=0, rz=0, script=None, parent=None, **props):
        """geometry inside is relative to the part's own origin (so it can turn about it); placed in the current frame"""
        p = Part(name, None, script, parent, **props); p.pos = s.T+s.R@np.array(pos, float); p.R = s.R@rot(rx, ry, rz); s.parts.append(p); o = s.cur, s.R, s.T; s.cur, s.R, s.T = p, np.eye(3), np.zeros(3)
        try: yield s
        finally: s.cur, s.R, s.T = o
    def raw(s, mat, P, N, U, F):
        d = s.cur.surf.setdefault(mat, []); d.append(((np.asarray(P, float)@s.R.T)+s.T, np.asarray(N, float)@s.R.T, np.asarray(U, float), np.asarray(F, int)))
    def grid(s, mat, P, flip=False, uv=None, N=None, two=False):
        """P[v,u,3]; normal = dP/du x dP/dv (flip to reverse)"""
        P = np.asarray(P, float); r, c = P.shape[:2]
        if N is None:
            N = np.cross(np.gradient(P, axis=1), np.gradient(P, axis=0))
            if np.allclose(P[:, 0], P[:, -1], atol=1e-6): a = N[:, 0]+N[:, -1]; N[:, 0] = a; N[:, -1] = a
            L = np.linalg.norm(N, axis=2, keepdims=True); N = N/np.maximum(L, 1e-12)
            if flip: N = -N
        if uv is None:
            du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).max(0))]; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).max(1))]
            uv = np.stack(np.meshgrid(du, dv), 2)
        i, j = np.meshgrid(np.arange(r-1), np.arange(c-1), indexing="ij"); a = (i*c+j).ravel(); b = a+1; d = a+c; e = d+1
        F = np.r_[np.c_[a, b, e], np.c_[a, e, d]]; Q = P.reshape(-1, 3); K = N.reshape(-1, 3)
        g = np.cross(Q[F[:, 1]]-Q[F[:, 0]], Q[F[:, 2]]-Q[F[:, 0]]); ok = np.linalg.norm(g, axis=1) > 1e-12; F, g = F[ok], g[ok]
        bad = (g*K[F].sum(1)).sum(1) < 0; F[bad] = F[bad][:, ::-1]
        s.raw(mat, Q, K, np.asarray(uv).reshape(-1, 2), F)
        if two: s.raw(two if isinstance(two, str) else mat, Q-K*.0004, -K, np.asarray(uv).reshape(-1, 2), F[:, ::-1])
    def lathe(s, mat, prof, seg=32, crease=32, sweep=(0, 360)):
        """profile [(r,y)] from the bottom axis outward, up, and back in: that order faces outward"""
        p = np.array(prof, float); k = np.linalg.norm(np.diff(p, axis=0), axis=1) > 1e-9; p = p[np.r_[True, k]]
        t = np.diff(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); cut = [0]+[i for i in range(1, len(p)-1) if t[i-1]@t[i] < math.cos(math.radians(crease))]+[len(p)-1]
        th = np.radians(np.linspace(*sweep, seg+1)); C, S = np.cos(th), np.sin(th); v = 0
        for a, b in zip(cut, cut[1:]):
            q = p[a:b+1]; tt = t[a:b]; m = np.vstack([tt[:1], (tt[1:]+tt[:-1])/2, tt[-1:]]); m /= np.linalg.norm(m, axis=1, keepdims=True); n = np.stack([m[:, 1], -m[:, 0]], 1)
            f = lambda r, y: np.stack([np.outer(r, C), np.repeat(y[:, None], seg+1, 1), -np.outer(r, S)], 2)
            L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]; rr = max(q[:, 0].max(), .001)
            s.grid(mat, f(q[:, 0], q[:, 1]), N=f(n[:, 0], n[:, 1]), uv=np.stack(np.meshgrid(th*rr, v+L), 2)); v += L[-1]
    def cyl(s, mat, a, b, r, r2=None, seg=20, bev=None):
        a, b = np.array(a, float), np.array(b, float); h = np.linalg.norm(b-a); r2 = r if r2 is None else r2; e = min(r*.15, .003) if bev is None else bev
        with s.at(*a, R=frame(b-a)): s.lathe(mat, [(0, 0), (r-e, 0), (r, e), (r2, h-e), (r2-e, h), (0, h)], seg)
    def rod(s, mat, *pts, r=.005, seg=10):
        for a, b in zip(pts, pts[1:]): s.cyl(mat, a, b, r, seg=seg)
    def ball(s, mat, c, r, sy=1, seg=20):
        with s.at(*c): s.lathe(mat, [(r*math.sin(t), -r*sy*math.cos(t)) for t in np.linspace(0, math.pi, seg//2+1)], seg)
    def ring(s, mat, R, r, c=(0, 0, 0), axis=(0, 1, 0), w=None, seg=48):
        """torus; with w it becomes a flat band r thick (radial) and w wide (axial)"""
        with s.at(*c, R=frame(axis)):
            if w is None: s.lathe(mat, [(R+r*math.cos(t), r*math.sin(t)) for t in np.linspace(-math.pi, math.pi, 13)], seg, crease=80)
            else: e = min(r, w)*.12; s.lathe(mat, [(R-r/2, w/2-e), (R-r/2, -w/2+e), (R-r/2+e, -w/2), (R+r/2-e, -w/2), (R+r/2, -w/2+e), (R+r/2, w/2-e), (R+r/2-e, w/2), (R-r/2+e, w/2), (R-r/2, w/2-e)], seg)
    def tube(s, mat, pts, r, seg=10, smooth=True):
        """smooth tube through points (Catmull-Rom)"""
        P = np.array(pts, float)
        if smooth and len(P) > 2:
            Q = np.vstack([2*P[0]-P[1], P, 2*P[-1]-P[-2]]); o = []
            for i in range(1, len(Q)-2):
                for t in np.linspace(0, 1, 8, endpoint=False): a, b, c, d = Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
            P = np.vstack([o, P[-1:]])
        T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T[0], [0, 1, 0] if abs(T[0][1]) < .9 else [1, 0, 0]); rows = []; Ns = []; th = np.linspace(0, 2*np.pi, seg+1)
        for p, t in zip(P, T): u = u-t*(u@t); u /= np.linalg.norm(u); w = np.cross(t, u); n = np.outer(np.cos(th), u)+np.outer(np.sin(th), w); rows.append(p+r*n); Ns.append(n)
        s.grid(mat, rows, N=np.array(Ns))
        for p, t in ((P[0], -T[0]), (P[-1], T[-1])):
            with s.at(*p, R=frame(t)): s.lathe(mat, [(r, 0), (0, r*.3)], seg)
    def box(s, mat, x, y, z, w, h, d, bev=.004):
        """x, z = centre; y = underside. Chamfered edges."""
        e = min(bev, w/2.01, h/2.01, d/2.01); hx = np.array([w, h, d])/2; c = np.array([x, y+h/2, z]); P = []; N = []; U = []; F = []
        def poly(q, n):
            b = len(P); n = np.array(n, float); n /= np.linalg.norm(n); q = [np.array(v) for v in q]; g = np.cross(q[1]-q[0], q[2]-q[0])
            if g@n < 0: q = q[::-1]
            a = np.cross(n, [0, 1, 0] if abs(n[1]) < .9 else [0, 0, 1]); a /= np.linalg.norm(a); t = np.cross(n, a)
            for v in q: P.append(v+c); N.append(n); U.append((v@a, v@t))
            for k in range(1, len(q)-1): F.append((b, b+k, b+k+1))
        for ax in range(3):
            i, j = (ax+1) % 3, (ax+2) % 3
            for sg in (-1, 1):
                q = []
                for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = np.zeros(3); v[ax] = sg*hx[ax]; v[i] = a*(hx[i]-e); v[j] = b*(hx[j]-e); q.append(v)
                n = np.zeros(3); n[ax] = sg; poly(q, n)
                for sh in (-1, 1):
                    if e > .0006:
                        q = []
                        for l in (-1, 1): v = np.zeros(3); v[ax] = sg*hx[ax]; v[i] = sh*(hx[i]-e); v[j] = l*(hx[j]-e); q.append(v)
                        for l in (1, -1): v = np.zeros(3); v[ax] = sg*(hx[ax]-e); v[i] = sh*hx[i]; v[j] = l*(hx[j]-e); q.append(v)
                        n = np.zeros(3); n[ax] = sg; n[i] = sh; poly(q, n)
        if e > .0006:
            for a in (-1, 1):
                for b in (-1, 1):
                    for d_ in (-1, 1): g = np.array([a, b, d_]); q = [g*(hx-e*np.array(k)) for k in ((0, 1, 1), (1, 0, 1), (1, 1, 0))]; poly(q, g)
        s.raw(mat, P, N, U, F)
    def soft(s, mat, x, y, z, w, h, d, p=4, crown=.0, n=14):
        """cushion: a superellipsoid; y = underside"""
        sp = lambda v, e: np.sign(v)*np.abs(v)**e; a = np.linspace(-np.pi/2, np.pi/2, n+1); b = np.linspace(-np.pi, np.pi, 2*n+1); A, B = np.meshgrid(a, b, indexing="ij"); e = 2/p
        X = sp(np.cos(A), e*.8)*sp(np.cos(B), e); Z = sp(np.cos(A), e*.8)*sp(np.sin(B), e); Y = sp(np.sin(A), e*1.3); Y = Y*(1+crown*(1-X**2)*(1-Z**2)*(Y > 0))
        P = np.stack([x+X*w/2, y+h/2+Y*h/2, z+Z*d/2], 2); s.grid(mat, P, flip=True)
    def prism(s, mat, poly, z0, z1, hole=None):
        """extrude a simple polygon (x,y) from z0 to z1"""
        if hole:      # frame: hole has as many corners as the outline, in the same order
            O, I = np.array(poly, float), np.array(hole, float); n = len(O); assert n == len(I)
            for i in range(n):
                j = (i+1) % n
                for z, sg in ((z1, 1), (z0, -1)): s.raw(mat, [(*O[i], z), (*O[j], z), (*I[j], z), (*I[i], z)], [(0, 0, sg)]*4, [tuple(q) for q in (O[i], O[j], I[j], I[i])], [(0, 1, 2), (0, 2, 3)] if sg > 0 else [(2, 1, 0), (3, 2, 0)])
                for A_, B_, g in ((O[i], O[j], 1), (I[j], I[i], 1)):
                    e = B_-A_; L = np.linalg.norm(e)
                    if L > 1e-9: s.raw(mat, [(*A_, z0), (*B_, z0), (*B_, z1), (*A_, z1)], [[e[1]/L, -e[0]/L, 0]]*4, [(0, 0), (L, 0), (L, z1-z0), (0, z1-z0)], [(0, 1, 2), (0, 2, 3)])
            return
        q = [np.array(v, float) for v in poly]; ar = sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(q, q[1:]+q[:1])); q = q if ar > 0 else q[::-1]; idx = list(range(len(q))); T = []
        cr = lambda a, b, c: (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]); guard = 0
        while len(idx) > 3 and guard < 4000:
            guard += 1
            for k in range(len(idx)):
                i, j, l = idx[k-1], idx[k], idx[(k+1) % len(idx)]; a, b, c = q[i], q[j], q[l]
                if cr(a, b, c) <= 1e-14: continue
                if any(cr(a, b, q[m]) > -1e-14 and cr(b, c, q[m]) > -1e-14 and cr(c, a, q[m]) > -1e-14 for m in idx if m not in (i, j, l)): continue
                T.append((i, j, l)); idx.pop(k); break
            else: break
        T.append(tuple(idx[:3])); Q = np.array(q); n = len(q)
        for z, sg in ((z1, 1), (z0, -1)): s.raw(mat, np.c_[Q, np.full(n, z)], np.tile([0, 0, sg], (n, 1)), Q, [t if sg > 0 else t[::-1] for t in T])
        for a, b in zip(q, q[1:]+q[:1]):
            e = b-a; L = np.linalg.norm(e)
            if L < 1e-9: continue
            nn = [e[1]/L, -e[0]/L, 0]; s.raw(mat, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)], [nn]*4, [(0, 0), (L, 0), (L, z1-z0), (0, z1-z0)], [(0, 1, 2), (0, 2, 3)])
    # ---- artwork
    def sheet(s, img, P, mat="art", back="paper", flip=False):
        """P[v,u,3]: v from the image's top row down. Curved paper."""
        P = np.asarray(P, float); r, c = P.shape[:2]; U = np.stack(np.meshgrid(np.linspace(0, 1, c), np.linspace(0, 1, r)), 2)
        k = next((i for i, j in enumerate(s.imgs) if j is img), None)
        if k is None: k = len(s.imgs); s.imgs.append(img)
        N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); N = -N if flip else N
        s.grid(f"{mat}#{k}", P, uv=U, N=N)
        if back: s.grid(back, P-N*.0006, N=-N)
    def art(s, img, x, y, z, w, h, mat="art", back=None):
        """flat picture facing +Z, centred on x,y"""
        a, b = w/2, h/2; s.sheet(img, [[(x-a, y+b, z), (x+a, y+b, z)], [(x-a, y-b, z), (x+a, y-b, z)]], mat, back)
    def disc(s, img, x, y, z, r, mat="art", seg=40):
        k = next((i for i, j in enumerate(s.imgs) if j is img), None)
        if k is None: k = len(s.imgs); s.imgs.append(img)
        t = np.linspace(0, 2*np.pi, seg, endpoint=False); P = np.r_[[[x, y, z]], np.c_[x+r*np.cos(t), y+r*np.sin(t), np.full(seg, z)]]; U = np.r_[[[.5, .5]], np.c_[.5+.5*np.cos(t), .5-.5*np.sin(t)]]
        s.raw(f"{mat}#{k}", P, np.tile([0, 0, 1], (seg+1, 1)), U, [(0, 1+i, 1+(i+1) % seg) for i in range(seg)])
    # ---- repeated bits
    def dial(s, img, x, y, z, r, ang=None, bez="black", mat="art", glass=True, hub="black"):
        """round meter on a panel whose face is at z. ang = needle, degrees clockwise from up"""
        with s.at(x, y, z, rx=90): s.lathe(bez, [(r*1.0, 0), (r*1.16, 0), (r*1.16, r*.1), (r*1.08, r*.2), (r, r*.17), (r*.97, r*.03)], 40)
        s.disc(img, x, y, z+r*.03, r*.985, mat)
        if ang is not None:
            with s.at(x, y, z+r*.09, rz=-ang): s.box("red_ink" if bez == "never" else "black", 0, -r*.18, 0, r*.045, r*.98, r*.03, .0002); s.cyl(hub, (0, 0, -r*.03), (0, 0, r*.04), r*.07)
        if glass: s.cyl("glass", (x, y, z+r*.13), (x, y, z+r*.135), r*.99, seg=40, bev=0)
    def knob(s, x, y, z, r=.018, ang=0, skirt=True, mat="black", fl=18):
        with s.at(x, y, z, rx=90):
            if skirt: s.lathe(mat, [(0, 0), (r*1.35, 0), (r*1.35, r*.12), (r*1.05, r*.32), (0, r*.32)], 28)
            n = fl*4; t = np.linspace(0, 2*np.pi, n+1); rr = r*(1-.06*(.5+.5*np.sign(np.sin(t*fl)))); f = lambda k, y: np.stack([rr*k*np.cos(t), np.full(n+1, y), -rr*k*np.sin(t)], 1)
            s.grid(mat, [f(1, r*.3), f(1, r*1.05), f(.92, r*1.15)]); s.lathe(mat, [(r*.9, r*1.14), (0, r*1.17)], 28)
            with s.at(0, r*1.17, 0, ry=ang): s.box("ivory", 0, 0, -r*.5, r*.09, r*.03, r*.75, .0003)
    def screws(s, pts, z, r=.004, mat="nickel"):
        for x, y in pts: s.cyl(mat, (x, y, z), (x, y, z+r*.5), r, seg=12)
    def lamp(s, x, y, z, r=.008, mat="amber"):
        s.cyl("nickel", (x, y, z), (x, y, z+r*.5), r*1.35, seg=16)
        with s.at(x, y, z+r*.5, rx=90): s.lathe(mat, [(r, 0), (r, r*.5), (r*.75, r*1.1), (0, r*1.35)], 16)
    def foot(s, x, z, r=.02, h=.02, mat="rubber"): s.cyl(mat, (x, 0, z), (x, h, z), r, r*.85)
    def col(s, x, y, z, w, h, d, ry=0): s.cols.append((s.T+s.R@np.array([x, y+h/2, z]), (w, h, d), ry))
    # ---- scene text
    def e(s, typ, path): return f'ExtResource("{s.ext.setdefault((typ, path), f"e{len(s.ext)}")}")'
    def node(s, name, typ=None, pos=None, rx=0, ry=0, rz=0, parent=".", inst=None, **kw):
        l = f'[node name="{name}"'+(f' type="{typ}"' if typ else "")+f' parent="{parent}"'+(f' instance={s.e("PackedScene", inst)}' if inst else "")+"]"
        if pos is not None: l += "\n"+xf(s.R@rot(rx, ry, rz), s.T+s.R@np.array(pos, float))
        s.nodes.append(l+"".join(f"\n{k.replace('__', '/')} = {val(v)}" for k, v in kw.items())+"\n")
    def omni(s, name, pos, energy, rng, color="Color(1, 0.85, 0.69, 1)", **kw): s.node(name, "OmniLight3D", pos, light_color=Raw(color), light_energy=energy, omni_range=rng, shadow_enabled=False, **kw)
    def note(s, name, text, x, y, z, w, h, d, prompt="Read"):
        s.node(name, "StaticBody3D", (x, y, z), script=Raw(s.e("Script", "res://core/kit/note.gd")), prompt=prompt, text=text); i = f"n{len(s.sub)}"; s.sub.append(f'[sub_resource type="BoxShape3D" id="{i}"]\nsize = Vector3({w}, {h}, {d})\n'); s.nodes.append(f'[node name="Shape" type="CollisionShape3D" parent="{name}"]\nshape = SubResource("{i}")\n')
    def finish(s, glow=1.0):
        uv = {}
        if s.imgs:    # shelf-pack the atlas
            pad = 4; order = sorted(range(len(s.imgs)), key=lambda i: -s.imgs[i].height); area = sum((i.width+pad*2)*(i.height+pad*2) for i in s.imgs); W = max(max(i.width for i in s.imgs)+pad*2, int(math.sqrt(area)*1.08)); x = y = h = 0; at = {}
            for i in order:
                im = s.imgs[i]
                if x+im.width+2*pad > W: x = 0; y += h; h = 0
                at[i] = (x+pad, y+pad); x += im.width+2*pad; h = max(h, im.height+2*pad)
            HH = y+h; A = Image.new("RGB", (W, HH), (200, 195, 180))
            for i, (a, b) in at.items():
                im = s.imgs[i].convert("RGB")
                for dx in (-pad, pad):
                    for dy in (-pad, pad): A.paste(im, (a+dx, b+dy))
                A.paste(im, (a, b)); uv[i] = (a/W, b/HH, im.width/W, im.height/HH)
            k = min(1, 4096/max(W, HH))
            if k < 1: A = A.resize((int(W*k), int(HH*k)), Image.LANCZOS)
            A.save(H/f"art/{s.name}.png"); imp(H/f"art/{s.name}.png")
            for m, ex in (("art", ""), ("lit", f'emission_enabled = true\nemission = Color(1, 0.86, 0.66, 1)\nemission_operator = 1\nemission_texture = ExtResource("t")\nemission_energy_multiplier = {glow}\n')):
                if any(k.startswith(m+"#") for p in s.parts for k in p.surf):
                    (H/f"materials/{m}_{s.name}.tres").write_text(f'[gd_resource type="StandardMaterial3D" format=3]\n\n[ext_resource type="Texture2D" path="{RES}art/{s.name}.png" id="t"]\n\n[resource]\nalbedo_texture = ExtResource("t")\nroughness = {.75 if m == "art" else .5}\nmetallic_specular = 0.25\ntexture_filter = 5\n{ex}')
        tris = 0; lo, hi = np.full(3, 9e9), np.full(3, -9e9); head = []
        for p in s.parts:
            sf = {}
            for k, ch in p.surf.items():
                m, _, i = k.partition("#")
                for (P, N, U, F) in ch:
                    if i: a = uv[int(i)]; U = np.stack([a[0]+U[:, 0]*a[2], 1-(a[1]+U[:, 1]*a[3])], 1)
                    sf.setdefault(m, []).append((P, N, U, F))
            if not sf:
                mesh = None
            else:
                fn = f"{s.name}_{p.name.lower()}"; out = [f"mtllib {fn}.mtl", f"o {fn}"]; b = 1
                for m, ch in sf.items():
                    vs, ns, us, fs = [], [], [], []
                    for P, N, U, F in ch: fs.append(F+b); b += len(P); vs.append(P); ns.append(N); us.append(U)
                    V = np.vstack(vs); n = np.vstack(ns); u = np.vstack(us); F = np.vstack(fs); tris += len(F); w = V@p.R.T+p.pos if hasattr(p, "R") else V; lo = np.minimum(lo, w.min(0)); hi = np.maximum(hi, w.max(0))
                    out += [f"v {a:.5f} {c:.5f} {d:.5f}" for a, c, d in V]+[f"vt {a:.5f} {c:.5f}" for a, c in u]+[f"vn {a:.4f} {c:.4f} {d:.4f}" for a, c, d in n]+[f"usemtl {m}"]+[f"f {a}/{a}/{a} {c}/{c}/{c} {d}/{d}/{d}" for a, c, d in F]
                (H/f"mesh/{fn}.obj").write_text("\n".join(out)+"\n"); (H/f"mesh/{fn}.mtl").write_text("".join(f"newmtl {m}\nKd .8 .8 .8\n" for m in sf)); mesh = f"{RES}mesh/{fn}.obj"
            nd = f'[node name="{p.name}" type="MeshInstance3D" parent="{p.parent or "."}"]'
            if hasattr(p, "R"): nd += "\n"+xf(p.R, p.pos)
            if p.script: nd += f'\nscript = {s.e("Script", RES+p.script)}'
            if mesh: nd += f'\nmesh = {s.e("ArrayMesh", mesh)}'
            for i, m in enumerate(sf): nd += f'\nsurface_material_override/{i} = {s.e("Material", p.props.get("mat_"+m) or (RES+f"materials/{m}_{s.name}.tres" if m in ("art", "lit") else MAT[m]))}'
            nd += "".join(f"\n{k} = {val(v)}" for k, v in p.props.items() if not k.startswith("mat_")); head.append(nd+"\n")
        for i, (c, sz, ry) in enumerate(s.cols):
            s.sub.append(f'[sub_resource type="BoxShape3D" id="c{i}"]\nsize = Vector3({sz[0]:.3f}, {sz[1]:.3f}, {sz[2]:.3f})\n'); head.append(f'[node name="Col{i}" type="CollisionShape3D" parent="."]\n{xf(rot(0, ry), c)}\nshape = SubResource("c{i}")\n')
        sz = hi-lo; sm = f"{s.summary} {sz[0]:.2f} x {sz[2]:.2f} x {sz[1]:.2f} m (w x d x h), front faces +Z"
        root = f'[node name="{"".join(w.title() for w in s.name.split("_"))}" type="{"StaticBody3D" if s.cols else "Node3D"}"]\nmetadata/summary = {val(sm)}\n'
        ex = "".join(f'[ext_resource type="{t}" path="{p}" id="{i}"]\n' for (t, p), i in s.ext.items())
        (H/f"{s.name}.tscn").write_text("[gd_scene format=3]\n\n"+ex+"\n"+"\n".join(s.sub)+"\n"+root+"\n"+"\n".join(head)+"\n"+"\n".join(s.nodes)); print(f"{s.name:22s} {sz[0]:.2f} x {sz[2]:.2f} x {sz[1]:.2f}  {tris} tris"); return dict(name=s.name, size=sz.round(2).tolist(), tris=tris, summary=s.summary, fit=s.fit)
class Raw(str): pass
def val(v):
    if isinstance(v, Raw): return str(v)
    if isinstance(v, bool): return str(v).lower()
    if isinstance(v, str): return '"'+v.replace("\\", "\\\\").replace('"', '\\"')+'"'
    if isinstance(v, tuple): return "Vector3("+", ".join(f"{a:.4g}" for a in v)+")"
    return f"{v:.5g}" if isinstance(v, float) else str(v)
def xf(R, T): return "transform = Transform3D("+", ".join(f"{a:.6g}" for a in np.r_[R.reshape(-1), T])+")"
def imp(png):
    f = pathlib.Path(str(png)+".import")
    if not f.exists(): f.write_text('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=true\nmipmaps/generate=true\nmipmaps/limit=-1\ndetect_3d/compress_to=0\n')
