extends Node3D
## A needle or hanging thing that never quite settles: small sum-of-sines swing about a local axis.
@export var axis := Vector3(0, 0, 1)
@export var degrees := 2.0
@export var period := 3.0
@export var phase := 0.0
var _b: Basis
var _t := 0.0
func _ready() -> void:
	_b = basis
func _process(dt: float) -> void:
	_t += dt
	var w := TAU * _t / period + phase
	basis = _b * Basis(axis.normalized(), deg_to_rad(degrees) * (sin(w) * 0.7 + sin(w * 2.37 + phase) * 0.3))
