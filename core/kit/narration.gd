extends Area3D
## Plays a line (audio and/or subtitle) when the player enters. Give it a CollisionShape3D child.
## Lines can be generated with `wander voice`.

@export var stream: AudioStream
@export_multiline var subtitle := ""
@export var once := true
@export var delay := 0.0

var _done := false

func _ready() -> void:
	add_to_group("narration")
	body_entered.connect(_on_enter)

func _on_enter(body: Node) -> void:
	if _done or not body.is_in_group("player"):
		return
	_done = once
	if delay > 0: await get_tree().create_timer(delay).timeout
	var dur := 0.0
	if stream:
		var p := AudioStreamPlayer.new()
		p.stream = stream
		p.bus = "Master"
		add_child(p)
		p.play()
		p.finished.connect(p.queue_free)
		dur = stream.get_length()
	if subtitle != "":
		Wander.show_subtitle(subtitle, dur)
