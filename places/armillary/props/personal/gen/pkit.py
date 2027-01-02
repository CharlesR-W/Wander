"""Prop builder for the personal props: shared meshkit + a transform stack, chamfered boxes, textured pages, readable notes.
Prop faces +Z, x right, y up, metres, origin on the floor (or on the wall at z = 0 for hung things)."""
import sys, math, pathlib, contextlib, json, struct
import numpy as np
H = pathlib.Path(__file__).resolve().parent.parent; ROOT = H.parents[3]
sys.path.insert(0, str(ROOT/"assets/shared/props/generators"))
import meshkit as mk; from tscn import Scene, f, v3
RES = "res://places/armillary/props/personal/"; PAL = "res://places/armillary/materials/"; LIB = "res://assets/library/models/"; LAMPS = "res://places/armillary/parts/lamps/"
PALN = dict(oak="oak_joinery_h_local", oakv="oak_joinery_v_local", cream="enamel_cream_local", green="enamel_green_local", steelc="steel_cream_local", grey="steel_greygreen_local",
  lattice="steel_lattice_local", black="bakelite_local", brass="brass_local", bright="steel_bright_local", leather="leather_local", oat="wool_oat_local", navy="wool_navy_local", felt="felt_green_local", slate="slate_local",
  paper="paper_local", chart="paper_chart_local", cork="cork_local")
def R(rx=0, ry=0, rz=0):
    a, b, c = map(math.radians, (rx, ry, rz)); ca, sa, cb, sb, cc, sc = math.cos(a), math.sin(a), math.cos(b), math.sin(b), math.cos(c), math.sin(c)
    return np.array([[cb, 0, sb], [0, 1, 0], [-sb, 0, cb]])@np.array([[1, 0, 0], [0, ca, -sa], [0, sa, ca]])@np.array([[cc, -sc, 0], [sc, cc, 0], [0, 0, 1]])
class M(mk.Mesh):
    def __init__(s): super().__init__([]); s.X = np.eye(4)
    def _need(s, m):
        if m not in s.surf: s.order.append(m); s.surf[m] = ([], [], [], [])
    def _patch(s, mat, P, U, tris, smooth=True):
        s._need(mat); P = [tuple(map(float, p)) for p in np.asarray(P, float)@s.X[:3, :3].T+s.X[:3, 3]]; super()._patch(mat, P, U, tris, smooth)
    def grid(s, mat, *a, **k): s._need(mat); super().grid(mat, *a, **k)
    @contextlib.contextmanager
    def at(s, pos=(0, 0, 0), rx=0, ry=0, rz=0, sc=1):
        old = s.X; T = np.eye(4); T[:3, :3] = R(rx, ry, rz)*sc; T[:3, 3] = pos; s.X = old@T
        try: yield s
        finally: s.X = old
    def arr(s, mat, P, F, UV=None, N=None):
        """Raw arrays; keeps given normals."""
        s._need(mat); pos, nrm, uv, tri = s.surf[mat]; b = len(pos); P = np.asarray(P, float)
        if N is None:
            n = np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]); N = np.zeros_like(P)
            for k in range(3): np.add.at(N, F[:, k], n)
        L = s.X[:3, :3]; N = np.asarray(N)@L.T; N /= np.linalg.norm(N, axis=1, keepdims=True)+1e-12
        pos += list(map(tuple, P@L.T+s.X[:3, 3])); nrm += list(map(tuple, N)); uv += list(map(tuple, UV if UV is not None else P[:, [0, 2]])); tri += [tuple(int(i)+b for i in t) for t in F]
    def box(s, mat, c, size, ch=.003, **r):
        """Chamfered box by centre and size."""
        x, y, z = (q/2 for q in size); ch = min(ch, x*.6, y*.6, z*.6)
        with s.at(c, **r):
            if ch <= 0: return super().box(mat, (-x, -y, -z), (x, y, z))
            a, b, d = x-ch, y-ch, z-ch
            V = lambda *p: p
            for sg in (-1, 1):
                for q in ([V(-a, -b, sg*z), V(a, -b, sg*z), V(a, b, sg*z), V(-a, b, sg*z)], [V(sg*x, -b, -d), V(sg*x, b, -d), V(sg*x, b, d), V(sg*x, -b, d)], [V(-a, sg*y, -d), V(-a, sg*y, d), V(a, sg*y, d), V(a, sg*y, -d)]):
                    s.quad(mat, q if sg > 0 else q[::-1])
                for t in (-1, 1):
                    for q, n in (([V(-a, t*b, sg*z), V(a, t*b, sg*z), V(a, t*y, sg*d), V(-a, t*y, sg*d)], (0, t, sg)), ([V(t*a, -b, sg*z), V(t*a, b, sg*z), V(t*x, b, sg*d), V(t*x, -b, sg*d)], (t, 0, sg)), ([V(sg*a, t*y, -d), V(sg*a, t*y, d), V(sg*x, t*b, d), V(sg*x, t*b, -d)], (sg, t, 0))):
                        s.quad(mat, q if np.dot(np.cross(np.subtract(q[1], q[0]), np.subtract(q[3], q[0])), n) > 0 else q[::-1])
                    for u in (-1, 1):
                        q = [(u*a, t*b, sg*z), (u*x, t*b, sg*d), (u*a, t*y, sg*d)]
                        if np.dot(np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0])), (u, t, sg)) < 0: q = q[::-1]
                        s._patch(mat, q, [(0, 0)]*3, [(0, 1, 2)], False)
    def rod(s, mat, a, b, r, sides=12, r2=None): s.tube(mat, [tuple(a), tuple(b)], [r, r2 or r], sides)
    def turn(s, mat, prof, c=(0, 0, 0), sides=24, **k): s.lathe(mat, prof, sides, c, **k)
    def torus(s, mat, c, Ra, r, n=32, k=8, a0=0, a1=360, axis="y"):
        full = a1-a0 >= 360; rows = []
        for i in range(n+1):
            q = math.radians(a0+(a1-a0)*i/n); rows.append([((Ra+r*math.cos(2*math.pi*j/k))*math.cos(q), r*math.sin(2*math.pi*j/k), (Ra+r*math.cos(2*math.pi*j/k))*math.sin(q)) for j in range(k)])
        with s.at(c, rx=90 if axis == "z" else 0, rz=90 if axis == "x" else 0): s.grid(mat, rows, close_u=True, flip=False)
    def page(s, mat, c, w, h, bow=0., back=None, uv=(0, 0, 1, 1), n=1, **r):
        """Textured sheet lying flat, text upright to a reader at +Z. rx=90 stands it up facing +Z."""
        P, U = [], []
        for j in range(n+1):
            for i in range(n+1):
                u, v = i/n, j/n; P.append(((u-.5)*w, bow*((2*u-1)**2+(2*v-1)**2)/2, (v-.5)*h)); U.append((uv[0]+(uv[2]-uv[0])*u, 1-uv[1]-(uv[3]-uv[1])*v))
        T = []
        for j in range(n):
            for i in range(n): a = j*(n+1)+i; T += [(a, a+n+1, a+1), (a+1, a+n+1, a+n+2)]
        with s.at(c, **r):
            s._patch(mat, P, U, T, True)
            if back:
                s._patch(back, [(p[0], p[1]-.0006, p[2]) for p in P], U, [t[::-1] for t in T], True)
def smooth(pts, n=8):
    """Catmull-Rom through points."""
    p = np.array(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]]); o = []
    for i in range(1, len(p)-2):
        for t in np.linspace(0, 1, n, endpoint=False): o.append(.5*((2*p[i])+(-p[i-1]+p[i+1])*t+(2*p[i-1]-5*p[i]+4*p[i+1]-p[i+2])*t*t+(-p[i-1]+3*p[i]-3*p[i+1]+p[i+2])*t**3))
    return [tuple(map(float, q)) for q in o+[p[-2]]]
def gltf(mid, want=lambda n: True):
    """[(node name, P, N, UV, F)] in the model's frame (translations only are applied separately)."""
    d = ROOT/"assets/library/models"/mid; g = json.load(open(d/f"{mid}.gltf")); B = [open(d/b["uri"], "rb").read() for b in g["buffers"]]; out = []
    def acc(i):
        a = g["accessors"][i]; v = g["bufferViews"][a["bufferView"]]; dt = {5126: "<f4", 5123: "<u2", 5125: "<u4", 5121: "u1"}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]; o = v.get("byteOffset", 0)+a.get("byteOffset", 0); st = v.get("byteStride", 0)
        if st and st != np.dtype(dt).itemsize*k: return np.array([np.frombuffer(B[v["buffer"]], dt, k, o+st*i) for i in range(a["count"])])
        return np.frombuffer(B[v["buffer"]], dt, a["count"]*k, o).reshape(-1, k)
    for n in g["nodes"]:
        if "mesh" in n and want(n["name"]):
            for p in g["meshes"][n["mesh"]]["primitives"]: out.append((n["name"], acc(p["attributes"]["POSITION"]).astype(float), acc(p["attributes"]["NORMAL"]).astype(float), acc(p["attributes"]["TEXCOORD_0"]), acc(p["indices"]).reshape(-1, 3)))
    return out
REG = {}
class Prop:
    def __init__(s, name, note):
        s.name, s.note, s.m, s.s, s.parts, s.n, s.ids = name, note, M(), Scene(), {}, 0, {}; s.body = False
        s.s.node("".join(w.title() for w in name.split("_")), "Node3D", None)
    def res(s, typ, path):
        if path not in s.ids: s.ids[path] = s.s.ext_res(typ, path, f"r{len(s.ids)}")
        return s.ids[path]
    def mat(s, k): return s.res("Material", PAL+PALN[k]+".tres" if k in PALN else (k if k.startswith("res://") else RES+f"mats/{k}.tres"))
    def part(s, name, pos=(0, 0, 0), rot=None, script=None, parent=".", **kw):
        """A separate mesh (for things that move)."""
        m = M(); s.parts[name] = (m, pos, rot, script, parent, kw); return m
    def _mesh(s, name, m, pos=(0, 0, 0), rot=None, script=None, parent=".", kw={}):
        fn = s.name+("" if name == "Mesh" else "_"+name.lower()); used = m.write(str(H/"mesh"/(fn+".obj")))
        p = dict(position=pos) if any(pos) else {}
        if rot: p["rotation_degrees"] = rot
        p["mesh"] = s.res("ArrayMesh", RES+f"mesh/{fn}.obj")
        for i, k in enumerate(used): p[f"surface_material_override__{i}"] = s.mat(k)
        if script: p["script"] = s.res("Script", RES+script)
        p.update(kw); s.s.node(name, "MeshInstance3D", parent, **p)
    def inst(s, name, path, pos=(0, 0, 0), rot=None, sc=None, hide=(), over={}, **kw):
        """Instance a library model id or a res:// scene."""
        full = path if path.startswith("res://") else LIB+f"{path}/{path}.gltf"; p = dict(instance=s.res("PackedScene", full), position=pos)
        if rot: p["rotation_degrees"] = rot
        if sc: p["scale"] = (sc, sc, sc) if not isinstance(sc, tuple) else sc
        p.update(kw); s.s.node(name, None, ".", **p)
        for h in hide: s.s.node(h, None, name, visible=False)
        for n, m in over.items(): s.s.node(n, None, name, surface_material_override__0=s.mat(m))
        if hide or over: s.edit = getattr(s, "edit", [])+[name]
    def solid(s, c, size, rot=None):
        if not s.body: s.s.node("Body", "StaticBody3D", "."); s.body = True
        s.n += 1; p = dict(position=c, shape=s.s.shape_box(size))
        if rot: p["rotation_degrees"] = rot
        s.s.node(f"Shape{s.n}", "CollisionShape3D", "Body", **p)
    def read(s, name, c, size, text, prompt="Read", rot=None):
        p = dict(position=c, script=s.res("Script", "res://core/kit/note.gd"), prompt=json.dumps(prompt), text=json.dumps(text, ensure_ascii=False))
        if rot: p["rotation_degrees"] = rot
        s.s.node(name, "StaticBody3D", ".", **p); s.s.node("Shape", "CollisionShape3D", name, shape=s.s.shape_box(size))
    def save(s):
        s._mesh("Mesh", s.m)
        for n, (m, pos, rot, sc, par, kw) in s.parts.items(): s._mesh(n, m, pos, rot, sc, par, kw)
        t = s.s.text()
        for e in getattr(s, "edit", []): t += f'\n[editable path="{e}"]\n'
        (H/f"{s.name}.tscn").write_text(t.replace("[gd_scene format=3]", "[gd_scene format=3]\n\n; "+s.note+"\n; Generated by gen/build.py: edit that, not this.", 1))
        P = [p for m in [s.m] for k in m.order for p in m.surf[k][0]]; a = np.array(P) if P else np.zeros((1, 3))
        print(f"{s.name:22s} {' x '.join(f'{q:.2f}' for q in np.ptp(a, 0))}  min y {a[:, 1].min():.3f}  tris {s.m.tris()}")
