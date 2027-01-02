@tool
class_name ArmDrum
extends Node3D
## One outlying room of the armillary: a cylinder 8 m across and 30 m long whose axis leans, with level floors
## terraced inside it. See README.md beside this file.
##
## Frame. The node stays UPRIGHT (never pitch or roll it; `lean` does that). Origin = centre of the START end disc.
## The axis runs toward -Z, climbing by `lean` degrees (negative = falling). Places inside are given as in the
## design file: `run` = metres from the start along -Z (horizontal), `across` = metres to the right (+X), `level` =
## floor height above the origin. So a point is Vector3(across, level, -run), see `at()`.

const Mesher = preload("res://places/armillary/parts/drum/drum_mesh.gd")
const PAL := "res://places/armillary/materials/"
const MATS := {
	"cream": "steel_cream_local.tres", "green": "steel_greygreen_local.tres", "rib": "steel_rib_local.tres",
	"lattice": "steel_lattice_local.tres", "bright": "steel_bright_local.tres", "brass": "brass_local.tres",
	"oak": "oak_joinery_h_local.tres", "oakv": "oak_joinery_v_local.tres", "cork": "cork_local.tres",
	"boards": "oak_boards_z_local.tres", "lino": "lino_local.tres", "wool": "wool_navy_local.tres",
	"glass": "glass_thick.tres", "hull": "ferrite_plain.tres", "black": "bakelite_local.tres",
}
const SEG := 72                   # facets round the full circle
const LINE := 3.5                 # wall line: joinery and rails keep inside this radius (ribs stand behind them)
const DADO := 0.9

@export_group("Shell")
@export_range(-80, 80, 0.01) var lean := 10.0:          ## degrees the axis climbs toward -Z
	set(x): lean = x; _queue()
@export var length := 30.0:
	set(x): length = x; _queue()
@export var radius := 4.0:                               ## outside
	set(x): radius = x; _queue()
@export var wall := 0.3:                                 ## outside to lining
	set(x): wall = x; _queue()
@export var rib_spacing := 2.0:
	set(x): rib_spacing = x; _queue()
@export_group("Glass")
@export_range(-180, 180, 0.01) var slot_angle := 0.0:   ## round the axis: 0 = right (+X), 90 = top, 180 = left, -90 = underside
	set(x): slot_angle = x; _queue()
@export_range(0, 120) var slot_width := 60.0:           ## degrees; 0 = no slot
	set(x): slot_width = x; _queue()
@export var slot_length := 24.0:                         ## centred on the drum
	set(x): slot_length = x; _queue()
@export_enum("none", "start", "end") var glass_end := "end":
	set(x): glass_end = x; _queue()
@export_group("Inside")
## One Dictionary per floor, in order along the drum:
##   level; run = [from, to] (omit: as far as the shell allows); finish = "cork" | "boards" | "lino";
##   notch = ["E"|"W", run0, run1, across]: stairwell, open beyond `across` on that side.
@export var floors: Array = []:
	set(x): floors = x; _queue()
## {run = [a, b], level = height at a, top = height at b, across, width, open = false (true = open-riser steel)}
@export var stairs: Array = []:
	set(x): stairs = x; _queue()
## {floor = index, side = "E"|"W"|"N"|"S", at = along that side, w = 1.0, h = 2.1, leaf = true}
@export var doors: Array = []:
	set(x): doors = x; _queue()
## Sleeping berths in the face under a terrace edge: {edge = index of the lower-numbered floor at it, across = [a, b]}
@export var berths: Array = []:
	set(x): berths = x; _queue()
@export var tie_beams := true:                           ## level beams across terraced drums, to hang lamps from
	set(x): tie_beams = x; _queue()
@export_group("Outside")
@export var collar_start := false:                       ## plain dark ring round this end
	set(x): collar_start = x; _queue()
@export var collar_end := true:
	set(x): collar_end = x; _queue()
@export var collar_outer := 4.45:
	set(x): collar_outer = x; _queue()
## Lamps under the floors by the slot, so the slot stays one unbroken band of light from outside.
@export var bilge_lamps := true:
	set(x): bilge_lamps = x; _queue()
@export var bilge_energy := 2.2:
	set(x): bilge_energy = x; _queue()

var _queued := false
var _c := 1.0
var _s := 0.0
var _ri := 3.7
var _m: Mesher
var _fl: Array = []               # computed floors
var _slot0 := 0.0
var _slot1 := 0.0
var _attach: Array[Transform3D] = []

func _ready() -> void:
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

# ------------------------------------------------------------------ for builders
## A point on a floor, in this node's space.
func at(run: float, across: float, level: float) -> Vector3:
	return Vector3(across, level, -run)

## Half the clear width of floor `i` at `run`: wall line to centre line, for a person 1.8 m tall.
func half_width(i: int, run: float) -> float:
	return _half(run, float(floors[i]["level"]), [0.0, 0.9, 1.8], LINE)

## Vault height above floor `i` at `run` on the centre line (or to the floor above).
func headroom(i: int, run: float) -> float:
	var y: float = floors[i]["level"]
	var top := (_ri + run * _s) / _c
	for f: Dictionary in _fl:
		if f.y > y + 0.5 and run > f.u0 and run < f.u1: top = minf(top, f.y - 0.3)
	return top - y

## Clear floor of terrace `i` in square metres (stairwells taken out, flights standing on it not).
func area(i: int) -> float:
	return _area(_fl[i].poly) - (_notch_area(_fl[i]) if _fl[i].notch else 0.0)

## Outer face of doorway `k`: floor level, middle of the opening, +Z pointing INTO the drum (a gondola landing's frame).
func door_transform(k: int) -> Transform3D:
	return _attach[k]

# ------------------------------------------------------------------ geometry
func _ax(s: float, a: float, r: float) -> Vector3:          # s along the axis, a round it (radians), r out
	var h := r * sin(a)
	return Vector3(r * cos(a), s * _s + h * _c, -(s * _c - h * _s))

func _nrm(p: Vector3, sgn := 1.0) -> Vector3:
	var h := p.y * _c + p.z * _s
	return Vector3(p.x, h * _c, h * _s).normalized() * sgn

func _along(p: Vector3) -> float:
	return -p.z * _c + p.y * _s

func _angle(p: Vector3) -> float:
	return atan2(p.y * _c + p.z * _s, p.x)

func _inside(u: float, v: float, y: float, r: float, ends := 0.25) -> bool:
	var s := u * _c + y * _s
	var h := y * _c - u * _s
	return s > ends and s < length - ends - 0.15 and h * h + v * v < r * r

func _half(u: float, y: float, hs: Array, r: float, ends := 0.25) -> float:
	var out := 99.0
	for dy: float in hs:
		var s := u * _c + (y + dy) * _s
		if s < ends or s > length - ends - 0.15: return -1.0
		var h := (y + dy) * _c - u * _s
		if absf(h) >= r: return -1.0
		out = minf(out, sqrt(r * r - h * h))
	return out

func _range(y: float, hs: Array, r: float, least: float, ends := 0.25) -> Vector2:
	var lo := 99.0; var hi := -99.0
	for k in 3001:
		var u := -8.0 + k * (length + 16.0) / 3000.0
		if _half(u, y, hs, r, ends) >= least:
			lo = minf(lo, u); hi = maxf(hi, u)
	return Vector2(lo, hi)

## Distance from (u, v) in direction d (du, dv) to where a height range leaves the cylinder.
func _reach(p: Vector2, d: Vector2, ys: Array, r: float, ends := 0.0) -> float:
	var lo := 0.0; var hi := 9.0
	for k in 22:
		var t := (lo + hi) / 2
		var ok := true
		for y: float in ys:
			ok = ok and _inside(p.x + d.x * t, p.y + d.y * t, y, r, ends)
		if ok: lo = t
		else: hi = t
	return lo

func _in_slot(p: Vector3, grow := 0.0) -> bool:
	if slot_width <= 0: return false
	var s := _along(p)
	return s > _slot0 - 0.1 and s < _slot1 + 0.1 and absf(angle_difference(_angle(p), deg_to_rad(slot_angle))) < deg_to_rad(slot_width / 2 + grow)

func _area(p: PackedVector2Array) -> float:
	var a := 0.0
	for i in p.size():
		var q := p[(i + 1) % p.size()]
		a += p[i].x * q.y - q.x * p[i].y
	return absf(a) / 2

func _notch_area(f: Dictionary) -> float:
	var a := 0.0
	for k in 40:
		var u: float = lerpf(f.notch[1], f.notch[2], (k + 0.5) / 40)
		a += maxf(0, _half(u, f.y, [0.0, 0.9, 1.8], LINE) - float(f.notch[3])) * (float(f.notch[2]) - float(f.notch[1])) / 40
	return a

func _v(p: Vector2, y: float) -> Vector3: return Vector3(p.y, y, -p.x)   # (run, across) -> local

# ------------------------------------------------------------------ build
func _rebuild() -> void:
	_queued = false
	var mine := get_children()                                # children a builder added stay
	for c in get_children(true):
		if not c in mine: c.free()
	_c = cos(deg_to_rad(lean)); _s = sin(deg_to_rad(lean)); _ri = radius - wall
	_slot0 = (length - slot_length) / 2; _slot1 = length - _slot0
	_m = Mesher.new()
	_attach.clear()
	_measure()
	for d: Dictionary in doors: _door_cut(d)
	_skin(); _ribs()
	if slot_width > 0: _slot()
	_end_discs()
	for i in _fl.size(): _floor(i)
	for i in _fl.size() - 1: _edge(i)
	for st: Dictionary in stairs: _stair(st)
	for k in doors.size(): _door(k)
	_collars()
	for slot: String in _m.v.keys():
		_m.commit(self, slot, load(PAL + MATS[slot]), slot != "glass")
	_collide()
	if bilge_lamps and slot_width > 0: _bilge()

func _measure() -> void:
	_fl.clear()
	for i in floors.size():
		var F: Dictionary = floors[i]
		var f := {"y": float(F["level"]), "notch": F.get("notch", null), "finish": F.get("finish", "cork"), "i": i}
		var hs := [0.0, 0.45, 0.9, 1.5]
		for key: String in ["wall", "person"]:
			if key == "person": hs = [0.0, 0.9, 1.5, 1.85]
			var r := _range(f.y, hs, LINE, 0.9)
			var cut0 := false; var cut1 := false
			if F.has("run"):
				cut0 = float(F["run"][0]) > r.x; cut1 = float(F["run"][1]) < r.y
				r = Vector2(maxf(r.x, F["run"][0]), minf(r.y, F["run"][1]))
			var us := _facets(r, f.y, hs)
			var poly := PackedVector2Array()
			for u in us: poly.append(Vector2(u, _half(u, f.y, hs, LINE)))
			for k in us.size(): poly.append(Vector2(us[-1 - k], -_half(us[-1 - k], f.y, hs, LINE)))
			if key == "wall":
				f.merge({"u0": r.x, "u1": r.y, "poly_wall": poly, "nside": us.size(), "cut0": cut0, "cut1": cut1})
			else:
				f.merge({"poly": poly, "pside": us.size(), "pu0": r.x, "pu1": r.y})
		# the slab itself runs right out to the lining
		var g := _range(f.y, [0.0], _ri - 0.01, 0.25, 0.02)
		if f.cut0: g.x = f.u0
		if f.cut1: g.y = f.u1
		f["slab"] = g
		_fl.append(f)

## Fewest facets whose corners sit on the wall line and that stay within 6 cm of it (none over 2.1 m).
func _facets(r: Vector2, y: float, hs: Array) -> PackedFloat32Array:
	var n := 240
	var out := PackedFloat32Array([r.x])
	var P := func(k: int) -> Vector2:
		var u := lerpf(r.x, r.y, float(k) / n)
		return Vector2(u, _half(u, y, hs, LINE))
	var i := 0
	while i < n:
		var j := i + 1
		while j < n:
			var a: Vector2 = P.call(i); var b: Vector2 = P.call(j + 1)
			if a.distance_to(b) > 2.1: break
			var worst := 0.0
			for q in 7:
				var m: Vector2 = P.call(i + int((j + 1 - i) * (q + 1) / 8.0))
				worst = maxf(worst, absf((b - a).normalized().cross(m - a)))
			if worst > 0.06: break
			j += 1
		out.append(lerpf(r.x, r.y, float(j) / n))
		i = j
	if out.size() > 2 and out[-1] - out[-2] < 0.35: out.remove_at(out.size() - 2)
	return out

# ---- skin
func _skin() -> void:
	var w := deg_to_rad(slot_width / 2); var c := deg_to_rad(slot_angle)
	var cuts := [0.0, length]
	if slot_width > 0: cuts = [0.0, _slot0, _slot1, length]
	for k in cuts.size() - 1:
		var banded: bool = slot_width > 0 and k == 1
		var from := c + w if banded else c
		var span := TAU - 2 * w if banded else TAU
		var nseg := ceili(SEG * span / TAU)
		var ns := maxi(1, roundi((float(cuts[k + 1]) - float(cuts[k])) / 4.0))
		for j in ns:
			var s0 := lerpf(cuts[k], cuts[k + 1], float(j) / ns); var s1 := lerpf(cuts[k], cuts[k + 1], float(j + 1) / ns)
			for i in nseg:
				var a0 := from + span * i / nseg; var a1 := from + span * (i + 1) / nseg
				_m.curved("cream", PackedVector3Array([_ax(s0, a0, _ri), _ax(s1, a0, _ri), _ax(s1, a1, _ri), _ax(s0, a1, _ri)]), _nrm.bind(-1.0), true)
				_m.curved("hull", PackedVector3Array([_ax(s0, a0, radius), _ax(s1, a0, radius), _ax(s1, a1, radius), _ax(s0, a1, radius)]), _nrm.bind(1.0), true)
	# lining seams: thin battens along the drum
	for d in range(0, 360, 30):
		var a := deg_to_rad(d + 15.0)
		var L := _rib_stations()
		for k in L.size() - 1:
			var p := _ax((L[k] + L[k + 1]) / 2, a, _ri)
			if _in_slot(p, 4): continue
			var hit := false
			for t in 13: hit = hit or _m.in_cut(_ax(lerpf(L[k], L[k + 1], t / 12.0), a, _ri), 0.06)
			if hit: continue
			_m.beam("cream", _ax(L[k], a, _ri - 0.012), _ax(L[k + 1], a, _ri - 0.012), 0.07, 0.03, _nrm(p))

func _rib_stations() -> PackedFloat32Array:
	var n := roundi((length - 1.0) / rib_spacing)
	var out := PackedFloat32Array()
	if slot_width <= 0:
		for k in n + 1: out.append(0.3 + (length - 0.6) * k / n)
		return out
	var m := roundi(slot_length / rib_spacing)
	var e := maxi(1, roundi((_slot0 - 0.3) / rib_spacing))
	for k in e: out.append(lerpf(0.3, _slot0, float(k) / e))
	for k in m + 1: out.append(lerpf(_slot0, _slot1, float(k) / m))
	for k in e: out.append(lerpf(_slot1, length - 0.3, float(k + 1) / e))
	return out

func _arc(slot: String, s: float, a0: float, a1: float, r0: float, r1: float, w: float, cut := true) -> void:
	var n := maxi(1, ceili(absf(a1 - a0) / TAU * SEG))
	var t := Vector3(0, _s, -_c)
	for i in n:
		var b0 := lerpf(a0, a1, float(i) / n); var b1 := lerpf(a0, a1, float(i + 1) / n)
		if cut and _m.in_cut(_ax(s, (b0 + b1) / 2, r0), 0.15): continue
		var q := func(ds: float, b: float, r: float) -> Vector3: return _ax(s + ds, b, r)
		var h := w / 2
		for sg: float in [-1.0, 1.0]:
			_m.poly(slot, PackedVector3Array([q.call(sg * h, b0, r0), q.call(sg * h, b1, r0), q.call(sg * h, b1, r1), q.call(sg * h, b0, r1)]), t * sg)
		_m.curved(slot, PackedVector3Array([q.call(-h, b0, r0), q.call(h, b0, r0), q.call(h, b1, r0), q.call(-h, b1, r0)]), _nrm.bind(-1.0))
		_m.curved(slot, PackedVector3Array([q.call(-h, b0, r1), q.call(h, b0, r1), q.call(h, b1, r1), q.call(-h, b1, r1)]), _nrm.bind(1.0))

func _ribs() -> void:
	var w := deg_to_rad(slot_width / 2); var c := deg_to_rad(slot_angle)
	for s in _rib_stations():
		var glazed := slot_width > 0 and s > _slot0 - 0.01 and s < _slot1 + 0.01
		var a0 := c + w if glazed else c
		var a1 := c - w + TAU if glazed else c + TAU
		_arc("rib", s, a0, a1, _ri - 0.16, _ri, 0.03)
		_arc("rib", s, a0, a1, _ri - 0.175, _ri - 0.155, 0.13)
		_arc("rib", s, a0, a1, _ri - 0.045, _ri, 0.13)
		_arc("hull", s, a0, a1, radius, radius + 0.035, 0.16)

func _slot() -> void:
	var w := deg_to_rad(slot_width / 2); var c := deg_to_rad(slot_angle)
	var t := Vector3(0, _s, -_c)
	# jambs along both long edges, closing the wall's thickness
	for sg: float in [-1.0, 1.0]:
		var a := c + sg * w
		var p0 := _ax(_slot0 - 0.08, a, (_ri + radius) / 2 - 0.06); var p1 := _ax(_slot1 + 0.08, a, (_ri + radius) / 2 - 0.06)
		_m.beam("cream", p0, p1, 0.16, wall + 0.14, _nrm(p0))
		_m.beam("rib", _ax(_slot0 - 0.08, a, _ri - 0.15), _ax(_slot1 + 0.08, a, _ri - 0.15), 0.2, 0.025, _nrm(p0))
	var n := roundi(slot_length / rib_spacing)
	var rows := maxi(1, roundi(slot_width / 21.0))
	for k in n + 1:
		var s := lerpf(_slot0, _slot1, float(k) / n)
		var end := k == 0 or k == n
		_arc("cream", s, c - w, c + w, _ri - 0.13, radius - 0.01, 0.16 if end else 0.07)
		_arc("cream", s, c - w, c + w, _ri - 0.155, _ri - 0.13, 0.2 if end else 0.15)
		for r in rows * 6:                                    # rivets, two lines on each upright
			var a := c - w + 2 * w * (r + 0.5) / (rows * 6)
			for sg: float in [-1.0, 1.0]:
				var p := _ax(s + sg * 0.055, a, _ri - 0.158)
				_m.box("cream", p, t * 0.02, _nrm(p) * 0.014, t.cross(_nrm(p)) * 0.02)
	for r in range(1, rows):
		var a := c - w + 2 * w * r / rows
		_m.beam("cream", _ax(_slot0, a, radius - 0.13), _ax(_slot1, a, radius - 0.13), 0.06, 0.2, _nrm(_ax(0, a, 1)))
	for k in n:
		for r in rows:
			var s0 := lerpf(_slot0, _slot1, float(k) / n); var s1 := lerpf(_slot0, _slot1, float(k + 1) / n)
			var a0 := c - w + 2 * w * r / rows; var a1 := c - w + 2 * w * (r + 1) / rows
			var g := radius - 0.07
			_m.poly("glass", PackedVector3Array([_ax(s0, a0, g), _ax(s1, a0, g), _ax(s1, a1, g), _ax(s0, a1, g)]), _nrm(_ax(0, (a0 + a1) / 2, 1)))

func _end_discs() -> void:
	var t := Vector3(0, _s, -_c)
	for e in 2:
		var s := 0.0 if e == 0 else length
		var inn := 1.0 if e == 0 else -1.0                   # axis direction into the room
		if glass_end == ("start" if e == 0 else "end"):
			_arc("hull", s + inn * 0.02, 0, TAU, _ri, radius, 0.04)
			_glass_disc(s, inn)
			continue
		for i in SEG:
			var a0 := TAU * i / SEG; var a1 := TAU * (i + 1) / SEG
			_m.poly("hull", PackedVector3Array([_ax(s, 0, 0), _ax(s, a0, radius), _ax(s, a1, radius)]), -t * inn, true)
			_m.poly("cream", PackedVector3Array([_ax(s + inn * 0.15, 0, 0), _ax(s + inn * 0.15, a0, _ri), _ax(s + inn * 0.15, a1, _ri)]), t * inn, true)
		for x: float in [-2.1, -0.7, 0.7, 2.1]:               # stiffeners up the plate
			var h := sqrt(_ri * _ri - x * x)
			for k in 8:
				var p := _disc(s + inn * 0.2, x, lerpf(-h, h, k / 8.0)); var q := _disc(s + inn * 0.2, x, lerpf(-h, h, (k + 1) / 8.0))
				if not _m.in_cut((p + q) / 2, 0.45): _m.beam("rib", p, q, 0.06, 0.1, t)

func _disc(s: float, x: float, h: float) -> Vector3:
	return Vector3(x, s * _s + h * _c, -(s * _c - h * _s))

func _glass_disc(s: float, inn: float) -> void:
	var t := Vector3(0, _s, -_c)
	var g := s + inn * 0.1
	_arc("cream", s + inn * 0.18, 0, TAU, _ri - 0.18, _ri, 0.3, false)
	for i in SEG:
		_m.poly("glass", PackedVector3Array([_ax(g, 0, 0), _ax(g, TAU * i / SEG, _ri - 0.1), _ax(g, TAU * (i + 1) / SEG, _ri - 0.1)]), t * inn)
	for x: float in [-2.2, -0.75, 0.75, 2.2]:
		var h := sqrt(pow(_ri - 0.1, 2) - x * x)
		_m.beam("cream", _disc(s + inn * 0.2, x, -h), _disc(s + inn * 0.2, x, h), 0.07, 0.24, t)
		_m.beam("cream", _disc(s + inn * 0.33, x, -h), _disc(s + inn * 0.33, x, h), 0.14, 0.025, t)
	for y: float in [-1.45, 1.45]:
		var h := sqrt(pow(_ri - 0.1, 2) - y * y)
		_m.beam("lattice", _disc(s + inn * 0.16, -h, y), _disc(s + inn * 0.16, h, y), 0.06, 0.16, t)

# ---- floors
func _floor(i: int) -> void:
	var f: Dictionary = _fl[i]
	var y: float = f.y
	var g: Vector2 = f.slab
	var us := PackedFloat32Array()
	var n := 28
	var curved: bool = not f.cut0 and not f.cut1
	for k in n + 1:
		us.append(lerpf(g.x, g.y, (1 - cos(PI * k / n)) / 2 if curved else float(k) / n))
	var nt: Variant = f.notch
	if nt: us.append(float(nt[1])); us.append(float(nt[2])); us.sort()
	var hull := {"a": PackedVector3Array(), "b": PackedVector3Array(), "c": PackedVector3Array()}
	for k in us.size() - 1:
		var ua := us[k]; var ub := us[k + 1]
		if ub - ua < 0.001: continue
		var wa := maxf(_half(ua, y, [0.0], _ri - 0.01, 0.0), 0.0); var wb := maxf(_half(ub, y, [0.0], _ri - 0.01, 0.0), 0.0)
		var l := Vector2(-wa, -wb); var r := Vector2(wa, wb)
		var part := "a"
		if nt:
			if ua >= float(nt[1]) - 0.001 and ub <= float(nt[2]) + 0.001:
				part = "b"
				if nt[0] == "E": r = Vector2(minf(wa, nt[3]), minf(wb, nt[3]))
				else: l = Vector2(maxf(-wa, -nt[3]), maxf(-wb, -nt[3]))
			elif ua > float(nt[1]): part = "c"
		var q := PackedVector3Array([Vector3(l.x, y, -ua), Vector3(r.x, y, -ua), Vector3(r.y, y, -ub), Vector3(l.y, y, -ub)])
		_m.poly(f.finish, q, Vector3.UP)
		var b := PackedVector3Array()
		for p in q: b.append(p - Vector3.UP * 0.3)
		_m.poly("cream", b, Vector3.DOWN)
		for sd: Array in [[q[0], q[3], -1.0], [q[1], q[2], 1.0]]:
			var d: Vector3 = sd[1] - sd[0]
			var nn := Vector3(-d.z, 0, d.x).normalized()
			if nn.x * float(sd[2]) < 0: nn = -nn
			_m.poly("rib", PackedVector3Array([sd[0], sd[1], sd[1] - Vector3.UP * 0.3, sd[0] - Vector3.UP * 0.3]), nn)
		hull[part].append_array(q); hull[part].append_array(b)
	for end: float in [g.x, g.y]:                             # slab ends
		var w := maxf(_half(end, y, [0.0], _ri - 0.01, 0.0), 0.0)
		_m.poly("rib", PackedVector3Array([Vector3(-w, y, -end), Vector3(w, y, -end), Vector3(w, y - 0.3, -end), Vector3(-w, y - 0.3, -end)]), Vector3(0, 0, 1 if end == g.x else -1))
	f["hull"] = hull
	# joists under an upper floor that is a ceiling
	if curved and i > 0:
		var u := ceilf(g.x / 0.9) * 0.9
		while u < g.y:
			var w := _half(u, y - 0.45, [0.0, 0.15], _ri - 0.02, 0.0)
			if w > 0.4:
				var a := -w; var b := w
				if nt and u > float(nt[1]) - 0.06 and u < float(nt[2]) + 0.06:
					if nt[0] == "E": b = minf(b, nt[3])
					else: a = maxf(a, -nt[3])
				_m.beam("rib", Vector3(a, y - 0.37, -u), Vector3(b, y - 0.37, -u), 0.07, 0.14)
			u += 0.9
	if nt: _notch_trim(f)
	_perimeter(i)
	if _vaulted(i) and tie_beams: _beams(i)

func _notch_trim(f: Dictionary) -> void:
	var nt: Array = f.notch
	var sg := 1.0 if nt[0] == "E" else -1.0
	var y: float = f.y
	var u0 := float(nt[1]); var u1 := float(nt[2]); var x := float(nt[3]) * sg
	for u: float in [u0, u1]:
		var w := _half(u, y, [0.0], _ri - 0.01, 0.0) * sg
		if absf(w) > absf(x):
			_m.poly("rib", PackedVector3Array([Vector3(x, y, -u), Vector3(w, y, -u), Vector3(w, y - 0.3, -u), Vector3(x, y - 0.3, -u)]), Vector3(0, 0, -1 if u == u0 else 1))
	_m.beam("oak", Vector3(x, y - 0.02, -u0), Vector3(x, y - 0.02, -u1), 0.07, 0.05)
	_m.beam("oak", Vector3(x, y - 0.02, -u0), Vector3(_half(u0, y, [0.0], _ri, 0.0) * sg, y - 0.02, -u0), 0.07, 0.05)
	var wl := maxf(_half(u0, y, [0.0, 0.9], LINE), absf(x)) * sg
	_rail([Vector3(wl, y, -(u0 - 0.05)), Vector3(x - sg * 0.05, y, -(u0 - 0.05)), Vector3(x - sg * 0.05, y, -(u1 - 0.02))])

## Joinery, rails and the invisible guard round a floor.
func _perimeter(i: int) -> void:
	var f: Dictionary = _fl[i]
	var y: float = f.y
	var pw: PackedVector2Array = f.poly_wall
	var ns: int = f.nside
	var n := pw.size()
	for k in n:
		var a := pw[k]; var b := pw[(k + 1) % n]
		if a.distance_to(b) < 0.05: continue
		if (k == ns - 1 and f.cut1) or (k == n - 1 and f.cut0): continue      # terrace edges: see _edge
		var out := Vector2((b - a).y, -(b - a).x).normalized()
		if out.dot((a + b) / 2 - Vector2((f.u0 + f.u1) / 2, 0)) < 0: out = -out
		for piece in _without_doors(a, b, i): _wall_piece(f, piece[0], piece[1], out)
	# the guard a 1.8 m person walks against
	var pp: PackedVector2Array = f.poly
	var ps: int = f.pside
	for k in pp.size():
		var a := pp[k]; var b := pp[(k + 1) % pp.size()]
		if (k == ps - 1 and f.cut1) or (k == pp.size() - 1 and f.cut0): continue
		for piece in _without_doors(a, b, i): _m.wall(_v(piece[0], y), _v(piece[1], y), 2.3, -0.25)

func _without_doors(a: Vector2, b: Vector2, i: int) -> Array:
	var iv := [[0.0, 1.0]]
	for d: Dictionary in doors:
		if int(d["floor"]) != i: continue
		var D := _door_dir(d)
		var lat := Vector2(D.y, -D.x)
		if absf(lat.x) > 0.5: lat = Vector2(1, 0)
		else: lat = Vector2(0, 1)
		var c := float(d["at"]); var w := float(d.get("w", 1.0)) / 2 + 0.06
		var mid := Vector2((_fl[i].u0 + _fl[i].u1) / 2, 0)
		if absf(D.y) > 0.5: mid.x = c
		if ((a + b) / 2 - mid).dot(D) < 0.3: continue
		var la := a.dot(lat); var lb := b.dot(lat)
		if absf(lb - la) < 0.01:
			if absf(la - c) < w: iv = []
			continue
		var t0 := (c - w - la) / (lb - la); var t1 := (c + w - la) / (lb - la)
		if t0 > t1: var tmp := t0; t0 = t1; t1 = tmp
		var nx := []
		for s: Array in iv:
			if t1 <= s[0] or t0 >= s[1]: nx.append(s); continue
			if t0 > s[0]: nx.append([s[0], t0])
			if t1 < s[1]: nx.append([t1, s[1]])
		iv = nx
	return iv.map(func(s: Array) -> Array: return [a.lerp(b, s[0]), a.lerp(b, s[1])])

func _wall_piece(f: Dictionary, a: Vector2, b: Vector2, out: Vector2) -> void:
	var y: float = f.y
	if a.distance_to(b) < 0.03: return
	var glazed := false
	for t: float in [0.15, 0.5, 0.85]:
		var p := a.lerp(b, t)
		for h: float in [0.6, 1.3]:
			var q := p + out * _reach(p, out, [y + h], _ri)
			glazed = glazed or _in_slot(_v(q, y + h), -3)
			var s := _along(_v(q, y + h))
			if glass_end == "end" and s > length - 0.6 or glass_end == "start" and s < 0.6: glazed = true
	var A := _v(a, y); var B := _v(b, y); var O := Vector3(out.y, 0, -out.x)
	var up := Vector3.UP
	if glazed:
		_m.beam("rib", A + up * 0.07 + O * 0.04, B + up * 0.07 + O * 0.04, 0.05, 0.14)
		_rail([A + O * 0.04, B + O * 0.04], false)
		return
	var ra := _reach(a, out, [y + DADO], _ri - 0.01); var rb := _reach(b, out, [y + DADO], _ri - 0.01)
	_m.poly("green", PackedVector3Array([A, B, B + up * DADO, A + up * DADO]), -O)
	_m.beam("rib", A + up * 0.06 - O * 0.01, B + up * 0.06 - O * 0.01, 0.02, 0.12)
	var cap := PackedVector3Array([A - O * 0.035 + up * (DADO + 0.02), B - O * 0.035 + up * (DADO + 0.02), B + O * rb + up * (DADO + 0.02), A + O * ra + up * (DADO + 0.02)])
	_m.prism("oak", cap, -up * 0.04)
	# ends of the joinery (seen beside doors and glazing)
	for e: Array in [[A, ra, (A - B).normalized()], [B, rb, (B - A).normalized()]]:
		_m.poly("green", PackedVector3Array([e[0], e[0] + O * float(e[1]), e[0] + O * float(e[1]) + up * DADO, e[0] + up * DADO]), e[2])
	var n := maxi(1, roundi(A.distance_to(B) / 0.75))
	for k in n + 1:
		var p := A.lerp(B, clampf(float(k) / n, 0.03, 0.97)) - O * 0.006
		_m.box("green", p + up * 0.49, (B - A).normalized() * 0.07, up * 0.74, O * 0.03)
	_m.beam("green", A + up * 0.83 - O * 0.006, B + up * 0.83 - O * 0.006, 0.03, 0.08)
	_m.beam("green", A + up * 0.16 - O * 0.006, B + up * 0.16 - O * 0.006, 0.03, 0.08)

## A run shorter than MIN_RAIL has no wall or stair to hold it and looks like a floating stub: only its collision stays.
const MIN_RAIL := 0.5
func _rail(pts: Array, collide := true) -> void:
	var up := Vector3.UP
	var total := 0.0
	for k in pts.size() - 1: total += (pts[k] as Vector3).distance_to(pts[k + 1])
	if total < MIN_RAIL:
		if collide:
			for k in pts.size() - 1:
				if (pts[k] as Vector3).distance_to(pts[k + 1]) > 0.06: _m.wall(pts[k], pts[k + 1], 1.25)
		return
	for k in pts.size() - 1:
		var a: Vector3 = pts[k]; var b: Vector3 = pts[k + 1]
		var L := a.distance_to(b)
		if L < 0.06: continue
		_m.tube("oak", a + up * 0.96, b + up * 0.96, 0.029, 10)
		for h: float in [0.28, 0.5, 0.72]: _m.tube("bright", a + up * h, b + up * h, 0.011, 6)
		var n := maxi(1, ceili(L / 1.5))
		for j in n + 1:
			if j == 0 and k > 0: continue
			var p := a.lerp(b, float(j) / n)
			_m.beam("rib", p, p + up * 0.94, 0.036, 0.036, Vector3.RIGHT)
			_m.box("brass", p + up * 0.925, Vector3.RIGHT * 0.05, up * 0.02, Vector3.BACK * 0.05)
		if collide: _m.wall(a, b, 1.25)

## Level steel beams across a terrace; lamps hang from them (`lamp_points`).
func _beams(i: int) -> void:
	var f: Dictionary = _fl[i]
	for u in _beam_runs(i):
		var w := _half(u, f.y + 2.72, [0.0, 0.1], _ri - 0.02, 0.0)
		if w < 1.0: continue
		# The lining runs off at a slant, so the ends go on to the beam's farthest corner, and a little into the wall.
		for du: float in [-0.05, 0.05]:
			for dy: float in [-0.02, 0.12]: w = maxf(w, minf(_half(u + du, f.y + 2.72, [dy], _ri + 0.05, 0.0), w + 0.6))
		var y: float = f.y + 2.77
		_m.beam("rib", Vector3(-w, y, -u), Vector3(w, y, -u), 0.03, 0.13)
		for e: float in [-0.065, 0.065]: _m.beam("rib", Vector3(-w, y + e, -u), Vector3(w, y + e, -u), 0.1, 0.016)
		for sg: float in [-1.0, 1.0]: _beam_end(Vector3(sg * w, y, -u))

## What a tie beam's end rests on: a bolted shoe on the lining, or across the glazing a trimmer between two uprights.
func _beam_end(p: Vector3) -> void:
	var s := _along(p); var a := _angle(p)
	if s < 0.5 or s > length - 0.5: return
	var n := _nrm(p); var t := Vector3(0, _s, -_c)
	if _in_slot(p):
		var bays := roundi(slot_length / rib_spacing); var bay := (_slot1 - _slot0) / bays
		var k := clampi(floori((s - _slot0) / bay), 0, bays - 1)
		_m.beam("rib", _ax(_slot0 + k * bay, a, _ri - 0.06), _ax(_slot0 + (k + 1) * bay, a, _ri - 0.06), 0.18, 0.1, n)
		return
	var c := t.cross(n)
	_m.box("rib", _ax(s, a, _ri - 0.02), t * 0.3, n * 0.05, c * 0.3)
	for i: float in [-0.11, 0.11]:
		for j: float in [-0.11, 0.11]: _m.box("bright", _ax(s, a, _ri - 0.05) + t * i + c * j, t * 0.028, n * 0.02, c * 0.028)

## Open to the vault (every terrace, and the top floor of a tower) rather than under another floor.
func _vaulted(i: int) -> bool:
	return _fl[i].cut0 or _fl[i].cut1 or headroom(i, (_fl[i].u0 + _fl[i].u1) / 2) > 3.6

func _beam_runs(i: int) -> PackedFloat32Array:
	var f: Dictionary = _fl[i]
	var out := PackedFloat32Array()
	var a: float = f.u0; var b: float = f.u1                 # keep clear of a flight standing on this floor
	for st: Dictionary in stairs:
		if absf(minf(st["level"], st["top"]) - float(f.y)) > 0.1 or float(st["run"][1]) < a or float(st["run"][0]) > b: continue
		if float(st["run"][0]) + float(st["run"][1]) > a + b: b = float(st["run"][0]) + 0.3
		else: a = float(st["run"][1]) - 0.3
	var n := maxi(1, roundi((b - a) / 3.4))
	for k in n: out.append(a + (b - a) * (k + 0.5) / n)
	return out

## Where pendants hang: under each tie beam of a terrace, or the middle of a tower floor's ceiling.
func lamp_points(i: int) -> PackedVector3Array:
	var f: Dictionary = _fl[i]
	var out := PackedVector3Array()
	if _vaulted(i):
		for u in _beam_runs(i): out.append(Vector3(0, f.y + 2.69, -u))
	else:
		var u: float = (f.u0 + f.u1) / 2
		out.append(Vector3(0, f.y + minf(headroom(i, u), 3.2), -u))
	return out

# ---- terrace edges
func _edge(i: int) -> void:
	var f: Dictionary = _fl[i]; var g: Dictionary = _fl[i + 1]
	if not f.cut1: return
	var u: float = f.u1
	if g.slab.x < u - 0.5:                                  # the next floor lies over this one (towers): a balustrade, not a riser
		var hw := _half(u, f.y, [0.0, 0.9], LINE); var from := -hw
		var gaps := []
		for st: Dictionary in stairs:
			if absf(minf(st["level"], st["top"]) - float(f.y)) < 0.1 and float(st["run"][0]) < u and float(st["run"][1]) > u:
				gaps.append([float(st["across"]) - float(st["width"]) / 2 - 0.1, float(st["across"]) + float(st["width"]) / 2 + 0.1])
		gaps.sort_custom(func(p: Array, q: Array) -> bool: return p[0] < q[0])
		for b: Array in gaps + [[hw, hw]]:
			if b[0] - from > 0.12: _rail([Vector3(from, f.y, -u + 0.06), Vector3(b[0], f.y, -u + 0.06)])
			from = maxf(from, b[1])
		return
	var lo: Dictionary = f if f.y < g.y else g
	var hi: Dictionary = g if f.y < g.y else f
	var face := 1.0 if f.y < g.y else -1.0                  # local z the riser looks toward
	var F := Vector3(0, 0, face)
	var z := -u
	var H: float = hi.y - lo.y
	var w := minf(_half(u, lo.y, [0.0, 0.9], LINE), _half(u, hi.y, [0.0, 0.9], LINE))
	# back plate right out to the lining
	var be: Array = []
	for b: Dictionary in berths:
		if int(b["edge"]) == i: be = b["across"]
	var y0 := lo.y as float; var top := H - 0.3
	var bt := minf(top - 0.06, 1.75)
	for k in 8:
		var ya := y0 + top * k / 8.0; var yb := y0 + top * (k + 1) / 8.0
		var wa := _half(u, ya, [0.0], _ri, 0.0); var wb := _half(u, yb, [0.0], _ri, 0.0)
		_m.poly("green", PackedVector3Array([Vector3(-wa, ya, z), Vector3(wa, ya, z), Vector3(wb, yb, z), Vector3(-wb, yb, z)]), F)
	# lockers: oak doors in a painted frame
	var busy := []
	for st: Dictionary in stairs:
		if _on_edge(st, u, lo.y): busy.append([float(st["across"]) - float(st["width"]) / 2, float(st["across"]) + float(st["width"]) / 2])
	if be: busy.append([be[0] - 0.06, be[1] + 0.06])
	busy.sort_custom(func(p: Array, q: Array) -> bool: return p[0] < q[0])
	var x := -w
	for b: Array in busy + [[w, w]]:
		_lockers(x, b[0], y0, minf(top, 2.05), z, face)
		x = maxf(x, b[1])
	_m.beam("rib", Vector3(-w, y0 + 0.05, z + face * 0.02), Vector3(w, y0 + 0.05, z + face * 0.02), 0.03, 0.1)
	_m.beam("oak", Vector3(-_half(u, hi.y, [0.0], _ri, 0.0), hi.y - 0.022, z + face * 0.015), Vector3(_half(u, hi.y, [0.0], _ri, 0.0), hi.y - 0.022, z + face * 0.015), 0.09, 0.05)
	if be: _berth(be[0], be[1], y0, bt, z, face)
	_m.wall(Vector3(-w - 0.5, y0, z), Vector3(w + 0.5, y0, z), H - 0.02)
	# balustrade, open where a flight arrives
	x = -w
	for b: Array in busy + [[w, w]]:
		if be and is_equal_approx(b[0], be[0] - 0.06): continue
		if b[0] - x > 0.12: _rail([Vector3(x, hi.y, z - face * 0.06), Vector3(b[0], hi.y, z - face * 0.06)])
		x = maxf(x, b[1])

func _on_edge(st: Dictionary, u: float, low: float) -> bool:
	var hi_end := 0 if float(st["level"]) > float(st["top"]) else 1
	return absf(float(st["run"][hi_end]) - u) < 0.2 and absf(minf(st["level"], st["top"]) - low) < 0.1

func _lockers(x0: float, x1: float, y0: float, h: float, z: float, face: float) -> void:
	if x1 - x0 < 0.4: return
	var n := maxi(1, roundi((x1 - x0) / 0.72))
	var w := (x1 - x0) / n
	for k in n:
		var c := x0 + w * (k + 0.5)
		var H := h - 0.26
		_m.box("oakv", Vector3(c, y0 + 0.14 + H / 2, z + face * 0.012), Vector3.RIGHT * (w - 0.07), Vector3.UP * H, Vector3.BACK * 0.024)
		for s: float in [-1.0, 1.0]:                            # stiles and rails of each leaf
			_m.box("oakv", Vector3(c + s * (w - 0.15) / 2, y0 + 0.14 + H / 2, z + face * 0.03), Vector3.RIGHT * 0.08, Vector3.UP * H, Vector3.BACK * 0.014)
			_m.box("oak", Vector3(c, y0 + 0.14 + H / 2 + s * (H - 0.08) / 2, z + face * 0.03), Vector3.RIGHT * (w - 0.23), Vector3.UP * 0.08, Vector3.BACK * 0.014)
		var kx := c + (w / 2 - 0.075) * (1 if k % 2 == 0 else -1)
		_m.tube("brass", Vector3(kx, y0 + H * 0.55, z + face * 0.03), Vector3(kx, y0 + H * 0.55, z + face * 0.062), 0.016, 10)

func _berth(x0: float, x1: float, y0: float, h: float, z: float, face: float) -> void:
	# the recess is cut out of the painted face by drawing it proud: a lined box 1 m deep set into the terrace
	var D := 0.95; var P := 0.42
	var zi := z - face * D
	_holes("green", x0, x1, y0 + P, y0 + h, z)
	var c := (x0 + x1) / 2; var w := x1 - x0
	var mid := y0 + (P + h) / 2
	_m.poly("oak", PackedVector3Array([Vector3(x0, y0 + P, zi), Vector3(x1, y0 + P, zi), Vector3(x1, y0 + h, zi), Vector3(x0, y0 + h, zi)]), Vector3(0, 0, face))
	for s: Array in [[x0, 1.0], [x1, -1.0]]:
		_m.poly("oak", PackedVector3Array([Vector3(s[0], y0 + P, z), Vector3(s[0], y0 + P, zi), Vector3(s[0], y0 + h, zi), Vector3(s[0], y0 + h, z)]), Vector3(s[1], 0, 0))
		_m.box("oakv", Vector3(float(s[0]) - float(s[1]) * 0.03, y0 + h / 2, z + face * 0.02), Vector3.RIGHT * 0.06, Vector3.UP * h, Vector3.BACK * 0.05)
	_m.poly("oak", PackedVector3Array([Vector3(x0, y0 + P, z), Vector3(x1, y0 + P, z), Vector3(x1, y0 + P, zi), Vector3(x0, y0 + P, zi)]), Vector3.UP)
	_m.poly("cream", PackedVector3Array([Vector3(x0, y0 + h, z), Vector3(x1, y0 + h, z), Vector3(x1, y0 + h, zi), Vector3(x0, y0 + h, zi)]), Vector3.DOWN)
	_m.box("oak", Vector3(c, y0 + h + 0.02, z + face * 0.02), Vector3.RIGHT * (w + 0.12), Vector3.UP * 0.06, Vector3.BACK * 0.05)
	_m.box("oak", Vector3(c, y0 + P / 2 + 0.03, z + face * 0.02), Vector3.RIGHT * w, Vector3.UP * (P + 0.1), Vector3.BACK * 0.04)
	_m.box("wool", Vector3(c, y0 + P + 0.06, z - face * D / 2), Vector3.RIGHT * (w - 0.06), Vector3.UP * 0.12, Vector3.BACK * (D - 0.1))

## Opens a rectangle in flat faces at plane z already added to `slot`.
func _holes(slot: String, x0: float, x1: float, y0: float, y1: float, z: float) -> void:
	var vs: PackedVector3Array = _m.v[slot]; var ns: PackedVector3Array = _m.n[slot]
	_m.v[slot] = PackedVector3Array(); _m.n[slot] = PackedVector3Array()
	var keep := _m.cuts
	_m.cuts = [[Plane(Vector3.RIGHT, x1), Plane(Vector3.LEFT, -x0), Plane(Vector3.UP, y1), Plane(Vector3.DOWN, -y0)]]
	for k in range(0, vs.size(), 3):
		var flat := absf(vs[k].z - z) < 0.002 and absf(vs[k + 1].z - z) < 0.002 and absf(vs[k + 2].z - z) < 0.002
		if flat: _m.poly(slot, PackedVector3Array([vs[k], vs[k + 1], vs[k + 2]]), ns[k], true)
		else:
			_m.v[slot].append_array([vs[k], vs[k + 1], vs[k + 2]]); _m.n[slot].append_array([ns[k], ns[k + 1], ns[k + 2]])
	_m.cuts = keep

# ---- stairs
func _stair(st: Dictionary) -> void:
	var ua := float(st["run"][0]); var ub := float(st["run"][1])
	var ya := float(st["level"]); var yb := float(st["top"])
	var up_far := yb > ya
	var run := ub - ua; var rise := absf(yb - ya); var w := float(st["width"]); var x := float(st["across"])
	var open: bool = st.get("open", false)
	var n := Node3D.new()
	n.name = "_Stair"
	n.set_script(load("res://core/kit/steel_stairs.gd" if open else "res://core/kit/stairs.gd"))
	n.rise = rise; n.run = run; n.width = w
	n.footstep = "wood"
	if open:
		n.tread_material = load(PAL + MATS["oak"]); n.steel_material = load(PAL + MATS["rib"])
		n.tread_thickness = 0.05; n.rail_left = false; n.rail_right = false
	else:
		n.material = load(PAL + MATS["oak"])
	n.position = Vector3(x, minf(ya, yb), -(ua if up_far else ub))
	if not up_far: n.rotation_degrees.y = 180
	add_child(n, false, Node.INTERNAL_MODE_FRONT)
	var z0 := n.position.z; var dz := -1.0 if up_far else 1.0
	var y0 := minf(ya, yb)
	var sh := rise / maxi(1, roundi(rise / 0.175))
	for sg: float in [-1.0, 1.0]:
		var sx := x + sg * (w / 2 + (0.045 if open else 0.02))
		if not open:                                          # closed string: a painted cheek either side
			var pts := PackedVector3Array([Vector3(sx, y0, z0), Vector3(sx, y0 + sh + 0.06, z0), Vector3(sx, y0 + rise + 0.0, z0 + dz * (run - run / rise * sh * 0.66)), Vector3(sx, y0 + rise, z0 + dz * run), Vector3(sx, y0, z0 + dz * run)])
			_m.prism("green", pts, Vector3(sg * 0.035, 0, 0))
			_m.beam("oak", pts[1] + Vector3(sg * 0.017, 0.01, 0), pts[2] + Vector3(sg * 0.017, 0.01, 0), 0.06, 0.035)
		var a := Vector3(sx, y0 + sh, z0 + dz * 0.05); var b := Vector3(sx, y0 + rise, z0 + dz * (run - run / rise * sh * 0.66))
		_handrail(a, b)
		_m.wall(a - Vector3.UP * 0.2, b - Vector3.UP * 0.2, 1.3)

func _handrail(a: Vector3, b: Vector3) -> void:
	var up := Vector3.UP
	_m.tube("oak", a + up * 0.92, b + up * 0.92, 0.027, 10)
	for h: float in [0.3, 0.6]: _m.tube("bright", a + up * h, b + up * h, 0.011, 6)
	var n := maxi(2, ceili(a.distance_to(b) / 1.3))
	for j in n + 1:
		var p := a.lerp(b, float(j) / n)
		_m.beam("rib", p - up * 0.05, p + up * 0.9, 0.034, 0.034, Vector3.RIGHT)

# ---- doors
func _door_dir(d: Dictionary) -> Vector2:                  # (run, across)
	return {"E": Vector2(0, 1), "W": Vector2(0, -1), "N": Vector2(1, 0), "S": Vector2(-1, 0)}[d["side"]]

## Wall line and outer face of a doorway, as distances along its direction from (0, 0).
func _door_span(d: Dictionary) -> Vector2:
	var D := _door_dir(d)
	var f: Dictionary = _fl[int(d["floor"])]
	var c := float(d["at"]); var w := float(d.get("w", 1.0)) / 2; var h := float(d.get("h", 2.1))
	var lat := Vector2(1, 0) if absf(D.y) > 0.5 else Vector2(0, 1)
	var mid := Vector2(c, 0) if absf(D.y) > 0.5 else Vector2((f.u0 + f.u1) / 2, c)
	var near := 99.0; var far := 0.0
	for s: float in [-1.0, 0.0, 1.0]:
		var p: Vector2 = mid + lat * w * s
		near = minf(near, _reach(p, D, [f.y, f.y + 0.9, f.y + 1.5, f.y + h], LINE, 0.25))
		for y: float in [f.y - 0.1, f.y + h * 0.5, f.y + h + 0.1]:
			far = maxf(far, _reach(p, D, [y], radius + 0.03, -0.18))
	return Vector2(mid.dot(D) + near, mid.dot(D) + far + 0.12)

func _door_cut(d: Dictionary) -> void:
	var D := _door_dir(d); var f: Dictionary = _fl[int(d["floor"])]
	var sp := _door_span(d)
	var O := Vector3(D.y, 0, -D.x); var S := Vector3(absf(O.z), 0, absf(O.x))
	var c := float(d["at"]) * (1.0 if absf(D.x) > 0.5 else -1.0)
	var w := float(d.get("w", 1.0)) / 2 + 0.05; var h := float(d.get("h", 2.1)) + 0.05
	_m.cuts.append([Plane(S, c + w), Plane(-S, -c + w), Plane(Vector3.UP, f.y + h), Plane(Vector3.DOWN, -f.y + 0.06), Plane(-O, -(sp.x - 0.3))])
	d["_span"] = sp

func _door(k: int) -> void:
	var d: Dictionary = doors[k]
	var D := _door_dir(d); var f: Dictionary = _fl[int(d["floor"])]
	var sp: Vector2 = d["_span"]
	d.erase("_span")
	var O := Vector3(D.y, 0, -D.x); var S := Vector3(absf(O.z), 0, absf(O.x)); var up := Vector3.UP
	var c := S * float(d["at"]) * (1.0 if absf(D.x) > 0.5 else -1.0) + up * float(f.y)
	var w := float(d.get("w", 1.0)) / 2; var h := float(d.get("h", 2.1))
	var L := sp.y - sp.x; var mid := c + O * (sp.x + sp.y) / 2
	# lined sleeve through the wall
	for s: float in [-1.0, 1.0]:
		_m.box("oakv", mid + S * s * (w + 0.03) + up * h / 2, S * 0.06, up * (h + 0.12), O * L)
		_m.box("oakv", c + O * (sp.x - 0.02) + S * s * (w + 0.045) + up * (h + 0.09) / 2, S * 0.11, up * (h + 0.09), O * 0.05)
		_m.wall(c + O * (sp.x - 0.12) + S * s * w, c + O * sp.y + S * s * w, h)
	_m.box("oak", mid + up * (h + 0.03), S * (2 * w + 0.12), up * 0.06, O * L)
	_m.box("oak", c + O * (sp.x - 0.02) + up * (h + 0.045), S * (2 * w + 0.2), up * 0.11, O * 0.05)
	_m.box("lino", mid + up * -0.03, S * (2 * w), up * 0.06, O * (L + 0.1))
	_m.box("brass", c + O * (sp.x - 0.03) + up * 0.003, S * (2 * w), up * 0.008, O * 0.06)
	var body := StaticBody3D.new()
	body.name = "_Sill"
	body.set_meta("footstep", "wood")
	var cs := CollisionShape3D.new(); var bx := BoxShape3D.new()
	bx.size = (S * 2 * w + up * 0.3 + O * (L + 0.8)).abs()
	cs.shape = bx; cs.position = mid - up * 0.15
	body.add_child(cs); add_child(body, false, Node.INTERNAL_MODE_FRONT)
	# hull flange outside, for the landing to bolt to
	for s: float in [-1.0, 1.0]: _m.box("hull", c + O * (sp.y - 0.06) + S * s * (w + 0.12) + up * h / 2, S * 0.14, up * (h + 0.4), O * 0.14)
	for y: float in [-0.13, h + 0.13]: _m.box("hull", c + O * (sp.y - 0.06) + up * y, S * (2 * w + 0.38), up * 0.14, O * 0.14)
	_attach.append(Transform3D(Basis(up.cross(-O), up, -O), c + O * sp.y))
	var mk := Marker3D.new()
	mk.name = "_Attach%d" % k; mk.transform = _attach[-1]
	add_child(mk, false, Node.INTERNAL_MODE_FRONT)
	if d.get("leaf", true):
		var z := c + O * (sp.y - 0.12)
		_m.box("oakv", z + up * h / 2, S * 2 * w, up * h, O * 0.05)
		for s: float in [-1.0, 1.0]: _m.box("oakv", z - O * 0.03 + S * s * (w - 0.06) + up * h / 2, S * 0.12, up * h, O * 0.016)
		for y: float in [0.1, h * 0.45, h - 0.06]: _m.box("oak", z - O * 0.03 + up * y, S * (2 * w - 0.24), up * (0.2 if y < 0.2 else 0.12), O * 0.016)
		_m.tube("brass", z - O * 0.03 + S * (w - 0.07) + up * 1.02, z - O * 0.09 + S * (w - 0.07) + up * 1.02, 0.024, 12)
		_m.wall(z - S * w, z + S * w, h)

# ---- outside
func _collars() -> void:
	for e: Array in [[collar_start, 0.0], [collar_end, length]]:
		if not e[0]: continue
		var mi := MeshInstance3D.new()
		mi.name = "_Collar"
		var lm := Mesher.new()
		var ri := radius + 0.16; var ro := collar_outer; var h := 0.3; var b := 0.06
		var prof := [Vector2(ri, -h + b), Vector2(ri + b, -h), Vector2(ro - b, -h), Vector2(ro, -h + b), Vector2(ro, h - b), Vector2(ro - b, h), Vector2(ri + b, h), Vector2(ri, h - b)]
		var T := Transform3D(Basis(Vector3.RIGHT, Vector3(0, _s, -_c), Vector3.RIGHT.cross(Vector3(0, _s, -_c))), Vector3(0, e[1] * _s, -e[1] * _c))
		var gone := {}
		for i in 96:
			var d := Vector3(cos(TAU * (i + 0.5) / 96), 0, sin(TAU * (i + 0.5) / 96))
			for t: float in [0.0, 0.5, 1.0]:
				for hh: float in [-h, 0.0, h]: if _in_landing(T * (d * lerpf(ri, ro, t) + Vector3.UP * hh)): gone[i] = true
		for i in 96:                                           # cheeks of the opening
			if gone.has(i): continue
			for side: int in [0, 1]:
				if not gone.has((i + (1 if side else 95)) % 96): continue
				var a := TAU * (i + side) / 96; var d := Vector3(cos(a), 0, sin(a))
				var pts := PackedVector3Array()
				for q: Vector2 in prof: pts.append(d * q.x + Vector3.UP * q.y)
				lm.poly("x", pts, Vector3(-sin(a), 0, cos(a)) * (1.0 if side else -1.0))
		for k in prof.size():
			var p: Vector2 = prof[k]; var q: Vector2 = prof[(k + 1) % prof.size()]
			var nn := Vector2((q - p).y, -(q - p).x).normalized()
			if nn.dot((p + q) / 2 - Vector2((ri + ro) / 2, 0)) < 0: nn = -nn
			for i in 96:
				if gone.has(i): continue
				var a0 := TAU * i / 96; var a1 := TAU * (i + 1) / 96
				var d0 := Vector3(cos(a0), 0, sin(a0)); var d1 := Vector3(cos(a1), 0, sin(a1))
				var Y := Vector3.UP
				var n0 := d0 * nn.x + Y * nn.y; var n1 := d1 * nn.x + Y * nn.y
				lm.tri("x", d0 * p.x + Y * p.y, d0 * q.x + Y * q.y, d1 * q.x + Y * q.y, n0, n0, n1)
				lm.tri("x", d0 * p.x + Y * p.y, d1 * q.x + Y * q.y, d1 * p.x + Y * p.y, n0, n1, n1)
		mi.free()
		mi = lm.commit(self, "x", load(PAL + "ferrite_plain.tres"))
		mi.name = "_Collar"
		mi.transform = T

## Inside the corridor a gondola landing needs outside a doorway (3 m wide, from just under the floor to 2.9 m).
func _in_landing(p: Vector3) -> bool:
	for t in _attach:
		var q := t.affine_inverse() * p
		if absf(q.x) < 1.75 and q.y > -0.35 and q.y < 2.9 and q.z < 0.3 and q.z > -3.0: return true
	return false

func _bilge() -> void:
	# one plain bulkhead lamp under each floor beside the slot, at the lowest glazed point
	var a := deg_to_rad(slot_angle)
	for f: Dictionary in _fl:
		if f.slab.y - f.slab.x < 1.0: continue
		if not (f.cut0 or f.cut1): continue                   # tower floors are lit by the rooms below them
		for u: float in [lerpf(f.slab.x, f.slab.y, 0.3), lerpf(f.slab.x, f.slab.y, 0.75)]:
			var p := Vector3(cos(a) * 1.6, f.y - 0.75, -u)
			var l := OmniLight3D.new()
			l.name = "_Bilge"
			l.position = p; l.light_color = Color(1, 0.74, 0.48); l.light_energy = bilge_energy; l.omni_range = 4.5
			l.shadow_enabled = false; l.light_specular = 0.0; l.light_volumetric_fog_energy = 0.0
			add_child(l, false, Node.INTERNAL_MODE_FRONT)

func _collide() -> void:
	for f: Dictionary in _fl:
		var body := StaticBody3D.new()
		body.name = "_Deck%d" % f.i
		body.set_meta("footstep", "wood" if f.finish == "boards" else "default")
		for part: String in f.hull:
			if f.hull[part].size() < 6: continue
			var cs := CollisionShape3D.new(); var sh := ConvexPolygonShape3D.new()
			sh.points = f.hull[part]
			cs.shape = sh; body.add_child(cs)
		add_child(body, false, Node.INTERNAL_MODE_FRONT)
	var b := StaticBody3D.new()
	b.name = "_Guards"
	for src: PackedVector3Array in [_m.faces, _m.v.get("cream", PackedVector3Array())]:
		if src.is_empty(): continue
		var cs := CollisionShape3D.new(); var sh := ConcavePolygonShape3D.new()
		sh.backface_collision = true
		sh.set_faces(src)
		cs.shape = sh; b.add_child(cs)
	add_child(b, false, Node.INTERNAL_MODE_FRONT)
