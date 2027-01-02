@tool
class_name ArmSunHall
extends Node3D
## The Sun: a glazed steel globe with the machine hall in it. Origin = the globe's centre = Deck level.
## Hall floor at `floor_y`, gallery at 0. Bearings in degrees clockwise from north (-Z). See README.md.

const Mesher = preload("res://places/armillary/parts/centre/centre_mesh.gd")

@export var radius := 13.0
@export var floor_y := -4.0
@export var gangways: Array = [150.0, 285.0]        ## bearings; must fall on 15-degree steps (bay centres)
@export var gallery_inner := 9.5
@export var balcony_inner := 7.6                     ## the arrival balcony reaches further in, over this arc:
@export var balcony := Vector2(195, 240)
@export var stair_sweep := 50.0                      ## the stair goes down clockwise from the balcony's far end
@export var inlay_bearings: Array = [14.04, 99.7, 125.6]   ## brass lines in the floor: the three gimbal axes
@export var corona_y := 3.5
@export var corona_radius := 3.7

const LATS := [-80.0, -68.0, -56.0, -44.0, -31.0, -18.2, -9.0, 0.0, 10.0, 20.0, 30.0, 40.0, 50.0, 60.0, 70.0, 80.0]
var m: Mesher

func _ready() -> void:
	Mesher.clear(self)
	m = Mesher.new()
	_globe(); _doors()
	m.commit(self, "Shell")
	m = Mesher.new()
	_floor(); _gallery(); _stair(); _walls()
	m.commit(self, "Hall")
	m = Mesher.new()
	_steps()
	m.commit(self, "Steps")
	for c in get_children(true):
		if c.name.begins_with("_Steps"): c.add_to_group("nav_skip")
	m = Mesher.new()
	_corona()
	m.commit(self, "Corona")

func S(b: float, lat: float, r: float) -> Vector3:      # point on the globe
	return Mesher.P(b, r * cos(deg_to_rad(lat)), r * sin(deg_to_rad(lat)))

func _is_door(b: float) -> bool:
	for g: float in gangways:
		if absf(angle_difference(deg_to_rad(b), deg_to_rad(g))) < deg_to_rad(7.4): return true
	return false

# bar lying on the globe from (b0, l0) to (b1, l1), between radii
func _bar(s: String, b0: float, l0: float, b1: float, l1: float, r0: float, r1: float, w: float, grow := 0.0) -> void:
	var a := S(b0, l0, 1.0); var b := S(b1, l1, 1.0)
	var mid := (a + b).normalized()
	var side := (b - a).cross(mid).normalized() * w / 2
	var g := (b - a).normalized() * grow
	m.prism(s, [a * r0 - side - g, a * r0 + side - g, b * r0 + side + g, b * r0 - side + g], mid * (r1 - r0))

func _globe() -> void:
	var R := radius
	for k in 24:                                         # main ribs
		var b := 7.5 + 15.0 * k
		for i in LATS.size() - 1:
			if LATS[i] >= 70.0 and k % 2 == 1: continue
			var n := 2
			for j in n:
				var l0 := lerpf(LATS[i], LATS[i + 1], float(j) / n); var l1 := lerpf(LATS[i], LATS[i + 1], float(j + 1) / n)
				_bar("cream", b, l0, b, l1, R - 0.44, R - 0.08, 0.035, 0.012)     # web
				_bar("cream", b, l0, b, l1, R - 0.47, R - 0.435, 0.2, 0.012)      # inner flange
				_bar("lattice", b, l0, b, l1, R - 0.1, R + 0.1, 0.22, 0.012)      # outer cap
				if l0 > -19.0 and l0 < 45.0:
					var side := Mesher.P(b + 90, 0.07)
					for sg: float in [-1.0, 1.0]:
						m.rivet_row(S(b, l0, R - 0.47) + side * sg, S(b, l1, R - 0.47) + side * sg, -S(b, (l0 + l1) / 2, 1), 0.2)
	for i in LATS.size():                                 # rings
		var lat: float = LATS[i]
		var heavy := lat in [-44.0, -18.2, 10.0, 40.0, 70.0, 80.0]
		for k in 48:
			var b := 7.5 * k
			if lat == 0.0 and _is_door(b + 3.75): continue
			_bar("green" if heavy else "cream", b, lat, b + 7.5, lat, R - (0.4 if heavy else 0.26), R - 0.08, 0.16 if heavy else 0.07, 0.01)
			_bar("lattice", b, lat, b + 7.5, lat, R - 0.1, R + 0.05, 0.16, 0.01)
			if heavy and lat > -20 and lat < 45 and k % 2 == 1:   # gusset plates where the rings meet the ribs
				var c := S(b, lat, R - 0.475); var nr := -S(b, lat, 1)
				var up := (S(b, lat + 1, 1) - S(b, lat - 1, 1)).normalized(); var sd := Mesher.P(b + 90, 1)
				m.prism("green", [c + up * 0.34, c + sd * 0.27, c - up * 0.34, c - sd * 0.27], nr * 0.018)
				for q: Vector3 in [up * 0.22, sd * 0.17, up * -0.22, sd * -0.17]: m.rivet_row(c + q + nr * 0.018 - sd * 0.01, c + q + nr * 0.018 + sd * 0.01, nr, 0.1)
	for k in 24:                                          # light mullions at mid-bay
		for i in range(2, 13):
			if _is_door(15.0 * k) and LATS[i] >= 0.0 and LATS[i] < 9.0: continue
			_bar("cream", 15.0 * k, LATS[i], 15.0 * k, LATS[i + 1], R - 0.24, R - 0.08, 0.06)
			_bar("lattice", 15.0 * k, LATS[i], 15.0 * k, LATS[i + 1], R - 0.1, R + 0.04, 0.1)
	for i in LATS.size() - 1:                             # panes, each flat, with the green edge of the plate showing
		for k in 48:
			var b0 := 7.5 * k; var b1 := b0 + 7.5
			var l0: float = LATS[i]; var l1: float = LATS[i + 1]
			if _is_door(b0 + 3.75) and l0 >= 0.0 and l0 < 9.0: continue
			var q := [S(b0, l0, R - 0.03), S(b1, l0, R - 0.03), S(b1, l1, R - 0.03), S(b0, l1, R - 0.03)]
			var nr: Vector3 = -((q[0] + q[2]) as Vector3).normalized()
			m.poly("glass", q, nr)
			if l0 > -20 and l0 < 45:
				var c: Vector3 = (q[0] + q[1] + q[2] + q[3]) / 4
				for e in 4:
					var a: Vector3 = q[e]; var d: Vector3 = q[(e + 1) % 4]
					var inn: Vector3 = (c - (a + d) / 2).normalized() * (0.13 if e % 2 == 1 else 0.10)
					m.poly("edge", [a + inn + nr * 0.05, d + inn + nr * 0.05, d + inn + nr * 0.012, a + inn + nr * 0.012], inn.normalized())
	# crown: a closed cap, and the boss the corona hangs from
	m.sweep("green", [Vector2(0.0, R - 0.45), Vector2(2.35, R - 0.72), Vector2(2.35, R - 0.3), Vector2(0.0, R + 0.06)], 0, 360, 7.5)
	m.sweep("brass", m.rect(0.0, 0.55, R - 0.75, R - 0.45), 0, 360, 15)
	m.sweep("lattice", [Vector2(0.0, -R + 0.3), Vector2(2.4, -R + 0.5), Vector2(2.4, -R + 0.15), Vector2(0.0, -R - 0.15)], 0, 360, 7.5)

func _doors() -> void:
	for g: float in gangways:
		var f := Transform3D(Basis(Mesher.P(g + 90, 1), Vector3.UP, -Mesher.P(g, 1)), Mesher.P(g, radius - 0.5))
		m.bulkhead("cream", "green", f, -1.68, 1.68, 2.3, 1.6, 2.15, -0.14, 0.0)
		m.fbox("cream", f, -1.7, 1.7, 2.2, 2.34, -0.5, 0.0)
		for sg: float in [-1.0, 1.0]:                     # sleeve to the gangway
			m.fbox("cream", f, sg * 0.86 - 0.06, sg * 0.86 + 0.06, 0, 2.2, -0.75, -0.1)
			m.fbox("green", f, sg * 1.3 - 0.3, sg * 1.3 + 0.3, 0.25, 0.9, 0.0, 0.012)
			m.fbox("lattice", f, sg * 1.3 - 0.45, sg * 1.3 + 0.45, -0.3, 2.3, -0.62, -0.5)
			m.wall(f * Vector3(sg * 0.8, 0, 0.05), f * Vector3(sg * 0.8, 0, -0.8), 2.2)
			m.wall(f * Vector3(sg * 0.8, 0, 0.05), f * Vector3(sg * 1.75, 0, 0.05), 2.2)
		m.fbox("cream", f, -0.9, 0.9, 2.14, 2.25, -0.75, -0.1)
		m.fbox("lattice", f, -0.95, 0.95, 2.2, 2.34, -0.76, -0.1)
		m.fbox("brass", f, -0.8, 0.8, -0.02, 0.004, -0.08, 0.02)
		var sill := [f * Vector3(-0.8, 0, 0.1), f * Vector3(0.8, 0, 0.1), f * Vector3(0.8, 0, -0.66), f * Vector3(-0.8, 0, -0.66)]
		m.prism("lino", sill.map(func(p: Vector3) -> Vector3: return p + Vector3.DOWN * 0.002), Vector3.DOWN * 0.08)   # floor of the sleeve
		m.sheet(sill[0], sill[1], sill[2], sill[3], "linoleum")

## Straight boards facet by facet, mitred at the joints, as a joiner would lay a round floor.
func _boards(r0: float, r1: float, y: float, step: float) -> void:
	for k in int(360.0 / step):
		var b := step * k; var mid := b + step / 2
		var x := Mesher.P(mid + 90, 1); var z := Mesher.P(mid, 1)
		var q := [Mesher.P(b, r0, y), Mesher.P(b + step, r0, y), Mesher.P(b + step, r1, y), Mesher.P(b, r1, y)]
		m.poly("boards", q, Vector3.UP, q.map(func(p: Vector3) -> Vector2: return Vector2(x.dot(p) + k * 0.37, z.dot(p))))

func _floor() -> void:
	var y := floor_y
	m.sweep("slate", m.rect(0.0, 1.5, y - 0.3, y), 0, 360, 7.5)
	m.sweep("brass", m.rect(1.5, 1.56, y - 0.1, y + 0.002), 0, 360, 7.5)
	_boards(1.56, 7.7, y, 15.0)
	m.sweep("brass", m.rect(7.7, 7.75, y - 0.1, y + 0.002), 0, 360, 5)
	m.sweep("lino", m.rect(7.75, 9.72, y - 0.3, y), 0, 360, 5)
	m.sweep("brass", m.rect(9.72, 9.75, y - 0.1, y + 0.002), 0, 360, 5)
	m.sweep("cork", m.rect(9.75, 11.98, y - 0.3, y), 0, 360, 5)
	m.sweep("rib", m.rect(1.5, 12.3, y - 0.42, y - 0.05 - 0.25), 0, 360, 7.5)
	m.sweep("green", m.rect(11.94, 12.0, y - 0.3, y + 0.12), 0, 360, 7.5)     # kerb
	for b: float in inlay_bearings:
		for s: float in [b, b + 180.0]:
			var f := Transform3D(Basis(Mesher.P(s + 90, 1), Vector3.UP, -Mesher.P(s, 1)), Mesher.P(s, 0, y))
			m.fbox("brass", f, -0.018, 0.018, -0.02, 0.003, -7.7, -1.56)
	# under the floor: girders and the mast to the lower pole (seen only from outside, through the glass)
	for k in 24:
		var b := 7.5 + 15.0 * k
		m.prism("rib", [Mesher.P(b, 1.0, y - 0.4), Mesher.P(b, 12.1, y - 0.4), Mesher.P(b, 11.8, y - 0.9), Mesher.P(b, 1.0, y - 2.2)], Mesher.P(b + 90, 0.08))
	m.sweep("rib", m.rect(0.0, 1.1, -radius + 0.4, y - 0.4), 0, 360, 15)
	for h: float in [-6.6, -7.7, -8.8, -9.9]: m.sweep("green", m.rect(0.0, 3.0 + (h + 9.9) * 0.9, h, h + 0.7), 0, 360, 7.5)
	# collision
	for k in 48:
		var b := 7.5 * k
		for r: Array in [[0.0, 7.72, "wood"], [7.72, 9.74, "linoleum"], [9.74, 12.2, "carpet"]]:
			m.sheet(Mesher.P(b, r[0], y), Mesher.P(b + 7.5, r[0], y), Mesher.P(b + 7.5, r[1], y), Mesher.P(b, r[1], y), r[2])

func _gallery() -> void:
	var gi := gallery_inner; var go := radius - 0.5; var T := 0.3
	m.sweep("cork", m.rect(gi + 0.3, go - 0.32, -0.06, 0), 0, 360, 5)
	m.sweep("lino", m.rect(gi, gi + 0.3, -0.06, 0), 0, 360, 5)
	m.sweep("cream", m.rect(gi, go, -0.12, -0.06), 0, 360, 5)
	m.sweep("green", m.rect(gi - 0.05, gi, -T - 0.05, 0.03), balcony.y, balcony.x + 360, 5)     # fascia
	m.sweep("green", m.rect(go - 0.34, go - 0.3, -0.06, 0.1), 0, 360, 7.5)
	m.sweep("bright", m.rect(go - 0.3, go - 0.02, -0.055, -0.045), 0, 360, 7.5)
	# balcony
	var bi := balcony_inner
	m.sweep("cork", m.rect(bi + 0.25, gi, -0.06, 0), balcony.x, balcony.y, 5)
	m.sweep("lino", m.rect(bi, bi + 0.25, -0.06, 0), balcony.x, balcony.y, 5)
	m.sweep("cream", m.rect(bi, gi, -0.12, -0.06), balcony.x, balcony.y, 5)
	m.sweep("green", m.rect(bi - 0.05, bi, -T - 0.05, 0.03), balcony.x - 0.3, balcony.y + 0.3, 5)
	for b: float in [balcony.x, balcony.y]:
		m.prism("green", [Mesher.P(b, bi, 0.03 if b == balcony.x else 0.0), Mesher.P(b, gi, 0.03 if b == balcony.x else 0.0), Mesher.P(b, gi, -T - 0.05), Mesher.P(b, bi, -T - 0.05)], Mesher.P(b + 90, 0.05 if b == balcony.y else -0.05))
	for k in 24:                                          # cantilever brackets off the ribs, and columns
		var b := 7.5 + 15.0 * k
		var x := Mesher.P(b + 90, 1)
		var tip := gi
		if b > balcony.x and b < balcony.y: tip = bi
		var pts := [Vector2(go + 0.02, -0.12), Vector2(tip, -0.12), Vector2(tip, -0.24)]
		var prev := Vector2(tip, -0.24)
		for i in range(1, 9):                             # curved soffit
			var t := float(i) / 8
			var q := Vector2(lerpf(tip, go - 0.1, t), -0.24 - 1.3 * pow(t, 3.2))
			m.prism("green", [Mesher.P(b, prev.x, -0.12) - x * 0.02, Mesher.P(b, q.x, -0.12) - x * 0.02, Mesher.P(b, q.x, q.y) - x * 0.02, Mesher.P(b, prev.x, prev.y) - x * 0.02], x * 0.04)
			m.beam("green", Mesher.P(b, prev.x, prev.y), Mesher.P(b, q.x, q.y), 0.15, 0.025)
			prev = q
		if k % 2 == 0:
			var c := Mesher.P(b, gi + 0.12, floor_y)
			m.tube("cream", c, c + Vector3.UP * (-floor_y - 0.2), 0.07, 14, false)
			m.tube("green", c, c + Vector3.UP * 0.9, 0.078, 14)
			m.tube("green", c, c + Vector3.UP * 0.05, 0.16, 14)
			m.tube("green", c + Vector3.UP * (-floor_y - 0.42), c + Vector3.UP * (-floor_y - 0.22), 0.12, 14)
			for a in 4: m.wall(c + Mesher.P(a * 90, 0.12), c + Mesher.P(a * 90 + 90, 0.12), 3.5)
	for k in 24:                                          # fascia rivets
		var b0 := 15.0 * k; var ri := gi - 0.05
		if b0 + 7.5 > balcony.x and b0 + 7.5 < balcony.y: ri = bi - 0.05
		for j in 3: m.rivet_row(Mesher.P(b0 + j * 5, ri * 0.9995, -0.3), Mesher.P(b0 + j * 5 + 5, ri * 0.9995, -0.3), -Mesher.P(b0 + j * 5 + 2.5, 1), 0.22)
	# balustrades
	var st := balcony.y
	_rail_arc(gi - 0.02, st + 0.0, balcony.x + 360.0)
	_rail_arc(bi - 0.02, balcony.x, st)
	_rail(Mesher.P(balcony.x, bi - 0.02), Mesher.P(balcony.x, gi - 0.02))
	m.wall(Mesher.P(balcony.x, bi), Mesher.P(balcony.x, gi), 1.2)
	_rail(Mesher.P(st, bi - 0.02), Mesher.P(st, bi + 0.16))
	for k in 48:
		var b := 7.5 * k
		for r: Array in [[gi + 0.3, go, "carpet"], [gi, gi + 0.3, "linoleum"]]:
			m.sheet(Mesher.P(b, r[0]), Mesher.P(b + 7.5, r[0]), Mesher.P(b + 7.5, r[1]), Mesher.P(b, r[1]), r[2])
	for k in 9:
		var b := lerpf(balcony.x, balcony.y, k / 9.0); var c := lerpf(balcony.x, balcony.y, (k + 1) / 9.0)
		m.sheet(Mesher.P(b, bi), Mesher.P(c, bi), Mesher.P(c, gi + 0.01), Mesher.P(b, gi + 0.01), "carpet")

func _post(p: Vector3, h := 1.0) -> void:
	m.tube("cream", p, p + Vector3.UP * (h - 0.02), 0.02, 8, false)
	m.tube("cream", p, p + Vector3.UP * 0.03, 0.045, 8)

func _rail(a: Vector3, b: Vector3) -> void:
	_post(a); _post(b)
	for h: float in [0.24, 0.47, 0.7]: m.tube("cream", a + Vector3.UP * h, b + Vector3.UP * h, 0.011, 6, false)
	m.beam("oak", a + Vector3.UP, b + Vector3.UP, 0.075, 0.045)

func _rail_arc(r: float, b0: float, b1: float) -> void:
	var k := ceili((b1 - b0) * r / 57.3 / 1.1)
	for i in k + 1: _post(Mesher.P(lerpf(b0, b1, float(i) / k), r))
	var w := ceili((b1 - b0) / 2.5)
	for i in w:
		var a := Mesher.P(lerpf(b0, b1, float(i) / w), r); var c := Mesher.P(lerpf(b0, b1, float(i + 1) / w), r)
		for h: float in [0.24, 0.47, 0.7]: m.tube("cream", a + Vector3.UP * h, c + Vector3.UP * h, 0.011, 6, false)
		m.wall(a, c, 1.2)
	m.sweep("oak", m.rect(r - 0.037, r + 0.037, 0.98, 1.025), b0, b1)

# ---- the curved stair: r 7.8 to 9.3, from the balcony's far end down and round
func _stair() -> void:
	var r0 := 7.84; var r1 := 9.28; var b0 := balcony.y; var b1 := b0 + stair_sweep; var H := -floor_y
	var n := 24
	for i in n:
		var t0 := float(i) / n; var t1 := float(i + 1) / n
		var c0 := lerpf(b0, b1, t0); var c1 := lerpf(b0, b1, t1)
		for r: float in [r0, r1]:                         # plate stringers
			var out := Mesher.P((c0 + c1) / 2, 0.03 if r == r1 else -0.03)
			m.prism("green", [Mesher.P(c0, r, -t0 * H + 0.06), Mesher.P(c1, r, -t1 * H + 0.06), Mesher.P(c1, r, maxf(-t1 * H - 0.3, floor_y)), Mesher.P(c0, r, -t0 * H - 0.3)], out)
			var rr := r + (-0.02 if r == r0 else 0.02)
			var a := Mesher.P(c0, rr, -t0 * H); var b := Mesher.P(c1, rr, -t1 * H)
			if i % 3 == 0: _post(a, 0.98)
			for h: float in [0.24, 0.47, 0.7]: m.tube("cream", a + Vector3.UP * h, b + Vector3.UP * h, 0.011, 6, false)
			m.beam("oak", a + Vector3.UP * 0.98, b + Vector3.UP * 0.98, 0.07, 0.045)
			m.wall(a, b, 1.2, -0.3)
		m.sheet(Mesher.P(c0, r0, -t0 * H), Mesher.P(c1, r0, -t1 * H), Mesher.P(c1, r1, -t1 * H), Mesher.P(c0, r1, -t0 * H), "wood")
	for r: float in [r0 - 0.02, r1 + 0.02]: _post(Mesher.P(b1, r, floor_y), 0.98)
	# landing lip between gallery edge, stair and balcony
	m.prism("green", [Mesher.P(b0, r1, 0.0), Mesher.P(b0, gallery_inner, 0.0), Mesher.P(b0 + 0.5, gallery_inner, 0.0), Mesher.P(b0 + 0.5, r1, 0.0)], Vector3.DOWN * 0.3)

func _steps() -> void:
	var r0 := 7.84; var r1 := 9.28; var H := -floor_y; var n := 23
	var rise := H / n
	for i in range(1, n):
		var c0 := balcony.y + stair_sweep * (i - 1) / (n - 1); var c1 := balcony.y + stair_sweep * i / (n - 1)
		var y := -rise * i
		# tread nosing line falls on the walking ramp
		m.prism("oak", [Mesher.P(c0 - 0.15, r0, y), Mesher.P(c0 - 0.15, r1, y), Mesher.P(c1, r1, y), Mesher.P(c1, r0, y)], Vector3.DOWN * 0.045)
		m.prism("brass", [Mesher.P(c1 - 0.2, r0 + 0.1, y + 0.003), Mesher.P(c1 - 0.2, r1 - 0.1, y + 0.003), Mesher.P(c1, r1 - 0.1, y + 0.003), Mesher.P(c1, r0 + 0.1, y + 0.003)], Vector3.DOWN * 0.01)

func _walls() -> void:
	for k in 48:
		var b := 7.5 * k; var c := b + 7.5
		m.wall(Mesher.P(b, 11.97, floor_y), Mesher.P(c, 11.97, floor_y), 3.9)
		if not _is_door(b + 3.75): m.wall(Mesher.P(b, 12.2), Mesher.P(c, 12.2), 3.0)

## The one big lamp: a brass and cream hoop with opal bowls, hung from the crown over the still point.
func _corona() -> void:
	var y := corona_y; var R := corona_radius
	m.sweep("cream", m.rect(R - 0.02, R + 0.02, y - 0.13, y + 0.13), 0, 360, 5)
	m.sweep("brass", m.rect(R - 0.07, R + 0.07, y + 0.12, y + 0.15), 0, 360, 5)
	m.sweep("brass", m.rect(R - 0.07, R + 0.07, y - 0.15, y - 0.12), 0, 360, 5)
	m.sweep("brass", m.rect(0.9, 0.96, y + 2.3, y + 2.42), 0, 360, 10)
	for k in 12:
		var b := 30.0 * k
		var p := Mesher.P(b, R, y)
		m.tube("brass", p + Vector3.DOWN * 0.12, p + Vector3.DOWN * 0.27, 0.035, 10)
		m.tube("brass", p + Vector3.DOWN * 0.24, p + Vector3.DOWN * 0.3, 0.085, 14)
		m.ball("opal", p + Vector3.DOWN * 0.47, 0.2)
		if k % 2 == 0:
			m.tube("brass", p + Vector3.UP * 0.14, Mesher.P(b, 0.93, y + 2.36), 0.014, 8, false)
			m.tube("rib", Mesher.P(b, 0.93, y + 2.4), Mesher.P(b, 0.4, radius - 0.7), 0.01, 6, false)
