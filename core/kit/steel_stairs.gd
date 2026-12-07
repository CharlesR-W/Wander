@tool
extends Node3D
## Open-riser steel stair: two white channel stringers, thin treads (grating, birch or steel),
## handrails. Same convention as `Stairs`: origin = centre of the bottom edge of the first step,
## climbs toward -Z; `rise` and `run` are totals; the last tread is flush with the landing at
## z = -run. Walking uses an invisible smooth ramp slab (you can walk under the high end), and the
## railings carry thin invisible walls. One mesh.
const SteelMesh = preload("res://core/kit/steel_mesh.gd")

@export var rise := 3.0:
	set(v): rise = v; _queue()
@export var run := 4.5:
	set(v): run = v; _queue()
@export var width := 1.0:              ## clear width between stringers
	set(v): width = v; _queue()
@export var step_height := 0.175:
	set(v): step_height = v; _queue()
@export var tread_thickness := 0.035:
	set(v): tread_thickness = v; _queue()
@export var nosing_overlap := 0.03:     ## open-riser treads overlap the one below
	set(v): nosing_overlap = v; _queue()
@export var stringer_depth := 0.25:
	set(v): stringer_depth = v; _queue()
@export var tread_material: Material:  ## steel_grating.tres / birch; empty = steel_material
	set(v): tread_material = v; _queue()
@export var steel_material: Material:  ## white_steel.tres
	set(v): steel_material = v; _queue()
@export var rail_left := true:
	set(v): rail_left = v; _queue()
@export var rail_right := true:
	set(v): rail_right = v; _queue()
@export var rail_height := 0.95:       ## above the nosing line
	set(v): rail_height = v; _queue()
@export var mid_rails := 1:
	set(v): mid_rails = v; _queue()
@export var balusters := false:
	set(v): balusters = v; _queue()
@export var footstep := "metal":
	set(v): footstep = v; _queue()
@export var cast_shadows := true:
	set(v): cast_shadows = v; _queue()

var _queued := false

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _rebuild() -> void:
	_queued = false
	SteelMesh.clear(self)
	var n := maxi(1, roundi(rise / step_height))
	var sh := rise / n
	var sd := run / n
	var hw := width / 2.0
	var m := SteelMesh.new()
	# treads (thin plates between the stringers, each with a white steel nosing bar)
	for i in n:
		var y := sh * (i + 1)
		var z0 := -sd * i + (nosing_overlap if i > 0 else 0.0)
		var z1 := -sd * (i + 1)
		var top := PackedVector3Array([Vector3(-hw, y, z0), Vector3(hw, y, z0), Vector3(hw, y, z1), Vector3(-hw, y, z1)])
		m.prism("tread", top, Vector3(0, -tread_thickness, 0), Vector3.RIGHT)
		m.box("steel", Vector3(0, y - tread_thickness - 0.015, z0 - 0.02), Vector3(width, 0.03, 0.04))
	# stringers: channel web + outward flanges, pentagon cut flush with floor and landing
	var k := sh / sd
	var off := 0.04                                 # stringer top edge above the nosing line
	var Dv := stringer_depth * sqrt(1.0 + k * k)    # vertical depth of the sloped band
	var T0 := sh + off                             # top edge height at z = 0
	var zA := T0 / k                               # top edge meets the floor (in front)
	var zB := (T0 - Dv) / k                         # bottom edge meets the floor
	var zT := -(rise - T0) / k                      # top edge reaches landing height
	var yBr := T0 + run * k - Dv                    # bottom edge at z = -run
	var prof := [Vector2(zA, 0), Vector2(zT, rise), Vector2(-run, rise), Vector2(-run, yBr), Vector2(zB, 0)]
	if zB > zA: prof = [Vector2(zA, 0), Vector2(zT, rise), Vector2(-run, rise), Vector2(-run, yBr)]
	for sx in [-1.0, 1.0]:
		var x0: float = sx * hw
		var pts := PackedVector3Array()
		for p in prof: pts.append(Vector3(x0, p.y, p.x))
		m.prism("steel", pts, Vector3(sx * 0.012, 0, 0), Vector3(0, k, -1).normalized())
		# flanges along the sloped top and bottom edges
		var fx: float = sx * (hw + 0.012 + 0.03)
		m.beam("steel", Vector3(fx, -0.006 + 0.0, zA - 0.0), Vector3(fx, rise - 0.006, zT), 0.06, 0.012, Vector3(0, 1, k).normalized())
		m.beam("steel", Vector3(fx, 0.006, zB), Vector3(fx, yBr + 0.006, -run), 0.06, 0.012, Vector3(0, 1, k).normalized())
	# handrails along the nosing line, continuing level to the landing edge
	for sx in [-1.0, 1.0]:
		if (sx < 0 and not rail_left) or (sx > 0 and not rail_right): continue
		var x: float = sx * (hw + 0.045)
		var pts := PackedVector3Array([Vector3(x, sh + off, 0.02), Vector3(x, rise + off, -sd * (n - 1))])
		if run - sd * (n - 1) > 0.05: pts.append(Vector3(x, rise + off, -run + 0.03))
		m.railing(pts, {"height": rail_height, "mid_rails": mid_rails, "balusters": balusters,
			"toe_board": false, "post_spacing": 1.3, "wall_lo": -0.45})
	m.commit(self, {"steel": steel_material, "tread": tread_material}, cast_shadows, steel_material)
	m.commit_collision(self)
	# walking ramp: a sloped slab just under the nosing line, then level at the top
	var body := StaticBody3D.new()
	body.name = "_Ramp"
	body.set_meta("footstep", footstep)
	var shape := CollisionShape3D.new()
	var poly := ConvexPolygonShape3D.new()
	var w := hw
	var th := 0.3
	# ramp runs 3 cm under the nosings, so no tread pokes up through it (navmesh sees one slope)
	var z_foot := sd * (sh - 0.03) / sh
	var z_land := -sd * (n - 1) - sd * 0.03 / sh
	var top_pts := [Vector3(0, 0, z_foot), Vector3(0, rise, z_land), Vector3(0, rise, -run)]
	var pp := PackedVector3Array()
	for p in top_pts:
		for sx in [-w, w]:
			pp.append(Vector3(sx, p.y, p.z)); pp.append(Vector3(sx, p.y - th, p.z))
	poly.points = pp
	shape.shape = poly
	body.add_child(shape)
	add_child(body, false, Node.INTERNAL_MODE_FRONT)
