extends Node3D
## Wind vane: points into a steady wind and shivers.
@export var degrees := 5.0
var _b: Basis
var _t := 0.0
func _ready() -> void:
	_b = basis
func _process(dt: float) -> void:
	_t += dt
	basis = _b * Basis(Vector3.UP, deg_to_rad(degrees) * (sin(_t * 1.7) * 0.5 + sin(_t * 7.3) * 0.3 + sin(_t * 17.0) * 0.15))
