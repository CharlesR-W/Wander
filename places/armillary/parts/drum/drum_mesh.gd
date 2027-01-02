@tool
extends RefCounted
## Small, fast mesh builder for the drum: packed arrays per material slot, one surface each.
## Every palette material is local-triplanar, so only normals matter (UVs are zero, no tangents).
## `cuts` are convex volumes (arrays of Planes pointing OUT) subtracted from anything added with `cut = true`.

var v := {}
var n := {}
var cuts: Array = []
var faces := PackedVector3Array()          # collision triangles

func tri(slot: String, a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3) -> void:
	if not v.has(slot):
		v[slot] = PackedVector3Array(); n[slot] = PackedVector3Array()
	var x := (b - a).cross(c - a)
	if x.length_squared() < 1e-12: return
	if x.dot(na + nb + nc) > 0.0:        # Godot front faces are clockwise
		v[slot].append_array([a, c, b]); n[slot].append_array([na, nc, nb])
	else:
		v[slot].append_array([a, b, c]); n[slot].append_array([na, nb, nc])

## Flat convex polygon.
func poly(slot: String, p: PackedVector3Array, nrm: Vector3, cut := false) -> void:
	if cut and not cuts.is_empty():
		for q in _minus(p): poly(slot, q, nrm)
		return
	for i in range(1, p.size() - 1):
		tri(slot, p[0], p[i], p[i + 1], nrm, nrm, nrm)

## Quad whose normals point to (or away from) an axis: smooth cylinder wall.
func curved(slot: String, p: PackedVector3Array, nf: Callable, cut := false) -> void:
	var parts := _minus(p) if cut and not cuts.is_empty() else [p]
	for q in parts:
		for i in range(1, q.size() - 1):
			tri(slot, q[0], q[i], q[i + 1], nf.call(q[0]), nf.call(q[i]), nf.call(q[i + 1]))

func _minus(p: PackedVector3Array) -> Array:
	var todo := [p]
	for c: Array in cuts:
		var next := []
		for q: PackedVector3Array in todo:
			var rest := q
			for pl: Plane in c:
				if rest.size() < 3: break
				var out := Geometry3D.clip_polygon(rest, Plane(-pl.normal, -pl.d))   # keeps the side above pl
				if out.size() >= 3: next.append(out)
				rest = Geometry3D.clip_polygon(rest, pl)
		todo = next
	return todo

func in_cut(p: Vector3, grow := 0.0) -> bool:
	for c: Array in cuts:
		var inside := true
		for pl: Plane in c:
			if pl.distance_to(p) > grow: inside = false; break
		if inside: return true
	return false

## Convex prism.
func prism(slot: String, top: PackedVector3Array, off: Vector3) -> void:
	var c := off * 0.5
	for p in top: c += p / top.size()
	var bot := PackedVector3Array()
	for p in top: bot.append(p + off)
	var nt := -off.normalized()
	var x := (top[1] - top[0]).cross(top[2] - top[0]).normalized()
	if x.length() > 0.5: nt = x if x.dot(off) < 0 else -x
	poly(slot, top, nt); poly(slot, bot, -nt)
	for i in top.size():
		var j := (i + 1) % top.size()
		var m := (top[j] - top[i]).cross(off).normalized()
		if m.dot((top[i] + top[j] + off) * 0.5 - c) < 0: m = -m
		poly(slot, PackedVector3Array([top[i], top[j], bot[j], bot[i]]), m)

func box(slot: String, c: Vector3, x: Vector3, y: Vector3, z: Vector3) -> void:   # full-length edge vectors
	prism(slot, PackedVector3Array([c + (y - x - z) / 2, c + (y + x - z) / 2, c + (y + x + z) / 2, c + (y - x + z) / 2]), -y)

## Bar from a to b; w across, h along `up`.
func beam(slot: String, a: Vector3, b: Vector3, w: float, h: float, up := Vector3.UP) -> void:
	var d := b - a
	if d.length() < 0.002: return
	var x := up.cross(d).normalized()
	if x.length() < 0.5: x = Vector3.RIGHT if absf(d.normalized().x) < 0.9 else Vector3.BACK
	box(slot, (a + b) / 2, x * w, d.cross(x).normalized() * h, d)

func tube(slot: String, a: Vector3, b: Vector3, r: float, sides := 8) -> void:
	var z := (b - a).normalized()
	var x := (Vector3.UP if absf(z.y) < 0.9 else Vector3.RIGHT).cross(z).normalized()
	var y := z.cross(x)
	for i in sides:
		var n0 := x * cos(TAU * i / sides) + y * sin(TAU * i / sides)
		var n1 := x * cos(TAU * (i + 1) / sides) + y * sin(TAU * (i + 1) / sides)
		tri(slot, a + n0 * r, b + n0 * r, b + n1 * r, n0, n0, n1)
		tri(slot, a + n0 * r, b + n1 * r, a + n1 * r, n0, n1, n1)
		tri(slot, b, b + n0 * r, b + n1 * r, z, z, z)
		tri(slot, a, a + n0 * r, a + n1 * r, -z, -z, -z)

func wall(a: Vector3, b: Vector3, h: float, lo := -0.1) -> void:
	var l := Vector3.UP * lo; var u := Vector3.UP * h
	faces.append_array([a + l, b + l, b + u, a + l, b + u, a + u])

func commit(owner: Node3D, slot: String, mat: Material, shadows := true) -> MeshInstance3D:
	if not v.has(slot): return null
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v[slot]; arr[Mesh.ARRAY_NORMAL] = n[slot]
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	mesh.surface_set_material(0, mat)
	var mi := MeshInstance3D.new()
	mi.name = "_" + slot.capitalize()
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	owner.add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	return mi
