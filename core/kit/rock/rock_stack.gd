@tool
class_name RockStack
extends Node3D
## Sea stack / rock pillar / hoodoo, 5-60 m (docs/recipes/rock-forms.md). Built at load.
## Origin = centre of the base at ground (or sea) level; the column rises `height` m and is buried
## `sink` m below. Plan shape: an irregular blocky outline (`lobes`) that turns slowly with height;
## walls carry horizontal beds (`strata`: ledges with undercuts) and vertical joints (`joints`); a
## wave-cut `notch` at `notch_y` (sea level for a stack in the sea); the foot flares out (`flare`).
## `top_radius` < 1 tapers it; `waist` pinches it at mid-height (a hoodoo); `lean` (deg) toward
## `lean_dir` (deg, 0 = +X). The top is a low irregular dome; `cap_material` (e.g. a grass ground
## material) covers it when set. Collision: trimesh (convex is too coarse for a notch you can stand in).

@export var height := 24.0:
	set(v): height = v; _queue()
@export var radius := 5.0:
	set(v): radius = v; _queue()
## Plan aspect: x radius / z radius.
@export var aspect := 1.3:
	set(v): aspect = v; _queue()
@export_range(0.2, 1.6) var top_radius := 0.75:
	set(v): top_radius = v; _queue()
## Pinch at mid-height (fraction of the radius, 0 = none, 0.4 = hoodoo).
@export_range(0.0, 0.7) var waist := 0.0:
	set(v): waist = v; _queue()
@export_range(0.0, 0.7) var lobes := 0.18:
	set(v): lobes = v; _queue()
## Plan outline: a polygon of this many corners (blocky, jointed rock); 0 = smooth round.
@export var facets := 7:
	set(v): facets = v; _queue()
## Flat (tabular) top that can carry a monument: its height is `top_y()`. False = a low dome.
@export var flat_top := true:
	set(v): flat_top = v; _queue()
@export var strata := 0.18:
	set(v): strata = v; _queue()
@export var strata_h := 2.2:
	set(v): strata_h = v; _queue()
@export var joints := 0.7:
	set(v): joints = v; _queue()
@export var roughness := 1.0:
	set(v): roughness = v; _queue()
@export var notch_y := 0.6:
	set(v): notch_y = v; _queue()
## Wave-cut notch depth (m, 0 = none).
@export var notch := 0.0:
	set(v): notch = v; _queue()
## The foot spreads by this fraction over its lowest 3 m (a scree / boulder apron).
@export var flare := 0.25:
	set(v): flare = v; _queue()
## Height (local) of the high-tide line: rock below it is dark and wet. -100 = dry land.
@export var wet_line := 1.6:
	set(v): wet_line = v; _queue()
@export var lean := 0.0:
	set(v): lean = v; _queue()
@export var lean_dir := 0.0:
	set(v): lean_dir = v; _queue()
@export var sink := 3.0:
	set(v): sink = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
## Optional: the top (above the last bed) in this material instead.
@export var cap_material: Material:
	set(v): cap_material = v; _queue()
## Facet size (m): smaller = finer, more triangles.
@export var cell := 0.55:
	set(v): cell = v; _queue()
@export var collide := true:
	set(v): collide = v; _queue()
@export var footstep := "stone":
	set(v): footstep = v; set_meta("footstep", v)

var _queued := false
var _built: Array[Node] = []
var _corners: Array[Vector3] = []   # plan polygon: (angle, radius, twist per 20 m)


## Plan polygon radius factor at angle th (straight faces between corners), turning slowly with height.
func _poly(th: float, y: float) -> float:
	if _corners.size() < 3: return 1.0
	var n := _corners.size()
	var best := 1e9
	# distance to the polygon boundary along direction th: min over edges of the ray hit
	var dir := Vector2(cos(th), sin(th))
	for i in n:
		var a := _corners[i]; var b := _corners[(i + 1) % n]
		var ta := a.x + a.z * y / 20.0; var tb := b.x + b.z * y / 20.0
		var pa := Vector2(cos(ta), sin(ta)) * a.y
		var pb := Vector2(cos(tb), sin(tb)) * b.y
		var e := pb - pa
		var den := dir.x * e.y - dir.y * e.x
		if absf(den) < 1e-6: continue
		var t := (pa.x * e.y - pa.y * e.x) / den
		var u := (pa.x * dir.y - pa.y * dir.x) / den
		if t > 0.0 and u >= -0.001 and u <= 1.001: best = minf(best, t)
	return best if best < 1e8 else 1.0


func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild.call_deferred()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


## Height of the (flat) top above the origin: stand a monument here.
func top_y() -> float:
	return height


func _rebuild() -> void:
	_queued = false
	for n in _built:
		if is_instance_valid(n): n.queue_free()
	_built.clear()
	var xf := global_transform if is_inside_tree() else Transform3D.IDENTITY
	var d := RockMesh.Disp.new(seed, maxf(radius * 0.9, 2.5), 2.0, maxf(radius * 0.55, 1.6))
	d.lump_amp = 0.35 * roughness * clampf(radius / 4.0, 0.5, 1.6)
	d.ridge_amp = 0.2 * roughness
	d.joint_amp = joints * roughness
	d.strata_amp = strata * roughness
	d.strata_h = strata_h
	var plan := FastNoiseLite.new()
	plan.seed = seed + 5; plan.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	plan.frequency = 1.0; plan.fractal_octaves = 3
	_corners.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed * 7919 + 13
	if facets >= 3:
		var a0 := rng.randf() * TAU
		for i in facets:
			_corners.append(Vector3(a0 + TAU * (i + rng.randf_range(-0.3, 0.3)) / facets, rng.randf_range(0.85, 1.12), rng.randf_range(-0.6, 0.6)))
	var cols := clampi(int(TAU * radius * maxf(aspect, 1.0) / cell), 24, 160)
	var top := height
	var rows_n := int(ceil((top + sink) / cell))
	var ld := Vector3(cos(deg_to_rad(lean_dir)), 0, sin(deg_to_rad(lean_dir))) * tan(deg_to_rad(lean))
	var rows: Array = []
	var dark: Array = []
	# the dome on top: a few rings closing in
	var dome_n := maxi(4, int(radius * 1.2 / cell))
	var total := rows_n + dome_n
	for r in total + 1:
		var y: float; var close := 0.0
		if r <= rows_n:
			y = -sink + (top + sink) * r / rows_n
		else:
			close = float(r - rows_n) / dome_n
			y = top + (0.12 if flat_top else radius * 0.22) * sin(close * PI * 0.5) * (1.0 - 0.3 * close)
		var t := clampf(y / maxf(top, 0.1), 0.0, 1.0)
		var rr := radius * lerpf(1.0, top_radius, t)
		rr *= 1.0 - waist * sin(clampf((t - 0.15) / 0.7, 0.0, 1.0) * PI)
		rr *= 1.0 + flare * (1.0 - smoothstep(-0.5, 3.0, y))
		rr *= sqrt(maxf(1.0 - close * close, 0.0))
		var ctr := ld * maxf(y, 0.0)
		var row := PackedVector3Array(); var drow := PackedFloat32Array()
		for c in cols:
			var th := TAU * c / cols
			var dir := Vector3(cos(th), 0, sin(th))
			# blocky plan outline that turns slowly with height
			var lob := plan.get_noise_3d(dir.x * 0.9 + seed, y / 14.0, dir.z * 0.9)
			var rp := rr * (1.0 + lobes * lob * 1.6) * _poly(th, y)
			var p := ctr + Vector3(dir.x * rp * sqrt(aspect), y, dir.z * rp / sqrt(aspect))
			var n := Vector3(dir.x / sqrt(aspect), 0, dir.z * sqrt(aspect)).normalized()
			if close > 0.0:
				n = n.lerp(Vector3.UP, close).normalized()
			var dd := d.at(xf * p, (xf.basis * n).normalized()) * (1.0 - close * 0.6)
			if notch > 0.0:
				dd -= notch * exp(-pow((y - notch_y) / 0.9, 2.0)) * (1.0 - close)
			p += n * dd
			row.append(p)
			# wet, weed-dark rock below the tide line (`wet_line`), then a short fade
			drow.append(lerpf(0.5, 1.0, smoothstep(wet_line - 0.3, wet_line + 1.2, y)) if wet_line > -50.0 else lerpf(0.72, 1.0, smoothstep(-1.0, 6.0, y)))
		rows.append(row); dark.append(drow)
	var cap_from := rows_n - int(strata_h / cell) if cap_material else total + 1
	var rm := RockMesh.new()
	rm.add_grid(rows.slice(0, mini(cap_from + 1, rows.size())), true, true, Callable(), dark.slice(0, mini(cap_from + 1, dark.size())))
	var mi := rm.commit(self, RockMesh.skin(material), collide, 1.3, true, "Stack")
	_own(mi)
	if cap_from < total:
		var cm := RockMesh.new()
		cm.add_grid(rows.slice(cap_from), true, true, Callable(), dark.slice(cap_from))
		_own(cm.commit(self, RockMesh.skin(cap_material), collide, 0.6, false, "Cap"))
	# the very top: close the hole with a fan-ish last ring
	var last: PackedVector3Array = rows[rows.size() - 1]
	var cen := Vector3.ZERO
	for p in last: cen += p
	cen /= last.size()
	var mid := PackedVector3Array()
	for c in cols: mid.append(cen + Vector3.UP * 0.05)
	var fan := [last, mid]
	var fm := RockMesh.new()
	fm.add_grid(fan, true, true)
	_own(fm.commit(self, RockMesh.skin(cap_material if cap_material else material), false, 0.0, false, "Top"))


func _own(n: Node) -> void:
	_built.append(n)
	n.set_meta("footstep", footstep)
	for c in n.get_children(): c.set_meta("footstep", footstep)
