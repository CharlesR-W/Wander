extends Node
## Dev place only. Works around a harness timing bug: `walk` re-bakes the navmesh after each rail-car ride
## and waits two physics frames, but Godot 4.7's async navigation iterations take ~10-14 frames to
## publish the new mesh, so the next leg is planned on the old one (with the car still at the other dock).
## Turning async iterations off for the map and the harness's region makes the update land in time.
## The real fix belongs in core/harness/harness.gd (_task_walk / _bake_walk_region).

func _ready() -> void:
	var root := get_parent()
	NavigationServer3D.map_set_use_async_iterations(root.get_viewport().world_3d.navigation_map, false)
	root.child_entered_tree.connect(_on_child)

func _on_child(n: Node) -> void:
	if n is NavigationRegion3D:
		NavigationServer3D.region_set_use_async_iterations((n as NavigationRegion3D).get_rid(), false)
