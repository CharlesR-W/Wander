extends Node
## Global helpers: input map, subtitles/notes overlay, user screenshots.
## Autoloaded as `Wander`.

signal subtitle_shown(text: String)
## Place.teleport moved the player (VoidReturn and rail_car reset what a jump skips).
signal player_teleported(player: Node3D)

var _ui: CanvasLayer
var _subtitle: Label
var _note_panel: PanelContainer
var _note_label: Label
var _prompt: Label
var _sub_tween: Tween
var _fps: Label

## Quality levels trade look for frame rate (this laptop: ~30 ms/frame at "medium").
## F2 cycles in game; saved to user://settings.cfg. Harness jobs pass "quality".
const QUALITY := {
	"low":    {"scale": 0.5,  "ssil": false, "ssao": false, "vfog": false, "glow": true, "shadow_atlas": 2048},
	"medium": {"scale": 0.6,  "ssil": false, "ssao": true,  "vfog": true,  "glow": true, "shadow_atlas": 4096},
	"high":   {"scale": 0.77, "ssil": true,  "ssao": true,  "vfog": true,  "glow": true, "shadow_atlas": 4096},
	"ultra":  {"scale": 1.0,  "ssil": true,  "ssao": true,  "vfog": true,  "glow": true, "shadow_atlas": 8192},
}
var quality := "medium"

func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var cfg := ConfigFile.new()
	if cfg.load("user://settings.cfg") == OK:
		quality = cfg.get_value("video", "quality", quality)
		var mb := AudioServer.get_bus_index(&"Music")
		if mb >= 0: AudioServer.set_bus_mute(mb, bool(cfg.get_value("audio", "music_muted", false)))
	_setup_input()
	_build_ui()

## Called by Place._ready. Applies the quality level to the viewport and the place's environment
## (only turns effects OFF that the place enabled; never adds effects the place didn't ask for).
func apply_quality(place: Node) -> void:
	var q: Dictionary = QUALITY.get(quality, QUALITY["medium"])
	var vp := get_viewport()
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR
	vp.scaling_3d_scale = q["scale"]
	if OS.get_environment("WANDER_SCALE") != "": vp.scaling_3d_scale = float(OS.get_environment("WANDER_SCALE"))   # one-off override for comparisons
	vp.positional_shadow_atlas_size = q["shadow_atlas"]
	for we in place.find_children("*", "WorldEnvironment", true, false):
		var env: Environment = we.environment
		if env == null: continue
		if not env.has_meta("_authored"):
			env.set_meta("_authored", {"ssil": env.ssil_enabled, "ssao": env.ssao_enabled, "vfog": env.volumetric_fog_enabled, "glow": env.glow_enabled})
		var a: Dictionary = env.get_meta("_authored")
		env.ssil_enabled = a["ssil"] and q["ssil"]
		env.ssao_enabled = a["ssao"] and q["ssao"]
		env.volumetric_fog_enabled = a["vfog"] and q["vfog"]
		env.glow_enabled = a["glow"] and q["glow"]
		# cheap stand-in for volumetric fog at low quality
		if a["vfog"] and not q["vfog"]:
			env.fog_enabled = true

func cycle_quality() -> void:
	var keys := QUALITY.keys()
	quality = keys[(keys.find(quality) + 1) % keys.size()]
	var cfg := ConfigFile.new()
	cfg.load("user://settings.cfg")
	cfg.set_value("video", "quality", quality)
	cfg.save("user://settings.cfg")
	if get_tree().current_scene:
		apply_quality(get_tree().current_scene)
	show_subtitle("quality: " + quality, 1.5)

func _setup_input() -> void:
	var keys := {
		"move_forward": [KEY_W, KEY_UP], "move_back": [KEY_S, KEY_DOWN],
		"move_left": [KEY_A, KEY_LEFT], "move_right": [KEY_D, KEY_RIGHT],
		"sprint": [KEY_SHIFT], "crouch": [KEY_CTRL, KEY_C], "jump": [KEY_SPACE],
		"interact": [KEY_E], "pause": [KEY_ESCAPE], "screenshot": [KEY_F12],
		"toggle_fullscreen": [KEY_F11], "quality": [KEY_F2], "fps": [KEY_F3],
		"mute_music": [KEY_M],
	}
	for action in keys:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
		for k in keys[action]:
			var ev := InputEventKey.new()
			ev.physical_keycode = k
			InputMap.action_add_event(action, ev)
	var click := InputEventMouseButton.new()
	click.button_index = MOUSE_BUTTON_LEFT
	InputMap.action_add_event("interact", click)

func _build_ui() -> void:
	_ui = CanvasLayer.new()
	_ui.layer = 50
	add_child(_ui)
	_subtitle = Label.new()
	_subtitle.set_anchors_and_offsets_preset(Control.PRESET_CENTER_BOTTOM)
	_subtitle.offset_top = -110; _subtitle.offset_bottom = -50
	_subtitle.offset_left = -600; _subtitle.offset_right = 600
	_subtitle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_subtitle.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_subtitle.add_theme_font_size_override("font_size", 22)
	_subtitle.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	_subtitle.add_theme_constant_override("shadow_offset_x", 2)
	_subtitle.add_theme_constant_override("shadow_offset_y", 2)
	_subtitle.modulate.a = 0.0
	_ui.add_child(_subtitle)

	_prompt = Label.new()
	_prompt.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_prompt.offset_top = 30; _prompt.offset_left = -200; _prompt.offset_right = 200
	_prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_prompt.add_theme_font_size_override("font_size", 16)
	_prompt.modulate = Color(1, 1, 1, 0.7)
	_ui.add_child(_prompt)

	_fps = Label.new()
	_fps.position = Vector2(12, 8)
	_fps.visible = false
	_ui.add_child(_fps)

	_note_panel = PanelContainer.new()
	_note_panel.set_anchors_and_offsets_preset(Control.PRESET_CENTER)
	_note_panel.offset_left = -330; _note_panel.offset_right = 330
	_note_panel.offset_top = -240; _note_panel.offset_bottom = 240
	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.93, 0.9, 0.82)
	sb.set_content_margin_all(36)
	_note_panel.add_theme_stylebox_override("panel", sb)
	_note_label = Label.new()
	_note_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_note_label.add_theme_color_override("font_color", Color(0.12, 0.11, 0.1))
	_note_label.add_theme_font_size_override("font_size", 20)
	_note_panel.add_child(_note_label)
	_note_panel.visible = false
	_ui.add_child(_note_panel)

## Show a subtitle line for `duration` seconds (0 = estimate from length).
func show_subtitle(text: String, duration := 0.0) -> void:
	if duration <= 0.0:
		duration = clampf(text.length() * 0.065 + 1.2, 2.0, 12.0)
	_subtitle.text = text
	subtitle_shown.emit(text)
	if _sub_tween: _sub_tween.kill()
	_sub_tween = create_tween()
	_sub_tween.tween_property(_subtitle, "modulate:a", 1.0, 0.3)
	_sub_tween.tween_interval(duration)
	_sub_tween.tween_property(_subtitle, "modulate:a", 0.0, 0.6)

func _process(_d: float) -> void:
	if _fps.visible:
		_fps.text = "%d fps  %.1f ms  [%s]  %s" % [Engine.get_frames_per_second(), 1000.0 / maxf(Engine.get_frames_per_second(), 1), quality, RenderingServer.get_video_adapter_name()]

## Returns the stream with looping on (ambience/hum/beds), whatever its import settings say.
func looped(s: AudioStream) -> AudioStream:
	if s == null: return null
	if s is AudioStreamOggVorbis or s is AudioStreamMP3:
		s.loop = true
	elif s is AudioStreamWAV and s.loop_mode == AudioStreamWAV.LOOP_DISABLED:
		s.loop_mode = AudioStreamWAV.LOOP_FORWARD
		s.loop_end = int(s.get_length() * s.mix_rate)
	return s

func set_prompt(text: String) -> void:
	_prompt.text = text

func show_note(text: String) -> void:
	_note_label.text = text
	_note_panel.visible = true

func hide_note() -> void:
	_note_panel.visible = false

func is_note_open() -> bool:
	return _note_panel.visible

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("toggle_fullscreen"):
		var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)
	elif event.is_action_pressed("quality"):
		cycle_quality()
	elif event.is_action_pressed("fps"):
		_fps.visible = not _fps.visible
	elif event.is_action_pressed("mute_music"):
		toggle_music()
	elif event.is_action_pressed("screenshot"):
		_user_screenshot()

## M: mute/unmute the "Music" bus (for listening to an audiobook while walking). Saved to settings.cfg.
func toggle_music() -> void:
	var bus := AudioServer.get_bus_index(&"Music")
	if bus < 0: return
	var muted := not AudioServer.is_bus_mute(bus)
	AudioServer.set_bus_mute(bus, muted)
	var cfg := ConfigFile.new()
	cfg.load("user://settings.cfg")
	cfg.set_value("audio", "music_muted", muted)
	cfg.save("user://settings.cfg")
	show_subtitle("music off  [M]" if muted else "music on  [M]", 1.5)

func _user_screenshot() -> void:
	await RenderingServer.frame_post_draw
	var scene := get_tree().current_scene
	var dir := "res://places/_screenshots"
	if OS.has_feature("template"):
		dir = "user://screenshots"  # exported build: res:// is read-only, user:// is the game's own folder
	elif scene and scene.scene_file_path.begins_with("res://places/"):
		dir = scene.scene_file_path.get_base_dir() + "/_shots/user"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(dir))
	var path := "%s/%s.png" % [dir, Time.get_datetime_string_from_system().replace(":", "-")]
	var err := get_viewport().get_texture().get_image().save_png(ProjectSettings.globalize_path(path))
	if err != OK:
		show_subtitle("screenshot failed: %s" % error_string(err), 3.0)
	elif OS.has_feature("template"):
		show_subtitle("screenshot saved to " + ProjectSettings.globalize_path(dir), 3.0)
	else:
		show_subtitle("screenshot saved", 1.5)
