extends CanvasLayer
## Pause overlay (autoload `Pause`): Esc in a level pauses the game and shows Resume / Go to… /
## Restart level / Back to menu / Quit. Esc again (or Resume) resumes and recaptures the mouse. Inactive in
## the menu, under the harness, and while a note is open (the player's Esc closes the note).
## "Back to menu" is shown only when the build's main scene is the hub (not in single-place releases).
## "Go to…" is shown only when the place has teleport markers (core/kit/markers.gd kind "teleport",
## listed by Place.destinations()). It opens a list; choosing one fades to black, moves the player there
## (Place.teleport), resumes and fades back in. Esc on the list goes back to the main page.
## Arrow keys / Tab and Enter work on both pages, as does the mouse.

const HUB := "res://core/hub/hub.tscn"

var _panel: Control
var _main: VBoxContainer
var _goto_page: VBoxContainer
var _goto_list: VBoxContainer
var _goto_scroll: ScrollContainer
var _resume: Button
var _goto: Button
var _menu: Button
var _back: Button
var _fade: ColorRect
var _jumping := false

func _ready() -> void:
	layer = 80
	process_mode = Node.PROCESS_MODE_ALWAYS
	_panel = ColorRect.new()
	(_panel as ColorRect).color = Color(0, 0, 0, 0.6)
	_panel.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_panel.visible = false
	add_child(_panel)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_panel.add_child(center)

	_main = _page(center, "Paused")
	_resume = _button(_main, "Resume", resume)
	_goto = _button(_main, "Go to…", show_goto)
	_button(_main, "Restart level", restart)
	_menu = _button(_main, "Back to menu", back_to_menu)
	_button(_main, "Quit", func(): get_tree().quit())

	_goto_page = _page(center, "Go to")
	_goto_scroll = ScrollContainer.new()
	_goto_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_goto_scroll.follow_focus = true
	_goto_page.add_child(_goto_scroll)
	_goto_list = VBoxContainer.new()
	_goto_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_goto_list.add_theme_constant_override("separation", 4)
	_goto_scroll.add_child(_goto_list)
	_back = _button(_goto_page, "Back", _show_main)
	_goto_page.visible = false

	# Above the pause panel and the place's own load fade; under nothing that matters.
	var fade_layer := CanvasLayer.new()
	fade_layer.layer = 101
	add_child(fade_layer)
	_fade = ColorRect.new()
	_fade.color = Color(0, 0, 0, 0)
	_fade.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_fade.mouse_filter = Control.MOUSE_FILTER_IGNORE
	fade_layer.add_child(_fade)
	# `-- --place=<slug> --pause-preview[=goto]`: open the overlay (or its Go to page) once the level is up
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--pause-preview"):
			get_tree().create_timer(1.0).timeout.connect(_preview.bind(a.ends_with("=goto")))

func _page(parent: Control, title: String) -> VBoxContainer:
	var box := VBoxContainer.new()
	box.custom_minimum_size.x = 280
	box.add_theme_constant_override("separation", 10)
	parent.add_child(box)
	var t := Label.new()
	t.text = title
	t.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	t.add_theme_font_size_override("font_size", 30)
	box.add_child(t)
	return box

func _button(box: Control, text: String, cb: Callable, height := 44, font := 20) -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = Vector2(280, height)
	b.add_theme_font_size_override("font_size", font)
	b.pressed.connect(cb)
	b.mouse_entered.connect(func(): if b.is_inside_tree() and b.is_visible_in_tree(): b.grab_focus())
	box.add_child(b)
	return b

func _preview(goto: bool) -> void:
	if not _in_level():
		get_tree().create_timer(0.5).timeout.connect(_preview.bind(goto)); return
	open()
	if goto: show_goto()

func _in_level() -> bool:
	var s := get_tree().current_scene
	return s != null and s.scene_file_path != HUB and s.scene_file_path.begins_with("res://places/")

func _destinations() -> Array:
	var s := get_tree().current_scene
	return s.destinations() if s and s.has_method("destinations") else []

func _input(event: InputEvent) -> void:
	if Harness.active or _jumping or not event.is_action_pressed("pause"):
		return
	if _panel.visible and _goto_page.visible:
		_show_main()
	elif _panel.visible:
		resume()
	elif _in_level() and not Wander.is_note_open():
		open()
	else:
		return
	get_viewport().set_input_as_handled()

func open() -> void:
	_menu.visible = str(ProjectSettings.get_setting("application/run/main_scene")) == HUB
	_goto.visible = not _destinations().is_empty()
	_panel.visible = true
	get_tree().paused = true
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_show_main()

func _show_main() -> void:
	var from_goto := _goto_page.visible
	_goto_page.visible = false
	_main.visible = true
	(_goto if from_goto and _goto.visible else _resume).grab_focus()

## The destination list, rebuilt each time (it is the current place's).
func show_goto() -> void:
	for c in _goto_list.get_children():
		_goto_list.remove_child(c)
		c.queue_free()
	for m: Node3D in _destinations():
		var label: String = str(m.get("label")) if str(m.get("label")) != "" else String(m.name)
		_button(_goto_list, label, _jump.bind(m), 36, 18)
	if _goto_list.get_child_count() == 0:
		return
	# A long list scrolls rather than running off the screen.
	var rows := _goto_list.get_child_count()
	var vh := get_viewport().get_visible_rect().size.y
	_goto_scroll.custom_minimum_size = Vector2(280, minf(rows * 40.0, vh - 220.0))
	_main.visible = false
	_goto_page.visible = true
	(_goto_list.get_child(0) as Button).grab_focus()

func _jump(to: Node3D) -> void:
	if _jumping or not is_instance_valid(to):
		return
	_jumping = true
	var place := get_tree().current_scene
	# Fade out over the frozen world, then run it while the screen is black.
	_panel.visible = false
	var tw := create_tween()
	tw.tween_property(_fade, "color:a", 1.0, 0.25)
	await tw.finished
	get_tree().paused = false
	if is_instance_valid(place) and place.has_method("teleport") and is_instance_valid(to):
		await place.teleport(to)
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	var tw2 := create_tween()
	tw2.tween_property(_fade, "color:a", 0.0, 0.6)
	await tw2.finished
	_jumping = false

func resume() -> void:
	_panel.visible = false
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func back_to_menu() -> void:
	_panel.visible = false
	get_tree().paused = false
	get_tree().change_scene_to_file(HUB)

func restart() -> void:
	_panel.visible = false
	get_tree().paused = false
	Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
	get_tree().reload_current_scene()
