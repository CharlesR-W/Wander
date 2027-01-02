"""Extra materials, shaders and scripts for the instruments (the palette is in ../../materials). Run before the props."""
import numpy as np
from PIL import Image
from kit import H, RES, imp, ROOT
M = H/"materials"; L = ROOT/"assets/library/textures"
def std(name, note, **k):
    ex = ""; body = ""
    for i, (a, v) in enumerate(k.items()):
        if isinstance(v, str) and v.startswith("res://"): ex += f'[ext_resource type="Texture2D" path="{v}" id="x{i}"]\n'; v = f'ExtResource("x{i}")'
        elif isinstance(v, tuple): v = (f"Color({v[0]}, {v[1]}, {v[2]}, {v[3] if len(v) > 3 else 1})" if "color" in a or a == "emission" else f"Vector3({v[0]}, {v[1]}, {v[2]})")
        elif isinstance(v, bool): v = str(v).lower()
        body += f"{a} = {v}\n"
    (M/f"{name}.tres").write_text(f'[gd_resource type="StandardMaterial3D" format=3]\n; {note}\n\n{ex}\n[resource]\n{body}')
def tint(src, out, mean, sat=.8, size=1024, rot=False, con=1.0):
    a = np.asarray(Image.open(src).convert("RGB").resize((size, size), Image.LANCZOS)).astype(float)/255; g = a.mean(2, keepdims=True); a = g+(a-g)*sat; m = a.mean((0, 1)); a = (a/m-1)*con+1; a = np.clip(a*np.array(mean), 0, 1)
    im = Image.fromarray((a*255).astype("uint8")); im = im.transpose(Image.ROTATE_90) if rot else im; im.save(M/out, quality=93); imp(M/out)
rw = next((L/"rosewood_veneer_02").glob("*diff*.jpg"))
tint(rw, "mahog_v.jpg", (.20, .105, .062), .7, con=1.1); tint(rw, "mahog_h.jpg", (.20, .105, .062), .7, rot=True, con=1.1)
for n, t in (("mahog", "mahog_h"), ("mahogv", "mahog_v")): std(n, "French-polished mahogany, local triplanar", albedo_texture=RES+f"materials/{t}.jpg", roughness=.32, metallic_specular=.5, uv1_triplanar=True, uv1_scale=(1.6, 1.6, 1.6), texture_filter=5)
y = np.arange(256)/256*8*2*np.pi; c = .55+.45*np.abs(np.sin(y/2)); w = np.repeat((c[:, None, None]*np.array([.17, .29, .19])*255*1.15), 256, 1); w *= np.random.default_rng(1).normal(1, .04, w.shape[:2])[..., None]
Image.fromarray(np.clip(w, 0, 255).astype("uint8")).save(M/"wire.png"); imp(M/"wire.png")
std("wire", "silk-covered winding; UV in metres, 8 turns per 12 mm across v", albedo_texture=RES+"materials/wire.png", roughness=.55, metallic_specular=.4, uv1_scale=(83.3, 83.3, 1), texture_filter=5)
std("glass", "thin case and dial glass", transparency=1, albedo_color=(.75, .85, .82, .04), roughness=.05, metallic_specular=.6, cull_mode=2)
std("amberg", "brown bottle glass", albedo_color=(.07, .028, .008), roughness=.08, metallic_specular=.7)
std("lens", "coated optical glass", albedo_color=(.02, .025, .05), roughness=.04, metallic=.55, metallic_specular=.9, clearcoat_enabled=True, clearcoat=1.0, clearcoat_roughness=.02)
std("mirror", "silvered glass", albedo_color=(.8, .82, .82), roughness=.05, metallic=1.0)
std("void", "inside of cabinets, slots and horn throats", albedo_color=(.008, .008, .008), roughness=1.0, metallic_specular=.0)
std("nickel", "satin nickel", albedo_color=(.62, .61, .58), roughness=.3, metallic=.9)
std("rubber", "", albedo_color=(.03, .03, .03), roughness=.85, metallic_specular=.25)
std("cotton", "woven cord, white cotton", albedo_color=(.62, .58, .5), roughness=.95, metallic_specular=.1)
std("warm", "lit opal glass, tungsten", albedo_color=(1, .9, .75), emission_enabled=True, emission=(1, .82, .6), emission_energy_multiplier=1.6)
std("amber", "small jewel lamp", albedo_color=(.6, .25, .05), roughness=.1, emission_enabled=True, emission=(1, .5, .16), emission_energy_multiplier=1.5)
std("red", "ruby safelight glass", albedo_color=(.5, .01, .01), roughness=.15, emission_enabled=True, emission=(1, .03, .008), emission_energy_multiplier=.85)
st = L/"Concrete048/Concrete048_2K-JPG_Color.jpg"; st = st if st.exists() else next((L/"Concrete048").glob("*Color*"))
tint(st, "stone.jpg", (.52, .49, .43), .5, con=1.3); std("stone", "pale non-magnetic sandstone", albedo_texture=RES+"materials/stone.jpg", roughness=.9, metallic_specular=.2, uv1_triplanar=True, uv1_scale=(1, 1, 1), texture_filter=5)
std("tape", "recording tape", albedo_color=(.085, .05, .036), roughness=.35, metallic_specular=.4)
std("cloth", "loudspeaker cloth", albedo_texture="res://places/armillary/materials/tex/wool_grey.jpg", albedo_color=(.50, .44, .32), roughness=1.0, metallic_specular=.1, uv1_triplanar=True, uv1_scale=(5, 5, 5), texture_filter=5)
def sh(name, code, **p):
    (M/f"{name}.gdshader").write_text(code)
def smat(name, shader, tex=None, **p):
    ex = f'[ext_resource type="Shader" path="{RES}materials/{shader}.gdshader" id="s"]\n'+(f'[ext_resource type="Texture2D" path="{RES}{tex}" id="t"]\n' if tex else "")
    (M/f"{name}.tres").write_text(f'[gd_resource type="ShaderMaterial" format=3]\n\n{ex}\n[resource]\nshader = ExtResource("s")\n'+('shader_parameter/roll = ExtResource("t")\n' if tex else "")+"".join(f"shader_parameter/{k} = {v}\n" for k, v in p.items()))
(M/"trace.gdshaderinc").write_text("""// One pen's position, -1..1, as a function of s = metres of paper that have passed. Paper and pen both call it,
// so the ink always starts exactly under the nib.
float trace(float s, float ch) {
	float a = .35*sin(s*(23.0+ch*7.0)+ch*2.1) + .18*sin(s*(61.0+ch*13.0)) + .05*sin(s*(310.0+ch*40.0))*(.5+.5*sin(s*9.0+ch));
	float q = fract(s/(.9+ch*.13)+ch*.37)-.5;                       // now and then a strike: a kick that rings down
	a += step(0.0,q)*exp(-q*26.0)*sin(q*420.0)*.75;
	return clamp(a,-.98,.98);
}
""")
sh("strip", """shader_type spatial;
// Running strip chart. UV is metres (u across from the left edge, v along; paper runs toward +v, pens at v = pen_v).
#include "trace.gdshaderinc"
uniform float speed = .004; uniform float pen_v = .1; uniform float width = .3; uniform float pens = 3.0; uniform float start = 40.0;
float ln(float d, float w) { float f = fwidth(d); return 1.0-smoothstep(w, w+max(f,1e-5)*1.2, abs(d)); }
void fragment() {
	float s = start + TIME*speed; float y = UV.y-pen_v; float at = s-y;      // the paper under here passed the nib at `at`
	vec3 c = vec3(.80,.775,.70);
	float g = fract(at/.005)*.005, m = fract(at/.05)*.05; float gx = fract(UV.x/.005)*.005;
	float fade = clamp(1.5-fwidth(UV.y)/.002,0.0,1.0);
	c = mix(c, vec3(.47,.60,.52), .35*fade*max(ln(min(g,.005-g),.0001), ln(min(gx,.005-gx),.0001)));
	c = mix(c, vec3(.36,.52,.44), .6*ln(min(m,.05-m),.00018));
	if (y > 0.0) for (float i=0.0;i<pens;i++) {
		float w = width/pens, cx = (i+.5)*w; float x = cx+trace(at,i)*w*.42;
		float sl = (trace(at+.0006,i)-trace(at-.0006,i))*w*.42/.0012;
		c = mix(c, i==1.0?vec3(.45,.06,.05):vec3(.04,.05,.13), .92*ln((UV.x-x)/sqrt(1.0+sl*sl),.00035));
	}
	ALBEDO = c*c; ROUGHNESS = .85; SPECULAR = .2;
}
"""); smat("strip", "strip")
sh("pen", """shader_type spatial;
// Pen arm: pivots at its own origin, nib at `reach` along -Z or wherever the mesh is longest; swings x by the trace.
#include "trace.gdshaderinc"
uniform float speed = .004; uniform float start = 40.0; uniform float ch = 0.0; uniform float swing = .042; uniform float reach = .16;
void vertex() { VERTEX.x += trace(start+TIME*speed, ch)*swing*length(VERTEX.yz)/reach; }
void fragment() { ALBEDO = vec3(.45,.44,.42); METALLIC = .8; ROUGHNESS = .35; }
""")
for i in range(3): smat(f"pen{i}", "pen", ch=float(i))
sh("spot", """shader_type spatial;
// Galvanometer scale: paper scale (UV 0..1) lit by the lamp image, with the hairline that the mirror throws on it.
uniform sampler2D roll : source_color, filter_linear_mipmap_anisotropic;
void fragment() {
	float t = TIME; float x = .5+.10*sin(t*.31)+.05*sin(t*.83+1.0)+.02*sin(t*2.9)+.12*exp(-fract(t/17.0)*9.0)*sin(t*6.0);
	vec3 c = texture(roll,UV).rgb; float d = (UV.x-x)*.6;
	float w = smoothstep(.022,.016,abs(d)); w *= 1.0-.9*smoothstep(.0012,.0006,abs(d));
	ALBEDO = c; EMISSION = c*w*vec3(1.0,.86,.62)*1.5 + c*vec3(1.0,.8,.55)*.05; ROUGHNESS=.7; SPECULAR=.2;
}
"""); smat("spot", "spot", "art/galvo_scale.png")
sh("spectro", """shader_type spatial;
// Spectrograph roll: UV.x 0..1 across `span` metres of visible paper, stylus at UV.x = stylus. `pos` = seconds into the loop.
uniform sampler2D roll : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform float pos = 20.0; uniform float span = .56; uniform float stylus = .9; uniform float mps = .03; uniform float loop_s = 48.0;
void fragment() {
	float m = (UV.x-stylus)*span; float t = pos+m/mps; vec3 blank = vec3(.57,.53,.42);
	vec3 c = m < 0.0 ? blank*pow(clamp(texture(roll, vec2(t/loop_s, UV.y)).rgb/blank, 0.0, 1.0), vec3(1.9)) : blank;
	ALBEDO = c; EMISSION = vec3(1.0,.55,.2)*.5*exp(-pow(m/.0012,2.0)); ROUGHNESS = .8; SPECULAR = .2;
}
"""); smat("spectro", "spectro", "art/whistler_roll.png")
sh("eye", """shader_type spatial;
// Magic-eye tuning tube: a green fan whose shadow narrows with the signal. UV 0..1.
uniform float seed = 0.0;
void fragment() {
	vec2 p = (UV-.5)*2.0; float r = length(p); float a = abs(atan(p.x,-p.y))/PI; float s = .5+.25*sin(TIME*.9+seed)+.12*sin(TIME*3.7+seed*2.0);
	float on = smoothstep(s*.35-.01,s*.35+.02,a)*smoothstep(1.0,.94,r)*smoothstep(.3,.36,r);
	ALBEDO = vec3(.01,.02,.015); EMISSION = vec3(.18,.95,.42)*on*.9*(.6+.4*r); ROUGHNESS=.1;
}
"""); smat("eye", "eye")
(H/"spin.gd").write_text("""extends Node3D
## Turns steadily about its own Y axis (reels, chart drums, rollers).
@export var deg_per_s := 30.0
func _process(dt: float) -> void:
	rotate_object_local(Vector3.UP, deg_to_rad(deg_per_s) * dt)
""")
(H/"sway.gd").write_text("""extends Node3D
## A needle or hanging thing that never quite settles: small sum-of-sines swing about a local axis.
@export var axis := Vector3(0, 0, 1)
@export var degrees := 2.0
@export var period := 3.0
@export var phase := 0.0
var _b: Basis
var _t := 0.0
func _ready() -> void:
	_b = basis
func _process(dt: float) -> void:
	_t += dt
	var w := TAU * _t / period + phase
	basis = _b * Basis(axis.normalized(), deg_to_rad(degrees) * (sin(w) * 0.7 + sin(w * 2.37 + phase) * 0.3))
""")
(H/"spectro.gd").write_text("""extends MeshInstance3D
## Spectrograph roll: shows the part of the loop now being heard. `player` is the AudioStreamPlayer3D of whistlers.ogg;
## without one (or before it starts) the paper simply runs.
@export var player: NodePath
@export var start_at := 20.0
var _t := 0.0
func _process(dt: float) -> void:
	_t += dt
	var p := get_node_or_null(player) as AudioStreamPlayer3D
	var m := get_surface_override_material(0) as ShaderMaterial
	if m:
		m.set_shader_parameter("pos", p.get_playback_position() if p and p.playing else start_at + _t)
""")
print("materials ok")
