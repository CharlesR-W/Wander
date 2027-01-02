@tool
extends MultiMeshInstance3D
## A woven plane of ferrite cores, alternately leaning left and right, `side` x `side` at `pitch` metres, centred on the origin, facing +Z.
@export var side := 32
@export var pitch := 0.020
func _ready() -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = load("res://places/armillary/props/sun/mesh/core.obj")
	mm.instance_count = side * side
	for j in side:
		for i in side:
			var b := Basis(Vector3(0, 0, 1), PI / 4 if (i + j) % 2 == 0 else -PI / 4)
			mm.set_instance_transform(j * side + i, Transform3D(b, Vector3(i - (side - 1) * 0.5, j - (side - 1) * 0.5, 0) * pitch))
	multimesh = mm
	material_override = load("res://places/armillary/props/sun/mats/ferrite_core.tres")
