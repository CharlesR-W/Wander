extends Node3D
## A small thing worked with [E]: a lever, a bell push, a bolt. It swings to `degrees` about `axis` and comes back.
## Put a StaticBody3D child with this as `target`, or call press(). `ring` is an optional AudioStreamPlayer3D.
signal pressed
@export var axis := Vector3(1, 0, 0)
@export var degrees := 60.0
@export var ring: NodePath
var _b: Basis
func _ready() -> void:
	_b = transform.basis
func press() -> void:
	var t := create_tween()
	t.tween_method(_to, 0.0, 1.0, 0.18)
	t.tween_callback(_strike)
	t.tween_interval(0.25)
	t.tween_method(_to, 1.0, 0.0, 0.5)
func _to(k: float) -> void:
	transform.basis = _b * Basis(axis.normalized(), deg_to_rad(degrees) * k)
func _strike() -> void:
	var a := get_node_or_null(ring) as AudioStreamPlayer3D
	if a:
		a.play()
	pressed.emit()
