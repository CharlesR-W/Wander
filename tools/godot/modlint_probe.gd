extends SceneTree
## godot --headless --path . --script tools/godot/modlint_probe.gd -- res://a.tscn res://b.tscn …
## Loads each module scene (one at a time, @tool kit nodes build their geometry and collision),
## then prints one JSON line per module: lights, meshes, materials, ambient zones, and the
## results of physics rays at each socket and anchor. `wander modlint` turns this into findings.

func _initialize() -> void:
	_run.call_deferred()

func _v(v: Vector3) -> Array:
	return [snappedf(v.x, 0.001), snappedf(v.y, 0.001), snappedf(v.z, 0.001)]

func _all(n: Node, out: Array) -> void:
	out.append(n)
	for c in n.get_children(true):
		_all(c, out)

func _tight(xf: Transform3D, mesh: Mesh) -> AABB:
	# AABB of the transformed vertices (the transformed local AABB over-grows rotated shapes)
	var f := mesh.get_faces()
	if f.is_empty():
		return xf * mesh.get_aabb()
	var a := AABB(xf * f[0], Vector3.ZERO)
	for v in f:
		a = a.expand(xf * v)
	return a

func _scene_owner(n: Node, root: Node) -> String:
	# nearest instanced sub-scene (a prop) above n, or "" if n belongs to the module itself
	var p := n
	while p and p != root:
		if p.scene_file_path != "":
			return str(root.get_path_to(p)) + "|" + p.scene_file_path
		p = p.get_parent()
	return ""

func _mats(n: Node) -> Array:
	var out := []
	if n is GeometryInstance3D and (n as GeometryInstance3D).material_override:
		out.append((n as GeometryInstance3D).material_override)
	if n is MeshInstance3D and (n as MeshInstance3D).mesh:
		var mi := n as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			var m: Material = mi.get_surface_override_material(i)
			if m == null: m = mi.mesh.surface_get_material(i)
			if m: out.append(m)
	if n is CSGPrimitive3D and n.get("material"):
		out.append(n.get("material"))
	return out

func _ray(space: PhysicsDirectSpaceState3D, a: Vector3, b: Vector3, inside := false):
	var q := PhysicsRayQueryParameters3D.create(a, b)
	q.collide_with_areas = false
	q.hit_back_faces = false
	q.hit_from_inside = inside
	var r := space.intersect_ray(q)
	if r.is_empty():
		return null
	var col: Node = r["collider"]
	var fs := ""
	var p: Node = col
	while p:
		if p.has_meta("footstep"):
			fs = str(p.get_meta("footstep")); break
		p = p.get_parent()
	return {"pos": _v(r["position"]), "footstep": fs, "collider": str(col.name)}

func _run() -> void:
	var paths := OS.get_cmdline_user_args()
	for path in paths:
		var ps: PackedScene = load(path)
		if ps == null:
			print(JSON.stringify({"path": path, "error": "cannot load"})); continue
		var root: Node3D = ps.instantiate()
		get_root().add_child(root)
		for i in 4:
			await process_frame
			await physics_frame
		var nodes: Array = []
		_all(root, nodes)
		var lights := []
		var meshes := []
		var mats := {}
		var zones := []
		var fixtures := []
		var colliders := []
		var indoors := 0
		var origins := {}
		for n in nodes:
			if n != root and n is Node3D and n.scene_file_path != "":
				var par3: Node = n.get_parent()
				origins[str(root.get_path_to(n)) + "|" + n.scene_file_path] = [_v((n as Node3D).global_position),
					_v((par3 as Node3D).global_position) if par3 != root and par3 is Node3D else null]
			if n is Light3D:
				var l := n as Light3D
				var rng := 0.0
				if l is OmniLight3D: rng = (l as OmniLight3D).omni_range
				elif l is SpotLight3D: rng = (l as SpotLight3D).spot_range
				var fx: Node = n.get_parent()
				lights.append({"path": str(root.get_path_to(n)), "type": l.get_class(), "pos": _v(l.global_position),
					"range": rng, "shadow": l.shadow_enabled, "visible": l.is_visible_in_tree(),
					"energy": l.light_energy, "fixture": str(root.get_path_to(fx)) if fx.get_script() and str(fx.get_script().resource_path).ends_with("fixture.gd") else "",
					"prop": _scene_owner(n, root)})
			if n.get_script() and str(n.get_script().resource_path).ends_with("fixture.gd"):
				fixtures.append({"path": str(root.get_path_to(n)), "kind": n.get("kind"), "pos": _v(n.global_position),
					"fwd": _v(-n.global_transform.basis.z), "shadows": n.get("shadows")})
			if n.get_script() and str(n.get_script().resource_path).ends_with("ambient_zone.gd"):
				zones.append({"path": str(root.get_path_to(n)), "stream": n.get("stream") != null})
			if n.get_script() and str(n.get_script().resource_path).ends_with("indoors.gd"):
				indoors += 1
			var a := AABB(); var have := false
			if n is MeshInstance3D and (n as MeshInstance3D).mesh and (n as Node3D).is_visible_in_tree():
				a = _tight((n as MeshInstance3D).global_transform, (n as MeshInstance3D).mesh); have = true
			elif n is CSGShape3D and (n as CSGShape3D).is_root_shape() and (n as Node3D).is_visible_in_tree():
				var ms: Array = (n as CSGShape3D).get_meshes()
				if ms.size() >= 2 and ms[1] is Mesh:
					a = _tight((n as CSGShape3D).global_transform * (ms[0] as Transform3D), ms[1]); have = true
			if have:
				var fxp := ""
				var p: Node = n.get_parent()
				if n.has_meta("light_volume"): fxp = str(root.get_path_to(n))   # beam/glow mesh: may leave bounds
				while p and p != root and fxp == "":
					if p.get_script() and str(p.get_script().resource_path).ends_with("fixture.gd") or p.has_meta("light_volume"):
						fxp = str(root.get_path_to(p)); break
					p = p.get_parent()
				meshes.append({"path": str(root.get_path_to(n)), "min": _v(a.position), "max": _v(a.end),
					"prop": _scene_owner(n, root), "fixture": fxp})
			for m in _mats(n):
				if m is BaseMaterial3D and (m as BaseMaterial3D).clearcoat_enabled:
					mats[m.resource_path if m.resource_path != "" else str(root.get_path_to(n))] = true
			if n is CollisionShape3D and (n as CollisionShape3D).shape and not (n as CollisionShape3D).disabled:
				var par: Node = n.get_parent()
				if par is CollisionObject3D and not (par is Area3D):
					var dm: Mesh = (n as CollisionShape3D).shape.get_debug_mesh()
					if dm:
						var ca: AABB = (n as CollisionShape3D).global_transform * dm.get_aabb()
						colliders.append({"min": _v(ca.position), "max": _v(ca.end)})
			if n is CSGShape3D and (n as CSGShape3D).is_root_shape() and (n as CSGShape3D).use_collision:
				var ca2: AABB = (n as CSGShape3D).global_transform * (n as CSGShape3D).get_aabb()
				colliders.append({"min": _v(ca2.position), "max": _v(ca2.end), "csg": true})
		# rays at sockets and anchors
		var space := root.get_world_3d().direct_space_state
		var sockets := {}
		var anchors := {}
		for c in root.get_children():
			if not (c is Marker3D): continue
			var nm := str(c.name)
			var t: Transform3D = (c as Node3D).global_transform
			if nm.begins_with("Socket"):
				var w: float = float(c.get_meta("socket_width", 1.0))
				var h: float = float(c.get_meta("socket_height", 2.1))
				var d: float = float(c.get_meta("wall_depth", 0.0))
				var r := {}
				# local frame: +Z = into the module, -Z = out; x across the opening
				r["floor"] = _ray(space, t * Vector3(0, 0.5, 0.35), t * Vector3(0, -0.5, 0.35))
				r["floor_out"] = _ray(space, t * Vector3(0, 0.5, -0.25), t * Vector3(0, -0.3, -0.25))
				r["through"] = _ray(space, t * Vector3(0, 1.0, -0.6), t * Vector3(0, 1.0, d + 0.35))
				r["through_back"] = _ray(space, t * Vector3(0, 1.0, d + 0.35), t * Vector3(0, 1.0, -0.6))
				var bx := w / 2.0 + 0.12
				r["outer_l"] = _ray(space, t * Vector3(-bx, 1.0, -0.6), t * Vector3(-bx, 1.0, 0.6))
				r["outer_r"] = _ray(space, t * Vector3(bx, 1.0, -0.6), t * Vector3(bx, 1.0, 0.6))
				r["inner_l"] = _ray(space, t * Vector3(-bx, 1.0, d + 0.6), t * Vector3(-bx, 1.0, -0.6))
				r["inner_r"] = _ray(space, t * Vector3(bx, 1.0, d + 0.6), t * Vector3(bx, 1.0, -0.6))
				r["head"] = _ray(space, t * Vector3(0, 1.0, d / 2.0), t * Vector3(0, h + 0.6, d / 2.0))
				r["jamb_l"] = _ray(space, t * Vector3(0, 1.0, d / 2.0), t * Vector3(-w / 2.0 - 0.4, 1.0, d / 2.0))
				r["jamb_r"] = _ray(space, t * Vector3(0, 1.0, d / 2.0), t * Vector3(w / 2.0 + 0.4, 1.0, d / 2.0))
				# convert hit points back to socket-local coordinates
				var inv := t.affine_inverse()
				for k in r:
					if r[k] != null:
						r[k]["local"] = _v(inv * Vector3(r[k]["pos"][0], r[k]["pos"][1], r[k]["pos"][2]))
				sockets[nm] = {"pos": _v(t.origin), "rays": r}
			elif nm.begins_with("Anchor"):
				anchors[nm] = {"pos": _v(t.origin), "floor": _ray(space, t.origin + Vector3(0, 1.0, 0), t.origin + Vector3(0, -0.6, 0)),
					"below": _ray(space, t.origin + Vector3(0, 0.02, 0), t.origin + Vector3(0, -2.0, 0), true)}
		for f in fixtures:
			if f["kind"] == "bulb":
				var fp: Vector3 = Vector3(float(f["pos"][0]), float(f["pos"][1]), float(f["pos"][2]))
				f["below"] = _ray(space, fp + Vector3(0, -0.08, 0), fp + Vector3(0, -6.0, 0))
		print(JSON.stringify({"path": path, "lights": lights, "fixtures": fixtures, "meshes": meshes,
			"clearcoat": mats.keys(), "origins": origins, "zones": zones, "indoors": indoors, "colliders": colliders,
			"sockets": sockets, "anchors": anchors}))
		root.queue_free()
		await process_frame
	quit(0)
