@tool
extends "res://core/kit/markers.gd"
## A kit marker (waypoint, shot or spawn) that stands itself at a halt of a RailLine, so `wander walk`
## routes match the line wherever it is (docs/recipes/rail-ride.md):
##   spot "deck"     on the car's deck where it stops at `halt` (0.3 m toward its +Z end, so the walk
##                   harness steps forward into the car). With `car` set it also sets metadata/ride_car:
##                   `walk` rides the car from here to the next halt in the lever's direction.
##   spot "platform" the middle of the platform, 1.6 m off the track (or "platform_end": its +Z end)
##   spot "foot"     the cess just past the foot of the platform's -Z ramp (ground level)
## `along` shifts it along the line (m, +Z of the halt). `aim` / `aim_at` still work afterwards.
@export var line: NodePath:
	set(v): line = v; _place()
@export var halt := "":
	set(v): halt = v; _place()
@export_enum("deck", "platform", "platform_end", "foot") var spot := "platform":
	set(v): spot = v; _place()
@export var along := 0.0:
	set(v): along = v; _place()
@export var car: NodePath

func _ready() -> void:
	super._ready()
	_place()

func _place() -> void:
	if not is_inside_tree():
		return
	var ln := get_node_or_null(line)
	if ln == null or not ln.has_method("halt_list"):
		return
	var h: Dictionary = {}
	for x in ln.halt_list():
		if str(x["name"]) == halt:
			h = x
	if h.is_empty():
		push_warning("RailMarker %s: no halt %s on the line" % [name, halt])
		return
	var s := float(h["s"])
	var side := int(h.get("side", -1))
	var f: Transform3D = ln._flat_frame(s)
	if side > 0:
		f.basis = f.basis * Basis(Vector3.UP, PI)
	var w := float(h.get("width", 3.0))
	var hl := float(h.get("length", 12.0)) * 0.5
	var local := Vector3.ZERO
	match spot:
		"deck":
			# the car stops with its own frame, whose +Z is toward decreasing s
			f = ln._flat_frame(s)
			local = Vector3(0, 0.5, 0.3 + along)
		"platform":
			local = Vector3(1.02 + 1.6, 0.5, along)
		"platform_end":
			local = Vector3(1.02 + minf(1.4, w * 0.5), 0.5, hl - 1.0 + along)
		"foot":
			local = Vector3(1.02 + w * 0.5, -0.5, -(hl + 6.6) + along)
	var p: Vector3 = (ln as Node3D).global_transform * (f * local)
	global_position = p
	if spot == "deck" and not car.is_empty():
		var c := get_node_or_null(car)
		if c:
			set_meta("ride_car", get_path_to(c))
