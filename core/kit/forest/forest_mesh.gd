extends RefCounted
## Mesh helpers for the forest kit (GiantTree, TrunkBridge, FarTrunks): tubes along a spine with a
## per-vertex radius, smooth normals (wrapped round the tube, so no seam), tangents, UVs in metres /
## `tile` (U round, V along), UV2.y = height above the owner's origin (bark moss climbs from the ground),
## vertex colour (r moss, b 1 - worn). Godot front faces are clockwise; `_tri` orders each triangle so
## its front faces outward.

var verts := PackedVector3Array()
var norms := PackedVector3Array()
var tans := PackedFloat32Array()
var uvs := PackedVector2Array()
var uv2s := PackedVector2Array()
var cols := PackedColorArray()
var idx := PackedInt32Array()


## spine: ring centres; rad(i, theta, centre, dir) -> radius in m (theta 0 = the frame's first axis);
## color_fn(i, theta, pos) -> Color or null. first_axis: the direction theta 0 points to at ring 0 (it is
## carried along the spine by parallel transport); theta grows counter-clockwise seen from the tube's end.
func tube(spine: PackedVector3Array, seg: int, rad: Callable, tile: float, first_axis: Vector3,
		color_fn: Callable = Callable(), u_repeats: float = 0.0, v_start := 0.0) -> void:
	var n := spine.size()
	if n < 2:
		return
	var base := verts.size()
	# frames by parallel transport
	var tangents: Array[Vector3] = []
	for i in n:
		var a := spine[maxi(i - 1, 0)]
		var b := spine[mini(i + 1, n - 1)]
		tangents.append((b - a).normalized())
	var ax := (first_axis - tangents[0] * first_axis.dot(tangents[0])).normalized()
	if ax.length() < 0.1:
		ax = tangents[0].cross(Vector3.FORWARD).normalized()
	var axes: Array[Vector3] = [ax]
	for i in range(1, n):
		var t0 := tangents[i - 1]
		var t1 := tangents[i]
		var q := t0.cross(t1)
		var a2 := axes[i - 1]
		if q.length() > 1e-5:
			var ang := t0.angle_to(t1)
			a2 = a2.rotated(q.normalized(), ang)
		a2 = (a2 - t1 * a2.dot(t1)).normalized()
		axes.append(a2)
	# mean circumference -> U repeats (integer, so the seam matches)
	var vlen := v_start
	var pos: Array = []
	for i in n:
		var row := PackedVector3Array()
		var t := tangents[i]
		var x := axes[i]
		var y := t.cross(x)
		for j in seg:
			var th := TAU * j / seg
			var d := x * cos(th) + y * sin(th)
			row.append(spine[i] + d * float(rad.call(i, th, spine[i], d)))
		pos.append(row)
	if u_repeats <= 0.0:
		var circ := 0.0
		for i in n:
			var prow: PackedVector3Array = pos[i]
			var r0 := (prow[0] - spine[i]).length()
			circ += TAU * r0
		u_repeats = maxf(1.0, roundf(circ / n / tile))
	for i in n:
		if i > 0:
			vlen += spine[i].distance_to(spine[i - 1]) / tile
		var row: PackedVector3Array = pos[i]
		var prev: PackedVector3Array = pos[maxi(i - 1, 0)]
		var nxt: PackedVector3Array = pos[mini(i + 1, n - 1)]
		for j in seg + 1:
			var jj := j % seg
			var p := row[jj]
			var du := row[(jj + 1) % seg] - row[(jj - 1 + seg) % seg]
			var dv := nxt[jj] - prev[jj]
			var nm := du.cross(dv)
			if nm.length() < 1e-8:
				nm = p - spine[i]
			nm = nm.normalized()
			if nm.dot(p - spine[i]) < 0.0:
				nm = -nm
			verts.append(p)
			norms.append(nm)
			var tg := du.normalized()
			var bsign := 1.0 if nm.cross(tg).dot(dv) >= 0.0 else -1.0
			tans.append_array([tg.x, tg.y, tg.z, bsign])
			uvs.append(Vector2(u_repeats * j / seg, vlen))
			uv2s.append(Vector2(0, p.y))
			var c: Variant = color_fn.call(i, TAU * jj / seg, p) if color_fn.is_valid() else null
			cols.append(c if c != null else Color(1, 1, 1, 1))
	for i in n - 1:
		for j in seg:
			var a := base + i * (seg + 1) + j
			var b := a + 1
			var c2 := a + seg + 1
			var d2 := c2 + 1
			_tri(a, c2, b)
			_tri(b, c2, d2)


func _tri(a: int, b: int, c: int) -> void:
	var fn := (verts[b] - verts[a]).cross(verts[c] - verts[a])
	var on := norms[a] + norms[b] + norms[c]
	if fn.dot(on) > 0.0:
		idx.append_array([a, c, b])
	else:
		idx.append_array([a, b, c])


func commit(mesh: ArrayMesh, mat: Material) -> void:
	if verts.is_empty():
		return
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_TANGENT] = tans
	arr[Mesh.ARRAY_TEX_UV] = uvs
	arr[Mesh.ARRAY_TEX_UV2] = uv2s
	arr[Mesh.ARRAY_COLOR] = cols
	arr[Mesh.ARRAY_INDEX] = idx
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	mesh.surface_set_material(mesh.get_surface_count() - 1, mat)


## Triangle soup (for a ConcavePolygonShape3D), optionally only every `stride`-th ring column.
func faces() -> PackedVector3Array:
	var f := PackedVector3Array()
	f.resize(idx.size())
	for i in idx.size():
		f[i] = verts[idx[i]]
	return f


## Catmull-Rom resample of control points to a step in metres.
static func spline(ctrl: PackedVector3Array, step: float) -> PackedVector3Array:
	var out := PackedVector3Array()
	var n := ctrl.size()
	for i in n - 1:
		var p0 := ctrl[maxi(i - 1, 0)]
		var p1 := ctrl[i]
		var p2 := ctrl[i + 1]
		var p3 := ctrl[mini(i + 2, n - 1)]
		var k := maxi(1, int(ceil(p1.distance_to(p2) / step)))
		for s in k:
			var t := float(s) / k
			var t2 := t * t
			var t3 := t2 * t
			out.append(0.5 * ((2.0 * p1) + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
				+ (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3))
	out.append(ctrl[n - 1])
	return out
