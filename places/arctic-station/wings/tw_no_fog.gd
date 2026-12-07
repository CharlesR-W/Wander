extends Node
## Tower: lamps inside the glass lookout must not light the storm's volumetric fog outside the glass (at
## night the panes glowed amber instead of going dark). Sets `light_volumetric_fog_energy` on every Light3D
## under `targets`, including a Fixture's internal light, and keeps it set if the Fixture rebuilds its light.
## Polls twice a second; no kit change.

@export var targets: Array[NodePath] = []
@export var fog_energy := 0.0

var _t := 0.0


func _ready() -> void:
	_apply()


func _process(delta: float) -> void:
	_t += delta
	if _t < 0.5: return
	_t = 0.0
	_apply()


func _apply() -> void:
	for p in targets:
		var n := get_node_or_null(p)
		if n: _walk(n)


func _walk(n: Node) -> void:
	if n is Light3D and (n as Light3D).light_volumetric_fog_energy != fog_energy:
		(n as Light3D).light_volumetric_fog_energy = fog_energy
	for c in n.get_children(true):
		_walk(c)
