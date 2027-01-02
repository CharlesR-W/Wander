@tool
extends Node3D
## One antenna loop: a closed black ribbon with the charge on it, the glow in the air round it and lit spray.
## Origin at the ship's centre, unrotated. The Halo also parts round the two drum ends on its axis, in a
## collar it turns on. Nothing stands on the ribbons of the two upright loops: gondolas grip them.
const Mesher := preload("res://places/armillary/parts/exterior/ext_mesh.gd")
@export_enum("Inner", "Middle", "Halo") var which := 0
@export var radius := 77.4
@export var width := 4.5          ## along the axis for a band, radial for the Halo
@export var thickness := 1.2
@export var sleeve_bore := 4.3    ## Halo only: inside radius of the collar round a drum 8 m across
@export var sleeve_wall := 0.75
@export_range(0, 20000) var spray := 5000
var mats: Array[ShaderMaterial] = []
var spray_mat: ShaderMaterial
var n := Vector3.UP
var e1 := Vector3.RIGHT
const NS := 768

func _ready() -> void:
	Mesher.clear(self)
	var ax := ArmCharge.axes()
	n = [ax[1], ax[2], ax[0]][which]
	var hint := Vector3.RIGHT if which == 2 else Vector3.UP
	e1 = (hint - n * n.dot(hint)).normalized()
	var m := Mesher.new()
	if which == 2: _halo(m, ax[1])
	else: _band(m)
	var mat := ShaderMaterial.new()
	mat.shader = load("res://places/armillary/parts/exterior/ribbon.gdshader")
	mat.set_shader_parameter("mottle", load("res://places/armillary/materials/tex/ferrite_mottle.jpg"))
	mat.set_shader_parameter("nor", load("res://places/armillary/materials/tex/ferrite_nor.png"))
	mat.set_shader_parameter("width", width)
	m.commit(self, "_Ribbon", mat, 1 | 1024)
	var au := ShaderMaterial.new()
	au.shader = load("res://places/armillary/parts/exterior/aura.gdshader")
	_aura().commit(self, "_Aura", au, 1, false)
	mats = [mat, au]
	if spray > 0: _spray()
	for x in mats: x.set_shader_parameter("loop_row", which)

func _rad(a: float) -> Vector3: return e1 * cos(a) + n.cross(e1) * sin(a)

func _band(m: Mesher) -> void:
	var h := thickness / 2; var w := width / 2; var c := 0.09
	# cross-section, round: (radial, axial), chamfered
	var p := [Vector2(h, -w + c), Vector2(h, w - c), Vector2(h - c, w), Vector2(-h + c, w), Vector2(-h, w - c), Vector2(-h, -w + c), Vector2(-h + c, -w), Vector2(h - c, -w)]
	_sweep(m, p, 0, NS)

func _sweep(m: Mesher, p: Array, i0: int, i1: int) -> void:
	var washer := which == 2
	for k in p.size():
		var a: Vector2 = p[k]; var b: Vector2 = p[(k + 1) % p.size()]
		var nn := Vector2((b - a).y, -(b - a).x).normalized()
		if nn.dot(a + b) < 0: nn = -nn
		var rim := absf(a.y - b.y) < 0.2 and not washer or washer and absf(a.x - b.x) < 0.2
		for i in range(i0, i1):
			var pts := []; var ns := []; var t := []; var t2 := []
			for e: Array in [[i, a], [i + 1, a], [i + 1, b], [i, b]]:
				var an: float = TAU * e[0] / NS; var q: Vector2 = e[1]; var r := _rad(an)
				pts.append(r * (radius + q.x) + n * q.y); ns.append(r * nn.x + n * nn.y)
				t.append(Vector2(an * radius, q.x if rim != washer else q.y))
				t2.append(Vector2(an / TAU, clampf((0.5 - q.x / width) if washer else (q.y / width + 0.5), 0.0, 1.0)))
			m.quad(pts, ns, t, t2, Color.RED if rim else Color.BLACK)

func _halo(m: Mesher, drum: Vector3) -> void:
	var h := thickness / 2; var w := width / 2; var c := 0.09
	var p := [Vector2(-w + c, h), Vector2(w - c, h), Vector2(w, h - c), Vector2(w, -h + c), Vector2(w - c, -h), Vector2(-w + c, -h), Vector2(-w, -h + c), Vector2(-w, h - c)]
	var a0 := atan2(drum.dot(n.cross(e1)), drum.dot(e1))
	var X := 11.0                                 # half length of the parting, metres
	var k := ceili(X / radius / TAU * NS)
	var c0 := roundi(a0 / TAU * NS)
	_sweep(m, p, c0 + k, c0 + NS / 2 - k); _sweep(m, p, c0 + NS / 2 + k, c0 + NS - k)
	for e: Array in [[c0, 1.0], [c0 + NS / 2, -1.0]]:
		for side: float in [1.0, -1.0]: _sleeve(m, drum * e[1], a0 + (0.0 if e[1] > 0 else PI), side, float(e[0] - k) / NS * TAU, float(e[0] + k) / NS * TAU)

## One half of the collar: the ribbon's upper (or lower) half thickness carried round the drum.
## Curves are in the plane across the drum: s round the loop, a along its axis.
func _sleeve(m: Mesher, d: Vector3, mid: float, side: float, aa: float, ab: float) -> void:
	var ro := sleeve_bore + sleeve_wall
	var s0 := (aa - mid) * radius; var s1 := (ab - mid) * radius
	var outer := _curve(thickness / 2, ro, 4.5, s0, s1); var inner := _curve(0.0, sleeve_bore, 4.0, s0, s1)
	var N := outer.size(); var lo := 0.0; var W := width / 2
	for i in N - 1:
		var l := outer[i].distance_to(outer[i + 1])
		for f: Array in [[outer, 1.0], [inner, -1.0]]:
			var cv: PackedVector2Array = f[0]; var pts := []; var ns := []; var t := []; var t2 := []
			for e: Array in [[i, 1.0], [i + 1, 1.0], [i + 1, -1.0], [i, -1.0]]:
				var j: int = e[0]
				var g: Vector2 = (cv[mini(j + 1, N - 1)] - cv[maxi(j - 1, 0)]).normalized(); var q: Vector2 = Vector2(-g.y, g.x) * float(f[1])
				pts.append(_sp(cv[j], e[1] * W, side, mid)); ns.append((d.cross(n) * -q.x + n * q.y * side).normalized())
				t.append(Vector2(aa * radius + lo + (l if j > i else 0.0), e[1] * W)); t2.append(Vector2((mid + cv[j].x / radius) / TAU, 0.5 - 0.5 * e[1]))
			m.quad(pts, ns, t, t2)
		for e: float in [1.0, -1.0]:                      # the two rims
			var pts := [_sp(outer[i], e * W, side, mid), _sp(outer[i + 1], e * W, side, mid), _sp(inner[i + 1], e * W, side, mid), _sp(inner[i], e * W, side, mid)]
			var u0 := (mid + outer[i].x / radius) / TAU; var u1 := (mid + outer[i + 1].x / radius) / TAU; var y := 0.5 - 0.5 * e
			m.quad(pts, [d * e, d * e, d * e, d * e], [Vector2(lo, 0), Vector2(lo + l, 0), Vector2(lo + l, .6), Vector2(lo, .6)], [Vector2(u0, y), Vector2(u1, y), Vector2(u1, y), Vector2(u0, y)], Color.RED)
		lo += l

func _sp(q: Vector2, r: float, side: float, mid: float) -> Vector3:
	var a := mid + q.x / (radius)
	return _rad(a) * (radius + r) + n * q.y * side

## A line at height h that swells round a circle of radius r, with fillets f: 97 points evenly spaced by part.
func _curve(h: float, r: float, f: float, s0: float, s1: float) -> PackedVector2Array:
	var xf := sqrt((r + f) * (r + f) - (h + f) * (h + f)); var c := Vector2(-xf, h + f)
	var th := atan2(h + f, xf)                       # the fillet meets the circle at this height angle
	var out := PackedVector2Array()
	for i in 9: out.append(Vector2(lerpf(s0, -xf, i / 8.0), h))
	for i in range(1, 17): var a := lerpf(-PI / 2, -th, i / 16.0); out.append(c + Vector2(cos(a), sin(a)) * f)
	for i in range(1, 48): var a := lerpf(PI - th, th, i / 48.0); out.append(Vector2(cos(a), sin(a)) * r)
	for i in range(16, 0, -1): var a := lerpf(-PI / 2, -th, i / 16.0); var q: Vector2 = c + Vector2(cos(a), sin(a)) * f; out.append(Vector2(-q.x, q.y))
	for i in 9: out.append(Vector2(lerpf(xf, s1, i / 8.0), h))
	return out

func _aura() -> Mesher:
	var m := Mesher.new()
	var a := width / 2 + 2.6; var b := 3.4
	if which == 2: var q := a; a = b; b = q          # a along the axis, b radial
	for i in 256: for j in 14:
		var pts := []; var ns := []; var t := []; var t2 := []
		for e: Array in [[i, j], [i + 1, j], [i + 1, j + 1], [i, j + 1]]:
			var an: float = TAU * e[0] / 256; var g: float = TAU * e[1] / 14; var r := _rad(an)
			pts.append(r * (radius + b * cos(g)) + n * a * sin(g)); ns.append((r * cos(g) / b + n * sin(g) / a).normalized())
			t.append(Vector2(an * radius, 0)); t2.append(Vector2(an / TAU, 0.5))
		m.quad(pts, ns, t, t2)
	return m

func _spray() -> void:
	var q := QuadMesh.new(); q.size = Vector2(2, 2)
	spray_mat = ShaderMaterial.new(); spray_mat.shader = load("res://places/armillary/parts/exterior/spray.gdshader")
	q.material = spray_mat; mats.append(spray_mat)
	var mm := MultiMesh.new(); mm.transform_format = MultiMesh.TRANSFORM_3D; mm.use_custom_data = true; mm.mesh = q; mm.instance_count = spray
	var rng := RandomNumberGenerator.new(); rng.seed = which + 1
	for i in spray: mm.set_instance_custom_data(i, Color(rng.randf(), rng.randf(), rng.randf(), rng.randf()))
	var mi := MultiMeshInstance3D.new(); mi.name = "_Spray"; mi.multimesh = mm
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.custom_aabb = AABB(-Vector3.ONE * (radius + 12), Vector3.ONE * (radius + 12) * 2)
	add_child(mi)
	for k: Array in [["radius", radius], ["width", width], ["thick", thickness], ["washer", which == 2]]: spray_mat.set_shader_parameter(k[0], k[1])
