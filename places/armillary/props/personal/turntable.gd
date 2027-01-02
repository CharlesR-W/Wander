@tool
extends MeshInstance3D
## The record. `playing` turns it at 78 rpm.
@export var playing := false

func _process(delta: float) -> void:
	if playing:
		rotate_y(-TAU * 78.0 / 60.0 * delta)
