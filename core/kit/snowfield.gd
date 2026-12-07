@tool
class_name Snowfield
extends Node3D
## Rolling snow ground to the horizon. Origin = ground level (y 0) at the centre.
##  - Walkable square `size` x `size` metres: a mesh on a `cell` grid + matching HeightMapShape3D
##    collision (1 m samples), footstep meta "snow".
##  - Beyond it, a visual-only skirt out to `horizon` metres, cells growing with distance and sinking
##    slowly, so the ground never ends at an edge: fog dissolves it into the sky. The skirt is a raw
##    RenderingServer instance, so `walk` navmesh baking and the plan ignore it.
##  - `flat_areas`: Rect2s (local XZ, metres) where the ground is held at `flat_height` (keep it
##    just below building floors) and blends back to rolling over `flat_falloff` m. Put one under
##    every building footprint plus a margin; drifts (SnowDrift) then bank against the walls.
##  - `holes`: Rect2s (local XZ) cut out of the walkable mesh, its collision and the far skirt with
##    straight edges (the grid gets lines along every hole edge): stair shafts, light wells, a
##    crevasse's rim rectangle. Whatever fills the hole (shaft walls, crevasse) is yours to build.
##    With holes the collision is a trimesh of the walkable mesh instead of the 1 m heightmap.
##  - Shape (all deterministic from `seed`, and all faded to nothing within `relief_margin` m of every
##    `flat_areas` rect and `holes` edge, so buildings, doors and rims keep their flat ground):
##    `dunes` long whaleback drifts laid along `wind`, `sastrugi` small wind-carved ridges (cell <= 1
##    only; coarser grids get them from the shader), `hollows` odd wind scoops, `far_relief` broad
##    rises beyond the walkable square that read as a landscape in a lull. Each is an amplitude in
##    metres; 0 turns it off. dunes/sastrugi/hollows are opt-in (they move the walkable ground);
##    far_relief is on by default and only shapes the far skirt.
##  - Ground material: with no `material` (or the shared snow.tres) it uses snowfield.tres, a shader
##    that lays ripples, streaks and lee/windward tone along `wind` and shows the baked vertex tone
##    (hollows darker and cooler, crests brighter; strength `tone`).
## Slopes stay gentle, so everything here is walkable.

@export var size := 160.0:
	set(v): size = v; _queue()
@export var cell := 1.0:
	set(v): cell = maxf(v, 0.25); _queue()
@export var horizon := 3000.0:
	set(v): horizon = v; _queue()
## Small rolling (wavelength ~25 m) and long swells (~150 m), metres.
@export var relief := 0.5:
	set(v): relief = v; _queue()
@export var swell := 2.0:
	set(v): swell = v; _queue()
## Added to local (x, z) wherever the shape noises are sampled. Lets a re-centred or resized field keep
## another field's dunes: offset = new position - old position (XZ). Windows and fades stay local.
@export var noise_offset := Vector2.ZERO:
	set(v): noise_offset = v; _queue()
@export var seed := 7:
	set(v): seed = v; _queue()
@export var flat_areas: Array[Rect2] = []:
	set(v): flat_areas = v; _queue()
@export var flat_height := -0.03:
	set(v): flat_height = v; _queue()
@export var flat_falloff := 12.0:
	set(v): flat_falloff = v; _queue()
@export var holes: Array[Rect2] = []:
	set(v): holes = v; _queue()
@export_group("Shape")
## Direction the storm wind blows toward (world X, Z); keep it the Weather look's precip_wind x, z.
## Dunes, sastrugi, scoops and the ground shader's streaks all lie along it.
@export var wind := Vector2(12, 3.5):
	set(v): wind = v; _queue()
## Whaleback drifts ~70 m long and ~20 m across, along the wind (m). Try 0.8.
## dunes, sastrugi and hollows change the walkable ground: re-check waypoints with `walk` after.
@export var dunes := 0.0:
	set(v): dunes = v; _queue()
## Wind-carved ridges ~10 m long, ~3 m across (m). Only drawn when `cell` <= 1. Try 0.12.
@export var sastrugi := 0.0:
	set(v): sastrugi = v; _queue()
## Odd shallow scoops ~30-40 m wide (depth, m). Try 1.0.
@export var hollows := 0.0:
	set(v): hollows = v; _queue()
## Broad rises and dips (~250 m across) beyond the walkable square, growing outward from its edge
## (m). Visual only: the walkable ground and its collision are untouched.
@export var far_relief := 8.0:
	set(v): far_relief = v; _queue()
## The shape above fades to nothing within this many metres of flat_areas and holes.
@export var relief_margin := 18.0:
	set(v): relief_margin = v; _queue()
## Strength of the baked ground tone (hollows darker and cooler, crests brighter); 0 = none.
@export_range(0.0, 2.0) var tone := 1.0:
	set(v): tone = v; _queue()
## Far skirt cells grow by this factor per step; lower keeps more shape at distance (more triangles).
@export_range(1.1, 1.5) var skirt_growth := 1.2:
	set(v): skirt_growth = v; _queue()
@export_group("")
## Let the walkable mesh cast sun shadows (long low-sun shadows behind swells; costs a shadow pass
## of the ground mesh). Also keeps a sun from lighting anything buried under the ground.
@export var cast_shadows := false:
	set(v): cast_shadows = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
@export var footstep := "snow":
	set(v): footstep = v; set_meta("footstep", v)

var _queued := false
var _n1 := FastNoiseLite.new()
var _n2 := FastNoiseLite.new()
var _nd := FastNoiseLite.new()   # dunes
var _ns := FastNoiseLite.new()   # sastrugi
var _nh := FastNoiseLite.new()   # hollows
var _nf := FastNoiseLite.new()   # far relief
var _wd := Vector2(1, 0)
var _half := 80.0
var _skirt_rid := RID()
var _skirt_mesh: ArrayMesh


func _enter_tree() -> void:
	add_to_group("snowfield")
	_setup_noise()


func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild()
	# harness `plan` renders look straight down with an orthographic camera: leave the ground out,
	# or it covers every underground wing
	set_process(not Engine.is_editor_hint() and Harness.active)


var _plan_hidden := false


func _process(_dt: float) -> void:
	var cam := get_viewport().get_camera_3d()
	var plan := cam != null and cam.projection == Camera3D.PROJECTION_ORTHOGONAL
	if plan and visible:
		visible = false; _plan_hidden = true
	elif not plan and _plan_hidden:
		visible = true; _plan_hidden = false


func _setup_noise() -> void:
	_n1.seed = seed
	_n1.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_n1.frequency = 1.0 / 25.0
	_n1.fractal_octaves = 3
	_n2.seed = seed + 101
	_n2.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_n2.frequency = 1.0 / 150.0
	_n2.fractal_octaves = 2
	# the shape noises are sampled in wind-frame coordinates already divided by their scale
	for pair in [[_nd, 211, 2], [_ns, 307, 2], [_nh, 401, 1], [_nf, 503, 3]]:
		var n: FastNoiseLite = pair[0]
		n.seed = seed + int(pair[1])
		n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
		n.frequency = 1.0
		n.fractal_octaves = int(pair[2])
	_wd = wind.normalized() if wind.length() > 0.001 else Vector2(1, 0)
	_half = size * 0.5


## Ground height in WORLD space under a world point (used by SnowDrift to sit on the ground).
func ground_at(world: Vector3) -> float:
	var l := global_transform.affine_inverse() * world
	return (global_transform * Vector3(l.x, height_at(l.x, l.z), l.z)).y


func _notification(what: int) -> void:
	if what == NOTIFICATION_PREDELETE or what == NOTIFICATION_EXIT_TREE:
		_free_skirt()
	elif what == NOTIFICATION_ENTER_TREE and _skirt_mesh and not _skirt_rid.is_valid():
		_make_skirt_instance()
	elif what == NOTIFICATION_TRANSFORM_CHANGED and _skirt_rid.is_valid():
		RenderingServer.instance_set_transform(_skirt_rid, global_transform)
	elif what == NOTIFICATION_VISIBILITY_CHANGED and _skirt_rid.is_valid():
		RenderingServer.instance_set_visible(_skirt_rid, is_visible_in_tree())


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


## Ground height (local y) at local (x, z).
func height_at(x: float, z: float) -> float:
	return _sample(x, z).x


static func _rect_dist(r: Rect2, x: float, z: float) -> float:
	var dx := maxf(maxf(r.position.x - x, x - r.end.x), 0.0)
	var dz := maxf(maxf(r.position.y - z, z - r.end.y), 0.0)
	return sqrt(dx * dx + dz * dz)


## (height, tone) at local (x, z). Tone is the baked ground shade offset (0 = plain).
func _sample(x: float, z: float) -> Vector2:
	var ox := x + noise_offset.x   # noise coordinates
	var oz := z + noise_offset.y
	var h := _n1.get_noise_2d(ox, oz) * relief + _n2.get_noise_2d(ox, oz) * swell
	var d := INF
	for r in flat_areas: d = minf(d, _rect_dist(r, x, z))
	var dh := INF   # to the nearest hole edge
	for r in holes:
		var e := _rect_dist(r, x, z)
		if e == 0.0:   # inside: distance to its edge
			e = minf(minf(x - r.position.x, r.end.x - x), minf(z - r.position.y, r.end.y - z))
		dh = minf(dh, e)
	var t := 0.0
	var k := smoothstep(0.0, relief_margin, minf(d, dh)) if relief_margin > 0.0 else 1.0
	if k > 0.0:
		var u := ox * _wd.x + oz * _wd.y     # along the wind
		var v := -ox * _wd.y + oz * _wd.x    # across
		var cheb := maxf(absf(x), absf(z))
		if dunes > 0.0:
			var w := 1.0 - smoothstep(_half + 40.0, _half + 120.0, cheb)
			if w > 0.0:
				# meandering whalebacks: across-wind coordinate warped along the wind
				var nd := _nd.get_noise_2d(u / 70.0, v / 20.0 + _nd.get_noise_2d(u / 160.0 + 40.0, v / 160.0) * 0.6)
				h += nd * dunes * w * k
				t += nd * 0.09 * w * minf(dunes / 0.8, 1.5)
		if sastrugi > 0.0 and cell <= 1.0:
			var w := 1.0 - smoothstep(_half - 12.0, _half, cheb)
			if w > 0.0:
				var ns := _ns.get_noise_2d(u / 10.0, v / 3.0)
				h += ns * sastrugi * w * k
				t += ns * 0.02 * w
		if hollows > 0.0:
			var w := 1.0 - smoothstep(_half + 150.0, _half + 300.0, cheb)
			if w > 0.0:
				var hv := smoothstep(0.35, 0.75, _nh.get_noise_2d(u / 55.0, v / 35.0))
				h -= hv * hv * (3.0 - 2.0 * hv) * hollows * w * k
				t -= hv * 0.16 * w * minf(hollows, 1.5)
		t *= k
	if far_relief > 0.0:
		var w := smoothstep(_half, _half + 120.0, maxf(absf(x), absf(z)))
		if w > 0.0:
			var nf := _nf.get_noise_2d(ox / 260.0, oz / 260.0)
			h += nf * far_relief * w * k
			t += nf * 0.06 * w * k
	# sink toward the horizon so its edge is below eye level; not inside flat areas (they stay at
	# flat_height however far they reach), blended over flat_falloff like the relief
	var r2 := (x * x + z * z) / (horizon * horizon)
	h -= r2 * horizon * 0.012
	if not flat_areas.is_empty():
		var m := smoothstep(0.0, flat_falloff, d)
		h = lerpf(flat_height, h, m)
		t *= m
	return Vector2(h, t * tone)


## Grid axis plus a line at every hole edge along this axis (0 = x, 1 = z), so cuts are straight.
func _axis_with_holes(base: PackedFloat32Array, along_z: bool) -> PackedFloat32Array:
	if holes.is_empty(): return base
	var cuts := PackedFloat32Array()
	for r in holes:
		var a := r.position.y if along_z else r.position.x
		var b := r.end.y if along_z else r.end.x
		cuts.append(a); cuts.append(b)
	# overlapping or abutting holes share edges: one line per edge, or the grid gets zero-width strips
	cuts.sort()
	var uniq := PackedFloat32Array()
	for c in cuts:
		if uniq.is_empty() or c - uniq[uniq.size() - 1] > 0.01: uniq.append(c)
	cuts = uniq
	var out := PackedFloat32Array()
	for v in base:
		var near := false
		for c in cuts:
			if absf(v - c) < 0.15: near = true
		if not near: out.append(v)
	for c in cuts:
		if c > base[0] and c < base[base.size() - 1]: out.append(c)
	out.sort()
	return out


func _in_hole(x: float, z: float) -> bool:
	for r in holes:
		if x > r.position.x and x < r.end.x and z > r.position.y and z < r.end.y: return true
	return false


func _axis() -> PackedFloat32Array:
	## Grid lines: uniform `cell` inside +-size/2, then growing x1.3 per step out to the horizon.
	var half := size * 0.5
	var n := maxi(1, ceili(half / cell))
	var step := half / n
	var pos := PackedFloat32Array()
	for i in range(-n, n + 1):
		pos.append(i * step)
	var s := step
	var x := half
	var outer := PackedFloat32Array()
	while x < horizon:
		s *= skirt_growth
		x = minf(x + s, horizon)
		outer.append(x)
	var out := PackedFloat32Array()
	for i in range(outer.size() - 1, -1, -1): out.append(-outer[i])
	out.append_array(pos)
	out.append_array(outer)
	return out


func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.has_meta("_snowfield"): c.free()
	_free_skirt()
	_setup_noise()
	var mat := _ground_material()

	var base := _axis()
	var ax := _axis_with_holes(base, false)   # x lines
	var az := _axis_with_holes(base, true)    # z lines
	var na := ax.size()
	var nz := az.size()
	var half := size * 0.5 + 0.001
	var inner := []
	var outer := []
	for side in [inner, outer]:
		side.append(PackedVector3Array()); side.append(PackedVector3Array()); side.append(PackedInt32Array())
		side.append(PackedColorArray())
	# per-vertex data shared by both meshes
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var cols := PackedColorArray()
	verts.resize(na * nz); norms.resize(na * nz); cols.resize(na * nz)
	for j in nz:
		for i in na:
			var x := ax[i]; var z := az[j]
			var st := _sample(x, z)
			verts[j * na + i] = Vector3(x, st.x, z)
			var g := 1.0 + st.y
			# darker shades lean cool (blue sky light in the scoops), brighter ones neutral
			cols[j * na + i] = Color(g - maxf(-st.y, 0.0) * 0.35, g - maxf(-st.y, 0.0) * 0.12, g, 1.0)
	# normals from the grid itself (central differences; one-sided at the border)
	for j in nz:
		for i in na:
			var i0 := maxi(i - 1, 0); var i1 := mini(i + 1, na - 1)
			var j0 := maxi(j - 1, 0); var j1 := mini(j + 1, nz - 1)
			var hx := (verts[j * na + i1].y - verts[j * na + i0].y) / (ax[i1] - ax[i0])
			var hz := (verts[j1 * na + i].y - verts[j0 * na + i].y) / (az[j1] - az[j0])
			norms[j * na + i] = Vector3(-hx, 1.0, -hz).normalized()
	var remap_in := {}
	var remap_out := {}
	for j in nz - 1:
		for i in na - 1:
			var cx := (ax[i] + ax[i + 1]) * 0.5
			var cz := (az[j] + az[j + 1]) * 0.5
			if _in_hole(cx, cz): continue
			var is_in := absf(cx) < half and absf(cz) < half
			var side: Array = inner if is_in else outer
			var remap: Dictionary = remap_in if is_in else remap_out
			var q := [j * na + i, j * na + i + 1, (j + 1) * na + i + 1, (j + 1) * na + i]
			var idx := []
			for k in q:
				if not remap.has(k):
					remap[k] = side[0].size()
					side[0].append(verts[k]); side[1].append(norms[k]); side[3].append(cols[k])
				idx.append(remap[k])
			side[2].append_array(PackedInt32Array([idx[0], idx[1], idx[2], idx[0], idx[2], idx[3]]))
	var mesh_in := _mesh(inner, mat)
	var mi := MeshInstance3D.new()
	mi.set_meta("_snowfield", true)
	mi.mesh = mesh_in
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi, false, Node.INTERNAL_MODE_FRONT)

	var body := StaticBody3D.new()
	body.set_meta("_snowfield", true)
	body.set_meta("footstep", footstep)
	if not holes.is_empty():
		# collision: the walkable mesh itself (holes left open)
		var tri := ConcavePolygonShape3D.new()
		tri.set_faces(mesh_in.get_faces() if mesh_in.get_surface_count() > 0 else PackedVector3Array())
		var tcs := CollisionShape3D.new()
		tcs.shape = tri
		body.add_child(tcs)
		add_child(body, false, Node.INTERNAL_MODE_FRONT)
		_skirt_mesh = _mesh(outer, mat)
		if is_inside_tree():
			_make_skirt_instance()
		return
	# collision: 1 m heightmap over the walkable square
	var hn := int(ceil(size)) + 1
	var hm := HeightMapShape3D.new()
	hm.map_width = hn
	hm.map_depth = hn
	var data := PackedFloat32Array()
	data.resize(hn * hn)
	var o := (hn - 1) * 0.5
	for j in hn:
		for i in hn:
			data[j * hn + i] = height_at(i - o, j - o)
	hm.map_data = data
	var cs := CollisionShape3D.new()
	cs.shape = hm
	body.add_child(cs)
	add_child(body, false, Node.INTERNAL_MODE_FRONT)

	_skirt_mesh = _mesh(outer, mat)
	if is_inside_tree():
		_make_skirt_instance()


const SNOW_SHARED := "res://assets/shared/materials/snow.tres"
const SNOWFIELD_MAT := "res://assets/shared/materials/snowfield.tres"


## The ground material: `material` if set to anything but the shared snow.tres; otherwise
## snowfield.tres (wind-aligned shader). A ShaderMaterial with a `wind` parameter gets a copy with
## this node's wind; any other material gets the baked tone through vertex colour where it can.
func _ground_material() -> Material:
	var m: Material = material
	if m == null or m.resource_path == SNOW_SHARED:
		m = load(SNOWFIELD_MAT)
	if m is ShaderMaterial:
		var sm := m as ShaderMaterial
		if sm.get_shader_parameter("wind") != null and sm.get_shader_parameter("wind") != wind:
			sm = sm.duplicate()
			sm.set_shader_parameter("wind", wind)
		return sm
	if m is BaseMaterial3D and tone > 0.0 and not (m as BaseMaterial3D).vertex_color_use_as_albedo:
		var bm := (m as BaseMaterial3D).duplicate() as BaseMaterial3D
		bm.vertex_color_use_as_albedo = true
		return bm
	return m


func _mesh(side: Array, mat: Material) -> ArrayMesh:
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = side[0]
	arr[Mesh.ARRAY_NORMAL] = side[1]
	arr[Mesh.ARRAY_INDEX] = side[2]
	arr[Mesh.ARRAY_COLOR] = side[3]
	var m := ArrayMesh.new()
	if (side[2] as PackedInt32Array).is_empty(): return m
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	m.surface_set_material(0, mat)
	return m


func _make_skirt_instance() -> void:
	if _skirt_mesh == null or _skirt_mesh.get_surface_count() == 0: return
	_skirt_rid = RenderingServer.instance_create2(_skirt_mesh.get_rid(), get_world_3d().scenario)
	RenderingServer.instance_set_transform(_skirt_rid, global_transform)
	RenderingServer.instance_geometry_set_cast_shadows_setting(_skirt_rid, RenderingServer.SHADOW_CASTING_SETTING_OFF)
	set_notify_transform(true)


func _free_skirt() -> void:
	if _skirt_rid.is_valid():
		RenderingServer.free_rid(_skirt_rid)
		_skirt_rid = RID()
