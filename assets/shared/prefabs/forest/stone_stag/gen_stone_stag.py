"""Stone stag bridge (assets/shared/prefabs/forest/stone_stag.tscn): pose, reshape and bake the mesh.

Source: "Realistic Animated Elk 3D Model" by WildMesh 3D (Sketchfab, CC BY 4.0), a rigged low-poly elk
with a lying animation. This script skins it in its `Lying_Breathing_01` pose, lifts and turns the neck
so the chin rests on the far bank, then reshapes the torso into a bridge (longer, a little leaner and
shallower, arched over the gap), mirrors it so the head lies at -Z, scales it up and writes:
  stone_stag.obj          visual mesh (Loop-subdivided, smooth normals), one surface
  stone_stag_collide.obj  collider: the unsubdivided posed mesh shrunk 0.35 m into the body
  stone_stag_deck.obj     the walking deck (smooth ribbon along the walk line) + guard strips
  stone_stag_path.obj     the worn earth track draped on the back (stone_stag_path.gdshader)
  ../stone_stag.tscn      the prefab, with --tscn (hanging moss placed on the belly and antlers)
  stone_stag_layout.json  deck profile, hanging-moss anchors, key numbers (for the .tscn)
Run (from the repo root):
  uv run --with numpy --with scipy --with pygltflib --with trimesh --with rtree \
      python assets/shared/prefabs/forest/stone_stag/gen_stone_stag.py --out assets/shared/prefabs/forest/stone_stag \
      --tscn assets/shared/prefabs/forest/stone_stag.tscn [--preview /tmp/stag.png]
The source glb sits under a .gdignore (Godot never imports it; only the baked OBJs are used).
"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from pygltflib import GLTF2
from scipy.spatial.transform import Rotation as R
import trimesh

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4] if (HERE.parents[4] / "project.godot").exists() else Path.cwd()
SRC = ROOT / "assets/library/models/wildmesh_elk/elk.glb"

# ---------------------------------------------------------------- parameters (model units ~ metres / 100)
ANIM, TIME = "Lying_Breathing_01", 0.0
NECK_AXIS = [-0.56, 0.0, 0.83]          # horizontal, across the neck: + lifts the head
POSE = [  # world-space turns about each joint (applied down the chain)
    {"bone": "RigNeck1_019", "axis": [0, 1, 0], "deg": -20},     # swing the neck forward (toward +z here)
    {"bone": "RigNeck1_019", "axis": NECK_AXIS, "deg": 26},
    {"bone": "RigNeck2_020", "axis": NECK_AXIS, "deg": 20},
    {"bone": "RigNeck3_021", "axis": NECK_AXIS, "deg": 4},
    {"bone": "RigHead_00", "axis": [0, 1, 0], "deg": -45},       # turn the face forward, toward the path
    {"bone": "RigHead_00", "axis": [-1, 0, 0], "deg": -62},      # nose down: the jaw lies on the bank
    {"bone": "RigHead_00", "axis": [0, 0, 1], "deg": -8},        # roll it a little, resting
    {"bone": "Chifre", "scale": 0.6},
]
TORSO_JOINTS = {"RigRoot_01", "RigPelvis_02", "RigSpine1_011", "RigSpine2_012", "RigChest_013",
                "RigLFLegCollarbone_014", "RigRFLegCollarbone_030", "RigTail1_035", "RigTail2_036",
                "RigNeck1_019"}
TORSO_PREFIX = ("RigLB", "RigRB", "RigLF", "RigRF", "RigTail")
ANCHOR = "RigNeck2_020"   # the head and upper neck move as one block hung on this joint
RIDGE_X = -0.2      # the spine's x in the posed model
Z_MID = -0.1        # middle of the level back (model z)
WALK_OFFSET = 1.5   # metres: the walking line runs this far left (-X) of the spine, so it passes left of the neck
SCALE = 17.0        # metres per model unit
STRETCH = 1.55      # torso length factor
NARROW = 0.8        # torso width factor
SQUASH = 0.78       # torso depth factor (about the back)
BACK_Y = 0.62       # model y of the back top
ARCH = 2.4          # metres the middle of the back rises over the ends of the span
ARCH_HALF = 17.0    # metres: the arch's half-length (cosine bump)
LIP = 14.0          # lips at z = +-14 (prefab)
SPINE_AT_LIP = 0.35 # the stone back's top over the lip ground at the lips (m)
DECK_W = 1.6
END_DROP = 0.45     # how fast the back sinks into the banks past the lips
HEAD_SINK = 0.25    # the head's lowest point this far under the lip ground
HEAD_SHIFT = (0.0, 0.0, 0.0)
SHRINK = 0.35       # the body collider sits this far inside the stone
DECK_EXTEND = 4.0   # the deck runs this far past each lip
DECK_PROUD = 0.04   # deck over the stone
GUARD_H = 0.7
PATH_W = 2.2        # the worn track drawn along the back
PATH_LIFT = 0.07
SEAM_SNAP = 1.2     # metres: open edges of the head and neck closer than this to the other part snap onto it
SUBDIV = 1

CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def _acc(g, blob, i):
    a = g.accessors[i]
    bv = g.bufferViews[a.bufferView]
    dt = np.dtype(CT[a.componentType]); n = NC[a.type]
    off = (bv.byteOffset or 0) + (a.byteOffset or 0)
    stride = bv.byteStride or dt.itemsize * n
    raw = np.frombuffer(blob, dtype=np.uint8, count=stride * (a.count - 1) + dt.itemsize * n, offset=off)
    arr = np.lib.stride_tricks.as_strided(raw, shape=(a.count, dt.itemsize * n), strides=(stride, 1)).copy()
    arr = arr.view(dt).reshape(a.count, n).astype(np.float64)
    if a.normalized:
        arr /= np.iinfo(dt).max
    return arr


def _trs(t, r, s):
    m = np.eye(4); m[:3, :3] = R.from_quat(r).as_matrix() * np.asarray(s)[None, :]; m[:3, 3] = t
    return m


def pose_mesh():
    """Skin the elk in the lying pose with the neck re-posed. Returns vertices, faces, torso weight per
    vertex (1 = moves with the body, 0 = with the head), part id per face, and named joint positions."""
    g = GLTF2().load(str(SRC)); blob = g.binary_blob()
    N = len(g.nodes); names = [n.name for n in g.nodes]
    T = [np.array(n.translation or [0, 0, 0], float) for n in g.nodes]
    Q = [np.array(n.rotation or [0, 0, 0, 1], float) for n in g.nodes]
    S = [np.array(n.scale or [1, 1, 1], float) for n in g.nodes]
    M = [np.array(n.matrix, float).reshape(4, 4).T if n.matrix else None for n in g.nodes]
    anim = next(a for a in g.animations if a.name == ANIM)
    for ch in anim.channels:
        smp = anim.samplers[ch.sampler]
        ts = _acc(g, blob, smp.input)[:, 0]; vs = _acc(g, blob, smp.output)
        if smp.interpolation == "CUBICSPLINE":
            vs = vs.reshape(len(ts), 3, -1)[:, 1]
        v = vs[int(np.clip(np.searchsorted(ts, TIME), 0, len(ts) - 1))]
        nd = ch.target.node; M[nd] = None
        if ch.target.path == "translation": T[nd] = v
        elif ch.target.path == "rotation": Q[nd] = v / np.linalg.norm(v)
        elif ch.target.path == "scale": S[nd] = v
    W = {}
    for e in POSE:
        m = np.eye(3)
        if "axis" in e:
            ax = np.array(e["axis"], float)
            m = R.from_rotvec(np.radians(e["deg"]) * ax / np.linalg.norm(ax)).as_matrix()
        if "scale" in e:
            m = m * e["scale"]
        W.setdefault(names.index(e["bone"]), []).append(m)
    parent = [-1] * N
    for i, n in enumerate(g.nodes):
        for c in n.children or []:
            parent[c] = i
    G = [None] * N
    def glob(i):
        if G[i] is None:
            L = M[i] if M[i] is not None else _trs(T[i], Q[i], S[i])
            G[i] = L if parent[i] < 0 else glob(parent[i]) @ L
            for m in W.get(i, []):
                p = G[i][:3, 3].copy(); A = np.eye(4); A[:3, :3] = m; A[:3, 3] = p - m @ p
                G[i] = A @ G[i]
        return G[i]
    Vs, Fs, Ws, Ps = [], [], [], []
    off = 0
    for ni, n in enumerate(g.nodes):
        if n.mesh is None:
            continue
        for p in g.meshes[n.mesh].primitives:
            pos = _acc(g, blob, p.attributes.POSITION)
            idx = _acc(g, blob, p.indices)[:, 0].astype(np.int64).reshape(-1, 3)
            if n.skin is not None:
                sk = g.skins[n.skin]
                ibm = _acc(g, blob, sk.inverseBindMatrices).reshape(-1, 4, 4).transpose(0, 2, 1)
                J = np.stack([glob(j) @ ibm[k] for k, j in enumerate(sk.joints)])
                js = _acc(g, blob, p.attributes.JOINTS_0).astype(int)
                ws = _acc(g, blob, p.attributes.WEIGHTS_0); ws /= ws.sum(1, keepdims=True)
                Mv = np.einsum("vk,vkij->vij", ws, J[js])
                torso = np.array([names[j] in TORSO_JOINTS or names[j].startswith(TORSO_PREFIX) for j in sk.joints])
                wt = (ws * torso[js]).sum(1)
            else:
                Mv = np.broadcast_to(glob(ni), (len(pos), 4, 4)); wt = np.zeros(len(pos))
            P = np.einsum("vij,vj->vi", Mv, np.concatenate([pos, np.ones((len(pos), 1))], 1))[:, :3]
            Vs.append(P); Fs.append(idx + off); Ws.append(wt); Ps.append(np.full(len(P), len(Ps)))
            off += len(P)
    joints = {nm: glob(names.index(nm))[:3, 3].copy() for nm in ("RigNeck1_019", "RigNeck2_020", "RigHead_00", "RigChest_013", "RigPelvis_02")}
    return np.concatenate(Vs), np.concatenate(Fs), np.concatenate(Ws), np.concatenate(Ps), joints


def bump(z):
    return np.where(np.abs(z) < ARCH_HALF, 0.5 + 0.5 * np.cos(np.pi * z / ARCH_HALF), 0.0)


def torso_field(p):
    """model units in, prefab metres out (before the vertical placement): stretch, narrow, squash, arch."""
    x = (p[:, 0] - RIDGE_X) * NARROW
    z = (p[:, 2] - Z_MID) * STRETCH
    y = BACK_Y + (p[:, 1] - BACK_Y) * SQUASH
    out = np.stack([x, y, z], 1) * SCALE
    out[:, 0] += WALK_OFFSET
    out[:, 2] *= -1                                   # mirror: head toward -Z
    return out


def rigid_field(p, anchor):
    """the head: moved and scaled as a block, following the torso field at the neck's base."""
    a = torso_field(anchor[None])[0]
    q = (p - anchor) * SCALE
    q[:, 2] *= -1
    return q + a


def target(z):
    """the walking line's height: an arch over the gap, SPINE_AT_LIP at the lips, then down into the banks."""
    z = np.asarray(z, float)
    y = SPINE_AT_LIP + ARCH * (bump(z) - bump(np.array([LIP]))[0])
    past = np.maximum(np.abs(z) - LIP, 0)
    return y - END_DROP * past ** 2 / (past + 3.0)


def _smooth(y, n):
    k = np.ones(n) / n
    return np.convolve(np.pad(y, n // 2, mode="edge"), k, mode="valid")[: len(y)]


def ridge(P, w, zs):
    """the top of the back near the walking line, per 1 m of z (max y), lightly smoothed."""
    top = np.full(len(zs), np.nan)
    sel = (w > 0.9) & (np.abs(P[:, 0] - WALK_OFFSET) < 1.4)
    for i, z in enumerate(zs):
        m = sel & (np.abs(P[:, 2] - z) < 0.8)
        if m.any():
            top[i] = P[m, 1].max()
    ok = ~np.isnan(top)
    top = np.interp(zs, zs[ok], top[ok])
    return top


def build():
    V, F, Wt, part, J = pose_mesh()
    anchor = J[ANCHOR]
    w = np.clip(Wt, 0, 1)
    Vt = torso_field(V)
    a = torso_field(anchor[None])[0]
    # bend the body so its back follows the target line (a smooth, z-only vertical offset)
    zs = np.arange(-40.0, 40.0, 1.0)
    tz = Vt[w > 0.9, 2]
    zlo, zhi = tz.min() + 2, tz.max() - 2
    r = ridge(Vt, w, zs)
    off = target(zs) - r
    off = np.where(zs < zlo, np.interp(zlo, zs, off), np.where(zs > zhi, np.interp(zhi, zs, off), off))
    off = _smooth(off, 7)
    Vt[:, 1] += np.interp(Vt[:, 2], zs, off)
    a[1] += np.interp(a[2], zs, off)
    # the head: a rigid block hung on the neck's base, then set down so its chin rests on the bank
    Vh = (V - anchor) * SCALE
    Vh[:, 2] *= -1
    Vh += a
    head = (w < 0.05)
    Vh[:, 0] += HEAD_SHIFT[0]; Vh[:, 2] += HEAD_SHIFT[2]
    dy = -HEAD_SINK - np.percentile(Vh[head & (part == 0), 1], 1)
    print("head block lifted", round(float(dy), 2), "m")
    Vh[:, 1] += dy
    P = Vt * w[:, None] + Vh * (1 - w[:, None])
    F = F[:, ::-1]                                    # the mirror flips winding
    return P, F, w, part, zs, target(zs)


def preview(P, F, path, extra=None):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import PolyCollection
    tri = P[F]
    fn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); fn /= np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12
    L = np.array([0.4, 0.8, 0.45]); L /= np.linalg.norm(L)
    sh = np.clip(0.3 + 0.7 * (fn @ L), 0.15, 1)
    fig, axs = plt.subplots(2, 2, figsize=(20, 14))
    def draw(ax, xy, depth, title):
        o = np.argsort(depth)
        ax.add_collection(PolyCollection(xy[o], facecolors=np.stack([sh[o] * .8, sh[o] * .85, sh[o] * .75], 1), edgecolors="none"))
        ax.autoscale(); ax.set_aspect("equal"); ax.set_title(title); ax.grid(alpha=.3)
    # side from -X (looking +X): horizontal = z
    draw(axs[0, 0], np.stack([tri[:, :, 2], tri[:, :, 1]], -1), -tri[:, :, 0].mean(1), "side from -X (z right, y up)")
    gz = [-40, -LIP, -LIP + 5, LIP - 5, LIP, 40]; gy = [0, 0, -12, -12, 0, 0]
    axs[0, 0].plot(gz, gy, "b-", lw=1)
    if extra is not None:
        axs[0, 0].plot(extra[:, 0], extra[:, 1], "r-", lw=1.5)
    draw(axs[0, 1], np.stack([tri[:, :, 0], tri[:, :, 2]], -1), tri[:, :, 1].mean(1), "top (x right, z down)")
    axs[0, 1].axhline(LIP, color="b"); axs[0, 1].axhline(-LIP, color="b"); axs[0, 1].axvline(0, color="r", lw=.5)
    axs[0, 1].invert_yaxis()
    draw(axs[1, 0], np.stack([tri[:, :, 0], tri[:, :, 1]], -1), -tri[:, :, 2].mean(1), "from -Z end (head end), x right")
    a = np.radians(-40); b = np.radians(20)
    Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    W = tri @ (Rx @ Ry).T
    draw(axs[1, 1], W[:, :, :2], W[:, :, 2].mean(1), "3/4 from the +Z end")
    fig.tight_layout(); fig.savefig(path, dpi=55)


def write_obj(path, V, F, N=None):
    with open(path, "w") as f:
        f.write("# generated by gen_stone_stag.py\n")
        f.write("".join(f"v {x:.4f} {y:.4f} {z:.4f}\n" for x, y, z in V))
        if N is not None:
            f.write("".join(f"vn {x:.4f} {y:.4f} {z:.4f}\n" for x, y, z in N))
            f.write("".join(f"f {a+1}//{a+1} {b+1}//{b+1} {c+1}//{c+1}\n" for a, b, c in F))
        else:
            f.write("".join(f"f {a+1} {b+1} {c+1}\n" for a, b, c in F))


def visual_mesh(P, F, part):
    """weld and Loop-subdivide each part (head, body, antlers) on its own, smooth normals. The eyes go:
    closed stone lids read better than the model's eyeballs."""
    ms = []
    for pid in (0, 2, 3):
        m = trimesh.Trimesh(P, F[part[F[:, 0]] == pid], process=True)
        m.merge_vertices(digits_vertex=3)
        V, Fs = m.vertices, m.faces
        for _ in range(SUBDIV):
            V, Fs = trimesh.remesh.subdivide_loop(V, Fs, iterations=1)
        ms.append(trimesh.Trimesh(V, Fs, process=True))
    # close the neck seam: the head's and the body's open edges each snap onto the other surface
    for a, b in ((0, 1), (1, 0)):
        m, other = ms[a], ms[b]
        e = m.edges_sorted
        u, c = np.unique(e, axis=0, return_counts=True)
        bv = np.unique(u[c == 1])
        if len(bv):
            cp, d, _ = trimesh.proximity.closest_point(other, m.vertices[bv])
            near = d < SEAM_SNAP
            v = m.vertices.copy(); v[bv[near]] = cp[near]
            ms[a] = trimesh.Trimesh(v, m.faces, process=False)
    out = trimesh.util.concatenate(ms)
    out.merge_vertices(digits_vertex=2)   # one normal across the seam (else it shades as a line)
    return out


def collider_mesh(P, F, part):
    """the unsubdivided posed mesh, body and head shrunk into the stone so the deck is the only walk."""
    keep = part[F[:, 0]] != 1
    m = trimesh.Trimesh(P, F[keep], process=True)
    m.merge_vertices(digits_vertex=3)
    vp = np.zeros(len(m.vertices), int)
    # which part each welded vertex came from: nearest source vertex
    from scipy.spatial import cKDTree
    _, idx = cKDTree(P).query(m.vertices)
    vp = part[idx]
    shrink = np.where(vp == 3, 0.0, SHRINK)
    V = m.vertices - m.vertex_normals * shrink[:, None]
    return trimesh.Trimesh(V, m.faces, process=False)


def deck_mesh(vis, body):
    """a smooth heightfield ribbon on the visual back: rays down at each (x, z), smoothed, never under the
    stone, ramping onto the lip ground (y = 0) past the lips; plus guard strips over the gap."""
    xs = np.linspace(-DECK_W / 2, DECK_W / 2, 7)
    z1 = LIP + DECK_EXTEND
    zs = np.arange(-z1, z1 + 0.01, 0.5)
    X, Z = np.meshgrid(xs, zs)
    o = np.stack([X.ravel(), np.full(X.size, 40.0), Z.ravel()], 1)
    d = np.tile([0.0, -1.0, 0.0], (len(o), 1))
    loc, ri, _ = body.ray.intersects_location(o, d, multiple_hits=False)
    H = np.full(X.size, -50.0)
    H[ri] = loc[:, 1]
    H = H.reshape(X.shape)
    surf = H.copy()
    # ground beyond the lips; never below the lip ground past them
    past = np.abs(Z) > LIP
    H = np.where(past, np.maximum(H, 0.0), H)
    # each row (z) gets one height across (a flat ribbon, tilted a little to follow the back)
    row = H.max(1)
    for _ in range(3):
        row = np.maximum(_smooth(row, 5), row - 0.02)
    # ramp the last metres onto the ground at the ends
    ends = np.abs(zs) > LIP + DECK_EXTEND - 0.5
    row[ends] = np.maximum(0.0, row[ends])
    # limit grade to 35 deg
    g = np.tan(np.radians(33)) * 0.5
    for i in range(1, len(row)):
        row[i] = min(row[i], row[i - 1] + g) if row[i] > row[i - 1] + g else row[i]
    for i in range(len(row) - 2, -1, -1):
        row[i] = min(row[i], row[i + 1] + g) if row[i] > row[i + 1] + g else row[i]
    row = row + DECK_PROUD
    Dv, Df = [], []
    for i, z in enumerate(zs):
        Dv += [(-DECK_W / 2, row[i], z), (DECK_W / 2, row[i], z)]
    for i in range(len(zs) - 1):
        a = 2 * i
        Df += [(a, a + 2, a + 1), (a + 1, a + 2, a + 3)]
    # guards: thin vertical strips along both edges over the gap
    Gv, Gf = [], []
    gz = np.abs(zs) < LIP - 1.0
    for sx in (-1, 1):
        xg = sx * (DECK_W / 2 + 0.05)
        base = len(Dv) + len(Gv)
        idx = np.nonzero(gz)[0]
        for k, i in enumerate(idx):
            Gv += [(xg, row[i] - 0.3, zs[i]), (xg, row[i] + GUARD_H, zs[i])]
        for k in range(len(idx) - 1):
            a = base + 2 * k
            Gf += [(a, a + 2, a + 1), (a + 1, a + 2, a + 3)]
    V = np.array(Dv + Gv, float)
    return V, np.array(Df + Gf, int), zs, row, surf


def path_mesh(vis):
    """the worn track along the back: a strip draped on the stone (rays down, PATH_LIFT over it) with
    UV.x across (0..1) and UV.y a fade (0 at its ends, 1 over the gap) for stone_stag_path.gdshader."""
    xs = np.linspace(-PATH_W / 2, PATH_W / 2, 9)
    zs = np.arange(-LIP - 3.0, LIP + 3.01, 0.4)
    X, Z = np.meshgrid(xs, zs)
    o = np.stack([X.ravel(), np.full(X.size, 40.0), Z.ravel()], 1)
    loc, ri, _ = vis.ray.intersects_location(o, np.tile([0.0, -1.0, 0.0], (len(o), 1)), multiple_hits=False)
    H = np.full(X.size, -50.0); H[ri] = loc[:, 1]
    H = H.reshape(X.shape)
    fade = np.clip((LIP + 2.5 - np.abs(zs)) / 4.0, 0, 1)[:, None] * np.ones_like(X)
    fade = np.where(H < 0.05, 0.0, fade)
    H = np.maximum(H, -0.2) + PATH_LIFT
    V, UV, Fs = [], [], []
    nx = len(xs)
    for i in range(len(zs)):
        for j in range(nx):
            V.append((xs[j], H[i, j], zs[i])); UV.append((j / (nx - 1), 1.0 - fade[i, j]))   # OBJ import flips v
    for i in range(len(zs) - 1):
        for j in range(nx - 1):
            a = i * nx + j
            if fade[i:i + 2, j:j + 2].max() <= 0:
                continue
            Fs += [(a, a + nx, a + 1), (a + 1, a + nx, a + nx + 1)]   # counter-clockwise seen from above
    return np.array(V), np.array(UV), np.array(Fs)


def write_obj_uv(path, V, UV, F):
    with open(path, "w") as f:
        f.write("# generated by gen_stone_stag.py\n")
        f.write("".join(f"v {x:.4f} {y:.4f} {z:.4f}\n" for x, y, z in V))
        f.write("".join(f"vt {u:.4f} {v:.4f}\n" for u, v in UV))
        f.write("vn 0 1 0\n")
        f.write("".join(f"f {a+1}/{a+1}/1 {b+1}/{b+1}/1 {c+1}/{c+1}/1\n" for a, b, c in F))


def moss_anchors(vis, rng):
    """points on the belly's underside over the gap and under the antlers' tines, for hanging moss."""
    c = vis.triangles_center; n = vis.face_normals
    out = []
    belly = (n[:, 1] < -0.75) & (np.abs(c[:, 2]) < LIP - 3) & (c[:, 1] > -9) & (np.abs(c[:, 0]) < 9)
    ant = (n[:, 1] < -0.55) & (c[:, 1] > 4.0) & (c[:, 2] < -LIP - 2)
    for mask, count, sc, kind in ((belly, 14, (1.8, 2.8), "belly"), (ant, 9, (1.1, 1.6), "antler")):
        pts = c[mask]
        if not len(pts):
            continue
        chosen = [pts[rng.integers(len(pts))]]
        for _ in range(count - 1):
            dmin = np.min(np.linalg.norm(pts[:, None, :] - np.array(chosen)[None], axis=2), axis=1)
            chosen.append(pts[np.argmax(dmin)])
        for pnt in chosen:
            out.append({"pos": [round(float(v), 2) for v in (pnt + [0, 0.15, 0])], "yaw": round(float(rng.uniform(0, 360)), 1),
                        "scale": round(float(rng.uniform(*sc)), 2), "kind": kind, "variant": "ab"[int(rng.integers(2))]})
    return out


TSCN_HEAD = """[gd_scene format=3]

[ext_resource type="Script" path="res://core/kit/forest/stone_stag.gd" id="script"]
[ext_resource type="ArrayMesh" path="res://assets/shared/prefabs/forest/stone_stag/stone_stag.obj" id="mesh"]
[ext_resource type="ArrayMesh" path="res://assets/shared/prefabs/forest/stone_stag/stone_stag_collide.obj" id="collide"]
[ext_resource type="ArrayMesh" path="res://assets/shared/prefabs/forest/stone_stag/stone_stag_deck.obj" id="deck"]
[ext_resource type="Material" path="res://assets/shared/prefabs/forest/stone_stag/stone_stag.tres" id="stone"]
[ext_resource type="ArrayMesh" path="res://assets/shared/prefabs/forest/stone_stag/stone_stag_path.obj" id="path"]
[ext_resource type="Material" path="res://assets/shared/prefabs/forest/stone_stag/stone_stag_path.tres" id="path_mat"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/forest/hanging_moss_a.tscn" id="moss_a"]
[ext_resource type="PackedScene" path="res://assets/shared/prefabs/forest/hanging_moss_b.tscn" id="moss_b"]

[node name="stone_stag" type="Node3D"]
script = ExtResource("script")
collide_mesh = ExtResource("collide")
deck_mesh = ExtResource("deck")
metadata/summary = "{summary}"
metadata/abutments_x = {lip}
metadata/span_axis = "Z"
metadata/deck_y = 0.0
metadata/radius = 30.0
metadata/tris = {tris}

[node name="Stone" type="MeshInstance3D" parent="." groups=["nav_skip"]]
mesh = ExtResource("mesh")
surface_material_override/0 = ExtResource("stone")

[node name="Path" type="MeshInstance3D" parent="." groups=["nav_skip"]]
cast_shadow = 0
mesh = ExtResource("path")
surface_material_override/0 = ExtResource("path_mat")

[node name="Moss" type="Node3D" parent="."]
"""


def write_tscn(path, lay):
    summary = (f"Colossal stone stag asleep across a ravine, walked as a bridge: lips {2 * LIP:.0f} m apart at local z = +-{LIP:.0f}, "
               f"y = 0 (origin = middle of the walk line at lip ground). Hindquarters +Z, head -Z resting on the north bank "
               f"{lay['head_x'][0]:.0f}-{lay['head_x'][1]:.0f} m to +X of the walk line, antlers to {lay['antler_top']:.0f} m. "
               f"Walked on an invisible {DECK_W:.1f} m deck along x = 0 (arched, {lay['deck_mid']:.1f} m over the lips at mid-span, "
               f"ramping to y = 0 {DECK_EXTEND:.0f} m past each lip; guards over the gap); body trimesh collider 0.35 m inside the stone. "
               f"Belly hangs ~{-lay['belly_mid']:.0f} m into the gap; ends bury into the banks. WildMesh 3D elk (CC BY 4.0), relic_statue stone")
    out = [TSCN_HEAD.format(summary=summary, lip=LIP, tris=lay["tris"])]
    for i, m in enumerate(lay["moss"]):
        x, y, z = m["pos"]; sc = m["scale"]
        out.append(f'[node name="Moss{i}" parent="Moss" instance=ExtResource("moss_{m["variant"]}")]\n'
                   f"transform = Transform3D({sc * np.cos(np.radians(m['yaw'])):.4f}, 0, {-sc * np.sin(np.radians(m['yaw'])):.4f}, 0, {sc:.4f}, 0, "
                   f"{sc * np.sin(np.radians(m['yaw'])):.4f}, 0, {sc * np.cos(np.radians(m['yaw'])):.4f}, {x}, {y}, {z})\n")
    Path(path).write_text("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--preview"); ap.add_argument("--src"); ap.add_argument("--out"); ap.add_argument("--tscn")
    a = ap.parse_args()
    if a.src: SRC = Path(a.src)
    P, F, w, part, zs, tl = build()
    fpart = part[F[:, 0]]
    print("bbox", P.min(0).round(2), P.max(0).round(2), "tris", len(F))
    print("head part bbox", P[part == 0].min(0).round(2), P[part == 0].max(0).round(2), "antler top", P[part == 3, 1].max().round(2))
    if a.preview:
        preview(P, F, a.preview, np.stack([zs, tl], 1))
    if a.out:
        out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
        vis = visual_mesh(P, F, part)
        col = collider_mesh(P, F, fpart)
        body = trimesh.Trimesh(P, F[fpart == 2], process=True)
        DV, DF, dz, drow, surf = deck_mesh(vis, body)
        low = (part == 3) & (np.abs(P[:, 0]) < 2.0)
        if low.any():
            print("antler over the walk line: lowest", P[low, 1].min().round(2), "at z", P[low][np.argmin(P[low, 1]), 2].round(1))
        write_obj(out / "stone_stag.obj", vis.vertices, vis.faces, vis.vertex_normals)
        write_obj(out / "stone_stag_collide.obj", col.vertices, col.faces)
        write_obj(out / "stone_stag_deck.obj", DV, DF)
        PV, PUV, PF = path_mesh(vis)
        write_obj_uv(out / "stone_stag_path.obj", PV, PUV, PF)
        moss = moss_anchors(vis, np.random.default_rng(7))
        lay = {"tris": int(len(vis.faces)), "collide_tris": int(len(col.faces)), "deck_tris": int(len(DF)),
               "bbox": [vis.bounds[0].round(2).tolist(), vis.bounds[1].round(2).tolist()],
               "deck": [[round(float(z), 2), round(float(y), 3)] for z, y in zip(dz, drow)],
               "deck_mid": round(float(np.interp(0, dz, drow)), 2),
               "antler_top": round(float(P[part == 3, 1].max()), 2),
               "head_bbox": [P[part == 0].min(0).round(2).tolist(), P[part == 0].max(0).round(2).tolist()],
               "moss": moss,
               "head_x": [round(float(P[part == 0, 0].min()), 1), round(float(P[part == 0, 0].max()), 1)],
               "belly_mid": round(float(vis.vertices[np.abs(vis.vertices[:, 2]) < 2, 1].min()), 1)}
        (out / "stone_stag_layout.json").write_text(json.dumps(lay, indent=1))
        if a.tscn:
            write_tscn(a.tscn, lay)
        print("visual tris", len(vis.faces), "collider", len(col.faces), "deck", len(DF), "deck mid", lay["deck_mid"],
              "max surf-deck gap", float(np.max(surf.max(1) - (drow - DECK_PROUD))))
        if a.preview:
            preview(vis.vertices, vis.faces, str(Path(a.preview).with_suffix("")) + "_sub.png", np.stack([dz, drow], 1))
