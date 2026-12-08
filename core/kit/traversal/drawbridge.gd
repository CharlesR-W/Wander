@tool
class_name Drawbridge
extends Node3D
## A timber drawbridge (or a single plank that swings down) over a gap (docs/recipes/traversal.md).
## Origin = the near lip's ground at the middle of the hinge; the deck runs `length` m toward -Z
## and rests on the far lip, which should be at the same height (+-0.1 m). Two posts at the hinge
## carry ropes to the deck's tip. Raised, it stands `raised_angle` degrees up; `toggle()`,
## `lower()` and `raise()` swing it (an Actuator lever or crank calls `toggle`).
## `wander walk` can't pull levers, so under `walk` it starts lowered (`walk_lowered`).
## Collision moves with the deck (AnimatableBody3D); the far end gets a short sunk ramp.
const TM = preload("res://core/kit/traversal/timber_mesh.gd")

@export var length := 4.0:
	set(v): length = v; _queue()
@export var width := 1.4:
	set(v): width = v; _queue()
@export var raised_angle := 78.0:
	set(v): raised_angle = v; _queue()
@export var lowered := false:              ## start lowered
	set(v): lowered = v; _queue()
@export var walk_lowered := true
@export var duration := 4.0
@export var gantry := true:                ## posts and ropes at the hinge (false: a bare plank)
	set(v): gantry = v; _queue()
@export var sound: AudioStream             ## while it moves (e.g. sfx/out_creak_a.ogg)
@export var plank_material: Material:      ## trail_timber.tres (UV-mapped: it moves)
	set(v): plank_material = v; _queue()
@export var post_material: Material:       ## trail_timber_dark.tres
	set(v): post_material = v; _queue()
@export var rope_material: Material:       ## trail_rope.tres
	set(v): rope_material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var _queued := false
var _leaf: Node3D
var _ropes: Array[MeshInstance3D] = []
var _tops: Array[Vector3] = []
var _down := false
var _tw: Tween

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func toggle() -> void:
	_swing(not _down)

func lower() -> void:
	_swing(true)

func raise() -> void:
	_swing(false)

func is_lowered() -> bool:
	return _down

func _swing(down: bool) -> void:
	if _leaf == null or down == _down: return
	_down = down
	if _tw: _tw.kill()
	if sound:
		var p := AudioStreamPlayer3D.new(); p.stream = sound; add_child(p); p.play()
		p.finished.connect(p.queue_free)
	_tw = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	_tw.tween_property(_leaf, "rotation_degrees:x", 0.0 if down else raised_angle, duration)
	set_process(true)
	await _tw.finished
	set_process(false)
	_update_ropes()

func _rebuild() -> void:
	_queued = false
	TM.clear(self)
	_ropes.clear(); _tops.clear()
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	var hw := width * 0.5
	_down = lowered or (walk_lowered and not Engine.is_editor_hint() and Harness.active and "walk" in Harness.job.get("tasks", []))
	_leaf = Node3D.new()
	_leaf.name = "_Leaf"
	_leaf.rotation_degrees.x = 0.0 if _down else raised_angle
	add_child(_leaf, false, Node.INTERNAL_MODE_FRONT)
	var body := AnimatableBody3D.new()
	body.name = "Deck"
	body.sync_to_physics = false
	body.set_meta("footstep", "wood")
	_leaf.add_child(body)
	var m := TM.new()
	var th := 0.06
	var n := maxi(2, floori(length / 0.22))
	for k in n:
		var z := -(k + 0.5) * length / n
		m.plank("plank", Vector3(rng.randf_range(-0.01, 0.01), -th * 0.5, z), Vector3.RIGHT.rotated(Vector3.UP, deg_to_rad(rng.randf_range(-0.6, 0.6))), Vector3.UP,
			Vector3(length / n - 0.012, th, width + rng.randf_range(-0.02, 0.02)), Vector2(rng.randf() * 4.0, rng.randf() * 4.0))
	for sx: float in [-1.0, 1.0]:
		m.timber("post", Vector3(sx * (hw - 0.15), -th - 0.09, 0.0), Vector3(sx * (hw - 0.15), -th - 0.09, -length), 0.12, 0.18, Vector3.UP, Vector2(sx, 0))
		m.timber("plank", Vector3(sx * (hw - 0.04), 0.05, -0.05), Vector3(sx * (hw - 0.04), 0.05, -length + 0.05), 0.08, 0.1, Vector3.UP, Vector2(sx, 1))  # kerb
	m.tube("rope", Vector3(-hw + 0.04, 0.12, -length + 0.12), Vector3(hw - 0.04, 0.12, -length + 0.12), 0.02, 5)   # tip bar for the ropes
	m.commit(body, {"plank": plank_material, "post": post_material, "rope": rope_material}, true, plank_material, "Mesh")
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(width, 0.2, length + 0.1)
	cs.shape = box
	cs.position = Vector3(0, -0.1, -length * 0.5)
	body.add_child(cs)
	# fixed parts: hinge sill, posts, far-end ramp
	var f := TM.new()
	f.pole("post", Vector3(-hw - 0.3, -0.12, 0.1), Vector3(hw + 0.3, -0.12, 0.1), 0.12, 8)
	var fixed := TM.body(self, "wood")
	TM.slab(fixed, Vector3(-hw, 0, 1.0), Vector3(hw, 0, 1.0), Vector3(-hw, 0, 0.02), Vector3(hw, 0, 0.02), 0.3)
	var q := -length - 0.9
	TM.slab(fixed, Vector3(-hw, 0, -length + 0.02), Vector3(hw, 0, -length + 0.02), Vector3(-hw, -0.12, q), Vector3(hw, -0.12, q), 0.3)
	if gantry:
		var ph := 2.6
		for sx: float in [-1.0, 1.0]:
			var x := sx * (hw + 0.2)
			f.timber("post", Vector3(x, -0.6, 0.2), Vector3(x, ph, 0.2), 0.16, 0.16, Vector3.BACK, Vector2(sx, 2))
			f.tube("rope", Vector3(x, ph - 0.25, 0.2), Vector3(x, ph - 0.25, 0.75), 0.02, 5)
			_tops.append(Vector3(x, ph - 0.12, 0.2))
		f.timber("post", Vector3(-hw - 0.32, ph + 0.05, 0.2), Vector3(hw + 0.32, ph + 0.05, 0.2), 0.14, 0.16, Vector3.UP, Vector2(0, 3))
		for b in [{"pos": Vector3(-hw - 0.2, 1.0, 0.2), "size": Vector3(0.18, 3.2, 0.18)}, {"pos": Vector3(hw + 0.2, 1.0, 0.2), "size": Vector3(0.18, 3.2, 0.18)}]:
			var c2 := CollisionShape3D.new(); var b2 := BoxShape3D.new(); b2.size = b["size"]; c2.shape = b2; c2.position = b["pos"]
			fixed.add_child(c2)
		for i in 2:
			var r := MeshInstance3D.new()
			r.name = "_Rope%d" % i
			var cyl := CylinderMesh.new()
			cyl.top_radius = 0.018; cyl.bottom_radius = 0.018; cyl.height = 1.0; cyl.radial_segments = 5; cyl.rings = 1
			cyl.material = rope_material
			r.mesh = cyl
			add_child(r, false, Node.INTERNAL_MODE_FRONT)
			_ropes.append(r)
	f.commit(self, {"post": post_material, "rope": rope_material}, true, post_material, "_Fixed")
	_update_ropes()
	set_process(false)

func _process(_dt: float) -> void:
	_update_ropes()

func _update_ropes() -> void:
	if _leaf == null: return
	var hw := width * 0.5
	for i in _ropes.size():
		var a := _tops[i]
		var b := _leaf.transform * Vector3((-1.0 if i == 0 else 1.0) * (hw - 0.04), 0.12, -length + 0.12)
		var d := b - a
		var L := d.length()
		if L < 0.01: continue
		var y := d / L
		var x := y.cross(Vector3.FORWARD if absf(y.z) < 0.9 else Vector3.RIGHT).normalized()
		var z := x.cross(y)
		_ropes[i].transform = Transform3D(Basis(x, y * L, z), (a + b) * 0.5)
