"""The exercise room."""
from parts import *
from kit import save, ROOT_SHARED
import sys
ROOM = "Long room, exercise terrace"; G = np.random.default_rng(6)
def cloth():
    sys.path.insert(0, ROOT_SHARED + "/props/generators"); import gen_cloth; return gen_cloth
def towel(m, x, y, z, w=.42, front=.55, back=.38, R=.022, mat="cotton", seed=0):
    """towel folded over a bar that runs along X at (y, z)"""
    a = np.linspace(-math.pi / 2, math.pi / 2, 7); prof = np.r_[np.c_[np.linspace(y - back, y - .02, 12), np.full(12, z - R)], np.c_[y + R * np.cos(a), z + R * np.sin(a)], np.c_[np.linspace(y - .02, y - front, 18), np.full(18, z + R)]]
    u = np.linspace(-.5, .5, 30); s = np.r_[0, np.cumsum(np.hypot(*np.diff(prof, axis=0).T))]; drop = np.clip((y - prof[:, 0]) / front, 0, 1); side = np.sign(prof[:, 1] - z)
    wav = .016 * np.sin(u[None] * 15 + seed) + .008 * np.sin(u[None] * 31 + 2 * seed); X = x + u[None] * w * (1 - .10 * drop[:, None]); Z = prof[:, 1:2] + side[:, None] * .006 + np.where(side > 0, 1, -.4)[:, None] * drop[:, None] * (wav + .012); P = np.dstack([X, np.repeat(prof[:, :1], 30, 1) + .008 * drop[:, None] * np.sin(u * 9), Z])
    bands = [(0, 2), (2, 3), (3, 31), (31, 32), (32, 33), (33, 34), (34, 36)]
    for i, (p, q) in enumerate(bands): 
        k = "stripe" if i in (1, 3, 5) else mat; Q = P[p:q + 1]; m.grid(k, Q); m.grid(k, Q, flip=True)
def wall_bars():
    m = Mesh(); H = 2.42
    for x in (-.92, 0, .92): m.box("oak_uv", (x, H / 2, 0), (.045, H, .115), .006); [m.box("brass", (x, y, .0), (.05, .035, .12), .002) for y in (.18, H - .18)]
    for k in range(14):
        y = .16 + k * .155; z = .018 if k < 13 else .075
        for s in (-1, 1):
            with m.at((s * .46, y, z), (0, 0, 90)): m.lathe("oak_pale_uv", [(.018, -.44), (.021, 0), (.018, .44)], 12)
    m.box("oak_uv", (0, H + .012, .01), (1.93, .03, .15), .005); towel(m, .52, .16 + 8 * .155, .018)
    save("wall_bars", m, [((0, H / 2, 0), (1.9, H, .13))], ROOM, "Swedish wall bars in oak, top bar set forward, a striped towel over the ninth. Back to the wall.")
def rings():
    m = Mesh(); H = 2.9
    for s in (-1, 1):
        x = s * .25; m.box("steel_rib", (x, H - .02, 0), (.09, .04, .11), .004); m.cyl("steel_bright", (x - .03, H - .065, 0), (x + .03, H - .065, 0), .008, 8); [m.box("steel_bright", (x + q * .026, H - .05, 0), (.008, .06, .03), .002) for q in (-1, 1)]
        y = 1.83 + .0; m.box("leather", (x, (H - .07 + y + .12) / 2, .006), (.036, H - .07 - y - .12, .004), .001); m.box("leather", (x, (H - .07 + y + .5) / 2, -.006), (.036, H - .07 - y - .5, .004), .001); m.box("leather", (x, y + .3, .0115), (.036, .22, .003), .001)
        m.box("brass", (x, y + .44, .010), (.05, .008, .008), .002); m.box("brass", (x, y + .395, .010), (.05, .008, .008), .002); [m.box("brass", (x + q * .022, y + .417, .010), (.007, .05, .008), .002) for q in (-1, 1)]; m.cyl("brass", (x, y + .44, .014), (x, y + .40, .016), .0025, 5)
        m.torus("leather", .020, .0055, (x, y + .112, 0), (90, 90, 0), n=14, m=6)
        with m.at((x, y, 0), (90, (14, -9)[s > 0], 0)): m.tube("oak_pale_uv", [(.1 * math.cos(a), 0, .1 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 40, endpoint=False)], .0145, 10, closed=True); m.tube("cotton", [(.1 * math.cos(a), 0, .1 * math.sin(a)) for a in np.linspace(.9, 2.25, 14)], .0162, 10)
    save("rings", m, [], ROOM, "Gymnastic rings on leather straps with brass buckles, taped where the hands go. Hangs from 2.9 m above the origin: raise or lower the node to meet the rib. No collision.")
def rowing_machine():
    m = Mesh(); L = 2.1
    for s in (-1, 1): m.box("oak_uv", (s * .10, .30, .15), (.04, .07, L - .2), .005); m.box("steel_bright", (s * .10, .338, .30), (.018, .006, 1.5), .002)
    for z, w in ((1.08, .42), (-.72, .56)): m.box("oak_uv", (0, .03, z), (w, .06, .07), .006); [m.box("oak_uv", (s * .10, .16, z), (.045, .22, .06), .004) for s in (-1, 1)]; m.box("oak_uv", (0, .30, z), (.18, .05, .05), .003)
    [m.box("rubber", (s * .22, .004, -.72), (.07, .01, .075), .002) for s in (-1, 1)]
    with m.at((0, .375, .42)):                                                     # the seat, pushed a little askew
        m.box("oak_uv", (0, .012, 0), (.27, .022, .22), .006); m.box("leather", (0, .042, 0), (.30, .045, .24), .018); [m.cyl("rubber", (s * .10 - .011, -.012, z), (s * .10 + .011, -.012, z), .022, 14) for s in (-1, 1) for z in (-.075, .075)]; [m.cyl("steel_bright", (-.13, -.012, z), (.13, -.012, z), .005, 6) for z in (-.075, .075)]
    with m.at((0, .33, -.42), (52, 0, 0)):                                         # foot boards
        for s in (-1, 1): m.box("oak_uv", (s * .17, .05, 0), (.13, .02, .32), .005); m.box("leather", (s * .17, .105, -.04), (.14, .004, .05), .0015); [m.box("leather", (s * .17 + q * .07, .083, -.04), (.004, .048, .05), .001) for q in (-1, 1)]; m.box("leather", (s * .17, .075, .145), (.12, .035, .012), .004); m.box("brass", (s * .17, .109, -.04), (.03, .004, .034), .001)
        m.cyl("iron", (-.24, .03, 0), (.24, .03, 0), .011, 8)
    for s in (-1, 1): m.box("iron", (s * .075, .43, -.74), (.012, .5, .05), .003)
    with m.at((0, .56, -.74)):                                                     # air brake: iron flywheel with oak vanes
        wheel(m, (0, 0, 0), .31, "iron", .034, .035, 8, "iron", .055); [m.box("oak_pale_uv", (0, .215 * math.cos(a), .215 * math.sin(a)), (.085, .11, .008), .002, (math.degrees(a), 0, 0)) for a in np.linspace(.2, 6.48, 8, endpoint=False)]; m.cyl("brass", (-.10, 0, 0), (.10, 0, 0), .012, 10)
    c = np.linspace(0, 1, 46); h0, h1 = np.array([0, .60, -.70]), np.array([0, .62, -.30]); [m.ball("steel_bright", h0 + (h1 - h0) * t, .0055, 5, (1, .7, 1.3)) for t in c]
    for q in (-1, 1): m.box("iron", (q * .02, .56, -.335), (.008, .11, .025), .002)
    m.cyl("oak_pale_uv", (-.25, .635, -.285), (.25, .635, -.285), .0165, 12); [m.cyl("leather", (s * .25, .635, -.285), (s * .11, .635, -.285), .0185, 12) for s in (-1, 1)]
    m.cyl("iron", (.0, .30, -.62), (.0, .52, -.62), .0, 4) if False else None
    m.tube("iron", [(.075, .66, -.74), (.075, .84, -.74), (.05, .92, -.72), (0, .955, -.70)], .009, 8)
    with m.at((0, .965, -.685), (-34, 0, 0)): m.cyl("brass", (0, 0, -.035), (0, 0, .004), .074, 30, ch=.003); disc(m, "strokes", (0, 0, .0046), .066)
    save("rowing_machine", m, [((0, .2, .15), (.5, .42, 2.0)), ((0, .5, -.74), (.22, 1.0, .64))], ROOM, "Oak rowing machine: sliding leather seat, strapped foot boards, and an iron flywheel whose oak vanes brake on the air. The stroke counter stands at 620.")
def dumbbell(m, c, r, L, yaw=0, lab=None):
    with m.at(c, (0, yaw, 0)):
        m.cyl("iron", (0, 0, -L / 2), (0, 0, L / 2), .0145, 12); m.cyl("steel_bright", (0, 0, -L * .2), (0, 0, L * .2), .0155, 12)
        for s in (-1, 1): m.ball("iron", (0, 0, s * L / 2), r, 18); m.cyl("iron", (0, 0, s * (L / 2 + r * .9)), (0, 0, s * (L / 2 + r * .97)), r * .42, 16)
        if lab: pic(m, lab, (0, 0, L / 2 + r * .97 + .001), h=r * .85)
def club(m, c, r=(0, 0, 0)):
    with m.at(c, r): m.lathe("oak_pale_uv", [(.030, 0), (.034, .006), (.047, .10), (.050, .17), (.044, .24), (.026, .34), (.0145, .42), (.0125, .50), (.014, .515), (.021, .53), (.023, .545), (.016, .562), (0, .566)], 20, sharp=70); m.lathe("stripe", [(.0502, .150), (.0508, .17), (.0496, .19)], 20, sharp=70, caps=False)
def clubs_and_bells():
    m = Mesh(); W = 1.1
    for s in (-1, 1): m.box("oak_uv", (s * W / 2, .40, 0), (.04, .80, .34), .006); m.box("oak_uv", (s * W / 2, .02, 0), (.06, .04, .42), .006)
    for y, z, t in ((.16, 0, 0), (.42, 0, 0), (.74, 0, 0)): m.box("oak_uv", (0, y, z), (W, .03, .32), .005); m.box("oak_uv", (0, y + .024, .155), (W, .03, .014), .003)
    m.box("oak_uv", (0, 1.08, -.15), (W + .04, .05, .03), .004); [m.box("oak_uv", (s * W / 2, .94, -.15), (.04, .32, .03), .004) for s in (-1, 1)]
    for k, x in enumerate((-.42, -.28, -.10, .04, .22)): club(m, (x, .756, .0 + .01 * (k % 2)), (0, 40 * k, 0))
    club(m, (.36, .806, .07), (86, 24, 0)); pic(m, "clubs", (0, .742, .1625 + .0006), .11, .027)
    for y, sets in ((.436, (("i_kg5", .046, -.36), ("i_kg5", .046, -.22), ("i_kg8", .054, .02), ("i_kg8", .054, .19))), (.176, (("i_kg12", .063, -.30), ("i_kg12", .063, -.12)))):
        for l, r, x in sets: m.box("leather", (x, y + .002, 0), (r * 1.6, .004, .27), .001); dumbbell(m, (x, y + r + .003, 0), r, .15, G.uniform(-3, 3), l)
    for k in range(2): m.cyl("iron", (.20 + .0, .177 + k * .03, .0), (.20, .205 + k * .03, .0), .105 - k * .015, 28, ch=.006)
    with m.at((.43, .177, .02)): m.lathe("tinplate", [(.05, 0), (.052, .05), (.048, .05), (.046, .03)], 18, caps=False); m.lathe("cotton", [(.046, .035), (0, .045)], 14, caps=False)
    save("clubs_and_bells", m, [((0, .55, 0), (W + .06, 1.1, .4))], ROOM, "Oak rack: six Indian clubs with a navy band (one laid down), globe dumbbells in 5, 8 and 12 kg, a tin of chalk.")
def medicine_ball():
    m = Mesh(); R = .17; c = (0, R + .006, 0); m.ball("leather", c, R, 32)
    with m.at(c, (24, 30, 14)):
        for r in ((0, 0, 0), (90, 0, 0), (0, 0, 90)): m.torus("shoe", R + .0003, .0022, ro=r, n=48, m=5)
        for k in range(9): a = -.32 + k * .08; m.cyl("rope", ((R + .002) * math.cos(a), -.014, (R + .002) * math.sin(a)), ((R + .002) * math.cos(a + .03), .014, (R + .002) * math.sin(a + .03)), .003, 5)
    m.torus("rope", .105, .016, (0, .016, 0), n=30, m=8); save("medicine_ball", m, [((0, .17, 0), (.3, .34, .3))], ROOM, "Medicine ball, eight leather panels and a laced mouth, parked in a rope ring so that it stays put when the ship does not.")
def vaulting_horse():
    m = Mesh(); L, y = 1.45, 1.0; T = np.linspace(-1, 1, 25); th = np.linspace(0, 2 * math.pi, 28, endpoint=False); e = .7
    r = np.clip(1 - np.abs(T) ** 9, 0, 1) ** .5 * (1 - .05 * T ** 2); f = lambda a: np.sign(a) * np.abs(a) ** e
    P = np.stack([np.repeat((T * L / 2)[:, None], 28, 1), y + np.outer(r, f(np.cos(th))) * .165, np.outer(r, f(np.sin(th))) * .18], 2); m.grid("leather", P, wrap=True, flip=True)
    for x in (-.42, 0, .42): m.tube("shoe", [(x, y + .1665 * f(math.cos(a)) * .985, .1815 * f(math.sin(a)) * .985) for a in th], .003, 5, closed=True)
    for s in (-1, 1):
        for k in range(20): a = k / 19 * 1.1 - .55; m.ball("brass", (s * .55, y - .11 + .0, .0), .001, 4) if False else m.ball("brass", (-.62 + k * .0653, y - .075, s * .176), .005, 6)
    m.box("oak_uv", (0, y - .165, 0), (1.10, .05, .16), .008)
    for sx in (-1, 1):
        for sz in (-1, 1):
            a, b = np.array([sx * .46, y - .17, sz * .05]), np.array([sx * .60, 0.02, sz * .36]); d = b - a; m.cyl("oak_uv", a, a + d * .62, .034, 12, .028); m.cyl("steel_bright", a + d * .58, b, .017, 12); m.cyl("brass", a + d * .58, a + d * .64, .033, 14); m.cyl("iron", a + d * .61 + [0, 0, -.05], a + d * .61 + [0, 0, .05], .006, 6); m.cyl("rubber", b + [0, -.02, 0], b + [0, .02, 0], .034, 14, .026)
            for q in (.70, .78, .86): m.cyl("iron", a + d * q + [0, 0, -.0178], a + d * q + [0, 0, .0178], .004, 6)
    save("vaulting_horse", m, [((0, y - .02, 0), (L, .36, .36)), ((0, .4, 0), (1.2, .8, .5))], ROOM, "Leather vaulting horse, oak legs on steel extensions, brass-nailed.")
def coir_mat():
    m = Mesh(); m.box("coir", (0, .028, 0), (1.9, .052, 1.0), .012); [m.box("canvas", (0, .028, s * .5), (1.9, .056, .03), .006) for s in (-1, 1)]; [m.box("canvas", (s * .95, .028, 0), (.03, .056, 1.0), .006) for s in (-1, 1)]
    for sx in (-1, 1):
        for sz in (-1, 1): m.box("leather", (sx * .9, .028, sz * .45), (.14, .059, .14), .006)
        for z in (-.2, .2): a = np.linspace(0, math.pi, 9); m.tube("rope", np.c_[sx * (.965 + .03 * np.sin(a)), np.full(9, .02), z + .07 * np.cos(a)], .008, 6)
    save("coir_mat", m, [((0, .027, 0), (1.9, .054, 1.0))], ROOM, "Coir tumbling mat, canvas-bound, leather corners, rope handles. Low enough to step onto.")
def tally_board():
    m = Mesh(); W, H, y = 1.6, 1.0, 1.50; m.box("slate", (0, y, 0), (W, H, .018), .001)
    for s in (-1, 1): m.box("oak_uv", (0, y + s * (H / 2 + .02), .004), (W + .12, .06, .035), .005); m.box("oak_uv", (s * (W / 2 + .03), y, .004), (.06, H, .034), .005)
    m.box("oak_uv", (0, y - H / 2 - .055, .045), (W + .12, .018, .09), .004); m.box("oak_uv", (0, y - H / 2 - .042, .087), (W + .12, .02, .012), .003); pic(m, "gymboard", (0, y, .0102), W * .97, H * .97)
    for k, x in enumerate((-.62, -.55, .1)): m.cyl("cotton", (x, y - H / 2 - .040, .04), (x + .05 + .01 * k, y - H / 2 - .040, .05 - .02 * k), .0055, 7)
    with m.at((.48, y - H / 2 - .026, .045), (0, 12, 0)): m.box("oak_uv", (0, .008, 0), (.13, .02, .05), .004); m.box("felt_green", (0, -.009, 0), (.13, .016, .05), .002)
    save("tally_board", m, [((0, y, 0), (W + .12, H + .12, .05))], ROOM, "Slate with 117 days of five-barred gates and not one missing. Underneath: rowed 5 km a day, 585 km; once round the Halo is 0.804 km; so, 727 times round. Wall piece, origin on the floor below it.")
def shirt_and_tie():
    gc = cloth(); m = Mesh(); W = .9; y = 1.78
    m.box("oak_uv", (0, y, .012), (W, .10, .024), .005)
    for x in (-.34, -.08, .30): m.tube("brass", [(x, y + .01, .024), (x, y - .01, .05), (x, y - .03, .075), (x, y - .025, .095), (x, y + .0, .102)], .0055, 7); m.ball("brass", (x, y + .006, .102), .009, 8); m.cyl("brass", (x, y, .022), (x, y, .028), .018, 12)
    with m.at((-.08, 0, 0), (0, 180, 0)):                       # wall at z=0, garment hangs toward -Z in its own frame
        class A:                                                 # adapter: gen_cloth's argument order
            def add(s, mat, P, UV, F, N=None): m.add(mat, P, F, UV, N)
        gc.hanging_garment(A(), "shirt", (0, y - .055, -.095), length=.80, shoulder=.205, hem=.235, depth=.035, sleeve_len=.60, sleeve_r=.042, folds=.016, seed=4, shoulder_drop=.10, lapel_end=.13, buttons=(.16, .28, .40, .52, .64, .76), button_mat="paper")
    with m.at((-.08, y - .055, .09)): m.tube("oak_pale_uv", [(-.19, -.075, 0), (-.1, -.035, .006), (0, -.01, .01), (.1, -.035, .006), (.19, -.075, 0)], [.008, .012, .013, .012, .008], 8); m.tube("steel_bright", [(0, 0, .01), (0, .03, .01), (.012, .055, .01), (0, .072, .01), (-.014, .06, .01)], .0022, 5)
    T = [(.30, y - .02, .085)]; 
    for dx, L, zz, w1 in ((-.014, .66, .104, .040), (.016, .58, .094, .020)):
        t = np.linspace(0, 1, 16); w = np.interp(t, [0, .5, .93, 1], [.016, .018, w1, .002]); yy = y + .012 - L * t; P = np.stack([np.c_[.30 + dx + s * w + .004 * np.sin(5 * t), yy, zz + .004 * np.sin(7 * t) + 0 * t] for s in (-1, 0, 1)], 1); P[:, 1, 2] += .003; m.grid("wool_navy", P, flip=True); m.grid("wool_navy", P)
    m.box("wool_navy", (.30, y + .012, .09), (.045, .008, .03), .003)
    for s in (-1, 1): m.box("oak_uv", (s * .36, .20, .17), (.04, .40, .26), .005)     # bench and shoes
    m.box("oak_uv", (0, .415, .17), (.90, .032, .30), .007); m.box("oak_uv", (0, .12, .17), (.70, .025, .22), .004)
    for k, x in enumerate((-.10, .03)): shoe(m, (x, .133, .19), (4, -5)[k], k)
    with m.at((.22, .432, .17), (0, 9, 0)): m.box("wool_oat", (0, .018, 0), (.24, .034, .20), .012); m.box("wool_oat", (.004, .046, 0), (.23, .026, .19), .011)
    with m.at((-.24, .432, .18)): m.torus("leather", .034, .004, (0, .005, 0), (0, 0, 0), n=20, m=6, arc=300); m.cyl("steel_bright", (.0, .003, .036), (.0, .013, .036), .017, 18, ch=.002); m.cyl("paper", (.0, .0131, .036), (.0, .0136, .036), .0145, 18)
    save("shirt_and_tie", m, [((0, .22, .17), (.92, .44, .32)), ((-.05, 1.35, .09), (.62, .9, .16))], ROOM, "A white dress shirt, pressed, on a hanger; the tie over the next hook; polished shoes under the bench and the watch taken off. Work starts after exercise. Back to the wall.")
def shoe(m, c, yaw, k):
    with m.at(c, (0, yaw, 0)):
        z = np.linspace(0, 1, 22); th = np.linspace(0, 2 * math.pi, 20, endpoint=False); hw = np.interp(z, [0, .06, .3, .5, .72, .9, .97, 1], [.012, .030, .032, .034, .046, .038, .022, .004]); hh = np.interp(z, [0, .05, .25, .36, .55, .75, .93, 1], [.055, .085, .085, .082, .062, .044, .034, .016])
        P = np.stack([np.c_[hw * math.cos(a) + .004 * (1 if k else -1) * np.sin(z * 3), .018 + hh * (.5 + .5 * np.sign(math.sin(a)) * abs(math.sin(a)) ** .7), -.14 + .285 * z] for a in th], 1); m.grid("shoe", P, wrap=True, flip=False); m.grid("shoe", P, wrap=True, flip=True)
        S = np.stack([np.c_[1.06 * hw * math.cos(a) * 1.02, np.full(22, y), -.143 + .292 * z] for a, y in ((0, .010), (0, .018), (math.pi, .018), (math.pi, .010))], 1); m.grid("bakelite", S, wrap=True); m.grid("bakelite", S, wrap=True, flip=True); m.box("bakelite", (0, .008, -.105), (.056, .018, .065), .006)
        with m.at((0, .103, -.085), (4, 0, 0)): m.lathe("leather", [(.024, 0), (0, .0005)], 16, caps=False)
        for q in range(4): m.cyl("stripe", (-.012, .088 - q * .0085, .005 + q * .016), (.012, .088 - q * .0085, .005 + q * .016), .0018, 5)
ALL = [wall_bars, rings, rowing_machine, clubs_and_bells, medicine_ball, vaulting_horse, coir_mat, tally_board, shirt_and_tie]
