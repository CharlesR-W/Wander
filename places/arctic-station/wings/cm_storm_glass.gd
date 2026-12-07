extends Node
## Commons: the outside face of the storm glass (fr_glass.gdshader `outside_color`, seen from outside the
## base) follows the Weather's indoor-light energy (blizzard 0.25, night_storm 0.08), so at night the
## south windows read as dark glass with the lit room behind instead of pale squares. Only `outside_color`
## is touched; the inside face is left to lib_storm_light.gd. Polls twice a second; no kit change.

@export var glass_material: ShaderMaterial
## indoor_light_energy at which the glass keeps its authored outside colour
@export var day_energy := 0.25

var _out0 := Color.WHITE
var _t := 0.0
var _last := -1.0


func _ready() -> void:
	if glass_material == null or glass_material.shader == null: return
	var v = glass_material.get_shader_parameter("outside_color")
	if v == null: v = RenderingServer.shader_get_parameter_default(glass_material.shader.get_rid(), "outside_color")
	if v is Color: _out0 = v


func _process(delta: float) -> void:
	_t -= delta
	if _t > 0.0 or glass_material == null: return
	_t = 0.5
	var w := get_tree().get_first_node_in_group("weather")
	if w == null: return
	var cur = w.get("_cur")
	if typeof(cur) != TYPE_DICTIONARY: return
	var e := float(cur.get("indoor_light_energy", day_energy))
	if absf(e - _last) < 0.002: return
	_last = e
	var k := clampf(e / day_energy, 0.0, 1.0)
	k *= k   # night (k ~0.32) -> ~0.1: near-black glass
	glass_material.set_shader_parameter("outside_color", Color(_out0.r * k, _out0.g * k, _out0.b * k, _out0.a))
