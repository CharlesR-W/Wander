extends SceneTree
## godot --headless --path . --script tools/godot/kit_wrap.gd -- <spec.json>
## Used by `wander kit-wrap` (tools/wander/kitwrap.py). spec = {"items": [{"src": res://...glb,
## "out": res://...tscn or "" (measure only), "name", "kind", "scale", "collision"}]}.
## For each item prints one JSON line: size/min/center (metres, after scale), triangles, and writes
## a wrapper scene: Node3D root (metadata kind/size_m/source/scale) > Model (the glb instance, scaled)
## + Body (StaticBody3D with a shape built from the model's meshes):
##   trimesh = every triangle (walls with openings, floors, roofs); convex = hull (stairs -> a ramp,
##   solid props); box = AABB; trunk = narrow box at the base (trees); none = no collision.

func _init() -> void:
	var spec: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	for it in spec["items"]:
		print(JSON.stringify(_one(it)))
	quit(0)

func _one(it: Dictionary) -> Dictionary:
	var ps: PackedScene = load(it["src"])
	if ps == null: return {"src": it["src"], "error": "cannot load"}
	var s: float = it.get("scale", 1.0)
	var root := Node3D.new()
	root.name = it.get("name", "Piece")
	var model: Node3D = ps.instantiate()
	model.name = "Model"
	model.scale = Vector3.ONE * s
	root.add_child(model)
	get_root().add_child(root)
	# Gather triangles in root space.
	var faces := PackedVector3Array()
	var aabb := AABB(); var first := true
	var stack: Array = [model]
	while stack.size() > 0:
		var n: Node = stack.pop_back()
		stack.append_array(n.get_children())
		if n is MeshInstance3D and (n as MeshInstance3D).mesh:
			var mi := n as MeshInstance3D
			var xf := _to_root(mi, root)
			var a: AABB = xf * mi.get_aabb()
			aabb = a if first else aabb.merge(a); first = false
			for f in mi.mesh.get_faces():
				faces.append(xf * f)
	var tris := faces.size() / 3
	var res := {"src": it["src"], "name": root.name, "kind": it.get("kind", ""), "scale": s, "tris": tris,
		"size": _r(aabb.size), "min": _r(aabb.position), "center": _r(aabb.get_center())}
	var out: String = it.get("out", "")
	if out == "":
		root.free(); return res
	var col: String = it.get("collision", "box")
	if col != "none" and tris > 0:
		var body := StaticBody3D.new()
		body.name = "Body"
		root.add_child(body)
		var cs := CollisionShape3D.new()
		cs.name = "Shape"
		body.add_child(cs)
		match col:
			"trimesh":
				var sh := ConcavePolygonShape3D.new()
				sh.set_faces(faces)
				sh.backface_collision = true
				cs.shape = sh
			"convex":
				var sh := ConvexPolygonShape3D.new()
				sh.points = _hull_points(faces)
				cs.shape = sh
			"trunk":
				var sh := BoxShape3D.new()
				var w := clampf(minf(aabb.size.x, aabb.size.z) * 0.15, 0.2, 0.6)
				sh.size = Vector3(w, aabb.size.y * 0.5, w)
				cs.shape = sh
				var c := aabb.get_center()
				cs.position = Vector3(c.x, aabb.position.y + aabb.size.y * 0.25, c.z)
			_:
				var sh := BoxShape3D.new()
				sh.size = aabb.size
				cs.shape = sh
				cs.position = aabb.get_center()
		body.owner = root; cs.owner = root
	model.owner = root
	root.set_meta("kind", it.get("kind", ""))
	root.set_meta("size_m", aabb.size)
	root.set_meta("min_m", aabb.position)
	root.set_meta("source", it["src"])
	root.set_meta("scale", s)
	root.set_meta("collision", col)
	var packed := PackedScene.new()
	var err := packed.pack(root)
	if err == OK:
		err = ResourceSaver.save(packed, out)
	res["out"] = out
	if err != OK: res["error"] = "save failed %d" % err
	root.free()
	return res

## Transform of `n` in `root` space, composed by hand (global transforms aren't valid during _init).
func _to_root(n: Node3D, root: Node3D) -> Transform3D:
	var xf := Transform3D.IDENTITY
	var c: Node = n
	while c != root and c != null:
		if c is Node3D: xf = (c as Node3D).transform * xf
		c = c.get_parent()
	return xf

func _hull_points(faces: PackedVector3Array) -> PackedVector3Array:
	# Deduplicate; Godot builds the hull from the points.
	var seen := {}
	var pts := PackedVector3Array()
	for p in faces:
		var k := Vector3i((p * 1000.0).round())
		if not seen.has(k):
			seen[k] = true
			pts.append(p)
	return pts

func _r(v: Vector3) -> Array:
	return [snappedf(v.x, 0.001), snappedf(v.y, 0.001), snappedf(v.z, 0.001)]
