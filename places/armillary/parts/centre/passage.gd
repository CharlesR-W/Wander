@tool
class_name ArmPassage
extends Node3D
## A glazed steel passage between two floor points: level = gangway or bridge, sloping = enclosed stair.
## `from` and `to` are the middle of the floor at each end, in this node's space.

const Mesher = preload("res://places/armillary/parts/centre/centre_mesh.gd")

@export var from := Vector3.ZERO
@export var to := Vector3(0, 0, -6)
@export var width := 1.5
@export var height := 2.35
@export var bay := 1.6                       ## frame spacing
@export var rails := true
@export var tread := "oak"
@export var top_flat := 0.14                 ## stairs: level floor at the top end, so nothing it meets overhangs the ramp as a lip
@export var top_lift := 0.0                  ## extra roof height gained by the top end: with a long top_flat the ramp is steeper than the roof line and the shoulders get too low

func _ready() -> void:
	Mesher.clear(self)
	var m := Mesher.new()
	var d := to - from
	var run := Vector2(d.x, d.z).length()
	var z := Vector3(d.x, 0, d.z) / run
	var x := z.cross(Vector3.UP)
	var w := width / 2
	var stairs := absf(d.y) > 0.05
	# half section: floor edge, top of dado, shoulder, roof edge
	var sec := [Vector2(w, 0), Vector2(w, 0.5), Vector2(w - 0.1, height - 0.6), Vector2(w - 0.5, height)]
	var q := func(t: float, p: Vector2, sg: float) -> Vector3:
		var up := p.y + (top_lift * (t if d.y > 0 else 1.0 - t) if p.y > 1.0 and p.y > height - 0.7 else 0.0)
		return from + d * t + x * p.x * sg + Vector3.UP * up
	var k := maxi(1, roundi(run / bay))
	for sg: float in [-1.0, 1.0]:
		for j in 3:
			var p: Vector2 = sec[j]; var o: Vector2 = sec[j + 1]
			var nr := ((q.call(0, o, sg) - q.call(0, p, sg)) as Vector3).cross(d).normalized()
			if nr.dot(x * -sg) < 0: nr = -nr
			for i in k:
				var a: Array = [q.call(float(i) / k, p, sg), q.call(float(i + 1) / k, p, sg), q.call(float(i + 1) / k, o, sg), q.call(float(i) / k, o, sg)]
				if j == 0:
					m.prism("cream", a, -nr * 0.03)
					m.poly("hull", a.map(func(e: Vector3) -> Vector3: return e - nr * 0.06), -nr)
				else:
					m.poly("glass", a.map(func(e: Vector3) -> Vector3: return e - nr * 0.05), nr)
			m.beam("lattice", q.call(0, o, sg), q.call(1, o, sg), 0.07, 0.07)
			for i in k + 1:
				var e0: Vector3 = q.call(float(i) / k, p, sg) - nr * 0.02; var e1: Vector3 = q.call(float(i) / k, o, sg) - nr * 0.02
				var g := (e1 - e0).normalized() * 0.03
				m.beam("cream", e0 - g, e1 + g, 0.07, 0.13, z if absf(nr.y) > 0.9 else nr)
				m.beam("lattice", e0 - g - nr * 0.07, e1 + g - nr * 0.07, 0.12, 0.06, nr)
				if j == 1 and i > 0 and i < k: m.rivet_row(e0 + nr * 0.065, e1 + nr * 0.065, nr, 0.22)
		m.beam("oak", q.call(0, Vector2(w - 0.01, 0.52), sg), q.call(1, Vector2(w - 0.01, 0.52), sg), 0.09, 0.03)
		if rails:
			m.tube("bright", q.call(0, Vector2(w - 0.1, 0.92), sg), q.call(1, Vector2(w - 0.1, 0.92), sg), 0.02, 10)
			for i in k + 1: m.tube("bright", q.call(float(i) / k, Vector2(w - 0.1, 0.9), sg), q.call(float(i) / k, Vector2(w + 0.02, 0.84), sg), 0.011, 6)
		m.sheet(q.call(0, Vector2(w - 0.03, -0.1), sg), q.call(1, Vector2(w - 0.03, -0.1), sg), q.call(1, Vector2(w - 0.03, 2.1), sg), q.call(0, Vector2(w - 0.03, 2.1), sg))
	# roof strip with its conduit, and the floor
	var r := w - 0.5
	m.prism("cream", [q.call(0, Vector2(r, height), -1), q.call(0, Vector2(r, height), 1), q.call(1, Vector2(r, height), 1), q.call(1, Vector2(r, height), -1)], Vector3.UP * 0.04)
	m.prism("hull", [q.call(0, Vector2(r + 0.05, height + 0.045), -1), q.call(0, Vector2(r + 0.05, height + 0.045), 1), q.call(1, Vector2(r + 0.05, height + 0.045), 1), q.call(1, Vector2(r + 0.05, height + 0.045), -1)], Vector3.UP * 0.05)
	m.tube("brass", q.call(0, Vector2(r * 0.55, height - 0.03), 1), q.call(1, Vector2(r * 0.55, height - 0.03), 1), 0.012, 6)
	for i in range(0, k + 1): m.beam("cream", q.call(float(i) / k, Vector2(r + 0.02, height), -1), q.call(float(i) / k, Vector2(r + 0.02, height), 1), 0.07, 0.1)
	var drop := 0.0 if not stairs else 0.22
	m.prism("hull", [q.call(0, Vector2(w + 0.06, -0.06 - drop), -1), q.call(0, Vector2(w + 0.06, -0.06 - drop), 1), q.call(1, Vector2(w + 0.06, -0.06 - drop), 1), q.call(1, Vector2(w + 0.06, -0.06 - drop), -1)], Vector3.DOWN * 0.07)
	if stairs:                                            # the walking ramp under the treads
		var hi_t := 1.0 if d.y > 0 else 0.0; var lo_t := 1.0 - hi_t
		var l0: Vector3 = q.call(lo_t, Vector2(w, 0), -1); var l1: Vector3 = q.call(lo_t, Vector2(w, 0), 1)
		var h0: Vector3 = q.call(hi_t, Vector2(w, 0), -1); var h1: Vector3 = q.call(hi_t, Vector2(w, 0), 1)
		var back := z * (-top_flat if d.y > 0 else top_flat)
		m.sheet(l0, l1, h1 + back, h0 + back, "wood")
		m.sheet(h0 + back, h1 + back, h1, h0, "wood")
	else: m.sheet(q.call(0, Vector2(w, 0), -1), q.call(0, Vector2(w, 0), 1), q.call(1, Vector2(w, 0), 1), q.call(1, Vector2(w, 0), -1), "linoleum")
	if not stairs:
		m.prism("lino", [q.call(0, Vector2(w, 0), -1), q.call(0, Vector2(w, 0), 1), q.call(1, Vector2(w, 0), 1), q.call(1, Vector2(w, 0), -1)], Vector3.DOWN * 0.06)
	else:
		for sg: float in [-1.0, 1.0]:                     # closed stringers
			m.prism("green", [q.call(0, Vector2(w, 0.1), sg), q.call(1, Vector2(w, 0.1), sg), q.call(1, Vector2(w, -0.28), sg), q.call(0, Vector2(w, -0.28), sg)], x * sg * -0.035)
	m.commit(self)
	if stairs:
		m = Mesher.new()
		var lo := from if d.y > 0 else to; var hi := to if d.y > 0 else from
		var e := hi - lo; var c := roundi(e.y / 0.176)
		if top_flat > 0.2:                            # a real platform: the treads stop short of it
			var lvl := Vector3(e.x, 0, e.z).normalized() * top_flat
			m.prism(tread, [hi + x * (w - 0.03), hi - x * (w - 0.03), hi - lvl - x * (w - 0.03), hi - lvl + x * (w - 0.03)], Vector3.DOWN * 0.05)
			m.beam("brass", hi - lvl - x * (w - 0.1) - Vector3.UP * 0.006, hi - lvl + x * (w - 0.1) - Vector3.UP * 0.006, 0.05, 0.018)
			m.prism("rib", [hi - lvl - x * (w - 0.03), hi - lvl + x * (w - 0.03), hi - lvl + x * (w - 0.03) + Vector3.DOWN * e.y / c, hi - lvl - x * (w - 0.03) + Vector3.DOWN * e.y / c], lvl * 0.03)
			e -= lvl; run -= top_flat
		for i in range(0, c):
			var f := Transform3D(Basis(x, Vector3.UP, x.cross(Vector3.UP)), lo + e * (float(i) / c))
			if f.basis.z.dot(e) > 0: f.basis = Basis(-x, Vector3.UP, -f.basis.z)     # -Z goes up the stair
			var tr := run / c
			m.fbox(tread, f, -w + 0.03, w - 0.03, -0.04, 0, -tr - 0.01, 0.0)
			if i == 0: continue                       # the lowest is just floor
			m.fbox("brass", f, -w + 0.1, w - 0.1, -0.02, 0.003, -0.05, 0.004)
			m.fbox("rib", f, -w + 0.03, w - 0.03, -e.y / c, -0.03, -0.03, -0.015)
		m.commit(self, "Steps")
		for n in get_children(true):
			if n.name.begins_with("_Steps"): n.add_to_group("nav_skip")
