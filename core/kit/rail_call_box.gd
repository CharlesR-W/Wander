extends StaticBody3D
## Wall call button for a rail car (assets/shared/props/rail_call_box.tscn). Mount the origin on
## the wall at about 1.15 m, +Z facing the room. `car` points at the rail_car instance; `dock`
## says which landing this box serves. The green `Lamp` (local_to_scene emissive material)
## stays lit from the press until the car has arrived here.
@export var car: NodePath
@export_enum("A", "B") var dock := "A"
var prompt := "Call car"
var _waiting := false

func _ready() -> void:
	_set_lamp(false)
	var c := _car()
	if c:
		c.arrived.connect(_on_arrived)

func _car() -> Node:
	return null if car.is_empty() else get_node_or_null(car)

func interact(_player: Node) -> void:
	var c := _car()
	if c == null:
		return
	$Press.play()
	var to_b := dock == "B"
	if c.dock_b == to_b and not c.cycling:
		c.call_car(to_b)  # already here: just reopens the landing
		return
	_waiting = true
	_set_lamp(true)
	if not c.cycling:
		c.call_car(to_b)
	else:
		# Car busy (e.g. heading the other way): call it back once it arrives.
		await c.arrived
		await get_tree().create_timer(1.5).timeout
		if c.dock_b != to_b:
			while c.cycling:
				await get_tree().physics_frame
			c.call_car(to_b)

func _on_arrived() -> void:
	var c := _car()
	if _waiting and c and c.dock_b == (dock == "B"):
		_waiting = false
		_set_lamp(false)

func _set_lamp(on: bool) -> void:
	var m := get_node_or_null("Lamp") as GeometryInstance3D
	if m and m.material_override is StandardMaterial3D:
		(m.material_override as StandardMaterial3D).emission_energy_multiplier = 2.5 if on else 0.0
