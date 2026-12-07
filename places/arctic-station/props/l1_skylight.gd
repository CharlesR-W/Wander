extends Node3D
## Daylight that follows the place's Weather (core/kit/weather.gd), e.g. down the L-1 light well.
## Author Light3D children for the default storm ("blizzard"); `states` scales them per weather state as
## Color(r, g, b, energy multiplier). State changes ease over `seconds`; unknown states keep the last value.
## Gusts: the light dims by up to `gust_depth` as the storm gusts. It follows the Weather's own gust
## value (sampled every 0.25 s) when the Weather has one, else drifts at random, one ease every
## gust_seconds.x..y. No per-frame script work.
@export var states: Dictionary = {
	"blizzard": Color(1.0, 1.0, 1.0, 1.0),
	"overcast_hail": Color(1.0, 1.0, 1.0, 1.35),
	"storm_dusk": Color(0.95, 0.95, 1.0, 0.55),
	"night_storm": Color(0.6, 0.72, 1.0, 0.0),
	"night": Color(0.6, 0.72, 1.0, 0.1),
	"clear": Color(1.08, 1.06, 1.02, 2.2),
}
@export var seconds := 4.0
@export_range(0.0, 0.9) var gust_depth := 0.25
@export var gust_seconds := Vector2(3.0, 10.0)
## Optional ShaderMaterial (glass_clear-style) whose tint and reflection colours follow the same colour x
## energy, so the lantern goes dark at night from inside and out (the shader is unshaded).
@export var glass: ShaderMaterial
## The glass never goes darker than this fraction (at night it still reads as a pane, not a hole).
@export var glass_floor := 0.12
## Optional unshaded StandardMaterials (lightbox storm views) whose albedo follows the energy, down to `pane_floor`.
@export var panes: Array = []
@export var pane_floor := 0.4

var _base := {}
var _k := Color(1, 1, 1, 1)
var _g := 1.0
var _tween: Tween
var _gust: Tween
var _weather: Node


func _sample_gust() -> void:
	var g = _weather.get("_gust")
	if g != null:
		_set_gust(1.0 - gust_depth * clampf(float(g), 0.0, 1.0))


func _ready() -> void:
	for c in get_children():
		if c is Light3D:
			_base[c] = [c.light_color, c.light_energy]
	_hook.call_deferred()


func _hook() -> void:
	var w := get_tree().get_first_node_in_group("weather")
	if w != null:
		w.state_changed.connect(_on_state)
		_apply(states.get(String(w.state), _k))
	else:
		_apply(_k)
	if gust_depth > 0.0:
		if w != null and w.get("_gust") != null:
			_weather = w
			var t := Timer.new()
			t.wait_time = 0.25
			t.timeout.connect(_sample_gust)
			add_child(t)
			t.start()
		else:
			_next_gust()


func _on_state(s: String) -> void:
	if not states.has(s):
		return
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_method(_apply, _k, states[s], seconds)


func _next_gust() -> void:
	_gust = create_tween()
	_gust.tween_method(_set_gust, _g, randf_range(1.0 - gust_depth, 1.0),
			randf_range(gust_seconds.x, gust_seconds.y)).set_trans(Tween.TRANS_SINE)
	_gust.finished.connect(_next_gust)


func _set_gust(g: float) -> void:
	_g = g
	_apply(_k)


func _apply(k: Color) -> void:
	_k = k
	for l: Light3D in _base:
		var b: Array = _base[l]
		var c: Color = b[0]
		if l.has_meta("night"):
			l.light_energy = float(b[1]) * clampf(1.0 - k.a, 0.0, 1.0)
			l.visible = l.light_energy > 0.002
			continue
		l.light_color = Color(c.r * k.r, c.g * k.g, c.b * k.b)
		l.light_energy = float(b[1]) * k.a * _g
		l.visible = l.light_energy > 0.002
	for m in panes:
		var sm := m as StandardMaterial3D
		if sm == null:
			continue
		if not sm.has_meta("_l1_base"):
			sm.set_meta("_l1_base", sm.albedo_color)
		var bc: Color = sm.get_meta("_l1_base")
		var e := clampf(k.a * (0.85 + 0.15 * _g), pane_floor, 1.0)
		sm.albedo_color = Color(bc.r * e, bc.g * e, bc.b * e, bc.a)
	if glass:
		var g := clampf(k.a * (0.6 + 0.4 * _g), glass_floor, 1.0)
		for pname: String in ["tint", "sky_reflect", "ground_reflect", "edge_tint"]:
			var key: String = "_glass_" + pname
			if not has_meta(key):
				var v = glass.get_shader_parameter(pname)
				if v == null:
					continue
				set_meta(key, v)
			var t: Color = get_meta(key)
			glass.set_shader_parameter(pname, Color(t.r * k.r * g, t.g * k.g * g, t.b * k.b * g, t.a))
