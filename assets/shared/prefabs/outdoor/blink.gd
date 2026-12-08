extends Node3D
## Slow navigation-light blink for prefabs (prop_buoy): pulses the emission of `lamp`'s material and
## the energy of an optional unshadowed `light`. Time is accumulated from _process delta, so the
## harness's fixed-fps renders repeat exactly. `phase` offsets copies so a row of buoys doesn't sync.
@export var lamp: GeometryInstance3D
@export var light: OmniLight3D
@export var period := 4.0      ## seconds per flash cycle
@export var on_time := 0.9     ## seconds lit per cycle (with 0.15 s soft edges)
@export var phase := 0.0
@export var lamp_energy := 8.0
@export var light_energy := 1.2

var _t := 0.0
var _mat: StandardMaterial3D

func _ready() -> void:
	_t = phase
	if lamp and lamp.material_override is StandardMaterial3D:
		_mat = (lamp.material_override as StandardMaterial3D).duplicate()
		lamp.material_override = _mat
	_apply()

func _process(delta: float) -> void:
	_t += delta
	_apply()

func _apply() -> void:
	var t := fmod(_t, period)
	var k := smoothstep(0.0, 0.15, t) * (1.0 - smoothstep(on_time - 0.15, on_time, t))
	if _mat: _mat.emission_energy_multiplier = 0.05 + lamp_energy * k
	if light: light.light_energy = light_energy * k
