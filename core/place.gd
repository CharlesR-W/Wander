@tool
class_name Place
extends Node3D
## Root of every place scene. Spawns the player at the `Spawn` marker.

@export var title := "Untitled place"
@export_multiline var blurb := ""
## Optional music/ambience bed that plays everywhere (AmbientZone/AudioStreamPlayer3D for local sound).
@export var bed: AudioStream
@export_range(-40, 6) var bed_volume_db := -14.0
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

func _capture_start_probes(at: Vector3) -> void:
	var probes := []
	for n in find_children("*", "ReflectionProbe", true, false):
		var p := n as ReflectionProbe
		if p.update_mode == ReflectionProbe.UPDATE_ONCE and p.global_position.distance_to(at) < START_PROBE_RADIUS:
			probes.append(p)
	var layer := CanvasLayer.new()
	layer.layer = 100
	var black := ColorRect.new()
	black.color = Color.BLACK
	black.set_anchors_preset(Control.PRESET_FULL_RECT)
	black.mouse_filter = Control.MOUSE_FILTER_IGNORE
	layer.add_child(black)
	add_child(layer)
	for p in probes: p.update_mode = ReflectionProbe.UPDATE_ALWAYS
	for i in 3: await get_tree().process_frame
	for p in probes:
		if is_instance_valid(p): p.update_mode = ReflectionProbe.UPDATE_ONCE
	var tw := create_tween()
	tw.tween_property(black, "color:a", 0.0, 0.6)
	tw.tween_callback(layer.queue_free)
