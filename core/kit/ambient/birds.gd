@tool
class_name Birds
extends Node3D
## Birds in the sky, one MultiMesh draw, all motion in core/kit/ambient/birds.gdshader (no per-bird nodes,
## no CPU per frame). docs/recipes/ambient-life.md. Put the node where the birds should circle (its
## position is the centre of their path; y is their height above it, so place it 30-120 m up).
## `kind`:
##  - "flock": rooks or starlings wheeling together on a wandering loop, trailing and bunching.
##  - "gulls": a few birds each circling loosely, gliding with bursts of flaps (a coast, a cliff top).
##  - "raptor": one big bird soaring in slow wide circles, wings in a shallow V.
## Presets set everything below; change `count`, `radius` and `span` after choosing a kind.
## Cost: one draw of count x 6 triangles, unshadowed.

@export_enum("flock", "gulls", "raptor") var kind := "flock":
	set(v):
		kind = v
		_preset()
		_rebuild()
@export var count := 28:
	set(v): count = v; _rebuild()
## m, size of the path (flock loop radius, each gull's circle).
@export var radius := 70.0:
	set(v): radius = v; _apply()
## Wingspan, m (rook 0.9, starling 0.4, herring gull 1.4, buzzard 1.2, eagle 2).
@export var span := 0.9:
	set(v): span = v; _rebuild()
## m/s along the path.
@export var speed := 10.0:
	set(v): speed = v; _apply()
## Flock: spread of the formation (m). Gulls: spread of the circle centres.
@export var spread := Vector3(14, 4, 14):
	set(v): spread = v; _rebuild()
@export var body_color := Color(0.05, 0.05, 0.06):
	set(v): body_color = v; _apply()
@export var wing_color := Color(0.045, 0.045, 0.05):
	set(v): wing_color = v; _apply()
@export var under_color := Color(0.07, 0.07, 0.08):
	set(v): under_color = v; _apply()
@export var seed := 1:
	set(v): seed = v; _rebuild()

const SHADER := preload("res://core/kit/ambient/birds.gdshader")

var _mmi: MultiMeshInstance3D
var _mat: ShaderMaterial
var _quiet := false
var _params := {}


func _preset() -> void:
	if _quiet: return
	_quiet = true
	match kind:
		"flock":
			count = 28; radius = 70.0; span = 0.9; speed = 10.0; spread = Vector3(14, 4, 14)
			body_color = Color(0.05, 0.05, 0.06); wing_color = Color(0.045, 0.045, 0.05); under_color = Color(0.07, 0.07, 0.08)
			_params = {"mode": 0, "flap_hz": 3.6, "flap_deg": 40.0, "glide": 0.0, "dihedral_deg": 4.0, "rise": 10.0}
		"gulls":
			count = 6; radius = 35.0; span = 1.4; speed = 7.0; spread = Vector3(60, 10, 40)
			body_color = Color(0.85, 0.86, 0.86); wing_color = Color(0.62, 0.64, 0.66); under_color = Color(0.82, 0.83, 0.84)
			_params = {"mode": 1, "flap_hz": 2.6, "flap_deg": 30.0, "glide": 0.55, "dihedral_deg": 6.0, "rise": 5.0}
		"raptor":
			count = 1; radius = 45.0; span = 1.6; speed = 7.0; spread = Vector3(0, 0, 0)
			body_color = Color(0.17, 0.12, 0.08); wing_color = Color(0.14, 0.1, 0.07); under_color = Color(0.32, 0.27, 0.22)
			_params = {"mode": 2, "flap_hz": 2.0, "flap_deg": 22.0, "glide": 0.93, "dihedral_deg": 9.0, "rise": 4.0}
	_quiet = false


func _ready() -> void:
	if _params.is_empty():
		var keep := [count, radius, span, speed, spread, body_color, wing_color, under_color]
		_preset()
		# keep values set in the scene over the preset's
		_quiet = true
		count = keep[0]; radius = keep[1]; span = keep[2]; speed = keep[3]; spread = keep[4]
		body_color = keep[5]; wing_color = keep[6]; under_color = keep[7]
		_quiet = false
	_rebuild()


## Body (a thin diamond) and two wings, facing -Z, span 1 m (scaled by `span`); UV.x = signed span.
static func _bird_mesh(s: float) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var h := s * 0.5
	var L := s * 0.36   # body length
	var tri := func(a: Vector3, b: Vector3, c: Vector3, u: float) -> void:
		for p in [a, b, c]:
			st.set_normal(Vector3.UP)
			st.set_uv(Vector2(u * absf(p.x) / h if u != 0.0 else 0.0, 0))
			st.add_vertex(p)
	# body: head forward (-Z), tail back
	tri.call(Vector3(0, 0, -L * 0.55), Vector3(s * 0.035, 0, 0), Vector3(-s * 0.035, 0, 0), 0.0)
	tri.call(Vector3(s * 0.035, 0, 0), Vector3(0, 0, L * 0.45), Vector3(-s * 0.035, 0, 0), 0.0)
	tri.call(Vector3(0, 0, L * 0.3), Vector3(s * 0.07, 0, L * 0.55), Vector3(-s * 0.07, 0, L * 0.55), 0.0)
	for side in [-1.0, 1.0]:
		var r0 := Vector3(side * s * 0.035, 0, -L * 0.12)
		var r1 := Vector3(side * s * 0.035, 0, L * 0.12)
		var mid_f := Vector3(side * h * 0.55, 0, -L * 0.14)
		var mid_b := Vector3(side * h * 0.55, 0, L * 0.18)
		var tip := Vector3(side * h, 0, L * 0.2)
		tri.call(r0, mid_f, r1, side)
		tri.call(r1, mid_f, mid_b, side)
		tri.call(mid_f, tip, mid_b, side)
	return st.commit()


func _rebuild() -> void:
	if not is_inside_tree() or _quiet: return
	if _mmi == null:
		_mmi = MultiMeshInstance3D.new()
		_mmi.name = "_Birds"
		_mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(_mmi, false, Node.INTERNAL_MODE_FRONT)
		_mat = ShaderMaterial.new()
		_mat.shader = SHADER
		_mmi.material_override = _mat
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = _bird_mesh(span)
	mm.instance_count = count
	var rng := RandomNumberGenerator.new()
	rng.seed = seed * 7717 + 5
	for i in count:
		mm.set_instance_transform(i, Transform3D.IDENTITY)
		var slot := Vector3(rng.randf_range(-1, 1) * spread.x * 0.5, rng.randf_range(-1, 1) * spread.y * 0.5, rng.randf_range(-1, 1) * spread.z * 0.5)
		mm.set_instance_custom_data(i, Color(slot.x, slot.y, slot.z, rng.randf()))
	_mmi.multimesh = mm
	_apply()


func _apply() -> void:
	if _mat == null or _quiet: return
	for k in _params: _mat.set_shader_parameter(k, _params[k])
	_mat.set_shader_parameter("radius", radius)
	_mat.set_shader_parameter("speed", speed)
	_mat.set_shader_parameter("body_color", body_color)
	_mat.set_shader_parameter("wing_color", wing_color)
	_mat.set_shader_parameter("under_color", under_color)
	_mat.set_shader_parameter("time_offset", float(seed) * 37.0)
	# the shader moves every vertex: tell the culler where the birds can be
	var r := radius * 1.6 + spread.length() + 10.0
	var hgt: float = float(_params.get("rise", 10.0)) * 1.5 + spread.y + 10.0
	_mmi.custom_aabb = AABB(Vector3(-r, -hgt, -r), Vector3(r * 2.0, hgt * 2.0, r * 2.0))
