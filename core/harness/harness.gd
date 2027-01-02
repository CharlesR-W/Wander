extends Node
## Off-screen test harness. Inactive unless launched with `-- --harness=<job.json>`
## (the `wander` CLI does this). Runs the job's tasks against one place scene, writes
## PNGs + report.json into job.out, then quits. Tasks:
##   shots — render every Marker3D(kind=shot) + the spawn view (+ job.views)
##   plan  — top-down height-coded plan, with marker positions for overlay
##   walk  — bake navmesh, drive the REAL player controller spawn -> each waypoint,
##           record route, stuck/fall events, and walkthrough frames
##   perf  — GPU frame time at each shot view
##   teleports — jump the real player to each teleport marker (Place.teleport), check the landing,
##           render the view; a rail car that moved to meet the player must leave with a rider
##   bake  — bake VoxelGI nodes and save their data

var active := false
var walk_input := Vector2.ZERO
var job := {}
var report := {"errors": []}
var _out := ""
var _scene: Node
var _perf_sv: SubViewport
var _saves := {}  # PNG path -> WorkerThreadPool task still encoding it

func _ready() -> void:
	set_process(false)
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--harness="):
			active = true
			var f := FileAccess.open(a.trim_prefix("--harness="), FileAccess.READ)
			job = JSON.parse_string(f.get_as_text())
	if active:
		process_mode = Node.PROCESS_MODE_ALWAYS
		# Same random numbers every run (Weather's gust noise seed, flicker), so a storm shot is comparable
		# between runs. Autoloads are ready before the place, so this precedes every scene script.
		seed(int(job.get("seed", 1)))
		_run.call_deferred()

func _frames(n: int) -> void:
	for i in n:
		await get_tree().process_frame

func _save(name_: String) -> String:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var p: String = _out.path_join(name_ + ".png")
	# PNG encoding takes about 0.5 s a frame, so it runs off the main thread; _finish waits for it.
	# Finished tasks are collected here, because a task keeps its image until it is waited for.
	for path in _saves.keys():
		if path == p or WorkerThreadPool.is_task_completed(_saves[path]):
			WorkerThreadPool.wait_for_task_completion(_saves[path])
			_saves.erase(path)
	# The image is a bound argument: a Callable alone does not keep a RefCounted alive.
	_saves[p] = WorkerThreadPool.add_task(_write_png.bind(img, p))
	return p

func _write_png(img: Image, path: String) -> void:
	if img.save_png(path) != OK:
		push_error("could not write " + path)

## Off-screen jobs (job.offscreen: everything except perf, sweep and bake) never present, because
## presenting to the headless compositor cost more than rendering (see tools/wander/godot.py).
## The render loop is off and the harness draws each frame itself, without swapping buffers.
## The draw must come where the engine's own would: after every _process, the transform updates,
## timers and tweens. A zero-length timer fires after those, and its deferred callback runs in
## the message-queue flush that ends the frame.
func _process(delta: float) -> void:
	get_tree().create_timer(0.0).timeout.connect(_draw_offscreen.bind(delta), CONNECT_DEFERRED)

func _draw_offscreen(delta: float) -> void:
	RenderingServer.force_draw(false, delta)

func _run() -> void:
	_out = job.get("out", "/tmp/wander-harness")
	DirAccess.make_dir_recursive_absolute(_out)
	var w: int = job.get("width", 1280)
	var h: int = job.get("height", 720)
	DisplayServer.window_set_vsync_mode(DisplayServer.VSYNC_DISABLED)
	if job.get("offscreen", false):
		RenderingServer.render_loop_enabled = false
		set_process(true)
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
			"teleports": await _task_teleports()
			"perf": await _task_perf()
			"sweep": await _task_sweep()
			"floor": await _task_floor()
			"draws": await _task_draws()
			_: report["errors"].append("unknown task " + t)
	_finish()

func _fail(msg: String) -> void:
	report["errors"].append(msg)
	_finish()

func _finish() -> void:
	for path in _saves:
		WorkerThreadPool.wait_for_task_completion(_saves[path])
		if not FileAccess.file_exists(path):
			report["errors"].append("image not written: " + path)
	_saves.clear()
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

## ReflectionProbes (one per Indoors, UPDATE_ONCE) are captured one at a time over ~8 frames each as
## they first come into view, and an Indoors' ambient override is missing until its probe is done: a
## view that saw most of arctic-station (73 probes) took 240-900 frames to get its own room right, so
## shots depended on which marker came before. Like the player at load (core/kit/indoors.gd), capture
## everything in view now: UPDATE_ALWAYS probes are rendered in full every frame.
func _camera_pos() -> Vector3:
	var c := get_viewport().get_camera_3d()
	if _perf_sv and _perf_sv.get_camera_3d(): c = _perf_sv.get_camera_3d()
	return c.global_position if c else Vector3.ZERO


func _capture_probes_in_view() -> void:
	var probes := []
	for n in _all(_scene):
		if n is ReflectionProbe and (n as ReflectionProbe).update_mode == ReflectionProbe.UPDATE_ONCE:
			# WANDER_PROBE_RADIUS=80: only probes that close to the camera, as Place does at Spawn
			var r := float(OS.get_environment("WANDER_PROBE_RADIUS")) if OS.get_environment("WANDER_PROBE_RADIUS") != "" else INF
			if (n as Node3D).global_position.distance_to(_camera_pos()) < r: probes.append(n)
	if probes.is_empty() or OS.get_environment("WANDER_PROBE_WARM") == "0": return
	var t0 := Time.get_ticks_msec()
	for p in probes: p.update_mode = ReflectionProbe.UPDATE_ALWAYS
	await _frames(3)   # 1-2 frames are not enough (measured)
	for p in probes: p.update_mode = ReflectionProbe.UPDATE_ONCE
	report["probe_capture_ms"] = Time.get_ticks_msec() - t0
	report["probes_captured"] = probes.size()


func _task_shots() -> void:
	var cam := _camera()
	var settle: int = job.get("settle_frames", 60)
	var first := true
	var out := []
	for v in _views():
		cam.global_transform = v["xf"]
		cam.fov = v["fov"]
		if first: await _capture_probes_in_view()
		first = false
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
	# walkable ground drawn in the plan (Snowfield plan_visible / Terrain shape "map"): contours, and the
	# cut goes above its highest point so buildings on high ground stay in the plan
	var grounds := get_tree().get_nodes_in_group("snowfield").filter(func(g): return g.has_method("_show_in_plan") and g._show_in_plan())
	var ground_meshes := []
	for g in grounds:
		for c in g.get_children(true):
			if c is MeshInstance3D and c.has_meta("_snowfield"): ground_meshes.append(c)
	if not ground_meshes.is_empty() and not job.has("plan_cut"):
		for m in ground_meshes:
			cut = maxf(cut, (m.global_transform * m.get_aabb()).end.y + 3.0)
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
			if a.size.length() > 500 and not ground_meshes.has(n): continue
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
	if not ground_meshes.is_empty():
		var gb := AABB()
		for i in ground_meshes.size():
			var a: AABB = ground_meshes[i].global_transform * ground_meshes[i].get_aabb()
			gb = a if i == 0 else gb.merge(a)
		for g in grounds:
			var gm := ShaderMaterial.new()
			gm.shader = load("res://core/harness/plan_terrain.gdshader")
			gm.set_shader_parameter("y_min", gb.position.y)
			gm.set_shader_parameter("y_max", gb.end.y)
			gm.set_shader_parameter("contour", 5.0 if gb.size.y > 12.0 else 1.0)
			if g.get("water") == true:
				gm.set_shader_parameter("water_level", g.global_position.y + float(g.get("water_level")))
			var src: Material = null
			for c in g.get_children(true):
				if c is MeshInstance3D and c.has_meta("_snowfield") and c.mesh and c.mesh.get_surface_count() > 0:
					src = c.mesh.surface_get_material(0); break
			if src is ShaderMaterial and src.get_shader_parameter("use_paint"):
				for k in ["use_paint", "paint_map", "paint_rect"]:
					gm.set_shader_parameter(k, src.get_shader_parameter(k))
			for c in g.get_children(true):
				if c is MeshInstance3D and c.has_meta("_snowfield"): c.material_override = gm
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
	var cam_y := (maxf(cut, aabb.end.y) if not ground_meshes.is_empty() else cut) + 50.0
	cam.global_transform = Transform3D(Basis.from_euler(Vector3(-PI / 2, 0, 0)), Vector3(c.x, cam_y, c.z))
	cam.far = maxf(200.0, cam_y - aabb.position.y + 10.0)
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
func _bake_walk_region(region: NavigationRegion3D) -> void:
	var nm := NavigationMesh.new()
	nm.agent_radius = 0.3
	nm.agent_height = 1.75
	nm.agent_max_climb = 0.15
	nm.agent_max_slope = 44.0
	# Landscapes (scaffold writes these for Terrain shape "map"): metadata/nav_cell = 0.25 bakes a
	# 400 m route in about a minute instead of timing out at 0.1 m (doors need 0.1; open land does not),
	# and metadata/nav_parse = 1 parses colliders only, so grass and heather cards (no collider, the
	# player walks through them) are not obstacles and the 1 m collision heightmap is the ground.
	nm.cell_size = float(_scene.get_meta("nav_cell", 0.1))
	nm.cell_height = 0.05
	# Helical stairs overlap themselves in plan; the default watershed regions then break the navmesh
	# into pieces. A place root can opt into layers (2) or monotone (1): metadata/nav_partition = 2.
	nm.sample_partition_type = int(_scene.get_meta("nav_partition", NavigationMesh.SAMPLE_PARTITION_WATERSHED))
	nm.geometry_parsed_geometry_type = int(_scene.get_meta("nav_parse", NavigationMesh.PARSED_GEOMETRY_BOTH))
	nm.geometry_source_geometry_mode = NavigationMesh.SOURCE_GEOMETRY_ROOT_NODE_CHILDREN
	var nav_map: RID = _scene.get_world_3d().navigation_map
	NavigationServer3D.map_set_cell_size(nav_map, nm.cell_size)
	NavigationServer3D.map_set_cell_height(nav_map, nm.cell_height)
	await _frames(2)
	# Bake the passable geometry without changing interlocks, timers or door targets.
	# Disable transform syncing only during the synchronous geometry snapshot.
	var poses := {}
	for door in get_tree().get_nodes_in_group("door"):
		if door.locked:
			continue
		if door.has_method("open_immediately"):
			var leaf: AnimatableBody3D = door.get_node("Leaf")
			poses[leaf] = [leaf.transform, leaf.sync_to_physics]
			leaf.sync_to_physics = false
			leaf.position = door._closed_position + door.slide
		else:
			poses[door] = [door.transform]
			door.rotation_degrees.y = door._base_y + door.open_angle
	# A place that hides far rooms to save frame time (group `walk_show_all`, func show_all(bool)) shows them for the parse.
	get_tree().call_group("walk_show_all", "show_all", true)
	var src := NavigationMeshSourceGeometryData3D.new()
	var unparsed := _nav_parse_exclude()
	NavigationServer3D.parse_source_geometry_data(nm, src, _scene)
	_nav_parse_restore(unparsed)
	get_tree().call_group("walk_show_all", "show_all", false)
	var tiles := _walk_bake_tiles(nm, src)
	for node: Node3D in poses:
		node.transform = poses[node][0]
		if node is AnimatableBody3D:
			node.sync_to_physics = poses[node][1]
	# Godot 4.7 publishes navmesh changes through async map iterations that take ~10-14 frames, so a
	# re-bake after a rail-car ride was still unpublished when the next leg was planned. Run the map
	# and regions synchronously, and wait until the map's iteration id moves past the new mesh.
	NavigationServer3D.map_set_use_async_iterations(nav_map, false)
	var iter_before := NavigationServer3D.map_get_iteration_id(nav_map)
	# One region per tile: the first is `region`, the rest are kept on it for re-bakes after a ride.
	var regions: Array = region.get_meta("walk_tiles", [region])
	while regions.size() < tiles.size():
		var extra := NavigationRegion3D.new()
		region.get_parent().add_child(extra)
		regions.append(extra)
	region.set_meta("walk_tiles", regions)
	var polys := 0
	for i in regions.size():
		var r: NavigationRegion3D = regions[i]
		if i >= tiles.size():
			r.navigation_mesh = null
			continue
		var t := nm if tiles.size() == 1 else nm.duplicate() as NavigationMesh
		t.filter_baking_aabb = tiles[i]
		if tiles.size() > 1:
			# Bake a border beyond the tile so its cut edges aren't eroded by the agent radius; the map
			# then joins neighbouring tiles' edges (edge connection margin). Godot takes the border from
			# inside the box, so grow the box by it, or a 2 m gap is left along every seam.
			t.border_size = 1.0
			t.filter_baking_aabb = AABB(tiles[i].position - Vector3(1, 0, 1), tiles[i].size + Vector3(2, 0, 2))
		NavigationServer3D.bake_from_source_geometry_data(t, src)
		NavigationServer3D.region_set_use_async_iterations(r.get_rid(), false)
		r.navigation_mesh = t
		polys += t.get_polygon_count()
	report["navmesh_polygons"] = polys
	report["navmesh_tiles"] = tiles.size()
	await get_tree().physics_frame
	await get_tree().physics_frame
	for i in 60:
		if NavigationServer3D.map_get_iteration_id(nav_map) != iter_before:
			break
		await get_tree().physics_frame

# Recast's compact heightfield stores each column's first-span index in 24 bits (rcCompactCell
# index:24) and never checks the total, so past 16,777,215 walkable spans the indices wrap and
# rcErodeWalkableArea reads out of bounds: SIGSEGV, or a silently empty navmesh. At 0.1 m cells a
# 400 m snowfield alone is ~16M spans (as-crossing-v2 crashed on and off as its geometry changed).
# So bake only the plan area the route can use (spawn, waypoints, nav links, plus a margin), and
# warn when even that is big enough to be at risk.
const WALK_BAKE_MARGIN := 25.0
const WALK_MAX_COLUMNS := 12000000.0

# Returns the bake area as one AABB, or as z strips when it is past WALK_MAX_COLUMNS (arctic-station with
# the long rail line: 432 x 380 m = 16.4M columns baked without a crash but left the library and tower with no path).
func _walk_bake_tiles(nm: NavigationMesh, src: NavigationMeshSourceGeometryData3D) -> Array[AABB]:
	var pts: Array[Vector3] = []
	var spawn := _scene.find_child("Spawn", true, false) as Node3D
	if spawn:
		pts.append(spawn.global_position)
	for wp: Node3D in get_tree().get_nodes_in_group("waypoint"):
		pts.append(wp.global_position)
	for n in _all(_scene):
		if n is NavigationLink3D:
			pts.append(n.to_global(n.start_position))
			pts.append(n.to_global(n.end_position))
	var geo := src.get_bounds()
	var lo := geo.position
	var hi := geo.end
	if pts.size() > 0:
		var a := AABB(pts[0], Vector3.ZERO)
		for p in pts:
			a = a.expand(p)
		a = a.grow(WALK_BAKE_MARGIN)
		# Snap the cut to the unfiltered voxel grid so the navmesh inside it is the same as before.
		var cs := nm.cell_size
		a.position.x = geo.position.x + floorf((a.position.x - geo.position.x) / cs) * cs
		a.position.z = geo.position.z + floorf((a.position.z - geo.position.z) / cs) * cs
		lo = Vector3(maxf(lo.x, a.position.x), lo.y, maxf(lo.z, a.position.z))
		hi = Vector3(minf(hi.x, a.end.x), hi.y, minf(hi.z, a.end.z))
	var area := (hi.x - lo.x) * (hi.z - lo.z)
	var columns := area / (nm.cell_size * nm.cell_size)
	report["navmesh_bake_area"] = [_v3(lo), _v3(hi)]
	# Coarser cells close 0.9 m doors (tried 0.15 m on arctic-station: most legs lost their path), so a
	# big area is split into z strips instead, each baked on its own, on the same voxel grid.
	var nt := int(ceilf(columns / WALK_MAX_COLUMNS))
	var tiles: Array[AABB] = []
	# metadata/nav_tile = 40 on the place root: square tiles of that many metres, only those within the margin
	# of a waypoint. For rooms stacked and spread in the air, where a whole strip can bake empty.
	var side := float(_scene.get_meta("nav_tile", 0.0))
	if side > 0.0:
		var step := roundf(side / nm.cell_size) * nm.cell_size
		for ix in int(ceilf((hi.x - lo.x) / step)):
			for iz in int(ceilf((hi.z - lo.z) / step)):
				var r := Rect2(lo.x + ix * step, lo.z + iz * step, minf(step, hi.x - lo.x - ix * step), minf(step, hi.z - lo.z - iz * step))
				var near := r.grow(WALK_BAKE_MARGIN * 0.6)
				if pts.any(func(p: Vector3) -> bool: return near.has_point(Vector2(p.x, p.z))):
					tiles.append(AABB(Vector3(r.position.x, lo.y, r.position.y), Vector3(r.size.x, hi.y - lo.y, r.size.y)))
		return tiles
	if nt <= 1:
		tiles.append(AABB(lo, hi - lo) if (hi.x > lo.x and hi.z > lo.z and hi.y > lo.y) else AABB())
		return tiles
	var cs := nm.cell_size
	var z0 := lo.z
	for i in nt:
		var z1 := hi.z if i == nt - 1 else lo.z + roundf((hi.z - lo.z) * (i + 1) / nt / cs) * cs
		tiles.append(AABB(Vector3(lo.x, lo.y, z0), Vector3(hi.x - lo.x, hi.y - lo.y, z1 - z0)))
		z0 = z1
	return tiles

# A boarding waypoint opts into a physical crossing. The real controller stays active
# throughout; once the landing opens the new floor/door positions need a fresh bake.
func _ride_car(car: Node3D, player: CharacterBody3D, route: Array, leg: Dictionary, to := -1) -> void:
	var saved_duration: float = car.duration
	car.duration = maxf(3.0, job.get("walk_ride_duration", 8.0))
	for i in 12:
		await get_tree().physics_frame
	var local_start := car.to_local(player.global_position)
	var start_dock: bool = car.dock_b
	var last_local := local_start
	var worst_idle_step := 0.0
	var off_floor := 0
	var elapsed := 0.0
	var walk_time := 0.0
	var moved_in_cabin := 0.0
	var timed_out := false
	var direction := 1.0 if local_start.z < 0.0 else -1.0
	player.face(player.global_position + car.global_basis.z * direction)
	if to >= 0: car._press(to, player)     # that station's button on the console
	else: car.get_node("Control").interact(player)
	while car.cycling:
		await get_tree().physics_frame
		var dt := get_physics_process_delta_time()
		elapsed += dt
		var t: float = 1.0 - car.progress if start_dock else car.progress
		var local := car.to_local(player.global_position)
		if t > 0.0 and t < 1.0:
			if not player.is_on_floor() or absf(local.y) > 0.10:
				off_floor += 1
			if t < 0.25 or t > 0.82:
				worst_idle_step = maxf(worst_idle_step, local.distance_to(last_local))
			if t > 0.35 and walk_time < 0.22:
				walk_input = Vector2(0, -1)
				walk_time += dt
			else:
				walk_input = Vector2.ZERO
			moved_in_cabin = maxf(moved_in_cabin, (local.z - local_start.z) * direction)
		last_local = local
		if Vector3(route[-1][0], route[-1][1], route[-1][2]).distance_to(player.global_position) > 0.5:
			route.append(_v3(player.global_position))
		if elapsed > car.duration + 12.0:
			timed_out = true
			break
	walk_input = Vector2.ZERO
	car.duration = saved_duration
	leg["ride"] = {"elapsed_s": elapsed, "airborne_frames": off_floor, "walked_in_cabin_m": moved_in_cabin,
		"max_idle_step_m": worst_idle_step, "local_end": _v3(car.to_local(player.global_position))}
	if timed_out or car.dock_b == start_dock or off_floor > 0 or worst_idle_step > 0.06 or moved_in_cabin < 0.2:
		leg["status"] = "ride_failed"
		leg["events"].append(str(leg["ride"]))

# `call_car` on a waypoint: press the call button of that landing and wait for its car to open its door.
func _call_car(landing: Node3D, leg: Dictionary) -> void:
	var car: Node3D = landing._ring.car
	var saved_duration: float = car.duration
	car.duration = maxf(3.0, job.get("walk_ride_duration", 8.0))
	landing._press()
	var elapsed := 0.0
	while not car.is_docked_at(landing.index) and elapsed < 25.0:
		await get_tree().physics_frame
		elapsed += get_physics_process_delta_time()
	car.duration = saved_duration
	leg["events"].append("called the car (%.0f s)" % elapsed)
	if not car.is_docked_at(landing.index): leg["status"] = "ride_failed"

# Use the same eye ray and interaction entry point as pressing E. Approach
# sliding leaves closely enough to clear the previous threshold before waiting.
func _walk_door(player: CharacterBody3D) -> Node:
	var ray: RayCast3D = player.ray
	ray.force_raycast_update()
	var hit := ray.get_collider() as Node
	while hit and not hit.has_method("interact"):
		hit = hit.get_parent()
	if not hit or not hit.is_in_group("door") or hit.locked or hit._open:
		return null
	if hit.has_method("is_fully_open") and ray.global_position.distance_to(ray.get_collision_point()) > 1.15:
		return null
	return hit

func _open_walk_door(door: Node, player: CharacterBody3D) -> bool:
	door.interact(player)
	var elapsed := 0.0
	var wait_limit: float = door.duration + 1.0
	if door.has_method("is_fully_open"):
		var partner: Node = door._partner()
		if partner:
			wait_limit += float(partner.duration)
	while elapsed < wait_limit:
		await get_tree().physics_frame
		elapsed += get_physics_process_delta_time()
		if door.has_method("is_fully_open"):
			if door.is_fully_open():
				return true
		elif elapsed >= float(door.duration):
			return true
	return false

# Recast cannot bake a vertical climb. A link supplies the route to each end;
# the walker must still mount, climb and land through the normal controller.
func _walk_ladder_links() -> Dictionary:
	var links := {}
	for ladder in _all(_scene):
		if ladder.get_script() != preload("res://core/kit/ladder.gd") or not ladder.climbable:
			continue
		var link := NavigationLink3D.new()
		link.start_position = Vector3(0, 0, 0.45)
		link.end_position = Vector3(0, ladder.height, -ladder.standoff - 0.32)
		ladder.add_child(link)
		links[link.get_instance_id()] = ladder
	return links

func _task_walk() -> void:
	var spawn := _scene.find_child("Spawn", true, false) as Node3D
	if spawn == null:
		report["errors"].append("walk: no Spawn marker"); return
	var ladder_links := _walk_ladder_links()
	var region := NavigationRegion3D.new()
	_scene.add_child(region)
	await _bake_walk_region(region)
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
	# Route order: waypoints with a non-zero `order` first, ascending; the rest in tree order.
	var ordered := []
	for k in wps.size():
		var o: int = wps[k].get("order") if wps[k].get("order") != null else 0
		ordered.append([o if o != 0 else 1 << 30, k, wps[k]])
	ordered.sort_custom(func(a, b): return a[0] < b[0] if a[0] != b[0] else a[1] < b[1])
	# "Fell" means below every place the route is meant to reach, not below the spawn:
	# places go far underground.
	var fall_y: float = spawn.global_position.y
	for wp in wps:
		fall_y = minf(fall_y, wp.global_position.y)
	fall_y -= 8.0
	for entry in ordered:
		var wp: Node3D = entry[2]
		var target: Vector3 = wp.global_position
		var query := NavigationPathQueryParameters3D.new()
		query.map = map
		query.start_position = player.global_position
		query.target_position = target
		var result := NavigationPathQueryResult3D.new()
		NavigationServer3D.query_path(query, result)
		var path := result.path
		var owners := result.path_owner_ids
		var leg := {"to": String(wp.name), "status": "ok", "nav_path_len": 0.0, "walked_m": 0.0, "events": []}
		if path.size() == 0 or Vector2(path[-1].x - target.x, path[-1].z - target.z).length() > 0.75 or absf(path[-1].y - target.y) > 0.35:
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
			var climb: Node3D = ladder_links.get(owners[i - 1])
			var at_node := flat.length() < 0.35 and absf(p.y - player.global_position.y) <= 0.35
			# Standing on the floor right over/under the node and within 1 m of its height: the navmesh
			# sits off the ground there (coarse cells on a steep slope) and no step gets closer.
			if not at_node and not climb and not player.ladder and player.is_on_floor() \
					and flat.length() < 0.12 and absf(p.y - player.global_position.y) <= 1.0:
				at_node = true
			if at_node and (not climb or (not player.ladder and player.is_on_floor())):
				i += 1; continue
			if climb:
				var descending := p.y < path[i - 1].y
				player.set_look_pitch(-0.8 if descending else 0.0)
				var normal := climb.global_basis.z if descending else -climb.global_basis.z
				player.face(player.global_position + normal)
			else:
				player.set_look_pitch(0.0)
				player.face(p)
			var door := _walk_door(player)
			if door:
				walk_input = Vector2.ZERO
				if not await _open_walk_door(door, player):
					leg["status"] = "stuck"
					leg["events"].append("%s did not open" % door.name)
					break
				leg["events"].append("opened %s" % door.name)
			# Directly above/below a node, allow gravity or the platform to
			# settle. Forward input here makes the walker orbit the target.
			walk_input = Vector2.ZERO if flat.length() < 0.12 and not climb and not player.ladder else Vector2(0, -1)
			await get_tree().physics_frame
			var dt := get_physics_process_delta_time()
			t += dt
			var moved := player.global_position.distance_to(last_pos)
			leg["walked_m"] += moved
			dist_since += moved
			last_pos = player.global_position
			air_t = 0.0 if player.is_on_floor() or player.ladder else air_t + dt
			stuck_t = stuck_t + dt if moved < 0.4 * dt else 0.0
			if route.size() == 0 or Vector3(route[-1][0], route[-1][1], route[-1][2]).distance_to(player.global_position) > 0.5:
				route.append(_v3(player.global_position))
			if dist_since >= frame_every:
				dist_since = 0.0
				var fp := await _save("walk_%03d" % fi)
				frames.append({"path": fp, "pos": _v3(player.global_position), "leg": leg["to"]})
				fi += 1
			if player.global_position.y < fall_y:
				leg["status"] = "fell"; leg["events"].append("fell out of world near %s" % [_v3(last_pos)]); break
			if air_t > 3.0:
				leg["status"] = "airborne"; leg["events"].append("airborne >3s at %s" % [_v3(player.global_position)]); break
			if stuck_t > 2.5:
				leg["status"] = "stuck"; leg["events"].append("stuck at %s heading to %s" % [_v3(player.global_position), _v3(p)]); break
			if t > 120.0:
				leg["status"] = "timeout"; break
		walk_input = Vector2.ZERO
		player.set_look_pitch(0.0)
		if leg["status"] == "ok":
			var grounded := 0
			var miss := 0.0
			var dy := 0.0
			for settle_frame in 30:
				await get_tree().physics_frame
				var offset := wp.global_position - player.global_position
				miss = Vector2(offset.x, offset.z).length()
				dy = absf(offset.y)
				grounded = grounded + 1 if player.is_on_floor() and miss <= 0.8 and dy <= 0.35 else 0
				if grounded >= 3:
					break
			if grounded < 3:
				leg["status"] = "missed"
				leg["events"].append("no grounded arrival (horizontal %.2fm, vertical %.2fm)" % [miss, dy])
		if leg["status"] == "ok" and wp.has_meta("ride_car"):
			var car: Node3D = wp.get_node_or_null(wp.get_meta("ride_car"))
			if car and car.has_method("start_crossing"):
				await _ride_car(car, player, route, leg, int(wp.get_meta("ride_to", -1)))
				await _bake_walk_region(region)
			else:
				leg["status"] = "ride_failed"
				leg["events"].append("ride_car must point to a rail car")
		if leg["status"] == "ok" and wp.has_meta("call_car"):
			await _call_car(wp.get_node_or_null(wp.get_meta("call_car")), leg)
			await _bake_walk_region(region)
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
## Each destination: Place.teleport (the pause menu's own move), 1 s of physics, then the landing is
## checked (on the floor, within 0.3 m of the marker across and 0.25 m in height, capsule clear of
## geometry) and the player's view rendered after `settle_frames`. A rail car the jump moved to its other
## dock (rail_car.gd) is boarded and sent off: it must depart within 6 s. Last, the pause menu's Go to page.
func _task_teleports() -> void:
	var dests: Array = _scene.destinations() if _scene.has_method("destinations") else []
	if dests.is_empty():
		report["errors"].append("teleports: no teleport markers (Marker3D kind=teleport)"); return
	var player: CharacterBody3D = load("res://core/player/player.tscn").instantiate()
	_scene.add_child(player)
	var spawn := _scene.find_child("Spawn", true, false) as Node3D
	if spawn: player.global_position = spawn.global_position
	player.get_node("Head/Camera3D").current = true
	await _frames(10)
	var cars := _all(_scene).filter(func(n): return n.has_method("call_car") and n.has_method("start_crossing"))
	var settle: int = job.get("settle_frames", 60)
	var out := []
	for k in dests.size():
		var m: Node3D = dests[k]
		var docks := cars.map(func(c): return c.dock_b)
		await _scene.teleport(m)
		var low := player.global_position.y
		for f in 30:
			await get_tree().physics_frame
			low = minf(low, player.global_position.y)
		var at := player.global_position
		var d := at - m.global_position
		var e := {"name": String(m.name), "label": str(m.get("label")), "order": m.get("order"),
			"marker": _v3(m.global_position), "landed": _v3(at), "on_floor": player.is_on_floor(),
			"across_m": snappedf(Vector2(d.x, d.z).length(), 0.01), "dy_m": snappedf(d.y, 0.01),
			"lowest_dy_m": snappedf(low - m.global_position.y, 0.01), "overlaps": _player_overlaps(player), "events": []}
		e["ok"] = e["on_floor"] and e["across_m"] <= 0.3 and absf(e["dy_m"]) <= 0.25 and e["lowest_dy_m"] > -0.5 and e["overlaps"].is_empty()
		for ci in cars.size():
			var car: Node3D = cars[ci]
			if car.dock_b != docks[ci]:
				e["events"].append("%s moved to dock %s" % [car.name, "B" if car.dock_b else "A"])
				e["ok"] = e["ok"] and await _car_departs(car, player, e)
				await _scene.teleport(m)
				for f in 10: await get_tree().physics_frame
		await _frames(settle)
		e["path"] = await _save("tp_%02d_%s" % [k, String(m.name)])
		out.append(e)
	report["teleports"] = out
	Pause.open()
	Pause.show_goto()
	await _frames(6)
	report["pause_goto"] = await _save("pause_goto")
	Pause.resume()

## Shapes the player's capsule (raised 5 cm off the floor) overlaps: walls, props, railings.
func _player_overlaps(player: CharacterBody3D) -> Array:
	var cs := player.get_node("Collision") as CollisionShape3D
	var q := PhysicsShapeQueryParameters3D.new()
	q.shape = cs.shape
	q.transform = cs.global_transform.translated(Vector3.UP * 0.05)
	q.exclude = [player.get_rid()]
	q.collision_mask = player.collision_mask
	var names := []
	for hit in player.get_world_3d().direct_space_state.intersect_shape(q, 8):
		var c: Node = hit["collider"]
		names.append(String(_scene.get_path_to(c)) if c else "?")
	return names

## Put the player in the car's cabin and press its button: true if it departs within 6 s.
func _car_departs(car: Node3D, player: CharacterBody3D, e: Dictionary) -> bool:
	player.velocity = Vector3.ZERO
	player.global_position = car.global_position + Vector3.UP * 0.05
	for f in 10: await get_tree().physics_frame
	var left := [false]
	var mark := func(): left[0] = true
	car.departed.connect(mark, CONNECT_ONE_SHOT)
	car.start_crossing(player)
	for f in 180:
		if left[0]: break
		await get_tree().physics_frame
	if car.departed.is_connected(mark): car.departed.disconnect(mark)
	e["events"].append("%s %s with a rider" % [car.name, "departed" if left[0] else "did NOT depart"])
	return left[0]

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
	sv.use_occlusion_culling = get_viewport().use_occlusion_culling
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

var _perf_warmed := false

func _measure_views(sv: SubViewport, w: int, h: int) -> void:
	var cam: Camera3D = sv.get_child(0)
	var res := []
	var cpu0 := _cpu_ticks()
	var load0 := _proc_line("/proc/loadavg").get_slice(" ", 0)
	# Besides wall time per frame, sample where it goes: script/process time (main thread), the
	# renderer's CPU time for the perf viewport plus frame setup, and the GPU time it measured.
	RenderingServer.viewport_set_measure_render_time(sv.get_viewport_rid(), true)
	var settle: int = job.get("perf_settle", 30)
	var n: int = job.get("perf_frames", 90)
	# Once per run: let the ReflectionProbe capture backlog clear (see _task_shots) so the first
	# views don't pay for other probes' captures.
	for v in _views():
		cam.global_transform = v["xf"]; cam.fov = v["fov"]
		if not _perf_warmed:
			_perf_warmed = true
			await _capture_probes_in_view()
		await _frames(settle)
		var ms := []
		var proc := []; var rcpu := []; var rgpu := []
		var prof := {}    # job.profile: pass name -> [cpu ms list, gpu ms list] (durations, see below)
		var phys := []; var procs := []
		var t0 := Time.get_ticks_usec()
		for i in n:
			await get_tree().process_frame
			var t1 := Time.get_ticks_usec()
			ms.append((t1 - t0) / 1000.0)
			t0 = t1
			proc.append((Performance.get_monitor(Performance.TIME_PROCESS) + Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS)) * 1000.0)
			if job.get("profile", false):
				procs.append(Performance.get_monitor(Performance.TIME_PROCESS) * 1000.0)
				phys.append(Performance.get_monitor(Performance.TIME_PHYSICS_PROCESS) * 1000.0)
				# The renderer's captured timestamps (on while a viewport measures render time): markers in
				# order; a marker's duration is the next marker's time minus its own, as in the editor's
				# visual profiler. Times are in nanoseconds.
				var rd := RenderingServer.get_rendering_device()
				var tc := rd.get_captured_timestamps_count() if rd else 0
				for k in range(tc - 1):
					var nm: String = rd.get_captured_timestamp_name(k)
					if not prof.has(nm): prof[nm] = [[], []]
					prof[nm][0].append((rd.get_captured_timestamp_cpu_time(k + 1) - rd.get_captured_timestamp_cpu_time(k)) / 1000000.0)
					prof[nm][1].append((rd.get_captured_timestamp_gpu_time(k + 1) - rd.get_captured_timestamp_gpu_time(k)) / 1000000.0)
			rcpu.append(RenderingServer.viewport_get_measured_render_time_cpu(sv.get_viewport_rid()) + RenderingServer.get_frame_setup_time_cpu())
			rgpu.append(RenderingServer.viewport_get_measured_render_time_gpu(sv.get_viewport_rid()))
		ms.sort(); proc.sort(); rcpu.sort(); rgpu.sort()
		res.append({"name": v["name"], "gpu_ms_median": ms[n / 2], "gpu_ms_p95": ms[int(n * 0.95)],
			"process_ms": proc[n / 2], "render_cpu_ms": rcpu[n / 2], "render_gpu_ms": rgpu[n / 2],
			"draw_calls": sv.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),
			"primitives": sv.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME),
			"shadow_draw_calls": sv.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),
			"shadow_primitives": sv.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME)})
		if job.get("profile", false):
			var passes := {}
			for nm in prof:
				var c: Array = prof[nm][0]; var g: Array = prof[nm][1]
				c.sort(); g.sort()
				passes[nm] = [c[c.size() / 2], g[g.size() / 2]]
			procs.sort(); phys.sort()
			res[-1]["profile"] = passes
			res[-1]["process_only_ms"] = procs[procs.size() / 2]
			res[-1]["physics_ms"] = phys[phys.size() / 2]
			res[-1]["objects"] = Performance.get_monitor(Performance.RENDER_TOTAL_OBJECTS_IN_FRAME)
	# How busy was the rest of the machine? The Intel GPU shares power and memory with the CPU: other
	# agents' CPU work (numpy, imports, builds) slows it down by up to ~2x (2026-12-07: a steppe view read
	# 46.8 ms under load, 24.7 ms on a quiet machine). render.py warns when this is high.
	var cpu1 := _cpu_ticks()
	var busy := 0.0
	if cpu1.y > cpu0.y: busy = 1.0 - (cpu1.x - cpu0.x) / (cpu1.y - cpu0.y)
	report["perf"] = {"resolution": [w, h], "views": res, "cpu_busy": snappedf(busy, 0.01), "load_before": load0,
		"load_after": _proc_line("/proc/loadavg").get_slice(" ", 0), "cpus": OS.get_processor_count()}

## (idle ticks, total ticks) of all CPUs, from /proc/stat (0, 0 where there is none).
## First line of a /proc file (they report length 0, so get_file_as_string reads nothing).
func _proc_line(path: String) -> String:
	var fa := FileAccess.open(path, FileAccess.READ)
	return fa.get_line() if fa else ""

func _cpu_ticks() -> Vector2:
	var f := _proc_line("/proc/stat").split(" ", false)
	if f.size() < 5 or f[0] != "cpu": return Vector2.ZERO
	var total := 0.0
	for i in range(1, f.size()): total += float(f[i])
	return Vector2(float(f[4]) + (float(f[5]) if f.size() > 5 else 0.0), total)

func _env() -> Environment:
	for n in _all(_scene):
		if n is WorldEnvironment: return n.environment
	return null

func _task_sweep() -> void:
	## What does each effect cost? Measures the first view with each feature turned off.
	var env := _env()
	var base_job_views: Array = job.get("only", [])
	await _task_perf()
	var shadowed := _all(_scene).filter(func(n): return n is Light3D and n.shadow_enabled)
	var scale0 := _perf_sv.scaling_3d_scale
	var toggles := {
		"volumetric_fog": func(on): env.volumetric_fog_enabled = on,
		"ssil": func(on): env.ssil_enabled = on,
		"ssao": func(on): env.ssao_enabled = on,
		"glow": func(on): env.glow_enabled = on,
		"sdfgi": func(on): env.sdfgi_enabled = on,
		"msaa": func(on): _perf_sv.msaa_3d = Viewport.MSAA_2X if on else Viewport.MSAA_DISABLED,
		# Lights go back to their own shadow setting and the render scale to its own value (fill lights
		# and core/style/ps1 places start with shadows off and a scale below 1).
		"shadows": func(on):
			for n in shadowed: n.shadow_enabled = on,
		"half_res_3d": func(on):
			_perf_sv.scaling_3d_scale = scale0 if on else scale0 * 0.5,
		# full-screen canvas passes a style put into the perf viewport (core/style/ps1 dither)
		"canvas_post": func(on):
			for n in _perf_sv.find_children("*", "CanvasLayer", true, false): n.visible = on,
	}
	var state := {"volumetric_fog": env.volumetric_fog_enabled, "ssil": env.ssil_enabled, "ssao": env.ssao_enabled,
		"glow": env.glow_enabled, "sdfgi": env.sdfgi_enabled, "msaa": _perf_sv.msaa_3d != Viewport.MSAA_DISABLED,
		"shadows": not shadowed.is_empty(), "half_res_3d": true,
		"canvas_post": not _perf_sv.find_children("*", "CanvasLayer", true, false).is_empty()}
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

## What does each part of a big place cost? job.floor_groups = node paths under the scene root.
## floor_mode "cumulative": all; all hidden; all hidden + processing disabled; then free the groups one
## by one in order (each step measured). "each": all, then each group hidden alone (draw attribution).
func _task_floor() -> void:
	var groups: Array = job.get("floor_groups", [])
	var steps := []
	var nodes := []
	for g in groups:
		var n := _scene.get_node_or_null(NodePath(g))
		if n == null: report["errors"].append("floor: no node " + g)
		nodes.append(n)
	var measure := func(label: String):
		await _task_perf()
		steps.append({"step": label, "views": report["perf"]["views"]})
	await measure.call("all")
	# floor_steps: cumulative actions, each measured. "<verb>:<path>[:<Class>]" with verb hide, free,
	# off (process_mode disabled), stop (stop audio players), mute (Area3D monitoring off), or
	# "set:<path>:<prop>=<value>" (path "@perf" = the perf SubViewport, e.g. scaling_3d_scale=0.5).
	for st in job.get("floor_steps", []):
		var parts: PackedStringArray = st.split(":")
		var base: Node = _perf_sv if parts[1] == "@perf" else (_scene.get_node_or_null(NodePath(parts[1])) if parts[1] != "." else _scene)
		if base == null:
			report["errors"].append("floor: no node " + parts[1]); continue
		var cls: String = parts[2] if parts.size() > 2 else ""
		var targets := []
		for n in _all(base):
			if cls == "" or n.is_class(cls): targets.append(n)
		match parts[0]:
			"hide": for n in targets: if n is Node3D: n.visible = false
			"free": base.queue_free()
			"off": for n in targets: n.process_mode = Node.PROCESS_MODE_DISABLED
			"stop": for n in targets:
				if n is AudioStreamPlayer3D or n is AudioStreamPlayer: n.stop(); n.autoplay = false; n.stream_paused = true
			"mute": for n in targets: if n is Area3D: n.monitoring = false; n.monitorable = false
			"set": # set:<path>:<prop>=<value> (value parsed with str_to_var)
				var kv: PackedStringArray = cls.split("=")
				base.set(kv[0], str_to_var(kv[1]))
		await _frames(5)
		await measure.call(st)
	if job.has("floor_steps"):
		report["floor"] = steps
		return
	if job.get("floor_mode", "cumulative") == "each":
		for i in nodes.size():
			if nodes[i] == null: continue
			nodes[i].visible = false
			await measure.call("hide " + groups[i])
			nodes[i].visible = true
	else:
		for n in nodes: if n and n is Node3D: n.visible = false
		await measure.call("all hidden")
		for n in nodes: if n: n.process_mode = Node.PROCESS_MODE_DISABLED
		await measure.call("all hidden + processing off")
		for n in nodes: if n:
			n.process_mode = Node.PROCESS_MODE_INHERIT
			if n is Node3D: n.visible = true
		var gone := []
		for i in nodes.size():
			if nodes[i] == null: continue
			nodes[i].queue_free()
			gone.append(groups[i])
			await _frames(5)
			await measure.call("freed " + ",".join(gone))
	report["floor"] = steps

## Which node groups make the draw calls? Untimed (any lane). job.draw_groups = node paths under the
## scene root; "Path/*" expands to Path's children. For each view: draws/primitives with everything, then
## the drop when each group alone is hidden. report["draws"] = [{view, draws, prims, groups: {path: [d, p]}}].
func _task_draws() -> void:
	var paths := []
	for g in job.get("draw_groups", []):
		var gs: String = g
		if gs.ends_with("/*"):
			var base := _scene.get_node_or_null(NodePath(gs.trim_suffix("/*")))
			if base == null: report["errors"].append("draws: no node " + gs); continue
			for c in base.get_children():
				if c is Node3D: paths.append(str(_scene.get_path_to(c)))
		else:
			paths.append(gs)
	job["perf_settle"] = 6; job["perf_frames"] = 2
	var info := func() -> Array:
		await _task_perf()
		return report["perf"]["views"].duplicate(true)
	var base_v: Array = await info.call()
	var out := []
	for v in base_v:
		out.append({"view": v["name"], "draws": v["draw_calls"], "prims": v["primitives"], "groups": {}})
	for pth in paths:
		var n := _scene.get_node_or_null(NodePath(pth)) as Node3D
		if n == null or not n.visible: continue
		n.visible = false
		var vs: Array = await info.call()
		n.visible = true
		for i in vs.size():
			var dd: int = out[i]["draws"] - int(vs[i]["draw_calls"])
			var dp: int = out[i]["prims"] - int(vs[i]["primitives"])
			if dd > 0 or dp > 0: out[i]["groups"][pth] = [dd, dp]
	report["draws"] = out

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
# The navmesh parser reads what is in the tree, not what the player meets. Two things it would get
# wrong are taken out of the snapshot and put back right after:
#  - hidden meshes: Godot parses a MeshInstance3D whatever its `visible`, so a model set's unused
#    variants (hidden with `visible = false`, often metres from the prop's origin) became phantom
#    obstacles: a hidden rock of a scattered Terrain prop lay across a doorway (GAPS.md R2);
#  - nodes in the group "nav_skip": visual geometry the player never stands on, e.g. the steps of
#    `Stairs`, whose player walks the invisible ramp (GAPS.md trap 31). Detached for the parse and
#    re-added last among their siblings, so use it on root CSG shapes or meshes, not CSG operands.
# Hidden CSG with use_collision stays: that is an invisible wall the player does meet.
func _nav_parse_exclude() -> Array:
	var out := []
	for n in _all(_scene):
		if n.is_in_group("nav_skip"):
			if n is CSGShape3D and not n.is_root_shape():
				push_warning("nav_skip ignored on %s: only a root CSG shape can leave the navmesh" % n.get_path())
				continue
			var parent: Node = n.get_parent()
			out.append(["node", n, parent, not parent.get_children(false).has(n)])
		elif n is GeometryInstance3D and not n.is_visible_in_tree():
			if n is MeshInstance3D and n.mesh:
				out.append(["mesh", n, n.mesh]); n.mesh = null
			elif n is MultiMeshInstance3D and n.multimesh:
				out.append(["multimesh", n, n.multimesh]); n.multimesh = null
			elif n is CSGShape3D and n.is_root_shape() and not n.use_collision:
				out.append(["node", n, n.get_parent(), not n.get_parent().get_children(false).has(n)])
	for e in out:
		if e[0] == "node":
			e[2].remove_child(e[1])
	return out


func _nav_parse_restore(out: Array) -> void:
	for e in out:
		match e[0]:
			"mesh": e[1].mesh = e[2]
			"multimesh": e[1].multimesh = e[2]
			"node": e[2].add_child(e[1], false, Node.INTERNAL_MODE_FRONT if e[3] else Node.INTERNAL_MODE_DISABLED)


func _all(root: Node) -> Array:
	var out := [root]
	var i := 0
	while i < out.size():
		out.append_array(out[i].get_children(true))
		i += 1
	return out

func _v3(v: Vector3) -> Array:
	return [snappedf(v.x, 0.01), snappedf(v.y, 0.01), snappedf(v.z, 0.01)]
