@tool
class_name EventBell
extends Sequence
## A bell you ring on [E], answered by distant bells (docs/recipes/events.md). It is a Sequence and its
## own trigger: [E] calls `trigger()`. Rung again and again by default (`one_shot` false).
## Origin = the ground; a timber frame (two posts and a beam, `frame_height` m) across X, the bell
## hanging under the beam; ring it from either side. It swings and strikes; then each of `answers`
## (positions relative to this node, far off: 300 m-1 km) answers with a softer bell, `answer_delay` s
## after the strike and `answer_gap` s apart. Add `steps` (a `fire` step) to make the answer do
## something: a beacon lights, a door opens, the sky turns.

const M = preload("res://core/kit/events/ev_mesh.gd")
const FX = preload("res://core/kit/events/ev_fx.gd")

@export var prompt := "Ring the bell"
@export var bell_size := 0.75:
	set(v): bell_size = v; _queue()
@export var frame_height := 2.9:
	set(v): frame_height = v; _queue()
@export var answers := PackedVector3Array([Vector3(-420, 40, -600), Vector3(650, 60, -300), Vector3(-300, 30, 700)]):
	set(v): answers = v; _queue()
@export var answer_delay := 3.8
@export var answer_gap := 3.1
@export var answer_volume_db := 6.0
@export var strike_sound: AudioStream
@export var answer_sound: AudioStream
@export var timber_material: Material = preload("res://assets/shared/prefabs/traversal/materials/trail_timber_dark.tres"):
	set(v): timber_material = v; _queue()
@export var bronze_material: Material = preload("res://assets/shared/prefabs/events/materials/ev_bronze.tres"):
	set(v): bronze_material = v; _queue()
@export var iron_material: Material = preload("res://assets/shared/prefabs/events/materials/ev_iron.tres"):
	set(v): iron_material = v; _queue()

var _queued := false


func _init() -> void:
	one_shot = false


func _ready() -> void:
	_rebuild()
	super._ready()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func interact(_player: Node) -> void:
	if is_running(): return
	trigger()


func _rebuild() -> void:
	_queued = false
	FX.clear(self)
	var h := frame_height
	var span := bell_size * 1.25 + 0.5
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for sx in [-1.0, 1.0]:
		var x: float = sx * span
		M.box(st, Vector3(x - 0.1, -0.5, -0.1), Vector3(x + 0.1, h, 0.1))
		# raking struts, front and back
		for sz in [-1.0, 1.0]:
			M.box(st, Vector3(x - 0.06, -0.5, sz * 0.75 - 0.06), Vector3(x + 0.06, 0.25, sz * 0.75 + 0.06))
	M.box(st, Vector3(-span - 0.3, h, -0.12), Vector3(span + 0.3, h + 0.24, 0.12))
	M.box(st, Vector3(-span - 0.25, h + 0.24, -0.16), Vector3(span + 0.25, h + 0.3, 0.16))
	var fm := MeshInstance3D.new()
	fm.mesh = st.commit()
	fm.material_override = timber_material
	FX.add(self, fm, "_Frame")
	# diagonal braces under the beam
	for sx in [-1.0, 1.0]:
		var br := MeshInstance3D.new()
		var bx := BoxMesh.new()
		bx.size = Vector3(0.1, 0.9, 0.1)
		br.mesh = bx
		br.material_override = timber_material
		br.position = Vector3(sx * (span - 0.3), h - 0.3, 0)
		br.rotation_degrees.z = sx * 45.0
		FX.add(self, br, "_Brace%d" % (1 if sx > 0 else 0))
	var body := StaticBody3D.new()
	FX.add(self, body, "_Body")
	for sx in [-1.0, 1.0]:
		var c := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = Vector3(0.24, h + 0.5, 0.24)
		c.shape = b
		c.position = Vector3(sx * span, (h - 0.5) * 0.5, 0)
		body.add_child(c)
	# the bell, on a pivot at the beam; a box in it so [E] finds it
	var pivot := Node3D.new()
	pivot.position = Vector3(0, h - 0.05, 0)
	FX.add(self, pivot, "_Pivot")
	var s := bell_size
	var prof := PackedVector2Array([Vector2(s * 0.5, 0.0), Vector2(s * 0.52, s * 0.03), Vector2(s * 0.47, s * 0.09),
		Vector2(s * 0.38, s * 0.22), Vector2(s * 0.32, s * 0.45), Vector2(s * 0.3, s * 0.7), Vector2(s * 0.26, s * 0.8),
		Vector2(s * 0.14, s * 0.86), Vector2(0.0, s * 0.87)])
	var bell := MeshInstance3D.new()
	bell.mesh = M.lathe(prof, 28)
	var bm := (bronze_material as StandardMaterial3D).duplicate() as StandardMaterial3D if bronze_material is StandardMaterial3D else StandardMaterial3D.new()
	bm.cull_mode = BaseMaterial3D.CULL_DISABLED
	bell.material_override = bm
	bell.position = Vector3(0, -0.2 - s * 0.87, 0)
	pivot.add_child(bell)
	var yoke := MeshInstance3D.new()
	var ym := BoxMesh.new()
	ym.size = Vector3(s * 0.7, 0.2, 0.16)
	yoke.mesh = ym
	yoke.material_override = iron_material
	yoke.position = Vector3(0, -0.12, 0)
	pivot.add_child(yoke)
	var clapper := MeshInstance3D.new()
	var cm := SphereMesh.new()
	cm.radius = s * 0.07; cm.height = s * 0.14
	clapper.mesh = cm
	clapper.material_override = iron_material
	clapper.position = Vector3(0, -0.2 - s * 0.7, 0)
	pivot.add_child(clapper)
	var hit := StaticBody3D.new()
	var hc := CollisionShape3D.new()
	var hb := BoxShape3D.new()
	hb.size = Vector3(s, s * 0.9, s)
	hc.shape = hb
	hc.position = Vector3(0, -0.2 - s * 0.45, 0)
	hit.add_child(hc)
	pivot.add_child(hit)
	var strike := AudioStreamPlayer3D.new()
	strike.unit_size = 14.0
	strike.position = Vector3(0, -0.2 - s * 0.5, 0)
	strike.name = "Strike"
	pivot.add_child(strike)
	for i in answers.size():
		var p := AudioStreamPlayer3D.new()
		p.top_level = true
		p.unit_size = 160.0
		p.volume_db = answer_volume_db
		p.attenuation_filter_cutoff_hz = 3500.0
		FX.add(self, p, "_Answer%d" % i)
		p.position = answers[i]
		if is_inside_tree(): p.global_position = to_global(answers[i])


func _generated_steps() -> Array[SeqStep]:
	var out: Array[SeqStep] = []
	var strike := strike_sound if strike_sound else FX.stream("res://assets/shared/audio/sfx/ev_bell_strike.ogg")
	var answer := answer_sound if answer_sound else FX.stream("res://assets/shared/audio/sfx/ev_bell_mid.ogg")
	if answer == null: answer = FX.stream("res://assets/shared/audio/sfx/out_bell_far.ogg")
	var pv := NodePath("_Pivot")
	var swing := [[0.0, 24.0, 0.55], [0.55, -17.0, 0.9], [1.45, 11.0, 0.85], [2.3, -6.0, 0.8], [3.1, 2.5, 0.7], [3.8, 0.0, 0.8]]
	for k in swing:
		out.append(SeqStep.tw(k[0], pv, "rotation_degrees:x", k[1], k[2], null, Tween.TRANS_SINE, Tween.EASE_IN_OUT))
	if strike:
		out.append(SeqStep.snd(0.45, NodePath("_Pivot/Strike"), strike, 0.0, 1.0, 14.0))
		out.append(SeqStep.snd(1.35, NodePath("_Pivot/Strike"), strike, -9.0, 1.0, 14.0))
	if answer:
		for i in answers.size():
			var s := SeqStep.snd(0.45 + answer_delay + i * answer_gap, NodePath("_Answer%d" % i), answer, answer_volume_db, 0.84 + 0.09 * i, 160.0)
			out.append(s)
	return out
