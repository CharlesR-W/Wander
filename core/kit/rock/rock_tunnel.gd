@tool
class_name RockTunnel
extends Node3D
## Walkable cave / tunnel through rock (docs/recipes/rock-forms.md). Built at load from its parameters
## (like Room); nothing generated is saved in the .tscn.
## `points`: the floor centreline (local; y = floor height, keep grades under ~35%), smoothed through
## (Catmull-Rom). Each cross-section is a vertical arch over a flat floor: `width` at mid-height,
## `height` floor to crown, times `sizes[i]` (w, h multipliers per point, optional) — a point with
## sizes (3, 2.2) is a chamber.
## Ends: `mouth_start` / `mouth_end` give a rock face round the opening (lofted from the opening out to
## the lid's edge, so it closes the end of a landform trench) and a floor apron 3 m out, falling
## 0.25 m; `cap_start` / `cap_end` close a dead end; neither = a bare open end to join another
## RockTunnel. Joining: put the next tunnel's first point on this one's last, both ends on a straight
## run 4 m long in the same direction: the displacement is sampled in world space, so the two end
## rings are the same and there is no seam.
## Through a hillside (the terrain is a heightfield and can't hold a hole): the landform cuts a trench
## along the route (floor 0.3 m under the tunnel floor, walls steep, top narrower than `lid_width`),
## and the `lid` roofs it over: a rock cover from lip to lip at each section, never below the
## terrain (`ground`, found by itself: the scene's Terrain), arching over the tunnel by
## `lid_thickness`, edges tucked 0.6 m under the ground. See the recipe's cut_tunnel().
## `skylights`: Vector3(x, z, radius) in local space: the roof is drawn up into a funnel chimney that
## opens through the lid, with a soft daylight spot under it (and a faint shaft when `shaft`).
## Darkness: ReflectionProbes (interior, ambient override `inside_ambient`) along the tunnel replace
## the sky's ambient, fading in over `mouth_fade` m from each daylight opening; vertex darkening
## (crevices, and depth from daylight) does the rest. Lights you add inside (lanterns) are unaffected.
## Collision: trimesh of floor, arch and lid. Footsteps: `footstep`.

@export var points := PackedVector3Array([Vector3(0, 0, 0), Vector3(0, 0, -20)]):
	set(v): points = v; _queue()
@export var width := 3.6:
	set(v): width = v; _queue()
@export var height := 3.2:
	set(v): height = v; _queue()
## Per point (w, h) multipliers; missing entries are (1, 1).
@export var sizes := PackedVector2Array():
	set(v): sizes = v; _queue()
@export var mouth_start := true:
	set(v): mouth_start = v; _queue()
@export var mouth_end := true:
	set(v): mouth_end = v; _queue()
@export var cap_start := false:
	set(v): cap_start = v; _queue()
@export var cap_end := false:
	set(v): cap_end = v; _queue()
## Opening flare: the last `mouth_length` m before a mouth widen by `mouth_flare`.
@export var mouth_flare := 0.35:
	set(v): mouth_flare = v; _queue()
@export var mouth_length := 6.0:
	set(v): mouth_length = v; _queue()
## Rock face round a mouth: how far it bulges out of the hill at its middle (m).
@export var mouth_brow := 0.8:
	set(v): mouth_brow = v; _queue()
## A worked mouth: the first 4 m are dressed smooth to a round-headed opening with upright jambs
## (cut by someone, long ago) instead of broken rock.
@export var mouth_dressed := false:
	set(v): mouth_dressed = v; _queue()
## Vertex darkening of the outside surfaces (lid, faces), to sit with the terrain's own rock.
@export_range(0.3, 1.0) var outside_shade := 0.68:
	set(v): outside_shade = v; _queue()
## The face leans back into the hill: the lid's edge is this far in from the opening (m).
@export var mouth_lean := 3.0:
	set(v): mouth_lean = v; _queue()
@export var skylights := PackedVector3Array():
	set(v): skylights = v; _queue()
@export var lid := true:
	set(v): lid = v; _queue()
@export var lid_width := 16.0:
	set(v): lid_width = v; _queue()
@export var lid_thickness := 1.4:
	set(v): lid_thickness = v; _queue()
## Terrain to sample for the lid (empty = the scene's first Snowfield/Terrain, if any).
@export var ground: NodePath:
	set(v): ground = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
## Floor (default: `material`).
@export var floor_material: Material:
	set(v): floor_material = v; _queue()
## Lid (default: `material`).
@export var lid_material: Material:
	set(v): lid_material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
## Scales all wall relief (lumps, creases, strata).
@export var roughness := 1.0:
	set(v): roughness = v; _queue()
## Sedimentary ledges on the walls (m deep); bed thickness `strata_h`.
@export var strata := 0.0:
	set(v): strata = v; _queue()
@export var strata_h := 0.9:
	set(v): strata_h = v; _queue()
## Distance (m) from each end to daylight beyond it, for the darkening (0 = open to the sky at that
## end, < 0 = none; a mouth is always 0). Set these on joined pieces.
@export var daylight_start := -1.0:
	set(v): daylight_start = v; _queue()
@export var daylight_end := -1.0:
	set(v): daylight_end = v; _queue()
@export_group("Light")
## Ambient inside (replaces the sky's): colour and energy.
@export var inside_ambient := Color(0.62, 0.6, 0.56):
	set(v): inside_ambient = v; _queue()
@export_range(0.0, 1.0) var inside_energy := 0.1:
	set(v): inside_energy = v; _queue()
## Metres over which the sky's ambient fades out going in from a daylight opening.
@export var mouth_fade := 7.0:
	set(v): mouth_fade = v; _queue()
## Vertex darkening at depth (0..1, 1 = none) and the distance (m) over which it comes in.
@export_range(0.0, 1.0) var depth_shade := 0.7:
	set(v): depth_shade = v; _queue()
@export var depth_fade := 14.0:
	set(v): depth_fade = v; _queue()
## Probes off = the sky's ambient everywhere (only the vertex darkening).
@export var probes := true:
	set(v): probes = v; _queue()
## Skylight: soft sky-coloured spot under each opening, its energy (0 = none), and a faint shaft prism.
@export var skylight_color := Color(0.82, 0.86, 0.92):
	set(v): skylight_color = v; _queue()
@export var skylight_energy := 10.0:
	set(v): skylight_energy = v; _queue()
@export var shaft := 0.0:
	set(v): shaft = v; _queue()
@export_group("")
@export var footstep := "stone":
	set(v): footstep = v; set_meta("footstep", v)

const STEP := 0.5      # station spacing along the centreline (m)
const M := 44          # points round the arch
const F := 9           # points across the floor
const K := 28          # points across the lid
const FOOT := 0.3      # arch feet this far under the floor
## Render layer of the outside surfaces (lid, mouth faces): the darkness probes skip it (layer 20).
const OUTSIDE_LAYER := 1 << 19

var _queued := false
var _built: Array[Node] = []
var _disp: RockMesh.Disp


func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild.call_deferred()   # after the Terrain has loaded its map


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _ground() -> Node:
	if not ground.is_empty():
		return get_node_or_null(ground)
	if not is_inside_tree(): return null
	return get_tree().get_first_node_in_group("snowfield")


## Ground height in this node's local y at local (x, z); -FOOT (the trench floor) without a ground.
func _gy(g: Node, p: Vector3) -> float:
	if g == null or not g.has_method("height_at"): return p.y - FOOT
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
	_disp = RockMesh.Disp.new(seed, 5.0, 1.8, 3.0)
	_disp.lump_amp = 0.42 * roughness
	_disp.ridge_amp = 0.16 * roughness
	_disp.strata_amp = strata * roughness
	_disp.strata_h = strata_h
	var g := _ground()
	var xf := global_transform if is_inside_tree() else Transform3D.IDENTITY
	var basis_w := xf.basis

	# --- stations along the centreline -----------------------------------------------------------
	var sp := RockMesh.resample(points, STEP)
	# size multiplier per original point at its arc distance (approx: along the resampled line)
	var pd := PackedFloat32Array([0.0])
	for i in range(1, points.size()): pd.append(pd[i - 1] + points[i].distance_to(points[i - 1]))
	var cum := PackedFloat32Array([0.0])
	for i in range(1, sp.size()): cum.append(cum[i - 1] + sp[i].distance_to(sp[i - 1]))
	var scale_k := cum[cum.size() - 1] / maxf(pd[pd.size() - 1], 0.001)
	var total := cum[cum.size() - 1]
	var cen := PackedVector3Array(); var tan := PackedVector3Array()
	var ws := PackedFloat32Array(); var hs := PackedFloat32Array()
	var ext := PackedFloat32Array()   # >0: cap stations (fraction closed)
	var dist := PackedFloat32Array()  # arc distance from the start
	var n0 := sp.size()
	for i in n0:
		var t := (sp[mini(i + 1, n0 - 1)] - sp[maxi(i - 1, 0)])
		t.y = 0.0
		t = t.normalized() if t.length_squared() > 1e-8 else Vector3.FORWARD
		var s := _size_at(cum[i] / scale_k, pd)
		var fl := 1.0
		if mouth_start: fl += mouth_flare * (1.0 - smoothstep(0.0, mouth_length, cum[i]))
		if mouth_end: fl += mouth_flare * (1.0 - smoothstep(0.0, mouth_length, total - cum[i]))
		cen.append(sp[i]); tan.append(t)
		ws.append(width * s.x * fl); hs.append(height * s.y * lerpf(1.0, fl, 0.7))
		ext.append(0.0); dist.append(cum[i])
	# dead ends: a few more stations closing the section like a dome
	var cap_n := 6
	if cap_end:
		for j in range(1, cap_n + 1):
			var f := float(j) / cap_n
			cen.append(cen[n0 - 1] + tan[n0 - 1] * (f * 2.4)); tan.append(tan[n0 - 1])
			ws.append(ws[n0 - 1]); hs.append(hs[n0 - 1]); ext.append(f); dist.append(total + f * 2.4)
	if cap_start:
		for j in range(1, cap_n + 1):
			var f := float(j) / cap_n
			cen.insert(0, cen[0] - tan[0] * (STEP * 0.0 + 2.4 / cap_n)); tan.insert(0, tan[0])
			ws.insert(0, ws[0]); hs.insert(0, hs[0]); ext.insert(0, f); dist.insert(0, -f * 2.4)
	var ns := cen.size()

	# daylight distances for the darkening: from each daylight end and each skylight
	var day_s := 0.0 if mouth_start else daylight_start
	var day_e := 0.0 if mouth_end else daylight_end

	# --- arch sections ---------------------------------------------------------------------------
	var arch_rows: Array = []; var arch_dark: Array = []
	var floor_rows: Array = []; var floor_dark: Array = []
	var lift_rows: Array = []   # per arch vertex: lifted into a skylight chimney (0..1)
	var lid_tops := _lid_profiles(g, cen, tan, ws, hs, ext, dist, dist[ns - 1])
	var sky_tops := PackedFloat32Array()
	for sl in skylights: sky_tops.append(_lid_y_near(lid_tops, sl))
	for i in ns:
		var c := cen[i]; var t := tan[i]
		var right := t.cross(Vector3.UP)
		var close := ext[i]
		var sw := ws[i] * sqrt(maxf(1.0 - close * close, 0.0))
		var sh := hs[i] * (1.0 - 0.75 * close * close)
		var dress := _mouthness(dist[i], total) if mouth_dressed else 0.0
		var prof := _arch_profile(maxf(sw, 0.05), maxf(sh, 0.05), dress)
		var pn := RockMesh.normals2(prof, false)
		var row := PackedVector3Array(); var drow := PackedFloat32Array(); var lrow := PackedFloat32Array()
		var dk := _shade_at(dist[i], c, day_s, day_e, total)
		for k in M:
			var q := prof[k]
			var p := c + right * q.x + Vector3.UP * q.y
			var n := (right * pn[k].x + Vector3.UP * pn[k].y).normalized()
			var wgt := smoothstep(-0.1, 1.1, q.y) * ((1.0 - 0.95 * dress) if mouth_dressed else (1.0 + 1.2 * _mouthness(dist[i], total)))
			var d := _disp.at(xf * p, (basis_w * n).normalized()) * wgt
			d = maxf(d, -0.4)   # keep head room
			p += n * d * (1.0 - close)
			# skylight chimneys
			var lift := 0.0
			for si in skylights.size():
				var sl := skylights[si]
				var hd := Vector2(p.x - sl.x, p.z - sl.y).length()
				var f := (1.0 - smoothstep(sl.z * 0.9, sl.z * 2.2, hd)) * smoothstep(sh * 0.5, sh * 0.85, q.y)
				if f > 0.0:
					p.y = lerpf(p.y, sky_tops[si] + 0.4, pow(f, 1.5))
					lift = maxf(lift, f)
			row.append(p); drow.append(dk); lrow.append(lift)
		arch_rows.append(row); arch_dark.append(drow); lift_rows.append(lrow)
		# floor strip
		var frow := PackedVector3Array(); var fdrow := PackedFloat32Array()
		var fw := _foot_x(sw, sh) + 0.45
		for k in F:
			var u := lerpf(-fw, fw, float(k) / (F - 1))
			var p := c + right * u
			p.y += _disp.lump.get_noise_3dv((xf * p) * 3.0) * 0.05 * roughness
			frow.append(p); fdrow.append(dk)
		floor_rows.append(frow); floor_dark.append(fdrow)

	# aprons: the floor runs on out of each mouth, falling 0.25 m
	for end in [0, 1]:
		var mouth: bool = mouth_start if end == 0 else mouth_end
		if not mouth: continue
		var i := 0 if end == 0 else ns - 1
		var o := -tan[i] if end == 0 else tan[i]
		var right := tan[i].cross(Vector3.UP)
		var fw := _foot_x(ws[i], hs[i]) + 0.45
		var extra: Array = []; var extra_d: Array = []
		for j in range(1, 5):
			var a := j * 0.5
			var frow := PackedVector3Array(); var fdrow := PackedFloat32Array()
			for k in F:
				var u := lerpf(-fw, fw, float(k) / (F - 1)) * (1.0 + 0.12 * a)
				var p := cen[i] + o * a + right * u
				p.y -= 0.55 * smoothstep(0.0, 2.0, a) + 0.1 * smoothstep(0.6, 1.0, absf(float(k) / (F - 1) * 2.0 - 1.0)) * a / 3.0
				frow.append(p); fdrow.append(1.0)
			extra.append(frow); extra_d.append(fdrow)
		if end == 0:
			extra.reverse(); extra_d.reverse()
			floor_rows = extra + floor_rows; floor_dark = extra_d + floor_dark
		else:
			floor_rows = floor_rows + extra; floor_dark = floor_dark + extra_d

	# --- build -----------------------------------------------------------------------------------
	var lifts := lift_rows
	var rm := RockMesh.new()
	rm.add_grid(arch_rows, false, false, func(r: int, k: int) -> bool:
		return not (lifts[r][k] > 0.97 and lifts[r + 1][k] > 0.97 and lifts[r][k + 1] > 0.97 and lifts[r + 1][k + 1] > 0.97), arch_dark)
	var mi := rm.commit(self, RockMesh.skin(material), true, 1.4, false, "Arch")
	_own(mi)
	# mouth faces: loft from the end ring out to the lid's edge (outside: on OUTSIDE_LAYER, which the
	# darkness probes leave alone)
	# the face leans back into the hill: the lid starts `mouth_lean` m in from a mouth
	var i_s := 0; var i_e := ns - 1
	if mouth_start:
		while i_s < ns - 2 and dist[i_s] - dist[0] < mouth_lean: i_s += 1
	if mouth_end:
		while i_e > i_s + 1 and dist[ns - 1] - dist[i_e] < mouth_lean: i_e -= 1
	var fcm := RockMesh.new()
	for end in [0, 1]:
		var mouth: bool = mouth_start if end == 0 else mouth_end
		if not mouth: continue
		var i := 0 if end == 0 else ns - 1
		var j := i_s if end == 0 else i_e
		var face := _mouth_face(g, arch_rows[i], cen[i], cen[j], tan[j], lid_tops[j] if lid else PackedVector3Array(), end == 0, xf)
		var fd: Array = []
		for row in face:
			var dr := PackedFloat32Array(); dr.resize((row as PackedVector3Array).size()); dr.fill(outside_shade)
			fd.append(dr)
		fcm.add_grid(face, false, end == 0, Callable(), fd)
	if not fcm.idx.is_empty():
		var fmi := fcm.commit(self, RockMesh.skin(material), true, 1.4, false, "Face")
		fmi.layers = OUTSIDE_LAYER
		_own(fmi)
	var fm := RockMesh.new()
	fm.add_grid(floor_rows, false, false, Callable(), floor_dark)
	_own(fm.commit(self, RockMesh.skin(floor_material if floor_material else material), true, 0.6, false, "Floor"))
	if lid:
		var lm := RockMesh.new()
		var lr: Array = lid_tops.slice(i_s, i_e + 1)
		var holes := skylights
		var ld: Array = []
		for row in lr:
			var dr := PackedFloat32Array(); dr.resize(K); dr.fill(outside_shade)
			ld.append(dr)
		lm.add_grid(lr, false, false, func(r: int, k: int) -> bool:
			var m: Vector3 = (lr[r][k] + lr[r + 1][k + 1]) * 0.5
			for sl in holes:
				if Vector2(m.x - sl.x, m.z - sl.y).length() < sl.z * 0.8: return false
			return true, ld)
		var lmi := lm.commit(self, RockMesh.skin(lid_material if lid_material else material), true, 1.0, true, "Lid")
		lmi.layers = OUTSIDE_LAYER
		_own(lmi)
	_light(cen, tan, ws, hs, ns, total, lid_tops)


func _own(n: Node) -> void:
	_built.append(n)
	n.set_meta("footstep", footstep)
	for c in n.get_children():
		c.set_meta("footstep", footstep)


func _size_at(d: float, pd: PackedFloat32Array) -> Vector2:
	if sizes.is_empty(): return Vector2.ONE
	var n := pd.size()
	for i in n - 1:
		if d <= pd[i + 1] or i == n - 2:
			var a := sizes[i] if i < sizes.size() else Vector2.ONE
			var b := sizes[i + 1] if i + 1 < sizes.size() else Vector2.ONE
			var t := clampf((d - pd[i]) / maxf(pd[i + 1] - pd[i], 0.001), 0.0, 1.0)
			return a.lerp(b, smoothstep(0.0, 1.0, t))
	return Vector2.ONE


## Arch section: x right, y up; from the right foot (under the floor) over the crown to the left foot.
func _arch_profile(w: float, h: float, dress := 0.0) -> PackedVector2Array:
	var yc := h * lerpf(0.4, 0.55, dress)
	var a := w * 0.5
	var bu := h - yc
	var nl := lerpf(3.0, 12.0, dress); var nu := lerpf(2.4, 2.0, dress)
	var xf := 0.62
	var phf := acos(pow(xf, nl / 2.0))
	var bl := (yc + FOOT) / pow(sin(phf), 2.0 / nl)
	var dense := PackedVector2Array()
	var N := 24
	for j in N + 1:   # right lower, foot -> side
		var ph := phf * (1.0 - float(j) / N)
		dense.append(Vector2(a * pow(cos(ph), 2.0 / nl), yc - bl * pow(sin(ph), 2.0 / nl)))
	for j in range(1, 2 * N):   # over the top
		var ps := PI * float(j) / (2 * N)
		var cs := cos(ps)
		dense.append(Vector2(a * signf(cs) * pow(absf(cs), 2.0 / nu), yc + bu * pow(sin(ps), 2.0 / nu)))
	for j in N + 1:   # left lower, side -> foot
		var ph := phf * float(j) / N
		dense.append(Vector2(-a * pow(cos(ph), 2.0 / nl), yc - bl * pow(sin(ph), 2.0 / nl)))
	return RockMesh.even2(dense, M)


## 1 at a mouth, 0 from 4 m in: rougher, more broken rock round the opening.
func _mouthness(d: float, total: float) -> float:
	var m := 0.0
	if mouth_start: m = maxf(m, 1.0 - smoothstep(0.0, 4.0, d))
	if mouth_end: m = maxf(m, 1.0 - smoothstep(0.0, 4.0, total - d))
	return m


func _foot_x(w: float, h: float) -> float:
	return w * 0.5 * 0.62


## Lid sections (rows of K points, left to right), one per station.
func _lid_profiles(g: Node, cen: PackedVector3Array, tan: PackedVector3Array, ws: PackedFloat32Array, hs: PackedFloat32Array, ext: PackedFloat32Array, dist := PackedFloat32Array(), total := 0.0) -> Array:
	var rows: Array = []
	var xf := global_transform if is_inside_tree() else Transform3D.IDENTITY
	for i in cen.size():
		var c := cen[i]; var right := tan[i].cross(Vector3.UP)
		var close := ext[i]
		var a := ws[i] * 0.5 * sqrt(maxf(1.0 - close * close, 0.0)) + lid_thickness + 0.5
		var h := hs[i] * (1.0 - 0.75 * close * close)
		var yc := h * 0.4
		var bu := h - yc + lid_thickness + 0.5
		var W := maxf(lid_width * 0.5, a + 1.0)
		var gl := _gy(g, c - right * W); var gr := _gy(g, c + right * W)
		var row := PackedVector3Array()
		for k in K:
			var u := lerpf(-1.0, 1.0, float(k) / (K - 1))
			var x := u * W
			var p := c + right * x
			var gy := _gy(g, p)
			var dome := -1e9
			if absf(x) < a:
				dome = c.y + yc + bu * pow(1.0 - pow(absf(x / a), 2.4), 1.0 / 2.4)
			var base := c.y + lerpf(gl - c.y, gr - c.y, (u + 1.0) * 0.5) if g != null else -1e9
			var y := maxf(maxf(dome, base), gy + 0.25)
			var edge := absf(u) > 0.999
			if edge:
				y = gy - 0.6
			else:
				var pw := xf * Vector3(p.x, y, p.z)
				# near a mouth the lid's front is broken up (a ragged brow, not a straight edge)
				var brow := 0.0
				if not dist.is_empty():
					var dm := 1e9
					if mouth_start: dm = minf(dm, dist[i] - dist[0])
					if mouth_end: dm = minf(dm, total - dist[i])
					brow = 1.0 - smoothstep(mouth_lean, mouth_lean + 6.0, dm)
				y += (_disp.lump.get_noise_3dv(pw) * (0.5 + 1.4 * brow) + _disp.ridge.get_noise_3dv(pw) * (0.12 + 0.3 * brow)) * roughness * smoothstep(0.999, 0.8, absf(u))
				y = maxf(y, maxf(dome, gy + 0.05))
			row.append(Vector3(p.x, y, p.z))
		rows.append(row)
	return rows


func _lid_y_near(lid_rows: Array, sl: Vector3) -> float:
	var best := -1e9; var bd := 1e9
	for row in lid_rows:
		for p: Vector3 in row:
			var d := Vector2(p.x - sl.x, p.z - sl.y).length()
			if d < sl.z * 1.2: best = maxf(best, p.y)
			if d < bd: bd = d
	if best < -1e8:
		best = height + lid_thickness + 1.0
	return best


## Rock face round a mouth: rows from the arch's end ring out to the outer contour (ground from the
## right foot out to the lid's right edge, the lid's section over to the left, ground back in).
func _mouth_face(g: Node, ring: PackedVector3Array, c0: Vector3, c: Vector3, t: Vector3, lid_row: PackedVector3Array, start: bool, xf: Transform3D) -> Array:
	var right := t.cross(Vector3.UP)
	var o := -t if start else t
	# outer contour in section coordinates (x along right, y)
	var outer := PackedVector2Array()
	var foot_r := Vector2((ring[0] - c).dot(right), ring[0].y - c.y)
	var foot_l := Vector2((ring[M - 1] - c).dot(right), ring[M - 1].y - c.y)
	var W := lid_width * 0.5
	if lid_row.size() == K:
		W = (lid_row[K - 1] - c).dot(right)
	var n_g := 6
	for j in n_g + 1:
		var x := lerpf(foot_r.x, W, float(j) / n_g)
		outer.append(Vector2(x, minf(_gy(g, c + right * x) - 0.5 - c.y, -FOOT)))
	if lid_row.size() == K:
		for k in range(K - 2, 0, -1):
			outer.append(Vector2((lid_row[k] - c).dot(right), lid_row[k].y - c.y))
	else:
		for j in range(1, 16):
			var ang := PI * j / 16.0
			outer.append(Vector2(W * cos(ang), (height + lid_thickness) * 1.6 * sin(ang)))
	for j in n_g + 1:
		var x := lerpf(-W, foot_l.x, float(j) / n_g)
		outer.append(Vector2(x, minf(_gy(g, c + right * x) - 0.5 - c.y, -FOOT)))
	var out2 := RockMesh.even2(outer, M)
	var rows: Array = []
	var J := 14
	for j in J + 1:
		var s := float(j) / J
		var row := PackedVector3Array()
		for k in M:
			var inner := ring[k]
			var op := c + right * out2[k].x + Vector3.UP * out2[k].y
			var p := inner.lerp(op, s)
			if j > 0 and j < J:
				var bulge := mouth_brow * sin(PI * s) * smoothstep(-0.2, 1.5, p.y - c.y)
				var n := (o + Vector3.UP * 0.3).normalized()
				p += n * (bulge + _disp.at(xf * p, (xf.basis * o).normalized()) * 1.8 * sin(PI * minf(s * 1.3, 1.0)))
			row.append(p)
		rows.append(row)
	return rows


func _shade_at(d: float, c: Vector3, day_s: float, day_e: float, total: float) -> float:
	var near := 1e9
	if day_s >= 0.0: near = minf(near, maxf(d, 0.0) + day_s)
	if day_e >= 0.0: near = minf(near, maxf(total - d, 0.0) + day_e)
	for sl in skylights:
		near = minf(near, maxf(Vector2(c.x - sl.x, c.z - sl.y).length() - sl.z * 1.5, 0.0))
	return lerpf(1.0, depth_shade, smoothstep(1.0, depth_fade, near))


## Ambient-override probes along the tunnel, and the skylight spots.
func _light(cen: PackedVector3Array, tan: PackedVector3Array, ws: PackedFloat32Array, hs: PackedFloat32Array, ns: int, total: float, lid_rows: Array) -> void:
	if probes:
		var seg := 10.0
		var i := 0
		while i < ns - 1:
			var j := i
			var run := 0.0
			while j < ns - 1 and run < seg:
				run += cen[j].distance_to(cen[j + 1]); j += 1
			# the probe box: from station i to j, wide enough that its blend band lies outside the walls
			var a := cen[i]; var b := cen[j]
			var wmax := 0.0; var hmax := 0.0
			for k in range(i, j + 1):
				wmax = maxf(wmax, ws[k]); hmax = maxf(hmax, hs[k])
			var first := i == 0; var last := j == ns - 1
			var day_a := first and (mouth_start or daylight_start == 0.0)
			var day_b := last and (mouth_end or daylight_end == 0.0)
			var blend := mouth_fade if (day_a or day_b) else 1.5
			# a skylight over this run: the box reaches up the chimney, fading toward the sky
			var sky_h := 0.0
			for si in skylights.size():
				var sl := skylights[si]
				for k in range(i, j + 1):
					if Vector2(cen[k].x - sl.x, cen[k].z - sl.y).length() < sl.z * 2.5:
						sky_h = maxf(sky_h, _lid_y_near(lid_rows, sl) - minf(a.y, b.y))
						break
			if sky_h > 0.0:
				blend = maxf(blend, (sky_h - hmax) * 0.6)
			var dirv := b - a; dirv.y = 0.0
			var L := dirv.length()
			if L < 0.01: break
			dirv /= L
			# extend past joins (overlap), stop at daylight ends
			var ea := 0.0 if day_a else blend + 1.0
			var eb := 0.0 if day_b else blend + 1.0
			var p := ReflectionProbe.new()
			p.name = "Dark%d" % i
			p.interior = false   # exterior: the override blends with the sky's ambient over blend_distance
			p.reflection_mask = 0xFFFFF & ~OUTSIDE_LAYER
			p.ambient_mode = ReflectionProbe.AMBIENT_COLOR
			p.ambient_color = inside_ambient
			p.ambient_color_energy = inside_energy
			p.intensity = 0.0
			p.update_mode = ReflectionProbe.UPDATE_ONCE
			p.blend_distance = blend
			p.max_distance = 30.0
			var bh := hmax + 2.0 * blend + 2.0
			var by := minf(a.y, b.y) + hmax * 0.5
			if sky_h > 0.0:
				bh = sky_h + 1.0 + blend + 1.0
				by = minf(a.y, b.y) - blend - 1.0 + bh * 0.5
			p.size = Vector3(wmax + 2.0 * blend + 3.0, bh, L + ea + eb)
			var mid := (a + b) * 0.5 + dirv * (eb - ea) * 0.5
			p.basis = Basis.looking_at(dirv, Vector3.UP)
			p.position = Vector3(mid.x, by, mid.z)
			add_child(p)
			_built.append(p)
			i = j
	for sl in skylights:
		var top := _lid_y_near(lid_rows, sl)
		var floor_y := _floor_near(cen, sl)
		var drop := top - floor_y
		if skylight_energy > 0.0:
			var s := SpotLight3D.new()
			s.name = "Skylight"
			s.light_color = skylight_color
			s.light_energy = skylight_energy
			s.spot_range = drop + 6.0
			s.spot_angle = clampf(rad_to_deg(atan(sl.z * 2.5 / maxf(drop * 0.6, 1.0))), 20.0, 60.0)
			s.spot_attenuation = 0.4
			s.shadow_enabled = false
			s.position = Vector3(sl.x, floor_y + drop * 0.6, sl.y)
			s.rotation_degrees = Vector3(-90, 0, 0)
			add_child(s)
			_built.append(s)
		if shaft > 0.0:
			var mat := ShaderMaterial.new()
			mat.shader = load("res://core/kit/daylight_shaft.gdshader")
			mat.set_shader_parameter("color", Vector3(skylight_color.r, skylight_color.g, skylight_color.b))
			mat.set_shader_parameter("strength", shaft)
			for k in 3:
				var q := QuadMesh.new()
				q.size = Vector2(sl.z * 1.5, drop)
				var mi := MeshInstance3D.new()
				mi.mesh = q
				mi.material_override = mat
				mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				mi.position = Vector3(sl.x, floor_y + drop * 0.5, sl.y)
				mi.rotation_degrees = Vector3(0, 60.0 * k, 0)
				add_child(mi)
				_built.append(mi)


func _floor_near(cen: PackedVector3Array, sl: Vector3) -> float:
	var bd := 1e9; var y := 0.0
	for c in cen:
		var d := Vector2(c.x - sl.x, c.z - sl.y).length()
		if d < bd: bd = d; y = c.y
	return y
