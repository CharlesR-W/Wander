class_name WaterFall
extends Node3D
## A waterfall (docs/recipes/water.md): a falling sheet from the lip to the pool or ground below, with
## churn, spray and mist at the foot. The node is the lip, at the water surface; the water leaves toward
## the node's -Z. With `snap_to_river` a WaterRiver ending within 4 m of the node gives it its position,
## direction and width, so the fall simply continues the stream.
##  - Sheet: `layers` alpha cards (fall.gdshader), each a grid that follows the ballistic path from the lip
##    (`lip_speed` m/s out, gravity down), held `clearance` m in front of the terrain wherever the cliff
##    leans out (so a fall down a steep slope becomes a sliding cascade, not a sheet through the rock),
##    widening by `spread` toward the foot. Streaks fall with real timing; a glassy tongue at the lip; from
##    ~60 m on the sheet turns solid white, so from 300 m it reads as a white thread.
##  - Foot: `drop` 0 = found from below: the first WaterLake surface or ground the sheet reaches. A churn
##    disc of foam on the pool (only over a lake), an AmbientAir "spray" (bursts every ~1 s) and a
##    low AmbientAir "mist" cloud, and assets/shared/prefabs/ambient/sound_waterfall.tscn.
## Cost: layers x 2 x 8 x 20 triangles, alpha-blended (overdraw = the sheet's screen area x layers), a few
## dozen spray/mist particles. No collision (the player is kept out by the pool's wade walls or the cliff).

@export var width := 0.0
@export var drop := 0.0
@export var lip_speed := 1.6
@export var clearance := 0.5
@export var spread := 0.35
@export_range(1, 3) var layers := 2
@export var snap_to_river := true
@export var churn := true
@export var spray := true
@export var mist := true
@export var spray_amount := 24
@export var mist_amount := 3
@export var sound := true
@export var terrain: NodePath
@export_group("Look")
## Share of the lower sheet that is water rather than gaps.
@export var coverage := 0.58
@export var foam_color := Color(0.88, 0.9, 0.92)
@export_group("")

const SHADER := preload("res://core/kit/water/fall.gdshader")
const FOAM := preload("res://core/kit/water/textures/foam.png")
const STREAKS := preload("res://core/kit/water/textures/streaks.png")
const SOUND := "res://assets/shared/prefabs/ambient/sound_waterfall.tscn"
const G := 9.8
const COLS := 8
const ROWS := 20

var foot := Vector3.ZERO   # world, where the sheet meets the pool or ground
var _built := false


func _ready() -> void:
	if Engine.is_editor_hint(): return
	add_to_group("water_fall")
	# after rivers (which look for falls at their ends) have registered
	(func(): build.call_deferred()).call_deferred()


func build() -> void:
	if _built: return
	_built = true
	var g := WaterGround.find(self, terrain)
	var w := width
	if snap_to_river:
		for r in get_tree().get_nodes_in_group("water_river"):
			var rv := r as WaterRiver
			if rv == null: continue
			var e := rv.end_point()
			if Vector2(e.x - global_position.x, e.z - global_position.z).length() < 4.0:
				global_position = e
				var d := rv.end_dir()
				if d.length() > 0.1:
					global_basis = Basis.looking_at(d, Vector3.UP)
				if w <= 0.0: w = rv.end_width()
				break
	if w <= 0.0: w = 3.0
	var lip := global_position
	var f := -global_basis.z
	f.y = 0.0
	f = f.normalized()
	var side := Vector3(-f.z, 0.0, f.x)
	# ---- the centre line: time T at which the sheet reaches the pool or the ground
	var lake: WaterLake = null
	var T := 0.0
	if drop > 0.0:
		T = sqrt(2.0 * drop / G)
	else:
		var t := 0.02
		while t < 6.0:
			var p := lip + f * _fwd(g, lip, f, Vector3.ZERO, t) - Vector3(0, 0.5 * G * t * t, 0)
			var floor_y := g.h(p.x, p.z)
			lake = null
			for n in get_tree().get_nodes_in_group("water_lake"):
				var l := n as WaterLake
				if l and l.contains(p) and l.level() > floor_y:
					lake = l; floor_y = l.level()
			if p.y <= floor_y:
				T = t; break
			t += 0.02
		if T == 0.0: T = 2.0
	var fall_h := 0.5 * G * T * T
	foot = lip + f * _fwd(g, lip, f, Vector3.ZERO, T) - Vector3(0, fall_h, 0)
	if OS.get_environment("WANDER_WATER_DEBUG") != "":
		print("WaterFall %s: lip %s, toward %s, width %.1f, drop %.1f m in %.2f s, foot %s on %s" % [
			name, lip, f, w, fall_h, T, foot, lake.name if lake else "ground"])
	# ---- sheet cards
	for L in layers:
		var lw := w * (1.0 + 0.14 * L)
		var push := 0.22 * L
		var verts := PackedVector3Array()
		var norms := PackedVector3Array()
		var uv := PackedVector2Array()
		var uv2 := PackedVector2Array()
		var cols := PackedColorArray()
		var idx := PackedInt32Array()
		for c in COLS + 1:
			var a := float(c) / COLS * 2.0 - 1.0
			var prev := 0.0
			for r in ROWS + 1:
				var fr := float(r) / ROWS
				var t := T * (fr * 1.04)   # a little past the foot, under the pool's churn
				var x := a * lw * 0.5 * (1.0 + spread * fr)
				var off := side * x
				var fwd := maxf(_fwd(g, lip, f, Vector3.ZERO, t), prev)   # one path for every column: no saw-tooth
				prev = fwd
				var p := lip + off + f * (fwd + push) - Vector3(0, 0.5 * G * t * t, 0)
				verts.append(to_local(p))
				var tilt := f * 0.25 + Vector3.UP * (1.0 - fr) * 0.6
				norms.append((global_basis.inverse() * (f + tilt)).normalized())
				uv.append(Vector2(x, t))
				uv2.append(Vector2(fr, float(L)))
				cols.append(Color(1, absf(a), 0, 1))
		for c in COLS:
			for r in ROWS:
				var i0 := c * (ROWS + 1) + r
				var i1 := (c + 1) * (ROWS + 1) + r
				idx.append_array(PackedInt32Array([i0, i1, i1 + 1, i0, i1 + 1, i0 + 1]))
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = verts
		arr[Mesh.ARRAY_NORMAL] = norms
		arr[Mesh.ARRAY_TEX_UV] = uv
		arr[Mesh.ARRAY_TEX_UV2] = uv2
		arr[Mesh.ARRAY_COLOR] = cols
		arr[Mesh.ARRAY_INDEX] = idx
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		var mi := MeshInstance3D.new()
		mi.name = "_Sheet%d" % L
		mi.mesh = mesh
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.material_override = _mat({"layer": 0.37 * L, "speed": 1.0 + 0.18 * L,
			"coverage": coverage * (1.0 - 0.3 * L), "glassy": 0.22 + 0.1 * L})
		mi.material_override.render_priority = 2
		add_child(mi)
	# ---- foot
	var R := w * 0.8 + 1.5
	if churn and lake:
		var q := PlaneMesh.new()
		q.size = Vector2(R * 2.0, R * 2.0)
		var cm := MeshInstance3D.new()
		cm.name = "_Churn"
		cm.mesh = q
		cm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		cm.material_override = _mat({"mode": 1, "radius": R})
		cm.material_override.render_priority = 3
		add_child(cm)
		cm.global_position = Vector3(foot.x, lake.level() + 0.03, foot.z) + f * 0.6
	if spray:
		_air("spray", Vector3(w * 0.5, 0.2, 0.8), spray_amount, f * 0.6)
	if mist:
		_air("mist", Vector3(w * 0.3 + 0.5, 0.3, 1.5), mist_amount, f * 3.5)
	if sound:
		var s := (load(SOUND) as PackedScene).instantiate() as Node3D
		s.name = "_Sound"
		add_child(s)
		s.global_position = foot + Vector3(0, 1.0, 0)


## Forward distance of the sheet at time t: the free arc, or `clearance` in front of the ground at that
## height (searched out along f from the lip, at the card's sideways offset `off`).
func _fwd(g: WaterGround, lip: Vector3, f: Vector3, off: Vector3, t: float) -> float:
	var arc := lip_speed * t
	if not g.ok(): return arc
	var dy := 0.5 * G * t * t
	var d := 0.0
	while d < 40.0:
		var p := lip + off + f * d
		if g.h(p.x, p.z) < lip.y - dy - 0.05: break
		d += 0.25
	# hugging the lip edge at the top, `clearance` off the face once it has fallen a couple of metres
	return maxf(arc, d + clearance * smoothstep(0.0, 2.0, dy)) if d > 0.0 else arc


func _mat(extra: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = SHADER
	m.set_shader_parameter("streak_tex", STREAKS)
	m.set_shader_parameter("foam_tex", FOAM)
	m.set_shader_parameter("foam_color", foam_color)
	var lc := WaterGround.colors(self)
	m.set_shader_parameter("glow", lc[1] * 0.22)
	for k in extra:
		m.set_shader_parameter(k, extra[k])
	return m


func _air(kind: String, ext: Vector3, amount: int, at: Vector3) -> void:
	var a := AmbientAir.new()
	a.name = "_" + kind.capitalize()
	a.kind = kind
	a.extent = ext
	a.amount = amount
	a.period = 1.1
	a.seed = 3
	add_child(a)
	a.global_position = foot + at + Vector3(0, 0.2, 0)
	# draw after the sheet and churn (transparent order goes by priority first)
	for c in a.get_children():
		if c is GPUParticles3D and (c as GPUParticles3D).draw_pass_1:
			var m := (c as GPUParticles3D).draw_pass_1.surface_get_material(0)
			if m: m.render_priority = 4
