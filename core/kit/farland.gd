@tool
class_name FarLand
extends Node3D
## Land the player sees but never walks on, 0.5-3.5 km out: mountain ranges, ridgelines, headlands
## and islands in `layers` concentric bands around this node (a full ring or an arc of `arc` degrees
## centred on `arc_center`: 0 = -Z, clockwise from above, as Treeline). Each band is one lit, untextured
## mesh (one draw, no shadows, no collision) whose foot sits at `base`, below the sea and the Terrain's
## far skirt, so it rises out of whatever is there with no seam. Real geometry at real distance, so
## parallax is right from anywhere on the walkable ground. Aerial perspective (bluing and fading with
## distance, paler far ridges) comes from the look's fog: the vista_* presets use exponential fog with
## fog_aerial_perspective, which tints distant land toward the sky behind it.
##  - Layer i of n sits at a radius between `radius` and `far_radius` (geometric steps), its crest
##    `height.x` .. `height.y` m high, its radial depth `depth_ratio` x its radius.
##  - `coverage` (nearest, farthest): share of the arc that is land; below 1 the band breaks into
##    separate hills, headlands and islands with sea (or plain) between them.
##  - `ridged`: 0 rolling downs, 1 sharp alpine ridges. `cliff`: 0 symmetric, 1 a steep face toward
##    the centre (sea cliffs, escarpments). Steep faces turn to `rock_color`; `snow_line` caps peaks
##    (bare rock and scree in the `rock_band` metres below it, forest/grass tones under that).
##  - Proportions: tall layers grow inward so the face toward the viewer averages about 35 degrees
##    (`front_run` x height of run; less with `cliff`), and their features along the arc grow with
##    height, so 1500 m peaks read as massifs, not needles. The back slope stays short (unseen).
##  - Haze: `haze_height` thins the look's fog with altitude (an exponential atmosphere of that scale
##    height), so snow and ridgelines stay clear above hazy valleys; `backlit` clears it toward a low
##    sun or moon (found automatically: the scene's DirectionalLight3D), so ranges toward the glare
##    stand dark in silhouette instead of fading pale. Both work by shortening the distance the fog
##    sees in the vertex shader (core/look/farland.gdshader); the picture's depth order is unchanged.
## Keep `far_radius` under ~3500 m: the player camera's far plane is 4000 m. Sits beside Treeline (a
## wooded shore at 50-150 m); FarLand is everything beyond it. docs/fast-levels/OUTDOORS.md "Vistas".

@export var radius := 900.0:
	set(v): radius = v; _queue()
@export var far_radius := 3000.0:
	set(v): far_radius = v; _queue()
@export_range(1, 6) var layers := 3:
	set(v): layers = v; _queue()
## Crest height ceiling (m above y 0) of the nearest and the farthest layer (most crests reach 50-80 %).
@export var height := Vector2(70.0, 420.0):
	set(v): height = v; _queue()
@export_range(0.05, 0.8) var depth_ratio := 0.3:
	set(v): depth_ratio = v; _queue()
@export_range(0.0, 360.0) var arc := 360.0:
	set(v): arc = v; _queue()
@export var arc_center := 0.0:
	set(v): arc_center = v; _queue()
## Degrees over which the land sinks into the sea at both ends of an arc.
@export var taper_deg := 15.0:
	set(v): taper_deg = v; _queue()
## Share of the arc that is land, nearest and farthest layer.
@export var coverage := Vector2(0.6, 1.0):
	set(v): coverage = v; _queue()
@export_range(0.0, 1.0) var ridged := 0.6:
	set(v): ridged = v; _queue()
@export_range(0.0, 1.0) var cliff := 0.0:
	set(v): cliff = v; _queue()
## Size of the hills along the band, as a multiple of the default (larger = broader massifs).
@export_range(0.25, 4.0) var feature_scale := 1.0:
	set(v): feature_scale = v; _queue()
## Local y of the bands' foot: keep it below the water and the Terrain's far skirt (-36 m at 3 km).
@export var base := -45.0:
	set(v): base = v; _queue()
@export var seed := 5:
	set(v): seed = v; _queue()
## Horizontal run of the face toward the centre, as a multiple of the crest height (1.4 = about 35
## degrees on average). Bands whose `depth_ratio` is too shallow for their height grow inward.
@export_range(0.3, 4.0) var front_run := 1.4:
	set(v): front_run = v; _queue()
@export_group("Haze")
## Scale height (m) of the haze: fog thins with altitude above the camera, so peaks stand clear of
## hazy valleys. 0 = the look's fog as is (uniform).
@export var haze_height := 1100.0:
	set(v): haze_height = v; _queue()
## 0..1: how much the haze clears looking toward a low sun or moon, so backlit ranges silhouette.
@export_range(0.0, 1.0) var backlit := 0.9:
	set(v): backlit = v; _queue()
@export_group("Colour")
## Albedo of the nearest and the farthest layer (fog and aerial perspective do the rest).
@export var color := Color(0.3, 0.36, 0.24):
	set(v): color = v; _queue()
@export var far_color := Color(0.36, 0.38, 0.36):
	set(v): far_color = v; _queue()
@export var rock_color := Color(0.45, 0.43, 0.4):
	set(v): rock_color = v; _queue()
## World height (m) above which peaks carry snow; 0 = none.
@export var snow_line := 0.0:
	set(v): snow_line = v; _queue()
## Metres below the snow line that are bare rock and scree (above the forest and grass).
@export var rock_band := 260.0:
	set(v): rock_band = v; _queue()
@export_group("Mesh")
## Degrees per segment along the arc (0.3 = ~5 px per segment at 1600 px wide).
@export_range(0.1, 2.0) var segment_deg := 0.3:
	set(v): segment_deg = v; _queue()
@export_range(6, 40) var rows := 16:
	set(v): rows = v; _queue()
@export_group("")

const SHADER := preload("res://core/look/farland.gdshader")
## Outer limit of any band (m): the player camera's far plane is 4000 m.
const FAR_LIMIT := 3800.0
var _queued := false
var _relief := FastNoiseLite.new()
var _smooth := FastNoiseLite.new()
var _gaps := FastNoiseLite.new()
var _mats: Array[ShaderMaterial] = []
var _sun: DirectionalLight3D = null
var _sun_dir := Vector3(0, -1, 0)
var _sun_t := 0.0


func _ready() -> void:
	_rebuild()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


## The light the haze clears toward: the scene's first visible DirectionalLight3D (Weather's _Sun).
## Polled, so time_drift, Weather transitions and sun_azimuth are followed.
func _process(delta: float) -> void:
	_sun_t -= delta
	if _sun_t <= 0.0 and not is_instance_valid(_sun):
		_sun_t = 3.0
		# the whole tree (the place may sit in a SubViewport), lights of this world only
		var root: Node = get_tree().edited_scene_root if Engine.is_editor_hint() else get_tree().root
		if root:
			for n in root.find_children("*", "DirectionalLight3D", true, false):
				if n.get_world_3d() == get_world_3d():
					_sun = n
					break
	var d := Vector3(0, -1, 0)
	if is_instance_valid(_sun) and _sun.is_visible_in_tree() and _sun.light_energy > 0.0:
		d = _sun.global_basis.z.normalized()
	if d.distance_squared_to(_sun_dir) > 1e-8:
		_sun_dir = d
		for m in _mats: m.set_shader_parameter("sun_dir", d)


func _dir(a_deg: float) -> Vector3:
	var a := deg_to_rad(a_deg)
	return Vector3(sin(a), 0.0, -cos(a))


func _rebuild() -> void:
	_queued = false
	_mats.clear()
	for c in get_children(true):
		if c.has_meta("_farland"): c.free()
	_relief.seed = seed
	_relief.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_relief.fractal_type = FastNoiseLite.FRACTAL_RIDGED
	_relief.fractal_octaves = 5
	_relief.fractal_gain = 0.5
	_smooth.seed = seed + 17
	_smooth.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_smooth.fractal_type = FastNoiseLite.FRACTAL_FBM
	_smooth.fractal_octaves = 4
	_gaps.seed = seed + 31
	_gaps.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_gaps.fractal_octaves = 2
	for i in layers:
		_make_layer(i)


## 1 inside the arc, 0 at its ends (smooth over taper_deg).
func _taper(a_deg: float) -> float:
	if arc >= 359.9: return 1.0
	var k := clampf((arc * 0.5 - absf(a_deg - arc_center)) / maxf(taper_deg, 0.1), 0.0, 1.0)
	return k * k * (3.0 - 2.0 * k)


func _make_layer(i: int) -> void:
	var t := 0.0 if layers == 1 else float(i) / (layers - 1)
	var R := radius * pow(far_radius / maxf(radius, 1.0), t)
	var H := lerpf(height.x, height.y, t)
	var D0 := R * depth_ratio
	var cov := lerpf(coverage.x, coverage.y, t)
	# run of the face toward the centre per metre of height (a cliff keeps its steep face)
	var lf_k := front_run * (1.0 - cliff)
	# nominal band depth: grows with height, so tall ranges are broad massifs, not needles
	var Dn := maxf(D0, H * lf_k + D0 * 0.55)
	var freq := 1.3 / (Dn * feature_scale)
	_relief.frequency = freq
	_smooth.frequency = freq * 0.7
	# land masses along the arc: about 25-50 degrees across; also the massif envelope of a full range
	# (broader for tall layers near the centre, so a massif's ends slope down instead of standing as walls)
	_gaps.frequency = 0.03 / feature_scale * clampf(R * 0.25 / maxf(H, 1.0), 0.3, 1.0)
	var seg := maxi(8, int(ceil(arc / segment_deg)))
	# rows across the band: one per ~4 % of the radius (55 m at 1.3 km, 130 m at 3.3 km), at least `rows`
	var nrows := clampi(int(ceil(Dn / maxf(R * 0.04, 40.0))), rows, maxi(rows, 40))
	var nr := nrows + 1
	var verts := PackedVector3Array()
	var cols := PackedColorArray()
	verts.resize((seg + 1) * nr)
	cols.resize((seg + 1) * nr)
	var albedo := color.lerp(far_color, t).srgb_to_linear()   # vertex colours reach the shader as-is
	var off := float(i) * 97.0
	var th := 1.0 - cov
	var hs := PackedFloat32Array()   # relief 0..1 per vertex
	var es := PackedFloat32Array()   # profile weight per vertex
	hs.resize(verts.size())
	es.resize(verts.size())
	for s in seg + 1:
		var a := arc_center + (float(s) / seg - 0.5) * arc
		var dir := _dir(a)
		var g := clampf((_gaps.get_noise_1d(a + off * 3.0) + 0.7) / 1.4, 0.0, 1.0)   # 0..1 along the arc
		# m: 0 = sea between land masses, rising over several degrees to a domed middle
		var m := 0.0
		if cov >= 0.999: m = lerpf(0.45, 1.0, smoothstep(0.1, 0.9, g))
		else: m = smoothstep(th - 0.04, th + 0.3, g)
		m *= _taper(a)
		# crest position across the band wanders; `cliff` pulls it to the near edge
		var uc := clampf(lerpf(0.45, 0.14, cliff) + _smooth.get_noise_2d(a * 3.0, off) * 0.08, 0.08, 0.7)
		var rc := R - D0 * 0.5 + uc * D0
		# the front foot reaches inward far enough for the crest's height (never nearer than 0.4 R);
		# the back slope keeps the band's own depth (it is hidden from the centre)
		var Hc := H * maxf(m, 0.3)
		var r0 := maxf(minf(R - D0 * 0.5, rc - Hc * lf_k), R * 0.4)
		var r1 := minf(R + D0 * 0.5, FAR_LIMIT)
		rc = clampf(rc, r0 + 1.0, r1 - 1.0)
		# one row on the crest line, the rest shared by the two slopes in proportion to their run
		var nf := clampi(roundi(nrows * (rc - r0) / (r1 - r0)), 2, nrows - 2)
		for j in nr:
			var front := j <= nf
			var r := lerpf(r0, rc, float(j) / nf) if front else lerpf(rc, r1, float(j - nf) / (nrows - nf))
			var p := dir * r
			var e := (r - r0) / (rc - r0) if front else (r1 - r) / (r1 - rc)
			e = clampf(e, 0.0, 1.0)
			if front and cliff > 0.0: e = lerpf(e * e * (3.0 - 2.0 * e), sqrt(e), cliff)
			else: e = e * e * (3.0 - 2.0 * e)
			var rn := clampf((_relief.get_noise_2d(p.x + off, p.z) + 1.0) * 0.5, 0.0, 1.0)
			var sn := clampf((_smooth.get_noise_2d(p.x, p.z + off) * 1.4 + 1.0) * 0.5, 0.0, 1.0)
			var h := pow(lerpf(sn, rn, ridged), 1.4)
			h = (0.2 + 0.8 * h) * m
			hs[s * nr + j] = h
			es[s * nr + j] = e * minf(m * 4.0, 1.0)
			verts[s * nr + j] = p
			var v := 0.8 + 0.4 * sn
			cols[s * nr + j] = Color(albedo.r * v, albedo.g * v, albedo.b * v)
	# `height` is the ceiling: the relief noise puts most crests at 50-80 % of it (kept as it was, so
	# existing places keep their skylines)
	for k in verts.size():
		verts[k].y = lerpf(base, H * hs[k], es[k])
	# no face along the arc steeper than about 55 degrees (massif ends, ridged spikes): two passes
	var dth := deg_to_rad(arc / seg) * 1.43
	for j in nr:
		var rr := Vector2(verts[j].x, verts[j].z).length()
		var lim := rr * dth
		for s in range(1, seg + 1):
			var k := s * nr + j
			verts[k].y = minf(verts[k].y, verts[k - nr].y + lim)
		for s in range(seg - 1, -1, -1):
			var k := s * nr + j
			verts[k].y = minf(verts[k].y, verts[k + nr].y + lim)
	# Normals: across the arc over about the same distance as one row, so the long, thin quads
	# don't shade as vertical streaks (fine relief along the arc still shapes the skyline).
	var tan_sp := R * deg_to_rad(arc / seg)
	var stride := clampi(roundi((Dn / nrows) / maxf(tan_sp, 0.01)), 1, 8)
	var normals := PackedVector3Array()
	normals.resize(verts.size())
	for s in seg + 1:
		for j in nr:
			var s0 := maxi(s - stride, 0); var s1 := mini(s + stride, seg)
			var j0 := maxi(j - 1, 0); var j1 := mini(j + 1, nrows)
			var ta := verts[s1 * nr + j] - verts[s0 * nr + j]
			var tb := verts[s * nr + j1] - verts[s * nr + j0]
			var n := tb.cross(ta).normalized()
			if n.y < 0.0: n = -n
			normals[s * nr + j] = n
	var idx := PackedInt32Array()
	idx.resize(seg * nrows * 6)
	var w := 0
	for s in seg:
		for j in nrows:
			var a0 := s * nr + j
			var a1 := a0 + 1
			var b0 := a0 + nr
			var b1 := b0 + 1
			for q in [a0, b1, a1, a0, b0, b1]:
				idx[w] = q; w += 1
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = normals
	arr[Mesh.ARRAY_COLOR] = cols
	arr[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("rock_color", rock_color)
	mat.set_shader_parameter("snow_line", snow_line)
	mat.set_shader_parameter("rock_band", rock_band)
	mat.set_shader_parameter("haze_height", haze_height)
	mat.set_shader_parameter("backlit", backlit)
	mat.set_shader_parameter("sun_dir", _sun_dir)
	_mats.append(mat)
	var mi := MeshInstance3D.new()
	mi.set_meta("_farland", true)
	mi.name = "_Layer%d" % i
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	add_child(mi, false, Node.INTERNAL_MODE_FRONT)
