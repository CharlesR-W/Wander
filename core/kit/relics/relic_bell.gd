@tool
class_name RelicBell
extends Relic
## A great bell (docs/recipes/relics.md): a cast bronze bell with lip, sound bow, waist, shoulder, crown
## and canon loops, a clapper inside, hung one of three ways. Origin = the ground under the bell.
##   height    the bell's body, lip to crown (m); 1.5-4. The lip is about 1.25 x height across.
##   mount     frame: a heavy timber (`trim`) A-frame gantry on stone footings, the bell on a headstock
##                    and axle; `clearance` = lip height above the ground.
##             chain: hung on a chain (`trim`, iron) from `anchor` (local; a cliff bracket, a beam), the
##                    crown `drop` m below it. Nothing is drawn at the anchor but an eye: put it under
##                    something. Swings about the anchor.
##             fallen: lying tipped on its side, half sunk and cracked, its broken frame beside it.
##   swing     degrees about X (the bell swings toward +/-Z); tween it, or ring(). The clapper lags.
##   ring()    a swing that decays, tolling `sound` (default: a big bell struck close, pitched down by
##             size: `pitch` multiplies) at each stroke while it is strong. ring(0.4) is a nudge.
## age 2 (ancient) turns the bronze to verdigris. Collision: footings, legs, the bell at rest (a cylinder).
## RelicBellSpan hangs a row of these from a chain.

@export var stuff := "bronze":
	set(v): stuff = v; _queue()
@export var trim := "timber":             ## the frame (frame mount); the chain is always iron
	set(v): trim = v; _queue()
@export var footing := "stone":
	set(v): footing = v; _queue()
@export_range(0.5, 6.0) var height := 2.6:
	set(v): height = v; _queue()
@export_enum("frame", "chain", "fallen") var mount := 0:
	set(v): mount = v; _queue()
@export var clearance := 1.0:             ## frame: lip above the ground
	set(v): clearance = v; _queue()
@export var anchor := Vector3(0, 12, 0):   ## chain: the fixing point the chain hangs from (local)
	set(v): anchor = v; _queue()
@export var drop := 5.0:                  ## chain: anchor to crown (m)
	set(v): drop = v; _queue()
@export_range(-60.0, 60.0) var swing := 0.0:
	set(v):
		swing = v
		_apply_swing()
@export var sound: AudioStream = preload("res://assets/shared/audio/sfx/ev_bell_strike.ogg")
@export var pitch := 1.0                  ## multiplies the size-derived pitch
@export var volume_db := 6.0
@export var ring_seconds := 16.0

# Bell profile, (r / R, y / H) from the lip (y 0) to the crown (y 1). Inner surface top-down, then the
# lip, then the outer surface bottom-up: one lathe makes the whole shell.
const INNER := [Vector2(0.0, 0.965), Vector2(0.28, 0.962), Vector2(0.43, 0.95), Vector2(0.51, 0.91),
	Vector2(0.55, 0.85), Vector2(0.565, 0.76), Vector2(0.572, 0.66), Vector2(0.588, 0.54),
	Vector2(0.625, 0.41), Vector2(0.685, 0.3), Vector2(0.77, 0.2), Vector2(0.85, 0.12),
	Vector2(0.91, 0.06), Vector2(0.94, 0.0)]
const OUTER := [Vector2(1.0, 0.0), Vector2(1.006, 0.03), Vector2(0.985, 0.07), Vector2(0.92, 0.12),
	Vector2(0.83, 0.18), Vector2(0.74, 0.27), Vector2(0.68, 0.38), Vector2(0.64, 0.5), Vector2(0.62, 0.62),
	Vector2(0.61, 0.74), Vector2(0.605, 0.83), Vector2(0.58, 0.9), Vector2(0.53, 0.95),
	Vector2(0.44, 0.985), Vector2(0.28, 1.0), Vector2(0.0, 1.0)]
const CROWN := 1.08                        # crown boss top, in H

static var _mats := {}
var _pivot: Node3D
var _clapper: Node3D
var _tween: Tween
var _amp := 0.0
var _period := 2.5
var _strokes := 0


func bell_mat(moving := true) -> Material:
	## The relic bronze, cast darker, and for an ancient bell heavy verdigris (the concept's green bells).
	var base := mat(stuff, moving)
	if not (stuff == "bronze" or stuff == "brass"):
		return base
	var key := "%s/%d/%d/%.2f/%s" % [stuff, age, cover, cover_amount, moving]
	if _mats.has(key):
		return _mats[key]
	var m := base.duplicate() as ShaderMaterial
	m.set_shader_parameter("tint", [Color(0.62, 0.48, 0.33), Color(0.5, 0.4, 0.29), Color(0.4, 0.4, 0.29)][age])
	if age == 2:
		m.set_shader_parameter("streaks", 0.88 if moving else 0.72)
		m.set_shader_parameter("streak_color", Color(0.3, 0.47, 0.4))
		m.set_shader_parameter("metallic", 0.35)
	elif age == 1:
		m.set_shader_parameter("streaks", 0.8)
		m.set_shader_parameter("streak_color", Color(0.22, 0.33, 0.27))
	_mats[key] = m
	return m


func R() -> float:
	return height * 0.625


func _build() -> void:
	_pivot = null
	_clapper = null
	match mount:
		0: _build_frame()
		1: _build_chain()
		2: _build_fallen()


func _after_build() -> void:
	_apply_swing()


# ---------------------------------------------------------------- the bell itself

## The bell's shell, bands, crown and canons into `m` (key "b"), lip at local y 0, placed by `t`.
## Bands go to `d` (detail) when given.
func bell_shell(m: RelicMesh, t: Transform3D, d: RelicMesh = null, sides := 28) -> void:
	var H := height
	var r := R()
	var prof := PackedVector2Array()
	for p in INNER:
		prof.append(Vector2(p.x * r, p.y * H))
	for p in OUTER:
		prof.append(Vector2(p.x * r, p.y * H))
	m.lathe("b", t, prof, sides, true, false)
	var dd := d if d else m
	# mouldings: two at the shoulder, a pair above the sound bow, a fillet at the lip
	for b in [[0.84, 0.03], [0.885, 0.022], [0.2, 0.02], [0.245, 0.016], [0.06, 0.018]]:
		var yn: float = b[0]
		var rr := outer_r(yn) * r
		var hh: float = b[1] * H
		var sec := PackedVector2Array([Vector2(-0.01, -hh / 2), Vector2(0.025 * r, -hh / 2), Vector2(0.025 * r, hh / 2), Vector2(-0.01, hh / 2)])
		dd.ring("b", t * T(Vector3(0, yn * H, 0)), rr, sec, sides, 0.0, 360.0)
	# a band of raised medallions between the shoulder mouldings and the waist (the concept's ornament)
	if d:
		var n := 8
		for i in n:
			var a := TAU * (i + 0.5) / n
			var yn := 0.74
			var rr := outer_r(yn) * r
			var dir := Vector3(cos(a), 0, sin(a))
			var bt := Transform3D(Basis.looking_at(dir, Vector3.UP), dir * (rr + 0.005) + Vector3(0, yn * H, 0))
			d.ring("b", t * bt * T(Vector3.ZERO, Vector3(90, 0, 0)), 0.085 * r, PackedVector2Array([Vector2(-0.025 * r, 0), Vector2(0.025 * r, 0), Vector2(0.025 * r, 0.025 * r), Vector2(-0.025 * r, 0.025 * r)]), 12)
	# crown boss and canon loops
	var cb := PackedVector2Array([Vector2(0.3 * r, 0.99 * H), Vector2(0.3 * r, 1.0 * H), Vector2(0.24 * r, 1.04 * H), Vector2(0.2 * r, CROWN * H), Vector2(0.0, CROWN * H)])
	m.lathe("b", t, cb, 12, false)
	var lr := 0.13 * r
	for k in 2:
		m.ring("b", t * T(Vector3(0, CROWN * H + lr * 0.55, 0), Vector3(90, 90 * k, 0)), lr, RelicMesh.ngon(0.04 * r + 0.01, 6), 12)


static func outer_r(yn: float) -> float:
	for i in OUTER.size() - 1:
		var a: Vector2 = OUTER[i]
		var b: Vector2 = OUTER[i + 1]
		if yn >= a.y and yn <= b.y and b.y > a.y:
			return lerpf(a.x, b.x, (yn - a.y) / (b.y - a.y))
	return 0.7


## Top of the canon loops above the lip, m.
func crown_top() -> float:
	return CROWN * height + 0.13 * R() * 1.6


func _clapper_mesh(lip_y: float) -> void:
	## The clapper, hanging from the crown inside; a child of the pivot so it can lag the swing.
	var H := height
	var r := R()
	_clapper = Node3D.new()
	_clapper.name = "Clapper"
	_clapper.position = Vector3(0, lip_y + 0.94 * H, 0)
	add_node(_clapper, _pivot)
	var c := new_mesh()
	var L := 0.82 * H
	c.lathe("c", Transform3D.IDENTITY, PackedVector2Array([Vector2(0.03 * r + 0.02, 0.0), Vector2(0.03 * r + 0.02, -L + 0.2 * r),
		Vector2(0.1 * r, -L + 0.12 * r), Vector2(0.12 * r, -L), Vector2(0.09 * r, -L - 0.08 * r), Vector2(0.03 * r, -L - 0.14 * r), Vector2(0.0, -L - 0.15 * r)]), 10, true, false)
	add_mesh(c, {"c": "iron"}, _clapper, "Mesh", true, true)


# ---------------------------------------------------------------- mounts

func _beam(m: RelicMesh, key: String, p0: Vector3, p1: Vector3, w: float, d := -1.0) -> Transform3D:
	## A square-section beam from p0 to p1 (w across, d deep); returns its transform (for a collider).
	var dir := (p1 - p0)
	var L := dir.length()
	var y := dir / L
	var x := Vector3.FORWARD.cross(y) if absf(y.dot(Vector3.FORWARD)) < 0.95 else Vector3.RIGHT.cross(y)
	x = x.normalized()
	var z := x.cross(y).normalized()
	var t := Transform3D(Basis(x, y, z), (p0 + p1) * 0.5)
	m.box(key, t, Vector3(w, L, d if d > 0 else w))
	return t


func _build_frame() -> void:
	var H := height
	var r := R()
	var hs := 0.32 * r + 0.1                      # headstock height
	var axle_y := clearance + CROWN * H + hs * 0.5
	var lw := 0.2 + 0.08 * H                      # leg timber
	var xf := r + 0.5 + lw * 0.5                  # A-frame planes
	var spread := axle_y * 0.42
	var m := new_mesh()
	var d := new_mesh()
	var cols := []
	for sg in [-1.0, 1.0]:
		var x: float = sg * xf
		var apex := Vector3(x, axle_y + 0.25, 0)
		for sz in [-1.0, 1.0]:
			var foot := Vector3(x, 0.45, sz * spread)
			var top := apex + Vector3(0, 0.1, sz * lw * 0.3)
			cols.append([_beam(m, "t", foot, top, lw), foot.distance_to(top)])
		# cross tie and a sill on the footing
		var ty := axle_y * 0.32
		var tz := spread * (1.0 - (ty - 0.45) / (axle_y - 0.2))
		m.box("t", T(Vector3(x, ty, 0)), Vector3(lw * 0.8, lw * 0.8, 2 * tz + lw * 1.6))
		m.box("t", T(Vector3(x, 0.55, 0)), Vector3(lw * 1.1, lw * 0.6, 2 * spread + lw * 2.2))
		# stone footing, sunk
		var g := minf(ground_at(Vector3(x, 0, -spread)), ground_at(Vector3(x, 0, spread)))
		var fb := g - 0.6
		var fsz := Vector3(lw + 0.9, 0.85 - fb, 2 * spread + lw * 2.2 + 0.9)
		m.box("f", T(Vector3(x, (0.42 + fb) * 0.5, 0)), Vector3(fsz.x, 0.42 - fb, fsz.z))
		col_box(T(Vector3(x, (0.42 + fb) * 0.5, 0)), Vector3(fsz.x, 0.42 - fb, fsz.z))
		# iron bearing block on the apex, and a knee brace each side
		d.box("i", T(Vector3(x, axle_y, 0)), Vector3(lw * 1.15, 0.22 + 0.04 * H, lw * 1.3))
		# a brace from the apex up under the ridge beam
		_beam(d, "t", Vector3(x - sg * lw * 0.3, axle_y + 0.25, 0), Vector3(x - sg * (lw + 0.8), axle_y + 0.45 + lw * 0.1, 0), lw * 0.55)
	# the ridge beam over the bell, and its bolts
	var ry := axle_y + 0.45 + lw * 0.5
	m.box("t", T(Vector3(0, ry, 0)), Vector3(2 * xf + lw * 2.0, lw * 1.1, lw * 1.1))
	for sg in [-1.0, 1.0]:
		d.box("i", T(Vector3(sg * xf, ry, 0)), Vector3(lw * 1.2, lw * 0.25, lw * 1.25))
	for c in cols:
		col_box(c[0], Vector3(lw, c[1], lw))
	add_mesh(m, {"t": trim, "f": footing, "i": "iron"})
	add_mesh(d, {"t": trim, "i": "iron"}, null, "Detail", true)
	# --- the swinging part: headstock, axle, straps, bell, clapper
	_pivot = Node3D.new()
	_pivot.name = "Pivot"
	_pivot.position = Vector3(0, axle_y, 0)
	add_node(_pivot)
	var lip_y := -(hs * 0.5 + CROWN * H)
	var b := new_mesh()
	var bd := new_mesh()
	bell_shell(b, T(Vector3(0, lip_y, 0)), bd)
	var k := new_mesh()
	k.box("t", Transform3D.IDENTITY, Vector3(2 * r * 0.78, hs, hs * 1.15))
	k.lathe("i", T(Vector3.ZERO, Vector3(0, 0, 90)), PackedVector2Array([Vector2(0.07 + 0.02 * H, -xf), Vector2(0.07 + 0.02 * H, xf)]), 10, true, false)
	for sx in [-1.0, 1.0]:
		for sz in [-1.0, 1.0]:
			k.box("i", T(Vector3(sx * 0.22 * r, -0.1, sz * (hs * 0.6 + 0.02))), Vector3(0.12 + 0.02 * H, hs + 0.35, 0.05))
	add_mesh(b, {"b": bell_mat()}, _pivot, "Bell", false, true)
	add_mesh(bd, {"b": bell_mat()}, _pivot, "BellDetail", true, true)
	add_mesh(k, {"t": trim, "i": "iron"}, _pivot, "Headstock", false, true)
	_clapper_mesh(lip_y)
	col_cyl(T(Vector3(0, clearance + H * 0.5, 0)), r * 0.85, H)
	_period = TAU * sqrt((CROWN * H * 0.55 + hs * 0.5) / 9.8) * 1.15


func _build_chain() -> void:
	var H := height
	var r := R()
	_pivot = Node3D.new()
	_pivot.name = "Pivot"
	_pivot.position = anchor
	add_node(_pivot)
	var top := -drop                               # crown boss top below the anchor
	var lip_y := top - CROWN * H
	var b := new_mesh()
	var bd := new_mesh()
	bell_shell(b, T(Vector3(0, lip_y, 0)), bd)
	add_mesh(b, {"b": bell_mat()}, _pivot, "Bell", false, true)
	add_mesh(bd, {"b": bell_mat()}, _pivot, "BellDetail", true, true)
	# the chain: links near, a twisted bar far
	var link := link_size(r)
	var ch := new_mesh()
	var far := new_mesh()
	var pts := PackedVector3Array([Vector3(0, top + 0.13 * r * 1.1 + link * 0.3, 0), Vector3(0, -link * 0.3, 0)])
	chain_links(ch, "i", pts, link)
	far.tube("i", pts, link * 0.16, 5)
	# an eye at the anchor
	ch.ring("i", T(Vector3(0, 0, 0), Vector3(90, 0, 0)), link * 0.4, RelicMesh.ngon(link * 0.1, 6), 12)
	var mi := add_mesh(ch, {"i": "iron"}, _pivot, "Chain", true, true)
	var fm := add_mesh(far, {"i": "iron"}, _pivot, "ChainFar", false, true)
	if fm and detail_range > 0.0:
		fm.visibility_range_begin = detail_range
		fm.visibility_range_begin_margin = 15.0
		fm.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	elif fm:
		fm.visible = false
	_clapper_mesh(lip_y)
	var bc := anchor + Vector3(0, lip_y + H * 0.5, 0)
	col_cyl(T(bc), r * 0.85, H)
	_period = TAU * sqrt((drop + H * 0.6) / 9.8)


func _build_fallen() -> void:
	var H := height
	var r := R()
	# lying on its side, mouth toward +X and tipped up a little, sunk to about a third of its waist
	# (crown toward -X)
	var t := T(Vector3(0, r * 0.22, 0), Vector3(0, 0, 100)) * T(Vector3(0, -H * 0.5, 0))
	var b := new_mesh()
	var bd := new_mesh()
	bell_shell(b, t, bd)
	add_mesh(b, {"b": bell_mat(false)})
	add_mesh(bd, {"b": bell_mat(false)}, null, "BellDetail", true)
	# the crack: a dark zigzag up from the lip on the upper side
	var cr := new_mesh()
	var pts := PackedVector3Array()
	var a0 := deg_to_rad(-100.0)
	var n := 14
	for i in n + 1:
		var yn := 0.62 * i / n
		var a := a0 + sin(i * 2.3) * 0.05 + rng.randf_range(-0.03, 0.03)
		var rr := outer_r(yn) * r + 0.006
		pts.append(t * Vector3(cos(a) * rr, yn * H, sin(a) * rr))
	cr.tube("k", pts, 0.012 + 0.006 * H, 4)
	var crack := StandardMaterial3D.new()
	crack.albedo_color = Color(0.03, 0.035, 0.03)
	crack.roughness = 1.0
	add_mesh(cr, {"k": crack}, null, "Crack", true)
	col_cyl(T(Vector3(0, r * 0.22, 0), Vector3(0, 0, 100)), r * 0.8, H)
	# the broken frame beside it: a footing with a snapped leg stump, two legs and the headstock down
	var m := new_mesh()
	var lw := 0.2 + 0.08 * H
	var fx := -r * 0.6
	var fz := -r - 1.6
	var g := ground_at(Vector3(fx, 0, fz))
	m.box("f", T(Vector3(fx, g - 0.1, fz), Vector3(0, 8, 2)), Vector3(lw + 0.9, 0.9, 3.6 + H * 0.4))
	col_box(T(Vector3(fx, g - 0.1, fz), Vector3(0, 8, 2)), Vector3(lw + 0.9, 0.9, 3.6 + H * 0.4))
	_beam(m, "t", Vector3(fx, g + 0.3, fz - 0.8), Vector3(fx + 0.1, g + 1.5, fz - 0.55), lw)
	m.box("t", T(Vector3(fx + 0.12, g + 1.62, fz - 0.5), Vector3(20, 10, 30)), Vector3(lw * 0.9, 0.3, lw * 0.8))
	var legs := [[Vector3(-H * 0.8, 0, fz + 0.5), 24.0, 5.0], [Vector3(H * 0.3, 0, fz - 1.4), -12.0, -3.0]]
	for L in legs:
		var p: Vector3 = L[0]
		p.y = ground_at(p) + lw * 0.3
		var len := clearance + CROWN * H + 0.6
		var lt := T(p, Vector3(L[2], L[1], 90))
		m.box("t", lt, Vector3(lw, len, lw))
		col_box(lt, Vector3(lw, len, lw))
	var hp := Vector3(H * 1.4, 0, r * 0.4 + 1.8)
	hp.y = ground_at(hp) + 0.25
	var ht := T(hp, Vector3(4, 70, 8))
	m.box("t", ht, Vector3(2 * r * 0.78, 0.32 * r + 0.1, (0.32 * r + 0.1) * 1.15))
	m.lathe("i", ht * T(Vector3.ZERO, Vector3(0, 0, 90)), PackedVector2Array([Vector2(0.07 + 0.02 * H, -r * 0.9 - 0.4), Vector2(0.07 + 0.02 * H, r * 0.9 + 0.4)]), 10, true, false)
	col_box(ht, Vector3(2 * r * 0.78, 0.32 * r + 0.1, (0.32 * r + 0.1) * 1.15))
	add_mesh(m, {"t": trim, "f": footing, "i": "iron"}, null, "Frame")
	_period = 1.0


# ---------------------------------------------------------------- chains (shared with RelicBellSpan)

static func link_size(bell_r: float) -> float:
	## Outer length of a chain link for a bell of lip radius bell_r.
	return 0.22 * bell_r + 0.17


static func chain_links(m: RelicMesh, key: String, poly: PackedVector3Array, L: float, alt := 0) -> void:
	## Oval links of outer length L along polyline `poly`, alternating planes; pitch = the inner length.
	var r := L * 0.085                   # wire radius
	var R0 := L * 0.2                    # end radius to wire centre
	var s := L * 0.5 - R0 - r            # half straight
	var pitch := 2.0 * (s + R0 - r) + r * 0.6
	var total := 0.0
	var segs := []
	for i in poly.size() - 1:
		var sl := poly[i].distance_to(poly[i + 1])
		segs.append(sl)
		total += sl
	var n := maxi(1, int(round(total / pitch)))
	var step := total / n
	var sec := RelicMesh.ngon(r, 5)
	for k in n:
		var dist := (k + 0.5) * step
		var i := 0
		while i < segs.size() - 1 and dist > segs[i]:
			dist -= segs[i]
			i += 1
		var p := poly[i].lerp(poly[i + 1], clampf(dist / segs[i], 0.0, 1.0))
		var d := (poly[i + 1] - poly[i]).normalized()
		var u := d.cross(Vector3.UP) if absf(d.dot(Vector3.UP)) < 0.9 else d.cross(Vector3.RIGHT)
		u = u.normalized()
		var v := d.cross(u).normalized()
		var q := u if (k + alt) % 2 == 0 else v
		var ax := d.cross(q).normalized()
		var bt := Transform3D(Basis(d, ax, q), p)          # local X along the chain, ring axis = local Y
		m.ring(key, bt * T(Vector3(s, 0, 0)), R0, sec, 10, -90.0, 90.0)
		m.ring(key, bt * T(Vector3(-s, 0, 0)), R0, sec, 10, 90.0, 270.0)
		for sz in [-1.0, 1.0]:
			m.tube(key, PackedVector3Array([bt * Vector3(-s, 0, sz * R0), bt * Vector3(s, 0, sz * R0)]), r, 5)


# ---------------------------------------------------------------- swing and ring

func _apply_swing() -> void:
	if is_instance_valid(_pivot):
		_pivot.rotation_degrees.x = swing
	if is_instance_valid(_clapper):
		# the clapper hangs nearly plumb while the bell swings, so it strikes the side
		_clapper.rotation_degrees.x = clampf(-swing * 0.85, -28.0, 28.0)


## Swing and toll. strength 1 = a full ring; the swing decays over ring_seconds.
func ring(strength := 1.0) -> void:
	if _tween:
		_tween.kill()
	if mount == 2:
		_toll(0.55, -8.0)
		return
	var L := (drop + height * 0.6) if mount == 1 else height * 0.7
	_amp = strength * (16.0 if mount == 0 else rad_to_deg(atan(0.9 * R() / L)))
	_strokes = 0
	_tween = create_tween()
	_tween.tween_method(_ring_at, 0.0, ring_seconds, ring_seconds)
	_tween.tween_callback(func(): swing = 0.0)


func _ring_at(t: float) -> void:
	var tau := ring_seconds * 0.28
	var env := exp(-t / tau) * minf(1.0, t / (_period * 0.25))
	swing = _amp * env * sin(TAU * t / _period)
	# a stroke at each extreme of the swing while it is strong
	var k := int(floor(t / (_period * 0.5) + 0.5))
	if k > _strokes and env > 0.4:
		_strokes = k
		_toll(1.0, 20.0 * log(env) / log(10.0))


func _toll(pitch_mul: float, db: float) -> void:
	if sound == null:
		return
	var p := AudioStreamPlayer3D.new()
	p.stream = sound
	p.pitch_scale = clampf(1.45 / height, 0.3, 2.0) * pitch * pitch_mul
	p.volume_db = volume_db + db
	p.unit_size = 10.0 + 6.0 * height
	p.max_distance = 900.0
	if is_instance_valid(_pivot):
		p.position = _pivot.position + Vector3(0, -crown_top() * 0.5 - (drop if mount == 1 else 0.0), 0)
	add_child(p)
	p.play()
	p.finished.connect(p.queue_free)
