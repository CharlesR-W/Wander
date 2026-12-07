extends RefCounted
## Mesh builder shared by the structural-steel kit (railing, walkway, steel_stairs, curved_stairs,
## ladder). Not a node: `const SteelMesh = preload("res://core/kit/steel_mesh.gd")`, then
## `var m := SteelMesh.new()`, add primitives into named slots ("steel", "deck", "tread"…),
## and `m.commit(owner, {"steel": mat, …}, cast_shadows)` makes ONE MeshInstance3D with one surface
## per slot (one draw call per material). UVs are in metres along each face's own axes, so a UV-
## mapped material (steel_grating) lines up with each tread/deck; triplanar materials ignore them.
## Railing collision: `railing()` also appends thin wall quads to `col_faces`; `commit_collision()`
## turns them into one double-sided ConcavePolygonShape3D.

var _st := {}            # slot -> SurfaceTool
var col_faces := PackedVector3Array()

func _tool(slot: String) -> SurfaceTool:
	if not _st.has(slot):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		_st[slot] = st
	return _st[slot]

## One triangle with per-vertex normals; winding is fixed up so `face_n` is the front side.
func _tri(st: SurfaceTool, p: Array, n: Array, uv: Array, face_n: Vector3) -> void:
	var order := [0, 1, 2]
	if (p[1] - p[0]).cross(p[2] - p[0]).dot(face_n) > 0.0:   # Godot front faces are clockwise
		order = [0, 2, 1]
	for i in order:
		st.set_normal(n[i]); st.set_uv(uv[i]); st.add_vertex(p[i])

## Flat planar polygon (convex, any vertex order around the loop), outward normal `nrm`.
func poly(slot: String, pts: PackedVector3Array, nrm: Vector3, u_axis := Vector3.ZERO) -> void:
	if pts.size() < 3: return
	var st := _tool(slot)
	var u := u_axis
	if u == Vector3.ZERO or absf(u.normalized().dot(nrm)) > 0.99:
		u = (pts[1] - pts[0]).normalized()
	u = (u - nrm * u.dot(nrm)).normalized()
	var v := nrm.cross(u)
	for i in range(1, pts.size() - 1):
		var tri := [pts[0], pts[i], pts[i + 1]]
		var uvs := []
		for q in tri: uvs.append(Vector2(q.dot(u), q.dot(v)))
		_tri(st, tri, [nrm, nrm, nrm], uvs, nrm)

## Convex prism: planar convex `top` polygon swept by `offset` (e.g. Vector3(0,-t,0) for a slab).
## `u_axis` orients the UVs of the two caps (grating bars run along u).
func prism(slot: String, top: PackedVector3Array, offset: Vector3, u_axis := Vector3.ZERO) -> void:
	var c := Vector3.ZERO
	for p in top: c += p
	c = c / top.size() + offset * 0.5
	var bot := PackedVector3Array()
	for p in top: bot.append(p + offset)
	var n_top := (top[1] - top[0]).cross(top[2] - top[0]).normalized()
	if n_top.dot(top[0] - c) < 0: n_top = -n_top
	poly(slot, top, n_top, u_axis)
	poly(slot, bot, -n_top, u_axis)
	var k := top.size()
	for i in k:
		var j := (i + 1) % k
		var quad := PackedVector3Array([top[i], top[j], bot[j], bot[i]])
		var n := (top[j] - top[i]).cross(bot[i] - top[i]).normalized()
		if n.dot((top[i] + top[j]) * 0.5 - c) < 0: n = -n
		poly(slot, quad, n, top[j] - top[i])

## Oriented box: centre, half-extents along the three (orthogonal) unit axes ax, ay, az.
func box_axes(slot: String, centre: Vector3, ax: Vector3, ay: Vector3, az: Vector3, size: Vector3) -> void:
	var hx := ax * size.x * 0.5; var hy := ay * size.y * 0.5; var hz := az * size.z * 0.5
	var top := PackedVector3Array([centre + hy - hx - hz, centre + hy + hx - hz, centre + hy + hx + hz, centre + hy - hx + hz])
	prism(slot, top, -ay * size.y, ax)

func box(slot: String, centre: Vector3, size: Vector3) -> void:
	box_axes(slot, centre, Vector3.RIGHT, Vector3.UP, Vector3.BACK, size)

## Box whose long axis runs from a to b (square section `w` x `h`; h is measured along `up_hint`).
func beam(slot: String, a: Vector3, b: Vector3, w: float, h: float, up_hint := Vector3.UP) -> void:
	var d := b - a
	var L := d.length()
	if L < 0.001: return
	var az := d / L
	var ax := up_hint.cross(az)
	if ax.length() < 0.01: ax = Vector3.RIGHT.cross(az)
	ax = ax.normalized()
	var ay := az.cross(ax).normalized()
	box_axes(slot, (a + b) * 0.5, ax, ay, az, Vector3(w, h, L))

## Round tube from a to b, smooth normals, open ends (rails meet posts/each other).
func tube(slot: String, a: Vector3, b: Vector3, r: float, sides := 8, caps := false) -> void:
	var d := b - a
	var L := d.length()
	if L < 0.001: return
	var az := d / L
	var ref := Vector3.UP if absf(az.y) < 0.9 else Vector3.RIGHT
	var ax := ref.cross(az).normalized()
	var ay := az.cross(ax)
	var st := _tool(slot)
	for i in sides:
		var a0 := TAU * i / sides; var a1 := TAU * (i + 1) / sides
		var n0 := ax * cos(a0) + ay * sin(a0)
		var n1 := ax * cos(a1) + ay * sin(a1)
		var u0 := r * a0; var u1 := r * a1
		var p00 := a + n0 * r; var p01 := a + n1 * r
		var p10 := b + n0 * r; var p11 := b + n1 * r
		var fn := (n0 + n1).normalized()
		_tri(st, [p00, p10, p11], [n0, n0, n1], [Vector2(u0, 0), Vector2(u0, L), Vector2(u1, L)], fn)
		_tri(st, [p00, p11, p01], [n0, n1, n1], [Vector2(u0, 0), Vector2(u1, L), Vector2(u1, 0)], fn)
		if caps:
			_tri(st, [b, p10, p11], [az, az, az], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], az)
			_tri(st, [a, p00, p01], [-az, -az, -az], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], -az)

## A thin vertical collision wall along the segment a-b, from `lo` to `hi` above it.
func wall(a: Vector3, b: Vector3, lo: float, hi: float) -> void:
	var up := Vector3.UP
	col_faces.append_array([a + up * lo, b + up * lo, b + up * hi, a + up * lo, b + up * hi, a + up * hi])

## Post-and-rail balustrade along `pts` (the walking surface at the rail line, local space).
## opts: height, mid_rails, balusters (bool), baluster_spacing, post_spacing, toe_board, rail_r,
## post_r, collision (bool), wall_lo (bottom of the collision wall, default -0.1), slot.
func railing(pts: PackedVector3Array, opts: Dictionary = {}) -> void:
	if pts.size() < 2: return
	var H: float = opts.get("height", 1.05)
	var mids: int = opts.get("mid_rails", 2)
	var bal: bool = opts.get("balusters", false)
	var bal_sp: float = opts.get("baluster_spacing", 0.12)
	var post_sp: float = opts.get("post_spacing", 1.4)
	var toe: bool = opts.get("toe_board", true)
	var rr: float = opts.get("rail_r", 0.021)
	var pr: float = opts.get("post_r", 0.024)
	var slot: String = opts.get("slot", "steel")
	var up := Vector3.UP
	# cumulative length; posts at both ends, at sharp corners and every <= post_sp in between
	var cum := [0.0]
	for i in range(1, pts.size()): cum.append(cum[-1] + pts[i - 1].distance_to(pts[i]))
	var total: float = cum[-1]
	var post_s: Array = [0.0, total]
	for i in range(1, pts.size() - 1):
		var d0 := (pts[i] - pts[i - 1]); d0.y = 0
		var d1 := (pts[i + 1] - pts[i]); d1.y = 0
		if d0.length() > 0.001 and d1.length() > 0.001 and d0.normalized().dot(d1.normalized()) < 0.94:
			post_s.append(cum[i])
		elif absf((pts[i] - pts[i - 1]).normalized().y - (pts[i + 1] - pts[i]).normalized().y) > 0.2:
			post_s.append(cum[i])   # slope change (stair meets landing)
	post_s.sort()
	var spaced: Array = []
	for k in range(post_s.size() - 1):
		var s0: float = post_s[k]; var s1: float = post_s[k + 1]
		if s1 - s0 < 0.05: continue
		var n := maxi(1, ceili((s1 - s0) / post_sp - 0.01))
		for j in n: spaced.append(s0 + (s1 - s0) * j / n)
	spaced.append(total)
	for s in spaced:
		var p := _at(pts, cum, s)
		tube(slot, p, p + up * (H - rr), pr, 8)
		box(slot, p + up * 0.004, Vector3(0.1, 0.008, 0.1))   # base plate
	# rails follow the polyline
	var heights: Array = [H]
	if not bal:
		for m in mids: heights.append(H * float(m + 1) / float(mids + 1))
	else:
		heights.append(0.12)
	for i in range(pts.size() - 1):
		var a := pts[i]; var b := pts[i + 1]
		var dir := (b - a).normalized()
		for h in heights:
			var ext := rr if h == H else 0.0
			tube(slot, a + up * h - dir * ext, b + up * h + dir * ext, rr if h == H else rr * 0.75, 8)
		if toe:
			var flat := Vector3(dir.x, 0, dir.z)
			if flat.length() > 0.01:
				var side := flat.normalized().cross(up)
				var t0 := a + up * 0.05; var t1 := b + up * 0.05
				var q := PackedVector3Array([t0 + up * 0.05 + side * 0.004, t1 + up * 0.05 + side * 0.004, t1 + up * 0.05 - side * 0.004, t0 + up * 0.05 - side * 0.004])
				prism(slot, q, -up * 0.1, dir)
		if bal:
			var seg := a.distance_to(b)
			var nb := floori(seg / bal_sp)
			for j in range(1, nb + 1):
				var p := a.lerp(b, (j - 0.5) / nb) if nb > 0 else a
				tube(slot, p + up * 0.12, p + up * H, 0.007, 4)
		if opts.get("collision", true):
			wall(a, b, float(opts.get("wall_lo", -0.1)), 1.2)

func _at(pts: PackedVector3Array, cum: Array, s: float) -> Vector3:
	for i in range(1, pts.size()):
		if s <= cum[i] + 1e-5:
			var seg: float = cum[i] - cum[i - 1]
			return pts[i - 1].lerp(pts[i], 0.0 if seg < 1e-6 else (s - cum[i - 1]) / seg)
	return pts[-1]

## Build the visual mesh. slot_mats: {slot: Material}; a slot without a material uses `fallback`.
func commit(owner: Node3D, slot_mats: Dictionary, cast_shadows := true, fallback: Material = null, name_ := "_Mesh") -> MeshInstance3D:
	var mesh := ArrayMesh.new()
	for slot in _st:
		var st: SurfaceTool = _st[slot]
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

## One StaticBody3D holding the railing walls (double-sided trimesh). Returns null if none.
func commit_collision(owner: Node3D, footstep := "", name_ := "_RailCollision") -> StaticBody3D:
	if col_faces.is_empty(): return null
	var body := StaticBody3D.new()
	body.name = name_
	if footstep != "": body.set_meta("footstep", footstep)
	var cs := CollisionShape3D.new()
	var sh := ConcavePolygonShape3D.new()
	sh.backface_collision = true
	sh.set_faces(col_faces)
	cs.shape = sh
	body.add_child(cs)
	owner.add_child(body, false, Node.INTERNAL_MODE_FRONT)
	return body

## Helper for nodes: add a StaticBody3D with box shapes [{"pos": Vector3, "size": Vector3, "basis": Basis}].
static func boxes_body(owner: Node3D, boxes: Array, footstep := "", name_ := "_Body") -> StaticBody3D:
	var body := StaticBody3D.new()
	body.name = name_
	if footstep != "": body.set_meta("footstep", footstep)
	for b in boxes:
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = b["size"]
		cs.shape = sh
		cs.transform = Transform3D(b.get("basis", Basis()), b["pos"])
		body.add_child(cs)
	owner.add_child(body, false, Node.INTERNAL_MODE_FRONT)
	return body

## Clear a node's generated children (names starting with "_").
static func clear(owner: Node) -> void:
	for c in owner.get_children(true):
		if c.name.begins_with("_"): c.free()
