@tool
extends Node3D
## A halt on a RailLine (assets/shared/prefabs/rail/halt.tscn), placed by the line at its `s`: origin on
## the track centre at rail-head height, -Z along the line, the platform on +X from 1.02 m out, its top
## flush with the car's deck (0.5 m over the rail head). Solid (stone-faced, gravel top, 6.5 m ramps down
## to the cess at both ends) or `piers` (a timber deck on stone piers down to the ground or lake bed,
## railed round, reached only by the car: a halt on a viaduct or out on the water). Furniture: a small
## boarded shelter with a bench, a name board, a lamp post (lit, one unshadowed OmniLight3D) and a call
## post ([E] "Call the car" rings a bell and calls it here; when the car is here, "Send the car on to X").
## Built on load (not saved). All of it shares four materials, so a halt is a handful of draws.

@export var title := "Halt":
	set(v): title = v; _queue()
@export var length := 12.0:
	set(v): length = v; _queue()
@export var width := 3.0:
	set(v): width = v; _queue()
@export var piers := false:
	set(v): piers = v; _queue()
@export var shelter := true:
	set(v): shelter = v; _queue()
@export var lamp_lit := true:
	set(v): lamp_lit = v; _queue()
@export var lamp_energy := 1.4
@export var back_railing := true:
	set(v): back_railing = v; _queue()
@export var stone: Material = preload("res://assets/shared/prefabs/rail/materials/stone.tres")
@export var gravel: Material = preload("res://assets/library/textures/gravel_ground_01/gravel_ground_01.tres")
@export var timber: Material = preload("res://assets/shared/prefabs/rail/materials/timber.tres")
@export var boards: Material = preload("res://assets/shared/prefabs/rail/materials/shed_boards.tres")
@export var roof: Material = preload("res://assets/shared/prefabs/rail/materials/roof_iron.tres")
@export var iron: Material = preload("res://assets/shared/prefabs/rail/materials/car_rust.tres")
@export var paint: Material = preload("res://assets/shared/prefabs/rail/materials/white_paint.tres")
@export var glass: Material = preload("res://assets/shared/prefabs/rail/materials/lamp_glass.tres")
@export var bell_sound: AudioStream = preload("res://assets/shared/prefabs/rail/audio/rail_bell.ogg")

const EDGE := 1.02
const TOP := 0.5

var line: Node        # the RailLine (set by it)
var line_s := 0.0
var side := -1        # +1 left of increasing s (the line rotates the halt), -1 right
var _built: Node3D
var _pending := false
var _sts := {}
var _body: StaticBody3D

class CallPost extends StaticBody3D:
	var halt: Node
	var prompt: String:
		get: return halt._post_prompt()
	func interact(_player: Node) -> void:
		halt._post_use()

func _ready() -> void:
	_queue()

func _queue() -> void:
	if not is_inside_tree() or _pending:
		return
	_pending = true
	_build.call_deferred()

func _st(m: Material) -> SurfaceTool:
	if not _sts.has(m):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		_sts[m] = st
	return _sts[m]

func _box(size: Vector3, pos: Vector3, m: Material, rot := Vector3.ZERO, col := true) -> void:
	var bm := BoxMesh.new()
	bm.size = size
	var xf := Transform3D(Basis.from_euler(rot), pos)
	_st(m).append_from(bm, 0, xf)
	if col:
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = size
		cs.shape = sh
		cs.transform = xf
		_body.add_child(cs)

func _cyl(r: float, h: float, pos: Vector3, m: Material, rot := Vector3.ZERO) -> void:
	var cm := CylinderMesh.new()
	cm.top_radius = r
	cm.bottom_radius = r
	cm.height = h
	cm.radial_segments = 8
	cm.rings = 1
	_st(m).append_from(cm, 0, Transform3D(Basis.from_euler(rot), pos))

## Ground under local (x, z), from the line (or 6 m down without one).
func _ground(x: float, z: float) -> float:
	if line and line.has_method("ground_at"):
		var s := line_s - z if side < 0 else line_s + z
		var lat := -x if side < 0 else x
		var g: float = line.ground_at(s, lat)
		return g - (global_position.y - (line as Node3D).global_position.y)
	return -6.0

func _build() -> void:
	_pending = false
	if is_instance_valid(_built):
		_built.free()
	_sts.clear()
	_built = Node3D.new()
	_built.name = "_Built"
	add_child(_built, false, Node.INTERNAL_MODE_FRONT)
	_body = StaticBody3D.new()
	_body.name = "Body"
	_body.set_meta("footstep", "wood" if piers else "gravel")
	_built.add_child(_body)
	var hl := length * 0.5
	var back := EDGE + width
	if piers:
		_box(Vector3(width, 0.12, length), Vector3(EDGE + width * 0.5, TOP - 0.06, 0), timber)
		# planks: thin dark joints read as boards
		for i in int(length / 0.9):
			var z := -hl + 0.45 + i * 0.9
			_box(Vector3(width - 0.02, 0.01, 0.02), Vector3(EDGE + width * 0.5, TOP + 0.002, z), iron, Vector3.ZERO, false)
		# bearers and stone piers to the ground or bed
		var nz := maxi(2, int(round(length / 4.0)) + 1)
		var xs: Array[float] = [back - 0.4]
		if width > 2.0:
			xs.append(maxf(EDGE + 1.6, 2.6))
		for i in nz:
			var z := lerpf(-hl + 0.4, hl - 0.4, float(i) / (nz - 1))
			_box(Vector3(width, 0.22, 0.25), Vector3(EDGE + width * 0.5, TOP - 0.23, z), timber, Vector3.ZERO, false)
			for x in xs:
				var g := _ground(x, z) - 0.8
				var h := TOP - 0.34 - g
				if h > 0.2:
					_box(Vector3(0.7, h, 0.7), Vector3(x, g + h * 0.5, z), stone, Vector3.ZERO, true)
					_box(Vector3(0.82, 0.12, 0.82), Vector3(x, TOP - 0.4, z), stone, Vector3.ZERO, false)
		# railings round the open sides
		_railing(Vector3(back - 0.05, TOP, -hl), Vector3(back - 0.05, TOP, hl))
		_railing(Vector3(EDGE + 0.25, TOP, -hl + 0.05), Vector3(back - 0.05, TOP, -hl + 0.05))
		_railing(Vector3(EDGE + 0.25, TOP, hl - 0.05), Vector3(back - 0.05, TOP, hl - 0.05))
	else:
		_box(Vector3(width, TOP - 0.06 + 1.0, length), Vector3(EDGE + width * 0.5, (TOP - 0.06 - 1.0) * 0.5, 0), stone)
		_box(Vector3(width - 0.4, 0.06, length), Vector3(EDGE + 0.4 + (width - 0.4) * 0.5, TOP - 0.03, 0), gravel, Vector3.ZERO, false)
		_box(Vector3(0.42, 0.1, length), Vector3(EDGE + 0.2, TOP - 0.05, 0), stone, Vector3.ZERO, false)
		_box(Vector3(0.07, 0.006, length), Vector3(EDGE + 0.05, TOP + 0.003, 0), paint, Vector3.ZERO, false)
		# ramps down to the cess (0.55 under the rail head) at both ends
		var drop := TOP + 0.6
		var run := 6.5
		var ang := atan2(drop, run)
		var ln := sqrt(drop * drop + run * run)
		for e: float in [-1.0, 1.0]:
			var mid := Vector3(EDGE + width * 0.5, TOP - drop * 0.5 - 0.6 * cos(ang) * 0.5, e * (hl + run * 0.5))
			_box(Vector3(width, 0.6, ln), mid, stone, Vector3(ang * e, 0, 0))
		if back_railing:
			_railing(Vector3(back - 0.08, TOP, -hl), Vector3(back - 0.08, TOP, hl))
	if shelter:
		# 1.8 m left in front of it: the walk navmesh (0.5 m erosion) and two people passing
		var sdx := clampf(width - 1.8, 1.0, 1.6)
		_shelter(Vector3(back - sdx * 0.5 - 0.15, TOP, -hl + 2.2), sdx)
	_board(Vector3(back - 0.25, TOP, hl - 2.6))
	_lamp(Vector3(back - 0.25, TOP, -hl + 0.5 if not shelter else 0.6))
	_post(Vector3(EDGE + 0.45, TOP, 2.6))
	var mi := MeshInstance3D.new()
	mi.name = "Mesh"
	var mesh := ArrayMesh.new()
	for m in _sts:
		var st: SurfaceTool = _sts[m]
		st.commit(mesh)
		mesh.surface_set_material(mesh.get_surface_count() - 1, m)
	mi.mesh = mesh
	_built.add_child(mi)

func _railing(a: Vector3, b: Vector3) -> void:
	var d := b - a
	var n := maxi(1, int(ceil(d.length() / 2.0)))
	for i in n + 1:
		var p := a + d * (float(i) / n)
		_cyl(0.03, 1.05, p + Vector3.UP * 0.525, iron)
	var mid := (a + b) * 0.5
	var yaw := atan2(d.x, d.z)
	for y: float in [1.0, 0.55]:
		var cm := CylinderMesh.new()
		cm.top_radius = 0.022
		cm.bottom_radius = 0.022
		cm.height = d.length()
		cm.radial_segments = 6
		cm.rings = 1
		_st(iron).append_from(cm, 0, Transform3D(Basis(Vector3.UP, yaw) * Basis(Vector3.RIGHT, PI / 2), mid + Vector3.UP * y))
	# collision: one thin box along the railing
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = Vector3(0.08, 1.1, d.length() + 0.06)
	cs.shape = sh
	cs.transform = Transform3D(Basis(Vector3.UP, yaw), mid + Vector3.UP * 0.55)
	_body.add_child(cs)

func _shelter(c: Vector3, dx: float) -> void:
	# a boarded hut dx deep (x) x 2.4 long (z), open toward the track, ridge along z
	var dz := 2.4
	var h := 2.2
	var bx := c.x + dx * 0.5
	_box(Vector3(0.08, h, dz), Vector3(bx - 0.04, c.y + h * 0.5, c.z), boards)
	for e: float in [-1.0, 1.0]:
		_box(Vector3(dx, h, 0.08), Vector3(c.x, c.y + h * 0.5, c.z + e * (dz * 0.5 - 0.04)), boards)
		_box(Vector3(0.1, h, 0.1), Vector3(c.x - dx * 0.5 + 0.05, c.y + h * 0.5, c.z + e * (dz * 0.5 - 0.05)), timber, Vector3.ZERO, false)
	# gable roof: two iron slabs pitched 28 degrees over the hut, eaves out 0.25
	var pitch := deg_to_rad(28.0)
	var half := dx * 0.5 + 0.3
	var slab := half / cos(pitch)
	for e: float in [-1.0, 1.0]:
		var pos := Vector3(c.x + e * half * 0.5, c.y + h + tan(pitch) * half * 0.5 + 0.02, c.z)
		_box(Vector3(slab, 0.05, dz + 0.5), pos, roof, Vector3(0, 0, -e * pitch), false)
	# gable boards
	for e: float in [-1.0, 1.0]:
		_box(Vector3(dx * 0.7, tan(pitch) * half * 0.8, 0.06), Vector3(c.x, c.y + h + tan(pitch) * half * 0.35, c.z + e * (dz * 0.5 - 0.04)), boards, Vector3.ZERO, false)
	# bench along the back
	_box(Vector3(0.42, 0.05, dz - 0.3), Vector3(bx - 0.32, c.y + 0.45, c.z), timber, Vector3.ZERO, false)
	_box(Vector3(0.36, 0.43, 0.06), Vector3(bx - 0.32, c.y + 0.215, c.z - dz * 0.5 + 0.3), timber, Vector3.ZERO, false)
	_box(Vector3(0.36, 0.43, 0.06), Vector3(bx - 0.32, c.y + 0.215, c.z + dz * 0.5 - 0.3), timber, Vector3.ZERO, false)

func _board(c: Vector3) -> void:
	for e: float in [-1.0, 1.0]:
		_box(Vector3(0.09, 2.45, 0.09), Vector3(c.x, c.y + 1.22, c.z + e * 1.0), timber, Vector3.ZERO, e > 0)
	_box(Vector3(0.05, 0.46, 2.3), Vector3(c.x, c.y + 2.1, c.z), paint, Vector3.ZERO, false)
	_box(Vector3(0.06, 0.04, 2.36), Vector3(c.x, c.y + 2.35, c.z), iron, Vector3.ZERO, false)
	_box(Vector3(0.06, 0.04, 2.36), Vector3(c.x, c.y + 1.85, c.z), iron, Vector3.ZERO, false)
	for e: float in [-1.0, 1.0]:
		var lb := Label3D.new()
		lb.text = title.to_upper()
		lb.font_size = 72
		lb.pixel_size = 0.0034
		lb.modulate = Color(0.08, 0.08, 0.08)
		lb.outline_size = 0
		lb.double_sided = false
		lb.shaded = true
		lb.position = Vector3(c.x + e * 0.03, c.y + 2.1, c.z)
		lb.rotation = Vector3(0, PI / 2 * e, 0)
		_built.add_child(lb)

func _lamp(c: Vector3) -> void:
	_cyl(0.06, 3.0, c + Vector3.UP * 1.5, iron)
	_cyl(0.09, 0.3, c + Vector3.UP * 0.15, iron)
	_box(Vector3(0.55, 0.05, 0.05), c + Vector3(-0.27, 2.9, 0), iron, Vector3.ZERO, false)
	var lc := c + Vector3(-0.5, 2.62, 0)
	_box(Vector3(0.22, 0.3, 0.22), lc, glass, Vector3.ZERO, false)
	_box(Vector3(0.3, 0.06, 0.3), lc + Vector3.UP * 0.18, iron, Vector3.ZERO, false)
	_cyl(0.04, 0.1, lc + Vector3.UP * 0.25, iron)
	var shape := CollisionShape3D.new()
	var sh := CylinderShape3D.new()
	sh.radius = 0.1
	sh.height = 3.0
	shape.shape = sh
	shape.position = c + Vector3.UP * 1.5
	_body.add_child(shape)
	if lamp_lit:
		var l := OmniLight3D.new()
		l.name = "Lamp"
		l.light_color = Color(1.0, 0.76, 0.46)
		l.light_energy = lamp_energy
		l.omni_range = 7.0
		l.omni_attenuation = 1.2
		l.shadow_enabled = false
		l.light_volumetric_fog_energy = 1.2
		l.position = lc - Vector3.UP * 0.12
		_built.add_child(l)

func _post(c: Vector3) -> void:
	var post := CallPost.new()
	post.name = "CallPost"
	post.halt = self
	post.position = c
	_built.add_child(post)
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = Vector3(0.35, 1.6, 0.35)
	cs.shape = sh
	cs.position = Vector3.UP * 0.8
	post.add_child(cs)
	_box(Vector3(0.12, 1.25, 0.12), c + Vector3.UP * 0.625, timber, Vector3.ZERO, false)
	_box(Vector3(0.26, 0.32, 0.18), c + Vector3(0, 1.32, 0), paint, Vector3.ZERO, false)
	_box(Vector3(0.28, 0.04, 0.2), c + Vector3(0, 1.5, 0), iron, Vector3.ZERO, false)
	_cyl(0.07, 0.09, c + Vector3(0, 1.56, 0), glass)    # the brass bell (lit like the lamp glass: warm)
	_box(Vector3(0.04, 0.2, 0.04), c + Vector3(-0.16, 1.25, 0), iron, Vector3(0, 0, 0.5), false)   # pull handle
	var bell := AudioStreamPlayer3D.new()
	bell.name = "Bell"
	bell.stream = bell_sound
	bell.volume_db = -4.0
	bell.unit_size = 6.0
	bell.position = c + Vector3.UP * 1.5
	_built.add_child(bell)

func _car() -> Node:
	if line and "cars" in line and not line.cars.is_empty():
		return line.cars[0]
	return null

func _post_prompt() -> String:
	var car := _car()
	if car == null or car.cycling:
		return "" if car == null else "Wait for the car"
	var i: int = car.index_of(title)
	if car.is_at(i):
		var j: int = car._lever_target(false)
		if j < 0:
			return ""
		return "Send the car on to " + str(car._halts()[j]["name"])
	return "Call the car"

func _post_use() -> void:
	var car := _car()
	if car == null:
		return
	var bell := _built.get_node_or_null("Bell") as AudioStreamPlayer3D
	if bell:
		bell.play()
	var i: int = car.index_of(title)
	if car.is_at(i):
		car._lever(false, null)
	else:
		car.call_to(i)
