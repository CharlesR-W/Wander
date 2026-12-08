extends MeshInstance3D
## Glow halo for a small lamp (beacon_halo.tscn; shader beacon_halo.gdshader). Put it as a child of a
## blink.gd node and it pulses in step with that node's `lamp` (it reads the lamp material's emission each
## frame, so blink.gd needs no change); anywhere else it glows steadily at `intensity`.
@export var intensity := 1.0

var _blink: Node


func _ready() -> void:
	var p := get_parent()
	if p and "lamp" in p and "lamp_energy" in p:
		_blink = p
	set_instance_shader_parameter("intensity", intensity)


func _process(_delta: float) -> void:
	if _blink == null:
		return
	var lamp: GeometryInstance3D = _blink.lamp
	if lamp == null or not (lamp.material_override is StandardMaterial3D):
		return
	var e: float = (lamp.material_override as StandardMaterial3D).emission_energy_multiplier
	var k := clampf((e - 0.05) / maxf(float(_blink.lamp_energy), 0.001), 0.0, 1.0)
	set_instance_shader_parameter("intensity", intensity * k)
