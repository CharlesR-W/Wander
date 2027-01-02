"""Materials the palette lacks -> ../mats/*.tres"""
import pathlib
H = pathlib.Path(__file__).resolve().parent.parent; RES = "res://places/armillary/props/personal/"; T = "res://assets/library/textures/"
def tri(n, col, rough=.9, metal=0, spec=.4, normal=None, ns=.6, sc=4, tex=None, extra=""):
    e = []; b = f"albedo_color = Color({col[0]}, {col[1]}, {col[2]}, 1)\nroughness = {rough}\nmetallic = {metal}\nmetallic_specular = {spec}\n"
    if normal or tex: b += f"uv1_triplanar = true\nuv1_scale = Vector3({sc}, {sc}, {sc})\ntexture_filter = 5\n"
    if normal: e.append(f'[ext_resource type="Texture2D" path="{normal}" id="n"]'); b += f'normal_enabled = true\nnormal_scale = {ns}\nnormal_texture = ExtResource("n")\n'
    if tex: e.append(f'[ext_resource type="Texture2D" path="{tex}" id="t"]'); b += 'albedo_texture = ExtResource("t")\n'
    (H/f"mats/{n}.tres").write_text("[gd_resource type=\"StandardMaterial3D\" format=3]\n\n"+"\n".join(e)+"\n\n[resource]\n"+b+extra)
FAB = T+"Fabric034/Fabric034_1K-JPG_NormalGL.jpg"; OAK = "res://places/armillary/materials/tex/"
tri("cotton", (.83, .83, .80), .92, normal=FAB, ns=.25, sc=7, extra="cull_mode = 2\n")
tri("cotton_dark", (.50, .50, .50), .95); tri("boxwood", (.74, .55, .31), .42); tri("ebony", (.075, .055, .045), .34); tri("walnut", (.21, .115, .06), .4)
tri("varnish", (.23, .075, .022), .22, spec=.6); tri("leaf", (.075, .19, .045), .42, spec=.5, extra="cull_mode = 2\nbacklight_enabled = true\nbacklight = Color(0.1, 0.2, 0.03, 1)\n")
tri("leaf_young", (.20, .34, .07), .5, extra="cull_mode = 2\nbacklight_enabled = true\nbacklight = Color(0.15, 0.25, 0.04, 1)\n"); tri("leaf_dry", (.42, .31, .10), .7, extra="cull_mode = 2\n")
tri("bark", (.27, .21, .14), .9); tri("soil", (.085, .055, .035), 1); tri("terracotta", (.52, .25, .14), .85)
tri("shoe", (.085, .042, .025), .24, spec=.7, extra="cull_mode = 2\nclearcoat_enabled = true\nclearcoat = 0.8\nclearcoat_roughness = 0.08\n"); tri("sole", (.13, .08, .045), .6); tri("lace", (.03, .02, .02), .9)
tri("oilskin", (.53, .40, .11), .38, normal=FAB, ns=.15, sc=3, extra="cull_mode = 2\n"); tri("rubber", (.03, .03, .032), .6)
tri("silk", (.13, .04, .055), .45, normal=FAB, ns=.3, sc=9, extra="cull_mode = 2\n"); tri("red_wool", (.55, .05, .035), 1)
tri("card", (.60, .50, .35), .9); tri("horn", (.10, .055, .03), .3); tri("string", (.72, .64, .47), .9); tri("porcelain", (.86, .85, .80), .18, spec=.6)
tri("water", (.55, .62, .62), .04, spec=.6, extra="transparency = 1\nalbedo_color = Color(0.55, 0.62, 0.62, 0.35)\n"); tri("mirror", (.62, .64, .63), .12, metal=.5, spec=.9)
tri("lens", (.02, .035, .04), .06, spec=.9); tri("glass", (.8, .9, .88), .05, spec=.7, extra="transparency = 1\nalbedo_color = Color(0.8, 0.9, 0.88, 0.13)\n")
tri("bulb", (1, .9, .75), .4, extra="emission_enabled = true\nemission = Color(1, 0.84, 0.62, 1)\nemission_energy_multiplier = 3.0\n")
tri("stone_a", (.16, .17, .18), .8); tri("stone_b", (.38, .30, .25), .85); tri("stone_c", (.45, .45, .42), .8); tri("stone_d", (.14, .20, .17), .7); tri("stone_e", (.30, .14, .11), .85)
tri("pencil_a", (.50, .07, .05), .4); tri("pencil_b", (.55, .38, .05), .4); tri("pencil_c", (.06, .17, .11), .4); tri("graphite", (.06, .06, .065), .5)
for p in sorted((H/"art").glob("*.png")):
    gl = p.stem in ("record",); r = .35 if gl else .88
    (H/f"mats/t_{p.stem}.tres").write_text(f'''[gd_resource type="StandardMaterial3D" format=3]

[ext_resource type="Texture2D" path="{RES}art/{p.name}" id="t"]

[resource]
albedo_texture = ExtResource("t")
albedo_color = Color({"1, 1, 1" if gl else "0.86, 0.86, 0.86"}, 1)
roughness = {r}
metallic_specular = {.5 if gl else .25}
texture_filter = 5
{"cull_mode = 2" if p.stem in ("rug",) else ""}
''')
