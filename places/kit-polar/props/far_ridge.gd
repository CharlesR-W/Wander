@tool
extends Node3D
## Testbed backdrop: a distant ridge (polygon in local XY, extruded `depth` along -Z), drawn as a raw
## RenderingServer instance so `walk` navmesh baking ignores it (a 1.4 km CSG stalls the bake).

@export var polygon := PackedVector2Array():
	set(v): polygon = v; _rebuild()
@export var depth := 60.0:
	set(v): depth = v; _rebuild()
@export var material: Material:
	set(v): material = v; _rebuild()

var _rid := RID()
var _mesh: ArrayMesh


func _ready() -> void:
	set_notify_transform(true)
	_rebuild()


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE or what == NOTIFICATION_EXIT_TREE:
		_free()
	elif what == NOTIFICATION_TRANSFORM_CHANGED and _rid.is_valid():
		RenderingServer.instance_set_transform(_rid, global_transform)


func _free() -> void:
	if _rid.is_valid():
		RenderingServer.free_rid(_rid)
		_rid = RID()


func _rebuild() -> void:
	if not is_inside_tree() or polygon.size() < 3: return
	_free()
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tris := Geometry2D.triangulate_polygon(polygon)
	for i in range(0, tris.size(), 3):   # front face (z = 0, facing +Z)
		for k in [0, 2, 1]:
			var p := polygon[tris[i + k]]
			st.add_vertex(Vector3(p.x, p.y, 0))
	var n := polygon.size()
	for i in n:   # sides
		var a := polygon[i]; var b := polygon[(i + 1) % n]
		var q := [Vector3(a.x, a.y, 0), Vector3(b.x, b.y, 0), Vector3(b.x, b.y, -depth), Vector3(a.x, a.y, -depth)]
		for k in [0, 2, 1, 0, 3, 2]: st.add_vertex(q[k])
	st.generate_normals()
	_mesh = st.commit()
	if material: _mesh.surface_set_material(0, material)
	_rid = RenderingServer.instance_create2(_mesh.get_rid(), get_world_3d().scenario)
	RenderingServer.instance_set_transform(_rid, global_transform)
