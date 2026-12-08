@tool
class_name Treeline
extends Node3D
## The world's edge as a wooded shore or hill line, built from three layers around this node's origin
## (a ring or an arc of `arc` degrees centred on `arc_center`, 0 = -Z, clockwise from above):
##  - bank (`bank = true`): a continuous landmass, `bank_height` m above `bank_base` (the water level
##    for a far shore), its crest rolling by `bank_relief` along the arc, sinking below the base on
##    both sides. Without it the layers stand on the first Terrain/Snowfield (`height_at`).
##  - bands: `bands` continuous ribbons of a horizontally tiling forest-edge texture (canopy with an
##    undergrowth strip at the bottom; `band_texture`, default art/forest_band.png), `band_height` m
##    tall, staggered in depth and sunk into the ground, so there are no gaps and no trunks show.
##  - cards: `count` single tree cards (12-tree atlas `texture`) rooted in the bank and taller than the
##    bands, breaking the skyline. `count = 0` and `bands = 0` with a tall bank = a bare hill line.
## One draw per layer, unshadowed; depth fog does most of the work, so keep it 50 m+ away.
## Islets: add more Treeline nodes with a small `arc` (10–20°) and a few cards.

@export var radius := 70.0:
	set(v): radius = v; _queue()
@export var depth := 20.0:
	set(v): depth = v; _queue()
@export_range(0.0, 360.0) var arc := 360.0:
	set(v): arc = v; _queue()
@export var arc_center := 0.0:
	set(v): arc_center = v; _queue()
@export var seed := 3:
	set(v): seed = v; _queue()
@export var tint := Color(0.72, 0.78, 0.74):
	set(v): tint = v; _queue()
@export_group("Bank")
@export var bank := false:
	set(v): bank = v; _queue()
@export var bank_base := -0.8:
	set(v): bank_base = v; _queue()
@export var bank_height := 3.0:
	set(v): bank_height = v; _queue()
## Metres the crest rises and falls along the arc (long rolling hills).
@export var bank_relief := 2.5:
	set(v): bank_relief = v; _queue()
## Metres over which an arc's ends slope down into the water (and its trees shrink).
@export var taper_m := 25.0:
	set(v): taper_m = v; _queue()
@export var bank_color := Color(0.16, 0.19, 0.15):
	set(v): bank_color = v; _queue()
@export_group("Bands")
@export var bands := 2:
	set(v): bands = v; _queue()
@export var band_height := 13.0:
	set(v): band_height = v; _queue()
@export var band_texture: Texture2D:
	set(v): band_texture = v; _queue()
## Width / height of one tile of the band texture.
@export var band_aspect := 3.0:
	set(v): band_aspect = v; _queue()
## A low heath/scrub ribbon (art/scrub_band.png) at the front of the bank, this tall; 0 = none.
@export var scrub_height := 0.0:
	set(v): scrub_height = v; _queue()
@export_group("Cards")
@export var count := 80:
	set(v): count = v; _queue()
@export var height := Vector2(13.0, 20.0):
	set(v): height = v; _queue()
@export var texture: Texture2D:
	set(v): texture = v; _queue()
@export var columns := 12:
	set(v): columns = v; _queue()
## Width / height of one atlas cell.
@export var aspect := 0.42:
	set(v): aspect = v; _queue()
@export_group("")

const TEX := "res://assets/shared/environments/art/treeline_atlas.png"
const BAND_TEX := "res://assets/shared/environments/art/forest_band.png"
const SCRUB_TEX := "res://assets/shared/environments/art/scrub_band.png"
const FOLIAGE := preload("res://core/look/foliage.gdshader")
const BAND := preload("res://core/look/band.gdshader")
var _queued := false
var _noise := FastNoiseLite.new()
var _ground: Node = null


func _ready() -> void:
	_rebuild()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _dir(a_deg: float) -> Vector3:
	var a := deg_to_rad(a_deg)
	return Vector3(sin(a), 0.0, -cos(a))


## 1 inside the arc, falling to 0 over the last `taper_m` metres at each end (360° = always 1).
func _taper(a_deg: float, r: float) -> float:
	if arc >= 359.9: return 1.0
	var off := (arc * 0.5 - absf(a_deg - arc_center)) * deg_to_rad(1.0) * r   # metres from the arc's end
	var k := clampf(off / maxf(taper_m, 0.1), 0.0, 1.0)
	return k * k * (3.0 - 2.0 * k)


## Ground height (local y) at angle (degrees) and radius.
func _y(a_deg: float, r: float) -> float:
	var p := _dir(a_deg) * r
	if bank:
		var u := (r - radius) / maxf(depth, 0.01)          # 0 = front edge of the bank, 1 = back
		var crest := bank_height + _noise.get_noise_1d(a_deg * 0.35) * bank_relief
		var k := 0.0
		if u < 0.0: k = clampf(1.0 + u * depth / 12.0, 0.0, 1.0)      # front slope over 12 m
		elif u > 1.0: k = clampf(1.0 - (u - 1.0) * depth / 10.0, 0.0, 1.0)
		else: k = 1.0 - 0.15 * pow(2.0 * u - 1.0, 2.0)
		k = k * k * (3.0 - 2.0 * k) * _taper(a_deg, radius + depth * 0.5)
		return bank_base - 1.5 + (crest + 1.5) * k
	if _ground and _ground.has_method("ground_at") and is_inside_tree():
		var gp := global_transform * p
		return (global_transform.affine_inverse() * Vector3(gp.x, _ground.ground_at(gp), gp.z)).y
	return 0.0


func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.has_meta("_treeline"): c.free()
	_noise.seed = seed
	_noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_noise.frequency = 0.05
	_noise.fractal_octaves = 2
	_ground = get_tree().get_first_node_in_group("snowfield") if is_inside_tree() else null
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	if bank: _make_bank()
	if bands > 0: _make_bands(rng)
	if scrub_height > 0.0: _make_ribbon(radius - 3.0, scrub_height, 7.3, 0.25, load(SCRUB_TEX), 1.0)
	if count > 0: _make_cards(rng)


func _add(mesh: Mesh, mat: Material) -> void:
	var mi := MeshInstance3D.new()
	mi.set_meta("_treeline", true)
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi, false, Node.INTERNAL_MODE_FRONT)


func _make_bank() -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var radii := [radius - 14.0, radius - 6.0, radius - 2.0, radius + depth * 0.25, radius + depth * 0.5,
		radius + depth * 0.75, radius + depth, radius + depth + 5.0, radius + depth + 12.0]
	var seg := maxi(16, int(arc / 1.5))
	var rows: Array = []
	for i in seg + 1:
		var a := arc_center + (float(i) / seg - 0.5) * arc
		var row := []
		for r in radii: row.append(_dir(a) * r + Vector3(0, _y(a, r), 0))
		rows.append(row)
	for i in seg:
		for j in radii.size() - 1:
			var a0: Vector3 = rows[i][j]; var a1: Vector3 = rows[i][j + 1]
			var b0: Vector3 = rows[i + 1][j]; var b1: Vector3 = rows[i + 1][j + 1]
			var n := (a1 - a0).cross(b0 - a0).normalized()
			if n.y < 0.0: n = -n
			for v in [a0, b1, a1, a0, b0, b1]:
				st.set_normal(n); st.add_vertex(v)
	var m := StandardMaterial3D.new()
	m.albedo_color = bank_color
	m.roughness = 1.0
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	_add(st.commit(), m)


func _make_bands(rng: RandomNumberGenerator) -> void:
	for b in bands:
		var t := (float(b) + 0.5) / bands
		var h := band_height * lerpf(0.85, 1.15, t) * rng.randf_range(0.9, 1.1)
		_make_ribbon(radius + depth * lerpf(0.1, 0.8, t), h, band_aspect, 1.2 + h * 0.08,
			band_texture if band_texture else load(BAND_TEX), lerpf(1.0, 0.85, t), rng.randf() * 10.0)


## One continuous textured ribbon along the arc at radius r, h tall, its foot `sink` m below the ground.
func _make_ribbon(r: float, h: float, tile_aspect: float, sink: float, tex: Texture2D, shade: float, u0 := 0.0) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tile := h * tile_aspect
	var seg := maxi(24, int(arc / 1.0))
	var arc_len := deg_to_rad(arc) * r
	var c := Color(shade, shade, shade)
	var prev_b := Vector3.ZERO
	var prev_t := Vector3.ZERO
	var prev_u := 0.0
	for i in seg + 1:
		var a := arc_center + (float(i) / seg - 0.5) * arc
		var tp := _taper(a, r)
		var bot := _dir(a) * r + Vector3(0, _y(a, r) - sink * tp - (1.0 - tp) * 0.5, 0)
		var top := bot + Vector3(0, h * (0.25 + 0.75 * tp) * tp, 0)
		var u := u0 + float(i) / seg * arc_len / tile
		if i > 0:
			for v in [[prev_b, prev_u, 1.0], [top, u, 0.0], [bot, u, 1.0], [prev_b, prev_u, 1.0], [prev_t, prev_u, 0.0], [top, u, 0.0]]:
				st.set_color(c); st.set_normal(Vector3.UP); st.set_uv(Vector2(v[1], v[2]))
				st.add_vertex(v[0])
		prev_b = bot; prev_t = top; prev_u = u
	var m := ShaderMaterial.new()
	m.shader = BAND
	m.set_shader_parameter("tex", tex)
	m.set_shader_parameter("tint", Vector3(tint.r, tint.g, tint.b))
	_add(st.commit(), m)


func _make_cards(rng: RandomNumberGenerator) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var p := [Vector3(-0.5, 0, 0), Vector3(0.5, 0, 0), Vector3(0.5, 1, 0), Vector3(-0.5, 1, 0)]
	var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
	for i in [0, 2, 1, 0, 3, 2]:
		st.set_uv(uv[i]); st.set_normal(Vector3.UP); st.set_color(Color.WHITE)
		st.add_vertex(p[i])
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.use_custom_data = true
	mm.mesh = st.commit()
	mm.instance_count = count
	for i in count:
		var a := arc_center + (rng.randf() - 0.5) * arc
		var r := radius + rng.randf_range(0.05, 0.9) * depth
		var lp := _dir(a) * r
		var h := rng.randf_range(height.x, height.y) * lerpf(0.4, 1.0, _taper(a, r))
		lp.y = _y(a, r) - 1.0 - h * 0.06   # rooted: the base sits in the undergrowth band
		var b := Basis(Vector3.UP, atan2(-lp.x, -lp.z)).scaled(Vector3(h * aspect * rng.randf_range(0.85, 1.25), h, 1.0))
		mm.set_instance_transform(i, Transform3D(b, lp))
		var v := rng.randf_range(0.8, 1.05)
		mm.set_instance_color(i, Color(v, v, v))
		mm.set_instance_custom_data(i, Color(rng.randf() * 0.999, 0, 0, 0))
	var mat := ShaderMaterial.new()
	mat.shader = FOLIAGE
	mat.set_shader_parameter("tex", texture if texture else load(TEX))
	mat.set_shader_parameter("columns", columns)
	mat.set_shader_parameter("tint", Vector3(tint.r, tint.g, tint.b))
	mat.set_shader_parameter("sway", 0.1)
	mat.set_shader_parameter("translucency", 0.1)
	var mi := MultiMeshInstance3D.new()
	mi.set_meta("_treeline", true)
	mi.multimesh = mm
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi, false, Node.INTERNAL_MODE_FRONT)
