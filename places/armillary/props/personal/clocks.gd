@tool
extends Node3D
## Three running clocks. Ship's time starts at `start_hours`; home is `home_offset` hours ahead; the stars'
## clock has a 24-hour dial and gains 3 min 56 s a day, as a sidereal clock should.
@export var start_hours := 7.87
@export var home_offset := 11.0
@export var star_offset := 7.4
var _t := 0.0
var _last := -1.0

func _process(delta: float) -> void:
	_t += delta
	var s := floorf(_t)  # the hands step once a second
	if s == _last:
		return
	_last = s
	var h := start_hours + s / 3600.0
	_turn("Ship", h, 12.0)
	_turn("Home", h + home_offset, 12.0)
	_turn("Stars", star_offset + h * 1.00273791, 24.0)

func _turn(n: String, h: float, dial: float) -> void:
	(get_node(n + "Hour") as Node3D).rotation.z = -TAU * fposmod(h, dial) / dial
	(get_node(n + "Minute") as Node3D).rotation.z = -TAU * fposmod(h, 1.0)
	(get_node(n + "Second") as Node3D).rotation.z = -TAU * fposmod(h * 60.0, 1.0)
