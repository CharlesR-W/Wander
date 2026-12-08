@tool
class_name NatureScatter
extends Node3D
## Scatters nature-set prefabs (assets/shared/prefabs/nature/*.tscn, or any scene made of
## MeshInstance3Ds and StaticBody3D shapes) in their thousands, cheaply. Origin = centre of the area.
##  - Each prefab is read once: every visible MeshInstance3D becomes a "part" (mesh with its surface
##    materials, local transform, cast_shadow and visibility range, e.g. a tree's Near mesh and Far
##    impostor), every CollisionShape3D under a StaticBody3D a collider.
##  - Instances are grouped into square cells (`cell_size` m): one MultiMeshInstance3D per cell, prefab
##    and part, origin at the cell centre, with the part's visibility range widened by the cell's
##    half-diagonal (ranges are measured to the cell centre). So a tree's near mesh is drawn only in cells
##    near the camera and the impostor beyond, at a few draws per cell. The nature trees cross-fade per
##    tree in their shaders (`lod_role` dither), so cells only bound the cost; parts without that (rocks,
##    plain prefabs) switch per cell. Smaller cells = tighter bounds and more draws (16 m for a stand).
##  - Placement: `count` tries for `items` (picked by `weights`) inside `extent` (rect, or ellipse with
##    `disc`), on `ground` (anything with height_at(x, z) in its local space: Terrain, Snowfield) or y 0.
##    Density is 1 inside `core` (fraction of the half-extent) and falls to `edge_density` at the edge;
##    `clumping` > 0 leaves gaps where a noise field is low (groves, heather patches). Items keep apart by
##    (radius1 + radius2) * spacing / 2 (`metadata/radius`; 2 = footprints just touch), avoid `avoid`
##    rects, skip slopes over `max_slope`, lean up to `tilt` degrees.
##  - Bands: `height_band` (world y, m) keeps items between two heights, thinning to none over
##    `height_fade` m inside each end (pines thinning with height); `min_slope` / `max_slope` (rise per
##    metre across the footprint) keep them to steep or gentle ground.
##  - Faces: `face_downhill` turns each item's front (-Z) down the slope (+- `yaw_jitter`) and stands
##    it by the front edge of its footprint (from the meshes' bounds, so a prefab's own origin does not
##    matter), tipped `lean` degrees forward: cliff_face_a/b with `min_slope` 1 line every steep wall in
##    the extent. With `line` (local XZ points) items are instead set along that polyline every
##    `line_step` m (0 = 0.85 x the piece's width), facing down the slope, their front edge on the line
##    (+ `line_offset` m downhill, +- `line_jitter` m): a row of cliff faces along a wall foot.
##  - `draw_distance` gives parts without a visibility range one (plain prefabs such as outdoor/veg_*).
##  - Colliders: one StaticBody3D with every instance's shapes (`colliders`).
## Rebuilds in the editor when a property changes; deterministic from `seed`.

@export var ground: NodePath:
	set(v): ground = v; _queue()
@export var items: Array[PackedScene] = []:
	set(v): items = v; _cache.clear(); _queue()
@export var weights: PackedFloat32Array = PackedFloat32Array():
	set(v): weights = v; _queue()
@export var count := 300:
	set(v): count = v; _queue()
@export var extent := Vector2(100, 100):
	set(v): extent = v; _queue()
@export var disc := false:
	set(v): disc = v; _queue()
@export_range(0.0, 1.0) var core := 1.0:
	set(v): core = v; _queue()
@export_range(0.0, 1.0) var edge_density := 1.0:
	set(v): edge_density = v; _queue()
@export_range(0.0, 1.0) var clumping := 0.0:
	set(v): clumping = v; _queue()
@export var clump_scale := 30.0:
	set(v): clump_scale = v; _queue()
@export var spacing := 1.6:
	set(v): spacing = v; _queue()
@export var scale_range := Vector2(0.85, 1.15):
	set(v): scale_range = v; _queue()
## Max rise per metre across an item's footprint.
@export var max_slope := 0.7:
	set(v): max_slope = v; _queue()
## Min rise per metre across the footprint (1 = 45 degrees: cliff faces only on walls).
@export var min_slope := 0.0:
	set(v): min_slope = v; _queue()
## World heights (m) items stand between; density falls to none over `height_fade` m inside each end.
@export var height_band := Vector2(-100000, 100000):
	set(v): height_band = v; _queue()
@export var height_fade := 0.0:
	set(v): height_fade = v; _queue()
## Front (-Z) down the slope, front edge of the footprint on the point, tipped `lean` degrees forward.
@export var face_downhill := false:
	set(v): face_downhill = v; _queue()
@export var lean := 0.0:
	set(v): lean = v; _queue()
## Polyline (local XZ) to set items along instead of scattering them over `extent` (see header).
@export var line := PackedVector2Array():
	set(v): line = v; _queue()
@export var line_step := 0.0:
	set(v): line_step = v; _queue()
@export var line_offset := 0.0:
	set(v): line_offset = v; _queue()
@export var line_jitter := 0.0:
	set(v): line_jitter = v; _queue()
## Metres pushed below the lowest ground under the footprint (scaled with the item).
@export var sink := 0.05:
	set(v): sink = v; _queue()
@export var avoid: Array[Rect2] = []:
	set(v): avoid = v; _queue()
## Ask the ground (if it has `scatter_ok(x, z, radius)`, as core/kit/terrain.gd does) where items may
## stand: off landform paths and landmark pads/clear rects. Off = only `avoid` and `max_slope`.
@export var respect_ground := true:
	set(v): respect_ground = v; _queue()
## Random yaw; off keeps every item's -Z/+X as authored (wind-bent trees all lean the same way).
@export var random_yaw := true:
	set(v): random_yaw = v; _queue()
## Max yaw jitter (degrees) when random_yaw is off.
@export var yaw_jitter := 25.0:
	set(v): yaw_jitter = v; _queue()
## Max lean from vertical (degrees), random direction.
@export var tilt := 0.0:
	set(v): tilt = v; _queue()
@export var tint_jitter := 0.08:
	set(v): tint_jitter = v; _queue()
## Gives parts that have no visibility_range_end this one (m, 0 = leave them), so plain prefabs such as
## assets/shared/prefabs/outdoor/veg_* stop drawing at a distance too.
@export var draw_distance := 0.0:
	set(v): draw_distance = v; _queue()
@export var cell_size := 32.0:
	set(v): cell_size = v; _queue()
@export var colliders := true:
	set(v): colliders = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var placed := 0
var _cache := {}
var _pending := false


func _ready() -> void:
	_queue()


func _queue() -> void:
	if _pending or not is_inside_tree():
		return
	_pending = true
	_rebuild.call_deferred()


func _clear() -> void:
	for c in get_children(true):
		if c.has_meta("_scatter"):
			remove_child(c)
			c.queue_free()


## Parts and colliders of one prefab, read from an instance (cached).
func _parts(scene: PackedScene) -> Dictionary:
	if _cache.has(scene):
		return _cache[scene]
	var root := scene.instantiate() as Node3D
	var info := {"parts": [], "shapes": [], "radius": float(root.get_meta("radius", 1.0)), "aabb": AABB()}
	var have_box := false
	var stack: Array = [[root, Transform3D.IDENTITY, true]]
	while not stack.is_empty():
		var e: Array = stack.pop_back()
		var n: Node = e[0]
		var xf: Transform3D = e[1]
		var vis: bool = e[2]
		if n is Node3D:
			vis = vis and (n as Node3D).visible
		if n is MeshInstance3D and vis and (n as MeshInstance3D).mesh:
			var mi := n as MeshInstance3D
			var m := mi.mesh.duplicate() as Mesh
			if m is ArrayMesh:
				for s in m.get_surface_count():
					var mat: Material = mi.material_override
					if mat == null: mat = mi.get_surface_override_material(s)
					if mat == null: mat = mi.mesh.surface_get_material(s)
					(m as ArrayMesh).surface_set_material(s, mat)
			var box: AABB = xf * mi.mesh.get_aabb()
			info.aabb = box if not have_box else (info.aabb as AABB).merge(box)
			have_box = true
			info.parts.append({"mesh": m, "xf": xf, "shadow": mi.cast_shadow,
				"vb": mi.visibility_range_begin, "vbm": mi.visibility_range_begin_margin,
				"ve": mi.visibility_range_end, "vem": mi.visibility_range_end_margin,
				"fade": mi.visibility_range_fade_mode, "override": mi.material_override if not (m is ArrayMesh) else null})
		elif n is CollisionShape3D and (n as CollisionShape3D).shape and not (n as CollisionShape3D).disabled:
			info.shapes.append({"shape": (n as CollisionShape3D).shape, "xf": xf})
		for c in n.get_children():
			if c is Node3D:
				stack.append([c, xf * (c as Node3D).transform, vis])
			else:
				stack.append([c, xf, vis])
	root.free()
	_cache[scene] = info
	return info


func _height(g: Node, x: float, z: float) -> float:
	if g == null:
		return 0.0
	var p := global_transform * Vector3(x, 0, z)
	var lp := (g as Node3D).to_local(p)
	var h: float = g.height_at(lp.x, lp.z)
	return to_local((g as Node3D).to_global(Vector3(lp.x, h, lp.z))).y


## An item facing down the slope at (x, z) (local): front (-Z) downhill (+ yaw `yj`), the front edge of
## its mesh bounds centred on the point (moved `out` m further downhill), standing on the lowest ground
## under that edge, tipped `lean` degrees forward.
func _facing_xf(g: Node, inf: Dictionary, x: float, z: float, sc: float, yj: float, out: float) -> Transform3D:
	var e := clampf(inf.radius * sc * 0.25, 1.0, 4.0)
	var down := Vector2(_height(g, x - e, z) - _height(g, x + e, z), _height(g, x, z - e) - _height(g, x, z + e))
	var dir := down.normalized() if down.length() > 1e-4 else Vector2(0, 1)
	x += dir.x * out
	z += dir.y * out
	var bas := Basis(Vector3.UP, atan2(-dir.x, -dir.y) + yj)
	if lean != 0.0:
		bas = bas * Basis(Vector3.RIGHT, deg_to_rad(-lean))
	bas = bas * Basis.from_scale(Vector3.ONE * sc)
	var box: AABB = inf.aabb
	var anchor := Vector3(box.get_center().x, 0.0, box.position.z)
	var right := Vector2(cos(atan2(-dir.x, -dir.y) + yj), -sin(atan2(-dir.x, -dir.y) + yj))
	var hw := box.size.x * sc * 0.4
	var y := minf(_height(g, x, z), minf(_height(g, x + right.x * hw, z + right.y * hw), _height(g, x - right.x * hw, z - right.y * hw)))
	var foot := Vector3(x, y - sink * sc, z)
	return Transform3D(bas, foot - bas * anchor)


func _rebuild() -> void:
	_pending = false
	_clear()
	placed = 0
	if items.is_empty() or count <= 0:
		return
	var g: Node = get_node_or_null(ground) if not ground.is_empty() else null
	if g != null and not g.has_method("height_at"):
		g = null
	var rng := RandomNumberGenerator.new()
	rng.seed = seed * 2654435761 + 17
	var noise := FastNoiseLite.new()
	noise.seed = seed
	noise.frequency = 1.0 / maxf(clump_scale, 1.0)
	var total := 0.0
	var w: Array[float] = []
	for i in items.size():
		var wi := weights[i] if i < weights.size() else 1.0
		w.append(wi)
		total += wi
	var infos: Array = []
	var maxr := 0.5
	for s in items:
		var inf := _parts(s) if s else {"parts": [], "shapes": [], "radius": 1.0}
		infos.append(inf)
		maxr = maxf(maxr, inf.radius * scale_range.y * spacing)
	var grid := {}   # spacing hash: Vector2i -> Array of Vector3(x, z, r)
	var gs := maxr * 2.0
	var cells := {}  # Vector2i -> {item index -> Array of [Transform3D, Color]}
	var hx := extent.x * 0.5
	var hz := extent.y * 0.5
	var banded := height_band.x > -99999.0 or height_band.y < 99999.0
	var on_line := line.size() >= 2
	var tries := count * 12
	var lpos := 0.0       # line mode: distance walked along the polyline
	var lseg := 0
	var lseg_start := 0.0
	while placed < count and tries > 0:
		tries -= 1
		var x: float
		var z: float
		var k := 0
		var sc: float
		var jit := 0.0
		if on_line:
			# the next station along the polyline: pick the piece first, step by its width
			var pick := rng.randf() * total
			while k < w.size() - 1 and pick > w[k]:
				pick -= w[k]; k += 1
			sc = rng.randf_range(scale_range.x, scale_range.y)
			var wid: float = maxf((infos[k].aabb as AABB).size.x * sc, 0.5)
			var stp := line_step if line_step > 0.0 else wid * 0.85
			var at := lpos + stp * 0.5
			lpos += stp
			while lseg < line.size() - 1 and at > lseg_start + line[lseg].distance_to(line[lseg + 1]):
				lseg_start += line[lseg].distance_to(line[lseg + 1]); lseg += 1
			if lseg >= line.size() - 1: break
			var seg := line[lseg + 1] - line[lseg]
			var q := line[lseg] + seg.normalized() * (at - lseg_start)
			var side := Vector2(-seg.y, seg.x).normalized() * rng.randf_range(-line_jitter, line_jitter)
			x = q.x + side.x; z = q.y + side.y
			jit = rng.randf_range(-1.0, 1.0)
			if (infos[k] as Dictionary).parts.is_empty(): continue
		else:
			x = rng.randf_range(-hx, hx)
			z = rng.randf_range(-hz, hz)
			var d := Vector2(x / hx, z / hz).length() if disc else maxf(absf(x / hx), absf(z / hz))
			if d > 1.0: continue
			var dens := lerpf(1.0, edge_density, smoothstep(core, 1.0, d)) if core < 1.0 else 1.0
			if clumping > 0.0:
				var nv := noise.get_noise_2d(x, z) * 0.5 + 0.5
				dens *= smoothstep(clumping - 0.12, clumping + 0.12, nv)
			if rng.randf() > dens: continue
			var pick := rng.randf() * total
			while k < w.size() - 1 and pick > w[k]:
				pick -= w[k]; k += 1
			if (infos[k] as Dictionary).parts.is_empty(): continue
			sc = rng.randf_range(scale_range.x, scale_range.y)
		var inf: Dictionary = infos[k]
		var r: float = inf.radius * sc
		var bad := false
		for a in avoid:
			if Rect2(a.position - Vector2(r, r), a.size + Vector2(r, r) * 2).has_point(Vector2(x, z)): bad = true; break
		if bad: continue
		if not on_line and g != null and respect_ground and g.has_method("scatter_ok"):
			# the ground's own exclusions: Terrain keeps items off painted paths and landmark pads
			var gp := (g as Node3D).to_local(global_transform * Vector3(x, 0, z))
			if not g.scatter_ok(gp.x, gp.z, r): continue
		var gc := Vector2i(floori(x / gs), floori(z / gs))
		if not on_line:
			for oy in range(-1, 2):
				for ox in range(-1, 2):
					for o in grid.get(gc + Vector2i(ox, oy), []):
						if Vector2(o.x - x, o.y - z).length() < (o.z + r) * spacing * 0.5 + 0.0:
							bad = true
		if bad: continue
		var h0 := _height(g, x, z)
		if banded:
			var wy := (global_transform * Vector3(x, h0, z)).y
			if wy < height_band.x or wy > height_band.y: continue
			if height_fade > 0.0:
				var inside := minf(wy - height_band.x, height_band.y - wy)
				if inside < height_fade and rng.randf() > inside / height_fade: continue
		var lo := h0
		var hi := h0
		if not on_line:
			for o in [Vector2(r, 0), Vector2(-r, 0), Vector2(0, r), Vector2(0, -r)]:
				var hh := _height(g, x + o.x, z + o.y)
				lo = minf(lo, hh); hi = maxf(hi, hh)
			if r > 0.01 and (hi - lo) / (2.0 * r) > max_slope: continue
			if min_slope > 0.0 and (r <= 0.01 or (hi - lo) / (2.0 * r) < min_slope): continue
		var xf: Transform3D
		if face_downhill or on_line:
			var yj := deg_to_rad(jit * yaw_jitter) if on_line else deg_to_rad(rng.randf_range(-yaw_jitter, yaw_jitter))
			xf = _facing_xf(g, inf, x, z, sc, yj, line_offset if on_line else 0.0)
		else:
			var yaw := rng.randf() * TAU if random_yaw else deg_to_rad(rng.randf_range(-yaw_jitter, yaw_jitter))
			var bas := Basis(Vector3.UP, yaw)
			if tilt > 0.0:
				var ta := rng.randf() * TAU
				bas = Basis(Vector3(cos(ta), 0, sin(ta)), deg_to_rad(rng.randf_range(0.0, tilt))) * bas
			xf = Transform3D(bas.scaled(Vector3.ONE * sc), Vector3(x, lo - sink * sc, z))
		var tj := tint_jitter
		var col := Color(1.0 + rng.randf_range(-tj, tj), 1.0 + rng.randf_range(-tj, tj) * 0.6, 1.0 + rng.randf_range(-tj, tj))
		col = col * rng.randf_range(1.0 - tj, 1.0 + tj * 0.5)
		col.a = 1.0
		var cc := Vector2i(floori(xf.origin.x / cell_size), floori(xf.origin.z / cell_size))
		if not cells.has(cc): cells[cc] = {}
		if not cells[cc].has(k): cells[cc][k] = []
		cells[cc][k].append([xf, col])
		if not grid.has(gc): grid[gc] = []
		grid[gc].append(Vector3(x, z, r))
		placed += 1
	var body: StaticBody3D = null
	if colliders:
		body = StaticBody3D.new()
		body.name = "Colliders"
		body.set_meta("_scatter", true)
	for cc in cells:
		var centre := Vector3((cc.x + 0.5) * cell_size, 0.0, (cc.y + 0.5) * cell_size)
		for k in cells[cc]:
			var list: Array = cells[cc][k]
			var inf: Dictionary = infos[k]
			for p in inf.parts:
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.use_colors = true
				mm.mesh = p.mesh
				mm.instance_count = list.size()
				var ymid := 0.0
				for i in list.size():
					var t: Transform3D = list[i][0]
					ymid += t.origin.y
				ymid /= maxf(list.size(), 1)
				var c3 := Vector3(centre.x, ymid, centre.z)
				for i in list.size():
					var t: Transform3D = list[i][0]
					mm.set_instance_transform(i, Transform3D(t.basis, t.origin - c3) * (p.xf as Transform3D))
					mm.set_instance_color(i, list[i][1])
				var mmi := MultiMeshInstance3D.new()
				mmi.set_meta("_scatter", true)
				mmi.name = "C%d_%d_%d" % [cc.x, cc.y, k]
				mmi.multimesh = mm
				mmi.position = c3
				mmi.cast_shadow = p.shadow
				if p.override: mmi.material_override = p.override
				# ranges are measured to the cell's centre: widen them by the cell's half-diagonal so every
				# instance is drawn wherever its own range (or its shader's per-instance LOD dither) wants it
				var cr := cell_size * 0.7072
				mmi.visibility_range_begin = maxf(p.vb - cr, 0.0) if p.vb > 0.0 else 0.0
				mmi.visibility_range_begin_margin = p.vbm
				mmi.visibility_range_end = p.ve + cr if p.ve > 0.0 else 0.0
				mmi.visibility_range_end_margin = p.vem
				mmi.visibility_range_fade_mode = p.fade
				if p.ve <= 0.0 and draw_distance > 0.0:
					mmi.visibility_range_end = draw_distance
					mmi.visibility_range_end_margin = draw_distance * 0.1
					mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
				add_child(mmi, false, Node.INTERNAL_MODE_FRONT)
			if body:
				for e in list:
					var t: Transform3D = e[0]
					for s in inf.shapes:
						var cs := CollisionShape3D.new()
						cs.shape = s.shape
						cs.transform = t * (s.xf as Transform3D)
						body.add_child(cs)
	if body:
		if body.get_child_count() > 0:
			add_child(body, false, Node.INTERNAL_MODE_FRONT)
		else:
			body.free()
