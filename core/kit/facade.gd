@tool
class_name Facade
extends Node3D
## An exterior skin around an assembled group of indoor modules (docs/fast-levels/MODULES.md,
## "Outdoors"), so a building seen from outside is clad, roofed and windowed instead of a plaster box.
## Purely visual (no collision; the modules' own walls stop the player), built as one mesh per
## material (about 5 draws).
## Origin = centre of the group's footprint at its lowest floor level (y 0); `size` = the modules'
## outer box (x, height above the origin, z), which `wander scaffold` computes from module bounds
## (`[[facade]] modules = [...]`). Walls stand `gap` outside that box, `thickness` thick, and reach
## `plinth_drop` below y 0 into the ground. Walls: "n" = -Z, "s" = +Z, "e" = +X, "w" = -X; `at` is
## measured along the wall from its middle (+X on n/s walls, +Z on e/w), like Room openings.
##  - door_openings: [{wall, at, w, h, sill}] the modules' door sockets on the envelope (scaffold
##    writes them): cut `casing` wider than the socket on each side so the join's casing shows,
##    with a `surround` trim on the facade face.
##  - windows: [{wall, at, w, h, sill, lit}] fake windows: a hole through the cladding, dark glass at the
##    module wall behind it (a real reveal), frame and sill. `lit` > 0 glows warm (night presets);
##    no light is added. They are not real openings: from inside the room the wall is solid.
##    `open: true`: a cut over a real module window (no glass or frame; `wander scaffold` writes these
##    for module `DaylightWindow`s under day and dusk presets), so the view and light pass through.
##  - roof: "gable" (ridge along the longer side, or `ridge` "x"/"z"), "flat" (parapet + coping), "none".
##  - chimney (gable/flat): Vector2 local XZ position; (0, 0) = none. sign_text: a board with a Label3D
##    over the first door (or `sign_wall`/`sign_at`/`sign_y`).
## Recessed sockets (not on the envelope) get no cut: the scaffold warns. Multi-mass buildings: one
## Facade per rectangular group.

@export var size := Vector3(6, 3, 6):
	set(v): size = v; _queue()
@export var gap := 0.01:
	set(v): gap = v; _queue()
@export var thickness := 0.08:
	set(v): thickness = v; _queue()
@export var plinth_drop := 0.5:
	set(v): plinth_drop = v; _queue()
@export var plinth_height := 0.45:
	set(v): plinth_height = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
## Per-side cladding overrides (empty = `material`).
@export var material_n: Material:
	set(v): material_n = v; _queue()
@export var material_s: Material:
	set(v): material_s = v; _queue()
@export var material_e: Material:
	set(v): material_e = v; _queue()
@export var material_w: Material:
	set(v): material_w = v; _queue()
@export var plinth_material: Material:
	set(v): plinth_material = v; _queue()
@export var trim_material: Material:
	set(v): trim_material = v; _queue()
@export var roof_material: Material:
	set(v): roof_material = v; _queue()
@export_enum("gable", "flat", "none") var roof := "gable":
	set(v): roof = v; _queue()
## "auto" = along the longer side.
@export_enum("auto", "x", "z") var ridge := "auto":
	set(v): ridge = v; _queue()
@export var pitch := 32.0:
	set(v): pitch = v; _queue()
@export var eave := 0.45:
	set(v): eave = v; _queue()
@export var parapet := 0.5:
	set(v): parapet = v; _queue()
@export var corner_boards := true:
	set(v): corner_boards = v; _queue()
@export var casing := 0.08:
	set(v): casing = v; _queue()
@export var surround := 0.11:
	set(v): surround = v; _queue()
@export var door_openings: Array = []:
	set(v): door_openings = v; _queue()
@export var windows: Array = []:
	set(v): windows = v; _queue()
@export var window_lit_color := Color(1.0, 0.72, 0.42)
@export var chimney := Vector2.ZERO:
	set(v): chimney = v; _queue()
@export var sign_text := "":
	set(v): sign_text = v; _queue()
@export var sign_wall := "":
	set(v): sign_wall = v; _queue()
@export var sign_at := 0.0:
	set(v): sign_at = v; _queue()
@export var sign_y := -1.0:
	set(v): sign_y = v; _queue()
@export var sign_color := Color(0.95, 0.9, 0.78)

var _queued := false
var _st := {}   # Material -> SurfaceTool


func _ready() -> void:
	_rebuild()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _mat(m: Material, fallback: String) -> Material:
	return m if m else load(fallback)


func _tool(m: Material) -> SurfaceTool:
	if not _st.has(m):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		_st[m] = st
	return _st[m]


## a b c d counter-clockwise seen from the front; with `out` != 0 the face is turned to face `out`.
## (Godot's front faces are clockwise, so vertices are emitted reversed.)
func _quad(m: Material, a: Vector3, b: Vector3, c: Vector3, d: Vector3, out := Vector3.ZERO) -> void:
	var n := (b - a).cross(d - a).normalized()
	if out != Vector3.ZERO and n.dot(out) < 0.0:
		var t := b; b = d; d = t
		n = -n
	var st := _tool(m)
	for p in [a, c, b, a, d, c]:
		st.set_normal(n)
		st.add_vertex(p)


func _tri(m: Material, a: Vector3, b: Vector3, c: Vector3, out := Vector3.ZERO) -> void:
	var n := (b - a).cross(c - a).normalized()
	if out != Vector3.ZERO and n.dot(out) < 0.0:
		var t := b; b = c; c = t
		n = -n
	var st := _tool(m)
	for p in [a, c, b]:
		st.set_normal(n)
		st.add_vertex(p)


func _box(m: Material, c: Vector3, s: Vector3) -> void:
	var h := s * 0.5
	var p := [c + Vector3(-h.x, -h.y, -h.z), c + Vector3(h.x, -h.y, -h.z), c + Vector3(h.x, h.y, -h.z), c + Vector3(-h.x, h.y, -h.z),
		c + Vector3(-h.x, -h.y, h.z), c + Vector3(h.x, -h.y, h.z), c + Vector3(h.x, h.y, h.z), c + Vector3(-h.x, h.y, h.z)]
	_quad(m, p[4], p[5], p[6], p[7])   # +z
	_quad(m, p[1], p[0], p[3], p[2])   # -z
	_quad(m, p[5], p[1], p[2], p[6])   # +x
	_quad(m, p[0], p[4], p[7], p[3])   # -x
	_quad(m, p[7], p[6], p[2], p[3])   # +y
	_quad(m, p[0], p[1], p[5], p[4])   # -y


## A wall slab given in wall space: u along the wall, v up, w outward (0 = inner face).
func _wall_box(wall: String, m: Material, u0: float, u1: float, v0: float, v1: float, w0: float, w1: float) -> void:
	var c := Vector3((u0 + u1) * 0.5, (v0 + v1) * 0.5, (w0 + w1) * 0.5)
	var s := Vector3(u1 - u0, v1 - v0, w1 - w0)
	var hx := size.x * 0.5 + gap
	var hz := size.z * 0.5 + gap
	match wall:
		"n": _box(m, Vector3(c.x, c.y, -hz - c.z), s)
		"s": _box(m, Vector3(c.x, c.y, hz + c.z), s)
		"e": _box(m, Vector3(hx + c.z, c.y, c.x), Vector3(s.z, s.y, s.x))
		"w": _box(m, Vector3(-hx - c.z, c.y, c.x), Vector3(s.z, s.y, s.x))


## Wall extent along u: n/s walls cover the corners.
func _wall_len(wall: String) -> Vector2:
	if wall in ["n", "s"]:
		var h := size.x * 0.5 + gap + thickness
		return Vector2(-h, h)
	var hz := size.z * 0.5 + gap
	return Vector2(-hz, hz)


## Fill [v0, v1] of a wall (thickness w0..w1) with boxes, leaving `holes` (Rect2: u, v) open.
func _band(wall: String, m: Material, v0: float, v1: float, w0: float, w1: float, holes: Array) -> void:
	var ext := _wall_len(wall)
	var cuts := [ext.x, ext.y]
	for r: Rect2 in holes:
		cuts.append(clampf(r.position.x, ext.x, ext.y)); cuts.append(clampf(r.end.x, ext.x, ext.y))
	cuts.sort()
	for i in cuts.size() - 1:
		var a: float = cuts[i]
		var b: float = cuts[i + 1]
		if b - a < 0.001: continue
		var mid := (a + b) * 0.5
		var spans := [[v0, v1]]
		for r: Rect2 in holes:
			if mid <= r.position.x or mid >= r.end.x: continue
			var out := []
			for sp in spans:
				if r.end.y <= sp[0] or r.position.y >= sp[1]: out.append(sp); continue
				if r.position.y > sp[0]: out.append([sp[0], r.position.y])
				if r.end.y < sp[1]: out.append([r.end.y, sp[1]])
			spans = out
		for sp in spans:
			if sp[1] - sp[0] > 0.001:
				_wall_box(wall, m, a, b, sp[0], sp[1], w0, w1)


func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.has_meta("_facade"): c.free()
	_st.clear()
	var wall_m := _mat(material, "res://assets/library/textures/plastered_wall/plastered_wall.tres")
	var side := {"n": material_n, "s": material_s, "e": material_e, "w": material_w}
	var trim := _mat(trim_material, "res://assets/shared/modules/source/materials/trim_paint.tres")
	var plinth := _mat(plinth_material, "res://assets/library/textures/old_stone_wall/old_stone_wall.tres")
	var roof_m := _mat(roof_material, "res://assets/library/textures/RoofingTiles013B/RoofingTiles013B.tres")
	var glass := StandardMaterial3D.new()
	glass.albedo_color = Color(0.03, 0.035, 0.04)
	glass.roughness = 0.08
	glass.metallic = 0.3
	var lit_glass := StandardMaterial3D.new()
	lit_glass.albedo_color = Color(0.05, 0.04, 0.03)
	lit_glass.roughness = 0.15
	lit_glass.emission_enabled = true
	lit_glass.emission = window_lit_color
	var t := thickness
	var top := size.y + (parapet if roof == "flat" else 0.0)
	var holes := {"n": [], "s": [], "e": [], "w": []}
	var first_door := {}
	for o in door_openings:
		var d: Dictionary = o
		var w: float = float(d.get("w", 1.0)) + 2.0 * casing
		var at: float = d.get("at", 0.0)
		var sill: float = d.get("sill", 0.0)
		var h: float = float(d.get("h", 2.1)) + casing
		holes[d["wall"]].append(Rect2(at - w * 0.5, sill - (plinth_drop + 1.0 if sill <= 0.01 else 0.0), w, h + (plinth_drop + 1.0 if sill <= 0.01 else 0.0)))
		var sm := surround
		_wall_box(d["wall"], trim, at - w * 0.5 - sm, at - w * 0.5, sill, sill + h + sm, t, t + 0.03)
		_wall_box(d["wall"], trim, at + w * 0.5, at + w * 0.5 + sm, sill, sill + h + sm, t, t + 0.03)
		_wall_box(d["wall"], trim, at - w * 0.5, at + w * 0.5, sill + h, sill + h + sm, t, t + 0.03)
		# lining of the cut (the facade's own reveal)
		for sx in [-1.0, 1.0]:
			_wall_box(d["wall"], trim, at + sx * w * 0.5 - (0.0 if sx > 0 else 0.02), at + sx * w * 0.5 + (0.02 if sx > 0 else 0.0), sill, sill + h, -gap, t)
		_wall_box(d["wall"], trim, at - w * 0.5, at + w * 0.5, sill + h - 0.02, sill + h, -gap, t)
		if first_door.is_empty(): first_door = {"wall": d["wall"], "at": at, "top": sill + h + sm}
	for o in windows:
		var d: Dictionary = o
		var w: float = d.get("w", 1.0)
		var h: float = d.get("h", 1.2)
		var at: float = d.get("at", 0.0)
		var sill: float = d.get("sill", 0.9)
		var lit: float = d.get("lit", 0.0)
		holes[d["wall"]].append(Rect2(at - w * 0.5, sill, w, h))
		var fw := 0.06
		var wl: String = d["wall"]
		var g: Material = glass
		if lit > 0.0:
			g = lit_glass.duplicate()
			(g as StandardMaterial3D).emission_energy_multiplier = lit
		if d.get("open", false):
			# a real module window behind (scaffold, daylit presets): only line the cut; the module
			# has its own glass and muntins, and light and the view pass through
			for sx in [-1.0, 1.0]:
				_wall_box(wl, trim, at + sx * w * 0.5 - (0.0 if sx > 0 else 0.02), at + sx * w * 0.5 + (0.02 if sx > 0 else 0.0), sill, sill + h, -gap, t)
			_wall_box(wl, trim, at - w * 0.5, at + w * 0.5, sill + h - 0.02, sill + h, -gap, t)
		else:
			_wall_box(wl, g, at - w * 0.5, at + w * 0.5, sill, sill + h, -gap, -gap + 0.01)
			# frame at the glass, a mullion and transom, the reveal lining, a sill
			_wall_box(wl, trim, at - w * 0.5, at - w * 0.5 + fw, sill, sill + h, -gap + 0.01, 0.04)
			_wall_box(wl, trim, at + w * 0.5 - fw, at + w * 0.5, sill, sill + h, -gap + 0.01, 0.04)
			_wall_box(wl, trim, at - w * 0.5, at + w * 0.5, sill + h - fw, sill + h, -gap + 0.01, 0.04)
			_wall_box(wl, trim, at - w * 0.5, at + w * 0.5, sill, sill + fw, -gap + 0.01, 0.04)
			_wall_box(wl, trim, at - 0.02, at + 0.02, sill, sill + h, -gap + 0.01, 0.03)
			_wall_box(wl, trim, at - w * 0.5, at + w * 0.5, sill + h * 0.62 - 0.02, sill + h * 0.62 + 0.02, -gap + 0.01, 0.03)
		_wall_box(wl, plinth, at - w * 0.5 - 0.05, at + w * 0.5 + 0.05, sill - 0.06, sill, -gap, t + 0.06)
		_wall_box(wl, trim, at - w * 0.5 - surround * 0.7, at + w * 0.5 + surround * 0.7, sill + h, sill + h + surround * 0.8, t, t + 0.025)
	for wl in ["n", "s", "e", "w"]:
		var wm: Material = side[wl] if side[wl] else wall_m
		_band(wl, plinth, -plinth_drop, plinth_height, 0.0, t + 0.03, holes[wl])
		_band(wl, wm, plinth_height, top, 0.0, t, holes[wl])
	var hx := size.x * 0.5 + gap + t
	var hz := size.z * 0.5 + gap + t
	if corner_boards:
		for cx in [-1.0, 1.0]:
			for cz in [-1.0, 1.0]:
				_box(trim, Vector3(cx * (hx - 0.05), (plinth_height + top) * 0.5, cz * (hz - 0.05)), Vector3(0.14, top - plinth_height, 0.14))
	match roof:
		"flat":
			_box(trim, Vector3(0, top + 0.03, -hz + t * 0.5), Vector3(hx * 2.0 + 0.08, 0.06, t + 0.08))
			_box(trim, Vector3(0, top + 0.03, hz - t * 0.5), Vector3(hx * 2.0 + 0.08, 0.06, t + 0.08))
			_box(trim, Vector3(-hx + t * 0.5, top + 0.03, 0), Vector3(t + 0.08, 0.06, hz * 2.0))
			_box(trim, Vector3(hx - t * 0.5, top + 0.03, 0), Vector3(t + 0.08, 0.06, hz * 2.0))
			_box(roof_m, Vector3(0, size.y + 0.04, 0), Vector3(hx * 2.0 - 2.0 * t, 0.08, hz * 2.0 - 2.0 * t))
			# a band at roof level
			for wl in ["n", "s", "e", "w"]:
				var e := _wall_len(wl)
				_wall_box(wl, trim, e.x, e.y, size.y - 0.15, size.y, t, t + 0.04)
		"gable":
			_gable(trim, roof_m, side, wall_m, hx, hz)
	if chimney != Vector2.ZERO and roof != "none":
		var ch := size.y + (_rise() + 0.9 if roof == "gable" else parapet + 0.9)
		_box(plinth, Vector3(chimney.x, (size.y + ch) * 0.5, chimney.y), Vector3(0.6, ch - size.y, 0.6))
		_box(trim, Vector3(chimney.x, ch + 0.04, chimney.y), Vector3(0.72, 0.08, 0.72))
	var mi := MeshInstance3D.new()
	mi.set_meta("_facade", true)
	var mesh := ArrayMesh.new()
	for m: Material in _st:
		var st: SurfaceTool = _st[m]
		st.commit(mesh)
		mesh.surface_set_material(mesh.get_surface_count() - 1, m)
	mi.mesh = mesh
	add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	if sign_text != "":
		_sign(trim, first_door)


func _ridge_x() -> bool:
	return ridge == "x" or (ridge == "auto" and size.x >= size.z)


func _rise() -> float:
	var half := (size.z if _ridge_x() else size.x) * 0.5 + gap + thickness
	return half * tan(deg_to_rad(pitch))


func _gable(trim: Material, roof_m: Material, side: Dictionary, wall_m: Material, hx: float, hz: float) -> void:
	var rx := _ridge_x()
	var L := hx if rx else hz           # half length along the ridge
	var S := hz if rx else hx           # half span across it
	var rise := _rise()
	var y0 := size.y
	var k := tan(deg_to_rad(pitch))
	var th := 0.12
	var ov := 0.25                      # gable-end overhang
	# axis helpers: a = along the ridge, b = across
	var P := func(a: float, y: float, b: float) -> Vector3:
		return Vector3(a, y, b) if rx else Vector3(b, y, a)
	for sgn in [-1.0, 1.0]:
		var be: float = sgn * (S + eave)
		var ye := y0 - eave * k
		var a0 := -L - ov
		var a1 := L + ov
		var e0: Vector3 = P.call(a0, ye, be)
		var e1: Vector3 = P.call(a1, ye, be)
		var r0: Vector3 = P.call(a0, y0 + rise, 0.0)
		var r1: Vector3 = P.call(a1, y0 + rise, 0.0)
		var up := Vector3(0, th, 0)
		var across: Vector3 = P.call(0.0, 0.0, sgn)
		_quad(roof_m, e0 + up, e1 + up, r1 + up, r0 + up, Vector3.UP)        # tiles
		_quad(trim, e0, e1, r1, r0, Vector3.DOWN)                           # soffit
		_quad(trim, e0, e1, e1 + up, e0 + up, across)                       # fascia at the eave
		for a in [a0, a1]:                                                  # verge boards
			var q0: Vector3 = P.call(a, ye, be)
			var q1: Vector3 = P.call(a, y0 + rise, 0.0)
			_quad(trim, q0, q1, q1 + up, q0 + up, P.call(signf(a), 0.0, 0.0))
	# ridge cap
	_box(trim, P.call(0.0, y0 + rise + th + 0.03, 0.0), (Vector3(2.0 * (L + ov), 0.08, 0.2) if rx else Vector3(0.2, 0.08, 2.0 * (L + ov))))
	# gable triangles on the two end walls (outer and inner faces)
	for sgn in [-1.0, 1.0]:
		var wl: String = ("e" if sgn > 0 else "w") if rx else ("s" if sgn > 0 else "n")
		var wm: Material = side[wl] if side[wl] else wall_m
		for face in [L, L - thickness]:
			var a: float = sgn * face
			var b0: Vector3 = P.call(a, y0, -S)
			var b1: Vector3 = P.call(a, y0, S)
			var apex: Vector3 = P.call(a, y0 + rise, 0.0)
			var o: Vector3 = P.call(sgn if face == L else -sgn, 0.0, 0.0)
			_tri(wm, b0, apex, b1, o)
	# eave fascia under the roof along both long walls
	for sgn in [-1.0, 1.0]:
		_box(trim, P.call(0.0, y0 - 0.08, sgn * (S - thickness * 0.5)), (Vector3(2.0 * L, 0.16, thickness + 0.04) if rx else Vector3(thickness + 0.04, 0.16, 2.0 * L)))


func _sign(trim: Material, door: Dictionary) -> void:
	var wl: String = sign_wall if sign_wall != "" else str(door.get("wall", "s"))
	var at: float = sign_at if sign_wall != "" else float(door.get("at", 0.0))
	var y: float = sign_y
	if y < 0.0:
		# a gable end has room above the wall top; otherwise just under the eave, clear of a porch canopy
		var gable_end: bool = roof == "gable" and ((wl in ["e", "w"]) == _ridge_x())
		y = size.y + 0.6 if gable_end else maxf(float(door.get("top", 2.4)) + 0.3, size.y - 0.3)
	var w := maxf(1.2, sign_text.length() * 0.17 + 0.4)
	var hx := size.x * 0.5 + gap + thickness
	var hz := size.z * 0.5 + gap + thickness
	var board := MeshInstance3D.new()
	board.set_meta("_facade", true)
	var bm := BoxMesh.new()
	bm.size = Vector3(w, 0.42, 0.05)
	bm.material = trim
	board.mesh = bm
	var lab := Label3D.new()
	lab.set_meta("_facade", true)
	lab.text = sign_text
	lab.font_size = 72
	lab.pixel_size = 0.0035
	lab.outline_size = 0
	lab.modulate = sign_color
	lab.shaded = false
	lab.double_sided = false
	var xf := Transform3D.IDENTITY
	match wl:
		"n": xf = Transform3D(Basis(Vector3.UP, PI), Vector3(at, y, -hz - 0.04))
		"s": xf = Transform3D(Basis.IDENTITY, Vector3(at, y, hz + 0.04))
		"e": xf = Transform3D(Basis(Vector3.UP, PI * 0.5), Vector3(hx + 0.04, y, at))
		"w": xf = Transform3D(Basis(Vector3.UP, -PI * 0.5), Vector3(-hx - 0.04, y, at))
	board.transform = xf
	lab.transform = xf.translated_local(Vector3(0, 0, 0.03))
	add_child(board, false, Node.INTERNAL_MODE_FRONT)
	add_child(lab, false, Node.INTERNAL_MODE_FRONT)
