@tool
extends MeshInstance3D
## The slow drifting cloud layer of the vista_* presets (assets/shared/environments/vista_drift.tscn,
## shader core/look/vista_drift.gdshader). It takes its settings from the parent Weather's current
## look: metadata `drift` = {opacity, coverage, lit_color, shade_color, energy, scale, stretch,
## wind_deg, speed} (any subset; the shader's instance uniforms). A look without `drift` hides it, so
## one preset scene can switch between looks (vista-sky's showroom, Weather transitions) safely.

var _state := "~"
var _t := 0.0


func _process(delta: float) -> void:
	_t -= delta
	if _t > 0.0: return
	_t = 0.5
	var w := get_parent()
	if w == null or w.get("state") == null: return
	var st: String = w.state
	if st == _state: return
	_state = st
	var look: Environment = null
	var lk = w.get("looks")
	if lk is Dictionary and lk.get(st) is Environment: look = lk[st]
	var d: Dictionary = look.get_meta("drift", {}) if look else {}
	visible = not d.is_empty()
	for k in d:
		set_instance_shader_parameter(k, d[k])
