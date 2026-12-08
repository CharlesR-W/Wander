@tool
class_name CloudSea
extends Node3D
## A sea of cumulus below the player, out to the horizon (floating-island places; docs/recipes/
## floating-isles.md "Cloud sea"). One opaque mesh that follows the camera, displaced into rounded
## billows in its shader (core/kit/isles/cloud_sea.gdshader): broad heaps, big and middle domes, small
## puffs per pixel. Opaque, so the void beneath can never show through and the cost is one draw
## (no overdraw); the softness comes from wrapped lighting, cool hollows, silver rims toward the sun
## and the look's fog, which the shader thickens toward the rim so the deck dissolves into the sky
## at the horizon with no seam.
##  - Put the node at the deck's height (its y is where the domes stand; heaps add +/- heap_height/2,
##    domes rise up to about billow_height + heap lift, gaps sink gap_depth). x/z don't matter: the
##    mesh is centred under whichever camera renders it.
##  - Lit by the scene's DirectionalLight3D (found automatically, as FarLand does, or `lit_by`):
##    its direction and colour (times `sun_tint`) follow time_drift and Weather transitions.
##  - Drifts with the place's wind: Weather.wind_vector() x `wind_scale` when the look has a wind
##    (the vista_* presets do), else `speed` m/s toward `wind_deg` (0 = toward -Z, clockwise from
##    above). Domes also swell and shrink slowly (`evolve`).
##  - Fog: reads the world's fog density every half second; `horizon_haze` is the extra fog optical
##    depth reached at the rim. With no fog the deck blends to `horizon_color` instead.
## Keep `radius` under ~3800 m (camera far plane 4000 m; the vista drift dome sits at 3900 m).

const SHADER := preload("res://core/kit/isles/cloud_sea.gdshader")
## Ring spacing (m): no finer than MIN_CELL (the player is always 30 m+ above the deck), about square
## cells (r x 2 pi / segments) in the middle, and coarser radially beyond KNEE m, where rings are
## below a pixel apart anyway. The shader mirrors this (spacing()) to fade octaves the grid can't carry.
const MIN_CELL := 1.0
const KNEE := 400.0

@export var radius := 3700.0:
	set(v): radius = v; _queue()
## Grid density: segments around each ring (192: ~40k vertices; 256 is finer near the camera).
@export_range(64, 512) var segments := 256:
	set(v): segments = v; _queue()
@export_group("Shape")
## Size (m) of the middle domes; big domes are 3.4x, small puffs 0.3x this.
@export var billow := 40.0:
	set(v): billow = v; _params()
## Height (m) of the domes on an average heap.
@export var billow_height := 30.0:
	set(v): billow_height = v; _params()
## Size (m) and relief (m) of the broad heaps the domes ride on.
@export var heap_size := 900.0:
	set(v): heap_size = v; _params()
@export var heap_height := 24.0:
	set(v): heap_height = v; _params()
## Share of the deck at full height. Below 1, lanes and holes sink `gap_depth` m into darker lower
## cloud (never through it: the deck is one sheet).
@export_range(0.0, 1.0) var coverage := 0.85:
	set(v): coverage = v; _params()
@export var gap_depth := 45.0:
	set(v): gap_depth = v; _params()
## Strength of the per-pixel small puffs and fine fluff (0 = smooth domes, cheaper).
@export_range(0.0, 2.0) var detail := 0.6:
	set(v): detail = v; _params()
## Domes shading the hollows behind them from the sun (0 = off: cheaper vertex shader).
@export_range(0.0, 1.0) var shadows := 1.0:
	set(v): shadows = v; _params()
@export_group("Colour")
## Sunlit cloud (times the sun's colour by `sun_tint`, times `energy`).
@export var lit_color := Color(1.0, 0.97, 0.93):
	set(v): lit_color = v; _params()
## Shaded sides (sky light) and the deep hollows and gaps.
@export var shadow_color := Color(0.33, 0.37, 0.54):
	set(v): shadow_color = v; _params()
@export var hollow_color := Color(0.28, 0.3, 0.42):
	set(v): hollow_color = v; _params()
@export var energy := 2.2:
	set(v): energy = v; _params()
@export_range(0.0, 1.0) var sun_tint := 0.5:
	set(v): sun_tint = v; _params()
## Light wrapping round the domes (0 = hard terminator, 1 = very soft).
@export_range(0.0, 1.5) var wrap := 0.45:
	set(v): wrap = v; _params()
## Brightening of the puffs' edges looking toward the sun, and the forward glow around it.
@export var silver := 1.2:
	set(v): silver = v; _params()
@export var glow := 0.35:
	set(v): glow = v; _params()
## Extra fog (optical depth) reached at the rim; the look's own fog colour does the blend.
@export var horizon_haze := 2.5:
	set(v): horizon_haze = v; _params()
## Degrees above the eye line the far rim rises (a far cloud bank; covers a photographed sky's grey
## horizon row). 0 = exactly to the eye line.
@export_range(0.0, 3.0) var rim_rise_deg := 0.6:
	set(v): rim_rise_deg = v; _params()
## Used only when the look has no fog.
@export var horizon_color := Color(0.78, 0.82, 0.9):
	set(v): horizon_color = v; _params()
@export_group("Motion")
@export var follow_weather := true
@export var wind_scale := 1.0
## m/s and direction (deg, 0 = toward -Z, clockwise from above) when no Weather wind is followed.
@export var speed := 2.0
@export var wind_deg := 60.0
## 0..1: how much each dome swells and shrinks (slowly, on its own phase).
@export_range(0.0, 0.4) var evolve := 0.12:
	set(v): evolve = v; _params()
@export_group("")
## The light to shade by; empty = the scene's first visible DirectionalLight3D (Weather's _Sun).
@export var lit_by: NodePath

var _mi: MeshInstance3D
var _mat: ShaderMaterial
var _queued := false
var _sun: DirectionalLight3D
var _sun_t := 0.0
var _env_t := 0.0
var _weather: Node
var _scroll := Vector2.ZERO   # doubles on the CPU; the shader gets floats
var _evo := 0.0


func _ready() -> void:
	_rebuild()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _rebuild() -> void:
	_queued = false
	if _mi == null:
		_mi = MeshInstance3D.new()
		_mi.name = "_Deck"
		_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		add_child(_mi)
		_mat = ShaderMaterial.new()
		_mat.shader = SHADER
	_mi.mesh = _build_mesh()
	_mi.material_override = _mat
	_params()


## Concentric rings, geometrically spaced so cells stay roughly square (spacing ~ r * 2 pi / segments).
func _build_mesh() -> ArrayMesh:
	var verts := PackedVector3Array()
	var idx := PackedInt32Array()
	var seg := segments
	var step := TAU / seg
	var radii: Array[float] = [0.0]
	var r := MIN_CELL
	while r < radius:
		radii.append(r)
		r += ring_step(r, step)
	radii.append(radius)
	verts.append(Vector3.ZERO)
	for i in range(1, radii.size()):
		for s in seg:
			var a := s * step
			verts.append(Vector3(sin(a) * radii[i], 0.0, cos(a) * radii[i]))
	# centre fan
	for s in seg:
		idx.append_array([0, 1 + (s + 1) % seg, 1 + s])
	for i in range(1, radii.size() - 1):
		var a0 := 1 + (i - 1) * seg
		var a1 := 1 + i * seg
		for s in seg:
			var s1 := (s + 1) % seg
			idx.append_array([a0 + s, a1 + s1, a1 + s, a0 + s, a0 + s1, a1 + s1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_INDEX] = idx
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	# the shader moves it under the camera: never cull it
	m.custom_aabb = AABB(Vector3(-1e5, -2e3, -1e5), Vector3(2e5, 4e3, 2e5))
	return m


static func ring_step(r: float, step: float) -> float:
	return maxf(r * step, MIN_CELL) * maxf(1.0, sqrt(r / KNEE))


func _params() -> void:
	if _mat == null: return
	var p := {
		"radius": radius, "segments": float(segments), "billow": billow, "billow_height": billow_height,
		"heap_size": heap_size, "heap_height": heap_height, "coverage": coverage, "gap_depth": gap_depth,
		"detail": detail, "shadows": shadows, "lit_color": lit_color, "shadow_color": shadow_color, "hollow_color": hollow_color,
		"energy": energy, "sun_tint": sun_tint, "wrap": wrap, "silver": silver, "glow": glow,
		"horizon_haze": horizon_haze, "rim_rise": tan(deg_to_rad(rim_rise_deg)), "horizon_color": horizon_color, "evolve": evolve,
	}
	for k in p: _mat.set_shader_parameter(k, p[k])
	_mat.set_shader_parameter("deck_y", global_position.y if is_inside_tree() else position.y)


func _process(delta: float) -> void:
	if _mat == null: return
	_mat.set_shader_parameter("deck_y", global_position.y)
	# the light
	_sun_t -= delta
	if _sun_t <= 0.0 and not is_instance_valid(_sun):
		_sun_t = 3.0
		_sun = get_node_or_null(lit_by) as DirectionalLight3D if not lit_by.is_empty() else null
		if _sun == null:
			var root: Node = get_tree().edited_scene_root if Engine.is_editor_hint() else get_tree().root
			if root:
				for n in root.find_children("*", "DirectionalLight3D", true, false):
					if n.get_world_3d() == get_world_3d() and n.is_visible_in_tree():
						_sun = n
						break
	if is_instance_valid(_sun) and _sun.is_visible_in_tree() and _sun.light_energy > 0.0:
		_mat.set_shader_parameter("sun_dir", _sun.global_basis.z.normalized())
		_mat.set_shader_parameter("sun_color", _sun.light_color)
	# the fog
	_env_t -= delta
	if _env_t <= 0.0:
		_env_t = 0.5
		var env: Environment = get_world_3d().environment if get_world_3d() else null
		var dens := 0.0
		if env and env.fog_enabled and env.fog_mode == Environment.FOG_MODE_EXPONENTIAL:
			dens = env.fog_density
		_mat.set_shader_parameter("fog_density", dens)
		if _weather == null and not Engine.is_editor_hint():
			_weather = get_tree().get_first_node_in_group("weather")
	# the wind
	var a := deg_to_rad(wind_deg)
	var w := Vector2(sin(a), -cos(a)) * speed
	if follow_weather and is_instance_valid(_weather) and _weather.has_method("wind_vector"):
		var wv: Vector3 = _weather.wind_vector()
		if Vector2(wv.x, wv.z).length() > 0.05:
			w = Vector2(wv.x, wv.z) * wind_scale
	if not Engine.is_editor_hint():
		_scroll += w * delta
		_evo = fmod(_evo + delta, 36000.0)
	_mat.set_shader_parameter("scroll", _scroll)
	_mat.set_shader_parameter("evo_time", _evo)
