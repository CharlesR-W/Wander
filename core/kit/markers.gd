@tool
extends Marker3D
## Kit markers. Set `kind`:
##  shot     — an intended view. `wander shots` renders from here (position = eye, -Z = look).
##  waypoint — somewhere the player must be able to reach. `wander walk` checks it.
##  spawn    — the player start (name the node "Spawn"; position on the floor, -Z = facing).
## Aiming without hand-writing rotation matrices: set `aim_at` (world point) and the marker
## turns to face it (yaw+pitch for shots, yaw only for spawn/waypoint). Position stays in `transform`.

@export_enum("shot", "waypoint", "spawn") var kind := "shot":
	set(v): kind = v; update_gizmos()
@export var aim := false:
	set(v): aim = v; _apply_aim()
@export var aim_at := Vector3.ZERO:
	set(v): aim_at = v; _apply_aim()
@export var fov := 60.0   ## vertical degrees; player uses 60 (~90 horizontal at 16:9, like Source)
@export_multiline var note := ""   ## what this view/goal is for (helps reviewers)

func _ready() -> void:
	add_to_group(kind)
	gizmo_extents = 0.4
	_apply_aim()

func _apply_aim() -> void:
	if not aim or not is_inside_tree():
		return
	var target := aim_at
	if kind != "shot":
		target.y = global_position.y
	if target.distance_to(global_position) > 0.01:
		look_at(target, Vector3.UP)
