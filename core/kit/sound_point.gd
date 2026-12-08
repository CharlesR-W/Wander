class_name SoundPoint
extends AudioStreamPlayer3D
## A looping 3D point source for the landscape: a stream, a waterfall, a creaking mast
## (prefabs: assets/shared/prefabs/ambient/sound_*.tscn). Unlike a bare AudioStreamPlayer3D it loops
## whatever the .import says, starts at a random point of the loop (two streams never play in step)
## and varies its pitch a little. `outdoor`: play on the Weather's bus when there is one, so it is
## muffled inside an `Indoors` like the wind. Leave `autoplay` off; it starts itself.
## `sound_path` names the recording by path and is loaded only if it exists (a missing file leaves the
## node silent instead of failing the scene); a `stream` set directly wins.

@export_file("*.ogg", "*.wav") var sound_path := ""
@export var start := true
@export_range(0.0, 0.2) var pitch_jitter := 0.03
@export var outdoor := true


func _ready() -> void:
	if stream == null and sound_path != "":
		if ResourceLoader.exists(sound_path):
			stream = load(sound_path)
		else:
			push_warning("SoundPoint %s: missing %s" % [name, sound_path])
	if stream == null: return
	stream = Wander.looped(stream)
	pitch_scale *= 1.0 + randf_range(-pitch_jitter, pitch_jitter)
	if outdoor and AudioServer.get_bus_index("Weather") < 0:
		await get_tree().process_frame   # the Weather node may set its bus up after us
	if outdoor and AudioServer.get_bus_index("Weather") >= 0:
		bus = "Weather"
	if start and not playing:
		play(randf() * maxf(stream.get_length() - 1.0, 0.0))
