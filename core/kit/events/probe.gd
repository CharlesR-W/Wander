extends Node
## Checks a place's events without rendering or ears (docs/recipes/events.md "Checking"):
##   WANDER_PLACE=res://places/<slug>/place.tscn [WANDER_FIRE=Name,Name] [WANDER_SECONDS=30] \
##     ~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --fixed-fps 30 --path . res://core/kit/events/probe.tscn
## Loads the place as in play (the player at Spawn), lists every Sequence with its length, calls
## `trigger()` on the named nodes (default: every Sequence not driven by another), then steps
## WANDER_SECONDS of game time at 30 fps and prints each sequence's playhead once a second and when
## it starts or finishes. WANDER_TRIGGERS=1 instead sets things off the way the player does: the
## player is put in each TriggerZone in turn, and for each GazeTrigger stood in its zone (or 20 m off)
## with a camera on it for its `hold` + 0.5 s; each reports whether it fired.

func _ready() -> void:
	var path := OS.get_environment("WANDER_PLACE")
	if path == "":
		print("set WANDER_PLACE=res://places/<slug>/place.tscn"); get_tree().quit(1); return
	var scene := (load(path) as PackedScene).instantiate()
	add_child(scene)
	for i in 5: await get_tree().process_frame
	var seqs := get_tree().get_nodes_in_group("event_sequence")
	for s in seqs:
		var q := s as Sequence
		print("sequence %s: %.1f s, %d steps%s%s" % [q.get_path(), q.length(), q.steps.size(),
			" (driven)" if q._driven else "", " loop" if q.loop else ""])
		q.started.connect(func(f): print("  %6.2f s  %s started %s" % [_now(), q.name, "forward" if f else "backward"]))
		q.finished.connect(func(f): print("  %6.2f s  %s finished %s" % [_now(), q.name, "forward" if f else "backward"]))
	var names := OS.get_environment("WANDER_FIRE")
	var fire: Array = []
	if OS.get_environment("WANDER_TRIGGERS") != "":
		await _triggers(scene)
	elif names != "":
		for n in names.split(","):
			var node := scene.find_child(n.strip_edges(), true, false)
			if node == null: print("no node named ", n)
			else: fire.append(node)
	else:
		fire = seqs.filter(func(s): return not s._driven)
	_t0 = Time.get_ticks_msec()
	for n in fire:
		print("  %6.2f s  trigger() %s" % [_now(), n.name])
		n.trigger()
	var secs := float(OS.get_environment("WANDER_SECONDS")) if OS.get_environment("WANDER_SECONDS") != "" else 30.0
	for f in int(secs * 30):
		await get_tree().process_frame
		_frames += 1
		if _frames % 30 == 0:
			var line := []
			for s in seqs:
				if s.is_running(): line.append("%s %.1f" % [s.name, s.t])
			if not line.is_empty(): print("  %6.2f s  running: %s" % [_now(), ", ".join(line)])
	for s in seqs:
		print("end: %s t=%.2f done=%s" % [s.name, s.t, s.is_done()])
	get_tree().quit()


var _t0 := 0
var _frames := 0


func _triggers(scene: Node) -> void:
	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player == null:
		print("no player"); return
	for z in scene.find_children("*", "Area3D", true, false).filter(func(n): return n is TriggerZone):
		var fired := [false]
		z.activated.connect(func(): fired[0] = true)
		player.global_position = (z as Node3D).global_position + Vector3(0, 0.1, 0)
		for i in 20: await get_tree().physics_frame
		await get_tree().create_timer(z.delay + 0.2).timeout
		print("  zone %s: %s" % [z.get_path(), "fired" if fired[0] else "NOT fired"])
		player.global_position = Vector3(0, -1000, 0)   # out of every zone
		for i in 4: await get_tree().physics_frame
	for g in scene.find_children("*", "Node3D", true, false).filter(func(n): return n is GazeTrigger):
		var fired := [false]
		g.activated.connect(func(): fired[0] = true)
		var gp: Vector3 = (g as Node3D).global_position
		var at: Vector3 = gp + Vector3(0, 2, 20)
		var zone := g.get_node_or_null(g.zone) as Node3D if not g.zone.is_empty() else null
		if zone:
			# the zone's edge nearest the thing, 1 m inside (a crest: the brow you look over)
			at = zone.global_position
			var to := Vector3(gp.x - at.x, 0, gp.z - at.z).normalized()
			var half: Vector3 = zone.size * 0.5 if zone is TriggerZone else Vector3(1, 1, 1)
			at += to * maxf(minf(absf(half.x / maxf(absf(to.x), 0.001)), absf(half.z / maxf(absf(to.z), 0.001))) - 1.0, 0.0)
		at = _ground(at)
		player.global_position = at + Vector3(0, 0.1, 0)
		var cam := Camera3D.new()
		add_child(cam)
		cam.global_position = at + Vector3(0, 1.62, 0)
		cam.look_at((g as Node3D).global_position)
		cam.current = true
		for i in int((g.hold + 0.5) * 30): await get_tree().process_frame
		print("  gaze %s: %s" % [g.get_path(), "fired" if fired[0] else "NOT fired"])
		cam.queue_free()
	# [E] on levers, cranks and bells (anything with interact() that drives a Sequence)
	for n in scene.find_children("*", "", true, false):
		var drives: Node = null
		if n is Sequence and n.has_method("interact"): drives = n
		elif n.has_method("interact") and n.get("target") is NodePath and not (n.get("target") as NodePath).is_empty():
			drives = n.get_node_or_null(n.get("target"))
		if drives == null or not drives is Sequence: continue
		var was: bool = (drives as Sequence).is_running() or (drives as Sequence).is_done()
		n.interact(player)
		for i in 75: await get_tree().process_frame
		var now: bool = (drives as Sequence).is_running() or (drives as Sequence).is_done()
		print("  [E] %s -> %s: %s" % [n.get_path(), drives.name, "started" if now and not was else ("already going" if was else "NOT started")])

func _ground(p: Vector3) -> Vector3:
	var q := PhysicsRayQueryParameters3D.create(p + Vector3(0, 60, 0), p - Vector3(0, 200, 0))
	var hit := get_viewport().get_world_3d().direct_space_state.intersect_ray(q)
	return hit["position"] if hit else p


func _now() -> float:
	return _frames / 30.0
