class_name LineCar
extends StaticBody3D
## A small open rail inspection car that runs along a RailLine between its halts
## (assets/shared/prefabs/rail/inspection_car.tscn; docs/recipes/rail-ride.md).
## The origin is the deck (the player's feet), -Z toward increasing s on the line, X right.
## The player walks on through the side gate that is open toward the platform, or presses [E] at the
## gate ("Board" / "Step off"). The levers ride on: `Control` at the -Z end goes to the next halt
## toward increasing s (back at the end of the line), `ControlBack` at the +Z end the other way.
## Pressed from the platform (nobody aboard) a lever sends the car off empty; a halt's call post
## (rail_call_post.gd) calls it back. While it moves the gates are shut and the car carries whoever is
## on the deck with it (position and heading, each physics frame before the player moves), so the
## rider can walk about the deck and look round freely but cannot fall off. It eases off and on, slows
## over viaducts and in tunnels, sways and jolts at the rail joints (every 9 m), and stops for someone
## standing on the track ahead.
## Sound (children, looked up by name): `Engine`, `Roll` (loops: volume and pitch follow speed),
## `ClackF`/`ClackR` (a joint under each axle), `Brake`, `Start`, `Lever`. Lights: `HeadLamp`,
## `TailLamp` (SpotLight3D, the one leading lights in tunnels), `CabLamp` (OmniLight3D, in tunnels),
## `LampGlass` meshes (emissive, local_to_scene) follow. The visible car hangs under `Body`, which sways.
## Signals for the events kit (core/kit/events/): departed(halt), arrived(halt), passed(marker or halt
## run through), e.g. a Sequence started by `passed("mid-lake")` lights lamps ahead as the car comes.
## Duck-typed for `wander walk`'s rail ride (core/harness/harness.gd _ride_car): `start_crossing`,
## `duration` (> 0: each trip takes that long), `cycling`, `progress`, `dock_b` (flips on each arrival)
## and a `Control` child; put the boarding waypoint on the deck (rail_marker.gd spot = "deck").

signal departed(halt_name: String)
signal arrived(halt_name: String)
## A named point (RailLine markers, railbed `line.marker`) or a halt the car runs through without stopping.
signal passed(marker_name: String)

@export var line: NodePath
## The halt it starts at (its name), or "" for the first.
@export var start_halt := ""
@export var cruise := 6.5          ## m/s on open line
@export var accel := 0.45          ## m/s2, eased in over the first two seconds
@export var brake := 0.75          ## m/s2
@export var viaduct_speed := 0.65  ## fraction of cruise over viaducts
@export var tunnel_speed := 0.8
@export var duration := 0.0        ## > 0: every trip takes this long (the walk harness sets it)
@export var sway := 1.0

const DECK := 0.5
const HALF_W := 0.86
const HALF_L := 1.72
const JOINT := 9.0
const AXLES := [-0.95, 0.95]

var s := 0.0
var v := 0.0
var heading := 1
var cycling := false
var dock_b := false
var progress := 0.0
var halt_index := 0
var _line: RailLine
var _moving := false
var _from := 0.0
var _to := 0.0
var _target := 0
var _trip_t := 0.0
var _trip_b := false
var _queued := -1
var _braked := false
var _t := 0.0
var _roll := 0.0
var _roll_v := 0.0
var _pitch := 0.0
var _pitch_v := 0.0
var _gates := {"L": 1.0, "R": 1.0}
var _gate_goal := {"L": 1.0, "R": 1.0}
var _rider_head: Node3D
var _lamp := 0.0
var _engine_on := 0.0
var _prompt_state := -1

class Lever extends Area3D:
	var back := false
	var prompt: String:
		get: return get_parent()._lever_prompt(back)
	func interact(player: Node) -> void:
		get_parent()._lever(back, player)

class Gate extends Area3D:
	var side := "L"
	var prompt: String:
		get: return get_parent()._gate_prompt(side)
	func interact(player: Node) -> void:
		get_parent()._gate_use(side, player)

func _ready() -> void:
	process_physics_priority = -20   # move (and carry the rider) before the player moves
	for n in ["Control", "ControlBack"]:
		var a := get_node_or_null(n)
		if a:
			a.set_script(Lever)
			a.back = n == "ControlBack"
	for sd in ["L", "R"]:
		var g := get_node_or_null("Gate" + sd)
		if g:
			g.set_script(Gate)
			g.side = sd
	for n in ["Engine", "Roll"]:
		var p := get_node_or_null(n) as AudioStreamPlayer3D
		if p and p.stream:
			p.stream = Wander.looped(p.stream)
	_line = get_node_or_null(line) as RailLine
	if _line == null:
		push_warning("LineCar %s: `line` must point at a RailLine" % name)
		return
	_line.cars.append(self)
	# `wander walk` bakes its navmesh once; the line's NavDecks stand in for this car at every halt, so the
	# car itself (wherever it waits) is left out of the bake (the harness's "nav_skip" group).
	add_to_group("nav_skip")
	var hs: Array = _line.halt_list()
	halt_index = 0
	for i in hs.size():
		if str(hs[i]["name"]) == start_halt:
			halt_index = i
	s = float(hs[halt_index]["s"]) if not hs.is_empty() else 0.0
	_apply_pose()
	_set_gates_for_halt(true)

# ---------------------------------------------------------------- controls
func _halts() -> Array:
	return _line.halt_list() if _line else []

func _next_index(dir: int) -> int:
	var hs := _halts()
	if dir > 0:
		for i in hs.size():
			if float(hs[i]["s"]) > s + 0.5:
				return i
	else:
		for i in range(hs.size() - 1, -1, -1):
			if float(hs[i]["s"]) < s - 0.5:
				return i
	return -1

func _lever_target(back: bool) -> int:
	var i := _next_index(1 if not back else -1)
	if i < 0:
		i = _next_index(-1 if not back else 1)
	return i

func _lever_prompt(back: bool) -> String:
	if cycling:
		return ""
	var i := _lever_target(back)
	if i < 0:
		return ""
	var nm := str(_halts()[i]["name"])
	if _player_aboard():
		return ("Ride on to " if (float(_halts()[i]["s"]) > s) == (not back) else "Ride back to ") + nm
	return "Send the car to " + nm

func _lever(back: bool, _player: Node) -> void:
	if cycling:
		return
	var i := _lever_target(back)
	if i >= 0:
		_play("Lever")
		go_to(i)

func _gate_prompt(sd: String) -> String:
	if cycling or _gates[sd] < 0.9:
		return ""
	return "Step off" if _player_aboard() else "Board"

func _gate_use(sd: String, player: Node) -> void:
	if cycling or not player is Node3D:
		return
	var p := player as Node3D
	var x := (-1.0 if sd == "L" else 1.0)
	var dest: Vector3
	if _player_aboard():
		dest = global_transform * Vector3(x * (HALF_W + 1.0), 0.05, 0.0)
	else:
		dest = global_transform * Vector3(0, 0.05, 0.45)
	var tw := create_tween().set_process_mode(Tween.TWEEN_PROCESS_PHYSICS)
	tw.tween_property(p, "global_position", dest, 0.45).set_trans(Tween.TRANS_SINE)

## The harness's entry point (and the arctic car's name for a ride).
func start_crossing(player: Node) -> void:
	_lever(false, player)

## Call the car to halt `i` (from a call post). Queued if it is on its way somewhere.
func call_to(i: int) -> void:
	if i < 0:
		return
	if cycling:
		_queued = i
		return
	if i == halt_index and absf(s - float(_halts()[i]["s"])) < 0.1:
		_set_gates_for_halt(false)
		return
	go_to(i)

func index_of(halt_name: String) -> int:
	var hs := _halts()
	for i in hs.size():
		if str(hs[i]["name"]) == halt_name:
			return i
	return -1

func is_at(i: int) -> bool:
	return not cycling and i == halt_index and i >= 0 and absf(s - float(_halts()[i]["s"])) < 0.1

func go_to(i: int) -> void:
	var hs := _halts()
	if cycling or i < 0 or i >= hs.size():
		return
	var to := float(hs[i]["s"])
	if absf(to - s) < 0.05:
		return
	cycling = true
	_target = i
	_from = s
	_to = to
	heading = 1 if to > s else -1
	_trip_b = dock_b
	progress = 1.0 if _trip_b else 0.0
	_trip_t = 0.0
	_braked = false
	_depart()

func _depart() -> void:
	# nobody half in the gateway
	while _someone_in_gateway():
		await get_tree().physics_frame
	_gate_goal = {"L": 0.0, "R": 0.0}
	_play("Start")
	_engine_on = 1.0
	_play("Engine")
	_play("Roll")
	var t := 0.0
	while t < 0.7:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	departed.emit(str(_halts()[halt_index]["name"]) if halt_index < _halts().size() else "")
	_moving = true

func _arrive() -> void:
	_moving = false
	v = 0.0
	s = _to
	halt_index = _target
	dock_b = not dock_b
	progress = 0.0 if _trip_b else 1.0
	_engine_on = 0.0
	_set_gates_for_halt(false)
	var t := 0.0
	while t < 0.7:
		await get_tree().physics_frame
		t += get_physics_process_delta_time()
	cycling = false
	arrived.emit(str(_halts()[halt_index]["name"]))
	if _queued >= 0:
		var q := _queued
		_queued = -1
		await get_tree().create_timer(1.5).timeout
		if q != halt_index:
			go_to(q)

func _set_gates_for_halt(immediate: bool) -> void:
	var hs := _halts()
	var side := int(hs[halt_index].get("side", -1)) if halt_index < hs.size() else 0
	_gate_goal = {"L": 1.0 if side > 0 else 0.0, "R": 1.0 if side < 0 else 0.0}
	if immediate:
		_gates = _gate_goal.duplicate()
		_update_gates()

# ---------------------------------------------------------------- per frame
func _physics_process(dt: float) -> void:
	if _line == null:
		return
	_t += dt
	var old := global_transform
	if _moving:
		_advance(dt)
	_apply_pose()
	_carry(old)
	_animate(dt)
	var state := int(_player_aboard()) + 2 * int(cycling) + 4 * int(_gates["L"] > 0.9) + 8 * int(_gates["R"] > 0.9)
	if state != _prompt_state:
		_prompt_state = state
		_refresh_prompt()

## player.gd reads an interactable's `prompt` only when its focus changes, so a lever, gate or call post
## would keep showing "Board" after boarding or "Wait for the car" after it came. Dropping its focus makes it
## look again on its next frame.
func _refresh_prompt() -> void:
	var p := _player()
	if p and p.get("_focus") != null and p.get("_focus").get("prompt") != null:
		p.set("_focus", null)

func _limit(at: float) -> float:
	var f := 1.0
	if _line.on_viaduct(at, 6.0):
		f = minf(f, viaduct_speed)
	if _line.in_tunnel(at, 4.0):
		f = minf(f, tunnel_speed)
	return cruise * f

func _advance(dt: float) -> void:
	_trip_t += dt
	var span := absf(_to - _from)
	if duration > 0.0:
		var f := clampf(_trip_t / duration, 0.0, 1.0)
		var prev_d := s
		s = lerpf(_from, _to, 0.5 - 0.5 * cos(PI * f))
		_crossings(prev_d, s)
		v = span * PI / (2.0 * duration) * sin(PI * f)
		_after_move(f, dt)
		if f >= 1.0:
			_arrive()
		return
	var rem := absf(_to - s)
	var vt := sqrt(2.0 * brake * rem)
	for k: float in [0.0, 8.0, 16.0, 30.0]:
		vt = minf(vt, sqrt(pow(_limit(s + heading * k), 2.0) + 2.0 * brake * k))
	if _blocked_ahead():
		vt = 0.0
	var a := accel * smoothstep(0.0, 2.0, _trip_t)
	if vt > v:
		v = minf(vt, v + maxf(a, 0.05) * dt)
	else:
		v = maxf(vt, v - brake * 1.6 * dt)
	if rem > 0.004 and v < 0.06 and not _blocked_ahead():
		v = 0.06
	if not _braked and v > 2.0 and v / brake < 2.3 and rem < v * v / (2.0 * brake) + 1.0:
		_braked = true
		_play("Brake")
	var prev := s
	s += heading * v * dt
	if (heading > 0 and s >= _to) or (heading < 0 and s <= _to):
		s = _to
	_joints(prev, s)
	_crossings(prev, s)
	_after_move(clampf(absf(s - _from) / maxf(span, 0.001), 0.0, 1.0), dt)
	if s == _to:
		_arrive()

func _crossings(a: float, b: float) -> void:
	if a == b:
		return
	var lo := minf(a, b)
	var hi := maxf(a, b)
	for m in _line.marker_list():
		var ms := float(m["s"])
		if ms > lo and ms <= hi:
			passed.emit(str(m["name"]))
	for h in _halts():
		var hs := float(h["s"])
		if hs > lo and hs <= hi and absf(hs - _to) > 0.05 and absf(hs - _from) > 0.05:
			passed.emit(str(h["name"]))

func _after_move(f: float, _dt: float) -> void:
	progress = (1.0 - f) if _trip_b else f

func _joints(a: float, b: float) -> void:
	for i in AXLES.size():
		var off: float = -AXLES[i]   # local z -0.95 (front) sits at s + 0.95
		if floor((a + off) / JOINT) != floor((b + off) / JOINT):
			var p := get_node_or_null("ClackF" if i == 0 else "ClackR") as AudioStreamPlayer3D
			if p and p.stream:
				var sp := clampf(v / cruise, 0.0, 1.2)
				p.volume_db = lerpf(-20.0, -4.0, sqrt(sp)) + (3.0 if _line.in_tunnel(s) else 0.0)
				p.pitch_scale = randf_range(0.92, 1.08)
				p.play()
			_pitch_v += 0.010 * clampf(v / cruise, 0.0, 1.0) * (1.0 if i == 0 else -1.0)
			_roll_v += randf_range(-0.012, 0.012) * clampf(v / cruise, 0.0, 1.0)

func _apply_pose() -> void:
	global_transform = _line.global_transform * _line.frame_at(s) * Transform3D(Basis(), Vector3(0, DECK, 0))

static func _yaw(b: Basis) -> float:
	var f := -b.z
	return atan2(-f.x, -f.z)

func _player() -> CharacterBody3D:
	return get_tree().get_first_node_in_group("player") as CharacterBody3D

func _local_player() -> Vector3:
	var p := _player()
	return to_local(p.global_position) if p else Vector3(99, 99, 99)

## True while the player stands on the car (RailTrigger's `rider_only`).
func has_rider() -> bool:
	return _player_aboard()

func _player_aboard() -> bool:
	var l := _local_player()
	return absf(l.x) < HALF_W + 0.05 and absf(l.z) < HALF_L and l.y > -0.35 and l.y < 1.2

func _someone_in_gateway() -> bool:
	var l := _local_player()
	return absf(l.x) > HALF_W - 0.35 and absf(l.x) < HALF_W + 0.5 and absf(l.z) < 1.05 and l.y > -0.6 and l.y < 1.4

func _blocked_ahead() -> bool:
	var l := _local_player()
	var ahead := -l.z * heading
	return absf(l.x) < 1.3 and ahead > HALF_L and ahead < HALF_L + 5.0 and l.y > -1.4 and l.y < 2.0

func _carry(old: Transform3D) -> void:
	var p := _player()
	if p == null:
		return
	var new := global_transform
	var local := old.affine_inverse() * p.global_position
	var aboard := absf(local.x) < HALF_W + 0.05 and absf(local.z) < HALF_L and local.y > -0.35 and local.y < 1.2
	if aboard:
		if not new.is_equal_approx(old):
			p.global_position = new * local
			p.rotation.y += wrapf(_yaw(new.basis) - _yaw(old.basis), -PI, PI)
		_rider_head = p.get_node_or_null("Head") as Node3D
		if _rider_head:
			_rider_head.rotation.z = _roll * 0.9
	elif _rider_head:
		_rider_head.rotation.z = 0.0
		_rider_head = null

func _animate(dt: float) -> void:
	var sp := clampf(v / cruise, 0.0, 1.2)
	# sway: slow rock plus damped kicks from the joints, and a lean out on curves
	var curve_lean := 0.0
	if _moving:
		var y0 := _yaw(_line.frame_at(s - 2.0).basis)
		var y1 := _yaw(_line.frame_at(s + 2.0).basis)
		curve_lean = clampf(wrapf(y1 - y0, -PI, PI) / 4.0 * v * v / 9.8, -0.03, 0.03) * heading
	_roll_v += (-_roll * 60.0 - _roll_v * 7.0) * dt
	_roll += _roll_v * dt
	_pitch_v += (-_pitch * 80.0 - _pitch_v * 9.0) * dt
	_pitch += _pitch_v * dt
	var rock := (sin(_t * 1.7) * 0.006 + sin(_t * 3.1 + 1.3) * 0.003) * sp * sway
	var roll := _roll * sway + rock + curve_lean * 0.25
	var body := get_node_or_null("Body") as Node3D
	if body:
		body.rotation = Vector3(_pitch * sway, 0.0, roll)
		body.position.y = sin(_t * 9.0) * 0.004 * sp * sway
	_roll_store(roll)
	# gates
	for sd in ["L", "R"]:
		_gates[sd] = move_toward(_gates[sd], _gate_goal[sd], dt / 0.6)
	_update_gates()
	# sound
	var eng := get_node_or_null("Engine") as AudioStreamPlayer3D
	if eng:
		var target_db := lerpf(-14.0, -5.0, sp) if _engine_on > 0.0 else -60.0
		eng.volume_db = move_toward(eng.volume_db, target_db, dt * (12.0 if _engine_on > 0.0 else 20.0))
		eng.pitch_scale = lerpf(0.72, 1.12, sp)
		if eng.volume_db <= -59.0 and eng.playing:
			eng.stop()
	var roll_p := get_node_or_null("Roll") as AudioStreamPlayer3D
	if roll_p:
		roll_p.volume_db = lerpf(-42.0, -6.0, sqrt(sp)) + (3.0 if _line.in_tunnel(s) else 0.0)
		roll_p.pitch_scale = lerpf(0.6, 1.1, sp)
		if sp < 0.01 and not _moving and roll_p.playing:
			roll_p.stop()
	# lamps: on in and near tunnels
	var want := 1.0 if _line.in_tunnel(s, 25.0) else 0.0
	_lamp = move_toward(_lamp, want, dt / 1.5)
	for n in ["HeadLamp", "TailLamp"]:
		var l := get_node_or_null(n) as Light3D
		if l:
			var lead: bool = (n == "HeadLamp") == (heading > 0)
			l.visible = _lamp > 0.01 and lead
			l.light_energy = 2.2 * _lamp
	var cab := get_node_or_null("CabLamp") as Light3D
	if cab:
		cab.visible = _lamp > 0.01
		cab.light_energy = 0.9 * _lamp
	for n in ["Body/LampGlass", "Body/LampGlassB"]:
		var m := get_node_or_null(n) as GeometryInstance3D
		if m and m.material_override is StandardMaterial3D:
			(m.material_override as StandardMaterial3D).emission_energy_multiplier = 0.15 + 3.0 * _lamp

func _roll_store(r: float) -> void:
	_roll_shown = r

var _roll_shown := 0.0

func _update_gates() -> void:
	for sd in ["L", "R"]:
		var open: float = _gates[sd]
		var bar := get_node_or_null("Body/GateBar" + sd) as Node3D
		if bar:
			bar.rotation.x = -deg_to_rad(80.0) * smoothstep(0.0, 1.0, open)
		var block := get_node_or_null("Block" + sd) as CollisionShape3D
		if block:
			block.disabled = open > 0.5

func _play(n: String) -> void:
	var p := get_node_or_null(n) as AudioStreamPlayer3D
	if p and p.stream:
		p.play()
