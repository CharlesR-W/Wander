@tool
class_name TrailBridge
extends Node3D
## A footbridge between two points (docs/recipes/traversal.md). `from` and `to` are local points
## on the two lips (the deck's walking surface at each end); with a Terrain/Snowfield in the scene
## and `snap_ends` they drop onto the ground there, so you only pick x and z.
##  - style "rope": a sagging rope-and-plank suspension bridge: slatted deck on two foot ropes, hand
##    ropes at `rail_height`, rope verticals and a knee rope, timber posts with backstays at each end.
##    It sways a little (visual only, more while you are on it) and creaks under foot.
##  - style "plank": a plain timber footbridge: two squared stringers, close planks, a post-and-rail
##    handrail on the sides named in `rails`, stone sills at the ends. `arch` cambers it.
## Collision: a smooth deck of convex slabs (walkable, `wander walk` crosses it), ramps sunk into the
## ground at both ends, and invisible 1.2 m guard walls on railed sides. Footstep "wood".
const TM = preload("res://core/kit/traversal/timber_mesh.gd")
const CREAKS := ["res://assets/shared/audio/sfx/out_creak_a.ogg", "res://assets/shared/audio/sfx/out_creak_b.ogg"]

@export_enum("rope", "plank") var style := "rope":
	set(v): style = v; _queue()
@export var from := Vector3(0, 0, 0):
	set(v): from = v; _queue()
@export var to := Vector3(0, 0, -12):
	set(v): to = v; _queue()
@export var snap_ends := true:            ## drop from/to onto the ground (Terrain) under them
	set(v): snap_ends = v; _queue()
@export var ground: NodePath:             ## default: the first Terrain/Snowfield in the scene
	set(v): ground = v; _queue()
@export var width := 1.2:                 ## walking width (rope 1.2, plank 1.3-1.5; under 1.2 `walk` may lose it)
	set(v): width = v; _queue()
@export var sag := -1.0:                  ## dip at mid-span, m (< 0 = auto: rope 4% of span, plank 0)
	set(v): sag = v; _queue()
@export var arch := 0.0:                  ## rise at mid-span, m (plank style: a cambered footbridge)
	set(v): arch = v; _queue()
@export var rail_height := 1.0:
	set(v): rail_height = v; _queue()
@export_enum("both", "left", "right", "none") var rails := "both":   ## plank style; rope always both
	set(v): rails = v; _queue()
@export var guard := true:                ## invisible 1.2 m walls along railed sides
	set(v): guard = v; _queue()
@export var plank_material: Material:     ## trail_timber.tres (UV-mapped)
	set(v): plank_material = v; _queue()
@export var post_material: Material:      ## trail_timber_dark.tres
	set(v): post_material = v; _queue()
@export var rope_material: Material:      ## trail_rope.tres
	set(v): rope_material = v; _queue()
@export var stone_material: Material:     ## trail_stone.tres (plank style's end sills)
	set(v): stone_material = v; _queue()
@export var sway := 1.2                  ## rope style: degrees of side-to-side swing (0 = still)
@export var creak := true                ## rope style: creaks while walked on
@export var missing := 0.0:               ## fraction of slats/planks gone or broken (visual only: the deck stays walkable)
	set(v): missing = v; _queue()
@export var repairs := 0.0:               ## fraction of planks replaced with fresh timber (`new_plank_material`)
	set(v): repairs = v; _queue()
@export var new_plank_material: Material: ## trail_timber_new.tres
	set(v): new_plank_material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var footstep := "wood"

var _queued := false
var _swing: MeshInstance3D
var _axis := Vector3.ZERO
var _pivot := Vector3.ZERO
var _t := 0.0
var _on := 0.0
var _player: Node3D
var _next_creak := 2.0
var _creak_player: AudioStreamPlayer3D

func _ready() -> void:
	set_meta("footstep", footstep)
	TM.nav_hint(self)
	_rebuild.call_deferred()   # after the Terrain has loaded its map

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _ends() -> Array:
	var a := from; var b := to
	if snap_ends:
		var g := TM.find_ground(self, ground)
		if g != null:
			a.y = TM.to_local_y(self, a, TM.ground_y(self, g, a))
			b.y = TM.to_local_y(self, b, TM.ground_y(self, g, b))
	return [a, b, TM.find_ground(self, ground) if snap_ends else null]

func _rebuild() -> void:
	_queued = false
	TM.clear(self)
	_swing = null
	var e := _ends()
	var a: Vector3 = e[0]; var b: Vector3 = e[1]; var g: Node = e[2]
	var flat := Vector3(b.x - a.x, 0, b.z - a.z)
	var L := flat.length()
	if L < 0.5: return
	var dir := flat / L
	var right := Vector3(-dir.z, 0, dir.x)       # dir x UP
	var s := (sag if sag >= 0.0 else (0.04 * L if style == "rope" else 0.0)) - arch
	var deck := func(t: float) -> Vector3: return a.lerp(b, t) + Vector3.DOWN * s * 4.0 * t * (1.0 - t)
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	var hw := width * 0.5
	var swing := TM.new()    # everything that hangs (rope style sways it)
	var fixed := TM.new()    # posts, sills, stays
	if style == "rope":
		_build_rope(swing, fixed, deck, L, dir, right, hw, rng, a, b, g)
	else:
		_build_plank(fixed, deck, L, dir, right, hw, rng, a, b, g)
	var mats := {"plank": plank_material, "post": post_material, "rope": rope_material, "stone": stone_material,
		"new": new_plank_material if new_plank_material else plank_material}
	fixed.commit(self, mats, true, plank_material, "_Fixed")
	if style == "rope":
		_swing = swing.commit(self, mats, true, plank_material, "_Swing")
		_pivot = a + Vector3.UP * rail_height * 0.5
		_axis = (b - a).normalized()
	# collision: deck slabs every ~1 m, sunk approach ramps, guard walls on railed sides
	var body := TM.body(self, footstep)
	var n := maxi(1, ceili(L / 1.0))
	for k in n:
		var p0: Vector3 = deck.call(float(k) / n); var p1: Vector3 = deck.call(float(k + 1) / n)
		var ext := (p1 - p0).normalized() * 0.03   # slight overlap: no seam between slabs
		TM.slab(body, p0 - right * hw - ext, p0 + right * hw - ext, p1 - right * hw + ext, p1 + right * hw + ext, 0.3)
	for end in [[a, -dir], [b, dir]]:
		var p: Vector3 = end[0]; var out: Vector3 = end[1]
		var q := p + out * 1.0 + Vector3.DOWN * 0.12
		TM.slab(body, q - right * hw, q + right * hw, p - right * hw, p + right * hw, 0.4)
	var walls := TM.new()
	var left_rail := style == "rope" or rails in ["both", "left"]
	var right_rail := style == "rope" or rails in ["both", "right"]
	if guard:
		for k in n:
			var p0: Vector3 = deck.call(float(k) / n); var p1: Vector3 = deck.call(float(k + 1) / n)
			if left_rail: walls.wall(p0 - right * (hw + 0.04), p1 - right * (hw + 0.04), -0.1, 1.2)
			if right_rail: walls.wall(p0 + right * (hw + 0.04), p1 + right * (hw + 0.04), -0.1, 1.2)
		walls.commit_collision(self)
	if style == "rope" and creak and not Engine.is_editor_hint():
		_add_creak_area(a, b, right, hw)
	set_process(style == "rope" and not Engine.is_editor_hint() and (sway > 0.0 or creak))

func _build_rope(m: TM, fixed: TM, deck: Callable, L: float, dir: Vector3, right: Vector3, hw: float,
		rng: RandomNumberGenerator, a: Vector3, b: Vector3, g: Node) -> void:
	var pitch := 0.27
	var n := maxi(2, floori(L / pitch))
	var th := 0.045
	var foot_r := 0.024
	# slats across the two foot ropes, each a little skewed and of its own length
	for k in n:
		var t := (k + 0.5) / n
		var p: Vector3 = deck.call(t)
		var tg := ((deck.call(minf(t + 0.01, 1.0)) as Vector3) - (deck.call(maxf(t - 0.01, 0.0)) as Vector3)).normalized()
		var up := right.cross(tg).normalized()
		var across := right.rotated(up, deg_to_rad(rng.randf_range(-2.5, 2.5)))
		var ln := width + 0.12 + rng.randf_range(-0.05, 0.05)
		var w: Array = _wear(rng, ln, hw)
		if w[0] == "": continue
		ln = w[1]
		m.plank(w[0], p - up * th * 0.5 + right * (float(w[2]) + rng.randf_range(-0.03, 0.03)), across, up,
			Vector3(0.2 + rng.randf_range(-0.02, 0.01), th, ln), Vector2(rng.randf() * 4.0, rng.randf() * 4.0))
	# ropes along the span: two foot ropes under the slat ends, two hand ropes, two knee ropes
	var segs := maxi(6, ceili(L / 1.0))
	for side: float in [-1.0, 1.0]:
		var foot_off: Vector3 = right * side * (hw - 0.04) + Vector3.DOWN * (th + foot_r)
		var hand_off: Vector3 = right * side * (hw + 0.03)
		var prev_f: Vector3 = (deck.call(0.0) as Vector3) + foot_off
		var prev_h: Vector3 = (deck.call(0.0) as Vector3) + hand_off + Vector3.UP * rail_height
		var prev_k: Vector3 = (deck.call(0.0) as Vector3) + hand_off + Vector3.UP * rail_height * 0.5
		for i in range(1, segs + 1):
			var p: Vector3 = deck.call(float(i) / segs)
			var pf := p + foot_off
			var ph := p + hand_off + Vector3.UP * rail_height
			var pk := p + hand_off + Vector3.UP * rail_height * 0.5
			m.tube("rope", prev_f, pf, foot_r, 6)
			m.tube("rope", prev_h, ph, 0.02, 6)
			m.tube("rope", prev_k, pk, 0.011, 4)
			prev_f = pf; prev_h = ph; prev_k = pk
		# verticals every other slat, from the foot rope to the hand rope
		var k := 1
		while k < n:
			var p: Vector3 = deck.call((k + 0.5) / n)
			m.tube("rope", p + right * side * (hw + 0.03) + Vector3.DOWN * th, p + hand_off + Vector3.UP * rail_height, 0.008, 4)
			k += 2
	# end posts, a sill log, backstays to stakes in the ground behind
	for end in [[a, -dir], [b, dir]]:
		var p: Vector3 = end[0]; var out: Vector3 = end[1]
		fixed.pole("post", p - right * (hw + 0.25) + Vector3.DOWN * 0.15, p + right * (hw + 0.25) + Vector3.DOWN * 0.15, 0.11, 7)
		for side: float in [-1.0, 1.0]:
			var base := p + right * side * (hw + 0.14) + out * 0.1
			var top := base + Vector3.UP * (rail_height + 0.3)
			fixed.pole("post", base + Vector3.DOWN * 0.6, top, 0.085, 7)
			fixed.pole("post", top, top + Vector3.UP * 0.02, 0.095, 7)   # weathered cap ring
			# hand rope and foot rope tie to the post
			fixed.tube("rope", p + right * side * (hw + 0.03) + Vector3.UP * rail_height, top + Vector3.DOWN * 0.22, 0.022, 6)
			fixed.tube("rope", p + right * side * (hw - 0.04) + Vector3.DOWN * (th + foot_r), base + Vector3.UP * 0.05, 0.024, 6)
			for wrap in 3:   # a few turns of lashing
				var y := rail_height + 0.04 + wrap * 0.035
				fixed.pole("rope", base + Vector3.UP * y + right * -0.1, base + Vector3.UP * y + right * 0.1, 0.012, 4)
			var stake := base + out * 1.7 + right * side * 0.35
			var gy := TM.to_local_y(self, stake, TM.ground_y(self, g, stake)) if g != null else p.y - 0.05
			stake.y = gy
			fixed.pole("post", stake + Vector3.DOWN * 0.3, stake + Vector3.UP * 0.35 + out * 0.08, 0.05, 6)
			fixed.rope("rope", top + Vector3.DOWN * 0.05, stake + Vector3.UP * 0.25 + out * 0.06, 0.018, 0.06, 4, 5)

func _build_plank(m: TM, deck: Callable, L: float, dir: Vector3, right: Vector3, hw: float,
		rng: RandomNumberGenerator, a: Vector3, b: Vector3, g: Node) -> void:
	var th := 0.05
	var segs := maxi(1, ceili(L / 1.5))
	var sw := 0.12; var sh := 0.24       # stringer section
	# stringers under the plank ends
	for side: float in [-1.0, 1.0]:
		for i in segs:
			var p0: Vector3 = deck.call(float(i) / segs); var p1: Vector3 = deck.call(float(i + 1) / segs)
			var off := right * side * (hw - 0.15) + Vector3.DOWN * (th + sh * 0.5)
			var ext := (p1 - p0).normalized() * (0.25 if i == 0 or i == segs - 1 else 0.0)
			m.timber("post", p0 + off - (ext if i == 0 else Vector3.ZERO), p1 + off + (ext if i == segs - 1 else Vector3.ZERO), sw, sh, Vector3.UP, Vector2(side, i))
	# planks
	var pitch := 0.21
	var n := maxi(2, floori(L / pitch))
	for k in n:
		var t := (k + 0.5) / n
		var p: Vector3 = deck.call(t)
		var tg := ((deck.call(minf(t + 0.01, 1.0)) as Vector3) - (deck.call(maxf(t - 0.01, 0.0)) as Vector3)).normalized()
		var up := right.cross(tg).normalized()
		var w: Array = _wear(rng, width + rng.randf_range(-0.02, 0.02), hw)
		if w[0] == "": continue
		m.plank(w[0], p - up * th * 0.5 + right * (float(w[2]) + rng.randf_range(-0.015, 0.015)), right.rotated(up, deg_to_rad(rng.randf_range(-0.8, 0.8))), up,
			Vector3(0.195, th, w[1]), Vector2(rng.randf() * 4.0, rng.randf() * 4.0))
	# handrails
	for side: float in [-1.0, 1.0]:
		if not (rails == "both" or (rails == "left" and side < 0) or (rails == "right" and side > 0)):
			continue
		var np := maxi(1, ceili(L / 1.7))
		var prev_top := Vector3.ZERO
		for i in np + 1:
			var p: Vector3 = deck.call(float(i) / np)
			var base := p + right * side * (hw + 0.06)
			m.timber("post", base + Vector3.DOWN * (th + sh * 0.9), base + Vector3.UP * (rail_height + 0.04), 0.09, 0.09, right, Vector2(i, side))
			var top := base + Vector3.UP * rail_height
			if i > 0:
				m.timber("plank", prev_top + Vector3.UP * 0.035, top + Vector3.UP * 0.035, 0.1, 0.06, Vector3.UP, Vector2(i * 0.3, side))
				m.timber("plank", prev_top + Vector3.DOWN * rail_height * 0.5, top + Vector3.DOWN * rail_height * 0.5, 0.05, 0.09, Vector3.UP, Vector2(i * 0.7, side))
			prev_top = top
	# rough stone sills under the stringer ends
	for end in [[a, -dir], [b, dir]]:
		var p: Vector3 = end[0]; var out: Vector3 = end[1]
		var c := p + out * 0.1 + Vector3.DOWN * (th + sh + 0.18)
		m.stone("stone", c, Basis.looking_at(out, Vector3.UP), Vector3(width + 0.5, 0.42, 0.7), rng, 0.12)

## [slot ("" = gone), length, offset across] for one plank, from `missing` and `repairs`.
func _wear(rng: RandomNumberGenerator, ln: float, hw: float) -> Array:
	if missing > 0.0 and rng.randf() < missing:
		if rng.randf() < 0.5: return ["", 0.0, 0.0]
		var l2 := ln * rng.randf_range(0.35, 0.6)          # a broken stub on one side
		return ["plank", l2, (hw - l2 * 0.5) * (1.0 if rng.randf() < 0.5 else -1.0)]
	if repairs > 0.0 and rng.randf() < repairs:
		return ["new", ln, 0.0]
	return ["plank", ln, 0.0]

func _add_creak_area(a: Vector3, b: Vector3, right: Vector3, hw: float) -> void:
	var area := Area3D.new()
	area.name = "_OnBridge"
	var cs := CollisionShape3D.new()
	var box := BoxShape3D.new()
	var L := a.distance_to(b)
	box.size = Vector3(width + 0.4, 2.5, L)
	cs.shape = box
	cs.transform = Transform3D(Basis.looking_at(b - a, Vector3.UP), (a + b) * 0.5 + Vector3.UP * 0.6)
	area.add_child(cs)
	area.body_entered.connect(_on_enter)
	area.body_exited.connect(_on_exit)
	add_child(area, false, Node.INTERNAL_MODE_FRONT)
	_creak_player = AudioStreamPlayer3D.new()
	_creak_player.name = "_Creak"
	_creak_player.volume_db = -9.0
	_creak_player.unit_size = 4.0
	_creak_player.max_distance = 30.0
	add_child(_creak_player, false, Node.INTERNAL_MODE_FRONT)

func _on_enter(n: Node) -> void:
	if n.is_in_group("player"):
		_player = n as Node3D

func _on_exit(n: Node) -> void:
	if n == _player:
		_player = null

func _process(delta: float) -> void:
	_t += delta
	_on = move_toward(_on, 1.0 if _player != null else 0.0, delta * 0.7)
	if _swing and sway > 0.0:
		var ang := deg_to_rad(sway) * (0.45 + 0.55 * _on) * (sin(_t * 1.3) * 0.8 + sin(_t * 0.47 + 1.0) * 0.35)
		var r := Basis(_axis, ang)
		_swing.transform = Transform3D(r, _pivot - r * _pivot)
	if _player != null and _creak_player != null:
		var v: Vector3 = (_player as CharacterBody3D).velocity if _player is CharacterBody3D else Vector3.ZERO
		_next_creak -= delta * (1.0 if v.length() > 0.3 else 0.2)
		if _next_creak <= 0.0:
			_next_creak = randf_range(1.6, 4.5)
			_creak_player.stream = load(CREAKS[randi() % CREAKS.size()])
			_creak_player.pitch_scale = randf_range(0.85, 1.15)
			_creak_player.global_position = _player.global_position
			_creak_player.play()
