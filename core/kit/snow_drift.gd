@tool
class_name SnowDrift
extends Node3D
## A walkable snow drift mesh with trimesh collision and footstep meta "snow".
## kinds:
##  bank  — banked against a wall. Origin = the base of the wall's OUTSIDE face, at ground level,
##          centre of the drift; the wall is at local z = 0 and the drift spreads toward +Z.
##          A vertical cap at z = 0 closes it, so through glass you see a wall of packed snow.
##          Keep `length` within the wall: past the wall's end the cap would stand in the open.
##  dune  — free-standing ridge along X: gentle windward side toward -Z, steeper lee toward +Z.
##  mound — rounded heap, `length` across X and 2 x `reach` across Z.
## On a Snowfield (any node in group "snowfield") the drift sits on the rolling ground: heights are
## offsets above it and the edges blend into its shading. Move a drift in the editor: re-open the
## scene (or touch a property) to re-fit it.
## Steepest slope is about 1.5 x height / reach (dune lee: / (reach x lee)); it warns above ~38
## degrees, which the player can't climb. The edges sink `sink` m below ground, so put drifts on
## flat ground (Snowfield.flat_areas) and they merge into it.

@export_enum("bank", "dune", "mound") var kind := "bank":
	set(v): kind = v; _queue()
@export var length := 8.0:
	set(v): length = v; _queue()
@export var reach := 5.0:
	set(v): reach = v; _queue()
@export var height := 1.5:
	set(v): height = v; _queue()
## Metres at each end over which the drift tapers down (bank/dune); at least 2.2 x height.
@export var taper := 3.0:
	set(v): taper = v; _queue()
## Dune lee side as a fraction of reach.
@export_range(0.3, 1.0) var lee := 0.6:
	set(v): lee = v; _queue()
## Wind-sculpted irregularity, metres.
@export var roughness := 0.12:
	set(v): roughness = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var sink := 0.04:
	set(v): sink = v; _queue()
@export var cell := 0.35:
	set(v): cell = maxf(v, 0.1); _queue()
@export var material: Material:
	set(v): material = v; _queue()
## Sit on the Snowfield's rolling ground. Turn off for snow on roofs, ledges and anything raised.
@export var follow_ground := true:
	set(v): follow_ground = v; _queue()
@export var collision := true:
	set(v): collision = v; _queue()
@export var footstep := "snow":
	set(v): footstep = v; set_meta("footstep", v)

var _queued := false
var _noise := FastNoiseLite.new()


func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _end(x: float) -> float:
	# never steeper than ~34 degrees along the drift either, however short the taper asked for
	return smoothstep(0.0, maxf(taper, height * 2.2), length * 0.5 - absf(x))


## Height above the ground (local y) at local (x, z); -sink outside the footprint.
func height_at(x: float, z: float) -> float:
	var p := _profile(x, z)
	var n := _noise.get_noise_2d(x, z) * roughness * smoothstep(0.0, 0.3, p)
	return lerpf(-sink, height, p) + n


func _profile(x: float, z: float) -> float:
	var p := 0.0
	match kind:
		"bank":
			var e := _end(x)
			var r := reach * (0.45 + 0.55 * e)
			p = (1.0 - smoothstep(0.0, 1.0, z / r)) * e
		"dune":
			var e := _end(x)
			var r := reach * (0.5 + 0.5 * e)
			var t := -z / r if z < 0.0 else z / (r * lee)
			p = (1.0 - smoothstep(0.0, 1.0, t)) * e
		"mound":
			var t := Vector2(x / (length * 0.5), z / reach).length()
			p = 1.0 - smoothstep(0.0, 1.0, t)
	return p


func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.has_meta("_drift"): c.free()
	_noise.seed = seed
	_noise.frequency = 0.35
	_noise.fractal_octaves = 2
	var z0 := 0.0 if kind == "bank" else -reach
	var z1 := reach if kind != "dune" else reach * lee
	if kind == "bank": z0 = -0.04   # tuck into the wall
	var nx := maxi(2, ceili(length / cell))
	var nz := maxi(2, ceili((z1 - z0) / cell))
	var slope := 1.5 * height / (reach * (lee if kind == "dune" else 1.0))
	if rad_to_deg(atan(slope)) > 38.0:
		push_warning("SnowDrift %s: steepest slope ~%d deg; the player can't climb it (raise reach or lower height)" % [name, rad_to_deg(atan(slope))])
	var field: Node3D = null
	if is_inside_tree() and follow_ground:
		var f := get_tree().get_nodes_in_group("snowfield")
		if not f.is_empty(): field = f[0]
	var xf := global_transform if is_inside_tree() else Transform3D.IDENTITY
	var inv := xf.affine_inverse()
	var ground := func(x: float, z: float) -> float:
		if field == null: return 0.0
		return (inv * Vector3((xf * Vector3(x, 0, z)).x, field.ground_at(xf * Vector3(x, 0, z)), (xf * Vector3(x, 0, z)).z)).y
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var idx := PackedInt32Array()
	var e := cell * 0.5
	for j in nz + 1:
		for i in nx + 1:
			var x := -length * 0.5 + length * i / nx
			var z := z0 + (z1 - z0) * j / nz
			var g0: float = ground.call(x, z)
			var gx0: float = ground.call(x - e, z); var gx1: float = ground.call(x + e, z)
			var gz0: float = ground.call(x, z - e); var gz1: float = ground.call(x, z + e)
			verts.append(Vector3(x, g0 + height_at(x, z), z))
			var n := Vector3(gx0 + height_at(x - e, z) - gx1 - height_at(x + e, z), 2.0 * e, gz0 + height_at(x, z - e) - gz1 - height_at(x, z + e)).normalized()
			var ng := Vector3(gx0 - gx1, 2.0 * e, gz0 - gz1).normalized()
			# fade the normal into the ground's near the edge so there's no shading crease
			norms.append(ng.lerp(n, smoothstep(0.0, 0.25, _profile(x, z))).normalized())
	for j in nz:
		for i in nx:
			var a := j * (nx + 1) + i
			var b := a + 1
			var c := a + nx + 1
			var d := c + 1
			idx.append_array(PackedInt32Array([a, b, d, a, d, c]))
	var top_count := idx.size()
	if kind == "bank":
		# vertical cap facing the wall (-Z), from the drift's top edge down below ground
		var base := verts.size()
		for i in nx + 1:
			var v := verts[i]
			verts.append(v); norms.append(Vector3(0, 0, -1))
			verts.append(Vector3(v.x, -sink - 0.3, v.z)); norms.append(Vector3(0, 0, -1))
		for i in nx:
			var a := base + i * 2
			idx.append_array(PackedInt32Array([a, a + 1, a + 2, a + 2, a + 1, a + 3]))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	mesh.surface_set_material(0, material if material else load("res://assets/shared/materials/snow.tres"))
	var mi := MeshInstance3D.new()
	mi.set_meta("_drift", true)
	mi.mesh = mesh
	add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	if collision:
		var faces := PackedVector3Array()
		for k in top_count:
			faces.append(verts[idx[k]])
		var shape := ConcavePolygonShape3D.new()
		shape.set_faces(faces)
		var body := StaticBody3D.new()
		body.set_meta("_drift", true)
		body.set_meta("footstep", footstep)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		body.add_child(cs)
		add_child(body, false, Node.INTERNAL_MODE_FRONT)
