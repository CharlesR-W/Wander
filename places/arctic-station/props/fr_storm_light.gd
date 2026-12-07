extends Node
## Far room: follows the Weather's indoor-light energy (polar looks: blizzard 0.25, night_storm 0.08) and
## scales the storm glass (`light` uniform of fr_glass) and the grey window lights with it, so at night the
## windows go dark instead of glowing and no grey "daylight" comes in. Polls twice a second; no kit change.

@export var glass_material: ShaderMaterial
@export var lights: Array[NodePath] = []
## indoor_light_energy at which everything keeps its authored values
@export var day_energy := 0.25

var _base := {}
var _t := 0.0
var _last := -1.0


func _ready() -> void:
	for p in lights:
		var l := get_node_or_null(p) as Light3D
		if l: _base[l] = l.light_energy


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
	var k := clampf(e / day_energy, 0.0, 1.5)
	# squared: at night (k ~0.3) the panes go properly dark, inside and seen from outside
	if glass_material: glass_material.set_shader_parameter("light", clampf(k * k, 0.05, 1.2))
	# the window lights fall off faster still (k squared) and are off below a fifth of the day storm, so
	# at night no grey patch lies on the floor and nothing lights the cladding seen from the base
	for l in _base:
		l.light_energy = _base[l] * k * k
		l.visible = k * k > 0.2
