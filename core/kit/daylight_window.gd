class_name DaylightWindow
extends Node3D
## A module window that follows the place's `Weather` (docs/fast-levels/MODULES.md "Windows"). Origin =
## centre of the window opening (the glass), -Z pointing INTO the room (like a `window` Fixture's
## facing); `size` = the opening (w, h). Under a night state (the look's `indoor_light_energy` < ~0.17)
## it does nothing: the module's night look (`night_only` nodes: moonlight Fixture, night pane) stays.
## Under a day or dusk state it hides `night_only`, shows `day_only`, gives `panes` clear glass, and
## adds, at runtime only:
##  - sun: when the look's sun shines in through this window, one shadowed SpotLight3D outside it,
##    aimed along the sun, cone just wider than the opening: the room's walls, frame and muntins shape
##    a sun patch on the floor and walls. Hidden while Weather's own sun is drawn (camera can see the
##    sky through a door), which then makes the same patch;
##  - shaft: a faint additive light-shaft prism from the opening to where the sun lands, scaled by the
##    look's haze (`indoor_fog` x fog density); none without sun;
##  - sky: one unshadowed SpotLight3D just inside the glass, aimed in and down, the sky's indoor colour:
##    the soft wash under a window that makes it the room's light source (the only light on overcast days);
##  - `room_daylight`: raises the room's `Indoors.daylight` (siblings under the module root) to at least
##    this, so the far side of the room gets a little sky ambient but stays dark.
## Cost: one shadowed spot per sunlit window (shadow atlas) + one unshadowed spot per window; nothing at
## night. Rays (physics) measure how far the light reaches; set `reach` > 0 to skip them.
## PS1 (core/style/ps1/ps1_style.gd): the sun spot keeps its shadows (meta `ps1_keep_shadow`).

@export var size := Vector2(1.2, 1.3)
## Node paths below are relative to the module root (this node's parent), e.g. "MoonLight", "WinE/Pane".
## Shown only under a night state (moonlight `window` Fixture, opaque night pane).
@export var night_only: Array[NodePath] = []
## Shown only by day.
@export var day_only: Array[NodePath] = []
## Fixtures switched off by day (Fixture.set_on), on again at night: lamps nobody lights in daylight,
## so the window is the room's light. List them on one DaylightWindow per room.
@export var lamps_off: Array[NodePath] = []
## Lamp models (or any node) whose emissive surfaces (a glowing shade) go dark with `lamps_off`.
@export var glow_off: Array[NodePath] = []
## Room exposure by day (the room's Indoors `exposure` is raised to at least this): the room is lit
## only through its windows, so the view outside reads brighter than the room, as by eye.
@export_range(0.5, 4.0) var day_exposure := 2.0
## Panes (MeshInstance3D / CSG) given `day_pane` by day. With `day_pane` = null (stained glass) they keep
## their material and stop casting shadows by day, so the sun patch comes through them.
@export var panes: Array[NodePath] = []
@export var day_pane: Material = preload("res://assets/shared/materials/glass_clear.tres")
## Daylight veil on clear day panes (0 = none): the glass adds a pale wash of the sky's colour, so by
## day the window reads as the brightest thing in the room, as it does by eye. Default glass only.
@export_range(0.0, 1.0) var day_veil := 0.35
## Tint of the sun patch and shaft (stained glass: its colour).
@export var sun_tint := Color(1, 1, 1)
@export var sun := true
@export_range(0.0, 4.0) var sun_strength := 1.0
@export var shaft := true
@export_range(0.0, 4.0) var shaft_strength := 1.0
@export var sky := true
@export_range(0.0, 8.0) var sky_strength := 1.0
@export_range(0.0, 2.0) var room_daylight := 0.6
## Metres the light travels into the room; 0 = measure with a ray (cap 9 m).
@export var reach := 0.0

const NIGHT_BELOW := 0.17
const SUN_BACK := 6.0
const SHAFT_SHADER := preload("res://core/kit/daylight_shaft.gdshader")

var _weather: Node
var _sun_spot: SpotLight3D
var _sky_spot: OmniLight3D
var _shaft: MeshInstance3D
var _day := -1
var _key := ""
var _t := 0.0


func _ready() -> void:
	if Engine.is_editor_hint() or OS.get_environment("WANDER_DAYLIGHT") == "0": return   # A/B: old night look
	_weather = get_tree().get_first_node_in_group("weather")
	if _weather == null: return
	set_physics_process(false)
	# wait for the rooms' colliders to reach the physics space, so the reach rays hit walls and props
	await get_tree().physics_frame
	await get_tree().physics_frame
	if is_inside_tree(): _update()


func _process(delta: float) -> void:
	if _weather == null or not is_instance_valid(_weather): return
	_t -= delta
	if _t <= 0.0:
		_t = 0.5
		_update()
	if _sun_spot and _day == 1:
		var ws = _weather.get("_sun")
		var want: bool = _sun_on and not (ws != null and (ws as Node3D).visible)
		if _sun_spot.visible != want: _sun_spot.visible = want


var _sun_on := false


## The day pane: `day_pane`, or for the default clear glass a copy carrying the sky veil.
func _day_glass(d: Dictionary) -> Material:
	if day_veil <= 0.0 or not (day_pane is ShaderMaterial) or day_pane.resource_path != "res://assets/shared/materials/glass_clear.tres":
		return day_pane
	var g := day_pane.duplicate() as ShaderMaterial
	var sky_c: Color = d["indoor_light"]
	var c := Color(1, 1, 1).lerp(sky_c / maxf(sky_c.r, maxf(sky_c.g, sky_c.b)), 0.6)
	g.set_shader_parameter("tint", c)
	g.set_shader_parameter("base_alpha", day_veil)
	g.set_shader_parameter("edge_alpha", minf(day_veil + 0.3, 1.0))
	return g


## Emissive surfaces under `n` on/off (a copy without emission as a surface override while off).
func _set_glow(n: Node, on: bool) -> void:
	var all: Array[Node] = [n]
	var i0 := 0
	while i0 < all.size():   # include internal children (a Fixture's own bulb: under PS1 its material is a copy the Fixture no longer dims)
		all.append_array(all[i0].get_children(true))
		i0 += 1
	for m in all:
		if m is GeometryInstance3D:   # a material_override (PS1 gives a Fixture's bulb its own copy here)
			var gi := m as GeometryInstance3D
			if on and gi.has_meta("_dw_glow_o"):
				gi.material_override = gi.get_meta("_dw_glow_o"); gi.remove_meta("_dw_glow_o")
			elif not on and gi.material_override is BaseMaterial3D and (gi.material_override as BaseMaterial3D).emission_enabled:
				gi.set_meta("_dw_glow_o", gi.material_override)
				var dk := gi.material_override.duplicate() as BaseMaterial3D
				dk.emission_enabled = false
				gi.material_override = dk
		if not m is MeshInstance3D or (m as MeshInstance3D).mesh == null: continue
		var mi := m as MeshInstance3D
		for i in mi.mesh.get_surface_count():
			if on:
				if mi.has_meta("_dw_glow_%d" % i):
					mi.set_surface_override_material(i, mi.get_meta("_dw_glow_%d" % i))
					mi.remove_meta("_dw_glow_%d" % i)
				continue
			var cur := mi.get_surface_override_material(i)
			var mat := cur if cur else mi.mesh.surface_get_material(i)
			if mat is BaseMaterial3D and (mat as BaseMaterial3D).emission_enabled:
				mi.set_meta("_dw_glow_%d" % i, cur)
				var dark := (mat as BaseMaterial3D).duplicate() as BaseMaterial3D
				dark.emission_enabled = false
				mi.set_surface_override_material(i, dark)


## Paths in night_only/day_only/lamps_off/panes are relative to this node's parent (the module root).
func _node(p: NodePath) -> Node:
	return get_parent().get_node_or_null(p) if get_parent() else null


func _cur() -> Dictionary:
	var d = _weather.get("_cur")
	return d if d is Dictionary else {}


func _update() -> void:
	var d := _cur()
	if not d.has("indoor_light_energy"): return
	var day := 1 if float(d["indoor_light_energy"]) >= NIGHT_BELOW else 0
	if day != _day:
		_day = day
		for p in night_only:
			var n := _node(p)
			if n is Node3D: (n as Node3D).visible = day == 0
		for p in day_only:
			var n := _node(p)
			if n is Node3D: (n as Node3D).visible = day == 1
		for p in panes:
			var n := _node(p)
			if not n is GeometryInstance3D: continue
			if day_pane:
				(n as GeometryInstance3D).material_override = _day_glass(d) if day == 1 else null
			else:   # keep the (stained, opaque) glass, but let the sun through it
				(n as GeometryInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if day == 1 \
					else GeometryInstance3D.SHADOW_CASTING_SETTING_ON
		if day == 1 and get_parent():
			for c in get_parent().get_children():
				if not c is Indoors: continue
				var ind := c as Indoors
				if ind.daylight < room_daylight: ind.daylight = room_daylight
				# Weather pushes the sky to the "weather_indoors" group in its own _ready, before module
				# Indoors (later siblings of the Environment) have joined it: until a weather change their
				# sky light was black and daylight did nothing, leaving the room at base ambient (~0.03).
				ind.apply_sky(d["indoor_light"], float(d["indoor_light_energy"]))
				if ind.exposure < day_exposure: ind.exposure = day_exposure
				# The probe fades to the sky's ambient over its last `blend_distance` (0.25 m), which is
				# where walls, floor and ceiling sit: by day they took the full outdoor ambient and the room
				# lit flat. Grow the box so the room's surfaces get the indoor ambient; the windows light it.
				var pr = ind.get("_probe")
				if pr is ReflectionProbe:
					(pr as ReflectionProbe).size = ind.size + Vector3(0.7, 0.7, 0.7)
		for p in lamps_off:
			var n := _node(p)
			if n and n.has_method("set_on"):
				n.set_on(day == 0)
				_set_glow(n, day == 0)
		for p in glow_off:
			var n := _node(p)
			if n: _set_glow(n, day == 0)
	if day == 0:
		_sun_on = false
		for l in [_sun_spot, _sky_spot, _shaft]:
			if l: l.visible = false
		return
	# rebuild only when the light changes noticeably (Weather transitions step it every frame)
	var q: Quaternion = d["sun_rotation"]
	var sdir: Vector3 = (Basis(q) * Vector3(0, 0, -1)).normalized()   # direction the light travels
	var key := "%.2f,%.2f,%.2f,%.2f,%.2f" % [sdir.x, sdir.y, sdir.z, float(d["sun_energy"]), float(d["indoor_light_energy"])]
	if key == _key: return
	_key = key
	var inward := -global_basis.z.normalized()
	var c := global_position
	var into := sdir.dot(inward)
	_sun_on = sun and float(d["sun_energy"]) > 0.3 and sdir.y < -0.01 and into > 0.15
	if sky: _place_sky(d, inward, c)
	if _sun_on:
		_place_sun(d, sdir, c)
	else:
		if _sun_spot: _sun_spot.visible = false
		if _shaft: _shaft.visible = false


func _ray(from: Vector3, dir: Vector3, cap: float) -> float:
	if reach > 0.0: return reach
	var space := get_world_3d().direct_space_state
	var qr := PhysicsRayQueryParameters3D.create(from, from + dir * cap)
	var hit := space.intersect_ray(qr)
	return from.distance_to(hit["position"]) if hit else cap


func _place_sky(d: Dictionary, inward: Vector3, c: Vector3) -> void:
	# an omni just inside the glass (a spot's cone edge drew a hard arc on the side walls), steep
	# fall-off: bright by the window, dark across the room
	if _sky_spot == null:
		_sky_spot = OmniLight3D.new()
		_sky_spot.name = "_SkyWash"
		_sky_spot.shadow_enabled = false
		_sky_spot.top_level = true
		_sky_spot.light_specular = 0.2
		add_child(_sky_spot, false, Node.INTERNAL_MODE_FRONT)
	var depth := _ray(c + inward * 0.2 + Vector3(0, -size.y * 0.25, 0), inward, 9.0)
	_sky_spot.global_position = c + inward * 0.55 + Vector3(0, size.y * 0.15, 0)
	_sky_spot.omni_range = clampf(depth * 1.3, 3.5, 8.0)
	_sky_spot.omni_attenuation = 2.0
	_sky_spot.light_color = d["indoor_light"]
	_sky_spot.light_energy = float(d["indoor_light_energy"]) * 10.0 * sky_strength * sqrt(size.x * size.y / 1.5)
	_sky_spot.visible = true


func _place_sun(d: Dictionary, sdir: Vector3, c: Vector3) -> void:
	if _sun_spot == null:
		_sun_spot = SpotLight3D.new()
		_sun_spot.name = "_SunSpot"
		_sun_spot.shadow_enabled = true
		_sun_spot.shadow_blur = 1.5
		_sun_spot.shadow_bias = 0.02
		_sun_spot.shadow_normal_bias = 0.6
		_sun_spot.top_level = true
		_sun_spot.set_meta("ps1_keep_shadow", true)
		add_child(_sun_spot, false, Node.INTERNAL_MODE_FRONT)
	var land := _ray(c + sdir * 0.1, sdir, 9.0) + 0.1
	var p := c - sdir * SUN_BACK
	_sun_spot.global_position = p
	_sun_spot.look_at(c, Vector3.UP if absf(sdir.y) < 0.99 else Vector3.FORWARD)
	var r := 0.5 * size.length() + 0.12
	_sun_spot.spot_angle = rad_to_deg(atan(r / SUN_BACK))
	_sun_spot.spot_angle_attenuation = 4.0   # flat across the opening; the walls and frame shape the patch
	_sun_spot.spot_attenuation = 0.0
	_sun_spot.spot_range = SUN_BACK + land + 0.5
	_sun_spot.light_color = (d["sun_color"] as Color) * sun_tint
	_sun_spot.light_energy = float(d["sun_energy"]) * 9.0 * sun_strength
	_sun_spot.light_volumetric_fog_energy = 1.0
	_sun_spot.visible = true
	if shaft: _place_shaft(d, sdir, c, land)


func _place_shaft(d: Dictionary, sdir: Vector3, c: Vector3, land: float) -> void:
	var haze := float(d.get("env:fog_density", 0.0)) * float(_weather.get("indoor_fog") if _weather.get("indoor_fog") != null else 0.0)
	var a := clampf(haze, 0.0, 1.0) * 0.15 * shaft_strength
	if a <= 0.002:
		if _shaft: _shaft.visible = false
		return
	if _shaft == null:
		_shaft = MeshInstance3D.new()
		_shaft.name = "_Shaft"
		_shaft.top_level = true
		_shaft.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		_shaft.set_meta("ps1_keep", true)
		_shaft.material_override = ShaderMaterial.new()
		(_shaft.material_override as ShaderMaterial).shader = SHAFT_SHADER
		add_child(_shaft, false, Node.INTERNAL_MODE_FRONT)
	# prism: the opening (slightly inset) swept along the sun for `land` metres, in world space
	var bx := global_basis.x.normalized() * (size.x * 0.5 - 0.04)
	var by := global_basis.y.normalized() * (size.y * 0.5 - 0.04)
	var corners := [c - bx - by, c + bx - by, c + bx + by, c - bx + by]
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var L := minf(land, 2.2)   # a short beam: props without colliders (a fridge) must not be crossed
	for i in 4:
		var p0: Vector3 = corners[i]
		var p1: Vector3 = corners[(i + 1) % 4]
		var q0 := p0 + sdir * L
		var q1 := p1 + sdir * L
		# UV.x across the face, UV.y along the beam (0 at the glass)
		for v in [[p0, 0.0, 0.0], [p1, 1.0, 0.0], [q1, 1.0, 1.0], [p0, 0.0, 0.0], [q1, 1.0, 1.0], [q0, 0.0, 1.0]]:
			st.set_uv(Vector2(v[1], v[2]))
			st.add_vertex(v[0])
	_shaft.mesh = st.commit()
	_shaft.global_transform = Transform3D.IDENTITY
	var m := _shaft.material_override as ShaderMaterial
	var col: Color = (d["sun_color"] as Color) * sun_tint
	m.set_shader_parameter("color", Vector3(col.r, col.g, col.b))
	m.set_shader_parameter("strength", a * float(d["sun_energy"]))
	_shaft.visible = true
