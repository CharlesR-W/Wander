extends "res://core/kit/rail_car.gd"
## Dev place only: the car starts docked at the far room (its B end), with the B gate open.
func _ready() -> void:
	dock_b = true
	super._ready()
