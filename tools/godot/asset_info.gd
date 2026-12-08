extends SceneTree
## godot --headless --path . --script tools/godot/asset_info.gd -- res://path/model.gltf
## Prints the model's bounding box (metres, in its own space), pivot offset and mesh nodes as JSON.

func _initialize() -> void:
	_run.call_deferred()

func _run() -> void:
	# measure after a frame: under _init the imported scene's node transforms (Sketchfab models put
	# their mesh 15 m away and scaled 0.15) were not applied, so sizes came out in raw mesh units.
	var path: String = OS.get_cmdline_user_args()[0]
	var ps: PackedScene = load(path)
	if ps == null:
		print(JSON.stringify({"error": "cannot load " + path})); quit(1); return
	var root: Node3D = ps.instantiate()
	get_root().add_child(root)
	await process_frame
	var aabb := AABB(); var first := true
	var meshes := []
	var stack: Array = [root]
	while stack.size() > 0:
		var n: Node = stack.pop_back()
		stack.append_array(n.get_children())
		if n is MeshInstance3D:
			var a: AABB = n.global_transform * n.get_aabb()
			aabb = a if first else aabb.merge(a); first = false
			meshes.append({"node": str(root.get_path_to(n)), "size": [snappedf(a.size.x, 0.01), snappedf(a.size.y, 0.01), snappedf(a.size.z, 0.01)],
				"center": [snappedf(a.get_center().x, 0.01), snappedf(a.get_center().y, 0.01), snappedf(a.get_center().z, 0.01)]})
	var c := aabb.get_center()
	print(JSON.stringify({"path": path,
		"size_m": [snappedf(aabb.size.x, 0.01), snappedf(aabb.size.y, 0.01), snappedf(aabb.size.z, 0.01)],
		"min": [snappedf(aabb.position.x, 0.01), snappedf(aabb.position.y, 0.01), snappedf(aabb.position.z, 0.01)],
		"center": [snappedf(c.x, 0.01), snappedf(c.y, 0.01), snappedf(c.z, 0.01)],
		"meshes": meshes}))
	quit(0)
