@tool
class_name Room
extends Node3D
## A parametric room "brush": floor, walls, ceiling, openings, baseboards, door/window frames.
## Origin = centre of the interior floor. Interior is `size` (x = width, y = height, z = depth);
## walls/floor/ceiling are built OUTSIDE that box, `thickness` thick.
## Walls: "n" = -Z, "s" = +Z, "e" = +X, "w" = -X.
## openings: Array of Dictionary, each {"wall": "n", "at": 0.0, "w": 0.9, "h": 2.1, "sill": 0.0, "frame": true}
##   `at` = centre offset along the wall from the wall's midpoint (+X for n/s walls, +Z for e/w walls).
##   sill = 0 is a doorway (baseboard is cut); sill > 0 is a window.
## Adjacent rooms: leave a gap of exactly `thickness` between interiors, put the opening in one
## room's wall and list that wall in the other room's `skip_walls`.

@export var size := Vector3(4, 2.8, 5):
	set(v): size = v; _queue()
@export var thickness := 0.2:
	set(v): thickness = v; _queue()
@export var skip_walls := "":   ## e.g. "e" or "ns"
	set(v): skip_walls = v; _queue()
@export var has_floor := true:
	set(v): has_floor = v; _queue()
@export var has_ceiling := true:
	set(v): has_ceiling = v; _queue()
@export var openings: Array = []:
	set(v): openings = v; _queue()
@export var floor_material: Material:
	set(v): floor_material = v; _queue()
@export var wall_material: Material:
	set(v): wall_material = v; _queue()
@export var ceiling_material: Material:
	set(v): ceiling_material = v; _queue()
@export var trim_material: Material:   ## baseboards and frames; empty = no trim
	set(v): trim_material = v; _queue()
@export var baseboard_height := 0.1:
	set(v): baseboard_height = v; _queue()
@export var frame_width := 0.07:
	set(v): frame_width = v; _queue()
## Bevel the baseboards' top edge at 45°. The flat 18 mm top is lit by ceiling lights and renders
## thinner than a pixel at render scale 0.6, so it shows as a dashed white line; a bevel is several
## pixels tall from eye height and reads as a solid edge.
@export var baseboard_bevel := false:
	set(v): baseboard_bevel = v; _queue()
## Footstep surface for this room's floor: concrete, wood, carpet, tile, metal, gravel, grass.
@export var footstep := "concrete":
	set(v): footstep = v; set_meta("footstep", v)

var _queued := false
var _csg: CSGCombiner3D

func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _box(parent: Node, name_: String, pos: Vector3, sz: Vector3, mat: Material, op := CSGShape3D.OPERATION_UNION) -> CSGBox3D:
	var b := CSGBox3D.new()
	b.name = name_
	b.position = pos
	b.size = sz
	b.material = mat
	b.operation = op
	parent.add_child(b)
	return b

func _rebuild() -> void:
	_queued = false
	if _csg and is_instance_valid(_csg):
		_csg.free()
	_csg = CSGCombiner3D.new()
	_csg.name = "_Brushes"
	_csg.use_collision = true
	_csg.set_meta("footstep", footstep)
	add_child(_csg, false, Node.INTERNAL_MODE_FRONT)
	var t := thickness
	var hx := size.x / 2.0
	var hz := size.z / 2.0
	var H := size.y
	var outer := Vector2(size.x + 2 * t, size.z + 2 * t)
	# walls (unions), wall-local frame: axis along wall, normal pointing into room
	var walls := {
		"n": {"c": Vector3(0, H / 2, -hz - t / 2), "len": outer.x, "along": Vector3.RIGHT, "in": Vector3.BACK},
		"s": {"c": Vector3(0, H / 2, hz + t / 2), "len": outer.x, "along": Vector3.RIGHT, "in": Vector3.FORWARD},
		"e": {"c": Vector3(hx + t / 2, H / 2, 0), "len": size.z, "along": Vector3.BACK, "in": Vector3.LEFT},
		"w": {"c": Vector3(-hx - t / 2, H / 2, 0), "len": size.z, "along": Vector3.BACK, "in": Vector3.RIGHT},
	}
	for k in walls:
		if skip_walls.contains(k): continue
		var wd: Dictionary = walls[k]
		var along: Vector3 = wd["along"]
		# n/s walls run the full outer width to close the corners. Where the e/w wall is skipped the
		# neighbouring room's wall fills that corner, so stop 2 mm short of its face: a coplanar end
		# face z-fights when the two rooms use different wall materials.
		var wlen: float = wd["len"]
		var wc: Vector3 = wd["c"]
		if k == "n" or k == "s":
			var cut := t + 0.002
			if skip_walls.contains("e"): wlen -= cut; wc.x -= cut / 2.0
			if skip_walls.contains("w"): wlen -= cut; wc.x += cut / 2.0
		var sz: Vector3 = along.abs() * wlen + Vector3(0, H, 0) + (Vector3.ONE - along.abs() - Vector3.UP) * t
		_box(_csg, "Wall_" + k, wc, sz, wall_material)
	# openings (subtract)
	for i in openings.size():
		var o: Dictionary = openings[i]
		var k: String = o.get("wall", "n")
		if not walls.has(k): continue
		var wd: Dictionary = walls[k]
		var along: Vector3 = wd["along"]
		var w: float = o.get("w", 0.9); var h: float = o.get("h", 2.1); var sill: float = o.get("sill", 0.0)
		var c: Vector3 = wd["c"] + along * float(o.get("at", 0.0))
		c.y = sill + h / 2.0
		var sz: Vector3 = along.abs() * w + Vector3(0, h, 0) + (Vector3.ONE - along.abs() - Vector3.UP) * (t + 0.2)
		_box(_csg, "Opening_%d" % i, c, sz, wall_material, CSGShape3D.OPERATION_SUBTRACTION)
	# floor / ceiling after subtractions so they stay whole
	if has_floor:
		_box(_csg, "Floor", Vector3(0, -t / 2, 0), Vector3(outer.x, t, outer.y), floor_material)
	if has_ceiling:
		_box(_csg, "Ceiling", Vector3(0, H + t / 2, 0), Vector3(outer.x, t, outer.y), ceiling_material)
	if trim_material:
		_build_trim(walls)

func _build_trim(walls: Dictionary) -> void:
	var bt := 0.018  # baseboard depth
	var bevels: Array = []   # cut after every baseboard exists, so corners get both cuts (a mitre)
	for k in walls:
		if skip_walls.contains(k): continue
		var wd: Dictionary = walls[k]
		var along: Vector3 = wd["along"]
		var inward: Vector3 = wd["in"]
		var inner_len: float = size.x if (k == "n" or k == "s") else size.z
		# door intervals on this wall
		var gaps: Array = []
		for o in openings:
			if o.get("wall", "n") == k and float(o.get("sill", 0.0)) < 0.05:
				var a: float = o.get("at", 0.0); var w: float = o.get("w", 0.9)
				gaps.append(Vector2(a - w / 2 - frame_width, a + w / 2 + frame_width))
		gaps.sort_custom(func(p, q): return p.x < q.x)
		var segs: Array = []
		var cur := -inner_len / 2.0
		for g in gaps:
			if g.x > cur: segs.append(Vector2(cur, g.x))
			cur = maxf(cur, g.y)
		if cur < inner_len / 2.0: segs.append(Vector2(cur, inner_len / 2.0))
		var face: Vector3 = wd["c"] + inward * (thickness / 2.0)
		for s in segs:
			var mid: float = (s.x + s.y) / 2.0
			var pos: Vector3 = face + inward * (bt / 2.0) + along * mid
			pos.y = baseboard_height / 2.0
			var sz: Vector3 = along.abs() * (s.y - s.x) + Vector3(0, baseboard_height, 0) + (Vector3.ONE - along.abs() - Vector3.UP) * bt
			_box(_csg, "Baseboard_" + k, pos, sz, trim_material)
			if baseboard_bevel:
				# a square bar turned 45° about the wall axis, centred on the top front edge;
				# legs stop 2 mm short of the wall so the wall face is never cut
				var leg := bt - 0.002
				var sq := leg * sqrt(2.0)
				var cp: Vector3 = face + inward * bt + along * mid
				cp.y = baseboard_height
				bevels.append([cp, along.abs() * (s.y - s.x) + (Vector3.ONE - along.abs()) * sq, along.abs() * (PI / 4.0)])
	for b in bevels:
		var cut := _box(_csg, "BaseboardBevel", b[0], b[1], trim_material, CSGShape3D.OPERATION_SUBTRACTION)
		cut.rotation = b[2]
	# frames
	for o in openings:
		if not o.get("frame", true): continue
		var k: String = o.get("wall", "n")
		if not walls.has(k) or skip_walls.contains(k): continue
		var wd: Dictionary = walls[k]
		var along: Vector3 = wd["along"]
		var across: Vector3 = Vector3.ONE - along.abs() - Vector3.UP
		var w: float = o.get("w", 0.9); var h: float = o.get("h", 2.1); var sill: float = o.get("sill", 0.0)
		var fw := frame_width
		var depth := thickness + 0.04
		var c: Vector3 = wd["c"] + along * float(o.get("at", 0.0))
		# The casing sits on the wall around the opening and reaches `ln` into it, so the cut
		# faces of the wall (the reveal) are lined with trim instead of showing wall material.
		var ln := 0.012
		for side in [-1.0, 1.0]:
			var p: Vector3 = c + along * side * (w / 2 + fw / 2 - ln / 2)
			p.y = sill + h / 2 + fw / 2 - (fw / 2 if sill > 0.05 else 0.0)
			_box(_csg, "Jamb", p, along.abs() * (fw + ln) + Vector3(0, h + fw + (fw if sill > 0.05 else 0.0), 0) + across * depth, trim_material)
		var top: Vector3 = c; top.y = sill + h + fw / 2 - ln / 2
		_box(_csg, "Head", top, along.abs() * (w + 2 * fw) + Vector3(0, fw + ln, 0) + across * depth, trim_material)
		if sill > 0.05:
			var bot: Vector3 = c; bot.y = sill - fw / 2 + ln / 2
			_box(_csg, "Sill", bot, along.abs() * (w + 2 * fw) + Vector3(0, fw + ln, 0) + across * (depth + 0.06), trim_material)
