extends Node3D
## Crossing wing: the storm as heard from inside the rail car. Put this node as a child of the
## rail_car instance, with two looping AudioStreamPlayer3D children `Wind` and `Hail`.
## Both follow the car's progress: almost nothing at the docks (the collar and the portal shelter
## the car), building over the open span to a peak at the middle, with slow gusts on
## top, then falling away as the far cliff closes in. Hail comes later and leaves earlier than wind.
## Also dims the cabin light a touch at mid-span (`light` path), as if the supply sags under load.

@export var wind_db := Vector2(-34.0, -5.0)   ## at the docks / at the peak of the span
@export var hail_db := Vector2(-48.0, -8.0)
@export var light: NodePath                   ## optional Fixture to sag mid-span
@export_range(0.0, 1.0) var light_sag := 0.18

var _t := 0.0
var _noise := FastNoiseLite.new()
var _wind: AudioStreamPlayer3D
var _hail: AudioStreamPlayer3D
var _fixture: Node


func _ready() -> void:
	_noise.seed = 4
	_noise.frequency = 1.0
	_wind = get_node_or_null("Wind") as AudioStreamPlayer3D
	_hail = get_node_or_null("Hail") as AudioStreamPlayer3D
	for p: AudioStreamPlayer3D in [_wind, _hail]:
		if p and p.stream:
			p.stream = Wander.looped(p.stream)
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
	if _wind:
		_wind.volume_db = lerpf(wind_db.x, wind_db.y, w)
		_wind.pitch_scale = 0.92 + 0.14 * w
	if _hail:
		_hail.volume_db = lerpf(hail_db.x, hail_db.y, h)
	if _fixture:
		if _fixture.get("on"):
			_fixture.call("_set_power", 1.0 - light_sag * exposure * (0.7 + 0.3 * flurry))
