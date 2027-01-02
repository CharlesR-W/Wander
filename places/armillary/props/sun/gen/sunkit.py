"""Kit for the Sun hall's machines: meshkit plus a transform stack, instrument parts, one atlas of engraved faces, a .tscn writer.
Model with the front toward +Z; Scene puts everything under `Body`, turned 180 degrees, so finished props face -Z.
UVs are given as Godot sees them (v runs down); write() flips v for the OBJ importer."""
import sys, math, pathlib, random
from contextlib import contextmanager
HERE = pathlib.Path(__file__).resolve().parents[1]; ROOT = HERE.parents[3]; RES = "res://places/armillary/props/sun/"
sys.path.insert(0, str(ROOT/"assets/shared/props/generators"))
from meshkit import Mesh, add, sub, mul, norm, cross
from PIL import Image, ImageDraw, ImageFont
S, C, PI = math.sin, math.cos, math.pi
PAL = "res://places/armillary/materials/"
LOCAL = "enamel_cream enamel_green steel_cream steel_greygreen steel_rib steel_lattice oak_boards_x oak_boards_z oak_joinery_h oak_joinery_v leather felt_green slate paper paper_chart cork lino wool_navy wool_oat steel_bright brass bakelite".split()
def matpath(m):
    return f"{PAL}{m}_local.tres" if m in LOCAL else f"{PAL}{m}.tres" if m.startswith(("ferrite", "glass_")) and m != "glass_clear" else f"{RES}mats/{m}.tres"

# ------------------------------------------------------------------ atlas
FD = ROOT/"assets/shared/fonts"
def gothic(s, k=""): return ImageFont.truetype(str(FD/f"routed-gothic{k}.ttf"), max(4, int(s)))
def hand(s): return ImageFont.truetype(str(FD/"Caveat.ttf"), max(4, int(s)))
INK, CREAM, BLACK, WHITE, RED = "#15130f", "#e9e1c8", "#0d0c0b", "#ebe6d6", "#8f2018"
class Atlas:
    N = 4096
    def __init__(s): s.im = Image.new("RGB", (s.N, s.N), "#111"); s.shelves = []; s.y = 0; s.keys = {}
    def put(s, key, im=None, w=0, h=0, draw=None):
        """-> (u0,v0,u1,v1). draw(d, w, h) works at 3x and is reduced."""
        if key in s.keys: return s.keys[key]
        if im is None:
            w, h = int(w), int(h); im = Image.new("RGB", (w*3, h*3), BLACK); draw(ImageDraw.Draw(im), w*3, h*3); im = im.resize((w, h), Image.LANCZOS)
        w, h = im.size; W, H = w+8, h+8
        for sh in s.shelves:
            if sh[1] >= H and H > .5*sh[1] and sh[2]+W <= s.N: break
        else:
            sh = [s.y, H, 0]; s.y += H; assert s.y <= s.N, "atlas full"; s.shelves.append(sh)
        x, y = sh[2]+4, sh[0]+4; sh[2] += W
        s.im.paste(im.resize((W, H)), (x-4, y-4)); s.im.paste(im, (x, y))
        s.keys[key] = (x/s.N, y/s.N, (x+w)/s.N, (y+h)/s.N); return s.keys[key]
    def swatch(s, col):
        u0, v0, u1, v1 = s.put("sw"+col, Image.new("RGB", (8, 8), col)); return ((u0+u1)/2, (v0+v1)/2)
    def save(s):                            # written beside and renamed: another render may be importing
        s.im.save(HERE/"art/faces.tmp", format="PNG"); (HERE/"art/faces.tmp").replace(HERE/"art/faces.png")
        write_import(HERE/"art/faces.png"); print("atlas used", s.y, "of", s.N)
A = Atlas()
PX = 2600                                  # atlas pixels per metre
def write_import(p, mip=True, lossless=False):
    t = (ROOT/"assets/shared/props/books/spines.png.import").read_text(); q = pathlib.Path(str(p)+".import")
    if q.exists() and "valid=false" not in q.read_text() and "compress/mode="+("0" if lossless else "2") in q.read_text(): return
    params = t[t.index("[params]"):]
    if lossless: params = params.replace("compress/mode=2", "compress/mode=0").replace("mipmaps/generate=true", "mipmaps/generate=false")
    q.write_text('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[deps]\n\nsource_file="res://%s"\n\n' % pathlib.Path(p).relative_to(ROOT) + params)

def ctext(d, x, y, t, f, fill): d.text((x, y), t, font=f, fill=fill, anchor="mm")
def plate_face(lines, w, h, style="black", size=None):
    """Engraved plate; lines = str or list; first line largest. Sizes in metres."""
    lines = [lines] if isinstance(lines, str) else lines
    def draw(d, W, H):
        bg, fg = dict(black=(BLACK, WHITE), cream=(CREAM, INK), red=(RED, WHITE), brass=("#a88a52", INK))[style]
        d.rectangle((0, 0, W, H), fill=bg); e = 3*PX*.0022
        if h > .018: d.rectangle((e, e, W-e, H-e), outline=fg, width=max(2, int(e*.3)))
        fs = [(size or h*.62/len(lines)*(1.15 if i == 0 and len(lines) > 1 else .9 if len(lines) > 1 else 1))*PX*3*1.25 for i in range(len(lines))]
        for i, l in enumerate(lines):
            f = gothic(fs[i])
            while f.getlength(l) > W*.9 and fs[i] > 8: fs[i] *= .95; f = gothic(fs[i])
        tot = sum(fs)*.95; y = (H-tot)/2
        for l, s in zip(lines, fs): ctext(d, W/2, y+s*.47, l, gothic(s), fg); y += s*.95
    return A.put(f"pl{lines}{w:.3f}{h:.3f}{style}{size}", w=w*PX, h=h*PX, draw=draw)
def meter_face(label, unit, ticks, r, value=None, a0=-50, a1=50, red=None, dark=False):
    """Round card, pivot low, scale above. value 0..1 draws the needle in; None leaves it for a mesh needle (pivot at y = -.45 r)."""
    def draw(d, W, H):
        bg, fg = (BLACK, WHITE) if dark else (CREAM, INK)
        d.rectangle((0, 0, W, H), fill=bg); c = W/2; py = c+.45*c; R = 1.17*c; n = len(ticks)-1
        pt = lambda t, q: (c+q*S(math.radians(a0+(a1-a0)*t)), py-q*C(math.radians(a0+(a1-a0)*t)))
        if red: d.line([pt(red[0]+(red[1]-red[0])*i/30, R*.965) for i in range(31)], fill="#b02a1c", width=int(c*.06))
        for o in (1, .93): d.line([pt(i/60, R*o) for i in range(61)], fill=fg, width=max(2, int(c*.012)))
        for i in range(n*5+1): d.line((pt(i/(n*5), R*(.93 if i % 5 else .86)), pt(i/(n*5), R)), fill=fg, width=max(2, int(c*(.012 if i % 5 else .026))))
        for i, t in enumerate(ticks): ctext(d, *pt(i/n, R*.74), str(t), gothic(c*.2), fg)
        ctext(d, c, py-.50*c, unit, gothic(c*.17), fg); ctext(d, c, py+.20*c, label, gothic(min(c*.15, c*2.1/max(1, len(label)))), fg)
        if value is not None: d.line((pt(value, -.1*R), pt(value, R*.95)), fill=fg if dark else "#1a1512", width=int(c*.03)); d.ellipse((c-.09*c, py-.09*c, c+.09*c, py+.09*c), fill=fg)
    return A.put(f"mt{label}{unit}{ticks}{r:.3f}{value}{a0}{red}{dark}", w=2*r*PX*.86+20, h=2*r*PX*.86+20, draw=draw)
def knob_scale(labels, r, a0=-140, a1=140, minor=1, style="black", title=None):
    def draw(d, W, H):
        bg, fg = (BLACK, WHITE) if style == "black" else (CREAM, INK); d.rectangle((0, 0, W, H), fill=bg); c = W/2; n = len(labels)-1
        pt = lambda t, q: (c+q*S(math.radians(a0+(a1-a0)*t)), c-q*C(math.radians(a0+(a1-a0)*t)))
        for i in range(n*minor+1): d.line((pt(i/(n*minor), c*.60), pt(i/(n*minor), c*(.66 if i % minor else .72))), fill=fg, width=max(2, int(c*.022)))
        for i, t in enumerate(labels): ctext(d, *pt(i/n, c*.85), str(t), gothic(c*.19), fg)
        if title: ctext(d, c, c*1.88, title, gothic(c*.17), fg)
    return A.put(f"kn{labels}{r:.3f}{a0}{a1}{minor}{style}{title}", w=2*r*PX*.9, h=2*r*PX*.9, draw=draw)
def image_face(key, path, w, crop=None):
    im = Image.open(path).convert("RGB"); im = im.crop(crop) if crop else im
    return A.put(key, im.resize((int(w), int(w*im.height/im.width)), Image.LANCZOS))

# ------------------------------------------------------------------ geometry
def rot(rx=0, ry=0, rz=0):
    x, y, z = map(math.radians, (rx, ry, rz)); mm = lambda a, b: [[sum(a[i][k]*b[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return mm(mm([[C(y), 0, S(y)], [0, 1, 0], [-S(y), 0, C(y)]], [[1, 0, 0], [0, C(x), -S(x)], [0, S(x), C(x)]]), [[C(z), -S(z), 0], [S(z), C(z), 0], [0, 0, 1]])
class Surf(dict):
    def __missing__(s, k): return s[k.split(':')[0]]          # meshkit looks surfaces up by the name it was given
class K(Mesh):
    def __init__(s): super().__init__([]); s.surf = Surf(); s.R = rot(); s.T = (0, 0, 0)
    def X(s, p): return tuple(sum(s.R[i][j]*p[j] for j in range(3))+s.T[i] for i in range(3))
    @contextmanager
    def at(s, x=0, y=0, z=0, rx=0, ry=0, rz=0):
        R0, T0 = s.R, s.T; T = s.X((x, y, z)); r = rot(rx, ry, rz)
        s.R = [[sum(R0[i][k]*r[k][j] for k in range(3)) for j in range(3)] for i in range(3)]; s.T = T
        try: yield s
        finally: s.R, s.T = R0, T0
    def _patch(s, mat, P, U, tris, smooth=True):
        uv = None
        if ":" in mat: mat, col = mat.split(":"); uv = A.swatch(col)          # "cloth:#702018" = flat colour from the atlas
        if mat not in s.surf: s.surf[mat] = ([], [], [], []); s.order.append(mat)
        super()._patch(mat, [s.X(p) for p in P], [uv]*len(P) if uv else U, tris, smooth)
    def write(s, path):
        used = [m for m in s.order if s.surf[m][3]]; out = ["o "+pathlib.Path(path).stem]; vi = 1
        for m in used:
            P, N, U, T = s.surf[m]
            out += ["v %.5f %.5f %.5f" % p for p in P]+["vt %.5f %.5f" % (u, 1-v) for u, v in U]+["vn %.4f %.4f %.4f" % n for n in N]+["usemtl "+m]
            out += ["f "+" ".join("%d/%d/%d" % ((i+vi,)*3) for i in t) for t in T]; vi += len(P)
        pathlib.Path(path).write_text("\n".join(out)+"\n"); return used
    def bar(s, mat, c, size, b=.003):
        """Box by centre and size with bevelled edges."""
        x, y, z = (q/2 for q in size); b = min(b, x*.45, y*.45, z*.45); E = (x, y, z); P, T = [], []
        if b <= 0: return s.box(mat, tuple(c[i]-E[i] for i in range(3)), tuple(c[i]+E[i] for i in range(3)))
        def pt(ax, sg): return tuple(c[i]+sg[i]*(E[i]-(0 if i == ax else b)) for i in range(3))
        def face(q):
            n = cross(sub(q[1], q[0]), sub(q[2], q[0])); m = tuple(sum(v[i] for v in q)/len(q)-c[i] for i in range(3))
            if sum(n[i]*m[i] for i in range(3)) < 0: q = q[::-1]
            s._patch(mat, list(q), [(0, 0)]*len(q), [(0, i, i+1) for i in range(1, len(q)-1)], smooth=False)
        for ax in range(3):
            o = [i for i in range(3) if i != ax]
            for sg in (-1, 1):
                q = []
                for a, d in ((-1, -1), (1, -1), (1, 1), (-1, 1)): v = [0]*3; v[ax] = sg; v[o[0]] = a; v[o[1]] = d; q.append(pt(ax, v))
                face(q)
            for a in (-1, 1):
                for d in (-1, 1):
                    q = []
                    for e, f in ((-1, 0), (1, 0), (1, 1), (-1, 1)): v = [0]*3; v[ax] = e; v[o[0]] = a; v[o[1]] = d; q.append(pt(o[f], v))
                    face(q)
        for i in range(8): v = [1 if i >> k & 1 else -1 for k in range(3)]; face([pt(k, v) for k in range(3)])
    def rod(s, mat, a, b, r, sides=8): s.tube(mat, [a, b], r, sides)
    def cyl(s, mat, c, r, h, sides=16, b=0, bottom=False):
        """Standing cylinder, base at c, with a small top bevel."""
        s.lathe(mat, [(r, 0), (r, h)] if not b else [(r, 0), (r, h-b)], sides, c, cap_top=not b, cap_bottom=bottom)
        if b: s.lathe(mat, [(r, h-b), (r-b, h)], sides, c)
    def art(s, mat, face, w, h, z=0, x=0, y=0):
        """Upright picture facing +Z, centred on x, y."""
        u0, v0, u1, v1 = face
        s._patch(mat, [(x-w/2, y-h/2, z), (x+w/2, y-h/2, z), (x+w/2, y+h/2, z), (x-w/2, y+h/2, z)], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)], [(0, 1, 2), (0, 2, 3)], False)
    def art_disc(s, mat, face, r, z=0, x=0, y=0, sides=28):
        u0, v0, u1, v1 = face; cu, cv, du, dv = (u0+u1)/2, (v0+v1)/2, (u1-u0)/2, (v1-v0)/2; ang = [2*PI*i/sides for i in range(sides)]
        s._patch(mat, [(x, y, z)]+[(x+r*C(a), y+r*S(a), z) for a in ang], [(cu, cv)]+[(cu+du*C(a), cv-dv*S(a)) for a in ang], [(0, 1+i, 1+(i+1) % sides) for i in range(sides)], False)
    def art_dome(s, mat, r, bulge, sides=32, rings=5, sq=None):
        """Bulged tube face toward +Z, uv 0..1. sq rounds a square instead of a circle."""
        P, U, T = [(0, 0, bulge)], [(.5, .5)], []
        for j in range(1, rings+1):
            q = j/rings
            for i in range(sides):
                a = 2*PI*i/sides; x, y = C(a), S(a)
                if sq: l = (abs(x)**sq+abs(y)**sq)**(1/sq); x, y = x/l, y/l
                P.append((x*r*q, y*r*q, bulge*(1-q*q))); U.append((.5+x*q/2, .5-y*q/2))
        for i in range(sides):
            k = (i+1) % sides; T.append((0, 1+i, 1+k))
            for j in range(rings-1): a, b, c, d = 1+j*sides+i, 1+j*sides+k, 1+(j+1)*sides+k, 1+(j+1)*sides+i; T += [(a, d, c), (a, c, b)]
        s._patch(mat, P, U, T)
    # ---- instrument parts; each sits on a panel facing +Z at the local origin
    def ring(s, mat, r0, r1, h, sides=28, b=.002):
        with s.at(rx=90): s.lathe(mat, [(r1, 0), (r1, h-b), (r1-b, h), (r0+b, h), (r0, h-b), (r0, 0)], sides, cap_top=False)
    def screw(s, x, y, r=.0045, mat="steel_bright"):
        with s.at(x, y, 0, rx=90): s.lathe(mat, [(r, 0), (r*.75, r*.5)], 8)
    def screws(s, w, h, r=.0045, mat="steel_bright"):
        for a in (-1, 1):
            for b in (-1, 1): s.screw(a*w/2, b*h/2, r, mat)
    def plate(s, lines, w, h, style="black", size=None, x=0, y=0, screws=False, mat="faces"):
        with s.at(x, y):
            s.bar("bakelite" if style == "black" else "enamel_cream" if style == "cream" else "brass", (0, 0, .0015), (w, h, .003), .001)
            s.art(mat, plate_face(lines, w-.003, h-.003, style, size), w-.003, h-.003, .0034)
            if screws: s.screws(w-.012, h-.012, .003)
    def meter(s, r, label, unit, ticks, value=.5, red=None, dark=False, x=0, y=0, lit=True, bezel="bakelite", square=False):
        with s.at(x, y):
            s.ring(bezel, r*.86, r, r*.28 if r < .08 else .024)
            s.art_disc("faces_lit" if lit else "faces", meter_face(label, unit, ticks, r, value, red=red, dark=dark), r*.87, .006)
            if r > .035:
                for a in (45, 135, 225, 315): s.screw(r*1.0*C(math.radians(a))*1.06, r*S(math.radians(a))*1.06, .004)
    def knob(s, r, ang=0, x=0, y=0, scale=None, skirt=True, h=None, mat="bakelite", sr=None):
        h = h or r*1.0
        with s.at(x, y):
            if scale: s.art_disc("faces", scale, sr or r*2.1, .0012, sides=32)
            with s.at(rz=-ang):
                with s.at(rx=90):
                    if skirt: s.lathe(mat, [(r*1.3, .001), (r*1.28, r*.16), (r*.98, r*.32)], 20, cap_top=False)
                    n = 20; rows = []
                    for rr, yy in ((1, r*.3 if skirt else 0), (1, h*.86), (.90, h)): rows.append([(r*rr*(1 if i % 2 else .93)*C(2*PI*i/n), yy, r*rr*(1 if i % 2 else .93)*S(2*PI*i/n)) for i in range(n)])
                    s.grid(mat, rows, close_u=True, flip=True); s.disc(mat, (0, h, 0), r*.87, (0, 1, 0), n)
                s.box("faces:"+WHITE, (-r*.05, r*.25, h), (r*.05, r*.86, h+.0006))
                if skirt: s.box("faces:"+WHITE, (-r*.05, r*.98, r*.30), (r*.05, r*1.26, r*.35))
    def lamp(s, col="#ff9a3c", x=0, y=0, r=.009):
        with s.at(x, y):
            s.ring("steel_bright", r, r*1.5, r*.8, 14, .001)
            with s.at(rx=90): s.lathe("faces_lit:"+col, [(r, 0), (r*.92, r*.6), (r*.55, r*1.05), (0.0005, r*1.25)], 12, cap_top=False)
    def toggle(s, x=0, y=0, up=True, l=.022):
        with s.at(x, y):
            with s.at(rx=90): s.lathe("steel_bright", [(.008, 0), (.0075, .004), (.005, .006)], 10)
            with s.at(rx=62 if up else 118): s.lathe("steel_bright", [(.0022, .003), (.0038, l), (.0025, l+.003)], 8)
    def key(s, x=0, y=0, pos=0, col="#e8e0c8"):
        """Lever key: slot plate and a flat paddle, pos -1, 0, 1."""
        with s.at(x, y):
            s.bar("steel_bright", (0, 0, .001), (.018, .046, .002), .0008); s.box("faces:"+BLACK, (-.003, -.017, .002), (.003, .017, .0023))
            with s.at(rx=90-pos*24): s.cyl("steel_bright", (0, 0, 0), .0022, .022, 6)
            with s.at(rx=-pos*24): s.bar("faces:"+col, (0, 0, .032), (.011, .008, .026), .002)
    def handle(s, l, x=0, y=0, mat="steel_bright", r=.006, out=.035):
        """Upright pull."""
        with s.at(x, y): s.tube(mat, [(0, -l/2, 0), (0, -l/2, out*.7), (0, -l/2+out*.3, out), (0, l/2-out*.3, out), (0, l/2, out*.7), (0, l/2, 0)], r, 8)
    def louvres(s, mat, w, h, n, x=0, y=0):
        with s.at(x, y):
            s.box("faces:"+BLACK, (-w/2, -h/2, .0002), (w/2, h/2, .0008)); p = h/n
            for i in range(n):
                with s.at(0, -h/2+(i+.55)*p, .005, rx=32): s.bar(mat, (0, 0, 0), (w, .0022, p*.95), .0008)
    def cable(s, mat, pts, r=.006, sides=6, n=5):
        """Smooth (Catmull-Rom) cord through pts."""
        P = [pts[0]]+list(pts)+[pts[-1]]; out = []
        for i in range(1, len(P)-2):
            for k in range(n):
                t = k/n; out.append(tuple(.5*(2*P[i][a]+(P[i+1][a]-P[i-1][a])*t+(2*P[i-1][a]-5*P[i][a]+4*P[i+1][a]-P[i+2][a])*t*t+(3*P[i][a]-P[i-1][a]-3*P[i+1][a]+P[i+2][a])*t**3) for a in range(3)))
        s.tube(mat, out+[pts[-1]], r, sides); return out
    def hang(s, mat, a, b, sag, r=.005, sides=6, n=10): s.tube(mat, [tuple(a[i]+(b[i]-a[i])*t/n-(sag*4*(t/n)*(1-t/n) if i == 1 else 0) for i in range(3)) for t in range(n+1)], r, sides)

# ------------------------------------------------------------------ scenes
V = lambda p: "Vector3(%s)" % ", ".join(f"{q:.5g}" for q in p)
class Scene:
    def __init__(s, name, script=None, **props):
        s.name = name; s.ext = {}; s.nodes = []; s.subs = []; s.tris = 0; s.lo = [9]*3; s.hi = [-9]*3
        s.node(name.title().replace("_", ""), "Node3D", None, script=script, **props); s.node("Body", "Node3D", ".", rot=(0, 180, 0)); s.solid = False
    def res(s, typ, path):
        if path not in s.ext: s.ext[path] = (typ, f"e{len(s.ext)+1}")
        return f'ExtResource("{s.ext[path][1]}")'
    def node(s, name, typ, parent="Body", pos=None, rot=None, script=None, inst=None, scale=None, **kv):
        h = f'[node name="{name}"'+(f' type="{typ}"' if typ else "")+(f' parent="{parent}"' if parent else "")+(f' instance={s.res("PackedScene", inst)}' if inst else "")+"]"
        L = [h]
        if pos: L.append("position = "+V(pos))
        if rot and any(rot): L.append("rotation_degrees = "+V(rot))
        if scale: L.append("scale = "+V(scale if isinstance(scale, tuple) else (scale,)*3))
        if script: L.append("script = "+s.res("Script", script if script.startswith("res:") else RES+"scripts/"+script))
        L += [f"{k.replace('__', '/')} = {v if not isinstance(v, bool) else str(v).lower()}" for k, v in kv.items()]
        s.nodes.append("\n".join(L)); return name if parent in (None, ".") else f"{parent}/{name}"
    def mesh(s, name, k, parent="Body", pos=None, rot=None, shadow=True, **kv):
        for m in k.surf:
            for p in k.surf[m][0]:
                if parent == "Body" and not rot:
                    for i in range(3): q = p[i]+(pos[i] if pos else 0); s.lo[i] = min(s.lo[i], q); s.hi[i] = max(s.hi[i], q)
        f = f"{s.name}_{name.lower()}.obj"; s.used = getattr(s, "used", {}); s.used[f] = s.used.get(f, 0)+1
        if s.used[f] > 1: f = f"{f[:-4]}{s.used[f]}.obj"
        s.tris += k.tris(); used = k.write(str(HERE/"mesh"/f)); ov = {f"surface_material_override__{i}": s.res("Material", matpath(m)) for i, m in enumerate(used)}
        if not shadow: kv["cast_shadow"] = 0
        return s.node(name, "MeshInstance3D", parent, pos, rot, mesh=s.res("ArrayMesh", RES+"mesh/"+f), **ov, **kv)
    def box(s, c, size, rot=None):
        if not s.solid: s.node("Solid", "StaticBody3D"); s.solid = 0
        s.solid += 1; s.subs.append(f'[sub_resource type="BoxShape3D" id="box{s.solid}"]\nsize = {V(size)}'); s.node(f"Shape{s.solid}", "CollisionShape3D", "Body/Solid", c, rot, shape=f'SubResource("box{s.solid}")')
    def glow(s, n, pos, energy=.5, rng=3.2, col="Color(1, 0.6, 0.3, 1)", parent="Body", **kv):
        s.node(f"Glow{n}", "OmniLight3D", parent, pos, light_color=col, light_energy=energy, omni_range=rng, omni_attenuation=1.2, light_specular=.3, **kv)
    def bank(s, name, kind, count, pitch, pos, parent="Body", **kv):
        s.node(name, "MultiMeshInstance3D", parent, pos, script="valve_bank.gd", kind=f'"{kind}"', count=f"Vector3i{tuple(count)}", pitch=V(pitch), **kv)
    def write(s):
        t = "[gd_scene format=3]\n\n"+"\n".join(f'[ext_resource type="{a}" path="{p}" id="{i}"]' for p, (a, i) in s.ext.items())+"\n\n"+"\n\n".join(s.subs+s.nodes)+"\n"
        (HERE/f"{s.name}.tscn").write_text(t); print(f"{s.name:24s} {s.tris:7d} tris  size "+" x ".join(f"{b-a:.2f}" for a, b in zip(s.lo, s.hi)))
