@tool
class_name RelicBellSpan
extends Relic
## A row of great bells hung from a sagging iron chain stretched between two fixings (docs/recipes/relics.md):
## across a canyon gap between two wall brackets, or over a path between two stone pylons (`posts`).
##   a, b      the chain's ends (local; the origin is wherever you like, usually the ground between them)
##   sag       how far the chain's middle hangs below the straight line (m); 0 = span x 0.07
##   count     bells; sizes graded from `small` to `big` (bell heights, m): `grading` middle = the big one
##             in the middle (symmetrical), rising = small at a to big at b
##   drop      chain from the main chain down to each bell's crown (m); `drop_step` adds this per size rank
##   posts     stone pylons (`post_stuff`) standing on the ground under a and b, the chain over their
##             capitals; off, iron wall plates are drawn at a and b (fix them to a cliff face)
##   swing / ring(i) / ring_all()   each bell is a RelicBell (mount chain): bells()[i].swing, ring(i)
## Links near (detail_range), a twisted bar beyond. Collision: posts only (the bells are overhead).

@export var a := Vector3(-9, 9, 0):
	set(v): a = v; _queue()
@export var b := Vector3(9, 9, 0):
	set(v): b = v; _queue()
@export var sag := 0.0:
	set(v): sag = v; _queue()
@export_range(1, 12) var count := 5:
	set(v): count = v; _queue()
@export var big := 2.4:
	set(v): big = v; _queue()
@export var small := 1.3:
	set(v): small = v; _queue()
@export_enum("middle", "rising") var grading := 0:
	set(v): grading = v; _queue()
@export var drop := 0.9:
	set(v): drop = v; _queue()
@export var drop_step := 0.0:
	set(v): drop_step = v; _queue()
@export var stuff := "bronze":
	set(v): stuff = v; _queue()
@export var posts := false:
	set(v): posts = v; _queue()
@export var post_stuff := "stone":
	set(v): post_stuff = v; _queue()
@export var sound: AudioStream = preload("res://assets/shared/audio/sfx/ev_bell_strike.ogg")
@export var stagger := 0.35               ## ring_all(): seconds between bells

var _bells: Array[RelicBell] = []


func _sag() -> float:
	return sag if sag > 0.0 else a.distance_to(b) * 0.07


func point(u: float) -> Vector3:
	## The main chain at u (0 = a .. 1 = b).
	return a.lerp(b, u) + Vector3(0, -4.0 * _sag() * u * (1.0 - u), 0)


func size_of(i: int) -> float:
	if count <= 1:
		return big
	var f: float
	if grading == 0:
		f = 1.0 - absf((i - (count - 1) * 0.5) / ((count - 1) * 0.5))
	else:
		f = float(i) / (count - 1)
	return lerpf(small, big, f)


func _build() -> void:
	_bells.clear()
	var link := RelicBell.link_size(big * 0.625)
	var m := new_mesh()
	var far := new_mesh()
	var pts := RelicMesh.catenary(a, b, _sag(), 28)
	RelicBell.chain_links(m, "i", pts, link)
	far.tube("i", pts, link * 0.17, 5)
	# fixings: an iron plate (with bolts) facing along the chain at each end
	for e in 2:
		var p := a if e == 0 else b
		var q := b if e == 0 else a
		var out := Vector3(p.x - q.x, 0, p.z - q.z).normalized()
		var bas := Basis.looking_at(-out, Vector3.UP)          # -Z faces the span
		var plate := Transform3D(bas, p + out * (link * 0.45))
		m.box("i", plate, Vector3(link * 2.2, link * 2.6, link * 0.25))
		for bx in [-1.0, 1.0]:
			for by in [-1.0, 1.0]:
				m.box("i", plate * T(Vector3(bx * link * 0.75, by * link * 0.95, -link * 0.15)), Vector3(link * 0.3, link * 0.3, link * 0.12))
		m.ring("i", plate * T(Vector3(0, 0, -link * 0.3), Vector3(0, 0, 90)), link * 0.32, RelicMesh.ngon(link * 0.09, 5), 10)
		if posts:
			_post(m, p + out * (link * 0.45), out)
	add_mesh(m, {"i": "iron", "s": post_stuff}, null, "Chain")
	var fm := add_mesh(far, {"i": "iron"}, null, "ChainFar")
	# the links are many small faces: hide them far away, where the bar stands in
	if fm and detail_range > 0.0:
		fm.visibility_range_begin = detail_range
		fm.visibility_range_begin_margin = 15.0
		fm.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	elif fm:
		fm.visible = false
	# the bells
	for i in count:
		var u := (i + 1.0) / (count + 1.0)
		var hb := size_of(i)
		var bell := RelicBell.new()
		bell.name = "Bell%d" % i
		bell.mount = 1
		bell.height = hb
		bell.anchor = Vector3.ZERO
		var rank := 0.0 if big <= small else (hb - small) / (big - small)
		bell.drop = drop + drop_step * rank * (count - 1)
		bell.stuff = stuff
		bell.age = age
		bell.cover = cover
		bell.cover_amount = cover_amount
		bell.seed = seed * 31 + i
		bell.collide = false
		bell.detail_range = detail_range
		bell.sound = sound
		bell.position = point(u)
		add_node(bell)
		_bells.append(bell)


func _post(m: RelicMesh, top: Vector3, out: Vector3) -> void:
	## A battered stone pylon under a chain end: base, shaft, capital the chain passes over.
	var w := 1.5
	var c := top + out * (w * 0.5 - 0.1)
	var g := ground_at(Vector3(c.x, 0, c.z))
	var y0 := g - 0.8
	var y1 := top.y + 0.9
	var bas := Basis.looking_at(-out, Vector3.UP)
	var t := Transform3D(bas, Vector3(c.x, 0, c.z))
	m.box("s", t * T(Vector3(0, (y0 + g + 1.2) * 0.5, 0)), Vector3(w + 0.8, g + 1.2 - y0, w + 0.8))
	m.loft("s", t, RelicMesh.rect(w, w), RelicMesh.rect(w * 0.78, w * 0.78), g + 1.2, y1 - 0.6)
	m.box("s", t * T(Vector3(0, y1 - 0.45, 0)), Vector3(w * 1.05, 0.3, w * 1.05))
	m.box("s", t * T(Vector3(0, y1 - 0.1, 0)), Vector3(w * 1.25, 0.45, w * 1.25))
	m.box("s", t * T(Vector3(0, y1 + 0.35, 0)), Vector3(w * 0.7, 0.5, w * 0.7))
	col_box(t * T(Vector3(0, (y0 + y1) * 0.5, 0)), Vector3(w + 0.2, y1 - y0, w + 0.2))


func bells() -> Array[RelicBell]:
	return _bells


func ring(i: int, strength := 1.0) -> void:
	if i >= 0 and i < _bells.size() and is_instance_valid(_bells[i]):
		_bells[i].ring(strength)


## Ring every bell, `stagger` s apart, from a to b.
func ring_all(strength := 1.0) -> void:
	for i in _bells.size():
		get_tree().create_timer(stagger * i).timeout.connect(ring.bind(i, strength))
