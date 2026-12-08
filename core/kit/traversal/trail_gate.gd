@tool
class_name TrailGate
extends Node3D
## A wooden field gate on [E] (docs/recipes/traversal.md): two posts and a braced five-bar leaf.
## Origin = the ground at the middle of the gateway; the gateway spans X (-width/2 .. +width/2), so
## line the posts up with a wall or fence along X. The leaf hangs on the -X post (`hinge_right`
## for +X) and swings toward -Z (`swing_back` for +Z). The hinge is a core/kit/door.gd node, so
## the gate behaves like a door: `wander walk` bakes it open and opens it when it reaches it, and
## an Actuator can call `toggle()`. The leaf has an invisible box up to 1.9 m (the player can't
## climb a gate anyway) so the [E] ray at eye height finds it.
const TM = preload("res://core/kit/traversal/timber_mesh.gd")
const DOOR = preload("res://core/kit/door.gd")

@export var width := 1.6:                  ## between the posts
	set(v): width = v; _queue()
@export var height := 1.15:
	set(v): height = v; _queue()
@export var hinge_right := false:
	set(v): hinge_right = v; _queue()
@export var swing_back := false:
	set(v): swing_back = v; _queue()
@export var open_angle := 100.0:
	set(v): open_angle = v; _queue()
@export var start_open := false:
	set(v): start_open = v; _queue()
@export var locked := false:
	set(v): locked = v; _queue()
@export_multiline var locked_text := "It's tied shut.":
	set(v): locked_text = v; _queue()
@export var sound: AudioStream:            ## played on open/close (e.g. sfx/out_creak_b.ogg)
	set(v): sound = v; _queue()
@export var timber_material: Material:     ## trail_timber.tres (UV-mapped: the leaf moves)
	set(v): timber_material = v; _queue()
@export var post_material: Material:       ## trail_timber_dark.tres
	set(v): post_material = v; _queue()
@export var iron_material: Material:       ## trail_iron.tres
	set(v): iron_material = v; _queue()

var _queued := false
var _hinge: Node3D

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

## Open or close the gate (for an Actuator's `method`).
func toggle() -> void:
	if _hinge: _hinge.interact(null)

func open() -> void:
	if _hinge and not _hinge._open: _hinge.interact(null)

func close() -> void:
	if _hinge and _hinge._open: _hinge.interact(null)

func _rebuild() -> void:
	_queued = false
	TM.clear(self)
	var hs := 1.0 if hinge_right else -1.0         # hinge side (x sign)
	var hw := width * 0.5
	var posts := TM.new()
	var ph := height + 0.2
	for sx: float in [-1.0, 1.0]:
		posts.timber("post", Vector3(sx * (hw + 0.09), -0.5, 0), Vector3(sx * (hw + 0.09), ph, 0), 0.16, 0.16, Vector3.RIGHT, Vector2(sx, 0))
		posts.plank("post", Vector3(sx * (hw + 0.09), ph + 0.02, 0), Vector3.RIGHT, Vector3.UP, Vector3(0.2, 0.04, 0.2))   # cap
	posts.commit(self, {"post": post_material}, true, post_material, "_Posts")
	TM.boxes_body(self, [{"pos": Vector3(-(hw + 0.09), ph * 0.5, 0), "size": Vector3(0.18, ph, 0.18)},
		{"pos": Vector3(hw + 0.09, ph * 0.5, 0), "size": Vector3(0.18, ph, 0.18)}], "wood", "_PostBody")
	# hinge node (door.gd) on the hinge post's inner face
	_hinge = Node3D.new()
	_hinge.name = "_Hinge"
	_hinge.set_script(DOOR)
	_hinge.position = Vector3(hs * hw, 0, 0)
	_hinge.rotation_degrees.y = 0.0 if not hinge_right else 180.0
	var ang := open_angle if not swing_back else -open_angle
	if hinge_right: ang = -ang
	_hinge.open_angle = ang
	_hinge.prompt = "Open gate"
	_hinge.duration = 1.6
	_hinge.locked = locked
	_hinge.locked_text = locked_text
	_hinge.start_open = start_open and not Engine.is_editor_hint()
	_hinge.sound = sound
	var leaf := AnimatableBody3D.new()
	leaf.name = "Leaf"
	leaf.sync_to_physics = false
	leaf.set_meta("footstep", "wood")
	_hinge.add_child(leaf)
	# the leaf, in hinge space: runs +X from the hinge for `lw`
	var lw := width - 0.04
	var m := TM.new()
	var y0 := 0.12
	m.timber("wood", Vector3(0.05, y0 - 0.02, 0), Vector3(0.05, height, 0), 0.1, 0.07, Vector3.RIGHT, Vector2(0, 0))      # hinge stile
	m.timber("wood", Vector3(lw - 0.04, y0 - 0.02, 0), Vector3(lw - 0.04, height - 0.02, 0), 0.08, 0.07, Vector3.RIGHT, Vector2(1, 0))   # latch stile
	var bars := 5
	for i in bars:
		var y := lerpf(y0 + 0.05, height - 0.05, float(i) / (bars - 1))
		var hgt := 0.1 if i == bars - 1 else 0.085
		m.timber("wood", Vector3(0.05, y, 0.0), Vector3(lw - 0.03, y, 0.0), 0.04, hgt, Vector3.UP, Vector2(i * 0.37, 0.2))
	# diagonal brace, from the foot of the hinge stile to the top of the latch stile, on the back face
	m.timber("wood", Vector3(0.1, y0 + 0.06, -0.035), Vector3(lw - 0.1, height - 0.08, -0.035), 0.035, 0.09, Vector3.BACK, Vector2(0.5, 0.5))
	m.timber("wood", Vector3(lw * 0.5, y0 + 0.06, -0.035), Vector3(lw * 0.5, height - 0.06, -0.035), 0.035, 0.08, Vector3.BACK, Vector2(0.9, 0.1))
	for y: float in [y0 + 0.08, height - 0.1]:   # strap hinges and pins
		m.box("iron", Vector3(0.22, y, 0.025), Vector3(0.42, 0.04, 0.008))
		m.tube("iron", Vector3(-0.02, y - 0.05, 0), Vector3(-0.02, y + 0.05, 0), 0.014, 6, true)
	m.box("iron", Vector3(lw + 0.02, height - 0.25, 0.0), Vector3(0.12, 0.025, 0.03))   # latch bar
	m.commit(leaf, {"wood": timber_material, "iron": iron_material}, true, timber_material, "Mesh")
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(lw - 0.05, 1.9 - y0, 0.12)
	cs.shape = box
	cs.position = Vector3(lw * 0.5, y0 + (1.9 - y0) * 0.5, 0)
	leaf.add_child(cs)
	add_child(_hinge, false, Node.INTERNAL_MODE_FRONT)

