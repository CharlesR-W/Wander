extends Node3D
## Crossing wing: the storm as heard from inside the rail car, i.e. through its shell. Put this node as
## a child of the rail_car instance, with two looping AudioStreamPlayer3D children `Wind` and `Hail`.
## Both follow the car's progress: almost nothing at the docks (the collar and the portal shelter
## the car), building over the open span to a peak at the middle, with slow gusts on
## top, then falling away as the far cliff closes in. Hail comes later and leaves earlier than wind.
## Also dims the cabin light a touch at mid-span (`light` path), as if the supply sags under load.
##
## Levels assume the car's `exact_ride_levels` (volume_db is the level heard aboard).
##
## Outside, not in the car (2026-12-10): the wind plays twice, from beyond each side window and a few
## seconds apart, on a bus low-passed like a steel-and-glass shell ("RideShell"); a third copy on a
## bus with only the lows ("RideBuffet") swells on the quick gusts, the shell taking the pressure, and
## a strong gust makes the frame creak (the car's `creak()`). Hail taps arrive brighter ("RideHail")
## because they strike the roof and glass themselves. The side players keep some panning while
## aboard (meta `ride_pan`, honoured by rail_car.gd), so the storm stays at the windows as you turn.

@export var wind_db := Vector2(-27.0, -1.0)   ## at the docks / at the peak of the span (each side, behind the shell filter)
@export var hail_db := Vector2(-41.0, -1.0)
@export var buffet_db := Vector2(-40.0, 0.0)  ## low pressure thumps: calm / strongest gust (its bus adds +8 dB)
@export var shell_cutoff_hz := 750.0
@export var light: NodePath                   ## optional Fixture to sag mid-span
@export_range(0.0, 1.0) var light_sag := 0.18

var _t := 0.0
var _noise := FastNoiseLite.new()
var _wind: AudioStreamPlayer3D
var _wind_r: AudioStreamPlayer3D
var _buffet: AudioStreamPlayer3D
var _hail: AudioStreamPlayer3D
var _fixture: Node
var _creak_cool := 0.0


static func _bus(bus_name: String, cutoff: float, kind := "low") -> String:
	if AudioServer.get_bus_index(bus_name) == -1:
		AudioServer.add_bus()
		var i := AudioServer.bus_count - 1
		AudioServer.set_bus_name(i, bus_name)
		AudioServer.set_bus_send(i, "Master")
		var f: AudioEffectFilter = AudioEffectLowPassFilter.new() if kind == "low" else AudioEffectHighPassFilter.new()
		f.cutoff_hz = cutoff
		f.db = AudioEffectFilter.FILTER_24DB
		AudioServer.add_bus_effect(i, f)
		if kind == "low":   # a second pole pair: the shell takes the top off steeply
			var g := AudioEffectLowPassFilter.new()
			g.cutoff_hz = cutoff * 1.6
			g.db = AudioEffectFilter.FILTER_12DB
			AudioServer.add_bus_effect(i, g)
	return bus_name


func _ready() -> void:
	_noise.seed = 4
	_noise.frequency = 1.0
	_wind = get_node_or_null("Wind") as AudioStreamPlayer3D
	_hail = get_node_or_null("Hail") as AudioStreamPlayer3D
	if _wind and _wind.stream:
		_wind.stream = Wander.looped(_wind.stream)
		_wind.bus = _bus("RideShell", shell_cutoff_hz)
		_wind.position = Vector3(-3.2, 1.4, 0.0)
		_wind_r = _wind.duplicate() as AudioStreamPlayer3D
		_wind_r.name = "WindR"
		_wind_r.position = Vector3(3.2, 1.4, 0.0)
		add_child(_wind_r)
		_buffet = _wind.duplicate() as AudioStreamPlayer3D
		_buffet.name = "Buffet"
		_buffet.position = Vector3(0.0, 1.4, 0.0)
		_buffet.bus = _bus("RideBuffet", 150.0)
		AudioServer.set_bus_volume_db(AudioServer.get_bus_index("RideBuffet"), 8.0)   # the lows alone are quiet
		add_child(_buffet)
		for p: AudioStreamPlayer3D in [_wind, _wind_r]:
			p.set_meta("ride_pan", 0.45)
	if _hail and _hail.stream:
		_hail.stream = Wander.looped(_hail.stream)
		_hail.bus = _bus("RideHail", 4500.0)
	for p: AudioStreamPlayer3D in [_wind, _wind_r, _buffet, _hail]:
		if p and p.stream:
			p.volume_db = -60.0
			p.play(randf() * 20.0)
	if not light.is_empty():
		_fixture = get_node_or_null(light)
		if _fixture and not _fixture.has_method("_set_power"):
			_fixture = null   # kit changed: skip the sag rather than rebuild the fixture every frame


func _process(delta: float) -> void:
	var car := get_parent()
	var p: float = car.get("progress")
	_t += delta
	# exposure: 0 at either dock, 1 in the middle of the span
	# (progress runs 1 -> 0 on the way back, and the envelope is symmetric)
	var exposure := pow(sin(PI * clampf(p, 0.0, 1.0)), 0.6)
	var gust := 0.5 + 0.5 * _noise.get_noise_1d(_t * 0.09)        # slow swell, ~10 s
	var flurry := 0.5 + 0.5 * _noise.get_noise_1d(_t * 0.6 + 40.0) # quick buffeting
	var w := exposure * (0.62 + 0.28 * gust + 0.10 * flurry)
	var h := smoothstep(0.25, 0.85, exposure) * (0.55 + 0.45 * gust)
	# buffet: only the peaks of the quick gusts, riding on the slow swell
	var hit := exposure * smoothstep(0.52, 0.72, flurry) * (0.5 + 0.5 * gust)
	if _wind:
		_wind.volume_db = lerpf(wind_db.x, wind_db.y, w)
		_wind.pitch_scale = 0.92 + 0.14 * w
	if _wind_r:
		_wind_r.volume_db = _wind.volume_db - 1.5
		_wind_r.pitch_scale = _wind.pitch_scale * 0.97
	if _buffet:
		_buffet.volume_db = lerpf(buffet_db.x, buffet_db.y, hit)
	if _hail:
		_hail.volume_db = lerpf(hail_db.x, hail_db.y, h)
	_creak_cool -= delta
	if hit > 0.5 and _creak_cool <= 0.0 and car.get("cycling") and car.has_method("creak"):
		car.call("creak", hit)
		_creak_cool = 10.0
	if _fixture:
		if _fixture.get("on"):
			_fixture.call("_set_power", 1.0 - light_sag * exposure * (0.7 + 0.3 * flurry))
