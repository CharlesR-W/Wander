@tool
extends Node3D
## Work floodlight on a tripod: two LED heads on a crossbar, visible glowing faces, one SpotLight3D
## (neutral white, unshadowed by default). Origin = floor point under the mast; heads face -Z,
## tilted down by `tilt`. Rotate the node (Y) to aim. Built at load; no per-frame cost.
## Collision: a small box round the tripod so the player can't walk through it.

@export var height := 2.1:          ## height of the heads (m)
	set(v): height = v; _queue()
@export_range(0.0, 60.0) var tilt := 18.0:   ## degrees below horizontal
	set(v): tilt = v; _queue()
@export var color := Color(1.0, 0.98, 0.95):  ## ~5800 K neutral white
	set(v): color = v; _queue()
@export_range(0.0, 40.0) var energy := 10.0:
	set(v): energy = v; _queue()
@export var light_range := 30.0:
	set(v): light_range = v; _queue()
@export_range(10.0, 89.0) var spot_angle := 70.0:
	set(v): spot_angle = v; _queue()
@export var shadows := false:
	set(v): shadows = v; _queue()
## Brightness of the glowing faces.
@export_range(0.0, 20.0) var face_glow := 6.0:
	set(v): face_glow = v; _queue()
## Volumetric-fog beam strength (0 = no visible beam in haze).
@export_range(0.0, 4.0) var beam := 0.5:
	set(v): beam = v; _queue()
@export var leg_color := Color(0.62, 0.63, 0.64)
@export var housing_color := Color(0.09, 0.09, 0.1)

var _queued := false

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _mat(c: Color, rough: float, metal := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c; m.roughness = rough; m.metallic = metal
	return m

func _mesh(parent: Node3D, mesh: Mesh, pos: Vector3, mat: Material, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh; mi.position = pos; mi.rotation_degrees = rot
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	return mi

func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.has_meta("_flood"): c.free()
	var root := Node3D.new()
	root.set_meta("_flood", true)
	add_child(root, false, Node.INTERNAL_MODE_FRONT)
	var steel := _mat(leg_color, 0.45, 0.6)
	var dark := _mat(housing_color, 0.5, 0.3)
	# tripod
	var hub_y := 0.55
	var leg := CylinderMesh.new(); leg.top_radius = 0.012; leg.bottom_radius = 0.012
	var spread := 0.42
	var leg_len := Vector2(spread, hub_y).length()
	leg.height = leg_len
	for i in 3:
		var ang := TAU * i / 3.0 + 0.3
		var foot := Vector3(cos(ang) * spread, 0.0, sin(ang) * spread)
		var mid := (foot + Vector3(0, hub_y, 0)) / 2.0
		var mi := _mesh(root, leg, mid, steel)
		var dir := (Vector3(0, hub_y, 0) - foot).normalized()
		var bx := dir.cross(Vector3.FORWARD if absf(dir.z) < 0.9 else Vector3.RIGHT).normalized()
		mi.transform = Transform3D(Basis(bx, dir, bx.cross(dir)), mid)
		var pad := CylinderMesh.new(); pad.top_radius = 0.025; pad.bottom_radius = 0.03; pad.height = 0.02
		_mesh(root, pad, foot + Vector3(0, 0.01, 0), dark)
	var mast := CylinderMesh.new(); mast.top_radius = 0.016; mast.bottom_radius = 0.02; mast.height = height - 0.1
	_mesh(root, mast, Vector3(0, (height - 0.1) / 2.0, 0), steel)
	var bar := BoxMesh.new(); bar.size = Vector3(0.62, 0.03, 0.03)
	_mesh(root, bar, Vector3(0, height - 0.08, 0), steel)
	# heads
	var head := Node3D.new()
	head.position = Vector3(0, height, 0)
	head.rotation_degrees = Vector3(-tilt, 0, 0)
	root.add_child(head)
	var glow := StandardMaterial3D.new()
	glow.albedo_color = color
	glow.emission_enabled = true; glow.emission = color
	glow.emission_energy_multiplier = face_glow
	var housing := BoxMesh.new(); housing.size = Vector3(0.26, 0.2, 0.07)
	var face := BoxMesh.new(); face.size = Vector3(0.22, 0.16, 0.006)
	var fin := BoxMesh.new(); fin.size = Vector3(0.24, 0.18, 0.025)
	var yoke := BoxMesh.new(); yoke.size = Vector3(0.3, 0.02, 0.02)
	for side in [-1.0, 1.0]:
		var hx: float = side * 0.17
		_mesh(head, housing, Vector3(hx, 0, 0), dark)
		_mesh(head, fin, Vector3(hx, 0, 0.05), dark)
		_mesh(head, face, Vector3(hx, 0, -0.036), glow)
		_mesh(head, yoke, Vector3(hx, -0.11, 0.0), steel)
	# light
	var s := SpotLight3D.new()
	s.position = Vector3(0, 0, -0.06)
	s.light_color = color
	s.light_energy = energy
	s.spot_range = light_range
	s.spot_angle = spot_angle
	s.spot_angle_attenuation = 2.5   # soft-edged pool, not a hard ellipse
	s.spot_attenuation = 0.9
	s.light_size = 0.0   # soft (PCSS) penumbra is expensive on the iGPU
	s.shadow_enabled = shadows
	s.shadow_blur = 1.5
	s.light_volumetric_fog_energy = beam
	s.light_specular = 0.6
	head.add_child(s)
	# collision
	var body := StaticBody3D.new()
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new(); box.size = Vector3(0.8, height, 0.8)
	cs.shape = box; cs.position = Vector3(0, height / 2.0, 0)
	body.add_child(cs)
	root.add_child(body)
