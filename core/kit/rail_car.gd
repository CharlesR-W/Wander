extends AnimatableBody3D
## Origin is the cabin floor. A boards at +Z, B at -Z. Travel is in the parent's space.
## For a guarded landing, point landing_a/b at locked slide_door instances.
## Interaction: the `Control` button (and optional `ControlA`) inside runs a trip with the rider;
## `call_car(to_b)` brings the empty car to a dock (see rail_call_box.tscn).
## Optional children, all looked up by name: `Hum` and `Wheels` (looping AudioStreamPlayer3D,
## volume and pitch follow speed), `StartSound`, `Clunk` (one-shots), and meshes whose
## material_override is local_to_scene and emissive: `MovingLamp` (lit while moving),
## `DoorsLamp` (lit while the doors are open), under the root or under `Control`.
## Weight (all optional, all AudioStreamPlayer3D children found by name): `Rumble` (body loop, follows
## speed), `Strain` (motor loop, loudest while accelerating, pitch winds up with speed), `Joint` (one-shot,
## ideally an AudioStreamRandomizer with max_polyphony >= 2, struck by each axle at every
## `joint_spacing` metres travelled, so its cadence is the car's real speed), `Creak` (randomizer, at
## irregular `creak_interval` seconds while moving, or on demand via `creak()`), `Jolt` (as it moves
## off) and `Settle` (as it stops). Each loop's volume_db in the scene is its level at full speed/load.
signal departed
signal arrived
@export var travel := Vector3(0, 0, -30)
@export_range(1, 600, 0.1, "or_greater") var duration := 120.0
@export var landing_a: NodePath
@export var landing_b: NodePath
## Hum and Wheels volume (dB) at rest and at full speed.
@export var hum_db := Vector2(-16.0, -4.0)
@export var wheels_db := Vector2(-40.0, -6.0)
## Metres between rail joints (0: no `Joint` knocks) and between the car's two axles.
@export var joint_spacing := 0.0
@export var axle_spacing := 1.6
## Seconds between `Creak`s while moving (random in this range).
@export var creak_interval := Vector2(4.0, 11.0)
## While a rider is aboard, play each sound at exactly its volume_db (distance attenuation off) instead of
## pinned at max_db by the large unit_size. Off by default for old scenes; without it, volume_db changes
## (speed, exposure) above roughly -20 dB are inaudible aboard.
@export var exact_ride_levels := false
var progress := 0.0
var dock_b := false
var cycling := false
var _origin: Vector3
var _last_value := 0.0
var _ride_t := 0.0      # seconds since this trip's motion began
var _start_value := 0.0
var _next_knock := 0.0  # metres travelled at the next axle-over-joint
var _knock_rear := false
var _next_creak := 0.0
var _full_db := {}      # loop player -> its scene volume_db (level at full speed/load)
var _ride_saved := {}   # AudioStreamPlayer3D -> [unit_size, panning_strength] while a rider is aboard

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
	for n in ["Hum", "Wheels", "Rumble", "Strain"]:
		var p := get_node_or_null(n) as AudioStreamPlayer3D
		if p and p.stream:
			p.stream = Wander.looped(p.stream)
			_full_db[n] = p.volume_db
	_set_gate(1.0)
	_lamp("DoorsLamp", true)
	_lamp("MovingLamp", false)
	# Sibling landing doors may appear later in the scene file.
	_open_landing.call_deferred(true)
	Wander.player_teleported.connect(_on_player_teleported)

## A teleport (pause menu "Go to") skips the ride. If the car is idle and the player lands nearer the
## other dock (e.g. straight into the far room), the car is already waiting there, doors open, as if
## they had ridden it: they can ride back. The landing it left shuts at once.
func _on_player_teleported(player: Node3D) -> void:
	if cycling or not is_inside_tree():
		return
	var other: Vector3 = (get_parent() as Node3D).global_transform * (_origin + travel * (0.0 if dock_b else 1.0))
	if player.global_position.distance_to(other) >= player.global_position.distance_to(global_position):
		return
	var left := _landing()
	if left and left.has_method("close_immediately"):
		left.close_immediately()
	_set_gate(0.0)
	dock_b = not dock_b
	progress = 1.0 if dock_b else 0.0
	_last_value = progress
	position = _origin + travel * progress
	_set_gate(1.0)
	_lamp("DoorsLamp", true)
	_lamp("MovingLamp", false)
	_open_landing(true)
	arrived.emit()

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
	if rider:
		_ride_mix(true)
	_lamp("MovingLamp", true)
	_play("StartSound")
	_play("Jolt")
	for n in ["Hum", "Wheels", "Rumble", "Strain"]:
		_play(n)
	_last_value = progress
	_start_value = progress
	_ride_t = 0.0
	_knock_rear = false
	_next_knock = joint_spacing * 0.5
	_next_creak = randf_range(creak_interval.x, creak_interval.y) * 0.6
	_set_speed(0.0)
	var sequence := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	sequence.tween_method(_move, progress, 0.0 if dock_b else 1.0, maxf(duration, 1.0)).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await sequence.finished
	for n in ["Hum", "Wheels", "Rumble", "Strain"]:
		_stop(n)
	_play("Clunk")
	_play("Settle")
	_lamp("MovingLamp", false)
	_ride_mix(false)
	dock_b = not dock_b
	arrived.emit()
	_open_landing()
	await _open_gate(0.0)
	_lamp("DoorsLamp", true)
	landing = _landing()
	while is_instance_valid(landing) and not landing.is_fully_open():
		await get_tree().physics_frame
	cycling = false

## While a rider is aboard, every sound in the car (Hum, Wheels, a RideSound's Wind and Hail...)
## is heard the same from any spot in the cabin: no panning, and a unit_size so large that the
## inverse-distance gain sits at its max_db ceiling everywhere. Near-field centreline sources
## otherwise swing ear to ear and by several dB as the rider walks the 2 m cabin or turns.
func _ride_mix(on: bool) -> void:
	if on:
		for p in find_children("*", "AudioStreamPlayer3D", true, false):
			var a := p as AudioStreamPlayer3D
			_ride_saved[a] = [a.unit_size, a.panning_strength, a.attenuation_model]
			if exact_ride_levels:
				a.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED
			a.unit_size = 40.0
			# A source meant to stay outside a window (meta `ride_pan`) keeps that much panning.
			a.panning_strength = float(a.get_meta("ride_pan", 0.0))
	else:
		for a: AudioStreamPlayer3D in _ride_saved:
			if is_instance_valid(a):
				a.unit_size = _ride_saved[a][0]
				a.panning_strength = _ride_saved[a][1]
				a.attenuation_model = _ride_saved[a][2]
		_ride_saved.clear()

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
	if dt > 0.0 and cycling:
		_ride_t += dt
		_weight(dt)

## Joint knocks by distance, creaks by time, the motor's load by the sine profile's acceleration.
func _weight(dt: float) -> void:
	var tau := clampf(_ride_t / maxf(duration, 1.0), 0.0, 1.0)
	var speed := sin(PI * tau)
	var accel := cos(PI * tau)   # +1 moving off, -1 braking, in units of the peak
	var strain := get_node_or_null("Strain") as AudioStreamPlayer3D
	if strain:
		var pull := clampf(maxf(accel, 0.0) + 0.35 * maxf(-accel, 0.0), 0.0, 1.0)
		var full: float = _full_db.get("Strain", 0.0)
		strain.volume_db = lerpf(full - 16.0, full, pow(pull, 0.8)) + lerpf(-8.0, 0.0, minf(speed * 6.0, 1.0))
		# The motor lags its load: pitch climbs with speed, held down while it is still pulling hard.
		strain.pitch_scale = lerpf(0.62, 1.0, speed) - 0.06 * maxf(accel, 0.0)
	var joint := get_node_or_null("Joint") as AudioStreamPlayer3D
	if joint and joint_spacing > 0.0:
		var metres := travel.length() * absf(progress - _start_value)
		if metres >= _next_knock:
			var full: float = _full_db.get("Joint", joint.volume_db)
			if not _full_db.has("Joint"):
				_full_db["Joint"] = joint.volume_db
			joint.volume_db = lerpf(full - 18.0, full, sqrt(speed)) + (-2.5 if _knock_rear else 0.0)
			joint.pitch_scale = lerpf(0.85, 1.0, speed)
			joint.play()
			_next_knock += axle_spacing if not _knock_rear else joint_spacing - axle_spacing
			_knock_rear = not _knock_rear
	_next_creak -= dt
	if _next_creak <= 0.0:
		creak(0.5 + 0.5 * speed)

## A structural creak now (a gust, a jolt), `strength` 0..1. Resets the irregular creak timer.
func creak(strength := 1.0) -> void:
	_next_creak = randf_range(creak_interval.x, creak_interval.y)
	var c := get_node_or_null("Creak") as AudioStreamPlayer3D
	if c == null or c.stream == null:
		return
	var full: float = _full_db.get("Creak", c.volume_db)
	if not _full_db.has("Creak"):
		_full_db["Creak"] = c.volume_db
	c.volume_db = full + lerpf(-12.0, 0.0, clampf(strength, 0.0, 1.0))
	c.pitch_scale = randf_range(0.85, 1.05)
	c.play()

func _set_speed(s: float) -> void:
	var hum := get_node_or_null("Hum") as AudioStreamPlayer3D
	if hum:
		hum.volume_db = lerpf(hum_db.x, hum_db.y, sqrt(s))
		hum.pitch_scale = lerpf(0.82, 1.0, s)
	var wheels := get_node_or_null("Wheels") as AudioStreamPlayer3D
	if wheels:
		wheels.volume_db = lerpf(wheels_db.x, wheels_db.y, sqrt(s))
	var rumble := get_node_or_null("Rumble") as AudioStreamPlayer3D
	if rumble:
		var full: float = _full_db.get("Rumble", 0.0)
		rumble.volume_db = lerpf(full - 20.0, full, sqrt(s))
		rumble.pitch_scale = lerpf(0.7, 1.0, s)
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
