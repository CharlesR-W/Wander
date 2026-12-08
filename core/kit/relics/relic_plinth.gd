@tool
class_name RelicPlinth
extends Relic
## A statue's pedestal (docs/recipes/relics.md): stepped base, die, cornice and a top slab. `stumps` leaves
## the statue's broken ankles standing on top: it was toppled (lay the statue down nearby, as in
## rl_toppled_statue.tscn). Origin = the ground at the centre; it sinks `sink` m to sit on a slope.
##   size    the die (x, height, z); the base steps add 0.45 m per step round it
## Collision: one box (not walkable on top unless you add a ramp).

@export var stuff := "stone":
	set(v): stuff = v; _queue()
@export var size := Vector3(3.0, 3.0, 3.0):
	set(v): size = v; _queue()
@export_range(0, 4) var steps := 2:
	set(v): steps = v; _queue()
@export var stumps := true:
	set(v): stumps = v; _queue()
@export var sink := 0.6:
	set(v): sink = v; _queue()


func _build() -> void:
	var m := new_mesh()
	var d := new_mesh()
	var y := 0.0
	for i in steps:
		var e := (steps - i) * 0.9
		var y0 := -sink if i == 0 else y
		m.box("s", T(Vector3(0, (y0 + y + 0.4) * 0.5, 0)), Vector3(size.x + e, y + 0.4 - y0, size.z + e))
		y += 0.4
	if steps == 0:
		m.box("s", T(Vector3(0, -sink * 0.5, 0)), Vector3(size.x + 0.3, sink, size.z + 0.3))
	# die with a plinth band at its foot, a cornice at the top
	m.box("s", T(Vector3(0, y + 0.2, 0)), Vector3(size.x + 0.3, 0.4, size.z + 0.3))
	m.box("s", T(Vector3(0, y + size.y * 0.5, 0)), Vector3(size.x, size.y, size.z))
	d.box("s", T(Vector3(0, y + size.y - 0.35, 0)), Vector3(size.x + 0.25, 0.25, size.z + 0.25))
	m.box("s", T(Vector3(0, y + size.y + 0.2, 0)), Vector3(size.x + 0.6, 0.4, size.z + 0.6))
	var top := y + size.y + 0.4
	# a recessed panel on each face (where an inscription was)
	for f in 4:
		var ang := f * 90.0
		var half := (size.z if f % 2 == 0 else size.x) * 0.5
		var wid := (size.x if f % 2 == 0 else size.z) * 0.6
		d.box("s", T(Vector3.ZERO, Vector3(0, ang, 0)) * T(Vector3(0, y + size.y * 0.5, half + 0.04)), Vector3(wid, size.y * 0.5, 0.08))
	col_box(T(Vector3(0, (top - sink) * 0.5, 0)), Vector3(size.x + 0.6, top + sink, size.z + 0.6))
	if stumps:
		# the statue's own base slab, and two broken ankles, the breaks tilted
		m.box("s", T(Vector3(0, top + 0.2, 0), Vector3(0, 4, 0)), Vector3(size.x * 0.82, 0.4, size.z * 0.82))
		for sx in [-1.0, 1.0]:
			var c := Vector2(sx * size.x * 0.17, rng.randf_range(-0.15, 0.2) * size.z)
			var r := size.x * 0.1
			var bot := RelicMesh.ngon(r * 1.15, 7, rng.randf() * TAU)
			var tp := PackedVector2Array()
			for q in bot:
				tp.append(q * 0.85)
			var t := T(Vector3(c.x, top + 0.4, c.y), Vector3(rng.randf_range(-6, 6), 0, rng.randf_range(-8, 8)))
			var h := size.y * rng.randf_range(0.22, 0.4)
			m.loft("s", t, bot, tp, 0.0, h)
			# the break: a tilted cap a little smaller
			m.loft("s", t * T(Vector3(0, h, 0), Vector3(rng.randf_range(-18, 18), 0, rng.randf_range(-18, 18))), tp, RelicMesh.ngon(r * 0.5, 7), 0.0, r * 0.5)
	add_mesh(m, {"s": stuff})
	add_mesh(d, {"s": stuff}, null, "Detail", true)
