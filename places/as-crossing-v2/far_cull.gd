extends Node
## Dev place experiment (rail v2 look-back): once the wings have built, give every small mesh in the
## listed wings a visibility range, so the far room's view of the whole base (200-300 m away) doesn't
## draw thousands of books, chairs and fittings that are sub-pixel there. Measured with `wander perf`.
## A place-level version of this (or per-wing visibility ranges) is for the orchestrator to decide.

@export var wings: Array[NodePath] = []
@export var max_size := 8.0        ## meshes whose largest AABB side is below this get the range
@export var range_end := 120.0
@export var margin := 10.0

func _ready() -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	var n := 0
	for p in wings:
		var w := get_node_or_null(p)
		if w: n += _walk(w)
	print("far_cull: ranged %d meshes" % n)

func _walk(node: Node) -> int:
	var n := 0
	for c in node.get_children(true):
		if c is GeometryInstance3D:
			var g := c as GeometryInstance3D
			var box: AABB = g.get_aabb() if g is VisualInstance3D else AABB()
			var s := box.size * g.global_transform.basis.get_scale().abs()
			if box.size != Vector3.ZERO and maxf(s.x, maxf(s.y, s.z)) < max_size and g.visibility_range_end == 0.0:
				g.visibility_range_end = range_end
				g.visibility_range_end_margin = margin
				n += 1
		n += _walk(c)
	return n
