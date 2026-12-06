extends StaticBody3D
## Something readable (a letter, a sign, a notebook). Needs a CollisionShape3D and a mesh/decal child.
@export var prompt := "Read"
@export_multiline var text := ""

func interact(_player: Node) -> void:
	Wander.show_note(text)
