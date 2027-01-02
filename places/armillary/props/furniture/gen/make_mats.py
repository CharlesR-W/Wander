"""Writes the group's own materials: a worn-leather and a worn-wood shader driven by the vertex colours fkit paints,
green, oxblood and saddle leathers, fabrics and papers. Textures come from the palette."""
import pathlib, numpy as np
from PIL import Image
G = pathlib.Path(__file__).resolve().parents[1]; M = G / "materials"; A = G.parents[1]; PAL = "res://places/armillary/materials/tex/"; FR = "res://places/armillary/props/furniture/"
(M / "leather_worn.gdshader").write_text("""shader_type spatial;
render_mode cull_disabled, diffuse_burley;
// Leather with UVs in metres. COLOR.r below 1 = worn: the dye rubbed back to tan, smoother, broken up by the grain.
uniform sampler2D grain : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D bump : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 dye : source_color = vec3(0.1, 0.2, 0.15);
uniform vec3 hide : source_color = vec3(0.45, 0.33, 0.2);
uniform float tile = 0.3;
uniform float rough = 0.5;
uniform float depth = 0.5;
void fragment() {
	float g = texture(grain, UV / tile).g;
	float b = texture(grain, UV / (tile * 3.7) + 0.37).g;
	float w = 1.0 - COLOR.r;
	float worn = clamp(w * 1.15 + (g - 0.5) * 0.3 * smoothstep(0.02, 0.5, w), 0.0, 1.0);
	ALBEDO = mix(dye * (0.80 + 0.25 * g + 0.25 * b), hide * (0.85 + 0.22 * g), worn * 0.62);
	ROUGHNESS = mix(rough, rough * 0.78, worn) + (g - 0.5) * 0.12;
	SPECULAR = 0.45;
	NORMAL_MAP = texture(bump, UV / tile).rgb;
	NORMAL_MAP_DEPTH = depth;
}
""")
(M / "wood_worn.gdshader").write_text("""shader_type spatial;
render_mode diffuse_burley;
// Furniture wood, UVs in metres with the grain along U. COLOR.r below 1 = rubbed: polish gone pale on edges, silky where hands go.
uniform sampler2D albedo : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D bump : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D rough_tex : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec2 scale = vec2(0.77);
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 pale : source_color = vec3(0.55, 0.40, 0.25);
uniform float keep = 0.0;       // paint: how much of the wood picture shows through
uniform float rough = 0.8;
uniform float depth = 0.35;
void fragment() {
	vec2 uv = UV * scale;
	vec3 c = texture(albedo, uv).rgb;
	float g = dot(c, vec3(0.5, 0.35, 0.15));
	float n = texture(albedo, uv * vec2(3.1, 2.3) + 0.21).g;
	float w = 1.0 - COLOR.r;
	float worn = smoothstep(0.25, 0.95, w * 1.1 + (n - 0.15) * 1.2 * step(0.01, w));
	vec3 base = mix(c * tint, tint * (0.9 + g * 0.5), keep);
	ALBEDO = mix(base, pale * (0.55 + g * 2.2), worn * 0.6);
	ROUGHNESS = texture(rough_tex, uv).g * mix(rough, rough * 0.8, worn);
	SPECULAR = 0.5;
	NORMAL_MAP = texture(bump, uv).rgb;
	NORMAL_MAP_DEPTH = depth;
}
""")
def col(c): return f"Color({', '.join(map(str, c))}, 1)"
def shader(name, sh, tex, **k):
    e = [f'[ext_resource type="Shader" path="{sh}" id="s"]']; b = []
    for i, (u, p) in enumerate(tex.items()): e.append(f'[ext_resource type="Texture2D" path="{p}" id="t{i}"]'); b.append(f'shader_parameter/{u} = ExtResource("t{i}")')
    b += [f"shader_parameter/{u} = " + (col(v) if isinstance(v, tuple) and len(v) == 3 else f"Vector2({v[0]}, {v[1]})" if isinstance(v, tuple) else str(v)) for u, v in k.items()]
    (M / f"{name}.tres").write_text("[gd_resource type=\"ShaderMaterial\" format=3]\n\n" + "\n".join(e) + '\n\n[resource]\nshader = ExtResource("s")\n' + "\n".join(b) + "\n")
def std(name, color=(1, 1, 1), tex=None, rough=.9, metal=0., spec=.5, scale=None, extra=""):
    (M / f"{name}.tres").write_text('[gd_resource type="StandardMaterial3D" format=3]\n\n' + (f'[ext_resource type="Texture2D" path="{tex}" id="a"]\n\n' if tex else "") + f"[resource]\ntexture_filter = 5\nalbedo_color = {col(color)}\nroughness = {rough}\nmetallic = {metal}\nmetallic_specular = {spec}\n" + ('albedo_texture = ExtResource("a")\n' if tex else "") + (f"uv1_scale = Vector3({scale[0]}, {scale[1]}, 1)\n" if scale else "") + extra)
g = Image.open(A / "materials/tex/leather_diff.jpg").convert("L"); a = np.asarray(g, float); a = (a - a.mean()) / (a.std() * 5) + .5; Image.fromarray((np.clip(a, .05, 1) * 255).astype("uint8")).save(G / "tex/grain.jpg", quality=90)
L = dict(grain=FR + "tex/grain.jpg", bump="res://assets/shared/materials/furniture_leather_nor.jpg")
W = FR + "materials/leather_worn.gdshader"
shader("lgreen", W, L, dye=(.10, .175, .14), hide=(.33, .31, .21), rough=.5, depth=.4, tile=.17)
shader("lox", W, L, dye=(.20, .085, .062), hide=(.42, .27, .18), rough=.48, depth=.4, tile=.17)
shader("ltan", W, L, dye=(.33, .215, .135), hide=(.47, .36, .25), rough=.55, depth=.4, tile=.17)
shader("ltop", W, L, dye=(.12, .225, .175), hide=(.34, .36, .24), rough=.6, depth=.25, tile=.22)
O = dict(albedo=PAL + "joinery_h_diff.jpg", bump=PAL + "joinery_h_nor.jpg", rough_tex=PAL + "joinery_h_rough.jpg"); MH = dict(O, albedo=PAL + "mahogany_h_diff.jpg"); WW = FR + "materials/wood_worn.gdshader"
shader("oak", WW, O, scale=(.77, .77), pale=(.58, .43, .28), rough=.8, depth=.35)
shader("mah", WW, MH, scale=(1.54, 1.54), pale=(.50, .29, .18), rough=.5, depth=.12)
shader("ogreen", WW, O, scale=(.77, .77), tint=(.34, .41, .36), pale=(.52, .42, .30), keep=1.0, rough=.72, depth=.3)
shader("ocream", WW, O, scale=(.77, .77), tint=(.76, .72, .62), pale=(.52, .42, .30), keep=1.0, rough=.7, depth=.3)
std("oakend", (.30, .20, .13), rough=.8); std("brassd", (.66, .54, .34), rough=.36, metal=.72); std("gilt", (.62, .48, .24), rough=.45, metal=.55)
std("parchb", (.50, .42, .28), rough=.95, spec=.2, extra="cull_mode = 2\n")
std("card", (.80, .75, .63), rough=.95, spec=.2, extra="cull_mode = 2\n"); std("tapered", (.45, .14, .12), rough=.9); std("chartroll", (.70, .65, .54), tex=None, rough=.95, spec=.2, extra="cull_mode = 2\n"); std("water", (.8, .88, .86), rough=.05, extra="transparency = 1\nalbedo_color = Color(0.75, 0.85, 0.82, 0.22)\n")
std("brew", (.10, .035, .012), rough=.06); std("porcelain", (.84, .83, .78), rough=.2); std("bluering", (.16, .24, .36), rough=.25); std("dark_in", (.03, .028, .025), rough=1, spec=.1)
std("parch", (.93, .84, .66), rough=.95, spec=.1, extra="cull_mode = 2\nemission_enabled = true\nemission = Color(1, 0.72, 0.42, 1)\nemission_energy_multiplier = 0.55\nbacklight_enabled = true\nbacklight = Color(0.5, 0.36, 0.2, 1)\n")
std("tube_lit", (1, .9, .75), rough=1, extra="emission_enabled = true\nemission = Color(1, 0.82, 0.6, 1)\nemission_energy_multiplier = 2.6\n")
CL = "res://places/armillary/props/rest/materials/cloth.gdshader"
def cloth(n, t, tile=.2, depth=.8, nap=.25): shader(n, CL, dict(weave=PAL + "wool_grey.jpg", weave_normal="res://assets/library/textures/Fabric034/Fabric034_1K-JPG_NormalGL.jpg"), pattern_size=(1, 1), weave_tile=tile, weave_depth=depth, tint=t, back_tint=tuple(x * .8 for x in t), nap=nap, rough=.95)
cloth("w_coat", (.125, .135, .165), .16, .7); cloth("w_lining", (.30, .12, .10), .05, .15, .06); cloth("w_hat", (.19, .17, .14), .09, .25, .3); cloth("w_moss", (.19, .21, .155)); cloth("w_scarf", (.30, .13, .10), .12, .9); cloth("w_linen", (.78, .75, .67), .06, .2, .05); cloth("w_grey", (.34, .35, .34), .2)
print(len(list(M.glob('*.tres'))), "materials")
