extends Node
## adv-isles layout probe (not part of the game):
##   ~/.local/opt/godot/Godot_v4.7.2-stable_linux.x86_64 --headless --path . res://places/adv-isles/tools/probe.tscn
## Prints each island's top, bridge-end suggestions between route pairs, and the spire's wall radius.

const PAIRS := [["Landing", "Rotunda"], ["Rotunda", "Spire"], ["Spire", "Orchard"], ["Orchard", "Bell"], ["Bell", "Mill"]]

func _ready() -> void:
	var scene := (load("res://places/adv-isles/place.tscn") as PackedScene).instantiate()
	add_child(scene)
	await get_tree().process_frame
	await get_tree().process_frame
	var set_: IsleSet = scene.get_node("Isles")
	if OS.get_environment("PROBE_GEO") != "":
		for _i in 5: await get_tree().process_frame
		var q: Array[Node] = [scene]
		while not q.is_empty():
			var n: Node = q.pop_front()
			q.append_array(n.get_children(true))
			if n is GeometryInstance3D and (n as GeometryInstance3D).is_visible_in_tree():
				var ab: AABB = (n as GeometryInstance3D).global_transform * (n as VisualInstance3D).get_aabb()
				var c := ab.get_center()
				var d := c - Vector3(-4.6, 50.1, -6.5)
				var yaw := rad_to_deg(atan2(d.x, -d.z))
				var el := rad_to_deg(atan2(d.y, Vector2(d.x, d.z).length()))
				if absf(yaw + 8) < 12 and el > 12 and el < 40:
					print("GEO %s c=%s yaw %.1f el %.1f size %s" % [n.get_path(), c, yaw, el, ab.size])
		get_tree().quit()
		return
	if OS.get_environment("PROBE_STAIR") != "":
		for _i in 6: await get_tree().process_frame
		var sp := (scene as Node3D).get_world_3d().direct_space_state
		var st := scene.get_node("SpireStair")
		for i in range(0, mini(st.path_pts.size(), 60), 3):

			var c: Vector3 = st.to_global(st.path_pts[i])
			var o: Vector3 = st.path_dir[i]
			var dn := sp.intersect_ray(PhysicsRayQueryParameters3D.create(c + Vector3.UP * 2.5, c + Vector3.DOWN * 1.0))
			var msg := "%3d y %.2f" % [i, c.y]
			if not dn.is_empty():
				msg += " floor %.2f (%s)" % [dn.position.y - c.y, dn.collider.get_parent().name]
			for h: float in [0.4, 1.2]:
				var a := c + Vector3.UP * h + o * 0.4
				var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(a, a - o * 2.5))
				msg += " in@%.1f %s" % [h, ("%.2f %s" % [a.distance_to(r.position) - 0.4, r.collider.get_parent().name]) if not r.is_empty() else "-"]
			print("ST ", msg)
		get_tree().quit()
		return
	if OS.get_environment("PROBE_GRID") != "":
		for _i in 6: await get_tree().process_frame
		var sp := (scene as Node3D).get_world_3d().direct_space_state
		var st := scene.get_node("SpireStair")
		for i in range(8, 40, 2):
			var c: Vector3 = st.to_global(st.path_pts[i])
			var o: Vector3 = st.path_dir[i]
			var row := "G %2d y%.2f:" % [i, c.y]
			for k in range(-7, 8):
				var q := c + o * (k * 0.15)
				var r := sp.intersect_ray(PhysicsRayQueryParameters3D.create(q + Vector3.UP * 2.2, q + Vector3.UP * 0.1, 0xFFFFFFFF))
				row += (" %+.2f%s" % [r.position.y - c.y, String(r.collider.get_parent().name).left(2)]) if not r.is_empty() else "   ---"
			print(row)
		get_tree().quit()
		return
	if OS.get_environment("PROBE_NAV") != "":
		# Bake the walk navmesh (harness settings) around the spire and test each stair point.
		for _i in 4: await get_tree().process_frame
		var nm := NavigationMesh.new()
		nm.agent_radius = 0.3; nm.agent_height = 1.75; nm.agent_max_climb = 0.15; nm.agent_max_slope = 44.0
		nm.cell_size = 0.2; nm.cell_height = 0.05
		nm.sample_partition_type = NavigationMesh.SAMPLE_PARTITION_LAYERS
		nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_STATIC_COLLIDERS
		nm.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_ROOT_NODE_CHILDREN
		nm.filter_baking_aabb = AABB(Vector3(-18, 45, -104), Vector3(40, 40, 34))
		var src := NavigationMeshSourceGeometryData3D.new()
		NavigationServer3D.parse_source_geometry_data(nm, src, scene)
		NavigationServer3D.bake_from_source_geometry_data(nm, src)
		var reg := NavigationRegion3D.new()
		reg.navigation_mesh = nm
		add_child(reg)
		var map: RID = reg.get_navigation_map()
		NavigationServer3D.map_set_cell_size(map, 0.2)
		NavigationServer3D.map_set_cell_height(map, 0.05)
		NavigationServer3D.map_set_use_async_iterations(map, false)
		for _i in 30: await get_tree().process_frame
		print("NAV polys ", nm.get_polygon_count())
		var stt := scene.get_node("SpireStair")
		print("LANDING ", stt.to_global(stt.top_landing_center), " end ", stt.to_global(stt.path_pts[stt.path_pts.size() - 1]), " dir ", stt.path_dir[stt.path_pts.size() - 1])
		var vv := nm.get_vertices()
		for pi in nm.get_polygon_count():
			var poly := nm.get_polygon(pi)
			var inb := false
			var txt := ""
			for vi in poly:
				var v: Vector3 = vv[vi]
				if v.x > -6 and v.x < 1 and v.z > -89 and v.z < -82: inb = true
				txt += " (%.1f,%.2f,%.1f)" % [v.x, v.y, v.z]
			if inb and OS.get_environment("PROBE_POLY") != "": print("POLY ", pi, txt)
		var st := scene.get_node("SpireStair")
		var s0: Vector3 = st.to_global(st.path_pts[0])
		var tests: Array[Vector3] = []
		for i in range(196, st.path_pts.size(), 2): tests.append(st.to_global(st.path_pts[i]))
		var lc: Vector3 = stt.to_global(stt.top_landing_center) + Vector3(0, 0.25, 0)
		for k in 9: tests.append(lc.lerp(Vector3(6, 80.48, -88), k / 8.0))
		tests.append(Vector3(1.9, 59.6, -97.65)); tests.append(Vector3(11.96, 70.7, -81.6)); tests.append(Vector3(-2.27, 78.3, -86.1))
		for i in tests.size():
			var c: Vector3 = tests[i]
			var path := NavigationServer3D.map_get_path(map, s0, c, true)
			var e: Vector3 = path[path.size() - 1] if path.size() > 0 else Vector3.ZERO
			print("NP %3d %s reach %s gap %.2f" % [i, c, e, e.distance_to(c)])
		get_tree().quit()
		return
	if OS.get_environment("PROBE_SNAP") != "":
		for grp in ["Props", "Views", "Events"]:
			var g := scene.get_node_or_null(grp)
			if g == null: continue
			for n in g.get_children():
				if n is Node3D and n.has_meta("snap"):
					var w: Vector3 = n.global_position
					print("SNAP %s %s %.3f" % [grp, n.name, set_.ground_at(Vector3(w.x, w.y + 3.0, w.z))])
		get_tree().quit()
		return
	for isle: FloatingIsland in set_.isles():
		print("%s: top world %.2f" % [isle.name, isle.global_position.y + isle.top_y()])
	for pr in PAIRS:
		var a: FloatingIsland = set_.get_node(pr[0])
		var b: FloatingIsland = set_.get_node(pr[1])
		var ea := a.edge_toward(b.global_position)
		var eb := b.edge_toward(a.global_position)
		print("%s -> %s: %s .. %s  span %.1f  (local a %s, b %s)" % [pr[0], pr[1], ea, eb, Vector2(ea.x - eb.x, ea.z - eb.z).length(), a.to_local(ea), b.to_local(eb)])
	var sp: FloatingIsland = set_.get_node("Spire")
	for y in [-30, -25, -20, -15, -10, -5, -1]:
		var s := "spire y %d:" % y
		for ang in range(0, 360, 30):
			s += " %.1f" % sp.wall_at(y, ang)
		print(s)
	var st := scene.get_node_or_null("SpireStair")
	if st:
		var pp: PackedVector3Array = st.path_pts
		print("stair: %d pts, start %s (world %s) end %s (world %s), end angle dir %s" % [pp.size(), pp[0], st.to_global(pp[0]), pp[pp.size()-1], st.to_global(pp[pp.size()-1]), st.path_dir[pp.size()-1]])
	if st:
		for i in range(0, st.path_pts.size(), 20):
			print("stair[%d] world %s out %s" % [i, st.to_global(st.path_pts[i]), st.path_dir[i]])
	for e in OS.get_environment("PROBE_EDGES").split(";", false):
		var nm := e.split(":")[0]
		var c := e.split(":")[1].split(",")
		var isl: FloatingIsland = set_.get_node(nm)
		var tgt := Vector3(float(c[0]), isl.global_position.y, float(c[1]))
		var ep := isl.edge_toward(tgt, 0.6)
		var dir := (tgt - isl.global_position); dir.y = 0
		print("EDGE %s toward %s: %s yaw %.1f" % [nm, e, ep, rad_to_deg(atan2(-dir.x, -dir.z))])
	var extra := OS.get_environment("PROBE_PTS")
	for t in extra.split(";", false):
		var c := t.split(",")
		var p := Vector3(float(c[0]), 200, float(c[1]))
		print("ground %s -> %.2f" % [t, set_.ground_at(Vector3(p.x, float(c[2]) if c.size() > 2 else 200.0, p.z))])
	get_tree().quit()
