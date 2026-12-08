class_name RailTrigger
extends Node
## Makes something happen when a LineCar reaches a halt or passes a named point on its line
## (docs/recipes/rail-ride.md). The events kit's trigger contract as scene data: on the car's signal
## `on` for the halt or marker `at`, it calls `target.method()` (a Sequence, LanternLine, Bell, ...).
##   arrived(halt_name)   the car stopped at a halt
##   departed(halt_name)  the car left a halt
##   passed(marker_name)  the car went by a railbed `line.marker(...)` or ran through a halt (either way)
## Names come from the landform's railbed calls (`line.halt("Lake Halt", ...)`, `line.marker("mid-lake", ...)`).
## A plain `[connection signal="arrived" from="Car" to="Seq" method="trigger" unbinds=1]` works too, but
## fires at every halt.

@export var car: NodePath
@export_enum("arrived", "passed", "departed") var on := "passed"
## The halt or marker name; empty = any.
@export var at := ""
@export var target: NodePath
@export var method := "trigger"
## Only with the player aboard (a car sent on alone sets nothing off).
@export var rider_only := true
## Fire once only.
@export var once := true

var _fired := false

func _ready() -> void:
	if Engine.is_editor_hint():
		return
	var c := get_node_or_null(car)
	if c == null or not c.has_signal(on):
		push_warning("RailTrigger %s: `car` must point at a LineCar" % name)
		return
	c.connect(on, _on_signal)

func _on_signal(what: String) -> void:
	if (at != "" and what != at) or (once and _fired):
		return
	var c := get_node_or_null(car)
	if rider_only and c and c.has_method("has_rider") and not c.has_rider():
		return
	var t := get_node_or_null(target)
	if t == null or not t.has_method(method):
		push_warning("RailTrigger %s: target has no method %s" % [name, method])
		return
	_fired = true
	t.call(method)
