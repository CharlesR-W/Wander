"""The engineer's panel: forty dials on five facets, for the Helm's third terrace."""
from base import *
# name, unit, lo, hi, divisions, (green), (red), reading, format
F5 = [("HALO", "r 144 m · turns", [
  ("AMPERE-TURNS", "millions", 0, 15, 5, (9.6, 10.6), (12.5, 15), 10.1), ("WINDING", "kelvin", 0, 10, 5, (3.8, 4.8), (7, 10), 4.2), ("ANGLE", "degrees", -25, 25, 10, None, None, 11), ("TORQUE", "tonne metres", -200, 200, 8, (-60, 60), None, 28),
  ("SHAFT NORTH", "°C", -40, 80, 6, (0, 40), (60, 80), 17), ("SHAFT SOUTH", "°C", -40, 80, 6, (0, 40), (60, 80), 19), ("ICE", "mm", 0, 50, 5, (0, 12), (30, 50), 8), ("RIM WAVE", "millivolts", 0, 10, 5, (1, 5), None, 3.1)]),
 ("MIDDLE", "r 115.4 m · fixed", [
  ("AMPERE-TURNS", "millions", 0, 15, 5, (9.6, 10.6), (12.5, 15), 10.0), ("WINDING", "kelvin", 0, 10, 5, (3.8, 4.8), (7, 10), 6.3), ("HELIUM", "litres hundreds", 0, 20, 5, (12, 20), (0, 5), 9.2), ("BOIL-OFF", "litres per hour", 0, 30, 6, (2, 9), (20, 30), 16.5),
  ("INSULATION", "megohms", 0, 100, 5, (60, 100), (0, 15), 82), ("HOOP STRAIN", "parts in 10 000", 0, 20, 5, (4, 12), (16, 20), 8.4), ("ICE", "mm", 0, 50, 5, (0, 12), (30, 50), 9), ("RIM WAVE", "millivolts", 0, 10, 5, (1, 5), None, 2.6)]),
 ("AT THE CENTRE", "what is left", [
  ("FIELD OUTSIDE", "millitesla", 0, 100, 5, (44, 56), None, 50), ("FIELD INSIDE", "microtesla", 0, 10, 5, (0, 2), (6, 10), .7), ("NULL N–S", "microtesla", -5, 5, 10, (-1, 1), None, .3), ("NULL E–W", "microtesla", -5, 5, 10, (-1, 1), None, -.4),
  ("NULL UP–DOWN", "microtesla", -5, 5, 10, (-1, 1), None, 3.6), ("QUIET POINT", "metres across", 0, 2, 4, (.8, 1.3), None, 1.0), ("SKY", "per cent charted", 0, 100, 5, None, None, 61), ("FOLLOWS ME", "", 0, 10, 5, None, None, 5)]),
 ("INNER", "r 77.4 m · fixed", [
  ("AMPERE-TURNS", "millions", 0, 15, 5, (9.6, 10.6), (12.5, 15), 10.2), ("WINDING", "kelvin", 0, 10, 5, (3.8, 4.8), (7, 10), 4.3), ("HELIUM", "litres hundreds", 0, 20, 5, (12, 20), (0, 5), 15.5), ("BOIL-OFF", "litres per hour", 0, 30, 6, (2, 9), (20, 30), 5.2),
  ("INSULATION", "megohms", 0, 100, 5, (60, 100), (0, 15), 91), ("HOOP STRAIN", "parts in 10 000", 0, 20, 5, (4, 12), (16, 20), 7.1), ("ICE", "mm", 0, 50, 5, (0, 12), (30, 50), 31), ("RIM WAVE", "millivolts", 0, 10, 5, (1, 5), None, 2.9)]),
 ("SHIP", "heading 072", [
  ("LIFT", "per cent of weight", 80, 120, 4, (98, 102), (80, 88), 100), ("HEIGHT", "metres over range", 0, 1000, 5, (450, 560), (0, 200), 505), ("AIR SPEED", "m/s", 0, 120, 6, (70, 90), (110, 120), 80), ("OUTSIDE", "°C", -60, 20, 8, None, None, -31),
  ("CABIN", "°C", 0, 40, 4, (17, 22), None, 19), ("BUS", "volts", 0, 300, 6, (220, 240), None, 228), ("HOT WATER", "°C", 0, 100, 5, (50, 75), (90, 100), 58), ("RAIN", "mm per hour", 0, 50, 5, None, None, 12)])]
ODD = {(1, 1): "since 21 xii", (3, 6): None, (2, 4): "leave it"}
def forty_dials():
    p = Prop("forty_dials", "Engineer's panel: forty working dials in five groups, one loop or one question to each facet. One dial is taped over.", "Helm, terrace 3, against the wall or as a half-round in the middle; the seat belongs at its focus"); W = .58; da = 16; RC = W/2/math.tan(math.radians(da/2)); num = 0
    for i, (ttl, sub, D) in enumerate(F5):
        a = (i-2)*da; x, z = RC*math.sin(math.radians(a)), RC-RC*math.cos(math.radians(a))
        with p.at(x, 0, z, ry=-a):
            # base cabinet, desk slope, panel, hood
            p.box("dark", 0, 0, -.02, W-.03, .08, .34, .003); p.box("green", 0, .08, -.02, W-.006, .66, .36, .006); p.box("green", 0, .12, .163, W-.09, .54, .012, .004)
            for k in range(9): p.box("void", 0, .17+.021*k, .1695, .30, .008, .001, 0); p.box("green", 0, .176+.021*k, .170, .30, .004, .008, .001)
            for sx in (-1, 1): p.cyl("nickel", (sx*.215, .62, .168), (sx*.215, .62, .176), .011); p.box("black", sx*.215, .611, .176, .003, .018, .001, 0)
            lab(p, f"{ttl} · TERMINALS", 0, .56, .1702, .013)
            p.box("oak", 0, .74, .06, W+.008, .026, .52, .005); p.box("creamd", 0, .766, -.10, W-.004, 1.43, .12, .005)
            with p.at(0, .768, .20, rx=0): pass
            # switch slope between desk and panel
            with p.at(0, 0, 0, ry=-90): p.prism("crackle", [(-.04, .766), (.155, .766), (.155, .786), (-.04, .905)], -W/2+.004, W/2-.004)
            with p.at(0, .8455, .0575, rx=-58.6): 
                for k in range(4):
                    X = (k-1.5)*.135
                    if k == 0: p.knob(X, .012, .002, .021, [20, -35, 5, 48, -10][i]); lab(p, ["TORQUE", "FILL", "NULL", "FILL", "TRIM"][i], X, -.032, .002, .011)
                    elif k == 3: p.lamp(X-.02, .012, .002, .0085, "amber" if i != 1 else "red"); p.lamp(X+.02, .012, .002, .0085, "ivory"); lab(p, "ALARM  TEST", X, -.032, .002, .011)
                    else:
                        p.cyl("nickel", (X, .012, .002), (X, .012, .008), .0125, seg=6)
                        with p.at(X, .012, .008, rx=-24 if (i+k) % 3 else 24): p.cyl("nickel", (0, 0, 0), (0, 0, .024), .003, .0052)
                        lab(p, [["DE-ICE", "SERVO"], ["DE-ICE", "PUMP 2"], ["RECORD", "BACKING"], ["DE-ICE", "PUMP 1"], ["GALLEY", "LOG"]][i][k-1], X, -.032, .002, .011)
            p.box("crackle", 0, .905, -.036, W-.012, 1.20, .012, .002); p.screws([(sx*(W/2-.022), y) for sx in (-1, 1) for y in (.925, 1.30, 1.70, 2.085)], -.030, .006)
            nm = brass(ttl, .30, .05, .028, None, f="rg"); p.box("brass", 0, 2.022, -.030, .30, .05, .002, .0008); p.art(nm, 0, 2.047, -.0277, .30, .05, "engr")
            lab(p, sub, 0, 1.998, -.030, .0145, "rgi")
            # hood with a strip lamp
            with p.at(0, 0, 0, ry=-90): p.prism("creamd", [(-.16, 2.196), (-.16, 2.24), (.13, 2.215), (.13, 2.17), (.118, 2.17), (.112, 2.196)], -W/2+.001, W/2-.001)
            p.cyl("opal", (-.23, 2.182, .085), (.23, 2.182, .085), .011); [p.box("brass", sx*.24, 2.168, .085, .018, .03, .028, .002) for sx in (-1, 1)]
            p.omni(f"Strip{i}", (0, 2.08, .26), .30, 1.7, light_specular=.3)
            with p.part(f"Facet{i}", (0, 0, 0)):
                for j, (nme, un, lo, hi, n, gr, rd, v) in enumerate(D):
                    X = (-.137, .137)[j % 2]; Y = 1.868-(j//2)*.262; num += 1; cz = lo < 0 < hi and -lo == hi; im, ang = gauge(nme, un, lo, hi, n, .094, 5 if n < 8 else 2, gr, rd, (-60, 60) if cz else (-130, 130)); taped = i == 2 and j == 7; r = .094; y0 = Y-(r*.22 if cz else 0)
                    p.dial(im, X, Y, -.030, r, None, "black" if not cz else "brass"); L = r*(.9 if cz else .74); A = ang(v); n0 = -.0295+r*.06
                    piv = (X, y0); q = math.radians(A); ux, uy = math.sin(q), math.cos(q); U = [(X, y0)]*4
                    for wd, l0, l1 in ((.0042, -.018, .0), (.0036, 0, L*.62), (.0015, L*.62, L)):
                        V = [(X+ux*l-uy*s_*wd/2, y0+uy*l+ux*s_*wd/2, n0) for l, s_ in ((l0, 1), (l0, -1), (l1, -1), (l1, 1))]; p.raw("needle", V, [(0, 0, 1)]*4, U, [(0, 1, 2), (0, 2, 3)])
                    p.cyl("black", (X, y0, -.029), (X, y0, n0+.003), .0075, seg=16)
                    lab(p, f"{num}", X-.088, Y-.095, -.030, .0135, "rg")
                    if (i, j) in ODD:
                        tg = ODD[(i, j)]                                         # chinagraph ring on the glass, and a red tag
                        p.ring("redtag", r*.80, .0022, (X, Y, -.030+r*.137), (0, 0, 1), w=.0006, seg=40)
                        if tg:
                            p.rod("cotton", (X+.085, Y-.06, -.020), (X+.090, Y-.10, -.018), r=.0009, seg=6); im = new(.062, .032, (128, 30, 22), 3600); dd = ImageDraw.Draw(im); text(dd, (im.width*.54, im.height*.52), tg, font("hand", .0185*3600), (236, 224, 200))
                            with p.at(X+.086, Y-.118, -.016, rz=-7): p.art(im, 0, 0, 0, .062, .032, "art", "redtag")
                    if taped:
                        for rz, yy, w_ in ((6, .012, .185), (-4, -.018, .19), (3, .046, .17), (-7, -.05, .16)):
                            with p.at(X, Y+yy, -.0155+abs(yy)*.02, rz=rz): p.box("papera", 0, -.019, 0, w_, .038, .0006, .0002)
                        im = note("This one follows\nme round the room.\nChanged it twice.\nChanged it back.\nCovered 14 xi.", .128, .105, .0150, k=3200, lines=False)
                        with p.at(X+.004, Y-.002, -.0135, rz=-3): p.sheet(im, [[(-.064, .0525, 0), (0, .0525, .001), (.064, .0525, .002)], [(-.064, -.03, .001), (0, -.03, .002), (.064, -.03, .003)], [(-.064, -.0525, .005), (0, -.0525, .007), (.064, -.0525, .012)]])
        if i < 4:        # mullion between facets
            b = a+da/2; rr = W/2/math.sin(math.radians(da/2))
            with p.at(rr*math.sin(math.radians(b)), 0, RC-rr*math.cos(math.radians(b)), ry=-b): p.box("steel", 0, .905, -.040, .014, 1.20, .03, .003)
    for s in (-1, 1):
        with p.at(s*(RC*math.sin(math.radians(2*da))+W/2*math.cos(math.radians(2*da))), 0, RC-RC*math.cos(math.radians(2*da))+W/2*math.sin(math.radians(2*da)), ry=-s*2*da): p.box("creamd", s*.006, .0, -.08, .016, 2.235, .20, .004)
    for i in range(-2, 3):
        a = i*da; p.col(RC*math.sin(math.radians(a)), 0, RC-RC*math.cos(math.radians(a)), W, 2.2, .5, -a)
    # on the desk: the hourly log, a cup, a torch, spare bulbs
    im = new(.30, .21, (226, 218, 196), 2600); d = ImageDraw.Draw(im); hw = im.width; hh = im.height
    for k in range(13): d.line([(0, hh*(.16+.065*k)), (hw, hh*(.16+.065*k))], fill=(150, 160, 160), width=2)
    for c in (0, .1, .25, .4, .5, .6, .75, .9): d.line([(hw*c, hh*.1), (hw*c, hh*.95)], fill=(190, 120, 110), width=2)
    text(d, (hw*.25, hh*.055), "DAY 117 · forenoon", font("serif", hh*.055)); text(d, (hw*.75, hh*.055), "DAY 117 · afternoon", font("serif", hh*.055)); R_ = np.random.default_rng(5)
    for k in range(12):
        for c, t in ((.05, f"{k:02d}"), (.175, f"4.{2+(k%3==0)}"), (.325, f"{5.1+.09*k:.1f}")): text(d, (hw*c, hh*(.195+.065*k)), t, font("hand", hh*.07), PENCIL)
        if k < 11:
            for c, t in ((.55, f"{k+12}"), (.675, f"4.{2+(k%4==0)}"), (.825, f"{min(6.3, 6.2+.01*k):.1f}")): text(d, (hw*c, hh*(.195+.065*k)), t, font("hand", hh*.07), PENCIL)
    with p.at(-.16, .766, .255, ry=5): p.box("navy", 0, 0, 0, .315, .006, .222, .002); p.box("paper", 0, .006, 0, .30, .009, .21, .003); flat(p, im, 0, .0152, 0, .30, .21); pencil(p, .06, .016, .02, 40)
    cup(p, .27, .766, .22); 
    with p.at(.62, .766, .36, ry=-50): p.cyl("nickel", (-.08, .02, 0), (.05, .02, 0), .016); p.cyl("nickel", (.05, .02, 0), (.085, .02, 0), .018, .026); p.cyl("thin", (.085, .02, 0), (.087, .02, 0), .024)
    with p.at(-.62, .766, .36, ry=30): 
        p.box("card", 0, 0, 0, .12, .035, .08, .002); [p.ball("warm" if False else "nickel", (-.04+.027*k, .035, 0), .010) for k in range(4)]; lab(p, "PANEL LAMPS · 11 LEFT", 0, .018, .0405, .010, "rgn", INK, (176, 158, 120))
    p.note("TapedDial", "Over dial 24, in pencil:\n\nThis one follows me round the room. Changed it twice. Changed it back. Covered 14 xi.", .137, 1.08, .0, .2, .2, .06, "Read the tape")
    p.note("HourLog", "MIDDLE, WINDING (kelvin), day 117\n\nIt has crept from 5.1 to 6.3 since midnight. Seven is where it stops being a lift winding and becomes a heater. Pump 2 is on. More helium from Stores at the morning round.\n\nINNER has thirty millimetres of ice, all of it on the side away from the wind.", -.16, .79, .255, .32, .06, .24, "Read the hour log"); return finish(p)
if __name__ == "__main__": run([forty_dials])
