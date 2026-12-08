@tool
class_name ForestCanopy
extends Node3D
## The roof of the wood (docs/recipes/deep-forest.md): `layers` sheets of leaves `height` m up (each
## `layer_gap` higher), over `extent` (centred on the origin), with soft holes of sky (`gaps`) and
## round `clearings`. Far from the walk the sheets droop toward the ground (`edge_droop` over the
## outer `edge_width` m) and close up, so looking out between the trunks you see the wood's dark
## green mass, not sky. One draw per canopy, alpha-scissored, no shadows; overdraw is `layers` deep
## only where you look up. Material: forest_leaves.gdshader (canopy_sheet.tres, duplicated per node
## so each canopy carries its own clearings and gaps).
## `clearings`: Vector4(x, z, radius, soft) in this node's local XZ (no rotation assumed beyond yaw).
## Cells wholly inside a clearing are not built.
## Shape: under each tree crown (the shader's crown map, canopy_crowns.png) the sheets dome up `crown_dome` m
## and sag between crowns, where the light comes through; the lowest sheet hangs down in heavy masses
## (`hang` m) here and there, so the roof has depth and height, not a flat ceiling.
## Rebuilds in the editor when a property changes.

const MAT := preload("res://assets/shared/prefabs/forest/materials/canopy_sheet.tres")
const CLUMPS := preload("res://assets/shared/prefabs/forest/materials/leaf_clump.tres")

@export var extent := Vector2(200, 200):
	set(v): extent = v; _queue()
@export var height := 22.0:
	set(v): height = v; _queue()
## Layers: the lowest is a sparse under-storey of hanging billows (`under_gaps` more open, `layer_gap` below
## `height`), the rest dense, stacked `layer_gap` apart.
@export_range(1, 4) var layers := 3:
	set(v): layers = v; _queue()
@export var layer_gap := 5.0:
	set(v): layer_gap = v; _queue()
## Up-and-down swell of the sheets (m): billows of foliage.
@export var under_gaps := 0.35:
	set(v): under_gaps = v; _queue()
@export var relief := 5.0:
	set(v): relief = v; _queue()
## Sheets rise up to about 1.4x this (m) under the heart of each crown; crown boundaries stay put.
@export var crown_dome := 2.5:
	set(v): crown_dome = v; _queue()
## Heavy masses of leaves hanging (m) below the lowest sheet (about 10 m across); 0 = none.
@export var hang := 2.0:
	set(v): hang = v; _queue()
@export var cell := 3.0:
	set(v): cell = v; _queue()
## Share of open sky in the canopy (0 closed .. 0.6 broken).
@export_range(0.0, 0.8) var gaps := 0.25:
	set(v): gaps = v; _queue()
@export var edge_droop := 18.0:
	set(v): edge_droop = v; _queue()
@export var edge_width := 30.0:
	set(v): edge_width = v; _queue()
@export var clearings: PackedVector4Array = PackedVector4Array():
	set(v): clearings = v; _queue()
## How far (m) the leaves hang down round the rim of a clearing (a curtain of foliage, lower sheet more).
@export var clearing_droop := 3.0:
	set(v): clearing_droop = v; _queue()
## Leaf colour multipliers (lit and shaded variants) and the light through the leaves.
@export var tint := Color(0.62, 0.72, 0.42):
	set(v): tint = v; _queue()
## Tweenable (no rebuild): a dusk Sequence takes it to ~0.1 so the canopy is a dark mass with pale holes.
## In game it also sets the shared leaf_clump.tres (GiantTree and FarTrunks clumps), so the trees' own
## leaves stop glowing at dusk too.
@export var transmit := 0.9:
	set(v):
		transmit = v
		if not Engine.is_editor_hint():
			CLUMPS.set_shader_parameter("transmit", v)
		var mi := get_node_or_null("Sheets") as MeshInstance3D
		if mi and mi.mesh and mi.mesh.surface_get_material(0) is ShaderMaterial:
			(mi.mesh.surface_get_material(0) as ShaderMaterial).set_shader_parameter("transmit", v)
		else:
			_queue()
@export var material: Material:
	set(v): material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var _pending := false
var _crown_img: Image
var _nz: FastNoiseLite
var _nh: FastNoiseLite
var _gxf := Transform3D.IDENTITY
var _crown_tile := 84.0


func _ready() -> void:
	add_to_group("forest_canopy")
	_queue()


func _queue() -> void:
	if _pending or not is_inside_tree():
		return
	_pending = true
	_build.call_deferred()


func _in_clearing(p: Vector2, margin: float) -> bool:
	for c in clearings:
		if p.distance_to(Vector2(c.x, c.y)) < c.z - margin:
			return true
	return false


func _build() -> void:
	_pending = false
	for c in get_children():
		if c.has_meta("_gen"):
			remove_child(c)
			c.queue_free()
	var base_mat: ShaderMaterial = material if material else MAT
	_prepare()
	var nx := int(ceil(extent.x / cell))
	var nzc := int(ceil(extent.y / cell))
	var v := PackedVector3Array()
	var nrm := PackedVector3Array()
	var col := PackedColorArray()
	var uv2 := PackedVector2Array()
	var ix := PackedInt32Array()
	for layer in layers:
		var base := v.size()
		var off := Vector2(0.37, 0.71) * layer
		for j in nzc + 1:
			for i in nx + 1:
				var x := -extent.x / 2 + i * extent.x / nx
				var z := -extent.y / 2 + j * extent.y / nzc
				var ed := minf(minf(x + extent.x / 2, extent.x / 2 - x), minf(z + extent.y / 2, extent.y / 2 - z))
				var e := clampf(ed / edge_width, 0.0, 1.0)
				var y := _sheet_y(x, z, layer)
				v.append(Vector3(x, y, z))
				nrm.append(Vector3.UP)
				col.append(Color(1.0 - (under_gaps if layer == 0 and layers > 1 else 0.0),
					float(layer) / maxf(layers - 1, 1), 1, smoothstep(0.0, 1.0, e)))
				uv2.append(off)
		for j in nzc:
			for i in nx:
				var a := base + j * (nx + 1) + i
				var p0 := Vector2(v[a].x, v[a].z)
				var p1 := Vector2(v[a + nx + 2].x, v[a + nx + 2].z)
				var pc := (p0 + p1) * 0.5
				if _in_clearing(p0, 2.0) and _in_clearing(p1, 2.0) and _in_clearing(pc, 2.0) \
						and _in_clearing(Vector2(p0.x, p1.y), 2.0) and _in_clearing(Vector2(p1.x, p0.y), 2.0):
					continue
				ix.append_array([a, a + 1, a + nx + 1, a + 1, a + nx + 2, a + nx + 1])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = nrm
	arr[Mesh.ARRAY_COLOR] = col
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_INDEX] = ix
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mat: ShaderMaterial = base_mat.duplicate()
	mat.set_shader_parameter("gaps", gaps)
	mat.set_shader_parameter("transmit", transmit)
	mat.set_shader_parameter("tint", Vector3(tint.r, tint.g, tint.b))
	_set_clearings(mat)
	mesh.surface_set_material(0, mat)
	var mi := MeshInstance3D.new()
	mi.name = "Sheets"
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_meta("_gen", true)
	mi.custom_aabb = AABB(Vector3(-extent.x / 2, height - edge_droop - relief - hang - crown_dome - 4, -extent.y / 2),
		Vector3(extent.x, edge_droop + relief * 2 + hang + crown_dome * 2 + layers * layer_gap + 8, extent.y))
	add_child(mi)


func _prepare() -> void:
	_nz = FastNoiseLite.new()
	_nz.seed = seed
	_nz.frequency = 1.0 / 18.0
	_nz.fractal_octaves = 2
	_nh = FastNoiseLite.new()
	_nh.seed = seed + 7
	_nh.frequency = 1.0 / 11.0
	_nh.fractal_octaves = 1
	_load_crowns(material if material else MAT)
	_gxf = global_transform if is_inside_tree() else Transform3D.IDENTITY


func _sheet_y(x: float, z: float, layer: int) -> float:
	## Local height of sheet `layer` at local (x, z).
	var ed := minf(minf(x + extent.x / 2, extent.x / 2 - x), minf(z + extent.y / 2, extent.y / 2 - z))
	var e := clampf(ed / edge_width, 0.0, 1.0)
	var droop := edge_droop * pow(1.0 - e, 1.6)
	var y := height + (layer - 1) * layer_gap + _nz.get_noise_3d(x, layer * 40.0, z) * relief - droop
	if crown_dome != 0.0 and _crown_img:
		var wp := _gxf * Vector3(x, 0, z)
		y += (smoothstep(0.0, 1.0, _crown_at(Vector2(wp.x, wp.z) / _crown_tile + Vector2(0.37, 0.71) * layer * 0.37)) - 0.15) \
			* crown_dome * 1.6 * e
	if hang > 0.0 and layer == 0:
		y -= hang * pow(maxf(_nh.get_noise_2d(x, z), 0.0) * 1.8, 1.5) * e
	# billows round clearings: the rim of a gap hangs lower (a curtain of leaves)
	for c in clearings:
		var d := Vector2(x, z).distance_to(Vector2(c.x, c.y))
		y -= clearing_droop * (1.4 if layer == 0 else 0.8) * exp(-pow((d - c.z - c.w * 0.6) / (c.w + 3.0), 2.0))
	return y


## World height of the lowest sheet above a world point (FarTrunks fork into the leaves with it);
## -INF outside the canopy's extent.
func underside_at(world: Vector3) -> float:
	if _nz == null:
		_prepare()
	var l := global_transform.affine_inverse() * world
	if absf(l.x) > extent.x / 2 or absf(l.z) > extent.y / 2:
		return -INF
	return (global_transform * Vector3(l.x, _sheet_y(l.x, l.z, 0), l.z)).y


func _load_crowns(mat: ShaderMaterial) -> void:
	_crown_img = null
	var t: Variant = mat.get_shader_parameter("crowns")
	var ct: Variant = mat.get_shader_parameter("crown_tile")
	_crown_tile = float(ct) if ct != null else 84.0
	if t is Texture2D:
		var img: Image = (t as Texture2D).get_image()
		if img:
			if img.is_compressed():
				img.decompress()
			img.clear_mipmaps()
			_crown_img = img


func _crown_at(uv: Vector2) -> float:
	## Bilinear, wrapped sample of the crown map (R), as the shader sees it.
	var w := _crown_img.get_width()
	var h := _crown_img.get_height()
	var fx := fposmod(uv.x, 1.0) * w - 0.5
	var fy := fposmod(uv.y, 1.0) * h - 0.5
	var x0 := int(floor(fx))
	var y0 := int(floor(fy))
	var tx := fx - x0
	var ty := fy - y0
	var a := _crown_img.get_pixel(posmod(x0, w), posmod(y0, h)).r
	var b := _crown_img.get_pixel(posmod(x0 + 1, w), posmod(y0, h)).r
	var c := _crown_img.get_pixel(posmod(x0, w), posmod(y0 + 1, h)).r
	var d := _crown_img.get_pixel(posmod(x0 + 1, w), posmod(y0 + 1, h)).r
	return lerpf(lerpf(a, b, tx), lerpf(c, d, tx), ty)


func _set_clearings(mat: ShaderMaterial) -> void:
	var arr: Array[Vector4] = []
	for c in clearings:
		var w := global_transform * Vector3(c.x, 0, c.y) if is_inside_tree() else Vector3(c.x, 0, c.y)
		arr.append(Vector4(w.x, w.z, c.z, c.w))
	while arr.size() < 8:
		arr.append(Vector4(1e6, 1e6, 0, 1))
	mat.set_shader_parameter("clearings", arr)
	mat.set_shader_parameter("clearing_n", mini(clearings.size(), 8))
