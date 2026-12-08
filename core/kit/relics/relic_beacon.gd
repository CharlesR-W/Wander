@tool
class_name RelicBeacon
extends Relic
## A beacon tower (docs/recipes/relics.md): a tall thin tower holding a fire basket that somebody kept
## burning as a mark, seen from far across the land. Origin = the ground at the tower's centre.
##   style   columns: a bundle of hexagonal basalt-like prisms of different heights, banded with iron hoops,
##                    shorter prisms stepping down round the foot, iron staples up one side (`stuff` basalt);
##           ashlar:  a slender tapering square shaft with string courses and slits, a corbelled gallery with
##                    a parapet, and a pedestal for the basket.
##   height  to the base of the fire basket (20-40 m). `girth` = the bundle's width / the shaft's base width.
##   lit     0..1 (tween it): the flame grows and brightens, the coals glow, the halo
##           (landmarks/beacon_halo.tscn, tinted `flame_color`) shows it from a kilometre. light() / douse().
##   light_energy  > 0 adds one unshadowed OmniLight3D at the fire (the kit's only light); 0 = emissive only.
##   state   intact / broken: the top third has fallen (rubble and the tipped basket at the foot), no fire.
## The flame flickers in _process only while lit. Collision: the shaft (cylinder or box), fallen pieces.
## About 3.5k triangles (columns) / 2.5k (ashlar), flame ~400, halo one quad.

@export var stuff := "basalt":
	set(v): stuff = v; _queue()
@export var trim := "iron":             ## hoops, staples, the basket
	set(v): trim = v; _queue()
@export_enum("columns", "ashlar") var style := 0:
	set(v): style = v; _queue()
@export var height := 28.0:
	set(v): height = clampf(v, 8.0, 60.0); _queue()
@export var girth := 3.2:
	set(v): girth = maxf(v, 1.5); _queue()
@export var sink := 2.0:                 ## how far the footing goes below the origin
	set(v): sink = v; _queue()
@export_enum("intact", "broken") var state := 0:
	set(v): state = v; _queue()
@export_range(0.0, 1.0) var lit := 1.0:
	set(v):
		lit = v
		_apply_lit()
@export var flame_color := Color(1.0, 0.45, 0.12):
	set(v): flame_color = v; _queue()
@export var light_energy := 0.0:
	set(v): light_energy = v; _queue()
@export var light_range := 30.0:
	set(v): light_range = v; _queue()
@export var halo := true:
	set(v): halo = v; _queue()
@export var halo_energy := 20.0:
	set(v): halo_energy = v; _queue()
@export var light_seconds := 8.0

const HALO := preload("res://assets/shared/prefabs/landmarks/beacon_halo.tscn")

var _flame: Node3D
var _flame_mat: StandardMaterial3D
var _core_mat: StandardMaterial3D
var _ember_mat: StandardMaterial3D
var _halo: MeshInstance3D
var _light: OmniLight3D
var _t := 0.0
var _fall := 0.0
var _tween: Tween


func _build() -> void:
	var m := new_mesh()
	var d := new_mesh()
	var broken := state == 1
	_fall = rng.randf() * TAU
	var top := height
	if style == 0:
		top = _columns(m, d, broken)
	else:
		top = _ashlar(m, d, broken)
	if broken:
		_rubble(m, top)
	var sm := _stone_mat()
	add_mesh(m, {"s": sm, "t": trim})
	add_mesh(d, {"s": sm, "t": trim, "slit": _slit_mat()}, null, "Detail", true)
	_flame = null; _halo = null; _light = null
	if not broken:
		_fire(Transform3D(Basis.IDENTITY.scaled(Vector3.ONE * basket_scale()), Vector3(0, height, 0)))


func _after_build() -> void:
	_apply_lit()


# --- columns ------------------------------------------------------------------------------------------

func _prism(m: RelicMesh, c: Vector2, rc: float, y0: float, y1: float, ph := -1.0) -> void:
	if ph < 0.0:
		ph = rng.randf() * TAU
	var o := RelicMesh.ngon(rc, 6, ph)
	var o2 := RelicMesh.ngon(rc * 0.97, 6, ph)
	m.loft("s", T(Vector3(c.x, 0, c.y), Vector3(0, 0, 0)), o, o2, y0, y1)


func _columns(m: RelicMesh, d: RelicMesh, broken: bool) -> float:
	var H := height
	var k := girth / 3.2
	var rc := 0.47 * k
	var R1 := 0.95 * k
	var R2 := R1 + rc * 1.9 + 0.15 * k
	var cut := H * 0.64 - rng.randf_range(0.0, 1.5)
	# centre and the ring of six: the shaft
	var cap_y := H - 0.25
	var inner := [cap_y]
	for i in 6:
		# the staple column (ring 0) carries the cap; the rest step down so the spire thins as it rises
		inner.append(cap_y if i == 0 else cap_y - [0.25, 0.6, 1.0, 1.5, 2.2][(i * 3 + seed) % 5])
	var min_inner := cap_y
	for i in 7:
		var c := Vector2.ZERO if i == 0 else Vector2(cos(TAU * (i - 1) / 6.0), sin(TAU * (i - 1) / 6.0)) * R1
		var yt: float = inner[i]
		if broken:
			yt = cut - rng.randf_range(0.0, 3.5) * (0.4 if i == 0 else 1.0)
		min_inner = minf(min_inner, yt)
		# the column carrying the staples turns a flat face outward (+X)
		_prism(m, c, rc * (1.0 if i == 1 else rng.randf_range(0.94, 1.06)), -sink, yt, PI / 6 if i == 1 else -1.0)
	# outer ring: shorter prisms stepping round the foot
	var outer_max := 0.0
	var n2 := 9
	for i in n2:
		var a := TAU * (i + 0.5) / n2
		var c := Vector2(cos(a), sin(a)) * R2 * rng.randf_range(0.96, 1.04)
		var yt := H * lerpf(0.5, 0.05, float(i) / (n2 - 1)) * rng.randf_range(0.9, 1.08)
		outer_max = maxf(outer_max, yt)
		_prism(m, c, rc * rng.randf_range(0.9, 1.1), -sink, yt)
	# stumps further out
	for i in 5:
		var a := TAU * (i * 0.21 + 0.6) + rng.randf_range(-0.2, 0.2)
		var c := Vector2(cos(a), sin(a)) * (R2 + rc * 2.1)
		_prism(m, c, rc * rng.randf_range(0.85, 1.05), -sink, rng.randf_range(0.4, 1.6))
	col_cyl(T(Vector3(0, (min_inner - sink) / 2, 0)), R1 + rc, min_inner + sink)
	col_cyl(T(Vector3(0, (outer_max - sink) / 2, 0)), R2 + rc, outer_max + sink)
	# iron hoops round the shaft, above the outer ring
	var hr := R1 + rc * 0.98
	var sec := PackedVector2Array([Vector2(-0.02, -0.18), Vector2(0.1, -0.18), Vector2(0.1, 0.18), Vector2(-0.02, 0.18)])
	var y := 2.2
	var hoop_top := min_inner - 2.0
	while y < hoop_top:
		m.ring("t", T(Vector3(0, y, 0)), hr, sec, 12)
		y += 4.2
	if not broken:
		# the iron cap plate the basket stands on
		m.lathe("t", T(Vector3(0, cap_y, 0)), PackedVector2Array([Vector2(0.01, 0.0), Vector2(1.55 * k, 0.0), Vector2(1.55 * k, 0.22), Vector2(0.01, 0.25)]), 6, false)
	# staples up one side, where somebody climbed to tend the fire
	var face_r := R1 + rc * 0.866
	var ya := 0.9
	var ytop := (cut - 1.0) if broken else cap_y - 0.4
	while ya < ytop:
		d.box("t", T(Vector3(face_r + 0.12, ya, 0)), Vector3(0.05, 0.05, 0.42))
		for sg in [-1.0, 1.0]:
			d.box("t", T(Vector3(face_r + 0.06, ya, sg * 0.19)), Vector3(0.14, 0.05, 0.05))
		ya += 0.42
	return min_inner


# --- ashlar -------------------------------------------------------------------------------------------

func _ashlar(m: RelicMesh, d: RelicMesh, broken: bool) -> float:
	var H := height
	var B := girth
	var Bt := B * 0.72
	var Hs := H - 2.4                       # top of the shaft = gallery floor underside
	var y0 := 1.2
	var cut := H * 0.64 - rng.randf_range(0.0, 1.0)
	var top := cut if broken else Hs
	var wat := func(y: float) -> float: return lerpf(B, Bt, clampf((y - y0) / (Hs - y0), 0.0, 1.0))
	# plinth
	m.box("s", T(Vector3(0, (0.6 - sink) / 2, 0)), Vector3(B + 1.8, 0.6 + sink, B + 1.8))
	m.box("s", T(Vector3(0, 0.9, 0)), Vector3(B + 0.9, 0.6, B + 0.9))
	# the shaft
	var wt: float = wat.call(top)
	m.loft("s", Transform3D.IDENTITY, RelicMesh.rect(B, B), RelicMesh.rect(wt, wt), y0, top)
	col_box(T(Vector3(0, (top - sink) / 2, 0)), Vector3((B + wt) / 2, top + sink, (B + wt) / 2))
	# string courses and slits
	var lean := rad_to_deg(atan2((B - Bt) / 2, Hs - y0))
	var y := 6.0
	var row := 0
	while y < top - 1.0:
		var w: float = wat.call(y)
		m.box("s", T(Vector3(0, y, 0)), Vector3(w + 0.26, 0.32, w + 0.26))
		# slits on alternate faces
		for f in 4:
			if (f + row) % 2 == 1:
				continue
			var ys := y + 2.4
			if ys > top - 1.5:
				continue
			var wf: float = wat.call(ys)
			var dir := Vector3(cos(f * PI / 2), 0, sin(f * PI / 2))
			var tb := Basis(Vector3.UP, -f * PI / 2) * Basis(Vector3.FORWARD, deg_to_rad(lean))
			d.box("slit", Transform3D(tb, dir * (wf / 2)), Vector3(0.1, 1.3, 0.3))
			d.box("s", Transform3D(tb, dir * (wf / 2) + Vector3(0, 0.75, 0)), Vector3(0.12, 0.2, 0.6))
		y += 6.0
		row += 1
	if broken:
		# the snapped top: a few courses left standing on part of the shaft
		# the snapped top: a ragged break, the courses standing highest on the side away from the fall
		var fd := Vector2(cos(_fall), sin(_fall))
		var cw := wt / 3.0
		for gx in 3:
			for gz in 3:
				var c := Vector2((gx - 1) * cw, (gz - 1) * cw)
				var back := -c.dot(fd) / (wt * 0.5)          # -1 toward the fall .. 1 away from it
				var bh := clampf(1.3 + 1.6 * back + rng.randf_range(-0.6, 0.6), 0.0, 3.2)
				if bh < 0.25:
					continue
				m.box("s", T(Vector3(c.x, top + bh / 2, c.y), Vector3(0, rng.randf_range(-4, 4), 0)), Vector3(cw * rng.randf_range(0.85, 1.0), bh, cw * rng.randf_range(0.85, 1.0)))
		return top
	# corbelled gallery
	m.box("s", T(Vector3(0, Hs - 0.45, 0)), Vector3(Bt + 0.3, 0.3, Bt + 0.3))
	m.box("s", T(Vector3(0, Hs - 0.15, 0)), Vector3(Bt + 0.75, 0.3, Bt + 0.75))
	var gw := Bt + 1.5
	m.box("s", T(Vector3(0, Hs + 0.18, 0)), Vector3(gw, 0.36, gw))
	for f in 4:
		var bs := Basis(Vector3.UP, f * PI / 2)
		for c in 4:
			var u := (c - 1.5) / 1.5 * (Bt / 2 - 0.2)
			d.box("s", Transform3D(bs, bs * Vector3(u, Hs - 0.45, Bt / 2 + 0.375)), Vector3(0.3, 0.9, 0.75))
		# parapet: a low wall with taller merlons at the corners and middle
		m.box("s", Transform3D(bs, bs * Vector3(0, Hs + 0.36 + 0.25, gw / 2 - 0.15)), Vector3(gw, 0.5, 0.3))
		for c in [-1.0, 0.0, 1.0]:
			m.box("s", Transform3D(bs, bs * Vector3(c * (gw / 2 - 0.3), Hs + 0.36 + 0.55, gw / 2 - 0.15)), Vector3(0.6, 1.1, 0.34))
	# pedestal for the basket
	m.box("s", T(Vector3(0, (Hs + 0.36 + H) / 2, 0)), Vector3(1.3, H - Hs - 0.36, 1.3))
	m.box("s", T(Vector3(0, H - 0.1, 0)), Vector3(1.6, 0.2, 1.6))
	return H


# --- fire basket and fire -----------------------------------------------------------------------------

func _basket(m: RelicMesh, t: Transform3D, embers: RelicMesh) -> void:
	m.lathe("t", t, PackedVector2Array([Vector2(0.42, 0.0), Vector2(0.3, 0.12), Vector2(0.17, 0.45), Vector2(0.22, 0.65), Vector2(0.56, 0.74), Vector2(0.01, 0.76)]), 8, false)
	var sec := PackedVector2Array([Vector2(-0.04, -0.04), Vector2(0.04, -0.04), Vector2(0.04, 0.04), Vector2(-0.04, 0.04)])
	m.ring("t", t * T(Vector3(0, 0.75, 0)), 0.56, sec, 10)
	m.ring("t", t * T(Vector3(0, 1.3, 0)), 0.98, sec, 12)
	m.ring("t", t * T(Vector3(0, 1.8, 0)), 1.18, sec, 14)
	for i in 12:
		var a := TAU * i / 12.0
		var dv := Vector3(cos(a), 0, sin(a))
		m.tube("t", PackedVector3Array([t * (dv * 0.56 + Vector3(0, 0.74, 0)), t * (dv * 0.98 + Vector3(0, 1.3, 0)), t * (dv * 1.18 + Vector3(0, 1.8, 0)), t * (dv * 1.24 + Vector3(0, 2.12, 0))]), 0.035, 4)
	if embers:
		embers.lathe("e", t * T(Vector3(0, 0.76, 0)), PackedVector2Array([Vector2(0.6, 0.0), Vector2(0.92, 0.42), Vector2(0.62, 0.66), Vector2(0.01, 0.78)]), 9, false)
		for i in 5:
			var a := TAU * i / 5.0 + rng.randf()
			embers.box("e", t * T(Vector3(cos(a) * 0.45, 1.45, sin(a) * 0.45), Vector3(rng.randf_range(20, 50), rad_to_deg(-a), 0)), Vector3(0.9, 0.16, 0.16))


func _fire(t: Transform3D) -> void:
	var m := new_mesh()
	var e := new_mesh()
	_basket(m, t, e)
	add_mesh(m, {"t": trim}, null, "Basket")
	_ember_mat = StandardMaterial3D.new()
	_ember_mat.albedo_color = Color(0.03, 0.025, 0.022)
	_ember_mat.roughness = 0.95
	_ember_mat.emission_enabled = true
	_ember_mat.emission = Color(1.0, 0.3, 0.06)
	# patchy coals, not a glowing bowl: the emission multiplied by a world-space noise
	_ember_mat.emission_texture = RelicLook.NOISE
	_ember_mat.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY
	_ember_mat.uv1_triplanar = true
	_ember_mat.uv1_world_triplanar = true
	_ember_mat.uv1_scale = Vector3.ONE * 0.9
	add_mesh(e, {"e": _ember_mat}, null, "Embers")
	# the flame: additive tongues, the overlaps add up to a hot core
	_flame_mat = _flame_material(flame_color)
	_core_mat = _flame_material(flame_color.lerp(Color(1.0, 0.85, 0.5), 0.6))
	var fm := new_mesh()
	var prof := PackedVector2Array([Vector2(0.06, 0.0), Vector2(0.34, 0.22), Vector2(0.3, 0.65), Vector2(0.16, 1.2), Vector2(0.0, 1.85)])
	for i in 6:
		var a := TAU * i / 6.0 + rng.randf()
		var rr := 0.0 if i == 0 else rng.randf_range(0.25, 0.5)
		var s := 1.35 if i == 0 else rng.randf_range(0.8, 1.15)
		var tt := T(Vector3(cos(a) * rr, 0, sin(a) * rr), Vector3(rng.randf_range(-10, 10), 0, rng.randf_range(-10, 10)))
		tt = tt.scaled_local(Vector3(s * 1.1, s, s * 1.1))
		fm.lathe("f", tt, prof, 7, true, false)
		if i < 3:
			fm.lathe("c", tt.scaled_local(Vector3(0.55, 0.6, 0.55)), prof, 6, true, false)
	_flame = Node3D.new()
	_flame.name = "Flame"
	_flame.position = t * Vector3(0, 1.3, 0)
	_flame.basis = t.basis
	add_node(_flame)
	var fmi := add_mesh(fm, {"f": _flame_mat, "c": _core_mat}, _flame, "Tongues")
	fmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if halo:
		_halo = HALO.instantiate()
		_halo.name = "Halo"
		_halo.position = t * Vector3(0, 2.7, 0)
		var hm := (_halo.get_surface_override_material(0) as ShaderMaterial).duplicate() as ShaderMaterial
		hm.set_shader_parameter("tint", flame_color)
		hm.set_shader_parameter("energy", halo_energy)
		hm.set_shader_parameter("near_size", 1.6)
		hm.set_shader_parameter("min_angle", 0.022)
		hm.set_shader_parameter("max_size", 24.0)
		_halo.set_surface_override_material(0, hm)
		_halo.set("intensity", lit)
		add_node(_halo)
	if light_energy > 0.0:
		_light = OmniLight3D.new()
		_light.name = "Light"
		_light.position = t * Vector3(0, 2.6, 0)
		_light.light_color = flame_color.lerp(Color.WHITE, 0.15)
		_light.omni_range = light_range
		_light.omni_attenuation = 1.4
		_light.shadow_enabled = false
		add_node(_light)


func basket_scale() -> float:
	return 1.35 * girth / 3.2 if style == 0 else 1.2 * girth / 3.4


func _flame_material(c: Color) -> StandardMaterial3D:
	var fm := StandardMaterial3D.new()
	fm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	fm.albedo_color = Color(0, 0, 0, 0.8)
	fm.metallic_specular = 0.0
	fm.roughness = 1.0
	fm.emission_enabled = true
	fm.emission = c
	return fm


static var _slit: StandardMaterial3D
static var _rock := {}


## Basalt prisms read as rock, not masonry: the basalt look with a natural rock texture (Rock013).
func _stone_mat() -> Material:
	if style != 0 or stuff != "basalt":
		return mat(stuff)
	var key := "%d/%d/%.2f" % [age, cover, cover_amount]
	if not _rock.has(key):
		var m := (mat("basalt") as ShaderMaterial).duplicate() as ShaderMaterial
		var src := RelicLook.lib("Rock013")
		m.set_shader_parameter("albedo_tex", src.albedo_texture)
		m.set_shader_parameter("normal_tex", src.normal_texture)
		m.set_shader_parameter("rough_tex", src.roughness_texture)
		m.set_shader_parameter("tint", Color(0.78, 0.78, 0.82))
		m.set_shader_parameter("tex_size", 2.5)
		_rock[key] = m
	return _rock[key]


func _slit_mat() -> StandardMaterial3D:
	if _slit == null:
		_slit = StandardMaterial3D.new()
		_slit.albedo_color = Color(0.02, 0.02, 0.02)
		_slit.roughness = 1.0
	return _slit


# --- broken: the top on the ground ----------------------------------------------------------------------

func _rubble(m: RelicMesh, top: float) -> void:
	var fall := _fall
	var fd := Vector3(cos(fall), 0, sin(fall))
	var side := fd.cross(Vector3.UP)
	var reach := height - top
	for i in (9 if style == 0 else 18):
		var dist := rng.randf_range(2.5, 3.0 + reach * 0.9)
		var p := fd * dist + side * rng.randf_range(-3.5, 3.5)
		var g := ground_at(p)
		if style == 0:
			var L := rng.randf_range(1.6, 4.5)
			var rc := 0.5 * girth / 3.2
			var yaw := fall + rng.randf_range(-0.5, 0.5)
			var b := Basis(Vector3.UP, -yaw) * Basis(Vector3.FORWARD, PI / 2) * Basis(Vector3.UP, rng.randf() * TAU)
			var t := Transform3D(b, Vector3(p.x, g + rc * 0.75, p.z))
			m.loft("s", t, RelicMesh.ngon(rc, 6), RelicMesh.ngon(rc, 6), -L / 2, L / 2)
			if i < 5:
				col_box(Transform3D(b, t.origin), Vector3(rc * 1.7, L, rc * 1.7))
		else:
			var s := Vector3(rng.randf_range(0.9, 1.6), rng.randf_range(0.5, 0.8), rng.randf_range(0.7, 1.0))
			var t := T(Vector3(p.x, g + s.y * 0.35, p.z), Vector3(rng.randf_range(-15, 15), rng.randf() * 180, rng.randf_range(-15, 15)))
			m.box("s", t, s)
			if i < 5:
				col_box(t, s)
	if style == 1:
		# a corner of the gallery slab, on edge
		var p := fd * (reach * 0.7 + 3.0)
		var t := T(Vector3(p.x, ground_at(p) + 0.6, p.z), Vector3(70, rad_to_deg(-fall), 8))
		m.box("s", t, Vector3(2.6, 0.36, 1.8))
		col_box(t, Vector3(2.6, 0.36, 1.8))
	# the fire basket, tipped over in the heather
	var bp := fd * (reach * 0.85 + 2.0) + side * 1.5
	_basket(m, T(Vector3(bp.x, ground_at(bp) + 0.9, bp.z), Vector3(0, rad_to_deg(-fall), 100)).scaled_local(Vector3.ONE * basket_scale()), null)


# --- lighting -----------------------------------------------------------------------------------------

func _apply_lit(f := 1.0) -> void:
	var k := clampf(lit, 0.0, 1.0) if state == 0 else 0.0
	if is_instance_valid(_flame):
		_flame.visible = k > 0.01
		_flame.scale = Vector3(0.55 + 0.45 * k, (0.2 + 0.8 * k) * (0.9 + 0.1 * f), 0.55 + 0.45 * k) * basket_scale()
	if _flame_mat:
		var al := clampf(k * 3.0, 0.0, 1.0)
		_flame_mat.emission_energy_multiplier = 3.0 * k * f
		_flame_mat.albedo_color.a = 0.78 * al
		_core_mat.emission_energy_multiplier = 6.0 * k * f
		_core_mat.albedo_color.a = 0.9 * al
	if _ember_mat:
		_ember_mat.emission_energy_multiplier = (0.3 + 2.6 * k) * (0.92 + 0.08 * f) if k > 0.01 else 0.0
	if is_instance_valid(_halo):
		_halo.set("intensity", k * f)
		_halo.set_instance_shader_parameter("intensity", k * (0.85 + 0.15 * f))
		_halo.visible = k > 0.01
	if is_instance_valid(_light):
		_light.light_energy = light_energy * k * f
		_light.visible = k > 0.01
	set_process(k > 0.01)


func _process(delta: float) -> void:
	_t += delta
	var f := 0.86 + 0.07 * sin(_t * 6.3) + 0.05 * sin(_t * 15.1 + 1.3) + 0.04 * sin(_t * 2.1 + 0.4)
	_apply_lit(f)
	if is_instance_valid(_flame):
		_flame.rotation.y = 0.15 * sin(_t * 0.7)


## Bring the fire up over `seconds` (default light_seconds).
func light(seconds := -1.0) -> void:
	_tween_lit(1.0, seconds)


func douse(seconds := -1.0) -> void:
	_tween_lit(0.0, seconds)


func _tween_lit(v: float, seconds: float) -> void:
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(self, "lit", v, light_seconds if seconds < 0.0 else seconds).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
