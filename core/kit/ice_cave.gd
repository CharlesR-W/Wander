@tool
class_name IceCave
extends Node3D
## Glacial-ice cavern shell: walls and vaulted ceiling of large smooth swells and scalloped dishes
## (meltwater/ablation scallops, `scallop_size` across) around an uneven but walkable floor, with rectangular openings for airlocks. Built at load from
## its parameters (like Room); nothing generated is saved in the .tscn.
## Origin = centre of the floor; the floor averages y = 0 and is exactly 0 at `flat_spots` and in
## front of floor-level openings. Interior is roughly `size` (x width, y crown height, z depth).
## Walls: "n" = -Z, "s" = +Z, "e" = +X, "w" = -X (as Room).
## openings: Array of Dictionary, each
##   {"wall": "e", "at": 0.0, "sill": 4.5, "w": 2.4, "h": 3.0, "depth": 1.5, "margin": 2.5}
##   at = offset along the wall (+X for n/s, +Z for e/w); sill = height of the opening's floor above y=0;
##   the wall is a flat vertical plane for `margin` m round the hole; a `depth` m reveal (short tunnel)
##   runs outward from it, with a walkable floor when sill > 0. The wall plane is at x = ±size.x/2 or
##   z = ±size.z/2, so the airlock's inner face goes there.
## flat_spots: Array of Vector3(x, z, radius): floor forced to y = 0 there (stair feet, catwalk posts).
## keep_clear: Array of AABB (local): the walls never bulge to within 0.3 m of these boxes (catwalks,
##   ladders, landings near a wall). Walls can bulge up to ~relief * 1.4 + scallop_depth inward.
## Materials: ice_white.tres for walls, ice_floor.tres for the floor (assets/shared/materials/).
## Concavity is baked into vertex COLOR.b (`cavity`): the ice shader darkens ambient there and shows
## thicker blue ice, which stands in for SSAO (see EnvZone to turn SSAO off in the cavern).
## visual_layers: put underground ice on its own render layer (e.g. 4 = layer 3) so a sun whose
## light_cull_mask leaves that layer out can't light the cavern through the unshadowed shell.

@export var size := Vector3(40, 12, 30):
	set(v): size = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
## Facet size on walls and ceiling (m). Smaller = more facets, more triangles.
@export var cell := 1.0:
	set(v): cell = v; _queue()
## Large-scale bulges and recesses of the walls (m).
@export var relief := 1.4:
	set(v): relief = v; _queue()
## Same for the ceiling: hanging lobes (m).
@export var ceiling_relief := 1.8:
	set(v): ceiling_relief = v; _queue()
## Per-vertex crumple (m) and sideways jitter (fraction of a cell).
@export var jitter := 0.05:
	set(v): jitter = v; _queue()
@export var slide := 0.12:
	set(v): slide = v; _queue()
## Superellipse exponent: 2 = round dome, 4 = domed vault, 6 = steep walls under a lower vault, 8 = boxy.
@export var squareness := 6.0:
	set(v): squareness = v; _queue()
## How strongly vertical the wall relief runs (0 = isotropic, 0.8 = tall column-like folds).
@export_range(0.0, 0.9) var vertical_grain := 0.55:
	set(v): vertical_grain = v; _queue()
## Blue in the deepest recesses of the walls (vertex mask, 0 = none).
@export_range(0.0, 1.0) var recess_blue := 0.5:
	set(v): recess_blue = v; _queue()
## Big scalloped dishes on walls and ceiling: mean width (m) and depth (m). 0 depth = none.
@export var scallop_size := 6.0:
	set(v): scallop_size = v; _queue()
@export var scallop_depth := 0.55:
	set(v): scallop_depth = v; _queue()
## Baked concavity strength (vertex COLOR.b; ambient occlusion + blue in recesses). 0 = none.
@export var cavity := 2.5:
	set(v): cavity = v; _queue()
@export var floor_cell := 1.25:
	set(v): floor_cell = v; _queue()
## Floor undulation amplitude (m). Keep <= 0.4: the player can't climb steps, only slopes.
@export var floor_relief := 0.3:
	set(v): floor_relief = v; _queue()
## Floor rises into the foot of the walls by this much (m).
@export var berm := 1.2:
	set(v): berm = v; _queue()
@export var openings: Array = []:
	set(v): openings = v; _queue()
@export var flat_spots: Array = []:
	set(v): flat_spots = v; _queue()
@export var keep_clear: Array = []:
	set(v): keep_clear = v; _queue()
@export var wall_material: Material:
	set(v): wall_material = v; _queue()
@export var floor_material: Material:
	set(v): floor_material = v; _queue()
## Shading: 0 = hard flat facets, 1 = smooth swells; between keeps soft facets.
@export_range(0.0, 1.0) var softness := 0.9:
	set(v): softness = v; _queue()
@export var cast_shadows := false:
	set(v): cast_shadows = v; _queue()
## Render layers of the shell and floor (see header: underground spaces vs the sun).
@export_flags_3d_render var visual_layers := 1:
	set(v): visual_layers = v; _queue()
@export var footstep := "snow":
	set(v): footstep = v; set_meta("footstep", v)

const SKIRT := 2.0   # walls continue this far below y = 0 so the floor always meets them

var _queued := false
var _relief := FastNoiseLite.new()
var _crumple := FastNoiseLite.new()
var _floor := FastNoiseLite.new()
var _scallop := FastNoiseLite.new()
var _cache := {}

func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _setup_noise() -> void:
	_relief.seed = seed; _relief.frequency = 1.0 / 9.0; _relief.fractal_octaves = 3
	_relief.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_crumple.seed = seed + 101; _crumple.frequency = 0.55; _crumple.fractal_octaves = 1
	_floor.seed = seed + 202; _floor.frequency = 1.0 / 10.0; _floor.fractal_octaves = 2
	_scallop.seed = seed + 303; _scallop.noise_type = FastNoiseLite.TYPE_CELLULAR
	_scallop.frequency = 1.0 / maxf(scallop_size, 0.5); _scallop.fractal_type = FastNoiseLite.FRACTAL_NONE
	_scallop.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
	_scallop.cellular_distance_function = FastNoiseLite.DISTANCE_EUCLIDEAN

# --- shape ---------------------------------------------------------------------------------
func _se(q: Vector3) -> float:
	var p := squareness
	var a := size.x / 2.0; var b := size.y; var c := size.z / 2.0
	return pow(pow(absf(q.x / a), p) + pow(absf(maxf(q.y, 0.0) / b), p) + pow(absf(q.z / c), p), 1.0 / p)

## Surface normal direction of the superellipse; `pw` > 0 overrides the exponent (a rounder shape's
## normal turns slowly round the wall/vault junction, so displaced vertices don't cross and fold).
func _grad(q: Vector3, pw := 0.0) -> Vector3:
	var p := squareness if pw <= 0.0 else pw
	var a := size.x / 2.0; var b := size.y; var c := size.z / 2.0
	var g := Vector3(signf(q.x) * pow(absf(q.x / a), p - 1.0) / a,
		signf(q.y) * pow(absf(maxf(q.y, 0.0) / b), p - 1.0) / b,
		signf(q.z) * pow(absf(q.z / c), p - 1.0) / c)
	return g.normalized() if g.length_squared() > 1e-12 else Vector3.UP

## Opening rectangle distance in that wall's (along, y) plane; < 0 inside.
func _open_dist(o: Dictionary, along: float, y: float) -> float:
	var at: float = o.get("at", 0.0); var w: float = o.get("w", 2.4)
	var sill: float = o.get("sill", 0.0); var h: float = o.get("h", 3.0)
	var dx := absf(along - at) - w / 2.0
	var dy := absf(y - (sill + h / 2.0)) - h / 2.0
	var outside := Vector2(maxf(dx, 0.0), maxf(dy, 0.0)).length()
	return outside if outside > 0.0 else maxf(dx, dy)

func _wall_of(bp: Vector3) -> String:
	var a := size.x / 2.0; var c := size.z / 2.0
	if is_equal_approx(bp.x, a): return "e"
	if is_equal_approx(bp.x, -a): return "w"
	if is_equal_approx(bp.z, c): return "s"
	if is_equal_approx(bp.z, -c): return "n"
	return ""

func _along(k: String, bp: Vector3) -> float:
	return bp.x if (k == "n" or k == "s") else bp.z

## Box-grid point -> [displaced shell point, vertex colour (r < 1 = blue recess)]. Cached per point.
func _vert(bp: Vector3) -> Array:
	var key := Vector3i(roundi(bp.x * 1000), roundi(bp.y * 1000), roundi(bp.z * 1000))
	if _cache.has(key): return _cache[key]
	var below := bp.y < 0.0
	var top := Vector3(bp.x, maxf(bp.y, 0.0), bp.z)
	var q := top / maxf(_se(top), 1e-6)
	if below: q.y = bp.y
	var g := _grad(Vector3(q.x, maxf(q.y, 0.0), q.z), minf(squareness, 2.5))
	if below: g = Vector3(g.x, 0, g.z).normalized()
	var inward := -g
	var hy := clampf(q.y / size.y, 0.0, 1.0)
	var amp := lerpf(relief, ceiling_relief, smoothstep(0.5, 0.95, hy))
	var vg := vertical_grain * (1.0 - smoothstep(0.55, 0.9, hy))
	var nq := Vector3(q.x, q.y * (1.0 - vg), q.z)
	var r := _relief.get_noise_3dv(nq)
	var disp := amp * (r * 1.6 + 0.25) + jitter * _crumple.get_noise_3dv(q)
	if scallop_depth > 0.0:
		# F2 - F1: 0 on the ridges between dishes, rising toward each dish centre
		var e := clampf((_scallop.get_noise_3dv(Vector3(q.x, q.y * 1.25, q.z)) + 1.0) / 0.75, 0.0, 1.0)
		disp += scallop_depth * (pow(1.0 - e, 2.0) - 0.35)
	for bv in keep_clear:
		var bx: AABB = bv
		var cp := q.clamp(bx.position, bx.end)
		disp = minf(disp, maxf(q.distance_to(cp) - 0.3, 0.0))
	var t1 := g.cross(Vector3.UP if absf(g.y) < 0.9 else Vector3.RIGHT).normalized()
	var t2 := g.cross(t1).normalized()
	var sl := slide * cell
	var j1 := IceMesh.hash11(bp.x, bp.y, bp.z, seed) * sl
	var j2 := IceMesh.hash11(bp.z, bp.x, bp.y, seed + 7) * sl
	if below: j2 = 0.0
	var pos := q + inward * disp + t1 * j1 + t2 * j2 * (0.5 if hy < 0.1 else 1.0)
	var core := smoothstep(0.35, 0.75, -r) * recess_blue if hy < 0.8 else 0.0
	# flatten round openings
	var k := _wall_of(bp)
	if k != "":
		for o in openings:
			if o.get("wall", "") != k: continue
			var d := _open_dist(o, _along(k, bp), bp.y)
			var margin: float = o.get("margin", 2.5)
			var wgt := 1.0 - smoothstep(0.0, margin, d)
			if wgt > 0.0:
				var flat := bp
				pos = pos.lerp(flat, wgt)
				core *= 1.0 - wgt
	var res := [pos, Color(1.0 - core, 1.0, 1.0)]
	_cache[key] = res
	return res

## Grid line positions from lo to hi: a regular grid with every opening boundary inserted exactly.
## Regular lines near any boundary are dropped first, so no boundary ever removes another.
func _axis(lo: float, hi: float, cuts: Array) -> PackedFloat32Array:
	var n := maxi(2, ceili((hi - lo) / cell))
	var inner: Array = []
	for cv in cuts:
		var c: float = cv
		if c <= lo + 0.05 or c >= hi - 0.05: continue
		if inner.any(func(x): return absf(x - c) < 0.01): continue
		inner.append(c)
	var vals: Array = []
	for i in n + 1:
		var v := lerpf(lo, hi, float(i) / n)
		if i == 0 or i == n or not inner.any(func(c): return absf(v - c) <= cell * 0.35):
			vals.append(v)
	vals.append_array(inner)
	vals.sort()
	return PackedFloat32Array(vals)

# --- build ---------------------------------------------------------------------------------
func _rebuild() -> void:
	_queued = false
	for ch in get_children(true):
		if ch.has_meta("_ice"): ch.free()
	_setup_noise()
	_cache.clear()
	var a := size.x / 2.0; var b := size.y; var c := size.z / 2.0
	var xcuts: Array = []; var zcuts: Array = []; var ycuts: Array = [0.0]
	for o in openings:
		var k: String = o.get("wall", "")
		var at: float = o.get("at", 0.0); var w: float = o.get("w", 2.4)
		var sill: float = o.get("sill", 0.0); var h: float = o.get("h", 3.0)
		if k == "n" or k == "s": xcuts.append_array([at - w / 2.0, at + w / 2.0])
		else: zcuts.append_array([at - w / 2.0, at + w / 2.0])
		ycuts.append_array([sill, sill + h])
	var xs := _axis(-a, a, xcuts)
	var zs := _axis(-c, c, zcuts)
	var ys := _axis(-SKIRT, b, ycuts)
	var shell := IceMesh.new()
	shell.softness = softness
	shell.cavity = cavity
	# faces: [name, inward normal, axis-u values, axis-v values, point builder]
	_face(shell, "e", Vector3.LEFT, zs, ys, func(u, v): return Vector3(a, v, u))
	_face(shell, "w", Vector3.RIGHT, zs, ys, func(u, v): return Vector3(-a, v, u))
	_face(shell, "s", Vector3.FORWARD, xs, ys, func(u, v): return Vector3(u, v, c))
	_face(shell, "n", Vector3.BACK, xs, ys, func(u, v): return Vector3(u, v, -c))
	_face(shell, "top", Vector3.DOWN, xs, zs, func(u, v): return Vector3(u, b, v))
	for o in openings:
		_reveal(shell, o)
	var cast := GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mi := shell.attach(self, "_Shell", wall_material, footstep, cast)
	mi.layers = visual_layers
	mi.set_meta("_ice", true)
	var fl := IceMesh.new()
	fl.softness = softness
	fl.cavity = cavity * 0.5
	_build_floor(fl)
	var fmi := fl.attach(self, "_Floor", floor_material, footstep, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	fmi.layers = visual_layers
	fmi.set_meta("_ice", true)
	_cache.clear()

func _face(m: IceMesh, k: String, inward: Vector3, us: PackedFloat32Array, vs: PackedFloat32Array, pt: Callable) -> void:
	for i in us.size() - 1:
		for j in vs.size() - 1:
			var b00: Vector3 = pt.call(us[i], vs[j]); var b10: Vector3 = pt.call(us[i + 1], vs[j])
			var b11: Vector3 = pt.call(us[i + 1], vs[j + 1]); var b01: Vector3 = pt.call(us[i], vs[j + 1])
			if k != "top":
				var cu := (us[i] + us[i + 1]) / 2.0; var cv := (vs[j] + vs[j + 1]) / 2.0
				var hole := false
				for o in openings:
					if o.get("wall", "") == k and _open_dist(o, cu, cv) < 0.0: hole = true
				if hole: continue
			var v00: Array = _vert(b00); var v10: Array = _vert(b10); var v11: Array = _vert(b11); var v01: Array = _vert(b01)
			var flip := ((i + j + seed) % 2) == 0
			# wound by the undeformed box quad: near the wall/vault junction displaced triangles can tilt
			# past edge-on, and winding them by their own shape flipped them outward (dark slivers)
			m.quad_ref(v00[0], v10[0], v11[0], v01[0], b00, b10, b11, b01, inward, flip, v00[1], v10[1], v11[1], v01[1])

func _reveal(m: IceMesh, o: Dictionary) -> void:
	var k: String = o.get("wall", "")
	var at: float = o.get("at", 0.0); var w: float = o.get("w", 2.4)
	var sill: float = o.get("sill", 0.0); var h: float = o.get("h", 3.0)
	var depth: float = o.get("depth", 1.5)
	var a := size.x / 2.0; var c := size.z / 2.0
	var base: Vector3; var along: Vector3; var out: Vector3
	match k:
		"e": base = Vector3(a, 0, 0); along = Vector3.BACK; out = Vector3.RIGHT
		"w": base = Vector3(-a, 0, 0); along = Vector3.BACK; out = Vector3.LEFT
		"s": base = Vector3(0, 0, c); along = Vector3.RIGHT; out = Vector3.BACK
		"n": base = Vector3(0, 0, -c); along = Vector3.RIGHT; out = Vector3.FORWARD
		_: return
	var l0 := base + along * (at - w / 2.0); var l1 := base + along * (at + w / 2.0)
	var y0 := Vector3(0, sill, 0); var y1 := Vector3(0, sill + h, 0); var d := out * depth
	m.quad(l0 + y0, l0 + y1, l0 + y1 + d, l0 + y0 + d, along, false)        # side at l0 faces +along
	m.quad(l1 + y0, l1 + y1, l1 + y1 + d, l1 + y0 + d, -along, false)
	m.quad(l0 + y1, l1 + y1, l1 + y1 + d, l0 + y1 + d, Vector3.DOWN, false)  # head
	if sill > 0.05:
		m.quad(l0 + y0, l1 + y0, l1 + y0 + d, l0 + y0 + d, Vector3.UP, false)  # walkable sill

## Floor height (m, relative to the node) at local x, z. Usable by other scripts.
func floor_height_at(x: float, z: float) -> float:
	var a := size.x / 2.0; var c := size.z / 2.0; var p := squareness
	var rf := pow(pow(absf(x / a), p) + pow(absf(z / c), p), 1.0 / p)
	var hgt := floor_relief * _floor.get_noise_2d(x, z) * 1.4
	hgt += berm * smoothstep(0.84, 1.04, rf)
	var keep := 1.0
	for s in flat_spots:
		var sv: Vector3 = s
		var d := Vector2(x - sv.x, z - sv.y).length()
		keep = minf(keep, smoothstep(sv.z, sv.z + 2.0, d))
	for o in openings:
		if float(o.get("sill", 0.0)) > 0.05: continue
		var k: String = o.get("wall", "")
		var at: float = o.get("at", 0.0); var w: float = o.get("w", 2.4)
		var u := x if (k == "n" or k == "s") else z
		var nrm := z if (k == "n" or k == "s") else x
		var edge := c if (k == "n" or k == "s") else a
		if k == "n" or k == "w": nrm = -nrm
		var du := absf(u - at) - w / 2.0 - 0.5
		var dn := (edge - 3.5) - nrm   # flat from 3.5 m inside the wall plane outward
		var d2 := Vector2(maxf(du, 0.0), maxf(dn, 0.0)).length()
		keep = minf(keep, smoothstep(0.0, 2.0, d2))
	return hgt * keep

func _build_floor(m: IceMesh) -> void:
	var ext := relief * 1.6 + 1.5
	var a := size.x / 2.0 + ext; var c := size.z / 2.0 + ext
	var nx := ceili(2.0 * a / floor_cell); var nz := ceili(2.0 * c / floor_cell)
	var pts := []
	for i in nx + 1:
		var row := []
		for j in nz + 1:
			var x := lerpf(-a, a, float(i) / nx); var z := lerpf(-c, c, float(j) / nz)
			var jx := IceMesh.hash11(x, 0.0, z, seed + 3) * floor_cell * 0.25
			var jz := IceMesh.hash11(z, 1.0, x, seed + 5) * floor_cell * 0.25
			if i == 0 or i == nx: jx = 0.0
			if j == 0 or j == nz: jz = 0.0
			x += jx; z += jz
			row.append(Vector3(x, floor_height_at(x, z), z))
		pts.append(row)
	for i in nx:
		for j in nz:
			m.quad(pts[i][j], pts[i + 1][j], pts[i + 1][j + 1], pts[i][j + 1], Vector3.UP, ((i + j) % 2) == 0)

