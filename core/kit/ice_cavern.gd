@tool
class_name IceCavern
extends Node3D
## Multi-chamber glacial ice cave: chambers, swept passages (slots, squeezes, ramps, fissures), ice
## that stands in the voids (pillars, fallen blocks, shelves/ramps), flat faces for airlock bulkheads,
## all in one implicit field meshed with surface nets. Same look as IceCave (large smooth swells,
## scalloped dishes, vertical grain, soft facets, cavity-baked blue recesses). Built at load from its
## parameters; nothing generated is saved in the .tscn. All coordinates are local to this node.
##
## FIELD. Signed distance, negative = air. Voids (chambers, passages) are smooth-unioned with radius
## `blend`; solids are then smooth-subtracted (same radius). Blending is normal-aware: two surfaces
## facing the same way (two coplanar floors, collinear walls) join with a hard min, so a passage whose
## floor meets a chamber floor at the same height leaves no dip. The base field is then displaced by
## orientation: upward faces get only `floor_relief` (exactly 0 within `flat_spots`, so floors stay on
## their planes there), walls get `relief` (+ `vertical_grain`, scallops, jitter), downward faces get
## `ceiling_relief`, each times the local `relief` multiplier of the nearest primitive. Portals, `clear`
## and passage cores are applied after displacement, so they stay crisp.
##
## chambers: [{"center": Vector3, "size": Vector3, "squareness": 4.0, "relief": 1.0,
##   "floor_relief": -1, "rot": 0.0}]
##   Floor = the plane y = center.y (walkable); footprint half-extents size.x/2, size.z/2 (before
##   rotation "rot", degrees about Y); crown at center.y + size.y. Superellipsoid dome over the flat
##   floor (squareness 2 round .. 8 boxy). Walls meet the floor in a fillet of radius ~1.5 * `berm`.
##   Walls bulge in up to ~1.85 * relief * mult + 0.45 * scallop_depth (about 2.5 m at defaults), so
##   keep chambers wider than ~8 m. relief = wall/ceiling relief multiplier; floor_relief -1 = default.
## passages: [{"points": [Vector3, ...], "w": 3.0, "h": 4.0, "squareness": 3.0, "relief": 0.4,
##   "floor_relief": -1}]
##   Swept void; each point is a FLOOR point and the floor is straight between points (exact ramps).
##   Cross-section w wide, h tall above the floor (superellipse), ends rounded in plan. Slot: w 2.6,
##   h 12. Squeeze: w 3.2, h 2.4. Fissure: floor far below, h tall enough to break into the chamber
##   floor above. Walkability guarantee: a core min(0.3 w, w/2 - 0.3) (>= 0.45) m either side of the
##   centre line, from the floor to min(h - 0.15, 2.3) m above it, is always air after displacement
##   (so h >= 2.4 keeps >= 2.25 m headroom on the centre line). Passage ends should sit inside the
##   chamber they join, with the end point's y on that chamber's floor.
## solids: ice standing in the voids, subtracted from the air and displaced too. Optional "relief"
##   (multiplier; defaults pillar 0.35, blob 0.6, sharp blob 0.3, shelf 0.35):
##   {"kind": "pillar", "base": Vector3, "top": float, "r": 0.9, "flare": 1.2} floor-to-ceiling
##     hourglass column (radius r at the waist, r + flare at both ends), from base.y - 1 to top + 1.
##   {"kind": "blob", "center": Vector3, "size": Vector3, "rot": Vector3(deg), "sharp": false}
##     ellipsoid lump; sharp = rounded box (fallen slab).
##   {"kind": "shelf", "points": [Vector3, ...], "w": 4.0, "bottom": float} ledge/ramp whose flat
##     walkable top follows the points (y exact, linear between them), w wide, sides down to bottom.
## portals: [{"pos": Vector3, "normal": Vector3, "w": 2.0, "h": 2.8, "margin": 0.8, "air": 2.5}]
##   pos = bottom centre of the doorway in the wall plane; normal = horizontal unit vector from the
##   wall into the cave. Guarantees: the ice is the exact plane through pos over the plate rectangle
##   (below), with solid ice behind the plane over the plate grown by 0.5 m (fading out 1.5 m further),
##   so nothing shows through round the plate; air in front over the whole plate rectangle, `air` m
##   deep (then fading over 1.5 m); the doorway hole (w x h) runs from 1 m behind the plane to `air`
##   in front; outside the plate the ice blends back to natural ice that only comes FORWARD of the
##   plane. Put pos within ~`air` of the natural wall.
##   BULKHEAD PLATE: width w + 2 * margin, height h + margin, its bottom edge at pos.y (the sill), in
##   the plane, i.e. a box of size (w + 2*margin, h + margin, thickness) centred at
##   pos + Vector3.UP * (h + margin) / 2, facing `normal`. Sill above the floor = a door high in a wall
##   (below the sill the ice is flat in the plane or comes forward of it); a floor-level portal gets an
##   automatic flat spot in front.
## clear: [AABB] guaranteed air after displacement (smooth union, radius `clear_blend`). A box that
##   rests on a walkable floor dips it by up to clear_blend / 4 near the box: start it >= clear_blend
##   above the floor, or use it for headroom/catwalks/ladders.
## flat_spots: [Vector3(x, z, radius)] floor undulation 0 within radius, blended over 2 m.
## dark_below: vertex COLOR.g = 1 at and above this y, fading to 0.05 at dark_below - 12 (fissures
##   fading to black). ice.gdshader uses COLOR.g only when its `depth_fade` > 0 (0 by default, and in
##   ice_white/cv_ice_wall), so set depth_fade = 1 on the material for the fade to show.
## Vertex colours: COLOR.r < 1 blue recess core (`recess_blue`), COLOR.g depth, COLOR.b baked cavity.
## Faces whose smoothed normal.y > floor_normal_y use floor_material, the rest wall_material. One
## MeshInstance3D + trimesh StaticBody3D per `chunk` x `chunk` m tile (x, z) per material.
## Generated meshes are cached in user://ice_cavern_cache/<md5 of every export + this script>.bin; any
## change regenerates (print reports time and triangles). air_at(p) is a debug query of the field.

@export var cell := 0.8:
	set(v): cell = maxf(v, 0.2); _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export_group("Look")
## Large-scale bulges and recesses of the walls (m); ceiling the same for hanging lobes.
@export var relief := 1.2:
	set(v): relief = v; _queue()
@export var ceiling_relief := 1.6:
	set(v): ceiling_relief = v; _queue()
@export_range(0.0, 0.9) var vertical_grain := 0.55:
	set(v): vertical_grain = v; _queue()
@export var scallop_size := 5.0:
	set(v): scallop_size = v; _queue()
@export var scallop_depth := 0.5:
	set(v): scallop_depth = v; _queue()
@export var jitter := 0.05:
	set(v): jitter = v; _queue()
@export_range(0.0, 1.0) var recess_blue := 0.5:
	set(v): recess_blue = v; _queue()
@export var cavity := 2.5:
	set(v): cavity = v; _queue()
@export_range(0.0, 1.0) var softness := 0.9:
	set(v): softness = v; _queue()
## Floor undulation (m) of walkable floors; berm = floor/wall fillet radius; blend = smooth union.
@export var floor_relief := 0.15:
	set(v): floor_relief = v; _queue()
@export var berm := 1.0:
	set(v): berm = v; _queue()
@export var blend := 2.0:
	set(v): blend = v; _queue()
@export var clear_blend := 0.5:
	set(v): clear_blend = v; _queue()
@export_group("Shape")
@export var chambers: Array = []:
	set(v): chambers = v; _queue()
@export var passages: Array = []:
	set(v): passages = v; _queue()
@export var solids: Array = []:
	set(v): solids = v; _queue()
@export var portals: Array = []:
	set(v): portals = v; _queue()
@export var clear: Array = []:
	set(v): clear = v; _queue()
@export var flat_spots: Array = []:
	set(v): flat_spots = v; _queue()
@export var dark_below := -1000.0:
	set(v): dark_below = v; _queue()
@export_group("Output")
@export var wall_material: Material:
	set(v): wall_material = v; _queue()
@export var floor_material: Material:
	set(v): floor_material = v; _queue()
@export var floor_normal_y := 0.6:
	set(v): floor_normal_y = v; _queue()
@export var chunk := 24.0:
	set(v): chunk = maxf(v, 4.0); _queue()
@export var cast_shadows := false:
	set(v): cast_shadows = v; _queue()
@export_flags_3d_render var visual_layers := 1:
	set(v): visual_layers = v; _queue()
@export var footstep := "snow":
	set(v): footstep = v; set_meta("footstep", v)
## Faces whose centroid lies in any of these boxes are dropped (render and collision): e.g. the end
## face of a portal's doorway hole showing inside a CSG airlock behind the plane.
@export var exclude: Array = []:
	set(v): exclude = v; _queue()
## Taubin smoothing passes over the mesh (removes cell-size facets; planes stay planar).
@export_range(0, 8) var smooth := 2:
	set(v): smooth = v; _queue()
## Disconnected surface pieces smaller than this (m, bounding-box diagonal) are dropped: air bubbles
## inside the ice and crumbs of ice floating in the air that strong displacement can leave.
@export var min_piece := 8.0:
	set(v): min_piece = v; _queue()
@export var use_cache := true

const CACHE_DIR := "user://ice_cavern_cache"
enum { K_CHAMBER, K_SEG, K_PILLAR, K_BLOB, K_SHELF }
const TAU_W := 1.0   # owner weighting length for per-primitive relief
const GAP_KEEP := 0.6   # walls never bulge to within this of the middle of a gap (keeps slots open)

class Prim:
	var kind := 0
	var box := AABB()
	var c := Vector3.ZERO          # centre / segment start / pillar base
	var basis := Basis()
	var inv := Basis()
	var a := 1.0; var b := 1.0; var cz := 1.0; var p := 4.0
	var dx := 0.0; var dy := 0.0; var dz := 0.0; var inv_l2 := 0.0; var cos_t := 1.0
	var gfloor := Vector3.DOWN
	var rb := 1.0                  # floor fillet radius
	var r := 0.0; var flare := 0.0; var top := 0.0; var bottom := 0.0
	var sharp := false
	var mult := 1.0
	var fr := 0.0
	var cw := 0.0; var ch := 0.0   # passage walk core

class Portal:
	var pos := Vector3.ZERO
	var n := Vector3.FORWARD
	var u := Vector3.RIGHT
	var hw := 1.0; var h := 2.8; var pw := 1.8; var ph := 3.6; var air := 2.5

var last_stats := ""
var _queued := false
var _voids: Array = []
var _solids: Array = []
var _cores: Array = []
var _portals: Array = []
var _spots: Array = []
var _relief := FastNoiseLite.new()
var _crumple := FastNoiseLite.new()
var _floor := FastNoiseLite.new()
var _scallop := FastNoiseLite.new()
# grid
var _o := Vector3.ZERO
var _nx := 0; var _ny := 0; var _nz := 0
var _F := PackedFloat32Array()
var _G := PackedVector3Array()
var _WS := PackedFloat32Array()
var _MS := PackedFloat32Array()
var _FS := PackedFloat32Array()
var _far := 6.0

func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

## Debug: true where the finished field is air (evaluated directly, not from the mesh).
func air_at(p: Vector3) -> bool:
	if _voids.is_empty() and not chambers.is_empty(): _parse()
	return _field_at(p) < 0.0

# --- setup ---------------------------------------------------------------------------------
func _setup_noise() -> void:
	_relief.seed = seed; _relief.frequency = 1.0 / 9.0; _relief.fractal_octaves = 3
	_relief.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_crumple.seed = seed + 101; _crumple.frequency = 0.55; _crumple.fractal_octaves = 1
	_floor.seed = seed + 202; _floor.frequency = 1.0 / 10.0; _floor.fractal_octaves = 2
	_scallop.seed = seed + 303; _scallop.noise_type = FastNoiseLite.TYPE_CELLULAR
	_scallop.frequency = 1.0 / maxf(scallop_size, 0.5); _scallop.fractal_type = FastNoiseLite.FRACTAL_NONE
	_scallop.cellular_return_type = FastNoiseLite.RETURN_DISTANCE2_SUB
	_scallop.cellular_distance_function = FastNoiseLite.DISTANCE_EUCLIDEAN

func _fr(d: Dictionary) -> float:
	var v: float = d.get("floor_relief", -1.0)
	return floor_relief if v < 0.0 else v

func _seg(kind: int, a: Vector3, b: Vector3, w: float, h: float) -> Prim:
	var pr := Prim.new()
	pr.kind = kind
	pr.c = a
	pr.dx = b.x - a.x; pr.dy = b.y - a.y; pr.dz = b.z - a.z
	var hl := sqrt(pr.dx * pr.dx + pr.dz * pr.dz)
	pr.inv_l2 = 1.0 / (hl * hl) if hl > 1e-4 else 0.0
	var s := pr.dy / hl if hl > 1e-4 else 0.0
	pr.cos_t = 1.0 / sqrt(1.0 + s * s)
	var dir := Vector2(pr.dx, pr.dz) / hl if hl > 1e-4 else Vector2.ZERO
	pr.gfloor = -Vector3(-s * dir.x, 1.0, -s * dir.y).normalized()
	pr.a = w / 2.0; pr.b = h
	pr.box = AABB(a, Vector3.ZERO).expand(b)
	return pr

func _parse() -> void:
	_setup_noise()
	_voids.clear(); _solids.clear(); _cores.clear(); _portals.clear(); _spots.clear()
	for d in chambers:
		var pr := Prim.new()
		pr.kind = K_CHAMBER
		pr.c = d.get("center", Vector3.ZERO)
		var sz: Vector3 = d.get("size", Vector3(20, 10, 20))
		pr.a = sz.x / 2.0; pr.b = sz.y; pr.cz = sz.z / 2.0
		pr.p = d.get("squareness", 4.0)
		pr.basis = Basis(Vector3.UP, deg_to_rad(float(d.get("rot", 0.0))))
		pr.inv = pr.basis.transposed()
		pr.mult = d.get("relief", 1.0)
		pr.fr = _fr(d)
		pr.rb = minf(berm * 1.5, 0.4 * minf(pr.a, minf(pr.b, pr.cz)))
		var ext := Vector3(pr.a, 0, pr.cz)
		var rad := ext.length() if absf(float(d.get("rot", 0.0))) > 0.01 else 0.0
		var lo := Vector3(-pr.a, 0, -pr.cz) if rad == 0.0 else Vector3(-rad, 0, -rad)
		pr.box = AABB(pr.c + lo, Vector3(-lo.x * 2.0, pr.b, -lo.z * 2.0))
		_voids.append(pr)
	for d in passages:
		var pts: Array = d.get("points", [])
		var w: float = d.get("w", 3.0); var h: float = d.get("h", 4.0)
		for i in pts.size() - 1:
			var pr := _seg(K_SEG, pts[i], pts[i + 1], w, h)
			pr.p = d.get("squareness", 3.0)
			pr.mult = d.get("relief", 0.4)
			pr.fr = _fr(d)
			pr.rb = minf(berm * 1.5, 0.3 * w)
			pr.box = pr.box.grow(w / 2.0)
			pr.box.size.y += h
			pr.cw = maxf(0.45, minf(0.3 * w, w / 2.0 - 0.3))
			pr.ch = minf(h - 0.15, 2.3)
			_voids.append(pr)
			_cores.append(pr)
	for d in solids:
		var kind: String = d.get("kind", "blob")
		match kind:
			"pillar":
				var pr := Prim.new()
				pr.kind = K_PILLAR
				pr.c = d.get("base", Vector3.ZERO)
				pr.top = d.get("top", pr.c.y + 8.0)
				pr.r = d.get("r", 0.9); pr.flare = d.get("flare", 1.2)
				pr.mult = d.get("relief", 0.35)
				pr.fr = floor_relief
				var rr := pr.r + pr.flare
				pr.box = AABB(pr.c + Vector3(-rr, -1.0, -rr), Vector3(2 * rr, pr.top - pr.c.y + 2.0, 2 * rr))
				_solids.append(pr)
			"shelf":
				var pts: Array = d.get("points", [])
				var w: float = d.get("w", 4.0)
				var bottom: float = d.get("bottom", 0.0)
				for i in pts.size() - 1:
					var pr := _seg(K_SHELF, pts[i], pts[i + 1], w, 0.0)
					pr.bottom = bottom
					pr.mult = d.get("relief", 0.35)
					pr.fr = _fr(d)
					pr.box = pr.box.grow(w / 2.0).merge(AABB(Vector3(pr.c.x, bottom, pr.c.z), Vector3.ZERO))
					_solids.append(pr)
			_:
				var pr := Prim.new()
				pr.kind = K_BLOB
				pr.c = d.get("center", Vector3.ZERO)
				var sz: Vector3 = d.get("size", Vector3(3, 2, 3))
				pr.a = sz.x / 2.0; pr.b = sz.y / 2.0; pr.cz = sz.z / 2.0
				var rot: Vector3 = d.get("rot", Vector3.ZERO)
				pr.basis = Basis.from_euler(rot * PI / 180.0)
				pr.inv = pr.basis.transposed()
				pr.sharp = d.get("sharp", false)
				pr.r = 0.25 * minf(pr.a, minf(pr.b, pr.cz))
				pr.mult = d.get("relief", 0.3 if pr.sharp else 0.6)
				pr.fr = floor_relief
				var m := maxf(pr.a, maxf(pr.b, pr.cz))
				pr.box = AABB(pr.c - Vector3(m, m, m), Vector3(2 * m, 2 * m, 2 * m))
				_solids.append(pr)
	for s in flat_spots:
		_spots.append(s)
	for d in portals:
		var po := Portal.new()
		po.pos = d.get("pos", Vector3.ZERO)
		var n: Vector3 = d.get("normal", Vector3.FORWARD)
		n.y = 0.0
		po.n = n.normalized()
		po.u = Vector3(po.n.z, 0.0, -po.n.x)
		var w: float = d.get("w", 2.0); var m: float = d.get("margin", 0.8)
		po.hw = w / 2.0; po.h = d.get("h", 2.8); po.air = d.get("air", 2.5)
		po.pw = w / 2.0 + m; po.ph = po.h + m
		_portals.append(po)
		var f := po.pos + po.n * minf(po.air, 2.5) * 0.6
		_spots.append(Vector3(f.x, f.z, po.pw + 0.5))

# --- primitives: Vector4(term, gradient) in "negative = air" convention ----------------------
func _eval(pr: Prim, p: Vector3) -> Vector4:
	match pr.kind:
		K_CHAMBER: return _chamber(pr, p)
		K_SEG: return _passage(pr, p)
		K_PILLAR: return _pillar(pr, p)
		K_BLOB: return _blob(pr, p)
		_: return _shelf(pr, p)

## Round intersection of two "air" terms (floor fillet), with a blended gradient.
static func _round_max(da: float, ga: Vector3, db: float, gb: Vector3, r: float) -> Vector4:
	var ua := da + r; var ub := db + r
	if ua > 0.0 and ub > 0.0:
		var res := minf(-r, maxf(da, db)) + sqrt(ua * ua + ub * ub)
		var g := (ga * ua + gb * ub).normalized()
		return Vector4(res, g.x, g.y, g.z)
	if da >= db: return Vector4(da, ga.x, ga.y, ga.z)
	return Vector4(db, gb.x, gb.y, gb.z)

## Superellipse distance estimate (F - 1) / |grad F| in up to 3 axes (z half-extent 0 = 2D).
static func _se3(x: float, y: float, z: float, a: float, b: float, c: float, pw: float) -> Vector4:
	var u := absf(x) / a; var v := maxf(y, 0.0) / b; var w := absf(z) / c if c > 0.0 else 0.0
	var up := pow(u, pw); var vp := pow(v, pw); var wp := pow(w, pw) if c > 0.0 else 0.0
	var s := up + vp + wp
	if s < 1e-9:
		return Vector4(-minf(a, b), 0.0, 1.0, 0.0)
	var f := pow(s, 1.0 / pw)
	var k := f / s
	var gx := (up / u if u > 1e-6 else 0.0) * k / a * signf(x)
	var gy := (vp / v if v > 1e-6 else 0.0) * k / b
	var gz := (wp / w if w > 1e-6 else 0.0) * k / c * signf(z) if c > 0.0 else 0.0
	var gl := maxf(sqrt(gx * gx + gy * gy + gz * gz), 1e-6)
	return Vector4((f - 1.0) / gl, gx / gl, gy / gl, gz / gl)

## Inside the shape, (F - 1) / |grad F| overestimates depth badly for elongated sections (a tall
## slot read as 3.5 m deep at 0.25 m from its wall), so bound it by the distance to the enclosing box
## (the superellipse lies inside it, so that distance is an upper bound of the true depth).
static func _inside_bound(se: Vector4, q: Vector3, a: float, b: float, c: float) -> Vector4:
	if se.x >= 0.0: return se
	var bxx := absf(q.x) - a
	var byy := q.y - b
	var bzz := absf(q.z) - c if c > 0.0 else -1e9
	var m := maxf(bxx, maxf(byy, bzz))
	if m <= se.x: return se
	if m == bxx: return Vector4(m, signf(q.x) if q.x != 0.0 else 1.0, 0.0, 0.0)
	if m == byy: return Vector4(m, 0.0, 1.0, 0.0)
	return Vector4(m, 0.0, 0.0, signf(q.z) if q.z != 0.0 else 1.0)

func _chamber(pr: Prim, p: Vector3) -> Vector4:
	var q := pr.inv * (p - pr.c)
	var se := _inside_bound(_se3(q.x, q.y, q.z, pr.a, pr.b, pr.cz, pr.p), q, pr.a, pr.b, pr.cz)
	var r := _round_max(se.x, Vector3(se.y, se.z, se.w), -q.y, Vector3.DOWN, pr.rb)
	var g := pr.basis * Vector3(r.y, r.z, r.w)
	return Vector4(r.x, g.x, g.y, g.z)

func _passage(pr: Prim, p: Vector3) -> Vector4:
	var ax := p.x - pr.c.x; var az := p.z - pr.c.z
	var t := clampf((ax * pr.dx + az * pr.dz) * pr.inv_l2, 0.0, 1.0)
	var lx := ax - pr.dx * t; var lz := az - pr.dz * t
	var l := sqrt(lx * lx + lz * lz)
	var hy := p.y - (pr.c.y + pr.dy * t)
	var se := _inside_bound(_se3(l, hy, 0.0, pr.a, pr.b, 0.0, pr.p), Vector3(l, hy, 0.0), pr.a, pr.b, 0.0)
	var lat := Vector3(lx / l, 0.0, lz / l) if l > 1e-5 else Vector3.ZERO
	var gs := lat * se.y + Vector3(0.0, se.z, 0.0)
	return _round_max(se.x, gs.normalized() if gs.length_squared() > 1e-10 else Vector3.UP, -hy * pr.cos_t, pr.gfloor, pr.rb)

func _pillar(pr: Prim, p: Vector3) -> Vector4:
	var lx := p.x - pr.c.x; var lz := p.z - pr.c.z
	var l := sqrt(lx * lx + lz * lz)
	var hh := maxf(pr.top - pr.c.y, 0.5)
	var tt := clampf((p.y - pr.c.y) / hh, 0.0, 1.0)
	var m := 2.0 * tt - 1.0
	var rr := pr.r + pr.flare * m * m
	if l > 1e-4:   # vertical flutes, slightly twisting (integer count keeps them continuous)
		var nfl := maxf(5.0, roundf(TAU * pr.r / 0.8))
		rr += minf(pr.r * 0.14, 0.22) * sin(atan2(lz, lx) * nfl + 0.25 * p.y + float(seed))
	var drr := 4.0 * pr.flare * m / hh if tt > 0.0 and tt < 1.0 else 0.0
	var sl := (l - rr) / sqrt(1.0 + drr * drr)
	var sy := maxf(pr.c.y - 1.0 - p.y, p.y - pr.top - 1.0)
	var g: Vector3
	var s: float
	if sl >= sy:
		s = sl
		g = Vector3(lx / maxf(l, 1e-5), -drr, lz / maxf(l, 1e-5)).normalized()
	else:
		s = sy
		g = Vector3.DOWN if pr.c.y - 1.0 - p.y > p.y - pr.top - 1.0 else Vector3.UP
	return Vector4(-s, -g.x, -g.y, -g.z)

func _blob(pr: Prim, p: Vector3) -> Vector4:
	var q := pr.inv * (p - pr.c)
	var s: float
	var g: Vector3
	if not pr.sharp:
		var h := Vector3(pr.a, pr.b, pr.cz)
		var f := (q / h).length()
		var gg := q / (h * h) / maxf(f, 1e-6)
		var gl := maxf(gg.length(), 1e-6)
		s = (f - 1.0) / gl
		g = gg / gl
	else:
		var h := Vector3(pr.a, pr.b, pr.cz) - Vector3(pr.r, pr.r, pr.r)
		var qa := q.abs() - h
		var mx := maxf(qa.x, maxf(qa.y, qa.z))
		var outv := qa.max(Vector3.ZERO)
		s = outv.length() + minf(mx, 0.0) - pr.r
		if outv.length_squared() > 1e-10:
			g = outv.normalized() * q.sign()
		elif mx == qa.x: g = Vector3(signf(q.x), 0, 0)
		elif mx == qa.y: g = Vector3(0, signf(q.y), 0)
		else: g = Vector3(0, 0, signf(q.z))
	g = pr.basis * g
	return Vector4(-s, -g.x, -g.y, -g.z)

func _shelf(pr: Prim, p: Vector3) -> Vector4:
	var ax := p.x - pr.c.x; var az := p.z - pr.c.z
	var t := clampf((ax * pr.dx + az * pr.dz) * pr.inv_l2, 0.0, 1.0)
	var lx := ax - pr.dx * t; var lz := az - pr.dz * t
	var l := sqrt(lx * lx + lz * lz)
	var yt := pr.c.y + pr.dy * t
	var bx := l - pr.a
	var top := (p.y - yt) * pr.cos_t
	var bot := pr.bottom - p.y
	var by := maxf(top, bot)
	var gv := -pr.gfloor if top >= bot else Vector3.DOWN
	var lat := Vector3(lx / l, 0.0, lz / l) if l > 1e-5 else Vector3.RIGHT
	var s: float
	var g: Vector3
	if bx > 0.0 and by > 0.0:
		s = sqrt(bx * bx + by * by)
		g = (lat * bx + gv * by).normalized()
	elif bx > by:
		s = bx; g = lat
	else:
		s = by; g = gv
	return Vector4(-s, -g.x, -g.y, -g.z)

# --- combination -----------------------------------------------------------------------------
## Normal-aware smooth union (air) of running (f, g) with (d, gd); returns Vector4(f, g).
func _union(f: float, g: Vector3, d: float, gd: Vector3) -> Vector4:
	var kk := blend * clampf((1.0 - g.dot(gd)) * 2.0, 0.0, 1.0)
	if kk < 1e-3:
		if d < f: return Vector4(d, gd.x, gd.y, gd.z)
		return Vector4(f, g.x, g.y, g.z)
	var h := clampf(0.5 + 0.5 * (d - f) / kk, 0.0, 1.0)
	var r := lerpf(d, f, h) - kk * h * (1.0 - h)
	var gg := gd.lerp(g, h)
	return Vector4(r, gg.x, gg.y, gg.z)

## Normal-aware smooth intersection (subtracting a solid whose air term is d).
func _subtract(f: float, g: Vector3, d: float, gd: Vector3) -> Vector4:
	var kk := blend * clampf((1.0 - g.dot(gd)) * 2.0, 0.0, 1.0)
	if kk < 1e-3:
		if d > f: return Vector4(d, gd.x, gd.y, gd.z)
		return Vector4(f, g.x, g.y, g.z)
	var h := clampf(0.5 - 0.5 * (d - f) / kk, 0.0, 1.0)
	var r := lerpf(d, f, h) + kk * h * (1.0 - h)
	var gg := gd.lerp(g, h)
	return Vector4(r, gg.x, gg.y, gg.z)

static func _smin(a: float, b: float, k: float) -> float:
	if k < 1e-4: return minf(a, b)
	var h := clampf(0.5 + 0.5 * (b - a) / k, 0.0, 1.0)
	return lerpf(b, a, h) - k * h * (1.0 - h)

func _max_mult() -> float:
	var m := 0.0
	for pr in _voids: m = maxf(m, (pr as Prim).mult)
	for pr in _solids: m = maxf(m, (pr as Prim).mult)
	return maxf(m, 0.0)

## Displacement bounds for a relief multiplier: Vector2(most negative, most positive).
func _dbounds(mult: float, fr: float) -> Vector2:
	var amp := maxf(relief, ceiling_relief) * mult
	var lo := -(amp * 1.35 + scallop_depth * mult * 0.35 + jitter * mult + fr * 1.4)
	var hi := amp * 1.85 + scallop_depth * mult * 0.65 + jitter * mult + fr * 1.4
	return Vector2(lo, hi)

func _flat_keep(x: float, z: float) -> float:
	var keep := 1.0
	for sv in _spots:
		var s: Vector3 = sv
		var d := Vector2(x - s.x, z - s.y).length()
		keep = minf(keep, smoothstep(s.z, s.z + 2.0, d))
	return keep

## Displacement at p for a surface whose base-field gradient direction (into the ice) is n.
## Returns Vector2(displacement, blue core).
func _disp(p: Vector3, n: Vector3, mult: float, fr: float) -> Vector2:
	var up_air := -n.y
	var wf := smoothstep(0.55, 0.85, up_air)
	var wc := smoothstep(0.25, 0.75, -up_air)
	var dw := 0.0; var df := 0.0; var core := 0.0
	if wf < 0.999:
		var vg := vertical_grain * (1.0 - wc)
		var r := _relief.get_noise_3d(p.x, p.y * (1.0 - vg), p.z)
		var amp := lerpf(relief, ceiling_relief, wc) * mult
		dw = amp * (r * 1.6 + 0.25) + jitter * mult * _crumple.get_noise_3dv(p)
		if scallop_depth > 0.0:
			var e := clampf((_scallop.get_noise_3d(p.x, p.y * 1.25, p.z) + 1.0) / 0.75, 0.0, 1.0)
			dw += scallop_depth * mult * ((1.0 - e) * (1.0 - e) - 0.35)
		core = smoothstep(0.35, 0.75, -r) * recess_blue * (1.0 - wc) * (1.0 - wf)
	if wf > 0.001 and fr > 0.0:
		df = fr * _floor.get_noise_2d(p.x, p.z) * 1.4 * _flat_keep(p.x, p.z)
	return Vector2(lerpf(dw, df, wf), core)

## Post-displacement operators at p (portals, clear boxes, passage cores).
func _post(p: Vector3, f: float) -> float:
	for po in _portals: f = _portal_op(po, p, f)
	for bv in clear: f = _smin(f, _box_sdf(p, bv), clear_blend)
	for pr in _cores: f = _core_op(pr, p, f)
	return f

static func _rect_out(s: float, t: float, hw: float, t0: float, t1: float) -> float:
	var dx := maxf(absf(s) - hw, 0.0)
	var dy := maxf(maxf(t0 - t, t - t1), 0.0)
	return sqrt(dx * dx + dy * dy)

static func _box_sdf(p: Vector3, bv: AABB) -> float:
	var c := bv.get_center(); var h := bv.size / 2.0
	var q := (p - c).abs() - h
	return q.max(Vector3.ZERO).length() + minf(maxf(q.x, maxf(q.y, q.z)), 0.0)

func _portal_op(po: Portal, p: Vector3, f: float) -> float:
	var d := p - po.pos
	var s := d.dot(po.u); var t := d.y; var z := d.dot(po.n)
	if z < 0.0:
		var rd := _rect_out(s, t, po.pw + 0.5, -0.5, po.ph + 0.5)
		var wb := (1.0 - smoothstep(0.0, 1.5, rd)) * (1.0 - smoothstep(1.5, 2.5, -z))
		if wb > 0.0: f = lerpf(f, maxf(f, -z), wb)
	elif t >= 0.0:
		var rf := _rect_out(s, t, po.pw, 0.0, po.ph)
		var wf := (1.0 - smoothstep(0.0, 1.2, rf)) * (1.0 - smoothstep(po.air, po.air + 1.5, z))
		if wf > 0.0: f = lerpf(f, minf(f, -z), wf)
	# doorway hole: w x h, from 1 m behind the plane to `air` in front
	var qx := absf(s) - po.hw
	var qy := absf(t - po.h / 2.0) - po.h / 2.0
	var zc := (po.air - 1.0) / 2.0
	var qz := absf(z - zc) - (po.air + 1.0) / 2.0
	var hole := Vector3(maxf(qx, 0.0), maxf(qy, 0.0), maxf(qz, 0.0)).length() + minf(maxf(qx, maxf(qy, qz)), 0.0)
	return minf(f, hole)

func _portal_box(po: Portal) -> AABB:
	var bx := AABB(po.pos, Vector3.ZERO)
	for ss in [-(po.pw + 2.0), po.pw + 2.0]:
		for tt in [-2.5, po.ph + 2.0]:
			for zz in [-3.0, po.air + 1.5]:
				bx = bx.expand(po.pos + po.u * float(ss) + Vector3.UP * float(tt) + po.n * float(zz))
	return bx

func _core_op(pr: Prim, p: Vector3, f: float) -> float:
	var ax := p.x - pr.c.x; var az := p.z - pr.c.z
	var t := clampf((ax * pr.dx + az * pr.dz) * pr.inv_l2, 0.0, 1.0)
	var lx := ax - pr.dx * t; var lz := az - pr.dz * t
	var l := sqrt(lx * lx + lz * lz)
	var hy := p.y - (pr.c.y + pr.dy * t)
	const KC := 0.2
	var bx := l - pr.cw
	var by := maxf(KC - hy, hy - pr.ch)
	var d := Vector2(maxf(bx, 0.0), maxf(by, 0.0)).length() + minf(maxf(bx, by), 0.0)
	return _smin(f, d, KC)

func _core_box(pr: Prim) -> AABB:
	var bx := AABB(pr.c, Vector3.ZERO).expand(pr.c + Vector3(pr.dx, pr.dy, pr.dz))
	bx = bx.grow(pr.cw + 0.3)
	bx.size.y += pr.ch
	return bx

## Base field at a point (same order of operations as the grid build).
func _base_at(p: Vector3) -> Vector4:
	var f := 6.0; var g := Vector3.ZERO
	for pr in _voids:
		if not (pr as Prim).box.grow(blend + 6.0).has_point(p): continue
		var e := _eval(pr, p)
		var r := _union(f, g, e.x, Vector3(e.y, e.z, e.w))
		f = r.x; g = Vector3(r.y, r.z, r.w)
	for pr in _solids:
		if not (pr as Prim).box.grow(blend + 6.0).has_point(p): continue
		var e := _eval(pr, p)
		var r := _subtract(f, g, e.x, Vector3(e.y, e.z, e.w))
		f = r.x; g = Vector3(r.y, r.z, r.w)
	return Vector4(f, g.x, g.y, g.z)

func _field_at(p: Vector3) -> float:
	var f0 := _base_at(p).x
	var h := cell
	var n := Vector3(_base_at(p + Vector3(h, 0, 0)).x - _base_at(p - Vector3(h, 0, 0)).x,
		_base_at(p + Vector3(0, h, 0)).x - _base_at(p - Vector3(0, h, 0)).x,
		_base_at(p + Vector3(0, 0, h)).x - _base_at(p - Vector3(0, 0, h)).x).normalized()
	var ws := 0.0; var ms := 0.0; var fs := 0.0
	var fu := 6.0; var gu := Vector3.ZERO
	for pr in _voids:
		var e := _eval(pr, p)
		var w := exp(-clampf(e.x, -15.0, 15.0) / TAU_W) / (((pr as Prim).mult + 0.05) * ((pr as Prim).mult + 0.05))
		ws += w; ms += w * (pr as Prim).mult; fs += w * (pr as Prim).fr
		var r := _union(fu, gu, e.x, Vector3(e.y, e.z, e.w))
		fu = r.x; gu = Vector3(r.y, r.z, r.w)
	var mult := ms / ws if ws > 1e-20 else 1.0
	var fr := fs / ws if ws > 1e-20 else floor_relief
	for pr in _solids:
		var e := _eval(pr, p)
		var own := smoothstep(-TAU_W, TAU_W, e.x - fu)
		mult = lerpf(mult, (pr as Prim).mult, own); fr = lerpf(fr, (pr as Prim).fr, own)
		var r := _subtract(fu, gu, e.x, Vector3(e.y, e.z, e.w))
		fu = r.x; gu = Vector3(r.y, r.z, r.w)
	var dd := _disp(p, n, mult, fr)
	if dd.x > 0.3:
		var m := 0.0
		var st := 0.5 * cell
		while st < f0 + 5.0:
			var fq := _base_at(p - n * st).x
			if -fq > m: m = -fq
			elif m > 0.0 and fq > -m + cell: break
			st += cell
		dd.x = _smin(dd.x, maxf(m - GAP_KEEP, 0.0), 0.5)
	return _post(p, f0 + dd.x)

# --- build ---------------------------------------------------------------------------------
func _cache_key() -> String:
	var src := ""
	var scr := get_script() as Script
	if scr != null: src = scr.source_code
	var parts := [cell, seed, relief, ceiling_relief, vertical_grain, scallop_size, scallop_depth, jitter,
		recess_blue, cavity, softness, floor_relief, berm, blend, clear_blend, chambers, passages, solids,
		portals, clear, flat_spots, dark_below, floor_normal_y, chunk, exclude, smooth, min_piece, src.md5_text()]
	return var_to_str(parts).md5_text()

func _rebuild() -> void:
	_queued = false
	for ch in get_children(true):
		if ch.has_meta("_ice"): ch.free()
	_parse()
	if _voids.is_empty(): return
	var key := _cache_key()
	var path := "%s/%s.bin" % [CACHE_DIR, key]
	var data = null
	if use_cache and FileAccess.file_exists(path):
		var fa := FileAccess.open(path, FileAccess.READ)
		if fa != null:
			data = fa.get_var()
			fa.close()
	if not (data is Dictionary):
		var t0 := Time.get_ticks_usec()
		data = _generate()
		data["seconds"] = (Time.get_ticks_usec() - t0) / 1e6
		last_stats = "IceCavern %s: generated in %.2f s, %d triangles (%s)" % [name, data["seconds"], data["tris"], data.get("detail", "")]
		print(last_stats)
		if use_cache:
			DirAccess.make_dir_recursive_absolute(CACHE_DIR)
			var fw := FileAccess.open(path, FileAccess.WRITE)
			if fw != null:
				fw.store_var(data)
				fw.close()
	else:
		last_stats = "IceCavern %s: loaded from cache, %d triangles" % [name, data["tris"]]
	_attach(data)

func _attach(data: Dictionary) -> void:
	var cast := GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for ck in data["chunks"]:
		var mat: int = ck[0]
		var verts: PackedVector3Array = ck[3]
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = verts
		arrays[Mesh.ARRAY_NORMAL] = ck[4]
		arrays[Mesh.ARRAY_COLOR] = ck[5]
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mi := MeshInstance3D.new()
		mi.name = "_%s_%d_%d" % ["Floor" if mat == 1 else "Wall", ck[1], ck[2]]
		mi.mesh = am
		mi.material_override = floor_material if mat == 1 else wall_material
		mi.cast_shadow = cast
		mi.layers = visual_layers
		mi.set_meta("_ice", true)
		add_child(mi, false, Node.INTERNAL_MODE_FRONT)
		var body := StaticBody3D.new()
		body.name = mi.name + "Body"
		body.set_meta("footstep", footstep)
		var cs := CollisionShape3D.new()
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(verts)
		cs.shape = shape
		body.add_child(cs)
		mi.add_child(body)

## Accumulate one primitive term at grid index idx (normal-aware union or subtraction + owner weights).
func _acc(idx: int, d: float, gd: Vector3, pr: Prim, sub: bool) -> void:
	var f := _F[idx]
	if sub:
		# a solid owns its surface to the degree its term exceeds the void union already there
		var own := smoothstep(-TAU_W, TAU_W, d - f)
		if own > 0.0:
			var ws := _WS[idx]
			if ws < 1e-20:
				_WS[idx] = 1.0; _MS[idx] = pr.mult; _FS[idx] = pr.fr
			else:
				_MS[idx] = lerpf(_MS[idx], pr.mult * ws, own); _FS[idx] = lerpf(_FS[idx], pr.fr * ws, own)
	else:
		# voids: the lowest term owns the surface (the one the union follows)
		var w := exp(-clampf(d, -15.0, 15.0) / TAU_W) / ((pr.mult + 0.05) * (pr.mult + 0.05))
		_WS[idx] += w; _MS[idx] += w * pr.mult; _FS[idx] += w * pr.fr
	if not sub:
		if d > f + blend: return
		var g := _G[idx]
		var kk := blend * clampf((1.0 - g.dot(gd)) * 2.0, 0.0, 1.0)
		if kk < 1e-3:
			if d < f: _F[idx] = d; _G[idx] = gd
		else:
			var h := clampf(0.5 + 0.5 * (d - f) / kk, 0.0, 1.0)
			_F[idx] = lerpf(d, f, h) - kk * h * (1.0 - h)
			_G[idx] = gd.lerp(g, h)
	else:
		if d < f - blend: return
		var g := _G[idx]
		var kk := blend * clampf((1.0 - g.dot(gd)) * 2.0, 0.0, 1.0)
		if kk < 1e-3:
			if d > f: _F[idx] = d; _G[idx] = gd
		else:
			var h := clampf(0.5 - 0.5 * (d - f) / kk, 0.0, 1.0)
			_F[idx] = lerpf(d, f, h) + kk * h * (1.0 - h)
			_G[idx] = gd.lerp(g, h)

func _splat_generic(pr: Prim, ri: Vector2i, rj: Vector2i, rk: Vector2i, sub: bool) -> void:
	var c := cell
	for k in range(rk.x, rk.y + 1):
		var z := _o.z + k * c
		for j in range(rj.x, rj.y + 1):
			var y := _o.y + j * c
			var row := _nx * (j + _ny * k)
			for i in range(ri.x, ri.y + 1):
				var e := _eval(pr, Vector3(_o.x + i * c, y, z))
				if not (is_finite(e.x) and is_finite(e.y) and is_finite(e.z) and is_finite(e.w)): continue
				_acc(row + i, e.x, Vector3(e.y, e.z, e.w), pr, sub)

## Inlined _chamber (the bulk of the evaluations; keep in step with _chamber).
func _splat_chamber(pr: Prim, ri: Vector2i, rj: Vector2i, rk: Vector2i) -> void:
	var c := cell; var far := _far
	var a := pr.a; var b := pr.b; var cz := pr.cz; var rb := pr.rb
	var ia := 1.0 / a; var ib := 1.0 / b; var ic := 1.0 / cz
	var pw := pr.p; var ip := 1.0 / pw
	var rot := not pr.basis.is_equal_approx(Basis.IDENTITY)
	var inv := pr.inv; var bas := pr.basis; var cen := pr.c
	for k in range(rk.x, rk.y + 1):
		var z := _o.z + k * c - cen.z
		for j in range(rj.x, rj.y + 1):
			var y := _o.y + j * c - cen.y
			if -y > far: continue
			var row := _nx * (j + _ny * k)
			for i in range(ri.x, ri.y + 1):
				var q := Vector3(_o.x + i * c - cen.x, y, z)
				if rot: q = inv * q
				var ax := absf(q.x); var az := absf(q.z)
				var ox := maxf(ax - a, 0.0); var oy := maxf(q.y - b, 0.0); var oz := maxf(az - cz, 0.0)
				if ox * ox + oy * oy + oz * oz > far * far: continue
				var u := ax * ia; var v := maxf(q.y, 0.0) * ib; var w := az * ic
				var up := pow(u, pw); var vp := pow(v, pw); var wp := pow(w, pw)
				var s := up + vp + wp
				var d: float; var gx := 0.0; var gy := 1.0; var gz := 0.0
				if s > 1e-9:
					var f := pow(s, ip); var kf := f / s
					gx = up / u * ia * kf if u > 1e-6 else 0.0
					gy = vp / v * ib * kf if v > 1e-6 else 0.0
					gz = wp / w * ic * kf if w > 1e-6 else 0.0
					var gl := maxf(sqrt(gx * gx + gy * gy + gz * gz), 1e-6)
					d = (f - 1.0) / gl; gx /= gl; gy /= gl; gz /= gl
					if d < 0.0:
						var bx := ax - a; var by := q.y - b; var bz := az - cz
						if bx > d or by > d or bz > d:
							if bx >= by and bx >= bz: d = bx; gx = 1.0; gy = 0.0; gz = 0.0
							elif by >= bz: d = by; gx = 0.0; gy = 1.0; gz = 0.0
							else: d = bz; gx = 0.0; gy = 0.0; gz = 1.0
				else:
					d = -minf(minf(a, cz), b)
				if q.x < 0.0: gx = -gx
				if q.z < 0.0: gz = -gz
				var df := -q.y
				var ua := d + rb; var ub := df + rb
				if ua > 0.0 and ub > 0.0:
					d = minf(-rb, maxf(d, df)) + sqrt(ua * ua + ub * ub)
					gx *= ua; gy = gy * ua - ub; gz *= ua
					var gl2 := maxf(sqrt(gx * gx + gy * gy + gz * gz), 1e-6)
					gx /= gl2; gy /= gl2; gz /= gl2
				elif df > d:
					d = df; gx = 0.0; gy = -1.0; gz = 0.0
				var gd := Vector3(gx, gy, gz)
				if rot: gd = bas * gd
				_acc(row + i, d, gd, pr, false)

## Inlined _passage (keep in step with _passage).
func _splat_passage(pr: Prim, ri: Vector2i, rj: Vector2i, rk: Vector2i) -> void:
	var c := cell; var far := _far
	var a := pr.a; var b := pr.b; var rb := pr.rb
	var ia := 1.0 / a; var ib := 1.0 / b
	var pw := pr.p; var ip := 1.0 / pw
	var cen := pr.c; var gfl := pr.gfloor
	for k in range(rk.x, rk.y + 1):
		var az := _o.z + k * c - cen.z
		for j in range(rj.x, rj.y + 1):
			var py := _o.y + j * c
			var row := _nx * (j + _ny * k)
			for i in range(ri.x, ri.y + 1):
				var ax := _o.x + i * c - cen.x
				var t := clampf((ax * pr.dx + az * pr.dz) * pr.inv_l2, 0.0, 1.0)
				var lx := ax - pr.dx * t; var lz := az - pr.dz * t
				var l := sqrt(lx * lx + lz * lz)
				var hy := py - (cen.y + pr.dy * t)
				var ol := maxf(l - a, 0.0); var oh := maxf(hy - b, 0.0)
				if ol * ol + oh * oh > far * far or -hy > far: continue
				var u := l * ia; var v := maxf(hy, 0.0) * ib
				var up := pow(u, pw); var vp := pow(v, pw)
				var s := up + vp
				var d: float; var gu := 0.0; var gv := 1.0
				if s > 1e-9:
					var f := pow(s, ip); var kf := f / s
					gu = up / u * ia * kf if u > 1e-6 else 0.0
					gv = vp / v * ib * kf if v > 1e-6 else 0.0
					var gl := maxf(sqrt(gu * gu + gv * gv), 1e-6)
					d = (f - 1.0) / gl; gu /= gl; gv /= gl
					if d < 0.0:
						var bl := l - a; var bh := hy - b
						if bl > d or bh > d:
							if bl >= bh: d = bl; gu = 1.0; gv = 0.0
							else: d = bh; gu = 0.0; gv = 1.0
				else:
					d = -minf(a, b)
				var gd := Vector3(lx / l * gu, gv, lz / l * gu) if l > 1e-5 else Vector3(0.0, gv, 0.0)
				var df := -hy * pr.cos_t
				var ua := d + rb; var ub := df + rb
				if ua > 0.0 and ub > 0.0:
					d = minf(-rb, maxf(d, df)) + sqrt(ua * ua + ub * ub)
					gd = gd * ua + gfl * ub
				elif df > d:
					d = df; gd = gfl
				var gl3 := gd.length()
				gd = gd / gl3 if gl3 > 1e-6 else Vector3.UP
				_acc(row + i, d, gd, pr, false)

func _range(lo: float, hi: float, o: float, n: int) -> Vector2i:
	return Vector2i(clampi(floori((lo - o) / cell), 0, n - 1), clampi(ceili((hi - o) / cell), 0, n - 1))

func _generate() -> Dictionary:
	var c := cell
	var mm := _max_mult()
	var gb := _dbounds(mm, floor_relief)
	var pad := -gb.x + 1.5 * c + blend + c
	var bounds := AABB()
	var first := true
	for pr in _voids:
		var bx: AABB = (pr as Prim).box
		bounds = bx if first else bounds.merge(bx)
		first = false
	bounds = bounds.grow(pad + 2.0 * c)
	_o = bounds.position
	_nx = ceili(bounds.size.x / c) + 1; _ny = ceili(bounds.size.y / c) + 1; _nz = ceili(bounds.size.z / c) + 1
	var nxy := _nx * _ny
	var total := nxy * _nz
	var t_start := Time.get_ticks_usec()
	_F = PackedFloat32Array(); _F.resize(total); _F.fill(6.0)
	_G = PackedVector3Array(); _G.resize(total)
	_WS = PackedFloat32Array(); _WS.resize(total)
	_MS = PackedFloat32Array(); _MS.resize(total)
	_FS = PackedFloat32Array(); _FS.resize(total)
	_far = minf(pad, 6.0)
	var evals := 0
	# 1. base field, splatted primitive by primitive
	for pass_i in 2:
		var list: Array = _voids if pass_i == 0 else _solids
		for prv in list:
			var pr: Prim = prv
			var bx := pr.box.grow(pad)
			var ri := _range(bx.position.x, bx.end.x, _o.x, _nx)
			var rj := _range(bx.position.y, bx.end.y, _o.y, _ny)
			var rk := _range(bx.position.z, bx.end.z, _o.z, _nz)
			if pr.kind == K_CHAMBER: _splat_chamber(pr, ri, rj, rk)
			elif pr.kind == K_SEG: _splat_passage(pr, ri, rj, rk)
			else: _splat_generic(pr, ri, rj, rk, pass_i == 1)
			evals += (ri.y - ri.x + 1) * (rj.y - rj.x + 1) * (rk.y - rk.x + 1)
	var F := _F
	var WS := _WS; var MS := _MS; var FS := _FS
	_F = PackedFloat32Array(); _G = PackedVector3Array()
	_WS = PackedFloat32Array(); _MS = PackedFloat32Array(); _FS = PackedFloat32Array()
	var t_base := Time.get_ticks_usec()
	# 2. displacement within the band where the sign can change (+ margin for clean crossings)
	var F1 := F.duplicate()
	var CORE := PackedFloat32Array(); CORE.resize(total)
	var act := PackedByteArray(); act.resize(total)
	var marg := 1.5 * c
	var band_lo := -gb.y - marg; var band_hi := -gb.x + marg
	var displaced := 0
	for k in range(1, _nz - 1):
		for j in range(1, _ny - 1):
			var row := _nx * (j + _ny * k)
			for i in range(1, _nx - 1):
				var idx := row + i
				var f0 := F[idx]
				if f0 < band_lo or f0 > band_hi: continue
				act[idx] = 1
				var ws := WS[idx]
				var mult := MS[idx] / ws if ws > 1e-20 else 1.0
				var fr := FS[idx] / ws if ws > 1e-20 else floor_relief
				var lb := _dbounds(mult, fr)
				if f0 < -lb.y - marg or f0 > -lb.x + marg: continue
				var n := Vector3(F[idx + 1] - F[idx - 1], F[idx + _nx] - F[idx - _nx], F[idx + nxy] - F[idx - nxy])
				var nl := n.length()
				if nl < 1e-6: continue
				var p := Vector3(_o.x + i * c, _o.y + j * c, _o.z + k * c)
				var nn := n / nl
				var dd := _disp(p, nn, mult, fr)
				if dd.x > 0.3:
					# gap cap: march into the air; the deepest air met ~ half the gap to the opposite wall
					var m := 0.0
					var st := 0.5 * c
					while st < f0 + 5.0:
						var q := p - nn * st
						var gi := clampi(roundi((q.x - _o.x) / c), 0, _nx - 1)
						var gj := clampi(roundi((q.y - _o.y) / c), 0, _ny - 1)
						var gk := clampi(roundi((q.z - _o.z) / c), 0, _nz - 1)
						var fq := F[gi + _nx * (gj + _ny * gk)]
						if -fq > m: m = -fq
						elif m > 0.0 and fq > -m + c: break
						st += c
					dd.x = _smin(dd.x, maxf(m - GAP_KEEP, 0.0), 0.5)
				F1[idx] = f0 + dd.x
				CORE[idx] = dd.y
				displaced += 1
	F = F1
	WS = PackedFloat32Array(); MS = PackedFloat32Array(); FS = PackedFloat32Array()
	var t_disp := Time.get_ticks_usec()
	# 3. crisp operators after displacement
	var ops: Array = []
	for po in _portals: ops.append([0, po, _portal_box(po)])
	for bv in clear: ops.append([1, bv, (bv as AABB).grow(clear_blend + c)])
	for pr in _cores: ops.append([2, pr, _core_box(pr)])
	for op in ops:
		var bx: AABB = op[2]
		var ri := _range(bx.position.x, bx.end.x, _o.x, _nx)
		var rj := _range(bx.position.y, bx.end.y, _o.y, _ny)
		var rk := _range(bx.position.z, bx.end.z, _o.z, _nz)
		for k in range(maxi(rk.x, 1), mini(rk.y, _nz - 2) + 1):
			for j in range(maxi(rj.x, 1), mini(rj.y, _ny - 2) + 1):
				var row := _nx * (j + _ny * k)
				for i in range(maxi(ri.x, 1), mini(ri.y, _nx - 2) + 1):
					var idx := row + i
					var p := Vector3(_o.x + i * c, _o.y + j * c, _o.z + k * c)
					var f := F[idx]
					match int(op[0]):
						0: f = _portal_op(op[1], p, f)
						1: f = _smin(f, _box_sdf(p, op[1]), clear_blend)
						_: f = _core_op(op[1], p, f)
					if f != F[idx]:
						F[idx] = f
						act[idx] = 1
	var t_post := Time.get_ticks_usec()
	# 4. surface nets
	var mesh := _surface_nets(F, CORE, act)
	var t_nets := Time.get_ticks_usec()
	var verts: PackedVector3Array = mesh[0]
	var vcore: PackedFloat32Array = mesh[1]
	var tris: PackedInt32Array = mesh[2]
	if smooth > 0: _taubin(verts, tris, smooth)
	var raw_tris := tris.size() / 3
	tris = _clean(verts, tris)
	# 5. shading, materials, chunks
	var sh := IceMesh.indexed_shading(verts, tris, cavity, 3)
	var vn: PackedVector3Array = sh[0]
	var cav: PackedFloat32Array = sh[1]
	# materials: split triangles along the iso-line normal.y = floor_normal_y (smoothed vertex
	# normals), so the floor/wall boundary is a smooth curve rather than a triangle staircase
	var groups := {}
	var thr := floor_normal_y
	for t in range(0, tris.size(), 3):
		var ids := [tris[t], tris[t + 1], tris[t + 2]]
		var P: Array = []; var N: Array = []; var C: Array = []; var S: Array = []
		var fn := (verts[ids[2]] - verts[ids[0]]).cross(verts[ids[1]] - verts[ids[0]]).normalized()
		for vi in ids:
			var vp := verts[vi]
			P.append(vp)
			N.append(fn.lerp(vn[vi], softness) if softness > 0.0 else fn)
			var gcol := 1.0
			if dark_below > -999.0:
				gcol = lerpf(0.05, 1.0, clampf((vp.y - (dark_below - 12.0)) / 12.0, 0.0, 1.0))
			C.append(Color(1.0 - vcore[vi], gcol, 1.0 - cav[vi]))
			S.append(vn[vi].y - thr)
		var s0: float = S[0]; var s1: float = S[1]; var s2: float = S[2]
		if (s0 >= 0.0) == (s1 >= 0.0) and (s1 >= 0.0) == (s2 >= 0.0):
			_emit(groups, P, N, C, 1 if s0 >= 0.0 else 0)
			continue
		var fp: Array = []; var fnn: Array = []; var fc: Array = []
		var wp: Array = []; var wn: Array = []; var wc: Array = []
		for e in 3:
			var i := e; var j := (e + 1) % 3
			var si: float = S[i]; var sj: float = S[j]
			if si >= 0.0:
				fp.append(P[i]); fnn.append(N[i]); fc.append(C[i])
			else:
				wp.append(P[i]); wn.append(N[i]); wc.append(C[i])
			if (si >= 0.0) != (sj >= 0.0):
				var k := si / (si - sj)
				var ip: Vector3 = (P[i] as Vector3).lerp(P[j], k)
				var inn: Vector3 = (N[i] as Vector3).lerp(N[j], k)
				var ic: Color = (C[i] as Color).lerp(C[j], k)
				fp.append(ip); fnn.append(inn); fc.append(ic)
				wp.append(ip); wn.append(inn); wc.append(ic)
		_emit(groups, fp, fnn, fc, 1)
		_emit(groups, wp, wn, wc, 0)
	var chunks := []
	for key in groups:
		var g: Array = groups[key]
		chunks.append([key.z, key.x, key.y, g[0], g[1], g[2]])
	var t_end := Time.get_ticks_usec()
	var detail := "grid %dx%dx%d, %d evals, %d displaced; base %.2f s, disp %.2f s, ops %.2f s, nets %.2f s, shade %.2f s" % [
		_nx, _ny, _nz, evals, displaced, (t_base - t_start) / 1e6, (t_disp - t_base) / 1e6,
		(t_post - t_disp) / 1e6, (t_nets - t_post) / 1e6, (t_end - t_nets) / 1e6]
	detail += ", %d faces dropped (pieces, exclude, degenerate)" % (raw_tris - tris.size() / 3)
	return {"chunks": chunks, "tris": tris.size() / 3, "detail": detail}

## Appends a convex polygon (fan) to the chunk of its centroid for material `mat`.
func _emit(groups: Dictionary, P: Array, N: Array, C: Array, mat: int) -> void:
	if P.size() < 3: return
	var cen := Vector3.ZERO
	for v in P: cen += v
	cen /= P.size()
	var key := Vector3i(floori(cen.x / chunk), floori(cen.z / chunk), mat)
	if not groups.has(key): groups[key] = [PackedVector3Array(), PackedVector3Array(), PackedColorArray()]
	var g: Array = groups[key]
	var pv: PackedVector3Array = g[0]; var pn: PackedVector3Array = g[1]; var pc: PackedColorArray = g[2]
	for k in range(1, P.size() - 1):
		for m in [0, k, k + 1]:
			pv.append(P[m])
			var nn: Vector3 = N[m]
			pn.append(nn.normalized() if nn.length_squared() > 1e-12 else Vector3.UP)
			pc.append(C[m])
	g[0] = pv; g[1] = pn; g[2] = pc

## Taubin lambda/mu smoothing (uniform weights over triangle edges): fairs the cell-size wobble of
## surface nets without shrinking; a vertex whose ring is planar stays in that plane.
static func _taubin(verts: PackedVector3Array, tris: PackedInt32Array, passes: int) -> void:
	var n := verts.size()
	for it in passes * 2:
		var fac := 0.5 if (it % 2) == 0 else -0.53
		var sum := PackedVector3Array(); sum.resize(n)
		var cnt := PackedFloat32Array(); cnt.resize(n)
		for t in range(0, tris.size(), 3):
			var a := tris[t]; var b := tris[t + 1]; var c := tris[t + 2]
			var pa := verts[a]; var pb := verts[b]; var pc := verts[c]
			sum[a] += pb + pc; sum[b] += pa + pc; sum[c] += pa + pb
			cnt[a] += 2.0; cnt[b] += 2.0; cnt[c] += 2.0
		for v in n:
			if cnt[v] > 0.0:
				var p := verts[v]
				verts[v] = p + (sum[v] / cnt[v] - p) * fac

## Drops non-finite and degenerate faces, faces inside `exclude`, and connected pieces smaller than
## min_piece. Returns the kept triangle indices.
func _clean(verts: PackedVector3Array, tris: PackedInt32Array) -> PackedInt32Array:
	var n := verts.size()
	var parent := PackedInt32Array(); parent.resize(n)
	for v in n: parent[v] = v
	var ok := PackedByteArray(); ok.resize(tris.size() / 3)
	for t in range(0, tris.size(), 3):
		var a := tris[t]; var b := tris[t + 1]; var c := tris[t + 2]
		var pa := verts[a]; var pb := verts[b]; var pc := verts[c]
		if not (pa.is_finite() and pb.is_finite() and pc.is_finite()): continue
		if (pc - pa).cross(pb - pa).length_squared() < 1e-10: continue
		var cen := (pa + pb + pc) / 3.0
		var inside := false
		for bv in exclude:
			if (bv as AABB).has_point(cen): inside = true; break
		if inside: continue
		ok[t / 3] = 1
		# union a-b, a-c
		for o in [b, c]:
			var ra := a
			while parent[ra] != ra: ra = parent[ra]
			var rb: int = o
			while parent[rb] != rb: rb = parent[rb]
			if ra != rb: parent[maxi(ra, rb)] = mini(ra, rb)
			# path compression for the two walked chains
			var x := a
			while parent[x] != x:
				var nx_ := parent[x]; parent[x] = mini(ra, rb); x = nx_
			x = o
			while parent[x] != x:
				var nx_ := parent[x]; parent[x] = mini(ra, rb); x = nx_
	var lo := {}; var hi := {}
	for v in n:
		var r := v
		while parent[r] != r: r = parent[r]
		parent[v] = r
	for t in range(0, tris.size(), 3):
		if ok[t / 3] == 0: continue
		var r := parent[tris[t]]
		var p := verts[tris[t]]
		if lo.has(r):
			lo[r] = (lo[r] as Vector3).min(p); hi[r] = (hi[r] as Vector3).max(p)
		else:
			lo[r] = p; hi[r] = p
	var out := PackedInt32Array()
	for t in range(0, tris.size(), 3):
		if ok[t / 3] == 0: continue
		var r := parent[tris[t]]
		if min_piece > 0.0 and (hi[r] as Vector3).distance_to(lo[r]) < min_piece: continue
		out.append(tris[t]); out.append(tris[t + 1]); out.append(tris[t + 2])
	return out

const CORNERS := [Vector3(0, 0, 0), Vector3(1, 0, 0), Vector3(0, 1, 0), Vector3(1, 1, 0),
	Vector3(0, 0, 1), Vector3(1, 0, 1), Vector3(0, 1, 1), Vector3(1, 1, 1)]
const EDGES := [0, 1, 2, 3, 4, 5, 6, 7, 0, 2, 1, 3, 4, 6, 5, 7, 0, 4, 1, 5, 2, 6, 3, 7]

## Naive surface nets: one vertex per sign-changing cell (mean of its edge crossings), one quad per
## sign-changing grid edge, wound so the front face looks at the air. Returns [verts, core, tris].
func _surface_nets(F: PackedFloat32Array, CORE: PackedFloat32Array, act: PackedByteArray) -> Array:
	var nx := _nx; var ny := _ny; var nz := _nz; var nxy := nx * ny
	var off := PackedInt32Array([0, 1, nx, nx + 1, nxy, nxy + 1, nxy + nx, nxy + nx + 1])
	var vmap := PackedInt32Array(); vmap.resize(nx * ny * nz); vmap.fill(-1)
	var verts := PackedVector3Array()
	var vcore := PackedFloat32Array()
	var tris := PackedInt32Array()
	var strides := PackedInt32Array([1, nx, nxy])
	# cells around an edge along each axis, in the cyclic order whose Godot front face looks to -axis
	var around := [PackedInt32Array([-nx - nxy, -nxy, 0, -nx]),
		PackedInt32Array([-1 - nxy, -1, 0, -nxy]),
		PackedInt32Array([-1 - nx, -nx, 0, -1])]
	var vals := PackedFloat32Array(); vals.resize(8)
	var cvals := PackedFloat32Array(); cvals.resize(8)
	var total := nx * ny * nz
	var dims := PackedInt32Array([nx, ny, nz])
	for idx in total:
		if act[idx] == 0: continue
		var fa := F[idx]
		var ijk := PackedInt32Array([idx % nx, (idx / nx) % ny, idx / nxy])
		for e6 in 6:
			var ax := e6 >> 1
			var dir := 1 if (e6 & 1) == 0 else -1
			var cv := ijk[ax] + dir
			if cv < 0 or cv >= dims[ax]: continue
			var nb := idx + strides[ax] * dir
			if dir == -1 and act[nb] == 1: continue
			if (fa < 0.0) == (F[nb] < 0.0): continue
			var lo := idx if dir == 1 else nb
			var lo_air := F[lo] < 0.0
			# the four cells round the edge must exist
			var ok := true
			for o2 in 3:
				var lv := ijk[o2] - (1 if (o2 == ax and dir == -1) else 0)
				if o2 == ax:
					if lv > dims[o2] - 2: ok = false
				elif lv < 1 or lv > dims[o2] - 2: ok = false
			if not ok: continue
			var q := PackedInt32Array([0, 0, 0, 0])
			var ar: PackedInt32Array = around[ax]
			for m in 4:
				var cell_i: int = lo + ar[m]
				var vi := vmap[cell_i]
				if vi < 0:
					var s := Vector3.ZERO; var cs := 0.0; var cnt := 0
					for e in 8:
						vals[e] = F[cell_i + off[e]]
						cvals[e] = CORE[cell_i + off[e]]
					for e in 12:
						var ea: int = EDGES[e * 2]; var eb: int = EDGES[e * 2 + 1]
						var va := vals[ea]; var vb := vals[eb]
						if (va < 0.0) == (vb < 0.0): continue
						var t := va / (va - vb)
						s += (CORNERS[ea] as Vector3).lerp(CORNERS[eb], t)
						cs += lerpf(cvals[ea], cvals[eb], t)
						cnt += 1
					var cx := cell_i % nx; var cy := (cell_i / nx) % ny; var cz := cell_i / nxy
					vi = verts.size()
					verts.append(_o + (Vector3(cx, cy, cz) + s / maxf(cnt, 1)) * cell)
					vcore.append(cs / maxf(cnt, 1))
					vmap[cell_i] = vi
				q[m] = vi
			if not lo_air:
				var t0 := q[1]; q[1] = q[3]; q[3] = t0
			if verts[q[0]].distance_squared_to(verts[q[2]]) <= verts[q[1]].distance_squared_to(verts[q[3]]):
				tris.append_array([q[0], q[1], q[2], q[0], q[2], q[3]])
			else:
				tris.append_array([q[0], q[1], q[3], q[1], q[2], q[3]])
	return [verts, vcore, tris]
