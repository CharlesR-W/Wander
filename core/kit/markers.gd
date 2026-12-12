@tool
extends Marker3D
## Kit markers. Set `kind`:
##  shot     — an intended view. `wander shots` renders from here (position = eye, -Z = look).
##  waypoint — somewhere the player must be able to reach. `wander walk` checks it.
##  spawn    — the player start (name the node "Spawn"; position on the floor, -Z = facing).
##  teleport — a named destination in the pause menu's "Go to" list (`label`, listed by `order`).
##             Position on the floor, -Z = facing, clear of doors and props: the player lands here.
##             `wander teleports <slug>` jumps to each one and checks the landing.
## Aiming without hand-writing rotation matrices: set `aim_at` (a point in the space of the scene the
## marker was authored in, so wings instanced elsewhere keep their aims) and the marker
## turns to face it (yaw+pitch for shots, yaw only for spawn/waypoint). Position stays in `transform`.

@export_enum("shot", "waypoint", "spawn", "teleport") var kind := "shot":
	set(v): kind = v; update_gizmos()
@export var aim := false:
	set(v): aim = v; _apply_aim()
@export var aim_at := Vector3.ZERO:
	set(v): aim_at = v; _apply_aim()
## Waypoints: position in the walk route (1, 2, 3…); teleports: position in the "Go to" list.
## 0 = after the numbered ones, in tree order. Waypoints go ON the floor: `walk` checks the arrival height too.
@export var order := 0
## Teleports: the name shown in the pause menu (the node name if empty).
@export var label := ""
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
	if owner is Node3D and owner != self:
		target = (owner as Node3D).global_transform * aim_at
	if kind != "shot":
		target.y = global_position.y
	if target.distance_to(global_position) > 0.01:
		look_at(target, Vector3.UP)
