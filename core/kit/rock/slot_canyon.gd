@tool
class_name SlotCanyon
extends Node3D
## Slot-canyon walls lining a landform trench (docs/recipes/rock-forms.md). Built at load.
## `points`: the floor centreline (local; y = floor height), smoothed through. The floor itself is the
## terrain (the trench floor, painted as a path); the walls stand on it from `sink` m below, rising
## smooth and sinuous to the rim: the gap is `width` m at the floor (times `widths[i]` per point),
## swells and pinches with height (`swell`), both walls drift sideways together as they rise
## (`drift`, so the slot winds in 3D and the sky is a thin crooked line), and they carry the smooth
## horizontal flutes of flood-carved sandstone (`flutes` m deep, every `flute_h` m).
## The rim: each wall rolls over onto the ground beside the trench (sampled from `ground`, found by
## itself: the scene's Terrain) and tucks 0.6 m under it, `rim` m out. Without a ground the walls
## stop at `height`. Cut the trench (landform `trench()`, recipe) with half width >= the widest
## half gap + 1 m, walls steep; the slot walls hide the trench walls.
## Ends: `flare_start` / `flare_end` (m) open the walls out like a canyon mouth over that length.
## Darkening: the walls darken toward the floor by sky view (`floor_shade`). Collision: trimesh.

@export var points := PackedVector3Array([Vector3(0, 0, 0), Vector3(0, 0, -30)]):
	set(v): points = v; _queue()
@export var width := 2.6:
	set(v): width = v; _queue()
@export var widths := PackedFloat32Array():
	set(v): widths = v; _queue()
## Wall height without a ground (m), and the most the walls may rise with one.
@export var height := 22.0:
	set(v): height = v; _queue()
## How much the gap opens (+) or closes (-) at mid-height and toward the top (m each side).
@export var swell := 1.5:
	set(v): swell = v; _queue()
@export var drift := 2.5:
	set(v): drift = v; _queue()
@export var flutes := 0.15:
	set(v): flutes = v; _queue()
@export var flute_h := 1.7:
	set(v): flute_h = v; _queue()
@export var roughness := 1.0:
	set(v): roughness = v; _queue()
## Blocky jointing (vertical cracks between columns, m deep) and sandstone beds (ledge depth, m;
## bed thickness `strata_h`). Flood-smoothed slots (Antelope): joints 0, strata 0, flutes 0.3.
## Jointed red-rock canyons: joints 0.6, strata 0.3, flutes 0.1.
@export var joints := 0.5:
	set(v): joints = v; _queue()
@export var strata := 0.25:
	set(v): strata = v; _queue()
@export var strata_h := 1.4:
	set(v): strata_h = v; _queue()
@export var rim := 3.0:
	set(v): rim = v; _queue()
@export var flare_start := 0.0:
	set(v): flare_start = v; _queue()
@export var flare_end := 0.0:
	set(v): flare_end = v; _queue()
## At both ends the walls swing this far (m) out sideways and back into the rock: a face round the
## slot's opening that hides the trench's cut ends. 0 = walls just stop (joined to a RockTunnel's
## mouth face, as in the showroom's top end, there is no gap either way).
@export var end_returns := 7.0:
	set(v): end_returns = v; _queue()
@export var sink := 0.6:
	set(v): sink = v; _queue()
@export_range(0.0, 1.0) var floor_shade := 0.45:
	set(v): floor_shade = v; _queue()
@export var ground: NodePath:
	set(v): ground = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
## Station spacing along the slot and point spacing up the walls (m).
@export var cell := 0.6:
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


func _ground() -> Node:
	if not ground.is_empty(): return get_node_or_null(ground)
	if not is_inside_tree(): return null
	return get_tree().get_first_node_in_group("snowfield")


func _gy(g: Node, p: Vector3, fallback: float) -> float:
	if g == null or not g.has_method("height_at"): return fallback
	var w := global_transform * p
	var gl: Vector3 = (g as Node3D).to_local(w)
	var hy: float = g.height_at(gl.x, gl.z)
	return (global_transform.affine_inverse() * (g as Node3D).to_global(Vector3(gl.x, hy, gl.z))).y


func _rebuild() -> void:
	_queued = false
	for n in _built:
		if is_instance_valid(n): n.queue_free()
	_built.clear()
	if points.size() < 2: return
	var xf := global_transform if is_inside_tree() else Transform3D.IDENTITY
	var g := _ground()
	var d := RockMesh.Disp.new(seed, 7.0, 2.4, 4.0)
	d.lump_amp = 0.5 * roughness
	d.ridge_amp = 0.15 * roughness
	d.joint_amp = joints
	d.strata_amp = strata
	d.strata_h = strata_h
	var nz := FastNoiseLite.new()
	nz.seed = seed + 3; nz.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	nz.frequency = 1.0; nz.fractal_octaves = 2
	var sp := RockMesh.resample(points, cell)
	var cum := PackedFloat32Array([0.0])
	for i in range(1, sp.size()): cum.append(cum[i - 1] + sp[i].distance_to(sp[i - 1]))
	var total := cum[cum.size() - 1]
	var pd := PackedFloat32Array([0.0])
	for i in range(1, points.size()): pd.append(pd[i - 1] + points[i].distance_to(points[i - 1]))
	var ks := total / maxf(pd[pd.size() - 1], 0.001)
	var walls := [[], []]; var darks := [[], []]
	var nh := int(ceil((height + sink + 4.0) / cell))   # points up each wall (+ the rim)
	for i in sp.size():
		var c := sp[i]
		var t := sp[mini(i + 1, sp.size() - 1)] - sp[maxi(i - 1, 0)]
		t.y = 0.0; t = t.normalized() if t.length_squared() > 1e-8 else Vector3.FORWARD
		var right := t.cross(Vector3.UP)
		var s := cum[i]
		var w := width * _wmul(s / ks, pd) * 0.5
		var fl := 0.0
		if flare_start > 0.0: fl += (1.0 - smoothstep(0.0, flare_start, s)) * flare_start * 0.6
		if flare_end > 0.0: fl += (1.0 - smoothstep(0.0, flare_end, total - s)) * flare_end * 0.6
		for side: int in [1, -1]:
			# the rim height: ground beside the trench, else `height`
			var out_u := w + swell + drift + 3.0 + rim
			var gy := _gy(g, c + right * (out_u * side), c.y + height)
			var top := clampf(gy - c.y, 2.0, height + 12.0)
			var prof := PackedVector2Array()   # (u outward from the centreline, y above the floor)
			var nrm := PackedVector2Array()
			var m := maxi(8, int(ceil((top + sink) / cell)))
			for j in m + 1:
				var y := lerpf(-sink, top, float(j) / m)
				var yt := clampf(y / maxf(top, 0.1), 0.0, 1.0)
				var u := w
				u += swell * sin(yt * PI * 1.2 + nz.get_noise_2d(s * 0.03, side * 7.0) * 2.0) * smoothstep(0.0, 3.0, y)
				u += drift * nz.get_noise_2d(s * 0.025 + 31.0, y * 0.06) * side * smoothstep(0.0, 4.0, y)
				u += flutes * sin(TAU * y / flute_h + nz.get_noise_2d(s * 0.08, y * 0.15) * 3.0 + s * 0.05) * smoothstep(0.3, 1.5, y)
				u += fl
				# keep the walking band (floor to 2.4 m) at least the floor width
				u = maxf(u, lerpf(w, 0.55, smoothstep(2.0, 3.5, y)))
				prof.append(Vector2(u, y))
			# roll over onto the rim and tuck under the ground
			var lu := prof[prof.size() - 1].x
			for j in range(1, 5):
				var f := float(j) / 4.0
				var uu := lu + 0.5 + (rim + 0.5) * f
				var yy := top + 0.45 * sin(f * PI * 0.8)
				var gyy := _gy(g, c + right * (uu * side), c.y + top) - c.y
				prof.append(Vector2(uu, maxf(yy, gyy + 0.15) if j < 4 else gyy - 0.6))
			var ev := RockMesh.even2(prof, nh)
			var nn := RockMesh.normals2(ev, true)   # +u side of travel up the wall: into the rock? see below
			var row := PackedVector3Array(); var drow := PackedFloat32Array()
			for j in nh:
				var q := ev[j]
				# outward normal (into the rock) in section coordinates: (1, 0) on a vertical wall
				var on := Vector2(-nn[j].x, -nn[j].y) if nn[j].x < 0.0 else nn[j]
				var p := c + right * (q.x * side) + Vector3.UP * q.y
				var n3 := (right * (on.x * side) + Vector3.UP * on.y).normalized()
				var dd := d.at(xf * p, (xf.basis * n3).normalized()) * smoothstep(0.0, 1.0, q.y)
				if q.y < 3.0: dd = maxf(dd, -0.08 - 0.3 * smoothstep(2.2, 3.0, q.y))
				p += n3 * dd
				row.append(p)
				# sky view from the slot: narrow and deep = dark
				var depth := maxf(top - q.y, 0.0)
				var view := clampf((w * 2.0 + 1.0) / maxf(depth, 0.1), 0.0, 1.0)
				drow.append(lerpf(floor_shade, 1.0, pow(view, 0.6)))
			var si := 0 if side == 1 else 1
			walls[si].append(row); darks[si].append(drow)
	# returns: at each open end the walls swing out sideways and back into the rock round the
	# opening (a cliff face round the slot's mouth), hiding the trench's cut ends
	if end_returns > 0.0:
		for si in 2:
			var side := 1.0 if si == 0 else -1.0
			for end in [0, 1]:
				var k := 0 if end == 0 else sp.size() - 1
				var t := sp[mini(k + 1, sp.size() - 1)] - sp[maxi(k - 1, 0)]
				t.y = 0.0; t = t.normalized()
				var right := t.cross(Vector3.UP)
				var back := t if end == 0 else -t
				var base: PackedVector3Array = walls[si][k]
				var bd: PackedFloat32Array = darks[si][k]
				for j in range(1, 4):
					var f := float(j) / 3.0
					var row := PackedVector3Array()
					for q in base:
						var pp: Vector3 = q + right * (side * end_returns * f) + back * (end_returns * 0.4 * f * f)
						row.append(pp + Vector3.UP * d.lump.get_noise_3dv(xf * pp) * 0.4)
					if end == 0:
						walls[si].insert(0, row); darks[si].insert(0, bd)
					else:
						walls[si].append(row); darks[si].append(bd)
	var rm := RockMesh.new()
	rm.add_grid(walls[0], false, false, Callable(), darks[0])
	rm.add_grid(walls[1], false, true, Callable(), darks[1])
	var mi := rm.commit(self, RockMesh.skin(material), true, 1.1, true, "Walls")
	_built.append(mi)
	mi.set_meta("footstep", footstep)
	for ch in mi.get_children(): ch.set_meta("footstep", footstep)


func _wmul(dd: float, pd: PackedFloat32Array) -> float:
	if widths.is_empty(): return 1.0
	for i in pd.size() - 1:
		if dd <= pd[i + 1] or i == pd.size() - 2:
			var a := widths[i] if i < widths.size() else 1.0
			var b := widths[i + 1] if i + 1 < widths.size() else 1.0
			return lerpf(a, b, smoothstep(0.0, 1.0, clampf((dd - pd[i]) / maxf(pd[i + 1] - pd[i], 0.001), 0.0, 1.0)))
	return 1.0
