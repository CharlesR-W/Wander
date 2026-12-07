@tool
class_name IceCrevasse
extends Node3D
## A long crevasse in the ice sheet, to be looked into from above. Built at load from its parameters.
## Origin = centre of the crevasse at the snow surface (y = 0). Long axis = X (runs from -length/2 to
## +length/2), width across Z. The walls are vertical fluted ice that narrows to a slit at `depth` and
## fades through blue to near-black (vertex COLOR.g drives the ice shader's depth fade, so use
## ice_crevasse.tres). The two ends pinch shut.
## Snow rims cover the rectangle `rim_rect()` (local XZ) except the chasm, all at y = 0 at its outer
## edge: the place's own snow ground must leave exactly that rectangle open (or sit below it there).
## Without a ridge that is x in [-length/2, length/2], z in [-rim_extent(), rim_extent()].
## North ice cliff (off unless ridge_height > 0): the north (-Z) wall continues straight up from the
## lip to `ridge_height`, then a plateau `ridge_plateau` m deep falls back gently, then a snow slope
## `ridge_back` m long falls to y = 0. Over the last `ridge_wrap` m at each end the crest curves south
## across the pinched tip, and beyond each end an apron `ridge_back` m long falls away, so the rect
## then reaches x = +-(length/2 + ridge_back). Eyes below the crest see no ground north of it.
## portals: Array of {"x0", "x1", "y0", "y1", "z", "margin"} (local): a rectangular hole in the north
##   face, x0..x1 by y0..y1, with the ice round it (`margin` m, default 1.0) cut back to the flat
##   plane at z. The wing fills the hole (headwall, doorway, bearing).

@export var length := 200.0:
	set(v): length = v; _queue()
@export var width := 22.0:            ## mean width at the top (m)
	set(v): width = v; _queue()
@export var width_variation := 5.0:
	set(v): width_variation = v; _queue()
@export var depth := 45.0:
	set(v): depth = v; _queue()
## Plan-view zig-zag of the centreline (m) and the length of its straight runs (m).
@export var zigzag := 5.0:
	set(v): zigzag = v; _queue()
@export var run := 16.0:
	set(v): run = v; _queue()
## Wall fluting: how far the vertical ice columns stand in/out (m); `cell` is their mean width.
@export var fluting := 1.6:
	set(v): fluting = v; _queue()
@export var cell := 2.5:
	set(v): cell = v; _queue()
@export var rim_width := 20.0:
	set(v): rim_width = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var wall_material: Material:
	set(v): wall_material = v; _queue()
@export var rim_material: Material:
	set(v): rim_material = v; _queue()
## North ice cliff (0 = none, the original crevasse). See header.
@export var ridge_height := 0.0:
	set(v): ridge_height = v; _queue()
@export var ridge_plateau := 14.0:
	set(v): ridge_plateau = v; _queue()
@export var ridge_back := 25.0:
	set(v): ridge_back = v; _queue()
@export var ridge_wrap := 30.0:
	set(v): ridge_wrap = v; _queue()
## How much the plateau falls from the crest to its back edge (m).
@export var ridge_fall := 1.0:
	set(v): ridge_fall = v; _queue()
@export var portals: Array = []:
	set(v): portals = v; _queue()
## Render layers for the generated meshes (e.g. 3 = layers 1+2 so a layer-2-only sun lights it).
@export_flags_3d_render var visual_layers := 1:
	set(v): visual_layers = v; _queue()
@export var footstep := "snow"

var _queued := false
var _noise := FastNoiseLite.new()
var _zig: PackedFloat32Array

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

## Half-extent of the rim rectangle across Z.
func rim_extent() -> float:
	return width / 2.0 + width_variation + zigzag + rim_width

## The whole rectangle this node covers, in local XZ (x, z, width along X, depth along Z).
func rim_rect() -> Rect2:
	var zs := rim_extent()
	if ridge_height <= 0.0:
		return Rect2(-length / 2.0, -zs, length, 2.0 * zs)
	var zn := _ridge_north()
	var hx := length / 2.0 + ridge_back
	return Rect2(-hx, zn, 2.0 * hx, zs - zn)

func _ridge_north() -> float:
	return -(width / 2.0 + width_variation + zigzag + ridge_plateau + ridge_back)

## Height of the ridge surface at local x, z (0 without a ridge).
func ridge_h(x: float, z: float) -> float:
	if ridge_height <= 0.0: return 0.0
	var ax := minf(absf(x), length / 2.0)
	var xc := signf(x) * ax
	var w := smoothstep(length / 2.0 - ridge_wrap, length / 2.0, ax)
	var north := _center(xc) - _half_w(xc)
	var south := _center(xc) + _half_w(xc) + 4.0
	var crest := lerpf(north, south, w)
	var s := crest - z                      # metres north of the crest line
	var h: float
	if s < 0.0:
		h = ridge_height * smoothstep(-3.0, 0.0, s) if w > 0.0 else 0.0
		h *= w
	elif s < ridge_plateau:
		h = ridge_height - ridge_fall * s / ridge_plateau
	else:
		h = (ridge_height - ridge_fall) * (1.0 - smoothstep(ridge_plateau, ridge_plateau + ridge_back, s))
	if absf(x) > length / 2.0:
		h *= 1.0 - smoothstep(0.0, ridge_back, absf(x) - length / 2.0)
	return h

func _in_portal(x: float, y: float, grow: float) -> Dictionary:
	for pv in portals:
		var p: Dictionary = pv
		var m: float = float(p.get("margin", 1.0)) * grow
		if x >= float(p["x0"]) - m and x <= float(p["x1"]) + m and y >= float(p["y0"]) - m and y <= float(p["y1"]) + m:
			return p
	return {}

func _center(x: float) -> float:
	var u := (x + length / 2.0) / run
	var i := clampi(floori(u), 0, _zig.size() - 2)
	return lerpf(_zig[i], _zig[i + 1], clampf(u - i, 0.0, 1.0))

func _half_w(x: float) -> float:
	var w := width / 2.0 + width_variation * 0.5 * _noise.get_noise_1d(x * 0.6)
	var end := length / 2.0 - absf(x)
	return w * smoothstep(0.0, 22.0, end) + 0.05

func _rebuild() -> void:
	_queued = false
	for ch in get_children(true):
		if ch.has_meta("_ice"): ch.free()
	_noise.seed = seed; _noise.frequency = 0.04
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	var nrun := ceili(length / run) + 2
	_zig = PackedFloat32Array()
	for i in nrun: _zig.append(rng.randf_range(-zigzag, zigzag))
	# columns of ice: flat segments 0.8..1.6 x cell wide, each at its own offset, with a narrow
	# slanted step between neighbours, so the walls read as vertical blocks, not a ripple
	var xs := PackedFloat32Array()
	var flutes := PackedFloat32Array()
	var x0 := -length / 2.0
	while x0 < length / 2.0 - 0.5:
		var seg := minf(cell * rng.randf_range(0.8, 1.6), length / 2.0 - x0)
		var o := rng.randf_range(-1.0, 1.0)
		var step := minf(0.25, seg * 0.2)
		xs.append(x0 + step); flutes.append(o)
		xs.append(x0 + seg - step); flutes.append(o)
		x0 += seg
	xs[0] = -length / 2.0; xs[xs.size() - 1] = length / 2.0
	for pv in portals:
		for key in ["x0", "x1"]:
			var px := float(pv[key])
			for i in xs.size() - 1:
				if px > xs[i] + 0.05 and px < xs[i + 1] - 0.05:
					var f := (px - xs[i]) / (xs[i + 1] - xs[i])
					xs.insert(i + 1, px); flutes.insert(i + 1, lerpf(flutes[i], flutes[i + 1], f))
					break
	# depth rows: denser near the top where you look
	var ys := PackedFloat32Array([0.0, -0.6, -2.0, -4.5, -8.0, -13.0, -19.0, -26.0, -34.0, -depth])
	# ridge: rows above the lip, as fractions of each column's lip height (portal edges exact at full height)
	var ups: Array = []
	if ridge_height > 0.0:
		ups = [1.0, 0.75, 0.5, 0.25]
		for pv in portals:
			for key in ["y0", "y1"]:
				var py := float(pv[key])
				if py > 0.05 and py < ridge_height - 0.05: ups.append(py / ridge_height)
				elif py < -0.05 and py > -depth + 1.0 and not (py in ys): ys.append(py)
		ups.sort(); ups.reverse()
		ys.sort(); ys.reverse()
	var nup := ups.size()
	var walls := IceMesh.new()
	walls.collide = false
	var grids := {}
	for side: float in [-1.0, 1.0]:
		var grid := []
		for i in xs.size():
			var row := []
			var x := xs[i]
			var lipz := _center(x) + side * _half_w(x)
			var hl := ridge_h(x, lipz)
			for u in nup:
				var yu: float = hl * float(ups[u])
				var zu := lipz
				if u > 0 and hl > 0.01:
					zu = _center(x) + side * (_half_w(x) + flutes[i] * fluting * 0.5
						+ _noise.get_noise_2d(x * 0.8 + side * 50.0, yu * 0.35) * fluting * 1.5)
				var pu := Vector3(x, yu, zu)
				if side < 0.0 and not _in_portal(x, yu, 1.0).is_empty(): pu.z = float(_in_portal(x, yu, 1.0)["z"])
				row.append([pu, Color(1.0, 1.0, 1.0)])
			for j in ys.size():
				var y := ys[j]
				var t := -y / depth
				var hw := _half_w(x) * (1.0 - 0.9 * pow(t, 1.3))
				# fluting: per-column offsets, constant down the wall, plus slow wander with depth
				var fl := flutes[i] * fluting * (0.4 if j == 0 else 1.0)
				var wander := _noise.get_noise_2d(x * 0.8 + side * 50.0, y * 0.35) * fluting * 1.5
				var lip := 0.6 if (j == 1 and hl <= 0.01) else 0.0     # snow cornice overhangs a little
				var z := _center(x) + side * (hw + fl * 0.5 + wander - lip)
				if j == 0 and hl <= 0.01: z = _center(x) + side * _half_w(x)   # meets the rim exactly
				if side < 0.0 and not _in_portal(x, y, 1.0).is_empty(): z = float(_in_portal(x, y, 1.0)["z"])
				var xj := x
				var g := clampf(1.0 - pow(t, 0.85), 0.0, 1.0)
				row.append([Vector3(xj, y, z), Color(1.0, g, 1.0)])
			grid.append(row)
		grids[side] = grid
		var inward := Vector3(0, 0, -side)
		for i in xs.size() - 1:
			for j in ys.size() + nup - 1:
				if side < 0.0 and not portals.is_empty():
					var cx := (xs[i] + xs[i + 1]) / 2.0
					var cy := ((grid[i][j][0] as Vector3).y + (grid[i][j + 1][0] as Vector3).y) / 2.0
					if not _in_portal(cx, cy, 0.0).is_empty(): continue   # the hole
				var a: Array = grid[i][j]; var b: Array = grid[i + 1][j]
				var c: Array = grid[i + 1][j + 1]; var d: Array = grid[i][j + 1]
				walls.quad(a[0], b[0], c[0], d[0], inward, ((i + j) % 2) == 0, a[1], b[1], c[1], d[1])
	# floor of the slit, so you never see through it
	var last := ys.size() + nup - 1
	for i in xs.size() - 1:
		var a: Array = grids[-1.0][i][last]; var b: Array = grids[-1.0][i + 1][last]
		var c: Array = grids[1.0][i + 1][last]; var d: Array = grids[1.0][i][last]
		walls.quad(a[0], b[0], c[0], d[0], Vector3.UP, false, a[1], b[1], c[1], d[1])
	var wmi := walls.attach(self, "_Walls", wall_material, "", GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	wmi.layers = visual_layers
	wmi.set_meta("_ice", true)
	# rims: from the chasm edge out to a straight edge at +-rim_extent, flat at y = 0 there
	var rim := IceMesh.new()
	var ze := rim_extent()
	var ridge := ridge_height > 0.0
	var fr: Array = [0.0, 0.25, 0.5, 0.75, 1.0]
	if ridge: fr = [0.0, 0.02, 0.06, 0.15, 0.3, 0.45, 0.6, 0.75, 0.88, 1.0]
	var nk := fr.size()
	var ends := {}   # side -> [[x, pts], ...] of the two end columns, for the aprons
	for side: float in [-1.0, 1.0]:
		var zo := side * ze
		if ridge and side < 0.0: zo = _ridge_north()
		for i in xs.size() - 1:
			var cols := []
			for x: float in [xs[i], xs[i + 1]]:
				var edge := _center(x) + side * _half_w(x)
				var pts := []
				for k in nk:
					var f: float = fr[k]
					var z := lerpf(edge, zo, f)
					var y := 0.0
					if k > 0 and k < nk - 1 and (not ridge or f < 0.5):
						var g := f if not ridge else f / 0.3
						y = 0.35 * _noise.get_noise_2d(x * 1.3, z * 1.3) * (1.0 - g) + 0.15 * (1.0 - g)
						y = maxf(y, 0.0) if ridge else y
					if ridge: y += ridge_h(x, z)
					pts.append(Vector3(x, y, z))
				cols.append(pts)
				if ridge and (i == 0 and x == xs[0] or i == xs.size() - 2 and x == xs[xs.size() - 1]):
					if not ends.has(signf(x)): ends[signf(x)] = {}
					ends[signf(x)][side] = pts
			for k in nk - 1:
				rim.quad(cols[0][k], cols[1][k], cols[1][k + 1], cols[0][k + 1], Vector3.UP, ((i + k) % 2) == 0)
	# aprons beyond each end: the ridge falls away over ridge_back m, over the rect's whole depth
	if ridge:
		for sx: float in [-1.0, 1.0]:
			var e: Dictionary = ends[sx]
			var zline: Array = []
			var north: Array = e[-1.0]; var south: Array = e[1.0]
			for k in range(nk - 1, -1, -1): zline.append((north[k] as Vector3).z)
			for k in nk: zline.append((south[k] as Vector3).z)
			var steps := 8
			var prev: Array = []
			for a in steps + 1:
				var x := sx * (length / 2.0 + ridge_back * float(a) / steps)
				var col: Array = []
				for k in zline.size():
					var z: float = zline[k]
					var y := ridge_h(x, z)
					if a == 0:
						y = ((north[nk - 1 - k] if k < nk else south[k - nk]) as Vector3).y
					col.append(Vector3(x, y, z))
				if a > 0:
					for k in col.size() - 1:
						rim.quad(prev[k], col[k], col[k + 1], prev[k + 1], Vector3.UP, ((a + k) % 2) == 0)
				prev = col
	var rmi := rim.attach(self, "_Rims", rim_material, footstep, GeometryInstance3D.SHADOW_CASTING_SETTING_OFF)
	rmi.layers = visual_layers
	rmi.set_meta("_ice", true)
