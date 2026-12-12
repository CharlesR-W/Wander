class_name FallReturn
extends VoidReturn
## VoidReturn for a pit inside a level (a crevasse, a shaft) rather than a void below the world: the
## player is brought back when inside any of this node's Area3D children (give each a CollisionShape3D
## box filling the pit bottom), not below `fall_y`. Same safe-spot memory, fade and harness rule as
## VoidReturn (core/kit/isles/void_return.gd). One node per place; add an Area3D per pit.
## Put barriers (railings, berms) on the edges first: this is the backstop.

var _areas: Array[Area3D] = []


func _ready() -> void:
	super()
	for c in get_children():
		if c is Area3D:
			(c as Area3D).monitorable = false
			_areas.append(c)


func _fallen() -> bool:
	for a in _areas:
		if a.overlaps_body(_player): return true
	return false
