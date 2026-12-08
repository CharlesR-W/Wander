extends "res://core/kit/steel_mesh.gd"
## Mesh builder for the traversal kit (core/kit/traversal/): SteelMesh (one MeshInstance3D, one
## surface per material slot, UVs in metres) plus timber pieces whose UV V runs along their length,
## so a UV-mapped grain material (assets/shared/prefabs/traversal/materials/trail_timber.tres,
## grain along V) follows every plank, post and rail, and nothing swims when a piece moves.
## Also: ground lookup shared by the kit's polyline nodes, and small polyline helpers.

## Plank / beam: box centred at `c`, long axis `along`, `up` roughly its face normal.
## size = (width across, thickness, length). `uv0` offsets the grain so planks don't repeat.
func plank(slot: String, c: Vector3, along: Vector3, up: Vector3, size: Vector3, uv0 := Vector2.ZERO) -> void:
	var az := along.normalized()
	var ax := up.cross(az)
	if ax.length() < 0.01: ax = Vector3.RIGHT.cross(az)
	ax = ax.normalized()
	var ay := az.cross(ax).normalized()
	var hx := ax * size.x * 0.5; var hy := ay * size.y * 0.5; var hz := az * size.z * 0.5
	var st := _tool(slot)
	# four long faces: (normal, u-axis half, u extent); V runs along the length on each
	for f in [[ay, hx, size.x], [-ay, hx, size.x], [ax, hy, size.y], [-ax, hy, size.y]]:
		var n: Vector3 = f[0]; var hu: Vector3 = f[1]; var w: float = f[2]
		var o := c + n * (hy.length() if absf(n.dot(ay)) > 0.5 else hx.length())
		var p := [o - hu - hz, o + hu - hz, o + hu + hz, o - hu + hz]
		var uv := [uv0, uv0 + Vector2(w, 0), uv0 + Vector2(w, size.z), uv0 + Vector2(0, size.z)]
		_tri(st, [p[0], p[1], p[2]], [n, n, n], [uv[0], uv[1], uv[2]], n)
		_tri(st, [p[0], p[2], p[3]], [n, n, n], [uv[0], uv[2], uv[3]], n)
	for s: float in [-1.0, 1.0]:   # end grain
		var n: Vector3 = az * s
		var o := c + hz * s
		var p := [o - hx - hy, o + hx - hy, o + hx + hy, o - hx + hy]
		var uv := [uv0, uv0 + Vector2(size.x, 0), uv0 + Vector2(size.x, size.y), uv0 + Vector2(0, size.y)]
		_tri(st, [p[0], p[1], p[2]], [n, n, n], [uv[0], uv[1], uv[2]], n)
		_tri(st, [p[0], p[2], p[3]], [n, n, n], [uv[0], uv[2], uv[3]], n)

## Square timber from a to b (section w x h, h along up_hint): a plank laid along the segment.
func timber(slot: String, a: Vector3, b: Vector3, w: float, h: float, up_hint := Vector3.UP, uv0 := Vector2.ZERO) -> void:
	var d := b - a
	if d.length() < 0.001: return
	var up := up_hint
	if absf(d.normalized().dot(up)) > 0.98: up = Vector3.FORWARD
	plank(slot, (a + b) * 0.5, d, up, Vector3(w, h, d.length()), uv0)

## Round pole / log from a to b with capped ends (tube UVs: V along the length).
func pole(slot: String, a: Vector3, b: Vector3, r: float, sides := 7) -> void:
	tube(slot, a, b, r, sides, true)

## A rope hanging between a and b with `droop` m of sag at its middle, as `segs` straight pieces.
func rope(slot: String, a: Vector3, b: Vector3, r: float, droop := 0.0, segs := 6, sides := 5) -> void:
	var prev := a
	for i in range(1, segs + 1):
		var t := float(i) / segs
		var p := a.lerp(b, t) + Vector3.DOWN * droop * 4.0 * t * (1.0 - t)
		tube(slot, prev, p, r, sides)
		prev = p

## A rough stone: a box with its eight corners pulled in/out by up to `jag` of the size, so slabs
## and cairn stones don't read as boxes. `rng` keeps it repeatable.
func stone(slot: String, c: Vector3, basis: Basis, size: Vector3, rng: RandomNumberGenerator, jag := 0.18) -> void:
	var h := size * 0.5
	var corner := func(sx: float, sy: float, sz: float) -> Vector3:
		var k := Vector3(sx * h.x * (1.0 + rng.randf_range(-jag, jag * 0.3)),
			sy * h.y * (1.0 + rng.randf_range(-jag, jag * 0.3)),
			sz * h.z * (1.0 + rng.randf_range(-jag, jag * 0.3)))
		return c + basis * k
	var q := {}
	for sx: float in [-1.0, 1.0]:
		for sy: float in [-1.0, 1.0]:
			for sz: float in [-1.0, 1.0]:
				q[Vector3(sx, sy, sz)] = corner.call(sx, sy, sz)
	var st := _tool(slot)
	var faces := [
		[Vector3(-1, 1, -1), Vector3(1, 1, -1), Vector3(1, 1, 1), Vector3(-1, 1, 1)],
		[Vector3(-1, -1, 1), Vector3(1, -1, 1), Vector3(1, -1, -1), Vector3(-1, -1, -1)],
		[Vector3(1, -1, -1), Vector3(1, -1, 1), Vector3(1, 1, 1), Vector3(1, 1, -1)],
		[Vector3(-1, -1, 1), Vector3(-1, -1, -1), Vector3(-1, 1, -1), Vector3(-1, 1, 1)],
		[Vector3(-1, -1, -1), Vector3(1, -1, -1), Vector3(1, 1, -1), Vector3(-1, 1, -1)],
		[Vector3(1, -1, 1), Vector3(-1, -1, 1), Vector3(-1, 1, 1), Vector3(1, 1, 1)]]
	for f in faces:
		var p: Array = [q[f[0]], q[f[1]], q[f[2]], q[f[3]]]
		var ctr: Vector3 = (p[0] + p[1] + p[2] + p[3]) * 0.25
		for tri in [[0, 1, 2], [0, 2, 3]]:
			var a: Vector3 = p[tri[0]]; var b: Vector3 = p[tri[1]]; var cc: Vector3 = p[tri[2]]
			var n := (b - a).cross(cc - a).normalized()
			if n.dot(ctr - c) < 0.0: n = -n
			_tri(st, [a, b, cc], [n, n, n], [Vector2(a.x + a.z, a.y), Vector2(b.x + b.z, b.y), Vector2(cc.x + cc.z, cc.y)], n)


# ---------------------------------------------------------------- collision helpers

## A convex slab whose top is the quad a0 a1 b1 b0 (a0/a1 = left/right at one end, b0/b1 at the
## other), `thick` m deep. Added as a CollisionShape3D of `body`.
static func slab(body: StaticBody3D, a0: Vector3, a1: Vector3, b0: Vector3, b1: Vector3, thick: float) -> void:
	var cs := CollisionShape3D.new()
	var sh := ConvexPolygonShape3D.new()
	var d := Vector3.DOWN * thick
	sh.points = PackedVector3Array([a0, a1, b0, b1, a0 + d, a1 + d, b0 + d, b1 + d])
	cs.shape = sh
	body.add_child(cs)

static func body(owner: Node3D, footstep := "", name_ := "_Body") -> StaticBody3D:
	var b := StaticBody3D.new()
	b.name = name_
	if footstep != "": b.set_meta("footstep", footstep)
	owner.add_child(b, false, Node.INTERNAL_MODE_FRONT)
	return b

# ---------------------------------------------------------------- ground + polylines

## The ground under the kit's nodes: `path` if set, else the first node in the scene with
## `ground_at(world)` (Terrain, Snowfield). Null = no ground (y stays as given).
static func find_ground(owner: Node, path: NodePath) -> Node:
	if not path.is_empty():
		var g := owner.get_node_or_null(path)
		return g if g != null and g.has_method("ground_at") else null
	var root: Node = owner.get_tree().edited_scene_root if Engine.is_editor_hint() else null
	if root == null:
		root = owner
		while root.get_parent() != null and not (root.get_parent() is Window):
			root = root.get_parent()
	var queue: Array[Node] = [root]
	while not queue.is_empty():
		var n: Node = queue.pop_front()
		if n.has_method("ground_at"):
			return n
		queue.append_array(n.get_children())
	return null

## World-space ground height under local point p of `owner` (or p.y in world when there is no ground).
static func ground_y(owner: Node3D, g: Node, p: Vector3) -> float:
	var w := owner.global_transform * p
	return float(g.ground_at(w)) if g != null else w.y

## Local y of `owner` for a world height at local (x, z) of `owner` (owner may be rotated, not tilted).
static func to_local_y(owner: Node3D, p: Vector3, world_y: float) -> float:
	var w := owner.global_transform * p
	w.y = world_y
	return (owner.global_transform.affine_inverse() * w).y

## Polyline resampled every `step` m (keeps the original corners). Returns [points, cumulative s].
static func resample(pts: PackedVector3Array, step: float) -> Array:
	var out := PackedVector3Array()
	var cum := PackedFloat32Array()
	if pts.size() < 2: return [out, cum]
	var s := 0.0
	out.append(pts[0]); cum.append(0.0)
	for i in range(1, pts.size()):
		var a := pts[i - 1]; var b := pts[i]
		var L := Vector2(b.x - a.x, b.z - a.z).length()
		var n := maxi(1, ceili(L / step - 0.001))
		for k in range(1, n + 1):
			var t := float(k) / n
			out.append(a.lerp(b, t)); cum.append(s + L * t)
		s += L
	return [out, cum]

## Horizontal unit tangent of a polyline at index i (averaged at interior points).
static func tangent(pts: PackedVector3Array, i: int) -> Vector3:
	var a := pts[maxi(i - 1, 0)]; var b := pts[mini(i + 1, pts.size() - 1)]
	var d := Vector3(b.x - a.x, 0, b.z - a.z)
	return d.normalized() if d.length() > 1e-5 else Vector3.FORWARD

## `wander walk` on landscapes bakes its navmesh at 0.25 m cells, which (with the 0.3 m agent radius
## ceiled to 0.5) closes any walkway under ~1.3 m (an open edge loses one more cell to Recast's
## ledge filter). Narrow decks ask for `cell` through the place root's metadata/nav_cell, harness
## runs only: 0.2 for walled decks (rope bridges from 1.2 m), 0.15 for open ones (boardwalks).
static func nav_hint(owner: Node, cell := 0.2) -> void:
	if Engine.is_editor_hint() or not Harness.active or owner.get_tree() == null: return
	var root := owner.get_tree().current_scene
	if root and float(root.get_meta("nav_cell", 0.1)) > cell:
		root.set_meta("nav_cell", cell)
