@tool
extends Node
## Frame-time helper: far parts of the ship are drawn as the exterior's cheap stand-ins, near ones as the real
## rooms with their lamps. Only `visible` changes (collision, areas, sound and rides go on), by the camera's
## distance, with some slack so nothing flickers at the line. Turn `active` off to see everything at once.
@export var active := true
@export var drum_near := 32.0       ## metres from a drum's axis to the camera: nearer shows the real drum
@export var centre_near := 73.0     ## metres from the Sun's middle: nearer shows the real hall and Deck
@export var slack := 2.5

## real drum: [stand-in, unit axis, from radius, to radius, landings that go with it]
const DRUMS := {
	"Stores": ["Stores", Vector3(0.2389, 0.1725, -0.9556), 41.0, 71.0, ["InnerStores"]],
	"LongRoom": ["LongRoom", Vector3(-0.2389, -0.1725, 0.9556), 41.0, 71.0, ["InnerLong"]],
	"ChartLoft": ["ChartLoft", Vector3(0.3509, 0.9023, 0.2506), 79.0, 109.0, ["InnerChart", "MiddleChart"]],
	"LensRoom": ["LensRoom", Vector3(-0.3509, -0.9023, -0.2506), 79.0, 109.0, ["InnerLens", "MiddleLens"]],
	"Helm": ["Helm", Vector3(0.9054, -0.3952, 0.1550), 117.0, 147.0, ["MiddleHelm"]],
	"ListeningRoom": ["ListeningRoom", Vector3(-0.9054, 0.3952, -0.1550), 117.0, 147.0, ["MiddleListening"]],
}
var _on := {}
var _in_hall := false

func _ready() -> void:
	process_priority = -50
	add_to_group("walk_show_all")     # the walk's navmesh is baked with every real room showing
	_update.call_deferred()
	if not Engine.is_editor_hint():
		_cheapen.call_deferred()
		_warm.call_deferred()

## Until a room's ReflectionProbes have been captured it is lit by the storm sky: pale blue and far too bright.
## Godot captures a probe only when a camera first sees it, one after another, so a drum shown by this node was
## wrong for its first 10 to 20 frames. Here all of them are captured at load, behind Place's fade from black: every
## room is shown for three frames to a tiny second view, far enough off to take in the whole ship, that draws
## nothing but the probes. Captures are kept while a room is hidden.
const WARM_LAYER := 1 << 18
func _warm() -> void:
	var probes := get_parent().find_children("*", "ReflectionProbe", true, false)
	probes = probes.filter(func(p: ReflectionProbe) -> bool: return p.update_mode == ReflectionProbe.UPDATE_ONCE)
	var was := active
	active = false
	_update()
	var vp := SubViewport.new()
	vp.size = Vector2i(64, 64); vp.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	var cam := Camera3D.new()
	cam.cull_mask = WARM_LAYER; cam.fov = 50.0; cam.far = 900.0; cam.position = Vector3(0, 0, 420)
	vp.add_child(cam); add_child(vp)
	for p: ReflectionProbe in probes:
		p.layers |= WARM_LAYER
		p.update_mode = ReflectionProbe.UPDATE_ALWAYS
	for i in 3: await get_tree().process_frame
	for p: ReflectionProbe in probes:
		if not is_instance_valid(p): continue
		p.layers &= ~WARM_LAYER
		p.update_mode = ReflectionProbe.UPDATE_ONCE
	vp.queue_free()
	active = was
	_update()

## A lamp redraws its shadow map every frame while anything that moves, or has an animated material, can cast a
## shadow within its range. The loops' bounds take in the whole ship, so they kept every lamp indoors busy; the
## hall's reels, pens and recorder did it to the lamps above them. None of their shadows are missed.
const NO_SHADOW := ["Exterior/Inner", "Exterior/Middle", "Exterior/Halo", "SunHallRoom/Ring/Memory/TapeA/Body/ReelA",
	"SunHallRoom/Ring/Memory/TapeA/Body/ReelB", "SunHallRoom/Ring/Memory/TapeB/Body/ReelA",
	"SunHallRoom/Ring/Memory/TapeB/Body/ReelB", "SunHallRoom/Ring/Memory/Drum/Body/Drum",
	"SunHallRoom/Work/Plotters/Body/Optical/Gantry", "SunHallRoom/Work/Plotters/Body/Magnetic/Gantry",
	"SunHallRoom/Work/Recorder/Body/Recorder",
	"DeckRoom/Desk/Clocks", "DeckRoom/Coffee/Gramophone/Record", "LensRoom/Room/Clocks",
	"LensRoom/Room/NavTable/Seconds1", "LensRoom/Room/NavTable/Seconds2", "LensRoom/Room/Ledge5/Needle",
	"Helm/Room/DrumRecorder/Drum", "Helm/Room/DrumRecorder/Pen", "Helm/Room/Bob/Line"]
func _cheapen() -> void:
	for p: String in NO_SHADOW:
		var n := get_parent().get_node_or_null(p)
		if n == null: push_warning("ShipLod: no " + p); continue
		for m in [n] + n.find_children("*", "GeometryInstance3D", true, false):
			if m is GeometryInstance3D: m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# Anything drawn with a shader that reads TIME (gauges, scopes, pens) counts as moving too.
	for m: GeometryInstance3D in get_parent().find_children("*", "GeometryInstance3D", true, false):
		if _animated(m): m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func _animated(g: GeometryInstance3D) -> bool:
	var mats: Array = [g.material_override]
	if g is MeshInstance3D and g.mesh:
		for i in g.mesh.get_surface_count(): mats.append(g.get_active_material(i))
	return mats.any(func(m: Material) -> bool:
		return m is ShaderMaterial and m.shader != null and m.shader.code.contains("TIME"))

func _process(_dt: float) -> void: _update()

func show_all(all: bool) -> void:
	active = not all
	_update()

func _camera() -> Camera3D:
	if Engine.is_editor_hint(): return null
	if Harness.active and Harness._perf_sv and is_instance_valid(Harness._perf_sv):
		return Harness._perf_sv.get_child(0) as Camera3D
	return get_viewport().get_camera_3d()

func _update() -> void:
	var cam := _camera()
	var at := cam.global_position if cam else Vector3.ZERO
	_switch("centre", at.length(), centre_near)
	# The lamps under the hall floor show only from outside the globe; from inside they cost 0.5 ms for nothing.
	var inside := active and cam != null and at.length() < 12.5 and at.y > -4.0
	if inside != _in_hall:
		_in_hall = inside
		for i in 5: _vis(get_parent(), "SunHall/Lamps/Keel%d" % i, not inside)
	for k: String in DRUMS:
		var d: Array = DRUMS[k]
		var n: Vector3 = d[1]
		_switch(k, at.distance_to(n * clampf(at.dot(n), d[2], d[3])), drum_near)

func _switch(k: String, dist: float, lim: float) -> void:
	var near: bool = not active or Engine.is_editor_hint() or dist < lim + (slack if _on.get(k, false) else -slack)
	if _on.has(k) and _on[k] == near: return
	_on[k] = near
	var root := get_parent(); var ext := root.get_node("Exterior")
	if k == "centre":
		# The hall's own globe is always drawn; the exterior's different lattice never is.
		for c in root.get_node("SunHall").get_children(true):
			if c is Node3D and not c.name.begins_with("_Shell"): c.visible = near
		for p: String in ["Deck", "DeckRoom", "SunHallRoom", "SunHearth"]: _vis(root, p, near)
		_vis(ext, "Deck", not near)
		_vis(ext, "Sun/_Lattice", false)
		_vis(ext, "Sun/_SunGlass", not near)
		return
	_vis(root, k, near)
	_vis(ext, "Drums/" + str(DRUMS[k][0]), not near)
	for l: String in DRUMS[k][4]: _vis(root, "Landings/" + l, near)

func _vis(from: Node, path: String, v: bool) -> void:
	var n := from.get_node_or_null(path) as Node3D
	if n: n.visible = v
	# meshes made in code are internal children: get_node finds them by name too
