extends Node
## Crossing v2: bias the storm toward a lull as the car nears the far room on the ride out, so the faint
## outline of the base is there when you step out, and let it close in again on the ride back.
## Only the Weather's `gust_range` (the lull..gust scale of the same storm) moves: no state change, so
## `change_only_when_unseen` doesn't apply. Does nothing while the gust is pinned (shots) or if the
## place has no Weather. The car's `progress` runs 0 at A (observatory) .. 1 at B (far room).

@export var car: NodePath
@export var lull_from := 0.55       ## ride-out progress where the lull starts to settle in
@export var lull_top := 0.12        ## top of gust_range while arriving at / docked at B (0 = deepest lull)
@export var ramp_seconds := 25.0    ## seconds for the top to move over its whole range

var _w: Node
var _car: Node3D
var _base := Vector2(0.0, 1.0)
var _hi := 1.0
var _prev := 0.0
var _target := -1.0


func _ready() -> void:
	await get_tree().process_frame
	_car = get_node_or_null(car) as Node3D
	for n in get_tree().current_scene.find_children("*", "Node3D", true, false):
		if n is Weather:
			_w = n
			break
	if _w == null or _car == null:
		set_process(false)
		return
	_base = _w.gust_range
	_hi = _base.y
	_prev = _car.progress


func _process(delta: float) -> void:
	var p: float = _car.progress
	var dp := p - _prev
	_prev = p
	var target := _base.y
	if (dp > 1e-6 and p > lull_from) or (absf(dp) <= 1e-6 and p > 0.98):
		target = lull_top   # running in toward B, or standing at B
	if target != _target:
		_target = target
		print("cr_ride_lull: gust top -> %.2f (progress %.2f)" % [target, p])
	_hi = move_toward(_hi, target, delta * absf(_base.y - lull_top) / maxf(ramp_seconds, 0.1))
	if _w.gust_pin < 0.0:
		_w.gust_range = Vector2(_base.x, _hi)
