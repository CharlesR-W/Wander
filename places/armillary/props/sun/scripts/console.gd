@tool
extends Node3D
## The operator's console. The three current needles drift a little as the loops work; the centre-field needle never does.
## `halo_turn` is the turn of the Halo in degrees (-25..25) on its own dial. Call set_reading("Inner" | "Middle" | "Halo", 0..1) to drive a needle.
@export var alive := true
@export_range(-25.0, 25.0) var halo_turn := -9.0:
	set(v): halo_turn = v; _pose()
@export_range(0.0, 2.0) var level := 1.0:
	set(v): level = v; _pose()
var readings := {"Inner": 0.42, "Middle": 0.36, "Halo": 0.68}
func _ready() -> void:
	for l: Light3D in find_children("*", "Light3D", true, false):
		l.light_specular = 0.05  # the desk lamp would otherwise burn a white patch into the enamel
	_pose()
	set_process(alive and not Engine.is_editor_hint())
func set_reading(which: String, v: float) -> void:
	readings[which] = v
func _process(_dt: float) -> void:
	_pose()
func _pose() -> void:
	if not is_inside_tree(): return
	var t := Time.get_ticks_msec() * 0.001 if alive and not Engine.is_editor_hint() else 0.0
	var k := 0
	for n: String in readings:
		k += 1
		var wob := 0.05 * sin(t * 0.31 * k + k) + 0.025 * sin(t * 0.83 + 2.0 * k)
		_needle("Panel%s/Needle" % n, lerpf(50.0, -50.0, clampf(float(readings[n]) * minf(level, 1.0) + wob * level, 0.0, 1.0)))
		var s := get_node_or_null("Body/Panel%s/Scope" % n) as GeometryInstance3D
		if s: s.set_instance_shader_parameter("level", level)
	_needle("PanelTurn/Needle", -halo_turn * 2.0)
func _needle(path: String, deg: float) -> void:
	var n := get_node_or_null("Body/" + path) as Node3D
	if n: n.rotation_degrees.z = deg
