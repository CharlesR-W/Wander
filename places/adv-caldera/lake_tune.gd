extends Node
## adv-caldera: sets lake shader parameters the water kit does not export, here `shallow_alpha` (how much of
## the bed, and of the drowned stair, shows through shallow water; concept 1). Re-applies when WaterDrain swaps
## the surface material for its own copy. Place-local: the water kit has no export for it (yet).
@export var lake: NodePath
@export var params := {"shallow_alpha": 0.3}

var _last: Material


func _process(_delta: float) -> void:
	var lk := get_node_or_null(lake)
	if lk == null:
		return
	var s := lk.get_node_or_null("_Surface") as MeshInstance3D
	if s == null:
		return
	var m := s.material_override as ShaderMaterial
	if m == null or m == _last:
		return
	for k in params:
		m.set_shader_parameter(k, params[k])
	_last = m
