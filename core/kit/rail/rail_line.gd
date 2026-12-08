@tool
class_name RailLine
extends Node3D
## A narrow-gauge railway along a curve (docs/recipes/rail-ride.md): rails, sleepers and ballast, stone
## viaducts, lined tunnels with portals and a rock cap, halts (platform, shelter, name board, lamp, call
## post), buffer stops, signals and telegraph poles with wires. Everything is generated on load (not
## saved), the way Room and Terrain are; the data comes from one of:
##  - `line_file`: terrain/rail_<name>.json written by core/kit/rail/railbed.py from the place's
##    landform.py (the same line the landform cut the ledge, cuttings, embankments and tunnel slot for;
##    it also carries the ground across the line, the tunnels' cap heights, the halts and structures).
##  - `points` (x, rail-head y, z; a Catmull-Rom curve through them) plus `halts`, `tunnels` and
##    `viaducts` here; the ground then comes from the `terrain` node (Terrain.height_at) if set.
## Keep the node at the place's origin with no rotation: the data is in place coordinates.
## Distances along the line are `s` (m, from the first point). `side` +1 = left of the direction of
## increasing s, -1 = right. The rail head is the line's y; the car deck and platforms are `deck`
## above it. API for the car and markers: length, frame_at(s), position_at(s), ground_at(s, lateral),
## halt_list() (sorted by s), in_tunnel(s), on_viaduct(s). See core/kit/rail/line_car.gd.

const GAUGE := 1.0
const DECK := 0.5            # car deck and platform top above the rail head
const BALLAST := [Vector2(-1.65, -0.62), Vector2(-1.08, -0.21), Vector2(-0.92, -0.19), Vector2(0.92, -0.19), Vector2(1.08, -0.21), Vector2(1.65, -0.62)]
const RAIL := [Vector2(-0.045, -0.1), Vector2(-0.045, -0.09), Vector2(-0.008, -0.075), Vector2(-0.008, -0.035), Vector2(-0.028, -0.03), Vector2(-0.028, 0.0),
	Vector2(0.028, 0.0), Vector2(0.028, -0.03), Vector2(0.008, -0.035), Vector2(0.008, -0.075), Vector2(0.045, -0.09), Vector2(0.045, -0.1)]
const LINING_HW := 1.95       # tunnel bore half-width; walls to 2.55, semicircular vault to 4.5
const LINING_WALL := 2.55
const VIA_HW := 2.2           # viaduct outer half-width

@export_file("*.json") var line_file := "":
	set(v): line_file = v; _queue()
@export var points := PackedVector3Array():
	set(v): points = v; _queue()
## Explicit mode: [{"name": "Upper Halt", "s": 20.0, "side": -1, "length": 12.0, "width": 3.0}, ...]
@export var halts: Array[Dictionary] = []:
	set(v): halts = v; _queue()
## Explicit mode: named points [{"name": "mid-lake", "s": 300.0}]; the car emits passed(name) there.
@export var markers: Array[Dictionary] = []:
	set(v): markers = v; _queue()
## Explicit mode: (from_s, to_s) per tunnel / viaduct (viaduct arches 12.5 m; see `viaduct_spans`).
@export var tunnels := PackedVector2Array():
	set(v): tunnels = v; _queue()
@export var viaducts := PackedVector2Array():
	set(v): viaducts = v; _queue()
## Explicit mode: the arch span (m, pier centre to pier centre) per viaduct; missing = 12.5.
@export var viaduct_spans := PackedFloat32Array():
	set(v): viaduct_spans = v; _queue()
@export var terrain: NodePath
@export_group("Furniture")
@export var halt_scene: PackedScene = preload("res://assets/shared/prefabs/rail/halt.tscn")
@export var buffer_scene: PackedScene = preload("res://assets/shared/prefabs/rail/buffer_stop.tscn")
@export var pole_scene: PackedScene = preload("res://assets/shared/prefabs/rail/telegraph_pole.tscn")
@export var signal_scene: PackedScene = preload("res://assets/shared/prefabs/rail/signal.tscn")
@export var buffers := true:
	set(v): buffers = v; _queue()
## Telegraph poles: side (+1 left, -1 right, 0 none), metres out from the centre, spacing; skipped on
## structures and halts, the wires break there.
@export var poles_side := 1:
	set(v): poles_side = v; _queue()
@export var poles_offset := 3.4:
	set(v): poles_offset = v; _queue()
@export var pole_spacing := 42.0:
	set(v): pole_spacing = v; _queue()
## Semaphore signals: (s, side, facing) each; facing +1 faces a car coming toward increasing s.
@export var signals := PackedVector3Array():
	set(v): signals = v; _queue()
## Darken tunnel interiors with an interior ReflectionProbe (ambient colour) per tunnel.
@export var tunnel_probe := true
@export var tunnel_ambient := Color(0.035, 0.035, 0.04)
## A dim caged wall lamp every this many metres in tunnels (alternating sides; 0 = none, pitch dark but
## for the car's own lamps).
@export var tunnel_lamps := 20.0:
	set(v): tunnel_lamps = v; _queue()
@export var collision := true
@export_group("Materials")
@export var ballast_material: Material = preload("res://assets/shared/prefabs/rail/materials/ballast.tres")
@export var rail_material: Material = preload("res://assets/shared/prefabs/rail/materials/rail_rust.tres")
@export var rail_head_material: Material = preload("res://assets/shared/prefabs/rail/materials/rail_head.tres")
@export var sleeper_material: Material = preload("res://assets/shared/prefabs/rail/materials/sleeper.tres")
@export var stone_material: Material = preload("res://assets/shared/prefabs/rail/materials/stone.tres")
@export var lining_material: Material = preload("res://assets/shared/prefabs/rail/materials/lining.tres")
@export var cap_material: Material = preload("res://assets/shared/prefabs/rail/materials/cap_rock.tres")
@export var wire_material: Material = preload("res://assets/shared/prefabs/rail/materials/wire.tres")
@export_group("")

const LAMP_GLASS := preload("res://assets/shared/prefabs/rail/materials/lamp_glass.tres")

var length := 0.0
var cars: Array[Node] = []          # LineCars on this line register here (call posts find them)
var _P := PackedVector3Array()       # dense centreline, rail-head height
var _S := PackedFloat32Array()       # distance along it
var _ground: Array = []             # per point: PackedFloat32Array across _goffs (+ = left)
var _goffs := PackedFloat32Array()
var _tunnels: Array = []
var _viaducts: Array = []
var _halts: Array = []
var _markers: Array = []
var _loaded := false
var _pending := false
var _built: Node3D
var _terrain: Node

func _ready() -> void:
	_queue()

func _queue() -> void:
	_loaded = false
	if not is_inside_tree() or _pending:
		return
	_pending = true
	_build.call_deferred()

# ---------------------------------------------------------------- data
func _ensure() -> void:
	if _loaded:
		return
	_loaded = true
	_P.clear(); _S.clear(); _ground.clear(); _goffs.clear()
	_tunnels.clear(); _viaducts.clear(); _halts.clear(); _markers.clear()
	var ctrl := PackedVector3Array()
	if line_file != "":
		var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(line_file))
		if not meta is Dictionary:
			push_error("RailLine: cannot read %s" % line_file)
		else:
			for p in meta["points"]:
				_P.append(Vector3(p[0], p[1], p[2]))
			for o in meta.get("ground_offsets", []):
				_goffs.append(float(o))
			for row in meta.get("ground", []):
				_ground.append(PackedFloat32Array(row))
			for t in meta.get("tunnels", []):
				_tunnels.append(t)
			for v in meta.get("viaducts", []):
				_viaducts.append(v)
			for h in meta.get("halts", []):
				_halts.append(h)
			for m in meta.get("markers", []):
				_markers.append(m)
	elif points.size() >= 2:
		ctrl = points
		# Catmull-Rom through the control points, about 1 m apart
		for i in ctrl.size() - 1:
			var p0 := ctrl[maxi(i - 1, 0)]; var p1 := ctrl[i]; var p2 := ctrl[i + 1]; var p3 := ctrl[mini(i + 2, ctrl.size() - 1)]
			var n := maxi(1, int(p1.distance_to(p2)))
			for k in n:
				_P.append(_cr(p0, p1, p2, p3, float(k) / n))
		_P.append(ctrl[ctrl.size() - 1])
		for t in tunnels:
			_tunnels.append({"name": "tunnel", "from": t.x, "to": t.y})
		for i in viaducts.size():
			_viaducts.append({"name": "viaduct%d" % i, "from": viaducts[i].x, "to": viaducts[i].y,
				"span": viaduct_spans[i] if i < viaduct_spans.size() else 12.5})
		for h in halts:
			_halts.append(h)
		for m in markers:
			_markers.append(m)
	var acc := 0.0
	for i in _P.size():
		if i > 0:
			acc += Vector2(_P[i].x - _P[i - 1].x, _P[i].z - _P[i - 1].z).length()
		_S.append(acc)
	length = acc
	_halts.sort_custom(func(a, b): return float(a["s"]) < float(b["s"]))
	_markers.sort_custom(func(a, b): return float(a["s"]) < float(b["s"]))
	_terrain = get_node_or_null(terrain) if not terrain.is_empty() else null

static func _cr(p0: Vector3, p1: Vector3, p2: Vector3, p3: Vector3, t: float) -> Vector3:
	return 0.5 * ((2.0 * p1) + (-p0 + p2) * t + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t * t + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t * t * t)

func _seg(s: float) -> Vector2:
	var i := clampi(_S.bsearch(s, true) - 1, 0, _P.size() - 2)
	return Vector2(i, clampf((s - _S[i]) / maxf(_S[i + 1] - _S[i], 1e-6), 0.0, 1.0))

## Centreline at the rail head, in this node's space.
func position_at(s: float) -> Vector3:
	_ensure()
	if _P.size() < 2:
		return Vector3.ZERO
	s = clampf(s, 0.0, length)
	var it := _seg(s)
	var i := int(it.x)
	return _cr(_P[maxi(i - 1, 0)], _P[i], _P[i + 1], _P[mini(i + 2, _P.size() - 1)], it.y)

## Frame on the rails at s: origin at the rail head on the centreline, -Z toward increasing s, X right.
func frame_at(s: float) -> Transform3D:
	var p := position_at(s)
	var a := position_at(s - 0.6)
	var b := position_at(s + 0.6)
	if s < 0.6: a = position_at(0.0); b = position_at(1.2)
	elif s > length - 0.6: a = position_at(length - 1.2); b = position_at(length)
	var fwd := (b - a).normalized()
	var right := fwd.cross(Vector3.UP).normalized()
	var up := right.cross(fwd)
	return Transform3D(Basis(right, up, -fwd), p)

func _flat_right(s: float) -> Vector3:
	var a := position_at(maxf(s - 0.6, 0.0))
	var b := position_at(minf(s + 0.6, length))
	var fwd := Vector3(b.x - a.x, 0, b.z - a.z).normalized()
	return fwd.cross(Vector3.UP).normalized()

## Ground height at s, `lateral` m to the left (negative: right).
func ground_at(s: float, lateral := 0.0) -> float:
	_ensure()
	var p := position_at(s) - _flat_right(s) * lateral
	if not _ground.is_empty() and _goffs.size() >= 2:
		var it := _seg(clampf(s, 0.0, length))
		var i := int(it.x)
		var row_a: PackedFloat32Array = _ground[i]
		var row_b: PackedFloat32Array = _ground[mini(i + 1, _ground.size() - 1)]
		var o := clampf(lateral, _goffs[0], _goffs[_goffs.size() - 1])
		var j := clampi(_goffs.bsearch(o, true) - 1, 0, _goffs.size() - 2)
		var f := (o - _goffs[j]) / maxf(_goffs[j + 1] - _goffs[j], 1e-6)
		var ga := lerpf(row_a[j], row_a[j + 1], f)
		var gb := lerpf(row_b[j], row_b[j + 1], f)
		return lerpf(ga, gb, it.y)
	if _terrain and _terrain.has_method("height_at"):
		var lp: Vector3 = (_terrain as Node3D).to_local(to_global(p))
		return _terrain.height_at(lp.x, lp.z) + (_terrain as Node3D).global_position.y - global_position.y
	return p.y - 0.6

func halt_list() -> Array:
	_ensure()
	return _halts

## Named points along the line, sorted by s: [{"name", "s"}].
func marker_list() -> Array:
	_ensure()
	return _markers

## The tunnel or viaduct dictionaries ({"name", "from", "to", ...}).
func structures() -> Array:
	_ensure()
	return _tunnels + _viaducts

func in_tunnel(s: float, margin := 0.0) -> bool:
	_ensure()
	for t in _tunnels:
		if s >= float(t["from"]) - margin and s <= float(t["to"]) + margin:
			return true
	return false

func on_viaduct(s: float, margin := 0.0) -> bool:
	_ensure()
	for v in _viaducts:
		if s >= float(v["from"]) - margin and s <= float(v["to"]) + margin:
			return true
	return false

# ---------------------------------------------------------------- build
func _build() -> void:
	_pending = false
	_ensure()
	if is_instance_valid(_built):
		_built.free()
	_built = Node3D.new()
	_built.name = "_Built"
	add_child(_built, false, Node.INTERNAL_MODE_FRONT)
	if _P.size() < 2:
		return
	var chunk := 64.0
	var c0 := 0.0
	var k := 0
	while c0 < length - 0.01:
		var c1 := minf(c0 + chunk, length)
		_build_track(c0, c1, k)
		c0 = c1
		k += 1
	for v in _viaducts:
		_build_viaduct(float(v["from"]), float(v["to"]), str(v.get("name", "viaduct")), float(v.get("span", 12.5)), float(v.get("parapet", 0.97)))
	for t in _tunnels:
		_build_tunnel(t)
	_place_furniture()

func _body(parent: Node3D, nm: String, faces: PackedVector3Array, footstep := "") -> void:
	if not collision or faces.is_empty():
		return
	var body := StaticBody3D.new()
	body.name = nm
	if footstep != "":
		body.set_meta("footstep", footstep)
	var cs := CollisionShape3D.new()
	var shape := ConcavePolygonShape3D.new()
	shape.backface_collision = true
	shape.set_faces(faces)
	cs.shape = shape
	body.add_child(cs)
	parent.add_child(body)

func _mesh_node(parent: Node3D, nm: String, mesh: Mesh, shadows := true) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = nm
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi

## Adds a quad a-b-c-d (in order round its edge) facing `n`, flat shaded.
static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3) -> void:
	_tri(st, a, b, c, n)
	_tri(st, a, c, d, n)

static func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, n: Vector3) -> void:
	if (b - a).cross(c - a).length_squared() < 1e-12:
		return
	# Godot's front faces wind clockwise seen from the front
	if (c - a).cross(b - a).dot(n) < 0.0:
		var t := b; b = c; c = t
	st.set_normal(n); st.add_vertex(a)
	st.set_normal(n); st.add_vertex(b)
	st.set_normal(n); st.add_vertex(c)

## Extrudes a 2D profile (x right, y up, relative to the rail head) along s0..s1, flat normals from
## the profile's segments (outward = right of travel for a counter-clockwise profile).
func _extrude(st: SurfaceTool, prof: Array, s0: float, s1: float, step: float, x_off := 0.0, smooth := false) -> void:
	var n := maxi(1, int(ceil((s1 - s0) / step)))
	var prev: Array = []
	for i in n + 1:
		var s := lerpf(s0, s1, float(i) / n)
		var p := position_at(s)
		var r := _flat_right(s)
		var row: Array = []
		for q: Vector2 in prof:
			row.append(p + r * (q.x + x_off) + Vector3.UP * q.y)
		if i > 0:
			for j in prof.size() - 1:
				var d: Vector2 = prof[j + 1] - prof[j]
				var nn := Vector2(d.y, -d.x).normalized()
				var nrm := (r * nn.x + Vector3.UP * nn.y).normalized()
				if smooth:
					nrm = (nrm + Vector3.UP * 0.6).normalized()
				_quad(st, prev[j], row[j], row[j + 1], prev[j + 1], nrm)
		prev = row

func _build_track(c0: float, c1: float, k: int) -> void:
	var holder := Node3D.new()
	holder.name = "Track%02d" % k
	_built.add_child(holder)
	# ballast: profiles run counter-clockwise (right to left along the top) so normals face out
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var bal: Array = BALLAST.duplicate()
	bal.reverse()
	_extrude(st, bal, c0, c1, 2.0, 0.0, true)
	var mesh := st.commit()
	mesh.surface_set_material(0, ballast_material)
	_mesh_node(holder, "Ballast", mesh, false)
	_body(holder, "BallastBody", mesh.get_faces(), "gravel")
	# rails: sides rusty, the running surface bright
	var sides := SurfaceTool.new()
	sides.begin(Mesh.PRIMITIVE_TRIANGLES)
	var tops := SurfaceTool.new()
	tops.begin(Mesh.PRIMITIVE_TRIANGLES)
	var ccw: Array = RAIL.duplicate()
	ccw.reverse()      # right foot, up the right side, (head), down the left side
	var right_half: Array = ccw.slice(0, 6)
	var left_half: Array = ccw.slice(6, 12)
	for xo: float in [-GAUGE / 2 - 0.028, GAUGE / 2 + 0.028]:
		_extrude(sides, right_half, c0, c1, 2.0, xo)
		_extrude(sides, left_half, c0, c1, 2.0, xo)
		_extrude(tops, [Vector2(0.028, 0.0), Vector2(-0.028, 0.0)], c0, c1, 2.0, xo)
	var rm := sides.commit()
	rm.surface_set_material(0, rail_material)
	var tm := tops.commit()
	tm.surface_set_material(0, rail_head_material)
	_mesh_node(holder, "Rails", rm, false)
	_mesh_node(holder, "RailHeads", tm, false)
	# sleepers: one MultiMesh per chunk, slightly irregular
	var box := BoxMesh.new()
	box.size = Vector3(1.75, 0.13, 0.22)
	box.material = sleeper_material
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = box
	var pitch := 0.68
	var first := ceilf(c0 / pitch) * pitch
	var count := maxi(0, int(floor((c1 - first) / pitch)) + 1)
	mm.instance_count = count
	var rng := RandomNumberGenerator.new()
	rng.seed = 1000 + k
	for i in count:
		var s := first + i * pitch
		var f := frame_at(s)
		var jit := Transform3D(Basis(Vector3.UP, deg_to_rad(rng.randf_range(-2.2, 2.2))), Vector3(rng.randf_range(-0.04, 0.04), -0.165 + rng.randf_range(-0.012, 0.0), rng.randf_range(-0.03, 0.03)))
		mm.set_instance_transform(i, f * jit)
	var mmi := MultiMeshInstance3D.new()
	mmi.name = "Sleepers"
	mmi.multimesh = mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(mmi)
	# fishplates at the rail joints (every 9 m, both rails, both sides of the web)
	var plate := BoxMesh.new()
	plate.size = Vector3(0.018, 0.045, 0.5)
	plate.material = rail_material
	var pm := MultiMesh.new()
	pm.transform_format = MultiMesh.TRANSFORM_3D
	pm.mesh = plate
	var joints: Array[float] = []
	var js := ceilf(c0 / 9.0) * 9.0
	while js <= c1:
		if js > 0.5 and js < length - 0.5:
			joints.append(js)
		js += 9.0
	pm.instance_count = joints.size() * 4
	var n := 0
	for j in joints:
		var f := frame_at(j)
		for xo: float in [-GAUGE / 2 - 0.028, GAUGE / 2 + 0.028]:
			for side: float in [-1.0, 1.0]:
				pm.set_instance_transform(n, f * Transform3D(Basis(), Vector3(xo + side * 0.017, -0.06, 0)))
				n += 1
	var pmi := MultiMeshInstance3D.new()
	pmi.name = "Fishplates"
	pmi.multimesh = pm
	pmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	holder.add_child(pmi)

# ---------------------------------------------------------------- viaduct
func _gmin(s: float, half: float) -> float:
	var g := INF
	for o in [-half, -half * 0.5, 0.0, half * 0.5, half]:
		g = minf(g, ground_at(s, o))
	return g

func _build_viaduct(s0: float, s1: float, nm: String, span := 12.5, ph := 0.97) -> void:
	var holder := Node3D.new()
	holder.name = "Viaduct_" + nm.validate_node_name()
	_built.add_child(holder)
	# at an end of the line the viaduct stops in a solid end pier instead of an abutment in a bank
	var open0 := s0 < 6.5
	var open1 := s1 > length - 6.5
	if open0: s0 = 0.0
	if open1: s1 = length
	var e0 := s0 if open0 else s0 - 6.0
	var e1 := s1 if open1 else s1 + 6.0
	var a0 := s0 + (3.0 if open0 else 2.5)
	var a1 := s1 - (3.0 if open1 else 2.5)
	var pier := clampf(span * 0.16, 1.1, 2.0)
	var n := maxi(1, int(round((a1 - a0 + pier) / span)))
	var r := (a1 - a0 - (n - 1) * pier) / (2.0 * n)
	var crown_t := clampf(r * 0.16, 0.45, 0.9)
	# underside profile along s: (s, absolute y)
	var under: Array[Vector2] = []
	var arcs: Array = []    # [mid, spring, r]
	under.append(Vector2(e0, _gmin(e0, VIA_HW) - (1.5 if open0 else 1.0)))
	under.append(Vector2(a0, _gmin(a0, VIA_HW) - 1.5))
	for k in n:
		var sa := a0 + k * (2.0 * r + pier)
		var sb := sa + 2.0 * r
		var mid := sa + r
		var spring := position_at(mid).y - 0.62 - crown_t - r
		arcs.append([mid, spring, r])
		under.append(Vector2(sa, spring))
		for j in range(1, 24):
			var th := PI - PI * j / 24.0
			under.append(Vector2(mid + r * cos(th), spring + r * sin(th)))
		under.append(Vector2(sb, spring))
		if k < n - 1:
			var g := _gmin(sb + pier * 0.5, VIA_HW + 0.5) - 1.5
			under.append(Vector2(sb, g))
			under.append(Vector2(sb + pier, g))
	under.append(Vector2(a1, _gmin(a1, VIA_HW) - 1.5))
	under.append(Vector2(e1, _gmin(e1, VIA_HW) - (1.5 if open1 else 1.0)))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# side walls (spandrels, pier and abutment faces) from the deck down to the underside
	for side: float in [-1.0, 1.0]:
		for i in under.size() - 1:
			var u0: Vector2 = under[i]
			var u1: Vector2 = under[i + 1]
			var p0 := position_at(u0.x); var p1 := position_at(u1.x)
			var r0 := _flat_right(u0.x); var r1 := _flat_right(u1.x)
			var t0 := Vector3(p0.x, p0.y - 0.62, p0.z) + r0 * side * VIA_HW
			var t1 := Vector3(p1.x, p1.y - 0.62, p1.z) + r1 * side * VIA_HW
			var b0 := Vector3(t0.x, u0.y, t0.z)
			var b1 := Vector3(t1.x, u1.y, t1.z)
			_quad(st, t0, t1, b1, b0, (r0 + r1).normalized() * side)
	# underside: arch soffits and pier faces, across the full width
	for i in under.size() - 1:
		var u0: Vector2 = under[i]
		var u1: Vector2 = under[i + 1]
		var p0 := position_at(u0.x); var p1 := position_at(u1.x)
		var r0 := _flat_right(u0.x); var r1 := _flat_right(u1.x)
		var fwd := Vector3(p1.x - p0.x, 0, p1.z - p0.z)
		if fwd.length() < 1e-4:
			fwd = Vector3(-r0.z, 0, r0.x)   # a vertical face: along the line
			fwd = fwd * signf(fwd.dot(position_at(u0.x + 0.5) - position_at(u0.x - 0.5)))
		fwd = fwd.normalized()
		var d := Vector2(u1.x - u0.x, u1.y - u0.y)
		var nn := Vector2(d.y, -d.x).normalized()
		var nrm := (fwd * nn.x + Vector3.UP * nn.y).normalized()
		var l0 := Vector3(p0.x, u0.y, p0.z) - r0 * VIA_HW
		var q0 := Vector3(p0.x, u0.y, p0.z) + r0 * VIA_HW
		var l1 := Vector3(p1.x, u1.y, p1.z) - r1 * VIA_HW
		var q1 := Vector3(p1.x, u1.y, p1.z) + r1 * VIA_HW
		_quad(st, l0, q0, q1, l1, nrm)
	# arch rings: a voussoir band standing 7 cm proud round each arch, both faces
	for a in arcs:
		var mid: float = a[0]; var spring: float = a[1]; var rr: float = a[2]
		for side: float in [-1.0, 1.0]:
			var steps := 24
			for j in steps:
				var th0 := PI - PI * j / steps
				var th1 := PI - PI * (j + 1) / steps
				var pts: Array = []
				for th: float in [th0, th1]:
					for rad: float in [rr, rr + 0.62]:
						var s := mid + rad * cos(th)
						var p := position_at(s)
						var rv := _flat_right(s)
						pts.append(Vector3(p.x, spring + rad * sin(th), p.z) + rv * side * (VIA_HW + 0.07))
				var rv0 := _flat_right(mid + rr * cos(th0))
				_quad(st, pts[0], pts[2], pts[3], pts[1], rv0 * side)
				# outer edge of the band
				var o0: Vector3 = pts[1]; var o1: Vector3 = pts[3]
				var o0i := o0 - rv0 * side * 0.07; var o1i := o1 - rv0 * side * 0.07
				var radial := Vector3(cos((th0 + th1) * 0.5), sin((th0 + th1) * 0.5), 0)
				var fw := (position_at(mid + 0.5) - position_at(mid - 0.5))
				fw.y = 0
				var out_n := (fw.normalized() * radial.x + Vector3.UP * radial.y).normalized()
				_quad(st, o0, o1, o1i, o0i, out_n)
	# deck between the parapets (the ballast runs over it)
	_extrude(st, [Vector2(VIA_HW - 0.35, -0.62), Vector2(-VIA_HW + 0.35, -0.62)], e0, e1, 1.0)
	# parapets with coping and a string course (counter-clockwise profile; the right one mirrored)
	# ph = coping top over the rail head: a wall (0.97) or a low kerb of blocks (0.3-0.4)
	var inner := -1.85 if ph > 0.6 else -1.75
	var left := [Vector2(inner, -0.62), Vector2(inner, ph - 0.12), Vector2(inner + 0.08, ph - 0.12), Vector2(inner + 0.08, ph),
		Vector2(-2.28, ph), Vector2(-2.28, ph - 0.12), Vector2(-2.2, ph - 0.12), Vector2(-2.2, -0.5),
		Vector2(-2.34, -0.56), Vector2(-2.34, -0.86), Vector2(-2.2, -0.92)]
	var right: Array = []
	for i in range(left.size() - 1, -1, -1):
		right.append(Vector2(-left[i].x, left[i].y))
	# parapets, with a gap beside each halt on piers (its platform takes the place of the wall)
	var caps: Array = []
	for sd: float in [-1, 1]:
		var cuts: Array[Vector2] = []
		for h in _halts:
			if bool(h.get("piers", false)) and int(h.get("side", -1)) == sd:
				var hl := float(h.get("length", 12.0)) * 0.5 + 0.2
				cuts.append(Vector2(float(h["s"]) - hl, float(h["s"]) + hl))
		var runs: Array[Vector2] = [Vector2(e0, e1)]
		for c in cuts:
			var nr: Array[Vector2] = []
			for run in runs:
				if c.y <= run.x or c.x >= run.y:
					nr.append(run)
				else:
					if c.x > run.x + 0.3: nr.append(Vector2(run.x, c.x))
					if c.y < run.y - 0.3: nr.append(Vector2(c.y, run.y))
			runs = nr
		for run in runs:
			# side -1 = the right of increasing s: X+ (the `right` profile); +1 the left
			_extrude(st, left if sd > 0 else right, run.x, run.y, 1.0)
			caps.append([run.x, -1.0, sd]); caps.append([run.y, 1.0, sd])
	# parapet end caps
	for se in caps:
		var s: float = se[0]
		var p := position_at(s)
		var rv := _flat_right(s)
		var fw := Vector3(-rv.z, 0, rv.x)
		fw = fw * signf(fw.dot(position_at(minf(s + 0.5, length)) - position_at(maxf(s - 0.5, 0.0))))
		var sd := -float(se[2])   # halt side +1 (left) is -X
		var a := p + rv * sd * -inner + Vector3.UP * -0.62
		var b := p + rv * sd * 2.2 + Vector3.UP * -0.62
		_quad(st, a, b, b + Vector3.UP * (ph + 0.62), a + Vector3.UP * (ph + 0.62), fw * float(se[1]))
	var mesh := st.commit()
	mesh.surface_set_material(0, stone_material)
	_mesh_node(holder, "Masonry", mesh, true)
	_body(holder, "MasonryBody", mesh.get_faces(), "stone")

# ---------------------------------------------------------------- tunnel
func _lining_profile() -> Array:
	# clockwise round the bore (left foot, up, over the crown, down): inward normal = right of travel
	var prof: Array = [Vector2(-LINING_HW, -0.75)]
	for j in 21:
		var th := PI - PI * j / 20.0
		prof.append(Vector2(LINING_HW * cos(th), LINING_WALL + LINING_HW * sin(th)))
	prof.append(Vector2(LINING_HW, -0.75))
	prof.insert(1, Vector2(-LINING_HW, LINING_WALL))
	return prof

func _build_tunnel(t: Dictionary) -> void:
	var s0 := float(t["from"])
	var s1 := float(t["to"])
	var holder := Node3D.new()
	holder.name = "Tunnel_" + str(t.get("name", "tunnel")).validate_node_name()
	_built.add_child(holder)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	_extrude(st, _lining_profile(), s0 - 0.6, s1 + 0.6, 1.0)
	var mesh := st.commit()
	mesh.surface_set_material(0, lining_material)
	# both faces cast: from outside the tube's faces are back faces, and single-sided shadows let a low sun
	# through the far wall onto the near one
	_mesh_node(holder, "Lining", mesh, true).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	_body(holder, "LiningBody", mesh.get_faces(), "stone")
	# cap over the slot: the hill as it was, raised to clear the lining
	var cap: Dictionary = t.get("cap", {})
	var heights: Array = cap.get("heights", [])
	var cap_tops: Array[float] = [0.0, 0.0]
	if not heights.is_empty():
		var offs: Array = cap["offsets"]
		var ss: Array = cap["s"]
		var cs := SurfaceTool.new()
		cs.begin(Mesh.PRIMITIVE_TRIANGLES)
		var grid: Array = []
		for ri in ss.size():
			var s := clampf(float(ss[ri]), s0 - 0.55, s1 + 0.55)
			var p := position_at(s)
			var rv := _flat_right(s)
			var row: Array = []
			for oi in offs.size():
				var o := float(offs[oi])
				var y := float(heights[ri][oi]) + 0.14
				if absf(o) <= LINING_HW + 1.6:
					y = maxf(y, p.y + LINING_WALL + LINING_HW + 0.9)
				if oi == 0 or oi == offs.size() - 1:
					y -= 0.9
				row.append(Vector3(p.x, y, p.z) - rv * o)
			grid.append(row)
		for ri in grid.size() - 1:
			for oi in offs.size() - 1:
				var a: Vector3 = grid[ri][oi]; var b: Vector3 = grid[ri][oi + 1]
				var c: Vector3 = grid[ri + 1][oi + 1]; var d: Vector3 = grid[ri + 1][oi]
				var nrm := (b - a).cross(d - a).normalized()
				if nrm.y < 0: nrm = -nrm
				_quad(cs, a, b, c, d, nrm)
		cs.index()
		cs.generate_normals()
		var cm := cs.commit()
		cm.surface_set_material(0, cap_material)
		_mesh_node(holder, "Cap", cm, true)
		_body(holder, "CapBody", cm.get_faces(), "stone")
		for e in 2:
			var row: Array = heights[0 if e == 0 else heights.size() - 1]
			var top := -INF
			for oi in offs.size():
				if absf(float(offs[oi])) <= 5.5:
					top = maxf(top, float(row[oi]))
			cap_tops[e] = top
	# portals
	var ps := SurfaceTool.new()
	ps.begin(Mesh.PRIMITIVE_TRIANGLES)
	for e in 2:
		var s := s0 if e == 0 else s1
		var outward := -1.0 if e == 0 else 1.0
		var top := position_at(s).y + 6.4
		if cap_tops[e] > -INF and cap_tops[e] != 0.0:
			top = clampf(cap_tops[e] + 0.6, position_at(s).y + 6.4, position_at(s).y + 14.0)
		_portal(ps, s + outward * 0.6, outward, top - position_at(s).y)
	var pm := ps.commit()
	pm.surface_set_material(0, stone_material)
	_mesh_node(holder, "Portals", pm, true)
	_body(holder, "PortalBody", pm.get_faces(), "stone")
	if tunnel_probe and not Engine.is_editor_hint():
		var a := position_at(s0)
		var b := position_at(s1)
		var probe := ReflectionProbe.new()
		probe.name = "Dark"
		var mid := (a + b) * 0.5
		var dir := Vector3(b.x - a.x, 0, b.z - a.z)
		# the probe box covers the bore along the chord, plus the curve's bulge
		var sag := 0.0
		for i in 9:
			var p := position_at(lerpf(s0, s1, i / 8.0))
			sag = maxf(sag, absf((p - a).cross(dir.normalized()).y))
		probe.size = Vector3(2.0 * (LINING_HW + sag) + 0.6, LINING_WALL + LINING_HW + 1.6, dir.length() + 1.0)
		probe.interior = true
		probe.ambient_mode = ReflectionProbe.AMBIENT_COLOR
		probe.ambient_color = tunnel_ambient
		probe.ambient_color_energy = 1.0
		probe.intensity = 0.25
		probe.blend_distance = 5.0
		probe.update_mode = ReflectionProbe.UPDATE_ONCE
		probe.max_distance = 30.0
		holder.add_child(probe)
		probe.global_transform = global_transform * Transform3D(Basis.looking_at(-dir.normalized(), Vector3.UP), mid + Vector3.UP * (LINING_WALL + LINING_HW + 0.6) * 0.5 - Vector3.UP * 0.5)

	if tunnel_lamps > 0.0:
		_tunnel_lamps(holder, s0, s1)

## Small caged wall lamps along a bore, alternating sides, unshadowed: the lining takes no sky light.
func _tunnel_lamps(holder: Node3D, s0: float, s1: float) -> void:
	var n := int(floor((s1 - s0) / tunnel_lamps))
	if n < 1:
		return
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var gl := SurfaceTool.new()
	gl.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pad := (s1 - s0 - (n - 1) * tunnel_lamps) * 0.5
	for i in n:
		var s := s0 + pad + i * tunnel_lamps
		var sd := 1.0 if i % 2 == 0 else -1.0
		var f := _flat_frame(s)
		var at := f * Vector3(sd * (LINING_HW - 0.12), LINING_WALL - 0.2, 0)
		var back := f.basis * Vector3(sd, 0, 0)
		var bracket := BoxMesh.new()
		bracket.size = Vector3(0.24, 0.05, 0.08)
		st.append_from(bracket, 0, Transform3D(f.basis, at + back * 0.0 + Vector3.UP * 0.14))
		var cage := BoxMesh.new()
		cage.size = Vector3(0.14, 0.2, 0.14)
		gl.append_from(cage, 0, Transform3D(f.basis, at - back * 0.06))
		var l := OmniLight3D.new()
		l.name = "TunnelLamp%d" % i
		l.light_color = Color(1.0, 0.72, 0.42)
		l.light_energy = 2.6
		l.omni_range = 8.0
		l.omni_attenuation = 1.0
		l.shadow_enabled = false
		l.position = at - back * 0.25
		holder.add_child(l)
	var m := st.commit()
	m.surface_set_material(0, wire_material)
	_mesh_node(holder, "LampBrackets", m, false)
	var gm := gl.commit()
	gm.surface_set_material(0, LAMP_GLASS)
	_mesh_node(holder, "LampGlass", gm, false)

## One portal at s: a masonry face (outward = +1 toward increasing s) `height` m over the rail head, the
## bore's arch with a voussoir ring, a coping, and wing walls running out along the cutting.
func _portal(st: SurfaceTool, s: float, outward: float, height: float) -> void:
	var f := frame_at(s)
	var face := f.origin
	var rv := _flat_right(s)
	var fw := Vector3(-rv.z, 0, rv.x)
	fw = (fw * signf(fw.dot(-f.basis.z))).normalized()
	var n := fw * outward
	var wp := 6.2
	var base := -1.6
	var y0 := f.origin.y
	var P := func(x: float, y: float, d: float) -> Vector3:
		return Vector3(face.x, y0 + y, face.z) + rv * x + n * d
	# left and right piers of the face
	_quad(st, P.call(-wp, base, 0.0), P.call(-LINING_HW, base, 0.0), P.call(-LINING_HW, LINING_WALL, 0.0), P.call(-wp, LINING_WALL, 0.0), n)
	_quad(st, P.call(LINING_HW, base, 0.0), P.call(wp, base, 0.0), P.call(wp, LINING_WALL, 0.0), P.call(LINING_HW, LINING_WALL, 0.0), n)
	# above the springing: rays from the arch centre to the face's outline
	var cy := LINING_WALL
	var ca := atan2(height - cy, -wp)
	var cb := atan2(height - cy, wp)
	var angles: Array[float] = []
	for j in 25:
		angles.append(PI - PI * j / 24.0)
	angles.append(ca); angles.append(cb)
	angles.sort()
	angles.reverse()
	var prev_in := Vector2.ZERO
	var prev_out := Vector2.ZERO
	for i in angles.size():
		var th := angles[i]
		var dirv := Vector2(cos(th), sin(th))
		var pin := Vector2(LINING_HW * dirv.x, cy + LINING_HW * dirv.y)
		var tx := INF
		if absf(dirv.x) > 1e-6:
			tx = wp / absf(dirv.x)
		var ty := INF
		if dirv.y > 1e-6:
			ty = (height - cy) / dirv.y
		var tt := minf(tx, ty)
		var pout := Vector2(dirv.x * tt, cy + dirv.y * tt)
		if th >= PI - 1e-4: pout = Vector2(-wp, cy)
		if th <= 1e-4: pout = Vector2(wp, cy)
		if i > 0:
			_quad(st, P.call(prev_in.x, prev_in.y, 0.0), P.call(pin.x, pin.y, 0.0), P.call(pout.x, pout.y, 0.0), P.call(prev_out.x, prev_out.y, 0.0), n)
		prev_in = pin
		prev_out = pout
	# voussoir ring round the bore, 8 cm proud
	for j in 20:
		var th0 := PI - PI * j / 20.0
		var th1 := PI - PI * (j + 1) / 20.0
		var a0: Vector3 = P.call(LINING_HW * cos(th0), cy + LINING_HW * sin(th0), 0.08)
		var a1: Vector3 = P.call(LINING_HW * cos(th1), cy + LINING_HW * sin(th1), 0.08)
		var b0: Vector3 = P.call((LINING_HW + 0.6) * cos(th0), cy + (LINING_HW + 0.6) * sin(th0), 0.08)
		var b1: Vector3 = P.call((LINING_HW + 0.6) * cos(th1), cy + (LINING_HW + 0.6) * sin(th1), 0.08)
		_quad(st, a0, a1, b1, b0, n)
		var mid := (th0 + th1) * 0.5
		var rad := (rv * cos(mid) + Vector3.UP * sin(mid)).normalized()
		_quad(st, b0, b1, b1 - n * 0.08, b0 - n * 0.08, rad)
		_quad(st, a0, a1, a1 - n * 0.08, a0 - n * 0.08, -rad)
	# coping along the top, and the face's side edges (1 m thick)
	_quad(st, P.call(-wp - 0.15, height, 0.18), P.call(wp + 0.15, height, 0.18), P.call(wp + 0.15, height + 0.32, 0.18), P.call(-wp - 0.15, height + 0.32, 0.18), n)
	_quad(st, P.call(-wp - 0.15, height + 0.32, 0.18), P.call(wp + 0.15, height + 0.32, 0.18), P.call(wp + 0.15, height + 0.32, -1.2), P.call(-wp - 0.15, height + 0.32, -1.2), Vector3.UP)
	_quad(st, P.call(-wp - 0.15, height, 0.18), P.call(wp + 0.15, height, 0.18), P.call(wp + 0.15, height, 0.0), P.call(-wp - 0.15, height, 0.0), Vector3.DOWN)
	for sd: float in [-1.0, 1.0]:
		_quad(st, P.call(sd * wp, base, 0.0), P.call(sd * wp, height, 0.0), P.call(sd * wp, height, -1.2), P.call(sd * wp, base, -1.2), rv * sd)
		_quad(st, P.call(sd * (wp + 0.15), height, 0.0), P.call(sd * (wp + 0.15), height + 0.32, 0.18), P.call(sd * (wp + 0.15), height + 0.32, -1.2), P.call(sd * (wp + 0.15), height, -1.2), rv * sd)
	# wing walls out along the cutting, stepping down from the face
	var run := 8.0
	var steps := 8
	for sd: float in [-1.0, 1.0]:
		var prev_a := Vector3.ZERO
		var prev_b := Vector3.ZERO
		var prev_t := Vector3.ZERO
		for k in steps + 1:
			var sk := s + outward * run * k / steps
			var pk := position_at(sk)
			var rk := _flat_right(sk)
			var lat := wp - 0.9 - 0.15 * k / steps
			# the top follows the cutting's side just behind the wall (the ground table is the cut ground)
			var h := clampf(ground_at(sk, -sd * (lat + 0.8)) - pk.y + 0.45, 0.8, height - 0.3)
			var a := Vector3(pk.x, pk.y + base, pk.z) + rk * sd * lat
			var b := Vector3(pk.x, pk.y + h, pk.z) + rk * sd * lat
			var tb := b + rk * sd * 0.7
			if k > 0:
				_quad(st, prev_a, a, b, prev_b, -rk * sd)
				_quad(st, prev_b, b, tb, prev_t, Vector3.UP)
			prev_a = a; prev_b = b; prev_t = tb

# ---------------------------------------------------------------- halts, buffers, poles, signals
func _place_furniture() -> void:
	var furn := Node3D.new()
	furn.name = "Furniture"
	_built.add_child(furn)
	var ranges: Array = []     # (from, to) where poles don't stand
	for v in _viaducts:
		ranges.append(Vector2(float(v["from"]) - 8.0, float(v["to"]) + 8.0))
	for t in _tunnels:
		ranges.append(Vector2(float(t["from"]) - 14.0, float(t["to"]) + 14.0))
	for h in _halts:
		var s := float(h["s"])
		var side := int(h.get("side", -1))
		var node: Node3D = halt_scene.instantiate()
		node.name = "Halt_" + str(h["name"]).validate_node_name()
		if "title" in node: node.title = str(h["name"])
		if "length" in node: node.length = float(h.get("length", 12.0))
		if "width" in node: node.width = float(h.get("width", 3.0))
		if "line_s" in node: node.line_s = s
		if "piers" in node: node.piers = bool(h.get("piers", false))
		if "side" in node: node.side = side
		if "line" in node: node.line = self
		var f := _flat_frame(s)
		if side > 0:
			f.basis = f.basis * Basis(Vector3.UP, PI)
		node.transform = f
		furn.add_child(node)
		furn.add_child(_nav_deck(s, side, str(h["name"])))
		var hl := float(h.get("length", 12.0))
		ranges.append(Vector2(s - hl / 2 - 10.0, s + hl / 2 + 10.0))
	if buffers and buffer_scene:
		for e in 2:
			var b: Node3D = buffer_scene.instantiate()
			b.name = "BufferStop%d" % e
			var s := 1.2 if e == 0 else length - 1.2
			var f := _flat_frame(s)
			if e == 0:
				f.basis = f.basis * Basis(Vector3.UP, PI)
			b.transform = f
			furn.add_child(b)
	if poles_side != 0 and pole_scene and pole_spacing > 4.0:
		var tops: Array = []      # per pole: Array of wire points, or null at a break
		var s := pole_spacing * 0.5
		var lat := poles_offset * signf(poles_side)
		while s < length - 2.0:
			var skip := false
			for r: Vector2 in ranges:
				if s >= r.x and s <= r.y:
					skip = true
			if skip:
				if tops.size() > 0 and tops[tops.size() - 1] != null:
					tops.append(null)
			else:
				var pole: Node3D = pole_scene.instantiate()
				var f := _flat_frame(s)
				var p := f.origin - f.basis.x * lat
				p.y = ground_at(s, lat) - 0.05
				f.origin = p
				pole.transform = f
				pole.name = "Pole%03d" % tops.size()
				furn.add_child(pole)
				var pts: Array = []
				for x: float in [-0.55, -0.25, 0.25, 0.55]:
					pts.append(f * Vector3(x, 6.36, 0))
				tops.append(pts)
			s += pole_spacing
		_wires(furn, tops)
	if signal_scene:
		var i := 0
		for sg in signals:
			var node: Node3D = signal_scene.instantiate()
			var f := _flat_frame(sg.x)
			var lat := 2.3 * signf(sg.y if sg.y != 0 else 1.0)
			var p := f.origin - f.basis.x * lat
			p.y = minf(ground_at(sg.x, lat), f.origin.y - 0.55)
			f.origin = p
			if sg.z > 0:
				f.basis = f.basis * Basis(Vector3.UP, PI)
			node.transform = f
			node.name = "Signal%d" % i
			i += 1
			furn.add_child(node)

## A level frame at s (no grade pitch): -Z toward increasing s.
## A collider only the navmesh sees (layer 20, mask 0: the player, rays and the car pass through it): the
## car's deck as it stands docked at a halt, its gate open toward the platform and bridged to its edge. The
## ghost's gate is 2 m wide where the car's is 1.6: after the navmesh's 0.5 m erosion the route keeps to
## the middle 1 m, where the player's capsule (r 0.3) clears the car's real gate posts. `wander walk` bakes its navmesh once, with the car at one halt; this lets a route board at every
## halt. It has no effect on play.
const NAV_LAYER := 1 << 19

func _nav_deck(s: float, side: int, nm: String) -> StaticBody3D:
	var b := StaticBody3D.new()
	b.name = "NavDeck_" + nm.validate_node_name()
	b.collision_layer = NAV_LAYER
	b.collision_mask = 0
	b.transform = frame_at(s) * Transform3D(Basis(), Vector3(0, DECK, 0))
	var w := 0.86
	var l := 1.72
	var gx := w if side < 0 else -w     # the open gate: +X (R) for a halt on the right (side -1)
	_nav_box(b, Vector3(2 * w, 0.12, 2 * l), Vector3(0, -0.06, 0))
	_nav_box(b, Vector3(0.22, 0.12, 2.0), Vector3(gx + signf(gx) * 0.11, -0.06, 0))
	_nav_box(b, Vector3(0.08, 1.05, 2 * l), Vector3(-gx, 0.52, 0))
	for e: float in [-1.0, 1.0]:
		_nav_box(b, Vector3(2 * w, 1.05, 0.08), Vector3(0, 0.52, e * (l - 0.04)))
		_nav_box(b, Vector3(0.08, 1.05, l - 1.0), Vector3(gx, 0.52, e * (1.0 + (l - 1.0) / 2)))
	_nav_box(b, Vector3(1.3, 0.6, 0.62), Vector3(0, 0.3, l - 0.39))
	return b

func _nav_box(b: StaticBody3D, size: Vector3, at: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	cs.position = at
	b.add_child(cs)

func _flat_frame(s: float) -> Transform3D:
	var r := _flat_right(s)
	var fwd := Vector3(-r.z, 0, r.x)
	return Transform3D(Basis(r, Vector3.UP, -fwd), position_at(s)) if fwd.dot(position_at(minf(s + 0.5, length)) - position_at(maxf(s - 0.5, 0.0))) > 0 else Transform3D(Basis(r, Vector3.UP, fwd), position_at(s))

func _wires(parent: Node3D, tops: Array) -> void:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_LINES)
	var any := false
	for i in tops.size() - 1:
		if tops[i] == null or tops[i + 1] == null:
			continue
		var a: Array = tops[i]
		var b: Array = tops[i + 1]
		for w in a.size():
			var p0: Vector3 = a[w]
			var p1: Vector3 = b[w]
			var span := p0.distance_to(p1)
			var sag := 0.22 * pow(span / 40.0, 2.0)
			var segs := 12
			for k in segs:
				var t0 := float(k) / segs
				var t1 := float(k + 1) / segs
				st.add_vertex(p0.lerp(p1, t0) + Vector3.DOWN * sag * 4.0 * t0 * (1.0 - t0))
				st.add_vertex(p0.lerp(p1, t1) + Vector3.DOWN * sag * 4.0 * t1 * (1.0 - t1))
			any = true
	if not any:
		return
	var m := st.commit()
	m.surface_set_material(0, wire_material)
	_mesh_node(parent, "Wires", m, false)
