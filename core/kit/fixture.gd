@tool
class_name Fixture
extends Node3D
## A light WITH a visible source, so every light in a place is motivated.
## kinds:
##  panel   — recessed fluorescent ceiling panel (place at ceiling height, faces down)
##  bulb    — bare hanging bulb (place where the bulb is; draws a cord up `cord` metres)
##  lamp    — small shaded table/floor lamp glow (place at shade height)
##  window  — daylight/moonlight through a window: put it OUTSIDE the window, facing in (-Z)
##  sconce  — wall uplight (place on wall, -Z facing away from the wall)
@export_enum("panel", "bulb", "lamp", "window", "sconce") var kind := "panel":
	set(v): kind = v; _queue()
@export var color := Color(1.0, 0.95, 0.85):
	set(v): color = v; _queue()
@export_range(0.0, 16.0) var energy := 1.0:
	set(v): energy = v; _queue()
@export var light_range := 7.0:
	set(v): light_range = v; _queue()
## Brightness of the visible source relative to the light it casts. Lower it when the fixture
## face blows out to white; raise it for a glowing source that lights little.
@export_range(0.0, 4.0) var source_glow := 1.0:
	set(v): source_glow = v; _queue()
## Optional picture of the source's face (panel only): diffuser, tubes, frame. Stretched over the panel.
@export var source_texture: Texture2D:
	set(v): source_texture = v; _queue()
@export var shadows := true:
	set(v): shadows = v; _queue()
@export var cord := 0.6:
	set(v): cord = v; _queue()
@export var panel_size := Vector2(0.6, 1.2):
	set(v): panel_size = v; _queue()
## Flicker amount 0..1 (dying fluorescent tube etc.).
@export_range(0.0, 1.0) var flicker := 0.0
## Optional hum/buzz (AudioStreamPlayer3D is created at the fixture).
@export var hum: AudioStream:
	set(v): hum = v; _queue()

var _light: Light3D
var _mat: StandardMaterial3D
var _queued := false
var _t := 0.0

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _emissive(e: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.emission_enabled = true
	m.emission = color
	m.emission_energy_multiplier = e * source_glow
	return m

func _mesh(mesh: Mesh, pos: Vector3, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.position = pos
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	return mi

func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.name.begins_with("@") or c.get_meta("_fixture", false):
			c.free()
	var before := get_child_count(true)
	match kind:
		"panel":
			var q := BoxMesh.new(); q.size = Vector3(panel_size.x, 0.02, panel_size.y)
			_mat = _emissive(3.0 * energy)
			if source_texture:
				_mat.albedo_texture = source_texture
				_mat.emission_texture = source_texture
				_mat.emission_operator = BaseMaterial3D.EMISSION_OP_MULTIPLY   # default is ADD, which washes the picture out to white
				_mat.uv1_triplanar = true   # object-space projection: no dependence on BoxMesh UVs
				_mat.uv1_scale = Vector3(1.0 / panel_size.x, 1.0, 1.0 / panel_size.y)
				_mat.uv1_offset = Vector3(0.5, 0.5, 0.5)
			_mesh(q, Vector3(0, -0.01, 0), _mat)
			var s := SpotLight3D.new()
			s.rotation_degrees = Vector3(-90, 0, 0)
			s.spot_angle = 75; s.spot_angle_attenuation = 0.6
			s.spot_range = light_range
			s.light_size = maxf(panel_size.x, panel_size.y) * 0.5
			_light = s
			# soft fill so the ceiling around the panel isn't black
			var fill := OmniLight3D.new()
			fill.position = Vector3(0, -0.3, 0)
			fill.omni_range = light_range * 0.6
			fill.light_energy = 0.25 * energy
			fill.light_color = color
			fill.light_indirect_energy = 0.5
			add_child(fill, false, Node.INTERNAL_MODE_FRONT)
		"bulb":
			var sph := SphereMesh.new(); sph.radius = 0.04; sph.height = 0.1
			_mat = _emissive(8.0 * energy)
			_mesh(sph, Vector3.ZERO, _mat)
			var cyl := CylinderMesh.new(); cyl.top_radius = 0.004; cyl.bottom_radius = 0.004; cyl.height = cord
			var cm := StandardMaterial3D.new(); cm.albedo_color = Color(0.05, 0.05, 0.05)
			_mesh(cyl, Vector3(0, 0.05 + cord / 2, 0), cm)
			var o := OmniLight3D.new(); o.omni_range = light_range; o.light_size = 0.04
			o.position = Vector3(0, -0.06, 0)
			_light = o
		"lamp":
			var sh := CylinderMesh.new(); sh.top_radius = 0.12; sh.bottom_radius = 0.2; sh.height = 0.25
			_mat = _emissive(1.2 * energy)
			_mesh(sh, Vector3.ZERO, _mat)
			var o := OmniLight3D.new(); o.omni_range = light_range; o.light_size = 0.15
			o.position = Vector3(0, -0.05, 0)
			_light = o
		"window":
			var s := SpotLight3D.new()
			s.spot_angle = 35; s.spot_angle_attenuation = 0.3; s.spot_range = light_range
			s.light_size = 0.4
			s.light_volumetric_fog_energy = 2.0
			_light = s
		"sconce":
			var b := BoxMesh.new(); b.size = Vector3(0.18, 0.12, 0.08)
			_mat = _emissive(1.5 * energy)
			_mesh(b, Vector3(0, 0, -0.04), _mat)
			var s := SpotLight3D.new()
			s.rotation_degrees = Vector3(80, 0, 0)
			s.spot_angle = 60; s.spot_range = light_range * 0.6
			s.position = Vector3(0, 0, -0.1)
			_light = s
	_light.light_color = color
	_light.light_energy = energy * (2.0 if kind == "window" else 1.0)
	_light.shadow_enabled = shadows
	_light.shadow_blur = 1.5
	add_child(_light, false, Node.INTERNAL_MODE_FRONT)
	if hum and not Engine.is_editor_hint():
		var a := AudioStreamPlayer3D.new()
		a.stream = Wander.looped(hum); a.autoplay = true; a.volume_db = -18; a.unit_size = 2.0
		add_child(a, false, Node.INTERNAL_MODE_FRONT)
	for i in range(before, get_child_count(true)):
		get_child(i, true).set_meta("_fixture", true)

func _process(delta: float) -> void:
	if flicker <= 0.0 or Engine.is_editor_hint() or not _light: return
	_t += delta
	var n := 1.0
	if randf() < flicker * 0.08:
		n = randf_range(0.0, 0.5)
	n *= 1.0 - flicker * 0.1 * (0.5 + 0.5 * sin(_t * 120.0))
	_light.light_energy = energy * n
	if _mat: _mat.emission_energy_multiplier = 3.0 * energy * n * source_glow
