@tool
class_name Boardwalk
extends Node3D
## Timber boardwalk / duckboards along a polyline (docs/recipes/traversal.md): over marsh, shore,
## bog or any rough ground. `points` are local; with `snap` (and a Terrain/Snowfield in the scene)
## only their x and z matter: the deck rides `clearance` m over the ground, smoothed over
## `smooth_m` so it doesn't follow every bump, and ramps down to the ground at both ends.
## clearance >= 0.2: planks on two stringers on posts; below that, duckboards on sleepers.
## Without `snap` the deck follows the points' own y (a level platform, a jetty, a ladder landing)
## and its posts still reach down to the ground, if there is one.
## `rails` adds a post-and-rail (timber) or post-and-rope handrail; railed sides get an invisible
## 1.2 m guard wall. Collision is a smooth deck of convex slabs; `wander walk` routes along it.
## Corners fan the planks: keep bends gentle (or add a point every metre or two round a curve).
const TM = preload("res://core/kit/traversal/timber_mesh.gd")

@export var points := PackedVector3Array([Vector3(0, 0, 0), Vector3(0, 0, -10)]):
	set(v): points = v; _queue()
@export var snap := true:
	set(v): snap = v; _queue()
@export var ground: NodePath:
	set(v): ground = v; _queue()
@export var clearance := 0.35:            ## deck top over the ground (snap)
	set(v): clearance = v; _queue()
@export var smooth_m := 4.0:              ## deck height averaged over this many metres (snap)
	set(v): smooth_m = v; _queue()
@export var ramp_ends := true:            ## slope down to the ground over the last ~1.5 m (snap)
	set(v): ramp_ends = v; _queue()
@export var deck_floor := -1000.0:        ## deck never lower than this local y (snap), e.g. water + 0.3
	set(v): deck_floor = v; _queue()
@export var width := 1.2:
	set(v): width = v; _queue()
@export_enum("none", "left", "right", "both") var rails := "none":
	set(v): rails = v; _queue()
@export_enum("timber", "rope") var rail_kind := "timber":
	set(v): rail_kind = v; _queue()
@export var rail_height := 1.0:
	set(v): rail_height = v; _queue()
@export var post_spacing := 1.8:
	set(v): post_spacing = v; _queue()
@export var plank_material: Material:     ## trail_timber.tres
	set(v): plank_material = v; _queue()
@export var post_material: Material:      ## trail_timber_dark.tres
	set(v): post_material = v; _queue()
@export var rope_material: Material:      ## trail_rope.tres (rail_kind rope)
	set(v): rope_material = v; _queue()
@export var missing := 0.0:               ## fraction of planks missing or broken (visual only)
	set(v): missing = v; _queue()
@export var repairs := 0.0:               ## fraction of planks replaced with fresh timber
	set(v): repairs = v; _queue()
@export var new_plank_material: Material: ## trail_timber_new.tres
	set(v): new_plank_material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var footstep := "wood"

var _queued := false
# stations every STEP m: position (deck height in y), right vector, ground y, cumulative length
const STEP := 0.25
var _pos := PackedVector3Array()
var _right := PackedVector3Array()
var _gy := PackedFloat32Array()
var _cum := PackedFloat32Array()

func _ready() -> void:
	set_meta("footstep", footstep)
	TM.nav_hint(self, 0.2 if rails == "both" else 0.15)   # an open edge is a ledge: Recast trims a cell more
	_rebuild.call_deferred()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

## Stations along the line with the deck profile. Public so other kit nodes can reuse it.
func _stations() -> void:
	var rs: Array = TM.resample(points, STEP)
	_pos = rs[0]; _cum = rs[1]
	var n := _pos.size()
	_right.resize(n); _gy.resize(n)
	var g := TM.find_ground(self, ground)
	var hw := width * 0.5
	for i in n:
		var t := TM.tangent(_pos, i)
		_right[i] = Vector3(-t.z, 0, t.x)
		if g != null:
			var c := _pos[i]
			var y := -INF
			for o: float in [0.0, -hw, hw]:
				var p := c + _right[i] * o
				y = maxf(y, TM.to_local_y(self, p, TM.ground_y(self, g, p)))
			_gy[i] = y
		else:
			_gy[i] = _pos[i].y - clearance
	if g == null or not snap:
		return
	# deck = ground + clearance, smoothed (running max, then mean), never closer than 8 cm
	var raw := PackedFloat32Array(); raw.resize(n)
	var wmax := maxi(1, int(0.75 / STEP))
	for i in n:
		var m := -INF
		for j in range(maxi(0, i - wmax), mini(n, i + wmax + 1)): m = maxf(m, _gy[j])
		raw[i] = m + clearance
	var w := maxi(1, int(smooth_m * 0.5 / STEP))
	var total := _cum[n - 1]
	var ramp := maxf(0.8, clearance / 0.2)
	for i in n:
		var acc := 0.0; var k := 0
		for j in range(maxi(0, i - w), mini(n, i + w + 1)):
			acc += raw[j]; k += 1
		var y := maxf(maxf(acc / k, deck_floor), _gy[i] + minf(0.08, clearance))
		if ramp_ends and clearance > 0.06:
			var e := minf(_cum[i], total - _cum[i])
			var f := clampf(e / ramp, 0.0, 1.0)
			f = f * f * (3.0 - 2.0 * f)
			y = lerpf(maxf(_gy[i] + 0.04, minf(deck_floor, y)), y, f)
		_pos[i].y = y

func _at(s: float) -> Array:
	var n := _cum.size()
	var i := clampi(_cum.bsearch(s), 1, n - 1)
	var s0 := _cum[i - 1]; var s1 := _cum[i]
	var f := 0.0 if s1 - s0 < 1e-5 else clampf((s - s0) / (s1 - s0), 0.0, 1.0)
	return [_pos[i - 1].lerp(_pos[i], f), _right[i - 1].lerp(_right[i], f).normalized(), lerpf(_gy[i - 1], _gy[i], f)]

func _rebuild() -> void:
	_queued = false
	TM.clear(self)
	if points.size() < 2: return
	_stations()
	var n := _pos.size()
	var total := _cum[n - 1]
	if total < 0.3: return
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	var m := TM.new()
	var hw := width * 0.5
	var th := 0.045
	var low := clearance < 0.2 and snap
	# planks across, every 16 cm
	var pitch := 0.165
	var np := maxi(1, floori(total / pitch))
	for k in np:
		var s := (k + 0.5) * total / np
		var r: Array = _at(s)
		var p: Vector3 = r[0]; var right: Vector3 = r[1]
		var ahead: Vector3 = (_at(minf(s + 0.1, total))[0] as Vector3) - (_at(maxf(s - 0.1, 0.0))[0] as Vector3)
		var up := right.cross(ahead.normalized()).normalized()
		var ln := width + rng.randf_range(-0.03, 0.03)
		var off := 0.0
		if missing > 0.0 and rng.randf() < missing:
			if rng.randf() < 0.5: continue           # gone
			ln *= rng.randf_range(0.35, 0.6)          # broken stub on one side
			off = (hw - ln * 0.5) * (1.0 if rng.randf() < 0.5 else -1.0)
		var slot := "new" if off == 0.0 and repairs > 0.0 and rng.randf() < repairs else "plank"
		m.plank(slot, p - up * th * 0.5 + right * (off + rng.randf_range(-0.012, 0.012)),
			right.rotated(up, deg_to_rad(rng.randf_range(-0.8, 0.8))), up,
			Vector3(0.15, th, ln), Vector2(rng.randf() * 4.0, rng.randf() * 4.0))
	# stringers (every ~1 m) or sleepers
	var seg := maxi(1, ceili(total / 1.0))
	if not low:
		for side: float in [-1.0, 1.0]:
			for i in seg:
				var a: Array = _at(total * i / seg); var b: Array = _at(total * (i + 1) / seg)
				var pa: Vector3 = (a[0] as Vector3) + (a[1] as Vector3) * side * (hw - 0.14) + Vector3.DOWN * (th + 0.08)
				var pb: Vector3 = (b[0] as Vector3) + (b[1] as Vector3) * side * (hw - 0.14) + Vector3.DOWN * (th + 0.08)
				m.timber("post", pa, pb + (pb - pa).normalized() * 0.02, 0.09, 0.16, Vector3.UP, Vector2(side, i))
	var nb := maxi(2, ceili(total / (post_spacing if not low else 0.9)) + 1)
	for i in nb:
		var s := clampf(total * i / (nb - 1), 0.25, total - 0.25)
		var r: Array = _at(s)
		var p: Vector3 = r[0]; var right: Vector3 = r[1]; var gy: float = r[2]
		if low:   # a sleeper under the duckboards
			m.timber("post", p - right * (hw + 0.05) + Vector3.DOWN * (th + 0.05), p + right * (hw + 0.05) + Vector3.DOWN * (th + 0.05), 0.12, 0.08, Vector3.UP, Vector2(i, 0))
			continue
		var bear_y := p.y - th - 0.16 - 0.06
		m.timber("post", p - right * (hw + 0.02) + Vector3.UP * (bear_y - p.y), p + right * (hw + 0.02) + Vector3.UP * (bear_y - p.y), 0.1, 0.12, Vector3.UP, Vector2(i, 1))
		if p.y - gy > 0.25:   # posts only where there's room under the deck
			for side: float in [-1.0, 1.0]:
				var top := p + right * side * (hw - 0.02) + Vector3.UP * (bear_y - p.y + 0.06)
				m.pole("post", Vector3(top.x, gy - 0.4, top.z), top, 0.07, 6)
	# rails
	var walls := TM.new()
	for side: float in [-1.0, 1.0]:
		if not (rails == "both" or (rails == "left" and side < 0) or (rails == "right" and side > 0)):
			continue
		var npost := maxi(1, ceili(total / post_spacing))
		var prev := Vector3.ZERO
		for i in npost + 1:
			var r: Array = _at(total * i / npost)
			var base: Vector3 = (r[0] as Vector3) + (r[1] as Vector3) * side * (hw + 0.05)
			var top := base + Vector3.UP * rail_height
			if rail_kind == "rope":
				m.pole("post", base + Vector3.DOWN * 0.3, top + Vector3.UP * 0.06, 0.05, 6)
				if i > 0: m.rope("rope", prev, top, 0.016, 0.07, 4, 5)
			else:
				m.timber("post", base + Vector3.DOWN * 0.3, top + Vector3.UP * 0.05, 0.08, 0.08, r[1], Vector2(i, side))
				if i > 0:
					m.timber("plank", prev + Vector3.UP * 0.03, top + Vector3.UP * 0.03, 0.09, 0.05, Vector3.UP, Vector2(i * 0.3, side))
			prev = top
		for i in n - 1:
			walls.wall(_pos[i] + _right[i] * side * (hw + 0.06), _pos[i + 1] + _right[i + 1] * side * (hw + 0.06), -0.1, 1.2)
	m.commit(self, {"plank": plank_material, "post": post_material, "rope": rope_material,
		"new": new_plank_material if new_plank_material else plank_material}, true, plank_material)
	walls.commit_collision(self)
	# collision: slabs between stations ~1 m apart, sharing their edges, plus a sunk lip at each end
	var body := TM.body(self, footstep)
	var cs := 0.0
	var prev_r: Array = _at(0.0)
	while cs < total - 1e-3:
		var ns := minf(cs + 1.0, total)
		var r: Array = _at(ns)
		var p0: Vector3 = prev_r[0]; var r0: Vector3 = prev_r[1]
		var p1: Vector3 = r[0]; var r1: Vector3 = r[1]
		TM.slab(body, p0 - r0 * hw, p0 + r0 * hw, p1 - r1 * hw, p1 + r1 * hw, 0.3)
		prev_r = r; cs = ns
	if ramp_ends and snap:
		for e in [[0, 1], [n - 1, n - 2]]:
			var p := _pos[e[0]]; var r := _right[e[0]]
			var out := (p - _pos[e[1]]); out.y = 0; out = out.normalized()
			var q := p + out * 0.8 + Vector3.DOWN * 0.1
			TM.slab(body, q - r * hw, q + r * hw, p - r * hw, p + r * hw, 0.3)
