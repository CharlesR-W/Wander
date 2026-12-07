@tool
extends Node3D
## Fixed steel ladder (white steel stiles + round rungs) with a gooseneck over the top and wall
## stand-off brackets. Origin = floor point at the centre of the ladder's foot; the ladder stands
## in the XY plane and you climb on its +Z face (stand at +Z, face -Z). The landing it reaches is
## `height` up, starting `standoff` behind the ladder (toward -Z): put it against a deck edge or wall.
## Solid: a thin collision box, so you can't walk through it. `climbable`: an Area3D in front tells
## the player controller it may mount from the climb face. Forward climbs, looking down descends.
const SteelMesh = preload("res://core/kit/steel_mesh.gd")

@export var height := 2.4:
	set(v): height = v; _queue()
@export var width := 0.45:            ## between stile centres
	set(v): width = v; _queue()
@export var rung_spacing := 0.28:
	set(v): rung_spacing = v; _queue()
@export var standoff := 0.18:         ## gap from ladder to the wall/deck edge behind it
	set(v): standoff = v; _queue()
@export var extension := 1.0:         ## stiles continue this far above the landing (handholds)
	set(v): extension = v; _queue()
@export var material: Material:       ## white_steel.tres
	set(v): material = v; _queue()
@export var climbable := true:
	set(v): climbable = v; _queue()
@export var cast_shadows := true:
	set(v): cast_shadows = v; _queue()

var _queued := false

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _rebuild() -> void:
	_queued = false
	SteelMesh.clear(self)
	var m := SteelMesh.new()
	var hw := width / 2.0
	var top := height + extension
	for sx in [-1.0, 1.0]:
		var x: float = sx * hw
		m.box("steel", Vector3(x, top / 2.0, 0), Vector3(0.016, top, 0.065))            # stile
		m.box("steel", Vector3(x, 0.005, 0), Vector3(0.1, 0.01, 0.12))                   # foot plate
		# gooseneck: over the top and down onto the landing
		var zb := -standoff - 0.07   # lands just inside the deck edge, clear of the walking width
		m.beam("steel", Vector3(x, top - 0.02, 0.03), Vector3(x, top - 0.02, zb), 0.016, 0.05)
		m.box("steel", Vector3(x, height + (top - height) / 2.0, zb), Vector3(0.016, top - height, 0.05))
		# stand-off brackets every ~1.5 m
		var nb := maxi(1, floori(height / 1.5))
		for j in nb:
			var y := height * (j + 0.5) / nb
			m.beam("steel", Vector3(x, y, -0.03), Vector3(x, y, -standoff), 0.05, 0.01)
	var nr := maxi(1, floori(height / rung_spacing + 0.01))
	var sp := height / nr
	for j in range(1, nr + 1):
		var y := sp * j - 0.02
		m.tube("steel", Vector3(-hw, y, 0), Vector3(hw, y, 0), 0.013, 6)
	m.commit(self, {"steel": material}, cast_shadows, material)
	SteelMesh.boxes_body(self, [{"pos": Vector3(0, height / 2.0, -0.02), "size": Vector3(width + 0.06, height, 0.1)}], "metal", "_Body")
	if climbable and not Engine.is_editor_hint():
		var area := Area3D.new()
		area.name = "_Climb"
		var cs := CollisionShape3D.new()
		var bs := BoxShape3D.new()
		bs.size = Vector3(width + 0.3, height + 0.9, 0.6)
		cs.shape = bs
		cs.position = Vector3(0, (height + 0.9) / 2.0, 0.3)
		area.add_child(cs)
		# The handholds are reachable from the deck as well as from the climb face.
		var landing := CollisionShape3D.new()
		var landing_box := BoxShape3D.new()
		landing_box.size = Vector3(width + 0.3, 0.9, standoff + 0.45)
		landing.shape = landing_box
		landing.position = Vector3(0, height + 0.45, -landing_box.size.z / 2.0)
		area.add_child(landing)
		area.body_entered.connect(_on_enter)
		area.body_exited.connect(_on_exit)
		add_child(area, false, Node.INTERNAL_MODE_FRONT)

func _on_enter(body: Node) -> void:
	if body.has_method("enter_ladder_area"):
		body.enter_ladder_area(self)

func _on_exit(body: Node) -> void:
	if body.has_method("leave_ladder_area"):
		body.leave_ladder_area(self)
