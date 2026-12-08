@tool
class_name TrunkBridge
extends Node3D
## A fallen giant across a gap, walked as a bridge (docs/recipes/deep-forest.md). The trunk spans
## local X from -length/2 to +length/2 (the two lips) and runs `overhang` m on past each lip into the
## bank; the root end (-X) can end in a torn-up `root_plate`, the crown end (+X) is broken off.
## Origin = the middle of the walking line on top (deck level), so set it at lip height over the gap's
## centre. The top `walk_width` m is worn (mostly bare) and walked on one smooth, slightly sagging collision
## ribbon that runs `deck_extend` m past each lip, ramping down `proud` m onto the ground; the round body
## has a thinner trimesh collider. No rails: it is a log. Mossy bark (forest_bark.gdshader), broken branch
## stubs, optional hanging moss under the span (understory hanging_moss_a/b).
## Scaffold: the prefabs trunk_bridge_<n>.tscn carry metadata/abutments_x (= length / 2), span_axis "X"
## and deck_y = -proud, so `[[prop]] at = [x, z]` + `yaw` (X along the span) + `level = <lip ground>`
## pads both lips at the ground and stands the trunk `proud` m above them.
## Rebuilds in the editor when a property changes; deterministic from `seed`.

const FM = preload("res://core/kit/forest/forest_mesh.gd")
const BARK := preload("res://assets/shared/prefabs/forest/materials/giant_bark.tres")
const MOSS_A := preload("res://assets/shared/prefabs/forest/hanging_moss_a.tscn")
const MOSS_B := preload("res://assets/shared/prefabs/forest/hanging_moss_b.tscn")

@export var length := 24.0:
	set(v): length = v; _queue()
## Trunk radius at the root end and at the crown end (m).
@export var radius_root := 1.25:
	set(v): radius_root = v; _queue()
@export var radius_tip := 0.9:
	set(v): radius_tip = v; _queue()
@export var overhang := 3.0:
	set(v): overhang = v; _queue()
## Sag of the walking line at mid-span (m).
@export var sag := 0.25:
	set(v): sag = v; _queue()
## Sideways wander of the trunk (m).
@export var wander := 0.5:
	set(v): wander = v; _queue()
@export var walk_width := 1.3:
	set(v): walk_width = v; _queue()
@export var deck_extend := 2.0:
	set(v): deck_extend = v; _queue()
## The trunk's top stands this far above the lips' ground; the deck ramps down to the ground over
## `deck_extend` past each lip (scaffold prefabs: metadata/deck_y = -proud, so the pads sit that low).
@export var proud := 0.3:
	set(v): proud = v; _queue()
## A torn root plate at -X: only where that end lies on the ground, not buried in a bank.
@export var root_plate := false:
	set(v): root_plate = v; _queue()
@export_range(0, 12) var stubs := 6:
	set(v): stubs = v; _queue()
@export_range(0, 30) var hanging_moss := 10:
	set(v): hanging_moss = v; _queue()
@export var bark_tile := 1.6:
	set(v): bark_tile = v; _queue()
@export var bark_material: Material:
	set(v): bark_material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var _pending := false
var _noise := FastNoiseLite.new()


func _ready() -> void:
	_queue()


func _queue() -> void:
	if _pending or not is_inside_tree():
		return
	_pending = true
	_build.call_deferred()


func top_y(x: float) -> float:
	## Height of the walking line at x (local; 0 at the lips' middle... sagging between the lips).
	var t := clampf(x / (length * 0.5), -1.0, 1.0)
	var past := absf(x) - length * 0.5
	# past the lips the trunk dips into the bank: down `proud` over deck_extend, then on into the ground
	var dip := proud * clampf(past / maxf(deck_extend, 0.1), 0.0, 1.0) + 0.35 * maxf(past - deck_extend, 0.0)
	return -sag * (1.0 - t * t) - dip


func _deck_y(x: float) -> float:
	## The walking surface: the trunk's top, ramping down to the ground (-proud) past the lips.
	return top_y(x) - 0.03


func radius_at(x: float) -> float:
	var t := clampf((x + length * 0.5 + overhang) / (length + overhang * 2.0), 0.0, 1.0)
	return lerpf(radius_root, radius_tip, t) * (1.0 + 0.05 * _noise.get_noise_1d(x * 3.0))


func side_at(x: float) -> float:
	return _noise.get_noise_1d(x * 0.8 + 50.0) * wander


func _build() -> void:
	_pending = false
	for c in get_children():
		if c.has_meta("_gen"):
			remove_child(c)
			c.queue_free()
	_noise.seed = seed
	_noise.frequency = 0.08
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var mat: Material = bark_material if bark_material else BARK
	var x0 := -length * 0.5 - overhang
	var x1 := length * 0.5 + overhang
	# ---- the trunk
	var spine := PackedVector3Array()
	var x := x0
	while x < x1:
		spine.append(Vector3(x, top_y(x) - radius_at(x), side_at(x)))
		x += 0.4
	spine.append(Vector3(x1, top_y(x1) - radius_at(x1), side_at(x1)))
	# caps: a nearly closed ring just past each end (a flat, slightly domed end face)
	spine.insert(0, spine[0] + Vector3(-0.08, 0, 0))
	spine.append(spine[spine.size() - 1] + Vector3(0.08, 0, 0))
	# the crown end: snapped off, jagged
	var n := spine.size()
	var hw := walk_width * 0.5
	var trunk_r := func(i: int, th: float, c: Vector3, _d: Vector3) -> float:
		var r := radius_at(c.x)
		# bark ridges
		r *= 1.0 + 0.03 * sin(th * 13.0 + c.x * 0.7)
		if i == 0 or i == n - 1:
			return 0.06
		if i >= n - 3:
			# jagged break: splinters of different lengths
			r *= 0.55 + 0.35 * absf(sin(th * 5.0 + 1.0))
		return r
	var worn := func(i: int, th: float, p: Vector3) -> Variant:
		var c := spine[i]
		var dy := p.y - c.y
		var dz := absf(p.z - c.z)
		var on_top := dy > 0.0 and dz < hw * 1.15 and absf(c.x) < length * 0.5 + deck_extend
		var w := 0.0
		if on_top:
			w = 1.0 - smoothstep(hw * 0.35, hw * 0.95, dz)
		return Color(1, 1, 1.0 - w, 1)
	var fm := FM.new()
	fm.tube(spine, 36, trunk_r, bark_tile, Vector3.UP, worn)
	# the body's collider is a thinner tube, so the only walkable top is the flat deck (the navmesh and
	# the player never try the round shoulders)
	var col := FM.new()
	col.tube(spine, 12, func(i: int, th: float, c: Vector3, d: Vector3) -> float: return trunk_r.call(i, th, c, d) * 0.8,
		bark_tile, Vector3.UP)
	var body_faces := col.faces()
	# the root end cap: a torn disc, and the root plate's roots
	var roots := FM.new()
	if root_plate:
		var c0 := spine[0]
		var r0 := radius_root
		for k in 9:
			# spread sideways and down, never up: a torn root plate lying back into the bank
			var a := lerpf(-PI * 0.15, PI * 1.15, float(k) / 8.0) + rng.randf_range(-0.15, 0.15) + PI
			var d := Vector3(0, sin(a), cos(a))
			var ctrl := PackedVector3Array([c0 + Vector3(1.5, 0, 0) + d * r0 * 0.3, c0 + d * r0 * 0.8])
			var L := rng.randf_range(1.2, 2.4) * r0
			var p := c0 + d * r0
			for s in 4:
				p += (d * 0.8 + Vector3(-0.6, 0, 0) + Vector3(0, -0.15, 0) * s).normalized() * L / 4
				ctrl.append(p)
			var sp := FM.spline(ctrl, 0.35)
			var cnt := sp.size()
			var rr := r0 * rng.randf_range(0.14, 0.24)
			var rf := func(i: int, _th: float, _c: Vector3, _d: Vector3) -> float:
				return rr * lerpf(1.0, 0.12, float(i) / (cnt - 1))
			roots.tube(sp, 8, rf, bark_tile * 0.6, Vector3.RIGHT)
		# a disc of earth and wood closing the root end
		var disc := PackedVector3Array([c0 + Vector3(0.6, 0, 0), c0 + Vector3(-0.3, 0, 0), c0 + Vector3(-0.35, 0, 0)])
		var df := func(i: int, th: float, _c: Vector3, _d: Vector3) -> float:
			return [r0 * 1.1, r0 * 1.25 * (0.85 + 0.15 * sin(th * 7.0)), 0.05][i]
		roots.tube(disc, 24, df, bark_tile, Vector3.UP, func(_i, _t, _p): return Color(0.3, 1, 0.6, 1))
	# branch stubs: short, broken, sticking out sideways and down
	for k in stubs:
		var sx := rng.randf_range(x0 + 2.0, x1 - 1.0)
		var a := rng.randf_range(-PI * 0.9, PI * 0.15) * (1.0 if rng.randf() < 0.5 else -1.0)
		var c := Vector3(sx, top_y(sx) - radius_at(sx), side_at(sx))
		var d := Vector3(rng.randf_range(-0.3, 0.3), sin(a), cos(a)).normalized()
		if d.y > 0.2:
			d.y = -d.y   # never up through the walking line
		var L := rng.randf_range(0.8, 2.4)
		var rr := rng.randf_range(0.12, 0.28)
		var sp := PackedVector3Array([c, c + d * radius_at(sx) * 0.9, c + d * (radius_at(sx) + L * 0.6), c + d * (radius_at(sx) + L)])
		var rf := func(i: int, th: float, _c: Vector3, _d: Vector3) -> float:
			return rr * [1.2, 1.0, 0.8, 0.45 + 0.3 * absf(sin(th * 3.0))][i]
		roots.tube(sp, 8, rf, bark_tile * 0.6, Vector3.UP)
	var mesh := ArrayMesh.new()
	fm.commit(mesh, mat)
	roots.commit(mesh, mat)
	var mi := MeshInstance3D.new()
	mi.name = "Trunk"
	mi.mesh = mesh
	mi.set_meta("_gen", true)
	add_child(mi)
	# ---- collision: the round body (trimesh) + a smooth walking deck
	var body := StaticBody3D.new()
	body.name = "Body"
	body.set_meta("_gen", true)
	body.set_meta("footstep", "wood")
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(body_faces)
	var cs := CollisionShape3D.new()
	cs.shape = shape
	body.add_child(cs)
	# the deck: one smooth ribbon (no ridges where the ramp meets the span), with low kerbs at its
	# edges so the player does not slide off the round shoulders
	var dx0 := -length * 0.5 - deck_extend
	var dx1 := length * 0.5 + deck_extend
	var deck := PackedVector3Array()
	var steps := int(ceil((dx1 - dx0) / 0.5))
	for k in steps:
		var xa := lerpf(dx0, dx1, float(k) / steps)
		var xb := lerpf(dx0, dx1, float(k + 1) / steps)
		var a0 := Vector3(xa, _deck_y(xa), side_at(xa) - hw)
		var a1 := Vector3(xa, _deck_y(xa), side_at(xa) + hw)
		var b0 := Vector3(xb, _deck_y(xb), side_at(xb) - hw)
		var b1 := Vector3(xb, _deck_y(xb), side_at(xb) + hw)
		deck.append_array([a0, b0, a1, a1, b0, b1])
	var dshape := ConcavePolygonShape3D.new()
	dshape.backface_collision = true
	dshape.set_faces(deck)
	var dcs := CollisionShape3D.new()
	dcs.name = "Deck"
	dcs.shape = dshape
	body.add_child(dcs)
	add_child(body)
	# ---- hanging moss under the span
	for k in hanging_moss:
		var hx := rng.randf_range(-length * 0.45, length * 0.45)
		var side := rng.randf_range(-1.0, 1.0)
		var r := radius_at(hx)
		var p := Vector3(hx, top_y(hx) - r - r * 0.75 * (1.0 - absf(side)) + 0.1, side_at(hx) + side * r * 0.7)
		var m: Node3D = (MOSS_A if rng.randf() < 0.5 else MOSS_B).instantiate()
		m.position = p
		m.rotation.y = rng.randf() * TAU
		m.scale = Vector3.ONE * rng.randf_range(0.7, 1.3)
		m.set_meta("_gen", true)
		add_child(m)
