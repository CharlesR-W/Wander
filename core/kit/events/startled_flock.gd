@tool
class_name StartledFlock
extends Sequence
## Birds feeding on the ground that burst into the air when you come close (docs/recipes/events.md).
## A Sequence: a TriggerZone round them calls `trigger()`. Origin = the ground where they sit; `count`
## birds peck within `extent` m. On trigger they vanish from the ground in a clatter of wings and the
## ambient kit's flock (core/kit/ambient/birds.gd, one MultiMesh draw) spirals up from where they sat
## to `height` m, its loop widening to `radius` m, and wheels on.

const FX = preload("res://core/kit/events/ev_fx.gd")

@export var count := 24:
	set(v): count = v; _queue()
@export var extent := Vector2(7, 5):
	set(v): extent = v; _queue()
@export var height := 28.0
@export var radius := 55.0
@export var climb_s := 9.0
@export var body_color := Color(0.05, 0.05, 0.06):
	set(v): body_color = v; _queue()
@export var wings_sound: AudioStream
@export var seed := 2:
	set(v): seed = v; _queue()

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
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	# perched: dark elongated bodies with a head, each on the ground, facing anywhere
	var mesh := SphereMesh.new()
	mesh.radius = 0.075; mesh.height = 0.13; mesh.radial_segments = 8; mesh.rings = 4
	var mat := StandardMaterial3D.new()
	mat.albedo_color = body_color
	mat.roughness = 0.7
	mesh.material = mat
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = count * 2
	for i in count:
		var p := Vector3(rng.randf_range(-0.5, 0.5) * extent.x, 0.0, rng.randf_range(-0.5, 0.5) * extent.y)
		if is_inside_tree():
			var w := to_global(p)
			var g := FX.ground_at(self, w.x, w.z)
			if not is_nan(g): p.y = to_local(Vector3(w.x, g, w.z)).y
		var yaw := rng.randf() * TAU
		var peck := rng.randf() < 0.4
		var b := Basis(Vector3.UP, yaw)
		var body := Transform3D(b * Basis(Vector3.RIGHT, 0.5 if peck else -0.15) * Basis.from_scale(Vector3(0.85, 0.8, 1.55)), p + Vector3(0, 0.075, 0))
		mm.set_instance_transform(i * 2, body)
		var head_at := p + b * Vector3(0, 0.05 if peck else 0.13, -0.11)
		mm.set_instance_transform(i * 2 + 1, Transform3D(Basis.from_scale(Vector3(0.5, 0.5, 0.55)), head_at))
	var perched := MultiMeshInstance3D.new()
	perched.multimesh = mm
	perched.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	FX.add(self, perched, "_Perched")
	var flock := Birds.new()
	flock.kind = "flock"
	FX.add(self, flock, "_Flock")
	flock.count = count
	flock.radius = 3.0
	flock.speed = 9.0
	flock.spread = Vector3(6, 2, 6)
	flock.body_color = body_color
	flock.wing_color = body_color
	flock.seed = seed
	flock.position = Vector3(0, 0.8, 0)
	flock.visible = Engine.is_editor_hint()


func _generated_steps() -> Array[SeqStep]:
	var out: Array[SeqStep] = []
	var snd := wings_sound if wings_sound else FX.stream("res://assets/shared/audio/sfx/ev_wings.ogg")
	if snd: out.append(SeqStep.snd(0.0, NodePath("_Perched"), snd, 0.0, 1.0, 12.0))
	out.append(SeqStep.put(0.0, NodePath("_Perched"), "visible", false))
	out.append(SeqStep.put(0.0, NodePath("_Flock"), "visible", true))
	out.append(SeqStep.tw(0.0, NodePath("_Flock"), "position:y", height, climb_s, 0.8, Tween.TRANS_CUBIC, Tween.EASE_OUT))
	out.append(SeqStep.tw(0.0, NodePath("_Flock"), "radius", radius, climb_s * 1.4, 3.0, Tween.TRANS_SINE, Tween.EASE_IN))
	out.append(SeqStep.tw(0.0, NodePath("_Flock"), "spread", Vector3(16, 5, 16), climb_s, Vector3(6, 2, 6)))
	return out
