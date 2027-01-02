"""The blackboards, in centimetres, drawn by one hand (ink.Hand) and turned to chalk (chalk.board). Run: boards.py [name ...]"""
import sys, os, random, math, numpy as np
from ink import Hand, font
import chalk, ranges
OUT = os.path.join(ranges.HERE, "../tex/"); PPM = 1100; U = PPM / 100
class H2(Hand):
    k = .82
    def text(s, x, y, t, size, **k): return super().text(x, y, t, size * s.k, **k)
    def math(s, x, y, t, size, **k):
        q = s.k; s.k = 1.0; r = super().math(x, y, t, size * q, **k); s.k = q; return r
    def raw(s, x, y, t, size): return Hand.text(s, x, y, t, size)
class B:
    def __init__(s, w, h, seed, ppm=PPM): s.w, s.h, s.seed, s.ppm = w, h, seed, ppm; s.px = (int(w * ppm / 100), int(h * ppm / 100)); s.L = {}; s.G = []; s.rng = random.Random(seed)
    def hand(s, key="w", pen=.07):
        if key not in s.L: sf, c = chalk.layer(*s.px); c.scale(s.ppm / 100, s.ppm / 100); s.L[key] = (sf, c)
        return H2(s.L[key][1], s.rng, "hand", pen)
    def ghost(s, k=1.0, a=-12): key = ("g", k, a, len(s.L)); h = s.hand(key); s.G.append((key, k, a)); return h
    def save(s, name, wipes=()):
        q = s.ppm / 100; col = dict(w=chalk.WHITE, y=chalk.YELLOW, r=chalk.RED, b=chalk.BLUE); A = {k: chalk.arr(v[0]) for k, v in s.L.items()}
        im = chalk.board(*s.px, [(A[k], col[k]) for k in A if k in col], [(A[k], g, a) for k, g, a in s.G], s.seed, [(a * q, b * q, c * q, d * q, r * q, t) for a, b, c, d, r, t in wipes], s.ppm); chalk.save(im, OUT + name + ".jpg")
def M(h, x, y, L, size, gap=1.0):
    """a column of lines; each (math) or ("t", text)"""
    for l in L:
        if isinstance(l, tuple): h.text(x, y, l[1], size * .82, angle=h.r.gauss(-.4, .5)); y += size * 1.15 * gap
        else: w, a, d = h.math(x, y, l, size); y += (a + d + size * .55) * gap
    return y
def axes(h, x, y, w, t, lw=.35): h.arrow((x, y), (x + w, y), lw, 2.2); h.arrow((x, y + 1), (x, y - t), lw, 2.2)

def lift():
    b = B(190, 260, 3); g = b.ghost(.8, -20); g.math(20, 60, r"\oint \vec{B} \cdot d\vec{A} = 0", 15); g.math(75, 120, r"m \ddot z = NI \cdot 2\pi a B".replace(r"\ddot", r"\dot"), 14); g.math(30, 205, r"\frac{B^2}{2\mu_0} = 995", 15); g2 = b.ghost(.45, 35); g2.math(95, 180, r"\int_0^a r B dr", 17); g2.text(20, 150, "check the sign", 13)
    h = b.hand(); h.text(10, 17, "To be still, the loop must undo the field it sits in:", 11.5)
    h.math(14, 40, r"B = \frac{\mu_0 NI}{2a}", 13); h.math(70, 40, r"\implies", 13); h.math(96, 40, r"NI = \frac{2aB}{\mu_0}", 13); h.math(96, 62, r"= 1.0 \times 10^{7}", 12); h.text(148, 62, "amp turns", 9.5)
    # the loop
    h.circle(38, 78, 24, .55, 7); h.circle(38, 78, 20.5, .4, 5.4); h.line((38, 78), (61, 79), .35); h.text(47, 77, "a", 8); h.arrow((14, 72), (12, 63), .5, 2.6)
    y = b.hand("y")
    for i, x in enumerate((12, 25, 38, 51, 64)): k = (x - 38) * .16; y.stroke([(x + k * 1.6, 99), (x + k * .5, 88), (x, 76), (x - k * .3, 63), (x - k * .4, 55)], .42); y.line((x - k * .4, 55), (x - k * .4 - 1.5, 57.6), .42); y.line((x - k * .4, 55), (x - k * .4 + 1.5, 57.6), .42)
    y.math(75, 60, r"\vec{B}", 10)
    h.text(10, 115, "And a loop that carries current in a field is pushed:", 11.5)
    h.math(14, 137, r"F = NI \oint d\vec{l} \times \vec{B} = NI \cdot 2\pi a \cdot B_\perp", 13)
    h.text(10, 156, "Same NI. Put one into the other:", 11.5); h.math(14, 181, r"F = \frac{4\pi a^2}{\mu_0} B B_\perp", 14); h.math(93, 181, r"= 4.9 \times 10^{7}", 13); h.text(151, 181, "newtons", 10); y.text(97, 194, "which is my weight.", 11, angle=-2); y.text(97, 203.5, "I did not choose this.", 11, angle=-2)
    h.math(20, 222, r"B = \frac{\mu_0 W}{4\pi a^2 B_\perp}", 16, box=2, pad=.35)
    h.text(103, 215, "the current that quiets", 11.5); h.text(103, 225.5, "the centre is the current", 11.5); h.text(103, 235, "that carries the ship", 11.5); r = b.hand("r"); r.line((103, 238.5), (168, 237), .8); r.line((105, 241), (164, 239.5), .8)
    h.text(12, 253, "the lift IS the measurement.", 12.5); r.text(118, 253, "(W falls as I eat)", 10)
    b.save("board_lift", [(110, 82, 172, 90, 7, .10), (104, 98, 178, 92, 7, .08)])
def focus():
    b = B(180, 110, 5); g = b.ghost(.9, -8); g.math(20, 40, r"\nabla^2 \phi = -\rho", 17); g.math(85, 92, r"\int G(x) e^{-ikx} dx", 15); h = b.hand()
    h.text(8, 13, "What the ground writes:", 10.5); h.math(10, 32, r"\FT[b] = \frac{\mu_0 M}{2} |k| e^{-|k|h} \FT[G]", 12)
    y = b.hand("y"); y.circle(59, 30, 12, .5, 6.5); y.text(50, 46, "altitude eats detail", 9, angle=-3)
    h.text(8, 60, "so run it backwards, to depth z :", 10.5); h.math(13, 82, r"\FT[G] = \frac{2}{\mu_0 M} \frac{e^{+|k|z}}{|k|} \FT[b]", 12.5, box=1); r = b.hand("r"); r.text(14, 103, "this is a loaded gun", 10.5); r.arrow((58, 99), (64, 91), .55, 2.4)
    h.line((112, 8), (111, 102), .4); x0 = 118; h.text(x0, 14, "height 1200 m", 9.5); h.math(x0, 25, r"\lambda", 9); h.math(x0 + 22, 25, r"e^{-2\pi h/\lambda}", 9); h.line((x0 - 1, 28), (x0 + 55, 27.6), .35)
    for i, (a, c) in enumerate((("10 km", ".47"), ("5 km", ".22"), ("2 km", ".023"), ("1 km", ".0005"))): h.text(x0, 36 + i * 8.6, a, 9); h.text(x0 + 28, 36 + i * 8.6, c, 9)
    r.text(x0 + 16, 72, "nothing. a rumour", 8.5, angle=-3); X = np.linspace(0, 1, 60); f = lambda u: np.exp(-((u - .36) / .09) ** 2) + .7 * np.exp(-((u - .62) / .07) ** 2)
    for i, (t, F) in enumerate((("blind", lambda u: .75 * np.exp(-((u - .48) / .28) ** 2)), ("true?", f), ("mad", lambda u: f(u) + .45 * np.sin(u * 52)))): (y if i == 1 else h).stroke([(x0 + 18 + 40 * u, 84 + i * 10 - 7.5 * v) for u, v in zip(X, F(X))], .5); h.text(x0 - 2, 84 + i * 10, t, 8)
    b.save("board_focus", [(60, 100, 105, 96, 5, .12)])
def induced():
    b = B(180, 110, 6); g = b.ghost(.6, 20); g.math(20, 92, r"E = -\nabla\phi - \frac{\partial A}{\partial t}", 15); h = b.hand(); y = b.hand("y"); h.text(8, 13, "Crossing a summit I cannot see:", 10.5)
    h.math(10, 33, r"\oint \vec{E} \cdot d\vec{l} = -\frac{d\Phi}{dt} = -\pi a^2 \vec{v} \cdot \nabla B", 12); h.text(8, 52, "twenty metres a second, a gauss every ten metres:", 9.5); h.math(10, 67, r"\pi (128)^2 \times 20 \times 10^{-5} = 10.3", 11.5, box=0); h.text(112, 67, "volts a turn", 10)
    X = np.linspace(-1, 1, 60); gx = np.exp(-(X / .33) ** 2); axes(h, 14, 99, 92, 22); h.stroke([(60 + 42 * u, 98.5 - 17 * v) for u, v in zip(X, gx)], .5); y.stroke([(60 + 42 * u, 98.5 + 20 * u / .33 * v * .55) for u, v in zip(X, gx)], .5); h.text(66, 82, "B", 9); y.text(84, 108, "E", 9)
    h.text(114, 82, "before it: one way", 9.5); h.text(114, 92, "over it: silence", 9.5); h.text(114, 102, "after: the other way", 9.5); h.line((111, 75), (110, 105), .5); y.text(120, 52, "", 9); r = b.hand("r"); r.circle(60, 98.5, 4, .55); r.text(129, 20, "I feel it pass", 10, angle=-5); r.text(129, 29, "like a stair", 10, angle=-5); r.text(129, 38, "that is not there", 10, angle=-5)
    b.save("board_induced")
def tworanges():
    b = B(280, 115, 7); g = b.ghost(.7, -6); g.math(150, 40, r"G = R(\alpha) H", 20); g.text(190, 62, "a rotation?", 16); g.math(30, 90, r"\sum |G - H|^2", 16); R = ranges.load(); h = b.hand(); y = b.hand("y"); r = b.hand("r"); j = int(14280 / ranges.D); i0 = 1000 / ranges.D
    from scipy import ndimage as ndi
    X = np.linspace(0, 1, 150); q = lambda a, s: ndi.map_coordinates(ndi.gaussian_filter(np.maximum.reduce([np.roll(a, k, 0) for k in range(-9, 10, 3)]), s, mode="wrap"), [np.full(150, j), i0 + X * 14500 / ranges.D], order=1, mode="grid-wrap"); zh, zg = q(R["H"], 2), q(R["G"], 3); f = lambda v: 62 - (v - 300) * .030
    h.text(8, 14, "Section along northing 94.", 11); h.text(104, 14, "white: seen", 11); y.text(150, 14, "yellow: felt", 11); h.line((8, 64), (272, 64), .4)
    h.stroke([(10 + 260 * a, f(v)) for a, v in zip(X, zh)], .55); y.stroke([(10 + 260 * a, f(v)) for a, v in zip(X, zg)], .55)
    for k in range(8): x = 10 + 260 * k / 7.25; h.line((x, 63), (x, 66), .35); h.text(x, 72, str(412 + 2 * k), 7.5, align="c")
    for k in range(46): x = .13 + .42 * k / 46; v = np.interp(x, X, zh); h.line((10 + 260 * x, f(v) + 1.5), (8.6 + 260 * x, max(f(v) + 2, min(63, f(v) + 7))), .25) if f(v) < 58 else None
    r.arrow((154, 22), (181, 21), .7, 3); r.text(188, 23, "1900 m", 10)
    h.math(10, 90, r"G(\vec{x}) = H(\vec{x} - \vec{s}(\vec{x})) + A(\vec{x})", 12.5); y.text(12, 105, "s = the slip", 10); y.text(64, 105, "A = the Absentee", 10)
    h.math(132, 90, r"\vec{s} \to 0", 12.5); h.text(158, 90, "at the Saddle.", 11); r.text(128, 106, "why does it agree at the Saddle?", 14, angle=-1.5); r.line((129, 109.5), (216, 107), .7); h.text(232, 82, "an error would", 9.5); h.text(232, 91, "be simpler", 9.5)
    b.save("board_two_ranges", [(232, 22, 268, 30, 6, .12), (236, 38, 266, 32, 5, .10)])
def skin():
    b = B(150, 100, 8); g = b.ghost(.8, 14); g.math(60, 80, r"\frac{1}{2}\rho v^2", 18); g.math(14, 50, r"q = q_0 e^{i(ks - \omega t)}", 13); h = b.hand(); y = b.hand("y"); h.text(7, 12, "Current in the skin behaves like shallow water:", 9.5)
    M(h, 9, 27, [r"\frac{\partial q}{\partial t} = -\frac{\partial u}{\partial s} - \frac{\partial v}{\partial w}", r"\frac{\partial u}{\partial t} = -c^2 \frac{\partial q}{\partial s} + fv - \gamma u", r"\frac{\partial v}{\partial t} = -c^2 \frac{\partial q}{\partial w} - fu - \gamma v"], 9.0); h.math(10, 91, r"\omega^2 = c^2 k^2 + f^2", 11.5, box=1)
    # the rim wave and the snake
    h.stroke([(88, 30), (105, 24), (122, 23), (142, 28)], .6); h.stroke([(88, 52), (105, 46), (122, 45), (142, 50)], .6); y.stroke([(90 + i * 1.6, 27.5 - 4.6 * math.sin(i / 32 * 3.1) + 2 + 2.3 * math.sin(i * .9)) for i in range(26)], .55); y.arrow((131, 27), (139, 30), .55, 2.4); y.stroke([(90 + i * 1.6, 49.5 - 4.6 * math.sin(i / 32 * 3.1) - 2 + 2.3 * math.sin(i * .9)) for i in range(4, 30)], .55); y.arrow((97, 45), (89.5, 47.5), .55, 2.4); h.text(85, 62, "along a rim, one way only.", 8.5)
    h.line((88, 80), (143, 79), .4); h.math(94, 75, r"f > 0", 8.5); h.math(94, 90, r"f < 0", 8.5); y.stroke([(114 + i * 1.1, 79.5 - 6 * math.sin(i * .62) * (1 if i else 1)) for i in range(26)], .7); y.text(118, 97, "the snake", 9.5); h.math(64, 94, r"c/f = 1.2 m", 8)
    b.save("board_skin")
def servo():
    b = B(220, 90, 9); g = b.ghost(.7, -15); g.math(110, 60, r"\tan\theta", 20); h = b.hand(); y = b.hand("y"); h.text(8, 12, "The halo turns until it lies in the field:", 10.5); h.math(10, 36, r"\theta = \arctan \frac{\vec{B} \cdot \hat{n}_3}{\vec{B} \cdot \hat{n}_1}", 13); h.math(10, 64, r"\tau \frac{d\theta}{dt} = \theta_B - \theta", 12); h.text(10, 82, "late by 4 seconds. so am I", 10)
    cx, cy = 152, 46
    h.circle(cx, cy, 32, .55, 30); h.stroke([(cx + 32 * math.cos(t) * math.cos(-.5) - 9 * math.sin(t) * math.sin(-.5), cy + 32 * math.cos(t) * math.sin(-.5) + 9 * math.sin(t) * math.cos(-.5)) for t in np.linspace(0, 6.6, 30)], .55); h.arrow((cx, cy), (cx + 34, cy), .45, 2.5); h.math(cx + 36, cy + 1, r"\hat{n}_1", 9); h.arrow((cx, cy), (cx, cy - 34), .45, 2.5); h.math(cx + 3, cy - 33, r"\hat{n}_3", 9); y.arrow((cx, cy), (cx + 33, cy - 19), .75, 3.2); y.math(cx + 36, cy - 18, r"\vec{B}", 10); h.stroke([(cx + 15, cy), (cx + 14.6, cy - 4), (cx + 13, cy - 7.4)], .4); h.math(cx + 17, cy - 2.5, r"\theta", 8.5)
    b.save("board_servo", [(104, 74, 116, 20, 5, .09)])
def delay():
    b = B(220, 90, 10); g = b.ghost(.6, 10); g.text(120, 70, "3 × 10⁸ ??".replace("⁸", ""), 18); h = b.hand(); y = b.hand("y"); r = b.hand("r"); h.text(8, 12, "To make a signal as slow as the wind:", 10.5); h.math(10, 35, r"v = \frac{1}{\sqrt{L'C'}}", 13); h.math(70, 34, r"L' = \mu_0 \mu_r n^2 A", 12); x, yy = 12, 60
    h.line((x, yy + 17), (x + 120, yy + 16.6), .45)
    for i in range(5):   # a ladder of coils and condensers
        a = x + i * 24; h.line((a, yy), (a + 3, yy), .45); h.stroke([(a + 3 + k * .5, yy - abs(3.2 * math.sin(k * math.pi / 7))) for k in range(29)], .45); h.line((a + 17, yy), (a + 24, yy), .45); m = a + 21; h.line((m, yy), (m, yy + 6.6), .45); h.line((m - 3, yy + 6.8), (m + 3, yy + 6.7), .5); h.line((m - 3, yy + 9), (m + 3, yy + 9), .5); h.line((m, yy + 9), (m, yy + 16.6), .45)
    y.arrow((20, 52), (60, 51.5), .6, 2.6); h.text(150, 22, "600 turns to the metre:", 10); h.math(150, 41, r"v = 30 m/s", 13, box=1); h.text(147, 60, "three million times", 10); h.text(147, 70, "slower than it would like", 10); r.text(150, 84, "be patient with it", 11, angle=-2)
    h.text(13, 86, "fields arrive when the air does", 9.5)
    b.save("board_delay", [(90, 82, 138, 83, 5, .08)])
def house():
    b = B(90, 60, 11, 1300); g = b.ghost(.9, -10); g.text(20, 40, "Thursday", 18); g.math(44, 24, r"31 - 9 = 22", 8); h = b.hand(pen=.08); r = b.hand("r"); y = b.hand("y"); h.text(5, 9, "Bread, Tuesdays", 7.5); h.text(5, 17.5, "wind the long clock", 7.5); h.line((4.5, 15.6), (41, 15), .5); h.text(5, 26, "lamp oil: 4 tins", 7.5); y.text(5, 34.5, "darn the grey one", 7.5)
    h.text(53, 9, "calm nights", 7); 
    for k in range(13):
        x = 54 + (k % 5) * 2.6 + (k // 5) * 0; 
        gx, gy = 54 + (k // 5) * 11.5, 12
        if k % 5 == 4: h.line((gx - 1.5, gy + 7), (gx + 8, gy + 1), .5)
        else: h.line((gx + (k % 5) * 2, gy), (gx + (k % 5) * 2 - .4, gy + 8), .5)
    h.math(53, 32, r"7 \times 8 = ", 8); h.text(70, 32, "54", 8); r.line((69, 31), (77, 28.6), .7); r.text(78, 27.5, "56", 8); r.text(50, 41, "(three days lost)", 7, angle=-2)
    h.text(5, 48, "say something aloud today", 8.5, angle=-1); y.line((5.5, 50.5), (57, 49.5), .45); h.line((66, 47), (69, 51), .8); h.line((69, 51), (78, 42), .8); h.text(5, 57, "no: to a person", 6.5) if 0 else None
    b.save("board_house")
def wiped():
    b = B(120, 90, 12); 
    for k, a in ((1.1, -18), (.8, 24)):
        g = b.ghost(k, a); M(g, 10 + 22 * (a > 0), 22 + 8 * (a > 0), [r"\nabla \times \vec{s} = 0", r"\vec{s} = \nabla \psi", r"\psi = \int \vec{s} \cdot d\vec{l}"], 15, 1.0)
    h = b.hand(); h.text(78, 78, "no.", 17, angle=-4); b.save("board_wiped", [(8, 20, 70, 14, 8, .14), (72, 34, 10, 42, 8, .12), (12, 62, 70, 54, 8, .10)])
def slate():
    b = B(30, 21, 13, 3000); g = b.ghost(.9, -10); g.text(4, 13, "118  121", 6); h = b.hand(pen=.05); r = b.hand("r", .05); h.text(2, 4, "line 46", 3.6)
    for i, (a, c) in enumerate((("420", "+ 31"), ("421", "+ 88"), ("422", "+ 132"), ("423", "+ 94"))): h.text(2.5, 8 + i * 3.6, a, 3.4); h.text(9, 8 + i * 3.6, c, 3.4)
    r.circle(11.2, 14.2, 3.4, .2, 1.9); X = np.linspace(-1, 1, 30); h.line((17, 17), (28.5, 17), .16); h.stroke([(22.7 + 5.4 * u, 16.7 - 9 * math.exp(-(u / .4) ** 2)) for u in X], .2); h.text(17.5, 4.6, "hello again", 3.2, angle=-4); b.save("slate_hand")
ALL = dict(lift=lift, focus=focus, induced=induced, two=tworanges, skin=skin, servo=servo, delay=delay, house=house, wiped=wiped, slate=slate)
if __name__ == "__main__":
    for a in (sys.argv[1:] or ALL): ALL[a](); print(a, flush=True)
