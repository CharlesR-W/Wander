@tool
class_name RelicAqueduct
extends Relic
## An aqueduct (docs/recipes/relics.md): a water channel carried on round arches along a polyline, the long
## work of engineering that brought water off a ridge to somewhere. Origin anywhere; `points` are local.
##   points        the channel's course, source first (water flows toward the last point). Each point's y is
##                 the top of the channel walls there; give it a gentle fall (0.5-3 m per 100 m reads right).
##   follow_ground piers reach down to the Terrain (`ground_at`); off, they stand on local y = 0.
##   span          pier centre to centre (m), fitted so a whole number of bays fills the course.
##   width / pier  the arcade's thickness across, and a pier's thickness along the course.
##   tier_below    where the arcade is tall, a lower tier of arches carries a deck this far below the top
##                 (Pont du Gard); 0 = one tier however tall. Bays too low for an arch are a solid wall.
##   fallen_spans  bay indices (0 = the bay from the first pier) whose arches and channel are gone: two pier
##                 stumps with broken arch springers, a rubble heap, the channel broken off either side.
##   water         a dark still strip in the channel from the source to the first fallen span (or the end);
##   falls         where that water runs out (a break, or the `spout` at the end), it pours down
##                 (assets/shared/prefabs/water/water_fall.tscn, `drop` found).
##   spout         a projecting stone spout at the end instead of a plain end wall.
## Look: piers on plinths with impost bands, a voussoir ring on every arch, a cornice under the channel,
## coping on its walls (voussoirs and coping are `Detail`, hidden beyond `detail_range`). Meshes are chunked
## every 4 bays. About 3.5k triangles per 100 m of one tier, 6k of two. Collision: piers, wall bays and the
## biggest rubble blocks (the channel is not walkable).

@export var stuff := "stone":
	set(v): stuff = v; _queue()
@export var points := PackedVector3Array([Vector3(0, 14, 0), Vector3(72, 13.4, 0)]):
	set(v): points = v; _queue()
@export var follow_ground := true:
	set(v): follow_ground = v; _queue()
@export var span := 9.0:
	set(v): span = maxf(v, 3.0); _queue()
@export var width := 3.4:
	set(v): width = maxf(v, 1.6); _queue()
@export var pier := 2.2:
	set(v): pier = v; _queue()
@export var tier_below := 9.0:
	set(v): tier_below = v; _queue()
@export var fallen_spans := PackedInt32Array():
	set(v): fallen_spans = v; _queue()
@export var water := true:
	set(v): water = v; _queue()
@export var falls := true:
	set(v): falls = v; _queue()
@export var spout := true:
	set(v): spout = v; _queue()
@export var sink := 1.5:                   ## how far footings go below the ground
	set(v): sink = v; _queue()

const FALL := preload("res://assets/shared/prefabs/water/water_fall.tscn")
const SEG := 16                 # arch segments (half circle)
const BODY := 1.5               # top of walls -> underside of the channel body (= top of piers/spandrels)
const FLOOR := 0.9              # top of walls -> channel floor
const WALL := 0.5               # channel wall thickness
const CORNICE := 0.45
const OVER_CROWN := 0.6         # stone between the arch crown and the cornice
const DECK := 0.5               # lower tier deck band

static var _water_mat: StandardMaterial3D

var _cum := PackedFloat32Array()


static func water_material() -> StandardMaterial3D:
	if _water_mat == null:
		_water_mat = StandardMaterial3D.new()
		_water_mat.albedo_color = Color(0.035, 0.05, 0.055)
		_water_mat.roughness = 0.06
		_water_mat.metallic_specular = 0.7
	return _water_mat


func _prep() -> void:
	_cum = PackedFloat32Array([0.0])
	for i in range(1, points.size()):
		var a := points[i - 1]; var b := points[i]
		_cum.append(_cum[i - 1] + Vector2(b.x - a.x, b.z - a.z).length())


func _at(s: float) -> Vector3:
	for i in range(1, points.size()):
		if s <= _cum[i] or i == points.size() - 1:
			var l := maxf(_cum[i] - _cum[i - 1], 1e-4)
			return points[i - 1].lerp(points[i], clampf((s - _cum[i - 1]) / l, 0.0, 1.0))
	return points[0]


func _ground(p: Vector3) -> float:
	return ground_at(Vector3(p.x, 0, p.z)) if follow_ground else 0.0


## A quad whose facing is fixed by `hint` (any vector roughly along the wanted normal).
static func face(m: RelicMesh, key: String, a: Vector3, b: Vector3, c: Vector3, d: Vector3, hint: Vector3) -> void:
	if (b - a).cross(c - a).dot(hint) < 0.0:
		m.quad(key, a, d, c, b)
	else:
		m.quad(key, a, b, c, d)


## The wall over an arch in frame `t` (x along, y up, z across; y = 0 at the channel top): vertical strips
## from the intrados (radius r round (0, ys)) up to `top`, for segments k0..k1 of SEG. `tops` (per vertex)
## makes a broken stub with an exposed top and an end face.
func spandrel(m: RelicMesh, t: Transform3D, r: float, ys: float, top: float, hw: float, k0 := 0, k1 := SEG, tops := PackedFloat32Array()) -> void:
	var X := t.basis.x; var Y := t.basis.y; var Z := t.basis.z
	var broken := tops.size() > 0
	for k in range(k0, k1):
		var a0 := PI - PI * k / SEG
		var a1 := PI - PI * (k + 1) / SEG
		var x0 := r * cos(a0); var y0 := ys + r * sin(a0)
		var x1 := r * cos(a1); var y1 := ys + r * sin(a1)
		var t0 := tops[k - k0] if broken else top
		var t1 := tops[k - k0 + 1] if broken else top
		for sg in [-1.0, 1.0]:
			face(m, "s", t * Vector3(x0, y0, sg * hw), t * Vector3(x1, y1, sg * hw), t * Vector3(x1, t1, sg * hw), t * Vector3(x0, t0, sg * hw), Z * sg)
		var am := (a0 + a1) / 2
		face(m, "s", t * Vector3(x0, y0, hw), t * Vector3(x1, y1, hw), t * Vector3(x1, y1, -hw), t * Vector3(x0, y0, -hw), -(X * cos(am) + Y * sin(am)))
		if broken:
			face(m, "s", t * Vector3(x0, t0, hw), t * Vector3(x1, t1, hw), t * Vector3(x1, t1, -hw), t * Vector3(x0, t0, -hw), Y)
	if broken:
		# the broken end face
		var ke := k1 if k0 == 0 else k0
		var ae := PI - PI * ke / SEG
		var xe := r * cos(ae); var ye := ys + r * sin(ae)
		var te := tops[tops.size() - 1] if k0 == 0 else tops[0]
		face(m, "s", t * Vector3(xe, ye, hw), t * Vector3(xe, te, hw), t * Vector3(xe, te, -hw), t * Vector3(xe, ye, -hw), X * (1.0 if k0 == 0 else -1.0))


## Voussoirs: a ring of slightly proud blocks round the arch (keystone bigger), for segments of the
## arch between angles a_from..a_to (radians, pi = left springing).
func voussoirs(d: RelicMesh, t: Transform3D, r: float, ys: float, w: float, a_from := PI, a_to := 0.0) -> void:
	var n := 11 if r > 2.0 else 9
	var depth := clampf(r * 0.2, 0.5, 0.85)
	for k in n:
		var a := PI - PI * (k + 0.5) / n
		if a > a_from + 0.01 or a < a_to - 0.01:
			continue
		var key_ := k == n / 2
		var dd := depth * (1.2 if key_ else 1.0)
		var c := Vector3(cos(a) * (r + dd / 2), ys + sin(a) * (r + dd / 2), 0)
		var tw := PI * (r + depth / 2) / n * 0.93
		d.box("s", t * T(c, Vector3(0, 0, rad_to_deg(a) - 90.0)), Vector3(tw, dd, w + (0.26 if key_ else 0.14)))


func _build() -> void:
	if points.size() < 2:
		return
	_prep()
	var L := _cum[_cum.size() - 1]
	if L < 1.0:
		return
	var N := maxi(1, int(round(L / span)))
	var sp := L / N
	var P := minf(pier, sp * 0.6)
	var r := (sp - P) / 2.0
	var P2 := P + 0.8
	var W := width
	var W2 := W + 0.8
	var r2 := (sp - P2) / 2.0
	# piers: position (y = channel top), ground
	var pp: Array[Vector3] = []
	var pg: Array[float] = []
	for i in N + 1:
		var p := _at(i * sp)
		pp.append(p)
		pg.append(_ground(p))
	# bays: kind 0 wall, 1 arch, 2 two tiers; fallen flag
	var kind: Array[int] = []
	var fallen: Array[bool] = []
	for j in N:
		var top := (pp[j].y + pp[j + 1].y) / 2
		var ys := top - BODY - CORNICE - OVER_CROWN - r
		var gmax := maxf(pg[j], pg[j + 1])
		var k := 1
		if ys + r * 0.55 < gmax:
			k = 0
		elif tier_below > 0.0 and (top - tier_below - DECK - 0.5 - r2) - gmax > 2.0:
			k = 2
		kind.append(k)
		fallen.append(j in fallen_spans and k > 0)
	var first_break := N
	for j in N:
		if fallen[j]:
			first_break = j
			break
	# meshes, chunked every 4 bays
	var chunks := []
	for c in int(ceil((N + 1) / 4.0)):
		chunks.append([new_mesh(), new_mesh(), new_mesh(), new_mesh()])   # main, detail, water, rubble
	var dirs: Array[Vector3] = []
	for j in N:
		var c := pp[j + 1] - pp[j]
		dirs.append(Vector3(c.x, 0, c.z).normalized())
	# --- piers
	for i in N + 1:
		var ch: Array = chunks[mini(i, N - 1) / 4] if N > 0 else chunks[0]
		var m: RelicMesh = ch[0]
		var dd: RelicMesh = ch[1]
		var dv: Vector3 = (dirs[maxi(i - 1, 0)] + dirs[mini(i, N - 1)]).normalized()
		var n := dv.cross(Vector3.UP).normalized()
		var foot := pg[i] - sink
		var top := pp[i].y
		var pt := Transform3D(Basis(dv, Vector3.UP, n), Vector3(pp[i].x, 0, pp[i].z))
		var low := (i > 0 and kind[i - 1] == 2) or (i < N and kind[i] == 2)
		var walls := (i == 0 or kind[i - 1] == 0) and (i == N or kind[i] == 0)
		var ptop := top - BODY
		m.box("s", pt * T(Vector3(0, (foot + ptop) / 2, 0)), Vector3(P, ptop - foot, W))
		col_box(pt * T(Vector3(0, (foot + ptop) / 2, 0)), Vector3(P, ptop - foot, W))
		if i == N:
			# the end pier is an abutment: thicker, so the line finishes rather than stops
			m.box("s", pt * T(Vector3(0.3, (foot + ptop) / 2, 0)), Vector3(P + 0.6, ptop - foot, W + 0.3))
		if i == 0:
			# the intake on the ridge, where the channel leaves the hill
			m.box("s", pt * T(Vector3(-0.3, (foot + top + 0.5) / 2, 0)), Vector3(P + 0.6, top + 0.5 - foot, W + 1.0))
			m.box("s", pt * T(Vector3(-0.3, top + 0.6, 0)), Vector3(P + 1.0, 0.2, W + 1.4))
			col_box(pt * T(Vector3(-0.3, (foot + top + 0.5) / 2, 0)), Vector3(P + 0.6, top + 0.5 - foot, W + 1.0))
		if walls:
			continue
		# plinth
		var ph := 0.9 if not low else 1.3
		var pw := (P2 if low else P) + 0.6
		m.box("s", pt * T(Vector3(0, (foot + pg[i] + ph) / 2, 0)), Vector3(pw, pg[i] + ph - foot, (W2 if low else W) + 0.6))
		if low:
			var yd := top - tier_below
			m.box("s", pt * T(Vector3(0, (foot + yd) / 2, 0)), Vector3(P2, yd - foot, W2))
			col_box(pt * T(Vector3(0, (foot + yd) / 2, 0)), Vector3(P2, yd - foot, W2))
			var ys2 := yd - DECK - 0.5 - r2
			if ys2 > pg[i] + ph + 0.4:
				m.box("s", pt * T(Vector3(0, ys2 - 0.17, 0)), Vector3(P2 + 0.3, 0.35, W2 + 0.3))
		var ys := top - BODY - CORNICE - OVER_CROWN - r
		if ys > pg[i] + ph + 0.4 and (not low or ys > top - tier_below + 0.5):
			m.box("s", pt * T(Vector3(0, ys - 0.17, 0)), Vector3(P + 0.3, 0.35, W + 0.3))
			dd.box("s", pt * T(Vector3(0, ys - 0.42, 0)), Vector3(P + 0.14, 0.15, W + 0.14))
	# --- bays
	var hw := W / 2
	for j in N:
		var ch: Array = chunks[j / 4]
		var m: RelicMesh = ch[0]
		var dd: RelicMesh = ch[1]
		var wm: RelicMesh = ch[2]
		var rm: RelicMesh = ch[3]
		var a := pp[j]; var b := pp[j + 1]
		var h := Vector2(b.x - a.x, b.z - a.z).length()
		var dv := dirs[j]
		var n := dv.cross(Vector3.UP).normalized()
		var g := (b.y - a.y) / maxf(h, 1e-3)
		var mid := (a + b) / 2
		var t := Transform3D(Basis(Vector3(dv.x, g, dv.z), Vector3.UP, n), mid)
		var ys := -BODY - CORNICE - OVER_CROWN - r
		var yd := -tier_below
		var ys2 := yd - DECK - 0.5 - r2
		if fallen[j]:
			_fallen_bay(m, dd, rm, t, mid, h, r, ys, r2, ys2, kind[j] == 2, W, W2, dv, n)
			continue
		# reach over a pier next to a break, so the channel ends broken there rather than at its centre
		var ext0 := P / 2 + 0.25 if j > 0 and fallen[j - 1] else 0.0
		var ext1 := P / 2 + 0.25 if j < N - 1 and fallen[j + 1] else 0.0
		if j == N - 1:
			ext1 = P / 2 + 0.1
		if j == 0:
			ext0 = 0.0
		var x0 := -h / 2 - ext0
		var x1 := h / 2 + ext1
		var xl := x1 - x0
		var xc := (x0 + x1) / 2
		if kind[j] == 0:
			var gmin := minf(pg[j], pg[j + 1]) - sink - mid.y
			m.box("s", t * T(Vector3(0, (gmin - BODY) / 2, 0)), Vector3(h, -BODY - gmin, W))
			col_box(t * T(Vector3(0, (gmin - BODY) / 2, 0)), Vector3(h, -BODY - gmin, W))
		else:
			spandrel(m, t, r + 0.1, ys, -BODY, hw)
			voussoirs(dd, t, r, ys, W)
			if kind[j] == 2:
				spandrel(m, t, r2 + 0.1, ys2, yd, W2 / 2)
				voussoirs(dd, t, r2, ys2, W2)
				m.box("s", t * T(Vector3(0, yd - DECK / 2, 0)), Vector3(h, DECK, W2 + 0.35))
				dd.box("s", t * T(Vector3(0, yd - DECK - 0.1, 0)), Vector3(h, 0.2, W2 + 0.15))
		# cornice, channel body, walls, coping
		m.box("s", t * T(Vector3(xc, -BODY - CORNICE / 2, 0)), Vector3(xl, CORNICE, W + 0.5))
		dd.box("s", t * T(Vector3(xc, -BODY - CORNICE - 0.1, 0)), Vector3(xl, 0.2, W + 0.24))
		m.box("s", t * T(Vector3(xc, -BODY + (BODY - FLOOR) / 2, 0)), Vector3(xl, BODY - FLOOR, W))
		for sg in [-1.0, 1.0]:
			# a broken end: each wall snaps off at its own length
			var e0 := x0 + (rng.randf_range(0.2, 1.0) if ext0 > 0.0 else 0.0)
			var e1 := x1 - (rng.randf_range(0.2, 1.0) if ext1 > 0.0 and j < N - 1 else 0.0)
			var zc: float = sg * (hw - WALL / 2)
			m.box("s", t * T(Vector3((e0 + e1) / 2, -FLOOR / 2, zc)), Vector3(e1 - e0, FLOOR, WALL))
			dd.box("s", t * T(Vector3((e0 + e1) / 2, 0.06, zc + sg * 0.03)), Vector3(e1 - e0, 0.12, WALL + 0.12))
		if ext0 > 0.0:
			# loose blocks on the broken end
			rm.box("s", t * T(Vector3(x0 + 0.5, -FLOOR + 0.2, rng.randf_range(-0.4, 0.4)), Vector3(rng.randf_range(-8, 8), rng.randf_range(0, 40), 6)), Vector3(0.7, 0.4, 0.5))
		if ext1 > 0.0 and j < N - 1:
			rm.box("s", t * T(Vector3(x1 - 0.5, -FLOOR + 0.2, rng.randf_range(-0.4, 0.4)), Vector3(rng.randf_range(-8, 8), rng.randf_range(0, 40), -6)), Vector3(0.7, 0.4, 0.5))
		# ends: head wall at the source; end wall or spout at the last pier
		if j == 0:
			m.box("s", t * T(Vector3(x0 - 0.2, -FLOOR / 2, 0)), Vector3(0.4, FLOOR, W))
		if j == N - 1:
			if spout:
				for sg in [-1.0, 1.0]:
					m.box("s", t * T(Vector3(x1 + 0.2, -FLOOR / 2, sg * (hw - 0.6))), Vector3(0.4, FLOOR, 1.2))
				m.box("s", t * T(Vector3(x1 + 0.2, -FLOOR - 0.1, 0)), Vector3(0.4, 0.3, W))
				# the spout: a stone trough corbelled out
				m.box("s", t * T(Vector3(x1 + 1.1, -FLOOR - 0.15, 0)), Vector3(1.8, 0.3, 1.0))
				for sg in [-1.0, 1.0]:
					m.box("s", t * T(Vector3(x1 + 1.1, -FLOOR + 0.1, sg * 0.42)), Vector3(1.8, 0.3, 0.16))
				m.box("s", t * T(Vector3(x1 + 0.5, -FLOOR - 0.6, 0)), Vector3(0.6, 0.7, 0.9))
			else:
				m.box("s", t * T(Vector3(x1 + 0.2, -FLOOR / 2, 0)), Vector3(0.4, FLOOR, W))
		# water: the source to the first break
		if water and j < first_break:
			var wy := -FLOOR + 0.28
			var wz := hw - WALL - 0.02
			var w0 := x0 if j > 0 else x0 - 0.01
			var w1 := x1 if j == first_break - 1 else h / 2 + 0.01
			if j == N - 1 and spout:
				w1 = x1 + 0.2
			face(wm, "w", t * Vector3(w0, wy, -wz), t * Vector3(w1, wy, -wz), t * Vector3(w1, wy, wz), t * Vector3(w0, wy, wz), Vector3.UP)
			if j == N - 1 and spout:
				face(wm, "w", t * Vector3(x1 + 0.2, -FLOOR + 0.03, -0.34), t * Vector3(x1 + 2.0, -FLOOR + 0.03, -0.34), t * Vector3(x1 + 2.0, -FLOOR + 0.03, 0.34), t * Vector3(x1 + 0.2, -FLOOR + 0.03, 0.34), Vector3.UP)
			if falls and j == first_break - 1:
				var lip := t * Vector3((x1 + 2.0) if (j == N - 1 and spout) else x1, (-FLOOR + 0.03 if (j == N - 1 and spout) else wy), 0)
				var f := FALL.instantiate()
				f.name = "Fall"
				f.set("snap_to_river", false)
				f.set("width", 0.7 if (j == N - 1 and spout) else (W - 2 * WALL) * 0.8)
				f.set("mist", j == N - 1 and spout)
				if j < N - 1 or not spout:
					# onto the rubble: a found foot would follow the slope down to the valley floor
					f.set("drop", maxf(lip.y - _ground(lip) - 0.5, 1.0))
				f.transform = Transform3D(Basis.looking_at(dv, Vector3.UP), lip)
				add_node(f)
	# commit
	var ci := 0
	for ch in chunks:
		add_mesh(ch[0], {"s": stuff}, null, "Arcade%d" % ci)
		add_mesh(ch[1], {"s": stuff}, null, "Detail%d" % ci, true)
		add_mesh(ch[2], {"w": water_material()}, null, "Water%d" % ci)
		add_mesh(ch[3], {"s": stuff, "r": stuff}, null, "Rubble%d" % ci)
		ci += 1


func _fallen_bay(m: RelicMesh, dd: RelicMesh, rm: RelicMesh, t: Transform3D, mid: Vector3, h: float, r: float, ys: float, r2: float, ys2: float, two: bool, W: float, W2: float, dv: Vector3, n: Vector3) -> void:
	# springer stubs on both piers: the first few courses of each arch, broken off on a slant
	var tiers := [[r, ys, -BODY, W]]
	if two:
		tiers.append([r2, ys2, -tier_below, W2])
	for tr in tiers:
		var rr: float = tr[0] + 0.1
		var y_s: float = tr[1]
		var wtop: float = tr[2]
		var ww: float = tr[3]
		for side in 2:
			var ks := 3 + rng.randi_range(0, 2)
			var tops := PackedFloat32Array()
			for q in ks + 1:
				var u := float(q) / ks
				if side == 1:
					u = 1.0 - u
				var k := q if side == 0 else SEG - ks + q
				var yi := y_s + rr * sin(PI - PI * k / SEG)
				var hi := lerpf(wtop - rng.randf_range(0.0, 1.5), yi + 0.6, u * u) + rng.randf_range(-0.3, 0.3)
				tops.append(maxf(hi, yi + 0.35))
			if side == 0:
				spandrel(m, t, rr, y_s, wtop, ww / 2, 0, ks, tops)
				voussoirs(dd, t, rr - 0.1, y_s, ww, PI, PI - PI * ks / SEG)
			else:
				spandrel(m, t, rr, y_s, wtop, ww / 2, SEG - ks, SEG, tops)
				voussoirs(dd, t, rr - 0.1, y_s, ww, PI * ks / SEG, 0.0)
	# the heap under the gap: a low mound of rubble, tumbled blocks, a length of channel
	var gy := _ground(mid)
	var fall_h := mid.y - gy
	var heap := clampf(1.0 + fall_h * 0.09, 1.0, 3.2)
	var hb := Basis(dv * (h * 0.6), Vector3.UP * heap, n * (W * 1.1 + 2.0))
	rm.lathe("r", Transform3D(hb, Vector3(mid.x, gy - 0.3, mid.z)), PackedVector2Array([Vector2(1.0, 0), Vector2(0.75, 0.45), Vector2(0.4, 0.85), Vector2(0.0, 1.0)]), 9, false, false)
	var cnt := 10 + int(fall_h / 3)
	for q in cnt:
		var off := dv * rng.randf_range(-h * 0.6, h * 0.6) + n * rng.randf_range(-W - 3.0, W + 3.0)
		var p := mid + off
		var sz := Vector3(rng.randf_range(0.9, 1.8), rng.randf_range(0.5, 0.9), rng.randf_range(0.7, 1.2))
		var gq := _ground(p)
		var rot := Vector3(rng.randf_range(-25, 25), rng.randf() * 180.0, rng.randf_range(-25, 25))
		var bt := Transform3D(Basis.from_euler(rot * PI / 180.0), Vector3(p.x, gq + sz.y * 0.3, p.z))
		rm.box("s", bt, sz)
		if q < 4:
			col_box(bt, sz)
	# a length of fallen channel, on its side
	var cp := mid + dv * rng.randf_range(-1.0, 1.0) + n * (W * 0.6 + 1.0)
	var cg := _ground(cp)
	var cb := Basis.from_euler(Vector3(deg_to_rad(rng.randf_range(60, 80)), 0, deg_to_rad(rng.randf_range(-8, 8))))
	var ct := Transform3D(Basis(dv, Vector3.UP, n) * cb, Vector3(cp.x, cg + 0.6, cp.z))
	rm.box("s", ct * T(Vector3(0, -0.3, 0)), Vector3(3.2, 0.6, W))
	for sg in [-1.0, 1.0]:
		rm.box("s", ct * T(Vector3(0, 0.45, sg * (W / 2 - WALL / 2))), Vector3(3.2, FLOOR, WALL))
	col_box(ct * T(Vector3(0, 0, 0)), Vector3(3.2, 1.2, W))
