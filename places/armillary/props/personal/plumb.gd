@tool
extends Node3D
## Hangs true: keeps its -Y along the world's down, whatever the deck is doing, with a little swing.
@export var damping := 0.6
@export var stiffness := 30.0
var _dir := Vector3.DOWN
var _vel := Vector3.ZERO

func _process(delta: float) -> void:
	var p := get_parent() as Node3D
	if p == null:
		return
	var d := minf(delta, 0.05)
	_vel += ((Vector3.DOWN - _dir) * stiffness - _vel * damping) * d
	_dir = (_dir + _vel * d).normalized()
	var local := (p.global_basis.orthonormalized().inverse() * _dir).normalized()
	quaternion = Quaternion(Vector3.DOWN, local)
