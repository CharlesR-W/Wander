@tool
class_name Place
extends Node3D
## Root of every place scene. Spawns the player at the `Spawn` marker.

@export var title := "Untitled place"
@export_multiline var blurb := ""
## Optional music/ambience bed that plays everywhere (AmbientZone/AudioStreamPlayer3D for local sound).
@export var bed: AudioStream
@export_range(-40, 6) var bed_volume_db := -14.0
## Background music for the whole place: looped, on the "Music" bus (M mutes it), fades in after load.
@export var music: AudioStream
@export_range(-40, 6) var music_volume_db := -18.0
## Seconds the music takes to fade in from silence.
@export var music_fade_in := 6.0
## Volumetric fog grid (froxels across, depth). (0, 0) keeps the project setting (96, 96). (64, 64) costs
## about a third as much on the UHD 630 (measured, docs/fast-levels/MODULES.md "Frame time"); the
## scaffold writes it. When set it wins over a Weather's own `vfog_grid`.
@export var vfog_grid := Vector2i(0, 0):
	set(v):
		vfog_grid = v
		if is_node_ready() and v.x > 0 and not Engine.is_editor_hint():
			RenderingServer.environment_set_volumetric_fog_volume_size(v.x, v.y)
## Soft-shadow filter for positional lights (RenderingServer.ShadowQuality: 0 hard, 1 soft very low,
## 2 soft low = the project default, ...). -1 keeps the project setting.
@export_range(-1, 5) var shadow_filter := -1:
	set(v):
		shadow_filter = v
		if is_node_ready() and v >= 0 and not Engine.is_editor_hint():
			RenderingServer.positional_soft_shadow_filter_set_quality(v)

func _ready() -> void:
	if Engine.is_editor_hint():
		return
	Wander.apply_quality(self)
	if vfog_grid.x > 0:
		RenderingServer.environment_set_volumetric_fog_volume_size(vfog_grid.x, vfog_grid.y)
	if shadow_filter >= 0:
		RenderingServer.positional_soft_shadow_filter_set_quality(shadow_filter)
	if bed:
		var p := AudioStreamPlayer.new()
		p.stream = Wander.looped(bed)
		p.volume_db = bed_volume_db
		p.autoplay = true
		add_child(p)
	if music and not Harness.active:
		var m := AudioStreamPlayer.new()
		m.name = "Music"
		m.stream = Wander.looped(music)
		m.bus = &"Music"
		m.volume_db = -60.0
		add_child(m)
		m.play()
		create_tween().tween_property(m, "volume_db", music_volume_db, music_fade_in) \
			.set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)
	if Harness.active:
		return
	var spawn := find_child("Spawn", true, false) as Node3D
	var player: Node3D = preload("res://core/player/player.tscn").instantiate()
	add_child(player)
	if spawn:
		player.global_transform = Transform3D(Basis(Vector3.UP, spawn.global_rotation.y), spawn.global_position)
	_capture_start_probes(spawn.global_position if spawn else Vector3.ZERO)


## ReflectionProbes (one per Indoors) are UPDATE_ONCE: captured one at a time, ~8 frames each, as they
## first come into view, and an Indoors' ambient override is missing until its probe is done. In a big
## place the probes visible from Spawn queue up for 10-20 s. So the probes within `START_PROBE_RADIUS`
## of Spawn (30+ s of walking; the rest of the queue has time to clear before the player gets farther)
## are captured in full at once (UPDATE_ALWAYS for 3 frames; 1-2 are not enough) while the screen is
## black, then the view fades in. Measured on arctic-station (Intel UHD 630): 25 probes, 2.6 s of
## black at load (50 m would be 1 probe, 0.44 s, but leaves the commons to the queue).
const START_PROBE_RADIUS := 80.0
## The same capture after a teleport, behind the pause menu's fade; smaller, so the black stays short.
const TELEPORT_PROBE_RADIUS := 40.0

func _capture_start_probes(at: Vector3) -> void:
	var layer := CanvasLayer.new()
	layer.layer = 100
	var black := ColorRect.new()
	black.color = Color.BLACK
	black.set_anchors_preset(Control.PRESET_FULL_RECT)
	black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(black)
	add_child(layer)
	await _capture_probes(at, START_PROBE_RADIUS)
	var tw := create_tween()
	tw.tween_property(black, "color:a", 0.0, 0.6)
	tw.tween_callback(layer.queue_free)

func _capture_probes(at: Vector3, radius: float) -> void:
	var probes := []
	for n in find_children("*", "ReflectionProbe", true, false):
		var p := n as ReflectionProbe
		if p.update_mode == ReflectionProbe.UPDATE_ONCE and p.global_position.distance_to(at) < radius:
			probes.append(p)
	for p in probes: p.update_mode = ReflectionProbe.UPDATE_ALWAYS
	for i in 3: await get_tree().process_frame
	for p in probes:
		if is_instance_valid(p): p.update_mode = ReflectionProbe.UPDATE_ONCE


# ---------------------------------------------------------------- teleports
## Teleport markers (markers.gd kind "teleport") in "Go to" order: `order` ascending, 0 after the
## numbered ones, then tree order. The pause menu lists these; an empty list shows no "Go to".
func destinations() -> Array[Node3D]:
	var found := get_tree().get_nodes_in_group("teleport").filter(func(m): return is_ancestor_of(m))
	var keyed := []
	for k in found.size():
		var o: int = found[k].get("order") if found[k].get("order") != null else 0
		keyed.append([o if o != 0 else 1 << 30, k, found[k]])
	keyed.sort_custom(func(a, b): return a[0] < b[0] if a[0] != b[0] else a[1] < b[1])
	var out: Array[Node3D] = []
	for e in keyed: out.append(e[2])
	return out

## Puts the player on `to` (on its floor point, facing its -Z, level gaze), tells listeners
## (Wander.player_teleported), then waits for the probes around it and a few physics frames so the
## player has landed and the Areas there have fired. The caller fades (core/hub/pause.gd). The tree
## must be running (unpaused).
func teleport(to: Node3D) -> void:
	var player := get_tree().get_first_node_in_group("player") as CharacterBody3D
	if player == null or to == null:
		return
	player.velocity = Vector3.ZERO
	if player.get("ladder") != null:
		player.set("ladder", null)
	player.global_transform = Transform3D(Basis(Vector3.UP, to.global_rotation.y), to.global_position + Vector3.UP * 0.02)
	if player.has_method("set_look_pitch"):
		player.set_look_pitch(0.0)
	player.reset_physics_interpolation()
	Wander.player_teleported.emit(player)
	# One frame first, so region hiding (e.g. places/arctic-station/station_manager.gd) shows the rooms here.
	await get_tree().process_frame
	await _capture_probes(to.global_position, TELEPORT_PROBE_RADIUS)
	for i in 6: await get_tree().physics_frame
