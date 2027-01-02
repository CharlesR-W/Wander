@tool
extends Node3D
## One bay of the computer. `level` warms or cools its valves together; `lit` is the soft light it throws on the floor
## (in a rank, light every second or third bay only). `door_angle` swings the glazed door, if it has one.
@export_range(0.0, 2.0) var level := 1.0:
	set(v): level = v; _apply()
@export var lit := true:
	set(v): lit = v; _apply()
@export_range(0.0, 150.0) var door_angle := 0.0:
	set(v): door_angle = v; _apply()
@export var random_seed := 0:
	set(v): random_seed = v; _apply()
func _ready() -> void:
	_apply()
func _apply() -> void:
	if not is_inside_tree(): return
	var body := get_node_or_null("Body")
	if body == null: return
	for n in body.find_children("*", "GeometryInstance3D", true, false):
		if n.has_method("valve_mesh"):
			n.level = level
			if random_seed: n.random_seed = random_seed * 31 + n.get_index()
		else:
			(n as GeometryInstance3D).set_instance_shader_parameter("level", level)
	for l in body.find_children("Glow*", "Light3D", true, false):
		(l as Light3D).visible = lit and level > 0.01
		if not l.has_meta("e"): l.set_meta("e", (l as Light3D).light_energy)
		(l as Light3D).light_energy = float(l.get_meta("e")) * level
	var door := body.get_node_or_null("Door") as Node3D
	if door: door.rotation_degrees.y = -door_angle
