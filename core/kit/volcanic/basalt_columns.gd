@tool
class_name BasaltColumns
extends Node3D
## Columnar basalt (docs/recipes/volcanic.md): hexagonal prisms on one hex lattice, built at load into one
## mesh (one draw, cast shadows) and one collision shape. Modes:
##  - "wall": an organ-pipe cliff. `points` (local, y ignored on a Terrain) is the FOOT line of the front
##    row; `rows` rows stack behind it (on the right of travel, `flip` for the left). Front-row tops are
##    `height` (min..max) above the foot, varying along the line every `height_scale` m, each row back
##    `row_rise` m taller; `hang` of the front columns stop short of the ground (the broken-off
##    "hanging" columns of Svartifoss). Curve the line for an amphitheatre.
##  - "field": a causeway or an island top. Columns fill `outline` (local XZ polygon) or, if empty, an
##    ellipse of half-size `extent`. Tops = `top` + `dome` x (1 - d^2) + `tilt` . (x, z) + noise
##    (`top_noise`, `top_scale`), quantised to `step`. Walkable: the collision is a smooth invisible ramp
##    over the tops wherever neighbours differ by at most `ramp_max` m (so 0.3-0.5 m steps walk like a
##    slope), and the column sides only where they differ by more (a ledge you can't climb) or at the
##    field's edge (`edge_ramp` true lays a ramp from the edge columns down to the ground instead).
##  - "stack": a free-standing cluster, a tower: columns inside a circle of `extent.x`, tallest
##    (`height.y`) at the centre, falling to `height.x` at the edge (`stack_shape` > 1 keeps it a
##    narrow spire with a skirt of short columns). Use it for a sea stack, a beacon plinth, a tower.
## Bottoms stand on the Terrain (its public `height_at`) when there is one and `on_ground`, sunk `sink` m;
## otherwise at the node's y - `sink`. `rubble` fallen column blocks lie round the foot (visual only).
## Material: assets/shared/materials/volcanic/basalt_columns.tres (core/kit/volcanic/basalt.gdshader:
## cross joints, pale arrises, lichen, moss on the tops). `material` takes any; it gets the per-column
## tint in COLOR and the joints in UV2.

@export_enum("wall", "field", "stack") var mode := "wall":
	set(v): mode = v; _queue()
@export var points := PackedVector3Array([Vector3(-10, 0, 0), Vector3(10, 0, 0)]):
	set(v): points = v; _queue()
@export var outline := PackedVector2Array():
	set(v): outline = v; _queue()
@export var extent := Vector2(6, 4):
	set(v): extent = v; _queue()
## Column circumradius (m): a column is 2 x radius across its corners, 1.73 x across its flats.
@export var radius := 0.55:
	set(v): radius = v; _queue()
@export var gap := 0.06:
	set(v): gap = v; _queue()
@export_group("Wall")
@export var rows := 3:
	set(v): rows = v; _queue()
@export var flip := false:
	set(v): flip = v; _queue()
@export var height := Vector2(8.0, 16.0):
	set(v): height = v; _queue()
@export var height_scale := 7.0:
	set(v): height_scale = v; _queue()
## Each column's top is jittered by up to this (m): organ-pipe tops are ragged.
@export var top_jitter := 0.8:
	set(v): top_jitter = v; _queue()
@export var row_rise := 1.2:
	set(v): row_rise = v; _queue()
## Wall: no column top rises above the ground this far (m) behind it (0 = off), so the columns stay
## under the crest of the slope they stand against and the cliff continues above them; where the slope
## is lower than `height.x`, columns are left out.
@export var under_crest := 6.0:
	set(v): under_crest = v; _queue()
## Front columns stand proud of the wall by up to this (m), so the wall reads as columns, not a ribbed sheet.
@export var relief := 0.35:
	set(v): relief = v; _queue()
@export_range(0.0, 1.0) var hang := 0.1:
	set(v): hang = v; _queue()
@export var hang_height := Vector2(1.0, 4.0):
	set(v): hang_height = v; _queue()
@export_group("Field and stack")
@export var top := 0.6:
	set(v): top = v; _queue()
@export var dome := 0.0:
	set(v): dome = v; _queue()
@export var tilt := Vector2.ZERO:
	set(v): tilt = v; _queue()
@export var top_noise := 0.5:
	set(v): top_noise = v; _queue()
@export var top_scale := 4.0:
	set(v): top_scale = v; _queue()
@export var step := 0.15:
	set(v): step = v; _queue()
@export var ramp_max := 0.5:
	set(v): ramp_max = v; _queue()
@export var edge_ramp := false:
	set(v): edge_ramp = v; _queue()
## Field: share of edge columns left out, so the outline is ragged.
@export_range(0.0, 1.0) var ragged := 0.35:
	set(v): ragged = v; _queue()
@export var stack_shape := 1.6:
	set(v): stack_shape = v; _queue()
@export_group("Ground")
@export var on_ground := true:
	set(v): on_ground = v; _queue()
@export var sink := 1.0:
	set(v): sink = v; _queue()
@export var rubble := 0:
	set(v): rubble = v; _queue()
@export var rubble_spread := 4.0:
	set(v): rubble_spread = v; _queue()
@export_group("Look")
@export var material: Material:
	set(v): material = v; _queue()
## Per-column tint: each column's colour is mixed toward a random one of these by up to `tint_var`.
@export var tints: Array[Color] = [Color(1, 1, 1), Color(0.86, 0.86, 0.88), Color(1.08, 1.02, 0.95), Color(0.95, 0.88, 0.8)]:
	set(v): tints = v; _queue()
@export var joint_spacing := Vector2(0.5, 1.3):
	set(v): joint_spacing = v; _queue()
@export var collision := true:
	set(v): collision = v; _queue()
@export var footstep := "stone":
	set(v): footstep = v; _queue()
@export var cast_shadows := true:
	set(v): cast_shadows = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

const MAT := "res://assets/shared/materials/volcanic/basalt_columns.tres"
var _queued := false
var _rng := RandomNumberGenerator.new()
var _noise := FastNoiseLite.new()
var _terrain: Node3D

func _ready() -> void:
	set_meta("footstep", footstep)
	# deferred: the Terrain must have its height map loaded first
	_queue()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

# ---------------------------------------------------------------------------------------------
func _find_terrain() -> void:
	_terrain = null
	if not on_ground: return
	for n in get_tree().get_nodes_in_group("snowfield"):
		if n.has_method("height_at") and (n as Node3D).is_visible_in_tree():
			_terrain = n; return

## Ground under local (x, z), in local y (node may be yawed; not tilted). NAN without a terrain.
func _ground(x: float, z: float) -> float:
	if _terrain == null: return NAN
	var w := global_transform * Vector3(x, 0, z)
	var tl := _terrain.global_transform.affine_inverse() * w
	var gy := float(_terrain.call("height_at", tl.x, tl.z))
	var gw := _terrain.global_transform * Vector3(tl.x, gy, tl.z)
	return (global_transform.affine_inverse() * gw).y

func _n(x: float, z: float, scale: float) -> float:
	return _noise.get_noise_2d(x / maxf(scale, 0.01) * 10.0, z / maxf(scale, 0.01) * 10.0)

func _quant(v: float) -> float:
	return v if step <= 0.0 else roundf(v / step) * step

# column: {c: Vector2 (local xz), ang: float (rad, first face normal), r: float, top: float, bot: float, key: Vector2i}
func _rebuild() -> void:
	_queued = false
	for ch in get_children(true):
		if ch.has_meta("_basalt"): ch.free()
	_rng.seed = hash(seed * 7919 + mode.hash())
	_noise.seed = seed
	_noise.frequency = 0.1
	_noise.fractal_octaves = 2
	_find_terrain()
	var cols: Array = []
	match mode:
		"wall": cols = _wall()
		"field": cols = _field(false)
		"stack": cols = _field(true)
	if cols.is_empty(): return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var faces := PackedVector3Array()   # collision triangles
	var by_key := {}
	for c in cols: by_key[c.key] = c
	for c in cols:
		var tint := Color(1, 1, 1)
		if not tints.is_empty():
			tint = Color(1, 1, 1).lerp(tints[_rng.randi() % tints.size()], _rng.randf_range(0.3, 1.0))
		var jp := Vector2(_rng.randf_range(0.0, 2.0), _rng.randf_range(joint_spacing.x, joint_spacing.y))
		_prism(st, c.c, c.ang, c.r, c.bot, c.top, tint, jp, Vector3.UP)
	# rubble: short fallen blocks round the foot
	var foot: Array = cols.filter(func(c): return c.get("front", false) or c.get("edge", false))
	for i in rubble:
		if foot.is_empty(): break
		var c: Dictionary = foot[_rng.randi() % foot.size()]
		var out: Vector2 = c.get("out", Vector2.ZERO)
		var p: Vector2 = c.c + out * _rng.randf_range(0.6, rubble_spread) + Vector2(_rng.randf_range(-1, 1), _rng.randf_range(-1, 1)) * radius
		var g := _ground(p.x, p.y)
		if is_nan(g): g = 0.0
		var r := radius * _rng.randf_range(0.6, 1.0)
		var length := _rng.randf_range(0.5, 1.8) * radius * 2.0
		var axis := Vector3(_rng.randf_range(-1, 1), _rng.randf_range(-0.25, 0.25), _rng.randf_range(-1, 1)).normalized()
		_block(st, Vector3(p.x, g + r * 0.55, p.y), axis, r, length, Color(1, 1, 1).lerp(tints[_rng.randi() % maxi(tints.size(), 1)] if not tints.is_empty() else Color.WHITE, 0.6))
	st.generate_tangents()
	var mesh := st.commit()
	var mi := MeshInstance3D.new()
	mi.name = "_Mesh"
	mi.mesh = mesh
	var mat := material if material else load(MAT) as Material
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_meta("_basalt", true)
	add_child(mi)
	if collision:
		if mode == "field":
			faces = _field_collision(cols, by_key)
		else:
			for c in cols: _prism_faces(faces, c.c, c.ang, c.r, c.bot, c.top)
		var body := StaticBody3D.new()
		body.name = "_Body"
		body.set_meta("_basalt", true)
		body.set_meta("footstep", footstep)
		var cs := CollisionShape3D.new()
		var sh := ConcavePolygonShape3D.new()
		for i in range(0, faces.size(), 3):   # built counter-clockwise; Godot (and the navmesh) want clockwise
			var t := faces[i + 1]; faces[i + 1] = faces[i + 2]; faces[i + 2] = t
		sh.set_faces(faces)
		if OS.get_environment("WANDER_BASALT_DEBUG") != "":
			var up := 0
			for i in range(0, faces.size(), 3):
				if (faces[i + 1] - faces[i]).cross(faces[i + 2] - faces[i]).y > 0.0: up += 1
			print("BasaltColumns %s: %d columns, %d collision tris (%d with cross.y > 0 = facing down), %d mesh verts" % [name, cols.size(), faces.size() / 3, up, mesh.surface_get_array_len(0)])
		sh.backface_collision = true
		cs.shape = sh
		body.add_child(cs)
		add_child(body)

# --- layouts ---------------------------------------------------------------------------------
func _wall() -> Array:
	var out: Array = []
	if points.size() < 2: return out
	var pitch := sqrt(3.0) * radius + gap
	var row_step := pitch * sqrt(3.0) / 2.0
	var side := -1.0 if flip else 1.0
	var along := 0.0
	var k := 0
	for i in points.size() - 1:
		var a := Vector2(points[i].x, points[i].z)
		var b := Vector2(points[i + 1].x, points[i + 1].z)
		var seg := a.distance_to(b)
		if seg < 0.01: continue
		var d := (b - a) / seg
		var right := Vector2(-d.y, d.x) * side      # behind the front row
		var ang := atan2(d.y, d.x)
		var t := 0.0 if i == 0 else fposmod(-along, pitch)
		while t <= seg:
			var s := along + t
			var base := a + d * t
			var hn := 0.5 + 0.5 * _n(s, 0.0, height_scale)
			for row in rows:
				var off := 0.5 * pitch if row % 2 == 1 else 0.0
				var cxz := base + right * (row_step * row) + d * off
				if row == 0: cxz -= right * _rng.randf_range(0.0, relief)
				var g := _ground(cxz.x, cxz.y)
				var foot := (points[i].y + (points[i + 1].y - points[i].y) * t / seg) if is_nan(g) else g
				var tp := foot + lerpf(height.x, height.y, hn) + row * row_rise + _rng.randf_range(-top_jitter, top_jitter)
				if under_crest > 0.0:
					var gb := _ground(cxz.x + right.x * under_crest, cxz.y + right.y * under_crest)
					if not is_nan(gb):
						if gb - foot < height.x * 0.6: continue
						tp = minf(tp, gb + _rng.randf_range(-top_jitter, 0.0))
				var bot := foot - sink
				if row == 0 and _rng.randf() < hang:
					bot = foot + _rng.randf_range(hang_height.x, hang_height.y)
				if tp - bot < 0.4: continue
				out.append({c = cxz, ang = ang, r = radius * _rng.randf_range(0.97, 1.0), top = tp, bot = bot,
					key = Vector2i(k, row), front = row == 0, out = -right})
			t += pitch
			k += 1
		along += seg
	return out

func _inside(p: Vector2) -> bool:
	if outline.size() >= 3: return Geometry2D.is_point_in_polygon(p, outline)
	return (p.x / maxf(extent.x, 0.01)) ** 2 + (p.y / maxf(extent.y, 0.01)) ** 2 <= 1.0

func _edge_d(p: Vector2) -> float:
	# 0 at the centre .. 1 at the edge
	if outline.size() >= 3:
		var c := Vector2.ZERO
		for q in outline: c += q
		c /= outline.size()
		var best := INF
		for i in outline.size():
			var a := outline[i]; var b := outline[(i + 1) % outline.size()]
			best = minf(best, p.distance_to(Geometry2D.get_closest_point_to_segment(p, a, b)))
		var span := 0.0
		for q in outline: span = maxf(span, c.distance_to(q))
		return clampf(1.0 - best / maxf(span * 0.6, 0.5), 0.0, 1.0)
	return sqrt((p.x / maxf(extent.x, 0.01)) ** 2 + (p.y / maxf(extent.y, 0.01)) ** 2)

func _field(stack: bool) -> Array:
	var out: Array = []
	var pitch := sqrt(3.0) * radius + gap
	var span := extent
	if outline.size() >= 3:
		span = Vector2.ZERO
		for q in outline: span = Vector2(maxf(span.x, absf(q.x)), maxf(span.y, absf(q.y)))
	if stack: span = Vector2(extent.x, extent.x)
	var nq := ceili(span.x / pitch) + 2
	var ns := ceili(span.y / (pitch * 0.866)) + 2
	for s in range(-ns, ns + 1):
		for q in range(-nq - ns, nq + ns + 1):
			var c := Vector2(pitch * (q + s * 0.5), pitch * s * 0.8660254)
			var d: float
			if stack:
				d = c.length() / maxf(extent.x, 0.01)
				if d > 1.0: continue
			else:
				if not _inside(c): continue
				d = _edge_d(c)
			var edge := d > 0.82
			if edge and _rng.randf() < ragged * (d - 0.82) / 0.18 * 1.5: continue
			var g := _ground(c.x, c.y)
			var ground := 0.0 if is_nan(g) else g
			var tp: float
			if stack:
				var f := pow(1.0 - d, stack_shape)
				tp = ground + lerpf(height.x, height.y, f) + _rng.randf_range(-top_jitter, top_jitter) * (0.3 + f)
			else:
				tp = _quant(top + dome * (1.0 - d * d) + tilt.x * c.x + tilt.y * c.y + _n(c.x, c.y, top_scale) * top_noise)
			var bot := ground - sink
			if is_nan(g): bot = minf(tp, 0.0) - sink
			if tp - bot < 0.2: continue
			out.append({c = c, ang = 0.0, r = radius, top = tp, bot = bot, key = Vector2i(q, s),
				edge = edge, out = c.normalized()})
	return out

# --- geometry --------------------------------------------------------------------------------
# lattice neighbours of axial (q, s) with centre x = pitch (q + s/2), z = pitch s 0.866
const NB := [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, -1)]

func _corner(c: Vector2, ang: float, r: float, k: int) -> Vector2:
	var a := ang + PI / 6.0 + k * PI / 3.0
	return c + Vector2(cos(a), sin(a)) * r

func _prism(st: SurfaceTool, c: Vector2, ang: float, r: float, bot: float, tp: float, tint: Color, jp: Vector2, _up: Vector3) -> void:
	var u0 := _rng.randf_range(0.0, 3.0)
	var w := r   # face width = circumradius
	for k in 6:
		var p0 := _corner(c, ang, r, k)
		var p1 := _corner(c, ang, r, k + 1)
		var mid := (p0 + p1) * 0.5 - c
		var n := Vector3(mid.x, 0, mid.y).normalized()
		var uo := u0 + k * w
		var fs := _rng.randf_range(0.82, 1.12)   # each face a slightly different tone: the facets read in flat light
		var v := [Vector3(p0.x, bot, p0.y), Vector3(p1.x, bot, p1.y), Vector3(p1.x, tp, p1.y), Vector3(p0.x, tp, p0.y)]
		var uv := [Vector2(uo, -bot), Vector2(uo + w, -bot), Vector2(uo + w, -tp), Vector2(uo, -tp)]
		var a := [0.0, 1.0, 1.0, 0.0]
		for idx in [0, 1, 2, 0, 2, 3]:   # Godot front faces wind clockwise seen from outside
			st.set_normal(n)
			st.set_uv(uv[idx])
			st.set_uv2(jp)
			st.set_color(Color(tint.r * fs, tint.g * fs, tint.b * fs, a[idx]))
			st.add_vertex(v[idx])
	# caps (top fan, bottom fan)
	for cap in 2:
		var y := tp if cap == 0 else bot
		var n := Vector3.UP if cap == 0 else Vector3.DOWN
		for k in 6:
			var p0 := _corner(c, ang, r, k)
			var p1 := _corner(c, ang, r, k + 1)
			var tri := [Vector3(c.x, y, c.y), Vector3(p0.x, y, p0.y), Vector3(p1.x, y, p1.y)]
			if cap == 1: tri = [tri[0], tri[2], tri[1]]
			for q in tri:
				st.set_normal(n)
				st.set_uv(Vector2(q.x, q.z) + Vector2(u0, u0))
				st.set_uv2(jp)
				st.set_color(Color(tint.r, tint.g, tint.b, 0.5))
				st.add_vertex(q)

func _prism_faces(f: PackedVector3Array, c: Vector2, ang: float, r: float, bot: float, tp: float) -> void:
	for k in 6:
		var p0 := _corner(c, ang, r, k)
		var p1 := _corner(c, ang, r, k + 1)
		var a := Vector3(p0.x, bot, p0.y); var b := Vector3(p1.x, bot, p1.y)
		var cc := Vector3(p1.x, tp, p1.y); var d := Vector3(p0.x, tp, p0.y)
		f.append_array([a, cc, b, a, d, cc])
		f.append_array([Vector3(c.x, tp, c.y), Vector3(p1.x, tp, p1.y), Vector3(p0.x, tp, p0.y)])

## A lying block (fallen column piece): a hex prism along `axis`, centred at `p`.
func _block(st: SurfaceTool, p: Vector3, axis: Vector3, r: float, length: float, tint: Color) -> void:
	var b := Basis.looking_at(axis, Vector3.UP if absf(axis.y) < 0.9 else Vector3.RIGHT)
	var x := b.x; var y := b.y; var z := -b.z   # z along the axis
	var jp := Vector2(_rng.randf(), 10.0)
	var ring: Array = []
	for k in 6:
		var a := PI / 6.0 + k * PI / 3.0
		ring.append(x * cos(a) * r + y * sin(a) * r)
	var h := z * length * 0.5
	for k in 6:
		var q0: Vector3 = ring[k]; var q1: Vector3 = ring[(k + 1) % 6]
		var n := ((q0 + q1) * 0.5).normalized()
		var v := [p + q0 - h, p + q1 - h, p + q1 + h, p + q0 + h]
		var uv := [Vector2(k * r, 0), Vector2(k * r + r, 0), Vector2(k * r + r, length), Vector2(k * r, length)]
		var al := [0.0, 1.0, 1.0, 0.0]
		for idx in [0, 2, 1, 0, 3, 2]:
			st.set_normal(n); st.set_uv(uv[idx]); st.set_uv2(jp); st.set_color(Color(tint.r, tint.g, tint.b, al[idx])); st.add_vertex(v[idx])
	for e in [-1.0, 1.0]:
		var n2: Vector3 = z * e
		for k in 6:
			var q0: Vector3 = ring[k]; var q1: Vector3 = ring[(k + 1) % 6]
			var tri := [p + h * e, p + q1 + h * e, p + q0 + h * e]
			if e < 0: tri = [tri[0], tri[2], tri[1]]
			for q in tri:
				st.set_normal(n2); st.set_uv(Vector2(q.x, q.z)); st.set_uv2(jp); st.set_color(Color(tint.r, tint.g, tint.b, 0.5)); st.add_vertex(q)

## Field collision: an invisible ramp through the hex corners. Each corner takes the highest of the columns
## sharing it that are within `ramp_max` of this column (so the ramp never lies under a top you can see),
## each column a fan from its centre; side walls where neighbours differ by more than `ramp_max`, and at
## the field's edge (or a ramp down to the ground there with `edge_ramp`).
func _field_collision(cols: Array, by_key: Dictionary) -> PackedVector3Array:
	var f := PackedVector3Array()
	for c in cols:
		var key: Vector2i = c.key
		var hs: Array = []
		for k in 6:
			hs.append(by_key.get(key + NB[k]))
		var cy: float = c.top
		var corner_h: Array = []
		for k in 6:
			# corner k (at 30 + 60k deg) is shared with neighbours NB[k] and NB[k+1]; face k (corners k, k+1)
			# faces NB[k+1]
			var hmax := cy
			for nb in [hs[k], hs[(k + 1) % 6]]:
				if nb != null and absf(nb.top - cy) <= ramp_max: hmax = maxf(hmax, nb.top)
			corner_h.append(hmax)
		var cc := Vector3(c.c.x, cy, c.c.y)
		for k in 6:
			var p0 := _corner(c.c, c.ang, c.r + gap * 0.5, k)
			var p1 := _corner(c.c, c.ang, c.r + gap * 0.5, k + 1)
			f.append_array([cc, Vector3(p1.x, corner_h[(k + 1) % 6], p1.y), Vector3(p0.x, corner_h[k], p0.y)])
		# walls on faces whose neighbour is missing or too different
		for k in 6:
			var nb = hs[(k + 1) % 6]
			var p0 := _corner(c.c, c.ang, c.r + gap * 0.5, k)
			var p1 := _corner(c.c, c.ang, c.r + gap * 0.5, k + 1)
			if nb == null:
				var g0 := _ground(p0.x, p0.y); var g1 := _ground(p1.x, p1.y)
				if is_nan(g0): g0 = c.bot
				if is_nan(g1): g1 = c.bot
				if edge_ramp:
					var o: Vector2 = (((p0 + p1) * 0.5) - c.c).normalized() * maxf((cy - minf(g0, g1)) * 2.5, 0.5)
					f.append_array([Vector3(p0.x, corner_h[k], p0.y), Vector3(p1.x, corner_h[(k + 1) % 6], p1.y),
						Vector3(p1.x + o.x, g1 - 0.05, p1.y + o.y),
						Vector3(p0.x, corner_h[k], p0.y), Vector3(p1.x + o.x, g1 - 0.05, p1.y + o.y), Vector3(p0.x + o.x, g0 - 0.05, p0.y + o.y)])
				else:
					f.append_array([Vector3(p0.x, g0 - 0.5, p0.y), Vector3(p1.x, corner_h[(k + 1) % 6], p1.y), Vector3(p1.x, g1 - 0.5, p1.y),
						Vector3(p0.x, g0 - 0.5, p0.y), Vector3(p0.x, corner_h[k], p0.y), Vector3(p1.x, corner_h[(k + 1) % 6], p1.y)])
			elif nb.top < cy - ramp_max:
				f.append_array([Vector3(p0.x, nb.top, p0.y), Vector3(p1.x, corner_h[(k + 1) % 6], p1.y), Vector3(p1.x, nb.top, p1.y),
					Vector3(p0.x, nb.top, p0.y), Vector3(p0.x, corner_h[k], p0.y), Vector3(p1.x, corner_h[(k + 1) % 6], p1.y)])
	return f
