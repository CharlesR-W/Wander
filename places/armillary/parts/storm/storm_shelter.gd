@tool
class_name StormShelter
extends Node3D
## A volume the storm's rain stays out of. Put one wherever a room is not an `Indoors` box (those are
## found automatically): a tilted drum, the Sun globe, a curved stretch of a ring. May move and turn.
##   box    size = full width, height, depth, centred on the node
##   drum   size.x = diameter, size.y = length along the node's y
##   globe  size.x = diameter
##   ring   size.x = diameter of the centre line, size.y = height, size.z = radial width; axis = node's y
@export_enum("box", "drum", "globe", "ring") var shape := 0
@export var size := Vector3(6, 3, 6)

func _enter_tree() -> void: add_to_group("storm_shelter")

func packed() -> PackedFloat32Array:
	match shape:
		1: return [1.0, size.x * 0.5, size.y * 0.5, 0.0]
		2: return [2.0, size.x * 0.5, 0.0, 0.0]
		3: return [3.0, size.x * 0.5, size.y * 0.5, size.z * 0.5]
	return [0.0, size.x * 0.5, size.y * 0.5, size.z * 0.5]

## Nothing farther than this from the node can be inside (to choose the nearest volumes).
func reach() -> float: return size.x * 0.5 + (size.z * 0.5 if shape == 3 else 0.0) if shape > 1 else size.length() * 0.5
