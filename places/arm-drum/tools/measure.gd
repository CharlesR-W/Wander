extends SceneTree
## Prints what each drum gives (floors, lamp points, doorways) as JSON: godot --headless --script res://places/arm-drum/tools/measure.gd
func _init() -> void: _go.call_deferred()
func _a(v: Vector3) -> Array: return [snappedf(v.x, 0.01), snappedf(v.y, 0.01), snappedf(v.z, 0.01)]
func _go() -> void:
	var all := {}
	for id in ["stores", "long", "helm", "listen", "chart", "lens"]:
		var d: Node3D = load("res://places/armillary/parts/drum/drum_%s.tscn" % id).instantiate()
		root.add_child(d)
		await process_frame
		var o := {"floors": [], "doors": []}
		for i in d._fl.size():
			var f: Dictionary = d._fl[i]
			o.floors.append({"y": f.y, "run": [snappedf(f.pu0, 0.01), snappedf(f.pu1, 0.01)], "area": snappedf(d.area(i), 0.1),
				"lamps": Array(d.lamp_points(i)).map(_a), "half": snappedf(d.half_width(i, (f.pu0 + f.pu1) / 2), 0.01), "head": snappedf(d.headroom(i, (f.pu0 + f.pu1) / 2), 0.01)})
		for k in d.doors.size(): o.doors.append(_a(d.door_transform(k).origin))
		o["tris"] = 0
		for c in d.get_children(true):
			if c is MeshInstance3D: o.tris += c.mesh.surface_get_array_len(0) / 3
		all[id] = o
		d.queue_free()
		await process_frame
	var f := FileAccess.open("res://places/arm-drum/tools/measure.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(all, " "))
	quit()
