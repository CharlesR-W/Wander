extends "res://core/kit/door.gd"
## Hinged door whose handwheel has to be spun before the leaf moves (and is spun again after it shuts).
@export var wheel: NodePath
@export var wheel_turns := 1.5
@export var wheel_time := 1.1
func interact(player: Node) -> void:
	var w := get_node_or_null(wheel) as Node3D
	if locked or w == null:
		super(player)
		return
	if has_meta("busy"):
		return
	set_meta("busy", true)
	var opening := not _open
	var t := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	if not opening:
		t.tween_callback(func() -> void: super.interact(player))
		t.tween_interval(duration)
	t.tween_property(w, "rotation:z", w.rotation.z + TAU * wheel_turns * (1.0 if opening else -1.0), wheel_time)
	if opening:
		t.tween_callback(func() -> void: super.interact(player))
		t.tween_interval(duration)
	t.tween_callback(func() -> void: remove_meta("busy"))
