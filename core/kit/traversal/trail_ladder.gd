@tool
class_name TrailLadder
extends Node3D
## A climbable ladder for outdoor routes (docs/recipes/traversal.md): a pole ladder of two rough
## timber rails and lashed rungs, or iron staples set straight into a rock face ("rungs").
## Same placement as the kit's steel ladder (core/kit/ladder.gd): origin = the ground point at the
## centre of the foot; you climb on its +Z face (stand at +Z, face -Z); the landing it reaches is
## `height` up, starting `standoff` behind it (toward -Z): put it against a cliff lip or deck edge.
## The climbing itself is core/kit/ladder.gd, built inside with its steel mesh hidden, so the
## player controller mounts it (walk into the face, or step down onto it looking down from the
## top; jump lets go) and `wander walk` routes up and down it through its navigation link.
const TM = preload("res://core/kit/traversal/timber_mesh.gd")
const LADDER = preload("res://core/kit/ladder.gd")

@export var height := 4.0:
	set(v): height = v; _queue()
@export var width := 0.5:
	set(v): width = v; _queue()
@export var standoff := 0.25:             ## gap from the ladder to the lip/deck edge behind it
	set(v): standoff = v; _queue()
@export var extension := 1.0:             ## rails continue this far above the landing (handholds)
	set(v): extension = v; _queue()
@export var rung_spacing := 0.3:
	set(v): rung_spacing = v; _queue()
@export_enum("poles", "rungs") var style := "poles":
	set(v): style = v; _queue()
@export var timber_material: Material:    ## trail_timber_dark.tres
	set(v): timber_material = v; _queue()
@export var iron_material: Material:      ## trail_iron.tres (rungs style, pins and lashings)
	set(v): iron_material = v; _queue()
@export var rope_material: Material:      ## trail_rope.tres (lashings)
	set(v): rope_material = v; _queue()
@export var climbable := true:
	set(v): climbable = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var _queued := false

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _rebuild() -> void:
	_queued = false
	TM.clear(self)
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	var m := TM.new()
	var hw := width * 0.5
	var top := height + extension
	var nr := maxi(1, floori(height / rung_spacing + 0.01))
	var sp := height / nr
	if style == "poles":
		for sx: float in [-1.0, 1.0]:
			var lean := Vector3(rng.randf_range(-0.015, 0.015), 0, 0)
			m.pole("timber", Vector3(sx * hw, -0.15, 0), Vector3(sx * hw, top, 0) + lean, 0.045, 7)
			# the rails are spiked to the lip with an iron pin and a short rope tie
			m.tube("iron", Vector3(sx * hw, height + 0.05, 0), Vector3(sx * hw, height + 0.05, -standoff - 0.1), 0.012, 5, true)
		for j in range(1, nr + 1):
			var y := sp * j - 0.03
			var tilt := rng.randf_range(-0.015, 0.015)
			m.pole("timber", Vector3(-hw - 0.03, y - tilt, 0.03), Vector3(hw + 0.03, y + tilt, 0.03), 0.022 + rng.randf_range(0.0, 0.005), 6)
			for sx: float in [-1.0, 1.0]:   # lashing round each joint
				m.tube("rope", Vector3(sx * hw, y - 0.035, 0.0), Vector3(sx * hw, y + 0.035, 0.0), 0.053, 6)
	else:
		# U-shaped iron staples into the rock, no rails; a pair of hand staples over the lip
		for j in range(1, nr + 1):
			var y := sp * j - 0.03
			var a := Vector3(-hw * 0.7, y, -0.25); var b := Vector3(hw * 0.7, y, -0.25)
			m.tube("iron", a, a + Vector3(0, 0, 0.27), 0.013, 6)
			m.tube("iron", b, b + Vector3(0, 0, 0.27), 0.013, 6)
			m.tube("iron", a + Vector3(0, 0, 0.26), b + Vector3(0, 0, 0.26), 0.014, 6)
		for sx: float in [-1.0, 1.0]:
			var p := Vector3(sx * hw * 0.8, height + 0.05, -standoff - 0.2)
			m.tube("iron", p, p + Vector3(0, 0.55, 0), 0.016, 6)
			m.tube("iron", p + Vector3(0, 0.55, 0), p + Vector3(0, 0.55, 0.25), 0.016, 6)
			m.tube("iron", p + Vector3(0, 0.55, 0.25), Vector3(sx * hw * 0.8, height - 0.3, 0.0), 0.016, 6)
	m.commit(self, {"timber": timber_material, "iron": iron_material, "rope": rope_material}, true, timber_material)
	# the climbing mechanism: the kit ladder, its own mesh hidden
	var l := Node3D.new()
	l.name = "_Climb"
	l.set_script(LADDER)
	l.height = height
	l.width = width
	l.standoff = standoff
	l.extension = extension
	l.climbable = climbable
	l.cast_shadows = false
	add_child(l, false, Node.INTERNAL_MODE_FRONT)
	for c in l.get_children(true):
		if c is MeshInstance3D:
			c.visible = false
