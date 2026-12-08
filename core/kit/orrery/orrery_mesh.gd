extends "res://core/kit/steel_mesh.gd"
## Mesh builder for the Orrery kit (core/kit/orrery/orrery.gd). Extends the structural-steel
## builder (slots, prism/box/beam/tube/railing, commit) with: a transform stack (`xf`), UV2, and
## curved primitives: `revolve` (a section profile swept round the Y axis: rings, decks, drums),
## `sphere` (with portals cut out), `gear` (toothed wheel with spokes), `rivet`.
## Collision: everything added while `collide` is true also goes into `walk` (trimesh faces);
## railing walls go into `col_faces` as before. `commit_body(body)` turns both into one shape.
##
## Polar convention (as curved_stairs.gd): P(r, a, y) = (r cos a, y, -r sin a); a = 0 is +X,
## a = 90 deg is -Z, angles grow counter-clockwise seen from above.

var xf := Transform3D.IDENTITY
var uv2 := Vector2.ZERO
var collide := false
var nodraw := false          # collision only: faces go to `walk`, nothing is drawn
var walk := PackedVector3Array()
var rivet_sink = null        # another builder that takes every rivet (committed with a short visibility range)

static func P(r: float, a: float, y: float) -> Vector3:
	return Vector3(r * cos(a), y, -r * sin(a))

func _tri(st: SurfaceTool, p: Array, n: Array, uv: Array, face_n: Vector3) -> void:
	_tri2(st, p, n, uv, [uv2, uv2, uv2], face_n)

func _tri2(st: SurfaceTool, p: Array, n: Array, uv: Array, u2: Array, face_n: Vector3) -> void:
	var b := xf.basis
	var q: Array = [xf * p[0], xf * p[1], xf * p[2]]
	var fn := (b * face_n)
	var order := [0, 1, 2]
	if (q[1] - q[0]).cross(q[2] - q[0]).dot(fn) > 0.0:   # Godot front faces are clockwise
		order = [0, 2, 1]
	if nodraw:
		walk.append(q[order[0]]); walk.append(q[order[1]]); walk.append(q[order[2]])
		return
	for i in order:
		st.set_normal((b * n[i]).normalized()); st.set_uv(uv[i]); st.set_uv2(u2[i]); st.add_vertex(q[i])
	if collide:
		walk.append(q[order[0]]); walk.append(q[order[1]]); walk.append(q[order[2]])

func wall(a: Vector3, b: Vector3, lo: float, hi: float) -> void:
	var up := Vector3.UP
	for p in [a + up * lo, b + up * lo, b + up * hi, a + up * lo, b + up * hi, a + up * hi]:
		col_faces.append(xf * p)

## Post-and-rail balustrade along `pts` (the walking surface at the rail line): posts every
## `post_spacing` m and at corners, a top rail and `mid_rails` thinner rails, `sides`-sided tubes, a
## collision wall per segment. Lighter than SteelMesh.railing (6-sided tubes, no base plates); slot
## "rail" by default (orrery.gd draws it with a plain brass material: thin parts need no texture).
func rail(pts: PackedVector3Array, opts: Dictionary = {}) -> void:
	if pts.size() < 2: return
	var o := {"height": 1.05, "mid_rails": 2, "post_spacing": 2.0, "rail_r": 0.032, "post_r": 0.03,
		"slot": "rail", "sides": 6, "collision": true}
	o.merge(opts, true)
	var was := collide
	collide = false
	var H: float = o["height"]
	var rr: float = o["rail_r"]
	var sides: int = o["sides"]
	var slot: String = o["slot"]
	var up := Vector3.UP
	var cum := [0.0]
	for i in range(1, pts.size()): cum.append(cum[-1] + pts[i - 1].distance_to(pts[i]))
	var total: float = cum[-1]
	var stops: Array = [0.0, total]
	for i in range(1, pts.size() - 1):
		var d0 := pts[i] - pts[i - 1]; d0.y = 0
		var d1 := pts[i + 1] - pts[i]; d1.y = 0
		if d0.length() > 0.001 and d1.length() > 0.001 and d0.normalized().dot(d1.normalized()) < 0.94:
			stops.append(cum[i])
	stops.sort()
	var posts: Array = []
	for j in range(stops.size() - 1):
		var s0: float = stops[j]; var s1: float = stops[j + 1]
		if s1 - s0 < 0.05: continue
		var n := maxi(1, ceili((s1 - s0) / float(o["post_spacing"]) - 0.01))
		for q in n: posts.append(s0 + (s1 - s0) * q / n)
	posts.append(total)
	for sv in posts:
		var p := _at(pts, cum, sv)
		tube(slot, p, p + up * (H - rr), float(o["post_r"]), sides)
	var mids: int = o["mid_rails"]
	for i in range(pts.size() - 1):
		var a := pts[i]; var b := pts[i + 1]
		var dir := (b - a).normalized()
		tube(slot, a + up * H - dir * rr, b + up * H + dir * rr, rr, sides)
		for m_ in mids:
			var h := H * float(m_ + 1) / float(mids + 1)
			tube(slot, a + up * h, b + up * h, rr * 0.7, maxi(4, sides - 1))
		if o["collision"]:
			for q in [a + up * -0.1, b + up * -0.1, b + up * 1.2, a + up * -0.1, b + up * 1.2, a + up * 1.2]:
				col_faces.append(xf * q)
	collide = was

## Railing along an arc at radius r, from a0 to a1 (radians), on a surface at height y.
func rail_arc(r: float, a0: float, a1: float, y: float, opts: Dictionary = {}) -> void:
	var n := maxi(2, ceili(absf(a1 - a0) * r / 1.6))
	var pts := PackedVector3Array()
	for i in n + 1:
		pts.append(P(r, lerpf(a0, a1, float(i) / n), y))
	rail(pts, opts)

## Sweep a section profile (r, y) round the Y axis from a0 to a1 (radians) in `segs` steps.
## Profile points run counter-clockwise in the (r right, y up) plane, so the outward side of each edge
## is to the right of travel. opts: closed (bool, default true), uv_swap (deck boards across the
## walkway: u = along the profile), smooth (bool: average normals across profile vertices, for round
## sections), edges (Array of edge indices to emit; default all). UV = (arc metres, profile metres),
## UV2 = (a / TAU, fraction across the edge) for the engraving atlas.
func revolve(slot: String, prof: PackedVector2Array, a0: float, a1: float, segs: int, opts: Dictionary = {}) -> void:
	var st := _tool(slot)
	var closed: bool = opts.get("closed", true)
	var swap: bool = opts.get("uv_swap", false)
	var smooth: bool = opts.get("smooth", false)
	var only: Array = opts.get("edges", [])
	var disc: float = opts.get("uv2_disc", 0.0)   # UV2 = plan position over a disc of this radius
	var k := prof.size()
	var ne := k if closed else k - 1
	var cum := [0.0]
	for i in ne:
		cum.append(cum[-1] + prof[i].distance_to(prof[(i + 1) % k]))
	# per-edge 2D normals (right of travel)
	var en: Array[Vector2] = []
	for i in ne:
		var d := prof[(i + 1) % k] - prof[i]
		en.append(Vector2(d.y, -d.x).normalized())
	for i in ne:
		if not only.is_empty() and not (i in only): continue
		var p0 := prof[i]
		var p1 := prof[(i + 1) % k]
		var n0: Vector2 = en[i]
		var n1: Vector2 = en[i]
		if smooth:
			var prev := (i - 1 + ne) % ne
			var nxt := (i + 1) % ne
			if closed or i > 0: n0 = (en[i] + en[prev]).normalized()
			if closed or i < ne - 1: n1 = (en[i] + en[nxt]).normalized()
		var rm := (p0.x + p1.x) * 0.5
		# engraving: whole tiles round the circle, each about 12 x as long as the face is wide
		var elen := maxf(0.05, p0.distance_to(p1))
		var tiles := maxf(1.0, roundf(TAU * rm / (12.0 * elen)))
		var us := tiles / 12.0
		for j in segs:
			var aa := lerpf(a0, a1, float(j) / segs)
			var ab := lerpf(a0, a1, float(j + 1) / segs)
			var q := [P(p0.x, aa, p0.y), P(p0.x, ab, p0.y), P(p1.x, ab, p1.y), P(p1.x, aa, p1.y)]
			var nn := [Vector3(n0.x * cos(aa), n0.y, -n0.x * sin(aa)), Vector3(n0.x * cos(ab), n0.y, -n0.x * sin(ab)),
				Vector3(n1.x * cos(ab), n1.y, -n1.x * sin(ab)), Vector3(n1.x * cos(aa), n1.y, -n1.x * sin(aa))]
			var ua := aa * rm; var ub := ab * rm
			var va: float = cum[i]; var vb: float = cum[i + 1]
			var uv := [Vector2(ua, va), Vector2(ub, va), Vector2(ub, vb), Vector2(ua, vb)]
			if swap:
				uv = [Vector2(va, ua), Vector2(va, ub), Vector2(vb, ub), Vector2(vb, ua)]
			var u2 := [Vector2(aa / TAU * us, 0), Vector2(ab / TAU * us, 0), Vector2(ab / TAU * us, 1), Vector2(aa / TAU * us, 1)]
			if disc > 0.0:
				u2 = []
				for qq in q: u2.append(Vector2(qq.x / (2.0 * disc) + 0.5, qq.z / (2.0 * disc) + 0.5))
			var fm := Vector2((n0 + n1).x, (n0 + n1).y).normalized()
			var am := (aa + ab) * 0.5
			var fn := Vector3(fm.x * cos(am), fm.y, -fm.x * sin(am))
			_tri2(st, [q[0], q[1], q[2]], [nn[0], nn[1], nn[2]], [uv[0], uv[1], uv[2]], [u2[0], u2[1], u2[2]], fn)
			_tri2(st, [q[0], q[2], q[3]], [nn[0], nn[2], nn[3]], [uv[0], uv[2], uv[3]], [u2[0], u2[2], u2[3]], fn)

## Flat cap of a revolved section at angle a (the end of an arc segment), closed profile polygon.
## `out` = +1 faces toward increasing angle, -1 toward decreasing.
func revolve_cap(slot: String, prof: PackedVector2Array, a: float, out: float) -> void:
	var pts := PackedVector3Array()
	for p in prof: pts.append(P(p.x, a, p.y))
	var tang := Vector3(-sin(a), 0, -cos(a)) * out
	# fan from the centroid copes with mildly concave profiles
	var c := Vector3.ZERO
	for p in pts: c += p
	c /= pts.size()
	var st := _tool(slot)
	for i in pts.size():
		var p0 := pts[i]; var p1 := pts[(i + 1) % pts.size()]
		_tri(st, [c, p0, p1], [tang, tang, tang], [Vector2(c.x, c.y), Vector2(p0.x, p0.y), Vector2(p1.x, p1.y)], tang)

## UV sphere (UV = longitude, latitude 0..1). opts: inward (normals in), cut: Callable(dir) -> bool
## that returns true where a triangle should be left out (portals), rings, segs.
func sphere(slot: String, c: Vector3, r: float, opts: Dictionary = {}) -> void:
	var st := _tool(slot)
	var rings: int = opts.get("rings", 16)
	var segs: int = opts.get("segs", 32)
	var inward: bool = opts.get("inward", false)
	var cut: Callable = opts.get("cut", Callable())
	var lat0: float = opts.get("lat0", 0.0)      # 0 = north pole .. PI = south pole
	var lat1: float = opts.get("lat1", PI)
	var sgn := -1.0 if inward else 1.0
	for i in rings:
		var t0 := lerpf(lat0, lat1, float(i) / rings)
		var t1 := lerpf(lat0, lat1, float(i + 1) / rings)
		for j in segs:
			var p0 := TAU * j / segs
			var p1 := TAU * (j + 1) / segs
			var d := [_sd(t0, p0), _sd(t0, p1), _sd(t1, p1), _sd(t1, p0)]
			if cut.is_valid():
				var dm: Vector3 = (d[0] + d[1] + d[2] + d[3]).normalized()
				if cut.call(dm): continue
			var uv := [Vector2(float(j) / segs, t0 / PI), Vector2(float(j + 1) / segs, t0 / PI),
				Vector2(float(j + 1) / segs, t1 / PI), Vector2(float(j) / segs, t1 / PI)]
			var q := [c + d[0] * r, c + d[1] * r, c + d[2] * r, c + d[3] * r]
			var nn := [d[0] * sgn, d[1] * sgn, d[2] * sgn, d[3] * sgn]
			var fn: Vector3 = (d[0] + d[1] + d[2] + d[3]).normalized() * sgn
			if (q[0] as Vector3).distance_to(q[1]) > 1e-5:
				_tri2(st, [q[0], q[1], q[2]], [nn[0], nn[1], nn[2]], [uv[0], uv[1], uv[2]], [uv[0], uv[1], uv[2]], fn)
			if (q[2] as Vector3).distance_to(q[3]) > 1e-5:
				_tri2(st, [q[0], q[2], q[3]], [nn[0], nn[2], nn[3]], [uv[0], uv[2], uv[3]], [uv[0], uv[2], uv[3]], fn)

func _sd(t: float, p: float) -> Vector3:
	return Vector3(sin(t) * cos(p), cos(t), -sin(t) * sin(p))

## Circle of a round tube (a torus section) of radius `tr` swept round a circle of radius R in the
## plane spanned by `u` and `v` about centre c. Used for meridian ribs and latitude bands.
func hoop(slot: String, c: Vector3, u: Vector3, v: Vector3, R: float, tr: float, segs := 48, sides := 6, a0 := 0.0, a1 := TAU) -> void:
	var st := _tool(slot)
	var w := u.cross(v).normalized()
	for j in segs:
		var aa := lerpf(a0, a1, float(j) / segs); var ab := lerpf(a0, a1, float(j + 1) / segs)
		var ra := u * cos(aa) + v * sin(aa); var rb := u * cos(ab) + v * sin(ab)
		for s in sides:
			var sa := TAU * s / sides; var sb := TAU * (s + 1) / sides
			var na0 := ra * cos(sa) + w * sin(sa); var na1 := ra * cos(sb) + w * sin(sb)
			var nb0 := rb * cos(sa) + w * sin(sa); var nb1 := rb * cos(sb) + w * sin(sb)
			var q := [c + ra * R + na0 * tr, c + rb * R + nb0 * tr, c + rb * R + nb1 * tr, c + ra * R + na1 * tr]
			var uv := [Vector2(aa * R, sa * tr), Vector2(ab * R, sa * tr), Vector2(ab * R, sb * tr), Vector2(aa * R, sb * tr)]
			var fn := (na0 + nb1).normalized()
			_tri(st, [q[0], q[1], q[2]], [na0, nb0, nb1], [uv[0], uv[1], uv[2]], fn)
			_tri(st, [q[0], q[2], q[3]], [na0, nb1, na1], [uv[0], uv[2], uv[3]], fn)

## Toothed wheel in the plane perpendicular to `axis`, centred at c, `thick` along the axis.
## r = tip radius; teeth; depth = tooth depth; rim = rim width inside the root; spokes (0 = solid web).
func gear(slot: String, c: Vector3, axis: Vector3, r: float, thick: float, teeth: int, depth: float, rim := 0.0, spokes := 6, hub := 0.0) -> void:
	var az := axis.normalized()
	var ref := Vector3.UP if absf(az.y) < 0.9 else Vector3.RIGHT
	var ax := ref.cross(az).normalized()
	var ay := az.cross(ax)
	var old := xf
	xf = old * Transform3D(Basis(ax, ay, az), c)
	var root := r - depth
	var rim_in := root - (rim if rim > 0.0 else r * 0.12)
	var out := PackedVector2Array()
	for t in teeth:
		var a := TAU * t / teeth
		var pitch := TAU / teeth
		out.append(Vector2.from_angle(a) * root)
		out.append(Vector2.from_angle(a + pitch * 0.18) * r)
		out.append(Vector2.from_angle(a + pitch * 0.42) * r)
		out.append(Vector2.from_angle(a + pitch * 0.6) * root)
	var st := _tool(slot)
	var h := thick * 0.5
	# tooth flanks and tips
	for i in out.size():
		var p0 := out[i]; var p1 := out[(i + 1) % out.size()]
		var e := p1 - p0
		var n2 := Vector2(e.y, -e.x).normalized()
		if n2.dot((p0 + p1) * 0.5) < 0: n2 = -n2
		var n := Vector3(n2.x, n2.y, 0)
		_tri(st, [Vector3(p0.x, p0.y, -h), Vector3(p1.x, p1.y, -h), Vector3(p1.x, p1.y, h)], [n, n, n], [Vector2(0, 0), Vector2(e.length(), 0), Vector2(e.length(), thick)], n)
		_tri(st, [Vector3(p0.x, p0.y, -h), Vector3(p1.x, p1.y, h), Vector3(p0.x, p0.y, h)], [n, n, n], [Vector2(0, 0), Vector2(e.length(), thick), Vector2(0, thick)], n)
	# faces: ring between the outline and the rim's inner circle (or the centre when solid)
	var solid := spokes <= 0
	var inner_r := 0.0 if solid else rim_in
	for side: float in [-1.0, 1.0]:
		var n := Vector3(0, 0, side)
		for i in out.size():
			var p0 := out[i]; var p1 := out[(i + 1) % out.size()]
			var i0 := p0.normalized() * inner_r; var i1 := p1.normalized() * inner_r
			var z := h * side
			_tri(st, [Vector3(p0.x, p0.y, z), Vector3(p1.x, p1.y, z), Vector3(i1.x, i1.y, z)], [n, n, n], [p0, p1, i1], n)
			if not solid:
				_tri(st, [Vector3(p0.x, p0.y, z), Vector3(i1.x, i1.y, z), Vector3(i0.x, i0.y, z)], [n, n, n], [p0, i1, i0], n)
	if not solid:
		# inner face of the rim
		var segs := teeth
		for i in segs:
			var a0 := TAU * i / segs; var a1 := TAU * (i + 1) / segs
			var d0 := Vector3(cos(a0), sin(a0), 0); var d1 := Vector3(cos(a1), sin(a1), 0)
			_tri(st, [d0 * rim_in + Vector3(0, 0, -h), d1 * rim_in + Vector3(0, 0, h), d1 * rim_in + Vector3(0, 0, -h)], [-d0, -d1, -d1], [Vector2.ZERO, Vector2.ONE, Vector2.RIGHT], -(d0 + d1).normalized())
			_tri(st, [d0 * rim_in + Vector3(0, 0, -h), d0 * rim_in + Vector3(0, 0, h), d1 * rim_in + Vector3(0, 0, h)], [-d0, -d0, -d1], [Vector2.ZERO, Vector2.UP, Vector2.ONE], -(d0 + d1).normalized())
		var hr := hub if hub > 0.0 else r * 0.16
		tube(slot, Vector3(0, 0, -h * 1.5), Vector3(0, 0, h * 1.5), hr, 12, true)
		for s in spokes:
			var a := TAU * (s + 0.5) / spokes
			var d := Vector3(cos(a), sin(a), 0)
			beam(slot, d * hr * 0.9, d * (rim_in + 0.02), thick * 0.55, r * 0.09, Vector3(0, 0, 1))
	xf = old

## A low hexagonal dome rivet head at p facing n.
func rivet(slot: String, p: Vector3, n: Vector3, rr := 0.035) -> void:
	if rivet_sink != null:
		rivet_sink.xf = xf
		rivet_sink.rivet(slot, p, n, rr)
		return
	var st := _tool(slot)
	var az := n.normalized()
	var ref := Vector3.UP if absf(az.y) < 0.9 else Vector3.RIGHT
	var ax := ref.cross(az).normalized()
	var ay := az.cross(ax)
	var top := p + az * rr * 0.6
	for i in 6:
		var a0 := TAU * i / 6.0; var a1 := TAU * (i + 1) / 6.0
		var q0 := p + (ax * cos(a0) + ay * sin(a0)) * rr
		var q1 := p + (ax * cos(a1) + ay * sin(a1)) * rr
		var fn := ((q0 + q1) * 0.5 - p).normalized() * 0.6 + az * 0.8
		_tri(st, [top, q0, q1], [az, (q0 - p).normalized() * 0.5 + az, (q1 - p).normalized() * 0.5 + az], [Vector2(0.5, 0.5), Vector2.ZERO, Vector2.RIGHT], fn)

## As SteelMesh.commit, but slots that got no triangles (collision-only work) are skipped.
func commit(owner: Node3D, slot_mats: Dictionary, cast_shadows := true, fallback: Material = null, name_ := "_Mesh") -> MeshInstance3D:
	var mesh := ArrayMesh.new()
	for slot in _st:
		var st: SurfaceTool = _st[slot]
		var arr := st.commit_to_arrays()
		if arr.is_empty() or arr[Mesh.ARRAY_VERTEX] == null or (arr[Mesh.ARRAY_VERTEX] as PackedVector3Array).is_empty():
			continue
		st.generate_tangents()
		st.commit(mesh)
		var mat: Material = slot_mats.get(slot, null)
		if mat == null: mat = fallback
		mesh.surface_set_material(mesh.get_surface_count() - 1, mat)
	var mi := MeshInstance3D.new()
	mi.name = name_
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	owner.add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	return mi

## Commit as a grid of `cell`-metre cells in the owner's XZ plane: one MeshInstance3D per non-empty
## cell, placed at its contents' centre, each drawn only within `vis_end` m. Small parts (rails,
## rivets, teeth) on a 100 m machine then draw only near the camera, wherever it stands. No shadows.
## `mat_override`: one material for every slot (a cheap one for thin parts), or null for slot_mats.
func commit_cells(owner: Node3D, slot_mats: Dictionary, cell: float, vis_end: float, fallback: Material = null,
		name_ := "_Cells", mat_override: Material = null) -> Array:
	var tris := {}     # Vector2i -> {slot: PackedInt32Array of first-vertex indices}
	var sums := {}     # Vector2i -> [Vector3 sum, count]
	var data := {}     # slot -> arrays
	for slot in _st:
		var arr: Array = (_st[slot] as SurfaceTool).commit_to_arrays()
		if arr.is_empty() or arr[Mesh.ARRAY_VERTEX] == null: continue
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		if v.is_empty(): continue
		data[slot] = arr
		for t in range(0, v.size() - 2, 3):
			var c := (v[t] + v[t + 1] + v[t + 2]) / 3.0
			var key := Vector2i(floori(c.x / cell), floori(c.z / cell))
			if not tris.has(key):
				tris[key] = {}
				sums[key] = [Vector3.ZERO, 0]
			if not tris[key].has(slot): tris[key][slot] = PackedInt32Array()
			tris[key][slot].append(t)
			sums[key][0] += c
			sums[key][1] += 1
	var out: Array = []
	for key in tris:
		var ctr: Vector3 = sums[key][0] / float(sums[key][1])
		var mesh := ArrayMesh.new()
		for slot in tris[key]:
			var arr: Array = data[slot]
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var nr: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
			var uv: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV]
			var u2: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV2] if arr[Mesh.ARRAY_TEX_UV2] != null else PackedVector2Array()
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for t: int in tris[key][slot]:
				for j in 3:
					st.set_normal(nr[t + j]); st.set_uv(uv[t + j])
					if not u2.is_empty(): st.set_uv2(u2[t + j])
					st.add_vertex(v[t + j] - ctr)
			if mat_override == null: st.generate_tangents()
			st.commit(mesh)
			var mat: Material = mat_override if mat_override else slot_mats.get(slot, null)
			if mat == null: mat = fallback
			mesh.surface_set_material(mesh.get_surface_count() - 1, mat)
		var mi := MeshInstance3D.new()
		mi.name = "%s_%d_%d" % [name_, key.x, key.y]
		mi.mesh = mesh
		mi.position = ctr
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = vis_end
		owner.add_child(mi, false, Node.INTERNAL_MODE_FRONT)
		out.append(mi)
	return out

## Commit in a few parts: `key_fn(centroid: Vector3) -> int` picks each triangle's part; one MeshInstance3D
## per non-empty part, placed at its contents' centre. For parts an occluder can hide whole (orrery.gd).
func commit_parts(owner: Node3D, slot_mats: Dictionary, key_fn: Callable, cast_shadows := true,
		fallback: Material = null, name_ := "_Part") -> Array:
	var tris := {}     # int -> {slot: PackedInt32Array of first-vertex indices}
	var sums := {}
	var data := {}
	for slot in _st:
		var arr: Array = (_st[slot] as SurfaceTool).commit_to_arrays()
		if arr.is_empty() or arr[Mesh.ARRAY_VERTEX] == null: continue
		var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
		if v.is_empty(): continue
		data[slot] = arr
		for t in range(0, v.size() - 2, 3):
			var c := (v[t] + v[t + 1] + v[t + 2]) / 3.0
			var key: int = key_fn.call(c)
			if not tris.has(key):
				tris[key] = {}
				sums[key] = [Vector3.ZERO, 0]
			if not tris[key].has(slot): tris[key][slot] = PackedInt32Array()
			tris[key][slot].append(t)
			sums[key][0] += c
			sums[key][1] += 1
	var out: Array = []
	for key in tris:
		var ctr: Vector3 = sums[key][0] / float(sums[key][1])
		var mesh := ArrayMesh.new()
		for slot in tris[key]:
			var arr: Array = data[slot]
			var v: PackedVector3Array = arr[Mesh.ARRAY_VERTEX]
			var nr: PackedVector3Array = arr[Mesh.ARRAY_NORMAL]
			var uv: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV]
			var u2: PackedVector2Array = arr[Mesh.ARRAY_TEX_UV2] if arr[Mesh.ARRAY_TEX_UV2] != null else PackedVector2Array()
			var st := SurfaceTool.new()
			st.begin(Mesh.PRIMITIVE_TRIANGLES)
			for t: int in tris[key][slot]:
				for j in 3:
					st.set_normal(nr[t + j]); st.set_uv(uv[t + j])
					if not u2.is_empty(): st.set_uv2(u2[t + j])
					st.add_vertex(v[t + j] - ctr)
			st.generate_tangents()
			st.commit(mesh)
			var mat: Material = slot_mats.get(slot, null)
			if mat == null: mat = fallback
			mesh.surface_set_material(mesh.get_surface_count() - 1, mat)
		var mi := MeshInstance3D.new()
		mi.name = "%s_%d" % [name_, key]
		mi.mesh = mesh
		mi.position = ctr
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		owner.add_child(mi, false, Node.INTERNAL_MODE_FRONT)
		out.append(mi)
	return out

## Put `walk` + `col_faces` into one trimesh shape on `body` (any CollisionObject3D).
func commit_body(body: CollisionObject3D) -> void:
	var faces := PackedVector3Array()
	faces.append_array(walk)
	faces.append_array(col_faces)
	if faces.is_empty(): return
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(faces)
	cs.shape = sh
	body.add_child(cs, false, Node.INTERNAL_MODE_FRONT)
