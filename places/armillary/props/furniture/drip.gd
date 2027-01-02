extends Node3D
## One drop a second from the cold-drip tower: falls `fall` metres, then waits for the next second.
@export var fall := 0.1
func _ready() -> void:
	var t := create_tween().set_loops()
	t.tween_callback(func() -> void: position.y = _y; scale = Vector3.ONE * 0.2)
	t.tween_property(self, "scale", Vector3.ONE, 0.55)
	t.tween_property(self, "position:y", _y - fall, sqrt(fall / 4.9)).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.tween_callback(func() -> void: scale = Vector3.ONE * 0.01)
	t.tween_interval(maxf(0.05, 0.45 - sqrt(fall / 4.9)))
@onready var _y := position.y
