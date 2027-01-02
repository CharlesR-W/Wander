extends Node3D
## Turns steadily about its own Y axis (reels, chart drums, rollers).
@export var deg_per_s := 30.0
func _process(dt: float) -> void:
	rotate_object_local(Vector3.UP, deg_to_rad(deg_per_s) * dt)
