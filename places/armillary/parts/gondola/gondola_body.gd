@tool
extends Node3D
## The cabin's shell and fittings, built as two meshes (opaque, glass). Origin: floor level, middle of the
## cabin; +Z is the door end. An eight-sided section (floor 1.9 m wide, 2.5 m at the sill, 2.4 m end to end)
## so the lower panes lean in and you can look down past your feet. Two hoops lean with the ring's axis:
## they turn in the carriage's rollers while the cabin stays level.

const Mesher = preload("res://places/armillary/parts/gondola/gondola_mesh.gd")
const HOOP_R := 1.86
const HOOP_Z := 0.5
const CY := 1.25
const ZE := 1.2              ## half length to the end frames' middle
const DOOR_W := 0.57         ## half the doorway
const DOOR_H := 2.06
## Section, from the floor round the +X side to the roof.
const SEC := [Vector2(0.95, 0.0), Vector2(1.27, 0.68), Vector2(1.27, 1.92), Vector2(0.84, 2.5)]

## Lean of the ring's axis in radians (GondolaRing.lean()); the car sets it.
@export var lean := 0.4:
	set(v):
		lean = v
		if is_node_ready(): build()

func _ready() -> void:
	build()

func build() -> void:
	Mesher.clear(self)
	var m := Mesher.new()
	_floor(m)
	_shell(m)
	_roof(m)
	_ends(m)
	_hoops(m)
	_furniture(m)
	m.finish(self, true)

func _v(p: Vector2, sx: float, z: float) -> Vector3:
	return Vector3(p.x * sx, p.y, z)

func _floor(m: Mesher) -> void:
	# cork round a glass panel 0.94 x 1.1 m, in a bright steel rim with two bars under it
	var gx := 0.47; var z0 := -0.5; var z1 := 0.6
	m.box("cork", Vector3(0, -0.02, (-1.2 + z0) * 0.5), Vector3(1.9, 0.04, z0 + 1.2))
	m.box("cork", Vector3(0, -0.02, (1.2 + z1) * 0.5), Vector3(1.9, 0.04, 1.2 - z1))
	for s: float in [-1.0, 1.0]:
		m.box("cork", Vector3(s * (gx + 0.95) * 0.5, -0.02, (z0 + z1) * 0.5), Vector3(0.95 - gx, 0.04, z1 - z0))
		m.box("steel", Vector3(s * gx, -0.02, (z0 + z1) * 0.5), Vector3(0.05, 0.044, z1 - z0 + 0.05))
		m.box("dark", Vector3(s * 0.157, -0.085, (z0 + z1) * 0.5), Vector3(0.035, 0.07, z1 - z0))
		m.box("dark", Vector3(s * 0.9, -0.1, 0), Vector3(0.1, 0.12, 2.44))
		m.box("dark", Vector3(s * (gx + 0.03), -0.1, 0), Vector3(0.05, 0.12, 2.44))
		for z: float in [z0, z1]:
			m.rivets("steel", Vector3(-gx, 0.0, z), Vector3(gx, 0.0, z), Vector3.UP, 0.19, 0.007)
	for z: float in [z0, z1]:
		m.box("steel", Vector3(0, -0.02, z), Vector3(0.94, 0.044, 0.05))
		m.box("dark", Vector3(0, -0.1, z), Vector3(1.9, 0.12, 0.05))
	m.box("dark", Vector3(0, -0.085, 0.05), Vector3(0.94, 0.07, 0.035))
	m.pane([Vector3(-gx, -0.025, z0), Vector3(gx, -0.025, z0), Vector3(gx, -0.025, z1), Vector3(-gx, -0.025, z1)], 0.04)
	# closing plates under the cork
	for s: float in [-1.0, 1.0]:
		m.box("dark", Vector3(s * 0.71, -0.055, 0), Vector3(0.44, 0.02, 2.4))

## The long sides: three bays of three panes, ribs dark outside and cream inside.
func _shell(m: Mesher) -> void:
	var zs := [-ZE, -0.4, 0.4, ZE]
	for s: float in [-1.0, 1.0]:
		for k in 3:
			var a: Vector2 = SEC[k]; var b: Vector2 = SEC[k + 1]
			var d := (b - a).normalized()
			var nrm := Vector3(d.y * s, -d.x, 0)
			for z: float in zs:
				var w := 0.08 if absf(z) > 1.0 else 0.065
				m.beam("dark", _v(a, s, z) + nrm * 0.045, _v(b, s, z) + nrm * 0.045, w, 0.06, nrm)
				m.beam("cream", _v(a, s, z) - nrm * 0.02, _v(b, s, z) - nrm * 0.02, w + 0.02, 0.05, nrm)
				m.rivets("cream", _v(a, s, z) - nrm * 0.045, _v(b, s, z) - nrm * 0.045, -nrm, 0.14, 0.0075)
			for i in 3:
				var zz0: float = zs[i] + 0.03; var zz1: float = zs[i + 1] - 0.03
				m.pane([_v(a, s, zz0), _v(a, s, zz1), _v(b, s, zz1), _v(b, s, zz0)], 0.035)
		for k in [0, 1, 2, 3]:       # the long rails at the section's corners
			var p: Vector2 = SEC[k]
			var h := 0.07
			m.box("dark", Vector3((p.x + 0.035) * s, p.y, 0), Vector3(0.07, h, 2.4))
			m.box("cream", Vector3((p.x - 0.015) * s, p.y + (0.02 if k == 0 else 0.0), 0), Vector3(0.05, h + 0.015, 2.4))
		# brass hand rail on brackets
		m.tube("brass", Vector3(s * 1.13, 1.0, -1.12), Vector3(s * 1.13, 1.0, 0.62 if s > 0 else 0.95), 0.017, 10, true)
		for z: float in [-0.4, 0.4]:
			m.tube("brass", Vector3(s * 1.13, 1.0, z), Vector3(s * 1.24, 0.97, z), 0.011, 8)
			m.lathe("brass", Vector3(s * 1.25, 0.97, z), [Vector2(0.03, 0), Vector2(0.03, 0.006), Vector2(0.012, 0.012)], 10, Vector3(-s, 0, 0))

func _roof(m: Mesher) -> void:
	# solid cream spine with the lamp; a pane each side of it, so the ribbon shows overhead
	m.box("cream", Vector3(0, 2.49, 0), Vector3(0.5, 0.05, 2.4))
	m.box("dark", Vector3(0, 2.545, 0), Vector3(0.56, 0.05, 2.46))
	for s: float in [-1.0, 1.0]:
		m.pane([Vector3(s * 0.25, 2.5, -1.18), Vector3(s * 0.25, 2.5, 1.18), Vector3(s * 0.84, 2.5, 1.18), Vector3(s * 0.84, 2.5, -1.18)], 0.035)
		m.rivets("cream", Vector3(s * 0.21, 2.465, -1.15), Vector3(s * 0.21, 2.465, 1.15), Vector3.DOWN, 0.14, 0.008)
	for z: float in [-ZE, -0.4, 0.4, ZE]:
		m.box("dark", Vector3(0, 2.53, z), Vector3(1.7, 0.05, 0.065))
		m.box("cream", Vector3(0, 2.475, z), Vector3(1.7, 0.045, 0.085))
	# the lamp: green enamel shade, white inside, on a short brass stem
	m.tube("brass", Vector3(0, 2.465, 0), Vector3(0, 2.3, 0), 0.011, 8)
	m.lathe("brass", Vector3(0, 2.44, 0), [Vector2(0.02, 0), Vector2(0.05, 0.02), Vector2(0.05, 0.03)], 14)
	var sh := [Vector2(0.15, 2.17), Vector2(0.135, 2.215), Vector2(0.085, 2.26), Vector2(0.035, 2.285), Vector2(0.028, 2.32), Vector2(0.0, 2.325)]
	m.lathe("enamel", Vector3.ZERO, sh, 24)
	var inner := []
	for p: Vector2 in sh.slice(0, 4): inner.append(Vector2(p.x - 0.004, p.y - 0.003))
	inner.reverse()
	m.lathe("white", Vector3.ZERO, inner, 24)
	# wire guard under the shade
	for i in 6:
		var a := TAU * i / 6
		var d := Vector3(cos(a), 0, sin(a))
		m.tube("steel", d * 0.1 + Vector3.UP * 2.2, d * 0.075 + Vector3.UP * 2.11, 0.0025, 4)
		m.tube("steel", d * 0.075 + Vector3.UP * 2.11, Vector3.UP * 2.085, 0.0025, 4)

func _ends(m: Mesher) -> void:
	for e: float in [-1.0, 1.0]:
		var z := e * ZE
		var n := Vector3(0, 0, e)
		# sill and lintel
		m.box("dark", Vector3(0, -0.01, z + e * 0.045), Vector3(2.0, 0.1, 0.07))
		m.box("dark", Vector3(0, 2.5, z + e * 0.045), Vector3(1.75, 0.1, 0.07))
		if e < 0:
			# the blind end behind the bench: painted to the back rail, three panes above
			_panel(m, [Vector2(-0.95, 0), Vector2(0.95, 0), Vector2(1.24, 0.68), Vector2(1.24, 0.92), Vector2(-1.24, 0.92), Vector2(-1.24, 0.68)], z)
			m.box("dark", Vector3(0, 0.95, z + e * 0.045), Vector3(2.5, 0.07, 0.06))
			m.box("cream", Vector3(0, 0.95, z - e * 0.02), Vector3(2.5, 0.08, 0.05))
			for x: float in [-0.42, 0.42]:
				m.box("dark", Vector3(x, 1.72, z + e * 0.045), Vector3(0.065, 1.5, 0.06))
				m.box("cream", Vector3(x, 1.72, z - e * 0.02), Vector3(0.085, 1.5, 0.05))
				m.rivets("cream", Vector3(x, 1.0, z - e * 0.045), Vector3(x, 2.44, z - e * 0.045), -n, 0.14, 0.0075)
			m.pane([Vector3(-0.39, 0.98, z), Vector3(0.39, 0.98, z), Vector3(0.39, 2.46, z), Vector3(-0.39, 2.46, z)], 0.035)
			for s: float in [-1.0, 1.0]:
				m.pane([Vector3(s * 0.45, 0.98, z), Vector3(s * 1.24, 0.98, z), Vector3(s * 1.24, 1.92, z), Vector3(s * 0.84, 2.46, z), Vector3(s * 0.45, 2.46, z)], 0.035)
		else:
			# the door end: posts each side of the doorway, glass beyond them, a transom over it
			for s: float in [-1.0, 1.0]:
				m.box("dark", Vector3(s * (DOOR_W + 0.045), 1.25, z + e * 0.035), Vector3(0.09, 2.5, 0.05))
				m.box("cream", Vector3(s * (DOOR_W + 0.05), 1.25, z - e * 0.02), Vector3(0.1, 2.5, 0.05))
				m.rivets("cream", Vector3(s * (DOOR_W + 0.07), 0.05, z - e * 0.045), Vector3(s * (DOOR_W + 0.07), 2.44, z - e * 0.045), -n, 0.14, 0.0075)
				_panel(m, [Vector2(s * 0.67, 0), Vector2(s * 0.95, 0), Vector2(s * 1.24, 0.68), Vector2(s * 1.24, 0.92), Vector2(s * 0.67, 0.92)], z)
				m.box("cream", Vector3(s * 0.94, 0.95, z - e * 0.02), Vector3(0.6, 0.08, 0.05))
				m.pane([Vector3(s * 0.67, 0.98, z), Vector3(s * 1.24, 0.98, z), Vector3(s * 1.24, 1.92, z), Vector3(s * 0.84, 2.46, z), Vector3(s * 0.67, 2.46, z)], 0.035)
			m.box("dark", Vector3(0, DOOR_H + 0.05, z + e * 0.035), Vector3(DOOR_W * 2, 0.1, 0.05))
			m.box("cream", Vector3(0, DOOR_H + 0.05, z - e * 0.02), Vector3(DOOR_W * 2, 0.1, 0.05))
			m.pane([Vector3(-DOOR_W, DOOR_H + 0.1, z), Vector3(DOOR_W, DOOR_H + 0.1, z), Vector3(DOOR_W, 2.46, z), Vector3(-DOOR_W, 2.46, z)], 0.035)
			# door track inside, above the leaves, and the sill plate
			m.box("brass", Vector3(0, DOOR_H + 0.035, 1.11), Vector3(1.76, 0.05, 0.085))
			m.box("steel", Vector3(0, -0.012, 1.25), Vector3(DOOR_W * 2, 0.024, 0.1))

func _panel(m: Mesher, pts: Array, z: float) -> void:
	var q := PackedVector3Array()
	for p: Vector2 in pts: q.append(Vector3(p.x, p.y, z - 0.02))
	m.prism("green", q, Vector3(0, 0, 0.04))

func _hoops(m: Mesher) -> void:
	var a := Vector3(0, sin(lean), cos(lean))       # the ring's axis, seen from the cabin
	var w := Vector3(0, cos(lean), -sin(lean))
	var c := Vector3(0, CY, 0)
	for s: float in [-1.0, 1.0]:
		var hc := c + a * s * HOOP_Z
		m.arc("dark", hc, Vector3.RIGHT, w, HOOP_R, 0.11, 0.05, 0.0, TAU, 72)
		m.arc("dark", hc, Vector3.RIGHT, w, HOOP_R - 0.05, 0.03, 0.06, 0.0, TAU, 72)
		m.arc("steel", hc, Vector3.RIGHT, w, HOOP_R + 0.028, 0.05, 0.012, 0.0, TAU, 72)   # the polished running face
		# struts from the cabin's corners out to the hoop, at whatever height the leaning hoop passes them
		for sx: float in [-1.0, 1.0]:
			for k: int in [0, 1, 2, 3]:
				var p: Vector2 = SEC[k]
				var rel := Vector2(p.x * sx, p.y - CY)
				var phi := atan2(rel.y, rel.x)
				var h := hc + (Vector3.RIGHT * cos(phi) + w * sin(phi)) * (HOOP_R - 0.06)
				var foot := Vector3(p.x * sx, p.y, clampf(h.z, -1.18, 1.18))
				m.beam("dark", foot, h, 0.045, 0.06, a)
				m.box("dark", foot + Vector3(0.05 * sx, 0, 0), Vector3(0.07, 0.11, 0.16))

func _furniture(m: Mesher) -> void:
	# bench across the blind end: oak slats on a grey-green locker, a blanket folded on it
	m.box("green", Vector3(0, 0.2, -1.0), Vector3(1.86, 0.4, 0.34))
	m.box("rubber", Vector3(0, 0.04, -0.825), Vector3(1.86, 0.08, 0.02))
	for x: float in [-0.47, 0.47]:    # two locker doors with brass pulls
		m.box("green", Vector3(x, 0.235, -0.822), Vector3(0.84, 0.25, 0.018))
		m.box("brass", Vector3(x, 0.3, -0.805), Vector3(0.1, 0.018, 0.018))
	for i in 4:
		m.box("oak", Vector3(0, 0.432, -1.11 + i * 0.108), Vector3(2.02, 0.032, 0.098))
	for i in 2:
		m.box_axes("oak", Vector3(0, 0.64 + i * 0.13, -1.145 - i * 0.012), Vector3.RIGHT, Vector3(0, 0.995, -0.1), Vector3(0, 0.1, 0.995), Vector3(2.2, 0.11, 0.026))
	m.box("wool", Vector3(-0.62, 0.475, -0.96), Vector3(0.52, 0.052, 0.36))
	m.box("wool", Vector3(-0.63, 0.515, -0.965), Vector3(0.49, 0.03, 0.34))
	m.box("oat", Vector3(-0.63, 0.515, -0.84), Vector3(0.494, 0.034, 0.05))
	# ledge on the blind end's right, over the bench's end: flask, cup, a folded chart
	m.box("oak", Vector3(0.93, 0.965 + 0.03, -1.03), Vector3(0.56, 0.028, 0.26))
	m.tube("brass", Vector3(0.66, 1.035, -0.905), Vector3(1.2, 1.035, -0.905), 0.006, 6, true)
	for x: float in [0.67, 0.93, 1.19]: m.tube("brass", Vector3(x, 1.0, -0.905), Vector3(x, 1.035, -0.905), 0.005, 6)
	var t := 1.009
	m.lathe("enamel", Vector3(1.06, t, -1.05), [Vector2(0.0, 0), Vector2(0.046, 0.0), Vector2(0.048, 0.01), Vector2(0.048, 0.2), Vector2(0.034, 0.225)], 20)
	m.lathe("steel", Vector3(1.06, t, -1.05), [Vector2(0.049, 0.02), Vector2(0.049, 0.035)], 20)
	m.lathe("steel", Vector3(1.06, t, -1.05), [Vector2(0.036, 0.222), Vector2(0.037, 0.228), Vector2(0.036, 0.285), Vector2(0.03, 0.295), Vector2(0.0, 0.297)], 20)
	var cup := Vector3(0.86, t, -1.0)
	m.lathe("white", cup, [Vector2(0.0, 0.003), Vector2(0.03, 0.0), Vector2(0.038, 0.01), Vector2(0.041, 0.075), Vector2(0.039, 0.077), Vector2(0.036, 0.05)], 20)
	m.lathe("rubber", cup + Vector3(0, 0.055, 0), [Vector2(0.038, 0), Vector2(0.0, 0.0005)], 20)     # coffee
	m.arc("white", cup + Vector3(0.045, 0.04, 0), Vector3.RIGHT, Vector3.UP, 0.02, 0.009, 0.007, -1.5, 1.5, 8)
	# grab pole from floor to roof, off centre by the door
	m.tube("brass", Vector3(-0.72, 0.0, 0.98), Vector3(-0.72, 2.46, 0.98), 0.016, 10)
	for y: float in [0.0, 2.44]: m.lathe("brass", Vector3(-0.72, y, 0.98), [Vector2(0.045, 0), Vector2(0.045, 0.012), Vector2(0.018, 0.022)], 14)
