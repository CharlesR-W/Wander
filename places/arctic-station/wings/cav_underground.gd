extends Node3D
## Cavern wing helper: once the kit nodes have built, puts every mesh of the wing (this node's parent)
## onto render layer 20 only, which the Weather sun leaves out (core/kit/weather.gd `sun_cull_mask`).
## The whole wing is buried (master Y -23..-6.4), and Room, Stairs, Walkway, SteelStairs, Railing and
## the prop scenes have no layer option. Fixtures' and floodlights' own lights still reach layer 20.
## Copy of wings/obs_underground.gd without its height test (in the dev place the wing sits at the
## origin, above y 0). No per-frame cost.

const UNDERGROUND := 1 << 19

func _ready() -> void:
	if Engine.is_editor_hint(): return
	await get_tree().process_frame
	await get_tree().process_frame
	_walk(get_parent())

func _walk(n: Node) -> void:
	for c in n.get_children(true):
		if c is GeometryInstance3D:
			(c as GeometryInstance3D).layers = UNDERGROUND
		_walk(c)
