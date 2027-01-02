extends SceneTree
## Does any part of the gondola touch a landing as it passes? Run with godot --headless -s. Every 0.05 deg
## within 6 deg of each station, every mesh vertex of the car is tested against the landing's outer box.
func _init() -> void:
	_go.call_deferred()
func _go() -> void:
	var R := load("res://places/armillary/parts/gondola/gondola_ring.gd")
	var n1 := Vector3(0.351,0.902,0.251); var n2 := Vector3(0.906,-0.395,0.155); var n3 := Vector3(0.239,0.173,-0.956)
	for cfg: Array in [["Inner", n2, 70.0, 4.5, [n1,n3,-n1,-n3], ["Chart","Stores","Lens","Long"]], ["Middle", n3, 98.0, 5.0, [n1,n2,-n1,-n2], ["Chart","Helm","Lens","Listening"]]]:
		for side: int in [-1, 1]:
			var r: Node3D = R.new()
			r.axis = cfg[1]; r.radius = cfg[2]; r.ribbon_width = cfg[3]; r.door_side = side
			r.station_dirs = PackedVector3Array(cfg[4]); r.station_names = PackedStringArray(cfg[5])
			root.add_child(r)
			var car: Node3D = load("res://places/armillary/parts/gondola/gondola.tscn").instantiate()
			r.add_child(car)
			await process_frame
			car._set_open(0.0)
			var sets := []
			for part in ["Body", "Carriage"]:
				var seen := {}
				for mi: MeshInstance3D in car.get_node(part).find_children("*", "MeshInstance3D", true, false):
					var rel: Transform3D = (car.get_node(part) as Node3D).global_transform.affine_inverse() * mi.global_transform
					for s in mi.mesh.get_surface_count():
						for v: Vector3 in mi.mesh.surface_get_arrays(s)[Mesh.ARRAY_VERTEX]: seen[(rel * v).snapped(Vector3.ONE * 0.04)] = true
				sets.append(seen.keys())
			for i in 4:
				var st: Transform3D = r.station_transform(i); var inv := st.affine_inverse()
				var hit := [0, 0]; var deep := [0.0, 0.0]; var where := ["", ""]
				for k in range(-120, 121):
					var d: float = r.station_angle(i) + k * 0.05
					var T := [inv * r.car_transform(d), inv * Transform3D(r.carriage_basis(d), r.radial(d) * r.car_radius())]
					for w in 2:
						for v: Vector3 in sets[w]:
							var q: Vector3 = T[w] * v
							if q.z > -0.16 and q.z < 1.9 and absf(q.x) < 1.38 and q.y > -0.1 and q.y < 2.47:
								hit[w] += 1
								if q.z > deep[w] or hit[w] == 1: deep[w] = q.z; where[w] = "%.2f,%.2f,%.2f @%.1f" % [q.x, q.y, q.z, k * 0.05]
				var o := st.origin
				print("%s side %+d %-9s ang %.1f pos (%.2f, %.2f, %.2f) yaw %.1f gap %.2f  cabin hits %d %s | carriage hits %d %s" % [cfg[0], side, cfg[5][i], r.station_angle(i), o.x, o.y, o.z, rad_to_deg(st.basis.get_euler().y), r.bridge_length(), hit[0], where[0], hit[1], where[1]])
			r.free()
	quit()
