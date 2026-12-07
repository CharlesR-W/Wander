extends Node3D
## Observatory wing helper: once the kit nodes have built, puts every mesh of the wing (this node's
## parent) whose world box lies wholly below `below_y` onto render layer 20 only, which the Weather
## sun leaves out (core/kit/weather.gd `sun_cull_mask`). Without it the sun lights the buried tunnel
## and lobby through the ground wherever its shadow map runs out or leaks (Room, CurvedStairs and
## Railing have no layer option). Fixtures' own lights still reach layer 20. No per-frame cost.

@export var below_y := -0.05
const UNDERGROUND := 1 << 19

func _ready() -> void:
	if Engine.is_editor_hint(): return
	# kit nodes rebuild deferred on load; CSG meshes need a frame to exist
	await get_tree().process_frame
	await get_tree().process_frame
	_walk(get_parent())

func _walk(n: Node) -> void:
	for c in n.get_children(true):
		if c is GeometryInstance3D:
			var g := c as GeometryInstance3D
			var box: AABB = g.global_transform * g.get_aabb()
			if box.size != Vector3.ZERO and box.end.y < below_y:
				g.layers = UNDERGROUND
		_walk(c)
