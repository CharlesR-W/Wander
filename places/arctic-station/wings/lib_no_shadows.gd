extends Node3D
## Library wing helper: turns off shadow casting for every mesh built under this node, once, after
## the kit nodes below have built (ShelfRun has no cast-shadow option; the lower runs stand in the
## snow's shadow anyway and the sun-shadow pass of 70 shelf runs cost ~10 ms on the UHD 630).
## No per-frame cost.

func _ready() -> void:
	_apply.call_deferred()

func _apply() -> void:
	_walk(self)

func _walk(n: Node) -> void:
	for c in n.get_children(true):
		if c is GeometryInstance3D:
			(c as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_walk(c)
