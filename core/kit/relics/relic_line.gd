@tool
class_name RelicLine
extends Relic
## A line of poles along a route (docs/recipes/relics.md; glacier and stacks concepts): somebody marked
## this way and kept it lit, or measured something along it. Origin anywhere; `points` (local, x/z) is the
## route; a pole every `spacing` m, `offset` m to its right (negative = left), standing on the ground.
##   style     "lantern" (timber post, iron bracket arm, a glass lantern hung from it, a rope wrap),
##             "instrument" (stone foot, brass post, a small armillary of rings at the top; ring 0 turns),
##             "mast" (a tall iron pole with a cross-arm, insulators and a wire run between the poles)
##   height    of the pole (lantern 3.6, instrument 3.2, mast 8)
##   wire      a sagging rope / wire from pole to pole (`sag` m)
##   lit_count lanterns lit from the first one (-1 = all, 0 = none). Tween it (it is a float-friendly
##             int: set it) or call light_up(seconds_per_lamp) to light them one after another down the
##             line; the events kit can set it directly. Emissive glass only, no lights.
##   leaning / fallen   pole numbers (0 = first) that lean or lie on the ground; `lean_jitter` degrees of
##             random lean on all (abandoned lines go crooked)
@export var points := PackedVector3Array([Vector3(0, 0, 0), Vector3(0, 0, -60)]):
	set(v): points = v; _queue()
@export_enum("lantern", "instrument", "mast") var style := 0:
	set(v): style = v; _queue()
@export var spacing := 12.0:
	set(v): spacing = v; _queue()
@export var offset := 2.2:
	set(v): offset = v; _queue()
@export var height := 0.0:                 ## 0 = the style's default
	set(v): height = v; _queue()
@export var wire := false:
	set(v): wire = v; _queue()
@export var sag := 0.6:
	set(v): sag = v; _queue()
@export var lit_count := -1:
	set(v):
		lit_count = v
		_apply_lit()
@export var glow_color := Color(1.0, 0.72, 0.38):
	set(v): glow_color = v; _queue()
@export var glow_energy := 3.0:
	set(v): glow_energy = v; _queue()
@export var leaning := PackedInt32Array():
	set(v): leaning = v; _queue()
@export var fallen := PackedInt32Array():
	set(v): fallen = v; _queue()
@export var lean_jitter := 0.0:
	set(v): lean_jitter = v; _queue()
@export var spin_dps := 4.0               ## the instruments' turning ring (degrees per second; 0 = still)

const LANTERN := "res://assets/library/models/Lantern_01/Lantern_01.gltf"
var _glass: Array[MeshInstance3D] = []
var _spinners: Array[Node3D] = []
var _tween: Tween


func _h() -> float:
	if height > 0.0:
		return height
	return [3.6, 3.2, 8.0][style]


func _build() -> void:
	_glass.clear()
	_spinners.clear()
	if points.size() < 2:
		return
	var total := 0.0
	for i in points.size() - 1:
		total += Vector2(points[i].x, points[i].z).distance_to(Vector2(points[i + 1].x, points[i + 1].z))
	var n := int(floor(total / spacing)) + 1
	var m := new_mesh()
	var d := new_mesh()
	var tops: Array = []
	var H := _h()
	for k in n:
		var at := _at(minf(k * spacing, total))
		var pos: Vector2 = at[0]
		var dir: Vector2 = at[1]
		var right := Vector2(-dir.y, dir.x)
		var q := pos + right * offset
		var lp := Vector3(q.x, 0, q.y)
		lp.y = ground_at(lp)
		var yaw := rad_to_deg(atan2(-dir.x, -dir.y))
		var tilt := Vector3(rng.randf_range(-1, 1) * lean_jitter, 0, rng.randf_range(-1, 1) * lean_jitter)
		var down := k in fallen
		if k in leaning:
			tilt = Vector3(rng.randf_range(10, 18) * (1 if rng.randf() < 0.5 else -1), 0, rng.randf_range(8, 16))
		var base := T(lp, Vector3(0, yaw, 0)) * T(Vector3.ZERO, tilt)
		if down:
			base = T(lp + Vector3(0, 0.12, 0), Vector3(0, yaw + rng.randf_range(60, 120), 0)) * T(Vector3.ZERO, Vector3(-88, 0, 0))
		match style:
			0:
				_lantern_pole(m, d, base, H, down, k)
			1:
				_instrument(m, d, base, H, down, k)
			2:
				_mast(m, d, base, H, down)
		tops.append(null if down else base * Vector3(0, H - 0.25, 0))
		if collide and not down:
			col_box(base * T(Vector3(0, H / 2, 0)), Vector3(0.3, H, 0.3))
	if wire:
		for k in tops.size() - 1:
			if tops[k] == null or tops[k + 1] == null:
				continue
			var a: Vector3 = tops[k]
			var b: Vector3 = tops[k + 1]
			d.tube("w", RelicMesh.catenary(a, b, sag, 10), 0.022 if style != 2 else 0.015, 4)
	add_mesh(m, {"t": "timber", "i": "iron", "s": "stone", "b": "brass"})
	add_mesh(d, {"t": "timber", "i": "iron", "s": "stone", "b": "brass", "w": "iron", "r": "timber"}, null, "Detail", true)
	_apply_lit()


func _lantern_pole(m: RelicMesh, d: RelicMesh, base: Transform3D, H: float, down: bool, k: int) -> void:
	# a squared timber post on a stone foot, iron arm with a curl, a rope wrap, the lantern hanging
	m.box("s", base * T(Vector3(0, 0.15, 0)), Vector3(0.5, 0.5, 0.5))
	m.loft("t", base, RelicMesh.rect(0.24, 0.24), RelicMesh.rect(0.19, 0.19), 0.3, H, true)
	m.box("i", base * T(Vector3(0.38, H - 0.35, 0)), Vector3(0.8, 0.06, 0.06))
	m.box("i", base * T(Vector3(0.12, H - 0.62, 0), Vector3(0, 0, 45)), Vector3(0.55, 0.05, 0.05))
	d.ring("i", base * T(Vector3(0.78, H - 0.27, 0), Vector3(90, 0, 0)), 0.09, RelicMesh.ngon(0.018, 4), 10, 180.0, 450.0)
	for r in 6:
		d.ring("r", base * T(Vector3(0, 1.1 + r * 0.06, 0)), 0.135, RelicMesh.ngon(0.03, 5), 10, 0.0, 360.0, true)
	if down:
		return
	var hang := base * Vector3(0.7, H - 0.36, 0)
	d.tube("i", PackedVector3Array([hang, hang + Vector3(0, -0.22, 0)]), 0.012, 4)
	var scn := load(LANTERN) as PackedScene
	if scn:
		var l := scn.instantiate() as Node3D
		l.name = "Lantern%02d" % k
		var s := 2.2
		l.scale = Vector3(s, s, s)
		l.position = hang + Vector3(0, -0.22 - 0.29 * s, 0)
		add_node(l)
		var g := l.find_child("Lantern_01_glass", true, false) as MeshInstance3D
		if g:
			_glass.append(g)
		for mi in l.find_children("*", "MeshInstance3D", true, false):
			if detail_range > 0.0:
				(mi as MeshInstance3D).visibility_range_end = detail_range
				(mi as MeshInstance3D).visibility_range_end_margin = 15.0
	# a glow card so a lit lantern still reads as a point of light far off
	var glow := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(0.5, 0.5)
	glow.mesh = q
	glow.name = "Glow%02d" % k
	glow.position = hang + Vector3(0, -0.22 - 0.29 * 2.2 * 0.38, 0)
	glow.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_node(glow)
	glow.set_meta("lamp_glow", true)


func _instrument(m: RelicMesh, d: RelicMesh, base: Transform3D, H: float, down: bool, k: int) -> void:
	# a stone drum foot, a brass column with collars, an armillary (meridian ring fixed, ring 0 turns)
	m.lathe("s", base, PackedVector2Array([Vector2(0.55, -0.4), Vector2(0.55, 0.35), Vector2(0.42, 0.55), Vector2(0.001, 0.55)]), 10, false)
	m.lathe("b", base, PackedVector2Array([Vector2(0.11, 0.5), Vector2(0.085, H - 0.75), Vector2(0.13, H - 0.68), Vector2(0.13, H - 0.6), Vector2(0.001, H - 0.6)]), 10)
	for c in 3:
		d.lathe("b", base * T(Vector3(0, 0.75 + c * (H - 1.6) / 2.0, 0)), PackedVector2Array([Vector2(0.13, 0.0), Vector2(0.13, 0.07), Vector2(0.001, 0.07)]), 10)
	var r := 0.62
	var centre := base * T(Vector3(0, H - 0.6 + r + 0.08, 0))
	if down:
		centre = base * T(Vector3(0, H + 0.2, 0.3))
	var sec := PackedVector2Array([Vector2(-0.035, -0.02), Vector2(0.035, -0.02), Vector2(0.035, 0.02), Vector2(-0.035, 0.02)])
	# fixed meridian (vertical) and horizon rings
	m.ring("b", centre * T(Vector3.ZERO, Vector3(90, 0, 0)), r, sec, 28)
	m.ring("b", centre, r * 0.98, sec, 28)
	d.lathe("b", centre * T(Vector3(0, -0.13, 0)), PackedVector2Array([Vector2(0.001, 0.0), Vector2(0.13, 0.04), Vector2(0.13, 0.22), Vector2(0.001, 0.26)]), 10)
	if down:
		return
	# the turning ecliptic ring: its own node so it can spin (and be driven)
	var piv := Node3D.new()
	piv.name = "Spin%02d" % k
	piv.transform = centre * T(Vector3.ZERO, Vector3(0, 0, 23.5))
	add_node(piv)
	var rm := RelicMesh.new()
	rm.ring("b", T(Vector3.ZERO, Vector3(90, 0, 0)), r * 0.88, sec, 24)
	rm.tube("b", PackedVector3Array([Vector3(0, -r * 1.05, 0), Vector3(0, r * 1.05, 0)]), 0.015, 4)
	var mi := MeshInstance3D.new()
	mi.mesh = rm.commit({"b": mat("brass", true)})
	piv.add_child(mi)
	_spinners.append(piv)


func _mast(m: RelicMesh, d: RelicMesh, base: Transform3D, H: float, down: bool) -> void:
	m.lathe("s", base, PackedVector2Array([Vector2(0.45, -0.3), Vector2(0.45, 0.4), Vector2(0.001, 0.4)]), 8, false)
	m.lathe("i", base, PackedVector2Array([Vector2(0.12, 0.4), Vector2(0.07, H), Vector2(0.001, H + 0.05)]), 8)
	m.box("i", base * T(Vector3(0, H - 0.5, 0)), Vector3(1.6, 0.08, 0.08))
	for sx in [-0.7, 0.7]:
		d.lathe("s", base * T(Vector3(sx, H - 0.46, 0)), PackedVector2Array([Vector2(0.05, 0.0), Vector2(0.06, 0.08), Vector2(0.035, 0.12), Vector2(0.05, 0.18), Vector2(0.001, 0.2)]), 6)
	# stays
	for a in [0.0, 120.0, 240.0]:
		var foot := base * T(Vector3.ZERO, Vector3(0, a, 0)) * Vector3(H * 0.45, 0, 0)
		if not down:
			d.tube("w", PackedVector3Array([base * Vector3(0, H * 0.75, 0), foot]), 0.012, 3)


func _process(delta: float) -> void:
	if Engine.is_editor_hint() or spin_dps == 0.0:
		return
	for p in _spinners:
		if is_instance_valid(p):
			p.rotate_object_local(Vector3.UP, deg_to_rad(spin_dps) * delta)


func _after_build() -> void:
	set_process(not _spinners.is_empty())
	_apply_lit()


func _apply_lit() -> void:
	if not is_inside_tree():
		return
	var on := RelicLook.glow(glow_color, glow_energy)
	var off := RelicLook.glow(Color(0.12, 0.11, 0.1), 0.0)
	var halo := _halo_mat()
	for i in _glass.size():
		var lit := lit_count < 0 or i < lit_count
		if is_instance_valid(_glass[i]):
			_glass[i].material_override = on if lit else off
	var gi := 0
	for c in get_children():
		if c.has_meta("lamp_glow"):
			var lit2 := lit_count < 0 or gi < lit_count
			(c as MeshInstance3D).material_override = halo
			c.visible = lit2
			gi += 1


static var _halo: StandardMaterial3D
func _halo_mat() -> StandardMaterial3D:
	if _halo == null:
		_halo = StandardMaterial3D.new()
		_halo.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		_halo.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_halo.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		_halo.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
		_halo.disable_fog = true
		_halo.albedo_texture = _radial()
		_halo.albedo_color = Color(1.0, 0.75, 0.45, 0.9)
	return _halo


static func _radial() -> GradientTexture2D:
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.25, Color(1, 1, 1, 0.35))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(0.5, 0.0)
	t.width = 64
	t.height = 64
	return t


## Light the lanterns one after another from the first, `seconds_per_lamp` apart.
func light_up(seconds_per_lamp := 0.6) -> void:
	if _tween:
		_tween.kill()
	lit_count = 0
	_tween = create_tween()
	for i in _glass.size() + 1:
		_tween.tween_callback(func(): lit_count = i).set_delay(seconds_per_lamp)


func douse() -> void:
	if _tween:
		_tween.kill()
	lit_count = 0


func _at(s: float) -> Array:
	var acc := 0.0
	for i in points.size() - 1:
		var a := Vector2(points[i].x, points[i].z)
		var b := Vector2(points[i + 1].x, points[i + 1].z)
		var l := a.distance_to(b)
		if acc + l >= s or i == points.size() - 2:
			var t := clampf((s - acc) / maxf(l, 0.001), 0.0, 1.0)
			return [a.lerp(b, t), (b - a).normalized()]
		acc += l
	return [Vector2.ZERO, Vector2(0, -1)]
