extends Node3D
## Turns its children (out_tower's two lighthouse beams) slowly about Y. One flash every
## 180 / degrees_per_second seconds from any side.
@export var degrees_per_second := 24.0

func _process(delta: float) -> void:
	rotate_y(deg_to_rad(degrees_per_second) * delta)
