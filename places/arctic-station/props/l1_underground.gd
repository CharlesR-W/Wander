extends Node3D
## L-1 wing helper (after wings/obs_underground.gd): once the kit nodes have built, puts every mesh of
## the wing (this node's parent) whose box lies wholly below `below_y` onto render layer 20 only, which
## the Weather sun leaves out (core/kit/weather.gd `sun_cull_mask`). `below_y` is in the PARENT's frame,
## so the same value works in the dev place and in the assembled station. Fixture lights still reach
## layer 20. No per-frame cost.

@export var below_y := 5.95
const UNDERGROUND := 1 << 19

func _ready() -> void:
	if Engine.is_editor_hint(): return
	await get_tree().process_frame
	await get_tree().process_frame
	var p := get_parent() as Node3D
	_walk(p, p.to_global(Vector3(0, below_y, 0)).y)

func _walk(n: Node, limit: float) -> void:
	for c in n.get_children(true):
		if c is GeometryInstance3D:
			var g := c as GeometryInstance3D
			var box: AABB = g.global_transform * g.get_aabb()
			if box.size != Vector3.ZERO and box.end.y < limit:
				g.layers = UNDERGROUND
		_walk(c, limit)
