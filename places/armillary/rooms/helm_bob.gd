extends Node3D
## The plumb line barely moves: two slow swings at the period of its own length (about 4.3 s), a few millimetres at the plate.
@export var reach := 0.16        ## degrees
var _t := 0.0
func _process(dt: float) -> void:
	_t += dt
	rotation_degrees = Vector3(reach * sin(_t * 1.45) * (0.7 + 0.3 * sin(_t * 0.11)), 0.0, reach * 0.7 * sin(_t * 1.45 + 1.3))
