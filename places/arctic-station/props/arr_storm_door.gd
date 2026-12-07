extends "res://core/kit/door.gd"
## Arrival wing: an insulated exterior door that swings shut behind you on its closer.
## Same use as door.gd (origin on the hinge line; leaf as an AnimatableBody3D child, sync_to_physics
## = false). Adds:
##  - `auto_close`: seconds after the player has walked clear of the doorway before it swings shut
##    (0 = never). Checked on a 0.25 s timer, not every frame. The count starts only once the player has
##    been in the doorway since the door opened, so a door opened from afar (the `walk` harness opens
##    every door before baking its navmesh) stays open until someone has gone through it.
##  - `draught`: an optional AudioStreamPlayer3D (wind through the doorway) that swells while the door
##    stands open and dies away as it shuts, so the storm reaches in only while the door is open.
##  - `open_sound` as the latch is thrown, `close_sound` as it latches shut (leave door.gd's `sound` empty).
@export var auto_close := 2.0
@export var clear_distance := 1.7   ## metres from the doorway centre that count as "walked clear"
@export var doorway_offset := Vector3(0.5, 1.0, 0)   ## doorway centre in this node's frame (leaf half-width along +X)
@export var draught: NodePath
@export var draught_db := -4.0
@export var open_sound: AudioStream
@export var close_sound: AudioStream

var _clear_time := 0.0
var _been_near := false
var _draught: AudioStreamPlayer3D
var _closed_y := 0.0


func _ready() -> void:
	super()
	_closed_y = _base_y
	_draught = get_node_or_null(draught) as AudioStreamPlayer3D
	if _draught:
		_draught.stream = Wander.looped(_draught.stream)
		_draught.volume_db = draught_db if _open else -60.0
		if _open: _draught.play()
	var t := Timer.new()
	t.wait_time = 0.25
	t.autostart = true
	t.timeout.connect(_tick)
	add_child(t)


func interact(player: Node) -> void:
	var was_open := _open
	super(player)
	_clear_time = 0.0
	_been_near = false
	if _draught:
		var tw := create_tween()
		if _open:
			if not _draught.playing: _draught.play()
			tw.tween_property(_draught, "volume_db", draught_db, duration * 0.6)
		else:
			tw.tween_property(_draught, "volume_db", -60.0, duration * 0.9)
			tw.tween_callback(_draught.stop)
	if not was_open and open_sound:
		_play(open_sound)
	if was_open and close_sound:
		get_tree().create_timer(duration * 0.85).timeout.connect(_play.bind(close_sound))


func _play(stream: AudioStream) -> void:
	var p := AudioStreamPlayer3D.new()
	p.stream = stream
	p.position = doorway_offset
	add_child(p)
	p.play()
	p.finished.connect(p.queue_free)


func _tick() -> void:
	if not _open or auto_close <= 0.0:
		return
	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player == null:
		return
	# the doorway stays where it is while the leaf swings: measure from the closed frame
	var basis := Basis(Vector3.UP, deg_to_rad(_closed_y))
	var centre: Vector3 = get_parent().global_transform * (position + basis * doorway_offset)
	var flat := player.global_position - centre
	flat.y = 0.0
	if flat.length() < clear_distance:
		_clear_time = 0.0
		_been_near = true
		return
	if not _been_near:
		return
	_clear_time += 0.25
	if _clear_time >= auto_close:
		interact(null)
