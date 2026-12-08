class_name GeoHotSpring
extends Node3D
## A hot spring (docs/recipes/volcanic.md): milky pale-turquoise water in a hollow, low steam lifting off
## it and drifting downwind, a boiling spot, and a white sinter / sulphur-yellow / orange-stained rim.
## The node is the spring's middle, its y = the water level (as WaterLake: sink it into a hollow). It
## builds, as children, without touching the water kit:
##  - `_Water`: the water kit's water_pool.tscn (a WaterLake) with this node's colours. `fill_basin`
##    (default) floods the hollow under the node like water_lake, up to `max_radius`; otherwise
##    `polygon` (local XZ) is the outline. No wade walls unless `wade_depth` > 0 (hot water: 0.5 keeps
##    the player at the edge). No lake-lapping sound (`_Bubble` instead).
##  - `_Steam`: a GeoSteam "surface" sized to the water (`steam` 0 = none, 1 = the default amount).
##  - `_Boil`: the boiling spot (geo_boil.gdshader disc, `boil_radius` m, at `boil_offset` local XZ).
##  - `_Rim`: a decal under and round the water (pale sinter bed, white terraces at the shore, yellow,
##    orange), sized to the water's equal-area radius + `rim_width` (0 = none). The water, boil and
##    steam are on render layer 20 (GeoSteam.NO_DECAL), which the decal skips.
##  - `_Bubble`: a looped bubbling SoundPoint at the boil (to ~25 m).
## Cost: the water as water_pool (one alpha draw, a few hundred triangles), 14 steam puffs, one boil
## disc (alpha, 12-bubble loop in the fragment shader over a few m2), one decal. No lights.

@export var fill_basin := true
@export var polygon := PackedVector2Array([Vector2(-4, -2.5), Vector2(-1.5, -4), Vector2(2.5, -3.5), Vector2(4.5, -1), Vector2(4, 2.5), Vector2(1, 4), Vector2(-3, 3.5), Vector2(-4.5, 1)])
@export var max_radius := 20.0
@export var sill := 0.05
@export var wade_depth := 0.0
@export_group("Look")
## The bed seen through shallow water: pale sinter.
@export var shallow_color := Color(0.62, 0.72, 0.66)
## Milky turquoise where it is deep.
@export var deep_color := Color(0.30, 0.62, 0.62)
## m of depth over which the bed gives way to the deep colour (small = milky, opaque).
@export var clarity := 0.45
@export var ripple := 0.08
@export var gust_ripple := 0.15
@export_group("Parts")
## Steam amount multiplier (0 = none).
@export_range(0.0, 3.0) var steam := 1.0
@export var boil := true
@export var boil_radius := 1.3
@export var boil_offset := Vector2.ZERO
## Rim ring width beyond the water's edge (m); 0 = no rim decal.
@export var rim_width := 2.5
@export var sound := true
@export var sound_db := 0.0
@export_group("")

const POOL := "res://assets/shared/prefabs/water/water_pool.tscn"
const BOIL := preload("res://core/kit/volcanic/geo_boil.gdshader")
const RIM := "res://assets/shared/materials/volcanic/geo_rim_ring.png"
const RIM_NORMAL := "res://assets/shared/materials/volcanic/geo_crust_normal.png"
const BUBBLE := "res://assets/shared/audio/ambience/volc_hot_spring.ogg"
const SOUND_POINT := preload("res://core/kit/sound_point.gd")

var water: Node3D


func _ready() -> void:
	if Engine.is_editor_hint(): return
	water = (load(POOL) as PackedScene).instantiate() as Node3D
	water.name = "_Water"
	water.set("polygon", PackedVector2Array() if fill_basin else polygon)
	for k in ["max_radius", "sill", "wade_depth", "shallow_color", "deep_color", "clarity", "ripple", "gust_ripple"]:
		water.set(k, get(k))
	water.set("sound", false)
	water.set("land_reflect", 0.6)
	add_child(water)
	_parts.call_deferred()


func _parts() -> void:
	if water.has_method("build"):
		water.build()
	# keep the rim decal and the crust off the water surface (it is drawn over the stained bed)
	for c in water.get_children():
		if c is GeometryInstance3D:
			(c as GeometryInstance3D).layers = GeoSteam.NO_DECAL
	var r: float = water.get("radius") if water.get("radius") else 4.0
	if r <= 0.0: r = 4.0
	var cen: Vector3 = water.get("centroid") if water.get("radius") else global_position
	var local_c := to_local(cen)
	local_c.y = 0.0
	if steam > 0.0:
		var s := GeoSteam.new()
		s.name = "_Steam"
		s.kind = "surface"
		s.radius = r * 0.9
		s.amount = int(round(clampf(10.0 + r * 1.2, 10.0, 30.0) * steam))
		s.snap_to_ground = false
		s.stain = "none"
		s.hiss = false
		s.position = local_c + Vector3(0, 0.15, 0)
		add_child(s)
	if boil:
		var mi := MeshInstance3D.new()
		mi.name = "_Boil"
		var pm := PlaneMesh.new()
		pm.size = Vector2(boil_radius, boil_radius) * 2.0
		mi.mesh = pm
		var m := ShaderMaterial.new()
		m.shader = BOIL
		m.render_priority = 1
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.layers = GeoSteam.NO_DECAL
		mi.position = Vector3(boil_offset.x, 0.012, boil_offset.y)
		add_child(mi)
	if rim_width > 0.0:
		var d := Decal.new()
		d.name = "_Rim"
		d.texture_albedo = load(RIM)
		d.texture_normal = load(RIM_NORMAL)
		# white terraces at ~0.5 of the half-size (the shore), fading out by ~0.9
		var half := maxf((r + rim_width) / 0.9, r / 0.5)
		d.size = Vector3(half * 2.0, 5.0, half * 2.0)
		d.upper_fade = 0.2
		d.lower_fade = 0.3
		d.normal_fade = 0.2
		d.position = local_c
		d.cull_mask = 0xFFFFF & ~GeoSteam.NO_DECAL
		d.rotation.y = fmod(global_position.x * 0.37 + global_position.z * 0.11, TAU)
		add_child(d)
	if sound:
		var a := AudioStreamPlayer3D.new()
		a.set_script(SOUND_POINT)
		a.name = "_Bubble"
		a.set("sound_path", BUBBLE)
		a.volume_db = -10.0 + sound_db
		a.unit_size = 3.0
		a.max_distance = 26.0
		a.position = Vector3(boil_offset.x, 0.2, boil_offset.y)
		add_child(a)
