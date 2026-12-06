extends Node3D
## A hinged door. Put the door mesh + collision (AnimatableBody3D recommended) as children,
## with this node's origin on the hinge line. Swings `open_angle` degrees about Y.
@export var prompt := "Open"
@export var open_angle := 95.0
@export var duration := 1.2
@export var locked := false
@export_multiline var locked_text := "It's locked."
@export var start_open := false
@export var sound: AudioStream

var _open := false
var _base_y := 0.0

func _ready() -> void:
	add_to_group("door")
	_base_y = rotation_degrees.y
	if start_open:
		_open = true
		rotation_degrees.y = _base_y + open_angle

func interact(_player: Node) -> void:
	if locked:
		Wander.show_subtitle(locked_text, 2.0)
		return
	_open = not _open
	prompt = "Close" if _open else "Open"
	if sound:
		var p := AudioStreamPlayer3D.new(); p.stream = sound; add_child(p); p.play()
		p.finished.connect(p.queue_free)
	var t := create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	t.tween_property(self, "rotation_degrees:y", _base_y + (open_angle if _open else 0.0), duration)
