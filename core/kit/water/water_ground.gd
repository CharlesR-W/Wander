class_name WaterGround
extends RefCounted
## Ground queries for the water kit (docs/recipes/water.md). Reads the place's Terrain / Snowfield only
## through its public `height_at(x, z)` and exported `size` / `cell`, never its internals.
##  - `h(x, z)`: world height of the ground *as it is drawn*: inside the walkable square it interpolates
##    the Terrain's own mesh grid (same cell lines, same diagonal), so a flat water surface meets the
##    drawn ground exactly where the water's per-vertex depth reaches 0, and a depth fade there leaves
##    no line. Outside it, height_at() (the skirt is coarser; keep water inside the walkable square).
##  - `skyline(at, level)`: elevation angle of the terrain skyline on 16 bearings, for the fake reflection
##    of the surrounding land (water_common.gdshaderinc).
##  - `colors(node)`: land colours for that reflection, from the environment's fog (the haze hue).
## Without a terrain everything still works: h() returns `fallback` and the skyline is flat.

var terrain: Node3D = null
var fallback := 0.0
var _origin := Vector3.ZERO
var _step := 1.0
var _n := 0
var _half := 0.0
var _cache := {}


static func find(from: Node, path: NodePath = NodePath()) -> WaterGround:
	var g := WaterGround.new()
	var t: Node3D = null
	if not path.is_empty() and from.has_node(path):
		t = from.get_node(path) as Node3D
	if t == null and from.is_inside_tree():
		for n in from.get_tree().get_nodes_in_group("snowfield"):
			if n.has_method("height_at") and (n as Node3D).is_visible_in_tree():
				t = n; break
	if t:
		g.terrain = t
		g._origin = t.global_position
		var size: float = float(t.get("size"))
		var cell: float = float(t.get("cell"))
		g._half = size * 0.5
		g._n = maxi(1, ceili(g._half / maxf(cell, 0.25)))
		g._step = g._half / g._n
	return g


func ok() -> bool:
	return terrain != null


## Grid step (m) of the drawn ground inside the walkable square, and whether a world point is inside it.
func step() -> float:
	return _step if terrain else 1.0


func grid_origin() -> Vector2:
	return Vector2(_origin.x, _origin.z)


func inside(x: float, z: float) -> bool:
	return terrain != null and absf(x - _origin.x) < _half - _step and absf(z - _origin.z) < _half - _step


## Raw terrain height (world y) at world x, z: the height map + relief, not the drawn triangles.
func raw(x: float, z: float) -> float:
	if terrain == null: return fallback
	return _origin.y + float(terrain.call("height_at", x - _origin.x, z - _origin.z))


func _vert(i: int, j: int) -> float:
	var k := Vector2i(i, j)
	if _cache.has(k): return _cache[k]
	var v := float(terrain.call("height_at", i * _step, j * _step))
	_cache[k] = v
	return v


## World height of the drawn ground at world x, z (see header).
func h(x: float, z: float) -> float:
	if terrain == null: return fallback
	var lx := x - _origin.x
	var lz := z - _origin.z
	if absf(lx) >= _half or absf(lz) >= _half:
		return raw(x, z)
	var fx := lx / _step
	var fz := lz / _step
	var i := floori(fx); var j := floori(fz)
	var u := fx - i; var v := fz - j
	var h00 := _vert(i, j); var h10 := _vert(i + 1, j)
	var h11 := _vert(i + 1, j + 1); var h01 := _vert(i, j + 1)
	# Snowfield quads are [00, 10, 11] + [00, 11, 01]
	var y := (h00 + u * (h10 - h00) + v * (h11 - h10)) if u >= v else (h00 + v * (h01 - h00) + u * (h11 - h01))
	return _origin.y + y


## Sea level (world y) if the terrain has a sea, else -INF.
func sea_level() -> float:
	if terrain and terrain.get("water"):
		return _origin.y + float(terrain.get("water_level"))
	return -INF


func ground_below_sea(p: Vector2) -> bool:
	var sl := sea_level()
	return sl > -INF and raw(p.x, p.y) < sl


## Skyline elevation (radians) seen from `at` (world) on 16 bearings (0 = toward -Z, clockwise from
## above), never below `min_deg`: FarLand ranges and the haze beyond the map are not in the heights.
func skyline(at: Vector3, min_deg := 3.0, reach := 1200.0) -> PackedFloat32Array:
	var out := PackedFloat32Array()
	out.resize(16)
	var lo := deg_to_rad(min_deg)
	for b in 16:
		var a := TAU * b / 16.0
		var dir := Vector2(sin(a), -cos(a))
		var best := lo
		var d := 6.0
		while d < reach:
			var y := raw(at.x + dir.x * d, at.z + dir.y * d)
			best = maxf(best, atan2(y - at.y, d))
			d *= 1.12
		out[b] = best
	return out


const SEA := "res://core/look/water.tres"


## A material on `shader` with the sea's normal maps and colour (core/look/water.tres), the land
## reflection set up for a body of water at `at` (world, at its surface), and `extra` parameters.
static func material(shader: Shader, from: Node3D, ground: WaterGround, at: Vector3, extra: Dictionary) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = shader
	var sea := load(SEA) as ShaderMaterial
	if sea:
		for p in ["n1", "n2"]:
			m.set_shader_parameter(p, sea.get_shader_parameter(p))
		var c: Variant = sea.get_shader_parameter("color")
		if c != null: m.set_shader_parameter("deep_color", c)
	m.set_shader_parameter("skyline", ground.skyline(at))
	var lc := colors(from)
	m.set_shader_parameter("land_near", lc[0])
	m.set_shader_parameter("land_far", lc[1])
	for k in extra:
		m.set_shader_parameter(k, extra[k])
	return m


## Land colours for the reflection: (near shore, far ridges under the skyline), from the look's fog.
static func colors(from: Node3D) -> Array[Color]:
	var fog := Color(0.6, 0.62, 0.64)
	var env: Environment = from.get_world_3d().environment if from.get_world_3d() else null
	if env == null:
		var we := from.get_tree().get_first_node_in_group("weather") if from.is_inside_tree() else null
		if we and we.get("environment") is Environment: env = we.get("environment")
	if env and env.fog_enabled:
		fog = env.fog_light_color * env.fog_light_energy
	var near := Color(fog.r * 0.28, fog.g * 0.31, fog.b * 0.25)
	var far := Color(fog.r * 0.62, fog.g * 0.64, fog.b * 0.64)
	return [near, far]
