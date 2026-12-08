@tool
class_name RelicStair
extends Relic
## A monumental stair (docs/recipes/relics.md): a broad straight flight of dressed steps between cheek
## walls, climbing toward -Z from the origin (the ground at the foot, centre of the first step). Use it
## as a stair that climbs to nothing (`top` "nothing"/"broken", stood alone on a plain) or one that walks
## down into water (place the top at the shore, yaw it to face the water, and give it `below` steps
## under the origin: caldera concept). Walkable: a smooth invisible ramp carries the player.
##   width, rise (total, m), step_rise 0.16-0.2, step_run 0.32-0.45
##   below     extra steps continuing down under the origin (into water or ground)
##   top       "landing" (a platform `landing` m deep), "nothing" (the last step, then air), "broken"
##             (the top flight snapped off: ragged steps, blocks fallen at the foot)
##   cheeks    side walls with a sloping coping, newel blocks at the foot (0 = none, else their height)
##   solid     true: the flight sits on solid masonry down to `base_y` (a stepped mass; good laid into
##             a bank or into water with base_y a few metres down); false: the steps ride on a sloping
##             soffit slab, carried by `piers` down to `base_y` every ~6 m (a flight climbing into the air)
@export var stuff := "stone":
	set(v): stuff = v; _queue()
@export var width := 8.0:
	set(v): width = v; _queue()
@export var rise := 6.0:
	set(v): rise = v; _queue()
@export var step_rise := 0.18:
	set(v): step_rise = v; _queue()
@export var step_run := 0.42:
	set(v): step_run = v; _queue()
@export var below := 0:
	set(v): below = v; _queue()
@export_enum("landing", "nothing", "broken") var top := 0:
	set(v): top = v; _queue()
@export var landing := 3.0:
	set(v): landing = v; _queue()
@export var cheeks := 0.9:
	set(v): cheeks = v; _queue()
@export var solid := true:
	set(v): solid = v; _queue()
@export var base_y := -0.6:
	set(v): base_y = v; _queue()
@export var piers := true:
	set(v): piers = v; _queue()


func _build() -> void:
	var m := new_mesh()
	var d := new_mesh()
	var n := maxi(1, int(round(rise / step_rise)))
	var sr := rise / n
	var run := n * step_run
	var W := width
	var cw := 0.9 if cheeks > 0.0 else 0.0
	var broken := top == 2
	var keep := n
	if broken:
		keep = int(n * 0.72)
	# steps: each a block from the floor (solid) or a 0.6 m slab under its nosing
	for i in range(-below, keep):
		var y1 := (i + 1) * sr
		var z0 := -i * step_run
		var z1 := z0 - step_run
		var yb := base_y if solid else y1 - sr - 0.6
		if i < 0 and not solid:
			yb = y1 - sr - 0.8
		var ww := W
		if broken and i >= keep - 4:
			ww = W * (1.0 - 0.18 * (i - keep + 5)) + rng.randf_range(-0.5, 0.2)
		var cx := 0.0
		if broken and i >= keep - 4:
			cx = (W - ww) * 0.5 * (-1.0 if (i % 2 == 0) else 0.6)
		var depth := step_run + (0.0 if solid else 0.4)
		m.box("s", T(Vector3(cx, (y1 + yb) / 2, (z0 + z1) / 2 - (0.0 if solid else 0.2))), Vector3(ww, y1 - yb, depth))
		# a nosing shadow line: a thin slightly proud lip
		m.box("s", T(Vector3(cx, y1 - 0.035, z0 + 0.03)), Vector3(ww - 0.02, 0.07, 0.07))
		# a darker riser face, so the flight reads as steps under flat light and from afar
		m.box("r", T(Vector3(cx, y1 - sr * 0.5 - 0.035, z0 + 0.012)), Vector3(ww - 0.04, sr - 0.07, 0.02))
	var ztop := -keep * step_run
	var ytop := keep * sr
	if not solid:
		# the soffit under the steps, and piers to the ground
		var zl := below * step_run
		var yl := -below * sr
		var fl := zl - ztop
		var fr := ytop - yl
		var ang2 := atan2(fr, fl)
		var hyp2 := sqrt(fl * fl + fr * fr)
		var th := 0.7
		var off := 0.6 + th / 2
		m.box("s", T(Vector3(0, (yl + ytop) / 2 - off / cos(ang2), (zl + ztop) / 2), Vector3(rad_to_deg(ang2), 0, 0)), Vector3(W, th, hyp2))
		if piers and fr > 2.0:
			var np := maxi(1, int(fl / 6.5))
			for k in np:
				var f := (k + 0.6) / (np + 0.2)
				var pz := zl - f * fl
				var ptop := yl + f * fr - 0.6 - th
				if ptop - base_y < 0.8:
					continue
				m.box("s", T(Vector3(0, (ptop + base_y) / 2, pz)), Vector3(W * 0.55, ptop - base_y, 1.2))
				d.box("s", T(Vector3(0, ptop - 0.15, pz)), Vector3(W * 0.55 + 0.3, 0.3, 1.5))
				col_box(T(Vector3(0, (ptop + base_y) / 2, pz)), Vector3(W * 0.55, ptop - base_y, 1.2))
	if top == 0:
		var yb := base_y if solid else ytop - 1.0
		m.box("s", T(Vector3(0, (ytop + yb) / 2, ztop - landing / 2)), Vector3(W + 2 * cw, ytop - yb, landing))
		col_box(T(Vector3(0, ytop - 0.25, ztop - landing / 2)), Vector3(W + 2 * cw, 0.5, landing))
	elif top == 1:
		# a narrow final slab, then air: the back face is sheer
		m.box("s", T(Vector3(0, (ytop + base_y) / 2 if solid else ytop - 0.5, ztop - 0.5)), Vector3(W, ytop - base_y if solid else 1.0, 1.0))
		col_box(T(Vector3(0, ytop - 0.25, ztop - 0.5)), Vector3(W, 0.5, 1.0))
	else:
		# fallen blocks at the foot on the -X side, from the top flight
		for k in 7:
			var p := Vector3(rng.randf_range(-W * 0.9, W * 0.2) - W * 0.4, 0.4, rng.randf_range(ztop - 3.0, ztop + run * 0.5))
			var s := Vector3(rng.randf_range(1.2, 2.4), rng.randf_range(0.5, 0.9), rng.randf_range(0.6, 1.0))
			var t := T(p, Vector3(rng.randf_range(-12, 12), rng.randf_range(0, 180), rng.randf_range(-15, 15)))
			m.box("s", t, s)
			col_box(t, s * 0.9)
	# cheek walls with a sloping coping, newels at the foot
	if cheeks > 0.0:
		for sg in [-1.0, 1.0]:
			var x: float = sg * (W / 2 + cw / 2)
			var zb := below * step_run
			var yb0 := -below * sr
			var flen := run * (keep as float) / n + zb
			var frise := ytop - yb0
			var ang := rad_to_deg(atan2(frise, flen))
			var hyp := sqrt(flen * flen + frise * frise)
			var cz := (zb + ztop) / 2
			var cyy := (yb0 + ytop) / 2
			# the wall: a sloped slab whose underside reaches the floor (solid) plus the coping on top
			var wall_t := T(Vector3(x, cyy + cheeks / 2 - (0.0 if solid else 0.3), cz), Vector3(ang, 0, 0))
			m.box("s", wall_t, Vector3(cw, cheeks + (0.6 if not solid else 0.0) + 0.01, hyp))
			if solid:
				# masonry under the cheek down to the floor (a right triangle stack in blocks)
				var nb := maxi(1, int(ceil(frise / 1.2)))
				var seg := flen / nb
				for b in nb:
					var ymid := yb0 + (b + 0.5) * frise / nb + 0.05
					var zmid := zb - (b + 0.5) * seg
					m.box("s", T(Vector3(x, (ymid + base_y) / 2, zmid)), Vector3(cw - 0.04, ymid - base_y, seg))
			d.box("s", T(Vector3(x, cyy + cheeks + 0.1 - (0.0 if solid else 0.3), cz), Vector3(ang, 0, 0)), Vector3(cw + 0.2, 0.2, hyp + 0.1))
			col_box(wall_t, Vector3(cw, cheeks + 0.6, hyp))
			# newel block at the foot
			if below == 0:
				m.box("s", T(Vector3(x, (cheeks + 0.5) / 2 + base_y / 2, 0.45)), Vector3(cw + 0.3, cheeks + 0.5 - base_y, 1.0))
				d.box("s", T(Vector3(x, cheeks + 0.55, 0.45)), Vector3(cw + 0.45, 0.14, 1.15))
				col_box(T(Vector3(x, (cheeks + 0.5) / 2, 0.45)), Vector3(cw + 0.3, cheeks + 0.5, 1.0))
	# the walking ramp: from the lowest nosing to the top nosing
	var zlo := below * step_run
	var ylo2 := -below * sr
	var L := zlo - ztop
	var H := ytop - ylo2
	var a := atan2(H, L)
	var hl := sqrt(L * L + H * H)
	var th := 0.3
	col_box(T(Vector3(0, (ylo2 + ytop) / 2 - th / 2 / cos(a), (zlo + ztop) / 2), Vector3(rad_to_deg(a), 0, 0)), Vector3(W, th, hl))
	add_mesh(m, {"s": stuff, "r": mat(stuff, false, 0.55)})
	add_mesh(d, {"s": stuff}, null, "Detail", true)
