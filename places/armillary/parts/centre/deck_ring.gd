@tool
class_name ArmDeckRing
extends Node3D
## The Deck: a ring of rooms 5 m wide at radius 38 m, in 72 straight bays of 5 degrees. Origin = the Sun's centre.
## Bay centres fall on multiples of 5 degrees, ribs half-way between. Each room gives one letter per bay, in
## order of bearing:  inner wall  o oak panelling, s steel, c steel with a high window, w window, d door, g leaning glass
##                    outer wall  G leaning glass, H the same with a high sill, S panelled
## Rooms with `gallery` have glass leaning in on both sides. Partitions stand on rib planes.

const Mesher = preload("res://places/armillary/parts/centre/centre_mesh.gd")
const RI := 35.5            ## inner wall
const RG := 40.62           ## foot of the outer glass
const RT := 39.62           ## head of the outer glass
const YH := 2.5             ## head of walls

@export var rooms: Array = []
@export var partitions: Array = []          ## {at: bearing, kind: "oak"|"steel", r: centre, w: opening}
@export var stair_wells := PackedFloat32Array()          ## bearings where a stair goes down from the inner wall: the edge beam stops either side
@export var door_widths := {}               ## bearing -> clear width (default 1.6)

var m: Mesher

func _ready() -> void:
	Mesher.clear(self)
	for r: Dictionary in rooms:
		m = Mesher.new()
		_room(r)
		m.commit(self, str(r["name"]).capitalize())
	m = Mesher.new()
	for p: Dictionary in partitions: _partition(p)
	m.commit(self, "Partition")

func _vault(gal: bool, lift := 0.0) -> Array:          # inner wall head to outer wall head
	var r0 := 36.38 if gal else RI
	var rise := 0.5 if gal else 0.54
	var out := []
	for i in 11:
		var t := i / 10.0
		out.append(Vector2(lerpf(r0, RT, t), YH + rise * (1 - pow(absf(2 * t - 1), 2.2)) + lift))
	return out

func _slope(t: float) -> Vector2: return Vector2(lerpf(RG, RT, t), lerpf(0.6, YH, t))
func _slope_i(t: float) -> Vector2: return Vector2(lerpf(35.38, 36.38, t), lerpf(0.6, YH, t))

func _room(d: Dictionary) -> void:
	var gal: bool = d.get("gallery", false)
	var inner: String = d["inner"]; var outer: String = d["outer"]
	var c0: float = d["from"] + 2.5
	for i in inner.length():
		var b := c0 + 5.0 * i
		_floor(b, d["floor"])
		_roof(b, gal, inner[i])
		_outer(b, outer[i], gal)
		_inner(b, inner[i], gal)
		if gal and i > 0:
			for s: Array in [[inner[i - 1], inner[i]]]:
				if (s[0] == "d") != (s[1] == "d"): _cheek(b - 2.5)
		if i > 0 and (outer[i - 1] == "S") != (outer[i] == "S"): _return(b - 2.5)
	for i in range(1, inner.length()): _rib(c0 - 2.5 + 5.0 * i, gal, inner[i - 1] + inner[i], outer[i - 1] + outer[i])
	for e: float in [float(d["from"]), float(d["to"])]:    # half ribs against the partitions
		var s := 1.0 if e == float(d["from"]) else -1.0
		_rib(e + s * 0.14, gal, "ss" if not gal else "gg", "GG")

func _q(b: float, p: Vector2, q: Vector2) -> Array:     # a facet over one bay between two section points
	return [Mesher.P(b - 2.5, p.x, p.y), Mesher.P(b + 2.5, p.x, p.y), Mesher.P(b + 2.5, q.x, q.y), Mesher.P(b - 2.5, q.x, q.y)]

func _along(s: String, b: float, p: Vector2, w: float, h: float, up := Vector3.UP) -> void:
	m.beam(s, Mesher.P(b - 2.5, p.x, p.y), Mesher.P(b + 2.5, p.x, p.y), w, h, up)

func _floor(b: float, kind: String) -> void:
	var U := Vector3.UP
	if kind == "boards":
		var x := Mesher.P(b + 90, 1); var z := Mesher.P(b, 1)
		var q := _q(b, Vector2(RI, 0), Vector2(RG, 0))
		m.poly("boards", q, U, q.map(func(p: Vector3) -> Vector2: return Vector2(x.dot(p) + b * 0.37, z.dot(p))))
		m.sheet(q[0], q[1], q[2], q[3], "wood")
	else:
		var strips := [[RI, RG, "cork" if kind == "cork" else "lino"]]
		if kind == "lane": strips = [[RI, 36.75, "cork"], [36.75, 38.95, "lino"], [38.95, RG, "cork"]]
		for s: Array in strips:
			var q := _q(b, Vector2(s[0], 0), Vector2(s[1], 0))
			m.poly(s[2], q, U)
			m.sheet(q[0], q[1], q[2], q[3], "carpet" if s[2] == "cork" else "linoleum")
		if kind == "lane":
			for r: float in [36.75, 38.95]: _along("brass", b, Vector2(r, 0), 0.025, 0.006)
	for s: Array in [[Vector2(35.1, -0.08), Vector2(35.5, -0.72)], [Vector2(35.5, -0.72), Vector2(36.7, -1.0)], [Vector2(36.7, -1.0), Vector2(39.4, -1.0)], [Vector2(39.4, -1.0), Vector2(40.5, -0.72)], [Vector2(40.5, -0.72), Vector2(40.82, -0.08)]]:
		var e: Vector2 = ((s[1] - s[0]) as Vector2).orthogonal().normalized()
		if e.dot(s[0] - Vector2(38, 0)) < 0: e = -e
		if b in stair_wells and s[0].x < 35.2:
			for x: Array in [[-2.5, -1.45], [1.45, 2.5]]:
				m.poly("hull", [Mesher.P(b + x[0], s[0].x, s[0].y), Mesher.P(b + x[1], s[0].x, s[0].y), Mesher.P(b + x[1], s[1].x, s[1].y), Mesher.P(b + x[0], s[1].x, s[1].y)], Mesher.P(b, e.x, e.y))
			continue
		m.poly("hull", _q(b, s[0], s[1]), Mesher.P(b, e.x, e.y))
	_along("lattice", b, Vector2(40.84, -0.12), 0.16, 0.22)
	if b in stair_wells:
		for x: Array in [[-2.5, -1.45], [1.45, 2.5]]: m.beam("lattice", Mesher.P(b + x[0], 35.14, -0.12), Mesher.P(b + x[1], 35.14, -0.12), 0.16, 0.22)
	else: _along("lattice", b, Vector2(35.14, -0.12), 0.16, 0.22)

func _roof(b: float, gal: bool, code: String) -> void:
	var v := _vault(gal)
	for i in v.size() - 1:
		var p: Vector2 = v[i]; var q: Vector2 = v[i + 1]
		var n := func(k: int) -> Vector3:
			var t: Vector2 = v[mini(k + 1, v.size() - 1)] - v[maxi(k - 1, 0)]
			return Mesher.P(b, t.y, -t.x).normalized()
		m.smooth("cream", _q(b, p, q), [n.call(i), n.call(i), n.call(i + 1), n.call(i + 1)])
		var up := Vector2(0, 0.1)
		m.smooth("hull", _q(b, p + up, q + up), [-n.call(i), -n.call(i), -n.call(i + 1), -n.call(i + 1)])
	if gal and code == "d":
		m.poly("cream", _q(b, Vector2(RI - 0.05, YH), Vector2(36.38, YH)), Vector3.DOWN)
		m.poly("hull", _q(b, Vector2(RI - 0.1, YH + 0.1), Vector2(36.38, YH + 0.1)), Vector3.UP)
	# batten seams along the vault, a conduit near the crown, the eaves beams
	for i: int in [3, 7]: _along("cream", b, (v[i] as Vector2) + Vector2(0, -0.005), 0.05, 0.018)
	m.tube("brass", Mesher.P(b - 2.5, v[6].x, v[6].y - 0.045), Mesher.P(b + 2.5, v[6].x, v[6].y - 0.045), 0.013, 6, false)
	_along("green", b, Vector2(RT + 0.02, YH - 0.02), 0.2, 0.14)
	_along("lattice", b, Vector2(RT + 0.1, YH + 0.08), 0.22, 0.14)
	if not (gal and code == "d"): _along("green", b, Vector2((36.36 if gal else RI + 0.04), YH - 0.02), 0.2 if gal else 0.12, 0.14)
	_along("lattice", b, Vector2((36.28 if gal else RI - 0.08), YH + 0.06), 0.2, 0.14)

func _rib(b: float, gal: bool, ic: String, oc: String) -> void:
	var x := Mesher.P(b + 90, 1)
	var v := _vault(gal)
	for i in v.size() - 1:
		var p: Vector2 = v[i]; var q: Vector2 = v[i + 1]
		m.prism("rib", [Mesher.P(b, p.x, p.y) - x * 0.035, Mesher.P(b, q.x, q.y) - x * 0.035, Mesher.P(b, q.x, q.y - 0.13) - x * 0.035, Mesher.P(b, p.x, p.y - 0.13) - x * 0.035], x * 0.07)
		m.beam("lattice", Mesher.P(b, p.x, p.y + 0.12), Mesher.P(b, q.x, q.y + 0.12), 0.14, 0.06)
	var nr := Mesher.P(b, -0.885, -0.465)                # out of the leaning glass, into the room
	if "G" in oc or "H" in oc:
		var a := Mesher.P(b, _slope(0).x, _slope(0).y); var c := Mesher.P(b, _slope(1).x, _slope(1).y)
		m.beam("cream", a + nr * 0.03, c + nr * 0.03, 0.15, 0.2, nr)
		m.beam("lattice", a - nr * 0.1, c - nr * 0.1, 0.2, 0.1, nr)
		m.fbox("cream", Transform3D(Basis(x, Vector3.UP, -Mesher.P(b, 1)), Mesher.P(b, RG)), -0.075, 0.075, 0, 0.62, -0.05, 0.13)
		for s: float in [-0.05, 0.05]: m.rivet_row(a + nr * 0.13 + x * s, c + nr * 0.13 + x * s, nr, 0.17)
	else:
		m.fbox("cream", Transform3D(Basis(x, Vector3.UP, -Mesher.P(b, 1)), Mesher.P(b, 39.7)), -0.06, 0.06, 0, YH, -0.05, 0.06)
	var ni := Mesher.P(b, 0.885, -0.465)
	if "g" in ic:
		var a := Mesher.P(b, _slope_i(0).x, _slope_i(0).y); var c := Mesher.P(b, _slope_i(1).x, _slope_i(1).y)
		m.beam("cream", a + ni * 0.03, c + ni * 0.03, 0.15, 0.2, ni)
		m.beam("lattice", a - ni * 0.1, c - ni * 0.1, 0.2, 0.1, ni)
		m.fbox("cream", Transform3D(Basis(-x, Vector3.UP, Mesher.P(b, 1)), Mesher.P(b, 35.38)), -0.075, 0.075, 0, 0.62, -0.05, 0.13)
		for s: float in [-0.05, 0.05]: m.rivet_row(a + ni * 0.13 + x * s, c + ni * 0.13 + x * s, ni, 0.17)
	else:
		var oak := ic == "oo"
		m.fbox("oakv" if oak else "cream", Transform3D(Basis(-x, Vector3.UP, Mesher.P(b, 1)), Mesher.P(b, RI)), -0.07, 0.07, 0, YH, -0.05, 0.075)
		if not oak: m.rivet_row(Mesher.P(b, RI + 0.075, 0.2), Mesher.P(b, RI + 0.075, 2.35), Mesher.P(b, 1), 0.2)
	m.beam("lattice", Mesher.P(b, 35.2, -0.95), Mesher.P(b, 40.7, -0.95), 0.12, 0.3)

func _cheek(b: float) -> void:
	var x := Mesher.P(b + 90, 1)
	m.prism("cream", [Mesher.P(b, RI - 0.1, 0.55) - x * 0.03, Mesher.P(b, 36.4, YH) - x * 0.03, Mesher.P(b, RI - 0.1, YH) - x * 0.03], x * 0.06)

## Closes the side of a panelled outer bay where it stands proud of the leaning glass next to it.
func _return(b: float) -> void:
	var x := Mesher.P(b + 90, 0.05)
	m.prism("cream", [Mesher.P(b, 39.62, 0) - x, Mesher.P(b, RG, 0) - x, Mesher.P(b, RG, 0.6) - x, Mesher.P(b, RT, YH) - x], x * 2)
	m.prism("green", [Mesher.P(b, 39.64, 0) - x * 1.2, Mesher.P(b, RG - 0.02, 0) - x * 1.2, Mesher.P(b, RG - 0.02, 0.6) - x * 1.2, Mesher.P(b, RG - 0.18, 0.92) - x * 1.2, Mesher.P(b, 39.64, 0.92) - x * 1.2], x * 2.4)
	m.wall(Mesher.P(b, 39.6), Mesher.P(b, RG), YH)

func _pane(s: String, f: Callable, x0: float, x1: float, t0: float, t1: float, nr: Vector3) -> void:
	# f maps (along 0..1, t 0..1) to a point on the glass
	var q := [f.call(x0, t0), f.call(x1, t0), f.call(x1, t1), f.call(x0, t1)]
	m.poly(s, q, nr)
	var c: Vector3 = (q[0] + q[1] + q[2] + q[3]) / 4
	for e in 4:                                           # the green edge of thick plate
		var a: Vector3 = q[e]; var d: Vector3 = q[(e + 1) % 4]
		var inn: Vector3 = (c - (a + d) / 2)
		inn = (inn - (d - a).normalized() * inn.dot((d - a).normalized())).normalized() * 0.035
		m.poly("edge", [a + inn + nr * 0.05, d + inn + nr * 0.05, d + inn + nr * 0.01, a + inn + nr * 0.01], inn.normalized())

func _leaning(b: float, out: bool, sill: float) -> void:
	var sl := _slope if out else _slope_i
	var nr := Mesher.P(b, -0.885 if out else 0.885, -0.465)
	var t0 := (sill - 0.6) / (YH - 0.6)
	var at := func(u: float, t: float) -> Vector3:
		var p: Vector2 = sl.call(t)
		return Mesher.P(b - 2.5, p.x, p.y).lerp(Mesher.P(b + 2.5, p.x, p.y), u)
	var tm := 0.7
	for h: Array in [[0.0, 0.5], [0.5, 1.0]]:
		_pane("glass", at, h[0], h[1], t0, tm, nr); _pane("glass", at, h[0], h[1], tm, 1.0, nr)
	m.beam("cream", at.call(0.5, t0) + nr * 0.02, at.call(0.5, 1) + nr * 0.02, 0.06, 0.12, nr)
	m.beam("lattice", at.call(0.5, t0) - nr * 0.07, at.call(0.5, 1) - nr * 0.07, 0.1, 0.06, nr)
	m.beam("cream", at.call(0, tm) + nr * 0.015, at.call(1, tm) + nr * 0.015, 0.05, 0.09, nr)
	m.beam("lattice", at.call(0, tm) - nr * 0.06, at.call(1, tm) - nr * 0.06, 0.08, 0.05, nr)
	# the dado under it
	var r: float = sl.call(0.0).x; var s := -1.0 if out else 1.0
	var rd := Mesher.P(b, s)
	m.poly("cream", _q(b, Vector2(r, 0), Vector2(r, 0.6)), rd)
	m.poly("hull", _q(b, Vector2(r - s * 0.1, -0.1), Vector2(r - s * 0.1, 0.6)), -rd)
	_along("green", b, Vector2(r + s * 0.02, 0.07), 0.05, 0.14)
	_along("green", b, Vector2(r + s * 0.01, 0.3), 0.03, 0.05)
	_along("oak", b, Vector2(r + s * 0.05, 0.6), 0.2, 0.04)
	if sill > 0.61:
		var p: Vector2 = sl.call(0.0); var q: Vector2 = sl.call(t0)
		m.prism("cream", _q(b, p, q), nr * 0.03)
		m.poly("hull", _q(b, p - Vector2(s * 0.09, 0), q - Vector2(s * 0.09, 0)), -nr)
		_along("oak", b, Vector2(q.x + s * 0.06, q.y), 0.16, 0.035)

func _outer(b: float, code: String, gal: bool) -> void:
	if code == "S":
		var f := Transform3D(Basis(Mesher.P(b + 90, 1), Vector3.UP, -Mesher.P(b, 1)), Mesher.P(b, 39.7 * cos(deg_to_rad(2.5))))
		_panels(f, 39.7 * sin(deg_to_rad(2.5)), "s")
		m.poly("hull", _q(b, Vector2(RG + 0.1, -0.1), Vector2(RG + 0.1, 0.6)), Mesher.P(b, 1))
		m.poly("hull", _q(b, Vector2(RG + 0.1, 0.6), Vector2(RT + 0.1, YH)), Mesher.P(b, 0.885, 0.465))
		m.wall(Mesher.P(b - 2.5, 39.68), Mesher.P(b + 2.5, 39.68), YH)
		return
	_leaning(b, true, 0.95 if code == "H" else 0.6)
	m.wall(Mesher.P(b - 2.5, 40.42), Mesher.P(b + 2.5, 40.42), YH)
	if gal:
		m.tube("bright", Mesher.P(b - 2.5, 40.24, 0.94), Mesher.P(b + 2.5, 40.24, 0.94), 0.021, 10, false)
		for u: float in [-2.5, 0.0]: m.tube("bright", Mesher.P(b + u, 40.24, 0.93), Mesher.P(b + u, 40.44, 0.86), 0.012, 6)

## Wall linings in a bay frame: x along the wall, z into the room, half width l.
func _panels(f: Transform3D, l: float, code: String) -> void:
	var z := f.basis.z
	if code == "o":
		m.fbox("oakv", f, -l, l, 0, 2.14, -0.03, 0.0)
		for y: Array in [[0.0, 0.16], [0.86, 0.97], [2.05, 2.16]]: m.fbox("oak", f, -l, l, y[0], y[1], 0.0, 0.028)
		for x: float in [-l / 3, l / 3]: m.fbox("oakv", f, x - 0.05, x + 0.05, 0.16, 2.05, 0.0, 0.026)
		m.fbox("oak", f, -l, l, 2.16, 2.19, -0.01, 0.07)
		m.fbox("cream", f, -l, l, 2.14, YH, -0.03, 0.0)
	else:
		m.fbox("green", f, -l, l, 0, 0.92, -0.03, 0.0)
		m.fbox("rib", f, -l, l, 0, 0.1, 0.0, 0.02)
		m.fbox("oak", f, -l, l, 0.92, 0.985, -0.01, 0.035)
		if code == "s":
			m.fbox("cream", f, -l, l, 0.985, YH, -0.03, 0.0)
			m.fbox("cream", f, -0.03, 0.03, 0.985, YH, 0.0, 0.01)
			for x: float in [-0.055, 0.055]: m.rivet_row(f * Vector3(x, 1.0, 0), f * Vector3(x, 2.4, 0), z, 0.18)
			m.rivet_row(f * Vector3(-l, 2.36, 0), f * Vector3(l, 2.36, 0), z, 0.18)
		else:
			var lo := 1.5 if code == "c" else 1.0; var hi := 2.34; var w := l - 0.22
			m.fbox("cream", f, -l, l, 0.985, lo, -0.03, 0.0); m.fbox("cream", f, -l, l, hi, YH, -0.03, 0.0)
			for s: float in [-1.0, 1.0]: m.fbox("cream", f, minf(s * w, s * l), maxf(s * w, s * l), lo, hi, -0.03, 0.0)
			for e: Array in [[-w - 0.03, w + 0.03, lo - 0.05, lo], [-w - 0.03, w + 0.03, hi, hi + 0.05], [-w - 0.05, -w, lo, hi], [w, w + 0.05, lo, hi], [-0.025, 0.025, lo, hi]]:
				m.fbox("green", f, e[0], e[1], e[2], e[3], -0.06, 0.025)
			m.fbox("oak", f, -w - 0.06, w + 0.06, lo - 0.08, lo - 0.05, 0.0, 0.07)
			var at := func(u: float, t: float) -> Vector3: return f * Vector3(lerpf(-w, w, u), lerpf(lo, hi, t), -0.03)
			_pane("glass", at, 0.0, 0.5, 0, 1, z); _pane("glass", at, 0.5, 1.0, 0, 1, z)

func _inner(b: float, code: String, gal: bool) -> void:
	var l := RI * sin(deg_to_rad(2.5))
	var f := Transform3D(Basis(Mesher.P(b - 90, 1), Vector3.UP, Mesher.P(b, 1)), Mesher.P(b, RI * cos(deg_to_rad(2.5))))
	if code == "g":
		_leaning(b, false, 0.6)
		m.wall(Mesher.P(b - 2.5, 35.58), Mesher.P(b + 2.5, 35.58), YH)
		m.tube("bright", Mesher.P(b - 2.5, 35.76, 0.94), Mesher.P(b + 2.5, 35.76, 0.94), 0.021, 10, false)
		for u: float in [-2.5, 0.0]: m.tube("bright", Mesher.P(b + u, 35.76, 0.93), Mesher.P(b + u, 35.56, 0.86), 0.012, 6)
		return
	if code == "d":
		var w: float = door_widths.get(b, 1.6)
		m.bulkhead("cream", "green", f, -l, l, YH, w, 2.12, -0.06, 0.0)
		for s: float in [-1.0, 1.0]:
			m.fbox("green", f, minf(s * (w / 2 + 0.12), s * l), maxf(s * (w / 2 + 0.12), s * l), 0, 0.92, 0.0, 0.012)
			m.fbox("oak", f, minf(s * (w / 2 + 0.12), s * l), maxf(s * (w / 2 + 0.12), s * l), 0.92, 0.985, 0.0, 0.035)
			m.fbox("hull", f, minf(s * w / 2, s * l), maxf(s * w / 2, s * l), -0.1, YH, -0.12, -0.06)
			m.wall(f * Vector3(s * w / 2, 0, 0), f * Vector3(s * l, 0, 0), YH)
			m.wall(f * Vector3(s * w / 2, 0, 0), f * Vector3(s * w / 2, 0, -0.15), YH)
		m.fbox("hull", f, -w / 2, w / 2, 2.12, YH, -0.12, -0.06)
		m.fbox("brass", f, -w / 2, w / 2, -0.03, 0.004, -0.16, 0.03)
		return
	_panels(f, l, code)
	m.wall(f * Vector3(-l, 0, 0.02), f * Vector3(l, 0, 0.02), YH)
	if code in "os":
		m.fbox("hull", f, -l, l, -0.1, YH, -0.12, -0.05)
	else:
		var lo := 1.45 if code == "c" else 0.95; var w := l - 0.27
		m.fbox("hull", f, -l, l, -0.1, lo, -0.12, -0.05); m.fbox("hull", f, -l, l, 2.39, YH, -0.12, -0.05)
		m.fbox("hull", f, -l, -w, lo, 2.39, -0.12, -0.05); m.fbox("hull", f, w, l, lo, 2.39, -0.12, -0.05)

func _partition(p: Dictionary) -> void:
	var b: float = p["at"]; var rc: float = p.get("r", 37.7); var w: float = p.get("w", 2.3) / 2.0
	var f := Transform3D(Basis(Mesher.P(b, 1), Vector3.UP, Mesher.P(b + 90, 1)), Mesher.P(b, rc))
	var T := 0.07
	var h := 2.2
	var xi := 35.3 - rc; var xo := RG - rc + 0.06; var xt := RT - rc + 0.06
	var slab := func(s: String, pts: Array, t: float) -> void:
		m.prism(s, pts.map(func(e: Vector2) -> Vector3: return f * Vector3(e.x, e.y, t)), f.basis.z * (-2 * t))
	var cap := [Vector2(xi, h)]                            # everything over the opening, up to the vault
	for e: Vector2 in _vault(false, 0.06): cap.append(Vector2(e.x - rc, e.y))
	cap.append(Vector2(lerpf(xo, xt, (h - 0.6) / 1.9), h))
	slab.call("cream", cap, T)
	var right := [Vector2(w, 0), Vector2(xo, 0), Vector2(xo, 0.6), Vector2(lerpf(xo, xt, (h - 0.6) / 1.9), h), Vector2(w, h)]
	if p["kind"] == "steel":
		m.bulkhead("cream", "green", f, xi, w + 0.01, h, w * 2, h - 0.06, -T, T, 0.4)
		slab.call("cream", right, T)
		for s: float in [-1.0, 1.0]:                      # dado and rim on both faces
			var g := Transform3D(Basis(f.basis.x * s, Vector3.UP, f.basis.z * s), f.origin)
			for e: Array in [[xi + 0.2, -w - 0.12], [w + 0.12, xo - 0.1]]:
				var a: float = minf(e[0] * s, e[1] * s); var c: float = maxf(e[0] * s, e[1] * s)
				m.fbox("green", g, a, c, 0, 0.92, T, T + 0.012); m.fbox("oak", g, a, c, 0.92, 0.985, T, T + 0.03)
				m.rivet_row(g * Vector3(a, 2.1, T), g * Vector3(c, 2.1, T), g.basis.z, 0.18)
			if s < 0:
				m.fbox("green", g, -w - 0.1, -w, 0, h - 0.4, T, T + 0.045); m.fbox("green", g, w, w + 0.1, 0, h - 0.4, T, T + 0.045)
				m.fbox("green", g, -w + 0.3, w - 0.3, h - 0.06, h + 0.04, T, T + 0.045)
	else:
		for s: float in [-1.0, 1.0]:
			var x0 := minf(s * (w + 0.11), (xi if s < 0 else xo)); var x1 := maxf(s * (w + 0.11), (xi if s < 0 else xo))
			m.fbox("oakv", f, minf(s * w, s * (w + 0.11)), maxf(s * w, s * (w + 0.11)), 0, h, -T - 0.02, T + 0.02)
			m.fbox("oakv", f, x0, x1, 0, 0.84, -0.03, 0.03)
			m.fbox("oak", f, x0, x1, 0.84, 0.93, -T, T); m.fbox("oak", f, x0, x1, 0, 0.15, -0.05, 0.05)
			if s < 0: m.fbox("oakv", f, xi, xi + 0.32, 0.9, h, -T, T)
			var gl := [Vector2(x0, 0.93), Vector2(x1, 0.93), Vector2(x1, h), Vector2(x0, h)]
			if s > 0: gl = [Vector2(x0, 0.93), Vector2(lerpf(xo, xt, 0.17), 0.93), Vector2(lerpf(xo, xt, 0.84), h), Vector2(x0, h)]
			else: gl[0].x += 0.32; gl[3].x += 0.32
			m.poly("pane", gl.map(func(e: Vector2) -> Vector3: return f * Vector3(e.x, e.y, 0)), f.basis.z)
			var xm: float = (gl[0].x + gl[1].x) / 2
			m.fbox("oakv", f, xm - 0.02, xm + 0.02, 0.93, h, -0.025, 0.025)
		m.fbox("oak", f, xi, xo - 0.85, h - 0.02, h + 0.11, -T - 0.02, T + 0.02)
	m.fbox("brass", f, -w, w, -0.03, 0.005, -0.09, 0.09)
	m.wall(f * Vector3(-w, 0, 0), f * Vector3(xi, 0, 0), YH); m.wall(f * Vector3(w, 0, 0), f * Vector3(xo, 0, 0), YH)
	for s: float in [-w, w]: m.wall(f * Vector3(s, 0, -T), f * Vector3(s, 0, T), h)
