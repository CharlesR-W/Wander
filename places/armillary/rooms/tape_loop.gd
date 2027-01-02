extends PathFollow3D
## The white splice riding a tape loop (rooms/tape_loop.tscn). Progress 0 is the head of the machine: each time the
## splice gets there, the recorded call plays.
@export var speed := 0.19          ## metres of tape a second (7.5 inches)
@export var start := 0.55          ## where on the loop it begins, 0..1
var _n := 0.0
func _ready() -> void:
	_n = (get_parent() as Path3D).curve.get_baked_length()
	progress = start * _n
func _process(dt: float) -> void:
	var p := progress + speed * dt
	if p >= _n:
		var c := get_node_or_null("../../Call") as AudioStreamPlayer3D
		if c: c.play()
	progress = fposmod(p, _n)
