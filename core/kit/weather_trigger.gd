extends Area3D
## Asks the place's Weather (core/kit/weather.gd) for a state when the player enters.
## Give it a CollisionShape3D. With the Weather's `change_only_when_unseen`, the change waits until
## the player is somewhere windowless.
## mode "advance": request the next state of the Weather's `advance_sequence` instead of `state`.
## Use it with `once = false` in concealed spaces: the Weather ignores an advance until the sky has
## been seen since its last change, so one underground stretch advances the sky once, in either
## direction of travel.
@export_enum("state", "advance") var mode := "state"
@export var state := "clear"
## Seconds; < 0 uses the Weather's transition_time.
@export var seconds := -1.0
@export var once := true

var _done := false

func _ready() -> void:
	body_entered.connect(_on_body)

func _on_body(b: Node) -> void:
	if _done or not b.is_in_group("player"): return
	for n in get_tree().current_scene.find_children("*", "Node3D", true, false):
		if n is Weather:
			if mode == "advance": n.advance(seconds)
			else: n.set_state(state, seconds)
			break
	_done = once
