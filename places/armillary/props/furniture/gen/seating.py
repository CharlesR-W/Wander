from fkit import *

def sweep(m, mat, path, prof, tu=None, flip=False, D=.0):
    """profile (out, y) swept along a flat path [(x, z)]; tu(s, t) adds a displacement along the surface normal"""
    p = np.asarray(path, float); d = np.gradient(p, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.stack([-d[:, 1], d[:, 0]], 1); q = np.asarray(prof, float)
    e = np.gradient(q, axis=0); e /= np.linalg.norm(e, axis=1, keepdims=True); pn = np.stack([-e[:, 1], e[:, 0]], 1)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    S, T = np.meshgrid(s, t); k = tu(S, T) if tu else np.zeros_like(S); o = q[:, 0][:, None] + k * pn[:, 0][:, None]; y = q[:, 1][:, None] + k * pn[:, 1][:, None]
    G = np.stack([p[:, 0][None] + o * n[:, 0][None], y, p[:, 1][None] + o * n[:, 1][None]], 2); m.gridm(mat, G, flip=flip, uv=np.stack([S, T], 2).reshape(-1, 2)); return G
def bun(m, x, z, h=.11, r=.045, mat="mah"): m.turn(mat, [(r * .5, .012), (r * .72, .02), (r, h * .42), (r * .9, h * .68), (r * .55, h * .80), (r * .62, h * .88), (r * .62, h)], (x, 0, z)); m.cyl("brassd", r * .5, 0, .013, (x, 0, z), sides=16)
def throw(m, key, sdfs, w, d, init, mat="c_oat", hem="c_cush_navy", **k):
    c = drape(key, sdfs, w, d, init, **{**dict(sp=.026, steps=300, thick=.010, self_d=1.2), **k}); m.sheet(mat, c, hem, .0035); return c

def sofa():
    p = FP("sofa"); m = p.m; W, D = 2.16, .92; x0, zb, zf, R = W / 2 - .20, -D / 2 + .20, D / 2 - .035, .13
    c = np.array([(x0 - R + R * math.cos(t), zb + R - R * math.sin(t)) for t in np.radians(np.linspace(0, 90, 9))]); nS, nB = 14, 56
    path = np.concatenate([np.stack([np.full(nS, x0), np.linspace(zf, zb + R, nS)], 1)[:-1], c, np.stack([np.linspace(x0 - R, -x0 + R, nB), np.full(nB, zb)], 1)[1:-1], c[::-1] * (-1, 1), np.stack([np.full(nS, -x0), np.linspace(zb + R, zf, nS)], 1)[1:]])
    L = np.linalg.norm(np.diff(path, axis=0), axis=1).sum(); px = L / round(L / .205)
    roll = [(.115 + .078 * math.cos(a), .685 + .078 * math.sin(a)) for a in np.radians(np.linspace(168, -52, 22))]
    inner = spline([(0, .36), (.006, .46), (.022, .56), (.036, .645)], 15); prof = np.concatenate([inner, roll]); T = np.linalg.norm(np.diff(prof, axis=0), axis=1).sum(); t1 = .43
    def tu(S, T):
        f = np.clip((t1 - T) / .05, 0, 1) * np.clip((T - .02) / .05, 0, 1); a = S / px; b = (T - .10) / .30; end = np.clip(np.minimum(S, L - S) / .05, 0, 1); return tuft(a + b, a - b, .034) * f * end - .004
    G = sweep(m, "lox", path, prof, tu, flip=True)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))]; t = np.r_[0, np.cumsum(np.linalg.norm(np.diff(prof, axis=0), axis=1))]
    for r, off in ((.10, 0), (.25, .5), (.40, 0)):
        for k in range(int(L / px) + 1):
            u = (k + off) * px
            if .04 < u < L - .04: i, j = int(np.argmin(abs(t - r))), int(np.argmin(abs(s - u))); m.ell("lox", G[i, j], .0095, n=5)
    out = [(.118 + .028, .625), (.138, .58), (.142, .30), (.142, .125)]; sweep(m, "lox", path, spline(out, 10), flip=True)
    for sx in (-1, 1):                               # scrolled arm fronts
        o = [(.115 + .074 * math.cos(a), .685 + .074 * math.sin(a)) for a in np.radians(np.linspace(-50, 190, 20))] + [(.02, .55), (.0, .45), (.0, .125), (.135, .125), (.135, .30), (.135, .58)]; o = dens([(sx * a, b) for a, b in o], .06)
        if sx < 0: o = o[::-1]
        with m.at((sx * x0, 0, zf)): m.pad("lox", o, .024, .010, pipe=None, back=False); e = np.concatenate([o * 1.0, np.full((len(o), 1), .003)], 1); k = e[(e[:, 1] > .14)]; m.nails(np.concatenate([e[i:i + 1] + (0, 0, .008) for i in range(len(e)) if e[i, 1] > .2]) * (.985, .996, 1), 42, .0045)
        q = np.linspace(0, 1, 40); m.tube("lox", [(sx * (x0 + .115 + (.014 + .050 * u) * math.cos(3.6 - 9.4 * u)), .685 + (.014 + .050 * u) * math.sin(3.6 - 9.4 * u), zf + .0135) for u in q], .0042, 6); m.dome("brass_aged", (sx * (x0 + .115), .685, zf + .012), .011, 2, n=12)
    m.bx("lox", (-x0 - .02, .125, -D / 2 + .08), (x0 + .02, .285, zf - .012), .006); m.soft("lox", (0, .255, zf - .03), (2 * x0 + .0, .10, .06), .03); m.nails([(-x0, .135, zf - .011), (x0, .135, zf - .011)], 78, .0045)
    w = (2 * x0 - .012) / 3
    for k in (-1, 0, 1): m.soft("lox", (k * w, .378, .035), (w - .006, .165, .69), .055, dent=.028 if k else .012, seed=k + 4); [m.tube("lox", np.insert(rrect(w - .035, .655, .05), 1, 0, 1) + (k * w, y, .035), .0045, 6, True) for y in (.452, .304)]
    for sx in (-1, 1): bun(m, sx * (W / 2 - .13), D / 2 - .10); bun(m, sx * (W / 2 - .13), -D / 2 + .13)
    for sx, a in ((1, .95), (-1, .7)): m.wear((sx * (x0 + .09), .755, zf - .08), (.10, .07, .17), a)
    m.wear((-w, .46, .10), (.22, .05, .24), .55); m.wear((w * .95, .46, .12), (.20, .05, .22), .8); m.wear((.62, .70, zb), (.24, .10, .12), .5)
    # the end that is slept on: a cushion, a blanket thrown back, a book left open
    m.pillow("c_kilim", (-.68, .60, -.06), (.46, .17, .44), (62, 28, 0), .25, 3, piping="c_cush_rust")
    S = [sbox((x0 + .11, .445, .06), (.225, .675, .79), .075), sbox((x0 - .30, .36, .035), (.9, .20, .70), .05), sbox((0, .5, -D / 2 + .1), (W, .5, .19), .05)]
    def init(U, Q): return np.stack([x0 + .05 + U * .86, .95 + ruck(U, Q, .03, 4) - .12 * np.abs(U), .06 + Q * .80], 1)
    throw(m, "sofa", S, 1.25, .74, init, "c_plaid", "c_cush_navy", sp=.034); p.book("face_down", (.30, .462, .12), (0, 24, 0), (.125, .022, .19), 11, TX + "pages_novel.jpg", split=.62)
    p.solid((0, .23, .03), (W - .04, .46, D - .08)); p.solid((0, .6, -D / 2 + .11), (W, .36, .22)); [p.solid((sx * (W / 2 - .1), .6, .02), (.2, .36, D - .06)) for sx in (-1, 1)]; p.save("Buttoned oxblood leather sofa, worn to tan where the arms are leaned on; one end is slept at")

def armchair_wing():
    p = FP("armchair_wing"); m = p.m; L = "lgreen"; sw, zf, zb = .56, .34, -.30; lean = 13
    for sx in (-1, 1):
        m.turn("mah", [(.011, .035), (.014, .05), (.019, .17), (.024, .185), (.019, .195), (.027, .21), (.027, .25)], (sx * .30, 0, .30)); castor(m, (sx * .30, 0, .30), .016, 20 * sx)
        m.tube("mah", spline([(sx * .285, 0, -.43), (sx * .28, .12, -.37), (sx * .27, .26, -.33)], 8), [.014] * 4 + [.019] * 4, 8)
    m.soft(L, (0, .275, .02), (.68, .15, .68), .035, seed=2); m.nails([(-.325, .212, .352), (.325, .212, .352)], 30, .0045); [m.nails([(sx * .341, .212, .34), (sx * .341, .212, -.30)], 26, .0045, nrm=(1, 0, 0)) for sx in (-1, 1)]
    m.soft(L, (0, .400, .045), (sw, .155, .60), .055, dent=.035, seed=5); [m.tube("lgreen", np.insert(rrect(sw - .03, .565, .06), 1, 0, 1) + (0, y, .045), .0042, 6, True) for y in (.468, .333)]
    # back: a crowned panel, leaned and hollowed for the spine
    hb = .78; o = dens([(-.27, 0), (.27, 0), (.285, .30), (.292, .62)] + [(.292 * math.cos(t) ** .6 if t < 1.55 else 0, .62 + .16 * math.sin(t)) for t in np.linspace(.12, 1.57, 9)] + [(-.292 * math.cos(t) ** .6 if t < 1.55 else 0, .62 + .16 * math.sin(t)) for t in np.linspace(1.57, .12, 9)[1:]] + [(-.292, .62), (-.285, .30)], .05); R = rotm((-lean, 0, 0))
    def warp(P):
        q = P.copy(); q[:, 2] += -.03 * np.sin(np.clip(P[:, 1] / hb, 0, 1) * np.pi * 1.25 + .1) * (P[:, 2] > 0) + .05 * (P[:, 0] / .29) ** 2 * (P[:, 2] > 0) * np.clip(P[:, 1] / .3, 0, 1); return q @ R.T + (0, .36, zb + .035)
    m.pad(L, o, .13, .045, .022, warp, rings=(.88, .74, .58, .42, .25, .1, 0), pipe="lgreen", pr=.004)
    bt = lambda x, y: warp(np.array([[x, y, .065 + .022 * (1 - max(abs(x) / .245, abs(y - .40) / .36) ** 2) if max(abs(x) / .245, abs(y - .40) / .36) < 1 else .065]]))[0]
    for x, y in ((-.12, .52), (.12, .52), (0, .40), (-.12, .28), (.12, .28)): m.ell(L, bt(x, y) + (0, 0, .002), (.013, .013, .008), n=7)
    for sx in (-1, 1):
        # rolled arm
        ax = sx * .335; ring_ = [(ax + sx * .012 + .068 * math.cos(a) * (1), .615 + .052 * math.sin(a)) for a in np.radians(np.linspace(0, 360, 25))]; zz = np.r_[np.linspace(-.33, .30, 12), .318, .328]; G = []
        for i, z in enumerate(zz): k = (1, 1, .97, .90)[max(0, i - len(zz) + 3)] if i > len(zz) - 4 else 1; G.append([(ax + sx * .012 + (x - ax - sx * .012) * k, .615 + (y - .615) * k - .018 * ((z + .33) / .66) ** 2 * 0, z) for x, y in ring_])
        m.gridm(L, G, True, flip=False); o2 = [(x, y) for x, y in ring_[:-1]]
        with m.at((0, 0, .322)): m.pad(L, [(ax + sx * .012 + (x - ax - sx * .012) * .93, .615 + (y - .615) * .93) for x, y in o2], .016, .007, .004, back=False, pipe="lgreen", pr=.0038)
        m.soft(L, (sx * .322, .42, -.005), (.085, .36, .655), .03, seed=7 + sx)
        # wing: sweeps from the crown down into the arm
        w = spline([(-.16, .56), (.17, .585), (.155, .66), (.085, .77), (.075, .90), (.085, 1.02), (.02, 1.095), (-.10, 1.10), (-.20, 1.06), (-.20, .80)], 34, True)[:-1]
        def ww(P, sx=sx): zz = P[:, 0]; y = P[:, 1]; s_ = np.tan(np.radians(lean)) * (y - .6); return np.stack([sx * (.288 + .042 * np.clip((zz + .1) / .25, 0, 1) + .03 * np.clip((y - .58) / .5, 0, 1)) + P[:, 2] * sx, y, zz - s_ * .95 - .065], 1)
        o3 = w if sx < 0 else w; n0 = len(m.p[L]); m.pad(L, o3, .068, .030, .006, ww, pipe="lgreen", pr=.004)
        if sx > 0 or sx < 0:
            pass
        m.wear((sx * .345, .665, .22), (.07, .05, .14), .95)
    m.wear((0, .47, .12), (.20, .05, .20), .75); m.wear((0, .98, -.40), (.15, .12, .14), .25)
    # antimacassar, squared up
    u, v = np.meshgrid(np.linspace(-.15, .15, 12), np.linspace(.50, .80, 14)); P = []
    for a, b in zip(u.ravel(), v.ravel()):
        y = min(b, .735); q = bt(a, y) + R @ V(0, 0, .0045); over = max(b - .735, 0); P.append(q + R @ V(0, .043 * math.sin(min(over / .04, 1.57)), -over * 1.0 if over else 0))
    m.sheet("w_linen", (np.array(P), np.stack([u, v], 2).reshape(-1, 2), grid(14, 12), 14, 12), "w_linen", .002)
    p.solid((0, .24, 0), (.72, .48, .72)); p.solid((0, .75, -.38), (.66, .75, .2), (-lean, 0, 0)); [p.solid((sx * .345, .42, .0), (.13, .5, .66)) for sx in (-1, 1)]; p.save("Green leather wing chair for reading, worn arms, a pressed linen antimacassar")

def strap(m, mat, pts, w, t=.004, n=18, axis=(0, 0, 1)):
    """flat strap through pts, width along axis"""
    q = spline(pts, n); a = V(*axis); d = np.gradient(q, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); nn = np.cross(d, a); nn /= np.linalg.norm(nn, axis=1, keepdims=True)
    G = [[q[i] + nn[i] * t / 2 * y + a * w / 2 * x for x, y in ((-1, 1), (1, 1), (1, -1), (-1, -1), (-1, 1))] for i in range(n)]; G = np.array(G)
    for k in range(4): m.gridm(mat, G[:, k:k + 2], flip=True)
    return q
def buckle(m, c, w=.045, h=.034, rot=(0, 0, 0)):
    with m.at(c, rot): m.tube("brassd", np.insert(rrect(w, h, .006, 4), 2, 0, 1), .0024, 6, True); m.tube("brassd", [(-w / 2, 0, .002), (w / 2 - .004, 0, .003)], .0018, 5)

def armchair_campaign():
    p = FP("armchair_campaign"); m = p.m; X, Zf, Zb = .29, .27, -.25; H = .585
    leg = [(.012, 0), (.014, .004), (.0165, .06), (.019, .14), (.0165, .15), (.022, .165), (.0225, .33), (.0225, .41), (.017, .425), (.020, .44), (.0175, .50), (.0205, .555), (.021, .575), (.015, H), (0, H)]
    for x in (-X, X):
        for z in (Zf, Zb): m.turn("oak", leg, (x, 0, z), sides=16); m.lathe("brassd", [(.0168, .0), (.0168, .035), (.0150, .037)], (x, 0, z), sides=16)
        for y, r in ((.345, .0125),): m.tube("oak", [(x, y, Zb), (x, y, Zf)], r, 10)
    for z in (Zf, Zb): m.tube("oak", [(-X, .395, z), (X, .395, z)], .0135, 10)
    # seat sling, hung between front and back rails and laced below
    u, v = np.meshgrid(np.linspace(-1, 1, 20), np.linspace(0, 1, 26)); z = Zf + .016 + (Zb - Zf - .03) * v; y = .411 - .052 * np.sin(np.pi * np.clip(v, 0, 1)) ** .8 * (1 - .25 * u * u) + .004 * np.sin(u * 9) * np.sin(np.pi * v); x = u * (X - .03 - .02 * np.sin(np.pi * v))
    G = np.stack([x, y, z], 2); m.gridm("ltan", G, flip=False, uv=np.stack([u * .26, v * .52], 2).reshape(-1, 2)); [m.tube("ltan", G[:, k] - (0, .001, 0), .0032, 6) for k in (0, -1)]
    for zz, s in ((Zf, 1), (Zb, -1)): m.soft("ltan", (0, .392, zz + s * .008), (2 * X - .065, .045, .030), .0145)
    for x in (-.15, .15): strap(m, "ltan", [(x, .385, Zf + .02), (x, .345, .12), (x, .33, 0), (x, .345, -.12), (x, .385, Zb - .02)], .032, axis=(1, 0, 0)); buckle(m, (x, .329, .02), rot=(90, 90, 0))
    # back: two turned posts pivoting on the rear legs, sling between, leather arm straps
    a = math.radians(17); P0 = V(0, .36, Zb + .0); dr = V(0, math.cos(a), -math.sin(a)); xp = X - .038
    for s in (-1, 1): m.turn("oak", [(.014, -.06), (.0165, -.055), (.0165, .03), (.013, .04), (.017, .055), (.0165, .48), (.013, .49), (.017, .505), (.014, .54), (0, .545)], (0, 0, 0), sides=14) if 0 else None
    for s in (-1, 1):
        with m.at(P0 + V(s * xp, .05, .02), (-17, 0, 0)): m.turn("oak", [(.0, -.07), (.014, -.066), (.0165, -.055), (.0165, .03), (.013, .04), (.017, .055), (.0165, .48), (.013, .49), (.0175, .505), (.014, .54), (0, .545)], sides=14)
        m.cyl("brassd", .008, s * (xp - .005), s * (X + .028), (0, .40, Zb), "x", 12) if s > 0 else m.cyl("brassd", .008, s * (X + .028), s * (xp - .005), (0, .40, Zb), "x", 12)
    b0 = P0 + V(0, .05, .02); v2, u2 = np.meshgrid(np.linspace(0, 1, 18), np.linspace(-1, 1, 18), indexing="ij"); d_ = .13 + .36 * v2; G = b0[None, None] + d_[..., None] * dr + np.stack([u2 * (xp - .0), 0 * u2, -.045 * (1 - u2 ** 2) * (1 - .35 * (2 * v2 - 1) ** 2) + .017], 2); m.gridm("ltan", G, flip=False, uv=np.stack([u2 * .26, d_], 2).reshape(-1, 2)); [m.tube("ltan", G[k], .003, 6) for k in (0, -1)]
    for s in (-1, 1): m.tube("ltan", [b0 + dr * k + V(s * xp, 0, 0) for k in (.13, .3, .49)], .0195, 12); q = strap(m, "ltan", [(s * X, H + .002, Zf + .03), (s * X, H + .004, Zf - .02), (s * (X + .004), H - .028, .02), (s * (X - .01), H - .005, -.24), (s * (xp + .01), H + .07, Zb - .09)], .062, .0055, 22, (1, 0, 0)); m.cyl("brassd", .009, H + .003, H + .010, (s * X, 0, Zf), sides=12)
    for s in (-1, 1): m.wear((s * X, H, .12), (.06, .05, .16), .9)
    m.wear((0, .37, .04), (.18, .06, .17), .7); m.wear((0, .74, Zb - .1), (.15, .1, .1), .5)
    m.pillow("w_moss", (.02, .545, -.165), (.44, .15, .34), (70, 3, 4), .3, 6, piping="w_moss"); p.solid((0, .22, .01), (.64, .44, .60)); p.solid((0, .68, -.37), (.6, .52, .10), (-17, 0, 0)); p.save("Campaign chair: turned oak, saddle leather slings and arm straps, brass pins; takes apart")

def settle():
    p = FP("settle"); m = p.m; W, D, H = 1.56, .54, 1.42; zb = -D / 2
    for x in (-1, 1):                                # shaped ends, a worn hollow in each arm
        o = [(zb, .0), (zb + .075, .0), (zb + .13, .05), (D / 2 - .12, .05), (D / 2 - .065, .0), (D / 2, .0), (D / 2, .60), (D / 2 - .012, .645), (D / 2 - .05, .665), (D / 2 - .13, .662), (.02, .668), (-.03, .70), (-.055, .78), (-.06, 1.0), (-.045, 1.16), (-.06, 1.27), (-.12, 1.35), (-.2, H - .03), (zb, H - .03)]
        q = [(-a, b) for a, b in o]
        with m.at((x * (W / 2 - .017), 0, 0), (0, 90, 0)): m.pad("oak", dens(q, .05)[::-1] if 0 else dens(q, .05), .034, .006, 0, rings=(.97, .5, 0), nr=3)
        m.wear((x * (W / 2 - .017), .665, .17), (.05, .04, .13), .95)
    for z, y in ((D / 2 - .13, .23),): [m.box("oakend", (x * (W / 2 + .0015), y, z), (.006, .07, .028), .001) for x in (-1, 1)]
    with m.at((0, .44, zb + .045), (-3, 0, 0)): framed(m, "oak", W - .066, .90, 4, 1, .075, .026)
    for k in range(5):
        x = -(W - .066) / 2 + .0375 + k * (W - .066 - .075) / 4
        for y in (.475, 1.30): peg(m, (x - .015, y, zb + .045 + (y - .44) * -.052)); peg(m, (x + .015, y + .02, zb + .045 + (y - .42) * -.052))
    m.bx("oak", (-W / 2 - .012, H - .035, zb - .01), (W / 2 + .012, H, zb + .085), .009); m.bx("oak", (-W / 2 + .03, H - .06, zb + .03), (W / 2 - .03, H - .035, zb + .068), .006)
    g = np.random.default_rng(5); n = 44; xs = np.linspace(-.66, .66, n); yy = 1.279 + .017 * np.abs(np.sin(xs * 7) * np.sin(xs * 17 + 1)) ** .7 + g.uniform(-.0035, .0035, n); m.tube("oakend", [(a, b, zb + .045 + (b - .44) * -.052 + .0005) for a, b in zip(xs, yy)], .0017, 4)
    m.bx("oak", (-W / 2 + .034, .405, zb + .04), (W / 2 - .034, .43, D / 2 - .02), .004); nosing(m, "oak", (-W / 2 + .034, D / 2 - .02), (W / 2 - .034, D / 2 - .02), .405, .43, .010, out=-1); m.wear((.30, .43, D / 2 - .01), (.18, .03, .03), .9); m.wear((-.35, .43, D / 2 - .01), (.18, .03, .03), .7)
    with m.at((0, .055, D / 2 - .05)): framed(m, "oak", W - .066, .35, 3, 1, .07, .024)
    [m.bx("iron", (x - .035, .4305, zb + .06), (x + .035, .4325, zb + .15), .001) for x in (-.5, .5)]
    m.soft("w_moss", (0, .458, .035), (W - .10, .062, D - .13), .028, dent=.012, seed=3); [m.ell("w_moss", (x, .487, .03), (.010, .004, .010), n=6) for x in (-.5, -.17, .17, .5)]
    m.pillow("c_cush_ochre", (-.52, .645, -.10), (.40, .14, .36), (68, 14, 0), .25, 8, piping="c_cush_ochre")
    S = [sbox((.66, .5, .0), (.25, .34, .52), .01), sbox((0, .24, 0), (W, .50, D), .01)]; m.soft("c_navy", (.42, .518, .02), (.38, .05, .30), .024, seed=9); m.soft("c_navy", (.425, .560, .015), (.36, .04, .29), .019, seed=10); p.book("closed", (.43, .580, .03), (0, 12, 0), (.155, .03, .22), 21)
    p.solid((0, .245, 0), (W, .49, D)); p.solid((0, .9, zb + .05), (W, 1.0, .10)); p.save("High-backed oak settle, box seat; a horizon is cut along its top rail")

def bench_plain():
    p = FP("bench_plain"); m = p.m; W, D, H = 1.62, .32, .45
    m.bx("oak", (-W / 2, H - .038, -D / 2 + .012), (W / 2, H, D / 2 - .012), .003); [nosing(m, "oak", (-W / 2, s * (D / 2 - .012)), (W / 2, s * (D / 2 - .012)), H - .038, H, .012, out=-s) for s in (-1, 1)]
    for x in (-1, 1):
        o = dens([(-.135, 0), (-.06, 0), (-.045, .045), (0, .06), (.045, .045), (.06, 0), (.135, 0), (.125, H - .038), (-.125, H - .038)], .06)
        with m.at((x * .60, 0, 0), (0, 90, 0)): m.pad("oak", o, .036, .004, 0, rings=(.9, .5, 0), nr=3)
        for z in (-.07, .07): m.bx("oakend", (x * .60 - .018, H - .001, z - .03), (x * .60 + .018, H + .0012, z + .03), .0008); m.bx("oak", (x * .60 - .003, H - .001, z - .03), (x * .60 + .003, H + .0018, z + .03), .0005)
        m.bx("oak", (x * .60 + x * .018, .175, -.018), (x * .60 + x * .075, .235, .018), .003); m.bx("oakend", (x * .60 + x * .032, .155, -.009), (x * .60 + x * .050, .262, .009), .002)
    m.bx("oak", (-.58, .17, -.016), (.58, .24, .016), .004)
    for x, a in ((-.2, .8), (.34, .7), (.0, .4)): m.wear((x, H, D / 2), (.16, .04, .03), a); m.wear((x, H, -D / 2), (.16, .04, .03), a * .8)
    for s, r in ((-1, 14), (1, -6)):                 # gloves, palms together
        with m.at((-.45 + s * .035, H + .012, .01 + .02 * s), (0, 70 + r, 0)): m.soft("ltan", (0, 0, 0), (.10, .022, .105), .0108, seed=s + 4); [m.tube("ltan", spline([(-.036 + k * .024, 0, .045), (-.038 + k * .0255, .004, .085 + (.012 if k in (1, 2) else 0)), (-.039 + k * .026, .0, .118 + (.014 if k in (1, 2) else 0))], 7), [.0105] * 5 + [.0095, .006], 8) for k in range(4)]; m.tube("ltan", spline([(.045, 0, -.01), (.066, .004, .025), (.070, 0, .055)], 7), [.012] * 5 + [.0095, .006], 8); m.soft("c_flannel", (0, .0, -.066), (.104, .026, .045), .012, seed=3)
    p.solid((0, H / 2, 0), (W, H, D)); p.save("Plain plank bench, through-wedged tenons, a tusked stretcher; gloves left on it")

def window_seat():
    p = FP("window_seat"); m = p.m; Wb, D, H = 3.20, .54, .385; k = math.tan(math.radians(2.5)); Wf = Wb - 2 * D * k; zb, zf = -D / 2, D / 2
    ot = lambda g, zz=0: [(-Wb / 2 - g, zb), (Wb / 2 + g, zb), (Wf / 2 + g, zf + zz), (-Wf / 2 - g, zf + zz)]
    m.slab("oak", ot(0, -.012), H - .03, H, .003); nosing(m, "oak", (-Wf / 2, zf - .012), (Wf / 2, zf - .012), H - .03, H, .014, out=-1)
    with m.at((0, .07, zf - .035)): framed(m, "ogreen", Wf - .02, H - .10, 3, 1, .07, .024, "ogreen")
    for x in (-1, 1): m.box("ogreen", (x * (Wb / 2 - .012 - D * k / 2), .07 + (H - .10) / 2, -.018), (.022, H - .10, D - .04), .002, (0, x * 2.5, 0))
    m.bx("rubber", (-Wf / 2 + .04, 0, zf - .09), (Wf / 2 - .04, .07, zf - .08), 0); pw = (Wf - .02 - .07) / 3
    for i in (-1, 0, 1):
        x = i * pw; ring_pull(m, (x, .30, zf - .035), .019)
        label(p, (x, .225, zf - .048), ("ROPE, LAMPS", "BLANKETS", "PRESSURES 1 - 90")[i + 1], .13, .026)
        m.soft(("w_moss", "w_moss", "w_moss")[i + 1], (i * (Wf / 3), H + .037, .0), (Wf / 3 - .008, .078, D - .05), .034, dent=.016, seed=i + 5)
        for dx in (-.28, 0, .28): m.ell("w_moss", (x + dx, H + .0735, .0), (.011, .005, .011), n=6)
        e = np.insert(rrect(Wf / 3 - .03, D - .075, .05), 1, 0, 1) + (i * Wf / 3, H + .066, 0); m.tube("c_cush_ochre", e, .0038, 6, True)
    m.wear((.5, H, zf), (.28, .04, .03), .9); m.wear((-.7, H, zf), (.2, .04, .03), .7)
    L = .50                                           # bolster at one end, cushion at the other
    with m.at((-1.38, H + .155, .0), (0, 2, 0)): m.lathe("c_tick", [(0, -L / 2 + .012), (.055, -L / 2), (.078, -L / 2 + .02), (.084, 0), (.078, L / 2 - .02), (.055, L / 2), (0, L / 2 - .012)], ax="z", sides=26)
    m.pillow("c_cush_rust", (1.27, H + .125, -.03), (.42, .15, .42), (4, -16, 3), .25, 4, piping="c_cush_rust")
    S = [sbox((0, H / 2 + .035, 0), (Wb, H + .075, D), .03), sbox((-1.38, H + .155, 0), (.17, .17, L), .08)]
    def init(U, Q): a, b, h = folded(U, Q, (1, .25), -.30, .04); return np.stack([-.72 + a * .9, H + .16 + h + .10 * np.clip(-a - .3, 0, 1) + ruck(a, b, .035, 3), .10 + b * .88], 1)
    throw(m, "winseat", S, 1.15, .86, init, "c_oat", "c_cush_navy", sp=.036); p.book("open", (.48, H + .077, .06), (0, -28, 0), (.13, .024, .20), 14, TX + "pages_whistler.jpg", split=.4)
    p.inst("Binoculars", HB + "vintage_binocular/vintage_binocular.gltf", (.92, H + .105, -.10), (0, 30, 0))
    p.solid((0, .23, 0), (Wb - .03, .46, D)); p.save("Window seat for under the outer glass, three lockers, mitred ends so a run follows the ring")

def stool_drafting():
    p = FP("stool_drafting"); m = p.m; H = .66
    for k in range(4):
        a = math.radians(45 + 90 * k); f = lambda r, y: V(r * math.cos(a), y, r * math.sin(a)); b, t = f(.215, 0), f(.095, .50); d = t - b; L = np.linalg.norm(d); M = rotm((math.degrees(math.asin(0)), 0, 0)); ry = -math.degrees(a)
        with m.at(b, (0, ry, math.degrees(math.atan2(.12, .5)))): m.turn("oak", [(0, 0), (.013, 0), (.015, .01), (.018, .10), (.0155, .112), (.021, .125), (.0215, .19), (.0155, .205), (.019, .22), (.021, .36), (.0165, .375), (.02, .39), (.0185, L)], sides=14); m.lathe("brassd", [(.0158, -.001), (.0162, .03), (.0150, .032)], sides=14)
    m.tube("brassd", arc((0, .205, 0), .172, 0, 360, 49, "xz")[:-1], .0085, 10, True); m.cyl("oak", .125, .485, .525, ch=.006, sides=32); m.cyl("steel_bright", .016, .30, .625, sides=16); [m.lathe("steel_bright", [(.0165, y), (.019, y + .0035), (.0165, y + .007)], sides=16) for y in np.arange(.535, .605, .0085)]; m.turn("oak", [(0, .29), (.03, .29), (.042, .31), (.042, .34), (.03, .36), (0, .36)], sides=20)
    for k in range(4): a = math.radians(45 + 90 * k); m.tube("oak", [(0, .325, 0), (.128 * math.cos(a), .325, .128 * math.sin(a))], .0095, 8)
    m.cyl("oak", .165, .612, .635, ch=.006, sides=40); r = .172; m.lathe("lgreen", [(r * .97, .632), (r, .642), (r * .985, .655), (r * .90, .672), (r * .6, .679), (r * .25, .675), (0, .673)], sides=40, crease=180); m.nails(arc((0, .640, 0), r + .0005, 0, 360, 60, "xz"), 38, .0042, nrm=(0, 0, 1))
    m.wear((.0, .675, .02), (.12, .03, .12), .6); m.wear((0, .67, .165), (.08, .03, .03), .9); p.solid((0, .33, 0), (.34, .67, .34)); p.save("Revolving drafting stool: turned legs, brass foot ring, screw, green leather seat")

def car_seat():
    p = FP("car_seat"); m = p.m; W = .62
    m.cyl("steel_rib", .17, 0, .012, sides=32); [m.prism("steel_bright", [(.011, .012), (.011, .020), (.009, .022), (0, .022)], 6, (.14 * math.cos(a), 0, .14 * math.sin(a))) for a in np.radians(np.arange(30, 390, 60))]
    m.lathe("steel_greygreen", [(.11, .012), (.065, .035), (.055, .06), (.055, .24), (.07, .262), (.14, .272), (.14, .285)], sides=32)
    m.bx("steel_rib", (-.24, .275, -.20), (.24, .295, .22), .004)
    z0 = .03; m.soft("lox", (0, .345, z0), (W - .07, .10, .54), .035, seed=2)
    o = dens(rrect(W - .075, .53, .06), .05)          # channelled seat
    def chan(x): return .011 * np.abs(np.sin(np.pi * (x / .075))) ** .5
    u, v = np.meshgrid(np.linspace(-.262, .262, 64), np.linspace(-.245, .265, 16)); ed = np.clip(np.minimum(.262 - abs(u), np.minimum(v + .245, .265 - v)) / .03, 0, 1) ** .5; G = np.stack([u, .392 + ed * (.028 + chan(u)) - .018 * np.exp(-(u / .2) ** 2 - ((v - .03) / .18) ** 2), v + z0], 2); m.gridm("lox", G, flip=True, uv=np.stack([u, v], 2).reshape(-1, 2))
    w2, t2 = np.meshgrid(np.linspace(-.262, .262, 64), np.linspace(0, 1, 16)); Rb = rotm((-12, 0, 0)); ed = np.clip(np.minimum(.262 - abs(w2), np.minimum(t2, 1 - t2) * .46) / .03, 0, 1) ** .5; cv = .06 * (w2 / .26) ** 2; G = np.stack([w2, t2 * .46, ed * (.032 + chan(w2)) + cv + .012 * np.sin(t2 * 3.1)], 2).reshape(-1, 3) @ Rb.T + (0, .40, -.205); m.gridm("lox", G.reshape(16, 64, 3), flip=False, uv=np.stack([w2, t2 * .46], 2).reshape(-1, 2))
    o = [(-.28, -.10), (.28, -.10), (.29, .2)] + [(.29 - .07 + .07 * math.cos(a), .415 + .07 * math.sin(a)) for a in np.radians(np.linspace(0, 90, 6))] + [(-.22 + .07 * math.cos(a), .415 + .07 * math.sin(a)) for a in np.radians(np.linspace(90, 180, 6))] + [(-.29, .2)]
    def wb(P): q = P.copy(); q[:, 2] += .06 * (P[:, 0] / .26) ** 2 - .03; return q @ Rb.T + (0, .40, -.205)
    m.pad("lox", dens(o, .05), .062, .03, .004, wb, pipe="lox", pr=.004)
    for s in (-1, 1):                                 # arms: brass tube with a leather grip
        q = spline([(s * .30, .30, .16), (s * .318, .42, .20), (s * .32, .565, .19), (s * .318, .60, .13), (s * .316, .60, -.10), (s * .305, .60, -.22)], 30); m.tube("brassd", q, .0115, 10); m.tube("ltan", spline([(s * .319, .600, .135), (s * .317, .601, 0), (s * .315, .601, -.12)], 14), .017, 12); m.wear((s * .318, .61, .08), (.04, .03, .07), .9); m.ell("brassd", (s * .30, .30, .16), .016, n=8)
    for s in (-1, 1): strap(m, "lgreen", [(s * .285, .37, -.14), (s * .275, .475, -.06), (s * .16, .455, .08 if s > 0 else .05), (s * .035, .452, .14 if s > 0 else .07)], .042, .004, 16, (0, 0, 1))
    buckle(m, (.03, .460, .145), .055, .05, (-82, 10, 0)); m.wear((0, .42, .10), (.16, .05, .15), .8); m.wear((0, .80, -.30), (.16, .08, .1), .5)
    with m.at((0, .845, -.335), (-12, 0, 0)): m.quad("brassd", (0, -.03, -.034), .10, .035, (0, 180, 0)); 
    m.pillow("c_navy", (.0, .575, -.135), (.36, .12, .22), (72, 0, 3), .2, 12); p.solid((0, .22, .02), (W, .44, .56)); p.solid((0, .62, -.27), (W, .44, .12), (-12, 0, 0)); p.save("Fixed seat for the small glazed car: bolted pedestal, channelled leather, lap strap")

def footstool():
    p = FP("footstool"); m = p.m; W, D = .56, .40
    for x in (-1, 1):
        for z in (-1, 1): m.turn("mah", [(0, 0), (.012, 0), (.018, .012), (.020, .05), (.013, .065), (.022, .08), (.024, .16), (.024, .24)], (x * (W / 2 - .05), 0, z * (D / 2 - .05)), sides=14)
    m.bx("mah", (-W / 2 + .03, .18, -D / 2 + .03), (W / 2 - .03, .26, D / 2 - .03), .004); u, v = np.meshgrid(np.linspace(-1, 1, 56), np.linspace(-1, 1, 40)); ed = np.clip(np.minimum((1 - abs(u)) * W / 2, (1 - abs(v)) * D / 2) / .07, 0, 1) ** .5; x, z = u * W / 2, v * D / 2; G = np.stack([x, .26 + ed * .09 + tuft(x / .14 + z / .133, x / .14 - z / .133, .022) * np.clip(ed * 3 - 1.6, 0, 1) - .006, z], 2); m.gridm("lox", G, flip=True, uv=np.stack([x, z], 2).reshape(-1, 2)); m.nails(np.insert(rrect(W - .0, D - .0, .004, 2), 1, .268, 1), 74, .0042); m.wear((-.10, .36, .02), (.10, .05, .12), .9); m.wear((.13, .36, .03), (.08, .05, .10), .7)
    slippers(m, (.02, 0, D / 2 + .16), 168); p.solid((0, .17, 0), (W, .34, D)); p.save("Buttoned footstool, two heel-worn places, slippers in front")

def desk_chair():
    p = FP("desk_chair"); m = p.m
    for k in range(4):
        a = 45 + 90 * k
        with m.at((0, 0, 0), (0, a, 0)): m.tube("oak", spline([(.02, .155, 0), (.12, .135, 0), (.23, .082, 0), (.285, .058, 0)], 14), np.linspace(.028, .018, 14), 10, flat=.8); castor(m, (.283, 0, 0), .019, 90); m.wear((.24, .1, 0), (.06, .04, .03), .9)
    m.turn("oak", [(0, .10), (.04, .10), (.046, .13), (.038, .17), (.03, .19), (.034, .25), (.05, .27), (0, .27)], sides=24); m.cyl("steel_bright", .014, .26, .40, sides=14); m.cyl("iron", .09, .385, .40, sides=24)
    o = dens([(.27 * math.cos(t) * (1.0 if math.sin(t) < 0 else .97), .245 * math.sin(t) * 1.02) for t in np.linspace(0, 2 * np.pi, 40)[:-1]], .05)
    with m.at((0, .425, .01), (-90, 0, 0)): m.pad("oak", o * 1.03, .042, .018, 0, nr=4); 
    with m.at((0, .462, .015), (-90, 0, 0)): m.pad("lgreen", o * .90, .05, .022, -.006, rings=(.9, .7, .5, .3, .1, 0), pipe="lgreen", pr=.004)
    th = np.radians(np.linspace(-28, 208, 34)); rx, rz = .315, .285; bow = np.array([(rx * math.cos(t), .665 + .035 * max(math.sin(t), 0), -rz * math.sin(t) + .0) for t in th])   # bow arm-rail
    w = np.array([.030 + .012 * max(0, math.sin(t)) + (.012 if k in (1, 2, 3, 30, 31, 32) else 0) for k, t in enumerate(th)]); d = np.gradient(bow, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); n = np.cross(d, (0, 1., 0)); G = []
    for i in range(len(bow)): G.append([bow[i] + n[i] * w[i] * math.cos(a) + V(0, .017 * math.sin(a), 0) for a in np.linspace(0, 2 * np.pi, 15)])
    m.gridm("oak", G, True, flip=True); [m.ell("oak", bow[i], (w[i], .017, w[i]), n=8) for i in (0, -1)]
    G = [[(x0 * 1.0, y, z0) for x0, y, z0 in [(rx * math.cos(t) * (1 - .02 * q), .69 + .135 * q * max(math.sin((t - .5) / (np.pi - 1) * np.pi), 0) ** .5, -rz * math.sin(t) - .02 * q + off) for t in np.linspace(.5, np.pi - .5, 22)]] for q, off in ((0, .012), (1, .010), (1.06, 0), (1, -.012), (0, -.016))]; m.gridm("oak", G, flip=True)
    for t in np.radians(np.linspace(-8, 188, 13)): a = V(.235 * math.cos(t), .44, -.205 * math.sin(t) + .01); b = V(rx * math.cos(t), .655 + .03 * max(math.sin(t), 0), -rz * math.sin(t)); q = a + (b - a) * np.linspace(0, 1, 9)[:, None]; m.tube("oak", q, [.0085, .0085, .012, .014, .011, .0135, .010, .0085, .008], 8)
    for s in (-1, 1): m.wear((s * .31, .68, .09), (.05, .04, .10), 1)
    m.wear((0, .48, .05), (.16, .04, .14), .7); p.solid((0, .25, 0), (.52, .50, .52)); p.solid((0, .7, -.28), (.56, .28, .08)); p.save("Captain's swivel chair for the main desk, green leather, arms rubbed bare")
ALL = [sofa, armchair_wing, armchair_campaign, settle, bench_plain, window_seat, stool_drafting, car_seat, footstool, desk_chair]
