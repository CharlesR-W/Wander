@tool
extends MultiMeshInstance3D
## Icicle fringe: tapered ice cones hanging from a polyline (a ledge lip, a cave crown, the top of a
## frozen fall), or standing on it as spikes (`up = true`). One MultiMesh, one draw call, no collision.
## `points` are in this node's local space. Cones are scattered along the line at random with
## lengths between `length_min` and `length_max`, skewed short by `length_bias` (> 1 = mostly short,
## a few long). Root radius is `thickness` × length, so long icicles are thicker.
## Built at load from `seed`, so it never needs saving. Default material: icicle.tres (faintly emissive blue-white).

@export var points := PackedVector3Array():
	set(v): points = v; _rebuild()
@export var count := 60:
	set(v): count = v; _rebuild()
@export var length_min := 0.3:
	set(v): length_min = v; _rebuild()
@export var length_max := 2.5:
	set(v): length_max = v; _rebuild()
@export var length_bias := 2.0:
	set(v): length_bias = v; _rebuild()
@export var thickness := 0.07:
	set(v): thickness = v; _rebuild()
@export var spread := 0.3:   # random sideways/forward offset from the line, metres
	set(v): spread = v; _rebuild()
@export var up := false:
	set(v): up = v; _rebuild()
@export var seed := 1:
	set(v): seed = v; _rebuild()
## Cast shadows (off by default; turn on where a shadowed light grazes the fringe, so the icicles
## throw long shadows on the ice behind them).
@export var cast_shadows := false:
	set(v): cast_shadows = v; _rebuild()

const DEFAULT_MAT := "res://assets/shared/materials/icicle.tres"


func _ready() -> void:
	_rebuild()


func _rebuild() -> void:
	if not is_inside_tree() or points.size() < 1:
		return
	var cone := CylinderMesh.new()
	cone.top_radius = 1.0
	cone.bottom_radius = 0.04
	cone.height = 1.0
	cone.radial_segments = 7
	cone.rings = 2
	if material_override == null:
		material_override = load(DEFAULT_MAT)
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# Cumulative lengths for uniform sampling along the polyline.
	var cum: Array[float] = [0.0]
	for i in range(1, points.size()):
		cum.append(cum[i - 1] + points[i].distance_to(points[i - 1]))
	var total: float = cum[cum.size() - 1]
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = cone
	mm.instance_count = count
	for k in count:
		var p: Vector3 = points[0]
		if points.size() > 1:
			var s := rng.randf() * total
			var i := 1
			while i < cum.size() - 1 and cum[i] < s:
				i += 1
			var seg: float = maxf(cum[i] - cum[i - 1], 0.0001)
			p = points[i - 1].lerp(points[i], (s - cum[i - 1]) / seg)
		p += Vector3(rng.randf_range(-spread, spread), 0.0, rng.randf_range(-spread, spread))
		var l := lerpf(length_min, length_max, pow(rng.randf(), length_bias))
		var r := thickness * l * rng.randf_range(0.7, 1.3)
		var b := Basis.from_scale(Vector3(r, l, r))
		var tilt := Basis.from_euler(Vector3(rng.randf_range(-0.05, 0.05), rng.randf() * TAU, rng.randf_range(-0.05, 0.05)))
		if up:
			b = Basis(Vector3.RIGHT, PI) * b
			mm.set_instance_transform(k, Transform3D(tilt * b, p + Vector3(0, l * 0.5, 0)))
		else:
			mm.set_instance_transform(k, Transform3D(tilt * b, p - Vector3(0, l * 0.5, 0)))
	multimesh = mm
