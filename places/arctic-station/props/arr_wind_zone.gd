extends Area3D
## Arrival wing: a wind (or room-tone) loop that fades in while the player is inside, picking its loop
## and level from the current `Weather` state (core/kit/weather.gd, group "weather"). Like
## ambient_zone.gd, give it CollisionShape3D children (several boxes act as one zone).
## The master plan has no global wind bed: exterior zones carry the full wind, interior zones a
## muffled one, so stepping through a door changes the sound.
##  streams: state name -> AudioStream ("default" for any state not listed)
##  volumes: state name -> dB offset added to `volume_db` (e.g. {"clear": -8.0})
##  gust_db / gust_pitch: (at a lull, at a gust) follow the storm's gust value (Weather `_gust`, 0..1), so the
##    loop swells and whips with the same gusts that thicken the fog. (0, 0) / (1, 1) = steady.
@export var streams: Dictionary = {}
@export var volumes: Dictionary = {}
@export_range(-40, 6) var volume_db := -6.0
@export var fade_time := 1.2
@export var gust_db := Vector2(-4.0, 3.0)
@export var gust_pitch := Vector2(0.94, 1.06)

var _player: AudioStreamPlayer
var _inside := false
var _tween: Tween
var _fade_db := -60.0
var _weather: Node


func _ready() -> void:
	_player = AudioStreamPlayer.new()
	_player.volume_db = -60.0
	add_child(_player)
	_weather = get_tree().get_first_node_in_group("weather")
	body_entered.connect(func(b): if b.is_in_group("player"): _set_inside(true))
	body_exited.connect(func(b): if b.is_in_group("player"): _set_inside(false))
	var w := get_tree().get_first_node_in_group("weather")
	if w and w.has_signal("state_changed"):
		w.state_changed.connect(func(_s): if _inside: _set_inside(true))


func _state() -> String:
	var w := get_tree().get_first_node_in_group("weather")
	return str(w.state) if w else "default"


func _target_db() -> float:
	var s := _state()
	var off: float = volumes.get(s, volumes.get("default", 0.0))
	return volume_db + off


func _set_inside(v: bool) -> void:
	_inside = v
	if _tween: _tween.kill()
	_tween = create_tween()
	if v:
		var s := _state()
		var stream: AudioStream = streams.get(s, streams.get("default"))
		if stream == null:
			return
		if _player.stream == null or _player.get_meta("src", null) != stream:
			_player.stream = Wander.looped(stream)
			_player.set_meta("src", stream)
			_fade_db = -60.0
			_player.play(randf() * maxf(stream.get_length() - 1.0, 0.0))
		elif not _player.playing:
			_player.play(randf() * maxf(stream.get_length() - 1.0, 0.0))
		_tween.tween_property(self, "_fade_db", _target_db(), fade_time)
	else:
		_tween.tween_property(self, "_fade_db", -60.0, fade_time)
		_tween.tween_callback(_player.stop)


func _process(_dt: float) -> void:
	if not _player.playing:
		return
	var g := 0.5
	if _weather and "_gust" in _weather:
		g = float(_weather.get("_gust"))
	_player.volume_db = _fade_db + lerpf(gust_db.x, gust_db.y, g)
	_player.pitch_scale = lerpf(gust_pitch.x, gust_pitch.y, g)
