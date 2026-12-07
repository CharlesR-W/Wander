extends Node3D
## Library wing helper on the `Shelves` node: once the ShelfRuns below have built, it
##  - turns off shadow casting on everything they built (what lib_no_shadows.gd did: the sun-shadow
##    pass of the shelf runs cost ~10 ms on the UHD 630 and the snow shades them anyway), and
##  - merges their always-drawn MultiMeshes (back, sides, plinth, boards, spine cards, extras) across
##    runs into one MultiMesh per kind and material per `segment` metres of hall per side (the wing sets
##    150: one group per side, since nave views see the whole hall anyway). The library
##    has ~120 short runs (the pauses cut the cases) and each run drew ~8 MultiMeshes whatever its
##    length: ~1,500 of the wing's ~2,000 draws. Near books (range-culled per 2 bays) are left as built.
## The shelf shaders read either MODEL_MATRIX (carcass, books) or their own INSTANCE_CUSTOM (backs,
## cards), so moving instances into one MultiMesh in this node's space changes nothing on screen.
## Runtime only (not @tool): in the editor the runs stay as built. No per-frame cost.

## Hall length per merged group (m, along local x). Smaller = finer frustum culling, more draws.
@export var segment := 24.0

func _ready() -> void:
	_apply.call_deferred()

func _apply() -> void:
	var groups := {}   # key -> {mesh, mat, custom, xfs: Array[Transform3D], cd: Array[Color]}
	var inv := global_transform.affine_inverse()
	for run in get_children():
		for mmi in _mmis(run):
			mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			var mm := mmi.multimesh
			if mm == null or mm.mesh == null or mmi.visibility_range_end > 0.0 or mm.instance_count == 0:
				continue
			var to_here: Transform3D = inv * mmi.global_transform
			var custom := mm.use_custom_data
			var sig := _sig(mmi)
			for i in mm.instance_count:
				var xf: Transform3D = to_here * mm.get_instance_transform(i)
				var seg := floori(xf.origin.x / segment)
				var key := "%s|%d|%d" % [sig, seg, 1 if xf.origin.z > 0.0 else -1]
				if not groups.has(key):
					groups[key] = {"mesh": mm.mesh, "mat": mmi.material_override, "custom": custom,
						"xfs": [] as Array[Transform3D], "cd": []}
				var g: Dictionary = groups[key]
				(g["xfs"] as Array[Transform3D]).append(xf)
				if custom: (g["cd"] as Array).append(mm.get_instance_custom_data(i))
			mmi.visible = false
	var root := Node3D.new()
	root.name = "_Merged"
	add_child(root, false, Node.INTERNAL_MODE_BACK)
	for key in groups:
		var g: Dictionary = groups[key]
		var xfs: Array[Transform3D] = g["xfs"]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = g["custom"]
		mm.mesh = g["mesh"]
		mm.instance_count = xfs.size()
		var cd: Array = g["cd"]
		for i in xfs.size():
			mm.set_instance_transform(i, xfs[i])
			if g["custom"]: mm.set_instance_custom_data(i, cd[i])
		var mi := MultiMeshInstance3D.new()
		mi.multimesh = mm
		mi.material_override = g["mat"]
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		root.add_child(mi)

func _mmis(n: Node) -> Array[MultiMeshInstance3D]:
	var out: Array[MultiMeshInstance3D] = []
	for c in n.get_children(true):
		if c is MultiMeshInstance3D: out.append(c)
		elif c is GeometryInstance3D: (c as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		out.append_array(_mmis(c))
	return out

## What must match for two MultiMeshes to merge: the mesh's surface materials (the per-run side and
## board meshes are identical boxes carrying shared materials), the override material, and for the
## per-run back shader its parameters (shelf pitch, levels, height and colour differ between case kinds).
func _sig(mmi: MultiMeshInstance3D) -> String:
	var m := mmi.multimesh.mesh
	var s := "%d" % m.get_surface_count()
	var has_mats := false
	for i in m.get_surface_count():
		var sm := m.surface_get_material(i)
		if sm: has_mats = true
		s += ":%d" % (sm.get_instance_id() if sm else 0)
	if not has_mats:   # ShelfRun's shared static meshes (back, plinth, cards, books): the mesh is the key
		s += "#%d" % m.get_instance_id()
	var mat := mmi.material_override
	if mat is ShaderMaterial and (mat as ShaderMaterial).shader and (mat as ShaderMaterial).shader.resource_path.ends_with("shelf_back.gdshader"):
		var sh := mat as ShaderMaterial
		s += "|back"
		for p in ["y0", "pitch", "slot", "bt", "levels", "height", "albedo", "use_tex", "albedo_tex", "uv_scale", "roughness"]:
			s += ":" + str(sh.get_shader_parameter(p))
	elif mat:
		s += "|%d" % mat.get_instance_id()
	s += "|%d" % (1 if mmi.multimesh.use_custom_data else 0)
	return s
