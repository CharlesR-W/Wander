@tool
extends Node3D
## Open-riser steel stair that sweeps round an arc (helical): wedge treads between two curved
## white channel stringers, handrails on both edges, and a smooth helical walking ramp made of
## thin convex slab segments (shared edges, so nothing to snag on; you can walk underneath).
## Origin = centre of the arc, on the lower floor. The first step's front edge lies on the +X
## axis (from `inner_radius` to `inner_radius + width`); you climb toward -Z and the stair turns
## left (counter-clockwise from above) through `sweep` degrees. `mirror` = start on -X, turn right.
## A 180° sweep is a "U": it ends on the opposite side of the centre, heading back the way you
## started. Two mirrored 90° sweeps make the horseshoe pair in library-centre-1.png.
## Keep the slope at the inner rail under ~40°: rise / (sweep_rad * (inner_radius + 0.3)) < 0.84.
const SteelMesh = preload("res://core/kit/steel_mesh.gd")

@export var rise := 3.0:
	set(v): rise = v; _queue()
@export var inner_radius := 1.4:
	set(v): inner_radius = v; _queue()
@export var width := 1.3:
	set(v): width = v; _queue()
@export_range(10.0, 270.0) var sweep := 180.0:
	set(v): sweep = v; _queue()
@export var mirror := false:
	set(v): mirror = v; _queue()
@export var step_height := 0.175:
	set(v): step_height = v; _queue()
@export var tread_thickness := 0.035:
	set(v): tread_thickness = v; _queue()
@export var nosing_overlap := 0.03:
	set(v): nosing_overlap = v; _queue()
@export var stringer_depth := 0.28:
	set(v): stringer_depth = v; _queue()
@export var tread_material: Material:
	set(v): tread_material = v; _queue()
@export var steel_material: Material:
	set(v): steel_material = v; _queue()
@export var rail_inner := true:
	set(v): rail_inner = v; _queue()
@export var rail_outer := true:
	set(v): rail_outer = v; _queue()
@export var rail_height := 0.95:
	set(v): rail_height = v; _queue()
@export var mid_rails := 1:
	set(v): mid_rails = v; _queue()
@export var balusters := false:
	set(v): balusters = v; _queue()
@export var footstep := "metal":
	set(v): footstep = v; _queue()
@export var cast_shadows := true:
	set(v): cast_shadows = v; _queue()

var _queued := false
var _mx := 1.0

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _p(r: float, a: float, y: float) -> Vector3:
	return Vector3(_mx * r * cos(a), y, -r * sin(a))

func _rebuild() -> void:
	_queued = false
	SteelMesh.clear(self)
	_mx = -1.0 if mirror else 1.0
	var n := maxi(1, roundi(rise / step_height))
	var sh := rise / n
	var sw := deg_to_rad(sweep)
	var da := sw / n
	var ri := inner_radius
	var ro := inner_radius + width
	var rm := (ri + ro) * 0.5
	var m := SteelMesh.new()
	# --- wedge treads + nosing bars
	for i in n:
		var y := sh * (i + 1)
		var a0 := da * i - (nosing_overlap / rm if i > 0 else 0.0)
		var a1 := da * (i + 1)
		var top := PackedVector3Array([_p(ri, a0, y), _p(ro, a0, y), _p(ro, a1, y), _p(ri, a1, y)])
		var radial := _p(1.0, (a0 + a1) * 0.5, 0.0)
		m.prism("tread", top, Vector3(0, -tread_thickness, 0), radial)
		var nb := da * i - 0.02 / rm + (0.0 if i == 0 else -nosing_overlap / rm)
		m.beam("steel", _p(ri, nb, y - tread_thickness - 0.015), _p(ro, nb, y - tread_thickness - 0.015), 0.04, 0.03, Vector3.UP)
	# --- helical stringers (web band + top/bottom flanges), sampled in short chords
	var off := 0.04
	var a_floor := -(sh + off) / sh * da + 0.02 * da    # top edge meets the floor
	var a_top := (rise - off - sh) / sh * da             # top edge reaches landing height
	for side in [0, 1]:
		var r: float = ri if side == 0 else ro
		var t_out: float = -0.012 if side == 0 else 0.012   # web thickness, away from the treads
		var k := sh / (da * r)
		var Dv := stringer_depth * sqrt(1.0 + k * k)
		var a_bot := (Dv - sh - off) / sh * da               # bottom edge leaves the floor
		var cuts: Array = [a_floor, a_bot, a_top, sw]
		var segs := maxi(8, ceili((sw - a_floor) / deg_to_rad(3.0)))
		for j in range(1, segs): cuts.append(a_floor + (sw - a_floor) * j / segs)
		cuts.sort()
		for j in range(cuts.size() - 1):
			var a0: float = cuts[j]; var a1: float = cuts[j + 1]
			if a1 - a0 < 1e-4 or a0 < a_floor - 1e-5: continue
			var t0 := minf(sh + off + a0 / da * sh, rise); var t1 := minf(sh + off + a1 / da * sh, rise)
			var b0 := maxf(0.0, sh + off + a0 / da * sh - Dv); var b1 := maxf(0.0, sh + off + a1 / da * sh - Dv)
			var am := (a0 + a1) * 0.5
			var quad := PackedVector3Array([_p(r, a0, t0), _p(r, a1, t1), _p(r, a1, b1), _p(r, a0, b0)])
			m.prism("steel", quad, _p(t_out, am, 0.0), _p(r, a1, 0) - _p(r, a0, 0))
			var rf: float = r + t_out + signf(t_out) * 0.03
			m.beam("steel", _p(rf, a0, t0 - 0.006), _p(rf, a1, t1 - 0.006), 0.06, 0.012, Vector3.UP)
			if b0 > 0.001 or b1 > 0.001:
				m.beam("steel", _p(rf, a0, b0 + 0.006), _p(rf, a1, b1 + 0.006), 0.06, 0.012, Vector3.UP)
	# --- handrails along the nosing line, level past the last step
	for side in [0, 1]:
		if (side == 0 and not rail_inner) or (side == 1 and not rail_outer): continue
		var r: float = (ri - 0.045) if side == 0 else (ro + 0.045)
		var pts := PackedVector3Array()
		var a_end := da * (n - 1)
		var steps := maxi(2, ceili(a_end / (da * 0.5)))
		for j in steps + 1:
			var a := a_end * j / steps
			pts.append(_p(r, a, sh + off + a / da * sh))
		if sw - a_end > 0.01:
			var tail := maxi(1, ceili((sw - a_end) / (da * 0.5)))
			for j in range(1, tail + 1):
				var a := a_end + (sw - a_end) * j / tail - (0.03 / r if j == tail else 0.0)
				pts.append(_p(r, a, rise + off))
		m.railing(pts, {"height": rail_height, "mid_rails": mid_rails, "balusters": balusters,
			"toe_board": false, "post_spacing": 1.25, "wall_lo": -0.45})
	m.commit(self, {"steel": steel_material, "tread": tread_material}, cast_shadows, steel_material)
	m.commit_collision(self)
	# --- helical walking ramp: convex slab segments following the nosing line
	var body := StaticBody3D.new()
	body.name = "_Ramp"
	body.set_meta("footstep", footstep)
	add_child(body, false, Node.INTERNAL_MODE_FRONT)
	var a_start := -(sh - 0.03) / sh * da          # 3 cm under the nosing line (no tread pokes up)
	var a_land := da * (n - 1) + 0.03 / sh * da
	var marks: Array = [a_start]
	var nseg := maxi(4, ceili((a_land - a_start) / deg_to_rad(4.0)))
	for j in range(1, nseg + 1): marks.append(a_start + (a_land - a_start) * j / nseg)
	marks.append(sw)
	var r0 := ri - 0.06; var r1 := ro + 0.06
	var th := 0.3
	for j in range(marks.size() - 1):
		var a0: float = marks[j]; var a1: float = marks[j + 1]
		var h0 := clampf((a0 - a_start) / (a_land - a_start) * rise, 0.0, rise)
		var h1 := clampf((a1 - a_start) / (a_land - a_start) * rise, 0.0, rise)
		var pp := PackedVector3Array()
		for r in [r0, r1]:
			for ah in [[a0, h0], [a1, h1]]:
				pp.append(_p(r, ah[0], ah[1])); pp.append(_p(r, ah[0], ah[1] - th))
		var cs := CollisionShape3D.new()
		var poly := ConvexPolygonShape3D.new()
		poly.points = pp
		cs.shape = poly
		body.add_child(cs)
