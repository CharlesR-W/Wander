"""Works out, in each drum's own frame, where the gondola landings fall and the rooms and stair shafts that join them to
the drum's doorways. Used by from_design.py. Plan points are [across, run]. Numbers from brief.md's Form table and
parts/gondola/README.md: change them here if the loops move."""
import math, re
def unit(v): l = math.sqrt(sum(c * c for c in v)); return tuple(c / l for c in v)
dot = lambda a, b: sum(x * y for x, y in zip(a, b))
mul = lambda a, k: tuple(x * k for x in a)
add = lambda *v: tuple(map(sum, zip(*v)))
N1, N2, N3 = unit((.351, .902, .251)), unit((.906, -.395, .155)), unit((.239, .173, -.956))
neg = lambda v: mul(v, -1)
RING = {"inner": (N2, 77.4, 4.5), "middle": (N3, 115.4, 5.0)}      # axis, radius, ribbon width
SIDE = -1                                                          # gondola_ring door_side, both rings
START = {"stores": (N3, 41), "long": (neg(N3), 41), "chart": (N1, 79), "lens": (neg(N1), -109), "helm": (N2, 117), "listen": (neg(N2), 117)}
OUT = {"stores": N3, "long": neg(N3), "chart": N1, "lens": neg(N1), "helm": N2, "listen": neg(N2)}   # Sun to drum
def origin(d): v, r = START[d]; return mul(v, r) if r > 0 else mul(v, -r)      # the start end disc's centre
def frame(d):
    a = OUT[d] if d != "lens" else N1                              # start to end
    h = math.hypot(a[0], a[2]); fx, fz = a[0] / h, a[2] / h
    return (fx, 0, fz), (-fz, 0, fx)
def ribbon(d, ring, u):
    """Stand-in slab for a bench: centre [across, level, run] and the ribbon's three directions in the drum's frame."""
    ax, R, w = RING[ring]; f, rt = frame(d); L = lambda v: [round(dot(v, rt), 4), round(v[1], 4), round(dot(v, f), 4)]
    t = (u[1] * ax[2] - u[2] * ax[1], u[2] * ax[0] - u[0] * ax[2], u[0] * ax[1] - u[1] * ax[0])
    return {"c": L(add(mul(u, R), neg(origin(d)))), "across": L(ax), "out": L(u), "along": L(unit(t)), "width": w}
def pt(L, x, z): return [round(L["o"][0] + L["x"][0] * x + L["z"][0] * z, 3), round(L["o"][2] + L["x"][1] * x + L["z"][1] * z, 3)]
BACK = 1.95                                                        # landing's back wall, outside face
def op(a, b, y, **k):
    if k.get("h"): l = math.dist(a, b); d = [(b[i] - a[i]) / l * .03 for i in (0, 1)]; a, b = [round(a[i] + d[i], 3) for i in (0, 1)], [round(b[i] - d[i], 3) for i in (0, 1)]      # keeps the dado whole beside it
    return {"a": a, "b": b, "level": round(y, 3), **k}
def from_design(T, d, ring):
    """Everything design.toml says about one drum's way to one loop's car, turned into the drum's frame."""
    sp = {x["id"]: x for x in T["space"]}; sh = next(x for x in T["shell"] if x["id"] == d); o = sh["from"]; f, rt = frame(d)
    here = [(l["between"], x) for l in T["link"] for x in l.get("between", []) if x.endswith("_pass") and any(re.fullmatch(d + r"\d", y) for y in l["between"])]
    st, fl = next((x[:-5], next(y for y in b if y != x)) for b, x in here if x.startswith("in" if ring == "inner" else "mid"))
    P = lambda p: (dot((p[0] - o[0], p[1] - o[2]), (rt[0], rt[2])), dot((p[0] - o[0], p[1] - o[2]), (f[0], f[2])))
    def way(k):                                                    # the two ends of a passage, in its heading's order
        x = sp.get(st + k)
        if not x: return None
        h = math.radians(x["heading"]); v = (math.sin(h), -math.cos(h)); c, n = x["centre"], x["size"][1] / 2
        return [P((c[0] - v[0] * n, c[1] - v[1] * n)), P((c[0] + v[0] * n, c[1] + v[1] * n))]
    e = way("_land"); z = unit((e[1][0] - e[0][0], e[1][1] - e[0][1])); car = sp[st + "_car"]
    land = {"o": (e[0][0], sp[st + "_land"]["level"] - o[1], e[0][1]), "z": z, "x": (-z[1], z[0]), "dir": unit((car["centre"][0], car["level"] + 1.25, car["centre"][1])), "ring": ring}
    floor = int(fl[len(d):]) - 1; y = sp[fl]["level"] - o[1]; p = way("_pass")
    if way("_stair"): q = p[1]                                     # a tower's lobby ends at the door
    else: q = max(p, key=lambda c: math.dist(c, e[1])); r = min(p, key=lambda c: math.dist(c, e[1])); v = unit((q[0] - r[0], q[1] - r[1])); q = (q[0] - v[0] * .75, q[1] - v[1] * .75)
    side = ("E" if q[0] > 0 else "W") if abs(q[0]) > 3.4 else "S"
    return {"land": land, "floor": floor, "level": y, "side": side, "at": round(q[1] if side != "S" else q[0], 2), "stair": way("_stair"), "pass": p}
def glaze(rooms, flights, openings, d, lean):
    """Window bands in every outer wall that does not just look at the drum's own plating."""
    c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean))
    def sees(m, o, y):
        for k in (.5, 1.2, 2.0):
            a, u = m[0] + o[0] * k, m[1] + o[1] * k
            if math.hypot(a, (y + 1.5) * c - u * s) < 4.1 and -.3 < u * c + (y + 1.5) * s < 30.3: return False
        return True
    for r in rooms:
        p = r["p"]; mid = [sum(q[j] for q in p) / len(p) for j in (0, 1)]; r["glass"] = []
        for i in range(len(p)):
            a, b = p[i], p[(i + 1) % len(p)]; l = math.dist(a, b)
            if l < .8: continue
            o = ((b[1] - a[1]) / l, -(b[0] - a[0]) / l); m = [(a[j] + b[j]) / 2 for j in (0, 1)]
            if dot(o, (m[0] - mid[0], m[1] - mid[1])) < 0: o = (-o[0], -o[1])
            used = any(abs(dot(o, (g[0] - a[0], g[1] - a[1]))) < .1 and min(math.dist(g, a), math.dist(g, b)) < l and abs(math.dist(g, a) + math.dist(g, b) - l) < .1
                       for q in openings if abs(q["level"] - r["level"]) < .1 for g in [[(q["a"][j] + q["b"][j]) / 2 for j in (0, 1)]])
            if not used and sees(m, o, r["level"]): r["glass"].append(i)
def gallery(d, ring, door, D):
    """Level way along the drum's flank; the stop is where the landing meets the floor's height."""
    a0, y, u0 = door; L = D["land"]; s = 1 if a0 > 0 else -1
    A, B = pt(L, -.66, BACK), pt(L, .66, BACK); far, near = sorted((A, B), key=lambda p: -abs(p[1] - u0))
    t = 1 if u0 > near[1] else -1                                  # way along `run` from landing to door
    m = max(4.62, abs(near[0]), abs(far[0]) - 0.05); ai, ao = round(s * m, 3), round(s * (m + 1.28), 3); ad = a0 + s * .03; e = round(u0 - t * .7, 3); g = round(u0 + t * .7, 3); un = near[1]
    first = [far, near] + ([[ai, un]] if abs(ai - near[0]) > .02 else []) + [[ao, un], [ao, far[1]]]
    rooms = [{"p": first}, {"p": [[ai, un], [ao, un], [ao, e], [ai, e]]}, {"p": [[ad, e], [ao, e], [ao, g], [ad, g]], "finish": "lino"}]
    for r in rooms: r["level"] = round(y, 3)
    return {"rooms": rooms, "openings": [op(pt(L, -.5, BACK), pt(L, .5, BACK), y, trim=True), op([ai, un], [ao, un], y, h=2.35), op([ai, e], [ao, e], y, h=2.35), op([ad, u0 - .5], [ad, u0 + .5], y)]}
W = 1.3
def tower(d, ring, door, D):
    """Straight covered stair: a small lobby behind the landing, one flight along the loop, and a lobby at the drum's door."""
    a0, y, u0 = door; L = D["land"]; yl = L["o"][1]; side = D["side"]
    loc = lambda p: (dot((p[0] - L["o"][0], p[1] - L["o"][2]), L["x"]), dot((p[0] - L["o"][0], p[1] - L["o"][2]), L["z"]))
    near, far = sorted((loc(p) for p in D["stair"]), key=lambda p: abs(p[0])); s = 1 if far[0] > 0 else -1; zs = near[1]; xf = s * .8; H = W / 2
    R = lambda *c: [pt(L, x, z) for x, z in c]
    foot = R((-s * .7, BACK), (xf, BACK), (xf, zs + H), (-s * .7, zs + H)); E = R((far[0], zs - H), (far[0], zs + H)); e0 = R((xf, zs - H), (xf, zs + H))
    o = max(D["pass"], key=lambda p: math.dist(p, (a0, u0)))       # the lobby's outer end
    if side == "S": rect = [[a0 - H, u0 - .03], [a0 + H, u0 - .03], [a0 + H, o[1]], [a0 - H, o[1]]]; dw = op([a0 - .5, u0 - .03], [a0 + .5, u0 - .03], y)
    else: k = 1 if side == "E" else -1; ad = a0 + k * .03; rect = [[ad, u0 - H], [ad, u0 + H], [o[0], u0 + H], [o[0], u0 - H]]; dw = op([ad, u0 - .5], [ad, u0 + .5], y)
    t = (L["x"][0] * s, L["x"][1] * s); best = None                # the stair's direction; where its walls run into the lobby
    cen = [sum(p[j] for p in E) / 2 for j in (0, 1)]
    for i in range(1, 4):
        a, b = rect[i], rect[(i + 1) % 4]; l = math.dist(a, b); q = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); n = (q[1], -q[0]); tn = dot(t, n)
        if abs(tn) < .2: continue
        hit = lambda p: dot((a[0] - p[0], a[1] - p[1]), n) / tn
        if hit(cen) < -.3: continue
        at = lambda p: min(l, max(0, dot((p[0] + t[0] * hit(p) - a[0], p[1] + t[1] * hit(p) - a[1]), q)))
        g0, g1 = at(E[0]), at(E[1]); gap = abs(g0 - g1)
        if gap > .8 and (best is None or hit(cen) < best[0]): best = (hit(cen), [[round(a[j] + q[j] * g, 3) for j in (0, 1)] for g in (g0, g1)], gap)
    assert best, (d, ring, rect, E)
    G = best[1]; wedge = [E[0], E[1]] + [g for g, e in ((G[1], E[1]), (G[0], E[0])) if math.dist(g, e) > .03]
    mid = lambda p: [round((p[0][j] + p[1][j]) / 2, 3) for j in (0, 1)]
    fl = {"a": mid(e0), "b": mid(E), "w": W, "level": yl, "top": y}
    if yl > y: fl = {"a": mid(E), "b": mid(e0), "w": W, "level": y, "top": yl}
    rooms = [{"p": foot, "level": yl, "finish": "lino"}, {"p": [[round(c, 3) for c in p] for p in rect], "level": y}]
    if len(wedge) > 2: rooms.append({"p": wedge, "level": y})
    print(f"   {d}/{ring}: stair {abs(y - yl):.2f} m up over {abs(far[0] - xf):.2f} m, mouth {best[2]:.2f} m wide")
    return {"flights": [fl], "rooms": rooms, "openings": [op(pt(L, -.5, BACK), pt(L, .5, BACK), yl, trim=True), op(*e0, yl, h=2.35), op(*E, y, h=2.35), op(*G, y, h=2.35), dw]}
# ---- checks: plans convex, clear of the loop, clear of the drum
def convex(p):
    s = [(p[(i + 1) % len(p)][0] - p[i][0]) * (p[(i + 2) % len(p)][1] - p[(i + 1) % len(p)][1]) - (p[(i + 1) % len(p)][1] - p[i][1]) * (p[(i + 2) % len(p)][0] - p[(i + 1) % len(p)][0]) for i in range(len(p))]
    return all(c > -1e-3 for c in s) or all(c < 1e-3 for c in s)
def check(name, d, link, lean, length=30):
    c, s = math.cos(math.radians(lean)), math.sin(math.radians(lean)); bits = []
    for i, r in enumerate(link.get("rooms", [])): bits.append((f"room{i}", r["p"], r["level"] - .16, r["level"] + 2.47)); assert convex(r["p"]), (name, i, r["p"])
    for F in link.get("flights", []):
        n = 8; v = unit((F["b"][0] - F["a"][0], F["b"][1] - F["a"][1])); q = (-v[1] * F["w"] / 2, v[0] * F["w"] / 2)
        for k in range(n):
            (p0, p1) = ([F["a"][j] + (F["b"][j] - F["a"][j]) * m / n for j in (0, 1)] for m in (k, k + 1)); dy = (F["top"] - F["level"]) / n
            bits.append((f"stair{k}", [[p0[0] + q[0], p0[1] + q[1]], [p0[0] - q[0], p0[1] - q[1]], [p1[0] - q[0], p1[1] - q[1]], [p1[0] + q[0], p1[1] + q[1]]], F["level"] + dy * k - .3, F["level"] + dy * (k + 1) + 2.47))
    worst = {}
    for nm, p, y0, y1 in bits:
        hull, loop = 99, 99
        for i in range(len(p)):
            for k in range(11):
                a, u = (p[i][j] + (p[(i + 1) % len(p)][j] - p[i][j]) * k / 10 for j in (0, 1))
                for m in range(11):
                    y = y0 + (y1 - y0) * m / 10; al = u * c + y * s; h = y * c - u * s
                    out = max(math.hypot(a, h) - 4, -al, al - length); hull = min(hull, out)
                    for ring in ("inner", "middle"):
                        if abs(dot(RING[ring][0], OUT[d])) > .5: continue        # not one of this drum's loops
                        ax, R, wd = RING[ring]; f, rt = frame(d); w = add(mul(rt, a), (0, y, 0), mul(f, u), origin(d)); k = dot(w, ax)
                        loop = min(loop, math.hypot(max(0, abs(k) - wd / 2), max(0, abs(math.sqrt(dot(w, w) - k * k) - R) - .6)))      # to the metal itself
        if nm[:5] == "stair": worst["stair"] = [min(a, b) for a, b in zip(worst.get("stair", (99, 99)), (hull, loop))]; continue
        worst[nm] = (hull, loop)
    for nm, (hull, loop) in worst.items():
        print(f"   {name} {nm}: {hull:.2f} m from the drum, {loop:.2f} m from a loop's metal" + ("   <-- TOO CLOSE" if hull < (-.3 if nm != "stair" else .15) or loop < .75 else ""))
