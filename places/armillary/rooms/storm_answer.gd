extends Node3D
## Answers the storm: when lightning strikes, the named lights dip and flutter (the strike is in the wires), and a couple of
## seconds later a whistler falls from the horns. Finds the Storm by its `strike` signal; harmless without one.
@export var lights: Array[NodePath] = []
@export var wait := Vector2(1.6, 3.0)      ## seconds from flash to whistler
@export var rest := 14.0                   ## at most one whistler in this many seconds
@export_range(0.0, 1.0) var depth := 0.75
@onready var _call := get_node_or_null("Call") as AudioStreamPlayer3D
var _ls: Array[Light3D] = []
var _e: PackedFloat32Array = []
var _t := 9.0
var _next := -1.0
var _quiet := 0.0
func _ready() -> void:
	for p in lights:
		var l := get_node_or_null(p) as Light3D
		if l: _ls.append(l); _e.append(0.0)
	set_process(false)
	_find.call_deferred()
func _find() -> void:
	for n in get_tree().root.find_children("*", "Node3D", true, false):
		if n.has_signal("strike") and n.has_method("strike_ship"):
			n.connect("strike", _on_strike); return
func _on_strike(_p: Vector3, _s: float) -> void:
	if _t >= 0.9:            # read now, not at load: lamps set their energy late
		for i in _ls.size(): _e[i] = _ls[i].light_energy
	_t = 0.0
	if _call and _quiet <= 0.0:
		_next = randf_range(wait.x, wait.y); _quiet = rest
	set_process(true)
func _process(dt: float) -> void:
	_t += dt; _quiet -= dt
	var k := 1.0
	if _t < 0.9: k = 1.0 - depth * absf(sin(_t * 41.0) * sin(_t * 17.0 + 1.0)) * (1.0 - _t / 0.9)
	if _t - dt < 0.9:
		for i in _ls.size(): _ls[i].light_energy = _e[i] * k
	if _next > 0.0:
		_next -= dt
		if _next <= 0.0: _call.play()
	if _t > 1.0 and _next <= 0.0 and _quiet <= 0.0: set_process(false)
