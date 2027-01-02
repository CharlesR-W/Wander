extends Node3D
## Pointer of a car indicator: turns about its own Z to where the car is on its loop. Give it the GondolaRing
## (`ring`); it reads `ring.car.angle`. With no ring it stays at `parked` (degrees, clockwise from the top).
@export var ring: NodePath
@export var parked := 10.8
@export var clockwise := true
var _shown := 0.0
func _ready() -> void:
	_shown = parked
	_put()
func _process(dt: float) -> void:
	var r := get_node_or_null(ring)
	var want := parked
	if r and r.get("car"):
		want = float(r.get("car").get("angle"))
	var d := wrapf(want - _shown, -180.0, 180.0)
	if absf(d) > 0.01:
		_shown = wrapf(_shown + d * minf(1.0, dt * 4.0), 0.0, 360.0)
		_put()
func _put() -> void:
	rotation_degrees.z = -_shown if clockwise else _shown
