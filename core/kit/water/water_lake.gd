class_name WaterLake
extends Node3D
## A lake, tarn or pool at any height (docs/recipes/water.md). The node's position is a point on the
## water: its y is the water level. Two ways to give the outline:
##  - basin fill (default, `polygon` empty): every ground cell connected to the node whose ground lies
##    more than `sill` below the level (flood fill over the terrain, up to `max_radius` m). Put the node
##    over the deepest part of a hollow. An outlet stream whose bed at the lip is less than `sill` below
##    the level stops the fill there (water spills over a shallow lip; make the landform's outlet sill so).
##  - `polygon`: local XZ outline. With a terrain the depth still comes from the ground; without one the
##    pool is `depth` m deep in the middle and shallows over 3 m at the edge.
## The surface is a grid on the Terrain's own mesh lines with the water depth per vertex, drawn by
## lake.gdshader: shallow water shows the bed, the shore fades to nothing at depth 0 (no hard line),
## ripples drift downwind and AmbientWind gusts cross it as darker patches, the land around is
## reflected below the skyline. One alpha-blended draw, no collision.
## Wading: the bed is the terrain, so shallow water is walkable. Cells deeper than `wade_depth` get
## invisible walls along their edge (like Terrain `wade_walls`), so the player wades in to about knee or
## thigh depth and stops; the eye never goes under. `wade_depth` <= 0: no walls (the terrain must keep
## people out).
## Sound: adds assets/shared/prefabs/ambient/sound_lake.tscn at the lake's centre with its radius, so the
## Soundscape's lake layer fades in near the shore (`sound` = false to leave it out).
## Builds once, deferred, after the Terrain. Don't rotate or scale the node.

## Local XZ outline; empty = fill the basin under the node.
@export var polygon := PackedVector2Array()
## Fill: never further than this from the node (m); reaching it prints a warning (level above the rim?).
@export var max_radius := 160.0
## Fill: ground must lie this far below the level to count as water (and to carry the fill on).
@export var sill := 0.12
## Grid step without a terrain (with one, the terrain's own mesh grid is used).
@export var cell := 1.0
## Polygon without a terrain: depth in the middle (m).
@export var depth := 1.5
## Deeper water is walled off; <= 0 = no walls.
@export var wade_depth := 0.8
@export var sound := true
## The Terrain / Snowfield; empty = the first in the scene.
@export var terrain: NodePath
@export_group("Look")
@export var shallow_color := Color(0.12, 0.105, 0.07)
@export var deep_color := Color(0.025, 0.045, 0.05)
## m of depth over which the shore fades in.
@export var edge_fade := 0.22
## m of depth over which the bed gives way to the deep colour (peaty tarn ~1, clear lake ~3).
@export var clarity := 1.4
## Ripple normal strength in a lull / extra in a gust.
@export var ripple := 0.22
@export var gust_ripple := 0.5
## 0 = mirror the sky everywhere (open water with no land round it).
@export var land_reflect := 1.0
@export_group("")

const SHADER := preload("res://core/kit/water/lake.gdshader")
const SOUND := "res://assets/shared/prefabs/ambient/sound_lake.tscn"

var area := 0.0          # m2 of water
var centroid := Vector3.ZERO
var radius := 0.0        # of a circle with the same area
var _wet := {}           # Vector2i cell -> true
var _o := Vector2.ZERO   # grid origin, world XZ
var _s := 1.0
var _g: WaterGround
var _built := false


func _ready() -> void:
	if Engine.is_editor_hint(): return
	add_to_group("water_lake")
	build.call_deferred()


func level() -> float:
	return global_position.y


## Is a world point over this lake's water (any depth)?
func contains(p: Vector3) -> bool:
	build()
	return _wet.has(Vector2i(floori((p.x - _o.x) / _s), floori((p.z - _o.y) / _s)))


func _cell_center(c: Vector2i) -> Vector2:
	return _o + (Vector2(c) + Vector2(0.5, 0.5)) * _s


## Signed distance (m) to the polygon's edge, positive inside.
func _poly_sdist(wx: float, wz: float) -> float:
	var l := Vector2(wx - global_position.x, wz - global_position.z)
	var d := INF
	for i in polygon.size():
		var a := polygon[i]
		var b := polygon[(i + 1) % polygon.size()]
		d = minf(d, l.distance_to(Geometry2D.get_closest_point_to_segment(l, a, b)))
	return d if Geometry2D.is_point_in_polygon(l, polygon) else -d


## Water depth (m) at a world x, z: level minus the drawn ground; a polygon also shallows to 0 at its
## edge (or, without a terrain, is `depth` deep in the middle).
func depth_at(wx: float, wz: float) -> float:
	if polygon.size() >= 3:
		var sd := _poly_sdist(wx, wz)
		if _g.ok(): return minf(level() - _g.h(wx, wz), sd * 0.5)
		return depth * smoothstep(0.0, 3.0, sd) if sd > 0.0 else sd
	return level() - _g.h(wx, wz)


func build() -> void:
	if _built: return
	_built = true
	_g = WaterGround.find(self, terrain)
	var lvl := level()
	if _g.ok():
		_s = _g.step()
		_o = _g.grid_origin()
	else:
		_s = cell
		_o = Vector2(global_position.x, global_position.z)
	# ---- which cells hold water
	if polygon.size() >= 3:
		var lo := Vector2(INF, INF)
		var hi := -lo
		for p in polygon:
			lo = lo.min(p); hi = hi.max(p)
		var gp := Vector2(global_position.x, global_position.z)
		var i0 := floori((gp.x + lo.x - _o.x) / _s) - 1
		var i1 := floori((gp.x + hi.x - _o.x) / _s) + 1
		var j0 := floori((gp.y + lo.y - _o.y) / _s) - 1
		var j1 := floori((gp.y + hi.y - _o.y) / _s) + 1
		for j in range(j0, j1 + 1):
			for i in range(i0, i1 + 1):
				var c := Vector2i(i, j)
				var w := _cell_center(c)
				if depth_at(w.x, w.y) > minf(sill, 0.05):
					_wet[c] = true
	elif not _g.ok():
		push_warning("WaterLake %s: no terrain to fill; give it a polygon" % name)
		return
	else:
		var start := Vector2i(floori((global_position.x - _o.x) / _s), floori((global_position.z - _o.y) / _s))
		var w0 := _cell_center(start)
		if depth_at(w0.x, w0.y) <= sill:
			push_warning("WaterLake %s: the ground under the node is above the level - %.2f m; no water" % [name, sill])
			return
		var lim := int(ceil(max_radius / _s))
		var todo: Array[Vector2i] = [start]
		_wet[start] = true
		var hit_edge := false
		while not todo.is_empty():
			var c: Vector2i = todo.pop_back()
			for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
				var n: Vector2i = c + d
				if _wet.has(n): continue
				if absi(n.x - start.x) > lim or absi(n.y - start.y) > lim:
					hit_edge = true; continue
				var w := _cell_center(n)
				if depth_at(w.x, w.y) > sill:
					_wet[n] = true
					todo.append(n)
		if hit_edge:
			push_warning("WaterLake %s: the fill reached max_radius %.0f m: is the level %.2f above the basin's rim?" % [name, max_radius, lvl])
	if _wet.is_empty(): return
	# ---- surface: the wet cells and a ring round them, depth per vertex (negative under the bank)
	var cells := {}
	for c: Vector2i in _wet:
		for dj in range(-1, 2):
			for di in range(-1, 2):
				cells[c + Vector2i(di, dj)] = true
	var verts := PackedVector3Array()
	var uv2 := PackedVector2Array()
	var idx := PackedInt32Array()
	var vmap := {}
	var sum := Vector2.ZERO
	for c: Vector2i in cells:
		var q := [c, c + Vector2i(1, 0), c + Vector2i(1, 1), c + Vector2i(0, 1)]
		var ids: Array[int] = []
		var deepest := -INF
		for v: Vector2i in q:
			if not vmap.has(v):
				var w := _o + Vector2(v) * _s
				var d := depth_at(w.x, w.y)
				vmap[v] = verts.size()
				verts.append(to_local(Vector3(w.x, lvl, w.y)))
				uv2.append(Vector2(d, 0.0))
			ids.append(vmap[v])
			deepest = maxf(deepest, uv2[vmap[v]].x)
		if deepest < -0.4: continue   # all under the bank
		idx.append_array(PackedInt32Array([ids[0], ids[1], ids[2], ids[0], ids[2], ids[3]]))
	for c: Vector2i in _wet:
		sum += _cell_center(c)
	area = _wet.size() * _s * _s
	radius = sqrt(area / PI)
	var cen := sum / _wet.size()
	centroid = Vector3(cen.x, lvl, cen.y)
	var norms := PackedVector3Array()
	norms.resize(verts.size())
	norms.fill(Vector3.UP)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mi := MeshInstance3D.new()
	mi.name = "_Surface"
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.material_override = WaterGround.material(SHADER, self, _g, centroid, {
		"shallow_color": shallow_color, "deep_color": deep_color, "edge_fade": edge_fade, "clarity": clarity,
		"ripple": ripple, "gust_ripple": gust_ripple, "land_reflect": land_reflect})
	add_child(mi)
	if wade_depth > 0.0 and _g.ok():
		_wade_walls(lvl)
	if OS.get_environment("WANDER_WATER_DEBUG") != "":
		print("WaterLake %s: level %.2f, %d cells of %.1f m, %.0f m2 (r %.1f m), centre %s, %d triangles" % [
			name, lvl, _wet.size(), _s, area, radius, centroid, idx.size() / 3])
	if sound:
		var s := (load(SOUND) as PackedScene).instantiate() as Node3D
		s.name = "_Sound"
		s.set_meta("radius", radius)
		add_child(s)
		s.global_position = centroid


## Invisible walls on the 1 m cells where the water first gets deeper than `wade_depth` (the terrain's
## collision is a 1 m height map, so these are sampled the same way).
func _wade_walls(lvl: float) -> void:
	var lo := Vector2(INF, INF)
	var hi := -lo
	for c: Vector2i in _wet:
		var w := _cell_center(c)
		lo = lo.min(w); hi = hi.max(w)
	lo = (lo - Vector2(_s + 1, _s + 1)).floor()
	hi = (hi + Vector2(_s + 1, _s + 1)).ceil()
	var nx := int(hi.x - lo.x)
	var nz := int(hi.y - lo.y)
	var deep := PackedByteArray()
	deep.resize(nx * nz)
	var gh := PackedFloat32Array()
	gh.resize(nx * nz)
	for j in nz:
		for i in nx:
			var x := lo.x + i + 0.5
			var z := lo.y + j + 0.5
			var g := _g.raw(x, z)
			gh[j * nx + i] = g
			deep[j * nx + i] = 1 if (lvl - g > wade_depth and contains(Vector3(x, 0, z))) else 0
	var body := StaticBody3D.new()
	body.name = "_WadeWalls"
	var n := 0
	for j in range(1, nz - 1):
		for i in range(1, nx - 1):
			var k := j * nx + i
			if deep[k] == 0: continue
			if deep[k + 1] and deep[k - 1] and deep[k + nx] and deep[k - nx]: continue
			var bottom := gh[k] - 0.5
			var top := lvl + 0.4
			var cs := CollisionShape3D.new()
			var b := BoxShape3D.new()
			b.size = Vector3(1.0, top - bottom, 1.0)
			cs.shape = b
			body.add_child(cs)
			cs.position = to_local(Vector3(lo.x + i + 0.5, (top + bottom) * 0.5, lo.y + j + 0.5))
			n += 1
	if n > 0:
		add_child(body)
	else:
		body.free()
