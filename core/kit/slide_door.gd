extends Node3D
## Origin at threshold centre. Leaf translates in local +X; the frame stays put.
## Optional children: `Hiss` and `Thunk` (AudioStreamPlayer3D one-shots: hiss as the seal releases
## and after it latches, thunk at the end stops) and `StatusLamp` (mesh with a local_to_scene
## emissive material_override, shared by any other lamp meshes): red while locked or while the
## interlocked partner is open, amber while moving, green when it may be opened.
@export var slide := Vector3(1.42, 0, 0)
@export_range(0.1, 10.0, 0.1, "or_greater") var duration := 1.15
@export var locked := false
@export var interlock: NodePath
## Seconds to hold open; zero leaves the door open.
@export var auto_close := 0.0
var prompt := "Operate door"
var _open := false
var _amount := 0.0
var _closed_position: Vector3
@onready var _timer := Timer.new()
@onready var _leaf: AnimatableBody3D = $Leaf
@onready var _threshold: Area3D = $Threshold

func _ready() -> void:
	add_to_group("door")
	_closed_position = _leaf.position
	set_physics_process(false)
	_timer.one_shot = true
	add_child(_timer)
	_timer.timeout.connect(request_close)
	if not interlock.is_empty():
		_pair_interlock.call_deferred()
	_refresh_status.call_deferred()

func _pair_interlock() -> void:
	var partner := _partner()
	if partner and partner.interlock.is_empty():
		partner.interlock = partner.get_path_to(self)

func interact(_player: Node) -> void:
	if locked:
		Wander.show_subtitle("Door locked.", 1.5)
	elif _open:
		request_close()
	else:
		request_open()

func _partner() -> Node:
	return null if interlock.is_empty() else get_node_or_null(interlock)

func request_open() -> void:
	var partner := _partner()
	if partner:
		partner.request_close()
	_open = true
	set_physics_process(true)
	_refresh_status()

func request_close() -> void:
	_timer.stop()
	_open = false
	set_physics_process(true)
	_refresh_status()

func is_shut() -> bool:
	return _amount == 0.0 and not _open

func _physics_process(delta: float) -> void:
	if _open:
		var partner := _partner()
		if partner and not partner.is_shut():
			return
	elif _threshold.get_overlapping_bodies().any(func(b): return b.is_in_group("player")):
		return
	var target := 1.0 if _open else 0.0
	if _amount == 0.0 and target == 1.0:
		_sound("Hiss")
	_amount = move_toward(_amount, target, delta / maxf(0.1, duration))
	_leaf.position = _closed_position + slide * smoothstep(0.0, 1.0, _amount)
	if _amount == target:
		set_physics_process(false)
		_sound("Thunk", 0.0 if target == 0.0 else -8.0, 1.0 if target == 0.0 else 1.25)
		if target == 0.0:
			_sound("Hiss", -6.0, 1.3)
		_refresh_status()
		if _open and auto_close > 0.0:
			_timer.start(auto_close)

## Initial dock setup and the static walk bake need a settled, open pose.
func open_immediately() -> void:
	_timer.stop()
	_open = true
	_amount = 1.0
	_leaf.position = _closed_position + slide
	set_physics_process(false)
	_refresh_status()

## A rail car moved to its other dock by a teleport (rail_car.gd) shuts the landing it left at once.
func close_immediately() -> void:
	_timer.stop()
	_open = false
	_amount = 0.0
	_leaf.position = _closed_position
	set_physics_process(false)
	_refresh_status()

func is_fully_open() -> bool:
	return _amount == 1.0 and _open

func _sound(n: String, db := 0.0, pitch := 1.0) -> void:
	var p := get_node_or_null(n) as AudioStreamPlayer3D
	if p and p.stream:
		p.volume_db = db
		p.pitch_scale = pitch
		p.play()

func _refresh_status(from_partner := false) -> void:
	var lamp := get_node_or_null("StatusLamp") as GeometryInstance3D
	if lamp and lamp.material_override is StandardMaterial3D:
		var m := lamp.material_override as StandardMaterial3D
		var partner := _partner()
		var c := Color(0.15, 1.0, 0.35)
		if is_physics_processing():
			c = Color(1.0, 0.55, 0.05)
		elif not _open and (locked or (partner and not partner.is_shut())):
			c = Color(1.0, 0.08, 0.04)
		m.emission = c
		m.albedo_color = c * 0.6
	if not from_partner:
		var partner := _partner()
		if partner and partner.has_method("_refresh_status"):
			partner._refresh_status(true)
