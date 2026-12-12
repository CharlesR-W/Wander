@tool
class_name Indoors
extends Node3D
## Marks an interior for `Weather` (core/kit/weather.gd). Origin = centre of the interior floor, like
## Room; the box is `size` (x, y up from the floor, z). Rotate it with the building if needed.
## Inside the box:
##  - the weather's volumetric fog is cleared (a negative-density FogVolume), so a blizzard doesn't
##    fill the room while you still see it outside through the glass;
##  - the sky's ambient light is replaced (ReflectionProbe ambient override) by a steady indoor ambient:
##    `base_ambient` plus `daylight` x the current weather's indoor light. Interiors keep their look
##    under every sky; glass rooms (daylight 1) get brighter/bluer on clear days, underground rooms
##    (daylight 0) never change;
##  - the wind is muffled; with `sky_visible = false` precipitation is switched off and a Weather with
##    `change_only_when_unseen` applies queued sky changes here.
## `portals` (concealed rooms only): boxes, in this node's local space, over openings through which
## the sky can still be seen along a chain of spaces (a doorway onto a glazed car, the top of a
## shaft). While any is on screen (frustum test, VisibleOnScreenNotifier3D, no occlusion) the room
## counts as seen, so a Weather with `change_only_when_unseen` waits until you look away.
## Cover each interior with one box (or several). Keep boxes inside the walls: the outside faces of
## walls and the snow against glass should stay outside them.

@export var size := Vector3(6, 3, 8):
	set(v): size = v; _queue()
## False for windowless or underground spaces.
@export var sky_visible := true
## How much of the sky's indoor light reaches in: glass room 1, windowed room ~0.4, underground 0.
@export_range(0.0, 2.0) var daylight := 0.6
@export var base_ambient := Color(0.55, 0.55, 0.58):
	set(v): base_ambient = v; _queue()
@export_range(0.0, 2.0) var base_ambient_energy := 0.05
## Clear the weather's volumetric fog inside (cheap). Turn off if the room should be hazy.
@export var clear_fog := true:
	set(v): clear_fog = v; _queue()
## Openings that can show the sky (see header): AABBs in local space. Only used when sky_visible = false.
@export var portals: Array[AABB] = []:
	set(v): portals = v; _queue()
@export_group("Look inside")
## While the camera is in here, Weather grades the frame with this room's own exposure, contrast and
## saturation instead of the outdoor look's (and fades depth fog out), so lamp pools and contrast
## hold; `storm_cast` then lets a deliberate share of the storm's pale, cool, desaturated grade back
## in, breathing a little with the gusts. 0 = none, 1 = the full outdoor grade.
## < 0 = automatic from `daylight`: 0.15 underground .. 0.6 in an all-glass room.
@export_range(-1.0, 1.0) var storm_cast := -1.0
@export_range(0.1, 4.0) var exposure := 1.0
@export_range(0.5, 2.0) var contrast := 1.05
@export_range(0.0, 2.0) var saturation := 1.0
@export_group("")
## ReflectionProbe (rendered once at load) for glossy interiors and the ambient override.
@export var reflections := true:
	set(v): reflections = v; _queue()
## How far the probe (reflections and the ambient override) fades out inside its box edge. Boxes padded
## into the walls put that fade inside the wall's thickness, i.e. across door reveals; between rooms
## of different ambient it then draws a soft, glassy vertical stripe down every reveal. ~0.02 keeps
## both rooms' probes at full weight across the reveal (an even mix) and moves the edges to the floor
## just past each casing.
@export_range(0.0, 1.0) var probe_blend := 0.25:
	set(v): probe_blend = v; _queue()

var _probe: ReflectionProbe
var _fog: FogVolume
var _queued := false
var _sky_light := Color(0, 0, 0)
var _sky_energy := 0.0
var _notifiers: Array[VisibleOnScreenNotifier3D] = []


func _ready() -> void:
	add_to_group("weather_indoors")
	_rebuild()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.has_meta("_indoors"): c.free()
	_probe = ReflectionProbe.new()
	_probe.set_meta("_indoors", true)
	_probe.size = size + Vector3(0.1, 0.1, 0.1)
	_probe.position = Vector3(0, size.y * 0.5, 0)
	_probe.origin_offset = Vector3(0, -size.y * 0.5 + 1.6, 0)
	_probe.box_projection = true
	_probe.interior = true
	_probe.blend_distance = probe_blend
	# UPDATE_ONCE: captured once, over ~8 frames, when it first comes into view (one probe at a time;
	# the ambient override is missing until then). Place starts the probes near Spawn in UPDATE_ALWAYS
	# behind a short fade from black so the first rooms are right from the start (core/place.gd).
	_probe.update_mode = ReflectionProbe.UPDATE_ONCE
	_probe.ambient_mode = ReflectionProbe.AMBIENT_COLOR
	_probe.intensity = 1.0 if reflections else 0.0
	add_child(_probe, false, Node.INTERNAL_MODE_FRONT)
	if clear_fog:
		_fog = FogVolume.new()
		_fog.set_meta("_indoors", true)
		_fog.shape = RenderingServer.FOG_VOLUME_SHAPE_BOX
		_fog.size = size
		_fog.position = Vector3(0, size.y * 0.5, 0)
		var m := FogMaterial.new()
		m.density = -4.0
		m.edge_fade = 0.02
		_fog.material = m
		add_child(_fog, false, Node.INTERNAL_MODE_FRONT)
	_notifiers.clear()
	if not sky_visible:
		for a in portals:
			var n := VisibleOnScreenNotifier3D.new()
			n.set_meta("_indoors", true)
			n.aabb = a
			add_child(n, false, Node.INTERNAL_MODE_FRONT)
			_notifiers.append(n)
	_update_ambient()


func storm_cast_amount() -> float:
	return storm_cast if storm_cast >= 0.0 else clampf(0.15 + 0.45 * daylight, 0.0, 0.6)


## True when the sky can't be seen from in here: sky_visible = false and no portal on screen.
## Also not concealed while any node of the global group "sky_portals" (VisibleOnScreenNotifier3D,
## e.g. the scaffold's SkyPortal on every indoor/outdoor join) is on screen: from a room you can see
## out of, the outdoors stays drawn. Places without such nodes behave as before.
func concealed() -> bool:
	if sky_visible: return false
	for n in _notifiers:
		if is_instance_valid(n) and n.is_on_screen(): return false
	for n in get_tree().get_nodes_in_group("sky_portals"):
		if n is VisibleOnScreenNotifier3D and n.is_on_screen(): return false
	return true


## Called by Weather whenever the indoor light changes.
func apply_sky(light: Color, energy: float) -> void:
	_sky_light = light
	_sky_energy = energy
	_update_ambient()


func _update_ambient() -> void:
	if _probe == null: return
	var c := base_ambient * base_ambient_energy + _sky_light * _sky_energy * daylight
	var e := maxf(maxf(c.r, c.g), maxf(c.b, 0.0001))
	_probe.ambient_color = Color(c.r / e, c.g / e, c.b / e)
	_probe.ambient_color_energy = e


func contains(p: Vector3) -> bool:
	var l := global_transform.affine_inverse() * p
	return absf(l.x) <= size.x * 0.5 and absf(l.z) <= size.z * 0.5 and l.y >= -0.5 and l.y <= size.y + 0.5
