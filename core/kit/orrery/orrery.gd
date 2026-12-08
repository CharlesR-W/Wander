@tool
class_name Orrery
extends Node3D
## The Orrery: an enormous brass-and-stone machine you walk into (docs/recipes/orrery.md).
## Prefab: res://assets/shared/prefabs/orrery/orrery.tscn (one [[prop]] line). Origin = the ground
## at the centre of the stone floor; the drum's front door faces -Z.
##
## What is where (radius 44 = the default; everything radial scales with radius / 44, heights are fixed):
##  ground (y 0): a 16 m paved floor with a zodiac ring; the stone drum (r 7) with doors at -Z and +Z,
##    the turning drive shaft inside behind a rail, and a stair (240 deg) up inside the wall.
##  drum roof (y 8): three spokes out to the GALLERY, a 3 m walkway ring at r 26 on the same level.
##    The GARDEN sphere (glass dome on a bronze bowl, r 5.5) sits on the gallery at 200 deg; the
##    gallery runs through it. A SPUR leaves the gallery at 330 deg toward the OUTER RING (r 44).
##  hub tower (r 3) with a stair (270 deg) wound round it from the roof to the HUB DECK (y 18, r 8),
##    an engraved brass floor and the LEVER; above it the spindle, planet arms and the SUN (y 36.5).
##  Both stairs keep their slope under ~0.5 on the walking line and the place gets layered navmesh
##    regions (see _ready): `walk` bakes landscapes at 0.25 m cells and steeper or stacked spirals break.
##  the MOON (pewter sphere, r 4.6, a room with a window to the sea) stands on its own column outside
##    the outer ring at 20 deg, reached only along the outer ring.
##  the OUTER RING rests tilted (`bridge_tilt`) on two trunnion pylons; the lever lowers it into the
##    plane of the gallery, where it becomes the walkway from the spur to the Moon, and lights the sun.
## Motion: decorative rings precess, planet arms orbit, the sun and gears turn (no collision on any of
## them). The only walkable mover is the outer ring, and it moves once (align), between two rest states.
## `wander walk` can't pull levers, so under `walk` the ring starts aligned (`walk_aligned`).
## Columns (gallery legs, spur strut, garden and moon columns, trunnion pylons) run down to
## -`pylon_depth` so they reach the ground or the sea wherever the prop stands.

const OM = preload("res://core/kit/orrery/orrery_mesh.gd")
const CurvedStairs = preload("res://core/kit/curved_stairs.gd")
const ActuatorScript = preload("res://core/kit/traversal/actuator.gd")
const MAT := "res://assets/shared/prefabs/orrery/materials/"
const Y1 := 8.0          # drum roof, spokes, gallery, spur, outer ring, garden and moon floors
const Y2 := 18.0         # hub deck
const DRUM_R := 7.0
const ROOF_R := 9.2      # the roof walk: a balcony ring round the drum top, so the roof is 2.5 m+ wide everywhere
const HUB_R := 8.0
const TOWER_R := 3.0
const SPOKES := [80.0, 200.0, 320.0]
const DOORS := [90.0, 270.0]
const WINDOWS := [45.0, 135.0, 225.0, 315.0]
const GARDEN_A := 200.0
const SPUR_A := 330.0
const MOON_A := 20.0
const DRUM_STAIR_A := 115.0   # first step of the drum stair (240 deg sweep, counter-clockwise)
const DRUM_SWEEP := 240.0    # gentle enough (slope < 0.5 on the walking line) for the walk navmesh's 0.25 m cells
const HUB_STAIR_A := 10.0     # first step of the hub stair (270 deg sweep), just past the drum stair's top

@export var radius := 44.0:                 ## outer ring radius (m); 30..60
	set(v): radius = clampf(v, 30.0, 60.0); _queue()
@export_range(0, 5) var rings := 3:         ## decorative armillary rings round the sun
	set(v): rings = v; _queue()
@export_range(0, 4) var planets := 4:       ## planets on arms from the spindle
	set(v): planets = v; _queue()
@export_range(0.0, 1.0) var weathering := 0.55:   ## 0 polished brass .. 1 green with verdigris
	set(v): weathering = v; _apply_weathering()
@export var running := true                 ## decorative motion on
@export var speed := 1.0                    ## motion speed multiplier
@export var aligned := false:               ## start with the outer ring lowered (the bridge made)
	set(v): aligned = v; _queue()
@export var walk_aligned := true            ## under `wander walk` start aligned
@export var sun_lit := false:               ## start with the sun lit (align() lights it)
	set(v): sun_lit = v; _queue()
@export var bridge_tilt := 12.0:            ## degrees the outer ring rests out of the gallery plane
	set(v): bridge_tilt = v; _queue()
@export var align_seconds := 16.0
@export var pylon_depth := 60.0:            ## columns run down this far below the origin
	set(v): pylon_depth = v; _queue()
@export var interiors := true:              ## furnish the garden and the moon room
	set(v): interiors = v; _queue()
@export var lights := true:                 ## drum lantern, moon-room lamp, sun light when lit
	set(v): lights = v; _queue()
@export var sounds := true:
	set(v): sounds = v; _queue()
@export var cast_shadows := true:
	set(v): cast_shadows = v; _queue()

signal aligned_done

var _queued := false
var k := 1.0
var _mats := {}
var _spin: Array = []          # [node, axis(Vector3 local), degrees per second]
var _bridge: AnimatableBody3D
var _bridge_axis := Vector3.RIGHT
var _bridge_sign := 1.0
var _align_t := -1.0           # <0 idle; 0..1 moving
var _is_aligned := false
var _stop_bar: Node3D
var _stop_body: StaticBody3D
var _sun_mesh: MeshInstance3D
var _sun_light: OmniLight3D
var _glow_from := 0.0
var _boost := 1.0
var _grind: AudioStreamPlayer3D
var _clunk: AudioStreamPlayer3D
var _bell: AudioStreamPlayer3D
var _weather_nodes: Array[GeometryInstance3D] = []
var _lamp_mats: Array[StandardMaterial3D] = []
## Nodes whose trigger() runs when the ring has settled (an events Sequence: nightfall, a chime).
@export var then: Array[NodePath] = []
## What the hub lever drives: empty = align() on this Orrery; or a node (an events Sequence that
## calls align() and finish_align() and turns the sky) and its method.
@export var lever_target: NodePath
## One armillary ring (0..rings-1) with a length missing between broken_arc.x and .y degrees; -1 = none.
@export var broken_ring := -1:
	set(v): broken_ring = v; _queue()
@export var broken_arc := Vector2(200.0, 226.0):
	set(v): broken_arc = v; _queue()
@export var lever_method: StringName = &"trigger"

func _ready() -> void:
	# The two helical stairs stack in plan (drum stair under the hub stair); Recast's default watershed
	# regions then break the walk navmesh into islands. Ask the place for layered regions, as a module
	# root would through metadata/nav_partition (the scaffold copies that only from modules for now).
	if not Engine.is_editor_hint() and owner != null and not owner.has_meta("nav_partition"):
		owner.set_meta("nav_partition", 2)
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _m(name_: String) -> Material:
	if not _mats.has(name_):
		var p := MAT + name_ + ".tres"
		_mats[name_] = load(p) if ResourceLoader.exists(p) else null
	return _mats[name_]

func _slot_mats() -> Dictionary:
	return {"brass": _m("brass"), "engraved": _m("brass_engraved"), "rose": _m("brass_rose"),
		"bright": _m("brass_bright"), "bronze": _m("bronze_dark"), "verd": _m("copper_verdigris"),
		"pewter": _m("pewter"), "blue": _m("enamel_blue"), "red": _m("enamel_red"), "sun": _m("sun_core"),
		"deck": _m("deck_oak"), "glass": _m("glass_old"), "window": _m("glass_window"), "rail": _m("brass_plain"),
		"stone": load("res://assets/library/textures/old_stone_wall/old_stone_wall.tres"),
		"ashlar": load("res://assets/library/textures/stone_block_wall/stone_block_wall.tres"),
		"lining": load("res://assets/shared/materials/furniture_walnut.tres")}

static func P(r: float, a_deg: float, y: float) -> Vector3:
	var a := deg_to_rad(a_deg)
	return Vector3(r * cos(a), y, -r * sin(a))

func _clear() -> void:
	for c in get_children(true):
		if c.name.begins_with("_"): c.free()
	_spin.clear()
	_weather_nodes.clear()
	_lamp_mats.clear()

# ------------------------------------------------------------------ build
func _rebuild() -> void:
	_queued = false
	_clear()
	k = radius / 44.0
	var walk_mode: bool = not Engine.is_editor_hint() and Harness.active and "walk" in Harness.job.get("tasks", [])
	_is_aligned = aligned or (walk_aligned and walk_mode)
	var root := Node3D.new()
	root.name = "_Static"
	add_child(root, false, Node.INTERNAL_MODE_FRONT)
	var body := StaticBody3D.new()
	body.name = "_Body"
	body.set_meta("footstep", "metal")
	root.add_child(body, false, Node.INTERNAL_MODE_FRONT)
	var m := OM.new()      # main static mesh
	var d := OM.new()      # small detail (rails, studs): drawn in 14 m cells, each only within 70 m
	var rv := OM.new()     # every rivet: 10 m cells, each only within 24 m
	m.rivet_sink = rv
	d.rivet_sink = rv
	_build_ground(m, d)
	_build_drum(m, d, root)
	_build_roof_and_hub(m, d, root)
	_build_spokes_gallery(m, d)
	_build_garden(m, d, root)
	_build_moon(m, d, root)
	_build_pylons(m, d)
	_build_hub_furniture(m, d, root)
	# The main mesh in six parts the drum occluder can hide whole: the drum and roof walk, the hub tower
	# above it, and four 90-degree sectors of everything beyond r 10 (their boxes stay outside the drum
	# wall). 20 m grid cells (tried 2026-12-07) added 66 draws; this adds a handful.
	var part := func(c: Vector3) -> int:
		var r := Vector2(c.x, c.z).length()
		if r < 10.0: return 0 if c.y < Y1 + 1.0 else 1
		return 2 + int(fposmod(rad_to_deg(atan2(-c.z, c.x)) + 45.0, 360.0) / 90.0) % 4
	for mi in m.commit_parts(root, _slot_mats(), part, cast_shadows, _m("brass"), "_Mesh"):
		_weather_nodes.append(mi)
	_build_drum_occluder(root)
	_commit_cells(d, root, "_Detail", 14.0, 40.0)
	_commit_cells(rv, root, "_Rivets", 10.0, 20.0)
	m.commit_body(body)
	d.commit_body(body)
	_build_drive(root)
	_build_wall_gears(root)
	_build_bridge(root)
	_build_sun(root)
	_build_arms(root)
	_build_rings(root)
	_build_interaction(root)
	_apply_weathering()
	_set_glow(1.0 if (sun_lit or _is_aligned) else 0.0)

func _commit(b: OM, owner_: Node3D, name_: String, vis_end: float, shadows := true) -> MeshInstance3D:
	var mi := b.commit(owner_, _slot_mats(), cast_shadows and shadows, _m("brass"), name_)
	if vis_end > 0.0:
		mi.visibility_range_end = vis_end
		mi.visibility_range_end_margin = 20.0
		mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	_weather_nodes.append(mi)
	return mi

## Small parts in cells, each drawn only near the camera (OM.commit_cells); no shadows.
func _commit_cells(b: OM, owner_: Node3D, name_: String, cell: float, vis_end: float) -> void:
	for mi in b.commit_cells(owner_, _slot_mats(), cell, vis_end, _m("brass"), name_):
		_weather_nodes.append(mi)

func _apply_weathering() -> void:
	for gi in _weather_nodes:
		if is_instance_valid(gi):
			gi.set_instance_shader_parameter("weathering", weathering)

# angular half-width (deg) of something `w` m wide at radius r
static func _hw(w: float, r: float) -> float:
	return rad_to_deg(w * 0.5 / r)

# [0, 360) minus gaps ([centre, halfwidth] in degrees) -> list of [a0, a1] in degrees
static func _ranges(gaps: Array) -> Array:
	var cuts: Array = []
	for g in gaps:
		cuts.append([fposmod(g[0] - g[1], 360.0), fposmod(g[0] - g[1], 360.0) + 2.0 * g[1]])
	cuts.sort_custom(func(a, b): return a[0] < b[0])
	if cuts.is_empty(): return [[0.0, 360.0]]
	var out: Array = []
	for i in cuts.size():
		var e: float = cuts[i][1]
		var s: float = cuts[(i + 1) % cuts.size()][0] + (360.0 if i == cuts.size() - 1 else 0.0)
		if s - e > 0.05: out.append([e, s])
	return out

static func _segs(a0: float, a1: float, r: float, step := 1.0) -> int:
	return maxi(2, ceili(deg_to_rad(absf(a1 - a0)) * r / step))

func _rev(b: OM, slot: String, prof: PackedVector2Array, a0: float, a1: float, opts := {}, step := 1.0) -> void:
	var rmax := 0.0
	for p in prof: rmax = maxf(rmax, p.x)
	b.revolve(slot, prof, deg_to_rad(a0), deg_to_rad(a1), _segs(a0, a1, rmax, step), opts)

func _rev_ranges(b: OM, slot: String, prof: PackedVector2Array, gaps: Array, opts := {}, caps := false) -> void:
	for r in _ranges(gaps):
		_rev(b, slot, prof, r[0], r[1], opts)
		if caps:
			b.revolve_cap(slot, prof, deg_to_rad(r[0]), -1.0)
			b.revolve_cap(slot, prof, deg_to_rad(r[1]), 1.0)

func _rail_ranges(b: OM, r: float, y: float, gaps: Array, opts := {}) -> void:
	for rg in _ranges(gaps):
		b.rail_arc(r, deg_to_rad(rg[0]), deg_to_rad(rg[1]), y, opts)

func _rivet_arc(b: OM, slot: String, r: float, y: float, n: Vector3, a0: float, a1: float, step := 0.45, size := 0.035, radial_n := false) -> void:
	var cnt := _segs(a0, a1, r, step)
	for i in cnt:
		var a := lerpf(a0, a1, (i + 0.5) / cnt)
		var nn := n
		if radial_n: nn = P(1.0, a, 0.0) * n.x + Vector3(0, n.y, 0)
		b.rivet(slot, P(r, a, y), nn, size)

# ------------------------------------------------------------------ ground
func _build_ground(m: OM, d: OM) -> void:
	var rp := 16.0 * maxf(k, 0.85)
	m.collide = true
	_rev(m, "ashlar", PackedVector2Array([Vector2(rp + 0.3, -0.9), Vector2(rp + 0.3, -0.02), Vector2(rp, 0.08), Vector2(0.01, 0.08)]), 0, 360, {"closed": false}, 2.0)
	m.collide = false
	# a brass zodiac ring let into the paving, and a bronze kerb at its edges
	_rev(m, "engraved", PackedVector2Array([Vector2(rp - 0.4, 0.085), Vector2(rp - 1.6, 0.085)]), 0, 360, {"closed": false})
	_rev(m, "bronze", PackedVector2Array([Vector2(rp - 0.3, 0.08), Vector2(rp - 0.3, 0.1), Vector2(rp - 0.4, 0.1), Vector2(rp - 0.4, 0.085)]), 0, 360, {"closed": false})
	_rev(m, "bronze", PackedVector2Array([Vector2(rp - 1.6, 0.085), Vector2(rp - 1.6, 0.1), Vector2(rp - 1.7, 0.1), Vector2(rp - 1.7, 0.08)]), 0, 360, {"closed": false})
	# twelve bronze sector studs
	for i in 12:
		d.rivet("bronze", P(rp - 1.0, i * 30.0, 0.085), Vector3.UP, 0.18)

# ------------------------------------------------------------------ drum
## An occluder inside the drum's stone wall (r 6.5, openings left clear with a margin) and its roof
## (outside the stair hole) and floor: from inside the drum the gallery, rings, garden, moon, shore and most
## ground cells are culled; from outside, the drum's interior is.
func _build_drum_occluder(root: Node3D) -> void:
	var r := DRUM_R - 0.5
	var verts := PackedVector3Array()
	var idx := PackedInt32Array()
	var quad := func(a: Vector3, b: Vector3, c: Vector3, e: Vector3) -> void:
		var i0 := verts.size()
		verts.append_array(PackedVector3Array([a, b, c, e]))
		idx.append_array(PackedInt32Array([i0, i0 + 1, i0 + 2, i0, i0 + 2, i0 + 3]))
	var door_hw := rad_to_deg(1.15 / 6.5) + 3.0
	var win_hw := rad_to_deg(0.32 / 6.5) + 3.0
	var step := 6.0
	var a := 0.0
	while a < 360.0 - 1e-3:
		var a1 := minf(a + step, 360.0)
		var mid := (a + a1) * 0.5
		# height bands of solid wall at this angle
		var bands: Array = [[0.0, 7.4]]
		for dc: float in DOORS:
			if absf(angle_difference(deg_to_rad(mid), deg_to_rad(dc))) < deg_to_rad(door_hw + step * 0.5):
				bands = [[3.6, 7.4]]
		for wc: float in WINDOWS:
			if absf(angle_difference(deg_to_rad(mid), deg_to_rad(wc))) < deg_to_rad(win_hw + step * 0.5):
				bands = [[0.0, 2.4], [4.9, 7.4]]
		for bnd in bands:
			var y0: float = bnd[0]; var y1: float = bnd[1]
			quad.call(P(r, a, y0), P(r, a1, y0), P(r, a1, y1), P(r, a, y1))
		a = a1
	# roof, outside the stair hole's sector
	var hole0 := DRUM_STAIR_A + (1.0 - 3.0 / (Y1 - 0.08)) * DRUM_SWEEP - 4.0
	var hole1 := DRUM_STAIR_A + DRUM_SWEEP + 6.0
	var ry := Y1 - 0.35
	a = 0.0
	while a < 360.0 - 1e-3:
		var a1 := minf(a + step, 360.0)
		var mid := fposmod((a + a1) * 0.5 - hole0, 360.0)
		if mid > fposmod(hole1 - hole0, 360.0) + step * 0.5:
			quad.call(P(TOWER_R, a, ry), P(r + 0.4, a, ry), P(r + 0.4, a1, ry), P(TOWER_R, a1, ry))
		a = a1
	# floor, just under the paving: the pylons and ground below are hidden from inside too
	a = 0.0
	while a < 360.0 - 1e-3:
		var a1 := minf(a + step, 360.0)
		var i0 := verts.size()
		verts.append_array(PackedVector3Array([Vector3(0, -0.05, 0), P(r, a, -0.05), P(r, a1, -0.05)]))
		idx.append_array(PackedInt32Array([i0, i0 + 1, i0 + 2]))
		a = a1
	var occ := ArrayOccluder3D.new()
	occ.set_arrays(verts, idx)
	var oi := OccluderInstance3D.new()
	oi.name = "_DrumOccluder"
	oi.occluder = occ
	root.add_child(oi, false, Node.INTERNAL_MODE_FRONT)

func _build_drum(m: OM, d: OM, root: Node3D) -> void:
	var ri := DRUM_R - 1.0
	var ro := DRUM_R
	var door_hw := rad_to_deg(1.15 / 6.5)
	var win_hw := rad_to_deg(0.32 / 6.5)
	var opens: Array = []   # [centre deg, half deg, y0, y1]
	for a: float in DOORS: opens.append([a, door_hw, 0.0, 3.3])
	for a: float in WINDOWS: opens.append([a, win_hw, 2.6, 4.7])
	var ys: Array = [0.0, 7.4]
	for o in opens:
		if not (o[2] in ys): ys.append(o[2])
		if not (o[3] in ys): ys.append(o[3])
	ys.sort()
	m.collide = true
	for bi in ys.size() - 1:
		var y0: float = ys[bi]; var y1: float = ys[bi + 1]
		var gaps: Array = []
		for o in opens:
			if o[2] <= y0 + 1e-3 and o[3] >= y1 - 1e-3: gaps.append([o[0], o[1]])
		for rg in _ranges(gaps):
			_rev(m, "stone", PackedVector2Array([Vector2(ro, y0), Vector2(ro, y1)]), rg[0], rg[1], {"closed": false})
			_rev(m, "stone", PackedVector2Array([Vector2(ri, y1), Vector2(ri, y0)]), rg[0], rg[1], {"closed": false})
			if not gaps.is_empty():
				var box := PackedVector2Array([Vector2(ri, y0), Vector2(ro, y0), Vector2(ro, y1), Vector2(ri, y1)])
				m.revolve_cap("ashlar", box, deg_to_rad(rg[0]), -1.0)
				m.revolve_cap("ashlar", box, deg_to_rad(rg[1]), 1.0)
	m.collide = false
	for o in opens:
		var a0: float = o[0] - o[1]; var a1: float = o[0] + o[1]
		if o[2] > 0.01:   # sill
			_rev(m, "ashlar", PackedVector2Array([Vector2(ro + 0.12, o[2]), Vector2(ri, o[2])]), a0, a1, {"closed": false})
		_rev(m, "ashlar", PackedVector2Array([Vector2(ri, o[3]), Vector2(ro + 0.12, o[3])]), a0, a1, {"closed": false})
	# door frames: stone architrave and a bronze lintel plate
	for a: float in DOORS:
		var c := P(ro + 0.08, a, 0.0)
		var rad := P(1, a, 0); var tan := Vector3(-rad.z, 0, rad.x)
		for s: float in [-1.0, 1.0]:
			m.box_axes("ashlar", c + tan * s * 1.42 + Vector3(0, 1.75, 0), tan, Vector3.UP, rad, Vector3(0.5, 3.5, 0.3))
		m.box_axes("ashlar", c + Vector3(0, 3.65, 0), tan, Vector3.UP, rad, Vector3(3.4, 0.7, 0.34))
		m.box_axes("bronze", c + rad * 0.12 + Vector3(0, 3.65, 0), tan, Vector3.UP, rad, Vector3(1.6, 0.42, 0.06))
		for s: float in [-1.0, 0.0, 1.0]:
			d.rivet("brass", c + rad * 0.15 + tan * s * 0.65 + Vector3(0, 3.65, 0), rad, 0.05)
	var door_gaps: Array = []
	for a: float in DOORS: door_gaps.append([a, door_hw + 1.0])
	var win_gaps: Array = []
	for a: float in WINDOWS: win_gaps.append([a, win_hw + 0.6])
	# plinth course (stops at the doors), string course (stops at the windows), brass band, cornice
	_rev_ranges(m, "ashlar", PackedVector2Array([Vector2(ro, 0.0), Vector2(ro + 0.35, 0.0), Vector2(ro + 0.35, 0.75), Vector2(ro, 0.95)]), door_gaps, {}, true)
	_rev_ranges(m, "ashlar", PackedVector2Array([Vector2(ro, 3.85), Vector2(ro + 0.18, 3.85), Vector2(ro + 0.18, 4.1), Vector2(ro, 4.2)]), win_gaps, {}, true)
	var band := PackedVector2Array([Vector2(ro, 6.35), Vector2(ro + 0.08, 6.4), Vector2(ro + 0.08, 6.98), Vector2(ro, 7.02)])
	_rev(m, "brass", band, 0, 360, {"closed": false, "edges": [0, 2]})
	_rev(m, "engraved", band, 0, 360, {"closed": false, "edges": [1]})
	_rivet_arc(d, "brass", ro + 0.08, 6.47, Vector3(1, 0, 0), 0, 360, 0.5, 0.03, true)
	_rivet_arc(d, "brass", ro + 0.08, 6.91, Vector3(1, 0, 0), 0, 360, 0.5, 0.03, true)
	m.collide = true
	_rev(m, "ashlar", PackedVector2Array([Vector2(ro, 7.02), Vector2(ro + 0.14, 7.02), Vector2(ro + 0.14, 7.2), Vector2(ro + 0.36, 7.38),
		Vector2(ro + 0.48, 7.38), Vector2(ro + 0.48, 7.92), Vector2(ro + 0.42, Y1), Vector2(ro, Y1)]), 0, 360, {"closed": false})
	m.collide = false
	# pilasters between the openings and the wall gears
	for i in 16:
		var a := 11.25 + i * 22.5
		var clear := true
		for o in opens:
			if absf(angle_difference(deg_to_rad(a), deg_to_rad(o[0]))) < deg_to_rad(o[1] + 4.0): clear = false
		for g: float in [0.0, 180.0]:
			if absf(angle_difference(deg_to_rad(a), deg_to_rad(g))) < deg_to_rad(30.0): clear = false
		if not clear: continue
		var rad := P(1, a, 0); var tan := Vector3(-rad.z, 0, rad.x)
		m.box_axes("ashlar", P(ro + 0.07, a, 0.0) + Vector3(0, 3.65, 0), tan, Vector3.UP, rad, Vector3(0.6, 5.4, 0.16))
	# inside: the ceiling is the roof slab (built with the roof); a guard rail round the drive pit
	d.rail_arc(3.3, 0.0, TAU, 0.08, {"height": 1.0})
	# the stair up inside the wall
	var st := Node3D.new()
	st.set_script(CurvedStairs)
	st.name = "_DrumStair"
	st.position = Vector3(0, 0.08, 0)
	st.rotation_degrees = Vector3(0, DRUM_STAIR_A, 0)
	st.set("rise", Y1 - 0.08)
	st.set("inner_radius", 3.6)
	st.set("width", 2.1)
	st.set("sweep", DRUM_SWEEP)
	st.set("tread_material", _m("bronze_dark"))
	st.set("steel_material", _m("brass"))
	st.set("rail_height", 1.0)
	st.set("cast_shadows", false)     # inside the drum: the sun never reaches it
	root.add_child(st, false, Node.INTERNAL_MODE_FRONT)
	# lantern hung over the drive (emissive; one small light)
	var lamp := OM.new()
	lamp.sphere("sun", Vector3(0, 5.6, 0), 0.32, {"rings": 8, "segs": 12})
	lamp.hoop("brass", Vector3(0, 5.6, 0), Vector3.RIGHT, Vector3.UP, 0.36, 0.025, 16, 4)
	lamp.hoop("brass", Vector3(0, 5.6, 0), Vector3.BACK, Vector3.UP, 0.36, 0.025, 16, 4)
	lamp.tube("brass", Vector3(0, 5.95, 0), Vector3(0, 7.4, 0), 0.02, 4)
	var lmi := _commit(lamp, root, "_Lantern", 0.0)
	lmi.set_instance_shader_parameter("glow", 2.5)
	if lights:
		var ol := OmniLight3D.new()
		ol.name = "_DrumLight"
		ol.position = Vector3(0, 5.3, 0)
		ol.light_color = Color(1.0, 0.74, 0.45)
		ol.light_energy = 1.4
		ol.omni_range = 8.5
		ol.shadow_enabled = false
		root.add_child(ol, false, Node.INTERNAL_MODE_FRONT)

# ------------------------------------------------------------------ roof, hub tower, hub deck
# a deck disc with a stair hole: bands [r0, r1]; the middle band leaves out the hole's angles
func _deck_with_hole(m: OM, d: OM, slot_top: String, slot_side: String, r_in: float, r_h0: float, r_h1: float, r_out: float,
		y: float, th: float, hole0: float, hole1: float, top_opts := {}) -> void:
	var hc := (hole0 + hole1) * 0.5; var hh := (hole1 - hole0) * 0.5
	var bands := [[r_in, r_h0, false], [r_h0, r_h1, true], [r_h1, r_out, false]]
	m.collide = true
	for bnd: Array in bands:
		var prof := PackedVector2Array([Vector2(bnd[0], y - th), Vector2(bnd[1], y - th), Vector2(bnd[1], y), Vector2(bnd[0], y)])
		if bnd[2]:
			_rev_ranges(m, slot_top, prof, [[hc, hh]], top_opts.merged({"edges": [2]}))
			_rev_ranges(m, slot_side, prof, [[hc, hh]], {"edges": [0]}, false)
			m.revolve_cap(slot_side, prof, deg_to_rad(hole0), 1.0)
			m.revolve_cap(slot_side, prof, deg_to_rad(hole1), -1.0)
		else:
			_rev(m, slot_top, prof, 0, 360, top_opts.merged({"edges": [2]}))
			_rev(m, slot_side, prof, 0, 360, {"edges": [0]})
			if is_equal_approx(bnd[1], r_h0):   # faces into the hole
				_rev(m, slot_side, prof, hole0, hole1, {"edges": [1]})
			if is_equal_approx(bnd[0], r_h1):
				_rev(m, slot_side, prof, hole0, hole1, {"edges": [3]})
	m.collide = false
	# railings round the hole (open on the arrival side, hole1)
	d.rail_arc(r_h0 - 0.05, deg_to_rad(hole0), deg_to_rad(hole1 - 2.0), y, {"height": 1.0})
	d.rail_arc(r_h1 + 0.05, deg_to_rad(hole0), deg_to_rad(hole1 - 2.0), y, {"height": 1.0})
	d.rail(PackedVector3Array([P(r_h0 - 0.05, hole0, y), P(r_h1 + 0.05, hole0, y)]), {"height": 1.0})

func _build_roof_and_hub(m: OM, d: OM, root: Node3D) -> void:
	# drum roof (y 8): hole over the top of the drum stair
	var hole0 := DRUM_STAIR_A + (1.0 - 3.0 / (Y1 - 0.08)) * DRUM_SWEEP
	var hole1 := DRUM_STAIR_A + DRUM_SWEEP + 2.0
	_deck_with_hole(m, d, "ashlar", "ashlar", TOWER_R, 3.5, 6.05, DRUM_R, Y1, 0.6, hole0, hole1)
	# the roof walk: an oak-decked balcony ring on bronze brackets round the drum top
	var bal := _ring_deck_profile(DRUM_R - 0.05, ROOF_R, Y1, 0.45)
	m.collide = true
	_rev(m, "brass", bal, 0, 360, {"edges": [0, 1, 3, 5, 6, 7]}, 0.8)
	_rev(m, "deck", bal, 0, 360, {"edges": [4], "uv_swap": true}, 0.8)
	_rev(m, "engraved", bal, 0, 360, {"edges": [2]}, 0.8)
	m.collide = false
	for i in 24:
		var a := 7.5 + i * 15.0
		var rad := P(1, a, 0)
		var tan := Vector3(-rad.z, 0, rad.x)
		var pts := PackedVector3Array([P(DRUM_R, a, Y1 - 0.45), P(ROOF_R - 0.25, a, Y1 - 0.45), P(DRUM_R, a, Y1 - 2.2)])
		var q := PackedVector3Array()
		for pp in pts: q.append(pp + tan * 0.09)
		m.prism("bronze", q, -tan * 0.18, rad)
	var sp_gaps: Array = []
	for a: float in SPOKES: sp_gaps.append([a, _hw(2.6, ROOF_R - 0.05)])
	_rail_ranges(d, ROOF_R - 0.05, Y1, sp_gaps, {"height": 1.05})
	# hub tower: bronze-clad drum with riveted bands
	m.collide = true
	_rev(m, "bronze", PackedVector2Array([Vector2(TOWER_R, Y1), Vector2(TOWER_R, Y2 - 0.4)]), 0, 360, {"closed": false}, 0.6)
	m.collide = false
	for i in 4:
		var y := Y1 + 0.4 + i * 2.4
		_rev(m, "brass", PackedVector2Array([Vector2(TOWER_R, y), Vector2(TOWER_R + 0.06, y + 0.03), Vector2(TOWER_R + 0.06, y + 0.25), Vector2(TOWER_R, y + 0.28)]), 0, 360, {"closed": false}, 0.6)
		_rivet_arc(d, "brass", TOWER_R + 0.06, y + 0.14, Vector3(1, 0, 0), 0, 360, 0.4, 0.025, true)
	for i in 24:   # vertical plate seams
		var a := i * 15.0
		m.beam("brass", P(TOWER_R + 0.02, a, Y1 + 0.1), P(TOWER_R + 0.02, a, Y2 - 0.5), 0.07, 0.05, P(1, a, 0))
	# corbels under the hub deck (clear of the stair's top turn)
	for i in 7:
		var a := HUB_STAIR_A + 290.0 + i * 30.0
		var rad := P(1, a, 0)
		var tan := Vector3(-rad.z, 0, rad.x)
		var pts := PackedVector3Array([P(TOWER_R, a, Y2 - 0.4), P(HUB_R - 0.2, a, Y2 - 0.4), P(TOWER_R, a, Y2 - 4.2)])
		var q := PackedVector3Array()
		for p in pts: q.append(p + tan * 0.15)
		m.prism("bronze", q, -tan * 0.3, rad)
	# hub deck (y 20), engraved rose on top, hole over the top of the hub stair
	var hh0 := HUB_STAIR_A + (1.0 - 3.1 / (Y2 - Y1)) * 270.0 - 3.0
	var hh1 := HUB_STAIR_A + 270.0 + 2.0
	_deck_with_hole(m, d, "rose", "bronze", 1.2, 3.1, 5.3, HUB_R, Y2, 0.4, hh0, hh1, {"uv2_disc": HUB_R})
	var rim := PackedVector2Array([Vector2(HUB_R, Y2 - 0.55), Vector2(HUB_R + 0.16, Y2 - 0.5), Vector2(HUB_R + 0.16, Y2 + 0.04), Vector2(HUB_R, Y2 + 0.04)])
	_rev(m, "engraved", rim, 0, 360, {"closed": false, "edges": [1]})
	_rev(m, "brass", rim, 0, 360, {"closed": false, "edges": [0, 2]})
	d.rail_arc(HUB_R - 0.05, 0.0, TAU, Y2, {"height": 1.08, "mid_rails": 3})
	# spindle stub collision (the turning shaft above is visual)
	m.collide = true
	_rev(m, "brass", PackedVector2Array([Vector2(1.7, Y2), Vector2(1.7, Y2 + 0.5), Vector2(1.3, Y2 + 0.7)]), 0, 360, {"closed": false})
	m.collide = false
	var hs := Node3D.new()
	hs.set_script(CurvedStairs)
	hs.name = "_HubStair"
	hs.position = Vector3(0, Y1, 0)
	hs.rotation_degrees = Vector3(0, HUB_STAIR_A, 0)
	hs.set("rise", Y2 - Y1)
	hs.set("inner_radius", 3.2)
	hs.set("width", 2.0)
	hs.set("sweep", 270.0)
	hs.set("tread_material", _m("bronze_dark"))
	hs.set("steel_material", _m("brass"))
	hs.set("rail_height", 1.0)
	hs.set("cast_shadows", cast_shadows)
	root.add_child(hs, false, Node.INTERNAL_MODE_FRONT)

# ------------------------------------------------------------------ spokes, gallery, spur
var _rg0 := 24.5
var _rg1 := 27.5

## A straight walkway from radius r0 to r1 at angle a: board deck, Warren-truss sides, railings.
func _walkway(m: OM, d: OM, a: float, r0: float, r1: float, w: float, rails := true) -> void:
	var rad := P(1, a, 0); var tan := Vector3(-rad.z, 0, rad.x)
	var L := r1 - r0
	var c := rad * (r0 + r1) * 0.5
	m.collide = true
	m.box_axes("deck", c + Vector3(0, Y1 - 0.06, 0), tan, Vector3.UP, rad, Vector3(w, 0.12, L))
	m.collide = false
	var n := maxi(2, roundi(L / 2.2))
	for s: float in [-1.0, 1.0]:
		var e := tan * s * (w * 0.5 + 0.06)
		m.beam("brass", rad * r0 + e + Vector3(0, Y1 - 0.12, 0), rad * r1 + e + Vector3(0, Y1 - 0.12, 0), 0.14, 0.16)
		m.beam("brass", rad * r0 + e + Vector3(0, Y1 - 1.05, 0), rad * r1 + e + Vector3(0, Y1 - 1.05, 0), 0.14, 0.16)
		for i in n:
			var p0 := rad * lerpf(r0, r1, float(i) / n) + e
			var p1 := rad * lerpf(r0, r1, float(i + 1) / n) + e
			var up_first := i % 2 == 0
			m.beam("bronze", p0 + Vector3(0, Y1 - (1.05 if up_first else 0.12), 0), p1 + Vector3(0, Y1 - (0.12 if up_first else 1.05), 0), 0.08, 0.08)
			m.beam("bronze", p0 + Vector3(0, Y1 - 1.05, 0), p0 + Vector3(0, Y1 - 0.12, 0), 0.07, 0.07)
			d.rivet("brass", p0 + e * 0.02 + tan * s * 0.08 + Vector3(0, Y1 - 0.12, 0), tan * s, 0.035)
			d.rivet("brass", p0 + tan * s * 0.08 + Vector3(0, Y1 - 1.05, 0), tan * s, 0.035)
	for i in n + 1:
		var p := rad * lerpf(r0, r1, float(i) / n)
		m.beam("bronze", p - tan * (w * 0.5 + 0.06) + Vector3(0, Y1 - 1.05, 0), p + tan * (w * 0.5 + 0.06) + Vector3(0, Y1 - 1.05, 0), 0.08, 0.08)
	if rails:
		for s: float in [-1.0, 1.0]:
			var e := tan * s * (w * 0.5 - 0.04)
			d.rail(PackedVector3Array([rad * (r0 + 0.05) + e + Vector3(0, Y1, 0), rad * (r1 - 0.05) + e + Vector3(0, Y1, 0)]))

## Gallery-like ring section at radius rc, width w, top at y (local), into `b`.
func _ring_deck_profile(r0: float, r1: float, y: float, depth: float) -> PackedVector2Array:
	return PackedVector2Array([Vector2(r0 + 0.1, y - depth), Vector2(r1 - 0.1, y - depth), Vector2(r1 + 0.12, y - depth + 0.17),
		Vector2(r1 + 0.12, y - 0.1), Vector2(r1, y), Vector2(r0, y), Vector2(r0 - 0.12, y - 0.1), Vector2(r0 - 0.12, y - depth + 0.17)])

# angle (deg) either side of the garden centre where a rail at radius r meets the glass
func _garden_cut(r: float) -> float:
	var rc := 26.0 * k
	var R := 5.45
	var cosv := clampf((r * r + rc * rc - R * R) / (2.0 * r * rc), -1.0, 1.0)
	return rad_to_deg(acos(cosv)) + 0.4

func _build_spokes_gallery(m: OM, d: OM) -> void:
	var rc := 26.0 * k
	_rg0 = rc - 1.5
	_rg1 = rc + 1.5
	for a: float in SPOKES:
		var garden := absf(angle_difference(deg_to_rad(a), deg_to_rad(GARDEN_A))) < 0.01
		_walkway(m, d, a, ROOF_R - 0.1, (rc - 5.3) if garden else (_rg0 - 0.12), 2.4)
		# raking strut from the drum wall to the spoke's middle
		var rad := P(1, a, 0)
		m.beam("bronze", rad * (DRUM_R + 0.4) + Vector3(0, 3.2, 0), rad * (DRUM_R + (_rg0 - DRUM_R) * 0.55) + Vector3(0, Y1 - 1.05, 0), 0.22, 0.22)
	var prof := _ring_deck_profile(_rg0, _rg1, Y1, 0.95)
	m.collide = true
	_rev(m, "brass", prof, 0, 360, {"edges": [0, 1, 3, 5, 6, 7]}, 0.8)
	_rev(m, "deck", prof, 0, 360, {"edges": [4], "uv_swap": true}, 0.8)
	_rev(m, "engraved", prof, 0, 360, {"edges": [2]}, 0.8)
	m.collide = false
	# a bright replaced segment (a repair) in the outer fascia
	_rev(m, "bright", PackedVector2Array([Vector2(_rg1 + 0.13, Y1 - 0.75), Vector2(_rg1 + 0.13, Y1 - 0.12)]), 128.0, 139.0, {"closed": false})
	# joints every 10 degrees: fish plates across the fascias, rivet rows along them
	for i in 36:
		var a := i * 10.0
		for side in [[_rg1 + 0.14, 1.0], [_rg0 - 0.14, -1.0]]:
			var rad := P(1, a, 0); var tan := Vector3(-rad.z, 0, rad.x)
			m.box_axes("bronze", P(side[0], a, Y1 - 0.45), tan, Vector3.UP, rad, Vector3(0.36, 0.7, 0.05))
			for yy: float in [Y1 - 0.65, Y1 - 0.25]:
				for s: float in [-1.0, 1.0]:
					d.rivet("brass", P(side[0] + 0.03 * side[1], a, yy) + tan * s * 0.11, rad * side[1], 0.03)
	_rivet_arc(d, "brass", _rg1 + 0.12, Y1 - 0.13, Vector3(1, 0, 0), 0, 360, 0.6, 0.03, true)
	# railings, stopping at the glass and at the spokes / spur
	var gc_in := _garden_cut(_rg0 + 0.05)
	var gc_out := _garden_cut(_rg1 - 0.05)
	var in_gaps: Array = [[GARDEN_A, gc_in]]
	for a: float in SPOKES:
		if absf(angle_difference(deg_to_rad(a), deg_to_rad(GARDEN_A))) > 0.1: in_gaps.append([a, _hw(2.6, _rg0)])
	_rail_ranges(d, _rg0 + 0.05, Y1, in_gaps)
	_rail_ranges(d, _rg1 - 0.05, Y1, [[GARDEN_A, gc_out], [SPUR_A, _hw(2.6, _rg1)]])
	# legs down through the stack: 12, skipping the garden's bowl
	for i in 12:
		var a := i * 30.0 + 15.0
		if absf(angle_difference(deg_to_rad(a), deg_to_rad(GARDEN_A))) < deg_to_rad(16.0): continue
		var p := P(rc, a, 0)
		m.tube("bronze", p + Vector3(0, -pylon_depth, 0), p + Vector3(0, Y1 - 0.95, 0), 0.32, 10)
		m.tube("brass", p + Vector3(0, Y1 - 1.6, 0), p + Vector3(0, Y1 - 1.2, 0), 0.42, 10, true)
		m.tube("brass", p + Vector3(0, -0.3, 0), p + Vector3(0, 0.5, 0), 0.45, 10, true)
		# knee braces
		for s: float in [-1.0, 1.0]:
			m.beam("bronze", p + Vector3(0, Y1 - 3.6, 0), P(rc, a + s * 5.0, Y1 - 0.95), 0.12, 0.12)
	# the spur toward the outer ring
	var r_end := radius - 1.4 - 0.05
	_walkway(m, d, SPUR_A, _rg1 + 0.12, r_end, 2.4)
	var ps := P((_rg1 + r_end) * 0.5, SPUR_A, 0)
	m.tube("bronze", ps + Vector3(0, -pylon_depth, 0), ps + Vector3(0, Y1 - 1.05, 0), 0.38, 10)
	m.tube("brass", ps + Vector3(0, -0.3, 0), ps + Vector3(0, 0.5, 0), 0.5, 10, true)

# ------------------------------------------------------------------ garden sphere
func _garden_frame() -> Transform3D:
	var rc := 26.0 * k
	return Transform3D(Basis(Vector3.UP, deg_to_rad(GARDEN_A)), P(rc, GARDEN_A, 0))

func _build_garden(m: OM, d: OM, root: Node3D) -> void:
	var R := 5.5
	var cy := Y1 + 1.2
	var fr := _garden_frame()
	var old := m.xf
	m.xf = fr
	var c := Vector3(0, cy, 0)
	var floor_lat := acos(-1.2 / R)
	var cut := func(dir: Vector3) -> bool:
		if dir.y * R > 2.9: return false
		var h := Vector2(dir.x, dir.z).normalized()
		# gallery portals along +-Z (tangential), the spoke's portal toward -X (the centre)
		if absf(h.y) > cos(deg_to_rad(30.0)): return true
		if h.x < -cos(deg_to_rad(22.0)): return true
		return false
	m.sphere("glass", c, R, {"rings": 20, "segs": 40, "lat1": floor_lat, "cut": cut})
	m.sphere("bronze", c, R, {"rings": 8, "segs": 40, "lat0": floor_lat + 0.02})
	# glazing bars: meridians above the portals, a ring above them, the floor rim
	var top_t := asin(1.7 / R)
	for i in 16:
		var a := TAU * i / 16.0
		var u := Vector3(cos(a), 0, -sin(a))
		m.hoop("brass", c, u, Vector3.UP, R + 0.03, 0.06, 10, 5, top_t, PI * 0.5)
		if not cut.call((u * cos(0.0) + Vector3.UP * 0.0).normalized()):
			m.hoop("brass", c, u, Vector3.UP, R + 0.03, 0.06, 6, 5, -asin(1.2 / R), top_t)
	m.hoop("brass", c + Vector3(0, 1.7, 0), Vector3.RIGHT, Vector3.BACK, sqrt(R * R - 1.7 * 1.7) + 0.03, 0.09, 64, 6)
	# portal jambs: heavier ribs down each cut edge, and a lintel ring over the portals
	for phi: float in [60.0, 120.0, 158.0, 202.0, 240.0, 300.0]:
		var u := Vector3(cos(deg_to_rad(phi)), 0, sin(deg_to_rad(phi)))
		m.hoop("brass", c, u, Vector3.UP, R + 0.04, 0.085, 8, 6, -asin(1.2 / R), asin(2.9 / R))
	m.hoop("brass", c + Vector3(0, 2.9, 0), Vector3.RIGHT, Vector3.BACK, sqrt(R * R - 2.9 * 2.9) + 0.04, 0.075, 48, 6)
	m.hoop("brass", c + Vector3(0, 3.7, 0), Vector3.RIGHT, Vector3.BACK, sqrt(R * R - 3.7 * 3.7) + 0.03, 0.06, 48, 6)
	m.hoop("bronze", c + Vector3(0, -1.2, 0), Vector3.RIGHT, Vector3.BACK, sqrt(R * R - 1.44) + 0.04, 0.12, 64, 6)
	m.sphere("brass", c + Vector3(0, R + 0.35, 0), 0.4, {"rings": 6, "segs": 10})
	m.tube("brass", c + Vector3(0, R - 0.1, 0), c + Vector3(0, R + 1.6, 0), 0.06, 6)
	# floor plate 4 cm under the gallery deck, which runs through
	m.collide = true
	m.revolve("bronze", PackedVector2Array([Vector2(sqrt(R * R - 1.44), Y1 - 0.04), Vector2(0.01, Y1 - 0.04)]), 0.0, TAU, 48, {"closed": false})
	m.collide = false
	# glass collision (players stay inside; portals open)
	m.nodraw = true
	m.sphere("glass", c, R - 0.05, {"rings": 10, "segs": 24, "lat0": acos(2.9 / R), "lat1": floor_lat, "cut": cut, "inward": true})
	m.nodraw = false
	# bowl column
	m.tube("bronze", Vector3(0, -pylon_depth, 0), Vector3(0, cy - R + 0.3, 0), 0.7, 12)
	for i in 4:
		var a := TAU * (i + 0.5) / 4.0
		m.beam("bronze", Vector3(cos(a) * 0.6, cy - R - 2.5, -sin(a) * 0.6), Vector3(cos(a) * 3.6, cy - 3.2, -sin(a) * 3.6), 0.18, 0.18)
	m.xf = old
	if interiors:
		_instance_interior(root, "garden_interior", Transform3D(fr.basis, fr.origin + Vector3(0, Y1 - 0.04, 0)))

func _instance_interior(root: Node3D, name_: String, t: Transform3D) -> void:
	var p := "res://assets/shared/prefabs/orrery/" + name_ + ".tscn"
	if not ResourceLoader.exists(p): return
	var ps: PackedScene = load(p)
	var n := ps.instantiate()
	n.name = "_" + name_.to_pascal_case()
	(n as Node3D).transform = t
	root.add_child(n, false, Node.INTERNAL_MODE_FRONT)

# ------------------------------------------------------------------ moon
func _moon_frame() -> Transform3D:
	return Transform3D(Basis(Vector3.UP, deg_to_rad(MOON_A)), P(radius + 6.0, MOON_A, 0))

func _porthole(m: OM, gl: OM, fr: Transform3D, c: Vector3, axis: Vector3, th: float, R: float, Ri: float,
		frame_r: float, bars: int) -> void:
	var x := axis.cross(Vector3.UP if absf(axis.y) < 0.9 else Vector3.RIGHT).normalized()
	var z := x.cross(axis)
	var lf := fr * Transform3D(Basis(x, axis, z), c)
	var arc := func(rad: float, t0: float, t1: float, n: int) -> PackedVector2Array:
		var out := PackedVector2Array()
		for i in n + 1:
			var t := lerpf(t0, t1, float(i) / n)
			out.append(Vector2(rad * sin(t), rad * cos(t)))
		return out
	m.xf = lf
	var w := th + 0.14   # collar reach past the opening: covers the sphere cut's steps
	m.revolve("bronze", arc.call(R + 0.025, w, th, 4), 0.0, TAU, 48, {"closed": false})
	m.revolve("brass", arc.call(Ri - 0.025, th, w, 4), 0.0, TAU, 48, {"closed": false})
	# the reveal: a short brass sleeve through the wall
	m.revolve("brass", PackedVector2Array([Vector2((R + 0.03) * sin(th), (R + 0.03) * cos(th)), Vector2((Ri - 0.03) * sin(th), (Ri - 0.03) * cos(th))]), 0.0, TAU, 48, {"closed": false})
	var wr := R * sin(th)
	var wc := Vector3(0, R * cos(th), 0)
	m.hoop("brass", wc, Vector3.RIGHT, Vector3.BACK, wr, frame_r, 40, 8)
	m.hoop("brass", wc * ((Ri - 0.02) / R), Vector3.RIGHT, Vector3.BACK, Ri * sin(th), frame_r * 0.6, 40, 6)
	for i in bars:
		var dd := Vector3(cos(PI * 0.5 * i), 0, sin(PI * 0.5 * i))
		var gc := wc * ((R - 0.06) / R)
		m.tube("brass", gc - dd * wr, gc + dd * wr, 0.035, 6)
	gl.xf = lf
	gl.revolve("window", arc.call(R - 0.06, th + 0.01, 0.0, 6), 0.0, TAU, 40, {"closed": false})
	m.xf = Transform3D.IDENTITY

func _build_moon(m: OM, d: OM, root: Node3D) -> void:
	var R := 4.6
	var Ri := 4.45
	var cy := Y1 + 1.2
	var fr := _moon_frame()
	var c := Vector3(0, cy, 0)
	var win_axis := Vector3(1, 0.4 / R, 0).normalized()
	var port_axes := [Vector3(0.25, 0.3, 1).normalized(), Vector3(0.25, 0.3, -1).normalized()]
	var cut := func(dir: Vector3) -> bool:
		if dir.x < -0.75 and absf(dir.z) < 0.2 and dir.y * R < 2.35 - 1.2: return true
		if dir.angle_to(win_axis) < 0.3: return true
		for pa in port_axes:
			if dir.angle_to(pa) < 0.11: return true
		return false
	var floor_lat_o := acos(-1.2 / R)
	var floor_lat_i := acos(-1.2 / Ri)
	m.xf = fr
	m.sphere("pewter", c, R, {"rings": 22, "segs": 44, "cut": cut})
	m.sphere("lining", c, Ri, {"rings": 16, "segs": 36, "cut": cut, "inward": true, "lat1": floor_lat_i})
	m.nodraw = true
	m.sphere("lining", c, Ri - 0.02, {"rings": 10, "segs": 24, "cut": cut, "inward": true, "lat1": floor_lat_i})
	m.nodraw = false
	m.collide = true
	# floor and the threshold out to the ring's edge
	m.revolve("deck", PackedVector2Array([Vector2(sqrt(Ri * Ri - 1.44), Y1), Vector2(0.01, Y1)]), 0.0, TAU, 40, {"closed": false, "uv_swap": true})
	var x_out := -(6.0 - 1.4 - 0.03)          # the ring's outer edge, 3 cm clear
	var x_in := -sqrt(Ri * Ri - 1.44) + 0.15
	m.box_axes("deck", Vector3((x_out + x_in) * 0.5, Y1 - 0.06, 0), Vector3.BACK, Vector3.UP, Vector3.RIGHT, Vector3(1.8, 0.12, x_in - x_out))
	m.collide = false
	# door frame, window and portholes
	var dfx := -sqrt(R * R - 0.25) + 0.05
	for s: float in [-1.0, 1.0]:
		m.box_axes("brass", Vector3(dfx, Y1 + 1.1, s * 0.98), Vector3.BACK, Vector3.UP, Vector3.RIGHT, Vector3(0.14, 2.3, 0.5))
	m.box_axes("brass", Vector3(dfx, Y1 + 2.4, 0), Vector3.BACK, Vector3.UP, Vector3.RIGHT, Vector3(2.1, 0.18, 0.5))
	var gl := OM.new()
	# window (0.26 rad, about 1.2 m across) and two portholes: smooth caps of glass and brass collars
	# revolved round each opening's own axis, which hide the stepped edge of the sphere cuts
	_porthole(m, gl, fr, c, win_axis, 0.26, R, Ri, 0.12, 2)
	for pa: Vector3 in port_axes:
		_porthole(m, gl, fr, c, pa, 0.07, R, Ri, 0.06, 0)
	m.xf = fr
	_commit(gl, root, "_MoonGlass", 0.0)
	# craters: low rims on the shell
	var rnd := RandomNumberGenerator.new()
	rnd.seed = 11
	for i in 14:
		var dir := Vector3(rnd.randf_range(-1, 1), rnd.randf_range(-0.6, 1), rnd.randf_range(-1, 1)).normalized()
		if cut.call(dir) or dir.angle_to(win_axis) < 0.6 or dir.x < -0.6: continue
		var cr := rnd.randf_range(0.25, 0.8)
		var u := dir.cross(Vector3.UP if absf(dir.y) < 0.9 else Vector3.RIGHT).normalized()
		m.hoop("pewter", c + dir * (R - 0.02), u, dir.cross(u), cr, 0.07, 14, 4)
	# cradle and column
	for i in 4:
		var a := TAU * (i + 0.5) / 4.0
		var dir := Vector3(cos(a) * 0.62, -0.78, -sin(a) * 0.62).normalized()
		m.beam("bronze", Vector3(cos(a) * 0.5, cy - R - 2.6, -sin(a) * 0.5), c + dir * (R + 0.06), 0.2, 0.2)
	m.hoop("bronze", c + Vector3(0, -R * 0.78, 0), Vector3.RIGHT, Vector3.BACK, R * 0.63 + 0.08, 0.12, 40, 6)
	m.tube("ashlar", Vector3(0, -pylon_depth, 0), Vector3(0, cy - R - 2.4, 0), 1.5, 14)
	m.tube("bronze", Vector3(0, cy - R - 2.8, 0), Vector3(0, cy - R - 2.3, 0), 1.7, 14, true)
	m.xf = Transform3D.IDENTITY
	if interiors:
		_instance_interior(root, "moon_interior", Transform3D(fr.basis, fr.origin + Vector3(0, Y1, 0)))
	if lights:
		var ol := OmniLight3D.new()
		ol.name = "_MoonLamp"
		ol.position = fr * Vector3(-0.6, Y1 + 2.6, 1.4)
		ol.light_color = Color(1.0, 0.72, 0.42)
		ol.light_energy = 0.9
		ol.omni_range = 6.0
		ol.shadow_enabled = false
		root.add_child(ol, false, Node.INTERNAL_MODE_FRONT)

# ------------------------------------------------------------------ hub deck furniture
## The lever's console, the keeper's telescope trained on the moon, and four lamp standards whose
## globes light with the sun when the ring is aligned.
func _build_hub_furniture(m: OM, d: OM, root: Node3D) -> void:
	# the console: a fluted brass column on a stepped bronze foot, a sloping dial plate on top
	var lp := P(HUB_R - 1.4, MOON_A, Y2)
	var face := P(1, MOON_A, 0)                 # the console faces the hub centre: operated from inside
	var back := lp + face * 0.18
	m.tube("bronze", back, back + Vector3(0, 0.12, 0), 0.42, 16, true)
	m.tube("bronze", back + Vector3(0, 0.12, 0), back + Vector3(0, 0.22, 0), 0.34, 16, true)
	m.tube("brass", back + Vector3(0, 0.22, 0), back + Vector3(0, 0.98, 0), 0.2, 12)
	for i in 8:
		var a := TAU * i / 8.0
		var o := Vector3(cos(a), 0, sin(a)) * 0.2
		m.tube("bright", back + o + Vector3(0, 0.26, 0), back + o + Vector3(0, 0.94, 0), 0.035, 5)
	m.tube("bronze", back + Vector3(0, 0.96, 0), back + Vector3(0, 1.04, 0), 0.3, 16, true)
	# dial: a disc tilted toward the operator, engraved with the ring's graduations
	var tilt := Basis(Vector3(-face.z, 0, face.x), deg_to_rad(-35.0))
	var dc := back + Vector3(0, 1.2, 0)
	var dial_n := tilt * Vector3.UP
	m.xf = Transform3D(Basis(tilt.x, tilt.y, tilt.z), dc)
	m.revolve("engraved", PackedVector2Array([Vector2(0.5, 0.04), Vector2(0.06, 0.04)]), 0.0, TAU, 32, {"closed": false})
	m.revolve("brass", PackedVector2Array([Vector2(0.52, -0.05), Vector2(0.52, 0.06), Vector2(0.5, 0.04)]), 0.0, TAU, 32, {"closed": false})
	m.revolve("bronze", PackedVector2Array([Vector2(0.06, -0.05), Vector2(0.52, -0.05)]), 0.0, TAU, 32, {"closed": false})
	m.xf = Transform3D.IDENTITY
	m.tube("bright", dc + dial_n * 0.04, dc + dial_n * 0.04 + (tilt * Vector3(0.42, 0, 0)), 0.018, 4)   # the pointer
	# telescope on a fork mount, trained low over the sea toward the moon's column
	var tp := P(HUB_R - 1.6, 160.0, Y2)
	m.tube("bronze", tp, tp + Vector3(0, 0.1, 0), 0.38, 14, true)
	m.tube("brass", tp + Vector3(0, 0.1, 0), tp + Vector3(0, 1.15, 0), 0.09, 10)
	for i in 3:
		var a := TAU * i / 3.0 + 0.4
		m.beam("bronze", tp + Vector3(cos(a) * 0.55, 0.02, sin(a) * 0.55), tp + Vector3(0, 0.75, 0), 0.06, 0.06)
	var aim := (P(radius + 30.0, 165.0, Y2 + 9.0) - (tp + Vector3(0, 1.3, 0))).normalized()
	var tc := tp + Vector3(0, 1.3, 0)
	m.tube("brass", tc - aim * 1.0, tc + aim * 1.7, 0.13, 12, true)
	m.tube("bright", tc + aim * 1.55, tc + aim * 1.85, 0.17, 12, true)
	m.tube("bronze", tc - aim * 1.25, tc - aim * 0.9, 0.07, 8, true)
	m.hoop("brass", tc, aim, Vector3.UP.cross(aim).normalized(), 0.2, 0.03, 16, 4)
	m.tube("bronze", tc - aim * 0.4 + Vector3(0, 0.25, 0), tc + aim * 0.2 + Vector3(0, 0.28, 0), 0.04, 6, true)   # finder
	# lamp standards round the rim; their globes are lit with the sun
	var gl := OM.new()
	for a: float in [60.0, 125.0, 300.0, 345.0]:
		var p := P(HUB_R - 0.45, a, Y2)
		m.tube("bronze", p, p + Vector3(0, 0.25, 0), 0.16, 10, true)
		m.tube("brass", p + Vector3(0, 0.25, 0), p + Vector3(0, 2.3, 0), 0.055, 8)
		m.hoop("brass", p + Vector3(0, 2.62, 0), Vector3.RIGHT, Vector3.BACK, 0.24, 0.025, 14, 4)
		m.tube("brass", p + Vector3(0, 2.88, 0), p + Vector3(0, 2.98, 0), 0.08, 8, true)
		gl.sphere("lamp", p + Vector3(0, 2.62, 0), 0.22, {"rings": 8, "segs": 12})
	var lamp_mat := StandardMaterial3D.new()
	lamp_mat.albedo_color = Color(0.95, 0.85, 0.66)
	lamp_mat.roughness = 0.2
	lamp_mat.emission_enabled = true
	lamp_mat.emission = Color(1.0, 0.72, 0.4)
	lamp_mat.emission_energy_multiplier = 0.0
	_lamp_mats.append(lamp_mat)
	gl.commit(root, {"lamp": lamp_mat}, false, lamp_mat, "_HubLamps")

# ------------------------------------------------------------------ trunnion pylons for the outer ring
func _axis_angle() -> float:
	var bis := rad_to_deg(atan2(sin(deg_to_rad(SPUR_A)) + sin(deg_to_rad(MOON_A)), cos(deg_to_rad(SPUR_A)) + cos(deg_to_rad(MOON_A))))
	return fposmod(bis + 90.0, 360.0)

func _build_pylons(m: OM, d: OM) -> void:
	var ax := _axis_angle()
	for a: float in [ax, ax + 180.0]:
		var rad := P(1, a, 0); var tan := Vector3(-rad.z, 0, rad.x)
		var r0 := radius - 1.4; var r1 := radius + 1.4
		m.tube("ashlar", rad * radius + Vector3(0, -pylon_depth, 0), rad * radius + Vector3(0, Y1 - 2.6, 0), 1.3, 14)
		m.tube("bronze", rad * radius + Vector3(0, Y1 - 3.0, 0), rad * radius + Vector3(0, Y1 - 2.5, 0), 1.5, 14, true)
		# yoke: a cross beam under the ring and two uprights carrying the bearings
		m.box_axes("bronze", rad * radius + Vector3(0, Y1 - 2.2, 0), rad, Vector3.UP, tan, Vector3(r1 - r0 + 1.6, 0.6, 0.8))
		for rr: float in [r0 - 0.5, r1 + 0.5]:
			m.box_axes("bronze", rad * rr + Vector3(0, Y1 - 1.0, 0), rad, Vector3.UP, tan, Vector3(0.45, 2.5, 0.7))
			m.tube("brass", rad * (rr - 0.3 * signf(rr - radius)) + Vector3(0, Y1 - 0.5, 0), rad * (rr + 0.3 * signf(rr - radius)) + Vector3(0, Y1 - 0.5, 0), 0.42, 14, true)
			for i in 6:
				var aa := TAU * i / 6.0
				d.rivet("brass", rad * (rr + 0.31 * signf(rr - radius)) + Vector3(0, Y1 - 0.5, 0) + (Vector3.UP * cos(aa) + tan * sin(aa)) * 0.3, rad * signf(rr - radius), 0.04)

# ------------------------------------------------------------------ moving parts
func _spinner(root: Node3D, name_: String, pos: Vector3, axis: Vector3, dps: float) -> Node3D:
	var n := Node3D.new()
	n.name = name_
	n.position = pos
	root.add_child(n, false, Node.INTERNAL_MODE_FRONT)
	_spin.append([n, axis.normalized(), dps])
	return n

func _build_drive(root: Node3D) -> void:
	var piv := _spinner(root, "_Drive", Vector3.ZERO, Vector3.UP, 4.0)
	var b := OM.new()
	b.tube("brass", Vector3(0, 0.0, 0), Vector3(0, 7.4, 0), 0.45, 14)
	b.tube("bronze", Vector3(0, 0.0, 0), Vector3(0, 0.9, 0), 1.2, 16, true)
	b.gear("brass", Vector3(0, 1.3, 0), Vector3.UP, 3.0, 0.28, 60, 0.16, 0.3, 8, 0.7)
	b.gear("bronze", Vector3(0, 6.4, 0), Vector3.UP, 2.4, 0.3, 48, 0.15, 0.25, 6, 0.6)
	b.gear("brass", Vector3(0, 3.9, 0), Vector3.UP, 1.5, 0.22, 30, 0.12, 0.2, 5, 0.5)
	_commit(b, piv, "_DriveMesh", 120.0, false)

func _build_wall_gears(root: Node3D) -> void:
	for a: float in [0.0, 180.0]:
		var rad := P(1, a, 0)
		var tan := Vector3(-rad.z, 0, rad.x) * (1.0 if a == 0.0 else -1.0)
		var c := P(ROOF_R + 0.55, a, 5.6)
		var pc := c + tan * 4.35
		for g in [[c, 4.0, 3.6, 40, 0.26, "brass", 6], [pc, -4.0 * 40.0 / 12.0, 1.05, 12, 0.24, "bronze", 0]]:
			var n := _spinner(root, "_Gear", g[0], Vector3.BACK, g[1])
			n.basis = Basis.looking_at(-rad, Vector3.UP)   # local +Z along the axle (radial)
			var b := OM.new()
			b.gear(g[5], Vector3.ZERO, Vector3.BACK, g[2], 0.36, g[3], g[4], 0.4 if g[6] > 0 else 0.0, g[6], 0.6 if g[6] > 0 else 0.0)
			_commit(b, n, "_Mesh", 0.0)
		var sb := OM.new()
		sb.tube("bronze", c - rad * (ROOF_R + 0.55 - DRUM_R + 0.05), c + rad * 0.3, 0.32, 12, true)
		sb.tube("bronze", pc - rad * (ROOF_R + 1.6 - DRUM_R), pc + rad * 0.3, 0.22, 10, true)
		_commit(sb, root, "_Bosses", 0.0)

func _build_bridge(root: Node3D) -> void:
	var r0 := radius - 1.4
	var r1 := radius + 1.4
	_bridge = AnimatableBody3D.new()
	_bridge.name = "_OuterRing"
	_bridge.sync_to_physics = false
	_bridge.set_meta("footstep", "wood")
	_bridge.position = Vector3(0, Y1, 0)
	root.add_child(_bridge, false, Node.INTERNAL_MODE_FRONT)
	var b := OM.new()
	var dd := OM.new()
	var rvb := OM.new()
	dd.rivet_sink = rvb
	var prof := _ring_deck_profile(r0, r1, 0.0, 0.95)
	b.collide = true
	_rev(b, "brass", prof, 0, 360, {"edges": [0, 1, 3, 5, 7]}, 1.0)
	_rev(b, "deck", prof, 0, 360, {"edges": [4], "uv_swap": true}, 1.0)
	_rev(b, "engraved", prof, 0, 360, {"edges": [2, 6]}, 1.0)
	b.collide = false
	# gear teeth on the inner face, joint plates and rivets
	var nt := int(TAU * r0 / 0.7)
	for i in nt:
		var a := 360.0 * i / nt
		var rad := P(1, a, 0); var tan := Vector3(-rad.z, 0, rad.x)
		dd.box_axes("bronze", P(r0 - 0.2, a, -0.5), tan, Vector3.UP, rad, Vector3(0.28, 0.5, 0.2))
	for i in 36:
		var a := i * 10.0 + 5.0
		var rad := P(1, a, 0); var tan := Vector3(-rad.z, 0, rad.x)
		b.box_axes("bronze", P(r1 + 0.14, a, -0.47), tan, Vector3.UP, rad, Vector3(0.4, 0.66, 0.05))
		for yy: float in [-0.7, -0.24]:
			for s: float in [-1.0, 1.0]:
				dd.rivet("brass", P(r1 + 0.17, a, yy) + tan * s * 0.12, rad, 0.03)
	_rivet_arc(dd, "brass", r1 + 0.12, -0.13, Vector3(1, 0, 0), 0, 360, 0.7, 0.03, true)
	# railings with gaps at the spur (inside) and the moon (outside)
	_rail_ranges(dd, r0 + 0.05, 0.0, [[SPUR_A, _hw(2.6, r0)]])
	_rail_ranges(dd, r1 - 0.05, 0.0, [[MOON_A, _hw(1.6, r1)]])
	# bearing bosses where the trunnions hold it
	var ax := _axis_angle()
	for a: float in [ax, ax + 180.0]:
		var rad := P(1, a, 0)
		b.tube("brass", rad * (r0 - 0.25) + Vector3(0, -0.5, 0), rad * (r1 + 0.25) + Vector3(0, -0.5, 0), 0.3, 12, true)
	var mi := _commit(b, _bridge, "_Mesh", 0.0)
	_commit_cells(dd, _bridge, "_Detail", 14.0, 70.0)
	_commit_cells(rvb, _bridge, "_Rivets", 10.0, 24.0)
	b.commit_body(_bridge)
	dd.commit_body(_bridge)
	# tilt axis and the sign that lifts the spur/moon side
	_bridge_axis = P(1, ax, 0).normalized()
	var probe := P(radius, (SPUR_A + MOON_A + 360.0) * 0.5, 0)
	_bridge_sign = 1.0 if (Basis(_bridge_axis, deg_to_rad(bridge_tilt)) * probe).y > 0.0 else -1.0
	_set_tilt(0.0 if _is_aligned else 1.0)
	# stop bar at the spur end while the ring is out of line
	_stop_bar = Node3D.new()
	_stop_bar.name = "_StopBar"
	root.add_child(_stop_bar, false, Node.INTERNAL_MODE_FRONT)
	var sbm := OM.new()
	var rad := P(1, SPUR_A, 0); var tan := Vector3(-rad.z, 0, rad.x)
	var pe := rad * (r0 - 0.5) + Vector3(0, Y1, 0)
	sbm.tube("brass", pe - tan * 1.15 + Vector3(0, 1.0, 0), pe + tan * 1.15 + Vector3(0, 1.0, 0), 0.06, 8, true)
	sbm.tube("brass", pe - tan * 1.15 + Vector3(0, 0.5, 0), pe + tan * 1.15 + Vector3(0, 0.5, 0), 0.04, 8, true)
	for s: float in [-1.0, 0.0, 1.0]:
		sbm.tube("bronze", pe + tan * s * 1.1 + Vector3(0, -0.2, 0), pe + tan * s * 1.1 + Vector3(0, 1.1, 0), 0.05, 6, true)
	_commit(sbm, _stop_bar, "_Mesh", 0.0)
	_stop_body = StaticBody3D.new()
	_stop_body.name = "_StopBody"
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new()
	bs.size = Vector3(2.4, 1.3, 0.2)
	cs.shape = bs
	cs.transform = Transform3D(Basis(tan, Vector3.UP, rad), pe + Vector3(0, 0.65, 0))
	_stop_body.add_child(cs)
	_stop_bar.add_child(_stop_body, false, Node.INTERNAL_MODE_FRONT)
	if _is_aligned:
		_stop_bar.position.y = -1.15
		_stop_body.process_mode = Node.PROCESS_MODE_DISABLED
		cs.disabled = true

func _set_tilt(f: float) -> void:
	if _bridge == null: return
	_bridge.transform = Transform3D(Basis(_bridge_axis, deg_to_rad(bridge_tilt) * f * _bridge_sign), Vector3(0, Y1, 0))

func _build_sun(root: Node3D) -> void:
	var sy := _sun_y()
	var R := 5.5 * maxf(k, 0.8)
	var piv := _spinner(root, "_Sun", Vector3(0, sy, 0), Vector3.UP, 2.0)
	var core := OM.new()
	core.sphere("sun", Vector3.ZERO, R, {"rings": 24, "segs": 48})
	_sun_mesh = _commit(core, piv, "_Core", 0.0)
	var b := OM.new()
	for i in 12:
		var a := TAU * i / 12.0
		b.hoop("brass", Vector3.ZERO, Vector3(cos(a), 0, -sin(a)), Vector3.UP, R + 0.12, 0.1, 36, 6, -PI * 0.5 + 0.12, PI * 0.5 - 0.1)
	for lat: float in [-55.0, -28.0, 28.0, 55.0]:
		var y := R * sin(deg_to_rad(lat))
		b.hoop("brass", Vector3(0, y, 0), Vector3.RIGHT, Vector3.BACK, R * cos(deg_to_rad(lat)) + 0.13, 0.08, 48, 6)
	var eq := PackedVector2Array([Vector2(R + 0.05, -0.45), Vector2(R + 0.75, -0.3), Vector2(R + 0.75, 0.3), Vector2(R + 0.05, 0.45)])
	_rev(b, "brass", eq, 0, 360, {"closed": false, "edges": [0, 2]})
	_rev(b, "engraved", eq, 0, 360, {"closed": false, "edges": [1]})
	# crown finial and the neck onto the spindle
	b.tube("brass", Vector3(0, R - 0.2, 0), Vector3(0, R + 4.2, 0), 0.16, 8)
	b.sphere("bright", Vector3(0, R + 1.6, 0), 0.55, {"rings": 8, "segs": 14})
	b.sphere("bright", Vector3(0, R + 4.4, 0), 0.4, {"rings": 8, "segs": 14})
	b.hoop("brass", Vector3(0, R + 1.6, 0), Vector3.RIGHT, Vector3.UP, 1.1, 0.05, 24, 5)
	b.hoop("brass", Vector3(0, R + 1.6, 0), Vector3.BACK, Vector3.UP, 1.1, 0.05, 24, 5)
	_rev(b, "bronze", PackedVector2Array([Vector2(1.3, -R - 1.6), Vector2(2.4, -R + 0.5), Vector2(1.0, -R + 0.9)]), 0, 360, {"closed": false})
	_commit(b, piv, "_Cage", 0.0)
	# the spindle from the hub to the sun (turns slowly)
	var sp := _spinner(root, "_Spindle", Vector3.ZERO, Vector3.UP, -3.0)
	var s := OM.new()
	var top := sy - R - 1.5
	_rev(s, "brass", PackedVector2Array([Vector2(1.6, Y2 + 0.5), Vector2(1.2, Y2 + 0.9), Vector2(1.2, top)]), 0, 360, {"closed": false, "smooth": false}, 0.5)
	for y: float in [Y2 + 2.5, Y2 + 6.5, top - 1.0]:
		_rev(s, "bronze", PackedVector2Array([Vector2(1.2, y), Vector2(1.45, y + 0.1), Vector2(1.45, y + 0.5), Vector2(1.2, y + 0.6)]), 0, 360, {"closed": false}, 0.5)
	for i in 12:
		var a := i * 30.0
		s.beam("bronze", P(1.22, a, Y2 + 1.0), P(1.22, a, top), 0.12, 0.06, P(1, a, 0))
	_commit(s, sp, "_Mesh", 0.0)
	if lights:
		_sun_light = OmniLight3D.new()
		_sun_light.name = "_SunLight"
		_sun_light.position = Vector3(0, sy, 0)
		_sun_light.light_color = Color(1.0, 0.7, 0.4)
		_sun_light.omni_range = 34.0 * k
		_sun_light.omni_attenuation = 1.2
		_sun_light.shadow_enabled = false
		_sun_light.light_energy = 0.0
		_sun_light.visible = false
		root.add_child(_sun_light, false, Node.INTERNAL_MODE_FRONT)

func _sun_y() -> float:
	return 36.5 * maxf(k, 0.85)

func _build_arms(root: Node3D) -> void:
	var lens := [8.8, 12.6, 16.8, 21.0]
	var prs := [0.9, 1.4, 1.75, 1.25]
	var drops := [1.4, 2.4, 3.0, 2.0]
	var slots := ["pewter", "verd", "blue", "red"]
	var periods := [95.0, 160.0, 250.0, 380.0]
	var phases := [30.0, 150.0, 260.0, 340.0]
	for i in planets:
		var y := Y2 + 3.6 + i * 1.25
		var piv := _spinner(root, "_Arm%d" % i, Vector3(0, 0, 0), Vector3.UP, 360.0 / periods[i])
		piv.rotation_degrees.y = phases[i]
		var b := OM.new()
		var L: float = lens[i] * k
		var pr: float = prs[i]
		var drop: float = drops[i]
		_rev(b, "bronze", PackedVector2Array([Vector2(1.25, y - 0.35), Vector2(1.75, y - 0.3), Vector2(1.75, y + 0.3), Vector2(1.25, y + 0.35)]), 0, 360, {"closed": false}, 0.5)
		b.tube("brass", Vector3(1.7, y, 0), Vector3(L, y, 0), 0.14, 8, true)
		b.tube("brass", Vector3(1.7, y - 0.25, 0), Vector3(L * 0.7, y - 1.0, 0), 0.06, 6)
		b.tube("brass", Vector3(L * 0.7, y - 1.0, 0), Vector3(L, y, 0), 0.06, 6)
		for j in 4:
			var x := lerpf(1.9, L * 0.7, (j + 1) / 5.0)
			b.tube("brass", Vector3(x, y, 0), Vector3(x, lerpf(y - 0.25, y - 1.0, (j + 1) / 5.0), 0), 0.04, 5)
		b.tube("brass", Vector3(L, y + 0.2, 0), Vector3(L, y - drop, 0), 0.07, 6)
		b.sphere("brass", Vector3(L, y, 0), 0.24, {"rings": 6, "segs": 10})
		b.sphere(slots[i], Vector3(L, y - drop - pr, 0), pr, {"rings": 14, "segs": 24})
		b.hoop("brass", Vector3(L, y - drop - pr, 0), Vector3.RIGHT, Vector3.BACK, pr + 0.06, 0.05, 28, 5)
		# counterweight
		b.tube("brass", Vector3(-1.7, y, 0), Vector3(-L * 0.22 - 1.7, y, 0), 0.12, 8)
		b.sphere("bronze", Vector3(-L * 0.22 - 2.2, y, 0), 0.55 + pr * 0.2, {"rings": 8, "segs": 14})
		if i == 2:   # a moon round the blue planet
			b.hoop("brass", Vector3(L, y - drop - pr, 0), Vector3.RIGHT, Vector3.BACK, pr + 1.4, 0.03, 40, 4)
		_commit(b, piv, "_Mesh", 0.0)
		if i == 2:
			var mp := Node3D.new()
			mp.name = "_MoonArm"
			mp.position = Vector3(L, 0, 0)
			piv.add_child(mp, false, Node.INTERNAL_MODE_FRONT)
			_spin.append([mp, Vector3.UP, 30.0])
			var mb := OM.new()
			mb.sphere("pewter", Vector3(pr + 1.4, y - drop - pr, 0), 0.4, {"rings": 8, "segs": 12})
			mb.tube("brass", Vector3(0, y - drop - pr, 0), Vector3(pr + 1.4, y - drop - pr, 0), 0.025, 4)
			_commit(mb, mp, "_Mesh", 0.0)

func _build_rings(root: Node3D) -> void:
	var radii := [31.0, 37.0, 42.5, 26.0, 48.0]
	var tilts := [17.0, 24.0, 11.0, 30.0, 8.0]
	var periods := [420.0, 640.0, 900.0, 300.0, 1200.0]
	var phases := [20.0, 140.0, 250.0, 80.0, 300.0]
	var pslots := ["red", "verd", "brass", "pewter", "blue"]
	var prs := [1.9, 2.4, 1.6, 1.2, 2.0]
	var sy := _sun_y()
	var sun_r := 5.5 * maxf(k, 0.8)
	for i in rings:
		var R: float = radii[i] * k
		var piv := _spinner(root, "_Ring%d" % i, Vector3(0, sy, 0), Vector3.UP, (360.0 / periods[i]) * (1.0 if i % 2 == 0 else -1.0))
		piv.rotation_degrees.y = phases[i]
		var tilt := Node3D.new()
		tilt.name = "_Tilt"
		tilt.rotation_degrees = Vector3(tilts[i], 0, 0)
		piv.add_child(tilt, false, Node.INTERNAL_MODE_FRONT)
		var b := OM.new()
		var dd := OM.new()
		var w := 1.25 + 0.15 * i   # broad flat bands: they carry the silhouette from the headland
		var bead := "bright" if i == 1 else "brass"
		if i == broken_ring:
			# a length of this band is gone (it lies on the strand in adv-stacks: OrrerySegment)
			ring_band(b, dd, R, w, broken_arc.y, broken_arc.x + 360.0, bead)
		else:
			ring_band(b, dd, R, w, 0.0, 360.0, bead)
		# rods from the sun's collar
		for a: float in [0.0, 180.0]:
			b.tube("brass", P(sun_r + 0.7, a, 0), P(R - w, a, 0), 0.14, 8)
			b.tube("brass", P(sun_r + 0.7, a + 6.0, 0), P(R - w, a + 1.5, 0), 0.06, 6)
		# its planet rides on top of the band
		var pa := 70.0 + i * 37.0
		var pr: float = prs[i] * maxf(k, 0.8)
		b.sphere(pslots[i], P(R, pa, 0.2 + pr + 0.3), pr, {"rings": 14, "segs": 24})
		b.tube("bronze", P(R, pa, 0.15), P(R, pa, 0.55), pr * 0.45, 10, true)
		b.hoop("brass", P(R, pa, 0.2 + pr + 0.3), Vector3.RIGHT, Vector3.BACK, pr + 0.08, 0.05, 28, 5)
		_commit(b, tilt, "_Mesh", 0.0)
		_commit_cells(dd, tilt, "_Rivets", 12.0, 26.0)

## One armillary band (radius R, half-width w) from a0 to a1 degrees: engraved faces, brass edges,
## beads along both edges, bronze joint plates every 15 degrees with rivets (into `dd`), bronze end
## caps when it is not a whole circle. Static: OrrerySegment (orrery_segment.gd) builds a fallen
## length of band with it.
static func ring_band(b: OM, dd: OM, R: float, w: float, a0: float, a1: float, bead_slot := "brass") -> void:
	var prof := PackedVector2Array([Vector2(R - w, -0.2), Vector2(R + w, -0.2), Vector2(R + w + 0.12, -0.07), Vector2(R + w + 0.12, 0.07),
		Vector2(R + w, 0.2), Vector2(R - w, 0.2), Vector2(R - w - 0.12, 0.07), Vector2(R - w - 0.12, -0.07)])
	var segs := _segs(a0, a1, R + w, 1.0)
	b.revolve("engraved", prof, deg_to_rad(a0), deg_to_rad(a1), segs, {"edges": [0, 4]})
	b.revolve("brass", prof, deg_to_rad(a0), deg_to_rad(a1), segs, {"edges": [1, 2, 3, 5, 6, 7]})
	for e: float in [R - w + 0.08, R + w - 0.08]:
		for yy: float in [0.2, -0.2]:
			b.revolve(bead_slot, PackedVector2Array([Vector2(e - 0.06, yy), Vector2(e, yy + 0.06 * signf(yy)), Vector2(e + 0.06, yy)]),
				deg_to_rad(a0), deg_to_rad(a1), _segs(a0, a1, e, 1.2), {"closed": false, "smooth": true})
	var whole := a1 - a0 >= 359.9
	if not whole:
		b.revolve_cap("bronze", prof, deg_to_rad(a0), -1.0)
		b.revolve_cap("bronze", prof, deg_to_rad(a1), 1.0)
	for j in 24:
		var a := j * 15.0
		if not whole:
			a = a0 + fposmod(a - a0, 360.0)
			if a > a1 - 1.0 or a < a0 + 1.0: continue
		var rad := P(1, a, 0); var tan := Vector3(-rad.z, 0, rad.x)
		b.box_axes("bronze", P(R, a, 0), tan, Vector3.UP, rad, Vector3(0.35, 0.52, 2.0 * w + 0.34))
		for s: float in [-1.0, 1.0]:
			dd.rivet("brass", P(R + w * 0.6, a, 0.26) + tan * s * 0.1, Vector3.UP, 0.035)
			dd.rivet("brass", P(R - w * 0.6, a, 0.26) + tan * s * 0.1, Vector3.UP, 0.035)

# ------------------------------------------------------------------ lever, sound
func _build_interaction(root: Node3D) -> void:
	var lev := StaticBody3D.new()
	lev.set_script(ActuatorScript)
	lev.name = "_Lever"
	lev.position = P(HUB_R - 1.4, MOON_A, Y2 + 1.12)
	lev.rotation_degrees = Vector3(0, MOON_A - 90.0, 0)
	lev.set("stand", false)              # it sits on the brass console (_build_hub_furniture)
	lev.set("kind", "lever")
	lev.set("method", &"align")
	if not lever_target.is_empty():
		lev.set("method", lever_method)
	lev.set("prompt", "Pull the lever")
	lev.set("one_shot", true)
	lev.set("toggles", false)
	lev.set("timber_material", _m("brass_bright"))
	lev.set("iron_material", _m("brass"))
	if ResourceLoader.exists("res://assets/shared/audio/sfx/out_creak_b.ogg"):
		lev.set("sound", load("res://assets/shared/audio/sfx/out_creak_b.ogg"))
	root.add_child(lev, false, Node.INTERNAL_MODE_FRONT)
	lev.set("target", lev.get_path_to(self))
	if not lever_target.is_empty():
		var lt := get_node_or_null(lever_target)
		if lt: lev.set("target", lev.get_path_to(lt))
	if not sounds: return
	var tick := _audio(root, "_Tick", "res://assets/shared/prefabs/orrery/audio/orrery_tick.ogg", Vector3(0, 4.0, 0), -6.0, 9.0)
	if tick and running and not Engine.is_editor_hint():
		tick.autoplay = true
	var hum := _audio(root, "_Hum", "res://assets/shared/prefabs/orrery/audio/orrery_hum.ogg", Vector3(0, Y2 + 2.0, 0), -10.0, 14.0)
	if hum and running and not Engine.is_editor_hint():
		hum.autoplay = true
	_grind = _audio(root, "_Grind", "res://assets/shared/prefabs/orrery/audio/orrery_grind.ogg", P(radius, (SPUR_A + MOON_A + 360.0) * 0.5, Y1), 0.0, 30.0, true)
	_clunk = _audio(root, "_Clunk", "res://assets/shared/prefabs/orrery/audio/orrery_clunk.ogg", P(HUB_R - 1.4, MOON_A, Y2 + 1.0), 0.0, 10.0)
	_bell = _audio(root, "_Bell", "res://assets/shared/audio/sfx/out_bell_far.ogg", Vector3(0, _sun_y(), 0), 2.0, 60.0)

func _audio(root: Node3D, name_: String, path: String, pos: Vector3, db: float, unit: float, loop := false) -> AudioStreamPlayer3D:
	if not ResourceLoader.exists(path): return null
	var a := AudioStreamPlayer3D.new()
	a.name = name_
	a.stream = load(path)
	if loop and "loop" in a.stream: a.stream.set("loop", true)
	a.position = pos
	a.volume_db = db
	a.unit_size = unit
	a.max_distance = unit * 12.0
	root.add_child(a, false, Node.INTERNAL_MODE_FRONT)
	return a

# ------------------------------------------------------------------ state and motion
## Lower the outer ring into the gallery's plane (the bridge to the Moon) and light the sun.
## Called by the lever; also callable from an events Sequence. Does nothing once aligned.
func align() -> void:
	if _is_aligned or _align_t >= 0.0: return
	_align_t = 0.0
	_glow_from = _sun_glow()
	if _bridge: _bridge.sync_to_physics = true
	if _clunk: _clunk.play()
	if _grind: _grind.play()

func is_aligned() -> bool:
	return _is_aligned

func toggle() -> void:
	align()

func _sun_glow() -> float:
	if _sun_mesh == null: return 0.0
	var v = _sun_mesh.get_instance_shader_parameter("glow")
	return float(v) if v != null else 0.0

func _set_glow(g: float) -> void:
	if _sun_mesh: _sun_mesh.set_instance_shader_parameter("glow", g * 3.0)
	for lm in _lamp_mats: lm.emission_energy_multiplier = g * 4.0
	if _sun_light:
		_sun_light.visible = g > 0.01
		_sun_light.light_energy = g * 1.6

func _physics_process(delta: float) -> void:
	if _align_t < 0.0: return
	_align_t = minf(1.0, _align_t + delta / maxf(1.0, align_seconds))
	var e := _align_t * _align_t * (3.0 - 2.0 * _align_t)
	_set_tilt(1.0 - e)
	_boost = 1.0 + 3.0 * sin(PI * _align_t)
	_set_glow(lerpf(_glow_from / 3.0, 1.0, smoothstep(0.3, 1.0, _align_t)))
	if _align_t >= 1.0:
		_settle(true)

## The ring is down: stop the motion boost, ring the bell, drop the stop bar, tell `then`.
func _settle(animate: bool) -> void:
	_align_t = -1.0
	_is_aligned = true
	_boost = 1.0
	_set_tilt(0.0)
	_set_glow(1.0)
	if _bridge: _bridge.sync_to_physics = false
	if _grind: _grind.stop()
	if animate:
		if _bell: _bell.play()
		_lower_stop_bar()
	elif _stop_bar:
		_stop_bar.position.y = -1.15
		for c in _stop_body.get_children():
			if c is CollisionShape3D: c.disabled = true
	aligned_done.emit()
	for np in then:
		var t := get_node_or_null(np)
		if t and t.has_method("trigger"): t.call("trigger")

## Jump straight to the aligned state (an events Sequence's `call` step after `align`, so a
## Sequence jumped to its end, as `wander shots` and `walk` do, shows the bridge made).
func finish_align() -> void:
	if _is_aligned: return
	_settle(false)

## Back to the raised ring and the dark sun at once (the `reverse_method` of a Sequence's align
## step, so a Sequence played back or jumped to its start shows the machine as it was).
func reset_align() -> void:
	_align_t = -1.0
	_is_aligned = false
	_boost = 1.0
	_set_tilt(1.0)
	_set_glow(1.0 if sun_lit else 0.0)
	if _bridge: _bridge.sync_to_physics = false
	if _grind: _grind.stop()
	if _stop_bar:
		_stop_bar.position.y = 0.0
		_stop_body.process_mode = Node.PROCESS_MODE_INHERIT
		for c in _stop_body.get_children():
			if c is CollisionShape3D: c.disabled = false

func _lower_stop_bar() -> void:
	if _stop_bar == null: return
	var tw := create_tween()
	tw.tween_property(_stop_bar, "position:y", -1.15, 2.0).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(func():
		for c in _stop_body.get_children():
			if c is CollisionShape3D: c.disabled = true)

func _process(delta: float) -> void:
	if not running or Engine.is_editor_hint(): return
	var f := delta * speed * _boost
	for s in _spin:
		var n: Node3D = s[0]
		n.rotate_object_local(s[1], deg_to_rad(s[2]) * f)
