@tool
class_name RelicRing
extends Relic
## A huge stone ring standing on edge, half sunk in the ground (docs/recipes/relics.md; caldera concept:
## "huge stone rings half buried in the plain"). Built of `blocks` dressed voussoirs with hairline joints,
## so it reads as made, not grown. Origin = the ground under the ring's centre; the ring stands in the
## XY plane (you look through it along Z).
##   radius    to the ring's centreline (m). 6-14 m reads from 300 m.
##   width     radial thickness; `depth` thickness along Z.
##   sink      fraction of the diameter below ground (0 stands on its rim, 0.35 typical, 0.5 = half).
##   tilt      degrees the ring leans over sideways (about Z); `turn` (about Y) is just the node's yaw.
##   missing   blocks fallen out of the crown, lying at the foot (state "broken"); 0 = whole.
##   inlay     a metal band set into both faces (`trim` stuff) - a ring that was an instrument.
## Collision: a box per block above ground (walk under and through it).

@export var stuff := "stone":
	set(v): stuff = v; _queue()
@export var trim := "bronze":
	set(v): trim = v; _queue()
@export var radius := 9.0:
	set(v): radius = v; _queue()
@export var width := 1.8:
	set(v): width = v; _queue()
@export var depth := 1.6:
	set(v): depth = v; _queue()
@export_range(0.0, 0.7) var sink := 0.3:
	set(v): sink = v; _queue()
@export_range(-40.0, 40.0) var tilt := 0.0:
	set(v): tilt = v; _queue()
@export var blocks := 18:
	set(v): blocks = v; _queue()
@export var missing := 0:
	set(v): missing = v; _queue()
@export var inlay := false:
	set(v): inlay = v; _queue()


func _build() -> void:
	var m := new_mesh()
	var d := new_mesh()
	var R := radius
	var cy := R * (1.0 - 2.0 * sink)
	var frame := T(Vector3(0, cy, 0), Vector3(0, 0, tilt)) * T(Vector3.ZERO, Vector3(90, 0, 0))
	# chamfered section in (radial, along-axis)
	var w := width / 2
	var h := depth / 2
	var c := minf(w, h) * 0.18
	var sec := PackedVector2Array([Vector2(-w, -h + c), Vector2(-w + c, -h), Vector2(w - c, -h), Vector2(w, -h + c),
		Vector2(w, h - c), Vector2(w - c, h), Vector2(-w + c, h), Vector2(-w, h - c)])
	var n := maxi(blocks, 6)
	var step := 360.0 / n
	var gap := clampf(0.04 / R * 57.3, 0.05, 0.4)     # ~4 cm joint
	# the crown is at local angle -90 (ring local +X = world +X; ring local Z = world -Y after the X turn)
	var crown := -90.0
	var miss := {}
	for i in missing:
		var k := int(round((crown + (i - (missing - 1) * 0.5) * step) / step)) % n
		miss[(k + n) % n] = true
	for i in n:
		var a0 := i * step
		var a1 := a0 + step
		var mid := deg_to_rad((a0 + a1) / 2)
		# skip blocks wholly underground (the block's top below -0.5 m)
		var p_local := Vector3(cos(mid) * R, 0, sin(mid) * R)
		var p := frame * p_local
		if p.y + w < -0.5:
			continue
		if miss.has(i):
			continue
		var jr := rng.randf_range(-0.03, 0.03) * width
		m.ring("s", frame, R + jr, sec, 6, a0 + gap, a1 - gap)
		# collider: a box along the chord
		if p.y + w > 0.2:
			var tang := (frame.basis * Vector3(-sin(mid), 0, cos(mid))).normalized()
			var rad := (frame.basis * Vector3(cos(mid), 0, sin(mid))).normalized()
			var ax := tang.cross(rad).normalized()
			var b := Basis(tang, rad, ax)
			col_box(Transform3D(b.orthonormalized(), p), Vector3(2 * R * sin(deg_to_rad(step / 2)), width * 0.9, depth * 0.9))
	if inlay:
		for fz in [-1.0, 1.0]:
			var f2 := frame * T(Vector3(0, fz * (h + 0.01), 0))
			var isec := PackedVector2Array([Vector2(-0.12, -0.04), Vector2(0.12, -0.04), Vector2(0.12, 0.04), Vector2(-0.12, 0.04)])
			for i in n:
				if miss.has(i):
					continue
				var a0 := i * step
				var mid := deg_to_rad(a0 + step / 2)
				if (frame * Vector3(cos(mid) * R, 0, sin(mid) * R)).y < -0.3:
					continue
				d.ring("t", f2, R, isec, 4, a0 + gap * 2, a0 + step - gap * 2)
	# fallen blocks at the foot of the gap
	for i in missing:
		var side := -1.0 if i % 2 == 0 else 1.0
		var fx := side * rng.randf_range(R * 0.15, R * 0.6)
		var fz := rng.randf_range(-depth * 2.5, depth * 2.5) + (depth * 1.5 if i % 3 == 0 else 0.0)
		var lie := T(Vector3(fx, h * 0.5, fz), Vector3(rng.randf_range(-8, 8), rng.randf_range(0, 180), rng.randf_range(-12, 12)))
		m.ring("s", lie * T(Vector3(-R, 0, 0)), R, sec, 6, -step / 2 + gap, step / 2 - gap)
		col_box(lie, Vector3(width, depth, step / 57.3 * R * 0.9))
	add_mesh(m, {"s": stuff})
	add_mesh(d, {"t": trim}, null, "Detail", true)
