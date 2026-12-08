@tool
class_name Stairs
extends Node3D
## Solid straight staircase. Origin = centre of the bottom edge of the first step;
## climbs toward -Z. Visual steps + an invisible smooth ramp for walking. The player walks only the
## ramp, so any `step_height` is walkable; `wander walk` also navigates the ramp (the steps are in the
## group "nav_skip", which the harness leaves out of its navmesh).
@export var rise := 2.8:
	set(v): rise = v; _queue()
@export var run := 4.2:
	set(v): run = v; _queue()
@export var width := 1.1:
	set(v): width = v; _queue()
@export var step_height := 0.175:
	set(v): step_height = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
@export var footstep := "concrete"

var _queued := false

func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.name.begins_with("_"): c.free()
	var n := maxi(1, roundi(rise / step_height))
	var sh := rise / n
	var sd := run / n
	var csg := CSGCombiner3D.new()
	csg.name = "_Steps"
	csg.add_to_group("nav_skip")
	add_child(csg, false, Node.INTERNAL_MODE_FRONT)
	for i in n:
		var b := CSGBox3D.new()
		var top := sh * (i + 1)
		b.size = Vector3(width, top, sd)
		b.position = Vector3(0, top / 2.0, -sd * (i + 0.5))
		b.material = material
		csg.add_child(b)
	var body := StaticBody3D.new()
	body.name = "_Ramp"
	body.set_meta("footstep", footstep)
	var shape := CollisionShape3D.new()
	var poly := ConvexPolygonShape3D.new()
	var w := width / 2.0
	poly.points = PackedVector3Array([
		Vector3(-w, 0, sd / 2), Vector3(w, 0, sd / 2),
		Vector3(-w, rise, -run + sd / 2), Vector3(w, rise, -run + sd / 2),
		Vector3(-w, rise, -run), Vector3(w, rise, -run),
		Vector3(-w, 0, -run), Vector3(w, 0, -run),
	])
	shape.shape = poly
	body.add_child(shape)
	add_child(body, false, Node.INTERNAL_MODE_FRONT)
