@tool
extends "res://assets/shared/props/readables/readable_base.gd"
## A Latin or Greek line typeset on a card: framed under glass, pinned, taped, or an engraved plate.
## Simplest use: set `quote` to an id from quotes.json and `style`; original, source and gloss fill
## themselves in. [E] shows the plain English gloss and the source (`text` overrides that).
## Greek is detected and set in Gentium Book Plus (full polytonic); Latin in EB Garamond.
## Origin = centre of the back, on the wall; +Z faces the room. Quotes are rare: see docs/recipes/readables.md.

const QUOTES := "res://assets/shared/props/readables/quotes.json"

## Id in quotes.json; fills original/source/gloss when those are empty.
@export var quote := "":
	set(v): quote = v; _queue()
@export_multiline var original := "":
	set(v): original = v; _queue()
@export var source := "":
	set(v): source = v; _queue()
@export_multiline var gloss := "":
	set(v): gloss = v; _queue()
@export_enum("framed", "pinned", "taped", "plate") var style := "framed":
	set(v): style = v; _queue()
## Card face (inside any frame), metres. Zero = the style's default.
@export var size := Vector2.ZERO:
	set(v): size = v; _queue()
## Largest letter (em) size in metres; the text shrinks to fit the card.
@export var em := 0.024:
	set(v): em = v; _queue()
## Print the English gloss small under the source (default: [E] only).
@export var gloss_label := false:
	set(v): gloss_label = v; _queue()
@export_range(-8.0, 8.0) var tilt := 0.0:
	set(v): tilt = v; _queue()
@export var paper_color := Color(0.94, 0.92, 0.86):
	set(v): paper_color = v; _queue()
@export var frame_color := Color(0.16, 0.12, 0.09):
	set(v): frame_color = v; _queue()
@export var ink := Color(0.07, 0.06, 0.05, 1.0):
	set(v): ink = v; _queue()

var _orig := ""
var _src := ""
var _gloss := ""

func _ready() -> void:
	_resolve()
	if not Engine.is_editor_hint() and text.strip_edges() == "" and _gloss != "":
		text = _gloss + ("\n\n" + _src if _src != "" else "")
		prompt = "Read"
	super()

func _resolve() -> void:
	_orig = original; _src = source; _gloss = gloss
	if quote == "" or (_orig != "" and _src != "" and _gloss != ""): return
	var f := FileAccess.open(QUOTES, FileAccess.READ)
	if f == null: return
	var data = JSON.parse_string(f.get_as_text())
	if not (data is Array): return
	for q in data:
		if q is Dictionary and q.get("id", "") == quote:
			if _orig == "": _orig = str(q.get("text", ""))
			if _src == "": _src = str(q.get("source_line", ""))
			if _gloss == "": _gloss = str(q.get("translation", ""))
			return
	push_warning("quote_card: no quote '%s' in quotes.json" % quote)

func _default_size() -> Vector2:
	match style:
		"framed": return Vector2(0.21, 0.26)
		"plate": return Vector2(0.42, 0.075)
	return Vector2(0.15, 0.105)

func _build() -> void:
	_resolve()
	var sz := size if size != Vector2.ZERO else _default_size()
	var greek := is_greek(_orig)
	var f_main := _font("greek" if greek else "serif", 0 if greek else 640)   # 520 read faint at 1.5 m (2026-12-10)
	var f_src := _font("serif_italic", 500)
	var z := 0.0
	match style:
		"framed":
			var fw := 0.022; var depth := 0.022
			var fm := _std(frame_color, 0.55)
			var outer := sz + Vector2(fw, fw) * 2.0
			_box(Vector3(outer.x, fw, depth), fm, Vector3(0, (outer.y - fw) * 0.5, depth * 0.5))
			_box(Vector3(outer.x, fw, depth), fm, Vector3(0, -(outer.y - fw) * 0.5, depth * 0.5))
			_box(Vector3(fw, sz.y, depth), fm, Vector3((outer.x - fw) * 0.5, 0, depth * 0.5))
			_box(Vector3(fw, sz.y, depth), fm, Vector3(-(outer.x - fw) * 0.5, 0, depth * 0.5))
			_box(Vector3(sz.x, sz.y, 0.004), _std(Color(0.3, 0.28, 0.25), 0.9), Vector3(0, 0, 0.002))
			z = 0.008
			_quad(sz, _paper({"size": sz, "paper_color": paper_color, "edge_dark": 0.0, "fibre": 0.02}), Vector3(0, 0, z))
			# glass: a faint sheen only, so the text stays readable
			var g := StandardMaterial3D.new()
			g.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			g.albedo_color = Color(0.9, 0.95, 1.0, 0.05); g.roughness = 0.04; g.metallic_specular = 0.6
			_quad(sz, g, Vector3(0, 0, depth - 0.004))
			_collider(Vector3(outer.x, outer.y, depth), Vector3(0, 0, depth * 0.5))
		"plate":
			var brass := _std(Color(0.62, 0.48, 0.26), 0.32, 0.9)
			_box(Vector3(sz.x, sz.y, 0.004), brass, Vector3(0, 0, 0.002))
			var screw := _std(Color(0.45, 0.4, 0.33), 0.4, 0.9)
			for sx in [-1.0, 1.0]:
				_sphere(0.0035, screw, Vector3(sx * (sz.x * 0.5 - 0.012), 0, 0.004))
			z = 0.0045
			var pe := _fit(_orig.replace("\n", " "), f_main, em, Vector2(sz.x - 0.05, sz.y * 0.7), 0.0)
			var m := _measure(_orig.replace("\n", " "), f_main, pe, sz.x - 0.05, 0.0)
			_label(_orig.replace("\n", " "), f_main, pe, Color(0.12, 0.09, 0.05, 0.92), Vector3(0, m.y * 0.5, z),
				sz.x - 0.05, HORIZONTAL_ALIGNMENT_CENTER)
			_collider(Vector3(sz.x, sz.y, 0.01), Vector3(0, 0, 0.005))
			return
		_:
			z = 0.0015
			_quad(sz, _paper({"size": sz, "paper_color": paper_color, "edge_dark": 0.14}), Vector3(0, 0, z), tilt)
			var r := deg_to_rad(tilt)
			if style == "pinned":
				var pin := _std(Color(0.55, 0.12, 0.1), 0.35)
				_sphere(0.005, pin, Vector3(0, sz.y * 0.5 - 0.012, 0).rotated(Vector3.BACK, r) + Vector3(0, 0, 0.006))
			else:
				var tape := _paper({"size": Vector2(0.05, 0.02), "paper_color": Color(0.92, 0.9, 0.82), "fibre": 0.01,
					"edge_dark": 0.0, "alpha": 0.45, "torn": 1.0, "rough": 0.3}, true)
				for sx in [-1.0, 1.0]:
					var p := Vector3(sx * (sz.x * 0.5 - 0.012), sz.y * 0.5 - 0.004, 0).rotated(Vector3.BACK, r)
					_quad(Vector2(0.05, 0.02), tape, p + Vector3(0, 0, 0.0025), tilt + sx * 35.0)
			_collider(Vector3(sz.x, sz.y, 0.01), Vector3(0, 0, 0.005))
	# text block: original, then source (and gloss), centred vertically on the card
	var pad := sz.x * 0.08
	var w := sz.x - pad * 2.0
	var src_em := 0.0; var gl_em := 0.0
	var budget_y := sz.y - pad * 2.0
	src_em = minf(em * 0.55, 0.011)
	var src_h := _measure(_src, f_src, src_em, w, 0.0).y if _src != "" else 0.0
	var gl_h := 0.0
	if gloss_label and _gloss != "":
		gl_em = minf(em * 0.45, 0.009)
		gl_h = _measure(_gloss, f_src, gl_em, w, 0.05).y
	var gap := em * 0.8
	var main_box := Vector2(w, budget_y - src_h - gl_h - gap * (1.0 + (1.0 if gl_h > 0.0 else 0.0)))
	var me := _fit(_orig, f_main, em, main_box, -0.08)
	var mh := _measure(_orig, f_main, me, w, -0.08).y
	var total := mh + (gap + src_h if src_h > 0.0 else 0.0) + (gap * 0.6 + gl_h if gl_h > 0.0 else 0.0)
	var y := total * 0.5
	var rz := tilt if style != "framed" else 0.0
	var rr := deg_to_rad(rz)
	_label(_orig, f_main, me, ink, Vector3(0, y, 0).rotated(Vector3.BACK, rr) + Vector3(0, 0, z + 0.0006),
		w, HORIZONTAL_ALIGNMENT_CENTER, -0.08, rz)
	y -= mh + gap
	if _src != "":
		_label(_src, f_src, src_em, Color(ink.r, ink.g, ink.b, ink.a * 0.85),
			Vector3(0, y, 0).rotated(Vector3.BACK, rr) + Vector3(0, 0, z + 0.0006), w, HORIZONTAL_ALIGNMENT_CENTER, 0.0, rz)
		y -= src_h + gap * 0.6
	if gl_h > 0.0:
		_label(_gloss, f_src, gl_em, Color(ink.r, ink.g, ink.b, ink.a * 0.75),
			Vector3(0, y, 0).rotated(Vector3.BACK, rr) + Vector3(0, 0, z + 0.0006), w, HORIZONTAL_ALIGNMENT_CENTER, 0.05, rz)
