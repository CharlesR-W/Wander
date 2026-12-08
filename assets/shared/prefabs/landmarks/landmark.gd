@tool
extends Node3D
## Root of every landmark prefab (assets/shared/prefabs/landmarks/). Switches detail by distance with
## Godot's visibility ranges, as a hierarchical LOD:
##   `Far`  - one merged low-detail MeshInstance3D (palette material, one draw). Drawn from
##            `near_end` metres on; it is the visibility parent of everything under `Near`, so near
##            and far switch on the SAME distance (Far's AABB centre) and never leave a gap.
##   `Near` - the detailed meshes (any depth, module or glTF instances too): drawn only while Far is
##            out of range, dither-fading out over `margin` m while Far is already drawn behind them.
##   `FarExtra*` - optional far-only pieces that move (windmill sails): same range as Far.
## Everything else (colliders, a beacon, a lit window) is always drawn, and so is any subtree under
## Near whose root has metadata `light_volume` or `lm_always` (out_tower's sweeping lantern beams).
## Override `near_end` per instance where a place needs the detail farther out.
@export var near_end := 150.0:
	set(v):
		near_end = v
		if is_inside_tree():
			_apply()
@export var margin := 20.0:
	set(v):
		margin = v
		if is_inside_tree():
			_apply()


func _ready() -> void:
	_apply()


func _apply() -> void:
	var far := get_node_or_null("Far") as GeometryInstance3D
	var near := get_node_or_null("Near")
	if far == null or near == null:
		return
	far.visibility_range_begin = near_end
	far.visibility_range_begin_margin = margin
	far.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DEPENDENCIES
	for c in get_children():
		if c.name.begins_with("FarExtra"):
			for g in _geometry(c):
				g.visibility_range_begin = near_end
				g.visibility_range_begin_margin = margin
				g.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	for g in _geometry(near, true):
		g.visibility_parent = g.get_path_to(far)


func _geometry(n: Node, skip_always := false) -> Array[GeometryInstance3D]:
	var out: Array[GeometryInstance3D] = []
	if skip_always and (n.has_meta("light_volume") or n.has_meta("lm_always")):
		return out
	if n is GeometryInstance3D:
		out.append(n)
	for c in n.get_children(true):
		out.append_array(_geometry(c, skip_always))
	return out
