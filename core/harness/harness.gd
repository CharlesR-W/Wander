extends Node
## Off-screen test harness. Inactive unless launched with `-- --harness=<job.json>`
## (the `wander` CLI does this). Runs the job's tasks against one place scene, writes
## PNGs + report.json into job.out, then quits. Tasks:
##   shots — render every Marker3D(kind=shot) + the spawn view (+ job.views)
##   plan  — top-down height-coded plan, with marker positions for overlay
##   walk  — bake navmesh, drive the REAL player controller spawn -> each waypoint,
##           record route, stuck/fall events, and walkthrough frames
##   perf  — GPU frame time at each shot view
##   bake  — bake VoxelGI nodes and save their data

var active := false
var walk_input := Vector2.ZERO
var job := {}
var report := {"errors": []}
var _out := ""
var _scene: Node
var _perf_sv: SubViewport

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--harness="):
			active = true
			var f := FileAccess.open(a.trim_prefix("--harness="), FileAccess.READ)
			job = JSON.parse_string(f.get_as_text())
	if active:
		process_mode = Node.PROCESS_MODE_ALWAYS
		_run.call_deferred()

func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame

func _save(name_: String) -> String:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var p: String = _out.path_join(name_ + ".png")
	img.save_png(p)
	return p

func _run() -> void:
	_out = job.get("out", "/tmp/wander-harness")
	DirAccess.make_dir_recursive_absolute(_out)
	var w: int = job.get("width", 1280)
	var h: int = job.get("height", 720)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	get_window().size = Vector2i(w, h)
	get_viewport().size = Vector2i(w, h)
	Wander.quality = job.get("quality", "medium")
	report["quality"] = Wander.quality
	report["gpu"] = RenderingServer.get_video_adapter_name()
	report["renderer"] = RenderingServer.get_current_rendering_method()
	var err := get_tree().change_scene_to_file(job["scene"])
	if err != OK:
		_fail("cannot load scene %s (error %d)" % [job["scene"], err]); return
	await _frames(3)
	_scene = get_tree().current_scene
	if _scene == null:
		_fail("scene failed to instantiate"); return
	report["title"] = _scene.get("title")
	for t in job.get("tasks", ["shots"]):
		match t:
			"bake": await _task_bake()
			"shots": await _task_shots()
			"plan": await _task_plan()
			"walk": await _task_walk()
			"perf": await _task_perf()
			"sweep": await _task_sweep()
			_: report["errors"].append("unknown task " + t)
	_finish()

func _fail(msg: String) -> void:
	report["errors"].append(msg)
	_finish()

func _finish() -> void:
	var f := FileAccess.open(_out.path_join("report.json"), FileAccess.WRITE)
	f.store_string(JSON.stringify(report, "  "))
	f.close()
	get_tree().quit()

# ---------------------------------------------------------------- views
func _views() -> Array:
	var views := []
	var spawn := _scene.find_child("Spawn", true, false) as Node3D
	if spawn:
		views.append({"name": "00_spawn", "xf": Transform3D(Basis(Vector3.UP, spawn.global_rotation.y), spawn.global_position + Vector3(0, 1.62, 0)), "fov": float(spawn.get("fov") if spawn.get("fov") != null else 60.0), "note": "player spawn view"})
	for m in get_tree().get_nodes_in_group("shot"):
		views.append({"name": String(m.name), "xf": m.global_transform, "fov": m.fov, "note": m.note})
	for v in job.get("views", []):
		var pos := Vector3(v["pos"][0], v["pos"][1], v["pos"][2])
		var look := Vector3(v["look"][0], v["look"][1], v["look"][2])
		views.append({"name": v.get("name", "view"), "xf": Transform3D.IDENTITY.translated(pos).looking_at(look, Vector3.UP), "fov": v.get("fov", 60.0), "note": "ad hoc"})
	var only: Array = job.get("only", [])
	if only.size() > 0:
		views = views.filter(func(v): return v["name"] in only or v["note"] == "ad hoc")
	return views

func _camera() -> Camera3D:
	var cam := _scene.get_node_or_null("_HarnessCam") as Camera3D
	if cam == null:
		cam = Camera3D.new()
		cam.name = "_HarnessCam"
		cam.near = 0.03
		_scene.add_child(cam)
	cam.projection = Camera3D.PROJECTION_PERSPECTIVE
	cam.current = true
	return cam

func _task_shots() -> void:
	var cam := _camera()
	var settle: int = job.get("settle_frames", 60)
	var out := []
	for v in _views():
		cam.global_transform = v["xf"]
		cam.fov = v["fov"]
		await _frames(settle)
		var p := await _save("shot_" + v["name"])
		out.append({"name": v["name"], "path": p, "pos": _v3(cam.global_position), "yaw_deg": rad_to_deg(cam.global_rotation.y), "pitch_deg": rad_to_deg(cam.global_rotation.x), "fov": v["fov"], "note": v["note"]})
	report["shots"] = out

# ---------------------------------------------------------------- plan
func _task_plan() -> void:
	var aabb := AABB()
	var first := true
	var spawn := _scene.find_child("Spawn", true, false) as Node3D
	var base_y := spawn.global_position.y if spawn else 0.0
	var cut: float = job.get("plan_cut", base_y + 2.3)
	var hidden := []
	var rooms := []
	for r in _all(_scene).filter(func(x): return x is Room):
		if r.has_ceiling:
			r.has_ceiling = false
			r._rebuild()
			rooms.append(r)
	await _frames(1)
	for n in _all(_scene):
		if n is GeometryInstance3D and n.is_visible_in_tree():
			var a: AABB = n.global_transform * n.get_aabb()
			if a.size.length() > 500: continue
			if a.position.y > cut:
				# ceiling slabs and lights above the cut: hide for the plan
				hidden.append(n); n.visible = false; continue
			aabb = a if first else aabb.merge(a)
			first = false
	var mat := ShaderMaterial.new()
	mat.shader = load("res://core/harness/plan.gdshader")
	mat.set_shader_parameter("y_min", aabb.position.y)
	mat.set_shader_parameter("y_max", minf(aabb.end.y, cut))
	var overrides := []
	for n in _all(_scene):
		if n is GeometryInstance3D and is_instance_valid(n):
			overrides.append([n, n.material_override]); n.material_override = mat
	var env := WorldEnvironment.new()
	env.environment = Environment.new()
	env.environment.background_mode = Environment.BG_COLOR
	env.environment.background_color = Color(0.03, 0.03, 0.04)
	var saved_envs := []   # the plan is drawn with a flat environment; put the place's look back afterwards
	for we in _all(_scene):
		if we is WorldEnvironment:
			saved_envs.append([we, we.environment])
			we.environment = env.environment
	if not _all(_scene).any(func(x): return x is WorldEnvironment): _scene.add_child(env)
	var cam := _camera()
	cam.projection = Camera3D.PROJECTION_ORTHOGONAL
	var c := aabb.get_center()
	var vp: Vector2i = get_viewport().size
	var aspect: float = float(vp.x) / vp.y
	var size := maxf(aabb.size.z, aabb.size.x / aspect) * 1.08 + 2.0
	cam.keep_aspect = Camera3D.KEEP_HEIGHT
	cam.size = size
	cam.global_transform = Transform3D(Basis.from_euler(Vector3(-PI / 2, 0, 0)), Vector3(c.x, cut + 50, c.z))
	cam.far = 200
	await _frames(5)
	var p := await _save("plan")
	var markers := []
	if spawn: markers.append({"kind": "spawn", "name": "Spawn", "pos": _v3(spawn.global_position), "yaw_deg": rad_to_deg(spawn.global_rotation.y)})
	for g in ["shot", "waypoint"]:
		for m in get_tree().get_nodes_in_group(g):
			markers.append({"kind": g, "name": String(m.name), "pos": _v3(m.global_position), "yaw_deg": rad_to_deg(m.global_rotation.y), "fov": m.get("fov")})
	report["plan"] = {"path": p, "center": [c.x, c.z], "size_m": size, "px": [vp.x, vp.y], "cut_y": cut, "bounds": [_v3(aabb.position), _v3(aabb.end)], "markers": markers}
	# restore
	for e in saved_envs: e[0].environment = e[1]
	if env.is_inside_tree(): env.queue_free()
	for o in overrides: o[0].material_override = o[1]
	for n in hidden:
		if is_instance_valid(n): n.visible = true
	for r in rooms:
		r.has_ceiling = true; r._rebuild()

# ---------------------------------------------------------------- walk
func _task_walk() -> void:
	var spawn := _scene.find_child("Spawn", true, false) as Node3D
	if spawn == null:
		report["errors"].append("walk: no Spawn marker"); return
	for d in get_tree().get_nodes_in_group("door"):
		if not d.locked and not d._open: d.interact(null)
	var region := NavigationRegion3D.new()
	var nm := NavigationMesh.new()
	nm.agent_radius = 0.3
	nm.agent_height = 1.75
	nm.agent_max_climb = 0.15
	nm.agent_max_slope = 44.0
	nm.cell_size = 0.1
	nm.cell_height = 0.05
	nm.geometry_parsed_geometry_type = NavigationMesh.PARSED_GEOMETRY_BOTH
	nm.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_ROOT_NODE_CHILDREN
	region.navigation_mesh = nm
	_scene.add_child(region)
	var nav_map: RID = _scene.get_world_3d().navigation_map
	NavigationServer3D.map_set_cell_size(nav_map, nm.cell_size)
	NavigationServer3D.map_set_cell_height(nav_map, nm.cell_height)
	await _frames(2)
	var src := NavigationMeshSourceGeometryData3D.new()
	NavigationServer3D.parse_source_geometry_data(nm, src, _scene)
	NavigationServer3D.bake_from_source_geometry_data(nm, src)
	region.navigation_mesh = nm
	report["navmesh_polygons"] = nm.get_polygon_count()
	await get_tree().physics_frame
	await get_tree().physics_frame
	var player: CharacterBody3D = load("res://core/player/player.tscn").instantiate()
	_scene.add_child(player)
	player.global_position = spawn.global_position
	player.rotation.y = spawn.global_rotation.y
	player.get_node("Head/Camera3D").current = true
	await _frames(10)
	var map: RID = _scene.get_world_3d().navigation_map
	var legs := []
	var route := [_v3(player.global_position)]
	var frames := []
	var frame_every: float = job.get("walk_frame_every_m", 2.0)
	var dist_since := 0.0
	var fi := 0
	Engine.time_scale = job.get("walk_time_scale", 2.0)
	var wps := get_tree().get_nodes_in_group("waypoint")
	if wps.is_empty():
		report["errors"].append("walk: no waypoints (add Marker3D kind=waypoint)")
	for wp in wps:
		var target: Vector3 = wp.global_position
		var path := NavigationServer3D.map_get_path(map, player.global_position, target, true)
		var leg := {"to": String(wp.name), "status": "ok", "nav_path_len": 0.0, "walked_m": 0.0, "events": []}
		if path.size() == 0 or Vector2(path[-1].x - target.x, path[-1].z - target.z).length() > 0.75:
			leg["status"] = "no_nav_path"
			leg["events"].append("navmesh has no path to %s (closest %s)" % [_v3(target), _v3(path[-1]) if path.size() else "-"])
			legs.append(leg); continue
		for i in range(1, path.size()):
			leg["nav_path_len"] += path[i - 1].distance_to(path[i])
		var stuck_t := 0.0
		var last_pos := player.global_position
		var air_t := 0.0
		var i := 1
		var t := 0.0
		while i < path.size():
			var p: Vector3 = path[i]
			var flat := Vector2(p.x - player.global_position.x, p.z - player.global_position.z)
			if flat.length() < 0.35:
				i += 1; continue
			player.face(p)
			walk_input = Vector2(0, -1)
			await get_tree().physics_frame
			var dt := get_physics_process_delta_time()
			t += dt
			var moved := player.global_position.distance_to(last_pos)
			leg["walked_m"] += moved
			dist_since += moved
			last_pos = player.global_position
			air_t = 0.0 if player.is_on_floor() else air_t + dt
			stuck_t = stuck_t + dt if moved < 0.4 * dt else 0.0
			if route.size() == 0 or Vector3(route[-1][0], route[-1][1], route[-1][2]).distance_to(player.global_position) > 0.5:
				route.append(_v3(player.global_position))
			if dist_since >= frame_every:
				dist_since = 0.0
				var fp := await _save("walk_%03d" % fi)
				frames.append({"path": fp, "pos": _v3(player.global_position), "leg": leg["to"]})
				fi += 1
			if player.global_position.y < spawn.global_position.y - 8.0:
				leg["status"] = "fell"; leg["events"].append("fell out of world near %s" % _v3(last_pos)); break
			if air_t > 3.0:
				leg["status"] = "airborne"; leg["events"].append("airborne >3s at %s" % _v3(player.global_position)); break
			if stuck_t > 2.5:
				leg["status"] = "stuck"; leg["events"].append("stuck at %s heading to %s" % [_v3(player.global_position), _v3(p)]); break
			if t > 120.0:
				leg["status"] = "timeout"; break
		walk_input = Vector2.ZERO
		var miss := Vector2(target.x - player.global_position.x, target.z - player.global_position.z).length()
		if leg["status"] == "ok" and miss > 0.8:
			leg["status"] = "missed"; leg["events"].append("ended %.2fm from waypoint" % miss)
		leg["seconds_at_walk_speed"] = leg["walked_m"] / player.walk_speed
		legs.append(leg)
		if leg["status"] != "ok":
			# teleport to the waypoint so later legs are still tested
			player.global_position = target
			await get_tree().physics_frame
			last_pos = player.global_position
	Engine.time_scale = 1.0
	report["walk"] = {"legs": legs, "route": route, "frames": frames}

# ---------------------------------------------------------------- perf
func _task_perf() -> void:
	## Renders each view into a SubViewport (no presentation/compositor cost) at the job
	## resolution while the window itself is shrunk, and times frames with vsync off.
	## Sanity-check absolute numbers with `wander play` + the F3 overlay on the real desktop.
	var w: int = job.get("width", 1600); var h: int = job.get("height", 900)
	var sv := _perf_sv
	if sv:
		await _measure_views(sv, w, h); return
	sv = SubViewport.new()
	_perf_sv = sv
	sv.size = Vector2i(w, h)
	sv.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	sv.msaa_3d = get_viewport().msaa_3d
	sv.screen_space_aa = get_viewport().screen_space_aa
	sv.use_taa = get_viewport().use_taa
	sv.scaling_3d_mode = get_viewport().scaling_3d_mode
	sv.scaling_3d_scale = get_viewport().scaling_3d_scale
	_scene.add_child(sv)
	var cam := Camera3D.new()
	cam.near = 0.03
	sv.add_child(cam)
	cam.current = true
	get_window().size = Vector2i(64, 64)
	get_viewport().disable_3d = true
	await _measure_views(sv, w, h)

func _measure_views(sv: SubViewport, w: int, h: int) -> void:
	var cam: Camera3D = sv.get_child(0)
	var res := []
	for v in _views():
		cam.global_transform = v["xf"]; cam.fov = v["fov"]
		await _frames(30)
		var ms := []
		var t0 := Time.get_ticks_usec()
		for i in 90:
			await get_tree().process_frame
			var t1 := Time.get_ticks_usec()
			ms.append((t1 - t0) / 1000.0)
			t0 = t1
		ms.sort()
		res.append({"name": v["name"], "gpu_ms_median": ms[45], "gpu_ms_p95": ms[85]})
	report["perf"] = {"resolution": [w, h], "views": res}

func _env() -> Environment:
	for n in _all(_scene):
		if n is WorldEnvironment: return n.environment
	return null

func _task_sweep() -> void:
	## What does each effect cost? Measures the first view with each feature turned off.
	var env := _env()
	var base_job_views: Array = job.get("only", [])
	var toggles := {
		"volumetric_fog": func(on): env.volumetric_fog_enabled = on,
		"ssil": func(on): env.ssil_enabled = on,
		"ssao": func(on): env.ssao_enabled = on,
		"glow": func(on): env.glow_enabled = on,
		"sdfgi": func(on): env.sdfgi_enabled = on,
		"msaa": func(on): _perf_sv.msaa_3d = Viewport.MSAA_2X if on else Viewport.MSAA_DISABLED,
		"shadows": func(on):
			for n in _all(_scene):
				if n is Light3D: n.shadow_enabled = on,
		"half_res_3d": func(on):
			_perf_sv.scaling_3d_scale = 1.0 if on else 0.5,
	}
	var state := {"volumetric_fog": env.volumetric_fog_enabled, "ssil": env.ssil_enabled, "ssao": env.ssao_enabled,
		"glow": env.glow_enabled, "sdfgi": env.sdfgi_enabled, "msaa": get_viewport().msaa_3d != Viewport.MSAA_DISABLED,
		"shadows": true, "half_res_3d": true}
	await _task_perf()
	var base: float = report["perf"]["views"][0]["gpu_ms_median"]
	var out := {"baseline_ms": base, "view": report["perf"]["views"][0]["name"], "without": {}}
	if job.get("only", []).is_empty():
		job["only"] = [report["perf"]["views"][0]["name"]]
	for k in toggles:
		if not state[k]: continue
		toggles[k].call(false)
		await _task_perf()
		out["without"][k] = report["perf"]["views"][0]["gpu_ms_median"]
		toggles[k].call(true)
	job["only"] = base_job_views
	report["sweep"] = out

# ---------------------------------------------------------------- bake
func _task_bake() -> void:
	var baked := []
	for n in _all(_scene):
		if n is VoxelGI:
			n.bake()
			var path: String = n.get_meta("data_path", _scene.scene_file_path.get_base_dir().path_join("gi_%s.res" % n.name))
			var e := ResourceSaver.save(n.data, path)
			baked.append({"node": String(n.name), "path": path, "ok": e == OK})
	report["bake"] = baked

# ---------------------------------------------------------------- util
func _all(root: Node) -> Array:
	var out := [root]
	var i := 0
	while i < out.size():
		out.append_array(out[i].get_children(true))
		i += 1
	return out

func _v3(v: Vector3) -> Array:
	return [snappedf(v.x, 0.01), snappedf(v.y, 0.01), snappedf(v.z, 0.01)]
