@tool
class_name RelicWinch
extends Relic
## A lifting frame (docs/recipes/relics.md): a timber (or iron) A-frame shear-legs leaning out over the
## thing it was lifting, a back stay pegged to the ground, a hand winch drum on a cradle behind, the rope
## up over a sheave at the apex and down to a hook. Origin = the ground under the middle of the leg feet;
## the frame leans toward -Z, so the hook hangs `reach` m in front (at local z = -reach).
##   height    apex height; `reach` how far forward the hook hangs; `spread` leg feet apart
##   hoist     0..1: the hook from the ground (0) to just under the sheave (1); tween it, or hoist_to().
##   cargo     optional NodePath of a Node3D that hangs on the hook and moves with it (e.g. a block, a
##             bell). Its origin is put `load_offset` m under the hook.
##   slack     the work was abandoned: the rope lies slack in a heap and the hook rests on the ground
##   frame_stuff timber (default) or iron
@export var frame_stuff := "timber":
	set(v): frame_stuff = v; _queue()
@export var height := 11.0:
	set(v): height = v; _queue()
@export var reach := 3.5:
	set(v): reach = v; _queue()
@export var spread := 6.0:
	set(v): spread = v; _queue()
@export_range(0.0, 1.0) var hoist := 0.3:
	set(v):
		hoist = v
		_apply_hoist()
@export var cargo: NodePath:
	set(v): cargo = v; _apply_hoist()
@export var load_offset := 0.6
@export var slack := false:
	set(v): slack = v; _queue()
@export var hoist_seconds := 8.0

var _hook: Node3D
var _rope: MeshInstance3D
var _apex := Vector3.ZERO
var _tween: Tween


func _build() -> void:
	var m := new_mesh()
	var d := new_mesh()
	var H := height
	var apex := Vector3(0, H, -reach)
	_apex = apex
	var lw := 0.34 if frame_stuff == "timber" else 0.22
	var feet := [Vector3(-spread / 2, 0, 0), Vector3(spread / 2, 0, 0)]
	for f in feet:
		_beam(m, "f", f + Vector3(0, -0.4, 0), apex + Vector3(0, 0.3, 0), lw)
		m.box("s", T(f + Vector3(0, 0.1, 0)), Vector3(0.9, 0.6, 0.9))
		col_box(_beam_t(f, apex), Vector3(lw, lw, f.distance_to(apex)))
	# cross ties between the legs
	for t in [0.28, 0.6]:
		var a: Vector3 = (feet[0] as Vector3).lerp(apex, t)
		var b: Vector3 = (feet[1] as Vector3).lerp(apex, t)
		_beam(d, "f", a + Vector3(-0.2, 0, 0), b + Vector3(0.2, 0, 0), lw * 0.7)
	# the back stay to a ground anchor behind, with a stake block
	var anchor := Vector3(0, 0, H * 0.75)
	_beam(m, "f", anchor + Vector3(0, -0.3, 0), apex + Vector3(0, 0.2, 0.1), lw * 0.8)
	m.box("s", T(anchor + Vector3(0, 0.1, 0)), Vector3(1.0, 0.7, 1.0))
	# apex cap, sheave
	m.box("i", T(apex + Vector3(0, 0.25, 0)), Vector3(lw * 2.4, lw * 1.2, lw * 2.4))
	d.ring("i", T(apex + Vector3(0, -0.15, -0.25), Vector3(0, 0, 90)), 0.32, RelicMesh.ngon(0.06, 5), 16, 0.0, 360.0, true)
	# winch: two A cradles and a drum with crank handles, between the legs behind the feet
	var wz := 2.2
	for sx in [-1.1, 1.1]:
		_beam(m, "f", Vector3(sx, 0, wz - 0.6), Vector3(sx, 1.1, wz), 0.16)
		_beam(m, "f", Vector3(sx, 0, wz + 0.6), Vector3(sx, 1.1, wz), 0.16)
		d.box("i", T(Vector3(sx * 1.25, 1.1, wz)), Vector3(0.12, 0.12, 0.12))
		d.tube("i", PackedVector3Array([Vector3(sx * 1.3, 1.1, wz), Vector3(sx * 1.32, 1.1 - 0.45, wz + 0.1), Vector3(sx * 1.5, 1.1 - 0.45, wz + 0.1)]), 0.03, 5)
	m.lathe("f", T(Vector3(0, 1.1, wz), Vector3(0, 0, 90)), PackedVector2Array([Vector2(0.001, -1.0), Vector2(0.32, -1.0), Vector2(0.32, -0.92), Vector2(0.22, -0.9), Vector2(0.22, 0.9), Vector2(0.32, 0.92), Vector2(0.32, 1.0), Vector2(0.001, 1.0)]), 12, false)
	# rope wound on the drum
	for k in 6:
		d.ring("r", T(Vector3(-0.75 + k * 0.3, 1.1, wz), Vector3(0, 0, 90)), 0.25, RelicMesh.ngon(0.04, 5), 12, 0.0, 360.0, true)
	# drum to sheave (fixed run)
	d.tube("r", PackedVector3Array([Vector3(0, 1.36, wz), apex + Vector3(0, 0.15, -0.05)]), 0.035, 5)
	if slack:
		# the rope comes down slack and coils on the ground; the hook lies there
		var g := Vector3(0.6, 0.06, -reach - 0.4)
		var pts := RelicMesh.catenary(apex + Vector3(0, -0.45, -0.25), g + Vector3(0, 0.0, 0), -0.0, 8)
		d.tube("r", pts, 0.035, 5)
		for c in 3:
			d.ring("r", T(g + Vector3(0.6, 0.02 + c * 0.07, 0.3)), 0.45 + c * 0.08, RelicMesh.ngon(0.04, 5), 14, 0.0, 360.0, true)
		_hook_mesh(d, T(g + Vector3(-0.2, 0.15, 0), Vector3(0, 30, 80)))
	add_mesh(m, {"f": frame_stuff, "s": "stone", "i": "iron", "r": "timber"})
	add_mesh(d, {"f": frame_stuff, "s": "stone", "i": "iron", "r": "timber"}, null, "Detail", true)
	_hook = null
	_rope = null
	if not slack:
		_hook = Node3D.new()
		_hook.name = "Hook"
		add_node(_hook)
		var hm := RelicMesh.new()
		_hook_mesh(hm, Transform3D.IDENTITY)
		var hmi := MeshInstance3D.new()
		hmi.mesh = hm.commit({"i": mat("iron", true)})
		_hook.add_child(hmi)
		_rope = MeshInstance3D.new()
		_rope.name = "Rope"
		var cyl := CylinderMesh.new()
		cyl.top_radius = 0.035
		cyl.bottom_radius = 0.035
		cyl.height = 1.0
		cyl.radial_segments = 5
		cyl.rings = 1
		cyl.material = mat("timber", true)
		_rope.mesh = cyl
		add_node(_rope)


func _hook_mesh(hm: RelicMesh, t: Transform3D) -> void:
	# a block (pulley cheek), a shank and a curled hook; origin = the eye at the top
	hm.box("i", t * T(Vector3(0, -0.25, 0)), Vector3(0.22, 0.45, 0.32))
	hm.tube("i", PackedVector3Array([t * Vector3(0, -0.45, 0), t * Vector3(0, -0.85, 0)]), 0.045, 6)
	var pts := PackedVector3Array()
	for i in 9:
		var a := deg_to_rad(180.0 + i * 30.0)
		pts.append(t * Vector3(0.18 + cos(a) * 0.18, -1.0 + sin(a) * 0.2, 0))
	hm.tube("i", pts, 0.05, 6)


func _after_build() -> void:
	_apply_hoist()


func _apply_hoist() -> void:
	if not is_instance_valid(_hook) or not is_instance_valid(_rope):
		return
	var top := _apex + Vector3(0, -0.45, -0.25)
	var low_y := 1.15      # hook tip just above the ground
	var y := lerpf(low_y, top.y - 1.0, clampf(hoist, 0.0, 1.0))
	_hook.position = Vector3(top.x, y, top.z)
	var len := top.y - y
	_rope.position = Vector3(top.x, y + len / 2, top.z)
	_rope.scale = Vector3(1, maxf(len, 0.01), 1)
	if not cargo.is_empty() and is_inside_tree():
		var l := get_node_or_null(cargo) as Node3D
		if l:
			l.global_position = to_global(_hook.position + Vector3(0, -1.0 - load_offset, 0))


## Wind the hook to `v` (0..1) over `seconds` (default hoist_seconds).
func hoist_to(v: float, seconds := -1.0) -> void:
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(self, "hoist", v, hoist_seconds if seconds < 0.0 else seconds).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)


func _beam_t(a: Vector3, b: Vector3) -> Transform3D:
	var z := (b - a).normalized()
	var x := Vector3.UP.cross(z)
	if x.length() < 0.01:
		x = Vector3.RIGHT
	x = x.normalized()
	var y := z.cross(x).normalized()
	return Transform3D(Basis(x, y, z), (a + b) / 2)


func _beam(mm: RelicMesh, key: String, a: Vector3, b: Vector3, w: float) -> void:
	mm.box(key, _beam_t(a, b), Vector3(w, w, a.distance_to(b)))
