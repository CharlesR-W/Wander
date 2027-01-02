"""Materials, shaders and scripts of this group. Run first."""
from base import *
M = H/"materials"
def std(name, note, **k):
    ex = body = ""
    for i, (a, v) in enumerate(k.items()):
        if isinstance(v, str) and v.startswith("res://"): ex += f'[ext_resource type="Texture2D" path="{v}" id="x{i}"]\n'; v = f'ExtResource("x{i}")'
        elif isinstance(v, tuple): v = ("Color" if "color" in a or a == "emission" else "Vector3")+"("+", ".join(map(str, v))+")"
        elif isinstance(v, bool): v = str(v).lower()
        body += f"{a} = {v}\n"
    (M/f"{name}.tres").write_text(f'[gd_resource type="StandardMaterial3D" format=3]\n; {note}\n\n{ex}\n[resource]\n{body}')
def normal(hh, s, out):
    gx = (np.roll(hh, -1, 1)-np.roll(hh, 1, 1))*s; gy = (np.roll(hh, -1, 0)-np.roll(hh, 1, 0))*s; n = np.stack([-gx, gy, np.ones_like(hh)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype("uint8")).save(M/out); (M/(out+".import")).write_text('[remap]\n\nimporter="texture"\ntype="CompressedTexture2D"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=true\ncompress/normal_map=1\nmipmaps/generate=true\nmipmaps/limit=-1\ndetect_3d/compress_to=0\n')
def noise(n, f0, f1, seed):   # band-passed, tiles
    r = np.random.default_rng(seed); F = np.fft.fft2(r.normal(size=(n, n))); q = np.hypot(*np.meshgrid(np.fft.fftfreq(n)*n, np.fft.fftfreq(n)*n)); a = np.real(np.fft.ifft2(F*np.exp(-((q-f0)/f1)**2))); return a/a.std()
w = noise(512, 22, 7, 1); wr = np.exp(-(w/.33)**2); wr = 1-wr                     # wrinkle paint: smooth islands between narrow valleys
normal(wr, 1.6, "crackle_n.png"); std("crackle", "black wrinkle (crackle) finish, local triplanar", albedo_color=(.022, .022, .023, 1), roughness=.5, metallic_specular=.5, normal_enabled=True, normal_scale=.8, normal_texture=RES+"materials/crackle_n.png", uv1_triplanar=True, uv1_scale=(22, 22, 22), texture_filter=5)
c = noise(512, 5, 4, 2)*.7+noise(512, 14, 8, 3)*.25; normal(c, 2.2, "crease_n.png")
std("oilskin", "proofed cotton, dark mustard, creased and a little wet", albedo_color=(.37, .265, .075, 1), roughness=.42, metallic_specular=.4, normal_enabled=True, normal_scale=.22, normal_texture=RES+"materials/crease_n.png", uv1_triplanar=True, uv1_scale=(2.2, 2.2, 2.2), cull_mode=2, texture_filter=5)
std("brolly", "black umbrella silk", albedo_color=(.018, .018, .022, 1), roughness=.55, metallic_specular=.35, cull_mode=2)
std("opal", "lit opal glass, tungsten and a little cooler than the lamps", albedo_color=(.9, .86, .76, 1), roughness=.25, emission_enabled=True, emission=(1, .87, .68, 1), emission_energy_multiplier=1.15)
std("redtag", "red enamel, tags and stop buttons", albedo_color=(.34, .035, .025, 1), roughness=.35)
std("ink", "printer's ink on a slab or roller: near black, tacky", albedo_color=(.012, .012, .016, 1), roughness=.16, metallic_specular=.6)
std("violet", "aniline stain", albedo_color=(.20, .12, .36, .5), roughness=.3, transparency=1)
std("wax", "beeswax", albedo_color=(.5, .33, .1, 1), roughness=.5)
std("rope", "three-strand line, UV in metres", albedo_color=(.55, .47, .32, 1), roughness=.95, metallic_specular=.1, albedo_texture=RES+"materials/rope.png", uv1_scale=(26, 26, 1), texture_filter=5)
u, v = np.meshgrid(np.arange(128)/128, np.arange(128)/128); s = np.abs(np.sin((u+v)*np.pi*2)); Image.fromarray((np.repeat((.35+.65*s**.6)[..., None], 3, 2)*255).astype("uint8")).save(M/"rope.png"); imp(M/"rope.png")
std("knit", "ribbed wool, oatmeal", albedo_color=(.44, .40, .33, 1), roughness=1.0, metallic_specular=.05, albedo_texture=RES+"materials/knit.png", uv1_triplanar=True, uv1_scale=(14, 14, 14), cull_mode=2, texture_filter=5)
kn = .6+.4*np.abs(np.sin(u*np.pi*8+.6*np.sin(v*np.pi*16))); Image.fromarray((np.repeat(kn[..., None], 3, 2)*255).astype("uint8")).save(M/"knit.png"); imp(M/"knit.png")
std("boot", "rubber boots and wet soles", albedo_color=(.035, .04, .035, 1), roughness=.42, metallic_specular=.5)
std("water", "still water in a glass globe", transparency=1, albedo_color=(.72, .82, .82, .16), roughness=.02, metallic_specular=.8)
def shader(name, code, **p):
    (M/f"{name}.gdshader").write_text(code); smat(name, name, **p)
def smat(name, sh, **p): (M/f"{name}.tres").write_text(f'[gd_resource type="ShaderMaterial" format=3]\n\n[ext_resource type="Shader" path="{RES}materials/{sh}.gdshader" id="s"]\n\n[resource]\nshader = ExtResource("s")\n'+"".join(f"shader_parameter/{k} = {v}\n" for k, v in p.items()))
shader("needle", """shader_type spatial;
// Many gauge needles in one mesh. UV = the needle's pivot in the mesh's own xy plane, so each can tremble about it.
uniform float tremble = 0.012;
void vertex() {
	vec2 c = vec2(UV.x, 1.0-UV.y); float h = fract(sin(dot(c, vec2(127.1, 311.7)))*43758.5);
	float a = tremble*(.3+h)*(sin(TIME*(.7+2.0*h)+h*40.0)*.6 + sin(TIME*(4.0+5.0*h)+h*9.0)*.4);
	vec2 q = VERTEX.xy-c; VERTEX.xy = c+mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a)))*q;
}
void fragment() { ALBEDO = vec3(.012); ROUGHNESS = .45; }
""")
shader("well", """shader_type spatial;
// A floor port that needs no hole: every pixel looks along its own ray into a steel well `depth` deep, and out of the
// bottom of it at snow ridges `height` metres below, sliding past at `speed`. The mesh is a flat disc at y = 0 of its own node.
uniform float radius = 0.8; uniform float depth = 0.62; uniform float height = 500.0;
uniform vec2 flow = vec2(0.0, 80.0);      // m/s over the ground, in the node's own xz (+z is toward the front of the prop)
uniform float outside = 1.0;              // brightness of the ground
uniform float lip = 1.0;                  // brightness of the lit top of the well
varying vec3 mp;
float h2(vec2 p) { p = fract(p*vec2(.1031, .1030)); p += dot(p, p.yx+33.33); return fract((p.x+p.y)*p.x); }
float vn(vec2 p) { vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f); return mix(mix(h2(i), h2(i+vec2(1,0)), f.x), mix(h2(i+vec2(0,1)), h2(i+vec2(1,1)), f.x), f.y); }
float ridges(vec2 p) { float a = 0.0, w = .5; for (int i=0;i<5;i++) { float n = 1.0-abs(2.0*vn(p)-1.0); a += w*n*n; p = mat2(vec2(1.6,1.2), vec2(-1.2,1.6))*p; w *= .5; } return a; }
void vertex() { mp = VERTEX; }
void fragment() {
	vec3 cam = (inverse(MODEL_MATRIX)*vec4(CAMERA_POSITION_WORLD, 1.0)).xyz; vec3 d = normalize(mp-cam); d.y = min(d.y, -.02); d.xz *= .78;   // the glass bends the ray down
	vec2 p = mp.xz; float a = dot(d.xz, d.xz), b = dot(p, d.xz), c = dot(p, p)-radius*radius; float t = a > 1e-6 ? (-b+sqrt(max(b*b-a*c, 0.0)))/a : 1e3;
	float y = t*-d.y; vec3 col;
	if (y < depth) {
		vec2 q = p+d.xz*t; float ang = atan(q.x, q.y)/PI; vec3 n = vec3(-q.x, 0.0, -q.y)/radius; float e = fwidth(y)+1e-4;
		float band = smoothstep(.016+e, .016, abs(y-depth*.30))+smoothstep(.016+e, .016, abs(y-depth*.66))+smoothstep(.03+e, .03, abs(y-depth));
		vec2 rv = vec2((fract(ang*18.0)-.5)*PI*radius/18.0, 0.0); float rivet = smoothstep(.009, .006, length(vec2(rv.x, y-depth*.30)))+smoothstep(.009, .006, length(vec2(rv.x, y-depth*.66)));
		float fall = exp(-y*3.6)*.9+.03; col = mix(vec3(.10,.135,.115), vec3(.20,.21,.185), clamp(band,0.0,1.0))*fall*(.55+.45*n.z)*lip*.42; col += vec3(.10,.085,.06)*rivet*fall*lip; col *= 1.0-.5*smoothstep(.03, .0, abs(y-depth*.30-.03))*(1.0-band);
	} else {
		vec2 g = d.xz/-d.y*height - flow*TIME; vec2 k = g/310.0; float s = ridges(k), s1 = ridges(k+vec2(.03,.02)); float slope = clamp((s-s1)*7.0+.45, 0.0, 1.0);
		float px = fwidth(k.x)+fwidth(k.y); slope = mix(slope, .45, clamp(px*2.0-.2, 0.0, 1.0));
		col = mix(vec3(.010,.013,.019), vec3(.115,.135,.165), slope*smoothstep(.18,.72,s)); col = mix(col, vec3(.014,.016,.02), smoothstep(.55,.30,s)*.7);      // rock, then snow catching what light there is
		float scud = vn((d.xz/-d.y*170.0-flow*TIME)/95.0)*vn((d.xz/-d.y*170.0-flow*TIME)/38.0+7.0); col = mix(col, vec3(.060,.068,.080), smoothstep(.2,.75,scud)*.75); col *= outside;
	}
	ALBEDO = vec3(.006,.009,.008); EMISSION = col; ROUGHNESS = .035; SPECULAR = .55;
}
"""); smat("wellbig", "well", radius=.785, depth=.7)
(H/"spring.gd").write_text("""extends Node3D
## A small thing worked with [E]: a lever, a bell push, a bolt. It swings to `degrees` about `axis` and comes back.
## Put a StaticBody3D child with this as `target`, or call press(). `ring` is an optional AudioStreamPlayer3D.
signal pressed
@export var axis := Vector3(1, 0, 0)
@export var degrees := 60.0
@export var ring: NodePath
var _b: Basis
func _ready() -> void:
	_b = transform.basis
func press() -> void:
	var t := create_tween()
	t.tween_method(_to, 0.0, 1.0, 0.18)
	t.tween_callback(_strike)
	t.tween_interval(0.25)
	t.tween_method(_to, 1.0, 0.0, 0.5)
func _to(k: float) -> void:
	transform.basis = _b * Basis(axis.normalized(), deg_to_rad(degrees) * k)
func _strike() -> void:
	var a := get_node_or_null(ring) as AudioStreamPlayer3D
	if a:
		a.play()
	pressed.emit()
""")
(H/"use.gd").write_text("""extends StaticBody3D
## [E] target that works a spring.gd (or anything with press()).
@export var prompt := "Pull"
@export var target: NodePath
func interact(_player: Node) -> void:
	var t := get_node_or_null(target)
	if t:
		t.call("press")
""")
(H/"indicator.gd").write_text("""extends Node3D
## Pointer of a car indicator: turns about its own Z to where the car is on its loop. Give it the GondolaRing
## (`ring`); it reads `ring.car.angle`. With no ring it stays at `parked` (degrees, clockwise from the top).
@export var ring: NodePath
@export var parked := 10.8
@export var clockwise := true
var _shown := 0.0
func _ready() -> void:
	_shown = parked
	_put()
func _process(dt: float) -> void:
	var r := get_node_or_null(ring)
	var want := parked
	if r and r.get("car"):
		want = float(r.get("car").get("angle"))
	var d := wrapf(want - _shown, -180.0, 180.0)
	if absf(d) > 0.01:
		_shown = wrapf(_shown + d * minf(1.0, dt * 4.0), 0.0, 360.0)
		_put()
func _put() -> void:
	rotation_degrees.z = -_shown if clockwise else _shown
""")
print("materials ok")
