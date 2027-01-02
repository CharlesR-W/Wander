@tool
extends Node3D
## The ship at 1:512. `halo_angle` turns the outer loop (the Halo) about its own pivots, in degrees; the real one reaches 25 each way.
@export_range(-25.0, 25.0) var halo_angle := 0.0:
	set(v): halo_angle = v; _apply()
const AXIS := Vector3(0.906, -0.395, 0.155)
func _ready() -> void:
	_apply()
func _apply() -> void:
	var h := get_node_or_null("Body/Halo") as Node3D
	if h: h.basis = Basis(AXIS.normalized(), deg_to_rad(halo_angle))
