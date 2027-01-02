@tool
extends Node3D
## Landing where a drum meets a great ring: a small glazed lobby with a sliding door, a concertina
## gangway that reaches out to the docked gondola, a call button and a threshold lamp. See README.md.
## Origin: floor level in the middle of the ring-side doorway; +Z goes on into the landing.

const Mesher = preload("res://places/armillary/parts/gondola/gondola_mesh.gd")
const SERIF := preload("res://assets/shared/fonts/EBGaramond.ttf")
const HW := 1.3               ## half width inside
const DEPTH := 1.8
const H := 2.4
const DW := 0.57              ## half doorway
const DH := 2.06
const EX := [0.42, 1.32]      ## side exit from/to in z
const EH := 2.1

@export var ring: NodePath
@export var index := 0
## Place the landing where its station is. Turn off to place it by hand (it must then be exact).
@export var snap_to_ring := true
## Where the way on to the drum is.
@export_enum("back", "left", "right") var exit := "back":
	set(v):
		exit = v
		if is_node_ready(): build()

var _ring: Node3D
var _leaves := []
var _bridge: Node3D
var _seat: Node3D
var _len := 1.2
var _lamp: StandardMaterial3D

class CallButton extends Area3D:
	var prompt: String:
		get: return get_parent()._prompt()
	func interact(_p: Node) -> void:
		get_parent()._press()

func _ready() -> void:
	_ring = get_node_or_null(ring) as Node3D
	if _ring and _ring.has_method("station_transform") and index < _ring.station_count():
		if snap_to_ring:
			if not _ring.is_node_ready(): await _ring.ready
			global_transform = _ring.global_transform * _ring.station_transform(index)
		_len = _ring.bridge_length()
	else:
		_ring = null
	build()
	if _ring:
		_ring.landings[index] = self
		if _ring.car and _ring.car.has_method("landing_ready"): _ring.car.landing_ready(index)

func build() -> void:
	for c in get_children():
		if c.name.begins_with("_"): c.free()
	var m := Mesher.new()
	var b := StaticBody3D.new()
	b.name = "_Solid"
	b.set_meta("footstep", "wood")
	add_child(b)
	_shell(m, b)
	_bellows(b)
	m.finish(self, true)
	_leaves = Mesher.make_leaves(self, 0.075, 0.036)
	_callbox()
	set_bridge(0.0)
	set_leaves(0.0)

func _solid(b: StaticBody3D, lo: Vector3, hi: Vector3, n := "") -> CollisionShape3D:
	var c := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = hi - lo
	c.shape = s
	c.position = (lo + hi) * 0.5
	if n != "": c.name = n
	b.add_child(c)
	return c

func _shell(m: Mesher, b: StaticBody3D) -> void:
	# floor: cork in an oak border on a dark slab; roof: cream pressed plate between ribs
	m.box("dark", Vector3(0, -0.07, DEPTH * 0.5), Vector3(HW * 2 + 0.16, 0.06, DEPTH + 0.16))
	m.box("oak", Vector3(0, -0.02, DEPTH * 0.5), Vector3(HW * 2, 0.04, DEPTH))
	m.box("cork", Vector3(0, -0.017, DEPTH * 0.5), Vector3(HW * 2 - 0.24, 0.04, DEPTH - 0.24))
	m.box("steel", Vector3(0, -0.018, 0.0), Vector3(DW * 2, 0.04, 0.2))
	m.box("cream", Vector3(0, H + 0.02, DEPTH * 0.5), Vector3(HW * 2, 0.04, DEPTH))
	m.box("dark", Vector3(0, H + 0.055, DEPTH * 0.5), Vector3(HW * 2 + 0.16, 0.03, DEPTH + 0.16))
	_solid(b, Vector3(-HW, -0.1, -0.1), Vector3(HW, 0, DEPTH + 0.1))
	_solid(b, Vector3(-HW, H, 0), Vector3(HW, H + 0.1, DEPTH))
	# ribs: hoops round the room, every 0.6 m, coved at the ceiling
	for i in 4:
		var z := 0.0 + DEPTH * i / 3.0
		for s: float in [-1.0, 1.0]:
			var skip := exit == ("right" if s < 0 else "left") and z > EX[0] - 0.05 and z < EX[1] + 0.05
			for o: Array in [["cream", -0.03, 0.06, 0.09], ["dark", 0.045, 0.07, 0.07]]:
				var x: float = s * (HW + o[1])
				var lo := EH + 0.05 if skip else -0.02
				m.box(o[0], Vector3(x, (lo + H) * 0.5, z), Vector3(o[2], H - lo, o[3]))
			if not skip: m.rivets("cream", Vector3(s * (HW - 0.06), 0.1, z), Vector3(s * (HW - 0.06), H - 0.1, z), Vector3(-s, 0, 0), 0.15, 0.008)
			m.prism("cream", PackedVector3Array([Vector3(s * (HW - 0.05), H, z - 0.02), Vector3(s * (HW - 0.3), H, z - 0.02), Vector3(s * (HW - 0.05), H - 0.25, z - 0.02)]), Vector3(0, 0, 0.04))
		m.box("cream", Vector3(0, H - 0.025, z), Vector3(HW * 2, 0.05, 0.09))
	# long sides: painted to the rail, glass above, unless it is the way out
	for s: float in [-1.0, 1.0]:
		var out := exit == ("right" if s < 0 else "left")
		for i in 3:
			var z0 := DEPTH * i / 3.0 + 0.04; var z1 := DEPTH * (i + 1) / 3.0 - 0.04
			if out:
				z0 = [0.04, EX[1] + 0.05, 99.0][i]; z1 = [EX[0] - 0.05, DEPTH - 0.04, 99.0][i]
				if z0 > 9.0: continue
			_wainscot(m, Vector3(s * HW, 0, z0), Vector3(s * HW, 0, z1), Vector3(-s, 0, 0))
			m.pane([Vector3(s * HW, 1.0, z0), Vector3(s * HW, 1.0, z1), Vector3(s * HW, H, z1), Vector3(s * HW, H, z0)], 0.035)
		if out:
			_frame(m, Vector3(s * HW, 0, (EX[0] + EX[1]) * 0.5), Vector3(0, 0, 1), Vector3(s, 0, 0), (EX[1] - EX[0]) * 0.5, EH)
			m.box("cream", Vector3(s * HW, (EH + 0.1 + H) * 0.5, DEPTH * 0.5), Vector3(0.04, H - EH - 0.1, DEPTH))
			_solid(b, Vector3(s * HW - 0.05, 0, 0), Vector3(s * HW + 0.05, H, EX[0]))
			_solid(b, Vector3(s * HW - 0.05, 0, EX[1]), Vector3(s * HW + 0.05, H, DEPTH))
			_solid(b, Vector3(s * HW - 0.05, EH, EX[0]), Vector3(s * HW + 0.05, H, EX[1]))
		else:
			_solid(b, Vector3(s * HW - 0.05, 0, 0), Vector3(s * HW + 0.05, H, DEPTH))
			m.tube("brass", Vector3(s * (HW - 0.12), 0.95, 0.35), Vector3(s * (HW - 0.12), 0.95, DEPTH - 0.1), 0.017, 10, true)
			for z: float in [0.6, 1.2]: m.tube("brass", Vector3(s * (HW - 0.12), 0.95, z), Vector3(s * (HW - 0.02), 0.91, z), 0.01, 8)
	# ring side: solid by the door, then glass on one side and the call button on the other
	for s: float in [-1.0, 1.0]:
		m.box("cream", Vector3(s * 0.735, H * 0.5, 0.0), Vector3(0.33, H, 0.05))
		m.box("dark", Vector3(s * 0.735, H * 0.5, -0.045), Vector3(0.33, H, 0.04))
		m.rivets("cream", Vector3(s * 0.87, 0.1, 0.025), Vector3(s * 0.87, H - 0.1, 0.025), Vector3.BACK, 0.15, 0.008)
		_wainscot(m, Vector3(s * 0.9, 0, 0), Vector3(s * HW, 0, 0), Vector3.BACK)
		if s > 0: m.box("cream", Vector3(1.1, (1.0 + H) * 0.5, 0), Vector3(0.4, H - 1.0, 0.05))     # the call button's panel
		else: m.pane([Vector3(s * 0.9, 1.0, 0), Vector3(s * HW, 1.0, 0), Vector3(s * HW, H, 0), Vector3(s * 0.9, H, 0)], 0.035)
		_solid(b, Vector3(minf(s * DW, s * HW), 0, -0.06), Vector3(maxf(s * DW, s * HW), H, 0.05))
	m.box("cream", Vector3(0, (DH + H) * 0.5, 0), Vector3(DW * 2, H - DH, 0.05))
	m.box("dark", Vector3(0, (DH + H) * 0.5, -0.045), Vector3(DW * 2 + 0.3, H - DH, 0.04))
	m.box("brass", Vector3(0, DH + 0.035, 0.09), Vector3(1.76, 0.05, 0.085))
	_solid(b, Vector3(-DW, DH, -0.06), Vector3(DW, H, 0.05))
	_solid(b, Vector3(-DW, 0, 0.03), Vector3(DW, DH, 0.11), "DoorBlock")
	# back
	if exit == "back":
		_frame(m, Vector3(0, 0, DEPTH), Vector3.RIGHT, Vector3.BACK, 0.5, EH)
		for s: float in [-1.0, 1.0]:
			_wainscot(m, Vector3(s * 0.58, 0, DEPTH), Vector3(s * HW, 0, DEPTH), Vector3.FORWARD)
			m.box("cream", Vector3(s * 0.94, 1.7, DEPTH), Vector3(0.72, 1.4, 0.05))
			_solid(b, Vector3(minf(s * 0.5, s * HW), 0, DEPTH - 0.05), Vector3(maxf(s * 0.5, s * HW), H, DEPTH + 0.05))
		m.box("cream", Vector3(0, (EH + H) * 0.5 + 0.04, DEPTH), Vector3(1.2, H - EH - 0.08, 0.05))
		_solid(b, Vector3(-0.5, EH, DEPTH - 0.05), Vector3(0.5, H, DEPTH + 0.05))
	else:
		_wainscot(m, Vector3(-HW, 0, DEPTH), Vector3(HW, 0, DEPTH), Vector3.FORWARD)
		m.box("cream", Vector3(0, 1.7, DEPTH), Vector3(HW * 2, 1.4, 0.05))
		m.box("oak", Vector3(0, 0.44, DEPTH - 0.2), Vector3(1.5, 0.04, 0.34))
		for x: float in [-0.6, 0.6]: m.box("dark", Vector3(x, 0.21, DEPTH - 0.2), Vector3(0.04, 0.42, 0.3))
		_solid(b, Vector3(-HW, 0, DEPTH - 0.05), Vector3(HW, H, DEPTH + 0.05))
		_solid(b, Vector3(-0.75, 0, DEPTH - 0.37), Vector3(0.75, 0.46, DEPTH))
	if _ring:
		var t: String = _ring.station_names[index]
		_label(t, Transform3D(Basis(Vector3.UP, PI), Vector3(0, DH + 0.2, -0.067)), Color(0.8, 0.76, 0.62), 0.0016)
		_label(t, Transform3D(Basis(Vector3.UP, PI), Vector3(0, 2.235, DEPTH - 0.03)), Color(0.1, 0.1, 0.09), 0.0011)

func _wainscot(m: Mesher, a: Vector3, c: Vector3, n: Vector3) -> void:
	var mid := (a + c) * 0.5
	var u := (c - a).normalized()
	var w := a.distance_to(c)
	m.box_axes("green", mid + Vector3.UP * 0.46, u, Vector3.UP, n, Vector3(w, 0.96, 0.04))
	m.box_axes("rubber", mid + Vector3.UP * 0.05 + n * 0.024, u, Vector3.UP, n, Vector3(w, 0.1, 0.01))
	m.box_axes("cream", mid + Vector3.UP * 0.965 + n * 0.015, u, Vector3.UP, n, Vector3(w, 0.07, 0.06))
	m.box_axes("dark", mid + Vector3.UP * 0.5 - n * 0.035, u, Vector3.UP, n, Vector3(w, 1.0, 0.03))

func _frame(m: Mesher, c: Vector3, u: Vector3, n: Vector3, hw: float, h: float) -> void:
	for s: float in [-1.0, 1.0]:
		m.box_axes("rib", c + u * s * (hw + 0.045) + Vector3.UP * (h * 0.5 + 0.03), u, Vector3.UP, n, Vector3(0.09, h + 0.1, 0.16))
	m.box_axes("rib", c + Vector3.UP * (h + 0.045), u, Vector3.UP, n, Vector3(hw * 2, 0.09, 0.16))
	m.box_axes("steel", c - Vector3.UP * 0.018, u, Vector3.UP, n, Vector3(hw * 2, 0.04, 0.2))

func _label(t: String, x: Transform3D, col: Color, px: float) -> void:
	var l := Label3D.new()
	l.name = "_Label"
	l.text = t
	l.font = SERIF
	l.font_size = 72
	l.pixel_size = px
	l.modulate = col
	l.outline_size = 0
	l.shaded = true
	l.double_sided = false
	l.transform = x
	add_child(l, true)

## Built at full reach along -Z, then scaled; the seat frame at its end is not scaled.
func _bellows(b: StaticBody3D) -> void:
	_bridge = Node3D.new(); _bridge.name = "_Bridge"; add_child(_bridge)
	_seat = Node3D.new(); _seat.name = "_Seat"; add_child(_seat)
	var m := Mesher.new()
	var n := maxi(5, roundi(_len / 0.085))
	var z1 := -_len + 0.03
	for i in n * 2:
		var za := lerpf(-0.07, z1, i / (n * 2.0)); var zb := lerpf(-0.07, z1, (i + 1) / (n * 2.0))
		var oa := 0.07 * (i % 2); var ob := 0.07 * ((i + 1) % 2)
		var ra := _loop(0.64 + oa, 2.1 + oa, za); var rb := _loop(0.64 + ob, 2.1 + ob, zb)
		for k in 3:
			var q := PackedVector3Array([ra[k], ra[k + 1], rb[k + 1], rb[k]])
			var f := (q[1] - q[0]).cross(q[2] - q[0]).normalized()
			m.poly("canvas", q, f)
			m.poly("canvas", q, -f)
	m.box("steel", Vector3(0, -0.013, -_len * 0.5), Vector3(1.2, 0.016, _len))
	for i in maxi(3, roundi(_len / 0.06)):
		m.box("dark", Vector3(0, -0.004, -0.05 - i * 0.06), Vector3(1.1, 0.006, 0.012))
	m.box("dark", Vector3(0, -0.055, -_len * 0.5), Vector3(1.3, 0.06, _len))
	m.finish(_bridge, false)
	var s := Mesher.new()
	for x: float in [-1.0, 1.0]:
		s.box("dark", Vector3(x * 0.64, 1.04, 0.03), Vector3(0.1, 2.2, 0.06))
		s.box("rubber", Vector3(x * 0.64, 1.04, 0.005), Vector3(0.07, 2.16, 0.012))
		s.tube("steel", Vector3(x * 0.76, 0.5, 0.05), Vector3(x * 0.76, 0.5, 0.25), 0.02, 10, true)
	s.box("dark", Vector3(0, 2.11, 0.03), Vector3(1.38, 0.1, 0.06))
	s.finish(_seat, true)
	_solid(b, Vector3(-0.7, -0.1, -_len - 0.05), Vector3(0.7, 0, -0.08), "BridgeFloor")
	for x: float in [-1.0, 1.0]:
		_solid(b, Vector3(x * 0.66 - 0.05, 0, -_len), Vector3(x * 0.66 + 0.05, 2.1, -0.05), "BridgeSide%d" % int(x + 1))

func _loop(hw: float, top: float, z: float) -> Array:
	return [Vector3(-hw, -0.03, z), Vector3(-hw, top, z), Vector3(hw, top, z), Vector3(hw, -0.03, z)]

func _callbox() -> void:
	var at := Vector3(1.08, 1.16, 0.025)
	var root := Node3D.new(); root.name = "_CallBox"; root.position = at
	add_child(root)
	var m := Mesher.new()
	m.box("enamel", Vector3(0, 0, 0.022), Vector3(0.13, 0.21, 0.044))
	m.box("brass", Vector3(0, 0, 0.046), Vector3(0.11, 0.19, 0.005))
	m.lathe("brass", Vector3(0, -0.03, 0.048), [Vector2(0.03, 0), Vector2(0.03, 0.008), Vector2(0.024, 0.012)], 20, Vector3.BACK)
	m.lathe("rubber", Vector3(0, -0.03, 0.048), [Vector2(0.019, 0.008), Vector2(0.019, 0.02), Vector2(0.012, 0.024), Vector2(0, 0.025)], 18, Vector3.BACK)
	m.lathe("brass", Vector3(0, 0.05, 0.048), [Vector2(0.019, 0), Vector2(0.019, 0.01), Vector2(0.014, 0.012)], 18, Vector3.BACK)
	m.tube("brass", Vector3(0, 0.1, 0.022), Vector3(0, 1.2, 0.01), 0.008, 8)
	m.finish(root, false)
	var jewel := MeshInstance3D.new()
	var sm := SphereMesh.new(); sm.radius = 0.013; sm.height = 0.026; sm.radial_segments = 14; sm.rings = 7
	jewel.mesh = sm
	_lamp = StandardMaterial3D.new()
	_lamp.albedo_color = Color(0.25, 0.1, 0.03)
	_lamp.roughness = 0.2
	_lamp.emission_enabled = true
	_lamp.emission = Color(1.0, 0.5, 0.15)
	_lamp.emission_energy_multiplier = 0.0
	jewel.material_override = _lamp
	jewel.position = Vector3(0, 0.05, 0.06)
	root.add_child(jewel)
	if Engine.is_editor_hint() or _ring == null: return
	var a := CallButton.new()
	a.name = "_Call"
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new(); bx.size = Vector3(0.16, 0.24, 0.12)
	cs.shape = bx
	a.add_child(cs)
	a.position = at + Vector3(0, 0, 0.05)
	add_child(a)

# ------------------------------------------------------------------ driven by the gondola
func set_bridge(e: float) -> void:
	_bridge.scale.z = maxf(e, 0.16 / _len)
	_seat.position.z = -maxf(e * _len, 0.16)
	for n in ["BridgeFloor", "BridgeSide0", "BridgeSide2"]:
		($_Solid.get_node(n) as CollisionShape3D).disabled = e < 0.98

func set_leaves(o: float) -> void:
	Mesher.pose_leaves(_leaves, o)
	($_Solid/DoorBlock as CollisionShape3D).disabled = o > 0.9

func refresh() -> void:
	if _lamp == null: return
	var c: Node = _ring.car if _ring else null
	_lamp.emission_energy_multiplier = 3.0 if c and (c.cycling and (c._target == index or c._queue == index)) else 0.0

func _prompt() -> String:
	var c: Node = _ring.car
	if c == null: return ""
	if c.is_docked_at(index): return "The gondola is here"
	if c.cycling and (c._target == index or c._queue == index): return "The gondola is coming"
	return "Call the gondola"

func _press() -> void:
	var p := get_node_or_null("Press") as AudioStreamPlayer3D
	if p: p.play()
	if _ring.car: _ring.car.go_to(index)
