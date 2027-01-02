@tool
extends Node3D
## The twin plotters. Both carriages move together over the same ground, as the ship measures both ranges at once.
## `progress` 0..1 = how much of the sheets is drawn. One sheet takes `minutes`; 0 stops the machine.
@export_range(0.0, 1.0) var progress := 0.58:
	set(v): progress = v; _apply()
@export var minutes := 45.0
const COLUMNS := 160.0
const PAPER := Vector2(1.40, 1.12)
func _ready() -> void:
	_apply()
func _process(dt: float) -> void:
	if Engine.is_editor_hint() or minutes <= 0.0: return
	progress = fposmod(progress + dt / (minutes * 60.0), 1.0)
func _apply() -> void:
	if not is_inside_tree(): return
	var t := progress * COLUMNS
	var c := floorf(t)
	var along := t - c if int(c) % 2 == 0 else 1.0 - (t - c)
	for side in ["Optical", "Magnetic"]:
		var bed := get_node_or_null("Body/" + side) as Node3D
		if bed == null: continue
		(bed.get_node("Paper") as MeshInstance3D).set_instance_shader_parameter("progress", progress)
		(bed.get_node("Gantry") as Node3D).position.x = ((c + 0.5) / COLUMNS - 0.5) * PAPER.x
		(bed.get_node("Gantry/Pen") as Node3D).position.z = (along - 0.5) * PAPER.y
