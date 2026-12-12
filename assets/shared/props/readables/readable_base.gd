@tool
extends "res://core/kit/note.gd"
## Shared helpers for the readables kit (quote_card.gd, hand_note.gd, station_label.gd).
## Text is typeset live with Label3D in real OFL fonts (assets/shared/fonts), never baked into an
## image, so a wing agent changes words in the .tscn and nothing else. Faces are QuadMeshes with
## paper.gdshader (rules, margins and forms drawn in metres). Children are rebuilt on load and not saved.
## Convention for every readable: origin = centre of the back face, flat on the wall; local +Z faces
## the room. `text` (from note.gd) is what [E] shows; leave it empty for no prompt.

const FONTS := {
	"serif": "res://assets/shared/fonts/EBGaramond.ttf",
	"serif_italic": "res://assets/shared/fonts/EBGaramond-Italic.ttf",
	"greek": "res://assets/shared/fonts/GentiumBookPlus-Regular.ttf",
	"greek_italic": "res://assets/shared/fonts/GentiumBookPlus-Italic.ttf",
	"hand": "res://assets/shared/fonts/Caveat.ttf",
	"sans": "res://assets/shared/fonts/IBMPlexSansCondensed-SemiBold.ttf",
}
const INK := {
	"pencil": Color(0.19, 0.19, 0.21, 0.93),
	"biro": Color(0.08, 0.11, 0.38, 1.0),
	"black": Color(0.06, 0.06, 0.07, 0.95),
	"marker": Color(0.05, 0.05, 0.06, 1.0),
	"red": Color(0.6, 0.08, 0.06, 0.95),
	"print": Color(0.12, 0.12, 0.13, 1.0),
}
const PAPER_SHADER := preload("res://assets/shared/props/readables/paper.gdshader")
const PAPER_ALPHA_SHADER := preload("res://assets/shared/props/readables/paper_alpha.gdshader")
const RASTER := 64   # glyph raster size (px); world size comes from pixel_size

var _queued := false
var _root: Node3D

func _ready() -> void:
	if not Engine.is_editor_hint() and text.strip_edges() == "":
		prompt = ""
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.has_meta("_readable"): c.free()
	_root = Node3D.new()
	_root.set_meta("_readable", true)
	add_child(_root, false, Node.INTERNAL_MODE_FRONT)
	_build()

func _build() -> void:
	pass

# ---------------------------------------------------------------- helpers

static func is_greek(s: String) -> bool:
	for i in s.length():
		var u := s.unicode_at(i)
		if (u >= 0x0370 and u <= 0x03FF) or (u >= 0x1F00 and u <= 0x1FFF): return true
	return false

func _font(key: String, weight := 0) -> Font:
	var f: FontFile = load(FONTS[key])
	f.generate_mipmaps = true
	if weight <= 0: return f
	var v := FontVariation.new()
	v.base_font = f
	v.variation_opentype = {TextServerManager.get_primary_interface().name_to_tag("wght"): weight}
	return v

func _paper(params: Dictionary, translucent := false) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = PAPER_ALPHA_SHADER if translucent else PAPER_SHADER
	for k in params: m.set_shader_parameter(k, params[k])
	return m

func _std(c: Color, rough: float, metal := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c; m.roughness = rough; m.metallic = metal
	return m

func _quad(sz: Vector2, mat: Material, pos: Vector3, rot_z := 0.0) -> MeshInstance3D:
	var q := QuadMesh.new(); q.size = sz
	var mi := MeshInstance3D.new()
	mi.mesh = q; mi.material_override = mat; mi.position = pos
	mi.rotation_degrees = Vector3(0, 0, rot_z)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_root.add_child(mi)
	return mi

func _box(sz: Vector3, mat: Material, pos: Vector3, parent: Node3D = null) -> MeshInstance3D:
	var b := BoxMesh.new(); b.size = sz
	var mi := MeshInstance3D.new()
	mi.mesh = b; mi.material_override = mat; mi.position = pos
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	(parent if parent else _root).add_child(mi)
	return mi

func _sphere(r: float, mat: Material, pos: Vector3) -> MeshInstance3D:
	var s := SphereMesh.new(); s.radius = r; s.height = r * 2.0; s.radial_segments = 10; s.rings = 5
	var mi := MeshInstance3D.new()
	mi.mesh = s; mi.material_override = mat; mi.position = pos
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_root.add_child(mi)
	return mi

func _collider(sz: Vector3, pos: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var b := BoxShape3D.new(); b.size = sz
	cs.shape = b; cs.position = pos
	_root.add_child(cs)

## Measured height (m) of `s` set in `font` at em size `em` (m), wrapped to `width` (m; 0 = no wrap).
func _measure(s: String, font: Font, em: float, width: float, line_gap: float) -> Vector2:
	var fs := RASTER
	var px := em / fs
	var lines := s.split("\n")
	var w := 0.0
	var n := 0
	for line in lines:
		var sz := font.get_multiline_string_size(line, HORIZONTAL_ALIGNMENT_LEFT, width / px if width > 0.0 else -1.0, fs)
		w = maxf(w, sz.x)
		n += maxi(1, roundi(sz.y / font.get_height(fs)))
	return Vector2(w * px, (n * font.get_height(fs) + (n - 1) * line_gap * fs) * px)

## Largest em (<= em_max) at which `s` fits `box` (m).
func _fit(s: String, font: Font, em_max: float, box: Vector2, line_gap: float) -> float:
	var em := em_max
	for i in 24:
		var m := _measure(s, font, em, box.x, line_gap)
		if m.y <= box.y and m.x <= box.x + 0.0005: break
		em *= 0.93
	return em

## A Label3D whose block's top-left (align LEFT) / top-centre (CENTER) sits at `pos`.
## em = font size in metres; line_gap = extra space between lines as a fraction of em.
func _label(s: String, font: Font, em: float, ink: Color, pos: Vector3, width := 0.0,
		align := HORIZONTAL_ALIGNMENT_LEFT, line_gap := 0.0, rot_z := 0.0) -> Label3D:
	var l := Label3D.new()
	l.text = s
	l.font = font
	l.font_size = RASTER
	l.pixel_size = em / RASTER
	l.modulate = ink
	l.outline_size = 0
	l.shaded = true
	l.double_sided = false
	l.alpha_cut = Label3D.ALPHA_CUT_DISABLED
	l.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	l.horizontal_alignment = align
	l.vertical_alignment = VERTICAL_ALIGNMENT_TOP
	l.line_spacing = line_gap * RASTER
	l.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if width > 0.0:
		l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		l.width = width / l.pixel_size
	# Label3D puts the left edge (LEFT), centre (CENTER) or right edge (RIGHT) of the text at its origin,
	# and the top of the first line there too (VERTICAL_ALIGNMENT_TOP).
	var off := 0.0
	l.position = pos + Vector3(off, 0, 0).rotated(Vector3.BACK, deg_to_rad(rot_z))
	l.rotation_degrees = Vector3(0, 0, rot_z)
	_root.add_child(l)
	return l
