@tool
class_name ShelfRun
extends Node3D
## A run of wall shelving full of books, cheap enough to line a long library.
## Origin = floor level at the LEFT FRONT corner; the run goes along +X for `length` metres and
## the books face +Z (the aisle). The back is at z = -depth. One bay ~ `bay_width` (the bay count is
## round(length / bay_width), so the run always fits `length` exactly).
## Default look: birch plywood carcass (sides, boards, back) with visible ply edges. For white
## painted steel set frame_material + side_edge_material (see assets/shared/props/bookshelf_bay_white.tscn).
## Boards sit at slightly different heights from bay to bay, like adjustable shelving.
##
## Built as MultiMeshes in chunks of `chunk_bays` bays (a few draw calls per chunk):
##   sides  (frame_material, front edges side_edge_material)   plinth (frame_material)
##   boards (shelf_material, front edges edge_material)        back (shader: frame colour/texture
##          with baked occlusion under each board and beside each side, so bays read as recesses)
##   cards  (one alpha-tested quad of spine atlas per shelf, always drawn: the far look)
##   near   (one box per book; only within `near_range` m, via visibility range, in groups of
##          `near_chunk_bays` bays)
##   extras (leaning books, flat stacks, books lying on top of a row; always drawn)
## Book layouts come from assets/shared/props/books/spines.json + spines.png (make_spines.py),
## so near books and far cards show the same spines. Same `seed` = same books.
## No per-frame script cost. Collision: one box for the whole run.
## Adjacent runs: give them different seeds.

const BOOK_DIR := "res://assets/shared/props/books/"
const MAT_DIR := "res://assets/shared/materials/"
const SLOT := 0.032   ## adjustable-shelf slot pitch: boards move by +-1 slot per bay

@export var length := 7.6:
	set(v): length = v; _queue()
@export var bay_width := 0.95:
	set(v): bay_width = v; _queue()
@export var height := 2.3:
	set(v): height = v; _queue()
@export var depth := 0.32:
	set(v): depth = v; _queue()
## Number of book shelves per bay (the board under each, plus a top board).
@export_range(1, 10) var levels := 7:
	set(v): levels = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
## Average fraction of each shelf's width that holds books.
@export_range(0.0, 1.0) var fill := 0.9:
	set(v): fill = v; _queue()
## Chance that a shelf is left (almost) empty.
@export_range(0.0, 1.0) var empty_chance := 0.02:
	set(v): empty_chance = v; _queue()
## Chance that a shelf's free space gets a leaning book or a small flat stack.
@export_range(0.0, 1.0) var extras_chance := 0.6:
	set(v): extras_chance = v; _queue()
## Chance that a bay's inner boards are moved a slot up or down (0 = a perfectly even grid).
@export_range(0.0, 1.0) var board_jitter := 0.4:
	set(v): board_jitter = v; _queue()
@export var books := true:
	set(v): books = v; _queue()
## Beyond this distance (m) books are drawn only as the flat per-shelf cards.
@export var near_range := 7.0:
	set(v): near_range = v; _queue()
@export_range(1, 64) var chunk_bays := 8:
	set(v): chunk_bays = v; _queue()
## Near books are grouped more finely so `near_range` (measured to each group's centre) is precise.
@export_range(1, 16) var near_chunk_bays := 2:
	set(v): near_chunk_bays = v; _queue()
@export var plinth := 0.09:
	set(v): plinth = v; _queue()
@export var divider_thickness := 0.03:
	set(v): divider_thickness = v; _queue()
@export var board_thickness := 0.024:
	set(v): board_thickness = v; _queue()
## Draw the carcass materials with a one-fetch box-projected shader (albedo + colour + roughness
## of the given StandardMaterial3D; its normal/roughness maps are dropped). ~4 ms cheaper
## full-screen on the UHD 630 than world-triplanar materials. Off = use the materials as they are.
@export var cheap_materials := true:
	set(v): cheap_materials = v; _queue()
@export var has_back := true:
	set(v): has_back = v; _queue()
@export var collision := true:
	set(v): collision = v; _queue()
## Sides, plinth and back. Empty = birch_ply. The back panel copies its colour and albedo texture.
@export var frame_material: Material:
	set(v): frame_material = v; _queue()
## Front edges of the sides. Empty = birch_ply_edge_v (vertical plies).
@export var side_edge_material: Material:
	set(v): side_edge_material = v; _queue()
## Shelf boards. Empty = birch_ply.
@export var shelf_material: Material:
	set(v): shelf_material = v; _queue()
## Board front edges. Empty = birch_ply_edge (horizontal plies).
@export var edge_material: Material:
	set(v): edge_material = v; _queue()

static var _layout: Dictionary
static var _box_mesh: ArrayMesh
static var _book_mesh: ArrayMesh
static var _card_mesh: QuadMesh
static var _near_mat: ShaderMaterial
static var _card_mat: ShaderMaterial
static var _cheap := {}

var _queued := false
var _root: Node3D

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

# ------------------------------------------------------------------ shared resources
static func _load_layout() -> Dictionary:
	if _layout.is_empty():
		var f := FileAccess.open(BOOK_DIR + "spines.json", FileAccess.READ)
		if f:
			_layout = JSON.parse_string(f.get_as_text())
	return _layout

## Unit box centred on the origin. faces: any of "f" front (+Z), "k" back, "t" top, "b" bottom, "l", "r".
## With front_separate the front face is its own surface (surface 1). Winding: corners go
## (-u,-v) (+u,-v) (+u,+v) with u x v = -normal, i.e. clockwise seen from outside (Godot's front).
static func _make_box(faces: String, front_separate := false) -> ArrayMesh:
	var defs := {
		"f": [Vector3(0, 0, 1), Vector3(1, 0, 0), Vector3(0, -1, 0)],
		"k": [Vector3(0, 0, -1), Vector3(-1, 0, 0), Vector3(0, -1, 0)],
		"t": [Vector3(0, 1, 0), Vector3(1, 0, 0), Vector3(0, 0, 1)],
		"b": [Vector3(0, -1, 0), Vector3(1, 0, 0), Vector3(0, 0, -1)],
		"r": [Vector3(1, 0, 0), Vector3(0, 0, -1), Vector3(0, -1, 0)],
		"l": [Vector3(-1, 0, 0), Vector3(0, 0, 1), Vector3(0, -1, 0)],
	}
	var mesh := ArrayMesh.new()
	var groups: Array = [faces] if not front_separate else [faces.replace("f", ""), "f"]
	for g: String in groups:
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		for c in g:
			var d: Array = defs[c]
			var n: Vector3 = d[0]; var u: Vector3 = d[1]; var v: Vector3 = d[2]
			var o := n * 0.5
			var corners := [o - u * 0.5 - v * 0.5, o + u * 0.5 - v * 0.5, o + u * 0.5 + v * 0.5, o - u * 0.5 + v * 0.5]
			var uvs := [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]
			for i in [0, 1, 2, 0, 2, 3]:
				st.set_normal(n)
				st.set_uv(uvs[i])
				st.add_vertex(corners[i])
		st.generate_tangents()
		st.commit(mesh)
	return mesh

static func _resources() -> void:
	if _box_mesh: return
	_box_mesh = _make_box("fktblr")
	_book_mesh = _make_box("ftblr")
	_card_mesh = QuadMesh.new()
	var tex: Texture2D = load(BOOK_DIR + "spines.png")
	_near_mat = ShaderMaterial.new()
	_near_mat.shader = load(BOOK_DIR + "book.gdshader")
	_near_mat.set_shader_parameter("spines", tex)
	_card_mat = ShaderMaterial.new()
	_card_mat.shader = load(BOOK_DIR + "book_card.gdshader")
	_card_mat.set_shader_parameter("spines", tex)

func _mat(m: Material, fallback: String) -> Material:
	var src: Material = m if m else load(MAT_DIR + fallback)
	if not cheap_materials or not (src is StandardMaterial3D): return src
	if _cheap.has(src): return _cheap[src]
	var sm := src as StandardMaterial3D
	var cm := ShaderMaterial.new()
	cm.shader = load(BOOK_DIR + "carcass.gdshader")
	cm.set_shader_parameter("tint", sm.albedo_color)
	cm.set_shader_parameter("roughness", sm.roughness)
	cm.set_shader_parameter("use_tex", sm.albedo_texture != null)
	if sm.albedo_texture:
		cm.set_shader_parameter("albedo_tex", sm.albedo_texture)
		cm.set_shader_parameter("uv_scale", sm.uv1_scale.x)
	_cheap[src] = cm
	return cm

# ------------------------------------------------------------------ build
func _rebuild() -> void:
	_queued = false
	if _root:
		_root.free()
	_resources()
	_root = Node3D.new()
	_root.name = "_Built"
	add_child(_root, false, Node.INTERNAL_MODE_BACK)
	var lay := _load_layout()
	var n_bays: int = max(1, roundi(length / bay_width))
	var pitch: float = length / n_bays
	var frame_src: Material = frame_material if frame_material else load(MAT_DIR + "birch_ply.tres")
	var frame_mat := _mat(frame_material, "birch_ply.tres")
	var side_mesh := _make_box("fktblr", true)
	side_mesh.surface_set_material(0, frame_mat)
	side_mesh.surface_set_material(1, _mat(side_edge_material, "birch_ply_edge_v.tres"))
	var board_mesh := _make_box("fktblr", true)
	board_mesh.surface_set_material(0, _mat(shelf_material, "birch_ply.tres"))
	board_mesh.surface_set_material(1, _mat(edge_material, "birch_ply_edge.tres"))

	var t := divider_thickness
	var bt := board_thickness
	var back_t := 0.012 if has_back else 0.0
	var y0 := plinth + bt                                    # top of the bottom board
	var p := (height - bt - y0) / levels                     # nominal shelf pitch
	var board_d := depth - back_t - 0.008
	var board_z := -back_t - board_d * 0.5 - 0.004

	var back_mat := ShaderMaterial.new()
	back_mat.shader = load(BOOK_DIR + "shelf_back.gdshader")
	if frame_src is StandardMaterial3D:
		var sm := frame_src as StandardMaterial3D
		back_mat.set_shader_parameter("albedo", sm.albedo_color)
		if sm.albedo_texture:
			back_mat.set_shader_parameter("albedo_tex", sm.albedo_texture)
			back_mat.set_shader_parameter("use_tex", true)
			back_mat.set_shader_parameter("uv_scale", sm.uv1_scale.x)
		back_mat.set_shader_parameter("roughness", sm.roughness)
	for kv in [["y0", y0], ["pitch", p], ["slot", SLOT], ["bt", bt], ["levels", levels], ["height", height]]:
		back_mat.set_shader_parameter(kv[0], kv[1])

	for c0 in range(0, n_bays, chunk_bays):
		var c1: int = mini(c0 + chunk_bays, n_bays)
		var sides: Array[Transform3D] = []
		var plinths: Array[Transform3D] = []
		var boards: Array[Transform3D] = []
		var backs := PackedFloat32Array()
		var near_parts: Array[PackedFloat32Array] = []
		var near := PackedFloat32Array()
		var cards := PackedFloat32Array()
		var extras := PackedFloat32Array()
		var rng := RandomNumberGenerator.new()
		rng.seed = hash([seed, c0])
		for b in range(c0, c1):
			var xl := b * pitch
			# sides: one at each bay's left, plus the run's right end
			for xd in ([xl] if b < n_bays - 1 else [xl, length]):
				var xc := clampf(xd, t * 0.5, length - t * 0.5)
				sides.append(_xf(Vector3(xc, height * 0.5, -depth * 0.5), Vector3(t, height, depth)))
			var inner := pitch - t
			var xc_bay := xl + pitch * 0.5
			if b == 0: inner -= t * 0.5; xc_bay += t * 0.25
			if b == n_bays - 1: inner -= t * 0.5; xc_bay -= t * 0.25
			plinths.append(_xf(Vector3(xc_bay, plinth * 0.5, -depth * 0.5 - 0.02), Vector3(inner, plinth, depth - 0.04)))
			# board heights for this bay: inner boards may sit a slot higher or lower
			var ys: Array[float] = []
			var code := 0.0
			for k in levels + 1:
				var off := 0
				if k > 0 and k < levels and rng.randf() < board_jitter:
					off = -1 if rng.randf() < 0.5 else 1
				if k > 0 and k < levels:
					code += (off + 1) * pow(3.0, k - 1)
				ys.append(y0 + k * p + off * SLOT)
			for k in levels + 1:
				boards.append(_xf(Vector3(xc_bay, ys[k] - bt * 0.5, board_z), Vector3(inner, bt, board_d)))
			if has_back:
				_push(backs, _xf(Vector3(xc_bay, height * 0.5, -depth + back_t * 0.5), Vector3(inner, height, back_t)),
					Color(xc_bay, inner, code, 0.0))
			if (b - c0) % near_chunk_bays == 0 and not near.is_empty():
				near_parts.append(near); near = PackedFloat32Array()
			if books and lay:
				var left := xc_bay - inner * 0.5 + 0.004
				var bay_fill := fill + rng.randf_range(-0.08, 0.04)
				for k in levels:
					var clear := ys[k + 1] - bt - ys[k] - 0.008
					_fill_shelf(rng, lay, Vector3(left, ys[k], 0.0), inner - 0.008, clear, bay_fill, near, cards, extras)
		var ch := Node3D.new()
		ch.name = "Chunk%d" % (c0 / chunk_bays)
		_root.add_child(ch)
		_mmi_buf(ch, "Back", _box_mesh, backs, back_mat, 0.0, true)
		_mmi(ch, "Sides", side_mesh, sides, null)
		_mmi(ch, "Plinth", _box_mesh, plinths, frame_mat)
		_mmi(ch, "Boards", board_mesh, boards, null)
		_mmi_buf(ch, "Cards", _card_mesh, cards, _card_mat, 0.0, false)
		_mmi_buf(ch, "Extras", _book_mesh, extras, _near_mat, 0.0, false)
		near_parts.append(near)
		for ni in near_parts.size():
			_mmi_buf(ch, "Near%d" % ni, _book_mesh, near_parts[ni], _near_mat, near_range, false)

	if collision:
		var body := StaticBody3D.new()
		body.name = "Collision"
		var cs := CollisionShape3D.new()
		var sh := BoxShape3D.new()
		sh.size = Vector3(length, height, depth)
		cs.shape = sh
		cs.position = Vector3(length * 0.5, height * 0.5, -depth * 0.5)
		body.add_child(cs)
		_root.add_child(body)

static func _xf(center: Vector3, size: Vector3) -> Transform3D:
	return Transform3D(Basis.from_scale(size), center)

func _mmi(parent: Node, name_: String, mesh: Mesh, xfs: Array[Transform3D], mat: Material) -> void:
	if xfs.is_empty(): return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	mm.instance_count = xfs.size()
	for i in xfs.size():
		mm.set_instance_transform(i, xfs[i])
	var mi := MultiMeshInstance3D.new()
	mi.name = name_
	mi.multimesh = mm
	if mat: mi.material_override = mat
	parent.add_child(mi)

## buf: 16 floats per instance (12 transform floats, row-major 3x4, then INSTANCE_CUSTOM rgba)
func _mmi_buf(parent: Node, name_: String, mesh: Mesh, buf: PackedFloat32Array, mat: Material, vis_end: float, shadows: bool) -> void:
	if buf.is_empty(): return
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_custom_data = true
	mm.mesh = mesh
	mm.instance_count = buf.size() / 16
	mm.buffer = buf
	var mi := MultiMeshInstance3D.new()
	mi.name = name_
	mi.multimesh = mm
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	if vis_end > 0.0:
		mi.visibility_range_end = vis_end
		mi.visibility_range_end_margin = 1.0
	parent.add_child(mi)

static func _push(buf: PackedFloat32Array, xf: Transform3D, custom: Color) -> void:
	var b := xf.basis
	buf.append_array([b.x.x, b.y.x, b.z.x, xf.origin.x,
		b.x.y, b.y.y, b.z.y, xf.origin.y,
		b.x.z, b.y.z, b.z.z, xf.origin.z,
		custom.r, custom.g, custom.b, custom.a])

# ------------------------------------------------------------------ books
## One shelf: a window of a strip from the atlas (upright books + the same strip as a far card),
## then maybe a leaning book or a small flat stack in the free space.
## o = shelf's left front corner on the board top; avail = free width; clear = free height.
func _fill_shelf(rng: RandomNumberGenerator, lay: Dictionary, o: Vector3, avail: float, clear: float, bay_fill: float,
		near: PackedFloat32Array, cards: PackedFloat32Array, extras: PackedFloat32Array) -> void:
	var W: float = lay["width"]; var H: float = lay["height"]
	var ppm: float = lay["px_per_m"]; var row_h: float = lay["row_h"]
	var rows: Array = lay["rows"]
	var cand := []
	var lowest: Dictionary = rows[0]
	for r: Dictionary in rows:
		if float(r["max_h"]) / ppm <= clear: cand.append(r)
		if r["max_h"] < lowest["max_h"]: lowest = r
	var squeeze := cand.is_empty()          # nothing fits: use the lowest strip, drop books that are too tall
	if squeeze: cand.append(lowest)
	var f := clampf(bay_fill + rng.randf_range(-0.1, 0.06), 0.0, 1.0)
	if rng.randf() < 0.06: f = minf(f, rng.randf_range(0.35, 0.7))
	if rng.randf() < empty_chance: f = rng.randf_range(0.0, 0.15)
	if f <= 0.001: return
	var row: Dictionary = cand[rng.randi() % cand.size()]
	var bk: Array = row["books"]
	var yb: float = row["y"]
	var mirror := rng.randf() < 0.5
	var step := -1 if mirror else 1
	# start somewhere that leaves a full shelf's worth of strip in the reading direction
	var need := avail * ppm
	var last: Array = bk[-1]
	var i0 := 0
	for tries in 6:
		i0 = rng.randi() % bk.size()
		var room: float = (bk[i0][0] + bk[i0][1] - bk[0][0]) if mirror else (last[0] + last[1] - bk[i0][0])
		if room >= need: break
	# collect the window
	var sel := []
	var i := i0
	var x_first: float = bk[i0][0] + (bk[i0][1] if mirror else 0.0)
	var used := 0.0
	while i >= 0 and i < bk.size():
		var e: Array = bk[i]
		var x_far: float = (x_first - e[0]) if mirror else (e[0] + e[1] - x_first)
		if x_far / ppm > avail * f: break
		sel.append(e)
		used = x_far / ppm
		i += step
	if sel.is_empty(): return
	var front := -0.014
	var slack := avail - used
	var shift := 0.0
	var lean_left := true
	if rng.randf() < 0.35:            # books pushed to the right end instead
		shift = slack; lean_left = false
	var placed := []                  # [x_left, w, h] of upright books, shelf-local
	var recess := 0.0                 # books pushed back a little, in runs
	for e: Array in sel:
		var bx: float = ((x_first - e[0] - e[1]) if mirror else (e[0] - x_first)) / ppm
		var w: float = e[1] / ppm; var h: float = e[2] / ppm
		if h > clear: continue        # only when squeezed
		if rng.randf() < 0.18: recess = rng.randf_range(0.0, 0.013) if rng.randf() < 0.6 else 0.0
		var fz := front - recess - rng.randf_range(0.0, 0.002)
		var d: float = minf(e[3], depth - 0.012 - 0.006 + fz)   # stays clear of the back panel
		placed.append([shift + bx, w, h])
		var u0: float = e[0] / W; var u1: float = (e[0] + e[1]) / W
		if mirror: var tmp := u0; u0 = u1; u1 = tmp
		_push(near, _xf(o + Vector3(shift + bx + w * 0.5, h * 0.5, fz - d * 0.5), Vector3(w, h, d)),
			Color(u0, (yb - e[2]) / H, u1, yb / H))
	# the far card: same window of the strip, a little behind the deepest spine face
	var ch := minf(row_h / ppm, clear)
	var cu0 := x_first / W
	var cu1 := (x_first - used * ppm) / W if mirror else (x_first + used * ppm) / W
	_push(cards, _xf(o + Vector3(shift + used * 0.5, ch * 0.5, front - 0.018), Vector3(used, ch, 1.0)),
		Color(cu0, (yb - ch * ppm) / H, cu1, yb / H))
	# now and then a book lying flat across the tops, resting on the tallest books under it
	if rng.randf() < 0.07 and not placed.is_empty():
		var e := _rand_book(rng, rows, minf(used, 0.3) * ppm, 12)
		if not e.is_empty():
			var w: float = e[1] / ppm; var h: float = e[2] / ppm
			var x := shift + rng.randf_range(0.0, maxf(0.0, used - h))
			var rest := 0.0
			for q: Array in placed:
				if q[0] < x + h and q[0] + q[1] > x: rest = maxf(rest, q[2])
			if rest > 0.0 and rest + w <= clear and x + h <= avail:
				_lying(extras, o + Vector3(x + h * 0.5, rest + w * 0.5, 0), e, rng, W, H, front, 0.0)
	# extras in the free space
	if rng.randf() > extras_chance or slack < 0.05 or placed.is_empty(): return
	if rng.randf() < 0.55:
		var e := _rand_book(rng, rows, clear * ppm, 20)      # leaners are proper books, >= 2 cm thick
		if e.is_empty(): return
		var w: float = e[1] / ppm; var h: float = e[2] / ppm; var d: float = minf(e[3], depth - 0.05)
		var th := deg_to_rad(rng.randf_range(8.0, 19.0))
		if h * cos(th) + w * sin(th) > clear: return
		# the neighbour it leans on
		var nb: Array = placed[-1] if lean_left else placed[0]
		var hn: float = nb[2]
		var reach := minf(hn, h * cos(th)) * tan(th)
		var v0: float = (_row_y(rows, e) - e[2]) / H; var v1: float = _row_y(rows, e) / H
		var xf: Transform3D
		if lean_left:   # pivots on its bottom-left corner, top resting on the neighbour's top-right corner
			var px: float = nb[0] + nb[1] + reach + 0.002
			if px + w * cos(th) > avail: return
			var bas := Basis(Vector3(0, 0, 1), th)
			var c := Vector3(px, 0, 0) + bas * Vector3(w * 0.5, h * 0.5, 0)
			xf = Transform3D(bas * Basis.from_scale(Vector3(w, h, d)), o + Vector3(c.x, c.y, front - d * 0.5))
		else:
			var px: float = nb[0] - reach - 0.002
			if px - w * cos(th) < 0.0: return
			var bas := Basis(Vector3(0, 0, 1), -th)
			var c := Vector3(px, 0, 0) + bas * Vector3(-w * 0.5, h * 0.5, 0)
			xf = Transform3D(bas * Basis.from_scale(Vector3(w, h, d)), o + Vector3(c.x, c.y, front - d * 0.5))
		_push(extras, xf, Color(e[0] / W, v0, (e[0] + e[1]) / W, v1))
	else:
		# a small flat stack, biggest at the bottom, in the free space
		var picks := []
		for n in rng.randi_range(2, 5):
			var e := _rand_book(rng, rows, minf(slack - 0.03, 0.3) * ppm, 10)
			if not e.is_empty(): picks.append(e)
		if picks.is_empty(): return
		picks.sort_custom(func(a, b): return a[2] > b[2])
		var big: float = picks[0][2] / ppm
		var hw := big * 0.5 + 0.004                     # half footprint incl. a little yaw
		var lo := (used + 0.01 + hw) if lean_left else hw
		var hi := (avail - hw) if lean_left else (shift - 0.01 - hw)
		if hi < lo: return
		var cx := rng.randf_range(lo, hi)
		var hy := 0.0
		for e: Array in picks:
			var w: float = e[1] / ppm
			if hy + w > clear - 0.01: break
			_lying(extras, o + Vector3(cx + rng.randf_range(-0.003, 0.003), hy + w * 0.5, 0), e, rng, W, H, front, 0.03)
			hy += w

func _lying(buf: PackedFloat32Array, c: Vector3, e: Array, rng: RandomNumberGenerator, W: float, H: float, front: float, yaw: float) -> void:
	var ppm: float = _layout["px_per_m"]
	var w: float = e[1] / ppm; var h: float = e[2] / ppm; var d: float = minf(e[3], depth - 0.05)
	var y := _row_y(_layout["rows"], e)
	var flip := rng.randf() < 0.5
	var bas := Basis(Vector3.UP, rng.randf_range(-yaw, yaw)) * Basis(Vector3(0, 0, 1), PI * 0.5 if flip else -PI * 0.5)
	var xf := Transform3D(bas * Basis.from_scale(Vector3(w, h, d)), Vector3(c.x, c.y, front - 0.004 - d * 0.5))
	_push(buf, xf, Color(e[0] / W, (y - e[2]) / H, (e[0] + e[1]) / W, y / H))

## A random book no taller than max_h_px and at least min_w_px thick; returns the JSON entry with
## its row index appended, or [].
func _rand_book(rng: RandomNumberGenerator, rows: Array, max_h_px: float, min_w_px: float) -> Array:
	for tries in 12:
		var ri := rng.randi() % rows.size()
		var bk: Array = rows[ri]["books"]
		var e: Array = bk[rng.randi() % bk.size()]
		if e[2] <= max_h_px and e[1] >= min_w_px:
			return e + [ri]
	return []

static func _row_y(rows: Array, e: Array) -> float:
	return float(rows[int(e[-1])]["y"])
