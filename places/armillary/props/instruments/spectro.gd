extends MeshInstance3D
## Spectrograph roll: shows the part of the loop now being heard. `player` is the AudioStreamPlayer3D of whistlers.ogg;
## without one (or before it starts) the paper simply runs.
@export var player: NodePath
@export var start_at := 20.0
var _t := 0.0
func _process(dt: float) -> void:
	_t += dt
	var p := get_node_or_null(player) as AudioStreamPlayer3D
	var m := get_surface_override_material(0) as ShaderMaterial
	if m:
		m.set_shader_parameter("pos", p.get_playback_position() if p and p.playing else start_at + _t)
