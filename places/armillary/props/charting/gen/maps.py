"""The survey: all the chart sheets. Run: python maps.py [name ...]"""
import sys, os
from maplib import *
OUT = os.path.join(ranges.HERE, "../tex/"); X0, Y0, WK, HK = 1.0, 10.0, 15.0, 10.0; PW, PH = 2133, 1422; OX, OY = 213, 128; MPP = WK * 1000 / PW
K = PW / WK
def P(x, y): return OX + x * K, OY + y * K
_c = {}
def Z(k, sig=1.2):
    if (k, sig) not in _c: _c[k, sig] = window(R[k], X0, Y0, WK, HK, PW, PH, sig)
    return _c[k, sig]
def ice(k):
    a = R[k]; gy, gx = np.gradient(ndi.gaussian_filter(a, 1, mode="wrap"), D); r = ndi.gaussian_filter(np.hypot(gx, gy), 5, mode="wrap"); return window(r, X0, Y0, WK, HK, PW, PH) < .24
def at(k, x, y, r=14):
    z = Z(k); i, j = int(y * K), int(x * K); w = z[max(0, i - r):i + r, max(0, j - r):j + r]; return w.max()
SEEN = [(3.76, 7.24, "The Nave"), (4.49, 5.88, "Nave North"), (3.75, 3.86, "The Beadle"), (8.12, 4.28, "Anvil"), (7.84, 5.27, "Horn of the Anvil"), (7.5, 6.89, "The Clerk"), (9.93, 2.42, "The Usher"), (1.12, .9, "Lantern"), (3.59, 8.8, "The Comb"), (10.07, .44, "Sentinel"), (5.41, 3.26, "Hob"), (5.61, 4.53, "Second Hob"), (14.45, 3.04, "Cold Shoulder")]
GHOST = [(4.47, 6.79, "Nave, displaced"), (5.3, 5.6, "The Unwitnessed"), (3.99, 3.7, "Pale Beadle"), (9.99, 3.09, "False Anvil"), (9.72, 4.08, "False Horn"), (9.37, 5.71, "Null Peak"), (6.95, 3.69, "Hob’s Brother"), (11.46, 1.45, "Doubtful"), (4.55, 8.25, "Pale Comb"), (13.3, 1.95, "The Absentee"), (1.12, .9, "Lantern")]
def peaks(s, k, L, col, hgt=True):
    for x, y, t in L:
        px, py = P(x, y); s.peak(px, py, t, at(k, x, y) if hgt else None, 36 if at(k, x, y) > 1400 else 30, col)
def sheetwork(s, no, title, sub, notes, col=INK, scale=True):
    s.border(OX, OY, PW, PH); y = OY + PH + 104
    s.text(OX, y + 6, title, 54, "serif", col, track=.03); [s.text(OX, y + 44 + 31 * i, t, 27, "ital", col) for i, t in enumerate(sub.split("|"))]
    if scale: s.scale(OX + 1060, y + 14, K, 3); s.text(OX + 1060, y + 54, "1 : 20 000.  " + ("Contours every 50 metres, heavier every 250." if scale is True else scale), 23, "ital")
    s.text(OX + PW, y + 4, f"Sheet {no}", 40, "serif", col, align="r"); [s.text(OX + PW, y + 34 + 26 * i, t, 22, "ital", align="r") for i, t in enumerate(notes)]
def glaciers(s, L, col):
    for x, y, t, sz, an, tr in L: px, py = P(x, y); s.label(px, py, t, sz, col, "ital", align="c", angle=an, track=tr)
def optical(s, rock=True):
    z = Z("H"); i = ice("H"); sh = shade(z, MPP); m = ndi.gaussian_filter(i.astype(np.float32), 5)
    s.wash(1 - sh, (.56, .54, .56), .78, OX, OY); s.wash(m * (1 - .5 * sh), (.66, .80, .90), .55, OX, OY); s.wash((1 - m), (.97, .92, .84), .8, OX, OY)
    if rock: s.rock(z, MPP, OX, OY, .80, 60000, (.16, .13, .12), .60); s.flush()
    s.contours(z, OX, OY, 50, 5, (1.0, 2.1), BROWN, i, BLUE, .8, label=20); s.flush()
def magnetic(s):
    z = Z("G", 2.2); sh = shade(z, MPP); s.wash(1 - sh, (.70, .62, .78), .62, OX, OY)
    s.contours(z, OX, OY, 50, 5, (1.05, 2.3), VIOLET, None, VIOLET, .82, label=20); s.flush()

def sheet1():
    s = Sheet(seed=11); s.im_ = 0; optical(s); s.grid(OX, OY, PW, PH)
    glaciers(s, [(6.5, 1.75, "KETTLE GLACIER", 46, -24, .18), (13.2, 1.9, "THE BLANKET", 42, 8, .22), (1.55, 3.9, "LONG ICE", 38, -52, .2), (10.9, 5.5, "Station Ice", 32, -60, .1), (6.05, 8.9, "NORTHING GLACIER" if 0 else "SCULLERY GLACIER", 38, -14, .14)], BLUE)
    peaks(s, "H", SEEN, INK); px, py = P(8.9, 9.35); s.label(px, py, "The Saddle", 27, INK)
    sheetwork(s, "1", "THE RANGE AS SEEN", "From oblique photographs and the sextant.|Every summit on this sheet has been looked at.", ["Third winter.  Eastings and northings in kilometres", "from the station col.  Blue: ice.  Brown: rock."])
    h = s.hand(halo=True); h.text(OX + 1380, OY + 1385, "checked against the photographs, strips 40 to 52", 42); s.flush(grain=.3); s.creases([s.w // 2], [s.h // 2], .05); s.save(OUT + "map_01_seen.jpg")
def sheet2():
    s = Sheet(seed=12); magnetic(s); s.grid(OX, OY, PW, PH)
    glaciers(s, [(7.85, 5.35, "QUIET VALLEY", 36, 62, .16), (7.7, 1.2, "no name yet", 30, -20, .1), (1.55, 3.9, "LONG ICE", 38, -52, .2)], VIOLET)
    peaks(s, "G", GHOST, (.27, .13, .42)); px, py = P(8.9, 9.35); s.label(px, py, "The Saddle", 27, VIOLET)
    sheetwork(s, "2", "THE RANGE AS FELT", "From the magnetic survey at 1200 metres, focused to ground.|Nothing on this sheet has been seen.", ["Third winter.  Same origin and scale as Sheet 1,", "so that one may be laid over the other."], (.27, .13, .42))
    h = s.hand(halo=True); px, py = P(11.55, 3.1); h.text(px - 12, py + 10, "flat ice here on Sheet 1.", 44); h.text(px - 12, py + 54, "I have flown over it four times.", 44); h.arrow((px + 150, py - 34), (P(12.9, 2.35)), 2.4, 15)
    px, py = P(.35, 2.35); h.text(px, py, "agrees to 20 m. why here?", 42); s.flush(grain=.3); s.creases([s.w // 2], [s.h // 2], .05); s.save(OUT + "map_02_felt.jpg")
def sheet3():
    s = Sheet(seed=13); a, b = Z("H", 2.2), Z("G", 2.2); d = a - b
    s.wash(np.clip(d / 700, 0, 1), (.62, .70, .80), .75, OX, OY); s.wash(np.clip(-d / 700, 0, 1), (.90, .60, .52), .75, OX, OY)
    s.contours(a, OX, OY, 100, 5, (1.1, 2.3), INK, a=.75); s.contours(b, OX, OY, 100, 5, (1.1, 2.3), RED, a=.75); s.flush(); s.grid(OX, OY, PW, PH)
    for (x, y, t), (u, v) in zip([SEEN[i] for i in (0, 1, 2, 3, 4, 5, 6, 8)], [(4.47, 6.79), (5.3, 5.6), (3.99, 3.7), (9.99, 3.09), (9.72, 4.08), (9.37, 5.71), (11.46, 1.45), (4.55, 8.25)]):
        h = s.hand((.1, .1, .12), .95); h.arrow(P(x, y), P(u, v), 3.2, 17); s.peak(*P(x, y), t, None, 27, INK, -12, -12, "r"); s.hand(RED, .95).circle(*P(u, v), 13, 2.6); k = math.hypot(u - x, v - y)
        q = P((x + u) / 2, (y + v) / 2); s.label(q[0] + 8, q[1] + 34, f"{k * 1000:.0f} m", 36, RED, "hand")
    s.peak(*P(13.3, 1.95), "no partner", None, 30, RED)
    sheetwork(s, "3", "THE DIFFERENCE", "Black: as seen. Red: as felt.|Red wash where the felt ground stands higher, blue where it stands lower.", ["Arrows join summits I believe to be", "the same summit.  Belief is not a datum."], scale="Contours every 100 metres.")
    h = s.hand(halo=True); h.text(OX + 24, OY + 1330, "no shift in the west. 1 900 m by easting 420.", 44); h.text(OX + 24, OY + 1380, "not a rotation, not a scale. it is more like a change of mind", 44); s.flush(grain=.3); s.stain(2290, 1500, 118, .13, 1); s.creases([s.w // 2], [s.h // 2], .05); s.save(OUT + "map_03_difference.jpg")
def fieldw():
    if "f" not in _c: _c["f"] = [window(a, X0, Y0, WK, HK, PW, PH) for a in ranges.field(R["G"])]
    return _c["f"]
def sheet4():
    s = Sheet(seed=14, tone=(.915, .895, .825)); b = fieldw()[0]
    for lo, hi, col in ((20, 60, (.94, .78, .66)), (60, 110, (.90, .62, .50)), (110, 999, (.84, .46, .38))): s.wash(ndi.gaussian_filter(((b > lo)).astype(np.float32), 1.5), col, .42, OX, OY)
    for lo, col in ((-20, (.76, .84, .90)), (-60, (.58, .72, .84))): s.wash(ndi.gaussian_filter((b < lo).astype(np.float32), 1.5), col, .5, OX, OY)
    s.contours(b, OX, OY, 10, 5, (1.2, 2.6), (.30, .18, .16), b < 0, BLUE, .85, label=23); s.flush(); s.grid(OX, OY, PW, PH, a=.16)
    f = s.hand((.10, .12, .2), .9, pen=.05); r = s.r
    for i in range(12):
        y = .55 + i * .81; pts = [(x, y + .05 * math.sin(x * .7 + i) + r.gauss(0, .006)) for x in np.linspace(.15, 14.85, 30)]; s.curve([P(*p) for p in pts], 1.9, (.1, .12, .2), .85, [22, 7])
        s.text(OX + 16 + (i % 2) * 30, P(0, pts[0][1])[1] - 9, f"{41 + i}", 24, "hand", RED, .95)
        for x in np.arange(.9, 14.6, 1.13):
            x += r.gauss(0, .03); yy = y + .05 * math.sin(x * .7 + i); q = P(x, yy); v = b[int(min(max(yy * K, 0), PH - 1)), int(x * K)] + r.gauss(0, 1.2); s.line([(q[0], q[1] - 7), (q[0], q[1] + 7)], 2, (.1, .12, .2)); f.text(q[0] + 5, q[1] - 8, label_fmt(round(v)), 29)
    sheetwork(s, "4", "LINES OF EQUAL FORCE", "Vertical disturbance in gauss at 1200 metres. Red lifts, blue presses.|Soundings along lines 41 to 52.", ["Lines flown east in settled air, 800 m apart.", "Storm tide taken out by the station recorder."], scale="Contours every 10 gauss.")
    h = s.hand(RED, .95, halo=True); q = P(10.0, 3.5); h.text(q[0] + 50, q[1], "refly 45, needle sticking", 42); s.flush(grain=.3); s.creases([s.w // 2], [s.h // 2], .05); s.save(OUT + "map_04_force.jpg")
def sheet5():
    s = Sheet(seed=15, tone=(.90, .915, .845)); b = fieldw()[0]
    for i in range(int(PW / 14.22) + 1): s.line([(OX + i * 14.22, OY), (OX + i * 14.22, OY + PH)], 1, GREEN, .34 if i % 10 == 0 else .13)
    for i in range(int(PH / 14.22) + 1): s.line([(OX, OY + i * 14.22), (OX + PW, OY + i * 14.22)], 1, GREEN, .34 if i % 10 == 0 else .13)
    s.flush(); r = s.r; c = s.c
    for i in range(12):
        y = .55 + i * .81; base = OY + 190 + i * 104; row = b[int(y * K)]; xs = np.arange(0, PW, 5); n = np.random.default_rng(i); v = row[xs] + ndi.gaussian_filter1d(n.normal(0, 5, len(xs)), 2.2); pts = [(OX + x, base - q * 1.12) for x, q in zip(xs, v)]
        c.new_path(); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.line_to(OX + PW, OY + PH - 1); c.line_to(OX, OY + PH - 1); c.close_path(); c.set_source_rgba(.90, .905, .83, .78); c.fill()
        s.line([(OX, base), (OX + PW, base)], 1, INK, .35, [10, 8]); s.line(pts, 2.5, (.12, .13, .30) if i != 4 else RED, .95); s.text(OX + 14, base - 10, f"line {41 + i}", 27, "hand", RED)
    h = s.hand(pen=.05); h.text(OX + 1500, OY + 50, "The Absentee, on lines 42 and 43, every time", 34); h.arrow((OX + 1780, OY + 62), (OX + 1885, OY + 118), 2.4, 14); h.text(OX + 1180, OY + 1394, "flat as a plate; and yet there is a wall there, I have seen it", 34); sheetwork(s, "5", "TWELVE CROSSINGS", "The recorder traces of lines 41 to 52, set one below the other as they lie on the ground.", ["One small square is 12½ gauss.", "Line 45 reflown, and worse."], scale=False)
    s.flush(grain=.25); s.stain(300, 1560, 112, .12, 3); s.creases([s.w // 2], [], .05); s.save(OUT + "map_05_crossings.jpg")
def sheet6():
    s = Sheet(seed=16); b, bx, by = fieldw(); z = Z("H", 3); s.contours(z, OX, OY, 250, 99, (1.1, 1.1), (.5, .46, .42), a=.6); s.flush(); s.grid(OX, OY, PW, PH, a=.15); c = s.c
    for j in range(25):
        for i in range(38):
            x, y = (i + .5 + .25 * (j % 2)) * 56, (j + .5) * 56.5
            if x > PW - 20 or y > PH - 20: continue
            u, v, w = (a[int(y), int(x)] for a in (bx, by, b)); m = math.hypot(u, v); q = math.hypot(m, w) + 1e-6; l = 8 + 46 * min(1, q / 110) ** .6; u, v = u / (m + 1e-6), v / (m + 1e-6); dip = abs(w) / q; wd = l * .11; col = RED if w > 0 else BLUE; X, Y = OX + x, OY + y; a = (X + u * l / 2, Y + v * l / 2); t = (X - u * l / 2, Y - v * l / 2); p = (X - v * wd, Y + u * wd); o = (X + v * wd, Y - u * wd)
            c.set_source_rgba(*INK, .9); c.set_line_width(1.5); c.new_path(); c.move_to(*a); c.line_to(*p); c.line_to(*t); c.line_to(*o); c.close_path(); c.stroke(); c.set_source_rgba(*col, .25 + .7 * dip); c.new_path(); c.move_to(*a); c.line_to(*p); c.line_to(*o); c.close_path(); c.fill()
    s.label(*P(13.0, 2.2), "The Absentee", 30, VIOLET); sheetwork(s, "6", "HOW THE NEEDLE LIES", "Heading of a free needle at 1200 metres. Long where the force is great;|red dips up, blue dips down.", ["Grey: 250-metre contours of Sheet 1,", "for orientation only."], scale="Needles every 400 metres.")
    s.hand(RED, .85).circle(*P(13.25, 1.95), 190, 3.4); s.flush(grain=.3); s.creases([s.w // 2], [s.h // 2], .05); s.save(OUT + "map_06_needle.jpg")
def detail(k, no, name, title, sub, notes, col, out, pk):
    s = Sheet(seed=20 + int(no)); x0, y0, w, hh = 7.3, 13.6, 3.75, 2.5; z = window(R[k], x0, y0, w, hh, PW, PH, 1.0 if k == "H" else 1.6); m = w * 1000 / PW; sh = shade(ndi.gaussian_filter(z, 3), m, 1.3); q = PW / w
    s.wash(1 - sh, (.60, .58, .60) if k == "H" else (.72, .64, .80), .75, OX, OY)
    if k == "H": s.rock(z, m, OX, OY, .85, 90000, (.15, .12, .11), .6, (10, 26)); s.flush()
    s.contours(z, OX, OY, 20, 5, (1.1, 2.4), BROWN if k == "H" else VIOLET, a=.82, label=23); s.flush(); s.grid(OX, OY, PW, PH, 15, 10, .22)
    for x, y, t in pk:
        X, Y = (x - x0) * q, (y - y0) * q; a = z[max(0, int(Y) - 60):int(Y) + 60, max(0, int(X) - 60):int(X) + 60]; i, j = np.unravel_index(a.argmax(), a.shape); X = max(0, int(X) - 60) + j; Y = max(0, int(Y) - 60) + i; s.peak(OX + X, OY + Y, t, z[Y, X], 34, INK if k == "H" else (.27, .13, .42))
    s.border(OX, OY, PW, PH, 15, 10, 418, 20); y = OY + PH + 104; s.text(OX, y + 6, title, 54, "serif", col, track=.03); s.text(OX, y + 50, sub, 29, "ital", col); s.scale(OX + 1130, y + 14, q * .25, 4, "quarter-kilometres"); s.text(OX + 1130, y + 54, "1 : 5 000.  Contours every 20 metres.", 23, "ital"); s.text(OX + PW, y + 4, f"Sheet {no}", 40, "serif", col, align="r"); [s.text(OX + PW, y + 34 + 26 * i, t, 22, "ital", align="r") for i, t in enumerate(notes)]
    return s, q, x0, y0, z
def sheet7():
    s, q, x0, y0, z = detail("H", "7", "", "THE ANVIL WALL", "Six hundred metres of rock, as seen from the lee side in moonlight.", ["Pair with Sheet 8:", "the same ground, felt."], INK, "", [(9.12, 14.28, "Anvil"), (8.84, 15.27, "Horn of the Anvil")])
    h = s.hand(halo=True); h.text(OX + 1340, OY + 1210, "ice line taken from photograph 46-11", 33); s.flush(grain=.3); s.creases([s.w // 2], [s.h // 2], .05); s.save(OUT + "map_07_wall.jpg")
def sheet8():
    s, q, x0, y0, z = detail("G", "8", "", "THE SAME GROUND", "By the magnet there is no wall here. There is a valley, and it drains to the south.", ["Pair with Sheet 7:", "the same ground, seen."], (.27, .13, .42), "", [(10.72, 14.08, "False Horn"), (10.37, 15.71, "Null Peak")])
    s.label(OX + 880, OY + 700, "QUIET VALLEY", 50, VIOLET, align="c", angle=68, track=.2); h = s.hand(halo=True); h.text(OX + 60, OY + 1330, "foot of the wall on Sheet 7:", 34); h.text(OX + 60, OY + 1370, "a river would run up it", 34)
    Zh = window(R["H"], x0, y0, 3.75, 2.5, PW, PH, 2.5); s.contours(Zh, OX, OY, 1100, 1, (2.6, 2.6), (.25, .25, .28), a=.75, dash=[13, 11]); s.flush(grain=.3); s.creases([s.w // 2], [s.h // 2], .05); s.save(OUT + "map_08_valley.jpg")
def sheet9():
    s = Sheet(seed=19); c = s.c; az = np.linspace(-34, 34, PW // 3); dz = np.linspace(1500, 11000, 90)
    for n, (k, col, yb, t) in enumerate((("H", INK, OY + 470, "as seen"), ("G", VIOLET, OY + 1180, "as it would be seen, if what is felt were there"))):
        ax, ay = 9300., 20400.; A = np.radians(az); rows = []
        zz = R[k] if k == "H" else ndi.gaussian_filter(R[k], .8, mode="wrap")
        for d in dz: rows.append(ndi.map_coordinates(zz, [(ay - d * np.cos(A)) / D, (ax + d * np.sin(A)) / D], order=1, mode="grid-wrap"))
        xs = OX + np.linspace(0, PW, len(az))
        for d, r in list(zip(dz, rows))[::-1]:
            y = yb - np.degrees(np.arctan((r - 1150) / d)) * 31 * 1.35; f = (d - dz[0]) / (dz[-1] - dz[0]); c.new_path(); c.move_to(xs[0], yb + 242); [c.line_to(a, min(b, yb + 242)) for a, b in zip(xs, y)]; c.line_to(xs[-1], yb + 242); c.close_path(); g = .05 * (1 - f); c.set_source_rgba(.90 - g, .865 - g, .78 - g, 1); c.fill()
            c.new_path(); c.move_to(xs[0], min(y[0], yb + 242)); [c.line_to(a, min(b, yb + 242)) for a, b in zip(xs, y)]; c.set_source_rgba(*col, .85 - .5 * f); c.set_line_width(1.9 - .9 * f); c.stroke()
        s.line([(OX, yb + 242), (OX + PW, yb + 242)], 2, (.90, .865, .78), 1); s.text(OX + 24, yb - 400, t, 42, "ital", col)
    s.flush(); s.rect(OX, OY, PW, PH, 2.2); s.rect(OX - 12, OY - 12, PW + 24, PH + 24, 4)
    for i in range(18): x = OX + PW * i / 17; s.line([(x, OY), (x, OY + 14)], 2); s.text(x, OY - 24, f"{(326 + 4 * i) % 360:03d}°", 21, align="c")
    h = s.hand(halo=True); h.text(OX + 700, OY + 960, "the gap is where the Anvil stands, above", 42); y = OY + PH + 80; s.text(OX, y, "THE NORTHERN HORIZON, TWICE", 54, "serif", track=.03); s.text(OX, y + 44, "From the long window at 1150 metres. The lower drawing was computed, line by line, from Sheet 2.", 29, "ital"); s.text(OX + PW, y, "Sheet 9", 40, align="r"); s.flush(grain=.3); s.creases([s.w // 3, 2 * s.w // 3], [], .05); s.save(OUT + "map_09_horizon.jpg")
def sheet10():
    s = Sheet(seed=18, tone=(.90, .885, .81)); q = PH; z = window(R["H"], 0, 6, 16.384, 16.384, q, q, 2); s.wash(1 - shade(z, 16384 / q), (.66, .64, .62), .7, OX, OY); s.contours(z, OX, OY, 250, 2, (.9, 1.7), BROWN, a=.7); s.flush(); u = q / 16.384; r = s.r
    for i in range(20): y = OY + (i + .5) * q / 20; done = i < 15; s.curve([(OX + 8 + j * (q - 16) / 9, y + r.gauss(0, 3)) for j in range(10)], 2.2 if done else 1.6, (.1, .12, .3) if done else PENCIL, .9, None if done else [6, 12]); s.text(OX + q + 12, y + 8, str(36 + i), 26, "hand", RED if 36 + i == 45 else INK)
    for n, (x, y, w, h) in {"1, 2": (1, 4, 15, 10), "7, 8": (7.3, 7.6, 3.75, 2.5)}.items(): s.rect(OX + x * u, OY + y * u, w * u - (3 if x == 1 else 0), h * u, 4, RED, .85); s.label(OX + x * u + 10, OY + y * u + 36, "Sheets " + n, 32, RED)
    s.rect(OX, OY, q, q, 2.2); s.rect(OX - 12, OY - 12, q + 24, q + 24, 4); x = OX + q + 90; s.text(x, OY + 50, "INDEX OF LINES", 50, track=.04); s.text(x, OY + 92, "third winter", 30, "ital"); hh = s.hand((.1, .12, .2), .9); rows = [("36", "clear"), ("37", "clear"), ("38", "gusts, usable"), ("39", "clear"), ("40", "clear. aurora, overhead"), ("41", "first sight of it"), ("42", "clear"), ("43", "clear"), ("44", "clear. it is still there"), ("45", "needle sticking"), ("45", "again. worse"), ("46", "clear"), ("47", "lost the lamp, 20 min"), ("48", "clear"), ("49", "clear"), ("50", "lee rotor, rough"), ("51", "forgot to eat"), ("52", "clear"), ("53", "turned back"), ("54", ""), ("55", "")]
    for i, (a, b) in enumerate(rows): y = OY + 160 + i * 55; s.line([(x, y + 12), (OX + PW, y + 12)], 1, INK, .4); s.text(x + 4, y, a, 28); hh.text(x + 74, y, b, 38)
    s.text(x, OY + PH - 30, "Full lines flown, broken lines to come.", 26, "ital"); y = OY + PH + 80; s.text(OX, y, "WHERE I HAVE BEEN", 54, track=.03); s.text(OX, y + 44, "1 : 23 000.  The whole of the country the station passes over.", 29, "ital"); s.text(OX + PW, y, "Sheet 10", 40, align="r"); s.flush(grain=.3); s.creases([s.w // 2], [s.h // 2], .06); s.save(OUT + "map_10_index.jpg")
# ---- the rejected sheets, drawn at half size
def rej(name, z, col, title, sub, marks, seed, step=100, wash=(.72, .66, .76), part=None, age=1.3, w=1440, h=1024, line=(1.0, 1.9)):
    s = Sheet(w, h, seed, (.93, .895, .805), age); pw, ph = w - 130, h - 200; z = np.asarray(Image.fromarray(z).resize((pw, ph), Image.BICUBIC)); m = 15000 / pw; sh = 1 - shade(z, m); ma = np.ones_like(z)
    if part is not None: yy, xx = np.mgrid[0:ph, 0:pw]; ma = np.clip((part * pw - xx + 60 * np.sin(yy / 50.) + (noise(ph, pw, 120, seed) - .5) * 240) / 50, 0, 1).astype(np.float32); z = np.where(ma > .3, z, np.nan)
    s.wash(sh * ma, wash, .7, 65, 60); zz = np.nan_to_num(z, nan=float(np.nanmin(z)) - 1) if part is None else np.ma.masked_invalid(z)
    s.contours(zz, 65, 60, step, 5, line, col, a=.85, lo=np.nanmin(z), hi=np.nanmax(z)); s.flush(); s.rect(65, 60, pw, ph, 2); s.rect(55, 50, pw + 20, ph + 20, 1.1); s.text(65, h - 72, title, 36, track=.03, col=INK); s.text(65, h - 40, sub, 22, "ital"); s.flush()
    marks(s, s.hand(RED, .92, "handb", .06), pw, ph); s.flush(grain=.35); s.creases([w // 2], [h // 2], .09); s.save(OUT + name + ".jpg")
def rejected():
    G, H = Z("G", 2.2), Z("H", 2.2); b, _, _ = ranges.field(R["G"]); W = lambda a: window(a, X0, Y0, WK, HK, PW, PH); norm = lambda a: a / a.std() * 300 + 700
    def strike(s, h, pw, ph): h.stroke([(20, ph + 40), (pw * .3, ph * .66), (pw * .7, ph * .36), (pw + 100, 40)], 9); h.stroke([(70, 50), (pw * .33, ph * .4), (pw * .66, ph * .7), (pw + 70, ph + 90)], 8); h.text(pw * .30, ph * .30, "too deep. these are not hills,", 62, angle=-4); h.text(pw * .30, ph * .30 + 58, "they are my own rounding errors", 62, angle=-4)
    rej("rej_1_deep", norm(W(ranges.focus(b, 1350, .35, .004))), VIOLET, "Trial 9", "Focused to 1350 metres below the line", strike, 31)
    def soft(s, h, pw, ph): h.circle(pw * .62, ph * .42, 190, 5, 130); h.text(pw * .52, ph * .40, "one hill?", 66); h.text(pw * .52, ph * .40 + 58, "or three?", 66); h.text(90, ph - 20, "too shallow: everything agrees with everything", 54)
    rej("rej_2_shallow", norm(W(ranges.focus(b, 150, .05, .05))), VIOLET, "Trial 3", "Focused to 150 metres below the line", soft, 32)
    def sign(s, h, pw, ph): h.text(pw * .12, ph * .25, "SIGN!", 150, angle=-9); h.line((pw * .12, ph * .29), (pw * .42, ph * .22), 7); h.text(pw * .5, ph * .84, "valleys up, summits down. two weeks.", 56)
    rej("rej_3_sign", 1700 - G, VIOLET, "Trial 5", "Field read with the needle reversed", sign, 33)
    yy = np.arange(PH)[:, None]; tide = ndi.gaussian_filter(np.repeat(np.random.default_rng(4).normal(0, 150, 13), PH // 13 + 1)[:PH], 9)[:, None]
    def stripes(s, h, pw, ph): [h.line((60, 60 + ph * (i + .5) / 13), (28, 60 + ph * (i + .5) / 13), 4) for i in (2, 3, 7, 10)]; h.text(pw * .38, ph * .55, "storm tide left in. see the stripes", 58, angle=-3); h.arrow((pw * .55, ph * .57), (pw * .48, ph * .74), 5, 24); h.arrow((pw * .6, ph * .48), (pw * .68, ph * .30), 5, 24)
    rej("rej_4_stripes", G + tide, VIOLET, "Trial 7", "Lines 41 to 52, tide not removed", stripes, 34)
    def shiftm(s, h, pw, ph): h.arrow((pw * .58, ph * .38), (pw * .69, ph * .31), 6, 26); h.arrow((pw * .30, ph * .62), (pw * .36, ph * .58), 6, 26); h.text(pw * .1, ph * .2, "slid the whole sheet 900 m E", 56); h.text(pw * .1, ph * .2 + 54, "then the west is wrong instead", 56); h.stroke([(80, ph + 20), (pw * .5, ph * .93), (pw + 30, ph + 30)], 6)
    rej("rej_5_shift", window(R["G"], X0 - .9, Y0, WK, HK, PW, PH, 2.2), BROWN, "Trial 11", "Moved bodily to fit the photographs", shiftm, 35, wash=(.66, .62, .58))
    def unfinished(s, h, pw, ph): p = s.hand(PENCIL, .85); [p.circle(65 + pw * x, 60 + ph * y, 26, 2, 22) for x, y in ((.78, .35), (.86, .6), (.74, .72))]; p.text(pw * .72, ph * .5, "drew as far as I believed it", 44)
    rej("rej_6_unfinished", G, VIOLET, "Trial 12", "From lines 41 to 52", unfinished, 36, part=.62)
    # a fair one, crossed through by the next
    def mean(s, h, pw, ph): h.text(pw * .2, ph * .46, "the average of two mountains", 70, angle=-5); h.text(pw * .2, ph * .46 + 66, "is not a mountain", 70, angle=-5); h.stroke([(pw * .2, ph * .46 + 90), (pw * .4, ph * .46 + 76), (pw * .56, ph * .46 + 62)], 6)
    rej("rej_7_mean", (G + H) / 2, INK, "Trial 10", "Mean of Sheets 1 and 2", mean, 37, wash=(.64, .64, .64))
def photos():
    """a stereo pair of vertical photographs of the Anvil, moonlit, with true relief displacement"""
    n = 900; z = window(R["H"], 7.2, 13.3, 3.3, 3.3, n, n, .7); m = 3300 / n; gy, gx = np.gradient(z, m); k = 1.5; l = (.72 * gx * k + .42 * gy * k + .42) / np.sqrt(1 + k * k * (gx * gx + gy * gy)); sn = np.clip(1.25 - np.hypot(gx, gy) * 1.15, .12, 1); t = np.clip(l, 0.02, 1) * (.25 + .75 * sn) + .03 * noise(n, n, 4, 2, 2)
    for side, nm in ((-1, "l"), (1, "r")):
        o = np.full((n, n), np.nan, np.float32); top = np.full((n, n), -1e9, np.float32); dx = side * (z - 700) * .11 / m * 1.0
        for e in np.linspace(0, 1, 3):
            xi = np.round(np.arange(n)[None] + dx * 1 + e).astype(int); ok = (xi >= 0) & (xi < n); yi = np.arange(n)[:, None].repeat(n, 1)
            order = np.argsort(z[ok]); o[yi[ok][order], xi[ok][order]] = t[ok][order]
        bad = np.isnan(o); i = ndi.distance_transform_edt(bad, return_distances=False, return_indices=True); o = o[tuple(i)]; o = ndi.gaussian_filter(o, .8); o = o ** .8 * .86 + .04; yy, xx = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; o *= 1 - .28 * (xx ** 2 + yy ** 2); o += np.random.default_rng(3 + side).normal(0, .022, (n, n)); F = 1000; im = np.full((F, F, 3), .88, np.float32); im[50:950, 50:950] = o[..., None] * np.array([1, .985, .95]); S = Sheet(F, F, 1); S.im = im; W = (.96, .96, .93)
        for a, b in ((500, 58), (500, 942), (58, 500), (942, 500)): S.line([(a - 14, b), (a + 14, b)], 2.4, W); S.line([(a, b - 14), (a, b + 14)], 2.4, W)
        S.text(70, 935, f"46 – {11 if side < 0 else 12}     4 100 m", 30, "sans", W); S.flush(); S.save(OUT + f"photo_{nm}.jpg")
ALL = dict(s1=sheet1, s2=sheet2, s3=sheet3, s4=sheet4, s5=sheet5, s6=sheet6, s7=sheet7, s8=sheet8, s9=sheet9, s10=sheet10, rej=rejected, photos=photos)
if __name__ == "__main__":
    for a in (sys.argv[1:] or ALL): ALL[a](); print(a, flush=True)
