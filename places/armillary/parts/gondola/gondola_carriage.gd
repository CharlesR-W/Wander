@tool
extends Node3D
## The carriage that grips the ribbon and carries the hoops. Origin: the cabin's centre; +Y to the ribbon,
## +Z along the ring's axis. It goes round with the ring while the cabin does not, so from inside you see
## its two claws wheel slowly past the windows.

const Mesher = preload("res://places/armillary/parts/gondola/gondola_mesh.gd")
const HOOP_R := 1.86
const HOOP_Z := 0.5

var clearance := 3.05
var ribbon_t := 1.2
var ribbon_w := 4.5
var wheels: Array[Node3D] = []     # track wheels, turned by the car

func build() -> void:
	Mesher.clear(self)
	wheels.clear()
	var m := Mesher.new()
	var R := HOOP_R + 0.34
	for s: float in [-1.0, 1.0]:
		var c := Vector3(0, 0, s * HOOP_Z)
		# claw: a built-up arc, deep at the crown, thin at the tips, wrapped past the half circle
		m.arc("rib", c, Vector3.RIGHT, Vector3.UP, R, 0.16, 0.03, deg_to_rad(-12), deg_to_rad(192), 48)
		m.arc("rib", c, Vector3.RIGHT, Vector3.UP, R + 0.07, 0.035, 0.14, deg_to_rad(-12), deg_to_rad(192), 48)
		m.arc("rib", c, Vector3.RIGHT, Vector3.UP, R + 0.16, 0.16, 0.03, deg_to_rad(28), deg_to_rad(152), 32)
		m.arc("rib", c, Vector3.RIGHT, Vector3.UP, R + 0.115, 0.035, 0.1, deg_to_rad(28), deg_to_rad(152), 32)
		for deg: float in [-8.0, 34.0, 62.0, 118.0, 146.0, 188.0]:
			var a := deg_to_rad(deg)
			var d := Vector3(cos(a), sin(a), 0)
			var tt := Vector3(-sin(a), cos(a), 0)
			# a pair of bright rollers in a shoe, on the hoop's running face
			for k: float in [-1.0, 1.0]:
				var p := c + d * (HOOP_R + 0.036 + 0.075) + tt * k * 0.1
				m.tube("steel", p - Vector3(0, 0, 0.055), p + Vector3(0, 0, 0.055), 0.075, 16, true)
				m.tube("brass", p - Vector3(0, 0, 0.1), p + Vector3(0, 0, 0.1), 0.02, 10, true)
			for z: float in [-0.075, 0.075]:
				m.box_axes("rib", c + d * (HOOP_R + 0.19) + Vector3(0, 0, z), tt, d, Vector3.BACK, Vector3(0.36, 0.2, 0.018))
		# ties between the two claws
	for deg: float in [12.0, 48.0, 132.0, 168.0]:
		var d := Vector3(cos(deg_to_rad(deg)), sin(deg_to_rad(deg)), 0) * (R + 0.07)
		m.tube("rib", d - Vector3(0, 0, HOOP_Z), d + Vector3(0, 0, HOOP_Z), 0.035, 10)
	# saddle: plates from the claws' crown up to the bogie frame
	var yb := clearance - 0.24
	for s: float in [-1.0, 1.0]:
		for x: float in [-1.0, 1.0]:
			m.prism("rib", PackedVector3Array([Vector3(x * 0.15, R + 0.1, s * HOOP_Z), Vector3(x * 1.3, R * 0.83, s * HOOP_Z), Vector3(x * 1.15, yb, s * HOOP_Z), Vector3(x * 0.2, yb, s * HOOP_Z)]), Vector3(0, 0, s * 0.03))
			m.rivets("rib", Vector3(x * 0.25, yb - 0.06, s * (HOOP_Z + 0.03)), Vector3(x * 1.1, yb - 0.06, s * (HOOP_Z + 0.03)), Vector3(0, 0, s), 0.12, 0.014)
	# bogie: two cross beams the width of the ribbon, two long beams, a jaw at each corner
	var ze := ribbon_w * 0.5 + 0.2
	for x: float in [-1.0, 1.0]:
		m.box("rib", Vector3(x, yb + 0.05, 0), Vector3(0.16, 0.14, ze * 2))
		for s: float in [-1.0, 1.0]:
			var jz := s * ze
			m.box("rib", Vector3(x, clearance + ribbon_t * 0.5, jz), Vector3(0.22, ribbon_t + 0.62, 0.1))
			m.box("rib", Vector3(x, clearance + ribbon_t + 0.24, jz - s * 0.17), Vector3(0.18, 0.1, 0.36))
			m.rivets("rib", Vector3(x, clearance - 0.1, jz + s * 0.05), Vector3(x, clearance + ribbon_t + 0.1, jz + s * 0.05), Vector3(0, 0, s), 0.16, 0.014)
			m.prism("rib", PackedVector3Array([Vector3(x - 0.02, yb - 0.02, jz), Vector3(x - 0.02, yb - 0.02, jz - s * 0.5), Vector3(x - 0.02, yb - 0.26, jz - s * 0.9), Vector3(x - 0.02, yb - 0.3, s * HOOP_Z)]), Vector3(0.04, 0, 0))
			# side guide roller and the keeper on the far face
			var g := Vector3(x + 0.18 * signf(x), clearance + 0.3, s * (ribbon_w * 0.5 + 0.075))
			m.tube("steel", g - Vector3(0, 0.07, 0), g + Vector3(0, 0.07, 0), 0.07, 14, true)
			m.beam("rib", g, Vector3(x, g.y, jz), 0.05, 0.08, Vector3.UP)
			var kp := Vector3(x, clearance + ribbon_t + 0.1, jz - s * 0.28)
			m.tube("steel", kp - Vector3(0, 0, 0.06), kp + Vector3(0, 0, 0.06), 0.095, 16, true)
	for s: float in [-1.0, 1.0]:
		m.box("rib", Vector3(0, yb + 0.05, s * 1.3), Vector3(2.5, 0.12, 0.12))
		m.box("dark", Vector3(0, yb + 0.02, s * 0.86), Vector3(0.9, 0.3, 0.42))     # a traction motor each side
		m.tube("dark", Vector3(-0.62, yb + 0.02, s * 0.86), Vector3(0.62, yb + 0.02, s * 0.86), 0.13, 16, true)
		for x: float in [-0.3, -0.1, 0.1, 0.3]: m.box("rib", Vector3(x, yb + 0.02, s * 0.86), Vector3(0.02, 0.33, 0.45))
	m.finish(self, true)
	# track wheels: separate so they can turn
	for x: float in [-1.0, 1.0]:
		for s: float in [-1.0, 1.0]:
			var w := Node3D.new()
			w.name = "_Wheel"
			add_child(w, true, Node.INTERNAL_MODE_FRONT)
			w.position = Vector3(x * 1.22, clearance - 0.15, s * 1.55)
			var wm := Mesher.new()
			wm.lathe("steel", Vector3(0, 0, -0.06), [Vector2(0.03, 0), Vector2(0.06, 0.0), Vector2(0.06, 0.03), Vector2(0.12, 0.03), Vector2(0.15, 0.0), Vector2(0.15, 0.12), Vector2(0.12, 0.09), Vector2(0.06, 0.09), Vector2(0.06, 0.12), Vector2(0.0, 0.12)], 24, Vector3.BACK)
			for i in 5:
				var d := Vector3(cos(TAU * i / 5), sin(TAU * i / 5), 0) * 0.09
				wm.tube("dark", d - Vector3(0, 0, 0.034), d + Vector3(0, 0, 0.034), 0.016, 8, true)
			wm.finish(w, false)
			wheels.append(w)
			
func turn_wheels(metres: float) -> void:
	for w in wheels:
		w.rotate_object_local(Vector3.BACK, metres / 0.15)
