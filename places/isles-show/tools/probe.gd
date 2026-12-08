extends Node
## Headless checks for isles-show (not part of the game):
##   ~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --fixed-fps 30 --path . res://places/isles-show/tools/probe.tscn
## WANDER_PROBE=info (default): build times, ground heights, bridge-end suggestions.
## WANDER_PROBE=void: VoidReturn: stand, walk off the edge, check the player is put back.

func _ready() -> void:
	var t0 := Time.get_ticks_msec()
	var scene := (load("res://places/isles-show/place.tscn") as PackedScene).instantiate()
	add_child(scene)
	await get_tree().process_frame
	await get_tree().process_frame
	print("load+build %d ms" % (Time.get_ticks_msec() - t0))
	var mode := OS.get_environment("WANDER_PROBE")
	if mode == "void":
		await _void(scene)
	elif mode == "deck":
		for i in 5: await get_tree().physics_frame
		var space := (scene as Node3D).get_world_3d().direct_space_state
		var a := Vector3(44.0, 0, -29.33); var b := Vector3(50.0, 0, -33.33)
		for k in 31:
			var p := a.lerp(b, k / 30.0)
			var q := PhysicsRayQueryParameters3D.create(p + Vector3.UP * 70, p + Vector3.UP * 30)
			var hits := []
			var r := space.intersect_ray(q)
			while not r.is_empty() and hits.size() < 6:
				hits.append("%.2f %s" % [r.position.y, r.collider.get_parent().name + "/" + r.collider.name])
				q.from = r.position + Vector3.DOWN * 0.01
				r = space.intersect_ray(q)
			print("%5.1f %5.1f: %s" % [p.x, p.z, ", ".join(hits)])
	else:
		_info(scene)
	get_tree().quit()


func _info(scene: Node) -> void:
	var set_: IsleSet = scene.get_node("Isles")
	for isle: FloatingIsland in set_.isles():
		var mi := isle.get_children(true).filter(func(n): return n is MeshInstance3D)
		var tris := 0
		for m in mi: tris += (m as MeshInstance3D).mesh.get_faces().size() / 3
		var tufts := 0
		for n in isle.get_children(true):
			if n is MultiMeshInstance3D: tufts += n.multimesh.instance_count
		print("%s: top_y %.2f world top %.2f  tris %d  tufts %d  aabb %s" % [isle.name, isle.top_y(), isle.global_position.y + isle.top_y(), tris, tufts, str((mi[0] as MeshInstance3D).get_aabb()) if mi.size() > 0 else "-"])
	var a: FloatingIsland = set_.get_node("Landing")
	var b: FloatingIsland = set_.get_node("Orchard")
	var ea := a.edge_toward(b.global_position)
	var eb := b.edge_toward(a.global_position)
	print("bridge suggestion: from %s to %s  local %s %s" % [ea, eb, a.to_local(ea), b.to_local(eb)])
	for p in [Vector3(-6, 0, 6), Vector3(9, 0, -5), Vector3(58, 0, -38), Vector3(72, 0, -48), Vector3(64, 0, -44), Vector3(80, 0, -60), Vector3(-2, 0, 14), Vector3(33, 52, -22)]:
		print("ground %s -> %.2f (height_at %.2f)" % [p, set_.ground_at(p + Vector3.UP * 50), set_.height_at(p.x, p.z)])
	var br := scene.get_node("Bridge")
	print("bridge ends: ", br._ends().slice(0, 2))


func _void(scene: Node) -> void:
	var vr: VoidReturn = scene.get_node("VoidReturn")
	var pl := get_tree().get_first_node_in_group("player") as CharacterBody3D
	for i in 60: await get_tree().physics_frame
	print("standing at %s on_floor %s; safe %s floor_t %.2f proc %s player %s solid %s" % [pl.global_position, pl.is_on_floor(), vr._safe, vr._floor_t, vr.is_physics_processing(), vr._player, vr._solid_round(pl.global_position) if vr._player else null])
	var safe := vr._safe
	# walk off the Landing's far (west) side
	pl.global_position = Vector3(-28, 52, 10)
	for i in 30 * 16:
		await get_tree().physics_frame
		if i % 15 == 0: print("  t %.1f s  y %.1f  returns %d  fade %.2f" % [i / 30.0, pl.global_position.y, vr.returns, vr._rect.color.a])
	print("after: at %s vel %s returns %d (safe was %s)" % [pl.global_position, pl.velocity, vr.returns, safe])
	# step onto the bridge and fall from it: the safe spot must stay on the island
	var br_mid := Vector3(33, 54, -22)
	pl.global_position = br_mid
	for i in 30 * 2: await get_tree().physics_frame
	print("on bridge at %s floor %s; safe %s" % [pl.global_position, pl.is_on_floor(), vr._safe])
	# fall from the bridge: back to the last solid spot (the bridge must not have counted)
	pl.global_position = Vector3(33, 54, -26)
	for i in 30 * 16: await get_tree().physics_frame
	print("after bridge fall: at %s returns %d safe %s" % [pl.global_position, vr.returns, vr._safe])
