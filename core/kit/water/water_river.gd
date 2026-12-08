class_name WaterRiver
extends Node3D
## A river or stream along a polyline (docs/recipes/water.md): a ribbon that follows the ground down its
## course, flowing from the first point to the last.
##  - Course: `points` (local XZ; y is ignored when there is a terrain) smoothed through a Catmull-Rom
##    spline and cut into cross-sections every `step` m, `lanes` quads across, `width` m wide (or
##    `widths`, one per point) plus `overlap` beyond each bank, so the banks cut the ribbon and the
##    depth fade hides the cut.
##  - Surface: the bed (lowest ground across the middle half) + `depth`, then a pass from the mouth up:
##    the surface never rises downstream, and a dip fills as a pool up to the next lip (at most
##    `max_pool` m). Where the ground across a section is not carved (a side slope, a flat field), each
##    vertex is also held within a few cm of the ground towards the edges, so an uncarved bed gives a
##    shallow sheet draped on the ground with soft edges instead of a ribbon floating in the air.
##  - Ends: a first point inside a WaterLake starts the river at the lake's level and fades it in as it
##    leaves (`fade_in` m); a last point inside a WaterLake or the Terrain's sea brings it down to that
##    level and fades it out over `fade_out` m on the water, so it meets the lake or sea without a seam.
##    A WaterFall within 4 m of the last point takes over at the lip (no fade).
##  - Flow: speed `speed` m/s on the level, faster where steeper; normals and foam scroll downstream at
##    the local speed (river.gdshader: UV.y is travel time, so nothing pulses or tears), streaks stretch
##    in fast water, white water where the surface slope passes `white_slope` and for a few metres below.
##    Bends are banked a little (superelevation).
## Wading: no collision; the bed is the terrain. Keep `depth` <= ~0.5 and every reach is a ford. Deeper
## water needs a WaterLake (pool) with wade walls, or the terrain to keep people out.
## Sound: a sound_stream every `sound_spacing` m along the course (louder in white water), at most 16.
## Cost: one alpha-blended draw, ~2 x lanes triangles per `step` m.
## Builds once, deferred, after the Terrain and the lakes. Don't rotate or scale the node.

@export var points := PackedVector3Array()
@export var width := 3.0
## Optional width per point (m); empty = `width` everywhere.
@export var widths := PackedFloat32Array()
## Water over the bed at the centreline (m).
@export var depth := 0.3
@export var step := 1.0
@export var lanes := 6
## The ribbon reaches this share of the half width beyond each bank.
@export var overlap := 0.4
@export var max_pool := 1.2
@export var fade_in := 4.0
@export var fade_out := 6.0
## m/s on the level; steeper water runs faster (up to ~5 m/s).
@export var speed := 0.9
## Surface slope where white water starts / is full.
@export var white_slope := Vector2(0.08, 0.32)
## m between sound_stream points; 0 = none.
@export var sound_spacing := 20.0
@export var terrain: NodePath
@export_group("Look")
@export var shallow_color := Color(0.13, 0.11, 0.07)
@export var deep_color := Color(0.03, 0.045, 0.045)
@export var clarity := 0.9
## Drifting foam streaks on smooth water (0 = none).
@export var foam_amount := 1.0
@export var land_reflect := 1.0
@export_group("")

const SHADER := preload("res://core/kit/water/river.gdshader")
const FOAM := preload("res://core/kit/water/textures/foam.png")
const STREAKS := preload("res://core/kit/water/textures/streaks.png")
const SOUND := "res://assets/shared/prefabs/ambient/sound_stream.tscn"

var _built := false
var _g: WaterGround
var _end := Vector3.ZERO
var _end_dir := Vector3.FORWARD
var _end_w := 3.0
var length := 0.0


func _ready() -> void:
	if Engine.is_editor_hint(): return
	add_to_group("water_river")
	build.call_deferred()


## World position of the surface at the last point, the flow direction there, and the width there.
func end_point() -> Vector3:
	build(); return _end


func end_dir() -> Vector3:
	build(); return _end_dir


func end_width() -> float:
	build(); return _end_w


static func _cr(p0: Vector2, p1: Vector2, p2: Vector2, p3: Vector2, t: float) -> Vector2:
	var t2 := t * t
	var t3 := t2 * t
	return 0.5 * ((2.0 * p1) + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2 + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3)


func _lake_at(p: Vector3) -> WaterLake:
	for n in get_tree().get_nodes_in_group("water_lake"):
		var l := n as WaterLake
		if l and l.contains(p): return l
	return null


func build() -> void:
	if _built: return
	_built = true
	if points.size() < 2: return
	_g = WaterGround.find(self, terrain)
	# ---- dense course (Catmull-Rom), then cross-sections every `step` m
	var P: Array[Vector2] = []
	for p in points:
		var w := to_global(p)
		P.append(Vector2(w.x, w.z))
	var dense: Array[Vector2] = []
	var du: Array[float] = []   # point parameter (k + t), for `widths`
	for k in P.size() - 1:
		var p0 := P[maxi(k - 1, 0)]
		var p3 := P[mini(k + 2, P.size() - 1)]
		var n := maxi(2, int(P[k].distance_to(P[k + 1]) / 0.25))
		for i in n:
			var t := float(i) / n
			dense.append(_cr(p0, P[k], P[k + 1], p3, t))
			du.append(k + t)
	dense.append(P[-1]); du.append(P.size() - 1)
	var C: Array[Vector2] = [dense[0]]
	var U: Array[float] = [du[0]]
	var acc := 0.0
	for i in range(1, dense.size()):
		acc += dense[i].distance_to(dense[i - 1])
		if acc >= step or i == dense.size() - 1:
			C.append(dense[i]); U.append(du[i]); acc = 0.0
	var n := C.size()
	if n < 3: return
	var S := PackedFloat32Array(); S.resize(n)
	var W := PackedFloat32Array(); W.resize(n)
	var sd: Array[Vector2] = []   # side (unit, XZ)
	var s := PackedFloat32Array(); s.resize(n)
	for i in n:
		var d := (C[mini(i + 1, n - 1)] - C[maxi(i - 1, 0)]).normalized()
		sd.append(Vector2(-d.y, d.x))
		s[i] = 0.0 if i == 0 else s[i - 1] + C[i].distance_to(C[i - 1])
		var wi := width
		if widths.size() == points.size():
			var k := mini(int(U[i]), widths.size() - 2)
			wi = lerpf(widths[k], widths[k + 1], U[i] - k)
		W[i] = wi
	length = s[n - 1]
	# ---- ends: a lake or the sea
	var src := _lake_at(Vector3(C[0].x, 0, C[0].y))
	var mouth := _lake_at(Vector3(C[n - 1].x, 0, C[n - 1].y))
	var end_level := -INF
	if mouth: end_level = mouth.level() + 0.02
	elif _g.ground_below_sea(C[n - 1]): end_level = _g.sea_level() + 0.06
	var fall: Node3D = null
	for f in get_tree().get_nodes_in_group("water_fall"):
		var fp := (f as Node3D).global_position
		if Vector2(fp.x, fp.z).distance_to(C[n - 1]) < 4.0: fall = f; break
	# ---- surface
	var bed := PackedFloat32Array(); bed.resize(n)
	for i in n:
		var q := W[i] * 0.25
		bed[i] = minf(_g.h(C[i].x, C[i].y), minf(_g.h(C[i].x + sd[i].x * q, C[i].y + sd[i].y * q),
				_g.h(C[i].x - sd[i].x * q, C[i].y - sd[i].y * q)))
	S[n - 1] = maxf(bed[n - 1] + depth, end_level)
	for i in range(n - 2, -1, -1):
		var r := bed[i] + depth
		S[i] = minf(maxf(r, S[i + 1]), r + max_pool)
	if src:
		for i in n: S[i] = minf(S[i], src.level())
	# where the river is on a lake or the sea, it sits just on that surface
	var on_src := PackedByteArray(); on_src.resize(n)
	var on_mouth := PackedByteArray(); on_mouth.resize(n)
	for i in n:
		var p3 := Vector3(C[i].x, 0, C[i].y)
		on_src[i] = 1 if (src and src.contains(p3)) else 0
		# the sea: only where both banks are under it too (open water), so the ribbon covers the sea
		# plane inside a channel cut below sea level instead of fading out over it
		var q := sd[i] * W[i] * 0.9
		var wet_end := (mouth and mouth.contains(p3)) or (mouth == null and end_level > -INF
				and _g.ground_below_sea(C[i] + q) and _g.ground_below_sea(C[i] - q))
		on_mouth[i] = 1 if wet_end and i * 3 > n else 0
		if on_src[i]: S[i] = src.level() + 0.02
		if on_mouth[i]: S[i] = maxf(S[i], end_level)
	# ---- slope, white water, speed, travel time, fades
	var white := PackedFloat32Array(); white.resize(n)
	var vel := PackedFloat32Array(); vel.resize(n)
	var tau := PackedFloat32Array(); tau.resize(n)
	var fade := PackedFloat32Array(); fade.resize(n)
	var left := -1.0      # arc length where it leaves the source lake
	var enter := INF      # arc length where it reaches the mouth's water
	for i in n:
		if on_src[i]: left = s[i]
		if on_mouth[i] and enter == INF: enter = s[i]
	for i in n:
		var a := maxi(i - 2, 0)
		var b := mini(i + 2, n - 1)
		var sl := (S[a] - S[b]) / maxf(s[b] - s[a], 0.01)
		white[i] = smoothstep(white_slope.x, white_slope.y, sl)
		vel[i] = clampf(speed * (1.0 + 12.0 * sl), speed * 0.8, 5.0)
	for i in range(1, n):   # white water runs on a few metres below a step
		white[i] = maxf(white[i], white[i - 1] * exp(-(s[i] - s[i - 1]) / 5.0))
	for i in n:
		tau[i] = 0.0 if i == 0 else tau[i - 1] + (s[i] - s[i - 1]) * 2.0 / (vel[i] + vel[i - 1])
		# fade in on the source lake (it is fully there as it leaves), or over the first metres from a spring
		var fi := smoothstep(left - fade_in, left, s[i]) if left >= 0.0 else smoothstep(0.0, fade_in, s[i])
		var fo := 1.0
		if enter < INF: fo = 1.0 - smoothstep(enter, enter + fade_out, s[i])
		elif fall == null: fo = smoothstep(0.0, fade_out, length - s[i])
		fade[i] = fi * fo
	# ---- mesh
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var tans := PackedFloat32Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	var L := lanes + 1
	for i in n:
		var d2 := (C[mini(i + 1, n - 1)] - C[maxi(i - 1, 0)])
		var dy := S[mini(i + 1, n - 1)] - S[maxi(i - 1, 0)]
		var tan3 := Vector3(d2.x, dy, d2.y).normalized()
		# banking: the surface tilts into a bend by v^2 * curvature / g
		var ang := 0.0
		if i > 0 and i < n - 1:
			var d0 := (C[i] - C[i - 1]).normalized()
			var d1 := (C[i + 1] - C[i]).normalized()
			ang = d0.angle_to(d1) / maxf(s[i + 1] - s[i - 1], 0.01) * 2.0
		var bank := clampf(vel[i] * vel[i] * ang / 9.8, -0.06, 0.06)
		var side3 := Vector3(sd[i].x, 0.0, sd[i].y)
		var nrm := side3.cross(tan3).normalized()
		if nrm.y < 0.0: nrm = -nrm
		var hw := W[i] * 0.5
		for k in L:
			var t := float(k) / lanes * 2.0 - 1.0
			var o := t * hw * (1.0 + overlap)
			var px := C[i].x + sd[i].x * o
			var pz := C[i].y + sd[i].y * o
			var gv := _g.h(px, pz)
			var tt := absf(o) / hw
			var allow := lerpf(depth + max_pool, 0.03, smoothstep(0.3, 1.0 + overlap, tt))
			var y := minf(S[i] - bank * o, gv + allow)
			verts.append(to_local(Vector3(px, y, pz)))
			norms.append(nrm)
			tans.append_array(PackedFloat32Array([tan3.x, tan3.y, tan3.z, 1.0]))
			uv.append(Vector2(o, tau[i]))
			uv2.append(Vector2(y - gv, white[i]))
			cols.append(Color(fade[i], tt / (1.0 + overlap), 0.0, 1.0))
		if i > 0:
			var r0 := (i - 1) * L
			var r1 := i * L
			for k in lanes:
				idx.append_array(PackedInt32Array([r0 + k, r1 + k, r1 + k + 1, r0 + k, r1 + k + 1, r0 + k + 1]))
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_TANGENT] = tans
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_COLOR] = cols
	arr[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mi := MeshInstance3D.new()
	mi.name = "_Surface"
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mid := C[n >> 1]
	var mat := WaterGround.material(SHADER, self, _g, Vector3(mid.x, S[n >> 1], mid.y), {
		"foam_tex": FOAM, "streak_tex": STREAKS, "shallow_color": shallow_color, "deep_color": deep_color,
		"clarity": clarity, "foam_amount": foam_amount, "land_reflect": land_reflect})
	mat.render_priority = 1   # over a lake it runs into
	mi.material_override = mat
	add_child(mi)
	_end = Vector3(C[n - 1].x, S[n - 1], C[n - 1].y)
	var de := (C[n - 1] - C[n - 2]).normalized()
	_end_dir = Vector3(de.x, 0, de.y)
	_end_w = W[n - 1]
	if OS.get_environment("WANDER_WATER_DEBUG") != "":
		var prof := []
		for i in range(0, n, maxi(1, n / 12)):
			prof.append("%.0f:%.2f/%.1f%s" % [s[i], S[i], white[i], "" if fade[i] > 0.99 else "~%.1f" % fade[i]])
		print("WaterRiver %s: %.0f m, %d sections, source %s, mouth %s (end level %.2f), fall %s, %.1f s to run; s:surface/white~fade %s" % [
			name, length, n, src.name if src else "-", mouth.name if mouth else ("sea" if end_level > -INF else "-"), end_level,
			fall.name if fall else "-", tau[n - 1], " ".join(prof)])
	# ---- sound
	if sound_spacing > 0.0:
		var ps := load(SOUND) as PackedScene
		var next := minf(sound_spacing * 0.5, length * 0.5)
		var count := 0
		for i in n:
			if s[i] < next or fade[i] < 0.5: continue
			if count >= 16: break
			var sp := ps.instantiate() as Node3D
			sp.name = "_Sound%d" % count
			if sp is AudioStreamPlayer3D:
				(sp as AudioStreamPlayer3D).volume_db += 4.0 * white[i]
			add_child(sp)
			sp.global_position = Vector3(C[i].x, S[i], C[i].y)
			count += 1
			next = s[i] + sound_spacing
