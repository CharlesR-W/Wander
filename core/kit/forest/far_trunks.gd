@tool
class_name FarTrunks
extends Node3D
## The wood beyond the path (docs/recipes/deep-forest.md): `count` old trunks (radius in `radius_range`)
## scattered over `extent` but not within `path_margin` m of the `paths` polylines (local XZ), nor inside
## `avoid` circles (x, z, r), nor on ground steeper than `max_slope`. They stand on the Terrain (found as
## GiantTree does) and fade into the fog, giving the wood depth: rank after rank of trunks.
## `variants` different trunks (one MultiMesh each, ~500 triangles a trunk): leaning and bowed,
## flared and buttressed at the foot, forking at `fork` of their height into two or three leaders and a
## few limbs that reach up and out into the canopy and thin to nothing (no trunk end anywhere). Each
## instance varies in radius, height, lean, bark tone and moss (MultiMesh colours: bark_tone_range,
## moss_range). With `crown_y` set (the canopy underside, world height in this node's space) each trunk
## is stretched so it forks a few metres under it and its limbs vanish into the leaves; otherwise
## trunks are `height` tall. giant_bark material, no shadows by default, no collision unless
## `collision` (cylinders; give it when trunks stand within reach).
## Rebuilds in the editor when a property changes; deterministic from `seed`.

const FM = preload("res://core/kit/forest/forest_mesh.gd")
const BARK := preload("res://assets/shared/prefabs/forest/materials/giant_bark.tres")
const LEAVES := preload("res://assets/shared/prefabs/forest/materials/leaf_clump.tres")

@export var extent := Vector2(200, 200):
	set(v): extent = v; _queue()
@export var count := 220:
	set(v): count = v; _queue()
@export var radius_range := Vector2(0.5, 1.6):
	set(v): radius_range = v; _queue()
@export var height := 34.0:
	set(v): height = v; _queue()
## Distinct trunk shapes (one MultiMesh each).
@export_range(1, 8) var variants := 4:
	set(v): variants = v; _queue()
## Share of the trunk's height where it forks into leaders and limbs.
@export_range(0.3, 0.95) var fork := 0.62:
	set(v): fork = v; _queue()
## Instance lean (deg, random up to this), on top of each variant's own bow.
@export var lean_max := 4.0:
	set(v): lean_max = v; _queue()
## Per-trunk bark brightness and moss multipliers (random in range).
@export var bark_tone_range := Vector2(0.6, 1.0):
	set(v): bark_tone_range = v; _queue()
@export var moss_range := Vector2(0.4, 1.0):
	set(v): moss_range = v; _queue()
## Keep apart: min distance = (r1 + r2) * spacing.
@export var spacing := 3.0:
	set(v): spacing = v; _queue()
@export var paths: Array[PackedVector2Array] = []:
	set(v): paths = v; _queue()
@export var path_margin := 10.0:
	set(v): path_margin = v; _queue()
## Circles kept clear: Vector3(x, z, r) local.
@export var avoid: PackedVector3Array = PackedVector3Array():
	set(v): avoid = v; _queue()
@export var max_slope := 0.6:
	set(v): max_slope = v; _queue()
## Only where the ground (local y) is within this band (keeps them out of a ravine).
@export var height_band := Vector2(-1000, 1000):
	set(v): height_band = v; _queue()
## The canopy underside (world height in this node's space; < -999 = none): each trunk forks `crown_depth`
## m (+- a little) under it, so its limbs reach up into the leaves. Optional leaf clumps there
## (`crown_clumps` per trunk, `crown_size` m): alpha cards, costly in overdraw; 0 (default) relies on
## the canopy's own dark mass.
@export var crown_y := -1000.0:
	set(v): crown_y = v; _queue()
## Fork each trunk 0.5-2.5 m under the ForestCanopy's actual lowest sheet above it (the first node in group
## "forest_canopy", or `canopy`), so trunks meet the leaves wherever the roof hangs; overrides `crown_y`.
@export var fit_canopy := true:
	set(v): fit_canopy = v; _queue()
@export var canopy: NodePath:
	set(v): canopy = v; _queue()
@export_range(0, 6) var crown_clumps := 0:
	set(v): crown_clumps = v; _queue()
@export var crown_size := 7.0:
	set(v): crown_size = v; _queue()
@export var crown_depth := 6.0:
	set(v): crown_depth = v; _queue()
@export var shadows := false:
	set(v): shadows = v; _queue()
@export var collision := false:
	set(v): collision = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
@export var ground: NodePath:
	set(v): ground = v; _queue()
## Stop drawing the whole wood beyond this many metres from its centre (0 = always drawn): for a wood
## seen only from part of a place (a lower valley below a lookout), so it costs nothing elsewhere.
@export var draw_distance := 0.0:
	set(v): draw_distance = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var _pending := false
var _gnode: Node3D
## Where the trunks stand (local XZ, radius), for anything placed among them.
var sites: Array = []


func _ready() -> void:
	_queue()


func _queue() -> void:
	if _pending or not is_inside_tree():
		return
	_pending = true
	_build.call_deferred()


func _find_ground() -> Node3D:
	if not ground.is_empty() and has_node(ground):
		return get_node(ground) as Node3D
	for n in get_tree().get_nodes_in_group("terrain"):
		if n.has_method("height_at"):
			return n
	var p := get_parent()
	while p:
		for nm in ["Ground", "Terrain"]:
			var g := p.get_node_or_null(nm)
			if g and g.has_method("height_at"):
				return g
		p = p.get_parent()
	return null


func _gy(x: float, z: float) -> float:
	if _gnode == null:
		return 0.0
	var w := global_transform * Vector3(x, 0, z)
	var gl := _gnode.global_transform.affine_inverse() * w
	var wg := _gnode.global_transform * Vector3(gl.x, _gnode.height_at(gl.x, gl.z), gl.z)
	return (global_transform.affine_inverse() * wg).y


static func _seg_dist(p: Vector2, a: Vector2, b: Vector2) -> float:
	var ab := b - a
	var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
	return p.distance_to(a + ab * t)


func _variant(k: int, rng: RandomNumberGenerator, H: float) -> ArrayMesh:
	## One trunk shape, unit radius (scaled per instance in XZ), `height` tall: bowed, flared and
	## buttressed foot, forking at `fork` into leaders and limbs that thin to points.
	var fm := FM.new()
	var F := H * fork
	var nz := FastNoiseLite.new()
	nz.seed = seed * 31 + k
	nz.frequency = 0.08
	var bow_dir := Vector3(cos(k * 2.4 + 0.3), 0, sin(k * 2.4 + 0.3))
	var bow := rng.randf_range(0.02, 0.07)
	var bow2 := rng.randf_range(-0.04, 0.04)
	var fins := rng.randi_range(3, 6)
	var fin_amp := rng.randf_range(0.25, 0.6)
	var flare := rng.randf_range(0.6, 1.1)
	var fin_ph := rng.randf() * TAU
	var spine_at := func(h: float) -> Vector3:
		var t := clampf(h / H, 0.0, 1.0)
		return Vector3(0, h, 0) + bow_dir * (bow * H * t * t + bow2 * H * sin(t * PI)) \
			+ Vector3(nz.get_noise_1d(h), 0, nz.get_noise_1d(h + 500.0)) * 0.35
	var sp := PackedVector3Array()
	for h in [-1.5, 0.0, 0.4, 0.9, 1.6, 2.6, 4.0, 6.5, 10.0, 14.0, 18.0, 22.0, 27.0, 33.0]:
		if h < F - 0.8:
			sp.append(spine_at.call(h))
	sp.append(spine_at.call(F))
	sp.append(spine_at.call(F + 1.2))
	var top_r := 0.62
	var n := sp.size()
	var rf := func(i: int, th: float, c: Vector3, _d: Vector3) -> float:
		var h := c.y
		var fin := maxf(0.0, sin(th * fins + fin_ph)) * fin_amp * exp(-maxf(h, 0.0) / 1.6)
		var fl := 1.0 + flare * exp(-maxf(h, 0.0) / 1.1)
		var r := lerpf(1.0, top_r, clampf(h / F, 0.0, 1.0)) * fl + fin
		r *= 1.0 + 0.05 * sin(th * 3.0 + h * 0.4)
		if i == n - 1:
			r *= 0.85
		return r
	fm.tube(sp, 10, rf, 1.6, Vector3.RIGHT, Callable(), 2.0)
	# leaders and limbs from the fork: up and out, thinning to a point (the canopy swallows them)
	var base := spine_at.call(F) as Vector3
	var n_lead := rng.randi_range(2, 3)
	var n_limb := rng.randi_range(1, 3)
	var a0 := rng.randf() * TAU
	for j in n_lead + n_limb:
		var lead := j < n_lead
		var a := a0 + TAU * j / (n_lead + n_limb) + rng.randf_range(-0.4, 0.4)
		var out := Vector3(cos(a), 0, sin(a))
		var tilt := deg_to_rad(rng.randf_range(12, 30) if lead else rng.randf_range(40, 62))
		var L := (H - F) * (rng.randf_range(1.5, 2.0) if lead else rng.randf_range(1.1, 1.5))
		var r0 := top_r * (rng.randf_range(0.55, 0.7) if lead else rng.randf_range(0.32, 0.45))
		var ctrl := PackedVector3Array()
		var p := base - Vector3(0, 0.8, 0) + out * top_r * 0.15
		ctrl.append(p)
		var d := (Vector3.UP * cos(tilt) + out * sin(tilt)).normalized()
		var segs := 5
		for s2 in segs:
			var t := float(s2 + 1) / segs
			# limbs arch out then up; leaders go on rising
			var dd := d if lead else (d + Vector3.UP * t * 0.6).normalized()
			p += dd * (L / segs) + Vector3(nz.get_noise_1d(j * 50.0 + t * 30.0), 0, nz.get_noise_1d(j * 70.0 + t * 30.0)) * 0.5
			ctrl.append(p)
		var bsp := FM.spline(ctrl, 1.5)
		var cnt := bsp.size()
		var br := func(i: int, _th: float, _c: Vector3, _d: Vector3) -> float:
			var t := float(i) / maxf(cnt - 1, 1)
			return r0 * lerpf(1.0, 0.3, t)
		fm.tube(bsp, 6 if lead else 5, br, 1.6, out, Callable(), 1.0)
	var m := ArrayMesh.new()
	fm.commit(m, material if material else BARK)
	return m


func _clump() -> ArrayMesh:
	## A unit leaf clump: three crossed cards (as GiantTree's), for the crown MultiMesh.
	var v := PackedVector3Array()
	var nrm := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var ix := PackedInt32Array()
	var planes := [[Vector3.RIGHT, Vector3.UP], [Vector3.BACK, Vector3.UP], [Vector3.RIGHT, Vector3.BACK]]
	var pi_ := 0
	for pl in planes:
		var ax: Vector3 = pl[0]
		var ay: Vector3 = pl[1]
		var base := v.size()
		for k in 4:
			var u := float(k % 2)
			var w := float(k / 2)
			v.append(ax * (u - 0.5) + ay * (w - 0.5) * 0.7)
			nrm.append(Vector3.UP)
			uv.append(Vector2(u, w))
			uv2.append(Vector2(0.31 * pi_, 0.57 * pi_))
		ix.append_array([base, base + 1, base + 2, base + 1, base + 3, base + 2])
		pi_ += 1
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = nrm
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.surface_set_material(0, LEAVES)
	return m


func _build() -> void:
	_pending = false
	for c in get_children():
		if c.has_meta("_gen"):
			remove_child(c)
			c.queue_free()
	_gnode = _find_ground()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	sites.clear()
	var xf: Array[Transform3D] = []
	var cols: Array[Color] = []
	var which: Array[int] = []
	var forks: Array[float] = []
	var cnode: Node = null
	if fit_canopy:
		if not canopy.is_empty() and has_node(canopy):
			cnode = get_node(canopy)
		else:
			for n in get_tree().get_nodes_in_group("forest_canopy"):
				cnode = n
				break
		if cnode and not cnode.has_method("underside_at"):
			cnode = null
	var tries := count * 12
	while xf.size() < count and tries > 0:
		tries -= 1
		var p := Vector2(rng.randf_range(-extent.x / 2, extent.x / 2), rng.randf_range(-extent.y / 2, extent.y / 2))
		var r := rng.randf_range(radius_range.x, radius_range.y)
		var ok := true
		for pl in paths:
			for i in pl.size() - 1:
				if _seg_dist(p, pl[i], pl[i + 1]) < path_margin + r:
					ok = false
					break
			if not ok:
				break
		if not ok:
			continue
		for a in avoid:
			if p.distance_to(Vector2(a.x, a.y)) < a.z + r:
				ok = false
				break
		if not ok:
			continue
		for s in sites:
			if p.distance_to(s[0]) < (r + s[1]) * spacing:
				ok = false
				break
		if not ok:
			continue
		var y := _gy(p.x, p.y)
		if y < height_band.x or y > height_band.y:
			continue
		var sl := maxf(absf(_gy(p.x + r * 2, p.y) - _gy(p.x - r * 2, p.y)),
			absf(_gy(p.x, p.y + r * 2) - _gy(p.x, p.y - r * 2))) / (r * 4)
		if sl > max_slope:
			continue
		sites.append([p, r])
		# height: fork a little under the canopy (crown_y), else at `fork` of `height`
		var fork_at := height * fork * rng.randf_range(0.8, 1.15)
		var under := -INF
		if cnode:
			var wp := global_transform * Vector3(p.x, y, p.y)
			var wu: float = cnode.underside_at(wp)
			if wu > -INF:
				under = (global_transform.affine_inverse() * Vector3(wp.x, wu, wp.z)).y
		if under > -INF:
			fork_at = maxf(under - rng.randf_range(0.5, 2.5) - y, 3.0)
		elif crown_y > -999.0:
			fork_at = maxf(crown_y - crown_depth * rng.randf_range(0.0, 0.5) - y, 3.0)
		forks.append(fork_at)
		var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(r, 1.0, r))
		b = Basis(Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)).normalized(),
			deg_to_rad(rng.randf_range(0, lean_max))) * b
		xf.append(Transform3D(b, Vector3(p.x, y, p.y)))
		cols.append(Color(rng.randf_range(moss_range.x, moss_range.y),
			rng.randf_range(bark_tone_range.x, bark_tone_range.y), 1.0, 1.0))
		which.append(rng.randi() % maxi(variants, 1))
	# variants are built at the typical fork height; each trunk is stretched a little to its own
	var hs := forks.duplicate()
	hs.sort()
	var med: float = hs[hs.size() / 2] if not hs.is_empty() else height * fork
	var vh := maxf(med / fork, 6.0)
	for i in xf.size():
		var sy := clampf(forks[i] / (vh * fork), 0.6, 1.6)
		xf[i].basis = xf[i].basis * Basis.from_scale(Vector3(1.0, sy, 1.0))
	var vrng := RandomNumberGenerator.new()
	vrng.seed = seed * 7 + 3
	for k in maxi(variants, 1):
		var ids: Array[int] = []
		for i in xf.size():
			if which[i] == k:
				ids.append(i)
		var vmesh := _variant(k, vrng, vh)
		if ids.is_empty():
			continue
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = vmesh
		mm.instance_count = ids.size()
		for n in ids.size():
			mm.set_instance_transform(n, xf[ids[n]])
			mm.set_instance_color(n, cols[ids[n]])
		var mi := MultiMeshInstance3D.new()
		mi.name = "Trunks%d" % k
		mi.multimesh = mm
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.set_meta("_gen", true)
		mi.visibility_range_end = draw_distance
		add_child(mi)
	if crown_y > -999.0 and crown_clumps > 0:
		var cx: Array[Transform3D] = []
		for s in sites:
			for k in crown_clumps:
				var sz := crown_size * rng.randf_range(0.7, 1.2)
				var o: Vector3 = Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)) * float(s[1]) * 2.0
				cx.append(Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * sz),
					Vector3(s[0].x, crown_y - rng.randf_range(0.0, crown_depth), s[0].y) + o))
		var cm := MultiMesh.new()
		cm.transform_format = MultiMesh.TRANSFORM_3D
		cm.mesh = _clump()
		cm.instance_count = cx.size()
		for i in cx.size():
			cm.set_instance_transform(i, cx[i])
		var ci := MultiMeshInstance3D.new()
		ci.name = "Crowns"
		ci.multimesh = cm
		ci.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ci.set_meta("_gen", true)
		ci.visibility_range_end = draw_distance
		add_child(ci)
	if collision:
		var body := StaticBody3D.new()
		body.name = "Body"
		body.set_meta("_gen", true)
		for s in sites:
			var cs := CollisionShape3D.new()
			var cy := CylinderShape3D.new()
			cy.radius = s[1]
			cy.height = 6.0
			cs.shape = cy
			cs.position = Vector3(s[0].x, _gy(s[0].x, s[0].y) + 2.0, s[0].y)
			body.add_child(cs)
		add_child(body)
	add_to_group("soundscape_trees")
	set_meta("kind", "broadleaf")
