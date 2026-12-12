@tool
class_name Weather
extends Node3D
## Sky + sun/moon + fog + falling snow/hail + wind sound for an outdoor place, in one node.
## Drop ONE in a place and delete the place's own WorldEnvironment (Weather makes its own; if one
## exists anyway, Weather takes it over at runtime).
##
## States are look presets (Environment .tres) whose metadata also carries the sun, precipitation
## and indoor-light settings: clear, overcast_hail, blizzard, night by default (core/look/polar_*.tres).
## Add or override states with `looks` (name -> Environment; copy a polar_*.tres to start).
##
## Changing state: set `state` in the inspector (instant in the editor), or call
## `set_state("clear", 30.0)` from a script or `weather_trigger.gd` volume. Everything lerps over the
## transition: environment, sky shader uniforms, sun colour/energy/direction, particle density, wind
## sound (crossfade). `auto_cycle` steps through a list of states every `cycle_hold` seconds.
## `change_only_when_unseen`: requests wait until the camera is inside an `Indoors` with
## sky_visible = false, then apply instantly (the brief's "the sky changes when you can't see it").
## Env var WANDER_WEATHER=<state> forces the starting state (`WANDER_WEATHER=night ./wander shots x`);
## WANDER_WEATHER=blizzard>clear:8 starts in blizzard and transitions to clear over 8 s.
##
## Indoors: put an `Indoors` node (core/kit/indoors.gd) over every interior. It clears the weather's
## volumetric fog inside, replaces the sky's ambient light with a steady indoor ambient (so interiors
## look the same under every sky; only what you see through the glass changes) and muffles the wind.
## Snow and hail never fall indoors anyway: a heightfield collider that follows the camera kills
## particles under any roof (anything with geometry above it), so keep roofs closed.
##
## Cost: one shadowed DirectionalLight3D (PSSM 2 splits, off when the sun is off), one GPUParticles3D
## draw call, one 512^2 heightfield re-render when the camera moves 4 m, sky radiance re-renders only
## during transitions. Volumetric fog is the big one (see `wander perf --sweep`).

signal state_changed(state: String)

const DEFAULT_LOOKS := {
	"clear": "res://core/look/polar_clear.tres",
	"overcast_hail": "res://core/look/polar_overcast.tres",
	"blizzard": "res://core/look/polar_blizzard.tres",
	"night": "res://core/look/polar_night.tres",
	"night_storm": "res://core/look/polar_night_storm.tres",
}
## Environment properties lerped between states (flags and modes come from the first state).
const ENV_PROPS := [
	"background_energy_multiplier", "ambient_light_color", "ambient_light_energy", "ambient_light_sky_contribution",
	"tonemap_exposure", "tonemap_white",
	"fog_light_color", "fog_light_energy", "fog_density", "fog_depth_begin", "fog_depth_end", "fog_depth_curve",
	"fog_sky_affect", "fog_sun_scatter", "fog_height", "fog_height_density",
	"volumetric_fog_density", "volumetric_fog_albedo", "volumetric_fog_emission", "volumetric_fog_emission_energy",
	"volumetric_fog_ambient_inject", "volumetric_fog_anisotropy", "volumetric_fog_sky_affect",
	"glow_intensity", "glow_bloom", "glow_strength", "glow_hdr_threshold",
	"adjustment_brightness", "adjustment_contrast", "adjustment_saturation", "ssao_intensity", "ssao_radius",
]
## Metadata keys a look may carry, with defaults.
const META := {
	"sun_rotation": Vector3(-20, 150, 0), "sun_color": Color(1, 0.95, 0.88), "sun_energy": 1.0,
	"sun_shadow_opacity": 1.0, "sun_angular": 0.5, "sun_fog_energy": 1.0,
	"precip_amount": 0.0, "precip_fall": 1.0, "precip_wind": Vector3.ZERO,
	"precip_size": Vector2(0.03, 0.03), "precip_color": Color(1, 1, 1, 0.8), "precip_glow": 0.5,
	"precip_height": -1.0,   # metres above the ground the particles occupy; < 0 = the whole box (spindrift: ~1.5)
	"indoor_light": Color(0.7, 0.72, 0.76), "indoor_light_energy": 0.3,
	# storm breathing (see the Storm group): multipliers at the deepest lull (x) and strongest gust (y)
	"storm": 0.0,   # 0..1: how much the wind veers and the sound swells with the gusts
	"gust_vfog": Vector2(1, 1), "gust_fog_end": Vector2(1, 1), "gust_precip": Vector2(1, 1),
	"gust_wind": Vector2(1, 1), "gust_db": Vector2(0, 0),
	# ground drift: a second low particle layer of snow streaming along the surface (storms)
	"drift_amount": 0.0, "drift_height": 0.8, "drift_size": Vector2(0.03, 0.9),
	"drift_color": Color(1, 1, 1, 0.2), "drift_glow": 0.4,
	# SSAO outdoors (interiors always keep it): off in storms, where it shows nothing in the whiteout
	"outdoor_ssao": true,
	# lamp snow (night looks): 0..1, outdoor lamps beyond the main precipitation box get snow of their own
	"lamp_snow": 0.0,
}

@export var state := "blizzard":
	set(v):
		state = v
		if _started and not _quiet: set_state(v, 0.0 if Engine.is_editor_hint() else transition_time)
## Seconds a set_state() change takes unless the caller says otherwise.
@export var transition_time := 20.0
## Extra or overriding states: name -> Environment (look preset with polar-style metadata).
@export var looks: Dictionary = {}
## e.g. ["blizzard", "clear", "overcast_hail", "night"]: step to the next every `cycle_hold` s.
@export var auto_cycle: PackedStringArray = []
@export var cycle_hold := 300.0
## Queue state requests until the camera is somewhere the sky can't be seen (an Indoors with
## sky_visible = false and none of its `portals` on screen). A request made while already unseen
## applies instantly.
@export var change_only_when_unseen := false
## States that `advance()` (weather_trigger.gd mode "advance") steps through, in order, wrapping.
## Separate from `auto_cycle` (timed). An advance is ignored unless the sky has been seen since the
## last change, so re-arming triggers in one concealed stretch advance it only once.
@export var advance_sequence: PackedStringArray = []

@export_group("Storm")
## Storm states (looks with `gust_*` metadata: blizzard, night_storm) breathe on their own between
## lulls (a few hundred metres of visibility) and gusts (about twenty): fog, flakes, ground drift,
## wind speed and direction, and wind sound all follow one gust value.
@export var storm_variation := true
## Part of the lull..gust scale used (0 = deepest lull, 1 = strongest gust).
@export var gust_range := Vector2(0.0, 1.0)
## Typical seconds from one gust to the next (pace of the variation).
@export var gust_period := 45.0
## Degrees the wind veers either way as it gusts.
@export var gust_veer := 12.0
## >= 0 pins the gust value (for shots). WANDER_WEATHER=storm_lull / storm / storm_gust (and
## night_storm_lull / night_storm / night_storm_gust) pin 0 / 0.5 / 1; `<state>@0.3` pins any value.
@export_range(-1.0, 1.0) var gust_pin := -1.0

@export_group("Day and night")
## Slowly alternate between `day_state` and `night_state`, in view (ignores change_only_when_unseen).
## Off by default. Leave `auto_cycle` and `advance_sequence` empty when this is on.
@export var day_night := false
@export var day_state := "blizzard"
@export var night_state := "night_storm"
## Seconds each holds, and seconds a dusk or dawn takes.
@export var day_night_hold := 900.0
@export var day_night_fade := 120.0

@export_group("Precipitation")
@export var precipitation := true
## Share of the outdoor depth fog kept while the camera is inside an `Indoors` (0 = cleared inside,
## the arctic behaviour). Presets for open landscapes set 1 so the view out of a door stays fogged
## (use depth fog with fog_depth_begin beyond room size, so the room itself stays clear).
@export_range(0.0, 1.0) var indoor_fog := 0.0
## Particle budget at amount 1.0 (blizzard). Per-state density is the look's `precip_amount`.
@export var max_particles := 20000
## Particle budget of the ground-drift layer (storms) at drift_amount 1.0.
@export var drift_particles := 8000
## Lamp snow: flakes only exist within `box_size` of the camera, so a lamp 15 m off has no snow in its
## pool. In looks with `lamp_snow` > 0 (night_storm) the nearest `lamp_snow_count` outdoor Fixtures
## between box_size/2 and `lamp_snow_range` m away each get a small emitter crossing their pool,
## the same flakes as the main layer. Up to 3k particles each. 0 = off.
@export var lamp_snow_count := 4
@export var lamp_snow_range := 45.0
## Volumetric fog froxel grid (width/height, depth) while this Weather is in the scene. The project
## default (96, 96) costs about 3x as much as (64, 64) on the UHD 630; a storm's fog is smooth enough
## for the coarser grid. (0, 0) leaves the project setting alone.
@export var vfog_grid := Vector2i(64, 64)
## The falling volume around the camera (it follows the camera, shifted upwind).
@export var box_size := Vector3(24, 10, 24)

@export_group("Sound")
## Wind/hail loops per state (crossfaded). Leave empty for silence. Extra states: `sounds`.
@export var sound_clear: AudioStream
@export var sound_overcast_hail: AudioStream
@export var sound_blizzard: AudioStream
@export var sound_night: AudioStream
@export var sounds: Dictionary = {}
@export_range(-40, 6) var volume_db := -8.0
## Inside an Indoors volume the wind is quieter and low-passed.
@export var indoor_volume_db := -12.0
@export var indoor_cutoff_hz := 600.0

@export_group("Sun")
@export var sun_shadow_distance := 90.0
## Degrees added to every state's sun/moon azimuth, to suit the place's layout.
@export var sun_azimuth := 0.0
## Render layers the sun/moon lights. Default: every layer except 20 ("underground"). Put the
## VisualInstance3D layers of caves, shafts and other buried interiors on layer 20 only
## (`layers = 524288`) and the outdoor sun can never light them through the ground.
@export_flags_3d_render var sun_cull_mask := 0xFFFFF & ~(1 << 19):
	set(v):
		sun_cull_mask = v
		if _sun: _sun.light_cull_mask = v

const LIFETIME := 4.0
const PRECIP_SHADER := preload("res://core/look/precip.gdshader")

var _started := false
var _quiet := false
var _env: Environment
var _we: WorldEnvironment
var _sky_mat: ShaderMaterial
var _sun: DirectionalLight3D
## Two precipitation layers: during a transition the old state's layer fades out while the new
## state's layer fades in, each keeping its own flake size, speed and height. (Blending one layer's
## size/velocity through in-between values made flakes into slow, fat oval blobs mid-transition.)
class PrecipLayer:
	var particles: GPUParticles3D
	var ppm: ParticleProcessMaterial
	var quad: QuadMesh
	var mat: ShaderMaterial
	var state := ""
	var d := {}
	var amount := 0.0
	var from_amount := 0.0
	var to_amount := 0.0
	var idle := 0.0   # seconds since it stopped emitting (hidden after LIFETIME)

var _layers: Array[PrecipLayer] = []
var _hf: GPUParticlesCollisionHeightField3D
var _fade: Tween
var _overrides := {}        # EnvZone (or any object) -> {Environment property: value}
var _override_saved := {}   # non-weather Environment properties as they were before an override
var _ground: Node = null    # Snowfield, for the spindrift layer's base height
var _players: Array[AudioStreamPlayer] = []
var _active_player := 0
var _bus := "Master"
var _lowpass: AudioEffectLowPassFilter

var _from := {}
var _to := {}
var _cur := {}
var _t := 1.0
var _dur := 0.0
var _pending := ""
var _cycle_t := 0.0
var _indoor := 0.0   # 0 outdoors .. 1 indoors (smoothed)
var _unseen := false
var _last_cam := Vector3(INF, INF, INF)
var _seen_since_change := true
var _drift: PrecipLayer = null
var _gust_noise := FastNoiseLite.new()
var _time := 0.0
var _gust := 0.5
var _gust_db := 0.0
var _precip_mult := 1.0
var _restart_frames := 0
var _lamp_emitters: Array[GPUParticles3D] = []
var _lamp_ppm: Array[ParticleProcessMaterial] = []
var _lamp_of: Array = []      # Light3D each emitter serves (null = free)
var _lamp_t := 0.0
var _fixtures: Array[Node] = []
var _fixtures_t := 0.0
var _cull_t := 0.0
var _cull_pos := Vector3(INF, INF, INF)
var _cull_nodes: Array[Node3D] = []
var _cull_xfs: Array[Transform3D] = []
var _dn_t := 0.0
var _in_node: Node = null   # the Indoors holding the camera (its look applies inside)
var _concealed_applied := false


func _ready() -> void:
	var then := ""
	var then_s := -1.0
	if not Engine.is_editor_hint():
		# WANDER_WEATHER=night, or =blizzard>clear:8 to start in one state and change to another (s)
		var forced := OS.get_environment("WANDER_WEATHER")
		if forced != "":
			var parts := forced.split(">")
			if parts.size() > 1:
				var tp := parts[1].split(":")
				then = _parse_forced(tp[0])
				if tp.size() > 1: then_s = float(tp[1])
			_quiet = true; state = _parse_forced(parts[0]); _quiet = false
	var first := _look(state)
	if first == null:
		push_warning("Weather: unknown state '%s', using blizzard" % state)
		_quiet = true; state = "blizzard"; _quiet = false
		first = _look(state)
	_env = first.duplicate(true)
	_sky_mat = _env.sky.sky_material if _env.sky else null
	_setup_environment()
	_setup_sun()
	if not Engine.is_editor_hint() and vfog_grid.x > 0:
		RenderingServer.environment_set_volumetric_fog_volume_size(vfog_grid.x, vfog_grid.y)
	if precipitation:
		_setup_particles()
		_ground = get_tree().get_first_node_in_group("snowfield") if is_inside_tree() else null
	if not Engine.is_editor_hint():
		_setup_audio()
	_to = _target(state)
	_cur = _to.duplicate()
	if _layers.size() > 0:
		_layer_set(_layers[0], state, _to)
		_layers[0].amount = _to["precip_amount"]; _layers[0].to_amount = _layers[0].amount
		_drift_set(_to)
	_gust_noise.seed = randi()
	_gust_noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_gust_noise.frequency = 1.0
	_gust_noise.fractal_octaves = 1
	_apply(_cur)
	_started = true
	if not Engine.is_editor_hint():
		_crossfade(state, 0.0)
	if then != "":
		set_state.call_deferred(then, then_s)


## WANDER_WEATHER names: a state, `storm` (= blizzard), `<state>_lull` / `_gust` (pinned gust 0 / 1;
## bare storm names pin 0.5), or `<state>@<gust>`.
func _parse_forced(v: String) -> String:
	var pin := -1.0
	if "@" in v:
		pin = float(v.get_slice("@", 1)); v = v.get_slice("@", 0)
	elif v.ends_with("_lull"):
		pin = 0.0; v = v.trim_suffix("_lull")
	elif v.ends_with("_gust"):
		pin = 1.0; v = v.trim_suffix("_gust")
	elif v in ["storm", "night_storm", "blizzard"]:
		pin = 0.5
	if v == "storm": v = "blizzard"
	if pin >= 0.0: gust_pin = pin
	return v


func _enter_tree() -> void:
	add_to_group("weather")


func _exit_tree() -> void:
	if Engine.is_editor_hint() or not _started: return
	for p in _players: p.stop()


# ------------------------------------------------------------------ public

## Request a weather state. `seconds` < 0 uses `transition_time`; 0 is instant.
func set_state(name_: String, seconds := -1.0) -> void:
	if _look(name_) == null:
		push_warning("Weather: unknown state '%s'" % name_); return
	if seconds < 0.0: seconds = transition_time
	if change_only_when_unseen and not Engine.is_editor_hint() and _started:
		_seen_since_change = false
		if _unseen:
			seconds = 0.0   # nobody can see the sky: change it at once
		elif seconds > 0.0:
			_pending = name_
			return
	_change(name_, seconds)


## Change state now over `seconds` (no unseen gate).
func _change(name_: String, seconds: float) -> void:
	_pending = ""
	_quiet = true; state = name_; _quiet = false
	if not _started: return
	_from = _cur.duplicate()
	_to = _target(name_)
	_dur = seconds
	_t = 0.0
	if _layers.size() > 0:
		_precip_transition(name_, _to)
		_drift_set(_to)
	if seconds <= 0.0:
		_t = 1.0
		_cur = _to.duplicate()
		for L in _layers: L.amount = L.to_amount; L.from_amount = L.to_amount
		_apply(_cur)
	if not Engine.is_editor_hint():
		_crossfade(name_, maxf(seconds, 2.0))
	state_changed.emit(name_)


## Request the next state of `advance_sequence` (after the pending one, if a change is queued).
## Ignored when the sequence is empty or the sky hasn't been seen since the last change.
func advance(seconds := -1.0) -> void:
	if advance_sequence.is_empty() or not _seen_since_change: return
	var base := _pending if _pending != "" else state
	var i := advance_sequence.find(base)
	set_state(advance_sequence[(i + 1) % advance_sequence.size()], seconds)
	_seen_since_change = false


func get_states() -> PackedStringArray:
	var s := PackedStringArray(DEFAULT_LOOKS.keys())
	for k in looks: if not s.has(k): s.append(k)
	return s


func get_environment() -> Environment:
	return _env


## The current wind near the ground, m/s, horizontal: the look's `precip_wind` metadata (lerped
## through transitions; the vista_* presets set it even though they have no precipitation), times
## the storm gust multiplier in looks with `gust_wind`. Zero when the look sets none.
## Read-only: for AmbientWind and anything else that sways or drifts.
func wind_vector() -> Vector3:
	var w: Vector3 = _cur.get("precip_wind", Vector3.ZERO)
	var gw: Vector2 = _cur.get("gust_wind", Vector2.ONE)
	return Vector3(w.x, 0.0, w.z) * lerpf(gw.x, gw.y, _gust)


## Current gust value 0 (lull) .. 1 (gust), breathing over `gust_period` in every look (only looks
## with `storm` / `gust_*` metadata act on it themselves).
func gust() -> float:
	return _gust


## Environment overrides that sit on top of the weather (used by EnvZone): {property: value}.
## Weather keeps applying them through transitions; pop restores the weather's own values.
func push_env_override(who: Object, values: Dictionary) -> void:
	if _env == null: return
	for k in values:
		if not ENV_PROPS.has(k) and not _override_saved.has(k):
			_override_saved[k] = _env.get(k)
	_overrides[who] = values
	_apply(_cur)


func pop_env_override(who: Object) -> void:
	if _env == null or not _overrides.has(who): return
	_overrides.erase(who)
	for k in _override_saved.keys():
		var still := false
		for z in _overrides: if (_overrides[z] as Dictionary).has(k): still = true
		if not still:
			_env.set(k, _override_saved[k])
			_override_saved.erase(k)
	_apply(_cur)


# ------------------------------------------------------------------ setup

func _look(name_: String) -> Environment:
	if looks.has(name_) and looks[name_] is Environment: return looks[name_]
	if DEFAULT_LOOKS.has(name_): return load(DEFAULT_LOOKS[name_])
	return null


func _setup_environment() -> void:
	if not Engine.is_editor_hint():
		var root := owner if owner else get_tree().current_scene
		if root:
			for we in root.find_children("*", "WorldEnvironment", true, true):
				_we = we
				break
	if _we == null:
		_we = WorldEnvironment.new()
		_we.name = "_WeatherEnv"
		add_child(_we)
	_we.environment = _env


func _setup_sun() -> void:
	_sun = DirectionalLight3D.new()
	_sun.name = "_Sun"
	_sun.shadow_enabled = true
	_sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	_sun.directional_shadow_max_distance = sun_shadow_distance
	_sun.directional_shadow_blend_splits = true
	_sun.shadow_bias = 0.04
	_sun.shadow_normal_bias = 1.5
	_sun.top_level = true
	_sun.light_cull_mask = sun_cull_mask
	add_child(_sun)


func _soft_dot() -> Texture2D:
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	g.add_point(0.45, Color(1, 1, 1, 0.55))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 32; t.height = 32
	return t


func _setup_particles() -> void:
	for i in 2:
		_layers.append(_make_layer(i))
	_drift = _make_layer(2)
	_drift.particles.amount = drift_particles
	_drift.particles.name = "_GroundDrift"
	_drift.state = "_drift"
	_hf = GPUParticlesCollisionHeightField3D.new()
	_hf.name = "_PrecipCollision"
	_hf.top_level = true
	_hf.resolution = GPUParticlesCollisionHeightField3D.RESOLUTION_512
	_hf.update_mode = GPUParticlesCollisionHeightField3D.UPDATE_MODE_WHEN_MOVED
	_hf.size = Vector3(box_size.x * 2.6, 60.0, box_size.z * 2.6)
	add_child(_hf)


func _make_layer(i: int) -> PrecipLayer:
	var L := PrecipLayer.new()
	var ppm := ParticleProcessMaterial.new()
	ppm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	ppm.emission_box_extents = box_size * 0.5
	ppm.gravity = Vector3.ZERO
	ppm.spread = 4.0
	ppm.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT
	# No turbulence: Godot applies turbulence_influence to VELOCITY every frame (not scaled by
	# delta), so within a second every flake heads in a random noise direction and the
	# velocity-aligned streaks point every which way. Flakes keep their wind-driven velocity.
	ppm.turbulence_enabled = false
	var ramp := Gradient.new()
	ramp.set_color(0, Color(1, 1, 1, 0))
	ramp.set_color(1, Color(1, 1, 1, 0))
	ramp.add_point(0.12, Color(1, 1, 1, 1))
	ramp.add_point(0.85, Color(1, 1, 1, 1))
	var rt := GradientTexture1D.new(); rt.gradient = ramp
	ppm.color_ramp = rt
	ppm.scale_min = 0.6
	ppm.scale_max = 1.2
	L.ppm = ppm

	var m := ShaderMaterial.new()
	m.shader = PRECIP_SHADER
	m.set_shader_parameter("dot_tex", _soft_dot())
	L.mat = m
	L.quad = QuadMesh.new()
	L.quad.material = m

	var p := GPUParticles3D.new()
	p.name = "_Precipitation%d" % i
	p.top_level = true
	p.amount = max_particles
	p.lifetime = LIFETIME
	p.preprocess = LIFETIME
	p.local_coords = false
	p.fixed_fps = 0
	p.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	p.process_material = ppm
	p.draw_pass_1 = L.quad
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.visibility_aabb = AABB(Vector3(-80, -40, -80), Vector3(160, 80, 160))
	p.emitting = false
	p.visible = false
	add_child(p)
	L.particles = p
	return L


## Give a layer a state's fixed flake look and motion (never blended between states).
func _layer_set(L: PrecipLayer, name_: String, d: Dictionary) -> void:
	L.state = name_
	L.d = d
	_layer_wind(L, d["precip_wind"], d["precip_fall"])
	L.quad.size = d["precip_size"]
	var pc: Color = d["precip_color"]
	L.mat.set_shader_parameter("albedo", pc)
	L.mat.set_shader_parameter("emission_color", Color(pc.r, pc.g, pc.b))
	L.mat.set_shader_parameter("emission_energy", d["precip_glow"])


func _layer_wind(L: PrecipLayer, wind: Vector3, fall: float) -> void:
	var vel := wind + Vector3(0, -fall, 0)
	L.ppm.direction = vel.normalized() if vel.length() > 0.01 else Vector3.DOWN
	L.ppm.initial_velocity_min = vel.length() * 0.85
	L.ppm.initial_velocity_max = vel.length() * 1.15


## The ground-drift layer takes the target state's look when a transition starts; its amount follows
## the blended `drift_amount` (and the gusts) every frame.
func _drift_set(d: Dictionary) -> void:
	if _drift == null or float(d["drift_amount"]) <= 0.0: return
	_drift.d = d.duplicate()
	_drift.d["precip_height"] = d["drift_height"]
	_drift.quad.size = d["drift_size"]
	var pc: Color = d["drift_color"]
	_drift.mat.set_shader_parameter("albedo", pc)
	_drift.mat.set_shader_parameter("emission_color", Color(pc.r, pc.g, pc.b))
	_drift.mat.set_shader_parameter("emission_energy", d["drift_glow"])


func _precip_active(L: PrecipLayer) -> bool:
	return L.amount > 0.005 and not _unseen


func _apply_precip() -> void:
	var all: Array[PrecipLayer] = _layers.duplicate()
	if _drift: all.append(_drift)
	for L in all:
		var on := _precip_active(L)
		L.particles.amount_ratio = clampf(L.amount * _precip_mult, 0.0, 1.0)
		if L.particles.emitting != on: L.particles.emitting = on
		# a layer that stops stays visible while its last flakes finish (see _place_precip)
		if on: L.particles.visible = true; L.idle = 0.0
		elif _unseen: L.particles.visible = false


## Start fading precipitation toward state `name_` (target data `d`).
func _precip_transition(name_: String, d: Dictionary) -> void:
	var target: float = d["precip_amount"]
	var same := -1
	for i in _layers.size():
		if _layers[i].state == name_: same = i
	if same < 0:
		# repurpose the fainter layer for the new state (it pops only if a third state interrupts)
		same = 0 if _layers[0].amount <= _layers[1].amount else 1
		var L := _layers[same]
		_layer_set(L, name_, d)
		L.amount = 0.0
	for i in _layers.size():
		var L := _layers[i]
		L.from_amount = L.amount
		L.to_amount = target if i == same else 0.0


func _setup_audio() -> void:
	_bus = "Weather"
	var idx := AudioServer.get_bus_index(_bus)
	if idx < 0:
		AudioServer.add_bus()
		idx = AudioServer.bus_count - 1
		AudioServer.set_bus_name(idx, _bus)
		AudioServer.set_bus_send(idx, "Master")
		var lp := AudioEffectLowPassFilter.new()
		lp.cutoff_hz = 20000.0
		AudioServer.add_bus_effect(idx, lp)
	_lowpass = AudioServer.get_bus_effect(idx, 0) as AudioEffectLowPassFilter
	for i in 2:
		var p := AudioStreamPlayer.new()
		p.bus = _bus
		p.volume_db = -80.0
		add_child(p)
		_players.append(p)


# ------------------------------------------------------------------ state data

func _target(name_: String) -> Dictionary:
	var e := _look(name_)
	var d := {}
	for p in ENV_PROPS:
		d["env:" + p] = e.get(p)
	if e.sky and e.sky.sky_material is ShaderMaterial:
		var sm: ShaderMaterial = e.sky.sky_material
		for u in sm.shader.get_shader_uniform_list():
			var v = sm.get_shader_parameter(u["name"])
			if v != null: d["sky:" + u["name"]] = v
	for k in META:
		d[k] = e.get_meta(k, META[k])
	var r: Vector3 = d["sun_rotation"]
	d["sun_rotation"] = Basis.from_euler(Vector3(deg_to_rad(r.x), deg_to_rad(r.y + sun_azimuth), deg_to_rad(r.z))).get_rotation_quaternion()
	return d


func _mix(a: Dictionary, b: Dictionary, t: float) -> Dictionary:
	var out := {}
	for k in b:
		if not a.has(k) or a[k] == null or typeof(a[k]) != typeof(b[k]):
			out[k] = b[k]
		elif b[k] is Quaternion:
			out[k] = (a[k] as Quaternion).slerp(b[k], t)
		elif b[k] is float or b[k] is Color or b[k] is Vector2 or b[k] is Vector3:
			out[k] = lerp(a[k], b[k], t)
		else:
			out[k] = b[k] if t > 0.5 else a[k]
	return out


func _apply(d: Dictionary) -> void:
	for k: String in d:
		if k.begins_with("env:"):
			_env.set(k.substr(4), d[k])
		elif k.begins_with("sky:") and _sky_mat:
			_sky_mat.set_shader_parameter(k.substr(4), d[k])
	# sun / moon
	_sun.quaternion = d["sun_rotation"]
	_sun.light_color = d["sun_color"]
	_sun.light_energy = d["sun_energy"]
	_sun.shadow_opacity = d["sun_shadow_opacity"]
	_sun.light_angular_distance = d["sun_angular"]
	_sun.light_volumetric_fog_energy = d["sun_fog_energy"]
	_sun.visible = d["sun_energy"] > 0.002 and not _unseen
	_sun.shadow_enabled = d["sun_shadow_opacity"] > 0.01
	# indoor ambient
	var il: Color = d["indoor_light"]
	for n in get_tree().get_nodes_in_group("weather_indoors") if is_inside_tree() else []:
		n.apply_sky(il, d["indoor_light_energy"])
	# EnvZone overrides sit on top of the current weather
	for z in _overrides:
		var od: Dictionary = _overrides[z]
		for k in od: _env.set(k, od[k])
	if _layers.size() > 0:
		_apply_precip()


# ------------------------------------------------------------------ per frame

func _camera() -> Camera3D:
	if Engine.is_editor_hint(): return null
	if Harness.active and Harness._perf_sv and is_instance_valid(Harness._perf_sv):
		return Harness._perf_sv.get_child(0) as Camera3D
	return get_viewport().get_camera_3d()


func _process(delta: float) -> void:
	if not _started: return
	if _t < 1.0:
		_t = minf(1.0, _t + delta / maxf(_dur, 0.001))
		var e := smoothstep(0.0, 1.0, _t)
		_cur = _mix(_from, _to, e)
		for L in _layers: L.amount = lerpf(L.from_amount, L.to_amount, e)
		if _t >= 1.0:
			for L in _layers: L.from_amount = L.to_amount
		_apply(_cur)
	if Engine.is_editor_hint():
		for L in _layers:
			L.particles.global_position = global_position + Vector3(0, box_size.y * 0.3, 0)
		return
	var cam := _camera()
	var pos := cam.global_position if cam else global_position
	_apply_gust(delta)
	_update_indoors(pos, delta)
	_apply_inside()
	if _layers.size() > 0:
		_place_precip(pos, delta)
		_update_cull(pos, delta)
		_update_lamp_snow(pos, delta)
	if day_night:
		_dn_t += delta
		if _dn_t >= day_night_hold:
			_dn_t = 0.0
			_change(night_state if state == day_state else day_state, day_night_fade)
	if auto_cycle.size() > 1:
		_cycle_t += delta
		if _cycle_t >= cycle_hold:
			_cycle_t = 0.0
			var i := auto_cycle.find(state)
			set_state(auto_cycle[(i + 1) % auto_cycle.size()])
	if _pending != "" and _unseen:
		set_state(_pending, 0.0)


## One gust value per frame drives fog, flake density, ground drift, wind and sound in storm states.
func _apply_gust(delta: float) -> void:
	_time += delta
	var storm: float = _cur.get("storm", 0.0)
	var g := 0.5
	if gust_pin >= 0.0:
		g = gust_pin
	elif storm_variation:
		var x := _time / maxf(gust_period, 1.0)
		g = clampf(0.5 + 1.1 * _gust_noise.get_noise_1d(x) + 0.3 * _gust_noise.get_noise_1d(x * 5.0 + 100.0), 0.0, 1.0)
	g = lerpf(gust_range.x, gust_range.y, g)
	_gust = g
	var gv: Vector2 = _cur.get("gust_vfog", Vector2.ONE)
	var ge: Vector2 = _cur.get("gust_fog_end", Vector2.ONE)
	var gp: Vector2 = _cur.get("gust_precip", Vector2.ONE)
	var gw: Vector2 = _cur.get("gust_wind", Vector2.ONE)
	var gd: Vector2 = _cur.get("gust_db", Vector2.ZERO)
	var ov := {}
	for z in _overrides: ov.merge(_overrides[z])
	if not ov.has("volumetric_fog_density"):
		_env.volumetric_fog_density = float(_cur["env:volumetric_fog_density"]) * lerpf(gv.x, gv.y, g)
	var me := lerpf(ge.x, ge.y, g)
	if not ov.has("fog_depth_end"):
		_env.fog_depth_end = float(_cur["env:fog_depth_end"]) * me
	if not ov.has("fog_depth_begin"):
		_env.fog_depth_begin = float(_cur["env:fog_depth_begin"]) * minf(me, 1.0)
	_precip_mult = lerpf(gp.x, gp.y, g)
	_gust_db = lerpf(gd.x, gd.y, g)
	if _players.size() == 2:
		_players[_active_player].pitch_scale = 1.0 + 0.08 * (g - 0.5) * storm
	if _layers.is_empty(): return
	var wm := lerpf(gw.x, gw.y, g)
	var veer := deg_to_rad(gust_veer * storm * clampf(1.4 * _gust_noise.get_noise_1d(_time / maxf(gust_period, 1.0) * 0.6 + 50.0), -1.0, 1.0))
	for L in _layers:
		if not L.particles.emitting: continue
		L.particles.amount_ratio = clampf(L.amount * _precip_mult, 0.0, 1.0)
		if storm > 0.0:
			var w: Vector3 = L.d["precip_wind"]
			_layer_wind(L, w.rotated(Vector3.UP, veer) * wm, L.d["precip_fall"])
	if _drift:
		_drift.amount = float(_cur.get("drift_amount", 0.0))
		var on := _precip_active(_drift) and not _drift.d.is_empty()
		if on != _drift.particles.emitting: _apply_precip()
		if on:
			_drift.particles.amount_ratio = clampf(_drift.amount * _precip_mult, 0.0, 1.0)
			var w2: Vector3 = _cur["precip_wind"]
			_layer_wind(_drift, w2.rotated(Vector3.UP, veer) * wm * 1.1, 0.15)
			_drift.d["precip_wind"] = w2 * wm


## Indoors: the room's own look (Indoors exposure/contrast/saturation) replaces the storm's, depth fog
## fades out (it would grey big interiors), SSAO stays on. Concealed (no sky can be seen): volumetric
## fog, sun, snowfield and precipitation are switched off, so Weather costs next to nothing there.
func _apply_inside() -> void:
	var k := _indoor
	var ov := {}
	for z in _overrides: ov.merge(_overrides[z])
	var n := _in_node if is_instance_valid(_in_node) else null
	var look := {
		"tonemap_exposure": n.get("exposure") if n and n.get("exposure") != null else 1.0,
		"adjustment_contrast": n.get("contrast") if n and n.get("contrast") != null else 1.05,
		"adjustment_saturation": n.get("saturation") if n and n.get("saturation") != null else 1.0,
		"adjustment_brightness": 1.0,
	}
	# the storm's cast: a share of the outdoor grade, breathing with the gusts
	var cast: float = n.storm_cast_amount() if n and n.has_method("storm_cast_amount") else 0.3
	cast = clampf(cast * lerpf(0.75, 1.25, _gust * float(_cur.get("storm", 0.0)) + 0.5 * (1.0 - float(_cur.get("storm", 0.0)))), 0.0, 1.0)
	for key in look:
		look[key] = lerpf(float(look[key]), float(_cur["env:" + key]), cast)
	look["fog_density"] = float(_cur["env:fog_density"]) * indoor_fog
	for key in look:
		if ov.has(key): continue
		var v := lerpf(float(_cur["env:" + key]), float(look[key]), k)
		if not is_equal_approx(float(_env.get(key)), v): _env.set(key, v)
	var a: Dictionary = _env.get_meta("_authored", {})
	var q: Dictionary = Wander.QUALITY.get(Wander.quality, Wander.QUALITY["medium"])
	if not ov.has("ssao_enabled"):
		var ssao: bool = a.get("ssao", true) and q["ssao"] and (k > 0.5 or bool(_cur.get("outdoor_ssao", true)))
		if _env.ssao_enabled != ssao: _env.ssao_enabled = ssao
	if not ov.has("volumetric_fog_enabled"):
		var vf: bool = a.get("vfog", true) and q["vfog"] and not _unseen
		if _env.volumetric_fog_enabled != vf: _env.volumetric_fog_enabled = vf
	if _concealed_applied != _unseen:
		_concealed_applied = _unseen
		for f in get_tree().get_nodes_in_group("snowfield"):
			(f as Node3D).visible = not _unseen
		_sun.visible = float(_cur["sun_energy"]) > 0.002 and not _unseen
		if _hf: _hf.visible = not _unseen
	elif _unseen and _sun.visible:
		_sun.visible = false


func _lead_layer() -> PrecipLayer:
	var lead: PrecipLayer = null
	for L in _layers:
		if lead == null or L.amount > lead.amount: lead = L
	return lead


## Snow in the pools of outdoor lamps beyond the main box (see lamp_snow_count).
func _update_lamp_snow(pos: Vector3, delta: float) -> void:
	_lamp_t -= delta
	if _lamp_t > 0.0: return
	_lamp_t = 0.5
	var k: float = _cur.get("lamp_snow", 0.0)
	var lead := _lead_layer()
	var want := []
	if k > 0.01 and lamp_snow_count > 0 and lead and lead.amount > 0.005 and not _unseen:
		_fixtures_t -= 0.5
		if _fixtures_t <= 0.0:
			_fixtures_t = 10.0
			_fixtures.clear()
			for n in get_tree().root.find_children("*", "Node3D", true, false):
				var sc: Script = n.get_script()
				if sc and sc.resource_path.ends_with("kit/fixture.gd"): _fixtures.append(n)
		var rooms := get_tree().get_nodes_in_group("weather_indoors")
		for f in _fixtures:
			if not is_instance_valid(f): continue
			var light := f.get("_light") as Light3D
			if light == null or not light.is_visible_in_tree() or light.light_energy < 0.05: continue
			var lp := light.global_position
			var d := lp.distance_to(pos)
			if d < box_size.x * 0.5 or d > lamp_snow_range: continue
			var outside := true
			for n in rooms:
				if n.contains(lp): outside = false; break
			if not outside: continue
			var rng: float = light.get("omni_range") if light is OmniLight3D else light.get("spot_range")
			want.append([d, light, rng])
		want.sort_custom(func(a, b): return a[0] < b[0])
		want = want.slice(0, lamp_snow_count)
	# free emitters whose lamp is no longer wanted
	var lights := want.map(func(e): return e[1])
	for i in _lamp_emitters.size():
		if _lamp_of[i] != null and (not is_instance_valid(_lamp_of[i]) or not lights.has(_lamp_of[i])):
			_lamp_of[i] = null
			_lamp_emitters[i].emitting = false
	for e in want:
		var light: Light3D = e[1]
		var i := _lamp_of.find(light)
		if i < 0:
			i = _lamp_of.find(null)
			if i < 0:
				i = _lamp_emitters.size()
				_make_lamp_emitter(i)
			_lamp_of[i] = light
			_place_lamp_emitter(i, light, e[2], lead)
		var p := _lamp_emitters[i]
		_sync_lamp_ppm(_lamp_ppm[i], lead)
		p.draw_pass_1 = lead.quad
		p.amount_ratio = clampf(lead.particles.amount_ratio * k, 0.0, 1.0)
		p.visible = true
		if not p.emitting: p.emitting = true


func _make_lamp_emitter(i: int) -> void:
	var ppm := ParticleProcessMaterial.new()
	ppm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	ppm.gravity = Vector3.ZERO
	ppm.collision_mode = ParticleProcessMaterial.COLLISION_HIDE_ON_CONTACT
	ppm.turbulence_enabled = false
	var p := GPUParticles3D.new()
	p.name = "_LampSnow%d" % i
	p.top_level = true
	p.local_coords = false
	p.transform_align = GPUParticles3D.TRANSFORM_ALIGN_Z_BILLBOARD_Y_TO_VELOCITY
	p.process_material = ppm
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.emitting = false
	add_child(p)
	_lamp_emitters.append(p)
	_lamp_ppm.append(ppm)
	_lamp_of.append(null)


## Box around the lamp's pool, shifted upwind so flakes cross the light; lifetime about the crossing
## time, count about 1.5x the main layer's flake density.
func _place_lamp_emitter(i: int, light: Light3D, rng: float, lead: PrecipLayer) -> void:
	var p := _lamp_emitters[i]
	var r := clampf(rng * 0.45, 2.0, 5.0)
	var wind: Vector3 = lead.d.get("precip_wind", Vector3.ZERO)
	var fall: float = lead.d.get("precip_fall", 1.0)
	var wh := Vector3(wind.x, 0, wind.z)
	var speed := maxf((wind + Vector3(0, -fall, 0)).length(), 0.5)
	var wd := wh.normalized() if wh.length() > 0.1 else Vector3.ZERO
	p.global_position = light.global_position + Vector3(0, -r * 0.35, 0) - wd * r
	_lamp_ppm[i].emission_box_extents = Vector3(r, r * 0.7, r)
	var life := clampf(3.0 * r / speed, 0.6, LIFETIME)
	var vol := 2.0 * r * 1.4 * r * (2.0 * r + speed * life)   # box cross-section times box + downwind run
	var density := float(max_particles) / (box_size.x * box_size.y * box_size.z)
	var n := clampi(int(density * vol * 1.5), 100, 3000)   # a little denser than the main layer: it has to read from afar
	if p.amount != n: p.amount = n
	p.lifetime = life
	p.preprocess = life
	p.visibility_aabb = AABB(Vector3(-r * 4, -r * 3, -r * 4), Vector3(r * 8, r * 6, r * 8))
	p.restart()


func _sync_lamp_ppm(ppm: ParticleProcessMaterial, lead: PrecipLayer) -> void:
	var src := lead.ppm
	ppm.direction = src.direction
	ppm.initial_velocity_min = src.initial_velocity_min
	ppm.initial_velocity_max = src.initial_velocity_max
	ppm.spread = src.spread
	ppm.scale_min = src.scale_min
	ppm.scale_max = src.scale_max
	ppm.color_ramp = src.color_ramp


## Flakes never draw inside the Indoors boxes near the camera (precip.gdshader `cull_boxes`).
## The search for the nearest boxes runs every 0.25 s (or after 1 m of camera travel); the boxes
## themselves are re-sent whenever one moves, so a moving Indoors (the rail car) stays snow-free.
func _update_cull(pos: Vector3, delta: float) -> void:
	_cull_t -= delta
	if _cull_t <= 0.0 or pos.distance_to(_cull_pos) >= 1.0:
		_cull_t = 0.25
		_cull_pos = pos
		var near := []
		for n in get_tree().get_nodes_in_group("weather_indoors"):
			var sz: Vector3 = n.size
			var l: Vector3 = n.global_transform.affine_inverse() * pos
			var d := Vector3(maxf(absf(l.x) - sz.x * 0.5, 0.0), maxf(maxf(-l.y, l.y - sz.y), 0.0), maxf(absf(l.z) - sz.z * 0.5, 0.0)).length()
			if d < maxf(box_size.x * 1.5, lamp_snow_range if lamp_snow_count > 0 else 0.0): near.append([d, n])
		near.sort_custom(func(a, b): return a[0] < b[0])
		_cull_nodes.clear()
		for e in near.slice(0, 8): _cull_nodes.append(e[1])
		_cull_xfs.clear()
	var moved := _cull_xfs.size() != _cull_nodes.size()
	if not moved:
		for i in _cull_nodes.size():
			if not is_instance_valid(_cull_nodes[i]) or not _cull_nodes[i].global_transform.is_equal_approx(_cull_xfs[i]):
				moved = true; break
	if not moved: return
	_cull_xfs.clear()
	var boxes: Array[Projection] = []
	for n in _cull_nodes:
		if not is_instance_valid(n): continue
		var sz: Vector3 = n.size + Vector3(0.1, 1.0, 0.1)
		var t := Transform3D(Basis.from_scale(Vector3(2.0 / sz.x, 2.0 / sz.y, 2.0 / sz.z)), Vector3.ZERO) \
			* Transform3D(Basis(), Vector3(0, -n.size.y * 0.5, 0)) * n.global_transform.affine_inverse()
		boxes.append(Projection(t))
		_cull_xfs.append(n.global_transform)
	var count := boxes.size()
	while boxes.size() < 8: boxes.append(Projection.IDENTITY)
	var all: Array[PrecipLayer] = _layers.duplicate()
	if _drift: all.append(_drift)
	for L in all:
		L.mat.set_shader_parameter("cull_boxes", boxes)
		L.mat.set_shader_parameter("cull_count", count)


func _place_precip(pos: Vector3, delta: float) -> void:
	var teleport := pos.distance_to(_last_cam) > 10.0
	_last_cam = pos
	if teleport: _restart_frames = 2   # refill after the heightfield has re-rendered at the new spot
	var restart := false
	if _restart_frames > 0:
		_restart_frames -= 1
		restart = _restart_frames == 0
	var lead: PrecipLayer = null
	var all: Array[PrecipLayer] = _layers.duplicate()
	if _drift: all.append(_drift)
	for L in all:
		if not L.particles.emitting:
			L.idle += delta
			if L.idle > LIFETIME: L.particles.visible = false
		if not L.particles.visible: continue
		if L != _drift and (lead == null or L.amount > lead.amount): lead = L
		var wind: Vector3 = L.d.get("precip_wind", Vector3.ZERO)
		var upwind := Vector3(wind.x, 0, wind.z) * LIFETIME * 0.45
		var ph: float = L.d.get("precip_height", -1.0)
		if ph > 0.0:
			# low drifting layer hugging the ground (Snowfield height under the camera if any)
			var gy := pos.y - 1.62
			if _ground and is_instance_valid(_ground) and _ground.has_method("ground_at"):
				gy = minf(_ground.ground_at(pos), pos.y - 0.2)
			L.ppm.emission_box_extents = Vector3(box_size.x * 0.5, ph * 0.5 + 0.2, box_size.z * 0.5)
			L.particles.global_position = Vector3(pos.x, gy + ph * 0.5 - 0.1, pos.z) - upwind
		else:
			L.ppm.emission_box_extents = box_size * 0.5
			L.particles.global_position = pos + Vector3(0, box_size.y * 0.15, 0) - upwind
		if restart and L.particles.emitting:
			L.particles.restart()   # teleport (spawn, shots): refill the volume here at once (preprocess)
	if lead == null and _drift and _drift.particles.visible: lead = _drift
	_hf.visible = lead != null
	if lead == null: return
	# collision heightfield: snap the final position so it only re-renders when it really moves
	var lw: Vector3 = lead.d.get("precip_wind", Vector3.ZERO)
	var hp := (pos + Vector3(0, 10.0, 0) - Vector3(lw.x, 0, lw.z) * LIFETIME * 0.225).snapped(Vector3(4, 4, 4))
	if not _hf.global_position.is_equal_approx(hp):
		_hf.global_position = hp


func _update_indoors(pos: Vector3, delta: float) -> void:
	var inside := false
	var hidden := false
	var holder: Node = null
	for n in get_tree().get_nodes_in_group("weather_indoors"):
		if n.contains(pos):
			inside = true
			if holder == null: holder = n
			if n.has_method("concealed"):
				if n.concealed(): hidden = true
			elif not n.sky_visible: hidden = true
	if holder: _in_node = holder
	if not hidden and _pending == "":
		_seen_since_change = true
	if hidden != _unseen:
		_unseen = hidden
		if _layers.size() > 0: _apply_precip()
	_indoor = move_toward(_indoor, 1.0 if inside else 0.0, delta / 0.6)
	if _lowpass:
		_lowpass.cutoff_hz = lerpf(20000.0, indoor_cutoff_hz, sqrt(_indoor))
	if _players.size() == 2:
		var duck := lerpf(0.0, indoor_volume_db + (-10.0 if hidden else 0.0), _indoor)
		AudioServer.set_bus_volume_db(AudioServer.get_bus_index(_bus), duck + _gust_db)


# ------------------------------------------------------------------ sound

func _stream_for(name_: String) -> AudioStream:
	if sounds.has(name_): return sounds[name_]
	match name_:
		"clear": return sound_clear
		"overcast_hail": return sound_overcast_hail
		"blizzard": return sound_blizzard
		"night": return sound_night
		"night_storm": return sound_blizzard   # same wind; override with sounds["night_storm"]
	return null


func _crossfade(name_: String, seconds: float) -> void:
	if _players.size() < 2: return
	var s := _stream_for(name_)
	# one fade at a time: a new request kills the running tween (and its pending stop()) and fades
	# from the players' current volumes, so A->B->C never silences C's loop
	if _fade and _fade.is_valid(): _fade.kill()
	var cur := _players[_active_player]
	var other := _players[1 - _active_player]
	var keep := cur
	var drop := other
	if not (s and cur.playing and cur.get_meta("src", null) == s):
		if s and other.playing and other.get_meta("src", null) == s:
			keep = other; drop = cur   # fading back to the stream that was fading out
		else:
			keep = other; drop = cur
			if s:
				keep.stop()
				keep.stream = Wander.looped(s)
				keep.set_meta("src", s)
				keep.volume_db = -60.0
				keep.play(randf() * maxf(s.get_length() - 1.0, 0.0))
		_active_player = _players.find(keep)
	if not keep.playing and not drop.playing: return
	_fade = create_tween().set_parallel(true)
	if s and keep.playing:
		_fade.tween_property(keep, "volume_db", volume_db, seconds)
	elif keep.playing:
		_fade.tween_property(keep, "volume_db", -60.0, seconds)
	if drop.playing:
		_fade.tween_property(drop, "volume_db", -60.0, seconds)
	_fade.chain().tween_callback(func():
		if drop.volume_db <= -59.0: drop.stop()
		if s == null and keep.volume_db <= -59.0: keep.stop())
