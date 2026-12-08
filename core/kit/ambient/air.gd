class_name AmbientAir
extends Node3D
## Things in the air, one GPUParticles3D draw each, tight counts (docs/recipes/ambient-life.md). `kind`:
##  - "motes": dust and pollen glinting near the camera (warm low sun, a woodland edge, a ruin). Follows
##    the camera. ~120 particles.
##  - "fluff": thistle/willow seed fluff riding the wind past the camera, more in gusts. Follows the
##    camera. ~40.
##  - "leaves": a few leaves blowing through in gusts, tumbling. Follows the camera. ~30.
##  - "mist": low mist lying in a hollow and creeping downwind (dawn, a valley floor, a lake edge). Stays
##    where it is placed: the node is the hollow's centre at ground level, `extent` its half-size. 18 large
##    soft sprites.
##  - "spray": sea spray bursting up at a cliff foot or rocks every few seconds (`period`). Stays put:
##    the node is where the waves break (at the water line), `extent.x` the length of breaking shore.
## Presets set the particle look; `amount`, `extent` and `color` can be changed after. Wind (direction and
## gusts) comes from the place's AmbientWind; without one the air drifts toward `toward_deg`.
## Cost: GPU particles, unshadowed; the follow-camera kinds are a few dozen small quads, mist and spray
## are big soft quads (overdraw: keep `amount` low, and keep mist out of the main view's foreground).

@export_enum("motes", "fluff", "leaves", "mist", "spray") var kind := "motes"
## 0 = the preset's count.
@export var amount := 0
## Half-size of the volume (m). 0 = the preset's.
@export var extent := Vector3.ZERO
## Particle colour (alpha scales opacity). Alpha 0 = the preset's colour.
@export var color := Color(1, 1, 1, 0)
## Spray: seconds between waves (each +-35%); each wave throws up spray for 0.7 s.
@export var period := 7.0
## Used without an AmbientWind.
@export var toward_deg := 40.0
@export var seed := 1

var _p: GPUParticles3D
var _ppm: ParticleProcessMaterial
var _follow := false
var _upwind := 0.0
var _wind_t := 0.0
var _next_wave := 0.0
var _rng := RandomNumberGenerator.new()
var _base_speed := 0.0
var _gust_amount := Vector2(1, 1)   # amount_ratio at lull, gust
var _ext := Vector3.ONE
var _burst := 0.0


func _ready() -> void:
	if Engine.is_editor_hint(): return
	_rng.seed = seed * 131 + 7
	_p = GPUParticles3D.new()
	_p.name = "_Air"
	_p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_p.local_coords = false
	_p.randomness = 0.5
	_p.seed = seed
	_p.use_fixed_seed = true
	_ppm = ParticleProcessMaterial.new()
	_ppm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	_ppm.gravity = Vector3.ZERO
	_p.process_material = _ppm
	var quad := QuadMesh.new()
	var mat := StandardMaterial3D.new()
	mat.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	mat.vertex_color_use_as_albedo = true
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	quad.material = mat
	_p.draw_pass_1 = quad
	match kind:
		"motes": _motes(mat, quad)
		"fluff": _fluff(mat, quad)
		"leaves": _leaves(mat, quad)
		"mist": _mist(mat, quad)
		"spray": _spray(mat, quad)
	if amount > 0: _p.amount = amount
	if color.a > 0.0: _ppm.color = color
	elif kind == "mist" or kind == "spray": _tint_from_sky.call_deferred()
	_ppm.emission_box_extents = _ext
	add_child(_p)
	_update_wind(true)
	if _follow:
		_p.top_level = true
		_place_follow()
	if kind == "spray":
		_next_wave = 0.5
	_p.emitting = true


## Mist and spray take a little of the look's haze hue (blue-grey by day, mauve at golden hour).
func _tint_from_sky() -> void:
	var env := get_world_3d().environment if get_world_3d() else null
	if env == null or not env.fog_enabled: return
	# the haze's hue at full brightness (a plain grey multiply turned daylight spray into smoke)
	var f := env.fog_light_color
	var m := maxf(maxf(f.r, f.g), maxf(f.b, 0.01))
	var c := _ppm.color
	_ppm.color = Color(c.r * lerpf(1.0, f.r / m, 0.6), c.g * lerpf(1.0, f.g / m, 0.6), c.b * lerpf(1.0, f.b / m, 0.6), c.a)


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


## Particles that pass right by the eye become big blurry discs: fade them out up close.
static func _near_fade(mat: StandardMaterial3D, from: float, to: float) -> void:
	mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_DITHER if mat.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR else BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	mat.distance_fade_min_distance = from
	mat.distance_fade_max_distance = to


static func soft_dot(hard := 0.0) -> GradientTexture2D:
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	if hard > 0.0: g.add_point(hard, Color(1, 1, 1, 0.95))
	var t := GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 32; t.height = 32
	return t


## Mist and spray are lit (unshaded white is dimmer than the HDR daylight around it and read as grey
## smoke): per-vertex light, plus backlight so they glow when seen against the sun.
static func _lit_puff(mat: StandardMaterial3D) -> void:
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_PER_VERTEX
	mat.diffuse_mode = BaseMaterial3D.DIFFUSE_LAMBERT_WRAP
	mat.specular_mode = BaseMaterial3D.SPECULAR_DISABLED
	mat.disable_receive_shadows = true
	mat.backlight_enabled = true
	mat.backlight = Color(0.7, 0.7, 0.7)


## A soft, lumpy puff (noise inside a radial falloff), for mist and spray.
static func puff_texture(s: int) -> ImageTexture:
	var n := FastNoiseLite.new()
	n.seed = 5 + s
	n.frequency = 0.03
	n.fractal_octaves = 2
	var R := 96
	var data := PackedByteArray()
	data.resize(R * R * 4)
	for y in R:
		for x in R:
			var dx := (x + 0.5) / R * 2.0 - 1.0
			var dy := (y + 0.5) / R * 2.0 - 1.0
			var r := sqrt(dx * dx + dy * dy)
			var a := clampf(1.0 - r, 0.0, 1.0)
			a = a * a * (3.0 - 2.0 * a)
			a *= clampf(0.75 + 0.5 * n.get_noise_2d(x, y), 0.0, 1.0)
			var i := (y * R + x) * 4
			data[i] = 255; data[i + 1] = 255; data[i + 2] = 255
			data[i + 3] = int(clampf(a, 0.0, 1.0) * 255.0)
	var img := Image.create_from_data(R, R, false, Image.FORMAT_RGBA8, data)
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)


func _motes(mat: StandardMaterial3D, quad: QuadMesh) -> void:
	_follow = true
	_p.amount = 120
	_p.lifetime = 9.0
	_p.preprocess = 9.0
	_ext = extent if extent != Vector3.ZERO else Vector3(3.5, 1.3, 3.5)
	quad.size = Vector2(0.03, 0.03)
	mat.albedo_texture = soft_dot(0.4)
	mat.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	_near_fade(mat, 0.4, 1.2)
	_ppm.color = Color(1.0, 0.88, 0.66, 1.0)
	_ppm.color_ramp = _ramp([[0.0, Color(1, 1, 1, 0)], [0.2, Color(1, 1, 1, 1)], [0.8, Color(1, 1, 1, 1)], [1.0, Color(1, 1, 1, 0)]])
	_ppm.scale_min = 0.6; _ppm.scale_max = 1.6
	_ppm.spread = 180.0
	_ppm.initial_velocity_min = 0.02; _ppm.initial_velocity_max = 0.08
	_ppm.turbulence_enabled = true
	_ppm.turbulence_noise_strength = 0.6
	_ppm.turbulence_noise_scale = 3.0
	_ppm.turbulence_noise_speed = Vector3(0.05, 0.03, 0.05)
	_ppm.turbulence_influence_min = 0.02; _ppm.turbulence_influence_max = 0.06
	_base_speed = 0.12
	_upwind = 0.0


func _fluff(mat: StandardMaterial3D, quad: QuadMesh) -> void:
	_follow = true
	_p.amount = 40
	_p.lifetime = 8.0
	_p.preprocess = 8.0
	_ext = extent if extent != Vector3.ZERO else Vector3(12.0, 2.5, 12.0)
	quad.size = Vector2(0.03, 0.03)
	mat.albedo_texture = soft_dot(0.35)
	_near_fade(mat, 0.6, 2.0)
	_ppm.color = Color(0.95, 0.94, 0.9, 0.85)
	_ppm.color_ramp = _ramp([[0.0, Color(1, 1, 1, 0)], [0.1, Color(1, 1, 1, 1)], [0.85, Color(1, 1, 1, 1)], [1.0, Color(1, 1, 1, 0)]])
	_ppm.scale_min = 0.6; _ppm.scale_max = 1.3
	_ppm.spread = 25.0
	_ppm.gravity = Vector3(0, 0.03, 0)
	_ppm.turbulence_enabled = true
	_ppm.turbulence_noise_strength = 1.0
	_ppm.turbulence_noise_scale = 4.0
	_ppm.turbulence_influence_min = 0.05; _ppm.turbulence_influence_max = 0.15
	_base_speed = 0.8
	_upwind = 8.0
	_gust_amount = Vector2(0.25, 1.0)


func _leaves(mat: StandardMaterial3D, quad: QuadMesh) -> void:
	_follow = true
	_p.amount = 30
	_p.lifetime = 7.0
	_p.preprocess = 7.0
	_ext = extent if extent != Vector3.ZERO else Vector3(12.0, 3.0, 12.0)
	quad.size = Vector2(0.075, 0.05)
	mat.albedo_texture = soft_dot(0.75)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_PER_PIXEL
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
	mat.alpha_scissor_threshold = 0.4
	_near_fade(mat, 0.5, 1.5)
	mat.roughness = 0.8
	mat.backlight_enabled = true
	mat.backlight = Color(0.4, 0.3, 0.1)
	_ppm.color = Color(1, 1, 1, 1)
	_ppm.color_initial_ramp = _ramp([[0.0, Color(0.42, 0.26, 0.1)], [0.35, Color(0.6, 0.38, 0.12)], [0.65, Color(0.55, 0.5, 0.2)], [1.0, Color(0.3, 0.38, 0.14)]])
	_ppm.scale_min = 0.7; _ppm.scale_max = 1.3
	_ppm.angle_min = -180.0; _ppm.angle_max = 180.0
	_ppm.angular_velocity_min = -220.0; _ppm.angular_velocity_max = 220.0
	_ppm.spread = 20.0
	_ppm.gravity = Vector3(0, -0.5, 0)
	_ppm.turbulence_enabled = true
	_ppm.turbulence_noise_strength = 1.5
	_ppm.turbulence_noise_scale = 3.0
	_ppm.turbulence_influence_min = 0.1; _ppm.turbulence_influence_max = 0.25
	_base_speed = 1.1
	_upwind = 9.0
	_gust_amount = Vector2(0.0, 1.0)


func _mist(mat: StandardMaterial3D, quad: QuadMesh) -> void:
	_p.amount = 18
	_p.lifetime = 40.0
	_p.preprocess = 40.0
	_ext = extent if extent != Vector3.ZERO else Vector3(18.0, 0.6, 18.0)
	quad.size = Vector2(16.0, 6.0)
	quad.center_offset = Vector3(0, 1.8, 0)
	mat.albedo_texture = puff_texture(seed)
	_lit_puff(mat)
	mat.proximity_fade_enabled = true
	mat.proximity_fade_distance = 2.5
	mat.distance_fade_mode = BaseMaterial3D.DISTANCE_FADE_PIXEL_ALPHA
	mat.distance_fade_min_distance = 3.0
	mat.distance_fade_max_distance = 12.0
	mat.billboard_keep_scale = true
	_ppm.color = Color(0.92, 0.94, 0.96, 0.5)
	_ppm.color_ramp = _ramp([[0.0, Color(1, 1, 1, 0)], [0.25, Color(1, 1, 1, 1)], [0.75, Color(1, 1, 1, 1)], [1.0, Color(1, 1, 1, 0)]])
	_ppm.scale_min = 0.7; _ppm.scale_max = 1.4
	_ppm.scale_curve = _curve([[0.0, 0.7], [1.0, 1.2]])
	_ppm.spread = 180.0
	_ppm.flatness = 1.0
	_ppm.initial_velocity_min = 0.05; _ppm.initial_velocity_max = 0.2
	_base_speed = 0.25
	_p.visibility_aabb = AABB(-_ext - Vector3(20, 2, 20), _ext * 2.0 + Vector3(40, 12, 40))


func _spray(mat: StandardMaterial3D, quad: QuadMesh) -> void:
	# continuous emitter switched on for a moment per wave (one_shot + restart() emitted nothing)
	_p.amount = 80
	_p.lifetime = 3.0
	_ext = extent if extent != Vector3.ZERO else Vector3(5.0, 0.2, 1.0)
	quad.size = Vector2(2.0, 2.0)
	mat.albedo_texture = puff_texture(seed + 3)
	_lit_puff(mat)
	# spray seen against the sun (a south-facing coast at noon) still went grey: a little glow of its own
	mat.backlight = Color(1, 1, 1)
	mat.emission_enabled = true
	mat.emission = Color(0.4, 0.42, 0.45)
	mat.proximity_fade_enabled = true
	mat.proximity_fade_distance = 0.8
	mat.billboard_keep_scale = true
	_ppm.color = Color(0.97, 0.98, 1.0, 0.9)
	_ppm.color_ramp = _ramp([[0.0, Color(1, 1, 1, 1)], [0.35, Color(1, 1, 1, 0.75)], [1.0, Color(1, 1, 1, 0)]])
	_ppm.scale_min = 0.5; _ppm.scale_max = 1.2
	_ppm.scale_curve = _curve([[0.0, 0.4], [0.4, 1.4], [1.0, 2.6]])
	_ppm.direction = Vector3(0, 1, 0)
	_ppm.spread = 22.0
	_ppm.initial_velocity_min = 3.0; _ppm.initial_velocity_max = 7.0
	_ppm.gravity = Vector3(0, -3.0, 0)
	_ppm.damping_min = 0.6; _ppm.damping_max = 1.2
	_base_speed = 0.0
	_p.visibility_aabb = AABB(-_ext - Vector3(6, 1, 6), _ext * 2.0 + Vector3(12, 14, 12))


func _place_follow() -> void:
	var cam := AmbientWind.camera_of(self)
	if cam == null: return
	var wind := AmbientWind.find(self)
	var d := wind.dir3() if wind else Vector3(sin(deg_to_rad(toward_deg)), 0, -cos(deg_to_rad(toward_deg)))
	var f := -cam.global_transform.basis.z
	f.y = 0.0
	# centre the box a little ahead of the eye and upwind, so what drifts past starts in view
	_p.global_position = cam.global_position + f.normalized() * (_ext.x * 0.35) - d * _upwind
	_p.visibility_aabb = AABB(-_ext - Vector3(15, 4, 15), _ext * 2.0 + Vector3(30, 8, 30))


func _update_wind(force := false) -> void:
	var wind := AmbientWind.find(self)
	var d := Vector3(sin(deg_to_rad(toward_deg)), 0, -cos(deg_to_rad(toward_deg)))
	var v := d * _base_speed
	var g := 0.5
	if wind:
		d = wind.dir3()
		g = wind.local_gust
		v = d * _base_speed * wind.strength * (0.5 + 1.0 * g) * (wind.speed / 4.0)
	if kind == "spray":
		_ppm.direction = (Vector3.UP + d * 0.25).normalized()
		return
	if kind != "motes" or force:
		if v.length() > 0.001:
			_ppm.direction = v.normalized()
			_ppm.initial_velocity_min = v.length() * 0.75
			_ppm.initial_velocity_max = v.length() * 1.25
	_p.amount_ratio = lerpf(_gust_amount.x, _gust_amount.y, g)


func _process(delta: float) -> void:
	if _p == null: return
	if _follow: _place_follow()
	_wind_t -= delta
	if _wind_t <= 0.0:
		_wind_t = 0.25
		_update_wind()
	if kind == "spray":
		_next_wave -= delta
		if _next_wave <= 0.0:
			_next_wave = period * _rng.randf_range(0.65, 1.35)
			_burst = 0.7
		_burst -= delta
		var on := _burst > 0.0
		if _p.emitting != on: _p.emitting = on
