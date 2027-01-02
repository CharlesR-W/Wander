"""The landing kit: plates, car indicators, call lever, bench, hooks, shelf, timetable. Wall pieces: back at z = 0."""
from base import *
import colorsys
PL = [("stores", "STORES", "bring a list"), ("long_room", "LONG ROOM", "shoes off, if you are staying"), ("chart_loft", "CHART LOFT", "the ink is wet"), ("lens_room", "LENS ROOM", "red lamp showing: wait"), ("helm", "HELM", "it is steering itself"), ("listening_room", "LISTENING ROOM", "come in quietly")]
def plates():
    out = []
    for k, t, s in PL:
        p = Prop(f"plate_{k}", f"Destination plate: {t.title()}.", "landing wall, centre 1.55 m up; or beside the room's own door"); W, H_ = .46, .15
        p.box("mahog", 0, -H_/2-.014, .006, W+.028, H_+.028, .012, .004); p.box("brass", 0, -H_/2, .0135, W, H_, .004, .0015); p.art(brass(t, W-.006, H_-.006, .052, s, f="rg"), 0, 0, .0157, W-.006, H_-.006, "engr"); p.screws([(sx*(W/2-.014), sy*(H_/2-.014)) for sx in (-1, 1) for sy in (-1, 1)], .0156, .0048, "brass"); out.append(finish(p))
    return out
def indicator(key, title, r_m, ST, park, scene):
    p = Prop(key, f"Car indicator for the {title.title()} loop: shows where the car is, and moves with it.", "landing wall, centre 1.5 m up; set Pointer.ring to the GondolaRing"); R = .17; k = 2600; S = int(2*R*k); m = 2; im = Image.new("RGB", (S*m, S*m), CREAM); d = ImageDraw.Draw(im); o = S*m/2; P_ = lambda a, q: (o+math.sin(math.radians(a))*q*o, o-math.cos(math.radians(a))*q*o)
    for a in range(0, 360, 5): d.line([P_(a, .97), P_(a, .945 if a % 15 else .92)], fill=INK, width=4 if a % 15 else 7)
    d.ellipse([o-o*.76, o-o*.76, o+o*.76, o+o*.76], outline=INK, width=int(o*.05)); d.ellipse([o-o*.98, o-o*.98, o+o*.98, o+o*.98], outline=INK, width=4)
    for t, a in ST:
        q = P_(a, .76); w = o*.058; d.ellipse([q[0]-w, q[1]-w, q[0]+w, q[1]+w], fill=CREAM, outline=INK, width=int(o*.022)); L = t.split("\n"); q = P_(a, .50 if abs(math.cos(math.radians(a))) > .6 else .44)
        for i, l in enumerate(L): text(d, (q[0], q[1]+(i-(len(L)-1)/2)*o*.11), l, font("rgn", o*.108))
    text(d, (o, o*1.19), f"r {r_m} m", font("rgi", o*.08)); im = im.resize((S, S), Image.LANCZOS)
    with p.at(0, 0, 0, rx=90): p.lathe("mahog", [(0, 0), (R+.045, 0), (R+.045, .012), (R+.036, .020), (0, .020)], 56); p.lathe("brass", [(R+.022, .018), (R+.022, .034), (R+.012, .044), (R-.001, .040), (R-.004, .024)], 56)
    p.disc(im, 0, 0, .0235, R, seg=56)
    with p.part("Pointer", (0, 0, .027), rz=-park, script="indicator.gd", parked=float(park)):
        p.box("black", 0, -.045, 0, .0045, .045+R*.68, .0016, .0003); p.cyl("brass", (0, 0, -.003), (0, 0, .007), .011); p.cyl("black", (0, -.05, -.0005), (0, -.05, .003), .010); p.box("redtag", 0, R*.70, -.001, .020, .020, .006, .002); p.box("ivory", 0, R*.70+.005, .0050, .014, .007, .0008, 0)
    p.cyl("glass", (0, 0, .040), (0, 0, .0415), R-.001, seg=56, bev=0); pl = brass(title+" CAR", .15, .026, .017, border=False); p.box("brass", 0, -R-.054, .012, .154, .030, .016, .002); p.art(pl, 0, -R-.039, .0207, .15, .026, "engr"); return finish(p)
def car_indicator_inner(): return indicator("car_indicator_inner", "INNER", "77.4", (("CHART\nLOFT", 10.8), ("LONG\nROOM", 100.8), ("LENS\nROOM", 190.8), ("STORES", 280.8)), 52, None)
def car_indicator_middle(): return indicator("car_indicator_middle", "MIDDLE", "115.4", (("CHART\nLOFT", 23.7), ("HELM", 113.6), ("LENS\nROOM", 203.7), ("LISTENING\nROOM", 293.6)), 250, None)
def call_lever():
    p = Prop("call_lever", "Call lever with its bell: pull [E] and it rings; connect Lever.pressed to the car.", "landing wall, centre 1.2 m up, in place of the built-in call box or beside it")
    p.box("oak", 0, -.19, .009, .17, .40, .018, .004); p.box("brass", 0, -.17, .019, .115, .20, .004, .0015); p.art(brass("CALL\nTHE CAR", .10, .05, .017, border=False), 0, -.138, .0213, .10, .05, "engr"); p.screws([(s*.049, y) for s in (-1, 1) for y in (-.16, .02)], .021, .004, "brass"); p.box("void", 0, -.10, .0212, .012, .105, .0006, 0)
    with p.at(0, .115, .018, rx=90): p.lathe("brass", [(.012, .012), (.030, .016), (.048, .030), (.056, .046), (.058, .048), (.055, .048), (.046, .034), (.026, .021), (0, .020)][:0] or [(0, .0), (.012, 0), (.012, .014), (.057, .014), (.056, .022), (.047, .038), (.028, .050), (.008, .054), (0, .054)], 40); p.ball("nickel", (0, .056, 0), .006)
    p.tube("steel", [(.0, .02, .020), (.045, .035, .026), (.064, .07, .028), (.064, .095, .028)], .003); p.ball("steel", (.064, .10, .030), .009)
    with p.part("Lever", (0, -.05, .022), script="spring.gd", axis=(1, 0, 0), degrees=75.0, ring=Raw('NodePath("../Bell")')): p.cyl("steel", (-.022, 0, 0), (.022, 0, 0), .008); p.cyl("steel", (0, 0, 0), (0, .035, .060), .0055); p.ball("black", (0, .043, .074), .0165)
    p.node("Bell", "AudioStreamPlayer3D", (0, .11, .05), stream=Raw(p.e("AudioStream", "res://assets/shared/audio/sfx/ev_bell_strike.ogg")), volume_db=-16.0, pitch_scale=1.6, max_distance=14.0, unit_size=1.5)
    p.node("Use", "StaticBody3D", (0, 0, .05), script=Raw(p.e("Script", RES+"use.gd")), prompt="Call the car", target=Raw('NodePath("../Lever")')); p.sub.append('[sub_resource type="BoxShape3D" id="u"]\nsize = Vector3(0.17, 0.4, 0.14)\n'); p.nodes.append('[node name="Shape" type="CollisionShape3D" parent="Use"]\nshape = SubResource("u")\n'); return finish(p)
def landing_bench():
    p = Prop("landing_bench", "Waiting bench, 1.1 m, cushioned at one end only, with a hat box under it.", "landing back wall where there is no built-in bench"); W, D, T = 1.10, .36, .45
    for x in (-.42, .42):
        with p.at(x, 0, .18, ry=-90): p.prism("green", [(-.15, 0), (-.11, 0), (-.075, .30), (.075, .30), (.11, 0), (.15, 0), (.13, T-.035), (-.13, T-.035)], -.016, .016); p.prism("green", [(-.13, T-.035), (.13, T-.035), (.15, T-.022), (-.15, T-.022)], -.03, .03)
        p.cyl("steel", (x, .012, .06), (x, .018, .06), .012, seg=6)
    for k in range(5): p.box("oak", 0, T-.022, .035+.0725*k, W, .022, .064, .004)
    p.cyl("steel", (-.42, .16, .18), (.42, .16, .18), .008); p.soft("leather", -.27, T-.002, .18, .50, .055, .34, 5, .15); [p.ball("leather", (-.27+x, T+.050, .18+z), .008, .5) for x in (-.12, .12) for z in (-.06, .06)]
    p.box("brass", .30, T-.014, .3585, .20, .016, .002, .0005); im = brass("77 SECONDS TO THE HELM. SIT DOWN.", .196, .014, .0095, border=False, f="rgn"); p.art(im, .30, T-.006, .3599, .196, .014, "engr")
    with p.at(.14, .0, .19): p.cyl("navy", (0, 0, 0), (0, .15, 0), .135, seg=36); p.cyl("navy", (0, .135, 0), (0, .175, 0), .141, seg=36); p.ring("leather", .1365, .004, (0, .06, 0), w=.02, seg=36); p.tube("leather", [(-.07, .175, 0), (-.04, .20, 0), (.04, .20, 0), (.07, .175, 0)], .006)
    book(p, .36, T, .17, .13, .19, .024, "green", 24, "THE LONG WAY ROUND"); p.col(0, 0, .18, W, T+.03, D); return finish(p)
def umbrella(p, x, y, z, rz=0, rx=0):
    """furled, hanging by its crook from (x,y,z)"""
    with p.at(x, y, z, rz=rz, rx=rx):
        p.tube("mahogv", [(.032, -.055, 0), (.034, -.020, 0), (.020, .006, 0), (0, .012, 0), (-.020, .006, 0), (-.030, -.02, 0), (-.030, -.21, 0)], .0085); p.cyl("brass", (-.030, -.135, 0), (-.030, -.112, 0), .0102)
        th = np.linspace(0, 2*np.pi, 49); G_ = []
        for yy, r in ((-.90, .006), (-.86, .013), (-.60, .026), (-.35, .032), (-.24, .030), (-.18, .020), (-.15, .009)): G_.append(np.stack([-.030+r*(1+.22*np.cos(8*th+yy*9))*np.cos(th), np.full(49, yy), -r*(1+.22*np.cos(8*th+yy*9))*np.sin(th)], 1))
        p.grid("brolly", G_); p.cyl("steel", (-.030, -.97, 0), (-.030, -.89, 0), .004); p.ring("brolly", .0335, .003, (-.030, -.42, 0), w=.016, seg=20); p.ball("brass", (-.030, -.42, .035), .005)
def landing_hook():
    p = Prop("landing_hook", "Hook board with a tweed coat, a long scarf and an umbrella that is labelled for indoor use.", "landing side wall, above the wainscot line; 0.30 m deep"); p.box("oak", 0, 1.66, .010, .74, .10, .020, .004); p.box("brassa", 0, 1.655, .0205, .70, .003, .001, 0)
    for x in (-.24, .06, .28): hook(p, x, 1.712, .020)
    coat(p, -.24, 1.725, .105, "woven", 1.02, .92, "dark", "navy", ph=2.1, sl=.56)
    for k in range(3): p.cyl("leather", (-.222, 1.725-.33-.17*k, .105+.104+.009*k), (-.222, 1.725-.33-.17*k, .105+.116+.009*k), .0115)
    for s, L in ((-1, .66), (1, .80)):
        q = np.linspace(0, 1, 14); p.grid("oat", [[(.06+s*.028+(u-.5)*.085*(.5+.5*min(1, a*3))+.006*math.sin(a*9+s), 1.735-L*a, .082+.010*math.sin(u*9+a*4)+.012*(1-a)) for u in np.linspace(0, 1, 9)] for a in q], two=True); [p.cyl("oat", (.06+s*.028-.038+.0085*i, 1.735-L, .082), (.06+s*.028-.040+.009*i, 1.735-L-.045, .082+.003*(i % 2)), .0016, seg=5) for i in range(10)]
        p.box("navy", .06+s*.028, 1.735-L+.05, .094, .083, .02, .003, .001)
    umbrella(p, .28, 1.752, .088, 3)
    im = new(.095, .052, (214, 202, 172), 3400); d = ImageDraw.Draw(im); text(d, (im.width*.55, im.height*.30), "NOT FOR USE OUTSIDE", font("rgn", .0105*3400)); text(d, (im.width*.55, im.height*.66), "80 m/s", font("hand", .024*3400), PENCIL); d.ellipse([8, im.height/2-9, 26, im.height/2+9], outline=(120, 60, 40), width=5)
    p.rod("cotton", (.256, 1.62, .112), (.30, 1.575, .124), r=.0008, seg=5)
    with p.at(.335, 1.553, .126, rz=-5): p.art(im, 0, 0, 0, .095, .052, back="card")
    return finish(p)
def landing_shelf():
    p = Prop("landing_shelf", "A shelf for a book and a cup, and the cups it has collected.", "landing wall, fixed at 1.12 m"); Y = 1.10; p.box("oak", 0, Y, .085, .52, .022, .17, .004); p.box("oak", 0, Y-.06, .010, .46, .06, .02, .003)
    for s in (-1, 1): p.tube("brass", [(s*.18, Y-.13, .012), (s*.18, Y-.10, .075), (s*.18, Y-.005, .135)], .006); p.cyl("brass", (s*.18, Y-.135, 0), (s*.18, Y-.135, .016), .012); p.rod("brass", (s*.255, Y+.022, .16), (s*.255, Y+.05, .16), r=.004)
    p.rod("brass", (-.255, Y+.048, .16), (.255, Y+.048, .16), r=.004); T = Y+.022
    for x, h, t, m, tt in ((-.235, .19, .026, "navy", "POLAR NIGHT"), (-.206, .175, .032, "redtag", "ECHO & RETURN"), (-.174, .20, .022, "green", "SNOW")):
        p.box(m, x+t/2, T, .078, t-.001, h, .125, .002); im = plate(tt, .011, 3000, (206, 178, 112), {"navy": (26, 32, 48), "redtag": (88, 20, 16), "green": (28, 44, 34)}[m], "serif"); s = min(1, h*.8/im.mw)
        with p.at(x+t/2, T+h*.52, .1412, rz=90): p.art(im, 0, 0, 0, im.mw*s, im.mh*s)
    with p.at(-.135, T, .078, rz=17): p.box("leather", .012, 0, 0, .022, .165, .115, .002)
    cup(p, -.02, T, .085, .037, .075); cup(p, .075, T, .075, .037, .075, mat="white"); cup(p, .075, T+.0755, .075, .037, .075, mat="greenl", coffee=False); cup(p, .165, T, .09, .037, .075, coffee=False, mat="navy")
    im = new(.13, .07, (226, 218, 196), 3000); d = ImageDraw.Draw(im); scribble(d, .008*3000, .005*3000, "Cups go back\nto the Deck.\nThis is the fourth.", .019*3000); 
    with p.at(.215, T+.022, .168, rx=-10, ry=-6): p.art(im, -.01, .036, 0, .11, .06, back="paper")
    return finish(p)
def landing_timetable():
    p = Prop("landing_timetable", "Framed timetable of a railway with one passenger.", "landing wall or a stair, centre 1.55 m up"); W, H_ = .40, .56; k = 2300; im = paper(W, H_, (224, 215, 192), k); d = ImageDraw.Draw(im); w, h = im.size; text(d, (w/2, h*.065), "CARS", font("rg", h*.05)); text(d, (w/2, h*.112), "INNER & MIDDLE LOOPS", font("rg", h*.024)); d.line([(w*.1, h*.14), (w*.9, h*.14)], fill=INK, width=4)
    rows = [("INNER", None), ("Stores to Chart loft", "28 s"), ("Chart loft to Long room", "28 s"), ("Long room to Lens room", "28 s"), ("Lens room to Stores", "28 s"), ("MIDDLE", None), ("Chart loft to Helm", "77 s"), ("Helm to Lens room", "38 s"), ("Lens room to Listening room", "77 s"), ("Listening room to Chart loft", "38 s")] if False else [("INNER", None), ("Stores to Chart loft", "28 s"), ("Lens room to Long room", "28 s"), ("MIDDLE", None), ("Chart loft to Listening room", "38 s"), ("Listening room to Helm", "77 s"), ("Helm to Lens room", "38 s")]; y = .185
    for a, b in rows:
        if b is None: text(d, (w*.1, h*y), a, font("rg", h*.026), (130, 40, 30), "lm"); y += .046; continue
        text(d, (w*.1, h*y), a, font("serif", h*.032), INK, "lm"); text(d, (w*.9, h*y), b, font("serif", h*.032), INK, "rm"); f = font("serif", h*.032); x0 = w*.1+d.textlength(a, font=f)+12; x1 = w*.9-d.textlength(b, font=f)-12; [d.ellipse([q, h*(y+.010), q+3, h*(y+.010)+3], fill=INK) for q in np.arange(x0, x1, 16)]; y += .046
    y += .012; d.line([(w*.1, h*y), (w*.9, h*y)], fill=INK, width=3); y += .04
    for l in ("Cars run when called, and at no other time.", "The car holds four. It has not been tried.", "Passengers who cannot sleep may ride as far", "as they like, in either direction.", "In high wind the car will wait. So should you."): text(d, (w/2, h*y), l, font("ital", h*.027)); y += .041
    d.line([(w*.1, h*(y+.004)), (w*.9, h*(y+.004))], fill=INK, width=3); scribble(d, w*.12, h*(y+.02), "day 96: it came on its own. 03 10.\nEmpty. I thanked it and sent it back.", h*.040)
    p.box("oak", 0, -H_/2-.03, .010, W+.06, H_+.06, .020, .002) if False else None; o = [(-W/2-.03, -H_/2-.03), (W/2+.03, -H_/2-.03), (W/2+.03, H_/2+.03), (-W/2-.03, H_/2+.03)]; i_ = [(-W/2, -H_/2), (W/2, -H_/2), (W/2, H_/2), (-W/2, H_/2)]; p.prism("oak", o, 0, .024, i_); p.box("card", 0, -H_/2, .003, W, H_, .004, 0); p.art(im, 0, 0, .0062, W, H_); p.box("glass", 0, -H_/2, .012, W, H_, .0015, 0); p.screws([(s*(W/2+.015), t*(H_/2+.015)) for s in (-1, 1) for t in (-1, 1)], .024, .005, "brass")
    p.note("Timetable", "CARS\n\nCars run when called, and at no other time.\nThe car holds four. It has not been tried.\nPassengers who cannot sleep may ride as far as they like, in either direction.\nIn high wind the car will wait. So should you.\n\n(pencil) Day 96: it came on its own. 03 10. Empty. I thanked it and sent it back.", 0, 0, .02, W, H_, .05); return finish(p)
from weather import coat
if __name__ == "__main__": run([plates, car_indicator_inner, car_indicator_middle, call_lever, landing_bench, landing_hook, landing_shelf, landing_timetable])
