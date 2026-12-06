extends Control
## Minimal launcher: lists places/<slug>/place.tscn. `wander play <slug>` skips this.

func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var box := VBoxContainer.new()
	box.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	box.add_theme_constant_override("separation", 10)
	add_child(box)
	var title := Label.new()
	title.text = "Wander"
	title.add_theme_font_size_override("font_size", 40)
	box.add_child(title)
	for slug in DirAccess.get_directories_at("res://places"):
		var path := "res://places/%s/place.tscn" % slug
		if not ResourceLoader.exists(path): continue
		var b := Button.new()
		b.text = slug.replace("_", " ").replace("-", " ")
		b.pressed.connect(func(): get_tree().change_scene_to_file(path))
		box.add_child(b)
