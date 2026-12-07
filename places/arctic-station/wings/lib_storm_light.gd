extends Node
## Library: the vault's snow and glass materials are unshaded (lit by "daylight" baked into the
## material), so at night they would glow. This follows the Weather's current indoor-light energy
## (polar looks: blizzard 0.25, night_storm 0.08) and scales the materials' `daylight` and the
## glass `reflect_energy` / `tint` with it, through transitions too. Polls twice a second; no kit change.

@export var snow_material: ShaderMaterial
@export var glass_material: ShaderMaterial
## indoor_light_energy at which the materials keep their authored values
@export var day_energy := 0.25

var _snow0 := 0.0
var _refl0 := 0.0
var _tint0 := Color.WHITE
var _edge0 := Color.WHITE
var _t := 0.0
var _last := -1.0


func _ready() -> void:
	_snow0 = _param(snow_material, "daylight")
	_refl0 = _param(glass_material, "reflect_energy")
	_tint0 = _pcolor(glass_material, "tint")
	_edge0 = _pcolor(glass_material, "edge_tint")


## A shader parameter's value, or the shader's default when the material doesn't set it.
func _param(m: ShaderMaterial, n: StringName) -> float:
	if m == null or m.shader == null: return 0.0
	var v = m.get_shader_parameter(n)
	if v == null: v = RenderingServer.shader_get_parameter_default(m.shader.get_rid(), n)
	return float(v) if v != null else 0.0


func _pcolor(m: ShaderMaterial, n: StringName) -> Color:
	if m == null or m.shader == null: return Color.WHITE
	var v = m.get_shader_parameter(n)
	if v == null: v = RenderingServer.shader_get_parameter_default(m.shader.get_rid(), n)
	return v if v is Color else Color.WHITE


func _process(delta: float) -> void:
	_t -= delta
	if _t > 0.0: return
	_t = 0.5
	var w := get_tree().get_first_node_in_group("weather")
	if w == null: return
	var cur = w.get("_cur")
	if typeof(cur) != TYPE_DICTIONARY: return
	var e := float(cur.get("indoor_light_energy", day_energy))
	if absf(e - _last) < 0.002: return
	_last = e
	var k := clampf(e / day_energy, 0.15, 1.5)
	if snow_material: snow_material.set_shader_parameter("daylight", _snow0 * k)
	if glass_material:
		glass_material.set_shader_parameter("reflect_energy", _refl0 * k)
		var kc := minf(k, 1.0)
		glass_material.set_shader_parameter("tint", Color(_tint0.r * kc, _tint0.g * kc, _tint0.b * kc, _tint0.a))
		glass_material.set_shader_parameter("edge_tint", Color(_edge0.r * kc, _edge0.g * kc, _edge0.b * kc, _edge0.a))
