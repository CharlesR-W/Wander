extends AnimatableBody3D
## Origin is the cabin floor. A boards at +Z, B at -Z. Travel is in the parent's space.
## For a guarded landing, point landing_a/b at locked slide_door instances.
## Interaction: the `Control` button (and optional `ControlA`) inside runs a trip with the rider;
## `call_car(to_b)` brings the empty car to a dock (see rail_call_box.tscn).
## Optional children, all looked up by name: `Hum` and `Wheels` (looping AudioStreamPlayer3D,
## volume and pitch follow speed), `StartSound`, `Clunk` (one-shots), and meshes whose
## material_override is local_to_scene and emissive: `MovingLamp` (lit while moving),
## `DoorsLamp` (lit while the doors are open), under the root or under `Control`.
signal departed
signal arrived
@export var travel := Vector3(0, 0, -30)
@export_range(1, 600, 0.1, "or_greater") var duration := 120.0
@export var landing_a: NodePath
@export var landing_b: NodePath
var progress := 0.0
var dock_b := false
var cycling := false
var _origin: Vector3
var _last_value := 0.0

# Only the button offers an interaction. Looking at the floor or glass does nothing.
class TravelButton extends Area3D:
	var prompt := "Cross crevasse"

	func interact(player: Node) -> void:
		get_parent().start_crossing(player)

func _ready() -> void:
	_origin = position
	for n in ["Control", "ControlA"]:
		if has_node(n):
			get_node(n).set_script(TravelButton)
	for n in ["Hum", "Wheels"]:
		var p := get_node_or_null(n) as AudioStreamPlayer3D
		if p and p.stream:
			p.stream = Wander.looped(p.stream)
	_set_gate(1.0)
	_lamp("DoorsLamp", true)
	_lamp("MovingLamp", false)
	# Sibling landing doors may appear later in the scene file.
	_open_landing.call_deferred(true)

func _landing() -> Node:
	var path := landing_b if dock_b else landing_a
	return null if path.is_empty() else get_node_or_null(path)

func _open_landing(immediate := false) -> void:
	var landing := _landing()
	if landing:
		if immediate:
			landing.open_immediately()
		else:
			landing.request_open()

func start_crossing(player: Node) -> void:
	if cycling or not player is CharacterBody3D:
		return
	if not _inside_cabin(player):
		return
	_cycle(player)

## Send the car (empty) to dock B if `to_b`, else dock A. Does nothing while it is moving.
func call_car(to_b: bool) -> void:
	if cycling:
		return
	if dock_b == to_b:
		_open_landing()
		return
	_cycle(null)

func _cycle(rider: Node3D) -> void:
	cycling = true
	var landing := _landing()
	if landing:
		landing.request_close()
	var openness := 1.0
	while openness > 0.0:
		await get_tree().physics_frame
		if not _gate_clear(rider):
			# Someone stepped back into the threshold (or into the empty car). Reopen here.
			_open_landing()
			await _open_gate(openness)
			cycling = false
			return
		openness = move_toward(openness, 0.0, get_physics_process_delta_time() / 0.85)
		_set_gate(smoothstep(0.0, 1.0, openness))
	_lamp("DoorsLamp", false)
	while is_instance_valid(landing) and not landing.is_shut():
		await get_tree().physics_frame
	departed.emit()
	_lamp("MovingLamp", true)
	_play("StartSound")
	_play("Hum")
	_play("Wheels")
	_last_value = progress
	_set_speed(0.0)
	var sequence := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	sequence.tween_method(_move, progress, 0.0 if dock_b else 1.0, maxf(duration, 1.0)).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await sequence.finished
	_stop("Hum")
	_stop("Wheels")
	_play("Clunk")
	_lamp("MovingLamp", false)
	dock_b = not dock_b
	arrived.emit()
	_open_landing()
	await _open_gate(0.0)
	_lamp("DoorsLamp", true)
	landing = _landing()
	while is_instance_valid(landing) and not landing.is_fully_open():
		await get_tree().physics_frame
	cycling = false

func _gate_clear(rider: Node3D) -> bool:
	if rider:
		return _inside_cabin(rider)
	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player == null:
		return true
	var p := to_local(player.global_position)
	return absf(p.x) > 1.4 or absf(p.z) > 2.2 or p.y < -0.5 or p.y > 2.6

func _inside_cabin(player: Node3D) -> bool:
	var rider := to_local(player.global_position)
	# The passenger and their capsule must be clear of the open end's sliding leaves.
	# The closed end's leaves aren't moving, so the rider may stand against them.
	var open_end := -rider.z if dock_b else rider.z
	return absf(rider.x) < 1.02 and open_end < 1.32 and open_end > -1.38 and absf(rider.y) < 0.16

func _open_gate(openness: float) -> void:
	var sequence := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	sequence.tween_method(_set_gate, smoothstep(0, 1, openness), 1.0, maxf(0.02, 0.85 * (1.0 - openness))).set_trans(Tween.TRANS_SINE)
	await sequence.finished

func _move(value: float) -> void:
	var dt := get_physics_process_delta_time()
	if dt > 0.0:
		# Peak speed of a sine ease-in-out is pi/2 times the mean.
		var mean := 1.0 / maxf(duration, 1.0)
		_set_speed(clampf(absf(value - _last_value) / dt / (mean * PI * 0.5), 0.0, 1.0))
	_last_value = value
	progress = value
	position = _origin + travel * value

func _set_speed(s: float) -> void:
	var hum := get_node_or_null("Hum") as AudioStreamPlayer3D
	if hum:
		hum.volume_db = lerpf(-16.0, -4.0, sqrt(s))
		hum.pitch_scale = lerpf(0.82, 1.0, s)
	var wheels := get_node_or_null("Wheels") as AudioStreamPlayer3D
	if wheels:
		wheels.volume_db = lerpf(-40.0, -6.0, sqrt(s))
		wheels.pitch_scale = lerpf(0.5, 1.05, s)

func _play(n: String) -> void:
	var p := get_node_or_null(n) as AudioStreamPlayer3D
	if p and p.stream:
		p.play()

func _stop(n: String) -> void:
	var p := get_node_or_null(n) as AudioStreamPlayer3D
	if p:
		p.stop()

func _lamp(n: String, on: bool) -> void:
	# Lamps sharing a local_to_scene material switch together.
	var m := get_node_or_null(n) as GeometryInstance3D
	if m == null:
		m = get_node_or_null("Control/" + n) as GeometryInstance3D
	if m and m.material_override is StandardMaterial3D:
		(m.material_override as StandardMaterial3D).emission_energy_multiplier = 2.2 if on else 0.0

func _set_gate(openness: float) -> void:
	var side := "B" if dock_b else "A"
	get_node(side + "Left").position.x = -0.29 - 0.57 * openness
	get_node(side + "Right").position.x = 0.29 + 0.57 * openness
