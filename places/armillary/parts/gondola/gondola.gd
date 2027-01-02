@tool
extends StaticBody3D
## The gondola: rides the inside of a great ring (gondola_ring.gd, its parent or `ring`) and stays level.
## Origin: cabin floor, middle; +Z is the door. See README.md.
##
## Each physics frame it moves itself and whoever is aboard by the same step, before the player moves
## (like LineCar), so the rider walks about freely. Shut doors keep them in while it moves.
## Inside: a dial that is a small copy of the ring, a button at each station, and a lever for the next
## stop. At a landing: the call button (gondola_station.gd).
## Signals: departed(station), arrived(station).
## `wander walk` can ride it: give a waypoint standing in the docked cabin `metadata/ride_car`.

signal departed(station_name: String)
signal arrived(station_name: String)

const Mesher = preload("res://places/armillary/parts/gondola/gondola_mesh.gd")
const FACE := 1.28            ## = gondola_ring CABIN_FACE
const DIAL := Vector3(0.855, 1.1, 0.93)
const DIAL_R := 0.082
const PLAIN := preload("res://assets/shared/fonts/IBMPlexSansCondensed-SemiBold.ttf")

## The gondola_ring node; empty = the parent.
@export var ring: NodePath
@export var start_station := 0
## Seconds for a quarter of the ring. Whatever the radius.
@export var quarter_time := 38.0
## > 0: every ride takes this long (the walk harness sets it).
@export var duration := 0.0
@export var door_time := 2.6
@export var sway := 1.0
@export_group("Preview")
## A still copy for `wander shots` only: no colliders, sound or controls, and freed in play.
@export var pose_only := false
@export var parked_at := 0.0:        ## degrees round the ring, for pose_only
	set(v):
		parked_at = v
		if pose_only and is_node_ready(): _pose(v)

var angle := 0.0
var station := 0
var cycling := false
var dock_b := false
var progress := 0.0
var moving := false
var speed := 0.0                # m/s along the ribbon, signed

var _ring: Node3D
var _open := 1.0                # 0 shut, 0.5 bellows out, 1 doors open
var _from := 0.0
var _delta := 0.0
var _target := 0
var _ride_t := 0.0
var _ride_len := 1.0
var _queue := -1
var _leaves := []
var _needle: Node3D
var _lever: Node3D
var _lever_pos := 0.0
var _buttons := []
var _head: Node3D
var _roll := 0.0
var _roll_v := 0.0
var _clock := 0.0
var _creak := 6.0

class Push extends Area3D:
	var index := -1             # -1: the lever
	var prompt: String:
		get: return get_parent()._prompt(index)
	func interact(player: Node) -> void:
		get_parent()._press(index, player)

func _ready() -> void:
	_ring = (get_parent() if ring.is_empty() else get_node_or_null(ring)) as Node3D
	if _ring == null or not _ring.has_method("car_transform"):
		push_warning("gondola %s: needs a gondola_ring as parent or in `ring`" % name)
		_ring = null
		return
	$Body.lean = _ring.lean()
	$Carriage.clearance = _ring.clearance
	$Carriage.ribbon_t = _ring.ribbon_thickness
	$Carriage.ribbon_w = _ring.ribbon_width
	$Carriage.build()
	for c in find_children("_Leaf*", "Node3D", true, false): c.free()
	_leaves = Mesher.make_leaves($Body, 1.128, -0.036)
	_build_console()
	if pose_only:
		if not Engine.is_editor_hint() and not _in_shots():
			queue_free()
			return
		for c in find_children("*", "CollisionObject3D", true, false): c.queue_free()
		for c in find_children("*", "CollisionShape3D", false, false): c.queue_free()
		for c in find_children("*", "AudioStreamPlayer3D", true, false): c.queue_free()
		_set_open(0.0)
		_pose(parked_at)
		return
	station = clampi(start_station, 0, maxi(0, _ring.station_count() - 1))
	_target = station
	_ring.car = self
	_pose(_ring.station_angle(station) if _ring.station_count() > 0 else 0.0)
	_set_open(1.0)
	if Engine.is_editor_hint():
		return
	process_physics_priority = -20     # move, and carry the rider, before the player moves
	for n in ["Hum", "Roll", "Wind"]:
		var p := get_node_or_null(n) as AudioStreamPlayer3D
		if p and p.stream:
			p.stream = Wander.looped(p.stream)
			p.volume_db = -60.0
			p.play()
	Wander.player_teleported.connect(_on_teleport)
	_set_open.call_deferred(1.0)       # the landings register after this

func _in_shots() -> bool:
	var h := get_node_or_null("/root/Harness")
	return h != null and h.get("active") == true and "shots" in h.get("job").get("tasks", [])

# ------------------------------------------------------------------ riding
## Ride or send to a station. Busy: it is remembered and done next.
func go_to(i: int) -> void:
	if _ring == null or not has_landing(i):
		return
	if cycling:
		if i != _target: _queue = i
		_refresh_prompts()
		return
	if i == station:
		return
	_target = i
	_from = angle
	_delta = wrapf(_ring.station_angle(i) - angle, -180.0, 180.0)
	# Opposite stations are as near either way: go over the top, where the view is, not underneath.
	if absf(_delta) > 170.0 and cos(deg_to_rad(angle + _delta * 0.5)) < -0.05: _delta -= signf(_delta) * 360.0
	_ride_len = duration if duration > 0.0 else maxf(12.0, quarter_time * absf(_delta) / 90.0)
	_ride_t = 0.0
	progress = 1.0 if dock_b else 0.0
	cycling = true
	_snd("DoorClose")
	_refresh_prompts()

## The station after this one, turning the same way round the ring (all in the order you meet them).
func next_station() -> int:
	var best := station; var gap := 361.0
	for i in _ring.station_count():
		var g := fposmod(_ring.station_angle(i) - _ring.station_angle(station), 360.0)
		if i != station and has_landing(i) and g < gap:
			gap = g; best = i
	return best

## Only stations with a landing built are served: the door never opens on the drop.
func has_landing(i: int) -> bool:
	return i >= 0 and i < _ring.station_count() and _ring.landings.has(i)

func station_name(i: int) -> String:
	return _ring.station_names[i] if i >= 0 and i < _ring.station_count() else ""

func start_crossing(_player: Node = null) -> void:
	go_to(next_station())

func call_car(_to_b := false) -> void:
	go_to(next_station())

func is_docked_at(i: int) -> bool:
	return not cycling and station == i

func aboard(p: Node3D) -> bool:
	var l := to_local(p.global_position)
	return absf(l.x) < 1.25 and absf(l.z) < 1.3 and l.y > -0.5 and l.y < 2.2

func _physics_process(dt: float) -> void:
	if Engine.is_editor_hint() or pose_only or _ring == null:
		return
	_clock += dt
	var p := _player()
	if cycling and not moving:
		if _ride_t <= 0.0:
			if p == null or _clear_door(p, dt):
				_set_open(move_toward(_open, 0.0, dt / door_time))
			if _open <= 0.0:
				moving = true
				_snd("Start")
				departed.emit(station_name(station))
				if _ring.landings.has(station): _ring.landings[station].refresh()
		else:
			_set_open(move_toward(_open, 1.0, dt / door_time))
			if _open >= 1.0:
				cycling = false
				_refresh_prompts()
				if _queue >= 0:
					var q := _queue
					_queue = -1
					get_tree().create_timer(4.0).timeout.connect(func(): go_to(q))
	elif moving:
		_ride_t += dt
		var f := clampf(_ride_t / _ride_len, 0.0, 1.0)
		var a0 := angle
		_step(_from + _delta * _ease(f), p)
		speed = deg_to_rad(wrapf(angle - a0, -180.0, 180.0)) * _ring.radius / dt
		progress = 1.0 - f if dock_b else f
		if f >= 1.0:
			moving = false
			speed = 0.0
			station = _target
			angle = _ring.station_angle(station)
			dock_b = not dock_b
			_snd("Settle"); _snd("DoorOpen")
			arrived.emit(station_name(station))
	_feel(dt, p)

## Distance along the ride at time fraction t: smooth start and stop over the first and last 30%.
func _ease(t: float) -> float:
	const Q := 0.3
	var vm := 1.0 / (1.0 - Q)
	if t < Q:
		var u := t / Q
		return vm * Q * (u * u * u - u * u * u * u * 0.5)
	if t > 1.0 - Q:
		return 1.0 - _ease(1.0 - t)
	return vm * (Q * 0.5 + t - Q)

func _pose(deg: float) -> void:
	angle = fposmod(deg, 360.0)
	global_transform = _ring.global_transform * _ring.car_transform(deg)
	$Carriage.global_transform = _ring.global_transform * Transform3D(_ring.carriage_basis(deg), _ring.radial(deg) * _ring.car_radius())
	if _needle:
		var r: Vector3 = _ring.car_basis().inverse() * _ring.radial(deg)
		_needle.basis = _dial_basis() * Basis(Vector3.BACK, atan2(r.x, r.y))

func _step(deg: float, p: Node3D) -> void:
	var old := global_transform
	var was := angle
	var on := p != null and aboard(p)
	_pose(deg)
	force_update_transform()           # or the floor reaches the physics server a step after the rider
	if on:
		p.global_position = global_transform * (old.affine_inverse() * p.global_position)
	$Carriage.turn_wheels(deg_to_rad(wrapf(angle - was, -180.0, 180.0)) * _ring.radius)

## Nobody is shut in a door: someone in the doorway is eased in or out before it closes.
func _clear_door(p: Node3D, dt: float) -> bool:
	var l := to_local(p.global_position)
	var end: float = FACE + _ring.bridge_length() + 0.5
	if absf(l.x) > 0.8 or l.z < 0.74 or l.z > end or l.y < -0.5 or l.y > 2.2:
		return true
	var d := -1.0 if l.z < FACE + 0.25 else 1.0
	p.global_position += global_basis.z * d * 1.2 * dt
	return false

func _set_open(v: float) -> void:
	_open = v
	var bridge := smoothstep(0.0, 1.0, clampf(v * 2.0, 0.0, 1.0))
	var leaves := smoothstep(0.0, 1.0, clampf(v * 2.0 - 1.0, 0.0, 1.0))
	Mesher.pose_leaves(_leaves, leaves)
	var block := get_node_or_null("DoorBlock") as CollisionShape3D
	if block: block.disabled = leaves > 0.9
	if not pose_only and _ring.landings.has(station):
		_ring.landings[station].set_bridge(bridge)
		_ring.landings[station].set_leaves(leaves)

## A landing that has just joined the ring (called by gondola_station.gd).
func landing_ready(i: int) -> void:
	if i == station and not moving: _set_open(_open)

func _on_teleport(p: Node3D) -> void:
	if cycling or _ring.station_count() == 0: return
	var best := station; var gap := INF
	for i: int in _ring.landings:
		var d: float = (_ring.global_transform * _ring.station_transform(i)).origin.distance_to(p.global_position)
		if d < gap: gap = d; best = i
	if best != station and gap < 30.0:
		_set_open(0.0)
		station = best
		_target = best
		_pose(_ring.station_angle(best))
		_set_open(1.0)
		_refresh_prompts()

func _player() -> Node3D:
	return get_tree().get_first_node_in_group("player") as Node3D

# ------------------------------------------------------------------ sway and sound
func _feel(dt: float, p: Node3D) -> void:
	var v := absf(speed)
	# a slow lean against the pull of starting and stopping, and a breath of wind
	var gust := sin(_clock * 0.71) * sin(_clock * 0.23 + 1.0)
	var goal := deg_to_rad(0.35) * gust * sway * (0.35 + v * 0.2)
	_roll_v += ((goal - _roll) * 9.0 - _roll_v * 2.2) * dt
	_roll += _roll_v * dt
	$Body.rotation.z = _roll
	if p and aboard(p):
		_head = p.get_node_or_null("Head") as Node3D
		if _head: _head.rotation.z = _roll * 0.8
	elif _head:
		if is_instance_valid(_head): _head.rotation.z = 0.0
		_head = null
	_lever_pos = move_toward(_lever_pos, 1.0 if cycling else 0.0, dt * 2.5)
	if _lever: _lever.rotation.x = lerpf(-0.5, 0.5, smoothstep(0.0, 1.0, _lever_pos))
	var k := clampf(v / 4.0, 0.0, 1.0)
	_loop("Hum", lerpf(-34.0, -15.0, sqrt(k)) if moving else -60.0, lerpf(0.7, 1.05, k), dt)
	_loop("Roll", lerpf(-38.0, -14.0, sqrt(k)) if moving else -60.0, lerpf(0.75, 1.1, k), dt)
	_loop("Wind", lerpf(-24.0, -13.0, k), lerpf(0.9, 1.1, k), dt)
	if moving:
		_creak -= dt * (0.4 + k)
		if _creak < 0.0:
			_creak = randf_range(5.0, 11.0)
			var c := get_node_or_null("Creak") as AudioStreamPlayer3D
			if c: c.play()

func _loop(n: String, db: float, pitch: float, dt: float) -> void:
	var a := get_node_or_null(n) as AudioStreamPlayer3D
	if a:
		a.volume_db = lerpf(a.volume_db, db, 1.0 - exp(-4.0 * dt))
		a.pitch_scale = pitch

func _snd(n: String) -> void:
	var a := get_node_or_null(n) as AudioStreamPlayer3D
	if a: a.play()

# ------------------------------------------------------------------ the console
func _dial_basis() -> Basis:     # X right, Y up the face, Z out of it, for someone looking toward the door
	return Basis(Vector3(-1, 0, 0), Vector3(0, 0.766, 0.643), Vector3(0, 0.643, -0.766))

func _build_console() -> void:
	for c in get_children():
		if c.name.begins_with("_"): c.free()
	_buttons.clear()
	var b := _dial_basis()
	var root := Node3D.new()
	root.name = "_Console"
	add_child(root)
	var m := Mesher.new()
	# pedestal and head
	m.lathe("dark", Vector3(0.8, 0.0, 0.95), [Vector2(0.1, 0), Vector2(0.1, 0.02), Vector2(0.05, 0.06), Vector2(0.042, 0.1), Vector2(0.042, 0.8), Vector2(0.06, 0.9)], 18)
	m.rivets("brass", Vector3(0.72, 0.02, 0.88), Vector3(0.88, 0.02, 0.88), Vector3.UP, 0.08, 0.008)
	m.beam("dark", Vector3(0.8, 0.86, 0.95), DIAL - b.z * 0.08, 0.08, 0.08)
	m.box_axes("green", DIAL - b.z * 0.045, b.x, b.y, b.z, Vector3(0.41, 0.36, 0.085))
	m.box_axes("brass", DIAL - b.z * 0.001, b.x, b.y, b.z, Vector3(0.42, 0.37, 0.008))
	m.box_axes("plate", DIAL + b.z * 0.004, b.x, b.y, b.z, Vector3(0.395, 0.345, 0.004))
	m.arc("ribbon", DIAL + b.z * 0.007, b.x, b.y, DIAL_R, 0.006, 0.014, 0, TAU, 48)
	m.lathe("brass", DIAL + b.z * 0.006, [Vector2(0.014, 0), Vector2(0.014, 0.012), Vector2(0.0, 0.016)], 14, b.z)
	for i in _ring.station_count():
		var r: Vector3 = _ring.car_basis().inverse() * _ring.radial(_ring.station_angle(i))
		var q := Vector2(-r.x, r.y).normalized() * DIAL_R
		var at := DIAL + b * Vector3(q.x, q.y, 0.006)
		m.lathe("brass", at, [Vector2(0.021, 0), Vector2(0.021, 0.01), Vector2(0.017, 0.013)], 18, b.z)
		m.lathe("rubber", at, [Vector2(0.014, 0.01), Vector2(0.014, 0.019), Vector2(0.01, 0.022), Vector2(0.0, 0.023)], 16, b.z)
		var l := Label3D.new()
		l.text = _ring.station_names[i]
		l.font = PLAIN
		l.font_size = 48
		l.pixel_size = 0.00056
		l.modulate = Color(0.08, 0.07, 0.06)
		l.outline_size = 0
		l.shaded = true
		l.double_sided = false
		var at_l := Vector3(q.x, q.y + 0.045 * signf(q.y), 0.0075)
		if absf(q.x) > absf(q.y):          # beside the dial, on two lines, clear of its ring
			l.text = l.text.replace(" ", "\n")
			l.line_spacing = -14
			l.horizontal_alignment = HORIZONTAL_ALIGNMENT_LEFT if q.x > 0 else HORIZONTAL_ALIGNMENT_RIGHT
			at_l = Vector3(q.x + 0.027 * signf(q.x), q.y, 0.0075)
		l.transform = Transform3D(b, DIAL + b * at_l)
		root.add_child(l)
		_add_push(i, at + b.z * 0.01, Vector3(0.05, 0.05, 0.04), b)
	m.tube("brass", Vector3(1.11, 0.98, 0.95), Vector3(1.03, 0.98, 0.95), 0.03, 16, true)
	m.finish(root, false)
	_needle = Node3D.new()
	root.add_child(_needle)
	_needle.position = DIAL + b.z * 0.016
	var nm := Mesher.new()
	nm.prism("dark", PackedVector3Array([Vector3(-0.005, -0.025, 0), Vector3(0.005, -0.025, 0), Vector3(0.002, 0.058, 0), Vector3(-0.002, 0.058, 0)]), Vector3(0, 0, 0.002))
	nm.box("enamel", Vector3(0, 0.055, 0.002), Vector3(0.016, 0.016, 0.006))
	nm.finish(_needle, false)
	_lever = Node3D.new()
	root.add_child(_lever)
	_lever.position = Vector3(1.11, 0.98, 0.95)
	var lm := Mesher.new()
	lm.tube("steel", Vector3.ZERO, Vector3(0, 0.2, 0), 0.009, 10)
	lm.lathe("rubber", Vector3(0, 0.19, 0), [Vector2(0.01, 0), Vector2(0.02, 0.015), Vector2(0.023, 0.04), Vector2(0.015, 0.06), Vector2(0.0, 0.065)], 16)
	lm.finish(_lever, false)
	_lever.rotation.x = -0.5
	_add_push(-1, Vector3(1.11, 1.13, 0.93), Vector3(0.1, 0.22, 0.24), Basis.IDENTITY)

func _add_push(i: int, at: Vector3, size: Vector3, b: Basis) -> void:
	if Engine.is_editor_hint() or pose_only: return
	var a := Push.new()
	a.index = i
	a.name = "Control" if i < 0 else "_Push%d" % i
	a.monitoring = false
	var cs := CollisionShape3D.new()
	var bx := BoxShape3D.new()
	bx.size = size
	cs.shape = bx
	a.add_child(cs)
	a.transform = Transform3D(b, at)
	add_child(a)
	_buttons.append(a)

func _prompt(i: int) -> String:
	if i < 0: i = next_station() if not cycling else -1
	if i < 0: return "On the way to " + station_name(_target)
	if cycling:
		if i == _target: return "On the way to " + station_name(i)
		return ("Then on to " if _queue != i else "Going on to ") + station_name(i)
	if not has_landing(i): return station_name(i) + ": no landing"
	if i == station: return station_name(i) + ": you are here"
	return "Ride to " + station_name(i)

func _press(i: int, _p: Node) -> void:
	_snd("Lever")
	if i < 0:
		if cycling: return
		i = next_station()
	go_to(i)

func _refresh_prompts() -> void:
	for l in _ring.landings.values(): l.refresh()
	var p := _player()
	if p and p.get("_focus") != null: p.set("_focus", null)
