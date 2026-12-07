extends Area3D
## Environment overrides for one space (e.g. the ice cavern): while the player is inside, chosen
## Environment properties of the place's WorldEnvironment are changed, and restored on exit. Use it to
## make an expensive effect cheaper where it doesn't pay (SSAO in a big bright ice cave) or to swap
## volumetric fog for cheap depth fog. Give it CollisionShape3D(s) with BoxShape3D covering the space.
## Don't overlap two EnvZones that override the same keys.
## overrides: {"<Environment property>": value, ...} plus these renderer-wide keys (restored from
##   ProjectSettings on exit): "ssao_quality" 0 very low .. 4 ultra, "ssao_half_size" bool,
##   "vfog_size" / "vfog_depth" int (volumetric fog froxel grid, project default here 96 / 96).
##   Example: {"ssao_enabled": false, "volumetric_fog_enabled": false, "fog_enabled": true,
##             "fog_density": 0.02, "fog_light_color": Color(0.8, 0.86, 0.92)}
## Quality levels still win: keys the current quality turned off (ssao, vfog, ssil, glow) are never
## turned back on by a zone. With a Weather node in the scene, Environment overrides go through it
## (Weather.push_env_override), so they hold over weather transitions and exit restores the current
## weather rather than a stale snapshot. Harness: shots/perf cameras inside the zone get the overrides too, so
## `wander perf` measures what the player sees.

@export var overrides: Dictionary = {}

const GATED := {"ssao_enabled": "ssao", "volumetric_fog_enabled": "vfog", "ssil_enabled": "ssil", "glow_enabled": "glow"}

var _saved := {}
var _inside := 0
var _harness_in := false

func _ready() -> void:
	body_entered.connect(func(b): if b.is_in_group("player"): _enter())
	body_exited.connect(func(b): if b.is_in_group("player"): _exit())
	set_process(Engine.is_editor_hint() == false and Harness.active)

func _env() -> Environment:
	var p := get_tree().current_scene
	if p == null: return null
	for we in p.find_children("*", "WorldEnvironment", true, false):
		if (we as WorldEnvironment).environment: return (we as WorldEnvironment).environment
	return null

func _enter() -> void:
	_inside += 1
	if _inside > 1: return
	var env := _env()
	var q: Dictionary = Wander.QUALITY.get(Wander.quality, Wander.QUALITY["medium"])
	var weather := get_tree().get_first_node_in_group("weather")
	if weather and weather.has_method("push_env_override"):
		var env_values := {}
		for k in overrides:
			match k:
				"ssao_quality", "ssao_half_size": _set_ssao(true)
				"vfog_size", "vfog_depth": _set_vfog(true)
				_:
					if GATED.has(k) and overrides[k] == true and not q[GATED[k]]: continue
					env_values[k] = overrides[k]
		weather.push_env_override(self, env_values)
		return
	for k in overrides:
		var v = overrides[k]
		match k:
			"ssao_quality", "ssao_half_size": _set_ssao(true)
			"vfog_size", "vfog_depth": _set_vfog(true)
			_:
				if env == null: continue
				if GATED.has(k) and v == true and not q[GATED[k]]: continue
				if not _saved.has(k): _saved[k] = env.get(k)
				env.set(k, v)

func _exit() -> void:
	_inside = maxi(_inside - 1, 0)
	if _inside > 0: return
	var env := _env()
	for k in overrides:
		match k:
			"ssao_quality", "ssao_half_size": _set_ssao(false)
			"vfog_size", "vfog_depth": _set_vfog(false)
	var weather := get_tree().get_first_node_in_group("weather")
	if weather and weather.has_method("pop_env_override"):
		weather.pop_env_override(self)
	if env:
		for k in _saved: env.set(k, _saved[k])
	_saved.clear()

## on = true applies this zone's values, false restores the project settings.
func _set_ssao(on: bool) -> void:
	var qual: int = ProjectSettings.get_setting("rendering/environment/ssao/quality", 2)
	var half: bool = ProjectSettings.get_setting("rendering/environment/ssao/half_size", true)
	if on:
		qual = int(overrides.get("ssao_quality", qual)); half = bool(overrides.get("ssao_half_size", half))
	RenderingServer.environment_set_ssao_quality(qual, half,
		ProjectSettings.get_setting("rendering/environment/ssao/adaptive_target", 0.5),
		ProjectSettings.get_setting("rendering/environment/ssao/blur_passes", 2),
		ProjectSettings.get_setting("rendering/environment/ssao/fadeout_from", 50.0),
		ProjectSettings.get_setting("rendering/environment/ssao/fadeout_to", 300.0))

func _set_vfog(on: bool) -> void:
	var size: int = ProjectSettings.get_setting("rendering/environment/volumetric_fog/volume_size", 64)
	var depth: int = ProjectSettings.get_setting("rendering/environment/volumetric_fog/volume_depth", 64)
	var weather := get_tree().get_first_node_in_group("weather")
	if weather and weather.get("vfog_grid") and weather.vfog_grid.x > 0:
		size = weather.vfog_grid.x; depth = weather.vfog_grid.y   # restore the Weather's grid, not the project's
	if on:
		size = int(overrides.get("vfog_size", size)); depth = int(overrides.get("vfog_depth", depth))
	RenderingServer.environment_set_volumetric_fog_volume_size(size, depth)

func _contains(p: Vector3) -> bool:
	for cs in find_children("*", "CollisionShape3D", false, false):
		var box := (cs as CollisionShape3D).shape as BoxShape3D
		if box == null: continue
		var lp: Vector3 = (cs as Node3D).global_transform.affine_inverse() * p
		if absf(lp.x) <= box.size.x / 2.0 and absf(lp.y) <= box.size.y / 2.0 and absf(lp.z) <= box.size.z / 2.0:
			return true
	return false

## Harness only: follow whichever 3D camera is rendering (shots camera or perf SubViewport camera).
func _process(_dt: float) -> void:
	var cam: Camera3D = null
	for c in get_tree().root.find_children("*", "Camera3D", true, false):
		var cc := c as Camera3D
		if cc.current and not cc.get_viewport().disable_3d:
			cam = cc
	if cam == null: return
	var inside := _contains(cam.global_position)
	if inside and not _harness_in:
		_harness_in = true; _enter()
		printerr("EnvZone %s: overrides on" % name)
	elif not inside and _harness_in:
		_harness_in = false; _exit()
		printerr("EnvZone %s: overrides off" % name)
