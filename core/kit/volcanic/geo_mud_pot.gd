class_name GeoMudPot
extends Node3D
## A mud pot (docs/recipes/volcanic.md): a small pool of grey-brown mud where thick bubbles swell, burst
## and ring out (geo_mud.gdshader on a subdivided disc), a wisp of steam, a crust stain round it and a
## slow "blub" loop. The node is the pot's middle; `snap_to_ground` puts it on the Terrain at load. Put it
## on flat ground (the disc is flat; on a slope its uphill edge sinks into the ground), or in a shallow
## hollow with `lift` a few cm over its floor.
## Cost: one alpha draw (a 32 x 32 disc, ~2 000 triangles, the bubble loop in vertex and fragment over
## ~7 m2), 6 steam puffs, one decal. No lights.

@export var radius := 1.5
@export var mud := Color(0.24, 0.22, 0.2)
@export var mud_dark := Color(0.1, 0.09, 0.08)
## Bubble rate multiplier.
@export var speed := 1.0
@export var snap_to_ground := true
@export var lift := 0.04
@export_range(0.0, 2.0) var steam := 1.0
@export_enum("none", "sulphur", "sinter", "ochre") var stain := "sinter"
@export var sound := true
@export var sound_db := 0.0

const SHADER := preload("res://core/kit/volcanic/geo_mud.gdshader")
const BLUB := "res://assets/shared/audio/ambience/volc_mud_pot.ogg"
const SOUND_POINT := preload("res://core/kit/sound_point.gd")


func _ready() -> void:
	if Engine.is_editor_hint(): return
	_start.call_deferred()


func _start() -> void:
	if snap_to_ground:
		_snap()
	var mi := MeshInstance3D.new()
	mi.name = "_Mud"
	var pm := PlaneMesh.new()
	pm.size = Vector2(radius, radius) * 2.0
	pm.subdivide_width = 31
	pm.subdivide_depth = 31
	mi.mesh = pm
	var m := ShaderMaterial.new()
	m.shader = SHADER
	m.set_shader_parameter("radius", radius)
	m.set_shader_parameter("mud", mud)
	m.set_shader_parameter("mud_dark", mud_dark)
	m.set_shader_parameter("speed", speed)
	m.set_shader_parameter("dome", 0.06 * radius)
	mi.material_override = m
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.extra_cull_margin = 0.5
	mi.layers = GeoSteam.NO_DECAL
	add_child(mi)
	if steam > 0.0:
		var s := GeoSteam.new()
		s.name = "_Steam"
		s.kind = "surface"
		s.radius = radius * 0.8
		s.height = 1.8
		s.amount = int(round(6 * steam))
		s.density = 0.8
		s.snap_to_ground = false
		s.hiss = false
		s.position = Vector3(0, 0.1, 0)
		s.stain = stain
		s.stain_size = radius * 3.2
		add_child(s)
	elif stain != "none":
		push_warning("GeoMudPot %s: the stain comes with the steam node; set steam > 0" % name)
	if sound:
		var a := AudioStreamPlayer3D.new()
		a.set_script(SOUND_POINT)
		a.name = "_Blub"
		a.set("sound_path", BLUB)
		a.volume_db = -8.0 + sound_db
		a.unit_size = 2.5
		a.max_distance = 22.0
		a.position = Vector3(0, 0.2, 0)
		add_child(a)


func _snap() -> void:
	var g := WaterGround.find(self)
	if g.ok():
		global_position.y = g.h(global_position.x, global_position.z) + lift
