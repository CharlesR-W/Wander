# ================================================================ v6: a small orderly maze of back-to-back bookshelves on the glass deck
# 3 m grid on the deck's beam lines. A reading room in the middle (the axis from the stair runs through it to the east glass),
# a ring of passages round it with two desk bays open to the north glass, a nook by the stair, a lounge bay under the
# mezzanine's south end. Inner walls 1.6 m (sheltered), walls facing the open rim 1.05 m (you see over them to the glass).
CS = GS; X0 = GX0; Z0 = GZ0
HW = 0.27   # half wall thickness (two 0.26 runs back to back + 0.02)
RCLIP = 11.6
def cx(i): return X0 + (i + 0.5) * CS
def cz(j): return Z0 + (j + 0.5) * CS
M = {(0,-1),(1,-1),(2,-1),(3,-1), (0,0),(1,0),(2,0),(3,0), (0,1),(1,1),(2,1),(3,1), (-1,2),(0,2),(1,2),(2,2),(3,2)}
TCELLS = {(-1,-1),(-1,0),(-1,1)}          # the mezzanine: its faces get one-sided shelving instead
OPEN = set()
def o(a,b): OPEN.add(frozenset([a,b]))
for a_, b_ in [((1,0),(2,0)), ((1,1),(2,1)), ((1,0),(1,1)), ((2,0),(2,1))]: o(a_, b_)     # the reading room (2 x 2 cells)
o((0,0),(1,0)); o((2,0),(3,0)); o((3,0),(4,0))                                          # the axis: stair foot -> room -> east glass
o((0,-1),(0,0)); o((0,0),(0,1))                                                         # west column; (0,1) is a nook by the stair
o((0,-1),(0,-2))                                                                         # in from the door's forecourt
o((0,-1),(1,-1)); o((1,-1),(1,-2))                                                      # north-west desk bay, open to the north glass
o((2,-1),(3,-1)); o((2,-1),(2,-2))                                                      # north-east desk bay, open to the north glass
o((3,-1),(3,0)); o((3,0),(3,1)); o((3,1),(3,2)); o((3,2),(3,3))                         # east column, out to the south-east rim
o((3,2),(2,2)); o((2,2),(1,2)); o((1,2),(1,3))                                          # south row, out to the south rim
o((-1,2),(0,2)); o((0,2),(0,3)); o((-1,2),(-2,2)); o((-1,2),(-1,3))                     # lounge bay below the mezzanine's south end
def walls():
    segs=set()
    for (i,j) in M:
        for (di,dj) in [(1,0),(-1,0),(0,1),(0,-1)]:
            n=(i+di,j+dj)
            if frozenset([(i,j),n]) in OPEN: continue
            if n in TCELLS: continue
            if di==1: segs.add((X0+(i+1)*CS,Z0+j*CS,X0+(i+1)*CS,Z0+(j+1)*CS))
            if di==-1: segs.add((X0+i*CS,Z0+j*CS,X0+i*CS,Z0+(j+1)*CS))
            if dj==1: segs.add((X0+i*CS,Z0+(j+1)*CS,X0+(i+1)*CS,Z0+(j+1)*CS))
            if dj==-1: segs.add((X0+i*CS,Z0+j*CS,X0+(i+1)*CS,Z0+j*CS))
    return [tuple(round(c,4) for c in s) for s in segs]
def merge(segs):
    out=[]
    for s in sorted(segs, key=lambda s:(s[0]!=s[2], s[0] if s[0]==s[2] else s[1], s[1] if s[0]==s[2] else s[0])):
        if out:
            p=out[-1]
            if s[0]==s[2]==p[0]==p[2] and abs(s[1]-p[3])<1e-6: out[-1]=(p[0],p[1],s[2],s[3]); continue
            if s[1]==s[3]==p[1]==p[3] and abs(s[0]-p[2])<1e-6: out[-1]=(p[0],p[1],s[2],s[3]); continue
        out.append(s)
    return out
def clip(segs):
    out=[]
    for (x0,z0,x1,z1) in segs:
        L=math.hypot(x1-x0,z1-z0); ux,uz=(x1-x0)/L,(z1-z0)/L
        ins=[k*0.05 for k in range(int(round(L/0.05))+1) if rdc(x0+ux*k*0.05,z0+uz*k*0.05)<=RCLIP-HW]
        if not ins: continue
        t0,t1=min(ins),max(ins)
        if t1-t0<0.9: continue
        out.append((round(x0+ux*t0,3),round(z0+uz*t0,3),round(x0+ux*t1,3),round(z0+uz*t1,3)))
    return out

E("Material", "res://places/arctic-station/materials/obs_shelf_oak.tres", "shelfoak")
WH_IN, WH_OUT, SD, PW = 1.6, 1.05, 0.26, 0.56   # v6 wall heights: inner walls 1.6 (5 levels), walls facing the open rim 1.05 (3 levels)
def is_outer(ln):
    """A line is 'outer' if any cell beside it is outside the maze (and not the mezzanine): it stays low, for the view."""
    x0, z0, x1, z1 = ln
    horiz = abs(z0 - z1) < 1e-6
    n = max(1, round(((x1 - x0) if horiz else (z1 - z0)) / CS))
    for k in range(n):
        t = (k + 0.5) / n
        mx, mz = x0 + (x1 - x0) * t, z0 + (z1 - z0) * t
        if horiz:
            i = math.floor((mx - X0) / CS); j = round((mz - Z0) / CS)
            side = [(i, j - 1), (i, j)]
        else:
            i = round((mx - X0) / CS); j = math.floor((mz - Z0) / CS)
            side = [(i - 1, j), (i, j)]
        if any(c not in M and c not in TCELLS for c in side): return True
    return False
def on_face(px, pz):
    if abs(px - TX1) < 1e-3 and TZ0 - 1e-3 <= pz <= TZ1 + 1e-3: return True
    return (abs(pz - TZ0) < 1e-3 or abs(pz - TZ1) < 1e-3) and px <= TX1 + 1e-3
lines = clip(merge(walls()))
units = walls()
def has_perp(px, pz, horiz, side):
    """Is there a wall edge leaving node (px,pz) perpendicular to a line (horiz?) toward side (+1/-1)?"""
    for (x0, z0, x1, z1) in units:
        if horiz and abs(x0 - x1) < 1e-6 and abs(x0 - px) < 1e-6:
            if side > 0 and abs(z0 - pz) < 1e-6: return True
            if side < 0 and abs(z1 - pz) < 1e-6: return True
        if (not horiz) and abs(z0 - z1) < 1e-6 and abs(z0 - pz) < 1e-6:
            if side > 0 and abs(x0 - px) < 1e-6: return True
            if side < 0 and abs(x1 - px) < 1e-6: return True
    return False
def interior_of_other(px, pz, me):
    for ln in lines:
        if ln is me: continue
        x0, z0, x1, z1 = ln
        if abs(x0 - x1) < 1e-6 and abs(x0 - px) < 1e-6 and z0 + 1e-6 < pz < z1 - 1e-6: return True
        if abs(z0 - z1) < 1e-6 and abs(z0 - pz) < 1e-6 and x0 + 1e-6 < px < x1 - 1e-6: return True
    return False
comb("MazeFrame", ".", True, extra=['metadata/footstep = "wood"'])
posts = {}; nrun = 0; seed = 400; wall_len = 0.0
for li, ln in enumerate(lines):
    x0, z0, x1, z1 = ln
    horiz = abs(z0 - z1) < 1e-6
    L = (x1 - x0) if horiz else (z1 - z0)
    outer = is_outer(ln); WH = WH_OUT if outer else WH_IN; LV = 3 if outer else 5; wall_len += L
    # ends butting the terrace's book-lined faces stop at the face of those books: no post, no cap overhang
    f0, f1 = on_face(x0, z0), on_face(x1, z1)
    s0 = SD if f0 else 0.0; s1 = SD if f1 else 0.0
    e0 = 0.0 if f0 else HW; e1 = 0.0 if f1 else HW
    if horiz:
        box(f"Spine{li}", "MazeFrame", ((x0 + s0 + x1 - s1) / 2, RING + WH / 2, z0), (L - s0 - s1, WH, 2 * HW - 2 * SD + 0.004), "shelfoak")
        box(f"Cap{li}", "MazeFrame", ((x0 + s0 - e0 + x1 - s1 + e1) / 2, RING + WH + 0.015, z0), (L - s0 - s1 + e0 + e1, 0.03, 2 * HW + 0.03), "shelfoak")
    else:
        box(f"Spine{li}", "MazeFrame", (x0, RING + WH / 2, (z0 + s0 + z1 - s1) / 2), (2 * HW - 2 * SD + 0.004, WH, L - s0 - s1), "shelfoak")
        box(f"Cap{li}", "MazeFrame", (x0, RING + WH + 0.018, (z0 + s0 - e0 + z1 - s1 + e1) / 2), (2 * HW + 0.03, 0.03, L - s0 - s1 + e0 + e1), "shelfoak")
    # posts at both ends unless the end is the stem of a T (it then butts into the other wall's face) or meets the terrace
    for (px, pz), f in (((x0, z0), f0), ((x1, z1), f1)):
        if not f and not interior_of_other(px, pz, ln):
            kk = (round(px, 3), round(pz, 3)); posts[kk] = max(posts.get(kk, 0.0), WH)
    # interior nodes (on the 2 m grid) along the line: where a wall leaves on one side, that face splits
    gnodes = []
    if horiz:
        k0 = math.ceil((x0 - X0) / CS - 1e-6); k1 = math.floor((x1 - X0) / CS + 1e-6)
        gnodes = [X0 + k * CS for k in range(k0, k1 + 1) if x0 + 1e-6 < X0 + k * CS < x1 - 1e-6]
    else:
        k0 = math.ceil((z0 - Z0) / CS - 1e-6); k1 = math.floor((z1 - Z0) / CS + 1e-6)
        gnodes = [Z0 + k * CS for k in range(k0, k1 + 1) if z0 + 1e-6 < Z0 + k * CS < z1 - 1e-6]
    for side in (1, -1):
        cuts = [t for t in gnodes if (has_perp(t, z0, True, side) if horiz else has_perp(x0, t, False, side))]
        for t in gnodes:
            if (has_perp(t, z0, True, 1) and has_perp(t, z0, True, -1)) if horiz else (has_perp(x0, t, False, 1) and has_perp(x0, t, False, -1)):
                kk = (round(t, 3), round(z0, 3)) if horiz else (round(x0, 3), round(t, 3)); posts[kk] = max(posts.get(kk, 0.0), WH)
        a0 = (x0 if horiz else z0) + (SD + 0.002 if f0 else PW / 2)
        stops = [(t - HW, t + HW) for t in cuts] + [((x1 if horiz else z1) - (SD + 0.002 if f1 else PW / 2), None)]
        for (e, nxt) in stops:
            seg = e - a0
            if seg > 0.45:
                bays = max(1, round(seg / 0.85))
                if horiz:
                    if side > 0: pos, rot = (a0, RING, z0 + HW), 0       # books face +z, run along +x
                    else: pos, rot = (e, RING, z0 - HW), 180             # books face -z, run along -x
                else:
                    if side > 0: pos, rot = (x0 + HW, RING, e), 90       # books face +x, run along -z
                    else: pos, rot = (x0 - HW, RING, a0), 270            # books face -x, run along +z
                node(f"Stack{nrun}", ".", "Node3D", props=[f"position = {v(*pos)}", f"rotation_degrees = Vector3(0, {rot}, 0)", 'script = ExtResource("shelf")',
                     f"length = {seg:.3f}", f"bay_width = {seg / bays:.3f}", f"height = {WH}", f"levels = {LV}", f"depth = {SD}", f"seed = {seed}",
                     "fill = 0.86", 'frame_material = ExtResource("shelfoak")', 'side_edge_material = ExtResource("shelfoak")',
                     'shelf_material = ExtResource("shelfoak")', 'edge_material = ExtResource("shelfoak")'])
                nrun += 1; seed += 1
            if nxt is not None: a0 = nxt
# the terrace's three maze-facing faces: one-sided shelving under the deck overhang, split where a maze wall butts in
FH = TER - 0.12 - RING
def butting(face):
    out = []
    for (x0, z0, x1, z1) in lines:
        for (px, pz) in ((x0, z0), (x1, z1)):
            if face == "front" and abs(px - TX1) < 1e-3 and abs(z0 - z1) < 1e-6 and TZ0 < pz < TZ1: out.append(pz)
            if face == "north" and abs(pz - TZ0) < 1e-3 and abs(x0 - x1) < 1e-6 and px < TX1: out.append(px)
            if face == "south" and abs(pz - TZ1) < 1e-3 and abs(x0 - x1) < 1e-6 and px < TX1: out.append(px)
    return sorted(set(round(c, 3) for c in out))
def xmin_face(zf):
    x = TX1
    while rdc(x - 0.05, zf) <= PL_IN - 0.45: x -= 0.05
    return x
nfas = 0
def fascia(face, lo, hi, cuts):
    global nfas
    segs = []; a = lo
    for c in cuts:
        if lo < c < hi: segs.append((a, c - HW)); a = c + HW
    segs.append((a, hi))
    for (a, e) in segs:
        seg = e - a
        if seg < 0.45: continue
        bays = max(1, round(seg / 0.85))
        if face == "front": pos, rot = (TX1 + SD, RING, e), 90
        elif face == "north": pos, rot = (e, RING, TZ0 - SD), 180
        else: pos, rot = (a, RING, TZ1 + SD), 0
        node(f"FaceStack{nfas}", ".", "Node3D", props=[f"position = {v(*pos)}", f"rotation_degrees = Vector3(0, {rot}, 0)", 'script = ExtResource("shelf")',
             f"length = {seg:.3f}", f"bay_width = {seg / bays:.3f}", f"height = {FH:.3f}", "levels = 5", f"depth = {SD}", f"seed = {700 + nfas}",
             "fill = 0.86", 'frame_material = ExtResource("shelfoak")', 'side_edge_material = ExtResource("shelfoak")',
             'shelf_material = ExtResource("shelfoak")', 'edge_material = ExtResource("shelfoak")'])
        nfas += 1
fc = butting("front")
fascia("front", TZ0, SZ0 - 0.32, [c for c in fc if c < SZ0])
fascia("front", SZ1 + 0.32, TZ1, [c for c in fc if c > SZ1])
fascia("north", xmin_face(TZ0 - SD), TX1, butting("north"))
fascia("south", xmin_face(TZ1 + SD), TX1, butting("south"))
for k, zc in enumerate((TZ0 - SD / 2, TZ1 + SD / 2)):
    box(f"FaceCorner{k}", "MazeFrame", (TX1 + SD / 2, RING + FH / 2, zc), (SD, FH, SD), "shelfoak")
print("terrace face runs", nfas)
for pi, (px, pz) in enumerate(sorted(posts)):
    ph = posts[(px, pz)]
    box(f"Post{pi}", "MazeFrame", (px, RING + (ph + 0.045) / 2, pz), (PW, ph + 0.045, PW), "shelfoak")
    box(f"PostCap{pi}", "MazeFrame", (px, RING + ph + 0.055, pz), (PW + 0.03, 0.02, PW + 0.03), "shelfoak")
print("maze lines", len(lines), "wall length %.1f m" % wall_len, "shelf runs", nrun, "posts", len(posts))
MZ = lambda i, j: (X0 + (i + 0.5) * CS, Z0 + (j + 0.5) * CS)

# ---------------------------------------------------------------- the reading room: one big table, six chairs, a rug, the whiteboard
RX, RZ = X0 + 2 * CS, Z0 + 1.2 * CS + 0.45          # table centre (8.6, 5.75): the axis (z 3.2) stays clear north of the chairs
box("RoomRug", ".", (RX, RING + 0.006, RZ), (4.4, 0.012, 2.9), "rug")
solid_table("ReadTable", RX, RING, RZ, 0, L=3.8)
for k, dx in enumerate((-1.3, 0.0, 1.3)):
    solid_chair(f"ReadChairN{k}", RX + dx, RING, RZ - 0.8, -90 + 4 * (k - 1))
    solid_chair(f"ReadChairS{k}", RX + dx + 0.1, RING, RZ + 0.8, 90 - 5 * (k - 1))
node("ReadBook", ".", None, inst="bookopen", props=[f"position = {v(RX - 0.6, RING + 0.75, RZ - 0.15)}", "rotation_degrees = Vector3(0, 15, 0)"])
node("ReadBook2", ".", None, inst="book", props=[f"position = {v(RX + 0.9, RING + 0.75, RZ + 0.2)}", "rotation_degrees = Vector3(0, -30, 0)"])
node("Whiteboard", ".", None, inst="whiteboard", props=[f"position = {v(X0 + 3 * CS - HW - 0.5, RING, RZ + 0.4)}", "rotation_degrees = Vector3(0, 270, 0)"])
# ---------------------------------------------------------------- desk bays open to the north glass (the crevasse beyond)
for k, i in enumerate((1, 2)):
    bx, bz = MZ(i, -1)
    dz = Z0 - CS + 0.75                              # desk just inside the bay's open north side
    solid_table(f"BayDesk{k}", bx, RING, dz, 0)
    solid_chair(f"BayChair{k}", bx + 0.1, RING, dz + 0.7, 90)
    node(f"BayLamp{k}", ".", None, inst="desklamp", props=[f"position = {v(bx + 0.55, RING + 0.75, dz - 0.2)}", "rotation_degrees = Vector3(0, 200, 0)"])
    node(f"BayLampLight{k}", ".", "Node3D", props=[
        f"position = {v(bx + 0.5, RING + 1.12, dz - 0.05)}", 'script = ExtResource("fixture")', 'kind = "bulb"', "color = Color(1, 0.84, 0.62, 1)",
        "energy = 1.0", "light_range = 3.0", "shadows = false", "cord = 0.01"])
    node(f"BayBook{k}", ".", None, inst="bookopen", props=[f"position = {v(bx - 0.25, RING + 0.75, dz + 0.05)}", f"rotation_degrees = Vector3(0, {-80 + 30 * k}, 0)"])
# ---------------------------------------------------------------- the nook by the stair (0,1): a card catalogue and an armchair facing north
nx_, nz_ = MZ(0, 1)
armchair("StairNookChair", nx_ + 0.1, RING, nz_ + 0.75, 90)
solid_block("StairNookTable", nx_ + 0.85, RING, nz_ + 0.95, 0, s=(0.45, 0.5, 0.45))
comb("Catalogue", ".", True)
cbx = X0 + CS - HW - 0.24
box("Body", "Catalogue", (cbx, RING + 0.55, nz_ - 0.6), (0.46, 1.1, 1.1), "shelfoak")
for r_ in range(5):
    for c_ in range(4):
        box(f"D{r_}{c_}", "Catalogue", (cbx - 0.23, RING + 0.2 + r_ * 0.19, nz_ - 0.6 - 0.4125 + c_ * 0.275), (0.02, 0.16, 0.25), "shelfoak")
        box(f"H{r_}{c_}", "Catalogue", (cbx - 0.245, RING + 0.24 + r_ * 0.19, nz_ - 0.6 - 0.4125 + c_ * 0.275), (0.012, 0.015, 0.06), "stainless")
# ---------------------------------------------------------------- lounge bay under the mezzanine's south end, open to the south-west glass
lx_, lz_ = MZ(-1, 2)
armchair("LoungeChair", lx_ - 0.2, RING, lz_ + 0.3, -125)
armchair("LoungeChair2", lx_ + 0.9, RING, lz_ + 0.7, -80)
solid_block("LoungeTable", lx_ + 0.45, RING, lz_ + 1.25, 15, s=(0.5, 0.48, 0.5))
floor_lamp("LoungeLamp", lx_ - 0.75, RING, lz_ - 0.7, 1.4, False)
# ---------------------------------------------------------------- the rim: a long work table at the south glass, two chairs at the east end of the axis
SX, SZ = 8.6, 15.2
solid_table("SouthTable", SX, RING, SZ, 0, L=3.8)
for k, dx in enumerate((-1.1, 0.0, 1.1)):
    solid_chair(f"SouthChair{k}", SX + dx, RING, SZ - 0.75, 270 + 6 * (k - 1))
node("SouthBook", ".", None, inst="bookopen", props=[f"position = {v(SX - 0.4, RING + 0.75, SZ)}", "rotation_degrees = Vector3(0, 95, 0)"])
EX_ = 19.2
armchair("EastChairA", EX_, RING, 2.3, -8)
armchair("EastChairB", EX_, RING, 4.1, 8)
solid_block("EastTable", EX_ + 0.15, RING, 3.2, 0, s=(0.5, 0.5, 0.5))
# perimeter bench along the glass where it is too low to stand under (r 12.45..13.05), open at the door
comb("RimBench", ".", True, extra=['metadata/footstep = "wood"'])
for k, (a0, a1) in enumerate([(DOOR_B + 9, DOOR_B + 189), (DOOR_B + 189, DOOR_B + 351)]):
    annulus_sector(f"Top{k}", "RimBench", DCP, 12.45, PL_IN - 0.02, RING + 0.4, RING + 0.46, a0, a1, "shelfoak")
    annulus_sector(f"Base{k}", "RimBench", DCP, 12.55, PL_IN - 0.06, RING, RING + 0.4, a0 + 0.3, a1 - 0.3, "steel")
box("MezzCut", "RimBench", ((TXW + TX1) / 2, RING + 0.3, (TZ0 + TZ1) / 2), (TX1 - TXW, 1.0, TZ1 - TZ0), "steel", op=SUB)

# ---------------------------------------------------------------- pendants: green enamel shades on long cords from the dome; their light falls through the glass onto the snow
def glass_y(r): return DC[1] + math.sqrt(max(0.0, RG * RG - r * r))
PEND = [((RX - 1.0, RZ), False), ((RX + 1.0, RZ), False), (MZ(3, 0), False), (MZ(1.5, 2), False), (MZ(3, -1), False), ((SX, SZ), False)]
# Pendants 0 and 1 hang 2 m apart over the reading table: one light at their midpoint (energy 3.1, about the
# pair's 3.2) lights the table within a few per cent of the two (inverse-distance falloff), at the per-pixel cost
# of one. Their own Fixture lights shrink to 0.35 m, enough to light the inside of each shade.
MERGED = () if "nomerge" in __import__("os").environ.get("OBS_VAR", "") else (0, 1)
for k, ((px_, pz_), sh) in enumerate(PEND):
    py_ = RING + 2.65
    cord_ = glass_y(rdc(px_, pz_)) - 0.25 - py_
    node(f"Pendant{k}", ".", "Node3D", props=[f"position = {v(px_, py_, pz_)}", 'script = ExtResource("fixture")', 'kind = "bulb"',
         "color = Color(1, 0.8, 0.58, 1)", "energy = 1.6", f"light_range = {0.35 if k in MERGED else 6.5}", f"shadows = {'true' if sh else 'false'}", f"cord = {cord_:.2f}", "source_glow = 0.6"])
    node(f"PendantShade{k}", ".", "CSGCylinder3D", props=[f"position = {v(px_, py_ + 0.1, pz_)}", "radius = 0.26", "height = 0.17", "cone = true", "sides = 24",
         'material = ExtResource("green")', "cast_shadow = 0"])
if MERGED:
    (mx_, mz_), my_ = [sum(PEND[k][0][j] for k in MERGED) / len(MERGED) for j in (0, 1)], RING + 2.65 - 0.06
    node("PendantPool01", ".", "OmniLight3D", props=[f"position = {v(mx_, my_, mz_)}", "light_color = Color(1, 0.8, 0.58, 1)", "light_energy = 3.1",
         "light_size = 0.04", "omni_range = 6.5"])
