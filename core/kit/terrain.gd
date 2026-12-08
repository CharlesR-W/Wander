@tool
class_name Terrain
extends Snowfield
## Outdoor ground for quick levels (docs/fast-levels/OUTDOORS.md): Snowfield's rolling walkable square
## + 1 m collision heightmap + visual skirt to the horizon, with:
##  - `shape` "field" (rolling ground into the fog; `rim` raises hills beyond the walkable square, an
##    enclosing valley edge) or "island" (land inside `island_radius`, a beach band `shore` m wide,
##    sea floor `sea_depth` below the water beyond; the outline is warped by noise).
##  - `pads`: AABBs (local; only position.x/z, size.x/z and position.y are used): the ground is held at
##    position.y inside each rect and blends back over `pad_falloff` m. `wander scaffold` writes them
##    from the modules' Ground* contacts (or their footprints), so ground meets every module and
##    modules at other heights get a rise under them.
##  - `water`: a flat sea plane at `water_level` to the horizon (render-only, like the skirt, so `walk`
##    never walks on it; `water_material`, default core/look/water.tres). With water, `wade_walls`
##    puts invisible walls (top `water_level` + 0.4) along the 1 m cells where the ground first drops
##    below the water, so the player can't walk into the sea; a jetty deck above that height passes over
##    them (give a jetty its own side colliders).
##  - `edge_walls`: invisible 3 m walls along the walkable square's edge (field shape; the skirt
##    beyond has no collision).
##  - `shape` "map": heights from a height map (`height_map`, a .r16 written by `wander landform`, see
##    tools/wander/landform.py; its .json sidecar gives size, height range and the paint map),
##    centred on this node, bilinear, plus Snowfield's `relief` / `swell` noise on top (keep swell 0
##    and relief <= 0.2, or the carved paths get bumps; far_relief 0: the map has the far land).
##    Beyond the map the edge value continues and sinks to the horizon. Paths and rock painted by
##    landform (paint.rg8) reach terrain.gdshader as `paint_map`. For 300-500 m landscapes use
##    `cell` 2 (the walkable mesh; collision stays 1 m) and `chunk` 64. docs/fast-levels/LANDSCAPES.md.
## The material gets `water_level` (shader parameter) if it has one: core/look/terrain.gdshader lays
## sand below `water_level + beach`, rock on slopes and grass elsewhere. Snowfield's own behaviour
## and defaults are unchanged (relief, swell, far_relief, flat_areas, holes, footstep, material).

@export_enum("field", "island", "map") var shape := "field":
	set(v): shape = v; _queue()
@export var island_radius := 40.0:
	set(v): island_radius = v; _queue()
@export var shore := 14.0:
	set(v): shore = v; _queue()
@export var sea_depth := 4.0:
	set(v): sea_depth = v; _queue()
## Metres of noise in the island outline.
@export var coast_noise := 9.0:
	set(v): coast_noise = v; _queue()
## Shape "map": the .r16 height map (sidecar .json beside it). See header.
@export_file("*.r16") var height_map := "":
	set(v): height_map = v; _map_px = 0; _queue()
## Shape "map": the ground shader drops its normal maps between ground_lod / 2 and ground_lod metres and
## reads only the far rock beyond 160 m (terrain.gdshader `lod_dist`): most of a long view's pixels are
## far, and the normal maps are read twice (depth pre-pass and colour). 0 = full detail everywhere.
@export var ground_lod := 70.0:
	set(v): ground_lod = v; _queue()
## Shape "map": sample the rock layer triplanar where it shows (terrain.gdshader `rock_triplanar`), so
## steep cliffs are not smeared.
@export var rock_triplanar := true:
	set(v): rock_triplanar = v; _queue()
@export var pads: Array[AABB] = []:
	set(v): pads = v; _pad_cells = {}; _queue()
@export var pad_falloff := 6.0:
	set(v): pad_falloff = v; _pad_cells = {}; _queue()
## Hills beyond the walkable square (field shape), metres.
@export var rim := 0.0:
	set(v): rim = v; _queue()
@export var water := false:
	set(v): water = v; _queue()
@export var water_level := -0.6:
	set(v): water_level = v; _queue()
@export var water_material: Material:
	set(v): water_material = v; _queue()
@export var wade_walls := true:
	set(v): wade_walls = v; _queue()
@export var edge_walls := false:
	set(v): edge_walls = v; _queue()
## Painted ground (terrain.gdshader): Rect2s in local XZ forced to the material's second layer
## (sand / worn earth / gravel, `patches_b`) or third layer (rock / gravel, `patches_c`), soft-edged.
## Up to 16 each. A path, a yard apron or a beach can differ from the grass this way.
@export var patches_b: Array[Rect2] = []:
	set(v): patches_b = v; _queue()
@export var patches_c: Array[Rect2] = []:
	set(v): patches_c = v; _queue()
@export_group("Scatter")
## Rects (AABB, local XZ) kept clear of grass and rocks: the scaffold writes every module's bounds.
@export var clear: Array[AABB] = []:
	set(v): clear = v; _queue()
## Grass clumps (alpha cards, one MultiMesh draw) over the walkable land, fading out by 45 m. With
## Snowfield `chunk` > 0, one MultiMesh per tile, drawn only within ~45 m + the tile (big squares).
## Shape "map" with an RGBA paint map: `grass` is the number of tries, each kept with the paint's
## cover density (A) there, so landform decides where cover is thick (path edges) or absent (paths).
@export var grass := 0:
	set(v): grass = v; _queue()
@export var grass_texture: Texture2D:
	set(v): grass_texture = v; _queue()
@export var grass_height := Vector2(0.45, 0.9):
	set(v): grass_height = v; _queue()
@export var grass_tint := Color(0.62, 0.74, 0.5):
	set(v): grass_tint = v; _queue()
## Several card textures (e.g. assets/shared/prefabs/nature/textures/moor_grass.png, heather_clump.png),
## picked at random, each card widened to its texture's aspect; empty = `grass_texture`.
@export var grass_textures: Array[Texture2D] = []:
	set(v): grass_textures = v; _queue()
## Card width / height (1 = square cards; 1.5-2 makes low, wide tufts that cover more ground per card).
@export var grass_width := 1.0:
	set(v): grass_width = v; _queue()
## Cards shrink away between these distances (m).
@export var grass_fade := Vector2(30.0, 45.0):
	set(v): grass_fade = v; _queue()
## 0..1: each card's fade distances are scaled by a random 1 - grass_thin .. 1, so the cover thins out
## gradually with distance instead of ending in a line (core/look/foliage.gdshader fade_jitter).
@export_range(0.0, 0.9) var grass_thin := 0.0:
	set(v): grass_thin = v; _queue()
## Shape "map" only. Cards on ground steeper than this (rise per metre) are not placed: on a cliff a card
## stands out from the face and reads as a dark shred hanging in the air.
@export var grass_max_slope := 0.85:
	set(v): grass_max_slope = v; _queue()
## Shape "map" only. Frame-time cap: about how many cards may be within `grass_fade.y` of the camera
## (card density x pi x fade_far^2). Over it, both fade distances shrink to fit and a warning says so.
## The cards are alpha-tested overdraw: 4-5k cost ~2-3 ms on the Intel GPU. 0 = no cap.
@export var grass_budget := 5000:
	set(v): grass_budget = v; _queue()
## Shape "map" only (needs an RGBA paint map). 0..1: beyond the cards' fade the ground shader takes the
## cards' average colour in proportion to the paint's cover density, so the far ground keeps the colour
## of its cover instead of turning into a bare plane where the cards end. 0 = off.
@export_range(0.0, 1.0) var grass_far := 0.6:
	set(v): grass_far = v; _queue()
## Boulders (assets/library/models/boulder_01, with box colliders): along the shore band on an
## island, in the outer half of the walkable square on a field. Auto-LOD keeps far ones cheap.
@export var rocks := 0:
	set(v): rocks = v; _queue()
@export var rock_scale := Vector2(0.6, 2.4):
	set(v): rock_scale = v; _queue()
## Grass keeps this far (m) from modules (`clear`, `pads`); raise it to leave the near field to `props`.
@export var grass_margin := 0.6:
	set(v): grass_margin = v; _queue()
## Real 3D plants and props (assets/shared/prefabs/outdoor/veg_*, prop_rock_*; any scene with
## `metadata/radius`) scattered near the modules: `props_count` of them, picked at random from
## `props`, `props_near` m at most from a module's edge, on dry land, not overlapping each other.
@export var props: Array[PackedScene] = []:
	set(v): props = v; _queue()
@export var props_count := 0:
	set(v): props_count = v; _queue()
@export var props_near := 5.0:
	set(v): props_near = v; _queue()
@export_group("")

const WATER_MAT := "res://core/look/water.tres"
const GRASS_TEX := "res://assets/shared/environments/art/grass_clump.png"
const ROCK := "res://assets/library/models/boulder_01/boulder_01.gltf"
const FOLIAGE := preload("res://core/look/foliage.gdshader")
var _nc := FastNoiseLite.new()
var _map := PackedFloat32Array()   # heights in metres, row = z
var _map_px := 0
var _map_size := 0.0
var _map_paint := ""
var _paint_img: Image
var _water_rid := RID()
var _water_mesh: PlaneMesh


func _setup_noise() -> void:
	super._setup_noise()
	_nc.seed = seed + 907
	_nc.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_nc.frequency = 1.0 / 30.0
	_nc.fractal_octaves = 2


## Reads `height_map` and its .json sidecar once (FORMAT_R16 -> RF in C++, not a GDScript loop).
func _load_map() -> void:
	if _map_px > 0 or height_map == "": return
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(height_map.get_basename() + ".json"))
	var bytes := FileAccess.get_file_as_bytes(height_map)
	if meta == null or bytes.is_empty():
		push_error("Terrain: cannot read height map %s (+ .json)" % height_map); return
	var n := int(meta["px"])
	if n < 2 or bytes.size() != n * n * 2:
		push_error("Terrain: %s is %d bytes, expected %d x %d x 2" % [height_map, bytes.size(), n, n]); return
	var img := Image.create_from_data(n, n, false, Image.FORMAT_R16, bytes)
	img.convert(Image.FORMAT_RF)
	var lo := float(meta["min"])
	var span := float(meta["max"]) - lo
	_map = img.get_data().to_float32_array()
	for i in _map.size():
		_map[i] = lo + _map[i] * span
	_map_px = n
	_map_size = float(meta["size_m"])
	_map_paint = height_map.get_base_dir().path_join(String(meta.get("paint", ""))) if meta.get("paint", "") != "" else ""
	_paint_img = null


func _map_height(x: float, z: float) -> float:
	var n := _map_px
	var res := _map_size / n
	var fx := clampf((x + _map_size * 0.5) / res - 0.5, 0.0, n - 1.001)
	var fz := clampf((z + _map_size * 0.5) / res - 0.5, 0.0, n - 1.001)
	var i := int(fx); var j := int(fz)
	var u := fx - i; var v := fz - j
	var k := j * n + i
	return lerpf(lerpf(_map[k], _map[k + 1], u), lerpf(_map[k + n], _map[k + n + 1], u), v)


func _sample(x: float, z: float) -> Vector2:
	var s := super._sample(x, z)
	var h := s.x
	var t := s.y
	if shape == "map" and _map_px > 0:
		h += _map_height(x, z)
	elif shape == "island":
		var r := sqrt(x * x + z * z) + _nc.get_noise_2d(x + noise_offset.x, z + noise_offset.y) * coast_noise
		var k := smoothstep(island_radius, island_radius + shore, r)
		# land keeps its relief; the beach slopes down through the water line to the sea floor
		h = lerpf(h, water_level - sea_depth, k * k * (3.0 - 2.0 * k))
		t *= 1.0 - k
	elif rim > 0.0:
		var cheb := maxf(absf(x), absf(z))
		h += rim * smoothstep(_half, _half + 90.0, cheb)
	if not pads.is_empty():
		var w := 0.0
		var py := 0.0
		for p: AABB in _pads_near(x, z):
			var d := _rect_dist(Rect2(p.position.x, p.position.z, p.size.x, p.size.z), x, z)
			var pw := 1.0 - smoothstep(0.0, maxf(pad_falloff, 0.01), d)
			if pw > w:
				w = pw; py = p.position.y
		if w > 0.0:
			h = lerpf(h, py, w)
			t *= 1.0 - w
	return Vector2(h, t)


const PAD_CELL := 64.0
var _pad_cells := {}   # Vector2i -> Array of pads within pad_falloff of that 64 m cell (in `pads` order); {} = rebuild


## The pads that can reach (x, z): `pads` bucketed into 64 m cells, so a landscape with landmark pads
## far apart does not test every pad at every one of its ~million samples.
func _pads_near(x: float, z: float) -> Array:
	if _pad_cells.is_empty():
		_pad_cells[Vector2i(1 << 30, 0)] = []   # built (even with no pads)
		for p in pads:
			var g := maxf(pad_falloff, 0.01)
			for j in range(floori((p.position.z - g) / PAD_CELL), floori((p.end.z + g) / PAD_CELL) + 1):
				for i in range(floori((p.position.x - g) / PAD_CELL), floori((p.end.x + g) / PAD_CELL) + 1):
					var k := Vector2i(i, j)
					if not _pad_cells.has(k): _pad_cells[k] = []
					_pad_cells[k].append(p)
	return _pad_cells.get(Vector2i(floori(x / PAD_CELL), floori(z / PAD_CELL)), [])


func _ground_material() -> Material:
	var m := super._ground_material()
	if m is ShaderMaterial and (m as ShaderMaterial).shader and (m as ShaderMaterial).shader.resource_path.ends_with("terrain.gdshader"):
		var sm := (m as ShaderMaterial).duplicate() as ShaderMaterial
		sm.set_shader_parameter("water_level", water_level if water else -1000.0)
		var o := global_position if is_inside_tree() else position
		for pair in [["patch_b", patches_b], ["patch_c", patches_c]]:
			var arr := PackedVector4Array()
			for r: Rect2 in pair[1]:
				if arr.size() < 16:
					arr.append(Vector4(r.position.x + o.x, r.position.y + o.z, r.end.x + o.x, r.end.y + o.z))
			sm.set_shader_parameter(pair[0] + "_n", arr.size())
			while arr.size() < 16: arr.append(Vector4.ZERO)
			sm.set_shader_parameter(pair[0], arr)
		if shape == "map":
			sm.set_shader_parameter("rock_triplanar", rock_triplanar)
			sm.set_shader_parameter("lod_dist", ground_lod)
			var pt := _paint_texture()
			if grass > 0 and grass_far > 0.0 and pt != null and _paint_image().get_format() == Image.FORMAT_RGBA8:
				var fade := _grass_fade_capped()
				sm.set_shader_parameter("cover_far", grass_far)
				sm.set_shader_parameter("cover_color", _cover_color())
				sm.set_shader_parameter("cover_fade", Vector2(fade.x * (1.0 - grass_thin * 0.5), fade.y))
			sm.set_shader_parameter("use_paint", pt != null)
			if pt:
				sm.set_shader_parameter("paint_map", pt)
				sm.set_shader_parameter("paint_rect", Vector4(o.x - _map_size * 0.5, o.z - _map_size * 0.5, _map_size, _map_size))
		return sm
	return m


## Ground normal (local) at local (x, z), from the heights `step` m apart: lets a placed piece (a cliff
## face, a rock) lean with the slope or face downhill (-normal.xz points down the slope).
func normal_at(x: float, z: float, step := 1.0) -> Vector3:
	var hx := height_at(x + step, z) - height_at(x - step, z)
	var hz := height_at(x, z + step) - height_at(x, z - step)
	return Vector3(-hx, 2.0 * step, -hz).normalized()


## The landform paint map as an Image: RG8 (path/worn, rock) or RGBA8 (+ B heather tint, A ground
## cover density). Loaded once per rebuild; null without one.
func _paint_image() -> Image:
	if _paint_img != null or _map_paint == "" or not FileAccess.file_exists(_map_paint): return _paint_img
	var b := FileAccess.get_file_as_bytes(_map_paint)
	var n2 := _map_px * _map_px
	if b.size() == n2 * 4:
		_paint_img = Image.create_from_data(_map_px, _map_px, false, Image.FORMAT_RGBA8, b)
	elif b.size() == n2 * 2:
		_paint_img = Image.create_from_data(_map_px, _map_px, false, Image.FORMAT_RG8, b)
	return _paint_img


func _paint_texture() -> Texture2D:
	var img := _paint_image()
	return ImageTexture.create_from_image(img) if img else null


## Paint map value at local (x, z) (nearest pixel), or Color(0, 0, 0, 1) off the map / without one.
func paint_at(x: float, z: float) -> Color:
	var img := _paint_image()
	if img == null: return Color(0, 0, 0, 1)
	var res := _map_size / _map_px
	var i := clampi(int((x + _map_size * 0.5) / res), 0, _map_px - 1)
	var j := clampi(int((z + _map_size * 0.5) / res), 0, _map_px - 1)
	var c := img.get_pixel(i, j)
	if img.get_format() == Image.FORMAT_RG8: c.a = 1.0
	return c


## May a scattered item of radius `r` stand at local (x, z)? No on a painted path (landform paths,
## checked at the centre and 8 points r + 0.8 m out), nor within r + 0.5 m of a landmark's `pads` or
## `clear` rect. NatureScatter asks this of its ground, so trees and rocks keep off paths and buildings.
func scatter_ok(x: float, z: float, r: float) -> bool:
	for c in clear + pads:
		if _rect_dist(Rect2(c.position.x, c.position.z, c.size.x, c.size.z), x, z) < r + 0.5: return false
	if _paint_image() == null: return true
	if paint_at(x, z).r > 0.25: return false
	var rr := r + 0.8
	for k in 8:
		var a := k * TAU / 8.0
		if paint_at(x + cos(a) * rr, z + sin(a) * rr).r > 0.25: return false
	return true


## grass_fade, shrunk (shape "map") so about `grass_budget` cards are within reach of the camera.
func _grass_fade_capped() -> Vector2:
	if shape != "map" or grass_budget <= 0 or grass <= 0: return grass_fade
	var est := float(grass) / (size * size) * PI * grass_fade.y * grass_fade.y
	if est <= grass_budget: return grass_fade
	return grass_fade * sqrt(grass_budget / est)


## The grass cards' mean colour (alpha-weighted, times grass_tint): the far ground's cover tint.
func _cover_color() -> Color:
	var texs: Array[Texture2D] = []
	for t in grass_textures:
		if t: texs.append(t)
	if texs.is_empty(): texs.append(grass_texture if grass_texture else load(GRASS_TEX))
	var acc := Vector3.ZERO
	var wsum := 0.0
	for t in texs:
		var img := t.get_image()
		if img == null: continue
		img = img.duplicate()
		if img.is_compressed() and img.decompress() != OK: continue
		img.resize(16, 16, Image.INTERPOLATE_BILINEAR)
		for j in 16:
			for i in 16:
				var c := img.get_pixel(i, j)
				acc += Vector3(c.r, c.g, c.b) * c.a
				wsum += c.a
	var m := acc / wsum if wsum > 0.0 else Vector3(0.35, 0.38, 0.25)
	return Color(m.x * grass_tint.r, m.y * grass_tint.g, m.z * grass_tint.b)


func _fine_extent() -> float:
	return skirt_fine if skirt_fine > 0.0 or shape != "map" else _map_size * 0.5


func _show_in_plan() -> bool:
	return plan_visible or shape == "map"


func _set_far_visible(on: bool) -> void:
	super._set_far_visible(on)
	if _water_rid.is_valid():
		RenderingServer.instance_set_visible(_water_rid, on and is_visible_in_tree())


func _setup_noise_and_map() -> void:
	if shape == "map": _load_map()


func _rebuild() -> void:
	_setup_noise_and_map()
	super._rebuild()
	_free_water()
	var body := StaticBody3D.new()
	body.set_meta("_snowfield", true)
	var n := 0
	if water and wade_walls:
		# cells whose centre is under water and that touch a cell above it: one wall box each
		# (heights sampled once per cell centre, then compared with the four neighbours)
		var half := floori(size * 0.5)
		var w := half * 2
		var top := water_level + 0.4
		var hs := PackedFloat32Array()
		hs.resize((w + 2) * (w + 2))
		for j in w + 2:
			for i in w + 2:
				hs[j * (w + 2) + i] = height_at(i - half - 1 + 0.5, j - half - 1 + 0.5)
		var wet := water_level - 0.05
		for j in range(1, w + 1):
			for i in range(1, w + 1):
				var k := j * (w + 2) + i
				var h := hs[k]
				if h >= wet: continue
				if hs[k + 1] < wet and hs[k - 1] < wet and hs[k + w + 2] < wet and hs[k - w - 2] < wet: continue
				var bottom := h - 0.5
				var cs := CollisionShape3D.new()
				var b := BoxShape3D.new()
				b.size = Vector3(1.0, top - bottom, 1.0)
				cs.shape = b
				cs.position = Vector3(i - half - 1 + 0.5, (top + bottom) * 0.5, j - half - 1 + 0.5)
				body.add_child(cs)
				n += 1
	if edge_walls:
		var hs := size * 0.5
		for e in [[Vector3(0, 0, -hs), Vector3(size, 6, 0.5)], [Vector3(0, 0, hs), Vector3(size, 6, 0.5)],
				[Vector3(-hs, 0, 0), Vector3(0.5, 6, size)], [Vector3(hs, 0, 0), Vector3(0.5, 6, size)]]:
			var cs := CollisionShape3D.new()
			var b := BoxShape3D.new()
			b.size = e[1]
			cs.shape = b
			cs.position = e[0]
			body.add_child(cs)
			n += 1
	if n > 0:
		add_child(body, false, Node.INTERNAL_MODE_FRONT)
	else:
		body.free()
	_scatter()
	if water:
		_water_mesh = PlaneMesh.new()
		_water_mesh.size = Vector2(horizon * 2.0, horizon * 2.0)
		_water_mesh.subdivide_width = 0
		_water_mesh.subdivide_depth = 0
		var wm: Material = water_material if water_material else load(WATER_MAT)
		_water_mesh.material = wm
		if is_inside_tree():
			_make_water_instance()


func _is_clear(x: float, z: float, margin: float) -> bool:
	for c in clear:
		if _rect_dist(Rect2(c.position.x, c.position.z, c.size.x, c.size.z), x, z) < margin: return false
	for p in pads:
		if _rect_dist(Rect2(p.position.x, p.position.z, p.size.x, p.size.z), x, z) < margin: return false
	return true


func _scatter() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed * 7919 + 13
	var half := size * 0.5 - 1.0
	var land_min := (water_level + 0.25) if water else -INF
	if grass > 0:
		var xs: Array[Transform3D] = []
		var tex_of: Array[int] = []
		var texs: Array[Texture2D] = []
		if not grass_textures.is_empty():
			for t in grass_textures:
				if t: texs.append(t)
		if texs.is_empty():
			texs.append(grass_texture if grass_texture else load(GRASS_TEX))
		var aspects: Array[float] = []
		for t in texs:   # cards are 1 x 1 m: widen them to the texture's shape (several textures only)
			aspects.append(float(t.get_width()) / t.get_height() if grass_textures.size() > 0 else 1.0)
		var is_map := shape == "map"
		var paint_cover := is_map and _paint_image() != null and _paint_image().get_format() == Image.FORMAT_RGBA8
		var fade := _grass_fade_capped()
		if is_map and fade != grass_fade:
			push_warning("Terrain %s: grass %d with grass_fade.y %.0f m puts ~%d cards near the camera (grass_budget %d): fading them at %.0f-%.0f m instead" % [
				name, grass, grass_fade.y, int(float(grass) / (size * size) * PI * grass_fade.y * grass_fade.y), grass_budget, fade.x, fade.y])
		var tries := grass * 4
		while xs.size() < grass and tries > 0:
			tries -= 1
			var x := rng.randf_range(-half, half)
			var z := rng.randf_range(-half, half)
			if paint_cover and rng.randf() > paint_at(x, z).a: continue   # landform cover density
			var h := height_at(x, z)
			if h < land_min or not _is_clear(x, z, grass_margin): continue
			if is_map and _map_px > 0:
				var gx := _map_height(x + 0.75, z) - _map_height(x - 0.75, z)
				var gz := _map_height(x, z + 0.75) - _map_height(x, z - 0.75)
				if gx * gx + gz * gz > 2.25 * grass_max_slope * grass_max_slope: continue
			var s := rng.randf_range(grass_height.x, grass_height.y)
			var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s * rng.randf_range(0.8, 1.3), s, s * rng.randf_range(0.8, 1.3)))
			var ti := rng.randi() % texs.size() if texs.size() > 1 else 0
			if aspects[ti] * grass_width != 1.0:
				b = b * Basis.from_scale(Vector3(aspects[ti] * grass_width, 1.0, aspects[ti] * grass_width))
			xs.append(Transform3D(b, Vector3(x, h - 0.03, z)))
			tex_of.append(ti)
		var cols: Array[Color] = []
		for i in xs.size():
			var v := rng.randf_range(0.8, 1.15)
			cols.append(Color(v * rng.randf_range(0.92, 1.05), v, v * rng.randf_range(0.85, 1.0)))
		# one MultiMesh, or with `chunk` one per tile, each drawn only near the camera
		var groups := {}
		for i in xs.size():
			var key := Vector3i(floori(xs[i].origin.x / chunk), floori(xs[i].origin.z / chunk), tex_of[i]) if chunk > 0.0 else Vector3i(0, 0, tex_of[i])
			if not groups.has(key): groups[key] = []
			groups[key].append(i)
		var mats: Array[ShaderMaterial] = []
		for t in texs:
			var mat := ShaderMaterial.new()
			mat.shader = FOLIAGE
			mat.set_shader_parameter("tex", t)
			mat.set_shader_parameter("tint", Vector3(grass_tint.r, grass_tint.g, grass_tint.b))
			mat.set_shader_parameter("fade_near", fade.x)
			mat.set_shader_parameter("fade_far", fade.y)
			mat.set_shader_parameter("fade_jitter", grass_thin)
			mat.set_shader_parameter("up_both_sides", shape == "map")   # no black back faces (foliage.gdshader)
			mats.append(mat)
		var cards := _cards_mesh()
		for key in groups:
			var mat := mats[key.z]
			var idx: Array = groups[key]
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.use_colors = true
			mm.mesh = cards
			mm.instance_count = idx.size()
			for k in idx.size():
				mm.set_instance_transform(k, xs[idx[k]])
				mm.set_instance_color(k, cols[idx[k]])
			var mi := MultiMeshInstance3D.new()
			mi.set_meta("_snowfield", true)
			mi.multimesh = mm
			mi.material_override = mat
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if chunk > 0.0:
				mi.visibility_range_end = fade.y + chunk * 0.75   # cards gone by fade far; tile centre to corner
			add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	if rocks > 0:
		var scene: PackedScene = load(ROCK)
		var body := StaticBody3D.new()
		body.set_meta("_snowfield", true)
		var placed := 0
		var tries := rocks * 20
		while placed < rocks and tries > 0:
			tries -= 1
			var x: float
			var z: float
			if shape == "island":
				var a := rng.randf() * TAU
				var r := island_radius + rng.randf_range(-3.0, shore * 0.55)
				x = cos(a) * r; z = sin(a) * r
			else:
				x = rng.randf_range(-half, half); z = rng.randf_range(-half, half)
				if maxf(absf(x), absf(z)) < half * 0.45: continue
			if absf(x) > half or absf(z) > half or not _is_clear(x, z, 3.0): continue
			var s := rng.randf_range(rock_scale.x, rock_scale.y)
			var r3 := scene.instantiate() as Node3D
			r3.set_meta("_snowfield", true)
			r3.transform = Transform3D(Basis(Vector3.UP, rng.randf() * TAU).rotated(Vector3.RIGHT, rng.randf_range(-0.2, 0.2)).scaled(Vector3.ONE * s),
				Vector3(x, height_at(x, z) - 0.25 * s, z))
			add_child(r3, false, Node.INTERNAL_MODE_FRONT)
			var cs := CollisionShape3D.new()
			var bx := BoxShape3D.new()
			bx.size = Vector3(1.1, 0.9, 1.6) * s
			cs.shape = bx
			cs.transform = Transform3D(r3.transform.basis.orthonormalized(), r3.transform * Vector3(-0.11, 0.43, -0.03))
			body.add_child(cs)
			placed += 1
		if placed > 0:
			add_child(body, false, Node.INTERNAL_MODE_FRONT)
		else:
			body.free()
	if props_count > 0 and not props.is_empty() and not (clear.is_empty() and pads.is_empty()):
		var near: Array[Rect2] = []
		for c in clear + pads:
			near.append(Rect2(c.position.x, c.position.z, c.size.x, c.size.z))
		var used: Array[Vector3] = []   # x, z, radius
		var tries := props_count * 30
		while used.size() < props_count and tries > 0:
			tries -= 1
			var scene: PackedScene = props[rng.randi() % props.size()]
			if scene == null: continue
			var base := near[rng.randi() % near.size()].grow(props_near)
			var x := rng.randf_range(base.position.x, base.end.x)
			var z := rng.randf_range(base.position.y, base.end.y)
			if absf(x) > half or absf(z) > half: continue
			var h := height_at(x, z)
			if h < land_min + 0.1: continue
			var n3 := scene.instantiate() as Node3D
			var rad: float = float(n3.get_meta("radius", 0.6))
			if not _is_clear(x, z, rad + 0.3) or absf(height_at(x + rad, z) - height_at(x - rad, z)) > rad * 0.7:
				n3.free(); continue
			var hit := false
			for u in used:
				if Vector2(u.x - x, u.y - z).length() < u.z + rad: hit = true; break
			if hit:
				n3.free(); continue
			var lo := minf(minf(height_at(x + rad, z), height_at(x - rad, z)), minf(height_at(x, z + rad), height_at(x, z - rad)))
			var s := rng.randf_range(0.85, 1.15)
			n3.set_meta("_snowfield", true)
			n3.transform = Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * s), Vector3(x, minf(h, lo) - 0.02, z))
			add_child(n3, false, Node.INTERNAL_MODE_FRONT)
			used.append(Vector3(x, z, rad * s))


## Two crossed unit cards (1 m wide, 1 m tall, base at y 0); UV.y = 0 at the top.
static func _cards_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 2:
		var d := Vector3(0.5, 0, 0) if k == 0 else Vector3(0, 0, 0.5)
		var p := [-d, d, d + Vector3.UP, -d + Vector3.UP]
		var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
		for i in [0, 2, 1, 0, 3, 2]:
			st.set_uv(uv[i]); st.set_normal(Vector3.UP); st.set_color(Color.WHITE)
			st.add_vertex(p[i])
	return st.commit()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE or what == NOTIFICATION_EXIT_TREE:
		_free_water()
	elif what == NOTIFICATION_ENTER_TREE and _water_mesh and not _water_rid.is_valid():
		_make_water_instance()
	elif what == NOTIFICATION_TRANSFORM_CHANGED and _water_rid.is_valid():
		RenderingServer.instance_set_transform(_water_rid, global_transform.translated_local(Vector3(0, water_level, 0)))
	elif what == NOTIFICATION_VISIBILITY_CHANGED and _water_rid.is_valid():
		RenderingServer.instance_set_visible(_water_rid, is_visible_in_tree())


func _make_water_instance() -> void:
	if _water_mesh == null: return
	_water_rid = RenderingServer.instance_create2(_water_mesh.get_rid(), get_world_3d().scenario)
	RenderingServer.instance_set_transform(_water_rid, global_transform.translated_local(Vector3(0, water_level, 0)))
	RenderingServer.instance_geometry_set_cast_shadows_setting(_water_rid, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	set_notify_transform(true)


func _free_water() -> void:
	if _water_rid.is_valid():
		RenderingServer.free_rid(_water_rid)
		_water_rid = RID()
