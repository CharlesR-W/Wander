extends StaticBody3D
## Mount the plate centre at 1.2 m; local +Z faces the room.
@export var fixtures: Array[NodePath] = []
@export var fixture_group: StringName
@export var click: AudioStream
var prompt := "Lights"

func interact(_player: Node) -> void:
	var targets: Array[Node] = []
	for path in fixtures:
		var fixture := get_node_or_null(path)
		if fixture is Fixture and not targets.has(fixture):
			targets.append(fixture)
	if not fixture_group.is_empty():
		for fixture in get_tree().get_nodes_in_group(fixture_group):
			if fixture is Fixture and not targets.has(fixture):
				targets.append(fixture)
	if targets.is_empty():
		return
	# Switching a mixed circuit on restores a lamp switched off at its shade.
	var turn_on := targets.any(func(f): return not f.on)
	for fixture in targets:
		fixture.set_on(turn_on)
	$Rocker.rotation.x = deg_to_rad(-9.0 if turn_on else 9.0)
	if click:
		$Click.stream = click
		$Click.play()
