class_name GeoSteam
extends Node3D
## Steam rising from the ground, for the geothermal pieces of the volcanic kit (docs/recipes/volcanic.md).
## One GPUParticles3D draw of soft lit puffs (AmbientAir's puff texture and lighting), no lights. `kind`:
##  - "vent": a steam vent: a white column ~`height` 9 m that rises, spreads and bends downwind. 28 puffs.
##  - "fumarole": a big roaring vent: a ~22 m plume, read as a column of steam from 200 m. 40 puffs.
##  - "surface": low steam lifting off a hot pool or warm ground over `radius` m and drifting downwind
##    (a hot spring, a crater lake's warm shallows). 14 puffs (`amount` for a big area).
## The node is the vent mouth (or the pool's middle at its surface); `snap_to_ground` puts it on the
## Terrain at load (WaterGround.h(), the ground as drawn), so a builder can give any y.
## Wind comes from the place's AmbientWind (velocity, and the gust at the vent swells the drift);
## without one the plume leans toward `toward_deg`. Plumes take a little of the look's haze hue.
## Optional parts: a ground stain Decal under it (`stain` = "sulphur" / "sinter" / "ochre" / "none",
## `stain_size` m) and a looped hiss (SoundPoint, `hiss_db`; to ~30 m, a fumarole's roar to ~60 m).
## Cost: one particle draw each (28-40 quads; alpha-blended, so overdraw only when you stand in the
## plume: puffs fade out within ~3 m of the eye), a decal (per-pixel only where it lies), no lights,
## no shadows. Puffs are lit per vertex.

@export_enum("vent", "fumarole", "surface") var kind := "vent"
## Rise height of the plume (m); 0 = the preset's (vent 9, fumarole 22, surface 2.5).
@export var height := 0.0
## Puff count; 0 = the preset's.
@export var amount := 0
## Mouth radius for vents; area radius for "surface" (m). 0 = the preset's (0.3 / 0.8 / 4).
@export var radius := 0.0
## Opacity multiplier (0.5 = thin wisps, 1.5 = dense).
@export_range(0.0, 2.0) var density := 1.0
## How strongly the wind bends the plume (1 = the preset's; 0 = straight up).
@export_range(0.0, 3.0) var drift := 1.0
## 0 = steady; up to 1 = the plume pulses (puffs come in surges every few seconds).
@export_range(0.0, 1.0) var pulse := 0.3
## Particle colour (alpha scales opacity); alpha 0 = the preset's white, hazed by the look.
@export var color := Color(1, 1, 1, 0)
## Put the node on the Terrain at load (its y is replaced by the ground's + `lift`).
@export var snap_to_ground := true
@export var lift := 0.0
## Ground stain under the vent ("none" = none).
@export_enum("none", "sulphur", "sinter", "ochre") var stain := "sulphur"
## Stain decal size (m); 0 = the preset's (vent 7, fumarole 14, surface: none).
@export var stain_size := 0.0
## Looped hiss at the mouth ("surface" has none).
@export var hiss := true
@export var hiss_db := 0.0
## Used without an AmbientWind.
@export var toward_deg := 40.0
@export var seed := 1

const STAINS := {
	"sulphur": "res://assets/shared/materials/volcanic/geo_crust_sulphur.png",
	"sinter": "res://assets/shared/materials/volcanic/geo_crust_sinter.png",
	"ochre": "res://assets/shared/materials/volcanic/geo_crust_ochre.png",
}
const STAIN_NORMAL := "res://assets/shared/materials/volcanic/geo_crust_normal.png"
const HISS := "res://assets/shared/audio/ambience/volc_steam_hiss.ogg"
const ROAR := "res://assets/shared/audio/ambience/volc_fumarole_roar.ogg"
const SOUND_POINT := preload("res://core/kit/sound_point.gd")
## Render layer 20: geometry the geothermal decals must not paint (steam puffs, mud, the boil, hot-spring water).
const NO_DECAL := 1 << 19

var _p: GPUParticles3D
var _ppm: ParticleProcessMaterial
var _life := 7.0
var _rise := 9.0
var _v0 := 2.0
var _drift_k := 0.4
var _wind_t := 0.0
var _t := 0.0
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	if Engine.is_editor_hint(): return
	_rng.seed = seed * 977 + 3
	_t = _rng.randf() * 10.0
	# snap first, then build: world-space particles preprocessed before a move stay where they were
	_start.call_deferred()


func _start() -> void:
	if snap_to_ground:
		_snap()
	_build()


func _snap() -> void:
	var g := WaterGround.find(self)
	if g.ok():
		global_position.y = g.h(global_position.x, global_position.z) + lift


func _build() -> void:
	_p = GPUParticles3D.new()
	_p.name = "_Steam"
	_p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_p.local_coords = false
	_p.seed = seed
	_p.use_fixed_seed = true
	_p.randomness = 0.3
	_p.draw_order = GPUParticles3D.DRAW_ORDER_VIEW_DEPTH
	_p.layers = NO_DECAL
	_ppm = ParticleProcessMaterial.new()
	_p.process_material = _ppm
	var quad := QuadMesh.new()
	var mat := StandardMaterial3D.new()
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.billboard_keep_scale = true
	mat.vertex_color_use_as_albedo = true
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.albedo_texture = AmbientAir.puff_texture(seed + 11)
	AmbientAir._lit_puff(mat)
	# white steam under an overcast read as grey smoke when only lit: a little glow of its own
	mat.emission_enabled = true
	mat.emission = Color(0.42, 0.43, 0.44)
	mat.backlight = Color(0.9, 0.9, 0.9)
	mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	mat.distance_fade_min_distance = 0.8
	mat.distance_fade_max_distance = 3.5
	mat.proximity_fade_enabled = true
	quad.material = mat
	_p.draw_pass_1 = quad
	var r := radius
	var n := 0
	var c := Color(0.97, 0.97, 0.97, 0.75)
	match kind:
		"vent":
			_rise = height if height > 0.0 else 9.0
			_life = 7.0
			n = 44
			r = r if r > 0.0 else 0.3
			quad.size = Vector2(4.4, 4.4) * sqrt(_rise / 9.0)
			mat.proximity_fade_distance = 0.6
			_drift_k = 0.2
		"fumarole":
			_rise = height if height > 0.0 else 22.0
			_life = 11.0
			n = 60
			r = r if r > 0.0 else 0.8
			quad.size = Vector2(10.0, 10.0) * sqrt(_rise / 22.0)
			mat.proximity_fade_distance = 1.2
			c.a = 0.85
			_drift_k = 0.14
		"surface":
			_rise = height if height > 0.0 else 2.5
			_life = 7.0
			n = 14
			r = r if r > 0.0 else 4.0
			quad.size = Vector2(4.0, 2.8)
			mat.proximity_fade_distance = 1.0
			c.a = 0.5
			_drift_k = 0.25
	_p.amount = amount if amount > 0 else n
	_p.lifetime = _life
	_p.preprocess = _life
	# vertical: v(t) = v0 - a t with a = v0 / (2 T): h = v0 T - a T^2 / 2 = 0.75 v0 T
	_v0 = _rise / (0.75 * _life)
	if kind == "surface":
		_ppm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
		_ppm.emission_box_extents = Vector3(r * 0.75, 0.05, r * 0.75)
	else:
		_ppm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
		_ppm.emission_sphere_radius = r
	_ppm.direction = Vector3.UP
	_ppm.spread = 11.0 if kind != "surface" else 30.0
	_ppm.initial_velocity_min = _v0 * 0.85
	_ppm.initial_velocity_max = _v0 * 1.15
	_ppm.angle_min = -180.0; _ppm.angle_max = 180.0
	_ppm.angular_velocity_min = -12.0; _ppm.angular_velocity_max = 12.0
	_ppm.scale_min = 0.75; _ppm.scale_max = 1.25
	if kind == "surface":
		_ppm.scale_curve = _curve([[0.0, 0.45], [1.0, 1.1]])
		_ppm.color_ramp = _ramp([[0.0, Color(1, 1, 1, 0)], [0.25, Color(1, 1, 1, 1)], [0.6, Color(1, 1, 1, 0.7)], [1.0, Color(1, 1, 1, 0)]])
	else:
		# small and dense at the mouth, billowing out; thins as it spreads
		_ppm.scale_curve = _curve([[0.0, 0.08], [0.2, 0.32], [0.6, 0.9], [1.0, 1.5]])
		_ppm.color_ramp = _ramp([[0.0, Color(1, 1, 1, 0)], [0.05, Color(1, 1, 1, 1)], [0.4, Color(1, 1, 1, 0.9)], [0.8, Color(1, 1, 1, 0.45)], [1.0, Color(1, 1, 1, 0)]])
	# no turbulence: it turns every particle's velocity toward the noise field each frame (even 0.02 at
	# 30 fps randomises it within a second), so plumes stopped rising at a third of their height. The
	# spread, the growing scale and the slow spin of the lumpy puffs do the billowing instead.
	_ppm.turbulence_enabled = false
	if color.a > 0.0:
		c = color
	c.a = clampf(c.a * density, 0.0, 1.0)
	_ppm.color = c
	if color.a <= 0.0:
		_tint_from_sky.call_deferred()
	var reach := _rise * 1.6 + quad.size.x
	_p.visibility_aabb = AABB(Vector3(-reach, -2.0, -reach), Vector3(reach * 2.0, _rise + quad.size.y + 4.0, reach * 2.0))
	add_child(_p)
	_update_wind()
	_p.emitting = true
	_add_stain()
	_add_hiss()


func _add_stain() -> void:
	if not STAINS.has(stain): return
	var s: float = stain_size if stain_size > 0.0 else {"vent": 7.0, "fumarole": 14.0, "surface": 0.0}[kind]
	if s <= 0.0: return
	var d := Decal.new()
	d.name = "_Stain"
	d.texture_albedo = load(STAINS[stain])
	d.texture_normal = load(STAIN_NORMAL)
	d.size = Vector3(s, 6.0, s)
	d.upper_fade = 0.15
	d.lower_fade = 0.3
	d.normal_fade = 0.2
	d.rotation.y = _rng.randf() * TAU
	d.cull_mask = 0xFFFFF & ~NO_DECAL
	add_child(d)


func _add_hiss() -> void:
	if not hiss or kind == "surface": return
	var a := AudioStreamPlayer3D.new()
	a.set_script(SOUND_POINT)
	a.name = "_Hiss"
	var big := kind == "fumarole"
	a.set("sound_path", ROAR if big and ResourceLoader.exists(ROAR) else HISS)
	a.volume_db = (-4.0 if big else -9.0) + hiss_db
	a.unit_size = 6.0 if big else 3.0
	a.max_distance = 70.0 if big else 32.0
	a.attenuation_filter_cutoff_hz = 7000.0
	a.attenuation_filter_db = -14.0
	a.position = Vector3(0, 0.4, 0)
	add_child(a)


## The haze's hue at full brightness, as AmbientAir does for mist.
func _tint_from_sky() -> void:
	var env := get_world_3d().environment if get_world_3d() else null
	if env == null or not env.fog_enabled: return
	var f := env.fog_light_color
	var m := maxf(maxf(f.r, f.g), maxf(f.b, 0.01))
	var c := _ppm.color
	_ppm.color = Color(c.r * lerpf(1.0, f.r / m, 0.4), c.g * lerpf(1.0, f.g / m, 0.4), c.b * lerpf(1.0, f.b / m, 0.4), c.a)


func _update_wind() -> void:
	var wind := AmbientWind.find(self)
	var v := Vector3(sin(deg_to_rad(toward_deg)), 0, -cos(deg_to_rad(toward_deg))) * 3.0
	if wind:
		var g := wind.gust_at(global_position)
		v = wind.dir3() * wind.speed * wind.strength * (0.45 + 0.8 * g)
	var vh := v * _drift_k * drift
	# leave the mouth mostly upward, then carried: the horizontal speed reaches vh by ~0.5 of life
	_ppm.direction = (Vector3.UP * _v0 + vh * 0.25).normalized()
	_ppm.gravity = Vector3(vh.x / (0.5 * _life), -_v0 / (2.0 * _life), vh.z / (0.5 * _life))


func _process(delta: float) -> void:
	if _p == null: return
	_t += delta
	_wind_t -= delta
	if _wind_t <= 0.0:
		_wind_t = 0.5
		_update_wind()
	if pulse > 0.0:
		var s := 0.5 + 0.3 * sin(_t * 1.3) + 0.2 * sin(_t * 0.47 + 1.7)
		_p.amount_ratio = clampf(1.0 - pulse * (1.0 - s), 0.05, 1.0)


func _ramp(points: Array) -> GradientTexture1D:
	var g := Gradient.new()
	g.offsets = PackedFloat32Array(points.map(func(p): return p[0]))
	g.colors = PackedColorArray(points.map(func(p): return p[1]))
	var t := GradientTexture1D.new()
	t.gradient = g
	return t


func _curve(points: Array) -> CurveTexture:
	var c := Curve.new()
	for p in points: c.add_point(Vector2(p[0], p[1]))
	var t := CurveTexture.new()
	t.curve = c
	return t
