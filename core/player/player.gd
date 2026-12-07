extends CharacterBody3D
## First-person walker. Deliberately slow and soft, Source-like.
## Footstep sounds come from the floor's `footstep` metadata (see core/kit/README in AGENTS.md).

@export var walk_speed := 2.4
@export var sprint_speed := 4.0
@export var crouch_speed := 1.2
@export var mouse_sensitivity := 0.0035
@export var zoom_fov := 30.0   ## right mouse held
@export var zoom_speed := 10.0
@export var eye_height := 1.62
@export var crouch_eye_height := 0.95
@export var bob_amount := 0.025
@export var bob_frequency := 1.9
@export var accel := 9.0
@export var interact_distance := 2.2
@export var allow_jump := false
@export var climb_speed := 1.5

var ladder: Node3D
var _nearby_ladders: Dictionary[Node3D, bool] = {}
var _suppress_mount := false
var _stepping_onto_deck := false

@onready var head: Node3D = $Head
@onready var camera: Camera3D = $Head/Camera3D
@onready var ray: RayCast3D = $Head/Camera3D/InteractRay
@onready var steps: AudioStreamPlayer3D = $Footsteps
@onready var shape: CollisionShape3D = $Collision

var _pitch := 0.0
var _bob_t := 0.0
var _step_phase := 0.0
var _crouching := false
var _gravity: float = ProjectSettings.get_setting("physics/3d/default_gravity")
var _focus: Node = null
var _base_fov := 60.0

func _ready() -> void:
	add_to_group("player")
	ray.target_position = Vector3(0, 0, -interact_distance)
	head.position.y = eye_height
	_base_fov = camera.fov
	if not Harness.active:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _unhandled_input(event: InputEvent) -> void:
	if Harness.active:
		return
	if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
		var sens := mouse_sensitivity * (camera.fov / _base_fov)  # slower aim while zoomed
		rotate_y(-event.relative.x * sens)
		set_look_pitch(_pitch - event.relative.y * sens)
	elif event.is_action_pressed("pause"):
		if Wander.is_note_open():
			Wander.hide_note()
		elif Input.mouse_mode == Input.MOUSE_MODE_CAPTURED:
			Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		else:
			get_tree().quit()
	elif event is InputEventMouseButton and event.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	elif event.is_action_pressed("interact"):
		if Wander.is_note_open():
			Wander.hide_note()
		elif _focus and _focus.has_method("interact"):
			_focus.interact(self)

func set_look_pitch(angle: float) -> void:
	_pitch = clampf(angle, -1.45, 1.45)
	head.rotation.x = _pitch

## Look direction helper used by the harness walk test.
func face(target: Vector3) -> void:
	var d := target - global_position
	d.y = 0
	if d.length() > 0.01:
		rotation.y = atan2(-d.x, -d.z)

func get_input_dir() -> Vector2:
	if Harness.active:
		return Harness.walk_input
	if Wander.is_note_open():
		return Vector2.ZERO
	return Input.get_vector("move_left", "move_right", "move_forward", "move_back")

func enter_ladder_area(candidate: Node3D) -> void:
	_nearby_ladders[candidate] = true

func leave_ladder_area(candidate: Node3D) -> void:
	_nearby_ladders.erase(candidate)
	if ladder == candidate:
		ladder = null
	if _nearby_ladders.is_empty():
		_suppress_mount = false

func _try_mount(wish: Vector3) -> void:
	var nearest := INF
	for candidate in _nearby_ladders:
		var local := candidate.to_local(global_position)
		var inward := -candidate.global_basis.z.normalized()
		var at_top := local.y >= float(candidate.height) - 0.08
		var approach := -inward if at_top and local.z <= 0.03 else inward
		if at_top and _pitch >= -0.35:
			continue
		if not at_top and (local.z <= 0.0 or (_pitch < -0.35 and local.y < 0.08)):
			continue
		if wish.normalized().dot(approach) < cos(deg_to_rad(50)) or (-global_basis.z).dot(approach) < cos(deg_to_rad(50)):
			continue
		var distance := Vector2(local.x, local.z).length_squared()
		if distance < nearest:
			nearest = distance
			ladder = candidate
			_stepping_onto_deck = false

func _climb(input: Vector2, delta: float) -> void:
	var local := ladder.to_local(global_position)
	var top := float(ladder.height)
	var dir := -input.y * (-1.0 if _pitch < -0.35 else 1.0)
	if dir > 0.0 and local.y >= top + 0.04:
		_stepping_onto_deck = true
	# Move over the lip before dropping onto the deck, or out past the solid
	# rungs before descending. All movement still goes through move_and_slide.
	var target_z := -float(ladder.standoff) - 0.32 if _stepping_onto_deck else 0.34
	var across := Vector3(-local.x, 0, target_z - local.z)
	velocity = ladder.global_basis * (across / delta).limit_length(walk_speed)
	if _stepping_onto_deck:
		if absf(local.z - target_z) < 0.04:
			_suppress_mount = true
			ladder = null
	elif dir < 0.0 and local.y < 0.08 and is_on_floor():
		_suppress_mount = true
		ladder = null
	elif dir >= 0.0 or local.z >= 0.32:
		velocity.y = dir * climb_speed

func _physics_process(delta: float) -> void:
	var input := get_input_dir()
	_crouching = Input.is_action_pressed("crouch") and not Harness.active
	var speed := crouch_speed if _crouching else (sprint_speed if Input.is_action_pressed("sprint") else walk_speed)
	var wish := (transform.basis * Vector3(input.x, 0, input.y))
	wish.y = 0
	wish = wish.normalized() * speed * minf(input.length(), 1.0)
	var hv := Vector3(velocity.x, 0, velocity.z).lerp(wish, clampf(accel * delta, 0, 1))
	velocity.x = hv.x
	velocity.z = hv.z
	if input.y >= -0.1:
		_suppress_mount = false
	elif not ladder and not _suppress_mount and not _nearby_ladders.is_empty():
		_try_mount(wish)
	if ladder and Input.is_action_just_pressed("jump"):
		_suppress_mount = true
		velocity = ladder.global_basis.z.normalized() * walk_speed + Vector3.UP * 3.6
		ladder = null
	elif ladder:
		_climb(input, delta)
	elif is_on_floor():
		velocity.y = 0.0
		if allow_jump and Input.is_action_just_pressed("jump"):
			velocity.y = 3.6
	else:
		velocity.y -= _gravity * delta
	move_and_slide()
	_update_head(delta, hv.length())
	var zoom := Input.is_mouse_button_pressed(MOUSE_BUTTON_RIGHT) and not Harness.active
	camera.fov = lerpf(camera.fov, zoom_fov if zoom else _base_fov, clampf(zoom_speed * delta, 0, 1))
	_update_focus()

func _update_head(delta: float, hspeed: float) -> void:
	var target_eye := crouch_eye_height if _crouching else eye_height
	var moving := hspeed > 0.3 and is_on_floor()
	if moving:
		_bob_t += delta * bob_frequency * (hspeed / walk_speed) * TAU
		var prev := _step_phase
		_step_phase = fmod(_bob_t / PI, 1.0)
		if _step_phase < prev:
			_play_step()
	else:
		_bob_t = lerpf(_bob_t, roundf(_bob_t / PI) * PI, clampf(delta * 6.0, 0, 1))
	var bob := absf(sin(_bob_t)) * bob_amount if moving else 0.0
	head.position.y = lerpf(head.position.y, target_eye - bob, clampf(delta * 12.0, 0, 1))
	head.position.x = sin(_bob_t * 0.5) * bob_amount * 0.4 if moving else lerpf(head.position.x, 0.0, delta * 6.0)

func _play_step() -> void:
	var col := get_last_slide_collision()
	var kind := "default"
	for i in get_slide_collision_count():
		var c := get_slide_collision(i)
		if c.get_normal().y > 0.7:
			var n := c.get_collider() as Node
			while n and not n.has_meta("footstep"):
				n = n.get_parent()
			if n:
				kind = str(n.get_meta("footstep"))
			break
	var stream := FootstepLibrary.get_stream(kind)
	if stream:
		steps.stream = stream
		steps.pitch_scale = randf_range(0.9, 1.1)
		steps.play()

func _update_focus() -> void:
	var hit: Node = ray.get_collider() if ray.is_colliding() else null
	var target: Node = hit
	while target and not target.has_method("interact"):
		target = target.get_parent()
	if target != _focus:
		_focus = target
		var label := ""
		if _focus:
			label = _focus.get("prompt") if _focus.get("prompt") != null else "Interact"
		Wander.set_prompt(("[E] " + label) if label != "" else "")
