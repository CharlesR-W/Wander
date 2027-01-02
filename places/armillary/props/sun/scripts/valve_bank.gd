@tool
extends MultiMeshInstance3D
## A block of valves: `count` along x, up the tiers (y) and back (z), `pitch` metres apart, centred on x and standing on y = 0.
## One draw per surface. `level` warms or cools the whole block (0 = off, 1 = running); a few valves are always a little brighter or dead.
@export_enum("st", "small", "power") var kind := "st":
	set(v): kind = v; _queue()
@export var count := Vector3i(8, 1, 2):
	set(v): count = v; _queue()
@export var pitch := Vector3(0.09, 0.28, 0.12):
	set(v): pitch = v; _queue()
## Tiers to leave out (a chassis that has been pulled).
@export var skip_tiers: PackedInt32Array = []:
	set(v): skip_tiers = v; _queue()
@export_range(0.0, 2.0) var level := 1.0:
	set(v): level = v; set_instance_shader_parameter("level", v)
## Share of valves that are dark.
@export_range(0.0, 0.3) var dead := 0.02:
	set(v): dead = v; _queue()
@export var random_seed := 1:
	set(v): random_seed = v; _queue()
static var _meshes := {}
var _queued := false

func _ready() -> void:
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_build()

func _queue() -> void:
	if is_inside_tree() and not _queued:
		_queued = true
		_build.call_deferred()

static func valve_mesh(k: String) -> Mesh:
	if not _meshes.has(k):
		var dir := "res://places/armillary/props/sun/"
		var m: ArrayMesh = (load(dir + "mesh/valve_%s.obj" % k) as ArrayMesh).duplicate()
		var mats := ["valve_base", "valve_anode", "valve_getter", "valve_glow", "valve_glass"]
		for i in m.get_surface_count():
			m.surface_set_material(i, load(dir + "mats/%s.tres" % mats[i]))
		_meshes[k] = m
	return _meshes[k]

func _build() -> void:
	_queued = false
	var rng := RandomNumberGenerator.new()
	rng.seed = random_seed
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = valve_mesh(kind)
	var tiers := []
	for j in count.y:
		if not skip_tiers.has(j): tiers.append(j)
	mm.instance_count = count.x * tiers.size() * count.z
	var i := 0
	for j: int in tiers:
		for k in count.z:
			for a in count.x:
				var b := Basis(Vector3.UP, rng.randf() * TAU).rotated(Vector3.RIGHT, rng.randf_range(-0.012, 0.012))
				mm.set_instance_transform(i, Transform3D(b, Vector3((a - (count.x - 1) * 0.5) * pitch.x, j * pitch.y, -k * pitch.z)))
				var g := rng.randf_range(0.8, 1.05)
				if rng.randf() < dead: g = 0.0
				mm.set_instance_custom_data(i, Color(g, rng.randf(), 0, 0))
				i += 1
	multimesh = mm
	set_instance_shader_parameter("level", level)
