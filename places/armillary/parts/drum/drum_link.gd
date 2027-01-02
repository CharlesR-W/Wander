@tool
class_name ArmDrumLink
extends Node3D
## The way from a drum's doorway to a gondola landing: rooms, straight covered stairs (or square stair shafts) with
## a window band, dark outside and painted like the drum inside. Normally written by from_design.py as a child of a drum, at the drum's own origin.
## Plan points are [across, run] and heights are `level`, exactly as in drum.gd. See README.md.

const Mesher = preload("res://places/armillary/parts/drum/drum_mesh.gd")
const PAL := "res://places/armillary/materials/"
const MATS := {"cream": "steel_cream_local.tres", "green": "steel_greygreen_local.tres", "rib": "steel_rib_local.tres", "bright": "steel_bright_local.tres",
	"brass": "brass_local.tres", "oak": "oak_joinery_h_local.tres", "cork": "cork_local.tres", "lino": "lino_local.tres", "hull": "ferrite_plain.tres", "glass": "glass_thick.tres"}
const SILL := 0.925
const HEAD := 2.02
const SKIN := 0.12                ## lining to outside face
const DADO := 0.9

## {p = convex plan polygon, level, h = 2.35, finish = "cork", glass = [edges with a window band]}
@export var rooms: Array = []:
	set(v): rooms = v; _queue()
## One straight flight between two walls: {a = plan middle of the low end, b = of the high end, w, level, top, h = 2.35, glass = true}
@export var flights: Array = []:
	set(v): flights = v; _queue()
## {at = plan point of the first corner, x = [da, du] and z = [da, du] plan directions of its sides, side = outer size, w = flight width,
##  level, top, flights, risers (per flight), start = corner 0..3, turn = 1 | -1}
@export var shafts: Array = []:
	set(v): shafts = v; _queue()
## {a, b = plan points, level, h = 2.1, trim = false}: opening between two of these, or to a doorway
@export var openings: Array = []:
	set(v): openings = v; _queue()
@export var lamps := true:
	set(v): lamps = v; _queue()
@export var lamp_energy := 1.1:
	set(v): lamp_energy = v; _queue()

var _m: Mesher
var _queued := false
var _body: StaticBody3D

func _ready() -> void: _rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _v(p: Vector2, y: float) -> Vector3: return Vector3(p.x, y, -p.y)
func _p(a: Array) -> Vector2: return Vector2(a[0], a[1])

func _rebuild() -> void:
	_queued = false
	var mine := get_children()
	for c in get_children(true):
		if not c in mine: c.free()
	_m = Mesher.new()
	_body = StaticBody3D.new()
	_body.name = "_Floors"; _body.set_meta("footstep", "metal")
	for o: Dictionary in openings:
		var a := _p(o["a"]); var b := _p(o["b"])
		var S := _v(b - a, 0).normalized(); var N := S.cross(Vector3.UP); var A := _v(a, 0)
		var y := float(o["level"])
		_m.cuts.append([Plane(S, S.dot(_v(b, 0)) - 0.01), Plane(-S, -S.dot(A) - 0.01), Plane(N, N.dot(A) + 0.3), Plane(-N, -N.dot(A) + 0.3),
			Plane(Vector3.UP, y + float(o.get("h", 2.1))), Plane(Vector3.DOWN, -y + 0.001)])
	for r: Dictionary in rooms: _room(r)
	for s: Dictionary in shafts: _shaft(s)
	for f: Dictionary in flights: _flight(f)
	for o: Dictionary in openings: _opening(o)
	for slot: String in _m.v.keys(): _m.commit(self, slot, load(PAL + MATS[slot]), slot != "glass")
	for src: PackedVector3Array in [_m.faces, _m.v.get("cream", PackedVector3Array())]:
		if src.is_empty(): continue
		var cs := CollisionShape3D.new(); var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true; sh.set_faces(src); cs.shape = sh
		_body.add_child(cs)
	add_child(_body, false, Node.INTERNAL_MODE_FRONT)

func _solid(top: PackedVector3Array, deep: float) -> void:
	var cs := CollisionShape3D.new(); var sh := ConvexPolygonShape3D.new()
	var pts := top.duplicate()
	for p in top: pts.append(p + Vector3.DOWN * deep)
	sh.points = pts; cs.shape = sh; _body.add_child(cs)

func _lamp(p: Vector3, into: Vector3) -> void:
	if not lamps: return
	var l: Node3D = load("res://places/armillary/parts/lamps/bulkhead_caged.tscn").instantiate()
	l.energy = lamp_energy; l.light_range = 5.5; l.shadows = false
	l.position = p
	l.basis = Basis.looking_at(into, Vector3.UP if absf(into.y) < 0.9 else Vector3.RIGHT)
	add_child(l, false, Node.INTERNAL_MODE_FRONT)
	_no_haze.call_deferred(l)

func _no_haze(n: Node) -> void:                                 # unshadowed lamps would glow in the haze outside the walls
	if not is_instance_valid(n): return
	if n is Light3D: n.light_volumetric_fog_energy = 0.0
	for c in n.get_children(true): _no_haze(c)

## Painted wall with a dado, seen from inside. `into` points into the room.
func _wall(a: Vector3, b: Vector3, h: float, into: Vector3) -> void:
	var up := Vector3.UP
	_m.poly("cream", PackedVector3Array([a, b, b + up * h, a + up * h]), into, true)

## Wall with a window band, lining, glass and plating in one. a-b is the lining's floor line, c-d the plating's.
func _window(a: Vector3, b: Vector3, c: Vector3, d: Vector3, h: float, into: Vector3) -> void:
	var up := Vector3.UP; var l := (b - a).normalized(); var w := a.distance_to(b); var o := -into * SKIN
	var p := a + l * 0.1; var q := b - l * 0.1
	_holed("cream", a, b, p, q, 0.0, h, into); _holed("hull", c, d, p + o, q + o, -0.16, h + 0.12, -into)
	var ny := into.cross(l).normalized()
	if ny.y < 0: ny = -ny
	_m.poly("oak", PackedVector3Array([p + up * SILL, q + up * SILL, q + o + up * SILL, p + o + up * SILL]), ny, true)
	_m.poly("cream", PackedVector3Array([p + up * HEAD, q + up * HEAD, q + o + up * HEAD, p + o + up * HEAD]), -ny, true)
	for e: Array in [[p, l], [q, -l]]: _m.poly("cream", PackedVector3Array([e[0] + up * SILL, e[0] + o + up * SILL, e[0] + o + up * HEAD, e[0] + up * HEAD]), e[1], true)
	_m.poly("glass", PackedVector3Array([p + o * 0.5 + up * SILL, q + o * 0.5 + up * SILL, q + o * 0.5 + up * HEAD, p + o * 0.5 + up * HEAD]), into, true)
	var n := maxi(1, roundi(w / 1.3))
	for k in range(1, n):
		var m := a.lerp(b, float(k) / n) + o * 0.5
		_m.beam("rib", m + up * SILL, m + up * HEAD, 0.05, SKIN, into)
	_m.wall(a, b, h, 0.0)

func _holed(slot: String, a: Vector3, b: Vector3, p: Vector3, q: Vector3, y0: float, y1: float, nrm: Vector3) -> void:
	var up := Vector3.UP
	for s: Array in [[a, p, y0, y1], [q, b, y0, y1], [p, q, y0, SILL], [p, q, HEAD, y1]]:
		_m.poly(slot, PackedVector3Array([s[0] + up * s[2], s[1] + up * s[2], s[1] + up * s[3], s[0] + up * s[3]]), nrm, true)

func _flight(f: Dictionary) -> void:
	var y0 := float(f["level"]); var y1 := float(f["top"]); var w := float(f["w"]); var h := float(f.get("h", 2.35)); var up := Vector3.UP
	var a := _v(_p(f["a"]), y0); var b := _v(_p(f["b"]), y1)
	var d := Vector3(b.x - a.x, 0, b.z - a.z); var L := d.length(); d /= L
	var x := d.cross(up)                                       # right, going up
	var nc := x.cross((b - a).normalized()); if nc.y > 0: nc = -nc
	_m.poly("cream", PackedVector3Array([a - x * w / 2 + up * h, a + x * w / 2 + up * h, b + x * w / 2 + up * h, b - x * w / 2 + up * h]), nc)
	var wo := w / 2 + SKIN
	_m.poly("hull", PackedVector3Array([a - x * wo + up * (h + 0.12), a + x * wo + up * (h + 0.12), b + x * wo + up * (h + 0.12), b - x * wo + up * (h + 0.12)]), -nc)
	_m.poly("hull", PackedVector3Array([a - x * wo - up * 0.3, a + x * wo - up * 0.3, b + x * wo - up * 0.3, b - x * wo - up * 0.3]), nc)
	for s: float in [-1.0, 1.0]:
		var p := a + x * s * w / 2; var q := b + x * s * w / 2; var o := x * s * SKIN
		if f.get("glass", true): _window(p, q, p + o, q + o, h, -x * s)
		else:
			_wall(p, q, h, -x * s)
			_m.poly("hull", PackedVector3Array([p + o - up * 0.16, q + o - up * 0.16, q + o + up * (h + 0.12), p + o + up * (h + 0.12)]), x * s)
		_m.poly("hull", PackedVector3Array([p + o - up * 0.31, q + o - up * 0.31, q + o - up * 0.15, p + o - up * 0.15]), x * s)
		_dado(p, q, -x * s)
		var n := maxi(1, roundi(p.distance_to(q) / 1.3))
		for k in n + 1: _post(p.lerp(q, clampf(float(k) / n, 0.01, 0.99)), -x * s, h)
	for k in maxi(1, roundi(L / 3.4)):
		_lamp(a.lerp(b, (k + 0.5) / maxi(1, roundi(L / 3.4))) + up * (h - 0.01), Vector3.DOWN)
	var st := Node3D.new()
	st.name = "_Flight"
	st.set_script(load("res://core/kit/steel_stairs.gd"))
	st.rise = y1 - y0; st.run = L; st.width = w - 0.1; st.footstep = "wood"; st.step_height = 0.175
	st.tread_material = load(PAL + MATS["oak"]); st.steel_material = load(PAL + MATS["rib"])
	st.tread_thickness = 0.05; st.rail_left = false; st.rail_right = false
	st.transform = Transform3D(Basis.looking_at(d, up), a)
	add_child(st, false, Node.INTERNAL_MODE_FRONT)

func _dado(a: Vector3, b: Vector3, into: Vector3) -> void:
	var up := Vector3.UP; var o := into * 0.012
	_m.poly("green", PackedVector3Array([a + o, b + o, b + o + up * DADO, a + o + up * DADO]), into, true)
	var n := maxi(1, roundi(a.distance_to(b) / 0.3))
	for k in n:
		var p := a.lerp(b, float(k) / n); var q := a.lerp(b, float(k + 1) / n)
		var cp: bool = _m.in_cut(p + up * 0.5, 0.06); var cq: bool = _m.in_cut(q + up * 0.5, 0.06)
		if cp and cq: continue
		for t in 10 if cp != cq else 0:                              # stop the cap and skirting at the edge of an opening
			var e := p.lerp(q, (t + 1) / 10.0) if cp else q.lerp(p, (t + 1) / 10.0)
			if cp and not _m.in_cut(e + up * 0.5, 0.06): p = e; break
			if cq and not _m.in_cut(e + up * 0.5, 0.06): q = e; break
		if p.distance_to(q) < 0.01: continue
		_m.beam("oak", p + up * DADO + into * 0.02, q + up * DADO + into * 0.02, 0.045, 0.05)
		_m.beam("rib", p + up * 0.05 + into * 0.02, q + up * 0.05 + into * 0.02, 0.02, 0.1)

func _post(p: Vector3, into: Vector3, h: float) -> void:
	if not _m.in_cut(p + Vector3.UP * 0.5, 0.06): _m.beam("rib", p + into * 0.03, p + into * 0.03 + Vector3.UP * h, 0.07, 0.06, into)

func _in_open_edge(a: Vector3, b: Vector3) -> bool:
	return _m.in_cut((a + b) / 2 + Vector3.UP * 0.5) and _m.in_cut(a.lerp(b, 0.04) + Vector3.UP * 0.5, 0.02) and _m.in_cut(a.lerp(b, 0.96) + Vector3.UP * 0.5, 0.02)

func _shell(p: PackedVector2Array, y0: float, y1: float, glass := []) -> void:
	# outside skin: the plan pushed out by SKIN, square at the ends that join another room
	var n := p.size(); var mid := Vector2.ZERO
	for q in p: mid += q / n
	var outs := []; var open := []
	for i in n:
		var d := (p[(i + 1) % n] - p[i]).normalized(); var o := Vector2(d.y, -d.x)
		if o.dot(p[i] - mid) < 0: o = -o
		outs.append(o); open.append(_in_open_edge(_v(p[i], y0), _v(p[(i + 1) % n], y0)))
	var ring := PackedVector2Array()
	for i in n:
		var h := (i + n - 1) % n
		var oh: Vector2 = outs[h]; var oi: Vector2 = outs[i]
		if open[h] and not open[i]: ring.append(p[i] + oi * SKIN)
		elif open[i] and not open[h]: ring.append(p[i] + oh * SKIN)
		else: ring.append(p[i] + (oh + oi) * SKIN / (1.0 + oh.dot(oi)))
	for i in n:
		if open[i]: continue
		var a := ring[i]; var b := ring[(i + 1) % n]
		if glass.has(i) or glass.has(float(i)):
			_window(_v(p[i], y0), _v(p[(i + 1) % n], y0), _v(a, y0), _v(b, y0), y1 - y0, _v(-outs[i], 0))
			continue
		_m.poly("hull", PackedVector3Array([_v(a, y0 - 0.16), _v(b, y0 - 0.16), _v(b, y1 + 0.12), _v(a, y1 + 0.12)]), _v(outs[i], 0), true)
	var top := PackedVector3Array(); var bot := PackedVector3Array()
	for q in ring: top.append(_v(q, y1 + 0.12)); bot.append(_v(q, y0 - 0.16))
	_m.poly("hull", top, Vector3.UP); _m.poly("hull", bot, Vector3.DOWN)

func _room(r: Dictionary) -> void:
	var y := float(r["level"]); var h := float(r.get("h", 2.35))
	var p := PackedVector2Array(); var mid := Vector2.ZERO
	for q: Array in r["p"]: p.append(_p(q))
	for q in p: mid += q / p.size()
	var fl := PackedVector3Array(); var ce := PackedVector3Array()
	for q in p: fl.append(_v(q, y)); ce.append(_v(q, y + h))
	_m.poly(r.get("finish", "cork"), fl, Vector3.UP); _m.poly("cream", ce, Vector3.DOWN)
	_solid(fl, 0.15)
	var glass: Array = r.get("glass", [])
	_shell(p, y, y + h, glass)
	var long := 0.0; var along := Vector3.RIGHT
	for i in p.size():
		var a := fl[i]; var b := fl[(i + 1) % p.size()]
		var into := Vector3.UP.cross(b - a).normalized()
		if into.dot(_v(mid, y) - a) < 0: into = -into
		if a.distance_to(b) > long: long = a.distance_to(b); along = (b - a).normalized()
		if _in_open_edge(a, b): continue
		if not (glass.has(i) or glass.has(float(i))): _wall(a, b, h, into)
		_dado(a, b, into)
		var n := maxi(1, roundi(a.distance_to(b) / 1.3))
		for k in n + 1: _post(a.lerp(b, clampf(float(k) / n, 0.04 / maxf(a.distance_to(b), 0.1), 1 - 0.04 / maxf(a.distance_to(b), 0.1))), into, h)
	# ceiling lamps along the longer way
	var n := maxi(1, roundi(long / 3.6))
	for k in n: _lamp(_v(mid, y + h - 0.01) + along * (long * ((k + 0.5) / n - 0.5) if n > 1 else 0.0), Vector3.DOWN)

func _opening(o: Dictionary) -> void:
	var y := float(o["level"]); var h := float(o.get("h", 2.1))
	var a := _v(_p(o["a"]), y); var b := _v(_p(o["b"]), y); var up := Vector3.UP
	var S := (b - a).normalized(); var N := S.cross(up)
	_solid(PackedVector3Array([a - N * 0.25, b - N * 0.25, b + N * 0.25, a + N * 0.25]), 0.15)
	_m.box("brass", (a + b) / 2 + up * 0.002, S * a.distance_to(b), up * 0.01, N * 0.07)
	if not o.get("trim", false): return
	for p: Array in [[a, 1.0], [b, -1.0]]:
		_m.box("cream", p[0] + S * p[1] * 0.02 + up * h / 2, S * 0.04, up * h, N * 0.34)
		for s: float in [-1.0, 1.0]: _m.box("oak", p[0] - S * p[1] * 0.03 + N * s * 0.03 + up * h / 2, S * 0.1, up * h, N * 0.05)
	_m.box("cream", (a + b) / 2 + up * (h - 0.02), S * a.distance_to(b), up * 0.04, N * 0.34)
	for s: float in [-1.0, 1.0]: _m.box("oak", (a + b) / 2 + N * s * 0.03 + up * (h + 0.05), S * (a.distance_to(b) + 0.2), up * 0.1, N * 0.05)

func _shaft(s: Dictionary) -> void:
	var o := _p(s["at"]); var X := _p(s["x"]); var Z := _p(s["z"]); var D := float(s["side"]); var w := float(s["w"])
	var y0 := float(s["level"]); var y1 := float(s["top"]); var n := int(s["flights"]); var rs := int(s["risers"])
	var turn := int(s["turn"]); var H := y1 + 2.5; var up := Vector3.UP
	var P := func(x: float, z: float) -> Vector2: return o + X * x + Z * z
	var plan := PackedVector2Array([P.call(0, 0), P.call(D, 0), P.call(D, D), P.call(0, D)])
	var base := PackedVector3Array(); var lid := PackedVector3Array()
	for q in plan: base.append(_v(q, y0)); lid.append(_v(q, H))
	_m.poly("lino", base, up); _m.poly("cream", lid, Vector3.DOWN); _solid(base, 0.15)
	_shell(plan, y0, H)
	for i in 4:
		var a := base[i]; var b := base[(i + 1) % 4]; var into := _v([Z, -X, -Z, X][i], 0)
		_wall(a, b, H - y0, into)
		for k in range(1, int((H - y0) / 1.8) + 1):           # level hoops up the shaft
			var yy := up * (k * 1.8 + 0.3)
			for j in 6:
				var c0 := a.lerp(b, j / 6.0) + yy; var c1 := a.lerp(b, (j + 1) / 6.0) + yy
				if k * 1.8 + 0.3 < H - y0 and not _m.in_cut((c0 + c1) / 2, 0.35): _m.beam("rib", c0 + into * 0.025, c1 + into * 0.025, 0.05, 0.07)
	var mids := []                                             # middle of each corner landing, and which way is in
	for c: Vector2 in [Vector2(w / 2, w / 2), Vector2(D - w / 2, w / 2), Vector2(D - w / 2, D - w / 2), Vector2(w / 2, D - w / 2)]: mids.append(P.call(c.x, c.y))
	var cen: Vector2 = P.call(D / 2, D / 2)
	var L := D - 2 * w; var rise := (y1 - y0) / n
	var k := int(s["start"])
	for f in n + 1:
		var y := y0 + rise * f
		var m: Vector2 = mids[k]; var nx: Vector2 = mids[(k + turn + 4) % 4]; var pv: Vector2 = mids[(k - turn + 4) % 4]
		var d := (nx - m).normalized(); var e := (pv - m).normalized()      # toward the next and the previous corner
		var q := PackedVector3Array([_v(m + (d + e) * w / 2, y), _v(m + (d - e) * w / 2, y), _v(m - (d + e) * w / 2, y), _v(m + (e - d) * w / 2, y)])
		if f > 0:
			_m.prism("oak", q, Vector3.DOWN * 0.05); _solid(q, 0.12)
			for j in 4: _m.beam("rib", q[j] - up * 0.13, q[(j + 1) % 4] - up * 0.13, 0.05, 0.16)
		_dado(q[1], q[2], _v(e, 0)); _dado(q[2], q[3], _v(d, 0))
		if f % 2 == 1 or f == n or f == 0:
			var spot := _v(m - d * (w / 2), y + 2.15)
			if _m.in_cut(spot - up * 0.3, 0.3): spot = _v(m - e * (w / 2), y + 2.15); _lamp(spot, _v(e, 0))
			else: _lamp(spot, _v(d, 0))
		if f == n:
			if n >= 2: _rail(q[0], q[1], 0.0)
			break
		var st := Node3D.new()
		st.name = "_Flight"
		st.set_script(load("res://core/kit/steel_stairs.gd"))
		st.rise = rise; st.run = L; st.width = w; st.footstep = "wood"
		st.tread_material = load(PAL + MATS["oak"]); st.steel_material = load(PAL + MATS["rib"])
		st.tread_thickness = 0.05; st.rail_left = false; st.rail_right = false
		st.step_height = rise / rs
		st.transform = Transform3D(Basis.looking_at(_v(d, 0), up), _v(m + d * w / 2, y))
		add_child(st, false, Node.INTERNAL_MODE_FRONT)
		var out := -e                                            # the flight's wall side
		var a0 := _v(m + d * w / 2 + out * w / 2, y); var a1 := a0 + _v(d, 0) * L + up * rise
		_dado(a0, a1, _v(-out, 0))
		_rail(_v(m + d * w / 2 - out * (w / 2 + 0.03), y), _v(m + d * (w / 2 + L) - out * (w / 2 + 0.03), y + rise), rise / rs)
		k = (k + turn + 4) % 4

func _rail(a: Vector3, b: Vector3, lift: float) -> void:
	var up := Vector3.UP
	_m.tube("oak", a + up * (0.92 + lift * 0.5), b + up * (0.92 + lift * 0.5), 0.027, 10)
	for h: float in [0.35, 0.62]: _m.tube("bright", a + up * (h + lift * 0.5), b + up * (h + lift * 0.5), 0.011, 6)
	for j in 3:
		var p := a.lerp(b, [0.02, 0.5, 0.98][j])
		_m.beam("rib", p - up * 0.1, p + up * (0.9 + lift * 0.5), 0.036, 0.036, Vector3.RIGHT)
	_m.wall(a, b, 1.25)
