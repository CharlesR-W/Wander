@tool
class_name SnowBank
extends Node3D
## Snow drifted against the OUTSIDE of a glass wall, to be seen from inside through the glass.
## Origin = foot of the glass at the middle of the bank; the glass is the local X = 0 plane, the
## snow is on +X (outside), the bank runs along Z (length centred on the origin), Y up.
## So: put the node on the glass line and rotate it so +X points out of the building.
## The face is compacted snow pressed flat on the glass (relief 0 = flat, 1 = loose sculpted
## drift standing off the glass in lumps with pockets), rising to an uneven top line at about
## `height` (or in long dunes toward `peak`), which rolls away from the glass and runs out `spread`
## metres, falling `drop`. Use assets/shared/materials/snow_drift.tres (vertex colours drive the
## translucency near the crest, pockets, crest/top vs pressed face, and depth below the crest).
## No collision: it is outside.
## GlassVault builds these itself (snow_height); use this node for straight glass elsewhere.

@export var length := 6.0:
	set(v): length = v; _queue()
@export var height := 2.0:
	set(v): height = v; _queue()
@export var spread := 4.0:
	set(v): spread = v; _queue()
@export var drop := 0.8:
	set(v): drop = v; _queue()
## 0 = compacted snow pressed flat on the glass (the cut side of a snowbank); 1 = loose
## sculpted drift standing off the glass. The top 0.4 m always slumps away a little.
@export_range(0.0, 1.0) var relief := 0.15:
	set(v): relief = v; _queue()
## Long dunes along the bank rise toward this height (0 = off): an uneven, natural snow line.
@export var peak := 0.0:
	set(v): peak = v; _queue()
## Typical spacing of those dunes, metres.
@export var dune_len := 28.0:
	set(v): dune_len = v; _queue()
@export var noise_seed := 1:
	set(v): noise_seed = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()

var _queued := false

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.get_meta("_snow", false): c.free()
	var mi := MeshInstance3D.new()
	# noise offset = position along the bank's own axis, so banks laid end to end join up
	var off := 0.0
	if is_inside_tree():
		off = global_position.dot(global_transform.basis.z.normalized())
	mi.mesh = build_mesh(length, height, spread, drop, noise_seed, off, relief, {"peak": peak, "dune_len": dune_len})
	mi.material_override = material
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_meta("_snow", true)
	add_child(mi, false, Node.INTERNAL_MODE_FRONT)

## zoff: where this bank's centre sits along a longer run, so adjacent banks' noise lines up.
## opts (all optional):
##   "peak": float     long dunes along the bank rise toward this height (0 = off)
##   "dune_len": float typical dune spacing in metres (default 28)
##   "glass": PackedVector2Array of (x, y), y ascending: where the glass leans in above a vertical
##            wall (x <= 0 = inward of the wall line), e.g. a vault. The face follows it.
##   "fade": Callable(z) -> 0..1   scales the dunes at bank position z (e.g. 0 near a junction)
##   "cap0", "cap1": bool          close the -Z / +Z end of the bank with a flat snow face
static func build_mesh(L: float, H0: float, spread_: float, drop_: float, seed_: int, zoff := 0.0, relief := 0.15, opts := {}) -> ArrayMesh:
	var peak: float = float(opts.get("peak", 0.0))
	var dune_len: float = maxf(float(opts.get("dune_len", 28.0)), 2.0)
	var glass: PackedVector2Array = opts.get("glass", PackedVector2Array())
	var fade: Callable = opts.get("fade", Callable())
	var nb := FastNoiseLite.new()
	nb.seed = seed_; nb.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; nb.frequency = 1.0
	nb.fractal_type = FastNoiseLite.FRACTAL_FBM; nb.fractal_octaves = 3
	var nf := FastNoiseLite.new()
	nf.seed = seed_ + 31; nf.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; nf.frequency = 1.0
	nf.fractal_type = FastNoiseLite.FRACTAL_FBM; nf.fractal_octaves = 3
	var nd := FastNoiseLite.new()
	nd.seed = seed_ + 57; nd.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH; nd.frequency = 1.0
	nd.fractal_type = FastNoiseLite.FRACTAL_NONE
	# the glass line from below ground up the wall and over any lean-in, as an arc-length polyline
	var gl := PackedVector2Array([Vector2(0, -0.3)])
	var ytop := INF
	if glass.size() > 0:
		if glass[0].y > -0.3: gl.append(Vector2(0, glass[0].y))
		for q in glass:
			if q.y > gl[gl.size() - 1].y + 0.001: gl.append(q)
		ytop = gl[gl.size() - 1].y - 0.3
	else:
		gl.append(Vector2(0, 1000.0))
	var gs := PackedFloat32Array([0.0])
	for k in range(1, gl.size()): gs.append(gs[k - 1] + gl[k].distance_to(gl[k - 1]))
	var step := 0.12
	var nz := maxi(2, ceili(L / step) + 1)
	# crest heights first (rows depend on the tallest column)
	var hs := PackedFloat32Array()
	var hmax := 0.0
	for i in nz:
		var z := -L / 2.0 + L * float(i) / (nz - 1) + zoff
		# long dunes, medium lumps, small bites and nicks along the top line
		var H := H0 * (1.0 + 0.22 * nb.get_noise_1d(z * 0.06)) + 0.28 * nb.get_noise_1d(z * 0.35 + 40.0) \
			+ 0.07 * nb.get_noise_1d(z * 1.6 + 90.0) + 0.04 * nf.get_noise_1d(z * 4.0 + 130.0)
		if peak > H0:
			var k := smoothstep(-0.35, 0.6, nd.get_noise_1d(z / dune_len))
			var f := 1.0
			if fade.is_valid(): f = clampf(float(fade.call(z)), 0.0, 1.0)
			H += (peak - H0) * k * f
		H = clampf(H, 0.3, ytop)
		hs.append(H)
		hmax = maxf(hmax, H)
	var cap0: bool = bool(opts.get("cap0", false))
	var cap1: bool = bool(opts.get("cap1", false))
	var face_rows := clampi(ceili((hmax + 0.3) / 0.26), 14, 40)
	var crest_rows := 5
	var top_rows := 5
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var cols := 0
	var first_col := []
	var last_col := []
	for i in nz:
		var zl := -L / 2.0 + L * float(i) / (nz - 1)
		var z := zl + zoff
		var H: float = hs[i]
		var cr := clampf(lerpf(0.16, 0.3, relief) + 0.12 * nb.get_noise_1d(z * 0.3 + 200.0), 0.08, H * 0.4)
		var col := []
		var v := 0.0
		var prev := Vector2.ZERO
		var s_top := _arc_at_y(gl, gs, H - cr)
		var gn := Vector2(1, 0)
		var ft := Vector2(0, 1)
		# face: pressed on the glass, following it; only near the top edge does it slump away
		for j in face_rows + 1:
			var t := float(j) / face_rows
			var sa := s_top * pow(t, 0.85)
			var fr := _glass_frame(gl, gs, sa)
			var g: Vector2 = fr[0]; gn = fr[1]; ft = fr[2]
			var y := g.y
			var amp := lerpf(0.02, 0.08, relief) + lerpf(0.06, 0.45, relief) * smoothstep(H - cr - 0.6, H - cr, y) + 0.45 * relief * smoothstep(0.0, H, y)
			var n := nf.get_noise_2d(z * 0.8, y * 1.0) + 0.4 * nf.get_noise_2d(z * 2.4 + 7.0, y * 2.6)
			var bulge := amp * maxf(0.0, n + 0.05)
			# pressed flat near a junction: the other wing's drift (and its end cap) lies just
			# behind this face for `spread` metres, and must not poke through its lumps
			if cap0: bulge *= smoothstep(spread_ * 0.8, spread_ + 1.5, zl + L / 2.0)
			if cap1: bulge *= smoothstep(spread_ * 0.8, spread_ + 1.5, L / 2.0 - zl)
			# a little more clearance where the face lies on sloping (faceted) glass
			var gap := 0.015 + 0.025 * clampf(1.0 - gn.x, 0.0, 1.0) * 4.0
			var p := g + gn * (minf(gap, 0.04) + bulge)
			var glow := exp(-maxf(0.0, H - y) / 0.75)
			var pocket := clampf(bulge / 0.3, 0.0, 1.0)
			col.append([p, glow, pocket, smoothstep(H - cr - 0.25, H - cr, y) * 0.5, exp(-maxf(0.0, H - y) / 2.5)])
		var xf: float = col[-1][0].x
		var yf: float = col[-1][0].y
		# crest: rounds over and away from the glass
		for j in range(1, crest_rows + 1):
			var phi := PI / 2.0 * float(j) / crest_rows
			var p := Vector2(xf, yf) + gn * (cr * (1.0 - cos(phi))) + ft * (cr * sin(phi))
			col.append([p, 1.0, 0.0, lerpf(0.5, 1.0, float(j) / crest_rows), 1.0])
		var xc: float = col[-1][0].x
		var yc: float = col[-1][0].y
		# top: runs out and down, with a few soft dunes
		for j in range(1, top_rows + 1):
			var t := float(j) / top_rows
			var x := lerpf(xc, maxf(spread_, xc + 0.5), t)
			var y := yc - drop_ * t * t + 0.18 * t * nb.get_noise_2d(z * 0.35, t * 2.0 + 300.0)
			col.append([Vector2(x, y), 1.0, 0.0, 1.0, 1.0])
		cols = col.size()
		if i == 0: first_col = col
		if i == nz - 1: last_col = col
		for e in col:
			var p: Vector2 = e[0]
			if prev != Vector2.ZERO: v += p.distance_to(prev)
			prev = p
			st.set_color(Color(e[1], e[2], e[3], e[4]))
			st.set_uv(Vector2(z, v))
			st.add_vertex(Vector3(p.x, p.y, zl))
	for i in nz - 1:
		for j in cols - 1:
			var a := i * cols + j
			var b := (i + 1) * cols + j
			# (P00, P01, P10) winding: front faces the glass (-X) on the face, up on the top.
			st.add_index(a); st.add_index(a + 1); st.add_index(b)
			st.add_index(b); st.add_index(a + 1); st.add_index(b + 1)
	var base := nz * cols
	if cap0:
		base += _cap(st, first_col, -L / 2.0, hs[0], base, -1.0)
	if cap1:
		base += _cap(st, last_col, L / 2.0, hs[nz - 1], base, 1.0)
	st.generate_normals()
	st.generate_tangents()
	return with_lods(st.commit())

## Arc length along the glass polyline at which it reaches height y.
static func _arc_at_y(gl: PackedVector2Array, gs: PackedFloat32Array, y: float) -> float:
	for k in gl.size() - 1:
		if y <= gl[k + 1].y:
			return lerpf(gs[k], gs[k + 1], clampf((y - gl[k].y) / maxf(gl[k + 1].y - gl[k].y, 0.0001), 0.0, 1.0))
	return gs[gs.size() - 1]

## [point, outward normal, upward tangent] at arc length s along the glass polyline.
static func _glass_frame(gl: PackedVector2Array, gs: PackedFloat32Array, s: float) -> Array:
	for k in gl.size() - 1:
		if s <= gs[k + 1] or k == gl.size() - 2:
			var d := (gl[k + 1] - gl[k]).normalized()
			var p := gl[k].lerp(gl[k + 1], clampf((s - gs[k]) / maxf(gs[k + 1] - gs[k], 0.0001), 0.0, 1.0))
			return [p, Vector2(d.y, -d.x), d]
	return [gl[0], Vector2(1, 0), Vector2(0, 1)]

## Flat snow face closing one end of the bank (the cross-section), seen through a neighbouring
## pane at a junction. Returns the number of vertices added.
static func _cap(st: SurfaceTool, col: Array, zl: float, H: float, base: int, nz_sign: float) -> int:
	var poly := PackedVector2Array()
	for e in col: poly.append(e[0])
	poly.append(Vector2(poly[poly.size() - 1].x, -0.3))
	var tris := Geometry2D.triangulate_polygon(poly)
	if tris.is_empty(): return 0
	for p in poly:
		var glow := exp(-maxf(0.0, H - p.y) / 0.75)
		st.set_color(Color(glow, 0.0, 0.0, exp(-maxf(0.0, H - p.y) / 2.5)))
		st.set_uv(Vector2(p.x + zl, p.y))
		st.add_vertex(Vector3(p.x, p.y, zl))
	var n := Vector3(0, 0, nz_sign)
	for k in range(0, tris.size(), 3):
		var a := Vector3(poly[tris[k]].x, poly[tris[k]].y, zl)
		var b := Vector3(poly[tris[k + 1]].x, poly[tris[k + 1]].y, zl)
		var c := Vector3(poly[tris[k + 2]].x, poly[tris[k + 2]].y, zl)
		if (b - a).cross(c - a).dot(n) > 0.0:
			st.add_index(base + tris[k]); st.add_index(base + tris[k + 2]); st.add_index(base + tris[k + 1])
		else:
			st.add_index(base + tris[k]); st.add_index(base + tris[k + 1]); st.add_index(base + tris[k + 2])
	return poly.size()

## Adds automatic distance LODs (meshoptimizer, like imported meshes get), so far-away chunks
## of long kit geometry cost a fraction of their triangles.
static func with_lods(mesh: ArrayMesh) -> ArrayMesh:
	if mesh.get_surface_count() == 0: return mesh
	var im := ImporterMesh.new()
	for i in mesh.get_surface_count():
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, mesh.surface_get_arrays(i))
	im.generate_lods(25.0, 60.0, [])
	return im.get_mesh()
