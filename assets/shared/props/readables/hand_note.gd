@tool
extends "res://assets/shared/props/readables/readable_base.gd"
## Something in the resident's own hand (Caveat): an index card, a lined sheet, a sticky note, a
## strip of masking tape used as a label, or a printed log sheet filled in by hand.
## `writing` is what is on the paper; [E] shows it again as plain text (set `text` to override, or
## `readable = false` for no prompt). Lines follow the paper's rules. For `log_sheet`, separate the
## columns of each line with "|" and set `column_titles` the same way.
## Origin = centre of the back, on the wall; +Z faces the room. Keep it to one hand: see docs/recipes/readables.md.

@export_multiline var writing := "":
	set(v): writing = v; _queue()
@export_enum("index_card", "lined_sheet", "sticky", "tape", "log_sheet", "plain") var paper := "index_card":
	set(v): paper = v; _queue()
@export_enum("pencil", "biro", "black", "marker", "red") var pen := "pencil":
	set(v): pen = v; _queue()
@export_enum("pinned", "taped", "none") var mount := "pinned":
	set(v): mount = v; _queue()
## Face size, metres. Zero = the paper's default.
@export var size := Vector2.ZERO:
	set(v): size = v; _queue()
## Letter (em) size in metres; 0 = the paper's default (shrinks to fit either way).
@export var em := 0.0:
	set(v): em = v; _queue()
@export_range(-12.0, 12.0) var tilt := 0.0:
	set(v): tilt = v; _queue()
## Printed title of a log sheet, and its column titles ("DATE|OUT|BACK").
@export var header := "":
	set(v): header = v; _queue()
@export var column_titles := "":
	set(v): column_titles = v; _queue()
## Column left edges as fractions of the width (log_sheet), e.g. [0.0, 0.16, 0.3].
@export var columns := PackedFloat32Array():
	set(v): columns = v; _queue()
@export var readable := true

func _ready() -> void:
	if not Engine.is_editor_hint() and readable and text.strip_edges() == "":
		text = writing.replace("|", "   ") if column_titles == "" else \
			column_titles.replace("|", "   ") + "\n" + writing.replace("|", "   ")
	super()

func _defaults() -> Dictionary:
	match paper:
		"index_card": return {"size": Vector2(0.127, 0.076), "em": 0.016, "pitch": 0.0115, "top": 0.02}
		"lined_sheet": return {"size": Vector2(0.148, 0.21), "em": 0.0155, "pitch": 0.0112, "top": 0.026}
		"sticky": return {"size": Vector2(0.076, 0.076), "em": 0.017, "pitch": 0.0, "top": 0.01}
		"tape": return {"size": Vector2(0.11, 0.025), "em": 0.018, "pitch": 0.0, "top": 0.0}
		"log_sheet": return {"size": Vector2(0.21, 0.297), "em": 0.0135, "pitch": 0.0122, "top": 0.05}
	return {"size": Vector2(0.105, 0.148), "em": 0.015, "pitch": 0.0, "top": 0.012}

func _build() -> void:
	var d := _defaults()
	var sz: Vector2 = size if size != Vector2.ZERO else d["size"]
	var e: float = em if em > 0.0 else d["em"]
	var pitch: float = d["pitch"]
	var top: float = d["top"]
	if pitch > 0.0 and em > 0.0:   # keep rules matched to a custom hand size
		pitch = e * (1.15 if paper == "log_sheet" else 0.72)
		if paper == "log_sheet": top = maxf(top, pitch * 3.2)
	var ink: Color = INK[pen]
	var hand := _font("hand", 600 if pen == "pencil" else 650)
	var r := deg_to_rad(tilt)
	var params := {"size": sz, "edge_dark": 0.12}
	var translucent := false
	match paper:
		"index_card":
			params.merge({"paper_color": Color(0.95, 0.94, 0.9), "rule_pitch": pitch, "rule_top": top,
				"rule_color": Color(0.55, 0.68, 0.86), "head_color": Color(0.85, 0.4, 0.42)})
		"lined_sheet":
			params.merge({"paper_color": Color(0.95, 0.95, 0.93), "rule_pitch": pitch, "rule_top": top,
				"rule_color": Color(0.62, 0.72, 0.86), "head_color": Color(0, 0, 0, 0), "margin_x": 0.02})
		"sticky":
			params.merge({"paper_color": Color(0.98, 0.9, 0.48), "fibre": 0.02, "edge_dark": 0.05, "curl": 1.0})
		"tape":
			params.merge({"paper_color": Color(0.9, 0.86, 0.72), "fibre": 0.05, "edge_dark": 0.0, "torn": 1.0, "rough": 0.6})
			translucent = true
			params["alpha"] = 0.97
		"log_sheet":
			var cols := PackedFloat32Array(columns)
			var cx := Vector4(-1, -1, -1, -1); var cx2 := Vector4(-1, -1, -1, -1)
			for i in range(1, mini(cols.size(), 9)):
				if i <= 4: cx[i - 1] = cols[i] * sz.x
				else: cx2[i - 5] = cols[i] * sz.x
			params.merge({"paper_color": Color(0.95, 0.95, 0.93), "rule_pitch": pitch, "rule_top": top,
				"rule_color": Color(0.5, 0.52, 0.56), "head_color": Color(0, 0, 0, 0), "header_h": top - pitch,
				"columns": cx, "columns2": cx2, "rule_width": 0.0005})
		_:
			params.merge({"paper_color": Color(0.94, 0.93, 0.89)})
	var z := 0.0015
	_quad(sz, _paper(params, translucent), Vector3(0, 0, z), tilt)
	_mount(sz, r)
	_collider(Vector3(sz.x, sz.y, 0.01), Vector3(0, 0, 0.005))
	var zt := z + 0.0006
	var pad := 0.008 if paper != "tape" else 0.006
	var corner := func(x: float, y: float) -> Vector3:
		return Vector3(x, y, 0).rotated(Vector3.BACK, r) + Vector3(0, 0, zt)
	if paper == "log_sheet":
		_build_log(sz, e, pitch, top, ink, hand, corner)
		return
	if paper == "tape":
		var te := _fit(writing, hand, e, Vector2(sz.x - pad * 2.0, sz.y * 0.95), -0.25)
		var th := _measure(writing, hand, te, sz.x - pad * 2.0, -0.25).y
		_label(writing, hand, te, ink, corner.call(0.0, th * 0.5 + te * 0.04), sz.x - pad * 2.0,
			HORIZONTAL_ALIGNMENT_CENTER, -0.25, tilt)
		return
	var w := sz.x - pad * 2.0 - (0.014 if paper == "lined_sheet" else 0.0)
	var x0 := -sz.x * 0.5 + pad + (0.014 if paper == "lined_sheet" else 0.0)
	if pitch > 0.0:
		# put each baseline just above a rule: line pitch = rule pitch
		var lines := int(floor((sz.y - top) / pitch)) + 1
		var fe := e
		# text with its own line breaks is set as written (shrink rather than re-wrap it)
		var own := writing.count("\n") + 1 if writing.contains("\n") else 0
		for i in 16:
			var hh := _measure(writing, hand, fe, w, 0.0)
			var n := roundi(hh.y / (hand.get_height(RASTER) * fe / RASTER))
			if n <= lines and hh.x <= w + 0.0005 and (own == 0 or n <= own): break
			fe *= 0.93
		var fh := hand.get_height(RASTER) * fe / RASTER
		var asc := hand.get_ascent(RASTER) * fe / RASTER
		var gap := (pitch - fh) / fe
		var y_first := sz.y * 0.5 - top + asc + pitch * 0.1   # baseline of line 1 just above the first rule
		_label(writing, hand, fe, ink, corner.call(x0, y_first), w, HORIZONTAL_ALIGNMENT_LEFT, gap, tilt)
	else:
		var fe2 := _fit(writing, hand, e, Vector2(w, sz.y - pad * 2.0), -0.1)
		var h2 := _measure(writing, hand, fe2, w, -0.1).y
		var align := HORIZONTAL_ALIGNMENT_CENTER if paper == "sticky" else HORIZONTAL_ALIGNMENT_LEFT
		var ax := 0.0 if align == HORIZONTAL_ALIGNMENT_CENTER else x0
		_label(writing, hand, fe2, ink, corner.call(ax, minf(h2 * 0.5, sz.y * 0.5 - pad)), w, align, -0.1, tilt)

func _mount(sz: Vector2, r: float) -> void:
	match mount:
		"pinned":
			var pin := _std(Color(0.12, 0.3, 0.62) if paper != "sticky" else Color(0.55, 0.12, 0.1), 0.35)
			# big sheets get a pin in each top corner, clear of the printed header
			# big sheets get a pin in each top corner, clear of the printed header; ruled cards one
			# in the top-right corner, clear of the first line
			var xs := [0.0]
			if paper == "log_sheet": xs = [-sz.x * 0.5 + 0.008, sz.x * 0.5 - 0.008]
			elif paper in ["index_card", "lined_sheet"]: xs = [sz.x * 0.5 - 0.009]
			var py := 0.006 if paper in ["index_card", "lined_sheet"] else 0.008
			for x: float in xs:
				_sphere(0.0045, pin, Vector3(x, sz.y * 0.5 - py, 0).rotated(Vector3.BACK, r) + Vector3(0, 0, 0.0055))
		"taped":
			var tape := _paper({"size": Vector2(0.04, 0.018), "paper_color": Color(0.92, 0.9, 0.82), "fibre": 0.01,
				"edge_dark": 0.0, "alpha": 0.5, "torn": 1.0, "rough": 0.3}, true)
			_quad(Vector2(0.04, 0.018), tape, Vector3(0, sz.y * 0.5 - 0.003, 0).rotated(Vector3.BACK, r) + Vector3(0, 0, 0.0026), r * 57.3 + 4.0)

func _build_log(sz: Vector2, e: float, pitch: float, top: float, ink: Color, hand: Font, corner: Callable) -> void:
	var cols := PackedFloat32Array(columns)
	if cols.is_empty(): cols = PackedFloat32Array([0.0])
	var printed := _font("sans")
	var pink := INK["print"]
	var margin := 0.02
	if header != "":
		var he := minf(0.014, (top - pitch) * 0.34)
		_label(header, printed, he, pink, corner.call(-sz.x * 0.5 + margin, sz.y * 0.5 - 0.008), sz.x - margin * 2.0,
			HORIZONTAL_ALIGNMENT_LEFT, 0.0, tilt)
	var titles := column_titles.split("|") if column_titles != "" else PackedStringArray()
	var col_w := func(i: int) -> float:
		var a := cols[i] * sz.x
		var b := (cols[i + 1] * sz.x) if i + 1 < cols.size() else sz.x
		return b - a - 0.004
	for i in titles.size():
		if i >= cols.size(): break
		var te := maxf(0.0045, pitch * 0.3)
		_label(titles[i].strip_edges(), printed, te, pink,
			corner.call(-sz.x * 0.5 + cols[i] * sz.x + 0.002, sz.y * 0.5 - (top - pitch) + te * 1.5), col_w.call(i))
	# handwritten rows: one Label3D per run of filled cells in a column, lines on the rules
	# (blank lines inside a Label3D lose their height, so a run never contains an empty cell)
	var rows := writing.split("\n")
	var fh := hand.get_height(RASTER) * e / RASTER
	var asc := hand.get_ascent(RASTER) * e / RASTER
	var gap := (pitch - fh) / e
	var y_first := sz.y * 0.5 - top + asc + pitch * 0.1
	for i in cols.size():
		var run := PackedStringArray()
		var start := 0
		for r in rows.size() + 1:
			var cells := rows[r].split("|") if r < rows.size() else PackedStringArray()
			var cell := cells[i].strip_edges() if i < cells.size() else ""
			if cell != "":
				if run.is_empty(): start = r
				run.append(cell)
			elif not run.is_empty():
				_label("\n".join(run), hand, e, ink,
					corner.call(-sz.x * 0.5 + cols[i] * sz.x + 0.002, y_first - start * pitch), col_w.call(i),
					HORIZONTAL_ALIGNMENT_LEFT, gap, tilt)
				run = PackedStringArray()
