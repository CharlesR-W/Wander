extends SceneTree
## Regenerates core/look/*.tres. Run: godot --headless --path . --script tools/godot/make_looks.gd
## Presets are STARTING POINTS. A place should duplicate one into its folder and tune it.

func apply(env: Resource, props: Dictionary) -> void:
	for k in props:
		if not (k in env):
			push_error("unknown property " + k); quit(1)
		env.set(k, props[k])

func sky(top: Color, horizon: Color, ground: Color, energy := 1.0) -> Sky:
	var m := ProceduralSkyMaterial.new()
	m.sky_top_color = top; m.sky_horizon_color = horizon
	m.ground_horizon_color = horizon; m.ground_bottom_color = ground
	m.sky_energy_multiplier = energy
	var s := Sky.new(); s.sky_material = m
	return s

func _init() -> void:
	var common := {"tonemap_mode": Environment.TONE_MAPPER_AGX, "ssao_enabled": true, "ssao_radius": 1.2,
		"ssao_intensity": 1.6, "ssil_enabled": true, "glow_enabled": true, "glow_intensity": 0.6,
		"glow_bloom": 0.05, "glow_hdr_threshold": 1.2, "adjustment_enabled": true}
	var presets := {
		# A dim building at night: lights inside are the only story.
		"interior_night": {"background_mode": Environment.BG_COLOR, "background_color": Color(0.01, 0.012, 0.02),
			"ambient_light_source": Environment.AMBIENT_SOURCE_COLOR, "ambient_light_color": Color(0.35, 0.38, 0.45),
			"ambient_light_energy": 0.08, "volumetric_fog_enabled": true, "volumetric_fog_density": 0.012,
			"volumetric_fog_albedo": Color(0.9, 0.9, 0.95), "volumetric_fog_anisotropy": 0.4,
			"adjustment_contrast": 1.05, "adjustment_saturation": 0.9, "tonemap_exposure": 1.1},
		# Daylight through windows; soft and bright. Pair with Fixture(kind=window) + a sun.
		"interior_day": {"background_mode": Environment.BG_SKY, "sky": sky(Color(0.45, 0.6, 0.85), Color(0.8, 0.82, 0.85), Color(0.3, 0.28, 0.25)),
			"ambient_light_source": Environment.AMBIENT_SOURCE_SKY, "ambient_light_energy": 0.35, "ambient_light_sky_contribution": 1.0,
			"volumetric_fog_enabled": true, "volumetric_fog_density": 0.006, "volumetric_fog_anisotropy": 0.6,
			"adjustment_saturation": 0.95, "tonemap_exposure": 1.0},
		# Grey, soft, outdoor. Distances dissolve.
		"overcast": {"background_mode": Environment.BG_SKY, "sky": sky(Color(0.55, 0.58, 0.62), Color(0.72, 0.73, 0.74), Color(0.25, 0.25, 0.25)),
			"ambient_light_source": Environment.AMBIENT_SOURCE_SKY, "ambient_light_energy": 0.8,
			"fog_enabled": true, "fog_light_color": Color(0.7, 0.72, 0.74), "fog_density": 0.012, "fog_sky_affect": 0.6,
			"volumetric_fog_enabled": false, "adjustment_saturation": 0.8, "adjustment_contrast": 0.95},
		# Warm low sun, long shadows.
		"dusk": {"background_mode": Environment.BG_SKY, "sky": sky(Color(0.2, 0.25, 0.45), Color(0.95, 0.6, 0.4), Color(0.15, 0.1, 0.1)),
			"ambient_light_source": Environment.AMBIENT_SOURCE_SKY, "ambient_light_energy": 0.5,
			"volumetric_fog_enabled": true, "volumetric_fog_density": 0.008, "volumetric_fog_albedo": Color(1, 0.85, 0.75),
			"volumetric_fog_anisotropy": 0.7, "adjustment_saturation": 1.05},
		# Black, heavy fog, for impossible spaces.
		"void": {"background_mode": Environment.BG_COLOR, "background_color": Color(0.0, 0.0, 0.0),
			"ambient_light_source": Environment.AMBIENT_SOURCE_COLOR, "ambient_light_color": Color(0.3, 0.32, 0.36),
			"ambient_light_energy": 0.05, "volumetric_fog_enabled": true, "volumetric_fog_density": 0.04,
			"volumetric_fog_albedo": Color(0.6, 0.62, 0.66), "adjustment_saturation": 0.7},
	}
	for name in presets:
		var env := Environment.new()
		apply(env, common)
		apply(env, presets[name])
		var path := "res://core/look/%s.tres" % name
		var e := ResourceSaver.save(env, path)
		print(path, " ", "ok" if e == OK else "FAILED %d" % e)
	quit(0)
