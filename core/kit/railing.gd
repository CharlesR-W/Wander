@tool
extends Node3D
## Post-and-rail balustrade (white steel tube), with a thin invisible collision wall 1.2 m high so
## the player can't fall through. Origin = the walking surface under the rail line.
## Straight run of `length` toward -Z, or, if `points` has >= 2 entries, along that local polyline
## (each point = walking surface at the rail; slopes allowed, e.g. a stair's nosing line).
## One mesh, one draw call for the whole run. See also Walkway/SteelStairs, which build their own.
const SteelMesh = preload("res://core/kit/steel_mesh.gd")

@export var length := 4.0:
	set(v): length = v; _queue()
@export var points := PackedVector3Array():
	set(v): points = v; _queue()
@export var height := 1.05:              ## top of the handrail above the walking surface
	set(v): height = v; _queue()
@export var mid_rails := 2:               ## horizontal knee rails (ignored with balusters)
	set(v): mid_rails = v; _queue()
@export var balusters := false:           ## vertical bars every `baluster_spacing` instead
	set(v): balusters = v; _queue()
@export var baluster_spacing := 0.12:
	set(v): baluster_spacing = v; _queue()
@export var post_spacing := 1.4:
	set(v): post_spacing = v; _queue()
@export var toe_board := true:            ## 100 mm kick plate at the foot
	set(v): toe_board = v; _queue()
@export var material: Material:           ## e.g. assets/shared/materials/white_steel.tres
	set(v): material = v; _queue()
@export var collision := true:
	set(v): collision = v; _queue()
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
	var pts := points if points.size() >= 2 else PackedVector3Array([Vector3.ZERO, Vector3(0, 0, -length)])
	var m := SteelMesh.new()
	m.railing(pts, {"height": height, "mid_rails": mid_rails, "balusters": balusters,
		"baluster_spacing": baluster_spacing, "post_spacing": post_spacing, "toe_board": toe_board,
		"collision": collision})
	m.commit(self, {"steel": material}, cast_shadows)
	m.commit_collision(self)
