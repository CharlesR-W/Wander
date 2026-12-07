extends Area3D
## Region-scoped ambience loop (room tone, rain on windows, HVAC hum). Fades in while the
## player is inside. Give it a CollisionShape3D. Point sources: use AudioStreamPlayer3D instead.
@export var stream: AudioStream
@export_range(-40, 6) var volume_db := -10.0
@export var fade_time := 1.5

var _player: AudioStreamPlayer
var _inside := false
var _fade: Tween

func _ready() -> void:
	_player = AudioStreamPlayer.new()
	_player.stream = Wander.looped(stream)
	_player.volume_db = -60
	add_child(_player)
	body_entered.connect(func(b): if b.is_in_group("player"): _set_inside(true))
	body_exited.connect(func(b): if b.is_in_group("player"): _set_inside(false))

func _set_inside(v: bool) -> void:
	_inside = v
	if not stream: return
	if v and not _player.playing: _player.play()
	# Kill the running fade first: a fade-out still in flight would stop the loop after re-entry.
	if _fade and _fade.is_valid(): _fade.kill()
	var t := create_tween()
	_fade = t
	t.tween_property(_player, "volume_db", volume_db if v else -60.0, fade_time)
	if not v: t.tween_callback(_player.stop)
