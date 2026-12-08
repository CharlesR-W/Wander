@tool
class_name TriggerZone
extends Area3D
## Walk into it and something happens (docs/recipes/events.md). Calls `method` (default `trigger`,
## the event contract) on every node in `targets` when the player enters: a Sequence, a set piece,
## anything with that method. `once` (default): only the first time. `exit_method` (e.g. "reverse")
## is called on leaving. Without a CollisionShape3D child it makes a box of `size`, its base on the
## node's origin (so put the origin on the ground). Emits `activated` too, for scripts.

signal activated

@export var targets: Array[NodePath] = []
@export var method: StringName = &"trigger"
@export var once := true
@export var exit_method: StringName
## Seconds between entering and the call.
@export var delay := 0.0
@export var size := Vector3(4, 3, 4):
	set(v): size = v; _shape()

var _done := false


func _ready() -> void:
	_shape()
	if Engine.is_editor_hint(): return
	monitorable = false
	body_entered.connect(_on_enter)
	body_exited.connect(_on_exit)


func _shape() -> void:
	if not is_inside_tree(): return
	for c in get_children():
		if c is CollisionShape3D and not String(c.name).begins_with("_"): return
	var cs := get_node_or_null("_Box") as CollisionShape3D
	if cs == null:
		cs = CollisionShape3D.new()
		cs.name = "_Box"
		add_child(cs, false, Node.INTERNAL_MODE_FRONT)
	var b := BoxShape3D.new()
	b.size = size
	cs.shape = b
	cs.position = Vector3(0, size.y * 0.5, 0)


func _on_enter(body: Node) -> void:
	if _done or not body.is_in_group("player"): return
	_done = once
	if delay > 0.0: await get_tree().create_timer(delay).timeout
	activated.emit()
	_call(method)


func _on_exit(body: Node) -> void:
	if exit_method == &"" or not body.is_in_group("player"): return
	_call(exit_method)


func _call(m: StringName) -> void:
	for p in targets:
		var n := get_node_or_null(p)
		if n and n.has_method(m): n.call(m)
