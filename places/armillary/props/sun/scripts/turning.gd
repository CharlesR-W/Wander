@tool
extends Node3D
## Turns its listed children slowly (tape reels, memory drum). `rpm` 0 stops them.
@export var rpm := 5.0
@export var parts: PackedStringArray = ["Body/ReelA", "Body/ReelB"]
@export var axis := Vector3(0, 0, 1)
## Seconds running, then seconds waiting, as a tape does between blocks. 0 = never waits.
@export var run_time := 0.0
@export var wait_time := 0.0
var _speed := 0.0
func _process(dt: float) -> void:
	if Engine.is_editor_hint(): return
	var go := true
	if run_time > 0.0: go = fmod(Time.get_ticks_msec() * 0.001, run_time + wait_time) < run_time
	_speed = move_toward(_speed, rpm if go else 0.0, dt * absf(rpm) * 1.5)
	for p in parts:
		var n := get_node_or_null(p) as Node3D
		if n: n.rotate_object_local(axis, _speed * TAU / 60.0 * dt)
