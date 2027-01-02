extends StaticBody3D
## [E] target that works a spring.gd (or anything with press()).
@export var prompt := "Pull"
@export var target: NodePath
func interact(_player: Node) -> void:
	var t := get_node_or_null(target)
	if t:
		t.call("press")
