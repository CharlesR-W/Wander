@tool
class_name RelicMesh
extends RefCounted
## Mesh builder for the relics kit: accumulates triangles per material key (no UVs: relic materials are
## triplanar), then `commit()` makes one ArrayMesh with a surface per key. Every shape takes a Transform3D
## `t` that places it. Flat shading unless a shape says `smooth`.
##   box(key, t, size)                         centred box
##   loft(key, t, bottom, top, y0, y1)         prism between two outlines (Vector2 x,z; same count), capped
##   lathe(key, t, profile, sides)             profile of Vector2(radius, y), round about local Y
##   ring(key, t, R, section, sides, a0, a1)   a ring about local Y; section = closed outline of
##                                             Vector2(radial offset, y); a0..a1 degrees (partial = capped)
##   tube(key, pts, r, sides)                  a round tube through world-ish points (ropes, chains, rods)

var keys: Array[String] = []
var _v := {}
var _n := {}


func _arr(key: String) -> void:
	if not _v.has(key):
		keys.append(key)
		_v[key] = PackedVector3Array()
		_n[key] = PackedVector3Array()


func tri(key: String, a: Vector3, b: Vector3, c: Vector3, na := Vector3.ZERO, nb := Vector3.ZERO, nc := Vector3.ZERO) -> void:
	_arr(key)
	if na == Vector3.ZERO:
		var n := (b - a).cross(c - a)
		if n.length_squared() < 1e-12:
			return
		n = n.normalized()
		na = n; nb = n; nc = n
	# Godot's front faces are clockwise seen from the front: emit a, c, b for a CCW (a, b, c) input
	_v[key].append_array([a, c, b])
	_n[key].append_array([na, nc, nb])


func quad(key: String, a: Vector3, b: Vector3, c: Vector3, d: Vector3) -> void:
	## a, b, c, d counter-clockwise seen from the front
	tri(key, a, b, c)
	tri(key, a, c, d)


func box(key: String, t: Transform3D, size: Vector3) -> void:
	var h := size * 0.5
	var P := []
	for i in 8:
		P.append(t * Vector3(h.x * (1 if i & 4 else -1), h.y * (1 if i & 2 else -1), h.z * (1 if i & 1 else -1)))
	# index = 4*ix + 2*iy + iz
	quad(key, P[1], P[5], P[7], P[3])   # +z
	quad(key, P[4], P[0], P[2], P[6])   # -z
	quad(key, P[5], P[4], P[6], P[7])   # +x
	quad(key, P[0], P[1], P[3], P[2])   # -x
	quad(key, P[3], P[7], P[6], P[2])   # +y
	quad(key, P[0], P[4], P[5], P[1])   # -y


func loft(key: String, t: Transform3D, bottom: PackedVector2Array, top: PackedVector2Array, y0: float, y1: float, caps := true) -> void:
	var n := bottom.size()
	# outline must be counter-clockwise seen from +Y (x right, z toward viewer... i.e. area sign check)
	var area := 0.0
	for i in n:
		var a := bottom[i]; var b := bottom[(i + 1) % n]
		area += a.x * b.y - b.x * a.y
	var rev := area > 0.0
	for i in n:
		var i0 := i; var i1 := (i + 1) % n
		if rev:
			i0 = (n - i) % n; i1 = (n - i - 1 + n) % n
		var a := t * Vector3(bottom[i0].x, y0, bottom[i0].y)
		var b := t * Vector3(bottom[i1].x, y0, bottom[i1].y)
		var c := t * Vector3(top[i1].x, y1, top[i1].y)
		var d := t * Vector3(top[i0].x, y1, top[i0].y)
		quad(key, a, b, c, d)
	if caps:
		var ct := Vector2.ZERO; var cb := Vector2.ZERO
		for i in n:
			ct += top[i]; cb += bottom[i]
		ct /= n; cb /= n
		for i in n:
			var i0 := i; var i1 := (i + 1) % n
			if rev:
				i0 = (n - i) % n; i1 = (n - i - 1 + n) % n
			tri(key, t * Vector3(ct.x, y1, ct.y), t * Vector3(top[i0].x, y1, top[i0].y), t * Vector3(top[i1].x, y1, top[i1].y))
			tri(key, t * Vector3(cb.x, y0, cb.y), t * Vector3(bottom[i1].x, y0, bottom[i1].y), t * Vector3(bottom[i0].x, y0, bottom[i0].y))


static func ngon(r: float, n: int, phase := 0.0, rz := -1.0) -> PackedVector2Array:
	var o := PackedVector2Array()
	if rz < 0.0:
		rz = r
	for i in n:
		var a := TAU * i / n + phase
		o.append(Vector2(cos(a) * r, sin(a) * rz))
	return o


static func rect(w: float, d: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(-w / 2, -d / 2), Vector2(w / 2, -d / 2), Vector2(w / 2, d / 2), Vector2(-w / 2, d / 2)])


func lathe(key: String, t: Transform3D, profile: PackedVector2Array, sides := 16, smooth := true, cap_top := true) -> void:
	var rows := []
	for p in profile:
		var row := []
		for s in sides:
			var a := TAU * s / sides
			row.append(Vector3(cos(a) * p.x, p.y, sin(a) * p.x))
		rows.append(row)
	for j in profile.size() - 1:
		var dr := profile[j + 1].x - profile[j].x
		var dy := profile[j + 1].y - profile[j].y
		var nn := Vector2(dy, -dr).normalized()   # outward (radial, y) normal of this band
		for s in sides:
			var s1 := (s + 1) % sides
			var a: Vector3 = rows[j][s]; var b: Vector3 = rows[j][s1]
			var c: Vector3 = rows[j + 1][s1]; var d: Vector3 = rows[j + 1][s]
			if smooth:
				var na := _ln(t, s, sides, nn); var nb := _ln(t, s1, sides, nn)
				tri(key, t * a, t * d, t * c, na, na, nb)
				tri(key, t * a, t * c, t * b, na, nb, nb)
			else:
				quad(key, t * a, t * d, t * c, t * b)
	if cap_top and profile[profile.size() - 1].x > 0.001:
		var last: Array = rows[rows.size() - 1]
		var cy := profile[profile.size() - 1].y
		for s in sides:
			tri(key, t * Vector3(0, cy, 0), t * last[(s + 1) % sides], t * last[s])


func _ln(t: Transform3D, s: int, sides: int, nn: Vector2) -> Vector3:
	var a := TAU * s / sides
	return (t.basis * Vector3(cos(a) * nn.x, nn.y, sin(a) * nn.x)).normalized()


func ring(key: String, t: Transform3D, R: float, section: PackedVector2Array, sides := 48, a0 := 0.0, a1 := 360.0, smooth := false) -> void:
	## Sweep `section` (Vector2(radial offset, y), closed, counter-clockwise in (r, y)) round local Y.
	var full := absf(a1 - a0) >= 359.99
	var steps := maxi(2, int(ceil(sides * absf(a1 - a0) / 360.0)))
	var m := section.size()
	var rows := []
	for s in steps + 1:
		var a := deg_to_rad(lerpf(a0, a1, float(s) / steps))
		var dir := Vector3(cos(a), 0, sin(a))
		var row := []
		for p in section:
			row.append(dir * (R + p.x) + Vector3(0, p.y, 0))
		rows.append(row)
	for s in steps:
		for k in m:
			var k1 := (k + 1) % m
			var a: Vector3 = rows[s][k]; var b: Vector3 = rows[s][k1]
			var c: Vector3 = rows[s + 1][k1]; var d: Vector3 = rows[s + 1][k]
			if smooth:
				var e := section[k1] - section[k]
				var nn := Vector2(e.y, -e.x).normalized()
				var n0 := _rn(t, lerpf(a0, a1, float(s) / steps), nn)
				var n1 := _rn(t, lerpf(a0, a1, float(s + 1) / steps), nn)
				tri(key, t * a, t * b, t * c, n0, n0, n1)
				tri(key, t * a, t * c, t * d, n0, n1, n1)
			else:
				quad(key, t * a, t * b, t * c, t * d)
	if not full:
		_cap(key, t, rows[0], false)
		_cap(key, t, rows[steps], true)


func _rn(t: Transform3D, deg: float, nn: Vector2) -> Vector3:
	var a := deg_to_rad(deg)
	return (t.basis * (Vector3(cos(a), 0, sin(a)) * nn.x + Vector3(0, nn.y, 0))).normalized()


func _cap(key: String, t: Transform3D, row: Array, flip: bool) -> void:
	var c := Vector3.ZERO
	for p in row:
		c += p
	c /= row.size()
	for k in row.size():
		var a: Vector3 = row[k]; var b: Vector3 = row[(k + 1) % row.size()]
		if flip:
			tri(key, t * c, t * a, t * b)
		else:
			tri(key, t * c, t * b, t * a)


func tube(key: String, pts: PackedVector3Array, r: float, sides := 6) -> void:
	if pts.size() < 2:
		return
	var rings := []
	var prev_up := Vector3.UP
	for i in pts.size():
		var d: Vector3
		if i == 0:
			d = pts[1] - pts[0]
		elif i == pts.size() - 1:
			d = pts[i] - pts[i - 1]
		else:
			d = pts[i + 1] - pts[i - 1]
		d = d.normalized()
		var up := prev_up
		if absf(up.dot(d)) > 0.95:
			up = Vector3.RIGHT
		var x := up.cross(d).normalized()
		var y := d.cross(x).normalized()
		prev_up = y
		var row := []
		for s in sides:
			var a := TAU * s / sides
			row.append([pts[i] + (x * cos(a) + y * sin(a)) * r, (x * cos(a) + y * sin(a))])
		rings.append(row)
	for i in pts.size() - 1:
		for s in sides:
			var s1 := (s + 1) % sides
			var A: Array = rings[i][s]; var B: Array = rings[i][s1]
			var C: Array = rings[i + 1][s1]; var D: Array = rings[i + 1][s]
			tri(key, A[0], D[0], C[0], A[1], D[1], C[1])
			tri(key, A[0], C[0], B[0], A[1], C[1], B[1])


static func catenary(a: Vector3, b: Vector3, sag: float, n := 16) -> PackedVector3Array:
	## Points from a to b hanging `sag` m below the straight line at the middle (a parabola).
	var o := PackedVector3Array()
	for i in n + 1:
		var u := float(i) / n
		o.append(a.lerp(b, u) + Vector3(0, -4.0 * sag * u * (1.0 - u), 0))
	return o


func merge_from(o: RelicMesh, t: Transform3D) -> void:
	## Append another builder's triangles, moved by t (rigid transforms; normals turned with it).
	for k in o.keys:
		_arr(k)
		var vs: PackedVector3Array = o._v[k]
		var ns: PackedVector3Array = o._n[k]
		for i in vs.size():
			_v[k].append(t * vs[i])
			_n[k].append((t.basis * ns[i]).normalized())


func is_empty() -> bool:
	return keys.is_empty()


func commit(mats: Dictionary) -> ArrayMesh:
	## mats: key -> Material. One surface per key, in first-use order.
	var am := ArrayMesh.new()
	for k in keys:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = _v[k]
		arr[Mesh.ARRAY_NORMAL] = _n[k]
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		am.surface_set_material(am.get_surface_count() - 1, mats.get(k))
	return am


func tris() -> int:
	var t := 0
	for k in keys:
		t += _v[k].size() / 3
	return t
