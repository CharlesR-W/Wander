@tool
extends Node3D
## Two maps of the same ground. `blink` swaps them on both tubes, so anything that is in one and not the other jumps.
@export var blink := false:
	set(v): blink = v; _apply()
func _ready() -> void:
	_apply()
func _apply() -> void:
	for i in 2:
		var s := get_node_or_null("Body/Tube%d" % i) as GeometryInstance3D
		if s: s.set_instance_shader_parameter("channel", (i + int(blink)) % 2)
	var l := get_node_or_null("Body/Lever") as Node3D
	if l: l.rotation_degrees.z = -28.0 if blink else 28.0
