"""Bounding box (x0,y0,z0,x1,y1,z1) of a prop scene in its own frame, from its .obj/primitive meshes."""
import re, math, functools, os
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
def _p(u): return u.replace("res://", ROOT + "/")
@functools.lru_cache(None)
def obj(path):
    lo = [9e9] * 3; hi = [-9e9] * 3
    for l in open(path):
        if l.startswith("v "):
            for i, c in enumerate(l.split()[1:4]): c = float(c); lo[i] = min(lo[i], c); hi[i] = max(hi[i], c)
    return lo + hi
def rot(p, d):   # YXZ euler, degrees
    x, y, z = p; a, b, c = (math.radians(v) for v in d)
    x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    x, z = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
    return x, y, z
def xf(bb, pos, r, s=(1, 1, 1)):
    ps = [rot((bb[i] * s[0], bb[j] * s[1], bb[k] * s[2]), r) for i in (0, 3) for j in (1, 4) for k in (2, 5)]
    return [min(p[i] for p in ps) + pos[i] for i in range(3)] + [max(p[i] for p in ps) + pos[i] for i in range(3)]
def vec(t, k, d):
    m = re.search(rf"^{k} = Vector3\((.*?)\)", t, re.M); return [float(v) for v in m[1].split(",")] if m else d
@functools.lru_cache(None)
def scene(path):
    t = open(path).read()
    ext = {m[2]: m[1] for m in re.finditer(r'\[ext_resource [^\n]*?path="([^"]+)"[^\n]*? id="([^"]+)"', t)}
    sub = {}
    for m in re.finditer(r'\[sub_resource type="BoxMesh" id="([^"]+)"\](.*?)(?=\n\[)', t, re.S):
        s = vec(m[2], "size", [1, 1, 1]); sub[m[1]] = [-v / 2 for v in s] + [v / 2 for v in s]
    T = {}; out = None
    for m in re.finditer(r'\[node name="([^"]+)"([^\]]*(?:\[[^\]]*\][^\]]*)*)\]\n?(.*?)(?=\n\[|\Z)', t, re.S):
        name, head, body = m[1], m[2], m[3]; par = re.search(r'parent="([^"]+)"', head)
        key = "." if not par else name if par[1] == "." else par[1] + "/" + name
        chain = (T.get(par[1], []) if par else [])
        here = (vec(body, "position", [0, 0, 0]), vec(body, "rotation_degrees", [0, 0, 0]), vec(body, "scale", [1, 1, 1])) if par else ([0]*3, [0]*3, [1]*3)
        T[key] = ch = [here] + chain
        bb = None; i = re.search(r'instance=ExtResource\("([^"]+)"\)', head); q = re.search(r'^mesh = (Ext|Sub)Resource\("([^"]+)"\)', body, re.M)
        if i and ext[i[1]].endswith(".tscn"): bb = scene(_p(ext[i[1]]))
        elif q: bb = (obj(_p(ext[q[2]])) if ext.get(q[2], "").endswith(".obj") else None) if q[1] == "Ext" else sub.get(q[2])
        if bb:
            for c in ch: bb = xf(bb, *c)
            out = list(bb) if not out else [min(a, b) for a, b in zip(out[:3], bb[:3])] + [max(a, b) for a, b in zip(out[3:], bb[3:])]
    return out
if __name__ == "__main__":
    import sys
    for a in sys.argv[1:]:
        b = scene(_p("res://places/armillary/props/" + a + ".tscn")); print(f"{a:34}", *(f"{v:6.2f}" for v in b) if b else "?")
