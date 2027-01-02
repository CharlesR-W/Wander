"""Second swatch wall and a probe-less table for the "more" palette set. Rewrites everything below the MORE marker in
place.tscn, so hand edits belong above it.  python3 places/arm-mat/bench_more.py"""
import pathlib, re
P = pathlib.Path(__file__).parent / "place.tscn"; MARK = "; ---- MORE (bench_more.py) ----\n"
s = P.read_text().split(MARK)[0]
s = re.sub(r'\[ext_resource [^\n]*id="m_[^\n]*\n', "", s).rstrip() + "\n\n"
s = re.sub(r"\[sub_resource type=\"QuadMesh\" id=\"q_\d+\"\]\nsize = [^\n]*\n\n", "", s)
M = "res://places/armillary/materials/"; ext = {}; out = []
def mt(n): ext[n] = f'[ext_resource type="Material" path="{M}{n}.tres" id="m_{n}"]\n'; return f'ExtResource("m_{n}")'
def v(t): return "Vector3(%g, %g, %g)" % tuple(t)
cnt = {}
def node(name, typ, pos, parent=".", **k):
    c = cnt[name] = cnt.get(name, 0) + 1; name += str(c) if c > 1 else ""
    o = f'[node name="{name}" type="{typ}" parent="{parent}"]\nposition = {v(pos)}\n' if typ else f'[node name="{name}" parent="{parent}" instance=ExtResource("{k.pop("scene")}")]\nposition = {v(pos)}\n'
    out.append(o + "".join(f"{a} = {b}\n" for a, b in k.items()) + "\n"); return name
def box(n, p, sz, m, **k): node(n, "CSGBox3D", p, size=v(sz), material=mt(m), **k)
def ball(n, p, r, m): node(n, "CSGSphere3D", p, radius=r, radial_segments=48, rings=28, material=mt(m))
def cyl(n, p, r, h, m, **k): node(n, "CSGCylinder3D", p, radius=r, height=h, sides=40, material=mt(m), **k)
def spin(n, p, pts, m): node(n, "CSGPolygon3D", p, polygon="PackedVector2Array(" + ", ".join(f"{a:g}, {b:g}" for a, b in pts) + ")", mode=1, spin_degrees=360.0, spin_sides=40, smooth_faces="true", material=mt(m))
def bottle(p, m, k=1.0):
    o = [(.0, 0), (.036, 0), (.04, .008), (.04, .12), (.034, .145), (.016, .165), (.014, .2), (.018, .203), (.018, .212), (0.0, .212)]
    spin("Bottle", p, [(a * k, b * k) for a, b in o], m)
def quad(n, p, sz, m, rot=(0, 0, 0)):
    i = f"q_{len(subs)}"; subs.append(f'[sub_resource type="QuadMesh" id="{i}"]\nsize = Vector2({sz[0]}, {sz[1]})\n\n')
    node(n, "MeshInstance3D", p, rotation_degrees=v(rot), mesh=f'SubResource("{i}")', material_override=mt(m))
def text(n, p, t, px, size=32, rot=(0, 0, 0), col="Color(1, 1, 1, 1)", outl=8):
    node(n, "Label3D", p, rotation_degrees=v(rot), text='"' + t + '"', pixel_size=px, font_size=size, outline_size=outl, modulate=col, shaded="false" if outl else "true")
def shot(n, p, a, fov=60): node(n, "Marker3D", p, script='ExtResource("x0")', aim="true", aim_at=v(a), fov=fov)
subs = []

# ---- the wall: pendants at their normal energy, a probe, eleven to a row
X, D = 34.0, 2.5
node("SwbRoom", "Node3D", (X, 0, 0), script='ExtResource("x1")', size=v((9.4, 3.0, 5)), thickness=.15, floor_material='ExtResource("x6")', wall_material='ExtResource("x4")', ceiling_material='ExtResource("x4")')
rows = [["glass_ware", "glass_thin", "glass_lens", "mirror", "brass_aged", "*brass", "copper", "iron_black", "ceramic_black", "rubber", "tape_brown"],
        ["cotton_white", "canvas", "jute", "cloth_woven", "cloth_speaker", "leather_polished", "varnish_violin", "paper_aged", "*paper", "card_dark", "enamel_white"],
        ["oak_uv", "deal_uv", "deal_h", "deal_v", "mahogany_uv", "mahogany_h", "mahogany_v", "enamel_green_light", "*enamel_green", "enamel_cream_dim", "*enamel_cream"]]
for r, row in enumerate(rows):
    y = 2.3 - r * .78
    for c, n in enumerate(row):
        m = n.lstrip("*"); x = X + (c - 5) * .82
        if m == "glass_ware": box("SwbBack", (x, y, -D + .02), (.6, .6, .03), "card_dark"); bottle((x - .13, y - .28, -D + .2), m, 2.3); ball("Swb", (x + .15, y - .12, -D + .2), .12, m)
        elif m.startswith("glass"): box("SwbBack", (x - .15, y, -D + .02), (.3, .6, .03), "card_dark"); box("Swb", (x, y, -D + .1), (.58, .58, .006), m); ball("Swb", (x + .12, y - .12, -D + .24), .12, m)
        else:
            if m.endswith("_uv"): quad("SwbPlate", (x, y, -D + .03), (.64, .64), m)
            else: box("SwbPlate", (x, y, -D + .02), (.64, .64, .04), m)
            ball("Swb", (x + .12, y - .12, -D + .22), .15, m)
        text("SwbT", (x, y - .365, -D + .2), m + (" (old)" if n[0] == "*" else ""), .0015)
for i, x in enumerate((-3.1, 0, 3.1)): node("SwbLamp", None, (X + x, 3.0, -.5), scene="x29", drop=.35, energy=3.4)
node("SwbFill", "OmniLight3D", (X, 1.6, 1.8), light_color="Color(1, 0.9, 0.8, 1)", light_energy=.7, omni_range=8.0, omni_attenuation=.5)
node("SwbProbe", "ReflectionProbe", (X, 1.5, .2), size=v((9.8, 3.2, 5.8)), box_projection="true", interior="true", ambient_mode=0, blend_distance=.05)
shot("ShotSwatchesMore", (X, 1.5, 1.8), (X, 1.48, -2.5), 66)
for i, x in enumerate((-3.0, 0, 3.0)): shot("ShotMore" + "ABC"[i], (X + x, 1.5, -.35), (X + x, 1.48, -2.5), 62)

# the _local copies, tilted, on the wall behind you
LOC = ["brass_aged", "copper", "deal_v", "deal_h", "mahogany_v", "mahogany_h", "cotton_white", "canvas", "cloth_woven", "jute", "cloth_speaker", "enamel_green_light", "enamel_cream_dim", "paper_aged", "card_dark", "leather_polished", "varnish_violin"]
for i, n in enumerate(LOC):
    x, y = X + 3.6 - (i % 9) * .9, 1.95 - i // 9 * .85
    box("SwbLoc", (x, y, D - .2), (.5, .5, .2), n + "_local", rotation_degrees=v((0, 20, 25)))
    text("SwbLocT", (x, y - .4, D - .25), n + "_local", .0012, rot=(0, 180, 0))
shot("ShotLocal", (X, 1.6, -1.6), (X, 1.5, 2.5), 62)

# ---- the table: a corner of a real room, desk lamp and one pendant, NO ReflectionProbe
X, Z = 48.0, -1.2
node("TabRoom", "Node3D", (X, 0, 0), script='ExtResource("x1")', size=v((5, 2.8, 4)), thickness=.15, floor_material='ExtResource("x6")', wall_material='ExtResource("x4")', ceiling_material='ExtResource("x4")')
box("TabTop", (X, .73, Z), (2.4, .04, .85), "oak_joinery_h"); box("TabFront", (X, .36, Z), (2.2, .7, .7), "steel_greygreen")
T = .75
node("TabDesk", None, (X + .1, T, Z - .1), scene="x30", rotation_degrees=v((0, 180, 0)))
node("TabPendant", None, (X - .3, 2.8, .1), scene="x29", drop=.8)
for i, (m, dx) in enumerate((("glass_ware", 0), ("glass_ware", .1))): bottle((X - 1.05 + dx, T, Z - .2 + i * .1), m, 1 + .15 * i)
box("TabCaseBack", (X - .68, T + .1, Z - .3), (.22, .2, .01), "card_dark"); box("TabCaseGlass", (X - .68, T + .1, Z - .14), (.22, .2, .004), "glass_thin"); box("TabCaseBase", (X - .68, T + .008, Z - .22), (.24, .016, .18), "mahogany_h"); cyl("TabCaseIn", (X - .68, T + .06, Z - .22), .03, .09, "brass_aged")
for m, dx in (("brass", -.42), ("brass_aged", -.3)):
    cyl("TabStem", (X + dx, T + .1, Z - .22), .012, .18, m); cyl("TabFoot", (X + dx, T + .012, Z - .22), .045, .024, m); ball("TabKnob", (X + dx, T + .21, Z - .22), .03, m)
spin("TabFunnel", (X - .2, T, Z + .2), [(0.0, 0), (.02, 0), (.03, .05), (.06, .12), (.055, .12), (0.0, .05)], "copper"); cyl("TabIron", (X - .4, T + .02, Z + .18), .07, .04, "iron_black")
for px, m in ((.16, "paper"), (.42, "paper_aged")):
    box("TabSheet", (X + px, T + .002, Z + .17), (.21, .003, .29), m)
    text("TabHand", (X + px, T + .005, Z + .17), "21.45  Still watching.\\nWind backing, glass low.\\nThe lemon tree has\\nfour. Coffee, then\\nthe third loop again.\\nHeading 031.", .0006, 32, (-90, 0, 0), "Color(0.09, 0.1, 0.16, 1)", 0)
box("TabPanel", (X + .52, T + .15, Z - .32), (.3, .3, .03), "enamel_cream_dim"); text("TabLbl", (X + .52, T + .2, Z - .3), "LOOP CURRENT\\n0   10   20   30", .0006, 32, (0, 0, 0), "Color(0.06, 0.06, 0.06, 1)", 0); box("TabPanelOld", (X + .85, T + .15, Z - .32), (.3, .3, .03), "enamel_cream"); text("TabLbl", (X + .85, T + .2, Z - .3), "LOOP CURRENT\\n0   10   20   30", .0006, 32, (0, 0, 0), "Color(0.06, 0.06, 0.06, 1)", 0)
spin("TabMug", (X + .68, T, Z + .1), [(0.0, 0), (.038, 0), (.042, .01), (.042, .085), (.038, .085), (.036, .01), (0.0, .01)], "enamel_white"); ball("TabCer", (X + .8, T + .03, Z + .2), .03, "ceramic_black"); cyl("TabReel", (X + .95, T + .01, Z + .12), .07, .012, "tape_brown"); cyl("TabHub", (X + .95, T + .012, Z + .12), .025, .014, "enamel_white")
box("TabCase", (X + 1.05, T + .05, Z - .15), (.16, .1, .24), "leather_polished"); ball("TabVarn", (X + .62, T + .035, Z + .28), .035, "varnish_violin"); cyl("TabHose", (X + .97, T + .012, Z + .33), .012, .3, "rubber", rotation_degrees=v((0, 30, 90)))
for i, m in enumerate(("cotton_white", "canvas", "jute", "cloth_woven")):
    box("TabFold", (X - .98 + i * .02, T + .012 + .022 * (3 - i), Z + .22), (.26, .02, .2 + .0 * i), ("jute", "canvas", "cloth_woven", "cotton_white")[3 - i])
for dx, m in ((-2.0, "enamel_green"), (-1.62, "enamel_green_light"), (1.62, "enamel_green_light"), (2.0, "enamel_green")): box("TabCab", (X + dx, .7, -1.75), (.34, 1.4, .4), m)
box("TabSpk", (X - 1.81, 1.72, -1.8), (.72, .6, .3), "mahogany_v"); box("TabSpkCloth", (X - 1.81, 1.72, -1.648), (.58, .46, .01), "cloth_speaker")
quad("TabPlank", (X + 1.81, 1.72, -1.98), (.72, .6), "deal_uv"); quad("TabPlank", (X + 1.1, 1.72, -1.98), (.6, .6), "oak_uv")
shot("ShotTable", (X, 1.62, .55), (X, .95, -1.6), 62)
shot("ShotTableL", (X - .75, 1.4, -.25), (X - .68, .8, -1.3), 60)
shot("ShotTableR", (X + .5, 1.4, -.25), (X + .55, .8, -1.25), 60)
shot("ShotCabinets", (X - .9, 1.55, .3), (X - 1.85, 1.1, -1.75), 60)

h = s.index("\n\n", s.rindex("[ext_resource")) + 1
s = s[:h] + "".join(ext.values()) + "\n" + "".join(subs) + s[h:].lstrip("\n")
P.write_text(s.rstrip() + "\n\n" + MARK + "".join(out))
