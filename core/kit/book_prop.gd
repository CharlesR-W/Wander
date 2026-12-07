@tool
class_name BookProp
extends MeshInstance3D
## A loose book lying on a table/floor: closed, open face-up (reading), or open face-down (tent).
## Origin = centre of its footprint on the surface it lies on; the book's head (top of the
## pages) points to -Z, so a reader sits at +Z. Closed: the spine is on the -X side.
## Spine and cover colour come from the ShelfRun spine atlas (assets/shared/props/books/), so loose
## books match the shelves. `book` picks a spine (-1 = random from `seed`); `size` overrides the
## dimensions (x = cover width, y = thickness, z = height; 0 = from the atlas book).
## One mesh with up to 4 surfaces (covers/spine, page edges, printed pages, cover image); ~100-250 triangles.

const BOOK_DIR := "res://assets/shared/props/books/"
const FULL := Rect2(0, 0, 1, 1)

@export_enum("closed", "open", "face_down") var pose := "closed":
	set(v): pose = v; _queue()
@export var seed := 0:
	set(v): seed = v; _queue()
@export var book := -1:
	set(v): book = v; _queue()
@export var size := Vector3.ZERO:
	set(v): size = v; _queue()
## open / face_down: fraction of the pages on the left.
@export_range(0.05, 0.95) var split := 0.45:
	set(v): split = v; _queue()
## face_down: how far each half droops from horizontal (degrees).
@export_range(3.0, 40.0) var tent_angle := 14.0:
	set(v): tent_angle = v; _queue()
## open: the printed spread (left page = left half of the image).
@export var pages_texture: Texture2D:
	set(v): pages_texture = v; _queue()
## Optional front-cover image (closed: the top face; face_down: the right half's cover).
@export var cover_texture: Texture2D:
	set(v): cover_texture = v; _queue()

static var _mat_atlas: StandardMaterial3D
static var _mat_edge: StandardMaterial3D
static var _mat_pages: StandardMaterial3D
var _queued := false

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

static func _mats() -> void:
	if _mat_atlas: return
	_mat_atlas = StandardMaterial3D.new()
	_mat_atlas.albedo_texture = load(BOOK_DIR + "spines.png")
	_mat_atlas.roughness = 0.8
	_mat_atlas.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	_mat_edge = StandardMaterial3D.new()
	_mat_edge.albedo_texture = load(BOOK_DIR + "page_edge.png")
	_mat_edge.roughness = 0.9
	_mat_edge.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	_mat_pages = StandardMaterial3D.new()
	_mat_pages.roughness = 0.85
	_mat_pages.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC

# ------------------------------------------------------------------ geometry helpers
var _st: Array[SurfaceTool] = []
var _count := [0, 0, 0, 0]

func _tri(si: int, a: Vector3, b: Vector3, c: Vector3, ua: Vector2, ub: Vector2, uc: Vector2, n: Vector3) -> void:
	# Godot front faces are clockwise seen from the front: cross(b-a, c-a) must point away from n.
	if (b - a).cross(c - a).dot(n) > 0.0:
		var t := b; b = c; c = t
		var tu := ub; ub = uc; uc = tu
	var st := _st[si]
	_count[si] += 1
	for p in [[a, ua], [b, ub], [c, uc]]:
		st.set_normal(n)
		st.set_uv(p[1])
		st.add_vertex(p[0])

func _quad(si: int, p: Array, uv: Array, n: Vector3) -> void:
	_tri(si, p[0], p[1], p[2], uv[0], uv[1], uv[2], n)
	_tri(si, p[0], p[2], p[3], uv[0], uv[2], uv[3], n)

## Box with transform xf and size s. spec: face -> [surface, Rect2 uv, swap_uv]. Faces: px nx py ny pz nz.
## Side faces map V to -Y (so page-edge lines run horizontally); top/bottom map U to X, V to Z.
func _box(xf: Transform3D, s: Vector3, spec: Dictionary) -> void:
	var e := s * 0.5
	var faces := {
		"px": [Vector3.RIGHT, Vector3.FORWARD, Vector3.DOWN], "nx": [Vector3.LEFT, Vector3.BACK, Vector3.DOWN],
		"pz": [Vector3.BACK, Vector3.RIGHT, Vector3.DOWN], "nz": [Vector3.FORWARD, Vector3.LEFT, Vector3.DOWN],
		"py": [Vector3.UP, Vector3.RIGHT, Vector3.BACK], "ny": [Vector3.DOWN, Vector3.RIGHT, Vector3.FORWARD],
	}
	for k: String in spec:
		var f: Array = faces[k]
		var n: Vector3 = f[0]; var u: Vector3 = f[1]; var v: Vector3 = f[2]
		var c := n * e
		var eu := (u * e).length(); var ev := (v * e).length()
		var pts := [c - u * eu - v * ev, c + u * eu - v * ev, c + u * eu + v * ev, c - u * eu + v * ev]
		var sp: Array = spec[k]
		var r: Rect2 = sp[1]
		var uvs := [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]
		var out := []
		for i in 4:
			var q: Vector2 = uvs[i]
			if sp.size() > 2 and sp[2]: q = Vector2(q.y, q.x)
			out.append(r.position + q * r.size)
		var wp := []
		for p in pts: wp.append(xf * p)
		_quad(sp[0], wp, out, (xf.basis * n).normalized())

# ------------------------------------------------------------------ build
func _rebuild() -> void:
	_queued = false
	_mats()
	var lay := ShelfRun._load_layout()
	if lay.is_empty(): return
	var W: float = lay["width"]; var H: float = lay["height"]; var ppm: float = lay["px_per_m"]
	var rows: Array = lay["rows"]
	# pick a spine
	var all_n := 0
	for r: Dictionary in rows: all_n += (r["books"] as Array).size()
	var idx := book
	if idx < 0:
		var rng := RandomNumberGenerator.new(); rng.seed = hash([seed, "book"])
		for tries in 20:
			idx = rng.randi() % all_n
			var ee := _entry(rows, idx)
			if ee[1] >= (24 if pose != "closed" else 14) and ee[2] >= 190 and (pose == "closed" or ee[4] in ["cloth", "journal"]): break
	var e := _entry(rows, idx % all_n)
	var ry: float = e[-1]
	var spine := Rect2(e[0] / W, (ry - e[2]) / H, e[1] / W, e[2] / H)
	# covers use surface 3: cloth detail (or cover_texture) tinted with the book's colour.
	# `cover` = a plain patch of it (board edges); FULL = the whole image (the front/back faces).
	var cover := Rect2(0.03, 0.5, 0.02, 0.02)
	var D: float = size.x if size.x > 0 else e[3]        # cover width
	var T: float = size.y if size.y > 0 else e[1] / ppm  # thickness
	var L: float = size.z if size.z > 0 else e[2] / ppm  # height (along Z)
	var edge := Rect2(0, 0, 1, 1)
	_st.clear()
	_count = [0, 0, 0, 0]
	for i in 4:
		var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES); _st.append(st)
	var c := 0.0025   # board
	var o := 0.003    # board overhang beyond the pages
	match pose:
		"closed":
			var top_spec := [3, FULL]
			var cov := {"px": [3, cover], "nx": [3, cover], "pz": [3, cover], "nz": [3, cover], "py": [3, cover], "ny": [3, cover]}
			_box(Transform3D(Basis(), Vector3(0, c * 0.5, 0)), Vector3(D, c, L), cov)
			var top := cov.duplicate(); top["py"] = top_spec
			_box(Transform3D(Basis(), Vector3(0, T - c * 0.5, 0)), Vector3(D, c, L), top)
			# spine: across the thickness = across the atlas spine, along the book = down the spine
			_box(Transform3D(Basis(), Vector3(-D * 0.5 + c * 0.5, T * 0.5, 0)), Vector3(c, T, L),
				{"nx": [0, Rect2(spine.position + Vector2(spine.size.x, 0), Vector2(-spine.size.x, spine.size.y)), true], "pz": [3, cover], "nz": [3, cover]})
			_box(Transform3D(Basis(), Vector3(c * 0.5 - o * 0.5, T * 0.5, 0)), Vector3(D - c - o, T - 2 * c, L - 2 * o),
				{"px": [1, edge], "pz": [1, edge], "nz": [1, edge]})
		"open":
			_build_open(D, T, L, c, o, cover, spine, edge)
		"face_down":
			_build_face_down(D, T, L, c, o, cover, spine, edge)
	var m := ArrayMesh.new()
	var mats := [_mat_atlas, _mat_edge, _mat_pages]
	if pages_texture:
		var pm: StandardMaterial3D = _mat_pages.duplicate(); pm.albedo_texture = pages_texture; mats[2] = pm
	elif not _mat_pages.albedo_texture:
		_mat_pages.albedo_texture = load(BOOK_DIR + "page_spread.png")
	var cm := StandardMaterial3D.new()
	cm.roughness = 0.85
	cm.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
	if cover_texture:
		cm.albedo_texture = cover_texture
	else:
		cm.albedo_texture = load(BOOK_DIR + "cover_detail.png")
		cm.albedo_color = Color(e[5], e[6], e[7]) if e.size() > 8 else Color(0.4, 0.3, 0.25)
	mats.append(cm)
	for i in 4:
		if _count[i] == 0: continue
		_st[i].generate_tangents()
		_st[i].commit(m)
		m.surface_set_material(m.get_surface_count() - 1, mats[i])
	mesh = m

func _entry(rows: Array, idx: int) -> Array:
	for ri in rows.size():
		var bk: Array = rows[ri]["books"]
		if idx < bk.size():
			return bk[idx] + [float(rows[ri]["y"])]
		idx -= bk.size()
	return rows[0]["books"][0] + [float(rows[0]["y"])]

## Page surface height profile across a half, s = 0 at the gutter .. 1 at the fore-edge.
static func _prof(s: float) -> float:
	return 1.0 + 0.35 * sin(PI * s) * (1.0 - s) - 0.65 * pow(1.0 - s, 6.0)

func _build_open(D: float, T: float, L: float, c: float, o: float, cover: Rect2, spine: Rect2, edge: Rect2) -> void:
	var ws := maxf(T * 0.6, 0.008)     # the spine lies flat-ish under the gutter
	var full := 2.0 * D + ws
	var cov := {"px": [3, cover], "nx": [3, cover], "pz": [3, cover], "nz": [3, cover], "py": [3, cover], "ny": [3, cover]}
	_box(Transform3D(Basis(), Vector3(0, c * 0.5, 0)), Vector3(full, c, L), cov)
	var tp := maxf(T - 2.0 * c, 0.006)
	var N := 12
	var z0 := -L * 0.5 + o; var z1 := L * 0.5 - o
	var gutter := c + 0.35 * maxf(tp * minf(split, 1.0 - split), 0.003)
	for side: int in [-1, 1]:
		var th := maxf(tp * (split if side < 0 else 1.0 - split), 0.003)
		var x_out := side * (full * 0.5 - o)
		var prev := Vector3.ZERO
		for i in N + 1:
			var s := float(i) / N
			var x := lerpf(0.0, x_out, s)
			# both halves meet at the same gutter height
			var y := lerpf(gutter, c + th * _prof(s), smoothstep(0.0, 0.2, s))
			var p := Vector3(x, y, 0)
			if i > 0:
				# printed surface: u 0..0.5 left page (outer..gutter), 0.5..1 right page
				var ua := 0.5 + side * 0.5 * float(i - 1) / N
				var ub := 0.5 + side * 0.5 * s
				var a0 := Vector3(prev.x, prev.y, z0); var b0 := Vector3(p.x, p.y, z0)
				var a1 := Vector3(prev.x, prev.y, z1); var b1 := Vector3(p.x, p.y, z1)
				var dn := Vector3(-(p.y - prev.y) * side, absf(p.x - prev.x), 0).normalized()
				_quad(2, [a0, b0, b1, a1], [Vector2(ua, 0), Vector2(ub, 0), Vector2(ub, 1), Vector2(ua, 1)], dn)
				# head and tail: page edges from the board up to the surface
				for zz in [z0, z1]:
					var nz := Vector3(0, 0, -1 if zz == z0 else 1)
					_quad(1, [Vector3(prev.x, c, zz), Vector3(p.x, c, zz), Vector3(p.x, p.y, zz), Vector3(prev.x, prev.y, zz)],
						[Vector2(float(i - 1) / N, 1), Vector2(s, 1), Vector2(s, 0), Vector2(float(i - 1) / N, 0)], nz)
			prev = p
		# fore-edge
		var yt := c + th * _prof(1.0)
		_quad(1, [Vector3(x_out, c, z0), Vector3(x_out, c, z1), Vector3(x_out, yt, z1), Vector3(x_out, yt, z0)],
			[Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)], Vector3(side, 0, 0))

func _build_face_down(D: float, T: float, L: float, c: float, o: float, cover: Rect2, spine: Rect2, edge: Rect2) -> void:
	var a := deg_to_rad(tent_angle)
	var tp := maxf(T - 2.0 * c, 0.006)
	var ws := maxf(T * 0.5, 0.008)
	var thick_max := c + tp * maxf(split, 1.0 - split)
	var ys := D * sin(a) + thick_max * cos(a)          # height of the spine line
	var cov := {"px": [3, cover], "nx": [3, cover], "pz": [3, cover], "nz": [3, cover], "py": [3, cover], "ny": [3, cover]}
	# spine strip on top (the spine faces up)
	_box(Transform3D(Basis(), Vector3(0, ys - c * 0.5, 0)), Vector3(ws, c, L),
		{"py": [0, Rect2(spine.position, spine.size)], "pz": [3, cover], "nz": [3, cover], "px": [3, cover], "nx": [3, cover]})
	for side: int in [-1, 1]:
		var th := tp * (split if side < 0 else 1.0 - split)
		var bas := Basis(Vector3(0, 0, 1), -side * a)
		var hinge := Vector3(side * ws * 0.5, ys, 0)
		# cover board: local x from 0..D outward, top at the hinge
		var cb := Transform3D(bas, hinge + bas * Vector3(side * D * 0.5, -c * 0.5, 0))
		var spec := cov.duplicate()
		if cover_texture and side > 0: spec["py"] = [3, Rect2(0, 0, 1, 1)]
		_box(cb, Vector3(D, c, L), spec)
		# pages under it
		var pb := Transform3D(bas, hinge + bas * Vector3(side * (D - o) * 0.5, -c - th * 0.5, 0))
		_box(pb, Vector3(D - o, th, L - 2 * o), {"px": [1, edge], "nx": [1, edge], "pz": [1, edge], "nz": [1, edge], "ny": [1, edge]})
