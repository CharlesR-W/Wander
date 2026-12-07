extends Node
## Observatory: the snow bowl under the glass deck is lit by the Indoors ambient of the dome bands (a
## steady floor that keeps the shelves readable at night) and by six cool fill omnis beside the plinth
## strip. White snow under that steady light glowed as brightly in a night storm as by day. This follows
## the Weather's current indoor-light energy (polar looks: blizzard 0.25, night_storm 0.08), like
## lib_storm_light.gd, and scales (1) the snow material's `daylight`, which multiplies only its ambient
## light (AO with no effect on direct light), so the lamps above still light it, and (2) the fill omnis'
## energy, and (3) the floor glass's reflection and tint. Polls twice a second, through transitions too; no kit change.

@export var snow_material: ShaderMaterial
## The deck's floor glass: its reflection and tint (lit by the same steady ambient) dim with k too,
## or the panes read as pale grey sheets over the dark snow at night.
@export var glass_material: ShaderMaterial
## Fill lights to dim with the weather (their authored energy is the day value).
@export var fills: Array[NodePath] = []
## Shorten the fills to `fills_range` and compute the rest of their reach in the snow shader (glow_*
## uniforms): the same light on the snow and on the steel beside them, at a fraction of the per-pixel cost.
@export var fills_in_shader := true
@export var fills_range := 2.5
## indoor_light_energy at which everything keeps its authored values
@export var day_energy := 0.25
## the darkest the ambient on the snow gets (fraction of the day value)
@export var floor_k := 0.15

var _refl0 := 0.0
var _tint0 := Color.WHITE
var _edge0 := Color.WHITE
var _lights: Array[Light3D] = []
var _e0: Array[float] = []
var _t := 0.0
var _last := -1.0


func _ready() -> void:
	if glass_material:
		_refl0 = float(_param(glass_material, "reflect_energy"))
		_tint0 = _param(glass_material, "tint")
		_edge0 = _param(glass_material, "edge_tint")
	for p in fills:
		var l := get_node_or_null(p) as Light3D
		if l:
			_lights.append(l)
			_e0.append(l.light_energy)
	if fills_in_shader and snow_material and _lights.size() > 0:
		var pos := PackedVector3Array()
		var col := PackedVector3Array()
		for l in _lights:
			var c := l.light_color.srgb_to_linear() * l.light_energy
			pos.append(l.global_position)
			col.append(Vector3(c.r, c.g, c.b))
		var o := _lights[0] as OmniLight3D
		snow_material.set_shader_parameter("glow_pos", pos)
		snow_material.set_shader_parameter("glow_col", col)
		snow_material.set_shader_parameter("glow_count", _lights.size())
		snow_material.set_shader_parameter("glow_inner", fills_range)
		if o:
			snow_material.set_shader_parameter("glow_range", o.omni_range)
			snow_material.set_shader_parameter("glow_att", o.omni_attenuation)
		for l in _lights:
			if l is OmniLight3D: (l as OmniLight3D).omni_range = minf((l as OmniLight3D).omni_range, fills_range)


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
	var k := clampf(e / day_energy, floor_k, 1.0)
	if snow_material:
		snow_material.set_shader_parameter("daylight", k)
		snow_material.set_shader_parameter("glow_k", k)
	if glass_material:
		glass_material.set_shader_parameter("reflect_energy", _refl0 * k)
		glass_material.set_shader_parameter("tint", Color(_tint0.r * k, _tint0.g * k, _tint0.b * k, _tint0.a))
		glass_material.set_shader_parameter("edge_tint", Color(_edge0.r * k, _edge0.g * k, _edge0.b * k, _edge0.a))
	for i in _lights.size():
		_lights[i].light_energy = _e0[i] * k


## A shader parameter's value, or the shader's default when the material doesn't set it.
func _param(m: ShaderMaterial, n: StringName) -> Variant:
	var v = m.get_shader_parameter(n)
	if v == null: v = RenderingServer.shader_get_parameter_default(m.shader.get_rid(), n)
	return v
