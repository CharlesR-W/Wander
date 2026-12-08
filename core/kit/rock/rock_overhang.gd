@tool
class_name RockOverhang
extends Node3D
## Overhang / ledge: a rock shelf jutting from a cliff foot or a slope (docs/recipes/rock-forms.md).
## Built at load. Origin = the foot of the face at ground level, centre of its `width` (along X); the
## face looks toward -Z (like cliff_face_a/b), the rock runs back toward +Z and is meant to sit
## against a terrain slope or cliff that hides its back.
## Section (in Z-Y): a recess `undercut` m deep under a brow at `under_h` (head room: keep >= 2.3 to
## shelter under it), the shelf sticking out `overhang` m beyond the face, `shelf` m thick, its top
## at under_h + shelf (walkable when `walk_top`: flattened, keep it <= 15% across), then the wall
## rising `wall_above` m behind the shelf and rolling back `back` m into the slope. The ends curl back
## into the slope over `end_taper` m, so the piece doesn't end in a cut. Beds (`strata`) and joints
## follow the world. Collision: trimesh.

@export var width := 14.0:
	set(v): width = v; _queue()
@export var under_h := 2.8:
	set(v): under_h = v; _queue()
@export var undercut := 2.2:
	set(v): undercut = v; _queue()
@export var overhang := 2.5:
	set(v): overhang = v; _queue()
@export var shelf := 1.6:
	set(v): shelf = v; _queue()
@export var wall_above := 5.0:
	set(v): wall_above = v; _queue()
@export var back := 6.0:
	set(v): back = v; _queue()
@export var end_taper := 3.5:
	set(v): end_taper = v; _queue()
## Plan curve: the face bows out (+) or in (-) at its middle (m).
@export var bow := 1.0:
	set(v): bow = v; _queue()
@export var walk_top := true:
	set(v): walk_top = v; _queue()
@export var strata := 0.3:
	set(v): strata = v; _queue()
@export var strata_h := 0.9:
	set(v): strata_h = v; _queue()
@export var joints := 0.25:
	set(v): joints = v; _queue()
@export var roughness := 1.0:
	set(v): roughness = v; _queue()
@export var sink := 1.0:
	set(v): sink = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
@export var cell := 0.4:
	set(v): cell = v; _queue()
@export var footstep := "stone":
	set(v): footstep = v; set_meta("footstep", v)

var _queued := false
var _built: Array[Node] = []


func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild.call_deferred()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


## Height of the shelf top above the origin (for placing things on it).
func shelf_top() -> float:
	return under_h + shelf


func _rebuild() -> void:
	_queued = false
	for n in _built:
		if is_instance_valid(n): n.queue_free()
	_built.clear()
	var xf := global_transform if is_inside_tree() else Transform3D.IDENTITY
	var d := RockMesh.Disp.new(seed, 3.5, 1.4, 2.2)
	d.lump_amp = 0.3 * roughness
	d.ridge_amp = 0.14 * roughness
	d.joint_amp = joints * roughness
	d.strata_amp = strata * roughness
	d.strata_h = strata_h
	var top := under_h + shelf
	var nz := FastNoiseLite.new()
	nz.seed = seed + 11; nz.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	nz.frequency = 1.0 / 7.0; nz.fractal_octaves = 2
	var ncol := 0
	var nrow := maxi(8, int(width / cell))
	var rows: Array = []; var dark: Array = []
	for r in nrow + 1:
		var x := lerpf(-width * 0.5, width * 0.5, float(r) / nrow)
		var e := clampf((width * 0.5 - absf(x)) / maxf(end_taper, 0.1), 0.0, 1.0)
		var et := smoothstep(0.0, 1.0, e)
		var bz := -bow * (1.0 - pow(x / (width * 0.5), 2.0))
		# the shelf's reach and thickness wander along the face, so it is a ragged ledge, not a log
		var oh := overhang * clampf(1.0 + nz.get_noise_1d(x) * 0.9, 0.35, 1.5)
		var sh := shelf * clampf(1.0 + nz.get_noise_1d(x + 40.0) * 0.6, 0.5, 1.4)
		var prof := _section(top, oh, sh, ncol)
		if ncol == 0:
			ncol = prof.size()
		var pn := RockMesh.normals2(prof, true)   # travel: down-in, out, up: left of travel = out of the rock (-z side)
		var row := PackedVector3Array(); var drow := PackedFloat32Array()
		for k in ncol:
			var q := prof[k]
			# ends: the section shrinks back into the slope (toward z = back, y kept) and down a little
			# the shelf and recess fold back into the face plane over end_taper; the whole piece only
			# turns into the slope over the last 1.5 m
			var face_z := 1.0 + bz
			var zq := q.x + bz
			var z := lerpf(maxf(zq, face_z) if zq < face_z else minf(zq, face_z + 0.5) if q.y < top + 0.3 else zq, zq, et)
			var e2 := smoothstep(0.0, 1.0, clampf((width * 0.5 - absf(x)) / 1.5, 0.0, 1.0))
			z = lerpf(back + 0.5, z, e2)
			var y := q.y
			var p := Vector3(x, y, z)
			var n := Vector3(0, pn[k].y, pn[k].x).normalized()
			var flat := 1.0
			if walk_top and q.y > top - 0.15 and q.y < top + 0.15 and q.x < 0.5 and q.x > -oh * 0.85:
				flat = 0.15
			p += n * d.at(xf * p, (xf.basis * n).normalized()) * flat * maxf(et, 0.6)
			row.append(p)
			# the recess is in shadow from the sky
			var rec := clampf((q.x) / maxf(undercut, 0.1), 0.0, 1.0) * (1.0 - smoothstep(under_h - 0.3, under_h + 0.3, q.y))
			drow.append(lerpf(1.0, 0.55, rec * et))
		rows.append(row); dark.append(drow)
	var rm := RockMesh.new()
	rm.add_grid(rows, false, false, Callable(), dark)
	var mi := rm.commit(self, RockMesh.skin(material), true, 1.2, false, "Overhang")
	_built.append(mi)
	mi.set_meta("footstep", footstep)
	for c in mi.get_children(): c.set_meta("footstep", footstep)


## The section (z: + = back into the rock, y) for a shelf reaching `oh` m out, `sh` m thick: hard-edged
## (short Catmull-Rom spans only round the corners a little), resampled to n points (n = 0: by `cell`).
func _section(top: float, oh: float, sh: float, n: int) -> PackedVector2Array:
	var lip := maxf(top - sh, under_h - 0.2)   # keep the head room under the brow
	var sec := PackedVector2Array()
	sec.append(Vector2(undercut + 1.0, -sink))
	sec.append(Vector2(undercut * 0.8, -sink * 0.3))
	sec.append(Vector2(undercut, under_h * 0.35))
	sec.append(Vector2(undercut * 0.75, under_h * 0.8))
	sec.append(Vector2(undercut * 0.2, lip - 0.15))
	# flat soffit out to a hard front edge, then a near-vertical front face
	sec.append(Vector2(-oh * 0.5, lip))
	sec.append(Vector2(-oh * 0.97, lip + 0.04))
	sec.append(Vector2(-oh, lip + 0.12))
	sec.append(Vector2(-oh * 1.04, top - 0.15))
	sec.append(Vector2(-oh * 0.98, top - 0.02))
	sec.append(Vector2(-oh * 0.5, top))
	sec.append(Vector2(0.4, top + 0.02))
	if wall_above > 0.3:
		sec.append(Vector2(0.9, top + 0.3))
		sec.append(Vector2(1.2, top + wall_above * 0.6))
		sec.append(Vector2(2.0, top + wall_above))
		sec.append(Vector2(back, top + wall_above + 0.4))
		sec.append(Vector2(back + 1.0, top + wall_above - 1.5))
	else:
		sec.append(Vector2(back, top + 0.2))
		sec.append(Vector2(back + 1.0, top - 1.5))
	var dense := PackedVector2Array()
	for i in sec.size() - 1:   # Catmull-Rom through the section points
		var p0 := sec[maxi(i - 1, 0)]; var p1 := sec[i]; var p2 := sec[i + 1]; var p3 := sec[mini(i + 2, sec.size() - 1)]
		for j in 6:
			var t := j / 6.0
			var t2 := t * t; var t3 := t2 * t
			dense.append(0.5 * ((2.0 * p1) + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2 + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3))
	dense.append(sec[sec.size() - 1])
	if n == 0:
		var length := 0.0
		for i in range(1, dense.size()): length += dense[i].distance_to(dense[i - 1])
		n = maxi(24, int(length / cell))
	return RockMesh.even2(dense, n)
