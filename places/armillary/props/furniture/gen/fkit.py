"""Furniture kit: the rest group's mesh, cloth and scene kit (props/rest/gen) plus upholstery, turning, joinery,
wear painted into vertex colours, and lamps built on parts/lamps/lamp.gd. Front is +Z. See make.py."""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; GRP = HERE.parent; PROPS = GRP.parent
sys.path.insert(0, str(PROPS / "rest" / "gen"))
import kit
from parts import *
kit.OUT = GRP; kit.CACHE = HERE / ".cache"
FR = "res://places/armillary/props/furniture/"; PR = "res://places/armillary/props/"; RR = PR + "rest/"; PT = "res://places/armillary/parts/"
HB = "res://assets/library/models/"; TX = RR + "tex/"; CT = PR + "charting/tex/"
MAPS = {"mahv": "mahogany_v_local"}
SANS = "IBMPlexSansCondensed-SemiBold.ttf"; SERIF = "EBGaramond.ttf"; ITAL = "EBGaramond-Italic.ttf"; GOTH = "routed-gothic.ttf"
def mat_path(k):
    if (GRP / "materials" / f"{k}.tres").exists(): return FR + f"materials/{k}.tres"
    if k in PALETTE: return PAL + PALETTE[k] + ".tres"
    for base, res in ((PROPS / "rest/materials", RR + "materials/"), (PROPS / "charting/mat", PR + "charting/mat/"), (PROPS.parent / "parts/lamps", PT + "lamps/"), (PROPS.parent / "materials", PAL)):
        if (base / f"{k}.tres").exists(): return res + k + ".tres"
        if (base / f"{k}_local.tres").exists(): return res + k + "_local.tres"
    raise KeyError(k)
def euler(M):
    """YXZ degrees of a rotation matrix"""
    return np.degrees((math.asin(np.clip(-M[1, 2], -1, 1)), math.atan2(M[0, 2], M[2, 2]), math.atan2(M[1, 0], M[1, 1])))

class FMesh(Mesh):
    EDGE = {"oak": .55, "mah": .5, "ogreen": .5, "ocream": .35}            # how worn a chamfered edge of this material is
    def __init__(s): super().__init__(); s.w = []; s.ew = {}
    def box(s, mat, c, d, ch=.003, rot=None, edge=None):
        super().box(mat, c, d, ch, rot); q = s.p[mat][-1]; e = s.EDGE.get(mat, 0) if edge is None else edge
        if e:
            R = s.stack[-1][0] @ (rotm(rot) if rot is not None else np.eye(3)); n = np.abs(q[2] @ R) / np.cbrt(abs(np.linalg.det(R)))
            s.ew[id(q[0])] = np.where(n.max(1) < .97, e, 0)
    def wear(s, c, r, a=1.0):
        """a worn patch: ellipsoid centre c, radii r (current frame, axis aligned), strength a"""
        R, t = s.stack[-1]; s.w.append((R @ np.asarray(c, float) + t, np.abs(R @ (np.asarray(r, float) * np.ones(3))), a))
    def turn(s, mat, prof, o=(0, 0, 0), ax="y", sides=20, **k):
        """lathe with the grain along the axis; prof = (r, y)"""
        n = len(s.p.get(mat, [])); s.lathe(mat, prof, o, ax, sides, **k)
        for i in range(n, len(s.p[mat])): P, U, N, F = s.p[mat][i]; s.p[mat][i] = (P, U[:, ::-1], N, F)
    def gridm(s, mat, G, closed=False, flip=False, uv=None):
        """smooth surface through G[nr, nc, 3]; closed = the last column meets the first"""
        G = np.asarray(G, float); nr, nc = G.shape[:2]; P = G.reshape(-1, 3); F = grid(nr, nc); F = F[:, ::-1] if flip else F; N = normals(P, F)
        if closed: M = N.reshape(nr, nc, 3); a = M[:, 0] + M[:, -1]; a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-12; M[:, 0] = a; M[:, -1] = a; N = M.reshape(-1, 3)
        if uv is None:
            du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=1), axis=2).mean(0))]; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(G, axis=0), axis=2).mean(1))]
            uv = np.stack(np.meshgrid(du, dv), 2).reshape(-1, 2)
        s.add(mat, P, F, uv, N)
    def pad(s, mat, out, t, r=.02, bulge=0., warp=None, rings=(.75, .5, .25, 0), pipe=None, pr=.0045, back=True, nr=5):
        """stuffed panel: closed outline (x, y) counter-clockwise seen from +z, thickness t about z = 0; warp(P) bends it"""
        o = np.asarray(out, float); d = np.roll(o, -1, 0) - np.roll(o, 1, 0); n = np.stack([d[:, 1], -d[:, 0]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
        c = o.mean(0); rows = []; r = min(r, t / 2 * .999); ins = o - n * r
        for f in rings[::-1]: rows.append((c + (ins - c) * f, t / 2 + bulge * (1 - f * f)))
        th = np.radians(np.linspace(90, -90 if back else 0, nr * (2 if back else 1)))
        for a in th: rows.append((ins + n * r * math.cos(a), math.copysign(t / 2 - r, math.sin(a) if abs(a) > 1e-6 else 1) * (1 if abs(a) > 1e-6 else 0) + r * math.sin(a) if t / 2 - r > 1e-4 else r * math.sin(a)))
        if back:
            for f in rings: rows.append((c + (ins - c) * f, -t / 2 - bulge * .3 * (1 - f * f)))
        G = np.array([np.concatenate([np.concatenate([q, q[:1]]), np.full((len(q) + 1, 1), z)], 1) for q, z in rows]); uv = G[:, :, :2].reshape(-1, 2).copy()
        if warp: G = warp(G.reshape(-1, 3)).reshape(G.shape)
        P = G.reshape(-1, 3); F = grid(*G.shape[:2])[:, ::-1]; N = normals(P, F)
        s.gridm(mat, G, True, True, uv)
        if pipe:
            for z in ((t / 2 - r * .3, -t / 2 + r * .3) if back else (t / 2 - r * .3,)):
                e = np.concatenate([ins + n * r * .96, np.full((len(o), 1), z)], 1); e = warp(e) if warp else e; s.tube(pipe, e, pr, 6, True)
    def pillow(s, *a, n=17, **k): super().pillow(*a, n=n, **k)
    def soft(s, mat, c, d, r=.04, rot=(0, 0, 0), dent=0., seed=0, step=.095, e=5):
        """stuffed box, as in the rest kit but with the grid spent on the rounded edges (e rows each) instead of the flats"""
        h = np.asarray(d, float) / 2; r = min(r, h.min() * .98); R = rotm(rot); ph = np.random.default_rng(seed).uniform(0, 6, 4)
        def line(H): q = H - r; a = r * np.tan(np.radians(np.linspace(0, 45, e // 2 + 1)))[1:]; i = np.linspace(-q, q, max(2, int(2 * q / step) + 2)); return np.unique(np.r_[-(q + a), i, q + a].round(6))
        for a in range(3):
            b, c2 = (a + 1) % 3, (a + 2) % 3; lb, lc = line(h[b]), line(h[c2])
            for sg in (-1, 1):
                u, v = np.meshgrid(lb, lc, indexing="ij"); p = np.zeros((u.size, 3)); p[:, a] = sg * h[a]; p[:, b] = u.ravel(); p[:, c2] = v.ravel()
                q = np.clip(p, -(h - r), h - r); w = p - q; N = w / (np.linalg.norm(w, axis=1, keepdims=True) + 1e-12); P = q + N * r
                up = np.clip(P[:, 1] / h[1], 0, 1); P[:, 1] -= up * dent * np.exp(-((P[:, 0] / h[0] / .6) ** 2 + (P[:, 2] / h[2] / .6) ** 2)); P += N * (r * .10 * (np.sin(P[:, 0] * 19 + ph[0]) * np.sin(P[:, 2] * 23 + ph[1]) + .5 * np.sin(P[:, 1] * 31 + P[:, 0] * 37 + ph[2])))[:, None]
                F = grid(len(lb), len(lc)); F = F[:, [0, 2, 1]] if sg > 0 else F
                s.add(mat, P @ R.T + np.asarray(c, float), F, P[:, [0, 2]] if a == 1 else P[:, [0 if a == 2 else 2, 1]], N @ R.T)
    def dome(s, mat, c, r, k, sg=1, n=7):
        """cheap nail head along axis k: 21 triangles"""
        q = np.linspace(0, 2 * np.pi, n, endpoint=False); P = [[0., 0, 0]]; P[0][k] = r * .6 * sg
        for f, h in ((.72, .42), (1, 0)):
            for a in q: v = [0., 0, 0]; v[(k + 1) % 3] = r * f * math.cos(a); v[(k + 2) % 3] = r * f * math.sin(a); v[k] = r * h * sg; P.append(v)
        F = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
        for i in range(n): j = (i + 1) % n; F += [(1 + i, 1 + n + i, 1 + n + j), (1 + i, 1 + n + j, 1 + j)]
        F = np.array(F); s.add(mat, np.array(P) + np.asarray(c, float), F if sg > 0 else F[:, ::-1])
    def nails(s, pts, n, r=.0055, mat="brass_aged", nrm=(0, 0, 1)):
        """upholstery nails along a polyline"""
        p = np.asarray(pts, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; ax = np.asarray(nrm, float)
        for t in np.linspace(0, L[-1], n):
            c = [np.interp(t, L, p[:, k]) for k in range(3)]; k = int(np.argmax(np.abs(ax))); s.dome(mat, c, r, k, ax[k])
    def write(s, name):
        o = ["# generated by props/furniture/gen/make.py", f"o {name}"]; f = []; b = 1; D = GRP / "mesh"; D.mkdir(exist_ok=True)
        for mat, parts in s.p.items():
            f.append(f"usemtl {mat}")
            for P, U, N, F in parts:
                e = s.ew.get(id(P)); w = np.zeros(len(P)) if e is None else np.asarray(e, float).copy()
                for c, r, a in s.w: w += a * np.exp(-(((P - c) / r) ** 2).sum(1))
                w = 1 - np.clip(w, 0, 1)
                o += ["v %.5f %.5f %.5f %.3f %.3f %.3f" % (*p, k, k, k) for p, k in zip(P, w)]; o += ["vt %.4f %.4f" % (t[0], 1 - t[1]) for t in U]; o += ["vn %.3f %.3f %.3f" % tuple(n) for n in N]
                f += ["f " + " ".join(f"{k}/{k}/{k}" for k in t) for t in (F + b)]; b += len(P)
        (D / f"{name}.obj").write_text("\n".join(o + f) + "\n"); return list(s.p)

DONE = {}
class FP(Prop):
    def __init__(s, name, off=(0, 0, 0)): super().__init__(name); s.m = FMesh(); s.off = off; s.lampset = None; s.raw = []; s.it = 0
    def lamp(s, pos, energy, rng, spill=.15, aim=(0, -1, 0), angle=66, pool=True, shadows=True, bulb=1.):
        """makes the prop's root a Lamp (parts/lamps/lamp.gd): a Fixture bulb at pos and a shaded pool of light toward aim"""
        s.lampset = (energy, rng, spill, shadows); L = s.res("Script", "res://core/kit/fixture.gd")
        s.raw.append(f'[node name="Light" type="Node3D" parent="."]\nposition = {v3(V(*pos) - V(*s.off))}\nscript = {L}\nkind = "bulb"\ncord = 0.0\nsource_glow = 1.6\npower_children = true\n' + (f'scale = {v3((bulb,) * 3)}\n' if bulb != 1 else ''))
        if pool:
            d = V(*aim) / np.linalg.norm(aim); rot = (math.degrees(math.asin(d[1])), math.degrees(math.atan2(-d[0], -d[2])), 0) if abs(d[1]) < .999 else (-90, 0, 0)
            s.raw.append(f'[node name="Pool" type="SpotLight3D" parent="Light"]\nposition = {v3(d * .01)}\nrotation_degrees = {v3(rot)}\nlight_color = Color(1, 0.85, 0.69, 1)\nlight_size = 0.05\nshadow_enabled = {"true" if shadows else "false"}\nshadow_bias = 0.05\nshadow_blur = 1.2\nspot_range = 7.0\nspot_attenuation = 0.8\nspot_angle = {angle}\nspot_angle_attenuation = 0.8\n')
    def note(s, text, c, d, prompt="Read"):
        """readable on [E]: a StaticBody3D box around the paper"""
        s.sub2 = getattr(s, "sub2", "") + f'[sub_resource type="BoxShape3D" id="n{s.it}"]\nsize = {v3(d)}\n\n'; tx = text.replace('"', '\\"')
        n = s.node("Note", "StaticBody3D", position=c, script=s.res("Script", "res://core/kit/note.gd"), prompt=f'"{prompt}"', text=f'"{tx}"'); s.node("NoteShape", "CollisionShape3D", f"Set/{n}", shape=f'SubResource("n{s.it}")'); s.it += 1
    def upright(s, c, yaw, size, seed, lean=0, book=None):
        """a book standing on its tail, spine toward +z turned by yaw; size = BookProp's (width, thickness, height)"""
        M = rotm((0, yaw, 0)) @ rotm((0, 0, lean)) @ np.array([[0, 1, 0], [0, 0, -1], [-1, 0, 0]], float); o = V(*c) + M @ V(0, -size[1] / 2, -size[2] / 2)
        s.node("Book", "MeshInstance3D", position=o, rotation_degrees=euler(M), script=s.res("Script", "res://core/kit/book_prop.gd"), pose='"closed"', seed=seed, size=size, book=book)
    def save(s, note=""):
        mats = s.m.write(s.name) if s.m.p else []; body = ""
        if mats:
            body += f'[node name="Mesh" type="MeshInstance3D" parent="Set"]\nmesh = {s.res("ArrayMesh", FR + "mesh/" + s.name + ".obj")}\n' + ("cast_shadow = 0\n" if s.lampset else "")
            for i, k in enumerate(mats): body += f'surface_material_override/{i} = {s.res("Material", mat_path(k))}\n'
        sub = getattr(s, "sub2", "")
        if s.boxes:
            s.node("Solid", "StaticBody3D")
            for i, (c, d, r) in enumerate(s.boxes):
                sub += f'[sub_resource type="BoxShape3D" id="s{i}"]\nsize = {v3(d)}\n\n'; s.node(f"Shape{i}", "CollisionShape3D", "Set/Solid", position=c, rotation_degrees=r, shape=f'SubResource("s{i}")')
        root = f'[node name="{"".join(w.title() for w in s.name.split("_"))}" type="Node3D"]\n'
        if s.lampset: e, r, sp, sh = s.lampset; root += f'script = {s.res("Script", PT + "lamps/lamp.gd")}\nenergy = {e}\nlight_range = {r}\nspill = {sp}\nshadows = {"true" if sh else "false"}\n'
        t = "[gd_scene format=3]\n\n" + (f"; {note}\n" if note else "") + "".join(f'[ext_resource type="{a}" path="{p}" id="{i}"]\n' for p, (a, i) in s.ext.items()) + "\n" + sub
        t += root + f'\n[node name="Set" type="Node3D" parent="."]\nposition = {v3(-V(*s.off))}\n\n' + body + "\n" + "\n".join(s.nodes) + "\n" + "\n".join(s.raw) + "\n" + "\n".join(getattr(s, "edit", []))
        (GRP / f"{s.name}.tscn").write_text(t); P = np.concatenate([q[0] for v in s.m.p.values() for q in v]) if s.m.p else np.zeros((1, 3)); d = np.ptp(P, axis=0)
        DONE[s.name] = (note, [round(float(x), 2) for x in (d[0], d[2], d[1])], s.m.tris(), len(mats)); print(f"{s.name}: {s.m.tris()} tris, {len(mats)} surfaces, {d[0]:.2f} x {d[2]:.2f} x {d[1]:.2f}", flush=True)

# ---------------------------------------------------------------- joinery
def rrect(w, h, r, n=5):
    """rounded rectangle outline, counter-clockwise, centred"""
    o = []
    for cx, cy, a in ((1, -1, -90), (1, 1, 0), (-1, 1, 90), (-1, -1, 180)):
        for t in np.radians(np.linspace(a, a + 90, n)): o.append((cx * (w / 2 - r) + r * math.cos(t), cy * (h / 2 - r) + r * math.sin(t)))
    return dens(o, .05)
def dens(o, step=.05):
    """add points along the long edges of an outline"""
    o = np.asarray(o, float); q = []
    for a, b in zip(o, np.roll(o, -1, 0)):
        k = max(1, int(np.linalg.norm(b - a) / step)); q += [a + (b - a) * i / k for i in range(k)]
    return np.array(q)
def framed(m, mat, w, h, cols=1, rows=1, st=.055, t=.022, panel=None, bead=True, rails=None):
    """frame-and-panel, front face at z = 0, x centred, y from 0; stiles run through, rails tenoned between (pegs show)"""
    panel = panel or mat; pw = (w - st) / cols; rails = rails or [h * k / rows for k in range(rows + 1)]
    m.bx(panel, (-w / 2 + .01, .01, -t), (w / 2 - .01, h - .01, -t * .55), 0)
    for k in range(cols + 1): x = -w / 2 + k * pw; m.bx(mat, (x, 0, -t), (x + st, h, 0), .0025)
    ys = [0] + [y - st / 2 for y in rails[1:-1]] + [h - st]
    for y in ys:
        for k in range(cols): x = -w / 2 + k * pw + st; m.bx(mat, (x + .0006, y, -t), (x + pw - st - .0006, y + st, -.0008), .002)
    if bead:
        for a, b in zip(ys[:-1], ys[1:]):
            for k in range(cols):
                x0, x1, y0, y1 = -w / 2 + k * pw + st, -w / 2 + (k + 1) * pw, a + st, b; c, e = ((x0 + x1) / 2, (y0 + y1) / 2), .007
                for q in ((x0, y0, x1, y0 + e), (x0, y1 - e, x1, y1), (x0, y0, x0 + e, y1), (x1 - e, y0, x1, y1)): m.bx(mat, (q[0], q[1], -t * .6), (q[2], q[3], -.005), .003)
def peg(m, c, ax="z", r=.0042): m.cyl("oakend", r, -.001, .0012, c, ax, 8, .0005)
def cup_pull(m, c, w=.085):
    """brass hooded pull on a face looking +z"""
    with m.at(c):
        n = 12; t = np.linspace(-1, 1, n); rows = [[(a * w / 2, .014 * math.cos(a * 1.35) ** .5 if 0 else .016 * (1 - a * a * .55), 0) for a in t], [(a * w / 2 * .97, .010 * (1 - a * a * .6), .016 * (1 - a ** 4)) for a in t], [(a * w / 2 * .95, -.006, .021 * (1 - a ** 6) ** .5) for a in t], [(a * w / 2 * .95, -.014, .019 * (1 - a ** 6) ** .5) for a in t]]
        m.gridm("brassd", rows, flip=True); m.gridm("brassd", np.array(rows) * (.96, .96, .93))
        for s in (-1, 1): m.cyl("brassd", .006, 0, .002, (s * (w / 2 + .003), .004, 0), "z", 10)
def ring_pull(m, c, r=.017):
    with m.at(c): m.cyl("brassd", r * .9, 0, .0025, ax="z", sides=18); m.ell("brassd", (0, r * .55, .005), .0045, n=7); m.tube("brassd", arc((0, -r * .35, .006), r, 0, 360, 21)[:-1], .0019, 6, True)
def knob(m, c, r=.011, mat="brassd"): m.lathe(mat, [(r * .5, 0), (r * .42, r * .7), (r * .95, r * 1.2), (r, r * 1.6), (r * .6, r * 2.05), (0, r * 2.1)], c, "z", 14)
def label(p, c, t, w=.07, h=.022, size=None, font=SANS, rot=(0, 0, 0)):
    """brass card holder with a typed card, on a face looking +z"""
    m = p.m
    with m.at(c, rot):
        for q in ((-w / 2, -h / 2, w / 2, -h / 2 + .003), (-w / 2, -h / 2, -w / 2 + .003, h / 2), (w / 2 - .003, -h / 2, w / 2, h / 2)): m.bx("brassd", (q[0], q[1], 0), (q[2], q[3], .0025), .0006)
        m.quad("card", (0, 0, .0008), w - .002, h - .002, n=1)
    if t: p.text(t, V(*c) + rotm(rot) @ V(0, 0, .0013), rot, size or h * .62, (.16, .14, .13), font)
def drawer(p, c, w, h, pull="cup", lab=None, out=0., mat="oak", t=.02, inside="deal"):
    """drawer front centred on c (face at c.z + out) with a cock bead; drawn out it shows its dovetailed sides"""
    m = p.m; x, y, z = c; z += out; g = .003; m.box(mat, (x, y, z - t / 2), (w - g, h - g, t), .0015)
    for q in ((0, h / 2 - g, w - g, .004), (0, -h / 2 + g, w - g, .004)): m.box(mat, (x + q[0], y + q[1], z), (q[2], q[3], .005), .0018, edge=.8)
    for s in (-1, 1): m.box(mat, (x + s * (w / 2 - g), y, z), (.004, h - g, .005), .0018)
    if pull == "cup":
        for s in ((-.28, .28) if w > .42 else (0,)): cup_pull(m, (x + s * w, y + .004, z + .001))
    elif pull == "ring":
        for s in ((-.3, .3) if w > .42 else (0,)): ring_pull(m, (x + s * w, y, z))
    elif pull == "knob":
        for s in ((-.28, .28) if w > .42 else (0,)): knob(m, (x + s * w, y, z))
    if lab is not None: label(p, (x, y + (h * .22 if pull == "cup" and w <= .42 else 0), z), lab)
    if out > .02:
        b = .012
        for s in (-1, 1): m.bx(inside, (x + s * (w / 2 - .012), y - h / 2 + .012, z - out - .1), (x + s * (w / 2 - .024), y + h / 2 - .018, z - t), .001)
        m.bx(inside, (x - w / 2 + .024, y - h / 2 + .014, z - out - .1), (x + w / 2 - .024, y - h / 2 + .020, z - t), 0)
def nosing(m, mat, a, b, y0, y1, r=None, n=None, out=1):
    """rounded, finely cut front edge from a to b (x, z), y0..y1, so wear() can rub it locally"""
    a, b = V(*a), V(*b); L = np.linalg.norm(b - a); n = n or max(4, int(L / .06)); t = (b - a) / L; nn = V(t[1], -t[0]) * out; h = (y1 - y0) / 2; r = h if r is None else r
    th = np.radians(np.linspace(-90, 90, 7)); G = []
    for a_ in th: q = [a + t * L * k / n + nn * r * math.cos(a_) for k in range(n + 1)]; G.append([(c[0], (y0 + y1) / 2 + h * math.sin(a_), c[1]) for c in q])
    G = np.array(G); U = np.stack(np.meshgrid(np.linspace(0, L, n + 1), (th + 1.57) * h), 2).reshape(-1, 2)
    N = normals(G.reshape(-1, 3), grid(7, n + 1)); mid = N.reshape(7, n + 1, 3)[3, 0]; m.gridm(mat, G, uv=U, flip=(mid[0] * nn[0] + mid[2] * nn[1]) < 0)
def board_top(m, mat, w, d, y, t=.034, z=0, x=0, r=.012):
    """table top with a rounded edge all round"""
    m.bx(mat, (x - w / 2, y - t, z - d / 2), (x + w / 2, y, z + d / 2), .002)
    for a, b in (((-w / 2, d / 2), (w / 2, d / 2)), ((w / 2, d / 2), (w / 2, -d / 2)), ((w / 2, -d / 2), (-w / 2, -d / 2)), ((-w / 2, -d / 2), (-w / 2, d / 2))):
        nosing(m, mat, (x + a[0], z + a[1]), (x + b[0], z + b[1]), y - t, y, r, out=-1)
    for sx in (-1, 1):
        for sz in (-1, 1): m.ell(mat, (x + sx * w / 2, y - t / 2, z + sz * d / 2), (r, t / 2, r), n=8)
def tuft(a, b, D):
    """diamond tufting height for button coordinates a, b (integers = button rows of one diagonal family)"""
    return D * np.abs(np.sin(np.pi * a) * np.sin(np.pi * b)) ** .42
def castor(m, c, r=.018, yaw=0):
    with m.at(c, (0, yaw, 0)): m.cyl("brassd", r, -.007, .007, (0, r, 0), "x", 18); m.bx("brassd", (-.011, r, -.007), (-.0085, r * 2.3, .007), .001); m.bx("brassd", (.0085, r, -.007), (.011, r * 2.3, .007), .001); m.cyl("brassd", .013, r * 2.3, r * 2.9, sides=14)
def paper(m, c, w, h, yaw=0, mat="card", curl=.0, t=0.0012, uv=(0, 0, 1, 1), n=14, seed=0):
    """a sheet lying on a surface, its corners lifting by curl; textured upright for a reader at +z"""
    rg = np.random.default_rng(seed); x, z = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(-.5, .5, n)); k = rg.uniform(.3, 1, 4)
    y = t + curl * sum(ki * np.clip((sx * x + sz * z) - .55, 0, 1) ** 1.5 * 3.3 for ki, sx, sz in zip(k, (1, 1, -1, -1), (1, -1, 1, -1))); R = rotm((0, yaw, 0))
    P = np.stack([x * w, y, z * h], 2).reshape(-1, 3) @ R.T + V(*c); U = np.stack([uv[0] + (x + .5) * (uv[2] - uv[0]), uv[1] + (z + .5) * (uv[3] - uv[1])], 2).reshape(-1, 2); m.add(mat, P, grid(n, n)[:, ::-1], U)
def roll(m, a, b, r, mat="chartroll", tie=True, inner=.55):
    a, b = V(*a), V(*b); t = np.linspace(0, 1, 5)[:, None]; m.tube(mat, a + (b - a) * t, r, 14, caps=False); m.tube(mat, a + (b - a) * (.001 + t * .998), r * inner, 12, caps=False)
    d = (b - a) / np.linalg.norm(b - a)
    for e, sg in ((a, -1), (b, 1)):                    # annulus end
        u = np.cross(d, (0, 1., 0)); u = np.cross(d, (1., 0, 0)) if np.linalg.norm(u) < .2 else u; u /= np.linalg.norm(u); w = np.cross(d, u); q = np.linspace(0, 2 * np.pi, 15)
        G = np.array([[e + k * (math.cos(x) * u + math.sin(x) * w) for x in q] for k in (r * inner, r)]); m.gridm(mat, G, flip=sg < 0)
    if tie: c = a + (b - a) * .5; m.tube("tapered", [c - d * .004, c + d * .004], r * 1.03, 14, caps=False)
def strip_shade(m, L, r=.042, a0=20, a1=200, mat="enamelg", inner="shade_inner", caps=True, n=10):
    """half-round trough along x, open downward by default, bulb tube inside. Angles measured in the zy plane from +z."""
    th = np.radians(np.linspace(a0, a1, n)); G = lambda q: np.array([[(x, q * math.sin(t), q * math.cos(t)) for x in (-L / 2, L / 2)] for t in th])
    m.gridm(mat, G(r), flip=False); m.gridm(inner, G(r - .0016), flip=True)
    for s in (-1, 1):
        if caps: o = [(r * math.cos(t), r * math.sin(t)) for t in th]; P = [(s * L / 2, 0, 0)] + [(s * L / 2, b, a) for a, b in o]; F = [(0, i, i + 1) for i in range(1, len(o))]; m.add(mat, P, [f[::-1] for f in F] if s > 0 else F, None); m.add(inner, V(*P[0]) + (np.array(P) - V(*P[0])) * .995 - V(s * .001, 0, 0), F if s > 0 else [f[::-1] for f in F], None)
    for t in (th[0], th[-1]): m.tube("brassd", [(-L / 2 - .002, r * math.sin(t), r * math.cos(t)), (L / 2 + .002, r * math.sin(t), r * math.cos(t))], .0026, 6)
def row_of(p, sets, y, z, x0, gap=.03):
    for nm, x in sets: p.inst(nm.title().replace("_", ""), PR + f"charting/books/{nm}.tscn", (x0 + x, y, z))
