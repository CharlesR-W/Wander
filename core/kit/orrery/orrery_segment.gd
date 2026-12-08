@tool
class_name OrrerySegment
extends StaticBody3D
## A fallen length of one of the Orrery's armillary bands (docs/recipes/orrery.md): the same profile,
## beads, joint plates and rivets as the rings (Orrery.ring_band), with bronze end caps, more
## weathered. Origin = the middle of the arc's centre line; the band lies flat in local XZ, its arc
## bowing toward -Z (the ring's centre is at +Z * radius). Tip it, sink it, lean it on its edge as the
## place needs. Pair it with the Orrery's `broken_ring` / `broken_arc` so the gap and the fallen piece
## match (adv-stacks: ring 0, radius 31, 26 degrees).
const OM = preload("res://core/kit/orrery/orrery_mesh.gd")
const OrreryScript = preload("res://core/kit/orrery/orrery.gd")
const MAT := "res://assets/shared/prefabs/orrery/materials/"

@export var radius := 31.0:
	set(v): radius = v; _queue()
@export var half_width := 1.25:
	set(v): half_width = v; _queue()
@export var arc := 26.0:                     ## degrees of band
	set(v): arc = v; _queue()
@export_range(0.0, 1.0) var weathering := 0.85:
	set(v): weathering = v; _queue()

var _queued := false

func _ready() -> void:
	set_meta("footstep", "metal")
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.name.begins_with("_"): c.free()
	var b := OM.new()
	var dd := OM.new()
	# the band's middle at the origin: the ring centre sits at +Z * radius
	b.xf = Transform3D(Basis.IDENTITY, Vector3(0, 0, radius))
	dd.xf = b.xf
	b.collide = true
	OrreryScript.ring_band(b, dd, radius, half_width, 90.0 - arc * 0.5, 90.0 + arc * 0.5)
	var mats := {}
	for slot in ["brass", "engraved", "bronze", "bright"]:
		var nm: String = {"brass": "brass", "engraved": "brass_engraved", "bronze": "bronze_dark", "bright": "brass_bright"}[slot]
		mats[slot] = load(MAT + nm + ".tres")
	var main := b.commit(self, mats, true, mats["brass"], "_Mesh")
	var riv := dd.commit(self, mats, false, mats["brass"], "_Rivets")
	riv.visibility_range_end = 25.0
	for mi in [main, riv]:
		mi.set_instance_shader_parameter("weathering", weathering)
	b.commit_body(self)
