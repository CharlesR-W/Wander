extends Node
## Observatory draw-call probe (dev tool, not part of the place). Loads a place, puts a camera at
## shot markers, and for each group of the wing's top-level children (name minus trailing digits)
## hides the group and records how many draw calls (visible + shadow) disappear.
## Env: PROBE_PLACE (res:// scene), PROBE_WING (node path in it), PROBE_VIEWS (comma list), PROBE_OUT (json path),
## PROBE_DEPTH (1 = top level, 2 = also split the biggest groups one level down).

var out := {}

func _ready() -> void:
	var place: Node3D = load(OS.get_environment("PROBE_PLACE")).instantiate()
	add_child(place)
	var wing := place.get_node(OS.get_environment("PROBE_WING"))
	var cam := Camera3D.new(); cam.fov = 60.0; cam.near = 0.03
	add_child(cam)
	await _frames(20)
	for p in get_tree().get_nodes_in_group("player"): p.process_mode = Node.PROCESS_MODE_DISABLED
	cam.current = true
	# groups: prefix -> [nodes]
	var groups := {}
	var re := RegEx.new(); re.compile("[0-9]+$")
	for c in wing.get_children():
		if not (c is Node3D): continue
		var k := re.sub(c.name, "")
		if not groups.has(k): groups[k] = []
		groups[k].append(c)
	for c in place.get_children():
		if c is Node3D and c != wing: groups["@" + c.name] = [c]
	for vn in OS.get_environment("PROBE_VIEWS").split(","):
		var m: Node3D = wing.find_child(vn, true, false)
		if m == null: continue
		cam.global_transform = m.global_transform
		cam.current = true
		await _frames(40)
		var base := _info()
		var rows := {}
		for k in groups:
			var vis := []
			for n in groups[k]: vis.append(n.visible); n.visible = false
			await _frames(3)
			var i := _info()
			rows[k] = {"n": groups[k].size(), "draws": base[0] - i[0], "prims": base[1] - i[1], "shadow_draws": base[2] - i[2]}
			for j in groups[k].size(): groups[k][j].visible = vis[j]
		await _frames(3)
		out[vn] = {"total": base, "groups": rows}
		print("probe view ", vn, " ", base)
	var f := FileAccess.open(OS.get_environment("PROBE_OUT"), FileAccess.WRITE)
	f.store_string(JSON.stringify(out, " "))
	f.close()
	get_tree().quit()

func _frames(n: int) -> void:
	for i in n: await RenderingServer.frame_post_draw

func _info() -> Array:
	var vp := get_viewport()
	return [vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME),
		vp.get_render_info(Viewport.RENDER_INFO_TYPE_VISIBLE, Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME),
		vp.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW, Viewport.RENDER_INFO_DRAW_CALLS_IN_FRAME)]
