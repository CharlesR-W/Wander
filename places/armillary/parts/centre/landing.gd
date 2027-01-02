@tool
class_name ArmLanding
extends Node3D
## A glazed landing where a stair turns back on itself. Origin = middle of the floor; the legs join on the +Z side.

const Mesher = preload("res://places/armillary/parts/centre/centre_mesh.gd")

@export var size := Vector3(4.0, 2.35, 1.7)
@export var legs: Array = [-1.05, 1.05]               ## x of each leg's centre line on the +Z side
@export var leg_width := 1.5

func _ready() -> void:
	Mesher.clear(self)
	var m := Mesher.new()
	var w := size.x / 2; var h := size.y; var d := size.z / 2; var U := Vector3.UP
	m.fbox("cork", Transform3D.IDENTITY, -w, w, -0.06, 0, -d, d)
	m.fbox("hull", Transform3D.IDENTITY, -w - 0.06, w + 0.06, -0.2, -0.06, -d - 0.06, d)
	m.fbox("cream", Transform3D.IDENTITY, -w, w, h, h + 0.05, -d, d)
	m.fbox("hull", Transform3D.IDENTITY, -w - 0.06, w + 0.06, h + 0.05, h + 0.12, -d - 0.06, d)
	m.sheet(Vector3(-w, 0, -d), Vector3(w, 0, -d), Vector3(w, 0, d + 0.05), Vector3(-w, 0, d + 0.05), "carpet")
	for s: Array in [[Basis.IDENTITY, size.x, -d, 3], [Basis(U, PI / 2), size.z, -w, 1], [Basis(U, -PI / 2), size.z, -w, 1]]:
		var f := Transform3D(s[0], (s[0] as Basis) * Vector3(0, 0, s[2]))
		var l: float = s[1] / 2
		m.fbox("cream", f, -l, l, 0, 0.5, -0.03, 0); m.fbox("hull", f, -l, l, -0.1, 0.5, -0.07, -0.03)
		m.fbox("oak", f, -l, l, 0.5, 0.53, -0.03, 0.06)
		m.fbox("green", f, -l, l, h - 0.14, h, -0.06, 0.04)
		m.poly("glass", [f * Vector3(-l, 0.5, -0.04), f * Vector3(l, 0.5, -0.04), f * Vector3(l, h, -0.04), f * Vector3(-l, h, -0.04)], f.basis.z)
		for i in int(s[3]) + 1:
			var x := lerpf(-l, l, float(i) / int(s[3]))
			m.fbox("cream", f, x - 0.045, x + 0.045, 0, h, -0.05, 0.07); m.fbox("lattice", f, x - 0.07, x + 0.07, -0.1, h + 0.05, -0.12, -0.05)
			m.rivet_row(f * Vector3(x, 0.55, 0.07), f * Vector3(x, h - 0.15, 0.07), f.basis.z, 0.22)
		m.tube("bright", f * Vector3(-l, 0.92, 0.11), f * Vector3(l, 0.92, 0.11), 0.02, 10)
		m.wall(f * Vector3(-l, 0, 0.03), f * Vector3(l, 0, 0.03), 2.2)
	var xs := [-w]                                          # the +Z side: plates between the legs
	for c: float in legs: xs.append_array([c - leg_width / 2, c + leg_width / 2])
	xs.append(w)
	for i in range(0, xs.size(), 2):
		m.fbox("cream", Transform3D.IDENTITY, xs[i], xs[i + 1], 0, h, d - 0.02, d + 0.03)
		m.fbox("hull", Transform3D.IDENTITY, xs[i] - 0.02, xs[i + 1] + 0.02, -0.1, h + 0.05, d + 0.03, d + 0.07)
		m.wall(Vector3(xs[i], 0, d), Vector3(xs[i + 1], 0, d), 2.2)
	for c: float in legs: m.fbox("brass", Transform3D.IDENTITY, c - leg_width / 2, c + leg_width / 2, -0.01, 0.004, d - 0.04, d + 0.04)
	m.commit(self)
