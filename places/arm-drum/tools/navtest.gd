extends SceneTree
## Bakes each of the six drums alone, with its links, and says whether every floor and every landing joins into one walkable piece.
## godot --headless --path . --script res://places/arm-drum/tools/navtest.gd [-- helm lens]
func _init() -> void: _go.call_deferred()
func _go() -> void:
	var stops: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://places/armillary/parts/drum/stops.json"))
	var ids := OS.get_cmdline_user_args()
	if ids.is_empty(): ids = PackedStringArray(["stores", "long", "helm", "listen", "chart", "lens"])
	for id in ids:
		if id == "pieces": continue
		var d: Node3D = load("res://places/armillary/parts/drum/drum_%s.tscn" % id).instantiate()
		d.transform = Transform3D.IDENTITY
		root.add_child(d)
		await process_frame
		await process_frame
		var src := NavigationMeshSourceGeometryData3D.new()
		var nm := NavigationMesh.new()
		nm.agent_radius = 0.3; nm.agent_height = 1.75; nm.agent_max_climb = 0.15; nm.agent_max_slope = 44; nm.cell_size = 0.05; nm.cell_height = 0.05
		nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_BOTH
		NavigationServer3D.parse_source_geometry_data(nm, src, d)
		NavigationServer3D.bake_from_source_geometry_data(nm, src)
		var vs := nm.get_vertices(); var par := range(vs.size())
		var find := func(i: int) -> int:
			while par[i] != i: i = par[i]
			return i
		for p in nm.get_polygon_count():
			var poly := nm.get_polygon(p)
			for k in range(1, poly.size()): par[find.call(poly[k])] = find.call(poly[0])
		# the piece each floor belongs to: the one holding most of the vertices at that level inside the drum
		var main := -1; var line := ""
		for f: Dictionary in d.floors:
			var n := {}
			for i in vs.size():
				if absf(vs[i].y - float(f["level"])) < 0.12 and absf(vs[i].x) < 3.5:
					var g: int = find.call(i); n[g] = int(n.get(g, 0)) + 1
			var best := -1
			for g: int in n: if best < 0 or n[g] > n[best]: best = g
			if main < 0: main = best
			line += " %s" % ("ok" if best == main and best >= 0 else "CUT OFF")
		print(id, "  floors:", line)
		for key: String in stops:
			if not key.begins_with(id + "/"): continue
			var o: Array = stops[key]["landing"]; var z: Array = stops[key]["z"]
			var q := Vector3(o[0] + z[0] * 2.0, o[1], -(o[2] + z[1] * 2.0)); var near := INF; var far := INF    # just past the landing's back door
			for i in vs.size():
				var s := vs[i].distance_to(q)
				if find.call(i) == main: near = minf(near, s)
				else: far = minf(far, s)
			print("   ", key, "  walkable floor joined to the drum starts ", "%.2f m from the landing's door (other pieces %.2f)" % [near, far])
		if "pieces" in OS.get_cmdline_user_args():                       # where each separate piece lies
			var box := {}
			for i in vs.size():
				var g: int = find.call(i); var q := Vector3(vs[i].x, vs[i].y, -vs[i].z)
				box[g] = (box[g] as AABB).expand(q) if box.has(g) else AABB(q, Vector3.ZERO)
			for g: int in box:
				var b: AABB = box[g]
				if b.size.length() > 1.0: print("      piece%s  across %.1f..%.1f  level %.2f..%.2f  run %.1f..%.1f" % [" (main)" if g == main else "", b.position.x, b.end.x, b.position.y, b.end.y, b.position.z, b.end.z])
		d.queue_free()
		await process_frame
	quit()
