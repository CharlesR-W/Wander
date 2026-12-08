@tool
class_name CliffSteps
extends Node3D
## Rough steps up a slope along a polyline (docs/recipes/traversal.md): stone slabs or timber-edged
## earth steps, set into the ground. `points` are local; with `snap` (and a Terrain/Snowfield in the
## scene) the flight follows the ground under them, cutting a step wherever it rises `riser` m.
## Like the kit's Stairs, the player walks an invisible smooth ramp across the mid-treads, so any
## step is walkable and `wander walk` routes over it; keep the ground under ~40 degrees (steeper is
## reported; zig-zag it with `switchback_legs`). Steps go up or down in either direction.
## `switchback_legs` >= 2 turns a straight two-point line into that many traverses `switchback_width`
## m wide, with a flat landing at each turn.
const TM = preload("res://core/kit/traversal/timber_mesh.gd")

@export var points := PackedVector3Array([Vector3(0, 0, 0), Vector3(0, 3, -6)]):
	set(v): points = v; _queue()
@export var snap := true:
	set(v): snap = v; _queue()
@export var ground: NodePath:
	set(v): ground = v; _queue()
@export_enum("stone", "timber") var style := "stone":
	set(v): style = v; _queue()
@export var width := 1.2:
	set(v): width = v; _queue()
@export var riser := 0.18:                ## target step height (0.15-0.22)
	set(v): riser = v; _queue()
@export var max_tread := 1.4:             ## longest tread before a new step on gentle ground
	set(v): max_tread = v; _queue()
@export var switchback_legs := 0:
	set(v): switchback_legs = v; _queue()
@export var switchback_width := 10.0:
	set(v): switchback_width = v; _queue()
@export var edge_stones := true:          ## loose stones along the sides of the flight
	set(v): edge_stones = v; _queue()
@export var stone_material: Material:     ## trail_stone.tres
	set(v): stone_material = v; _queue()
@export var timber_material: Material:    ## trail_timber_dark.tres (timber style risers)
	set(v): timber_material = v; _queue()
@export var fill_material: Material:      ## rock_path.tres (timber style treads)
	set(v): fill_material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var footstep := "stone"

var _queued := false
const STEP := 0.1

func _ready() -> void:
	set_meta("footstep", footstep)
	TM.nav_hint(self)
	_rebuild.call_deferred()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

## The polyline actually built: `points`, or the zig-zag between its ends.
func route() -> PackedVector3Array:
	if switchback_legs < 2 or points.size() < 2:
		return points
	var a := points[0]; var b := points[points.size() - 1]
	var d := Vector3(b.x - a.x, 0, b.z - a.z)
	var right := Vector3(-d.z, 0, d.x).normalized()
	var out := PackedVector3Array([a])
	for i in range(1, switchback_legs):
		var side := 1.0 if i % 2 == 1 else -1.0
		out.append(a.lerp(b, float(i) / switchback_legs) + right * side * switchback_width * 0.5)
	out.append(b)
	return out

func _rebuild() -> void:
	_queued = false
	TM.clear(self)
	var pts := route()
	if pts.size() < 2: return
	var rs: Array = TM.resample(pts, STEP)
	var P: PackedVector3Array = rs[0]; var cum: PackedFloat32Array = rs[1]
	var n := P.size()
	var total := cum[n - 1]
	var hw := width * 0.5
	var g := TM.find_ground(self, ground) if snap else null
	var R := PackedVector3Array(); R.resize(n)
	var Y := PackedFloat32Array(); Y.resize(n)
	for i in n:
		var t := TM.tangent(P, i)
		R[i] = Vector3(-t.z, 0, t.x)
		if g != null:
			var acc := 0.0
			for o: float in [0.0, -hw * 0.6, hw * 0.6]:
				var p := P[i] + R[i] * o
				acc += TM.to_local_y(self, p, TM.ground_y(self, g, p))
			Y[i] = acc / 3.0
		else:
			Y[i] = P[i].y
	# smooth the profile over ~0.6 m so single bumps don't make steps
	var Ys := PackedFloat32Array(); Ys.resize(n)
	var w := 3
	for i in n:
		var acc := 0.0; var k := 0
		for j in range(maxi(0, i - w), mini(n, i + w + 1)):
			acc += Y[j]; k += 1
		Ys[i] = acc / k
	var at := func(s: float) -> Array:
		var i := clampi(cum.bsearch(s), 1, n - 1)
		var s0 := cum[i - 1]; var s1 := cum[i]
		var f := 0.0 if s1 - s0 < 1e-5 else clampf((s - s0) / (s1 - s0), 0.0, 1.0)
		var p := P[i - 1].lerp(P[i], f)
		p.y = lerpf(Ys[i - 1], Ys[i], f)
		return [p, R[i - 1].lerp(R[i], f).normalized()]
	# steps: cut where the ground has risen (or fallen) `riser` since the last step, or every max_tread
	var cuts: Array[float] = [0.0]
	var last_y := Ys[0]
	var last_s := 0.0
	var min_tread := maxf(0.24, riser / tan(deg_to_rad(40.0)))
	var steep := 0.0
	for i in range(1, n):
		var s := cum[i]
		var dy := absf(Ys[i] - last_y)
		if (dy >= riser and s - last_s >= min_tread) or s - last_s >= max_tread:
			if dy > riser * 1.6: steep = maxf(steep, rad_to_deg(atan2(dy, s - last_s)))
			cuts.append(s); last_s = s; last_y = Ys[i]
	if total - last_s < min_tread * 0.6 and cuts.size() > 1:
		cuts[cuts.size() - 1] = total
	else:
		cuts.append(total)
	if steep > 0.0:
		push_warning("CliffSteps %s: ground up to %.0f deg steep, steps are taller than riser there; zig-zag it (switchback_legs) or ease the slope" % [name, steep])
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	var m := TM.new()
	var ramp := PackedVector3Array()   # (s, y) walking line through the mid-treads, as Vector3(s, y, 0)
	for k in cuts.size() - 1:
		var s0: float = cuts[k]; var s1: float = cuts[k + 1]
		var a0: Array = at.call(s0); var a1: Array = at.call(s1)
		var y0: float = (a0[0] as Vector3).y; var y1: float = (a1[0] as Vector3).y
		var top := maxf(y0, y1)
		var nose_s := s0 if y1 >= y0 else s1          # the step's lower edge (timber riser goes here)
		ramp.append(Vector3((s0 + s1) * 0.5, top, 0))  # like Stairs: the ramp crosses each tread mid-way
		var mid: Array = at.call((s0 + s1) * 0.5)
		var c: Vector3 = mid[0]; var right: Vector3 = mid[1]
		var fwd := right.cross(Vector3.UP).normalized() * -1.0
		var tread := s1 - s0
		var depth := absf(y1 - y0) + 0.35
		var bas := Basis(right, Vector3.UP, -fwd)
		if style == "stone":
			var parts := [[0.0, width]]
			if width > 0.9 and rng.randf() < 0.6:   # two stones side by side
				var f := rng.randf_range(0.35, 0.65)
				parts = [[-hw + width * f * 0.5, width * f], [-hw + width * f + width * (1.0 - f) * 0.5, width * (1.0 - f)]]
			for part in parts:
				var yaw := Basis(Vector3.UP, deg_to_rad(rng.randf_range(-4.0, 4.0)))
				var sz := Vector3(float(part[1]) * rng.randf_range(0.96, 1.08), depth, tread + 0.12 + rng.randf_range(0.0, 0.1))
				var cc := c + right * float(part[0]) + Vector3.UP * (top - c.y - depth * 0.5 + rng.randf_range(-0.015, 0.01))
				m.stone("stone", cc, yaw * bas, sz, rng, 0.07)
		else:
			# a log riser pinned by two stakes at the nosing, earth/gravel tread behind it
			var nose: Array = at.call(nose_s)
			var pn: Vector3 = nose[0]; var rn: Vector3 = nose[1]
			pn.y = top
			var back := 1.0 if nose_s == s0 else -1.0
			var lr := 0.085
			var lc := pn + fwd * back * lr + Vector3.DOWN * lr
			m.pole("log", lc - rn * (hw + 0.08), lc + rn * (hw + 0.08), lr, 7)
			for sd: float in [-1.0, 1.0]:
				var st := lc + rn * sd * (hw - 0.05) - fwd * back * (lr + 0.04)
				m.pole("log", st + Vector3.DOWN * 0.3, st + Vector3.UP * 0.06, 0.03, 5)
			m.stone("fill", c + Vector3.UP * (top - 0.03 - c.y - depth * 0.5), bas, Vector3(width, depth, tread + 0.05), rng, 0.02)
		if edge_stones and rng.randf() < 0.35:
			var sd := -1.0 if rng.randf() < 0.5 else 1.0
			var sz := rng.randf_range(0.22, 0.45)
			m.stone("stone", c + right * sd * (hw + sz * 0.6) + Vector3.UP * (sz * 0.15),
				Basis(Vector3.UP, rng.randf() * TAU), Vector3(sz * 1.3, sz * 0.7, sz), rng, 0.25)
	ramp.append(Vector3(total, (at.call(total)[0] as Vector3).y, 0))
	ramp.insert(0, Vector3(0.0, (at.call(0.0)[0] as Vector3).y, 0))
	# landings at sharp turns
	var body := TM.body(self, footstep)
	var sc := 0.0
	for i in range(1, pts.size() - 1):
		var a := pts[i] - pts[i - 1]; var b := pts[i + 1] - pts[i]
		a.y = 0; b.y = 0
		sc += Vector2(a.x, a.z).length()
		if a.normalized().dot(b.normalized()) > 0.64: continue
		var y := _ramp_y(ramp, sc)
		var c := pts[i]; c.y = y
		if style == "stone":
			m.stone("stone", c + Vector3.DOWN * 0.25, Basis(Vector3.UP, rng.randf() * TAU), Vector3(width * 1.25, 0.5, width * 1.25), rng, 0.08)
		else:
			m.stone("fill", c + Vector3.DOWN * 0.25, Basis(Vector3.UP, atan2(-a.x, -a.z)), Vector3(width * 1.2, 0.5, width * 1.2), rng, 0.02)
		var cs := CollisionShape3D.new()
		var cyl := CylinderShape3D.new()
		cyl.radius = width * 0.62; cyl.height = 0.6
		cs.shape = cyl
		cs.position = c + Vector3.DOWN * 0.3
		body.add_child(cs)
	m.commit(self, {"stone": stone_material, "log": timber_material, "fill": fill_material}, true, stone_material)
	# collision: the smooth ramp through the nosings, in pieces of <= 0.6 m sharing their edges
	var ss := 0.0
	var prev: Array = at.call(0.0)
	var prev_y := _ramp_y(ramp, 0.0)
	var max_deg := 0.0
	while ss < total - 1e-3:
		var ns := minf(ss + 0.6, total)
		var r: Array = at.call(ns)
		var y := _ramp_y(ramp, ns)
		var p0: Vector3 = prev[0]; var p1: Vector3 = r[0]
		p0.y = prev_y; p1.y = y
		var r0: Vector3 = prev[1]; var r1: Vector3 = r[1]
		TM.slab(body, p0 - r0 * hw, p0 + r0 * hw, p1 - r1 * hw, p1 + r1 * hw, 0.5)
		max_deg = maxf(max_deg, rad_to_deg(atan2(absf(y - prev_y), ns - ss)))
		prev = r; prev_y = y; ss = ns
	if max_deg > 44.0:
		push_warning("CliffSteps %s: the walking ramp reaches %.0f deg; the player climbs 45 at most" % [name, max_deg])

static func _ramp_y(ramp: PackedVector3Array, s: float) -> float:
	if s <= ramp[0].x: return ramp[0].y
	for i in range(1, ramp.size()):
		if s <= ramp[i].x:
			var f := 0.0 if ramp[i].x - ramp[i - 1].x < 1e-5 else (s - ramp[i - 1].x) / (ramp[i].x - ramp[i - 1].x)
			return lerpf(ramp[i - 1].y, ramp[i].y, f)
	return ramp[ramp.size() - 1].y
