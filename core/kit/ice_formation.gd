@tool
class_name IceFormation
extends Node3D
## Geometric ice formation, built at load from a seed (one mesh, one draw call, trimesh collision).
## Origin = centre of its footprint on the floor (y = 0); everything is buried 0.5 m below it.
## kinds:
##  columns   hexagonal basalt-like columns on a hex grid, heights falling off from the back (-Z)
##            to the front (+Z) like a stair cascade. The faces between neighbours are blue where they
##            are exposed above a shorter neighbour (blue deep in the cracks); `core_fraction` of the
##            inner columns are entirely blue core.
##  crystals  a cluster of big faceted crystals (irregular hexagonal prisms with pointed tips) leaning
##            outward from a common root; blue at the roots and up one face of some crystals.
##  terrace   stacked flat-topped ledges stepping up toward -Z (top of level i = (i+1) * step_height,
##            exactly flat, for stairs/ladders from the catwalk kit), with faceted fronts.
## Use the presets in assets/shared/props/ice/ or set the parameters; material = ice_white.tres.

@export_enum("columns", "crystals", "terrace") var kind := "columns":
	set(v): kind = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
## Footprint radius (m); x/z stretch via `stretch`.
@export var radius := 3.0:
	set(v): radius = v; _queue()
@export var stretch := Vector2(1, 1):
	set(v): stretch = v; _queue()
## Tallest piece (m) and shortest piece (m).
@export var height := 5.0:
	set(v): height = v; _queue()
@export var min_height := 0.5:
	set(v): min_height = v; _queue()
## columns: hex circumradius (m). crystals: thickness relative to length.
@export var piece_size := 0.55:
	set(v): piece_size = v; _queue()
## crystals: how many.
@export var count := 6:
	set(v): count = v; _queue()
## columns: 0 = dome (tallest in the middle), 1 = cascade rising toward -Z.
@export_range(0.0, 1.0) var cascade := 0.6:
	set(v): cascade = v; _queue()
## crystals: max lean from vertical (degrees). (Columns stay parallel: rotate the node to tilt them.)
@export var lean := 30.0:
	set(v): lean = v; _queue()
@export_range(0.0, 1.0) var core_fraction := 0.2:
	set(v): core_fraction = v; _queue()
## terrace: number of levels and their rise (m).
@export var levels := 3:
	set(v): levels = v; _queue()
@export var step_height := 0.9:
	set(v): step_height = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
@export var cast_shadows := true:
	set(v): cast_shadows = v; _queue()
## Render layers of the mesh (match the IceCave's `visual_layers` underground).
@export_flags_3d_render var visual_layers := 1:
	set(v): visual_layers = v; _queue()
@export var footstep := "snow"

const BURY := 0.5
const BLUE := 0.08    # COLOR.r for full core

var _queued := false
var _rng := RandomNumberGenerator.new()

func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

func _c(r: float) -> Color:
	return Color(clampf(r, 0.0, 1.0), 1.0, 1.0)

func _rebuild() -> void:
	_queued = false
	for ch in get_children(true):
		if ch.has_meta("_ice"): ch.free()
	_rng.seed = hash(seed * 7919 + kind.hash())
	var m := IceMesh.new()
	match kind:
		"columns": _columns(m)
		"crystals": _crystals(m)
		"terrace": _terrace(m)
	var cast := GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var mi := m.attach(self, "_Mesh", material, footstep, cast)
	mi.layers = visual_layers
	mi.set_meta("_ice", true)

# --- columns ---------------------------------------------------------------------------------
func _columns(m: IceMesh) -> void:
	var r := piece_size
	var gap := 0.035
	var pitch := sqrt(3.0) * r + gap
	var cols := {}   # Vector2i -> {c: Vector3, h: float, core: bool}
	var n := ceili(radius * maxf(stretch.x, stretch.y) / pitch) + 1
	for q in range(-n * 2, n * 2 + 1):
		for s in range(-n * 2, n * 2 + 1):
			var cx := pitch * (q + s * 0.5)
			var cz := pitch * s * sqrt(3.0) / 2.0
			var d := Vector2(cx / stretch.x, cz / stretch.y).length() / radius
			if d > 1.0: continue
			if d > 0.7 and _rng.randf() < (d - 0.7) * 2.0: continue   # ragged edge
			var dome := 1.0 - d
			var casc := clampf(0.5 - cz / (radius * stretch.y) * 0.6, 0.0, 1.0)
			var f := lerpf(dome, casc * (1.0 - d * 0.35), cascade)
			f = clampf(f * _rng.randf_range(0.7, 1.15), 0.0, 1.0)
			var h := lerpf(min_height, height, pow(f, 1.3))
			cols[Vector2i(q, s)] = {"c": Vector3(cx, 0, cz), "h": h, "core": false}
	var dirs := [Vector2i(1, 0), Vector2i(0, 1), Vector2i(-1, 1), Vector2i(-1, 0), Vector2i(0, -1), Vector2i(1, -1)]
	for key in cols:
		var full := true
		for dv in dirs:
			if not cols.has(key + dv): full = false
		if _rng.randf() < core_fraction * (1.0 if full else 0.4):
			cols[key]["core"] = true
	# cores sit a little below their lowest neighbour, so the blue reads as a pit in the white
	for key in cols:
		if not cols[key]["core"]: continue
		var low := INF
		for dv in dirs:
			if cols.has(key + dv) and not cols[key + dv]["core"]:
				low = minf(low, cols[key + dv]["h"])
		if low < INF:
			cols[key]["h"] = maxf(minf(cols[key]["h"], low - _rng.randf_range(0.1, 0.45)), min_height * 0.4)
	for key in cols:
		var col: Dictionary = cols[key]
		_hex(m, col, key, cols, dirs, r)

func _hex(m: IceMesh, col: Dictionary, key: Vector2i, cols: Dictionary, dirs: Array, r: float) -> void:
	var c: Vector3 = col["c"]; var h: float = col["h"]; var core: bool = col["core"]
	var cap_tilt := Vector2(_rng.randf_range(-0.12, 0.12), _rng.randf_range(-0.12, 0.12))
	var bot: Array[Vector3] = []; var top: Array[Vector3] = []
	for k in 6:
		var a := deg_to_rad(30.0 + 60.0 * k)
		var off := Vector3(cos(a), 0, sin(a)) * r
		bot.append(c + off + Vector3(0, -BURY, 0))
		var ty := h + off.x * cap_tilt.x + off.z * cap_tilt.y + _rng.randf_range(-0.03, 0.03)
		top.append(c + off + Vector3(0, ty, 0))
	# sides: face k lies between vertex k and k+1; its neighbour is in direction (60 + 60k) deg
	var nb_dirs := {60: Vector2i(0, 1), 120: Vector2i(-1, 1), 180: Vector2i(-1, 0), 240: Vector2i(0, -1), 300: Vector2i(1, -1), 0: Vector2i(1, 0)}
	for k in 6:
		var ang := (60 + 60 * k) % 360
		var out := Vector3(cos(deg_to_rad(ang)), 0, sin(deg_to_rad(ang)))
		var nkey: Vector2i = key + nb_dirs[ang]
		var b0: Vector3 = bot[k]; var b1: Vector3 = bot[(k + 1) % 6]
		var t0: Vector3 = top[k]; var t1: Vector3 = top[(k + 1) % 6]
		if core:
			m.quad(b0, b1, t1, t0, out, false, _c(BLUE), _c(BLUE), _c(BLUE * 2.0), _c(BLUE * 2.0))
		elif cols.has(nkey):
			# inner face: blue below the neighbour's top, fading to white above it
			var nh: float = cols[nkey]["h"]
			if nh >= h - 0.05:
				m.quad(b0, b1, t1, t0, out, false, _c(0.15), _c(0.15), _c(0.3), _c(0.3))
			else:
				var f := (nh + BURY) / (h + BURY)
				var m0 := b0.lerp(t0, f); var m1 := b1.lerp(t1, f)
				var mid_blue := 0.2 if cols[nkey]["core"] else 0.35
				# blue only near the joint: fades to white 0.5 m above the neighbour's top
				var f2 := minf((nh + BURY + 0.5) / (h + BURY), 0.98)
				var n0 := b0.lerp(t0, f2); var n1 := b1.lerp(t1, f2)
				m.quad(b0, b1, m1, m0, out, false, _c(0.15), _c(0.15), _c(mid_blue), _c(mid_blue))
				m.quad(m0, m1, n1, n0, out, false, _c(mid_blue), _c(mid_blue), _c(1.0), _c(1.0))
				m.quad(n0, n1, t1, t0, out, false)
		else:
			m.quad(b0, b1, t1, t0, out, false, _c(0.85), _c(0.85), _c(1.0), _c(1.0))
	# faceted cap: fan round a jittered centre
	var ctr := Vector3.ZERO
	for p in top: ctr += p
	ctr /= 6.0
	ctr += Vector3(_rng.randf_range(-0.08, 0.08), _rng.randf_range(-0.04, 0.06), _rng.randf_range(-0.08, 0.08)) * r * 2.0
	var cc := _c(BLUE * 3.0) if core else _c(1.0)
	for k in 6:
		m.tri(top[k], top[(k + 1) % 6], ctr, Vector3.UP, cc, cc, cc)

# --- crystals --------------------------------------------------------------------------------
func _crystals(m: IceMesh) -> void:
	for i in count:
		var big := 1.0 - float(i) / maxf(count, 1) * 0.6
		var L := lerpf(min_height, height, big * _rng.randf_range(0.75, 1.0))
		var ang := _rng.randf() * TAU
		var root := Vector3(cos(ang), 0, sin(ang)) * radius * 0.45 * sqrt(_rng.randf()) * Vector3(stretch.x, 0, stretch.y)
		root.y = -BURY
		var out_dir := Vector3(root.x, 0, root.z)
		if out_dir.length() < 0.1: out_dir = Vector3(cos(ang), 0, sin(ang))
		out_dir = out_dir.normalized()
		var tilt := deg_to_rad(_rng.randf_range(lean * 0.25, lean)) * (0.4 if i == 0 else 1.0)
		var axis := (Vector3.UP * cos(tilt) + out_dir * sin(tilt)).normalized()
		var rad := L * piece_size * 0.25 * _rng.randf_range(0.8, 1.2)
		_crystal(m, root, axis, L + BURY, rad, _rng.randf() < core_fraction + 0.25)

func _crystal(m: IceMesh, root: Vector3, axis: Vector3, L: float, rad: float, stripe: bool) -> void:
	var sides := 6
	var u := axis.cross(Vector3.FORWARD if absf(axis.z) < 0.9 else Vector3.RIGHT).normalized()
	var v := axis.cross(u).normalized()
	var body := L * _rng.randf_range(0.68, 0.8)
	var ring0: Array[Vector3] = []; var ring1: Array[Vector3] = []
	var phase := _rng.randf() * TAU
	var stripe_k := _rng.randi() % sides
	for k in sides:
		var a := phase + TAU * k / sides + _rng.randf_range(-0.18, 0.18)
		var rr := rad * _rng.randf_range(0.8, 1.15)
		var off := (u * cos(a) + v * sin(a))
		ring0.append(root + off * rr)
		ring1.append(root + axis * body * _rng.randf_range(0.95, 1.05) + off * rr * _rng.randf_range(0.85, 1.0))
	var apex := root + axis * L + (u * _rng.randf_range(-1, 1) + v * _rng.randf_range(-1, 1)) * rad * 0.25
	var root_blue := 0.2
	for k in sides:
		var k1 := (k + 1) % sides
		var mid := (ring0[k] + ring0[k1]) / 2.0 - root
		var out := (mid - axis * mid.dot(axis)).normalized()
		var s := stripe and k == stripe_k
		# split the side so the blue at the root fades out a third of the way up
		var f := 0.3
		var m0 := ring0[k].lerp(ring1[k], f); var m1 := ring0[k1].lerp(ring1[k1], f)
		var top_c := _c(0.35) if s else _c(1.0)
		var mid_c := _c(0.25) if s else _c(0.8)
		m.quad(ring0[k], ring0[k1], m1, m0, out, false, _c(root_blue), _c(root_blue), mid_c, mid_c)
		m.quad(m0, m1, ring1[k1], ring1[k], out, (k % 2) == 0, mid_c, mid_c, top_c, top_c)
		var tip_out: Vector3 = ((ring1[k] + ring1[k1] + apex) / 3.0 - (root + axis * body))
		m.tri(ring1[k], ring1[k1], apex, tip_out, top_c, top_c, _c(1.0))

# --- terrace ---------------------------------------------------------------------------------
func _terrace(m: IceMesh) -> void:
	var pts := 22
	for lv in levels:
		var shrink := 1.0 - 0.75 * float(lv) / maxf(levels, 1)
		var back := -radius * stretch.y * 0.42 * float(lv) / maxf(levels, 1)
		var y_top := step_height * (lv + 1)
		var y_bot := -BURY if lv == 0 else step_height * lv - 0.02
		var ctr := Vector3(0, y_top, back)
		var bring: Array[Vector3] = []; var mring: Array[Vector3] = []; var tring: Array[Vector3] = []
		for k in pts:
			var a := TAU * k / pts
			var wob := 1.0 + _rng.randf_range(-0.07, 0.07) + (0.08 if k % 3 == 0 else 0.0)
			var ca := cos(a); var sa := sin(a)
			var se := pow(pow(absf(ca), 4.0) + pow(absf(sa), 4.0), -0.25)   # squarish blob
			var p := Vector3(ca * se * radius * stretch.x * shrink * wob, 0, sa * se * radius * stretch.y * shrink * wob * 0.8 + back)
			var out := Vector3(p.x, 0, p.z - back).normalized()
			bring.append(p + Vector3(0, y_bot, 0))
			mring.append(p + out * _rng.randf_range(-0.1, 0.2) + Vector3(0, lerpf(y_bot, y_top, _rng.randf_range(0.35, 0.65)), 0))
			tring.append(p - out * 0.12 + Vector3(0, y_top, 0))
		for k in pts:
			var k1 := (k + 1) % pts
			var out := Vector3((bring[k] + bring[k1]).x / 2.0, 0, (bring[k] + bring[k1]).z / 2.0 - back).normalized()
			m.quad(bring[k], bring[k1], mring[k1], mring[k], out, (k % 2) == 0, _c(0.7), _c(0.7), _c(1.0), _c(1.0))
			m.quad(mring[k], mring[k1], tring[k1], tring[k], out, (k % 2) == 1)
			m.tri(tring[k], tring[k1], ctr, Vector3.UP)
