@tool
class_name Relic
extends Node3D
## Base of every relic (docs/recipes/relics.md): big built things standing in a landscape that show
## somebody made them for a purpose, and what became of them. Built at load from the exported
## parameters (children are generated, never saved). Shared options:
##   `stuff`  what it is made of (RelicLook.STUFF: stone, sandstone, basalt, marble, rubble, bronze,
##            brass, iron, timber, concrete); some relics have a second `trim` stuff for metalwork.
##   `age`    kept / abandoned / ancient: the same piece cared for, left, or very old.
##   `cover`  none / moss / sand / snow / ash, `cover_amount` 0..1 (caps on tops, drift at the base).
##   `state`  where a relic has one: intact / broken / fallen (see each script's header).
## Moving parts are driven by a float property on the relic itself (`open_amount`, `swing`, `lit`,
## `hoist`, `lit_count`...), so an AnimationPlayer, a Tween or the events kit can animate the root
## without knowing its generated children; each relic also has a method or two (`open()`, `ring()`).

@export_enum("kept", "abandoned", "ancient") var age := 1:
	set(v): age = v; _queue()
@export_enum("none", "moss", "sand", "snow", "ash") var cover := 0:
	set(v): cover = v; _queue()
@export_range(0.0, 1.0) var cover_amount := 0.6:
	set(v): cover_amount = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var collide := true:
	set(v): collide = v; _queue()
@export var footstep := "stone":
	set(v): footstep = v; set_meta("footstep", v)
## Beyond this distance (m) the relic's small detail parts (meshes under `Detail`) are not drawn. 0 = always.
@export var detail_range := 140.0:
	set(v): detail_range = v; _queue()

var _queued := false
var _built: Array[Node] = []
var _body: StaticBody3D
var rng := RandomNumberGenerator.new()


func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild()


func _queue() -> void:
	if not is_inside_tree() or _queued:
		return
	_queued = true
	_rebuild.call_deferred()


func _rebuild() -> void:
	_queued = false
	for n in _built:
		if is_instance_valid(n):
			n.queue_free()
			remove_child(n)
	_built.clear()
	_body = null
	rng.seed = seed
	_build()
	_after_build()


## Override: build meshes with `new_mesh()` + `add_mesh()`, colliders with `col_box()` etc.
func _build() -> void:
	pass


## Override: re-apply the moving parts' state after a rebuild.
func _after_build() -> void:
	pass


func mat(stuff: String, moving := false, shade := 1.0) -> Material:
	return RelicLook.material(stuff, age, cover, cover_amount, moving, shade)


func new_mesh() -> RelicMesh:
	return RelicMesh.new()


## Adds a MeshInstance3D for `m` under `parent` (default: the relic). `mats` maps key -> stuff name
## (String) or a Material. `detail` = small parts, hidden beyond `detail_range`.
func add_mesh(m: RelicMesh, mats: Dictionary, parent: Node3D = null, name_ := "Mesh", detail := false, moving := false) -> MeshInstance3D:
	if m.is_empty():
		return null
	var mm := {}
	for k in m.keys:
		var v = mats.get(k, "stone")
		mm[k] = mat(v, moving) if v is String else v
	var mi := MeshInstance3D.new()
	mi.name = name_
	mi.mesh = m.commit(mm)
	if detail and detail_range > 0.0:
		mi.visibility_range_end = detail_range
		mi.visibility_range_end_margin = 15.0
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
	_own(mi, parent)
	mi.set_instance_shader_parameter("ground_y", global_position.y if is_inside_tree() else 0.0)
	return mi


func add_node(n: Node, parent: Node = null) -> Node:
	_own(n, parent)
	return n


func _own(n: Node, parent: Node) -> void:
	if parent == null or parent == self:
		add_child(n)
		_built.append(n)
	else:
		parent.add_child(n)


func body() -> StaticBody3D:
	if _body == null:
		_body = StaticBody3D.new()
		_body.name = "Body"
		_body.set_meta("footstep", footstep)
		_own(_body, null)
	return _body


func col_box(t: Transform3D, size: Vector3, parent: Node = null) -> void:
	if not collide:
		return
	var cs := CollisionShape3D.new()
	var s := BoxShape3D.new()
	s.size = size
	cs.shape = s
	cs.transform = t
	(parent if parent else body()).add_child(cs)


func col_cyl(t: Transform3D, r: float, h: float) -> void:
	if not collide:
		return
	var cs := CollisionShape3D.new()
	var s := CylinderShape3D.new()
	s.radius = r
	s.height = h
	cs.shape = s
	cs.transform = t
	body().add_child(cs)


func col_mesh(mi: MeshInstance3D) -> void:
	## Trimesh collision from a built mesh (walkable surfaces of odd shape).
	if not collide or mi == null:
		return
	var cs := CollisionShape3D.new()
	cs.shape = mi.mesh.create_trimesh_shape()
	cs.transform = mi.transform
	body().add_child(cs)


static func T(pos := Vector3.ZERO, rot_deg := Vector3.ZERO) -> Transform3D:
	## A transform from a position and Euler degrees (YXZ, as rotation_degrees).
	return Transform3D(Basis.from_euler(rot_deg * (PI / 180.0)), pos)


func ground_at(p: Vector3) -> float:
	## Ground height in this relic's local y under local point p: the place's Terrain/Snowfield (group
	## "snowfield") if there is one, else 0 (the relic's own base). Used by the polyline relics.
	if not is_inside_tree():
		return 0.0
	var g := get_tree().get_first_node_in_group("snowfield") as Node3D
	if g == null or not g.has_method("height_at"):
		return 0.0
	var w := global_transform * p
	var gl := g.to_local(w)
	var hy: float = g.height_at(gl.x, gl.z)
	return (global_transform.affine_inverse() * g.to_global(Vector3(gl.x, hy, gl.z))).y
