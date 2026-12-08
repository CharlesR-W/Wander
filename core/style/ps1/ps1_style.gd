class_name PS1Style
extends Node
## Opt-in PS1 look for one place. Add it anywhere in the place (as a child of the Place root, or inside
## a PS1 environment preset, assets/ps1/environments/); it acts on the enclosing Place. Places without
## it are untouched.
##
## What it does at runtime (never in the editor, never saved):
## - the root viewport renders 3D at `internal_height` lines (e.g. 270 -> 480x270 at 16:9) and upscales
##   with NEAREST (Godot 4.7 SCALING_3D_MODE_NEAREST); FXAA/MSAA/TAA off. Uses viewport scaling, not a
##   SubViewport, because the harness renders shots from its own camera in the root viewport and `perf`
##   copies the root viewport's scaling into its own SubViewport, so shots, walk, perf and play all see it.
## - replaces every StandardMaterial3D in the place (mesh surfaces, material overrides, CSG `material`)
##   with psx_lit.gdshader: vertex snapping, affine textures, per-vertex lambert lighting, no received
##   shadows, nearest texture filtering. World-triplanar library materials get per-vertex box-projected UVs.
##   ShaderMaterials the place authored are left alone (add `ps1_keep` meta to a node to skip it).
## - turns off SSAO/SSIL/glow/volumetric fog/SDFGI on the place's WorldEnvironment; use depth fog.
## - optional colour-depth reduction with an ordered dither (color_depth > 0), a full-screen canvas pass
##   also added to `wander perf`'s SubViewport so it is timed (`perf --sweep` reports it as canvas_post).
## Re-applies the viewport settings if something resets them (Wander.apply_quality, F2).

const PSX_SHADER := preload("res://core/style/ps1/psx_lit.gdshader")
const PSX_PIXEL_SHADER := preload("res://core/style/ps1/psx_lit_pixel.gdshader")
const PSX_PIXEL_2S_SHADER := preload("res://core/style/ps1/psx_lit_pixel_2s.gdshader")
const POST_SHADER := preload("res://core/style/ps1/ps1_post.gdshader")

@export_range(120, 720) var internal_height := 270
## Vertex snap grid as a fraction of the internal resolution (1 = snap to internal pixels, 0.5 = to
## 2-pixel cells, 0 = no snapping).
@export_range(0.0, 1.0) var snap := 0.5
@export_range(0.0, 1.0) var affine := 1.0
## Affine strength for brush materials (world-triplanar: Room walls, CSG). A Room wall is one quad
## per face, so full affine bends its texture across the whole wall; PS1 levels were subdivided.
@export_range(0.0, 1.0) var brush_affine := 0.0
## Colour levels per channel after dithering; 0 = no colour reduction pass.
## Measured (ps1-home kitchen, Intel UHD 630, 1600x900): 1.3 ms of a 9.6 ms frame, nearly invisible at 31;
## off by default. 31 = PS1's 5-bit framebuffer look; lower (15) for visible banding.
@export_range(0, 255) var color_depth := 0
@export_range(0.0, 2.0) var dither := 1.0
## Per-vertex lighting is the PS1 look but can't make a pool of light on a large quad; per-pixel costs
## little at this resolution.
@export var per_pixel_light := true
## Tiling (triplanar) albedo textures larger than this are downsampled when swapped (PS1 textures were 64-128 px; a 2k photo
## texture sampled nearest at 270 lines aliases into noise, e.g. tile grout becomes scattered dots).
## 0 keeps them as they are. Cached per texture; costs load time (decompressing each texture once).
@export var texture_size := 128
@export var convert_materials := true
## PS1 had no shadow maps; off also saves the shadow passes. Lights keep their colour and range.
@export var light_shadows := false
## Keep the DirectionalLight3D's shadows (per_pixel_light only), so the sun doesn't light interiors
## through their walls. One shadow pass; the omni/spot lights stay unshadowed.
@export var sun_shadows := true

var _post: ShaderMaterial
var _place: Node
var _env_saved := {}   # Environment -> its effect flags before we turned them off (restored on exit)

func _find_place() -> Node:
	var n := get_parent()
	while n:
		if n is Place: return n
		n = n.get_parent()
	return get_parent()
var _cache := {}

func _ready() -> void:
	if Engine.is_editor_hint():
		return
	# WANDER_PS1=0 runs the place in Wander's normal look (for A/B shots and perf against medium).
	if OS.get_environment("WANDER_PS1") == "0":
		set_process(false)
		return
	# After Place._ready (which runs after its children's and calls Wander.apply_quality).
	_setup.call_deferred()

func _setup() -> void:
	_place = _find_place()
	var place := _place
	_strip_effects()
	if convert_materials:
		_convert(place)

	if not light_shadows:
		for l in place.find_children("*", "Light3D", true, false):
			if l is DirectionalLight3D and sun_shadows and per_pixel_light: continue
			if l.has_meta("ps1_keep_shadow") and per_pixel_light: continue   # DaylightWindow's sun spot
			(l as Light3D).shadow_enabled = false
	if color_depth > 0:
		_post = ShaderMaterial.new()
		_post.shader = POST_SHADER
		_post.set_shader_parameter("col_depth", float(color_depth))
		_post.set_shader_parameter("dither_amount", dither)
		_add_post(self)
	# Geometry made later (a Room rebuilt by the harness plan task, spawned props) is converted too.
	get_tree().node_added.connect(_on_node_added)
	_apply_viewport()

var _applied_res := Vector2.ZERO

func _process(_d: float) -> void:
	var vp := get_viewport()
	if vp.get_visible_rect().size.y < 200: return   # harness perf shrinks the window to 64x64; its SubViewport already copied our settings
	if vp.scaling_3d_mode != Viewport.SCALING_3D_MODE_NEAREST or absf(vp.scaling_3d_scale - _scale()) > 0.001 or internal_res() != _applied_res:
		_apply_viewport()   # also after F2 (Wander.apply_quality restores authored effects and FSR)

func _strip_effects() -> void:
	for we in _place.find_children("*", "WorldEnvironment", true, false):
		var env: Environment = (we as WorldEnvironment).environment
		if env:
			# The look resource may be shared with other scenes: remember what it was, put it back on exit.
			if not _env_saved.has(env):
				_env_saved[env] = [env.ssao_enabled, env.ssil_enabled, env.glow_enabled, env.volumetric_fog_enabled, env.sdfgi_enabled]
			env.ssao_enabled = false; env.ssil_enabled = false; env.glow_enabled = false
			env.volumetric_fog_enabled = false; env.sdfgi_enabled = false

func _exit_tree() -> void:
	if Engine.is_editor_hint() or OS.get_environment("WANDER_PS1") == "0": return
	# Hand the root viewport back in the project's default state for the next scene.
	for env in _env_saved:
		if is_instance_valid(env):
			var a: Array = _env_saved[env]
			env.ssao_enabled = a[0]; env.ssil_enabled = a[1]; env.glow_enabled = a[2]
			env.volumetric_fog_enabled = a[3]; env.sdfgi_enabled = a[4]
	var vp := get_viewport()
	vp.screen_space_aa = ProjectSettings.get_setting("rendering/anti_aliasing/quality/screen_space_aa")
	vp.msaa_3d = ProjectSettings.get_setting("rendering/anti_aliasing/quality/msaa_3d")
	vp.scaling_3d_mode = ProjectSettings.get_setting("rendering/scaling_3d/mode")
	vp.scaling_3d_scale = ProjectSettings.get_setting("rendering/scaling_3d/scale")

## Full-screen colour pass as a CanvasLayer under `parent` (this node: the root viewport).
func _add_post(parent: Node) -> void:
	if not is_instance_valid(parent): return
	var layer := CanvasLayer.new()
	layer.layer = -1   # under the game UI (subtitles, notes) on layer 50+
	var rect := ColorRect.new()
	rect.set_anchors_preset(Control.PRESET_FULL_RECT)
	rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
	rect.material = _post
	layer.add_child(rect)
	parent.add_child(layer)

var _pending: Array = []

func _on_node_added(n: Node) -> void:
	# `wander perf` renders into its own SubViewport: give it the same colour pass, so it is timed.
	if n is SubViewport and _post and _place.is_ancestor_of(n):
		_add_post.call_deferred(n)
		return
	if convert_materials and (n is GeometryInstance3D) and _place.is_ancestor_of(n):
		if _pending.is_empty(): _flush_pending.call_deferred()
		_pending.append(weakref(n))

func _flush_pending() -> void:
	for w in _pending:
		var n: Object = (w as WeakRef).get_ref()
		if n: _convert_node(n as Node)
	_pending.clear()

func _scale() -> float:
	var h := float(get_viewport().get_visible_rect().size.y)
	return clampf(float(internal_height) / maxf(h, 1.0), 0.05, 1.0)

func internal_res() -> Vector2:
	var s := get_viewport().get_visible_rect().size
	return (s * _scale()).round()

func _apply_viewport() -> void:
	var vp := get_viewport()
	vp.scaling_3d_mode = Viewport.SCALING_3D_MODE_NEAREST
	vp.scaling_3d_scale = _scale()
	vp.screen_space_aa = Viewport.SCREEN_SPACE_AA_DISABLED
	vp.msaa_3d = Viewport.MSAA_DISABLED
	vp.use_taa = false
	_strip_effects()
	var r := internal_res()
	_applied_res = r
	if _post: _post.set_shader_parameter("internal_res", r)
	for m in _cache.values():
		if m is ShaderMaterial and not m.has_meta("no_snap"): (m as ShaderMaterial).set_shader_parameter("snap_res", r * 0.5 * snap)

# ---------------------------------------------------------------- materials
func _convert(root: Node) -> void:
	for n in root.find_children("*", "", true, false):
		_convert_node(n)

var _tex_cache := {}

func _small(t: Texture2D) -> Texture2D:
	if texture_size <= 0 or maxi(t.get_width(), t.get_height()) <= texture_size: return t
	if _tex_cache.has(t): return _tex_cache[t]
	var img := t.get_image()
	if img == null: return t
	if img.is_compressed(): img.decompress()
	img.clear_mipmaps()
	var f := float(texture_size) / maxf(img.get_width(), img.get_height())
	img.resize(maxi(int(img.get_width() * f), 1), maxi(int(img.get_height() * f), 1), Image.INTERPOLATE_LANCZOS)
	img.generate_mipmaps()
	var out := ImageTexture.create_from_image(img)
	_tex_cache[t] = out
	return out

func _kept(n: Node) -> bool:
	while n and n != _place:
		if n.has_meta("ps1_keep"): return true
		n = n.get_parent()
	return false

func _convert_node(n: Node) -> void:
	if not is_instance_valid(n) or _kept(n): return
	if n is CSGShape3D and "material" in n:
		var m: Material = n.get("material")
		# Thin boxes (dado bands, baseboards, frames laid on a wall) get the flat treatment (see below).
		var thin: bool = n is CSGBox3D and minf((n as CSGBox3D).size.x, minf((n as CSGBox3D).size.y, (n as CSGBox3D).size.z)) < 0.05
		if m: n.set("material", _psx(m, thin))
	if n is GeometryInstance3D and (n as GeometryInstance3D).material_override:
		(n as GeometryInstance3D).material_override = _psx((n as GeometryInstance3D).material_override)
	if n is MeshInstance3D and (n as MeshInstance3D).mesh:
		var mi := n as MeshInstance3D
		# Flat meshes (pictures, signs, labels, panes) usually sit millimetres in front of another
		# surface; snapping moves the two by different amounts and the surface behind wins the depth
		# test, so flat meshes are not snapped and are drawn 1.5 cm nearer the camera.
		var ab := mi.mesh.get_aabb()
		var flat := minf(ab.size.x, minf(ab.size.y, ab.size.z)) < 0.01
		for i in mi.mesh.get_surface_count():
			var m := mi.get_surface_override_material(i)
			if m == null: m = mi.mesh.surface_get_material(i)
			if m: mi.set_surface_override_material(i, _psx(m, flat))

## Materials the PSX shader can't reproduce keep their own shader with nearest filtering only:
## alpha blending with albedo alpha < 1 (glass; glTF "BLEND" with an opaque colour, as Kenney exports
## everything, becomes a cut-out), emission (fixtures update their own material live; screens use emission
## textures), double-sided (vertex lighting only; per-pixel has a two-sided variant), billboards, next_pass. Opaque and cut-out materials convert,
## unshaded ones included (Kenney exports KHR_materials_unlit; here they should take the place's light).
func _psx(m: Material, flat := false) -> Material:
	if not (m is StandardMaterial3D): return m
	var key: Variant = [m, "flat"] if flat else m
	if _cache.has(key): return _cache[key]
	var s := m as StandardMaterial3D
	if s.emission_enabled or s.next_pass \
			or (s.cull_mode != BaseMaterial3D.CULL_BACK and not per_pixel_light) or s.billboard_mode != BaseMaterial3D.BILLBOARD_DISABLED \
			or (s.transparency in [BaseMaterial3D.TRANSPARENCY_ALPHA, BaseMaterial3D.TRANSPARENCY_ALPHA_DEPTH_PRE_PASS] and s.albedo_color.a < 0.99):
		var k := s.duplicate() as StandardMaterial3D
		k.texture_filter = BaseMaterial3D.TEXTURE_FILTER_NEAREST_WITH_MIPMAPS
		_cache[key] = k
		return k
	var p := ShaderMaterial.new()
	p.shader = (PSX_PIXEL_2S_SHADER if s.cull_mode == BaseMaterial3D.CULL_DISABLED else PSX_PIXEL_SHADER) if per_pixel_light else PSX_SHADER
	p.set_shader_parameter("modulate_color", s.albedo_color)
	p.set_shader_parameter("has_texture", s.albedo_texture != null)
	# Only tiling (triplanar) textures are shrunk: UV-mapped art (signs, posters, labels, atlases) stays
	# legible and its mipmaps keep it from aliasing.
	if s.albedo_texture: p.set_shader_parameter("albedoTex", _small(s.albedo_texture) if s.uv1_triplanar else s.albedo_texture)
	p.set_shader_parameter("uv_scale", Vector2(s.uv1_scale.x, s.uv1_scale.y))
	p.set_shader_parameter("uv_offset", Vector2(s.uv1_offset.x, s.uv1_offset.y))
	if s.uv1_triplanar:
		p.set_shader_parameter("world_uv", true)
		p.set_shader_parameter("local_projection", not s.uv1_world_triplanar)
		p.set_shader_parameter("world_uv_scale", Vector2(s.uv1_scale.x, s.uv1_scale.z if s.uv1_scale.z != 0 else s.uv1_scale.x))
	p.set_shader_parameter("affine_strength", brush_affine if s.uv1_triplanar else affine)
	if s.transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:   # scissor or hash: cut-outs (foliage)
		p.set_shader_parameter("alpha_scissor", s.alpha_scissor_threshold if s.transparency == BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR else 0.5)
	p.set_shader_parameter("snap_res", internal_res() * 0.5 * snap)
	if flat:
		p.set_meta("no_snap", true)
		p.set_shader_parameter("snap_res", Vector2.ZERO)
		p.set_shader_parameter("pull", 0.015)
	_cache[key] = p
	return p
