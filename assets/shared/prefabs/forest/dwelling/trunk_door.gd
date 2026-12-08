@tool
extends Node3D
## A round-topped wooden door set into a giant tree's trunk, as in
## places/adv-forest/concept/dream-forest-*.png. It swings open inward (`open_amount`, tweenable)
## onto a small dark inner room with a faint warm glow. Prefab: assets/shared/prefabs/forest/trunk_door.tscn.
## Recipe: docs/recipes/forest-dwelling.md.
##
## Origin = the middle of the threshold, on the ground; the door faces +Z. Rotate it to face out of
## the trunk and push it in until the bark meets the thick log surround: everything behind the
## door face (the dark casing, `casing_depth` deep) is there to disappear into the bark, so on a
## round trunk put the origin about 0.05 m outside the bark at the door's centre line (the
## surround's sides then sink into the curve). Keep the bark at least 3 cm behind the face.
## Box collider over the door and surround; it stays when the door opens, so the doorway is never
## walkable (the room behind is only `interior_depth` deep and sits inside the trunk).
##
## Opening: the leaf (planks, straps, ring pull, window) is its own mesh on a hinge node and turns
## `open_angle_deg` x `open_amount` inward about its hinge edge. The leaf and the inner room use
## materials/trunk_door_inner.gdshader (UV-mapped copies of the door's materials, so the leaf does
## not swim): seen through the opening they draw in front of the bark that crosses it, and the room
## is invisible from anywhere else. The room is hidden while the door is shut.
##
## What it builds (one mesh, a draw per material): vertical warm planks cut to the arch, a dark
## reveal, a thick round log surround, a log sill and a stone step; iron strap hinges with nail
## heads and pintles, a ring pull on a back plate; an optional little round window (dim warm glass,
## someone's home); an optional iron bracket lantern (library Lantern_01) beside the door whose
## glass glows with a halo (emissive, no light), and an optional dim unshadowed OmniLight, off by default.
##
## Exports:
##  door_width, door_height  the opening (m); the arch is a half circle on top. 1.0 x 1.9.
##  window                   a 0.26 m round window in the upper door. window_glow: 0..1 warm glow.
##  lantern                  the bracket lantern. lantern_side: +1 = on the door's right seen from
##                           outside, -1 = left. lantern_lit: 0..1 (tweenable by a Sequence step,
##                           property "lantern_lit"). lantern_glow: glass emission energy when lit.
##  light                    add a real OmniLight at the lantern (unshadowed; light_energy, light_range
##                           at lantern_lit = 1). Off by default: lights cost frame time.
##  open_amount              0 = shut, 1 = open `open_angle_deg` (100) inward. Tweenable: a Sequence
##                           step with property "open_amount".
##  hinge_side               -1 = hinges on the left seen from outside (default), +1 = right.
##  interior_depth           depth of the inner room behind the door face (m; keep > door_width + 0.15).
##  interior_glow            0..1 faint warm glow deep in the inner room (emission, no light).
##  open_light               with `light`: the light drifts from the lantern into the doorway as the
##                           door opens, and at open_amount 1 its energy is light_energy x open_light.
##  casing_depth             how far the dark casing reaches back behind the face, into the bark (m).
##  plank_material, frame_material (surround, sill), recess_material, iron_material, stone_material.
##  seed                     plank widths and nail scatter.

const TimberMesh = preload("res://core/kit/traversal/timber_mesh.gd")
const LANTERN := preload("res://assets/library/models/Lantern_01/Lantern_01.gltf")
const HALO := preload("res://assets/shared/prefabs/landmarks/beacon_halo.tscn")
const GLOW := preload("res://assets/shared/prefabs/events/materials/ev_glow.tres")
const INNER := preload("res://assets/shared/prefabs/forest/dwelling/materials/trunk_door_inner.gdshader")
const TIMBER_WARM := preload("res://assets/shared/prefabs/forest/dwelling/materials/dwell_timber.tres")
const INNER_GLOW := Color(1.0, 0.55, 0.25)
const INNER_GLOW_E := 0.7

@export var door_width := 1.0:
	set(v): door_width = v; _queue()
@export var door_height := 1.9:
	set(v): door_height = v; _queue()
@export var window := true:
	set(v): window = v; _queue()
@export_range(0.0, 1.0) var window_glow := 0.35:
	set(v): window_glow = v; _apply()
@export var lantern := true:
	set(v): lantern = v; _queue()
@export var lantern_side := 1.0:
	set(v): lantern_side = signf(v) if v != 0.0 else 1.0; _queue()
@export_range(0.0, 1.0) var lantern_lit := 1.0:
	set(v): lantern_lit = v; _apply()
@export var lantern_glow := 5.0:
	set(v): lantern_glow = v; _apply()
@export var light := false:
	set(v): light = v; _queue()
@export var light_energy := 0.6:
	set(v): light_energy = v; _apply()
@export var light_range := 4.5:
	set(v): light_range = v; _queue()
@export_range(0.0, 1.0) var open_amount := 0.0:
	set(v): open_amount = clampf(v, 0.0, 1.0); _apply()
@export var open_angle_deg := 100.0:
	set(v): open_angle_deg = v; _apply()
@export var hinge_side := -1.0:
	set(v): hinge_side = signf(v) if v != 0.0 else -1.0; _queue()
@export var interior_depth := 1.25:
	set(v): interior_depth = v; _queue()
@export_range(0.0, 1.0) var interior_glow := 0.5:
	set(v): interior_glow = v; _apply()
@export var open_light := 1.5:
	set(v): open_light = v; _apply()
@export var casing_depth := 0.6:
	set(v): casing_depth = v; _queue()
@export var plank_material: Material = preload("res://assets/shared/prefabs/forest/dwelling/materials/dwell_door.tres"):
	set(v): plank_material = v; _queue()
@export var frame_material: Material = preload("res://assets/shared/prefabs/forest/dwelling/materials/dwell_timber_dark.tres"):
	set(v): frame_material = v; _queue()
@export var recess_material: Material = preload("res://assets/shared/prefabs/forest/dwelling/materials/dwell_recess.tres"):
	set(v): recess_material = v; _queue()
@export var iron_material: Material = preload("res://assets/shared/prefabs/traversal/materials/trail_iron.tres"):
	set(v): iron_material = v; _queue()
@export var stone_material: Material = preload("res://assets/shared/prefabs/traversal/materials/trail_stone.tres"):
	set(v): stone_material = v; _queue()
@export var seed := 3:
	set(v): seed = v; _queue()

const LOG_R := 0.09
const FACE_Z := 0.0        # door's front face
const PLANK_T := 0.05

var _queued := false
var _glass_mat: StandardMaterial3D
var _win_mat: ShaderMaterial
var _halo: MeshInstance3D
var _omni: OmniLight3D
var _leaf: Node3D           # hinge pivot
var _room: MeshInstance3D
var _inner_mats: Array[ShaderMaterial] = []
var _room_mats: Array[ShaderMaterial] = []
var _light_home := Vector3.ZERO
var _light_open := Vector3.ZERO


func _ready() -> void:
	set_notify_transform(true)
	_rebuild()


func _notification(what: int) -> void:
	if what == NOTIFICATION_TRANSFORM_CHANGED: _sync_xform()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


## Outline of the opening grown by `o` m: left jamb up, half circle over, right jamb down (XY).
func _outline(o: float, y0 := 0.0, arc_segs := 18) -> PackedVector2Array:
	var R := door_width * 0.5 + o
	var hs := door_height - door_width * 0.5
	var pts := PackedVector2Array()
	pts.append(Vector2(-R, y0))
	for k in 3: pts.append(Vector2(-R, lerpf(y0, hs, (k + 1) / 3.0)))
	for k in range(1, arc_segs + 1):
		var a := PI - PI * k / arc_segs
		pts.append(Vector2(R * cos(a), hs + R * sin(a)))
	for k in 3: pts.append(Vector2(R, lerpf(hs, y0, (k + 1) / 3.0)))
	return pts


func _rebuild() -> void:
	_queued = false
	TimberMesh.clear(self)
	_glass_mat = null; _win_mat = null; _halo = null; _omni = null; _leaf = null; _room = null
	_inner_mats.clear(); _room_mats.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var m := TimberMesh.new()
	var lf := TimberMesh.new()   # the leaf: everything that swings
	var R := door_width * 0.5
	var hs := door_height - R
	var y_door := 0.1          # the door stands on the sill
	var mx := -hinge_side      # +1: hinges at -X (left seen from outside); the leaf is built mirrored by mx
	var X := func(v: Vector3) -> Vector3: return Vector3(v.x * mx, v.y, v.z)

	# ---- planks: vertical boards cut to the arch (radius R + 0.03, hidden edges under the reveal)
	var Rp := R + 0.03
	var nplank := maxi(3, roundi(door_width / 0.145))
	var xs: Array[float] = [-Rp]
	for k in range(1, nplank): xs.append(-Rp + 2.0 * Rp * k / nplank + rng.randf_range(-0.012, 0.012))
	xs.append(Rp)
	for k in nplank:
		var x0: float = xs[k] + 0.003; var x1: float = xs[k + 1] - 0.003
		var poly := PackedVector3Array([Vector3(x0, y_door, FACE_Z), Vector3(x1, y_door, FACE_Z)])
		for j in 5:
			var x := lerpf(x1, x0, j / 4.0)
			poly.append(Vector3(x, hs + sqrt(maxf(Rp * Rp - x * x, 0.0)), FACE_Z))
		var dz := rng.randf_range(-0.006, 0.004)
		for i in poly.size(): poly[i].z += dz
		_prism_uv(lf, "plank", poly, Vector3(0, 0, -PLANK_T), Vector2(rng.randf() * 3.0, rng.randf() * 3.0))
	# a ledge (back batten) is unseen; the dark gap behind the planks:
	lf.poly("recess", PackedVector3Array([Vector3(-Rp, y_door, -PLANK_T - 0.01), Vector3(Rp, y_door, -PLANK_T - 0.01),
		Vector3(Rp, door_height + 0.05, -PLANK_T - 0.01), Vector3(-Rp, door_height + 0.05, -PLANK_T - 0.01)]), Vector3.BACK)

	# ---- reveal: the opening's inner faces from behind the door to the log
	var ol := _outline(0.0, 0.0)
	for i in ol.size() - 1:
		var a := ol[i]; var b := ol[i + 1]
		var q := PackedVector3Array([Vector3(a.x, a.y, -0.08), Vector3(b.x, b.y, -0.08), Vector3(b.x, b.y, 0.12), Vector3(a.x, a.y, 0.12)])
		var mid := (a + b) * 0.5
		var inward := Vector3(-mid.x, (hs - mid.y) if mid.y > hs else 0.0, 0).normalized()
		m.poly("recess", q, inward, Vector3.BACK)

	# ---- face board ring behind the log, and the casing running back into the bark
	var oi := _outline(0.0, 0.0); var oo := _outline(0.22, 0.0)
	for i in oi.size() - 1:
		var q := PackedVector3Array([Vector3(oi[i].x, oi[i].y, 0.04), Vector3(oi[i + 1].x, oi[i + 1].y, 0.04),
			Vector3(oo[i + 1].x, oo[i + 1].y, 0.04), Vector3(oo[i].x, oo[i].y, 0.04)])
		_poly_cvx(m, "frame", q, Vector3.BACK)
		var c := PackedVector3Array([Vector3(oo[i].x, oo[i].y, 0.04), Vector3(oo[i + 1].x, oo[i + 1].y, 0.04),
			Vector3(oo[i + 1].x, oo[i + 1].y, -casing_depth), Vector3(oo[i].x, oo[i].y, -casing_depth)])
		var mid := (oo[i] + oo[i + 1]) * 0.5
		var out := Vector3(mid.x, (mid.y - hs) if mid.y > hs else 0.0, 0).normalized()
		m.poly("recess", c, out, Vector3.UP)

	# ---- the thick round log surround
	var path := PackedVector3Array()
	for p in _outline(LOG_R + 0.01, -0.02, 24): path.append(Vector3(p.x, p.y, 0.04 + LOG_R * 0.75))
	_sweep(m, "frame", path, LOG_R, 12)
	# sill log and a worn stone step
	m.timber("frame", Vector3(-R - 0.22, 0.05, 0.06), Vector3(R + 0.22, 0.05, 0.06), 0.24, 0.1, Vector3.UP)
	m.stone("stone", Vector3(0.02, 0.025, 0.42), Basis(Vector3.UP, rng.randf_range(-0.08, 0.08)), Vector3(1.1, 0.07, 0.4), rng, 0.12)

	# ---- iron: strap hinges, pintles, nails, ring pull
	for hy in [0.42, hs - 0.08]:
		var x0 := -Rp + 0.01; var x1 := R * 0.45
		lf.box("iron", X.call(Vector3((x0 + x1) * 0.5, hy, FACE_Z + 0.006)), Vector3(x1 - x0, 0.055, 0.01))
		lf.box_axes("iron", X.call(Vector3(x1 + 0.03, hy, FACE_Z + 0.006)), Vector3(1, 1, 0).normalized(), Vector3(-1, 1, 0).normalized(), Vector3.BACK, Vector3(0.06, 0.06, 0.01))
		var nx := x0 + 0.05
		while nx < x1:
			lf.box("iron", X.call(Vector3(nx, hy, FACE_Z + 0.014)), Vector3(0.016, 0.016, 0.01))
			nx += 0.11
		m.tube("iron", X.call(Vector3(-Rp + 0.005, hy - 0.06, FACE_Z + 0.01)), X.call(Vector3(-Rp + 0.005, hy + 0.06, FACE_Z + 0.01)), 0.017, 8, true)
	var hx := R * 0.6 * mx   # the pull is on the side away from the hinges
	lf.tube("iron", Vector3(hx, 0.95, FACE_Z), Vector3(hx, 0.95, FACE_Z + 0.014), 0.05, 14, true)
	lf.tube("iron", Vector3(hx, 0.97, FACE_Z + 0.01), Vector3(hx, 0.97, FACE_Z + 0.04), 0.012, 6, true)
	_ring(lf, "iron", Vector3(hx, 0.9, FACE_Z + 0.035), 0.065, 0.009, deg_to_rad(18.0))

	# ---- round window
	var wy := hs + 0.02
	if window:
		var wr := 0.13
		var disc := PackedVector3Array()
		for k in 20: disc.append(Vector3(wr * cos(TAU * k / 20.0), wy + wr * sin(TAU * k / 20.0), FACE_Z + 0.004))
		lf.poly("window", disc, Vector3.BACK)
		_ring(lf, "frame", Vector3(0, wy, FACE_Z + 0.012), wr + 0.018, 0.026, 0.0, 20)
		lf.box("iron", Vector3(0, wy, FACE_Z + 0.012), Vector3(wr * 2.0, 0.014, 0.012))
		lf.box("iron", Vector3(0, wy, FACE_Z + 0.012), Vector3(0.014, wr * 2.0, 0.012))

	# ---- the inner room: a closed box behind the opening, faces looking in (no front wall: it is
	# never seen from outside). Wide enough on the hinge side for the leaf at ~100 degrees.
	var rm := TimberMesh.new()
	var rx0 := -Rp - 0.3; var rx1 := R + 0.15
	var ry0 := y_door; var ry1 := door_height + 0.12
	var rz0 := -0.08; var rz1 := -maxf(interior_depth, 0.3)
	var rc := func(x: float, y: float, z: float) -> Vector3: return Vector3(x * mx, y, z)
	rm.poly("floor", PackedVector3Array([rc.call(rx0, ry0, rz0), rc.call(rx1, ry0, rz0), rc.call(rx1, ry0, rz1), rc.call(rx0, ry0, rz1)]), Vector3.UP, Vector3.BACK)
	rm.poly("wall", PackedVector3Array([rc.call(rx0, ry1, rz0), rc.call(rx1, ry1, rz0), rc.call(rx1, ry1, rz1), rc.call(rx0, ry1, rz1)]), Vector3.DOWN, Vector3.RIGHT)
	rm.poly("wall", PackedVector3Array([rc.call(rx0, ry0, rz1), rc.call(rx1, ry0, rz1), rc.call(rx1, ry1, rz1), rc.call(rx0, ry1, rz1)]), Vector3.BACK, Vector3.UP)
	rm.poly("wall", PackedVector3Array([rc.call(rx0, ry0, rz0), rc.call(rx0, ry0, rz1), rc.call(rx0, ry1, rz1), rc.call(rx0, ry1, rz0)]), Vector3.RIGHT * mx, Vector3.UP)
	rm.poly("wall", PackedVector3Array([rc.call(rx1, ry0, rz0), rc.call(rx1, ry0, rz1), rc.call(rx1, ry1, rz1), rc.call(rx1, ry1, rz0)]), Vector3.LEFT * mx, Vector3.UP)
	# a beam across the back wall and two posts: the room reads as built, not a black box
	rm.timber("beam", rc.call(rx0, ry1 - 0.08, rz1 + 0.06), rc.call(rx1, ry1 - 0.08, rz1 + 0.06), 0.12, 0.14, Vector3.BACK)
	for px in [rx0 + 0.25, rx1 - 0.12]:
		rm.timber("beam", rc.call(px, ry0, rz1 + 0.06), rc.call(px, ry1 - 0.15, rz1 + 0.06), 0.12, 0.12, Vector3.BACK)

	# ---- bracket for the lantern
	var lx := lantern_side * (R + 0.5)
	var ly := door_height + 0.05
	var tip := Vector3(lx, ly, 0.4)
	if lantern:
		m.beam("iron", Vector3(lx, ly, -0.45), Vector3(lx, ly, 0.42), 0.03, 0.03)
		var prev := Vector3(lx, ly - 0.38, -0.45)
		for k in range(1, 9):
			var a := PI * 0.5 * k / 8.0
			var p := Vector3(lx, ly - 0.38 + 0.36 * sin(a), -0.45 + 0.6 * (1.0 - cos(a)))
			m.tube("iron", prev, p, 0.012, 6)
			prev = p
		var c0 := Vector3(lx, ly + 0.05, 0.36)   # a little scroll on top of the tip
		var pc := c0 + Vector3(0, 0, 0.05)
		for k in range(1, 10):
			var a := TAU * 0.85 * k / 9.0
			var rr := 0.05 * (1.0 - 0.06 * k)
			var p := c0 + Vector3(0, sin(a) * rr, cos(a) * rr)
			m.tube("iron", pc, p, 0.008, 5)
			pc = p
		m.tube("iron", tip, tip + Vector3(0, -0.07, 0), 0.006, 5)

	var mi := m.commit(self, {"frame": frame_material, "recess": recess_material,
		"iron": iron_material, "stone": stone_material}, true, frame_material)
	if mi: mi.add_to_group("nav_skip")    # the box collider stands in for it in `wander walk`'s navmesh

	# the leaf hangs on a pivot at its hinge edge (back corner, so it clears the jamb as it swings)
	var pivot := Vector3(-Rp * mx, 0, FACE_Z - PLANK_T)
	_leaf = Node3D.new()
	_leaf.name = "_Leaf"
	_leaf.position = pivot
	add_child(_leaf, false, Node.INTERNAL_MODE_FRONT)
	_win_mat = _inner(_window_material()) as ShaderMaterial
	var lmi := lf.commit(_leaf, {"plank": _inner(plank_material), "frame": _inner(frame_material),
		"recess": _inner(recess_material), "iron": _inner(iron_material), "window": _win_mat}, false, null, "_LeafMesh")
	lmi.position = -pivot
	lmi.add_to_group("nav_skip")
	_room = rm.commit(self, {"floor": _inner(TIMBER_WARM, true), "wall": _inner(recess_material, true),
		"beam": _inner(frame_material, true)}, false, null, "_Room")
	_room.add_to_group("nav_skip")
	for sm in _inner_mats:
		sm.set_shader_parameter("open_r", R)
		sm.set_shader_parameter("open_hs", hs)
		sm.set_shader_parameter("open_y0", y_door)
	for sm in _room_mats:
		sm.set_shader_parameter("emission", INNER_GLOW)
		sm.set_shader_parameter("glow_center", Vector3(mx * (R + 0.1), 0.7, rz1 + 0.1))
		sm.set_shader_parameter("glow_radius", 1.2)
		sm.set_shader_parameter("room_ao", 0.12)
		sm.set_shader_parameter("glow_grain", 0.6)
	_light_open = Vector3(mx * 0.1, door_height * 0.5, -0.3)
	_light_home = _light_open

	if lantern:
		var ls := 1.8
		var ln := LANTERN.instantiate() as Node3D
		ln.name = "_Lantern"
		ln.scale = Vector3.ONE * ls
		ln.position = tip + Vector3(0, -0.07 - 0.29 * ls, 0)
		ln.add_to_group("nav_skip")
		add_child(ln, false, Node.INTERNAL_MODE_FRONT)
		var gl := ln.find_child("Lantern_01_glass", true, false) as MeshInstance3D
		_glass_mat = GLOW.duplicate() as StandardMaterial3D
		if gl: gl.material_override = _glass_mat
		var glass_at := ln.position + Vector3(0, 0.1 * ls, 0)
		_halo = HALO.instantiate() as MeshInstance3D
		_halo.name = "_Halo"
		var hm := (_halo.get_surface_override_material(0) as ShaderMaterial).duplicate() as ShaderMaterial
		hm.set_shader_parameter("tint", Color(1.0, 0.62, 0.28))
		hm.set_shader_parameter("energy", 2.2)
		hm.set_shader_parameter("near_size", 0.55)
		hm.set_shader_parameter("min_angle", 0.004)
		hm.set_shader_parameter("fade_dist", 60.0)
		_halo.set_surface_override_material(0, hm)
		_halo.position = glass_at
		_halo.add_to_group("nav_skip")
		add_child(_halo, false, Node.INTERNAL_MODE_FRONT)
		_light_home = glass_at + Vector3(0, 0, 0.05)
	if light:
		_omni = OmniLight3D.new()
		_omni.name = "_Light"
		_omni.light_color = Color(1.0, 0.7, 0.42)
		_omni.omni_range = light_range
		_omni.omni_attenuation = 1.3
		_omni.shadow_enabled = false
		_omni.position = _light_home
		add_child(_omni, false, Node.INTERNAL_MODE_FRONT)

	var body := TimberMesh.body(self, "wood", "_Body")
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(door_width + 0.5, door_height + 0.25, 0.5)
	cs.shape = box
	cs.position = Vector3(0, (door_height + 0.25) * 0.5, -0.1)
	body.add_child(cs)
	_sync_xform()
	_apply()


func _window_material() -> StandardMaterial3D:
	var w := StandardMaterial3D.new()
	w.albedo_color = Color(0.05, 0.045, 0.035)
	w.roughness = 0.08
	w.metallic_specular = 0.7
	w.emission_enabled = true
	w.emission = Color(1.0, 0.62, 0.3)
	return w


## A UV-mapped ShaderMaterial copy of a StandardMaterial3D for the leaf or the inner room
## (materials/trunk_door_inner.gdshader). Any other material is used as it is.
func _inner(src: Material, room := false) -> Material:
	var s := src as BaseMaterial3D
	if s == null: return src
	var sm := ShaderMaterial.new()
	sm.shader = INNER
	var chans := [Vector4(1, 0, 0, 0), Vector4(0, 1, 0, 0), Vector4(0, 0, 1, 0), Vector4(0, 0, 0, 1), Vector4(0.333, 0.333, 0.333, 0)]
	sm.set_shader_parameter("albedo", s.albedo_color)
	if s.albedo_texture: sm.set_shader_parameter("albedo_tex", s.albedo_texture)
	if s.normal_enabled and s.normal_texture:
		sm.set_shader_parameter("use_normal", true)
		sm.set_shader_parameter("normal_tex", s.normal_texture)
	if s.roughness_texture:
		sm.set_shader_parameter("rough_tex", s.roughness_texture)
		sm.set_shader_parameter("rough_channel", chans[s.roughness_texture_channel])
	sm.set_shader_parameter("roughness", s.roughness)
	if s.ao_enabled and s.ao_texture:
		sm.set_shader_parameter("use_ao", true)
		sm.set_shader_parameter("ao_tex", s.ao_texture)
		sm.set_shader_parameter("ao_channel", chans[s.ao_texture_channel])
	sm.set_shader_parameter("metallic", s.metallic)
	sm.set_shader_parameter("specular", s.metallic_specular)
	sm.set_shader_parameter("uv_scale", s.uv1_scale)
	sm.set_shader_parameter("uv_offset", s.uv1_offset)
	if s.emission_enabled:
		sm.set_shader_parameter("emission", s.emission)
		sm.set_shader_parameter("emission_energy", s.emission_energy_multiplier)
	sm.set_shader_parameter("room", room)
	_inner_mats.append(sm)
	if room: _room_mats.append(sm)
	return sm


## Keep the inner shader's world -> door-local transform current (the door moved in the editor).
func _sync_xform() -> void:
	if not is_inside_tree() or _inner_mats.is_empty(): return
	var inv := Projection(global_transform.affine_inverse())
	for sm in _inner_mats: sm.set_shader_parameter("door_inv", inv)


func _apply() -> void:
	if _win_mat: _win_mat.set_shader_parameter("emission_energy", 0.9 * window_glow)
	if _glass_mat: _glass_mat.emission_energy_multiplier = lantern_glow * lantern_lit
	if _halo and _halo.is_inside_tree(): _halo.set_instance_shader_parameter("intensity", lantern_lit)
	if _leaf: _leaf.rotation.y = deg_to_rad(open_angle_deg) * open_amount * -hinge_side
	if _room:
		_room.visible = open_amount > 0.001
		for sm in _room_mats: sm.set_shader_parameter("emission_energy", INNER_GLOW_E * interior_glow)
	if _omni:
		var e := lerpf(lantern_lit, open_light, open_amount)
		# an arc out in front of the door, so the light never grazes the jamb on its way in
		var mid := (_light_home + _light_open) * 0.5 + Vector3(0, 0, 0.9)
		_omni.position = _light_home.lerp(mid, open_amount).lerp(mid.lerp(_light_open, open_amount), open_amount)
		_omni.light_energy = light_energy * e
		_omni.visible = e > 0.01


# ---------------------------------------------------------------- mesh helpers

## Convex planar polygon swept by `offset`, with a UV offset so neighbouring boards differ.
func _prism_uv(m: TimberMesh, slot: String, top: PackedVector3Array, offset: Vector3, uv0: Vector2) -> void:
	var st := m._tool(slot)
	var c := Vector3.ZERO
	for p in top: c += p
	c = c / top.size() + offset * 0.5
	var bot := PackedVector3Array()
	for p in top: bot.append(p + offset)
	var n_top := (top[1] - top[0]).cross(top[2] - top[0]).normalized()
	if n_top.dot(top[0] - c) < 0: n_top = -n_top
	for face in [[top, n_top], [bot, -n_top]]:
		var pts: PackedVector3Array = face[0]; var nrm: Vector3 = face[1]
		for i in range(1, pts.size() - 1):
			var tri := [pts[0], pts[i], pts[i + 1]]
			var uvs := []
			for q: Vector3 in tri: uvs.append(Vector2(q.x, q.y) + uv0)
			m._tri(st, tri, [nrm, nrm, nrm], uvs, nrm)
	var k := top.size()
	for i in k:
		var j := (i + 1) % k
		var quad := PackedVector3Array([top[i], top[j], bot[j], bot[i]])
		var n := (top[j] - top[i]).cross(bot[i] - top[i]).normalized()
		if n.dot((top[i] + top[j]) * 0.5 - c) < 0: n = -n
		m.poly(slot, quad, n, top[j] - top[i])


func _poly_cvx(m: TimberMesh, slot: String, q: PackedVector3Array, nrm: Vector3) -> void:
	m.poly(slot, q, nrm, Vector3.RIGHT)


## Round tube swept along a polyline (smooth normals; V runs along the path, so grain follows it).
func _sweep(m: TimberMesh, slot: String, path: PackedVector3Array, r: float, sides: int) -> void:
	var st := m._tool(slot)
	var rings: Array = []
	var vlen := 0.0
	for i in path.size():
		var t := (path[mini(i + 1, path.size() - 1)] - path[maxi(i - 1, 0)]).normalized()
		var side := t.cross(Vector3.BACK).normalized()
		var ring := []
		for k in sides + 1:
			var a := TAU * k / sides
			var nrm := side * cos(a) + Vector3.BACK * sin(a)
			ring.append([path[i] + nrm * r, nrm, Vector2(r * a, vlen)])
		if i < path.size() - 1: vlen += path[i].distance_to(path[i + 1])
		rings.append(ring)
	for i in rings.size() - 1:
		for k in sides:
			var a0: Array = rings[i][k]; var a1: Array = rings[i][k + 1]
			var b0: Array = rings[i + 1][k]; var b1: Array = rings[i + 1][k + 1]
			var fn: Vector3 = (a0[1] + a1[1] + b0[1] + b1[1]).normalized()
			m._tri(st, [a0[0], b0[0], b1[0]], [a0[1], b0[1], b1[1]], [a0[2], b0[2], b1[2]], fn)
			m._tri(st, [a0[0], b1[0], a1[0]], [a0[1], b1[1], a1[1]], [a0[2], b1[2], a1[2]], fn)


## A torus in the XY plane (tilted `tilt` about X), centre c.
func _ring(m: TimberMesh, slot: String, c: Vector3, R: float, r: float, tilt := 0.0, segs := 14) -> void:
	var st := m._tool(slot)
	var b := Basis(Vector3.RIGHT, tilt)
	var sides := 6
	for i in segs:
		var u0 := TAU * i / segs; var u1 := TAU * (i + 1) / segs
		for j in sides:
			var v0 := TAU * j / sides; var v1 := TAU * (j + 1) / sides
			var pts := []; var nrm := []
			for uv in [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]:
				var ring := Vector3(cos(uv[0]), sin(uv[0]), 0)
				var n: Vector3 = b * (ring * cos(uv[1]) + Vector3.BACK * sin(uv[1]))
				pts.append(c + b * (ring * R) + n * r); nrm.append(n)
			var fn: Vector3 = (nrm[0] + nrm[1] + nrm[2] + nrm[3]).normalized()
			m._tri(st, [pts[0], pts[1], pts[2]], [nrm[0], nrm[1], nrm[2]], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], fn)
			m._tri(st, [pts[0], pts[2], pts[3]], [nrm[0], nrm[2], nrm[3]], [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO], fn)
