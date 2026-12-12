class_name VoidReturn
extends Node
## Catches a player who falls off the world (docs/recipes/floating-isles.md). Nothing in the player or
## Place handles falling, so a place with drops into a void needs one of these (prefab
## assets/shared/prefabs/isles/void_return.tscn, anywhere in the scene).
##  - While the player (group "player") stands on a floor with floor all round it (four rays `margin` m
##    out, each finding ground within 1.2 m below the feet) for `hold` s, that spot is remembered as
##    safe. A lip, a rope bridge or a narrow ledge never counts, so a fall puts you back a step inside
##    the last solid ground you stood on, facing the way you faced there.
##  - Below `fall_y` (world y; e.g. the cloud top - 5) the screen fades to `color` over `fade_out` s,
##    the player is put back with zero velocity, and the view fades in over `fade_in` s. With no safe
##    spot yet, the Spawn marker.
## Inert under the harness (shots, walk, perf).

@export var fall_y := -5.0
@export var hold := 0.5
@export var margin := 0.8
@export var color := Color(0.94, 0.93, 0.92)
@export var fade_out := 0.7
@export var fade_in := 1.2

var _player: CharacterBody3D
var _safe := Vector3.INF
var _safe_yaw := 0.0
var _floor_t := 0.0
var _air_t := 0.0
var _busy := false
var _rect: ColorRect
## How many times the player has been brought back (for checks).
var returns := 0


func _ready() -> void:
	if Engine.is_editor_hint() or Harness.active:
		set_physics_process(false)
		return
	var layer := CanvasLayer.new()
	layer.layer = 90
	_rect = ColorRect.new()
	_rect.color = Color(color.r, color.g, color.b, 0.0)
	_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(_rect)
	add_child(layer)
	Wander.player_teleported.connect(_on_player_teleported)


## A teleport destination is safe ground: remember it, so a fall soon after doesn't send the player back
## to where they jumped from.
func _on_player_teleported(player: Node3D) -> void:
	_safe = player.global_position
	_safe_yaw = player.rotation.y
	_floor_t = 0.0
	_air_t = 0.0


func _physics_process(delta: float) -> void:
	if _player == null or not is_instance_valid(_player):
		_player = get_tree().get_first_node_in_group("player") as CharacterBody3D
		if _player == null: return
	if _busy: return
	if _fallen():
		_bring_back()
		return
	# is_on_floor() flickers on a trimesh while standing still: allow 0.25 s off it
	_air_t = 0.0 if _player.is_on_floor() else _air_t + delta
	if _air_t < 0.25 and _solid_round(_player.global_position):
		_floor_t += delta
		if _floor_t >= hold and _air_t == 0.0:
			_safe = _player.global_position
			_safe_yaw = _player.rotation.y
	else:
		_floor_t = 0.0


## Override for other catch conditions (core/kit/fall_return.gd: inside a box).
func _fallen() -> bool:
	return _player.global_position.y < fall_y


## Floor under four points `margin` m out from the feet?
func _solid_round(feet: Vector3) -> bool:
	var space := _player.get_world_3d().direct_space_state
	for k in 4:
		var a := k * TAU / 4.0 + 0.4
		var p := feet + Vector3(cos(a), 0, sin(a)) * margin
		var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 0.5, p + Vector3.DOWN * 1.2)
		q.exclude = [_player.get_rid()]
		if space.intersect_ray(q).is_empty(): return false
	return true


func _bring_back() -> void:
	_busy = true
	var tw := create_tween()
	tw.tween_property(_rect, "color:a", 1.0, fade_out)
	await tw.finished
	var to := _safe
	var yaw := _safe_yaw
	if to == Vector3.INF:
		var spawn := get_tree().current_scene.find_child("Spawn", true, false) as Node3D if get_tree().current_scene else null
		to = spawn.global_position if spawn else Vector3(0, fall_y + 50.0, 0)
		yaw = spawn.global_rotation.y if spawn else 0.0
	if is_instance_valid(_player):
		_player.velocity = Vector3.ZERO
		_player.global_position = to + Vector3.UP * 0.05
		_player.rotation.y = yaw
	returns += 1
	for i in 3: await get_tree().physics_frame
	var tw2 := create_tween()
	tw2.tween_property(_rect, "color:a", 0.0, fade_in)
	await tw2.finished
	_floor_t = 0.0
	_busy = false
