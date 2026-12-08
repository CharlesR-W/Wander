@tool
class_name Actuator
extends StaticBody3D
## A lever, crank or push-button on [E] that makes something happen (docs/recipes/traversal.md).
## Origin = the ground (with `stand`, a timber post carries the mechanism at ~1 m) or, without
## `stand`, the mounting point on a wall; you operate it from its +Z side.
## On [E] it animates, then calls `method` on `target` (e.g. "toggle" on a Drawbridge or
## TrailGate, "interact" on a door) and/or plays `animation` on `animation_player` (forwards, then
## backwards on the next use). `one_shot` = works once. No puzzles: it just does the thing.
## For other kits (e.g. an events Sequence): `signal activated` fires when it is switched on,
## `deactivated` when a toggling one is switched back off (`toggles` = true; a button or a one_shot
## only ever activates); `trigger()` operates it from code exactly as [E] does; `is_on()` reads it.
const TM = preload("res://core/kit/traversal/timber_mesh.gd")

@export_enum("lever", "crank", "button") var kind := "lever":
	set(v): kind = v; _queue()
@export var target: NodePath
@export var method: StringName = &"toggle"
@export var animation_player: NodePath
@export var animation: StringName
@export var prompt := "Pull the lever"
@export var one_shot := false
@export var stand := true:
	set(v): stand = v; _queue()
@export var sound: AudioStream             ## played on use (e.g. sfx/out_creak_a.ogg)
@export var timber_material: Material:     ## trail_timber.tres
	set(v): timber_material = v; _queue()
@export var iron_material: Material:       ## trail_iron.tres
	set(v): iron_material = v; _queue()
@export var rope_material: Material:       ## trail_rope.tres (the crank's wound rope)
	set(v): rope_material = v; _queue()

signal activated
signal deactivated

@export var toggles := true                ## lever/crank: alternate on/off; false: every use activates

var _queued := false
var _arm: Node3D
var _busy := false
var _state := false
var _used := false

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _rebuild() -> void:
	_queued = false
	TM.clear(self)
	var base := Vector3(0, 1.0, 0) if stand else Vector3.ZERO
	var m := TM.new()
	var arm := TM.new()
	var shapes: Array = []
	if stand:
		m.timber("wood", Vector3(0, -0.4, -0.05), Vector3(0, 1.05, -0.05), 0.16, 0.16, Vector3.BACK, Vector2(0.3, 0))
		shapes.append({"pos": Vector3(0, 0.55, -0.05), "size": Vector3(0.2, 1.1, 0.2)})
	match kind:
		"lever":
			m.box("iron", base + Vector3(0, 0.0, 0.07), Vector3(0.16, 0.22, 0.06))           # quadrant plate
			m.tube("iron", base + Vector3(-0.06, 0, 0.1), base + Vector3(0.06, 0, 0.1), 0.02, 6, true)
			arm.tube("iron", Vector3.ZERO, Vector3(0, 0.55, 0), 0.016, 6)
			arm.pole("wood", Vector3(0, 0.5, 0), Vector3(0, 0.68, 0), 0.03, 6)                # grip
			shapes.append({"pos": base + Vector3(0, 0.25, 0.1), "size": Vector3(0.25, 0.7, 0.25)})
		"crank":
			m.pole("wood", base + Vector3(-0.2, 0, 0.1), base + Vector3(0.2, 0, 0.1), 0.11, 9)   # drum
			for sx: float in [-1.0, 1.0]:
				m.timber("wood", base + Vector3(sx * 0.23, -0.2, 0.1), base + Vector3(sx * 0.23, 0.12, 0.1), 0.04, 0.26, Vector3.BACK)
			m.rope("rope", base + Vector3(-0.15, -0.1, 0.1), base + Vector3(0.15, -0.1, 0.1), 0.06, 0.0, 1, 8)   # wound rope
			arm.tube("iron", Vector3(0, 0, 0), Vector3(0.12, 0, 0), 0.014, 6)
			arm.tube("iron", Vector3(0.12, 0, 0), Vector3(0.12, 0.22, 0), 0.014, 6)
			arm.pole("wood", Vector3(0.12, 0.22, 0), Vector3(0.24, 0.22, 0), 0.022, 6)
			shapes.append({"pos": base + Vector3(0, 0, 0.12), "size": Vector3(0.7, 0.6, 0.35)})
		_:
			m.timber("wood", base + Vector3(0, -0.1, 0.04), base + Vector3(0, 0.12, 0.04), 0.2, 0.06, Vector3.BACK)
			m.tube("iron", base + Vector3(0, 0, 0.07), base + Vector3(0, 0, 0.1), 0.06, 10, true)
			arm.tube("iron", Vector3(0, 0, 0), Vector3(0, 0, 0.04), 0.045, 10, true)
			shapes.append({"pos": base + Vector3(0, 0, 0.08), "size": Vector3(0.3, 0.35, 0.15)})
	m.commit(self, {"wood": timber_material, "iron": iron_material, "rope": rope_material}, true, timber_material)
	_arm = Node3D.new()
	_arm.name = "_Arm"
	var arm_at := {"lever": Vector3(0, 0, 0.1), "crank": Vector3(0.22, 0, 0.1), "button": Vector3(0, 0, 0.09)}
	_arm.position = base + (arm_at[kind] as Vector3)
	_arm.rotation_degrees.x = -35.0 if kind == "lever" else 0.0
	add_child(_arm, false, Node.INTERNAL_MODE_FRONT)
	arm.commit(_arm, {"wood": timber_material, "iron": iron_material}, true, iron_material)
	for s in shapes:
		var cs := CollisionShape3D.new()
		cs.name = "_Shape"
		var b := BoxShape3D.new(); b.size = s["size"]
		cs.shape = b; cs.position = s["pos"]
		add_child(cs, false, Node.INTERNAL_MODE_FRONT)

func interact(_player: Node) -> void:
	trigger()

func is_on() -> bool:
	return _state

## Operate it as the player's [E] does (animation, sound, target call, then the signal).
func trigger() -> void:
	if _busy or (one_shot and _used): return
	_busy = true
	_used = true
	_state = not _state if (toggles and kind != "button" and not one_shot) else true
	if sound:
		var p := AudioStreamPlayer3D.new(); p.stream = sound; add_child(p); p.global_position = _arm.global_position; p.play()
		p.finished.connect(p.queue_free)
	var tw := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	match kind:
		"lever":
			tw.tween_property(_arm, "rotation_degrees:x", 35.0 if (_state or not toggles) else -35.0, 0.6)
			if not toggles and not one_shot:   # springs back
				tw.tween_property(_arm, "rotation_degrees:x", -35.0, 0.5)
		"crank": tw.tween_property(_arm, "rotation_degrees:x", _arm.rotation_degrees.x + (720.0 if _state else -720.0), 2.0)
		_:
			tw.tween_property(_arm, "position:z", _arm.position.z - 0.03, 0.12)
			tw.tween_property(_arm, "position:z", _arm.position.z, 0.25)
	await tw.finished
	var t := get_node_or_null(target) if not target.is_empty() else null
	if t and method != &"" and t.has_method(method):
		t.call(method)
	var ap := get_node_or_null(animation_player) as AnimationPlayer if not animation_player.is_empty() else null
	if ap and animation != &"":
		if _state or one_shot: ap.play(animation)
		else: ap.play_backwards(animation)
	if one_shot:
		prompt = ""
	_busy = false
	if _state: activated.emit()
	else: deactivated.emit()
