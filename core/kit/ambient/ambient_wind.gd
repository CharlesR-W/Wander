class_name AmbientWind
extends Node
## The place's wind for the ambient-life kit (docs/recipes/ambient-life.md). Drop ONE in a place (or
## instance assets/shared/prefabs/ambient/wind.tscn). It:
##  - drives every material that has the shared wind uniforms (core/kit/ambient/wind.gdshaderinc: grass,
##    foliage converted by WindSway, anything else that includes it): direction, strength, and the
##    travelling gust pattern (wind_scroll), so all plants agree on where the gust is;
##  - with `adopt_grass`, swaps Terrain/Treeline foliage cards (core/look/foliage.gdshader) to
##    core/kit/ambient/grass_wind.gdshader at runtime (same parameters), so existing grass sways in gusts
##    without terrain.gd changing;
##  - gives the other ambient nodes (clouds, birds, air) the wind: AmbientWind.find(node) then
##    `velocity()`, `gust_at(pos)`, `local_gust`, `dir3()`.
## Direction: `toward_deg` is the way the wind blows, 0 = toward -Z, clockwise from above (as Treeline's
## arc_center). If the place's Weather has a wind (its look's `precip_wind`, storm states), that wins.
## Cost: a few shader-parameter sets per frame; the sway itself is a few ALU ops per vertex.

@export_range(0.0, 360.0) var toward_deg := 40.0
## m/s the gust pattern travels across the ground (a breeze 3-5, a strong wind 8+).
@export var speed := 4.0
## 0 calm .. 1 breeze .. 2 strong: scales every plant's sway and the air particles' drift.
@export_range(0.0, 3.0) var strength := 1.0
## Size of a gust patch, m.
@export var gust_size := 26.0
## Swap foliage.gdshader cards (Terrain grass, Treeline) to the wind version at runtime.
@export var adopt_grass := true
## Take direction and speed from the Weather's current wind when it has one.
@export var follow_weather := true

const WIND_GRASS := preload("res://core/kit/ambient/grass_wind.gdshader")
const OLD_FOLIAGE := "res://core/look/foliage.gdshader"

var scroll := Vector2.ZERO
var local_gust := 0.5        # gust value at the camera, 0..1
var _dir := Vector2(0, -1)
var _speed := 4.0
var _mats: Array[ShaderMaterial] = []
var _seen := {}
var _weather: Node = null


static func find(from: Node) -> AmbientWind:
	if from == null or not from.is_inside_tree(): return null
	return from.get_tree().get_first_node_in_group("ambient_wind") as AmbientWind


## The camera the player (or the harness) is looking through.
static func camera_of(from: Node) -> Camera3D:
	if from == null or not from.is_inside_tree() or Engine.is_editor_hint(): return null
	var h := from.get_node_or_null("/root/Harness")
	if h and h.get("active") and h.get("_perf_sv") and is_instance_valid(h.get("_perf_sv")):
		return (h.get("_perf_sv") as Node).get_child(0) as Camera3D
	return from.get_viewport().get_camera_3d()


func _enter_tree() -> void:
	add_to_group("ambient_wind")


func _ready() -> void:
	if Engine.is_editor_hint(): return
	_weather = get_tree().get_first_node_in_group("weather")
	_update_dir()
	get_tree().node_added.connect(_on_node_added)
	_scan.call_deferred(get_tree().current_scene)


func _update_dir() -> void:
	var a := deg_to_rad(toward_deg)
	_dir = Vector2(sin(a), -cos(a))
	_speed = speed
	if follow_weather and _weather:
		var cur = _weather.get("_cur")
		if cur is Dictionary and cur.has("precip_wind"):
			var w: Vector3 = cur["precip_wind"]
			var h := Vector2(w.x, w.z)
			if h.length() > 0.2:
				_dir = h.normalized()
				_speed = maxf(speed, h.length() * 0.6)


func dir3() -> Vector3:
	return Vector3(_dir.x, 0.0, _dir.y)


## Air velocity near the camera (m/s): direction x speed, swelling with the local gust.
func velocity() -> Vector3:
	return dir3() * _speed * strength * (0.45 + 0.8 * local_gust)


## Same noise as wind.gdshaderinc wind_gust(): 0 lull .. 1 gust at a world position.
func gust_at(p: Vector3) -> float:
	var q := (Vector2(p.x, p.z) - scroll) / gust_size
	var n := _vnoise(q) * 0.65 + _vnoise(q * 2.3 + Vector2(17, 5)) * 0.35
	return smoothstep(0.32, 0.78, n)


static func _hash(p: Vector2) -> float:
	var p3 := Vector3(p.x, p.y, p.x) * 0.1031
	p3 = Vector3(p3.x - floorf(p3.x), p3.y - floorf(p3.y), p3.z - floorf(p3.z))
	p3 += Vector3.ONE * p3.dot(Vector3(p3.y, p3.z, p3.x) + Vector3.ONE * 33.33)
	var v := (p3.x + p3.y) * p3.z
	return v - floorf(v)


static func _vnoise(p: Vector2) -> float:
	var i := p.floor()
	var f := p - i
	var u := f * f * (Vector2(3, 3) - 2.0 * f)
	var a := _hash(i)
	var b := _hash(i + Vector2(1, 0))
	var c := _hash(i + Vector2(0, 1))
	var d := _hash(i + Vector2(1, 1))
	return lerpf(lerpf(a, b, u.x), lerpf(c, d, u.x), u.y)


func register(m: ShaderMaterial) -> void:
	if m and not _seen.has(m):
		_seen[m] = true
		_mats.append(m)


func _on_node_added(n: Node) -> void:
	if n is GeometryInstance3D: _check(n)


func _scan(n: Node) -> void:
	if n == null: return
	if n is GeometryInstance3D: _check(n)
	for c in n.get_children(true): _scan(c)


func _check(gi: GeometryInstance3D) -> void:
	var list: Array = [gi.material_override]
	if gi is MeshInstance3D:
		var mi := gi as MeshInstance3D
		for s in mi.get_surface_override_material_count():
			list.append(mi.get_surface_override_material(s))
	for m in list:
		if not (m is ShaderMaterial) or (m as ShaderMaterial).shader == null: continue
		var sm := m as ShaderMaterial
		if adopt_grass and sm.shader.resource_path == OLD_FOLIAGE:
			var keep := {}
			for u in sm.shader.get_shader_uniform_list():
				keep[u["name"]] = sm.get_shader_parameter(u["name"])
			sm.shader = WIND_GRASS
			for k in keep:
				if k != "sway" and keep[k] != null: sm.set_shader_parameter(k, keep[k])
		if _has_wind(sm.shader): register(sm)


var _shader_has := {}
func _has_wind(s: Shader) -> bool:
	if not _shader_has.has(s):
		_shader_has[s] = s.code.contains("wind.gdshaderinc") or s.code.contains("uniform vec2 wind_scroll")
	return _shader_has[s]


func _process(delta: float) -> void:
	if Engine.is_editor_hint(): return
	_update_dir()
	scroll += _dir * _speed * delta
	var cam := camera_of(self)
	if cam: local_gust = gust_at(cam.global_position)
	for m in _mats:
		if not is_instance_valid(m): continue
		m.set_shader_parameter("wind_driven", true)
		m.set_shader_parameter("wind_scroll", scroll)
		m.set_shader_parameter("wind_dir", _dir)
		m.set_shader_parameter("wind_speed", _speed)
		m.set_shader_parameter("wind_strength", strength)
		m.set_shader_parameter("wind_gust_size", gust_size)
