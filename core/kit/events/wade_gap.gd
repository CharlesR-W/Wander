@tool
class_name WadeGap
extends Node3D
## Opens a gap in a WaterLake's invisible wade walls (docs/recipes/water.md "Wading") inside a box of
## `size` centred on this node, while `open` is true. A set piece that lets you cross
## deep water (stepping stones, a raised causeway) sets `open` from its Sequence. The walls are the
## lake's own `_WadeWalls` shapes, switched off, not removed; the lake is built first if it isn't.
## (Workaround until the water kit has a public way to do this: see docs/recipes/events.md.)

@export var size := Vector3(2, 6, 10)
@export var open := false:
	set(v):
		open = v
		if is_inside_tree() and not Engine.is_editor_hint(): _apply()


func _ready() -> void:
	if Engine.is_editor_hint(): return
	if open: _apply.call_deferred()


func _apply() -> void:
	var inv := global_transform.affine_inverse()
	var box := AABB(-size * 0.5, size)
	for lake in get_tree().get_nodes_in_group("water_lake"):
		if lake.has_method("build"): lake.build()
		var walls := lake.get_node_or_null("_WadeWalls")
		if walls == null: continue
		for cs in walls.get_children():
			if cs is CollisionShape3D and box.has_point(inv * (cs as CollisionShape3D).global_position):
				(cs as CollisionShape3D).set_deferred("disabled", open)
