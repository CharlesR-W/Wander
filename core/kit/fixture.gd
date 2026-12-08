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
##  dome    — round opal surface-mounted ceiling light, `dome_diameter` wide (place at ceiling height)
@export_enum("panel", "bulb", "lamp", "window", "sconce", "dome") var kind := "panel":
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
## Diameter of the opal dome (dome only).
@export var dome_diameter := 0.4:
	set(v): dome_diameter = v; _queue()
## panel/dome only: the small unshadowed OmniLight3D that lights the ceiling around the source.
## It is a second light (per-pixel cost); turn it off where the room has other light on its ceiling.
@export var ceiling_fill := true:
	set(v): ceiling_fill = v; _queue()
## Flicker amount 0..1 (dying fluorescent tube etc.).
@export_range(0.0, 1.0) var flicker := 0.0:
	set(v):
		flicker = v
		_update_flicker()
## Optional hum/buzz (AudioStreamPlayer3D is created at the fixture).
@export var hum: AudioStream:
	set(v): hum = v; _queue()
@export_range(-60, 0) var hum_db := -18.0:
	set(v): hum_db = v; _queue()

@export var on := true:
	set(value):
		if on != value:
			on = value
			if is_instance_valid(_light):
				_fade_power()

## Also dim/switch Light3D children authored under this fixture (e.g. a floor-bounce fill) with it.
@export var power_children := false:
	set(v): power_children = v; _queue()

## Adds a ray target on the shade of a lamp.
@export var clickable := false:
	set(value): clickable = value; _queue()

class LampShadeTarget extends StaticBody3D:
	var prompt := "Lights"

	func interact(_player: Node) -> void:
		get_parent().toggle()

var _fade: Tween
var _power := 1.0
var _source_energy := 0.0
var _fill: OmniLight3D
var _audio: AudioStreamPlayer3D
var _light: Light3D
var _mat: StandardMaterial3D
var _queued := false
var _t := 0.0
var _child_lights := {}   # authored Light3D -> base energy (power_children)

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
		if c.get_meta("_fixture", false):
			c.free()
	_fill = null
	_mat = null
	_audio = null
	if _fade:
		_fade.kill()
	var authored := get_children(true)
	_child_lights.clear()
	if power_children:
		for c in get_children():
			if c is Light3D:
				if not c.has_meta("_base_energy"):
					c.set_meta("_base_energy", (c as Light3D).light_energy)
				_child_lights[c] = c.get_meta("_base_energy")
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
			if ceiling_fill:
				add_child(fill, false, Node.INTERNAL_MODE_FRONT)
				_fill = fill
			else:
				fill.free()
		"dome":
			var r := dome_diameter / 2.0
			var rim := CylinderMesh.new(); rim.top_radius = r; rim.bottom_radius = r; rim.height = 0.02
			var rm := StandardMaterial3D.new(); rm.albedo_color = Color(0.84, 0.84, 0.82); rm.roughness = 0.5
			_mesh(rim, Vector3(0, -0.01, 0), rm)
			# squashed sphere; its upper half is hidden in the ceiling
			var sph := SphereMesh.new(); sph.radius = r * 0.94; sph.height = 0.14
			sph.radial_segments = 32; sph.rings = 12
			_mat = _emissive(2.0 * energy)
			_mesh(sph, Vector3(0, -0.02, 0), _mat)
			var s := SpotLight3D.new()
			s.rotation_degrees = Vector3(-90, 0, 0)
			s.position = Vector3(0, -0.09, 0)
			s.spot_angle = 75; s.spot_angle_attenuation = 0.8
			s.spot_range = light_range
			_light = s
			# opal glass throws some light sideways onto the ceiling around it
			var fill := OmniLight3D.new()
			fill.position = Vector3(0, -0.25, 0)
			fill.omni_range = light_range * 0.6
			fill.light_energy = 0.25 * energy
			fill.light_color = color
			fill.light_indirect_energy = 0.5
			if ceiling_fill:
				add_child(fill, false, Node.INTERNAL_MODE_FRONT)
				_fill = fill
			else:
				fill.free()
		"bulb":
			var sph := SphereMesh.new(); sph.radius = 0.04; sph.height = 0.1
			_mat = _emissive(8.0 * energy)
			_mesh(sph, Vector3.ZERO, _mat)
			if cord > 0.005:   # a zero-height cord mesh has degenerate normals ("Vector3 cannot be normalized")
				var cyl := CylinderMesh.new(); cyl.top_radius = 0.004; cyl.bottom_radius = 0.004; cyl.height = cord
				var cm := StandardMaterial3D.new(); cm.albedo_color = Color(0.05, 0.05, 0.05)
				_mesh(cyl, Vector3(0, 0.05 + cord / 2, 0), cm)
			var o := OmniLight3D.new(); o.omni_range = light_range; o.light_size = 0.04
			o.position = Vector3(0, -0.06, 0)
			_light = o
		"lamp":
			if clickable:
				var body := LampShadeTarget.new()
				var collider := CollisionShape3D.new()
				var shade := CylinderShape3D.new()
				shade.radius = 0.2
				shade.height = 0.25
				collider.shape = shade
				body.add_child(collider)
				add_child(body, false, Node.INTERNAL_MODE_FRONT)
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
	if kind == "dome":
		# a wide cone spreads the shadow map thin: more bias and less blur, or walls grazing the
		# light show a dotted PCF pattern
		_light.shadow_bias = 0.06
		_light.shadow_normal_bias = 2.5
		_light.shadow_blur = 1.0
	add_child(_light, false, Node.INTERNAL_MODE_FRONT)
	if hum and not Engine.is_editor_hint():
		var a := AudioStreamPlayer3D.new()
		a.stream = Wander.looped(hum); a.autoplay = on; a.volume_db = hum_db; a.unit_size = 2.0
		add_child(a, false, Node.INTERNAL_MODE_FRONT)
		_audio = a
	_source_energy = _mat.emission_energy_multiplier if _mat else 0.0
	_set_power(1.0 if on else 0.0)
	_update_flicker()
	for child in get_children(true):
		if not authored.has(child):
			child.set_meta("_fixture", true)

func toggle() -> void:
	on = not on

func set_on(value: bool) -> void:
	on = value

func _update_flicker() -> void:
	set_process(flicker > 0.0 and on and not Engine.is_editor_hint())

func _fade_power() -> void:
	if _fade:
		_fade.kill()
	_update_flicker()
	if Engine.is_editor_hint():
		_set_power(1.0 if on else 0.0)
		return
	if _audio and on and not _audio.playing:
		_audio.play()
	_fade = create_tween().set_trans(Tween.TRANS_SINE)
	_fade.tween_method(_set_power, _power, 1.0 if on else 0.0, 0.18 if on else 0.12)

func _set_power(value: float) -> void:
	_power = value
	_light.visible = value > 0.0
	_light.light_energy = energy * (2.0 if kind == "window" else 1.0) * value
	if _fill:
		_fill.visible = value > 0.0
		_fill.light_energy = 0.25 * energy * value
	if _mat:
		_mat.emission_energy_multiplier = _source_energy * value
	for c in _child_lights:
		if is_instance_valid(c):
			c.visible = value > 0.0
			c.light_energy = _child_lights[c] * value
	if _audio:
		_audio.volume_db = -18.0 + linear_to_db(maxf(value, 0.001))
		if value == 0.0:
			_audio.stop()

func _process(delta: float) -> void:
	if flicker <= 0.0 or Engine.is_editor_hint() or not _light: return
	_t += delta
	var n := 1.0
	if randf() < flicker * 0.08:
		n = randf_range(0.0, 0.5)
	n *= 1.0 - flicker * 0.1 * (0.5 + 0.5 * sin(_t * 120.0))
	_light.light_energy = energy * n * _power
	if _mat: _mat.emission_energy_multiplier = 3.0 * energy * n * source_glow * _power
