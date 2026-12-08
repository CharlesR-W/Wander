@tool
extends Relic
## adv-isles only: the stone stair that winds up round the spire (concept dream-isles-1, centre).
## The node sits at the spire's origin (same position, no turn). The stair climbs from local y `y0` to
## `y1` at a steady `grade`, starting at `a0` degrees (from +X toward +Z) and turning by `turn` (+1 or
## -1), hugging the rock: its inner edge is `clearance` m off the face (FloatingIsland.wall_at, the
## widest rock in a window round each point, smoothed), so it swings in and out with the cliff.
## Parts: dressed treads (`step_rise`), a masonry band under them with corbels every few metres going
## down into the rock, an outer parapet with coping, a landing at the foot (`foot_landing` m out, for
## the bridge) and one at the top reaching in over the lip (`top_landing` m).
## Collision: a smooth ramp of thin convex slabs along the mid-treads (as the kit's Stairs), the
## parapet as a 1.1 m wall, the two landings. Footstep "stone".

@export var isle: NodePath:
	set(v): isle = v; _queue()
@export var stuff := "stone":
	set(v): stuff = v; _queue()
@export var y0 := -30.0:
	set(v): y0 = v; _queue()
@export var y1 := 0.0:
	set(v): y1 = v; _queue()
@export var a0 := 127.0:
	set(v): a0 = v; _queue()
@export var turn := 1.0:
	set(v): turn = v; _queue()
@export var grade := 0.45:
	set(v): grade = v; _queue()
@export var width := 1.5:
	set(v): width = v; _queue()
@export var clearance := 0.25:
	set(v): clearance = v; _queue()
@export var step_rise := 0.16:
	set(v): step_rise = v; _queue()
@export var foot_landing := 3.0:
	set(v): foot_landing = v; _queue()
@export var top_landing := 3.5:
	set(v): top_landing = v; _queue()

var path_pts := PackedVector3Array()   ## centre line (local), every ~0.25 m
var path_dir := PackedVector3Array()   ## outward unit vector at each point (local XZ)
var path_r := PackedFloat32Array()     ## inner radius at each point
var top_landing_center := Vector3.ZERO   ## top landing box centre (local), for placing the arch


func _rock(y: float, deg: float) -> float:
	var sp := get_node_or_null(isle)
	if sp == null or not sp.has_method("wall_at"):
		return 6.0
	var r := 0.0
	for dy in [-1.5, 0.0, 1.5]:
		for da in [-12.0, -6.0, 0.0, 6.0, 12.0]:
			r = maxf(r, sp.wall_at(y + dy, deg + da))
	return r


func _trace() -> void:
	path_pts.clear(); path_dir.clear(); path_r.clear()
	# first pass: the rock radius every 2 degrees along a provisional helix, then smoothed
	var raw: Array[float] = []
	var angs: Array[float] = []
	var ys: Array[float] = []
	var ang := a0
	var y := y0
	while y < y1 + 0.003 and angs.size() < 4000:   # the last point lands on y1 exactly
		var r := _rock(y, ang) + clearance
		raw.append(r); angs.append(ang); ys.append(y)
		var rc := r + width * 0.5
		var ds := deg_to_rad(2.0) * rc
		y = minf(y1 + 0.002, y + ds * grade) if y < y1 else y + 1.0
		ang += 2.0 * turn
	var n := raw.size()
	var sm: Array[float] = []
	for i in n:
		var acc := 0.0
		var w := 0.0
		for k in range(-6, 7):
			var j := clampi(i + k, 0, n - 1)
			acc += maxf(raw[j], raw[i] - 0.3)
			w += 1.0
		sm.append(acc / w)
	for i in n:
		var a := deg_to_rad(angs[i])
		var out := Vector3(cos(a), 0, sin(a))
		path_r.append(sm[i])
		path_dir.append(out)
		path_pts.append(out * (sm[i] + width * 0.5) + Vector3(0, ys[i], 0))


func _build() -> void:
	_trace()
	var n := path_pts.size()
	if n < 3:
		return
	var m := new_mesh()
	var hw := width * 0.5
	# treads: a step wherever the centre line has risen step_rise since the last one
	var last_y := y0 - step_rise
	var i := 0
	while i < n - 1:
		var p := path_pts[i]
		if p.y >= last_y + step_rise - 0.001:
			var ty := y0 + roundf((p.y - y0) / step_rise) * step_rise
			last_y = ty
			# tread spans to the next step's position
			var j := i
			while j < n - 1 and path_pts[j].y < ty + step_rise - 0.001:
				j += 1
			var o0 := path_dir[i]; var o1 := path_dir[j]
			var c0 := path_pts[i]; var c1 := path_pts[j]
			var in0 := Vector3(c0.x, ty, c0.z) - o0 * (hw + 0.15)
			var ou0 := Vector3(c0.x, ty, c0.z) + o0 * hw
			var in1 := Vector3(c1.x, ty, c1.z) - o1 * (hw + 0.15)
			var ou1 := Vector3(c1.x, ty, c1.z) + o1 * hw
			var nose := Vector3(0, -0.12, 0)
			var down := Vector3(0, -step_rise - 0.05, 0)
			# top and the riser face at the front of the tread (facing down the stair)
			if turn > 0:
				m.quad("tread", in0, in1, ou1, ou0)
				m.quad("tread", in0 + down, in0, ou0, ou0 + down)
			else:
				m.quad("tread", in0, ou0, ou1, in1)
				m.quad("tread", in0 + down, ou0 + down, ou0, in0)
			i = j
		else:
			i += 1
	# masonry band under the treads (outer face + soffit), parapet (inner face, outer face, coping)
	var step := 3
	var k := 0
	while k < n - 1:
		var k1 := mini(k + step, n - 1)
		var a := path_pts[k]; var b := path_pts[k1]
		var oa := path_dir[k]; var ob := path_dir[k1]
		var ya := y0 + floorf((a.y - y0) / step_rise) * step_rise
		var yb := y0 + floorf((b.y - y0) / step_rise) * step_rise
		var outa := Vector3(a.x, 0, a.z) + oa * hw
		var outb := Vector3(b.x, 0, b.z) + ob * hw
		var ina := Vector3(a.x, 0, a.z) - oa * (hw + 0.4)
		var inb := Vector3(b.x, 0, b.z) - ob * (hw + 0.4)
		var bot := 1.1
		var par := 0.85
		var th := 0.32
		var pa_i := outa - oa * th; var pb_i := outb - ob * th
		var qs := []
		# outer face: from the band's foot up to the parapet top
		qs.append([outa + Vector3(0, ya - bot, 0), outb + Vector3(0, yb - bot, 0), outb + Vector3(0, yb + par, 0), outa + Vector3(0, ya + par, 0)])
		# soffit
		qs.append([ina + Vector3(0, ya - bot - 0.4, 0), inb + Vector3(0, yb - bot - 0.4, 0), outb + Vector3(0, yb - bot, 0), outa + Vector3(0, ya - bot, 0)])
		# parapet inner face and coping
		qs.append([pb_i + Vector3(0, yb - 0.05, 0), pa_i + Vector3(0, ya - 0.05, 0), pa_i + Vector3(0, ya + par, 0), pb_i + Vector3(0, yb + par, 0)])
		qs.append([pa_i + Vector3(0, ya + par, 0), outa + Vector3(0, ya + par, 0) + oa * 0.05, outb + Vector3(0, yb + par, 0) + ob * 0.05, pb_i + Vector3(0, yb + par, 0)])
		for q in qs:
			if turn < 0:
				m.quad("wall", q[0], q[1], q[2], q[3])
			else:
				m.quad("wall", q[1], q[0], q[3], q[2])
		k = k1
	# corbels every ~4 m: a tapering block under the band, into the rock
	var acc := 0.0
	for c in range(1, n):
		acc += path_pts[c].distance_to(path_pts[c - 1])
		if acc >= 4.2:
			acc = 0.0
			var o := path_dir[c]
			var p := path_pts[c]
			var tang := (path_pts[mini(c + 1, n - 1)] - path_pts[c - 1]); tang.y = 0
			var yaw := atan2(-o.x, -o.z)
			var base := Vector3(p.x, p.y - 1.1, p.z) - o * 0.4
			m.box("wall", T(base + Vector3(0, -0.6, 0), Vector3(0, rad_to_deg(yaw), 0)), Vector3(0.7, 1.2, width + 0.6))
			m.box("wall", T(base + Vector3(0, -1.6, 0) - o * 0.35, Vector3(0, rad_to_deg(yaw), 0)), Vector3(0.55, 0.9, width - 0.1))
	# landings
	var p0 := path_pts[0]; var o0 := path_dir[0]
	var yaw0 := rad_to_deg(atan2(-o0.x, -o0.z))
	var fl_c := Vector3(p0.x, y0 - 0.2, p0.z) + o0 * (foot_landing * 0.5 - 0.2)
	m.box("tread", T(fl_c, Vector3(0, yaw0, 0)), Vector3(width + 0.9, 0.4, foot_landing + width))
	m.box("wall", T(fl_c + Vector3(0, -1.0, 0), Vector3(0, yaw0, 0)), Vector3(width + 0.7, 1.6, foot_landing + width - 0.2))
	col_box(T(fl_c, Vector3(0, yaw0, 0)), Vector3(width + 0.9, 0.4, foot_landing + width))
	var pn := path_pts[n - 1]; var on := path_dir[n - 1]
	var yawn := rad_to_deg(atan2(-on.x, -on.z))
	# The landing starts where the ramp ends (shifted on along the direction of travel), so its top
	# does not stand up out of the last metre of the ramp.
	var tl_c := Vector3(pn.x, y1 - 0.25, pn.z) - on * (top_landing * 0.5 - 0.3) \
		+ Vector3(-on.z, 0, on.x) * turn * ((width + 0.6) * 0.5 - 0.15)
	top_landing_center = tl_c
	m.box("tread", T(tl_c, Vector3(0, yawn, 0)), Vector3(width + 0.6, 0.5, top_landing + 0.6))
	col_box(T(tl_c, Vector3(0, yawn, 0)), Vector3(width + 0.6, 0.5, top_landing + 0.6))
	# Collision: one smooth ribbon (a trimesh) along the centre line, flat across, running 0.6 m in
	# under the rock face (the rock has no collision there) so the walk navmesh, eroded by the 0.3 m
	# agent radius, stays wide and connected. Box slabs left 0.15-0.2 m ledges at their joints.
	if collide:
		var faces := PackedVector3Array()
		for q in n - 1:
			var a := path_pts[q]; var b := path_pts[q + 1]
			var ai := a - path_dir[q] * (hw + 0.6); var ao := a + path_dir[q] * (hw + 0.15)
			var bi := b - path_dir[q + 1] * (hw + 0.6); var bo := b + path_dir[q + 1] * (hw + 0.15)
			faces.append_array([ai, ao, bo, ai, bo, bi])
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(faces)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		body().add_child(cs)
	# the parapet guard
	var s := 0
	while s < n - 1:
		var s1 := mini(s + 4, n - 1)
		var a := path_pts[s]; var b := path_pts[s1]
		var d := b - a
		if d.length() > 0.05:
			var o := (path_dir[s] + path_dir[s1]).normalized()
			var g := Vector3((a.x + b.x) * 0.5, (a.y + b.y) * 0.5 + 0.55, (a.z + b.z) * 0.5) + o * (hw + 0.05)
			col_box(Transform3D(Basis.looking_at(Vector3(d.x, 0, d.z).normalized(), Vector3.UP), g), Vector3(0.25, 1.3, Vector2(d.x, d.z).length() + 0.1))
		s = s1
	add_mesh(m, {"tread": stuff, "wall": stuff})
	set_meta("footstep", "stone")
