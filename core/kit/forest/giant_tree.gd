@tool
class_name GiantTree
extends Node3D
## An ancient broadleaf giant (docs/recipes/deep-forest.md): a gnarled trunk `radius` m round above
## its buttresses, flaring into `buttresses` fins at the ground, surface roots snaking out and down,
## `limbs` huge limbs spreading from `limb_height` (each with a couple of side branches and a leafy
## clump at each tip); above `fork_height` the trunk thins (to a point at `height`) and `leaders` more stems fork off it,
## rising up and out and thinning to nothing, so no trunk end shows anywhere. Mossy bark (forest_bark.gdshader). Real
## geometry: one bark mesh (~10-16k triangles), one leaf-clump mesh, a trimesh collider for the trunk,
## buttresses and roots (limbs are out of reach, so they have none unless `limb_collision`).
## Origin = trunk axis at ground level; the base runs `sink` m below it, so on a slope set the origin
## at the mean ground height. If a Terrain is found (`ground`, else the first node in group "terrain"
## or a sibling/ancestor child named Ground/Terrain with height_at), the surface roots follow it down.
## Angles: degrees counter-clockwise from +X seen from above (0 = +X, 90 = -Z), as TrunkStair.
## `keep_clear` = angle ranges [from, to] with no buttress or root and no base flare (a door at the
## foot, a stair's first turn): the trunk keeps `radius` there.
## Cost: no shadows from the leaf clumps (`leaf_shadows`), bark casts shadows.
## Rebuilds in the editor when a property changes; deterministic from `seed`.

const FM = preload("res://core/kit/forest/forest_mesh.gd")
const BARK := preload("res://assets/shared/prefabs/forest/materials/giant_bark.tres")
const LEAVES := preload("res://assets/shared/prefabs/forest/materials/leaf_clump.tres")

@export var height := 30.0:
	set(v): height = v; _queue()
## Trunk radius above the buttresses (m); the trunk tapers to `taper` x this at the top.
@export var radius := 1.8:
	set(v): radius = v; _queue()
@export_range(0.1, 1.0) var taper := 0.45:
	set(v): taper = v; _queue()
## Base flare (x radius at the ground, before the fins).
@export var flare := 1.35:
	set(v): flare = v; _queue()
@export_range(0, 12) var buttresses := 6:
	set(v): buttresses = v; _queue()
## How far a fin reaches out at the ground (m, beyond the flared trunk), and how high fins run.
@export var buttress_reach := 1.6:
	set(v): buttress_reach = v; _queue()
@export var buttress_height := 4.0:
	set(v): buttress_height = v; _queue()
@export_range(0, 12) var roots := 5:
	set(v): roots = v; _queue()
@export var root_length := 6.0:
	set(v): root_length = v; _queue()
## Where the trunk forks (m above ground; < 0 = a third of the way from the highest limb to `height`):
## above it the trunk thins to a point and `leaders` stems fork off, rising into the canopy.
@export var fork_height := -1.0:
	set(v): fork_height = v; _queue()
@export_range(0, 5) var leaders := 2:
	set(v): leaders = v; _queue()
@export_range(0, 10) var limbs := 5:
	set(v): limbs = v; _queue()
## Heights (m) between which limbs leave the trunk.
@export var limb_height := Vector2(9.0, 19.0):
	set(v): limb_height = v; _queue()
@export var limb_length := Vector2(8.0, 15.0):
	set(v): limb_length = v; _queue()
## Limb radius at the trunk as a share of the trunk radius there.
@export_range(0.1, 0.9) var limb_radius := 0.42:
	set(v): limb_radius = v; _queue()
## Starting climb of a limb (deg above horizontal); it bends down to near level then lifts at the tip.
@export var limb_rise := 38.0:
	set(v): limb_rise = v; _queue()
## Leaf clumps at limb and branch tips (crossed cards; 0 = bare).
@export_range(0, 6) var clumps_per_tip := 2:
	set(v): clumps_per_tip = v; _queue()
@export var clump_size := 4.5:
	set(v): clump_size = v; _queue()
## Clumps along the outer half of each big limb (they make the limb read as a leafy bough).
@export_range(0, 8) var clumps_along := 3:
	set(v): clumps_along = v; _queue()
## The crown: clumps round the upper trunk from `crown_from` (m; < 0 = just above the highest limb)
## to `height`, so the trunk goes up into foliage instead of ending against the canopy.
@export_range(0, 30) var crown_clumps := 6:
	set(v): crown_clumps = v; _queue()
@export var crown_from := -1.0:
	set(v): crown_from = v; _queue()
@export var leaf_shadows := false:
	set(v): leaf_shadows = v; _queue()
## Lean of the whole trunk (deg) toward `lean_dir_deg`.
@export var lean := 2.0:
	set(v): lean = v; _queue()
@export var lean_dir_deg := 0.0:
	set(v): lean_dir_deg = v; _queue()
## 0 straight column .. 1 old and twisted (burls, wandering spine, deeper flutes).
@export_range(0.0, 1.5) var gnarl := 0.7:
	set(v): gnarl = v; _queue()
@export var sink := 1.5:
	set(v): sink = v; _queue()
## Angle ranges [from, to] (deg) kept clear of fins and roots, e.g. Vector2(80, 100) for a door at 90.
@export var keep_clear: PackedVector2Array = PackedVector2Array():
	set(v): keep_clear = v; _queue()
## Limb departure angles to avoid (ranges, deg); limbs keep clear of a stair or platform side.
@export var limb_avoid: PackedVector2Array = PackedVector2Array():
	set(v): limb_avoid = v; _queue()
@export var bark_tile := 1.6:
	set(v): bark_tile = v; _queue()
@export var bark_material: Material:
	set(v): bark_material = v; _queue()
@export var leaf_material: Material:
	set(v): leaf_material = v; _queue()
@export var collision := true:
	set(v): collision = v; _queue()
@export var limb_collision := false:
	set(v): limb_collision = v; _queue()
@export var ground: NodePath:
	set(v): ground = v; _queue()
## Stand on the ground found (the lowest of nine samples over the flared base): set x and z only.
@export var snap := true:
	set(v): snap = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var _pending := false
var _noise := FastNoiseLite.new()
var _fins: Array = []   # [angle, reach, width, height]
var _gnode: Node3D
## The limb tips (local), for hanging lanterns or moss (filled on build).
var tips: PackedVector3Array = PackedVector3Array()
## Points along the limbs' undersides (local), for hanging things.
var hang_points: PackedVector3Array = PackedVector3Array()


func _ready() -> void:
	add_to_group("soundscape_trees")
	set_meta("kind", "broadleaf")
	_queue()


func _queue() -> void:
	if _pending or not is_inside_tree():
		return
	_pending = true
	_build.call_deferred()


func _clear_w(th: float) -> float:
	## 1 = fins allowed, 0 = inside a keep_clear range (soft over 12 deg)
	var w := 1.0
	var d := rad_to_deg(th)
	for r in keep_clear:
		var a := fposmod(d - r.x, 360.0)
		var span := fposmod(r.y - r.x, 360.0)
		var dist := 0.0
		if a <= span:
			dist = 0.0
		else:
			dist = minf(a - span, 360.0 - a)
		w = minf(w, smoothstep(0.0, 12.0, dist))
	return w


func _in_ranges(deg: float, ranges: PackedVector2Array, margin := 0.0) -> bool:
	for r in ranges:
		var a := fposmod(deg - r.x + margin, 360.0)
		if a <= fposmod(r.y - r.x, 360.0) + 2.0 * margin:
			return true
	return false


func _dir(th: float) -> Vector3:
	return Vector3(cos(th), 0, -sin(th))


func trunk_radius_at(h: float, th: float) -> float:
	## The trunk's radius (from the spine) at height h and angle th (rad), fins and burls included.
	var hh := maxf(h, 0.0)
	var cw := _clear_w(th)
	var base := radius * lerpf(1.0, taper, smoothstep(buttress_height * 0.5, height, hh))
	base *= lerpf(1.0, 0.3, smoothstep(_fork_h(), height + 0.5, hh))
	base *= 1.0 + (flare - 1.0) * exp(-hh / (buttress_height * 0.35)) * cw
	var fin := 0.0
	for f in _fins:
		var da := angle_difference(th, f[0])
		fin += f[1] * exp(-hh / (f[3] * 0.4)) * exp(-pow(da / f[2], 2.0))
	fin *= cw
	var c := Vector3(cos(th), 0, sin(th)) * 2.0
	# burls stretched up the trunk (not rings), deep vertical flutes that wander as they climb
	var burl := _noise.get_noise_3d(c.x * radius * 0.8, hh * 0.12, c.z * radius * 0.8) * 0.2 * gnarl
	var flute := sin(th * 7.0 + _noise.get_noise_2d(hh * 0.6, 7.0) * 4.0) * 0.06 * gnarl \
		+ sin(th * 17.0 + _noise.get_noise_2d(hh * 0.9, 9.0) * 5.0) * 0.025 * gnarl
	return maxf(0.1, base * (1.0 + burl + flute) + fin)


func _fork_h() -> float:
	return fork_height if fork_height >= 0.0 else lerpf(limb_height.y, height, 0.33)


func _spine_at(h: float) -> Vector3:
	var ld := _dir(deg_to_rad(lean_dir_deg))
	var off := ld * tan(deg_to_rad(lean)) * maxf(h, 0.0)
	var wob := Vector3(_noise.get_noise_2d(h * 2.0, 100.0), 0, _noise.get_noise_2d(h * 2.0, 200.0)) * 0.9 * gnarl \
		* smoothstep(2.0, 10.0, h)
	return Vector3(0, h, 0) + off + wob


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


func _ground_y(local: Vector3) -> float:
	## Ground height under a local point, in local y (or 0 without a Terrain).
	if _gnode == null:
		return 0.0
	var w := global_transform * local
	var gl := _gnode.global_transform.affine_inverse() * w
	var gy: float = _gnode.height_at(gl.x, gl.z)
	var wg := _gnode.global_transform * Vector3(gl.x, gy, gl.z)
	return (global_transform.affine_inverse() * wg).y


func _build() -> void:
	_pending = false
	for c in get_children():
		if c.has_meta("_gen"):
			remove_child(c)
			c.queue_free()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	_noise.seed = seed
	_noise.frequency = 0.35
	_noise.fractal_octaves = 3
	_gnode = _find_ground() if is_inside_tree() else null
	tips = PackedVector3Array()
	hang_points = PackedVector3Array()
	if snap and _gnode:
		var lo := INF
		var gp := global_position
		for k in 9:
			var o := Vector3.ZERO if k == 8 else Vector3(cos(TAU * k / 8.0), 0, sin(TAU * k / 8.0)) * radius * flare
			var gl := _gnode.global_transform.affine_inverse() * (gp + o)
			lo = minf(lo, (_gnode.global_transform * Vector3(gl.x, _gnode.height_at(gl.x, gl.z), gl.z)).y)
		global_position.y = lo + 0.05

	# fins: spread round, skipping keep_clear
	_fins.clear()
	for i in buttresses:
		var a := TAU * (i + rng.randf_range(-0.3, 0.3)) / maxi(buttresses, 1) + seed * 0.7
		_fins.append([wrapf(a, -PI, PI), buttress_reach * rng.randf_range(0.6, 1.25),
			rng.randf_range(0.16, 0.3), buttress_height * rng.randf_range(0.7, 1.3)])

	var bark := FM.new()
	var mat: Material = bark_material if bark_material else BARK
	# ---- trunk
	var spine := PackedVector3Array()
	var h := -sink
	while h < height:
		spine.append(_spine_at(h))
		h += 0.22 + 0.06 * maxf(h, 0.0)
	spine.append(_spine_at(height))
	spine.append(_spine_at(height + 1.5))
	var last := spine.size() - 1
	var trunk_r := func(i: int, th: float, _c: Vector3, _d: Vector3) -> float:
		if i == last:
			return 0.03
		return trunk_radius_at(spine[i].y, th)
	bark.tube(spine, 44, trunk_r, bark_tile, Vector3.RIGHT)
	var trunk_faces := bark.faces()

	# ---- surface roots: out from fins and down into the ground
	var root_faces := PackedVector3Array()
	var roots_mesh := FM.new()
	for k in roots:
		var a: float
		if k < _fins.size():
			a = _fins[k][0]
		else:
			a = rng.randf_range(-PI, PI)
		if _clear_w(a) < 0.5:
			continue
		var d := _dir(a)
		var side := d.cross(Vector3.UP)
		var L := root_length * rng.randf_range(0.6, 1.2)
		var r0 := radius * 0.32 * rng.randf_range(0.8, 1.2)
		var start := d * (trunk_radius_at(0.4, a) - r0 * 0.8) + Vector3(0, 0.4, 0)
		var ctrl := PackedVector3Array([d * radius * 0.4 + Vector3(0, 1.2, 0), start])
		var n := 6
		for s in range(1, n + 1):
			var t := float(s) / n
			var p := start + d * L * t + side * sin(t * 4.0 + k) * 0.6 * gnarl
			var gy := _ground_y(p)
			p.y = gy + lerpf(r0 * 0.55, -0.25, pow(t, 0.8))
			ctrl.append(p)
		var sp := FM.spline(ctrl, 0.4)
		var cnt := sp.size()
		var root_r := func(i: int, th: float, _c: Vector3, _d: Vector3) -> float:
			var t := float(i) / (cnt - 1)
			return r0 * lerpf(1.0, 0.25, t) * (1.0 + 0.25 * sin(th * 2.0 + PI * 0.5) * 0.6)
		roots_mesh.tube(sp, 10, root_r, bark_tile * 0.7, Vector3.UP)
	root_faces = roots_mesh.faces()

	# ---- limbs
	var limbs_mesh := FM.new()
	var leaves := []
	var used: Array = []
	for k in limbs:
		var a := 0.0
		for _try in 20:
			a = TAU * (k + rng.randf_range(-0.35, 0.35)) / maxi(limbs, 1) + seed * 1.3 + rng.randf_range(-0.2, 0.2)
			if not _in_ranges(fposmod(rad_to_deg(a), 360.0), limb_avoid, 15.0):
				break
		var lh := lerpf(limb_height.x, limb_height.y, (k + rng.randf()) / maxi(limbs, 1))
		var L := rng.randf_range(limb_length.x, limb_length.y)
		var r0 := trunk_radius_at(lh, a) / (1.0 + 0.0) * limb_radius
		r0 = minf(r0, radius * taper * 0.95)
		_limb(limbs_mesh, leaves, rng, _spine_at(lh), a, deg_to_rad(limb_rise * rng.randf_range(0.8, 1.2)),
			L, r0, 2)

	# ---- leaders: stems forking off the thinning top, up and out into the canopy
	var fh := _fork_h()
	for k in leaders:
		var a := TAU * (k + rng.randf_range(-0.25, 0.25)) / maxi(leaders, 1) + seed * 2.1
		var out := _dir(a)
		var tilt := deg_to_rad(rng.randf_range(18.0, 34.0))
		var L := maxf(height - fh, 4.0) * rng.randf_range(1.0, 1.3)
		var h0 := fh + rng.randf_range(-1.0, 1.5)
		var r0 := trunk_radius_at(h0, a) * rng.randf_range(0.5, 0.62)
		var ctrl := PackedVector3Array([_spine_at(h0 - 1.2)])
		var p := _spine_at(h0) + out * r0 * 0.3
		ctrl.append(p)
		var wob := rng.randf_range(0, 10)
		for s2 in 5:
			var t := float(s2 + 1) / 5.0
			var dir := (Vector3.UP * cos(tilt) + out * sin(tilt) + out.cross(Vector3.UP) * sin(t * 4.0 + wob) * 0.12 * gnarl).normalized()
			p += dir * L / 5.0
			ctrl.append(p)
		var lsp := FM.spline(ctrl, 0.6)
		var lc := lsp.size()
		var lr2 := func(i: int, th: float, _c: Vector3, _dd: Vector3) -> float:
			var t := float(i) / (lc - 1)
			return r0 * lerpf(1.0, 0.05, pow(t, 0.9)) * (1.0 + 0.06 * sin(th * 3.0 + i * 0.4) * gnarl)
		limbs_mesh.tube(lsp, 12, lr2, bark_tile, Vector3.UP)

	# ---- crown round the upper trunk
	var cf := crown_from if crown_from >= 0.0 else limb_height.y + 2.0
	for k in crown_clumps:
		var ch := rng.randf_range(cf, height)
		var ca := rng.randf() * TAU
		var cr := trunk_radius_at(ch, ca) + rng.randf_range(0.5, 3.5)
		leaves.append([_spine_at(ch) + _dir(ca) * cr, clump_size * rng.randf_range(1.0, 1.5)])

	# ---- meshes
	var mesh := ArrayMesh.new()
	bark.commit(mesh, mat)
	roots_mesh.commit(mesh, mat)
	limbs_mesh.commit(mesh, mat)
	var mi := MeshInstance3D.new()
	mi.name = "Bark"
	mi.mesh = mesh
	mi.set_meta("_gen", true)
	add_child(mi)

	if not leaves.is_empty():
		var lm := ArrayMesh.new()
		_leaf_cards(lm, leaves, rng)
		var li := MeshInstance3D.new()
		li.name = "Leaves"
		li.mesh = lm
		li.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if leaf_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		li.set_meta("_gen", true)
		add_child(li)

	if collision:
		var body := StaticBody3D.new()
		body.name = "Body"
		body.set_meta("_gen", true)
		var f := trunk_faces
		f.append_array(root_faces)
		if limb_collision:
			f.append_array(limbs_mesh.faces())
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(f)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		body.add_child(cs)
		add_child(body)
		body.set_meta("footstep", "wood")


func _limb(fm, leaves: Array, rng: RandomNumberGenerator, origin: Vector3, ang: float, rise: float, L: float,
		r0: float, depth: int) -> void:
	var d := _dir(ang)
	var side := d.cross(Vector3.UP).normalized()
	var ctrl := PackedVector3Array()
	var p := origin
	ctrl.append(p - d * r0 * 0.5)
	var n := 7
	var el := rise
	var seg_l := L / n
	var wob := rng.randf_range(0, 10)
	for s in n:
		var t := float(s + 1) / n
		# climbs at `rise`, bends to slightly below level at 60%, lifts at the tip
		el = lerpf(rise, -0.08, smoothstep(0.0, 0.6, t)) + 0.3 * smoothstep(0.65, 1.0, t)
		var dir := (d * cos(el) + Vector3.UP * sin(el)).normalized()
		dir = (dir + side * sin(t * 5.0 + wob) * 0.25 * gnarl).normalized()
		p += dir * seg_l
		ctrl.append(p)
	var sp := FM.spline(ctrl, 0.45)
	var cnt := sp.size()
	var lr := func(i: int, th: float, _c: Vector3, _dd: Vector3) -> float:
		var t := float(i) / (cnt - 1)
		return r0 * lerpf(1.0, 0.18, pow(t, 0.75)) * (1.0 + 0.08 * sin(th * 3.0 + i * 0.3) * gnarl)
	fm.tube(sp, 14 if depth > 1 else 9, lr, bark_tile, Vector3.UP)
	tips.append(sp[cnt - 1])
	for i in range(int(cnt * 0.35), cnt, 3):
		hang_points.append(sp[i] - Vector3(0, r0 * lerpf(1.0, 0.18, float(i) / cnt), 0))
	if depth > 1:
		for c in clumps_along:
			var t := rng.randf_range(0.45, 0.9)
			var q := sp[int(t * (cnt - 1))]
			leaves.append([q + Vector3(rng.randf_range(-1, 1), rng.randf_range(0.2, 1.0), rng.randf_range(-1, 1)) * clump_size * 0.4,
				clump_size * rng.randf_range(0.7, 1.05)])
	for c in clumps_per_tip:
		leaves.append([sp[cnt - 1] + Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.3, 0.8), rng.randf_range(-1, 1)) * clump_size * 0.35,
			clump_size * rng.randf_range(0.75, 1.2) * (1.0 if depth > 1 else 0.8)])
	if depth > 1:
		for b in 2:
			var t := rng.randf_range(0.4, 0.75)
			var i := int(t * (cnt - 1))
			var ba := ang + (1.0 if b == 0 else -1.0) * rng.randf_range(0.5, 0.9)
			_limb(fm, leaves, rng, sp[i], ba, rng.randf_range(0.3, 0.6), L * rng.randf_range(0.35, 0.5),
				r0 * lerpf(1.0, 0.18, pow(t, 0.75)) * 0.55, depth - 1)


func _leaf_cards(mesh: ArrayMesh, leaves: Array, rng: RandomNumberGenerator) -> void:
	## Each clump: three crossed square cards (UV 0..1; the shader rounds and rags them), normals bent up.
	var v := PackedVector3Array()
	var nrm := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var ix := PackedInt32Array()
	for lf in leaves:
		var c: Vector3 = lf[0]
		var s: float = lf[1]
		var yaw := rng.randf_range(0, PI)
		var off := Vector2(rng.randf(), rng.randf())
		var planes := [
			[Vector3(cos(yaw), 0, sin(yaw)), Vector3(0, 1, 0)],
			[Vector3(cos(yaw + PI / 2), 0, sin(yaw + PI / 2)), Vector3(0, 1, 0)],
			[Vector3(1, 0, 0).rotated(Vector3.UP, yaw), Vector3(0, 0, 1).rotated(Vector3.UP, yaw)],
		]
		for pl in planes:
			var ax: Vector3 = pl[0]
			var ay: Vector3 = pl[1]
			var base := v.size()
			for k in 4:
				var u := float(k % 2)
				var w := float(k / 2)
				v.append(c + ax * (u - 0.5) * s + ay * (w - 0.5) * s * 0.8)
				nrm.append((Vector3.UP * 0.7 + (ax.cross(ay)).normalized() * 0.3).normalized())
				uv.append(Vector2(u, w))
				uv2.append(off)
			ix.append_array([base, base + 1, base + 2, base + 1, base + 3, base + 2])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_NORMAL] = nrm
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_INDEX] = ix
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	mesh.surface_set_material(0, leaf_material if leaf_material else LEAVES)
