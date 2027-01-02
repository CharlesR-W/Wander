"""Mesh + scene writer for props/stores (run through build.py). Numpy. Local axes: y up, front faces +Z.
Slots starting `oak`/`deal` are UV-mapped with the grain along U; `ink`, `paper`, `dial`... use atlas UVs; every
other slot is a local-triplanar palette material and needs no UVs."""
import math, os
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
ROOT_SHARED = os.path.abspath(OUT + "/../../../../assets/shared")
RES = "res://places/armillary/props/stores"; PAL = "res://places/armillary/materials"
MATS = {k: f"{PAL}/{k}_local.tres" for k in ("enamel_cream enamel_green steel_cream steel_greygreen steel_rib steel_lattice "
        "steel_bright brass bakelite leather wool_oat wool_navy felt_green cork paper slate").split()}
MATS |= {k: f"{RES}/materials/{k}.tres" for k in ("oak_uv oak_pale_uv deal_uv ink paper_art dial_lit woodwool canvas jute rope coir iron tinplate "
         "glass anode mica shirt beans green_beans silver copper cotton rubber getter cocoa chocolate foil bottle_green whisky glow straw stripe shoe red_lead water").split()}

def rot(rx=0, ry=0, rz=0):
    a, b, c = np.radians([rx, ry, rz])
    X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    return Y @ X @ Z

class Mesh:
    def __init__(self): self.g = {}; self.stack = [(np.eye(3), np.zeros(3))]; self.n = 0
    def at(self, pos=(0, 0, 0), r=(0, 0, 0)):
        m = self
        class C:
            def __enter__(s):
                R, t = m.stack[-1]; m.stack.append((R @ rot(*r), t + R @ np.array(pos, float)))
            def __exit__(s, *a): m.stack.pop()
        return C()
    def add(self, mat, P, F, UV=None, N=None, smooth=True):
        assert mat in MATS, mat
        P = np.asarray(P, float).reshape(-1, 3); F = np.asarray(F, int).reshape(-1, 3)
        UV = np.zeros((len(P), 2)) if UV is None else np.asarray(UV, float)
        if not smooth:
            P = P[F].reshape(-1, 3); UV = UV[F].reshape(-1, 2); F = np.arange(len(P)).reshape(-1, 3); N = None
        if N is None:
            fn = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); N = np.zeros_like(P)
            for k in range(3): np.add.at(N, F[:, k], fn)
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
        R, t = self.stack[-1]
        self.g.setdefault(mat, []).append((P @ R.T + t, UV, N @ R.T, F))
    # ---- primitives
    def box(self, mat, c, s, ch=.003, r=(0, 0, 0), grain=None):
        """chamfered box, centre c, size s"""
        self.n += 1; h = np.array(s, float) / 2; ch = min(ch, *(h * .45)); g = int(np.argmax(s)) if grain is None else grain
        o = np.array([math.sin(self.n * 12.99) * 43.7 % 1, math.sin(self.n * 78.2) * 12.5 % 1]) * 3
        P, N, U, F = [], [], [], []
        def face(ps, n, ax):
            n = np.array(n, float); b = len(P); ps = [np.array(p, float) for p in ps]
            ot = [k for k in range(3) if k != ax]
            if g in ot: u, v = g, [k for k in ot if k != g][0]
            else: u, v = sorted(ot, key=lambda k: -s[k])
            for p in ps: P.append(p); N.append(n); U.append((p[u] + o[0], p[v] + o[1]))
            for i in range(1, len(ps) - 1):
                t = (b, b + i, b + i + 1)
                if np.dot(np.cross(ps[i] - ps[0], ps[i + 1] - ps[0]), n) < 0: t = (t[0], t[2], t[1])
                F.append(t)
        V = lambda sg, a: [sg[k] * (h[k] if k == a else h[k] - ch) for k in range(3)]
        for a in range(3):
            b, c2 = [k for k in range(3) if k != a]
            for sa in (-1, 1):
                q = []
                for sb, sc in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                    sg = [0] * 3; sg[a], sg[b], sg[c2] = sa, sb, sc; q.append(V(sg, a))
                n = [0] * 3; n[a] = sa; face(q, n, a)
            for sb in (-1, 1):
                for sc in (-1, 1):          # edge strip along a
                    q = []
                    for sa, ax in ((-1, b), (-1, c2), (1, c2), (1, b)):
                        sg = [0] * 3; sg[a], sg[b], sg[c2] = sa, sb, sc; q.append(V(sg, ax))
                    n = [0] * 3; n[b], n[c2] = sb, sc; face(q, n, b if g != b else c2)
        for sg in np.ndindex(2, 2, 2):
            sg = [2 * k - 1 for k in sg]; face([V(sg, 0), V(sg, 1), V(sg, 2)], sg, 0 if g != 0 else 1)
        N = np.array(N); N /= np.linalg.norm(N, axis=1, keepdims=True)
        with self.at(c, r): self.add(mat, P, F, U, N)
    def grid(self, mat, P, wrap=False, flip=False, uv=None, smooth=True):
        """P (rows, cols, 3); uv None = metres, or (rows, cols, 2)"""
        P = np.asarray(P, float)
        if wrap: P = np.concatenate([P, P[:, :1]], 1)
        nr, nc = P.shape[:2]
        if uv is None:
            du = np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0); dv = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1)
            U, V = np.meshgrid(np.r_[0, np.cumsum(du)], np.r_[0, np.cumsum(dv)]); uv = np.dstack([U, V])
        i, j = np.mgrid[0:nr - 1, 0:nc - 1]; a = (i * nc + j).ravel(); b = a + 1; d = a + nc; c = d + 1
        F = np.r_[np.c_[a, b, c], np.c_[a, c, d]]
        if flip: F = F[:, [0, 2, 1]]
        Q = P.reshape(-1, 3); N = None
        if smooth:
            fn = np.cross(Q[F[:, 1]] - Q[F[:, 0]], Q[F[:, 2]] - Q[F[:, 0]]); N = np.zeros_like(Q)
            for k in range(3): np.add.at(N, F[:, k], fn)
            if wrap:
                N = N.reshape(nr, nc, 3); w = N[:, 0] + N[:, -1]; N[:, 0] = N[:, -1] = w; N = N.reshape(-1, 3)
        self.add(mat, Q, F, np.asarray(uv).reshape(-1, 2), N, smooth)
    def lathe(self, mat, prof, n=20, c=(0, 0, 0), r=(0, 0, 0), sharp=25, caps=True):
        """prof [(radius, y)] bottom to top round local y. Corners sharper than `sharp` degrees are hard edges."""
        prof = [tuple(map(float, p)) for p in prof]
        if caps and prof[0][0] > 1e-6: prof = [(0, prof[0][1])] + prof
        if caps and prof[-1][0] > 1e-6: prof = prof + [(0, prof[-1][1])]
        th = np.linspace(0, 2 * math.pi, n, endpoint=False); runs = [[prof[0]]]
        for k in range(1, len(prof)):
            runs[-1].append(prof[k])
            if k < len(prof) - 1:
                a = np.subtract(prof[k], prof[k - 1]); b = np.subtract(prof[k + 1], prof[k])
                if abs(math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a @ b))) > sharp: runs.append([prof[k]])
        with self.at(c, r):
            for q in runs:
                q = np.array(q); P = np.stack([q[:, :1] * np.cos(th), np.repeat(q[:, 1:], n, 1), q[:, :1] * np.sin(th)], 2)
                uv = None
                if mat in ("oak_uv", "oak_pale_uv", "deal_uv"):          # grain along the axis; across the face of a disc
                    W = np.concatenate([P, P[:, :1]], 1)
                    if np.ptp(q[:, 1]) < .35 * np.ptp(q[:, 0]): uv = W[:, :, [0, 2]]
                    else: uv = np.dstack([np.repeat(np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))][:, None], n + 1, 1) + .37 * c[0], np.repeat((np.linspace(0, 2 * math.pi, n + 1) * q[:, 0].max())[None], len(q), 0) + .61 * c[0]])
                self.grid(mat, P, wrap=True, flip=True, uv=uv)
    def cyl(self, mat, a, b, rad, n=12, rad2=None, ch=0.0):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); d /= L; r2 = rad if rad2 is None else rad2
        x = np.cross(d, (0, 0, 1) if abs(d[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); z = np.cross(x, d)
        R, t = self.stack[-1]; self.stack.append((R @ np.stack([x, d, z], 1), t + R @ a))
        self.lathe(mat, [(rad - ch, 0), (rad, ch), (r2, L - ch), (r2 - ch, L)] if ch else [(rad, 0), (r2, L)], n); self.stack.pop()
    def tube(self, mat, path, rad, n=8, closed=False):
        P = np.array(path, float); k = len(P); rad = np.broadcast_to(rad, (k,))
        T = (np.roll(P, -1, 0) - np.roll(P, 1, 0)) if closed else np.gradient(P, axis=0)
        T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-9)
        ref = np.array([0, 1, 0.]) if abs(T[0][1]) < .9 else np.array([1., 0, 0]); rows = []
        th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        for i in range(k):
            u = np.cross(T[i], ref); u /= np.linalg.norm(u); v = np.cross(u, T[i]); ref = v
            rows.append(P[i] + rad[i] * (np.outer(np.cos(th), u) + np.outer(np.sin(th), v)))
        if closed: rows.append(rows[0])
        self.grid(mat, rows, wrap=True, flip=True)
        if not closed:
            for e, q in ((0, rows[0]), (-1, rows[-1])):
                F = [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)]
                if e == -1: F = [(a, c, b) for a, b, c in F]
                self.add(mat, np.r_[P[e][None], q], [(a, c, b) for a, b, c in F] if False else F, smooth=False)
    def torus(self, mat, R, r, c=(0, 0, 0), ro=(0, 0, 0), n=32, m=8, arc=360):
        th = np.radians(np.linspace(0, arc, n + 1)[: n if arc == 360 else n + 1])
        with self.at(c, ro): self.tube(mat, np.c_[R * np.cos(th), 0 * th, R * np.sin(th)], r, m, closed=arc == 360)
    def ball(self, mat, c, rad, n=12, s=(1, 1, 1)):
        ph = np.linspace(-math.pi / 2, math.pi / 2, max(4, n // 2 + 1)); th = np.linspace(0, 2 * math.pi, n, endpoint=False)
        P = np.stack([np.outer(np.cos(ph), np.cos(th)), np.outer(np.sin(ph), np.ones(n)), np.outer(np.cos(ph), np.sin(th))], 2)
        self.grid(mat, np.array(c) + rad * np.array(s) * P, wrap=True, flip=True)
    def quad(self, mat, c, w, h, uv=(0, 0, 1, 1), r=(0, 0, 0)):
        """flat picture facing +Z of its own frame; uv = (u0, v0, u1, v1), v down as in the image"""
        u0, v0, u1, v1 = uv; x, y = w / 2, h / 2
        with self.at(c, r):
            self.add(mat, [(-x, -y, 0), (x, -y, 0), (x, y, 0), (-x, y, 0)], [(0, 1, 2), (0, 2, 3)],
                     [(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)], np.tile([0, 0, 1.], (4, 1)))
    def bend(self, mat, rad, y0, y1, uv, arc=150, n=14, c=(0, 0, 0), face=0, edge=True):
        """picture wrapped on a cylinder round y, its middle at +Z; edge=True runs its border colour round the back"""
        u0, v0, u1, v1 = uv; a = np.linspace(-arc / 2, arc / 2, n); u = np.linspace(u0, u1, n)
        if edge:
            e = (u1 - u0) * .03; a = np.r_[a[0] - (360 - arc) / 2 + np.linspace(0, (360 - arc) / 2, 5)[:-1], a, a[-1] + np.linspace(0, (360 - arc) / 2, 5)[1:]]
            u = np.r_[np.full(4, u0 + e), u, np.full(4, u1 - e)]; u = np.clip(u, u0 + e, u1 - e)
        t = np.radians(a + face); P = [np.c_[rad * np.sin(t), np.full_like(t, y), rad * np.cos(t)] for y in (y0, y1)]
        P = np.array(P) + np.array(c)
        self.grid(mat, P, uv=np.array([np.c_[u, np.full_like(u, 1 - v1)], np.c_[u, np.full_like(u, 1 - v0)]]))
    def tris(self): return sum(len(f) for v in self.g.values() for *_, f in v)
    def bounds(self):
        P = np.concatenate([p for v in self.g.values() for p, *_ in v]); return P.min(0), P.max(0)
    def write(self, path):
        nm = os.path.basename(path)[:-4]; o = [f"# generated by gen/build.py; {self.tris()} tris", f"mtllib {nm}.mtl", f"o {nm}"]; b = 1
        for k, v in self.g.items():
            V, T, N, F = [], [], [], []
            for p, u, n, f in v: F.append(f + b); b += len(p); V.append(p); T.append(u); N.append(n)
            o += ["v %.5f %.5f %.5f" % tuple(x) for x in np.concatenate(V)] + ["vt %.5f %.5f" % tuple(x) for x in np.concatenate(T)]
            o += ["vn %.4f %.4f %.4f" % tuple(x) for x in np.concatenate(N)] + [f"usemtl {k}"]
            o += ["f %d/%d/%d %d/%d/%d %d/%d/%d" % (a, a, a, c, c, c, d, d, d) for a, c, d in np.concatenate(F)]
        open(path, "w").write("\n".join(o) + "\n")
        open(path[:-4] + ".mtl", "w").write("".join(f"newmtl {k}\nKd .8 .8 .8\n\n" for k in self.g))

CATALOGUE = []
def v3(a): return "Vector3(%s)" % ", ".join("%.5g" % x for x in a)
def save(name, mesh, boxes=(), room="", what="", kids=(), notes=()):
    """boxes [(centre, size[, yaw])]; kids [(node, scene path, pos, rot, {prop: text})]; notes [(centre, size, text)] = readable on [E]"""
    mesh.write(f"{OUT}/mesh/{name}.obj"); lo, hi = mesh.bounds(); sz = hi - lo
    root = "".join(w.capitalize() for w in name.split("_"))
    ext = [f'[ext_resource type="ArrayMesh" path="{RES}/mesh/{name}.obj" id="mesh"]']
    ext += [f'[ext_resource type="Material" path="{MATS[k]}" id="m_{k}"]' for k in mesh.g]
    sub, body = [], []
    body.append(f'[node name="{root}" type="StaticBody3D"]\nmetadata/summary = "{what} {sz[0]:.2f} x {sz[2]:.2f} x {sz[1]:.2f} m (w x d x h)"\n')
    body.append('[node name="Mesh" type="MeshInstance3D" parent="."]\nmesh = ExtResource("mesh")\n' +
                "".join(f'surface_material_override/{i} = ExtResource("m_{k}")\n' for i, k in enumerate(mesh.g)))
    for i, b in enumerate(boxes):
        sub.append(f'[sub_resource type="BoxShape3D" id="b{i}"]\nsize = {v3(b[1])}\n')
        body.append(f'[node name="Collision{i}" type="CollisionShape3D" parent="."]\nposition = {v3(b[0])}\n' +
                    (f"rotation_degrees = {v3((0, b[2], 0))}\n" if len(b) > 2 else "") + f'shape = SubResource("b{i}")\n')
    for i, (c, s, text) in enumerate(notes):
        if i == 0: ext.append('[ext_resource type="Script" path="res://core/kit/note.gd" id="note"]')
        sub.append(f'[sub_resource type="BoxShape3D" id="n{i}"]\nsize = {v3(s)}\n'); t = text.replace('"', '\\"')
        body.append(f'[node name="Read{i}" type="StaticBody3D" parent="."]\nposition = {v3(c)}\nscript = ExtResource("note")\ntext = "{t}"\n')
        body.append(f'[node name="Shape" type="CollisionShape3D" parent="Read{i}"]\nshape = SubResource("n{i}")\n')
    seen = {}
    for nm, path, pos, r, props in kids:
        if path.endswith(".tscn") or path.endswith(".gltf"):
            if path not in seen:
                seen[path] = f"k{len(seen)}"; ext.append(f'[ext_resource type="PackedScene" path="{path}" id="{seen[path]}"]')
            head = f'[node name="{nm}" parent="." instance=ExtResource("{seen[path]}")]'
        else: head = f'[node name="{nm}" type="{path}" parent="."]'
        body.append(f"{head}\nposition = {v3(pos)}\nrotation_degrees = {v3(r)}\n" + "".join(f"{k} = {v}\n" for k, v in props.items()))
    open(f"{OUT}/{name}.tscn", "w").write("[gd_scene format=3]\n\n" + "\n".join(ext) + "\n\n" + "\n".join(sub) + "\n" + "\n".join(body))
    CATALOGUE.append((name, sz, room, what, mesh.tris())); print(f"{name:20s} {mesh.tris():6d} tris  {sz[0]:.2f} x {sz[2]:.2f} x {sz[1]:.2f}  {len(mesh.g)} surf")
