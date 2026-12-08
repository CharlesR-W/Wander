@tool
class_name RelicAvenue
extends Relic
## An avenue of obelisks or standing stones in pairs along a route (docs/recipes/relics.md): a
## processional way somebody laid out toward something. Origin anywhere; `points` (local, x/z used) is
## the route's centreline; a pair every `spacing` m, `half_width` m either side, each standing on the
## ground under it (the place's Terrain, else y 0). Items are numbered along the route, left then right
## (0 = first left, 1 = first right, 2 = second left...).
##   kind, item_stuff, height (+ `grow` m per pair: rising toward the end), the shared age/cover
##   toppled / leaning / stumps   item numbers in those states (a toppled one falls away from the route)
##   skip                          item numbers that are missing altogether (an empty socket only)
@export var points := PackedVector3Array([Vector3(0, 0, 0), Vector3(0, 0, -60)]):
	set(v): points = v; _queue()
@export_enum("obelisk", "monolith") var kind := 0:
	set(v): kind = v; _queue()
@export var item_stuff := "stone":
	set(v): item_stuff = v; _queue()
@export var spacing := 12.0:
	set(v): spacing = v; _queue()
@export var half_width := 6.0:
	set(v): half_width = v; _queue()
@export var height := 8.0:
	set(v): height = v; _queue()
@export var grow := 0.0:
	set(v): grow = v; _queue()
@export var toppled := PackedInt32Array():
	set(v): toppled = v; _queue()
@export var leaning := PackedInt32Array():
	set(v): leaning = v; _queue()
@export var stumps := PackedInt32Array():
	set(v): stumps = v; _queue()
@export var skip := PackedInt32Array():
	set(v): skip = v; _queue()


func _build() -> void:
	if points.size() < 2:
		return
	var total := 0.0
	for i in points.size() - 1:
		total += Vector2(points[i].x, points[i].z).distance_to(Vector2(points[i + 1].x, points[i + 1].z))
	var npairs := int(floor(total / spacing)) + 1
	var sock := new_mesh()
	for p in npairs:
		var s := minf(p * spacing, total)
		var at := _at(s)
		var pos: Vector2 = at[0]
		var dir: Vector2 = at[1]
		var left := Vector2(dir.y, -dir.x)     # with x east, z south: walking -Z, left is -X
		for side in 2:
			var idx := p * 2 + side
			var sg := -1.0 if side == 0 else 1.0
			var q := pos - left * sg * half_width
			var lp := Vector3(q.x, 0, q.y)
			lp.y = ground_at(lp)
			var yaw := rad_to_deg(atan2(-dir.x, -dir.y))
			if idx in skip:
				# the empty socket: a cut stone base flush with the ground
				sock.box("s", T(lp + Vector3(0, -0.15, 0), Vector3(0, yaw, 0)), Vector3(height / 10 * 2.0, 0.5, height / 10 * 2.0))
				continue
			var o := RelicObelisk.new()
			o.name = "Item%02d" % idx
			o.kind = kind
			o.stuff = item_stuff
			o.height = (height + grow * p) * rng.randf_range(0.94, 1.06) if kind == 1 else height + grow * p
			o.age = age
			o.cover = cover
			o.cover_amount = cover_amount
			o.collide = collide
			o.seed = seed * 101 + idx
			o.position = lp
			o.rotation_degrees.y = yaw + (rng.randf_range(-6, 6) if kind == 1 else 0.0)
			if idx in toppled:
				o.state = 2
				# fall outward, away from the route: the obelisk falls toward its local -Z
				o.rotation_degrees.y = yaw + (90.0 if side == 0 else -90.0) + rng.randf_range(-15, 15)
			elif idx in leaning:
				o.state = 1
				o.rotation_degrees.y = yaw + (90.0 if side == 0 else -90.0) + rng.randf_range(-25, 25)
				o.lean = rng.randf_range(6, 14)
			elif idx in stumps:
				o.state = 3
			add_node(o)
	add_mesh(sock, {"s": item_stuff})


func _at(s: float) -> Array:
	var acc := 0.0
	for i in points.size() - 1:
		var a := Vector2(points[i].x, points[i].z)
		var b := Vector2(points[i + 1].x, points[i + 1].z)
		var l := a.distance_to(b)
		if acc + l >= s or i == points.size() - 2:
			var t := clampf((s - acc) / maxf(l, 0.001), 0.0, 1.0)
			return [a.lerp(b, t), (b - a).normalized()]
		acc += l
	return [Vector2.ZERO, Vector2(0, -1)]
