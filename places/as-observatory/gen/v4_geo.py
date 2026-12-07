# geodesic frame: frequency-3 icosphere, vertex at the crown, struts as chords (white steel), hubs at nodes
phi = (1 + 5 ** 0.5) / 2
iv = [(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0), (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
      (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)]
fi = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
      (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
def nrm(p): l = math.sqrt(sum(c * c for c in p)); return tuple(c / l for c in p)
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def sub(a, b): return tuple(x - y for x, y in zip(a, b))
def dot(a, b): return sum(x * y for x, y in zip(a, b))
# rotate so vertex 0 points up (+Y)
top = nrm(iv[0]); ax = nrm(cross(top, (0, 1, 0))); ang = math.acos(max(-1, min(1, dot(top, (0, 1, 0)))))
def rot(p):
    c, s = math.cos(ang), math.sin(ang); k = ax
    kxp = cross(k, p); kdp = dot(k, p)
    return tuple(p[i] * c + kxp[i] * s + k[i] * kdp * (1 - c) for i in range(3))
ivr = [rot(nrm(p)) for p in iv]
F = 4
verts = {}; edges = set()
def key(p): return tuple(round(c, 5) for c in p)
for (ia, ib, ic) in fi:
    A, B, Cc = ivr[ia], ivr[ib], ivr[ic]
    grid = {}
    for i in range(F + 1):
        for j in range(F + 1 - i):
            p = nrm(tuple(A[k] + (B[k] - A[k]) * i / F + (Cc[k] - A[k]) * j / F for k in range(3)))
            kk = key(p); verts[kk] = p; grid[(i, j)] = kk
    for i in range(F + 1):
        for j in range(F + 1 - i):
            for di, dj in [(1, 0), (0, 1), (-1, 1)]:
                q = (i + di, j + dj)
                if q in grid: edges.add(tuple(sorted([grid[(i, j)], grid[q]])))
def world(u): return (DC[0] + R * u[0], DC[1] + R * u[1], DC[2] + R * u[2])
comb("DomeFrame", ".", False)
nstrut = 0
for ka, kb in sorted(edges):
    pa, pb = world(verts[ka]), world(verts[kb])
    if max(pa[1], pb[1]) < PLINTH_Y + 0.05: continue
    mid = tuple((a + b) / 2 for a, b in zip(pa, pb))
    zd = nrm(sub(pb, pa)); L = math.dist(pa, pb)
    radial = nrm(sub(mid, DC))
    xd = nrm(cross(radial, zd)); yd = cross(zd, xd)
    tr = f"transform = Transform3D({xd[0]:.5f}, {yd[0]:.5f}, {zd[0]:.5f}, {xd[1]:.5f}, {yd[1]:.5f}, {zd[1]:.5f}, {xd[2]:.5f}, {yd[2]:.5f}, {zd[2]:.5f}, {mid[0]:.4f}, {mid[1]:.4f}, {mid[2]:.4f})"
    node(f"S{nstrut}", "DomeFrame", "CSGBox3D", props=[tr, f"size = {v(0.07, 0.15, L + 0.04)}", 'material = ExtResource("steel")'])
    nstrut += 1
nhub = 0
for kk, u in verts.items():
    p = world(u)
    if p[1] < PLINTH_Y + 0.05: continue
    node(f"H{nhub}", "DomeFrame", "CSGSphere3D", props=[f"position = {v(*p)}", "radius = 0.1", "radial_segments = 10", "rings = 5", 'material = ExtResource("steel")'])
    nhub += 1
rb = math.sqrt(R * R - (PLINTH_Y - DC[1]) ** 2)
node("RingBeam", "DomeFrame", "CSGTorus3D", props=[f"position = {v(DC[0], PLINTH_Y + 0.05, DC[2])}", f"inner_radius = {rb - 0.2:.3f}", f"outer_radius = {rb + 0.08:.3f}", "sides = 96", "ring_sides = 4", 'material = ExtResource("steel")'])
box("BelowCut", "DomeFrame", (DC[0], PLINTH_Y - 6, DC[2]), (34, 12, 34), "steel", op=SUB)
box("CollarCut", "DomeFrame", *PORCH_OUT, "steel", op=SUB)
print("dome struts", nstrut, "hubs", nhub)