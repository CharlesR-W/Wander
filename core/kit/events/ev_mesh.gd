@tool
extends RefCounted
## Small mesh builders for the event set pieces (core/kit/events/). Flat-shaded, with normals and
## UVs (box-projected), so local-triplanar or UV materials both work on moving parts.


## An irregular stone block: an n-sided prism, top at y = 0 (slightly tilted), a chamfer `bevel` m
## down, widening by `taper` toward the bottom at y = -h. `w` x `d` is the top's size.
static func stone(rng: RandomNumberGenerator, w: float, d: float, h: float, sides := 7, bevel := 0.06,
		taper := 0.1, tilt := 0.05) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ring: Array[Vector2] = []
	var a0 := rng.randf() * TAU
	for i in sides:
		var a := a0 + TAU * (i + rng.randf_range(-0.18, 0.18)) / sides
		var r := rng.randf_range(0.74, 1.0)
		ring.append(Vector2(cos(a) * w * 0.5 * r, sin(a) * d * 0.5 * r))
	var tx := rng.randf_range(-tilt, tilt)
	var tz := rng.randf_range(-tilt, tilt)
	var top := func(p: Vector2, inset: float, y: float) -> Vector3:
		var q := p * inset
		return Vector3(q.x, y + q.x * tx + q.y * tz, q.y)
	var inset := 1.0 - 2.0 * bevel / maxf(minf(w, d), 0.1)
	var t_ring: Array[Vector3] = []
	var b_ring: Array[Vector3] = []
	var f_ring: Array[Vector3] = []
	for p in ring:
		t_ring.append(top.call(p, inset, 0.0))
		b_ring.append(top.call(p, 1.0, -bevel))
		f_ring.append(Vector3(p.x * (1.0 + taper), -h, p.y * (1.0 + taper)))
	var c := Vector3(0, 0, 0)
	for v in t_ring: c += v
	c /= t_ring.size()
	var o := Vector3(0, -h * 0.5, 0)
	for i in sides:
		var j := (i + 1) % sides
		_tri(st, c, t_ring[j], t_ring[i], o)
		_quad(st, t_ring[i], t_ring[j], b_ring[j], b_ring[i], o)
		_quad(st, b_ring[i], b_ring[j], f_ring[j], f_ring[i], o)
	var bc := Vector3(0, -h, 0)
	for i in sides:
		_tri(st, bc, f_ring[i], f_ring[(i + 1) % sides], o)
	return st.commit()


## A surface of revolution about Y from `profile` points (x = radius, y = height), outside facing out.
static func lathe(profile: PackedVector2Array, segs := 24, cap_top := false) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(0)
	for i in segs:
		var a0 := TAU * i / segs
		var a1 := TAU * (i + 1) / segs
		for k in profile.size() - 1:
			var p0 := profile[k]
			var p1 := profile[k + 1]
			var v00 := Vector3(cos(a0) * p0.x, p0.y, sin(a0) * p0.x)
			var v01 := Vector3(cos(a1) * p0.x, p0.y, sin(a1) * p0.x)
			var v10 := Vector3(cos(a0) * p1.x, p1.y, sin(a0) * p1.x)
			var v11 := Vector3(cos(a1) * p1.x, p1.y, sin(a1) * p1.x)
			# Godot's front faces wind clockwise seen from outside
			for v in [[v00, Vector2(float(i) / segs, float(k))], [v11, Vector2(float(i + 1) / segs, float(k + 1))], [v10, Vector2(float(i) / segs, float(k + 1))],
					[v00, Vector2(float(i) / segs, float(k))], [v01, Vector2(float(i + 1) / segs, float(k))], [v11, Vector2(float(i + 1) / segs, float(k + 1))]]:
				st.set_uv(v[1]); st.add_vertex(v[0])
		if cap_top:
			var p := profile[profile.size() - 1]
			st.set_uv(Vector2(0.5, 0.5)); st.add_vertex(Vector3(0, p.y, 0))
			st.set_uv(Vector2(1, 0)); st.add_vertex(Vector3(cos(a0) * p.x, p.y, sin(a0) * p.x))
			st.set_uv(Vector2(0, 0)); st.add_vertex(Vector3(cos(a1) * p.x, p.y, sin(a1) * p.x))
	st.generate_normals()
	return st.commit()


## A box from `a` (min corner) to `b` (max corner) added to `st`, with UVs in metres.
static func box(st: SurfaceTool, a: Vector3, b: Vector3) -> void:
	var p := [Vector3(a.x, a.y, a.z), Vector3(b.x, a.y, a.z), Vector3(b.x, a.y, b.z), Vector3(a.x, a.y, b.z),
		Vector3(a.x, b.y, a.z), Vector3(b.x, b.y, a.z), Vector3(b.x, b.y, b.z), Vector3(a.x, b.y, b.z)]
	var o := (a + b) * 0.5
	_quad(st, p[4], p[5], p[6], p[7], o)   # top
	_quad(st, p[3], p[2], p[1], p[0], o)   # bottom
	_quad(st, p[7], p[6], p[2], p[3], o)   # +z
	_quad(st, p[5], p[4], p[0], p[1], o)   # -z
	_quad(st, p[6], p[5], p[1], p[2], o)   # +x
	_quad(st, p[4], p[7], p[3], p[0], o)   # -x


## A triangle of a convex solid whose inside contains `o`: faced outward whatever order it is given in
## (Godot's front faces wind clockwise seen from outside).
static func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, o: Vector3) -> void:
	var n := (b - a).cross(c - a)
	if n.length_squared() < 1e-12: return
	n = n.normalized()
	if n.dot((a + b + c) / 3.0 - o) < 0.0:
		n = -n
		var tmp := b; b = c; c = tmp
	for v in [a, c, b]:
		st.set_normal(n)
		st.set_uv(_uv(v, n))
		st.add_vertex(v)


static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, o: Vector3) -> void:
	_tri(st, a, b, c, o)
	_tri(st, a, c, d, o)


static func _uv(v: Vector3, n: Vector3) -> Vector2:
	var m := n.abs()
	if m.y >= m.x and m.y >= m.z: return Vector2(v.x, v.z)
	if m.x >= m.z: return Vector2(v.z, -v.y)
	return Vector2(v.x, -v.y)
