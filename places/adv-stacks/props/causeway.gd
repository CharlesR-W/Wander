@tool
extends Node3D
## A paved causeway along a polyline (adv-stacks; nothing in the kits is a paved causeway): rows of big
## irregular flagstones laid across the deck, kerb blocks along both edges (a few missing or knocked
## askew: it is old) and a taller square stone post every `post_every` m. `points` are local (x, z);
## with `snap` everything sits on the Terrain under it (the landform raises the bank, crest 1.5 m).
## The deck is visual (the player walks the bank's terrain, `deck_lift` under the slab tops); kerbs and
## posts collide, so the gaps in the kerb are where you step down onto the flats. One mesh.
const TM = preload("res://core/kit/traversal/timber_mesh.gd")

@export var points := PackedVector3Array([Vector3(0, 0, 0), Vector3(0, 0, -20)]):
	set(v): points = v; _queue()
@export var snap := true:
	set(v): snap = v; _queue()
@export var width := 3.6:                  ## deck width between the kerbs
	set(v): width = v; _queue()
@export var row_len := Vector2(0.75, 1.45):  ## flagstone length along the way (min, max)
	set(v): row_len = v; _queue()
@export var deck_lift := 0.07:             ## slab tops over the ground
	set(v): deck_lift = v; _queue()
@export var kerb := Vector3(0.42, 0.34, 1.1):  ## kerb block width, height over the deck, mean length
	set(v): kerb = v; _queue()
@export_range(0.0, 1.0) var kerb_missing := 0.1:
	set(v): kerb_missing = v; _queue()
@export var post_every := 9.0:             ## a taller post on alternate sides (0 = none)
	set(v): post_every = v; _queue()
@export var post_size := Vector3(0.5, 0.85, 0.5):
	set(v): post_size = v; _queue()
@export var slab_material: Material:
	set(v): slab_material = v; _queue()
@export var kerb_material: Material:
	set(v): kerb_material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var footstep := "stone"

var _queued := false

func _ready() -> void:
	_rebuild.call_deferred()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

## (centre point, tangent) at arc length s along the polyline (local, y unused).
func _frame(pts: PackedVector3Array, cum: PackedFloat32Array, s: float) -> Array:
	var i := 1
	while i < cum.size() - 1 and cum[i] < s: i += 1
	var a := pts[i - 1]; var b := pts[i]
	var seg := cum[i] - cum[i - 1]
	var t := clampf((s - cum[i - 1]) / maxf(seg, 1e-4), 0.0, 1.0)
	var d := Vector3(b.x - a.x, 0, b.z - a.z).normalized()
	return [a.lerp(b, t), d]

func _rebuild() -> void:
	_queued = false
	TM.clear(self)
	if points.size() < 2: return
	var g := TM.find_ground(self, NodePath()) if snap else null
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	var rp: Array = TM.resample(points, 0.5)
	var pts: PackedVector3Array = rp[0]
	var cum: PackedFloat32Array = rp[1]
	var total: float = cum[cum.size() - 1]
	var m := TM.new()
	var boxes := []
	var gy := func(p: Vector3) -> float:
		return TM.to_local_y(self, p, TM.ground_y(self, g, p)) if g != null else p.y
	# ---- flagstones: rows across the deck, each row split into 2-3 slabs of random widths
	var s := 0.0
	var row := 0
	while s < total - 0.2:
		var L := minf(rng.randf_range(row_len.x, row_len.y), total - s)
		var n := 2 if rng.randf() < 0.55 else 3
		var cuts := []
		var acc := 0.0
		for k in n:
			var w := rng.randf_range(0.7, 1.3)
			cuts.append(w); acc += w
		var x0 := -width * 0.5
		for k in n:
			var w: float = cuts[k] / acc * width
			# stagger: slabs of one row don't all end at the same line
			var Ls := L * rng.randf_range(0.82, 1.0)
			var sc := s + Ls * 0.5 + rng.randf_range(-0.04, 0.04)
			var f: Array = _frame(pts, cum, sc)
			var c: Vector3 = f[0]; var tan: Vector3 = f[1]
			var side := tan.cross(Vector3.UP).normalized()     # + = right of travel
			var off := x0 + w * 0.5
			var p := c + side * off
			var thick := 0.32
			var y: float = gy.call(p) + deck_lift - thick * 0.5 + rng.randf_range(-0.03, 0.02)
			var bas := Basis(side, Vector3.UP, -tan)
			bas = bas.rotated(tan, deg_to_rad(rng.randf_range(-1.6, 1.6)))
			bas = bas.rotated(side, deg_to_rad(rng.randf_range(-1.2, 1.2)))
			m.stone("slab", Vector3(p.x, y, p.z), bas, Vector3(w - 0.05, thick, Ls - 0.05), rng, 0.05)
			x0 += w
		s += L
		row += 1
	# ---- kerbs both sides, posts every post_every m on alternate sides
	for sgn: float in [-1.0, 1.0]:
		s = rng.randf_range(0.0, 0.5)
		var next_post := post_every * (0.5 if sgn > 0 else 1.0)
		while s < total - 0.3:
			var is_post := post_every > 0.0 and s >= next_post
			var L := post_size.z if is_post else rng.randf_range(kerb.z * 0.7, kerb.z * 1.3)
			L = minf(L, total - s)
			var f: Array = _frame(pts, cum, s + L * 0.5)
			var c: Vector3 = f[0]; var tan: Vector3 = f[1]
			var side := tan.cross(Vector3.UP).normalized()
			var kw := post_size.x if is_post else kerb.x
			var kh := post_size.y if is_post else kerb.y
			var p := c + side * sgn * (width * 0.5 + kw * 0.5)
			if is_post:
				next_post += post_every * 2.0
			elif rng.randf() < kerb_missing:
				s += L + 0.04
				continue
			var depth := kh + 0.35                      # buried 0.35 under the deck
			var base: float = gy.call(p) + deck_lift
			var bas := Basis(side, Vector3.UP, -tan)
			var knocked := not is_post and rng.randf() < 0.08
			if knocked:
				bas = bas.rotated(tan, deg_to_rad(sgn * rng.randf_range(6.0, 16.0)))
				p += side * sgn * 0.12
			bas = bas.rotated(Vector3.UP, deg_to_rad(rng.randf_range(-2.5, 2.5)))
			var ctr := Vector3(p.x, base + kh - depth * 0.5, p.z)
			m.stone("kerb", ctr, bas, Vector3(kw, depth, L - 0.05), rng, 0.09 if not is_post else 0.06)
			boxes.append({"pos": ctr, "size": Vector3(kw, depth, L - 0.05), "basis": bas})
			s += L + 0.04
	m.commit(self, {"slab": slab_material, "kerb": kerb_material if kerb_material else slab_material}, true, slab_material)
	TM.boxes_body(self, boxes, footstep)
