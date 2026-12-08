class_name RockMesh
extends RefCounted
## Shared helpers for the rock kit (core/kit/rock/, docs/recipes/rock-forms.md). Not a node.
##  - Surfaces are grids: rows of points (each row the same length), smooth-shaded, wound so the
##    front face is the side `flip` says (front face normal = (c - a) x (b - a), as IceMesh).
##  - `RockMesh.Disp` is the rock displacement: broad lumps, ridged creases, vertical joints and
##    sedimentary strata (ledges with flat tops and undercut bottoms), all sampled in WORLD space, so
##    two pieces that share an end ring at the same place get the same bumps and join without a seam.
##  - Vertex COLOR carries baked darkening (crevices from the mesh's own concavity, times a per-vertex
##    `shade` the piece gives: depth inside a cave, the foot of a slot). `skin()` wraps any
##    StandardMaterial3D (world-triplanar rock) so the colour shows (vertex_color_use_as_albedo).
##  - commit() builds the MeshInstance3D (shadows double-sided) and a trimesh StaticBody3D.

var pos := PackedVector3Array()
var idx := PackedInt32Array()
var shade := PackedFloat32Array()

static var _skins := {}


## Adds a grid surface. rows: Array of PackedVector3Array, all the same length. wrap: the last column
## joins the first (a closed ring). flip: swap the facing. keep: optional Callable(r, c) -> bool, false
## drops quad (r, c) (holes). dark: optional rows of floats (1 = lit, 0 = black), same shape as rows.
## Returns the index of the grid's first vertex.
func add_grid(rows: Array, wrap := false, flip := false, keep := Callable(), dark: Array = []) -> int:
	var nr := rows.size()
	if nr < 2: return pos.size()
	var nc: int = (rows[0] as PackedVector3Array).size()
	var base := pos.size()
	for r in nr:
		var row: PackedVector3Array = rows[r]
		pos.append_array(row)
		if dark.is_empty():
			for c in nc: shade.append(1.0)
		else:
			shade.append_array(PackedFloat32Array(dark[r]))
	var cmax := nc if wrap else nc - 1
	for r in nr - 1:
		for c in cmax:
			if keep.is_valid() and not keep.call(r, c): continue
			var c1 := (c + 1) % nc
			var a := base + r * nc + c
			var b := base + (r + 1) * nc + c
			var cc := base + (r + 1) * nc + c1
			var d := base + r * nc + c1
			if flip:
				_tri(a, cc, b); _tri(a, d, cc)
			else:
				_tri(a, b, cc); _tri(a, cc, d)
	return base


func _tri(a: int, b: int, c: int) -> void:
	var n := (pos[c] - pos[a]).cross(pos[b] - pos[a])
	if n.length_squared() < 1e-12: return
	idx.append(a); idx.append(b); idx.append(c)


## Builds the mesh under `parent`: one MeshInstance3D (+ StaticBody3D with a trimesh when `collide`).
## cavity: strength of the baked crevice darkening (0 = none). lods: generate mesh LODs (big pieces
## seen from far). Returns the MeshInstance3D.
func commit(parent: Node3D, material: Material, collide := true, cavity := 1.2, lods := false, name := "Rock") -> MeshInstance3D:
	if idx.is_empty():
		var empty := MeshInstance3D.new()
		empty.name = name
		parent.add_child(empty)
		return empty
	var sh: Array = IceMesh.indexed_shading(pos, idx, cavity, 2)
	var nrm: PackedVector3Array = sh[0]
	var cav: PackedFloat32Array = sh[1]
	var col := PackedColorArray(); col.resize(pos.size())
	for i in pos.size():
		var v := clampf(shade[i] * (1.0 - 0.75 * cav[i]), 0.0, 1.0)
		col[i] = Color(v, v, v)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = pos
	arr[Mesh.ARRAY_NORMAL] = nrm
	arr[Mesh.ARRAY_COLOR] = col
	arr[Mesh.ARRAY_INDEX] = idx
	var mesh: ArrayMesh
	if lods and idx.size() > 6000:
		var im := ImporterMesh.new()
		im.add_surface(Mesh.PRIMITIVE_TRIANGLES, arr, [], {}, material)
		im.generate_lods(25.0, 60.0, [])
		mesh = im.get_mesh()
	else:
		mesh = ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		mesh.surface_set_material(0, material)
	var mi := MeshInstance3D.new()
	mi.name = name
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	parent.add_child(mi)
	if collide and idx.size() >= 3:
		var faces := PackedVector3Array(); faces.resize(idx.size())
		for i in idx.size(): faces[i] = pos[idx[i]]
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(faces)
		var body := StaticBody3D.new()
		body.name = name + "Body"
		var cs := CollisionShape3D.new()
		cs.shape = shape
		body.add_child(cs)
		mi.add_child(body)
	return mi


## The piece's material, wrapped so the baked vertex darkening shows. A StandardMaterial3D is copied
## once (shared by every piece using it) with vertex_color_use_as_albedo on; `double` also turns off
## back-face culling (lids and shafts seen from both sides). Other materials pass through unchanged
## (a ShaderMaterial should read COLOR itself).
static func skin(m: Material, double := false) -> Material:
	if m == null:
		m = load("res://assets/shared/prefabs/rock/materials/rock_grey.tres")
	if not (m is BaseMaterial3D): return m
	var key := "%d:%s" % [m.get_instance_id(), double]
	if _skins.has(key) and is_instance_valid(_skins[key]): return _skins[key]
	var s: BaseMaterial3D = m.duplicate()
	s.vertex_color_use_as_albedo = true
	if double: s.cull_mode = BaseMaterial3D.CULL_DISABLED
	_skins[key] = s
	return s


## World-space rock displacement (metres, + = out of the rock). One per piece, seeded.
class Disp:
	var lump := FastNoiseLite.new()
	var ridge := FastNoiseLite.new()
	var joint := FastNoiseLite.new()
	var warp := FastNoiseLite.new()
	## Broad swells (m) and their size (m).
	var lump_amp := 0.5
	## Ridged creases (m), size (m).
	var ridge_amp := 0.18
	## Vertical joints: cracks between blocky columns (m deep), cell size (m).
	var joint_amp := 0.0
	## Sedimentary strata: ledge depth (m) and mean bed thickness (m). 0 = none.
	var strata_amp := 0.0
	var strata_h := 1.2
	## Strata planes tilt (rise per metre along x / z).
	var dip := Vector2.ZERO

	func _init(seed_: int, lump_size := 6.0, ridge_size := 2.2, joint_size := 4.0) -> void:
		lump.seed = seed_; lump.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		lump.frequency = 1.0 / lump_size; lump.fractal_octaves = 3
		ridge.seed = seed_ + 11; ridge.noise_type = FastNoiseLite.TYPE_SIMPLEX
		ridge.fractal_type = FastNoiseLite.FRACTAL_RIDGED; ridge.frequency = 1.0 / ridge_size
		ridge.fractal_octaves = 3
		joint.seed = seed_ + 23; joint.noise_type = FastNoiseLite.TYPE_CELLULAR
		joint.frequency = 1.0 / joint_size; joint.fractal_type = FastNoiseLite.FRACTAL_NONE
		joint.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
		joint.cellular_distance_function = FastNoiseLite.DISTANCE_EUCLIDEAN
		warp.seed = seed_ + 37; warp.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		warp.frequency = 1.0 / 18.0; warp.fractal_octaves = 2

	## Displacement at world point p on a surface with world normal n. `vert` (0..1): how much the
	## surface is a wall (strata and joints act on walls, not on floors and tops).
	func at(p: Vector3, n: Vector3) -> float:
		var d := lump.get_noise_3dv(p) * lump_amp
		d += (ridge.get_noise_3dv(p) * 0.5 + 0.1) * ridge_amp
		var wall := clampf(1.0 - absf(n.y) * 1.15, 0.0, 1.0)
		if joint_amp > 0.0:
			# columns: cellular edges in plan, stretched tall
			var j := joint.get_noise_3d(p.x, p.y * 0.18, p.z)
			d -= (1.0 - smoothstep(0.0, 0.22, j + 0.08)) * joint_amp * wall
		if strata_amp > 0.0:
			d += strata(p) * wall
		return d

	## Ledge profile: each bed has a hard cap (top 30%) standing out and a softer, recessed lower part;
	## the cap's top is a flat ledge, its underside an overhang. Bed thickness varies by bed.
	func strata(p: Vector3) -> float:
		var y := p.y - p.x * dip.x - p.z * dip.y + warp.get_noise_3dv(p) * strata_h * 0.8
		var f := y / strata_h
		var k := floorf(f)
		var fr := f - k
		var cap := 0.35 + 0.65 * _h(k)
		var prev := 0.35 + 0.65 * _h(k - 1.0)
		var v := lerpf(-0.35, cap, smoothstep(0.5, 0.74, fr))
		v = lerpf(prev, v, smoothstep(0.0, 0.07, fr))
		return v * strata_amp

	static func _h(k: float) -> float:
		var x := sin(k * 12.9898 + 4.1414) * 43758.5453
		return x - floorf(x)


## Catmull-Rom resample of a polyline at about `step` metres (keeps the end points).
static func resample(pts: PackedVector3Array, step: float) -> PackedVector3Array:
	var out := PackedVector3Array()
	var n := pts.size()
	if n < 2: return pts
	for i in n - 1:
		var p0 := pts[maxi(i - 1, 0)]; var p1 := pts[i]; var p2 := pts[i + 1]; var p3 := pts[mini(i + 2, n - 1)]
		if i == 0: p0 = p1 - (p2 - p1)
		if i + 2 > n - 1: p3 = p2 + (p2 - p1)
		var k := maxi(1, int(ceil(p1.distance_to(p2) / step)))
		for j in k:
			var t := float(j) / k
			var t2 := t * t; var t3 := t2 * t
			out.append(0.5 * ((2.0 * p1) + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2 + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3))
	out.append(pts[n - 1])
	return out


## Resample an open 2D polyline to `m` points evenly by arc length.
static func even2(pts: PackedVector2Array, m: int) -> PackedVector2Array:
	var cum := PackedFloat32Array([0.0])
	for i in range(1, pts.size()): cum.append(cum[i - 1] + pts[i].distance_to(pts[i - 1]))
	var total := cum[cum.size() - 1]
	var out := PackedVector2Array()
	var j := 0
	for k in m:
		var s := total * k / (m - 1)
		while j < pts.size() - 2 and cum[j + 1] < s: j += 1
		var seg := maxf(cum[j + 1] - cum[j], 1e-6)
		out.append(pts[j].lerp(pts[j + 1], clampf((s - cum[j]) / seg, 0.0, 1.0)))
	return out


## Outward in-plane normals of an open 2D polyline (left of travel when `left`).
static func normals2(pts: PackedVector2Array, left := true) -> PackedVector2Array:
	var out := PackedVector2Array()
	var n := pts.size()
	for i in n:
		var t := pts[mini(i + 1, n - 1)] - pts[maxi(i - 1, 0)]
		var nn := Vector2(-t.y, t.x) if left else Vector2(t.y, -t.x)
		out.append(nn.normalized())
	return out
