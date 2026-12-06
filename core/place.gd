@tool
class_name Place
extends Node3D
## Root of every place scene. Spawns the player at the `Spawn` marker.

@export var title := "Untitled place"
@export_multiline var blurb := ""
## Optional music/ambience bed that plays everywhere (AmbientZone/AudioStreamPlayer3D for local sound).
@export var bed: AudioStream
@export_range(-40, 6) var bed_volume_db := -14.0

func _ready() -> void:
	if Engine.is_editor_hint():
		return
	Wander.apply_quality(self)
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
