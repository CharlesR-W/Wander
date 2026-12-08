@tool
class_name Beacon
extends Sequence
## A beacon fire that ignites and sweeps a beam across the land (docs/recipes/events.md). A Sequence:
## anything calls `trigger()` (an Actuator lever beside it, a Bell, a TriggerZone).
## Origin = the ground. A rubble plinth `plinth_height` m tall carries an iron brazier; on trigger the
## fire catches (sparks, flames, glass-bright coals, a crackle that keeps going), one light swells,
## a camera-facing halo makes it read from far off, and with `beam` a turning mirror throws a beam
## (`beams` of them, opposite) round every `sweep_s` seconds. The sweep is a looping Sequence of its
## own (`_Sweep`), started by this one; shots catch it at `preview_time` (default 0: pointing -Z).
## Cost: one OmniLight (unshadowed unless `shadows`), particles, two additive beam cones.

const M = preload("res://core/kit/events/ev_mesh.gd")
const FX = preload("res://core/kit/events/ev_fx.gd")
const HALO := preload("res://assets/shared/prefabs/landmarks/beacon_halo.tscn")
const BEAM := preload("res://core/kit/events/beam.gdshader")
const GLOW := preload("res://assets/shared/prefabs/events/materials/ev_glow.tres")

@export var plinth_height := 1.3:
	set(v): plinth_height = v; _queue()
@export var plinth_size := 1.8:
	set(v): plinth_size = v; _queue()
@export var bowl_radius := 0.55:
	set(v): bowl_radius = v; _queue()
@export var fire_color := Color(1.0, 0.55, 0.22):
	set(v): fire_color = v; _queue()
@export var light_energy := 6.0
@export var light_range := 28.0:
	set(v): light_range = v; _queue()
@export var shadows := false:
	set(v): shadows = v; _queue()
@export var beam := true:
	set(v): beam = v; _queue()
@export var beams := 2:
	set(v): beams = v; _queue()
@export var beam_length := 70.0:
	set(v): beam_length = v; _queue()
@export var beam_strength := 0.14
@export var beam_tilt_deg := 4.0:
	set(v): beam_tilt_deg = v; _queue()
@export var sweep_s := 14.0:
	set(v): sweep_s = v; _queue()
@export var plinth_material: Material = preload("res://assets/library/textures/old_stone_wall/old_stone_wall.tres"):
	set(v): plinth_material = v; _queue()
@export var iron_material: Material = preload("res://assets/shared/prefabs/events/materials/ev_iron.tres"):
	set(v): iron_material = v; _queue()
@export var ignite_sound: AudioStream
@export var fire_loop: AudioStream

var _queued := false


func _ready() -> void:
	_rebuild()
	super._ready()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _rebuild() -> void:
	_queued = false
	FX.clear(self)
	var top := plinth_height
	# ---- plinth (static) and brazier
	var ps := SurfaceTool.new()
	ps.begin(Mesh.PRIMITIVE_TRIANGLES)
	var hs := plinth_size * 0.5
	M.box(ps, Vector3(-hs - 0.15, -0.6, -hs - 0.15), Vector3(hs + 0.15, 0.35, hs + 0.15))
	M.box(ps, Vector3(-hs, 0.35, -hs), Vector3(hs, top - 0.12, hs))
	M.box(ps, Vector3(-hs - 0.08, top - 0.12, -hs - 0.08), Vector3(hs + 0.08, top, hs + 0.08))
	var pm := MeshInstance3D.new()
	pm.mesh = ps.commit()
	pm.material_override = plinth_material
	FX.add(self, pm, "_Plinth")
	var body := StaticBody3D.new()
	body.set_meta("footstep", "stone")
	FX.add(self, body, "_Body")
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new()
	b.size = Vector3(plinth_size + 0.3, top + 0.6 + 0.9, plinth_size + 0.3)
	cs.shape = b
	cs.position = Vector3(0, (top - 0.6 + 0.9) * 0.5, 0)
	body.add_child(cs)
	var r := bowl_radius
	var bowl := MeshInstance3D.new()
	bowl.mesh = M.lathe(PackedVector2Array([Vector2(0.0, 0.0), Vector2(r * 0.35, 0.02), Vector2(r * 0.8, 0.14), Vector2(r, 0.34), Vector2(r * 1.06, 0.38), Vector2(r * 0.97, 0.38)]), 20)
	var bm := (iron_material as StandardMaterial3D).duplicate() as StandardMaterial3D if iron_material is StandardMaterial3D else StandardMaterial3D.new()
	bm.cull_mode = BaseMaterial3D.CULL_DISABLED
	bowl.material_override = bm
	bowl.position = Vector3(0, top + 0.32, 0)
	FX.add(self, bowl, "_Bowl")
	var legs := SurfaceTool.new()
	legs.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 3:
		var a := TAU * k / 3.0
		var c := Vector3(cos(a), 0, sin(a)) * r * 0.55
		M.box(legs, c + Vector3(-0.04, top, -0.04), c + Vector3(0.04, top + 0.4, 0.04))
	var lm := MeshInstance3D.new()
	lm.mesh = legs.commit()
	lm.material_override = iron_material
	FX.add(self, lm, "_Legs")
	# coals: a glowing disc in the bowl
	var coals := MeshInstance3D.new()
	var cm := CylinderMesh.new()
	cm.top_radius = r * 0.92; cm.bottom_radius = r * 0.6; cm.height = 0.12; cm.radial_segments = 16
	coals.mesh = cm
	var glow := GLOW.duplicate() as StandardMaterial3D
	glow.emission = fire_color
	glow.albedo_color = Color(0.08, 0.06, 0.05)
	coals.material_override = glow
	coals.position = Vector3(0, top + 0.62, 0)
	FX.add(self, coals, "_Coals")
	var fl := FX.flames(r * 0.7, fire_color)
	fl.position = Vector3(0, top + 0.7, 0)
	FX.add(self, fl, "_Flames")
	var sp := FX.sparks(r * 0.5)
	sp.position = Vector3(0, top + 0.9, 0)
	FX.add(self, sp, "_Sparks")
	var light := OmniLight3D.new()
	light.light_color = fire_color.lerp(Color.WHITE, 0.25)
	light.light_energy = 0.0
	light.omni_range = light_range
	light.omni_attenuation = 1.2
	light.shadow_enabled = shadows
	light.position = Vector3(0, top + 1.2, 0)
	FX.add(self, light, "_Light")
	var halo := HALO.instantiate() as MeshInstance3D
	var hm := (halo.get_surface_override_material(0) as ShaderMaterial).duplicate() as ShaderMaterial
	hm.set_shader_parameter("tint", fire_color)
	hm.set_shader_parameter("energy", 6.0)
	hm.set_shader_parameter("near_size", 2.2)
	halo.set_surface_override_material(0, hm)
	halo.position = Vector3(0, top + 1.1, 0)
	FX.add(self, halo, "_Halo")
	halo.set_instance_shader_parameter("intensity", 0.0)
	var crackle := AudioStreamPlayer3D.new()
	crackle.stream = fire_loop if fire_loop else FX.stream("res://assets/shared/audio/ambience/ev_fire_loop.ogg")
	crackle.unit_size = 6.0
	crackle.max_distance = 60.0
	crackle.position = Vector3(0, top + 0.8, 0)
	FX.add(self, crackle, "_Crackle")
	if crackle.stream and not Engine.is_editor_hint():
		crackle.stream = Wander.looped(crackle.stream)
	# ---- the beam: a pivot turned by the looping _Sweep sequence
	if beam:
		var pivot := Node3D.new()
		pivot.position = Vector3(0, top + 1.0, 0)
		pivot.visible = Engine.is_editor_hint()
		FX.add(self, pivot, "_Pivot")
		var mat := ShaderMaterial.new()
		mat.shader = BEAM
		mat.set_shader_parameter("tint", fire_color.lerp(Color.WHITE, 0.4))
		mat.set_shader_parameter("half_length", beam_length * 0.5)
		mat.set_shader_parameter("strength", 0.0)
		var mesh := CylinderMesh.new()
		mesh.top_radius = 0.35; mesh.bottom_radius = beam_length * 0.07; mesh.height = beam_length
		mesh.radial_segments = 16; mesh.rings = 1; mesh.cap_top = false; mesh.cap_bottom = false
		for k in beams:
			var arm := Node3D.new()
			arm.rotation.y = TAU * k / maxf(beams, 1)
			pivot.add_child(arm)
			var m := MeshInstance3D.new()
			m.mesh = mesh
			m.material_override = mat
			m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			# the cylinder's narrow (+Y) end at the pivot, pointing toward -Z, tipped down a little
			m.rotation_degrees = Vector3(-90.0 + beam_tilt_deg, 0, 0)
			m.position = Basis.from_euler(Vector3(deg_to_rad(-90.0 + beam_tilt_deg), 0, 0)) * Vector3(0, -beam_length * 0.5, 0)
			m.extra_cull_margin = beam_length
			arm.add_child(m)
		pivot.set_meta("beam_mat", mat)
		var sweep := Sequence.new()
		sweep.loop = true
		sweep.one_shot = false
		sweep.preview_time = 0.0
		sweep.steps = [SeqStep.tw(0.0, NodePath("../_Pivot"), "rotation_degrees:y", -360.0, sweep_s, 0.0, Tween.TRANS_LINEAR, Tween.EASE_IN_OUT)]
		FX.add(self, sweep, "_Sweep")


func _generated_steps() -> Array[SeqStep]:
	var out: Array[SeqStep] = []
	var ign := ignite_sound if ignite_sound else FX.stream("res://assets/shared/audio/sfx/ev_fire_ignite.ogg")
	if ign: out.append(SeqStep.snd(0.0, NodePath("_Coals"), ign, 0.0, 1.0, 12.0))
	out.append(SeqStep.put(0.0, NodePath("_Sparks"), "emitting", true))
	out.append(SeqStep.put(0.3, NodePath("_Flames"), "emitting", true))
	out.append(SeqStep.tw(0.0, NodePath("_Coals"), "material_override:emission_energy_multiplier", 4.0, 1.6, 0.0, Tween.TRANS_EXPO, Tween.EASE_OUT))
	out.append(SeqStep.tw(0.2, NodePath("_Light"), "light_energy", light_energy, 2.4, 0.0, Tween.TRANS_EXPO, Tween.EASE_OUT))
	out.append(SeqStep.tw(0.2, NodePath("_Halo"), "instance_shader_parameters/intensity", 1.0, 2.0, 0.0, Tween.TRANS_SINE, Tween.EASE_OUT))
	out.append(SeqStep.put(0.8, NodePath("_Crackle"), "playing", true))
	if beam:
		out.append(SeqStep.fire(2.0, NodePath("_Sweep")))
		out.append(SeqStep.put(2.0, NodePath("_Pivot"), "visible", true))
		# the beams share one material: their brightness is tweened through `beam_level`
		out.append(SeqStep.tw(2.0, NodePath("."), "beam_level", beam_strength, 3.5, 0.0, Tween.TRANS_SINE, Tween.EASE_IN_OUT))
	return out


## 0..beam_strength: the beams' brightness (driven by the sequence).
var beam_level := 0.0:
	set(v):
		beam_level = v
		var p := get_node_or_null("_Pivot")
		if p and p.has_meta("beam_mat"):
			(p.get_meta("beam_mat") as ShaderMaterial).set_shader_parameter("strength", v)
