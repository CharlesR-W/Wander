@tool
extends Node3D
## Crossing v2: a meandering crevasse that runs roughly north-south (along -Z), built at load from its
## parameters like core/kit/ice_crevasse.gd (same family of wall material), but along a curved,
## splaying centreline and split into sections so the parts you can't see are culled.
## Origin = snow surface (y 0). All coordinates are local XZ.
##  - `points`: control points (x, z, width) from the south tip to the north tip (z decreasing). The
##    centreline x and the width are smooth (cubic Hermite) functions of z; |dx/dz| should stay below ~1.
##    Width is the gap across X at the top. The two tips pinch shut over `taper` m and are capped.
##  - `bands`: Rect2s (x, z, w, d) that together cover the whole rift plus its snow rims. The rims fill
##    each band from the chasm edge out to the band's straight edges, so the place's Snowfield `holes`
##    must be exactly these rects (author them in one place and copy). Bands must not overlap and must
##    leave at least ~2 m of rim either side of the lips. The rims flatten to the snow level (y -0.03)
##    toward every edge of the union of the bands: x edges, and any stretch of a band's end row that no
##    neighbouring band carries on (non-nesting neighbours, the ends beyond the tips), each with an apron
##    0.5 m under the snow; nothing leaves the band rects at the surface. With a Snowfield in the place
##    (group "snowfield") every vertex is lifted onto its ground (see _lift), so the edges meet it level.
##  - Depth: `depth_per_width` x width, capped at `depth`; the walls narrow to a slit with a floor.
## Shape of each side, from the snow inwards: the rim (snowfield material, walkable) rises to a rounded
## snow cornice and ends at the lip's nose; there the wall mesh takes over (wall material, snow-covered by
## vertex COLOR.b), rolls under the cornice's overhang and becomes the ice wall. The lip is broken: `jag` m of irregularity plus stretches
## where the cornice has collapsed (`bite`: no overhang, lip pushed back). The ice walls are displaced by
## vertical flutes, broad bulges and a couple of snow-capped ledges. Walls and rims share one list of
## z columns, so lip vertices match exactly; wall normals are smoothed over each whole side before it is
## cut into `section` m pieces (separate MeshInstance3Ds), so the pieces join without seams.
## Vertex COLOR on the walls: r < 1 = blue core ice (in the recesses), g = depth 1 (lip) .. 0 (floor),
## b = snow cover.
## Storm fog: the wall material writes its own FOG (see cr_ice_rift.gdshader). Every frame one rift copies
## the live Environment's fog settings (Weather changes them with each gust) into the material's cr_*
## uniforms; the shader then fogs the air inside the chasm more thinly and darkly than the open air.

@export var points := PackedVector3Array():
	set(v): points = v; _queue()
@export var bands: Array[Rect2] = []:
	set(v): bands = v; _queue()
@export var depth := 45.0:
	set(v): depth = v; _queue()
@export var depth_per_width := 2.2:
	set(v): depth_per_width = v; _queue()
@export var width_noise := 1.5:             ## extra wobble of the width (m, peak to peak)
	set(v): width_noise = v; _queue()
@export var taper := 14.0:
	set(v): taper = v; _queue()
@export var fluting := 1.6:                 ## depth of the vertical flutes and bulges in the walls (m)
	set(v): fluting = v; _queue()
@export var cell := 2.5:                    ## mean width of a flute (m)
	set(v): cell = v; _queue()
@export var section := 30.0:
	set(v): section = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var wall_material: Material:
	set(v): wall_material = v; _queue()
@export var rim_material: Material:
	set(v): rim_material = v; _queue()
@export_flags_3d_render var visual_layers := 1:
	set(v): visual_layers = v; _queue()
@export var footstep := "snow"
@export_group("Lip and walls")
@export var column := 1.1:                  ## mean spacing of the wall columns along the rift (m)
	set(v): column = v; _queue()
@export var cornice := 1.0:                 ## size of the snow cornice and its overhang (0 = none)
	set(v): cornice = v; _queue()
@export var jag := 0.55:                    ## irregularity of the lip line (m)
	set(v): jag = v; _queue()
@export var bite := 1.0:                    ## how far a collapsed stretch of cornice pushes the lip back (m)
	set(v): bite = v; _queue()
@export var ledge := 0.7:                   ## width of the snow-capped ledges in the walls (m, 0 = none)
	set(v): ledge = v; _queue()
@export var wall_shadows := true:           ## walls cast shadows (cornice/flute shading in sun; costs a shadow pass)
	set(v): wall_shadows = v; _queue()
@export var fog_sync := true                ## copy the Environment's fog into the wall material each frame

## Wall rows as fractions of the wall height below the cornice (denser near the top, where you look).
const T_ROWS := [0.0, 0.022, 0.05, 0.085, 0.17, 0.225, 0.365, 0.45, 0.545, 0.65, 0.77, 0.89, 1.0]
## Two ledges: (fraction of the wall height, how far it wanders up and down as a fraction). Each sits in
## a gap of T_ROWS wide enough that its two rows never cross their neighbours.
const LEDGES := [Vector2(0.125, 0.03), Vector2(0.295, 0.05)]
## Rim columns: metres out from the lip's nose (the last one is replaced by the band edge).
const RIM_D := [0.0, 0.05, 0.13, 0.25, 0.42, 0.7, 1.1, 1.7, 2.5, 3.5, 4.8, 6.5, 9.0, 12.5, 17.0, 23.0, 31.0, 40.0]
const NCOR := 4   # cornice rows per wall profile (nose .. wall top)
## The rim flattens to -0.03 over this many metres (at most half the way from the lip's nose) toward
## every edge of the union of the bands, so it meets the Snowfield's flat margin level and smoothly.
const EDGE_RAMP := 2.0

var _queued := false
var _slabs: Array = []   # [z0, z1, merged covered x intervals (Array of Vector2)], the bands cut at every z edge
var _field: Node3D = null   # the place's Snowfield (group "snowfield"), if any
var _xf := Transform3D.IDENTITY
var _inv := Transform3D.IDENTITY
var _noise := FastNoiseLite.new()   # width wobble (as before)
var _nz := FastNoiseLite.new()      # lip, cornice, wall detail (frequency 1: coordinates scaled by hand)


func _ready() -> void:
	_rebuild()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func z_south() -> float:
	return points[0].y if points.size() > 0 else 0.0


func z_north() -> float:
	return points[points.size() - 1].y if points.size() > 0 else 0.0


## Smooth centreline x and top width at z (cubic Hermite through the control points, in z).
func eval(z: float) -> Vector2:
	var n := points.size()
	if n == 0: return Vector2.ZERO
	if n == 1: return Vector2(points[0].x, points[0].z)
	z = clampf(z, z_north(), z_south())
	var i := 0
	while i < n - 2 and z < points[i + 1].y: i += 1
	var p0 := points[i]; var p1 := points[i + 1]
	var dz := p1.y - p0.y
	var u := (z - p0.y) / dz if absf(dz) > 1e-6 else 0.0
	var m0 := _slope(i) * dz
	var m1 := _slope(i + 1) * dz
	var h00 := 2 * u * u * u - 3 * u * u + 1
	var h10 := u * u * u - 2 * u * u + u
	var h01 := -2 * u * u * u + 3 * u * u
	var h11 := u * u * u - u * u
	var a := Vector2(p0.x, p0.z); var b := Vector2(p1.x, p1.z)
	return a * h00 + m0 * h10 + b * h01 + m1 * h11


func _slope(i: int) -> Vector2:
	var n := points.size()
	var a := points[maxi(i - 1, 0)]; var b := points[mini(i + 1, n - 1)]
	var dz := b.y - a.y
	return Vector2(b.x - a.x, b.z - a.z) / dz if absf(dz) > 1e-6 else Vector2.ZERO


func _tip(z: float) -> float:
	var end := minf(z_south() - z, z - z_north())
	return smoothstep(0.0, taper, end)


## Half width at the top (with wobble and tip taper), before the lip's own breakage.
func half_w(z: float) -> float:
	var e := eval(z)
	var w := e.y + width_noise * 0.5 * _noise.get_noise_1d(z * 0.7)
	return maxf(w * 0.5 * _tip(z), 0.05)


func lips(z: float) -> Vector2:
	var c := eval(z).x
	var h := half_w(z)
	return Vector2(c - h, c + h)


func _band_at(z: float) -> int:
	for bi in bands.size():
		var r: Rect2 = bands[bi]
		if z >= r.position.y - 1e-3 and z <= r.end.y + 1e-3: return bi
	return -1


## Lip and cornice of one side at z: {c (centreline x), nose (m out from the centreline), o (overhang),
## h (crest height), bt (collapse 0..1)}. The nose stays >= 2 m inside the band edge.
func _lip(side: float, z: float) -> Dictionary:
	var inside := z <= z_south() and z >= z_north()
	var c := eval(z).x
	if not inside:
		return {"c": c, "nose": 0.0, "o": 0.0, "h": 0.0, "bt": 0.0, "sag": 1.0, "fringe": 0.0}
	var tp := _tip(z)
	var s := side * 37.0 + float(seed) * 11.0
	var n1 := _nz.get_noise_2d(z * 0.33, s)
	var n2 := _nz.get_noise_2d(z * 1.2, s + 5.0)
	var bt := smoothstep(0.0, 0.5, _nz.get_noise_2d(z * 0.1, s + 13.0))   # broad scallops, not steps
	var nose := half_w(z) + tp * (jag * (0.75 * n1 + 0.35 * n2) + bite * bt)
	# overhang in lobes: a slow swell plus shorter tongues, 0.2 .. 1.5 m
	var lobe := 0.65 * _nz.get_noise_2d(z * 0.21, s + 21.0) + 0.35 * _nz.get_noise_2d(z * 0.85, s + 25.0)
	var o := cornice * tp * (1.0 - bt) * (0.2 + 1.3 * clampf(0.45 + 0.9 * lobe, 0.0, 1.0))
	var h := cornice * tp * (0.2 + 0.09 * _nz.get_noise_2d(z * 0.27, s + 31.0)) * (1.0 - 0.5 * bt) * (0.8 + 0.4 * clampf(0.5 + lobe, 0.0, 1.0))
	var sag := 1.0 + 0.6 * _nz.get_noise_2d(z * 0.6, s + 41.0)                  # how far the underside hangs
	var fringe := maxf(_nz.get_noise_2d(z * 2.7, s + 47.0), 0.0) * 0.9 * tp     # ragged drips at the wall top
	var bi := _band_at(z)
	if bi >= 0:
		var r: Rect2 = bands[bi]
		var lim := (r.end.x - c) if side > 0.0 else (c - r.position.x)
		nose = minf(nose, lim - 2.0)
		o = minf(o, maxf(lim - 0.5 - nose, 0.0))
	# at the very tip both noses sit on the centreline, as they do on the rim rows beyond it (no sliver)
	return {"c": c, "nose": maxf(nose, 0.05) if tp > 0.0 else 0.0, "o": o, "h": h, "bt": bt, "sag": sag, "fringe": fringe}


## The underside of the cornice: NCOR points [out from the centreline, y, snow] from the nose (where the
## rim ends) back under the overhang to the top of the ice wall.
func _cornice(L: Dictionary) -> Array:
	var nose: float = L["nose"]; var o: float = L["o"]; var h: float = L["h"]
	var sg: float = L["sag"]; var fr: float = L["fringe"]
	return [
		Vector3(nose, 0.25 * h, 0.95),
		Vector3(nose + 0.07 + 0.15 * o, -(0.26 + 0.25 * o) * sg, 0.8),
		Vector3(nose + 0.03 + 0.55 * o, -(0.52 + 0.5 * o) * sg - 0.5 * fr, 0.45),
		Vector3(nose + o, -(0.78 + 0.75 * o) * sg - fr, 0.12),
	]


## The lip's nose in local space, computed one way only, so walls and rims share it to the bit.
func _nose_pos(side: float, z: float, L: Dictionary) -> Vector3:
	var c: float = L["c"]
	var h: float = L["h"]
	return Vector3(c + side * float(L["nose"]), 0.25 * h, z)


## Rim height at distance `dd` (m) out from the lip's nose, with crest height h, at x, z: the cornice
## rounds up from the nose (0.25 h) to its crest 0.3 m back, then falls away into low drifts.
func _rim_y(dd: float, h: float, x: float, z: float) -> float:
	var drift := 0.11 * _nz.get_noise_2d(x * 0.22, z * 0.22 + 100.0) + 0.04 * _nz.get_noise_2d(x * 0.8, z * 0.8 + 200.0)
	var top := 0.25 + 0.75 * sqrt(dd / 0.3) if dd < 0.3 else exp(-(dd - 0.3) / 1.4)
	return h * top + drift * smoothstep(0.6, 3.5, dd)


func _rebuild() -> void:
	_queued = false
	for ch in get_children(true):
		if ch.has_meta("_ice"): ch.free()
	if points.size() < 2: return
	_noise.seed = seed; _noise.frequency = 0.04
	_nz.seed = seed * 7 + 3; _nz.frequency = 1.0; _nz.fractal_type = FastNoiseLite.FRACTAL_NONE
	_nz.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	# --- one list of z rows for walls and rims, south to north: wall columns every ~`column` m inside the
	# rift (jittered), every band edge, and coarser rows beyond the tips where only rims are
	var zs_set := {}
	var must := {}                                 # tips and band edges: never dropped
	var z0 := z_south(); var zend := z_north()
	must[z0] = true; must[zend] = true
	var zmax := z0; var zmin := zend
	for r: Rect2 in bands:
		zmax = maxf(zmax, r.end.y); zmin = minf(zmin, r.position.y)
		must[r.position.y] = true; must[r.end.y] = true
	var z := z0
	while z > zend + column * 0.6:
		# a free column too close to a fixed row would only make slivers
		var clear := true
		for e: float in must:
			if absf(e - z) < column * 0.4: clear = false; break
		if clear: zs_set[z] = true
		z -= column * rng.randf_range(0.75, 1.25)
	zs_set.merge(must)
	z = z0 + 3.0
	while z < zmax - 1.5:
		zs_set[z] = true; z += 3.0
	z = zend - 3.0
	while z > zmin + 1.5:
		zs_set[z] = true; z -= 3.0
	var zl: Array = zs_set.keys()
	zl.sort(); zl.reverse()                       # south (larger z) to north
	var wz: Array = []                             # wall columns: rows inside the rift (64-bit, they key lipd)
	for k: float in zl:
		if k <= z0 + 1e-4 and k >= zend - 1e-4: wz.append(k)
	# --- lips per side per row
	var lipd := {}
	for side: float in [-1.0, 1.0]:
		var arr := {}
		for k: float in zl: arr[k] = _lip(side, k)
		lipd[side] = arr
	_field = null
	_xf = global_transform if is_inside_tree() else Transform3D.IDENTITY
	_inv = _xf.affine_inverse()
	if is_inside_tree():
		var f := get_tree().get_nodes_in_group("snowfield")
		if not f.is_empty() and f[0].has_method("ground_at"): _field = f[0]
	_build_walls(wz, lipd)
	_make_slabs()
	_build_rims(zl, lipd)


# ------------------------------------------------------------------ walls

func _build_walls(wz: Array, lipd: Dictionary) -> void:
	var nc := wz.size()
	var grids := {}   # side -> {"p": PackedVector3Array, "c": PackedColorArray, "n": PackedVector3Array}, column-major
	var nrows := 0
	for side: float in [-1.0, 1.0]:
		var P := PackedVector3Array(); var C := PackedColorArray()
		var s := side * 53.0 + float(seed) * 17.0
		for i in nc:
			var z: float = wz[i]
			var L: Dictionary = lipd[side][z]
			var c: float = L["c"]
			var tp := _tip(z)
			var hw := half_w(z)
			var d := minf(depth, maxf(4.0, 2.0 * hw * depth_per_width))
			var prof := _cornice(L)
			for qi in prof.size():
				var q: Vector3 = prof[qi]
				P.append(_nose_pos(side, z, L) if qi == 0 else Vector3(c + side * q.x, q.y, z))
				C.append(Color(1.0, 1.0, q.z))
			var top: Vector3 = prof[NCOR - 1]
			var w0: float = top.x                 # wall top, m out from the centreline
			var y0: float = top.y
			var rows: Array = []                  # [t, ledge index or -1, below-ledge flag]
			for t: float in T_ROWS:
				if t > 0.0: rows.append([t, -1])
			for li in LEDGES.size():
				var lv: Vector2 = LEDGES[li]
				rows.append([lv.x, li, 0]); rows.append([lv.x, li, 1])
			rows.sort_custom(func(a, b): return a[0] < b[0] or (a[0] == b[0] and a.size() > 2 and b.size() > 2 and a[2] < b[2]))
			for row: Array in rows:
				var t: float = row[0]
				var y := lerpf(y0, -d, t)
				if row[1] >= 0:
					y = _ledge_y(row[1], y0, d, z, s, tp) - minf(0.14, 0.003 * d) * float(row[2])
				var tt := clampf(-y / d, 0.0, 1.0)
				var wid := w0 * (1.0 - 0.9 * pow(tt, 1.3))
				# flutes: rounded runnels between sharp ribs (|noise| is a V at its zero crossings)
				var nf := _nz.get_noise_2d(z * 1.0 / cell, y * 0.045 + s)
				var nf2 := _nz.get_noise_2d(z * 2.3 / cell, y * 0.11 + s + 9.0)
				var flute := fluting * 0.42 * (absf(nf) * 2.0 - 0.55) + fluting * 0.12 * nf2
				var bulge := fluting * 0.75 * _nz.get_noise_2d(z * 0.06, y * 0.05 + s + 40.0)
				# ledges: below each ledge line the wall stands further in, so its top is a shelf
				var shelf := 0.0
				for li in LEDGES.size():
					var lv: Vector2 = LEDGES[li]
					var ly := _ledge_y(li, y0, d, z, s, tp)
					var lw := ledge * tp * clampf(0.15 + 1.2 * _nz.get_noise_2d(z * 0.09, s + 90.0 + 70.0 * li), 0.0, 1.0)
					if y < ly - 0.07: shelf += lw
				var fade := smoothstep(0.0, 1.5, y0 - y) * tp     # the wall meets the cornice cleanly
				var x := maxf(wid + fade * (flute + bulge) - shelf, 0.04)
				var g := clampf(1.0 - pow(tt, 0.85), 0.0, 1.0)
				# recesses (runnels, hollows) are thicker clear ice: blue core in the shader (COLOR.r < 1)
				var rec := (flute + 0.5 * bulge) / maxf(fluting, 0.01)
				var core := 0.4 * smoothstep(0.05, 0.6, rec) * fade
				P.append(Vector3(c + side * x, y, z)); C.append(Color(1.0 - core, g, 0.0))
			nrows = NCOR + rows.size()
		grids[side] = {"p": P, "c": C}
	# smooth normals over the whole side, pointing into the chasm (up on the cornice top)
	for side: float in [-1.0, 1.0]:
		var P: PackedVector3Array = grids[side]["p"]
		var N := PackedVector3Array(); N.resize(P.size())
		for i in nc:
			for j in nrows:
				var a := P[maxi(i - 1, 0) * nrows + j]; var b := P[mini(i + 1, nc - 1) * nrows + j]
				var u := P[i * nrows + maxi(j - 1, 0)]; var v := P[i * nrows + mini(j + 1, nrows - 1)]
				var n := (b - a).cross(v - u) * side
				N[i * nrows + j] = n.normalized() if n.length_squared() > 1e-12 else Vector3(-side, 0, 0)
		grids[side]["n"] = N
	# sections
	var sec_start := 0
	var k := 0
	while sec_start < nc - 1:
		var sec_end := sec_start
		while sec_end < nc - 1 and wz[sec_start] - wz[sec_end + 1] <= section: sec_end += 1
		sec_end = maxi(sec_end, sec_start + 1)
		var V := PackedVector3Array(); var NN := PackedVector3Array(); var CC := PackedColorArray()
		var I := PackedInt32Array()
		for side: float in [-1.0, 1.0]:
			var P: PackedVector3Array = grids[side]["p"]; var N: PackedVector3Array = grids[side]["n"]
			var C: PackedColorArray = grids[side]["c"]
			var base := V.size()
			for i in range(sec_start, sec_end + 1):
				for j in nrows:
					V.append(P[i * nrows + j]); NN.append(N[i * nrows + j]); CC.append(C[i * nrows + j])
			for i in sec_end - sec_start:
				for j in nrows - 1:
					var a := base + i * nrows + j; var b := base + (i + 1) * nrows + j
					_quad(I, V, NN, a, b, b + 1, a + 1, ((i + sec_start + j) % 2) == 0)
		# floor of the slit and the tip caps (flat, rarely seen)
		var flat: Array = []
		for i in range(sec_start, sec_end):
			flat.append([grids[-1.0]["p"][i * nrows + nrows - 1], grids[-1.0]["p"][(i + 1) * nrows + nrows - 1],
				grids[1.0]["p"][(i + 1) * nrows + nrows - 1], grids[1.0]["p"][i * nrows + nrows - 1], Vector3.UP])
		for tip in [0, nc - 1]:
			if tip < sec_start or tip > sec_end: continue
			var toward := Vector3(0, 0, -1) if tip == 0 else Vector3(0, 0, 1)
			for j in nrows - 1:
				flat.append([grids[-1.0]["p"][tip * nrows + j], grids[1.0]["p"][tip * nrows + j],
					grids[1.0]["p"][tip * nrows + j + 1], grids[-1.0]["p"][tip * nrows + j + 1], toward])
		for f: Array in flat:
			var fn: Vector3 = f[4]
			var g0 := clampf(1.0 - pow(clampf(-(f[0] as Vector3).y / depth, 0.0, 1.0), 0.85), 0.0, 1.0)
			var base := V.size()
			for q in 4:
				V.append(f[q]); NN.append(fn); CC.append(Color(1.0, g0 if fn == Vector3.UP else 1.0, 0.0))
			_quad(I, V, NN, base, base + 1, base + 2, base + 3, false)
		_lift_all(V)
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = V; arrays[Mesh.ARRAY_NORMAL] = NN; arrays[Mesh.ARRAY_COLOR] = CC
		arrays[Mesh.ARRAY_INDEX] = I
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mi := MeshInstance3D.new()
		mi.name = "_Walls%d" % k
		mi.mesh = am
		mi.material_override = wall_material
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if wall_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF   # cornice overhang and flutes shade the wall in sun
		mi.layers = visual_layers
		mi.set_meta("_ice", true)
		add_child(mi, false, Node.INTERNAL_MODE_FRONT)
		k += 1
		sec_start = sec_end


func _ledge_y(li: int, y0: float, d: float, z: float, s: float, tp: float) -> float:
	var lv: Vector2 = LEDGES[li]
	return lerpf(y0, -d, lv.x + lv.y * clampf(1.4 * _nz.get_noise_2d(z * 0.12, s + 70.0 * li), -1.0, 1.0) * tp)


## Two triangles a-b-c-d, wound so Godot's front face (clockwise) agrees with the vertex normals.
func _quad(I: PackedInt32Array, V: PackedVector3Array, N: PackedVector3Array, a: int, b: int, c: int, d: int, flip: bool) -> void:
	var tris := [[a, b, d], [b, c, d]] if flip else [[a, b, c], [a, c, d]]
	for t: Array in tris:
		var p0 := V[t[0]]; var p1 := V[t[1]]; var p2 := V[t[2]]
		var fn := (p2 - p0).cross(p1 - p0)
		if fn.length_squared() < 1e-12: continue
		if fn.dot(N[t[0]] + N[t[1]] + N[t[2]]) < 0.0:
			I.append_array([t[0], t[2], t[1]])
		else:
			I.append_array([t[0], t[1], t[2]])


func _collider(parent: Node, faces: PackedVector3Array) -> void:
	var body := StaticBody3D.new()
	body.name = "Body"
	if footstep != "": body.set_meta("footstep", footstep)
	var cs := CollisionShape3D.new()
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(faces)
	cs.shape = shape
	body.add_child(cs)
	parent.add_child(body)


# ------------------------------------------------------------------ rims

func _build_rims(zl: Array, lipd: Dictionary) -> void:
	for bi in bands.size():
		var r: Rect2 = bands[bi]
		var rows: Array = []
		for k: float in zl:
			if k <= r.end.y + 1e-4 and k >= r.position.y - 1e-4: rows.append(k)
		if rows.size() < 2: continue
		var V := PackedVector3Array(); var NN := PackedVector3Array(); var I := PackedInt32Array()
		for side: float in [-1.0, 1.0]:
			var outer := r.end.x if side > 0.0 else r.position.x
			var grid: Array = []
			var ncols := 0
			for z: float in rows:
				var L: Dictionary = lipd[side][z]
				var cx := _nose_pos(side, z, L).x
				var outs := _outers(side, z, outer)
				var span := maxf(side * (outer - cx), 0.01)
				# columns: fixed distances out from the nose, plus any neighbouring band's edge on this row
				var ds: Array = []
				for d: float in RIM_D:
					if d < span - 0.3: ds.append(d)
				for o: float in outs:
					var d := side * (o - cx)
					if d > 0.3 and d < span - 0.05: ds.append(d)
				ds.sort()
				var col: Array = []
				for kk in ds.size():
					var x: float = cx + side * float(ds[kk])
					col.append(_nose_pos(side, z, L) if kk == 0 else Vector3(x, _rim_h(side, x, z, L), z))
				col.append(Vector3(outer, -0.03, z))
				grid.append(col)
				ncols = maxi(ncols, col.size())
			# pad every row to the same column count (repeat the edge) so the grid stays regular
			for col: Array in grid:
				while col.size() < ncols: col.insert(col.size() - 1, col[col.size() - 1])
				var e: Vector3 = col[col.size() - 1]
				col.append(Vector3(e.x + side * 0.8, -0.5, e.z))   # apron under the snowfield
			ncols += 1
			# normals from the height function, not the grid, so neighbouring bands shade alike
			var base := V.size()
			for ri in rows.size():
				var z: float = rows[ri]
				var Ls := [lipd[side][z], _lip(side, z - 0.15), _lip(side, z + 0.15)]
				var col: Array = grid[ri]
				for kk in ncols:
					var p: Vector3 = col[kk]
					V.append(p)
					NN.append(Vector3.UP if kk >= ncols - 2 else _rim_normal(side, p, Ls))
			for ri in rows.size() - 1:
				for kk in ncols - 1:
					var a := base + ri * ncols + kk; var b := base + (ri + 1) * ncols + kk
					_quad(I, V, NN, a, b, b + 1, a + 1, ((ri + kk) % 2) == 0)
		# aprons across z under every stretch of the band's end rows that no neighbouring band carries on
		# (beyond the rift's tips, and where neighbouring bands don't nest); the rim is flat there
		for side_z: float in [r.end.y, r.position.y]:
			var dz := 0.8 if side_z == r.end.y else -0.8
			for seg: Vector2 in _open_segments(r.position.x, r.end.x, side_z + signf(dz) * 1e-3):
				var a0 := Vector3(seg.x, -0.03, side_z); var a1 := Vector3(seg.y, -0.03, side_z)
				var base := V.size()
				V.append_array([a0, a1, a1 + Vector3(0, -0.47, dz), a0 + Vector3(0, -0.47, dz)])
				NN.append_array([Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP])
				_quad(I, V, NN, base, base + 1, base + 2, base + 3, false)
		if I.is_empty(): continue
		_lift_all(V)
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = V; arrays[Mesh.ARRAY_NORMAL] = NN; arrays[Mesh.ARRAY_INDEX] = I
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mi := MeshInstance3D.new()
		mi.name = "_Rim%d" % bi
		mi.mesh = am
		mi.material_override = rim_material
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.layers = visual_layers
		mi.set_meta("_ice", true)
		add_child(mi, false, Node.INTERNAL_MODE_FRONT)
		var coll := PackedVector3Array()   # exactly the rendered triangles
		for t in I: coll.append(V[t])
		_collider(mi, coll)


## Outer x edges, on this side, of every band that holds row z (two where bands meet), own edge first.
func _outers(side: float, z: float, own: float) -> Array:
	var out := [own]
	for r: Rect2 in bands:
		if z < r.position.y - 0.003 or z > r.end.y + 0.003: continue
		var o := r.end.x if side > 0.0 else r.position.x
		if absf(o - own) > 1e-4: out.append(o)
	return out


## Rim height at (x, z): the cornice rounds up from the nose (0.25 h) to its crest 0.3 m back, then falls
## away into low drifts, and flattens to exactly -0.03 toward every edge of the union of the bands: x edges,
## end rows no neighbouring band carries on, and the corners where neighbouring bands don't nest. It is a
## function of position only, so two bands meeting on a shared row agree along it.
func _rim_h(side: float, x: float, z: float, L: Dictionary) -> float:
	var cx := _nose_pos(side, z, L).x
	var dd := maxf(side * (x - cx), 0.0)
	var y := _rim_y(dd, L["h"], x, z)
	var de := _edge_dist(x, z)
	var f := 1.0 - smoothstep(0.0, maxf(minf(EDGE_RAMP, 0.5 * (dd + de)), 1e-3), de)
	return lerpf(y, -0.03, f)


## Normal of the rim surface at p from its height function. Ls = lip data at z, z - 0.15, z + 0.15.
func _rim_normal(side: float, p: Vector3, Ls: Array) -> Vector3:
	var e := 0.15
	var dx := (_rim_h(side, p.x + e, p.z, Ls[0]) - _rim_h(side, p.x - e, p.z, Ls[0])) / (2.0 * e)
	var dz := (_rim_h(side, p.x, p.z + e, Ls[2]) - _rim_h(side, p.x, p.z - e, Ls[1])) / (2.0 * e)
	return Vector3(-dx, 1.0, -dz).normalized()


## How far the Snowfield's ground at local (x, z) lies from this rift's nominal snow level (-0.03), in local
## y; 0 without a Snowfield. Outside its flat areas the Snowfield sinks toward the horizon (about 0.1 m at
## 150 m from its centre; since 2026-12-07 not inside flat areas), so every rim, apron and wall vertex is moved
## by this: the band edges then meet the hole edges level wherever they lie, and walls and rims, sharing the
## nose, still meet exactly.
func _lift(x: float, z: float) -> float:
	if _field == null: return 0.0
	var w := _xf * Vector3(x, 0.0, z)
	return (_inv * Vector3(w.x, _field.ground_at(w), w.z)).y + 0.03


func _lift_all(V: PackedVector3Array) -> void:
	for i in V.size():
		var p := V[i]
		V[i] = Vector3(p.x, p.y + _lift(p.x, p.z), p.z)


## Cut the union of the bands into z slabs at every band edge; each slab keeps its covered x intervals.
func _make_slabs() -> void:
	_slabs = []
	var zs: Array = []
	for r: Rect2 in bands:
		for v: float in [r.position.y, r.end.y]:
			var dup := false
			for w: float in zs:
				if absf(w - v) < 1e-4: dup = true; break
			if not dup: zs.append(v)
	zs.sort()
	for i in zs.size() - 1:
		var a: float = zs[i]; var b: float = zs[i + 1]
		_slabs.append([a, b, _covered((a + b) * 0.5)])


## Merged x intervals (Vector2(x0, x1)) of the bands that hold z strictly inside.
func _covered(z: float) -> Array:
	var iv: Array = []
	for r: Rect2 in bands:
		if z > r.position.y and z < r.end.y: iv.append(Vector2(r.position.x, r.end.x))
	iv.sort_custom(func(p, q): return p.x < q.x)
	var out: Array = []
	for v: Vector2 in iv:
		if not out.is_empty() and v.x <= (out[out.size() - 1] as Vector2).y + 1e-4:
			out[out.size() - 1] = Vector2((out[out.size() - 1] as Vector2).x, maxf((out[out.size() - 1] as Vector2).y, v.y))
		else:
			out.append(v)
	return out


## Distance from (x, z) to the nearest point outside every band (0 outside them).
func _edge_dist(x: float, z: float) -> float:
	if _slabs.is_empty(): return INF
	var best := minf(maxf(z - float(_slabs[0][0]), 0.0), maxf(float(_slabs[_slabs.size() - 1][1]) - z, 0.0))
	for sl: Array in _slabs:
		var dz := maxf(maxf(float(sl[0]) - z, z - float(sl[1])), 0.0)
		if dz >= best: continue
		var dx := 0.0
		for v: Vector2 in sl[2]:
			if x > v.x and x < v.y: dx = minf(x - v.x, v.y - x); break
		best = minf(best, sqrt(dz * dz + dx * dx))
	return best


## Parts of [x0, x1] that no band covers at z (z just beyond a band's end row).
func _open_segments(x0: float, x1: float, z: float) -> Array:
	var out: Array = []
	var cur := x0
	for v: Vector2 in _covered(z):
		if v.y <= cur or v.x >= x1: continue
		if v.x > cur + 1e-3: out.append(Vector2(cur, minf(v.x, x1)))
		cur = maxf(cur, v.y)
		if cur >= x1: break
	if cur < x1 - 1e-3: out.append(Vector2(cur, x1))
	return out


# ------------------------------------------------------------------ storm fog sync

func _process(_delta: float) -> void:
	if Engine.is_editor_hint() or not fog_sync: return
	var sm := wall_material as ShaderMaterial
	if sm == null: return
	var f := Engine.get_process_frames()
	if int(sm.get_meta("_cr_fog_frame", -1)) == f: return   # the first rift each frame does it for all
	sm.set_meta("_cr_fog_frame", f)
	var w := get_world_3d()
	var env: Environment = w.environment if w else null
	if env == null:
		sm.set_shader_parameter("cr_fog_on", false)
		return
	sm.set_shader_parameter("cr_fog_on", true)
	sm.set_shader_parameter("cr_depth_fog", env.fog_enabled)
	sm.set_shader_parameter("cr_fog_exp", env.fog_mode == Environment.FOG_MODE_EXPONENTIAL)
	sm.set_shader_parameter("cr_fog_color", env.fog_light_color)
	sm.set_shader_parameter("cr_fog_energy", env.fog_light_energy)
	sm.set_shader_parameter("cr_fog_density", env.fog_density)
	sm.set_shader_parameter("cr_fog_depth", Vector3(env.fog_depth_begin, env.fog_depth_end, env.fog_depth_curve))
	sm.set_shader_parameter("cr_fog_height", Vector2(env.fog_height, env.fog_height_density))
	sm.set_shader_parameter("cr_vfog", env.volumetric_fog_enabled)
	sm.set_shader_parameter("cr_vfog_density", env.volumetric_fog_density)
	sm.set_shader_parameter("cr_vfog_albedo", env.volumetric_fog_albedo)
	sm.set_shader_parameter("cr_vfog_emission", env.volumetric_fog_emission)
	sm.set_shader_parameter("cr_vfog_emission_energy", env.volumetric_fog_emission_energy)
	sm.set_shader_parameter("cr_vfog_length", env.volumetric_fog_length)
	sm.set_shader_parameter("cr_vfog_inject", env.volumetric_fog_ambient_inject)
	sm.set_shader_parameter("cr_ambient", env.ambient_light_color)
	sm.set_shader_parameter("cr_ambient_energy", env.ambient_light_energy)
	sm.set_shader_parameter("cr_ambient_sky", env.ambient_light_sky_contribution)
