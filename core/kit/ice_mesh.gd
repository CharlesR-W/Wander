class_name IceMesh
extends RefCounted
## Small helpers shared by the ice kit (IceCave, IceFormation, IceCrevasse): flat-shaded triangle
## soup with explicit normals and vertex colours, plus trimesh collision. Not a node.
## Vertex COLOR.r < 1 marks blue "core" ice, COLOR.g is depth brightness (see ice.gdshader).

var st := SurfaceTool.new()
var faces := PackedVector3Array()   # for collision
var collide := true
## 0 = hard flat facets; up to 1 = smooth swells. Between, facets stay visible but soft.
var softness := 0.0
## > 0 bakes concavity into vertex COLOR.b (1 open .. 0 deep recess), used by ice.gdshader as
## ambient occlusion and thicker, bluer ice. Strength per metre of local concavity.
var cavity := 0.0
## Smoothing passes over the cavity values (larger = broader recesses).
var cavity_blur := 3
var _tris: Array = []   # deferred triangles when softness > 0: [a, b, c, n, ca, cb, cc]

func _init() -> void:
	st.begin(Mesh.PRIMITIVE_TRIANGLES)

## Adds triangle a,b,c facing `toward` (any vector on the visible side). Godot front faces are
## clockwise seen from the front, i.e. normal = (c - a) x (b - a).
func tri(a: Vector3, b: Vector3, c: Vector3, toward: Vector3, col_a := Color.WHITE, col_b := Color.WHITE, col_c := Color.WHITE) -> void:
	var n := (c - a).cross(b - a)
	if n.length_squared() < 1e-10: return
	if n.dot(toward) < 0.0:
		var t := b; b = c; c = t
		var tc := col_b; col_b = col_c; col_c = tc
		n = -n
	n = n.normalized()
	if collide:
		faces.append(a); faces.append(b); faces.append(c)
	if softness > 0.0 or cavity > 0.0:
		_tris.append([a, b, c, n, col_a, col_b, col_c])
		return
	st.set_normal(n); st.set_color(col_a); st.add_vertex(a)
	st.set_normal(n); st.set_color(col_b); st.add_vertex(b)
	st.set_normal(n); st.set_color(col_c); st.add_vertex(c)

## Triangle wound like the reference triangle ra, rb, rc seen from `toward` (not by its own shape):
## for displaced grids, so a triangle that tilts past edge-on keeps a winding consistent with its
## neighbours instead of being flipped to face the wrong side.
func tri_ref(a: Vector3, b: Vector3, c: Vector3, ra: Vector3, rb: Vector3, rc: Vector3, toward: Vector3, col_a := Color.WHITE, col_b := Color.WHITE, col_c := Color.WHITE) -> void:
	if (rc - ra).cross(rb - ra).dot(toward) < 0.0:
		var t := b; b = c; c = t
		var tc := col_b; col_b = col_c; col_c = tc
	var n := (c - a).cross(b - a)
	if n.length_squared() < 1e-10: return
	n = n.normalized()
	if collide:
		faces.append(a); faces.append(b); faces.append(c)
	if softness > 0.0 or cavity > 0.0:
		_tris.append([a, b, c, n, col_a, col_b, col_c])
		return
	st.set_normal(n); st.set_color(col_a); st.add_vertex(a)
	st.set_normal(n); st.set_color(col_b); st.add_vertex(b)
	st.set_normal(n); st.set_color(col_c); st.add_vertex(c)

## quad() wound by the undeformed reference quad ra..rd (see tri_ref).
func quad_ref(a: Vector3, b: Vector3, c: Vector3, d: Vector3, ra: Vector3, rb: Vector3, rc: Vector3, rd: Vector3, toward: Vector3, flip := false, ca := Color.WHITE, cb := Color.WHITE, cc := Color.WHITE, cd := Color.WHITE) -> void:
	if flip:
		tri_ref(a, b, d, ra, rb, rd, toward, ca, cb, cd); tri_ref(b, c, d, rb, rc, rd, toward, cb, cc, cd)
	else:
		tri_ref(a, b, c, ra, rb, rc, toward, ca, cb, cc); tri_ref(a, c, d, ra, rc, rd, toward, ca, cc, cd)

## Quad a-b-c-d (in order around the edge) as two triangles, diagonal chosen by `flip`.
func quad(a: Vector3, b: Vector3, c: Vector3, d: Vector3, toward: Vector3, flip := false, ca := Color.WHITE, cb := Color.WHITE, cc := Color.WHITE, cd := Color.WHITE) -> void:
	if flip:
		tri(a, b, d, toward, ca, cb, cd); tri(b, c, d, toward, cb, cc, cd)
	else:
		tri(a, b, c, toward, ca, cb, cc); tri(a, c, d, toward, ca, cc, cd)

static func _key(v: Vector3) -> Vector3i:
	return Vector3i(roundi(v.x * 200.0), roundi(v.y * 200.0), roundi(v.z * 200.0))

func commit() -> ArrayMesh:
	if _tris.size() > 0:
		var acc := {}
		for t in _tris:
			for i in 3:
				var k := _key(t[i])
				acc[k] = acc.get(k, Vector3.ZERO) + t[3]
		var cav := {}
		if cavity > 0.0:
			cav = _bake_cavity(acc)
		for t in _tris:
			var fn: Vector3 = t[3]
			for i in 3:
				var k := _key(t[i])
				var sm: Vector3 = (acc[k] as Vector3).normalized()
				st.set_normal(fn.lerp(sm, softness).normalized() if softness > 0.0 else fn)
				var col: Color = t[4 + i]
				if cavity > 0.0: col.b = minf(col.b, 1.0 - float(cav.get(k, 0.0)))
				st.set_color(col)
				st.add_vertex(t[i])
		_tris.clear()
	return st.commit()

## Per position: how far the 1-ring centroid sits in front of the vertex (concave = positive),
## divided by the ring's mean edge length, then blurred over neighbours. Returns key -> 0..1.
func _bake_cavity(nrm: Dictionary) -> Dictionary:
	var pos := {}; var nb := {}
	for t in _tris:
		for i in 3:
			var k := _key(t[i])
			pos[k] = t[i]
			if not nb.has(k): nb[k] = {}
			nb[k][_key(t[(i + 1) % 3])] = true
			nb[k][_key(t[(i + 2) % 3])] = true
	var val := {}
	for k in pos:
		var p: Vector3 = pos[k]
		var c := Vector3.ZERO; var el := 0.0; var n := 0
		for j in nb[k]:
			var q: Vector3 = pos[j]
			c += q; el += p.distance_to(q); n += 1
		if n == 0: val[k] = 0.0; continue
		c /= n; el /= n
		val[k] = (c - p).dot((nrm[k] as Vector3).normalized()) / maxf(el, 1e-3)
	for _pass in cavity_blur:
		var nv := {}
		for k in val:
			var s: float = val[k]; var n := 1
			for j in nb[k]:
				s += float(val[j]); n += 1
			nv[k] = s / n
		val = nv
	for k in val:
		val[k] = clampf(float(val[k]) * cavity, 0.0, 1.0)
	return val

## MeshInstance3D (+ StaticBody3D with trimesh collision when collide) as INTERNAL children of `parent`.
func attach(parent: Node, name_: String, mat: Material, footstep := "", cast := GeometryInstance3D.SHADOW_CASTING_SETTING_ON) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = name_
	mi.mesh = commit()
	mi.material_override = mat
	mi.cast_shadow = cast
	parent.add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	if collide and faces.size() > 0:
		var body := StaticBody3D.new()
		body.name = name_ + "Body"
		if footstep != "": body.set_meta("footstep", footstep)
		var cs := CollisionShape3D.new()
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(faces)
		cs.shape = shape
		body.add_child(cs)
		mi.add_child(body)
	return mi

## Deterministic hash noise in [-1, 1] for a lattice key.
static func hash11(x: float, y: float, z: float, s: int) -> float:
	var h := int(x * 73856.093) ^ int(y * 19349.663) ^ int(z * 83492.791) ^ (s * 2654435761)
	h = (h ^ (h >> 13)) * 1274126177
	h = h ^ (h >> 16)
	return float(h & 0xFFFF) / 32767.5 - 1.0

## Shared-vertex meshes (IceCavern): area-weighted vertex normals and baked concavity (the same
## measure as _bake_cavity: 1-ring centroid in front of the vertex / mean edge length, blurred `blur`
## times, times `cavity_`, clamped 0..1) for positions + triangle indices wound as tri() winds them
## (front face normal = (c - a) x (b - a)). Returns [PackedVector3Array normals, PackedFloat32Array cavity].
static func indexed_shading(pos: PackedVector3Array, idx: PackedInt32Array, cavity_: float, blur := 3) -> Array:
	var n := pos.size()
	var nrm := PackedVector3Array(); nrm.resize(n)
	var csum := PackedVector3Array(); csum.resize(n)
	var cnt := PackedFloat32Array(); cnt.resize(n)
	var elen := PackedFloat32Array(); elen.resize(n)
	for t in range(0, idx.size(), 3):
		var a := idx[t]; var b := idx[t + 1]; var c := idx[t + 2]
		var pa := pos[a]; var pb := pos[b]; var pc := pos[c]
		var fn := (pc - pa).cross(pb - pa)
		nrm[a] += fn; nrm[b] += fn; nrm[c] += fn
		csum[a] += pb + pc; csum[b] += pa + pc; csum[c] += pa + pb
		cnt[a] += 2.0; cnt[b] += 2.0; cnt[c] += 2.0
		var lab := pa.distance_to(pb); var lbc := pb.distance_to(pc); var lca := pc.distance_to(pa)
		elen[a] += lab + lca; elen[b] += lab + lbc; elen[c] += lbc + lca
	var val := PackedFloat32Array(); val.resize(n)
	for v in n:
		var nv := nrm[v].normalized()
		nrm[v] = nv
		if cnt[v] > 0.0:
			val[v] = (csum[v] / cnt[v] - pos[v]).dot(nv) / maxf(elen[v] / cnt[v], 1e-3)
	for _pass in blur:
		var acc := val.duplicate()
		var k := PackedFloat32Array(); k.resize(n); k.fill(1.0)
		for t in range(0, idx.size(), 3):
			var a := idx[t]; var b := idx[t + 1]; var c := idx[t + 2]
			var va := val[a]; var vb := val[b]; var vc := val[c]
			acc[a] += vb + vc; acc[b] += va + vc; acc[c] += va + vb
			k[a] += 2.0; k[b] += 2.0; k[c] += 2.0
		for v in n:
			val[v] = acc[v] / k[v]
	for v in n:
		val[v] = clampf(val[v] * cavity_, 0.0, 1.0)
	return [nrm, val]
