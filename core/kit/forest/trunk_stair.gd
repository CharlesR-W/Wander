@tool
class_name TrunkStair
extends Node3D
## A timber spiral stair winding round a tree trunk up to a ring platform with a railing, as in
## places/adv-forest/concept/dream-forest-*.png. Recipe: docs/recipes/forest-dwelling.md.
##
## Origin = the trunk's axis at ground level (the foot of the first tread). Nothing is placed
## inside `trunk_radius`, except brackets and struts, which reach 0.35 m into the trunk so they meet
## uneven bark. The trunk itself (a GiantTree, a CSG cylinder) is not part of this node. **A trunk
## must stay within `trunk_radius` - 0.1 over the stair's height**, or bark pokes through the treads
## (the treads start 2 cm outside `trunk_radius`; an invisible guard just inside `trunk_radius`
## keeps the player from slipping into any gap between the treads and a thinner trunk).
##
## What it builds: wedge treads (two boards each, 0.17-0.18 m risers) housed in two curved closed
## stringers; outer post-and-rail with balusters (inner side: none, the trunk); bearers and knee
## struts back to the trunk under the stair; a ring deck of radial boards on joists, a rim beam,
## a ledger on the trunk and knee braces, with its own railing; stone pads at the foot. One mesh
## (one draw per material), collision: a smooth invisible helical ramp of thin convex slabs (the
## player and `wander walk` walk that, not the treads; it runs 3 cm under the nosings, as
## core/kit/curved_stairs.gd), the deck as slabs, and invisible 1.25 m guard walls along every
## open edge, so nobody falls off. The ring deck stops short of the space above the stair's top
## turn (`headroom`), leaving a stairwell with a rail across its end.
##
## Exports:
##  trunk_radius     m from the axis to the treads' inner edge (they start 2 cm outside it).
##  width            tread length (m), trunk side to outer edge. 1.0-1.2.
##  rise             platform floor height above the origin (m).
##  turns            how many times round the trunk the stair goes; 0 = as few as `max_slope` allows.
##  max_slope        steepest pitch (degrees) at the walking line (tread middle) when turns = 0.
##                   32 = a comfortable real stair; keep the inner edge under ~40 (the player tops out at 45).
##  step_height      target riser (m); the count is rounded so risers are equal.
##  start_angle_deg  where the first tread is: degrees from +X toward -Z (counter-clockwise seen from
##                   above). 0 = the stair starts on the trunk's +X side. -90 = its +Z side.
##  clockwise        false: climbs counter-clockwise seen from above (the trunk on your left);
##                   true: clockwise (the trunk on your right).
##  platform         build the ring deck at `rise` (false: the stair ends in a top tread).
##  platform_width   deck depth (m) from the treads' inner edge outward (wider than `width` = a
##                   balcony beyond the stair's line).
##  platform_arc     degrees of ring, starting where the stair arrives and going on the same way
##                   round. 360 = a full ring, cut back to leave headroom over the stair's top turn.
##  headroom         clear height (m) kept over the stair under the deck.
##  rails            outer post-and-rail on the stair and the deck (collision guards are always on).
##  rail_height      handrail height above the nosings / deck (m).
##  balusters        thin balusters between the rails (false: one mid rail).
##  brackets         bearers + knee struts back to the trunk under the stair and the deck.
##  bracket_spacing  m between stair brackets, along the outer edge.
##  openings         PackedFloat32Array of (angle_deg, width_m) pairs: gaps in the deck's outer rail,
##                   balusters and guard wall, for a bridge landing on the deck (angle as start_angle_deg).
##  inner_guard      invisible wall just inside trunk_radius (on by default; see above).
##  footstep         footstep kind for the ramp and the deck ("wood").
##  seed             tiny per-board wobble, so it reads as hand built.
##  tread_material, deck_material, timber_material (stringers, posts, rails, bearers),
##  stone_material   (pads at the foot). UV-mapped timber (grain along each piece) by default.
##  cast_shadows     the stair casts shadows (on).
## Harness: while `wander walk` runs it asks the place root for a 0.15 m nav cell and layered
## navmesh partitioning (metadata/nav_partition = 2), since the stair overlaps itself in plan.

const TimberMesh = preload("res://core/kit/traversal/timber_mesh.gd")

@export var trunk_radius := 2.3:
	set(v): trunk_radius = maxf(v, 0.2); _queue()
@export var width := 1.1:
	set(v): width = maxf(v, 0.5); _queue()
@export var rise := 9.0:
	set(v): rise = maxf(v, 0.5); _queue()
@export var turns := 0.0:
	set(v): turns = maxf(v, 0.0); _queue()
@export_range(15.0, 42.0) var max_slope := 32.0:
	set(v): max_slope = v; _queue()
@export var step_height := 0.175:
	set(v): step_height = clampf(v, 0.1, 0.25); _queue()
@export var start_angle_deg := 0.0:
	set(v): start_angle_deg = v; _queue()
@export var clockwise := false:
	set(v): clockwise = v; _queue()
@export var platform := true:
	set(v): platform = v; _queue()
@export var platform_width := 1.6:
	set(v): platform_width = maxf(v, 0.6); _queue()
@export_range(10.0, 360.0) var platform_arc := 360.0:
	set(v): platform_arc = v; _queue()
@export var headroom := 2.2:
	set(v): headroom = v; _queue()
@export var rails := true:
	set(v): rails = v; _queue()
@export var rail_height := 1.0:
	set(v): rail_height = v; _queue()
@export var balusters := true:
	set(v): balusters = v; _queue()
@export var brackets := true:
	set(v): brackets = v; _queue()
@export var bracket_spacing := 1.7:
	set(v): bracket_spacing = maxf(v, 0.5); _queue()
@export var openings := PackedFloat32Array():   ## pairs (angle_deg, width_m): gaps in the deck's outer rail and guard (a bridge lands there); angle as start_angle_deg
	set(v): openings = v; _queue()
@export var inner_guard := true:
	set(v): inner_guard = v; _queue()
@export var footstep := "wood":
	set(v): footstep = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var tread_material: Material = preload("res://assets/shared/prefabs/forest/dwelling/materials/dwell_timber.tres"):
	set(v): tread_material = v; _queue()
@export var deck_material: Material = preload("res://assets/shared/prefabs/forest/dwelling/materials/dwell_timber.tres"):
	set(v): deck_material = v; _queue()
@export var timber_material: Material = preload("res://assets/shared/prefabs/forest/dwelling/materials/dwell_timber_dark.tres"):
	set(v): timber_material = v; _queue()
@export var stone_material: Material = preload("res://assets/shared/prefabs/traversal/materials/trail_stone.tres"):
	set(v): stone_material = v; _queue()
@export var cast_shadows := true:
	set(v): cast_shadows = v; _queue()

const GAP := 0.02          # treads start this far outside trunk_radius
const TREAD_T := 0.055     # tread board thickness
const STRINGER_D := 0.32   # stringer depth (vertical)
const STRINGER_T := 0.07   # stringer thickness
const DECK_T := 0.05

var _queued := false
var _a0 := 0.0
var _s := 1.0
# derived (read by _rebuild helpers and by builders' scripts)
var steps := 0
var sweep := 0.0           ## radians the stair turns through (to the deck's start)
var deck_arc := 0.0        ## radians of deck actually built


func _ready() -> void:
	_rebuild()
	if not Engine.is_editor_hint():
		_nav_hints.call_deferred()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _nav_hints() -> void:
	TimberMesh.nav_hint(self, 0.15)
	if Harness.active and get_tree() and get_tree().current_scene:
		get_tree().current_scene.set_meta("nav_partition", NavigationMesh.SAMPLE_PARTITION_LAYERS)


## Point at radius r, stair parameter u (radians travelled from the first tread), height y.
func P(r: float, u: float, y: float) -> Vector3:
	var a := _a0 + _s * u
	return Vector3(r * cos(a), y, -r * sin(a))

func _rad(u: float) -> Vector3:
	var a := _a0 + _s * u
	return Vector3(cos(a), 0, -sin(a))

func _tan(u: float) -> Vector3:
	var a := _a0 + _s * u
	return Vector3(-sin(a), 0, -cos(a)) * _s


func _rebuild() -> void:
	_queued = false
	TimberMesh.clear(self)
	_a0 = deg_to_rad(start_angle_deg)
	_s = -1.0 if clockwise else 1.0
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var ri := trunk_radius + GAP
	var ro := ri + width
	var rw := ri + width * 0.5
	var n := maxi(2, roundi(rise / step_height))
	var sh := rise / n
	sweep = turns * TAU if turns > 0.0 else rise / (tan(deg_to_rad(max_slope)) * rw)
	var nt := n - 1 if platform else n          # treads below the deck (the n-th step is the deck)
	var da := sweep / (n - 1 if platform else n)
	steps = n
	var u_top := da * nt                         # where the deck starts (or the top tread ends)
	if not platform: u_top = da * n
	var slope_in := rad_to_deg(atan(sh / (da * trunk_radius)))
	if slope_in > 43.0:
		push_warning("TrunkStair %s: %.0f° at the inner edge; the player slides above 45°. Add turns or a bigger trunk_radius." % [name, slope_in])
	var m := TimberMesh.new()
	var nos := func(u: float) -> float: return sh * (u / da + 1.0)
	var a_start := -da * (sh - 0.03) / sh
	var a_land := da * (n - 1) + 0.03 / sh * da     # the ramp reaches `rise` 3 cm past the last nosing
	var ramp := func(u: float) -> float:
		return clampf((u - a_start) / (a_land - a_start), 0.0, 1.0) * rise

	# ---- treads: two wedge boards each, grain running out from the trunk
	var tread_count := nt if platform else n
	for i in tread_count:
		var y := sh * (i + 1)
		var ua := da * i - (0.025 / rw if i > 0 else 0.0)
		var ub := da * (i + 1)
		var um := (ua + ub) * 0.5
		var g := 0.009 / rw
		for half in [[ua, um - g * 0.5], [um + g * 0.5, ub]]:
			var u0: float = half[0] + rng.randf_range(-0.004, 0.004) / rw
			var u1: float = half[1] + rng.randf_range(-0.004, 0.004) / rw
			var yy := y + rng.randf_range(-0.004, 0.002)
			var r1 := ro - rng.randf_range(0.0, 0.03)
			var top := PackedVector3Array([P(ri, u0, yy), P(r1, u0, yy), P(r1, u1, yy), P(ri, u1, yy)])
			m.prism("tread", top, Vector3(0, -TREAD_T, 0), _tan((u0 + u1) * 0.5))

	# ---- closed stringers (inner against the trunk, outer under the rail)
	var s_top := func(u: float) -> float: return nos.call(u) + 0.05
	var u_s0 := -da * (sh - 0.05 + 0.0) / sh       # where the stringer top meets the ground
	var cap := rise - DECK_T if platform else rise + 0.05
	var s_span := func(u: float) -> Vector2:
		var t: float = minf(s_top.call(u), cap)
		return Vector2(maxf(t - STRINGER_D, 0.0), maxf(t, 0.0))
	for side in [0, 1]:
		var r: float = ri if side == 0 else ro
		var t_out: float = -0.06 if side == 0 else STRINGER_T
		_band(m, "timber", r, t_out, u_s0, u_top, s_span)

	# ---- stone pads under the foot of the stringers
	for side in [0, 1]:
		var r: float = (ri - 0.03) if side == 0 else (ro + 0.035)
		var c := P(r, u_s0 + 0.12 / r, 0.03)
		m.stone("stone", c, Basis(Vector3.UP, _a0 + _s * u_s0), Vector3(0.34, 0.16, 0.42), rng, 0.15)

	# ---- brackets: bearer under both stringers into the trunk + a knee strut
	if brackets:
		var du := bracket_spacing / ro
		var u := u_s0 + du * 0.8
		while u < u_top - du * 0.3:
			var yb: float = s_top.call(u) - STRINGER_D
			if yb > 0.55:
				_bracket(m, u, yb, trunk_radius - 0.35, ro + STRINGER_T + 0.06, ro - 0.05)
			u += du

	# ---- outer rail on the stair
	var r_post := ro + STRINGER_T + 0.045
	var u_r0 := -da * 0.25
	if rails:
		var arc := (u_top - u_r0) * r_post
		var np := maxi(2, ceili(arc / 1.15) + 1)
		for k in np:
			var u := u_r0 + (u_top - u_r0) * k / (np - 1)
			if k == np - 1: u -= 0.06 / r_post
			var yb: float = maxf(s_top.call(u) - STRINGER_D - 0.04, 0.0)
			var yt: float = nos.call(u) + rail_height
			m.timber("timber", P(r_post, u, yb), P(r_post, u, yt + 0.02), 0.09, 0.09, _rad(u))
		var segs := maxi(4, ceili((u_top - u_r0) / deg_to_rad(4.0)))
		for k in segs:
			var u0 := u_r0 + (u_top - u_r0) * k / segs
			var u1 := u_r0 + (u_top - u_r0) * (k + 1) / segs
			var e0 := 0.02 / r_post if k > 0 else 0.0
			var y0: float = nos.call(u0 - e0); var y1: float = nos.call(u1)
			m.timber("timber", P(r_post, u0 - e0, y0 + rail_height + 0.05), P(r_post, u1, y1 + rail_height + 0.05), 0.08, 0.065, Vector3.UP)
			if not balusters:
				m.timber("timber", P(r_post, u0 - e0, y0 + rail_height * 0.5), P(r_post, u1, y1 + rail_height * 0.5), 0.05, 0.06, Vector3.UP)
		if balusters:
			var rb := ro + STRINGER_T * 0.5
			var nb := ceili((u_top - u_r0) * rb / 0.15)
			for k in nb:
				var u := u_r0 + (u_top - u_r0) * (k + 0.5) / nb
				var y0: float = s_top.call(u)
				m.timber("timber", P(rb, u, y0 - 0.02), P(rb, u, nos.call(u) + rail_height + 0.02), 0.035, 0.035, _rad(u))

	# ---- deck
	var rp := ri + platform_width
	deck_arc = 0.0
	if platform:
		var want := deg_to_rad(platform_arc)
		var x := 0.0
		var stepx := deg_to_rad(1.0)
		while x + stepx <= want + 1e-4:
			var ok := true
			var xx := x + stepx
			for k in range(1, 4):
				var ub := u_top + xx - TAU * k
				if ub >= a_start - 0.2 and ub <= u_top and rise - float(ramp.call(ub)) < headroom + 0.35:
					ok = false
			if not ok: break
			x = xx
		deck_arc = x
		var full := deck_arc >= TAU - 0.01
		# boards
		var rm := (ri + rp) * 0.5
		var nb := maxi(1, roundi(deck_arc * rm / 0.16))
		var pitch := deck_arc / nb
		for k in nb:
			var u0 := u_top + pitch * k + 0.005 / rm
			var u1 := u_top + pitch * (k + 1) - 0.005 / rm
			var r1 := rp - rng.randf_range(0.0, 0.025)
			var top := PackedVector3Array([P(ri, u0, rise), P(r1, u0, rise), P(r1, u1, rise), P(ri, u1, rise)])
			m.prism("deck", top, Vector3(0, -DECK_T, 0), _tan((u0 + u1) * 0.5))
		# joists, rim, ledger, braces
		var jy := rise - DECK_T
		var nj := maxi(2, ceili(deck_arc / deg_to_rad(16.0)) + 1)
		for k in nj:
			var u := u_top + deck_arc * k / (nj - 1)
			u += (0.06 / rm) * (1.0 if k == 0 else (-1.0 if k == nj - 1 else 0.0))
			m.timber("timber", P(trunk_radius - 0.3, u, jy - 0.09), P(rp - 0.06, u, jy - 0.09), 0.08, 0.18, Vector3.UP)
			if brackets and k % 2 == 0:
				var drop := rp - trunk_radius + 0.1
				m.timber("timber", P(rp - 0.3, u, jy - 0.16), P(trunk_radius - 0.25, u, jy - 0.16 - drop), 0.09, 0.09, _rad(u).cross(Vector3.UP))
		_band(m, "timber", rp, -0.08, u_top, u_top + deck_arc, func(_u: float) -> Vector2: return Vector2(jy - 0.24, jy))
		_band(m, "timber", ri, -0.07, u_top, u_top + deck_arc, func(_u: float) -> Vector2: return Vector2(jy - 0.22, jy))
		# rail round the outer edge, across the start (outside the stair) and across the far end
		if rails:
			var rr := rp + 0.045
			var arc := deck_arc * rr
			var np := maxi(2, ceili(arc / 1.2) + 1)
			for k in np:
				var u := u_top + deck_arc * k / (np - 1)
				if full and k == np - 1: break
				if _in_opening(u, rr, 0.1): continue
				m.timber("timber", P(rr, u, jy - 0.26), P(rr, u, rise + rail_height + 0.02), 0.09, 0.09, _rad(u))
			var segs := maxi(4, ceili(deck_arc / deg_to_rad(4.0)))
			for k in segs:
				var u0 := u_top + deck_arc * k / segs - (0.02 / rr if k > 0 else 0.0)
				var u1 := u_top + deck_arc * (k + 1) / segs
				if _in_opening((u0 + u1) * 0.5, rr): continue
				m.timber("timber", P(rr, u0, rise + rail_height + 0.05), P(rr, u1, rise + rail_height + 0.05), 0.08, 0.065, Vector3.UP)
				if not balusters:
					m.timber("timber", P(rr, u0, rise + rail_height * 0.5), P(rr, u1, rise + rail_height * 0.5), 0.05, 0.06, Vector3.UP)
			if balusters:
				var nbal := ceili(deck_arc * rr / 0.15)
				for k in nbal:
					var u := u_top + deck_arc * (k + 0.5) / nbal
					if _in_opening(u, rr): continue
					m.timber("timber", P(rr - 0.02, u, jy - 0.2), P(rr - 0.02, u, rise + rail_height + 0.02), 0.035, 0.035, _rad(u))
			for i in range(0, openings.size() - 1, 2):
				for sgn in [-1.0, 1.0]:
					var ae: float = deg_to_rad(openings[i]) + sgn * (openings[i + 1] * 0.5 + 0.06) / rr
					var ue: float = u_top + fposmod((ae - _a0) * _s - u_top, TAU)
					if ue <= u_top + deck_arc:
						m.timber("timber", P(rr, ue, jy - 0.26), P(rr, ue, rise + rail_height + 0.12), 0.11, 0.11, _rad(ue))
			# radial rails: across the deck's start outside the stair, across the far end
			var ends := [[u_top + 0.05 / rr, r_post, rr]]
			if not full: ends.append([u_top + deck_arc - 0.05 / rr, trunk_radius - 0.1, rr])
			for e in ends:
				var u: float = e[0]; var ra: float = e[1]; var rb: float = e[2]
				if rb - ra < 0.15: continue
				m.timber("timber", P(ra, u, rise + rail_height + 0.05), P(rb, u, rise + rail_height + 0.05), 0.08, 0.065, Vector3.UP)
				m.timber("timber", P(ra, u, rise + rail_height * 0.5), P(rb, u, rise + rail_height * 0.5), 0.05, 0.06, Vector3.UP)
				if ra < ri: m.timber("timber", P(ri + 0.05, u, jy - 0.2), P(ri + 0.05, u, rise + rail_height + 0.02), 0.09, 0.09, _rad(u))

	var mi := m.commit(self, {"tread": tread_material, "deck": deck_material, "timber": timber_material,
		"stone": stone_material}, cast_shadows, timber_material)
	if mi: mi.add_to_group("nav_skip")    # the navmesh comes from the ramp, deck and guards only

	# ---- collision: helical ramp, deck, guards
	var body := TimberMesh.body(self, footstep, "_Ramp")
	var r_in := trunk_radius - 0.08
	var r_out := ro + STRINGER_T
	var ramp_end := u_top if platform else da * n
	var marks: Array = [a_start]
	var nseg := maxi(4, ceili((a_land - a_start) / deg_to_rad(4.0)))
	for j in range(1, nseg + 1): marks.append(a_start + (a_land - a_start) * j / nseg)
	if platform: marks.append(a_land + 0.12 / ri)      # flat at `rise`, under the deck's first boards
	elif ramp_end > a_land + 1e-3: marks.append(ramp_end)
	for j in marks.size() - 1:
		var u0: float = marks[j]; var u1: float = marks[j + 1]
		var h0: float = ramp.call(u0); var h1: float = ramp.call(u1)
		TimberMesh.slab(body, P(r_in, u0, h0), P(r_out, u0, h0), P(r_in, u1, h1), P(r_out, u1, h1), 0.3)
	if platform and deck_arc > 0.0:
		var nds := maxi(2, ceili(deck_arc / deg_to_rad(6.0)))
		for j in nds:
			var u0 := a_land if j == 0 else u_top + deck_arc * j / nds
			var u1 := u_top + deck_arc * (j + 1) / nds + 0.002
			TimberMesh.slab(body, P(r_in, u0, rise), P(rp + 0.07, u0, rise), P(r_in, u1, rise), P(rp + 0.07, u1, rise), 0.3)
	# guards (invisible walls, 1.25 m above the walking surface)
	var gsegs := maxi(4, ceili((ramp_end - a_start) / deg_to_rad(4.0)))
	for j in gsegs:
		var u0 := a_start + (ramp_end - a_start) * j / gsegs
		var u1 := a_start + (ramp_end - a_start) * (j + 1) / gsegs
		var h0: float = ramp.call(u0); var h1: float = ramp.call(u1)
		if h1 > 0.25:
			_wall(m, P(r_out + 0.02, u0, h0), P(r_out + 0.02, u1, h1))
		if inner_guard and h1 > 0.25:
			_wall(m, P(trunk_radius - 0.03, u0, h0), P(trunk_radius - 0.03, u1, h1))
	if platform and deck_arc > 0.0:
		var rr := rp + 0.07
		var segs := maxi(4, ceili(deck_arc / deg_to_rad(4.0)))
		for j in segs:
			var u0 := u_top + deck_arc * j / segs; var u1 := u_top + deck_arc * (j + 1) / segs
			if not _in_opening((u0 + u1) * 0.5, rr, -0.1): _wall(m, P(rr, u0, rise), P(rr, u1, rise))
			if inner_guard: _wall(m, P(trunk_radius - 0.03, u0, rise), P(trunk_radius - 0.03, u1, rise))
		_wall(m, P(r_out + 0.02, u_top, rise), P(rr, u_top, rise))
		if deck_arc < TAU - 0.01:
			_wall(m, P(trunk_radius - 0.1, u_top + deck_arc, rise), P(rr, u_top + deck_arc, rise))
	m.commit_collision(self, footstep, "_Guards")


## Is stair parameter u, at radius r, inside one of the deck `openings` (widened by `pad` m)?
func _in_opening(u: float, r: float, pad := 0.0) -> bool:
	var a := _a0 + _s * u
	for i in range(0, openings.size() - 1, 2):
		var d := absf(wrapf(a - deg_to_rad(openings[i]), -PI, PI))
		if d * r < openings[i + 1] * 0.5 + pad: return true
	return false


func _wall(m: TimberMesh, a: Vector3, b: Vector3) -> void:
	m.wall(a, b, -0.2, 1.25)


## A curved timber band at radius r (thickness t: + outward, - inward) from u0 to u1, its bottom and
## top heights given by span(u) -> Vector2(bottom, top). Sampled in 4-degree chords.
func _band(m: TimberMesh, slot: String, r: float, t: float, u0: float, u1: float, span: Callable) -> void:
	var segs := maxi(2, ceili((u1 - u0) / deg_to_rad(4.0)))
	for j in segs:
		var a := u0 + (u1 - u0) * j / segs
		var b := u0 + (u1 - u0) * (j + 1) / segs
		var sa: Vector2 = span.call(a); var sb: Vector2 = span.call(b)
		if sa.y - sa.x < 0.005 and sb.y - sb.x < 0.005: continue
		sa.x = minf(sa.x, sa.y - 0.005); sb.x = minf(sb.x, sb.y - 0.005)
		var quad := PackedVector3Array([P(r, a, sa.y), P(r, b, sb.y), P(r, b, sb.x), P(r, a, sa.x)])
		m.prism(slot, quad, _rad((a + b) * 0.5) * t, Vector3.UP)


## Bearer under the stair at u (top at y) from inside the trunk out past the stringer, and a knee
## strut from under its outer end down to the trunk.
func _bracket(m: TimberMesh, u: float, y: float, r_in: float, r_out: float, r_knee: float) -> void:
	m.timber("timber", P(r_in, u, y - 0.06), P(r_out, u, y - 0.06), 0.09, 0.12, Vector3.UP)
	var drop := (r_knee - r_in) * 0.9
	if y - 0.12 - drop > 0.15:
		m.timber("timber", P(r_knee, u, y - 0.1), P(r_in + 0.05, u, y - 0.1 - drop), 0.085, 0.085, _rad(u).cross(Vector3.UP))
