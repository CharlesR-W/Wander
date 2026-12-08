@tool
class_name RisingStones
extends Sequence
## Stepping stones that rise out of the water one after another (docs/recipes/events.md). A Sequence,
## so a TriggerZone / GazeTrigger / Actuator / Bell calls `trigger()` on it.
## Origin = the water surface at the near shore's waterline, on the crossing's centre line; the stones
## run toward -Z: the first at `start` m, then every `spacing` m, `count` of them. Each rises from
## `sunk` m under its final height to `top` m above the origin (so its top breaks the surface), in
## turn every `stagger` s, with a splash, a grind and a slosh; a low rumble starts it.
## Walking: each stone's collider spans `spacing` (no gaps to fall through) and the two end stones
## carry a ramp to the shore's ground (from the Terrain, up or down, within 0.9 m); invisible side guards keep the player on the line; a WadeGap opens
## the lake's wade walls along the line once the last stone is up (and closes them if it sinks again).
## Make the crossing deep (> the lake's wade_depth), so the water is walled until the stones rise.
## Columns reach `depth` m down from the top: make them reach the bed.

const M = preload("res://core/kit/events/ev_mesh.gd")
const FX = preload("res://core/kit/events/ev_fx.gd")

@export var count := 9:
	set(v): count = v; _queue()
@export var spacing := 1.5:
	set(v): spacing = v; _queue()
@export var start := 0.9:
	set(v): start = v; _queue()
## Top of a stone, w x d (m).
@export var stone_size := Vector2(1.15, 1.05):
	set(v): stone_size = v; _queue()
## Height of the risen tops above the origin (the water level).
@export var top := 0.1:
	set(v): top = v; _queue()
## How far under its risen height each stone starts.
@export var sunk := 1.5:
	set(v): sunk = v; _queue()
## Column length under the top (reach the lake bed).
@export var depth := 3.0:
	set(v): depth = v; _queue()
## Sideways wander of the line (m).
@export var jitter := 0.12:
	set(v): jitter = v; _queue()
## Gentle bend: the line's end is this far off to +X (m), along a smooth curve.
@export var bend := 0.0:
	set(v): bend = v; _queue()
@export var stagger := 0.65
@export var rise_time := 2.4
@export var guards := true:
	set(v): guards = v; _queue()
@export var material: Material = preload("res://assets/shared/prefabs/events/materials/ev_stone_wet.tres"):
	set(v): material = v; _queue()
@export var rise_sound: AudioStream
@export var rumble_sound: AudioStream
@export var seed := 3:
	set(v): seed = v; _queue()

var _queued := false
var _stones: Array[Node3D] = []


func _ready() -> void:
	_rebuild()
	super._ready()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


## Stone centres at the water level (local), the same every build.
func _points() -> Array[Vector3]:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var span := start + (count - 1) * spacing
	var out: Array[Vector3] = []
	for i in count:
		var z := start + i * spacing
		var f := z / maxf(span, 0.01)
		out.append(Vector3(bend * f * f + rng.randf_range(-jitter, jitter), 0.0, -z))
	return out


func _rebuild() -> void:
	_queued = false
	FX.clear(self)
	_stones.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed * 7 + 1
	var runtime := not Engine.is_editor_hint()
	var span := start + (count - 1) * spacing
	var pts := _points()
	for i in count:
		var p := pts[i]
		var body := AnimatableBody3D.new()
		body.sync_to_physics = false
		body.set_meta("footstep", "stone")
		body.position = Vector3(p.x, top - (sunk if runtime else 0.0), p.z)
		body.rotation_degrees.y = rng.randf_range(-12.0, 12.0)
		FX.add(self, body, "_Stone%d" % i)
		var mi := MeshInstance3D.new()
		mi.mesh = M.stone(rng, stone_size.x * rng.randf_range(0.92, 1.06), stone_size.y * rng.randf_range(0.92, 1.06), depth, rng.randi_range(5, 8))
		mi.material_override = material
		body.add_child(mi)
		var cs := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = Vector3(_walk_w(), 0.6, spacing + 0.05)
		cs.shape = b
		cs.position = Vector3(0, -0.3, 0)
		cs.rotation_degrees.y = -body.rotation_degrees.y
		body.add_child(cs)
		if i == 0 or i == count - 1:
			# a ramp from the end stone's top to the shore's ground (up or down), so the step is walkable
			var nb := pts[1] if i == 0 else pts[count - 2]
			var out := (p - nb); out.y = 0.0; out = out.normalized() if out.length() > 0.01 else Vector3.BACK
			var a := p + out * (spacing * 0.5 - 0.15) + Vector3(0, top, 0)
			var bq := p + out * (spacing * 0.5 + 1.6)
			bq.y = top - 0.3
			if is_inside_tree():
				var fit := _ramp_end(p, out)
				if fit.size() == 2:
					a = fit[0]
					bq = fit[1]
				elif not is_nan(_ground_local(bq)):
					bq.y = clampf(_ground_local(bq), top - 0.9, top + 0.9)
			var r := CollisionShape3D.new()
			var rb := BoxShape3D.new()
			rb.size = Vector3(_walk_w(), 0.1, a.distance_to(bq) + 0.2)
			r.shape = rb
			var unyaw := Basis(Vector3.UP, deg_to_rad(-body.rotation_degrees.y))
			var bpos := Vector3(p.x, top, p.z)
			r.transform = Transform3D(unyaw * Basis.looking_at(bq - a, Vector3.UP), unyaw * ((a + bq) * 0.5 - Vector3(0, 0.05, 0) - bpos))
			body.add_child(r)
		var sp := FX.splash(stone_size.x)
		sp.position = Vector3(p.x, 0.02, p.z)
		FX.add(self, sp, "_Splash%d" % i)
		_stones.append(body)
	if guards:
		var g := StaticBody3D.new()
		FX.add(self, g, "_Guards")
		for side in [-1.0, 1.0]:
			# piecewise along the (possibly bent) line, between the first and the last stone
			var n := maxi(1, count - 1)
			for i in n:
				var p0 := pts[i]; var p1 := pts[mini(i + 1, count - 1)]
				var mid := (p0 + p1) * 0.5
				var dir := (p1 - p0); dir.y = 0
				var L := maxf(dir.length(), 0.1)
				var right := Vector3(-dir.z, 0, dir.x).normalized() if L > 0.01 else Vector3.RIGHT
				var cs := CollisionShape3D.new()
				var b := BoxShape3D.new()
				b.size = Vector3(0.1, 1.8, L + 0.1)
				cs.shape = b
				cs.position = mid + right * side * (_walk_w() * 0.5 + 0.05) + Vector3(0, top + 0.6, 0)
				cs.rotation.y = atan2(-dir.x, -dir.z)
				g.add_child(cs)
	var gap := WadeGap.new()
	gap.size = Vector3(stone_size.x + 0.6 + absf(bend), 6.0, span + 3.0)
	gap.position = Vector3(bend * 0.5, 0, -span * 0.5)
	FX.add(self, gap, "_Gap")


func _generated_steps() -> Array[SeqStep]:
	var out: Array[SeqStep] = []
	var rise := rise_sound if rise_sound else FX.stream("res://assets/shared/audio/sfx/ev_stone_rise.ogg")
	var rumble := rumble_sound if rumble_sound else FX.stream("res://assets/shared/audio/sfx/ev_rumble.ogg")
	if rumble: out.append(SeqStep.snd(0.0, NodePath(""), rumble, 0.0, 1.0, 25.0))
	# when the top breaks the surface, under the sine in-out easing
	var cross := 0.85
	var want := (sunk - top) / maxf(sunk, 0.01)
	for k in 40:
		var f := float(k) / 40.0
		if Tween.interpolate_value(0.0, 1.0, f, 1.0, Tween.TRANS_SINE, Tween.EASE_IN_OUT) >= want:
			cross = f; break
	for i in count:
		var t0 := 0.8 + i * stagger
		var sp := NodePath("_Stone%d" % i)
		out.append(SeqStep.tw(t0, sp, "position:y", top, rise_time, null, Tween.TRANS_SINE, Tween.EASE_IN_OUT))
		var tc := t0 + cross * rise_time
		out.append(SeqStep.put(tc, NodePath("_Splash%d" % i), "emitting", true))
		out.append(SeqStep.put(tc + 0.45, NodePath("_Splash%d" % i), "emitting", false))
		if rise: out.append(SeqStep.snd(tc - 0.2, sp, rise, -2.0, 0.92 + 0.04 * (i % 4), 8.0))
	out.append(SeqStep.put(0.8 + (count - 1) * stagger + rise_time, NodePath("_Gap"), "open", true))
	return out


## The walkable strip: wider than the stone by the player's radius each side, with the guards on its
## edges, so the capsule's centre stays over the stone and `wander walk`'s navmesh (agent radius 0.3,
## rounded up to two 0.25 m cells) keeps a lane down the middle.
func _walk_w() -> float:
	return stone_size.x + 0.6


func _ground_local(q: Vector3) -> float:
	var w := to_global(q)
	var g := FX.collision_ground_at(self, w.x, w.z)
	return NAN if is_nan(g) else to_local(Vector3(w.x, g, w.z)).y


## Where an end stone's ramp meets the shore: the shortest ramp, starting at the end stone's centre (or,
## for a bank that rises steeply right at the stone, half a stone or one stone further back, over the
## stones), that stays above the ground across its width past the stone's edge and is no steeper than
## 30 degrees. Returns [start, end] or [] (no Terrain, or no fit: a fixed 1.6 m ramp is used).
func _ramp_end(p: Vector3, out: Vector3) -> Array:
	var side := Vector3(-out.z, 0, out.x) * (_walk_w() * 0.5)
	for back in [0.0, spacing * 0.5, spacing]:
		var a: Vector3 = p - out * back
		var edge: float = spacing * 0.5 + back
		for k in range(int(ceilf((edge + 0.2) / 0.2)), 21 + int(back / 0.2)):
			var L := k * 0.2
			var e := a + out * L
			var ey := _ground_across(e, side)
			if is_nan(ey): return []
			ey = clampf(ey, top - 0.9, top + 0.9)
			if absf(ey - top) > L * tan(deg_to_rad(30.0)): continue
			var ok := true
			for i in range(1, 16):
				var d := L * i / 16.0
				if d < edge: continue
				var gq := _ground_across(a + out * d, side)
				if not is_nan(gq) and top + (ey - top) * i / 16.0 < gq:
					ok = false
					break
			if ok:
				return [Vector3(a.x, top, a.z), Vector3(e.x, ey, e.z)]
	return []


## The highest ground across the ramp's width at `q`, plus 4 cm: a ramp buried at its edges by a
## bank that slopes sideways is too narrow for the walk navmesh.
func _ground_across(q: Vector3, side: Vector3) -> float:
	var h := -INF
	for f in [-1.0, -0.5, 0.0, 0.5, 1.0]:
		var g := _ground_local(q + side * f)
		if is_nan(g): return NAN
		h = maxf(h, g)
	return h + 0.04
