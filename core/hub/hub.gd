extends Control
## Level-select menu, the main scene of the all-levels build (`wander release-all`).
## The list is data: res://core/hub/levels.json (groups of {slug, title, line}). Levels whose
## place.tscn isn't in the build are left out. User argument `--place=<slug>` skips the menu
## (used by the release smoke tests): `Wander.x86_64 -- --place=night-office`.

const LEVELS := "res://core/hub/levels.json"
const PLACES := "res://places/"

var _status: Label
var _first: Button

func _ready() -> void:
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	get_tree().paused = false
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--place="):
			_open(a.trim_prefix("--place="))
			return
	_build()

func _build() -> void:
	var margin := MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for side in ["left", "right"]: margin.add_theme_constant_override("margin_" + side, 140)
	for side in ["top", "bottom"]: margin.add_theme_constant_override("margin_" + side, 50)
	add_child(margin)
	var col := VBoxContainer.new()
	col.add_theme_constant_override("separation", 6)
	margin.add_child(col)

	var title := Label.new()
	title.text = "Wander"
	title.add_theme_font_size_override("font_size", 56)
	title.add_theme_color_override("font_color", Color(0.92, 0.9, 0.85))
	col.add_child(title)
	var sub := Label.new()
	sub.text = "Places to walk through.   Esc in a level for the menu."
	sub.add_theme_font_size_override("font_size", 17)
	sub.add_theme_color_override("font_color", Color(0.55, 0.56, 0.58))
	col.add_child(sub)
	col.add_child(_spacer(18))

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.follow_focus = true
	col.add_child(scroll)
	var list := VBoxContainer.new()
	list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	list.add_theme_constant_override("separation", 2)
	scroll.add_child(list)

	var data: Variant = JSON.parse_string(FileAccess.get_file_as_string(LEVELS))
	var groups: Array = data.get("groups", []) if data is Dictionary else []
	for g: Dictionary in groups:
		var shown := []
		for lv: Dictionary in g.get("levels", []):
			if ResourceLoader.exists(PLACES + str(lv["slug"]) + "/place.tscn"):
				shown.append(lv)
		if shown.is_empty(): continue
		var h := Label.new()
		h.text = str(g.get("heading", "")).to_upper()
		h.add_theme_font_size_override("font_size", 14)
		h.add_theme_color_override("font_color", Color(0.78, 0.62, 0.38))
		list.add_child(_spacer(10))
		list.add_child(h)
		for lv: Dictionary in shown:
			list.add_child(_level_button(lv))

	col.add_child(_spacer(14))
	var bottom := HBoxContainer.new()
	bottom.add_theme_constant_override("separation", 24)
	col.add_child(bottom)
	var quit := _plain_button("Quit")
	quit.mouse_entered.connect(func(): quit.grab_focus())
	quit.pressed.connect(func(): get_tree().quit())
	bottom.add_child(quit)
	_status = Label.new()
	_status.add_theme_color_override("font_color", Color(0.75, 0.75, 0.75))
	_status.add_theme_font_size_override("font_size", 18)
	bottom.add_child(_status)
	# Deferred, and only if still shown: the harness (and `--place=`) swaps this scene out before
	# deferred calls run, and grab_focus outside the tree logs `!is_inside_tree()` on every check.
	_focus_later.call_deferred(_first if _first else quit)

func _focus_later(c: Control) -> void:
	if is_instance_valid(c) and c.is_inside_tree(): c.grab_focus()

func _level_button(lv: Dictionary) -> Button:
	var b := _plain_button("")
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.custom_minimum_size.y = 52
	var box := VBoxContainer.new()
	box.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	box.offset_left = 18; box.offset_top = 5; box.offset_bottom = -5
	box.add_theme_constant_override("separation", 0)
	box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	b.add_child(box)
	var t := Label.new()
	t.text = str(lv["title"])
	t.add_theme_font_size_override("font_size", 20)
	var d := Label.new()
	d.text = str(lv.get("line", ""))
	d.add_theme_font_size_override("font_size", 15)
	for l: Label in [t, d]:
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		box.add_child(l)
	var dim := func(on: bool):
		t.add_theme_color_override("font_color", Color(0.97, 0.95, 0.9) if on else Color(0.74, 0.75, 0.77))
		d.add_theme_color_override("font_color", Color(0.72, 0.71, 0.68) if on else Color(0.47, 0.48, 0.5))
	dim.call(false)
	b.focus_entered.connect(dim.bind(true))
	b.focus_exited.connect(dim.bind(false))
	var slug := str(lv["slug"])
	b.pressed.connect(func(): _open(slug))
	b.mouse_entered.connect(func(): b.grab_focus())
	if _first == null: _first = b
	return b

func _plain_button(text: String) -> Button:
	var b := Button.new()
	b.text = text
	var normal := StyleBoxFlat.new()
	normal.bg_color = Color(1, 1, 1, 0.0)
	normal.content_margin_left = 16; normal.content_margin_right = 16
	normal.content_margin_top = 6; normal.content_margin_bottom = 6
	var focus := normal.duplicate() as StyleBoxFlat
	focus.bg_color = Color(1, 1, 1, 0.07)
	focus.border_width_left = 3
	focus.border_color = Color(0.85, 0.66, 0.4)
	b.add_theme_stylebox_override("normal", normal)
	b.add_theme_stylebox_override("hover", focus)
	b.add_theme_stylebox_override("focus", focus)
	b.add_theme_stylebox_override("pressed", focus)
	b.add_theme_color_override("font_color", Color(0.72, 0.73, 0.75))
	b.add_theme_color_override("font_hover_color", Color(0.97, 0.95, 0.9))
	b.add_theme_color_override("font_focus_color", Color(0.97, 0.95, 0.9))
	return b

func _spacer(h: float) -> Control:
	var c := Control.new()
	c.custom_minimum_size.y = h
	return c

func _open(slug: String) -> void:
	var path := PLACES + slug + "/place.tscn"
	if not ResourceLoader.exists(path):
		push_error("hub: no level " + slug)
		if _status: _status.text = "Not in this build: " + slug
		return
	if _status: _status.text = "Loading…"
	# let the "Loading…" frame draw before the (blocking) load
	await get_tree().process_frame
	await get_tree().process_frame
	if get_tree().change_scene_to_file(path) != OK:
		push_error("hub: failed to load " + path)
		if _status: _status.text = "Could not load " + slug
