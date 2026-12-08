@tool
class_name GazeTrigger
extends Node3D
## Look at something for a moment and something happens (docs/recipes/events.md): the reveal that
## starts when you crest the hill and look. Put the node ON the thing to be looked at (a door, a
## pool's centre, a far tower). When the player's view stays on it for `hold` seconds, it calls
## `method` (default `trigger`) on every node in `targets` and emits `activated`.
## "On it": the view direction passes within `radius` m of the point (or within `min_angle_deg` of
## it, whichever is wider, so a far thing needs no pixel-perfect aim), the player is between
## `min_distance` and `max_distance` away, inside `zone` if one is given (a TriggerZone or any
## Area3D on the crest), and with `need_sight` nothing solid is in between (one ray every 0.2 s).
## Looking away resets the timer. Inert under the harness (shots set events by marker instead).

signal activated

@export var targets: Array[NodePath] = []
@export var method: StringName = &"trigger"
@export var once := true
## Seconds the view must rest on it.
@export var hold := 1.2
## Size of the thing (m): looking anywhere within this of the point counts.
@export var radius := 3.0
@export var min_angle_deg := 6.0
@export var min_distance := 0.0
@export var max_distance := 400.0
## Optional Area3D the player must stand in.
@export var zone: NodePath
@export var need_sight := true

var _t := 0.0
var _ray_t := 0.0
var _clear := false
var _done := false


func _ready() -> void:
	if Engine.is_editor_hint() or Harness.active:
		set_process(false)


func _process(delta: float) -> void:
	if _done: return
	var cam := get_viewport().get_camera_3d()
	if cam == null or not _player_in_zone():
		_t = 0.0; return
	var eye := cam.global_position
	var to := global_position - eye
	var d := to.length()
	if d < min_distance or d > max_distance or d < 0.01:
		_t = 0.0; return
	var fwd := -cam.global_basis.z
	var ang := fwd.angle_to(to / d)
	var allow := maxf(atan(radius / d), deg_to_rad(min_angle_deg))
	if ang > allow:
		_t = 0.0; return
	if need_sight:
		_ray_t -= delta
		if _ray_t <= 0.0:
			_ray_t = 0.2
			_clear = _sight(eye, d)
		if not _clear:
			_t = 0.0; return
	_t += delta
	if _t < hold: return
	_done = once
	_t = 0.0
	activated.emit()
	for p in targets:
		var n := get_node_or_null(p)
		if n and n.has_method(method): n.call(method)


func _player_in_zone() -> bool:
	if zone.is_empty(): return true
	var a := get_node_or_null(zone) as Area3D
	if a == null: return true
	for b in a.get_overlapping_bodies():
		if b.is_in_group("player"): return true
	return false


func _sight(eye: Vector3, d: float) -> bool:
	var space := get_world_3d().direct_space_state
	var stop := eye.lerp(global_position, clampf(1.0 - radius / d, 0.0, 1.0))
	var q := PhysicsRayQueryParameters3D.create(eye, stop)
	for p in get_tree().get_nodes_in_group("player"):
		if p is CollisionObject3D: q.exclude = [(p as CollisionObject3D).get_rid()]
	return space.intersect_ray(q).is_empty()
