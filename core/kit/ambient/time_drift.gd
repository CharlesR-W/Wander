class_name TimeDrift
extends Node
## Slow time of day for the vista_* presets (docs/recipes/ambient-life.md): the Weather's sun sinks (or
## climbs) a few degrees and swings round over `minutes`, so shadows creep and, with the photographed
## skies (`pano_follow_sun`), the whole cloudscape turns with it. Then it stops.
## The sun moves in small steps every `step_s` seconds (each step re-renders the sky's radiance map once;
## a continuous move would re-render it every frame). Steps of a few hundredths of a degree don't show.
## For a change of mood (fog colour, sky tint, sun colour), use the existing mechanism instead: set
## `to_state` to a look in the Weather's `looks` and the drift becomes `Weather.set_state(to_state,
## minutes * 60)`; that lerps everything but re-renders the sky radiance every frame for the whole
## transition (measure with `wander perf`).
## A Weather transition that moves the sun takes over; the drift continues from wherever it leaves it.
## WANDER_DRIFT_SCALE=60 runs the drift 60x faster (to check it in shots).

@export var minutes := 10.0
## Degrees of sun elevation gained over the drift (negative = sinking toward evening).
@export var elevation_deg := -3.0
## Degrees the sun swings clockwise seen from above (the sun moves westward: about +4 per 10 min at
## mid latitudes in the afternoon).
@export var azimuth_deg := 3.0
## Sun energy multiplier reached at the end (e.g. 0.85 as it sinks toward golden hour).
@export var energy_end := 1.0
@export var step_s := 4.0
## A look name: use Weather.set_state(to_state, minutes * 60) instead of moving the sun.
@export var to_state := ""

var _w: Node
var _sun: DirectionalLight3D
var _t := 0.0
var _step_t := 0.0
var _base := Vector3.ZERO
var _base_energy := 1.0
var _last := Quaternion.IDENTITY
var _scale := 1.0
var _started := false


func _ready() -> void:
	if Engine.is_editor_hint(): return
	var s := OS.get_environment("WANDER_DRIFT_SCALE")
	if s != "": _scale = maxf(float(s), 0.01)
	_begin.call_deferred()


func _begin() -> void:
	_w = get_tree().get_first_node_in_group("weather")
	if _w == null:
		push_warning("TimeDrift: no Weather in the scene")
		return
	if to_state != "":
		_w.set_state(to_state, minutes * 60.0 / _scale)
		set_process(false)
		return
	_sun = _w.get_node_or_null("_Sun") as DirectionalLight3D
	if _sun == null: return
	_rebase()
	_started = true


func _rebase() -> void:
	_base = _sun.rotation
	_base_energy = _sun.light_energy
	_last = _sun.quaternion
	# continue from here: what's left of the drift starts at the new sun
	var f := clampf(_t / maxf(minutes * 60.0, 1.0), 0.0, 1.0)
	_base -= Vector3(deg_to_rad(-elevation_deg) * f, deg_to_rad(azimuth_deg) * f, 0.0)
	_base_energy /= lerpf(1.0, energy_end, f)


func _process(delta: float) -> void:
	if not _started or not is_instance_valid(_sun): return
	_t += delta * _scale
	_step_t -= delta
	if _step_t > 0.0: return
	_step_t = step_s / _scale
	if not _sun.quaternion.is_equal_approx(_last): _rebase()
	var f := clampf(_t / maxf(minutes * 60.0, 1.0), 0.0, 1.0)
	_sun.rotation = _base + Vector3(deg_to_rad(-elevation_deg) * f, deg_to_rad(azimuth_deg) * f, 0.0)
	_sun.light_energy = _base_energy * lerpf(1.0, energy_end, f)
	_last = _sun.quaternion
	if f >= 1.0: _started = false
