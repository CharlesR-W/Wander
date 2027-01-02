extends SceneTree
## Lists which parts of one drum reach into the walking space over a line of spots, nearest first.
## godot --headless --path . --script res://places/arm-drum/tools/blocktest.gd -- listen  -3.0,3.0  -4.4,3.0  -0.52   (drum, from across,run, to across,run, floor level)
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var g := OS.get_cmdline_user_args()
	var dr: Node3D = load("res://places/armillary/parts/drum/drum_%s.tscn" % g[0]).instantiate()
	dr.transform = Transform3D.IDENTITY
	root.add_child(dr)
	await process_frame
	await process_frame
	var A := g[1].split_floats(","); var B := g[2].split_floats(","); var y := float(g[3])
	var todo := dr.get_children(true); var i := 0
	while i < todo.size(): todo.append_array(todo[i].get_children(true)); i += 1
	var seen := {}
	for k: Node in todo:
		var tris := PackedVector3Array()
		if k is MeshInstance3D and k.mesh: for v in k.mesh.get_faces(): tris.append(k.global_transform * v)
		elif k is CollisionShape3D and k.shape: for v in k.shape.get_debug_mesh().get_faces() if k.shape is ConcavePolygonShape3D else _hull(k.shape): tris.append(k.global_transform * v)
		for t in range(0, tris.size() - 2, 3):
			for a in 13:
				for b in 13 - a:
					var q := tris[t] + (tris[t + 1] - tris[t]) * a / 12.0 + (tris[t + 2] - tris[t]) * b / 12.0
					if q.y < y + 0.2 or q.y > y + 1.75: continue
					for s in 15:
						var c := Vector2(A[0], -A[1]).lerp(Vector2(B[0], -B[1]), s / 14.0)
						if absf(q.x - c.x) < 0.1 and absf(q.z - c.y) < 0.1:
							var key := "%s at %.2f along" % [dr.get_path_to(k), s / 14.0]
							if g.size() > 4 and not seen.has(key): print("TRI ", key, " ", tris[t], tris[t + 1], tris[t + 2])
							var r: Vector2 = seen.get(key, Vector2(99, -99)); seen[key] = Vector2(minf(r.x, q.y - y), maxf(r.y, q.y - y))
	for key: String in seen: print("HIT ", key, "  %.2f..%.2f m above the floor" % [seen[key].x, seen[key].y])
	quit()
func _hull(s: Shape3D) -> PackedVector3Array: return s.get_debug_mesh().get_faces()
