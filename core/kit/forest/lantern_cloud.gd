@tool
class_name LanternCloud
extends Node3D
## Hundreds of round glass lanterns hanging on long cords from the branches overhead, as in
## places/adv-forest/concept/dream-forest-*.png. Same lantern as HangingLantern (lantern_mesh.gd),
## drawn as three MultiMeshes (body + cord, glass, halo): three draws for all of them, no lights,
## no shadows. Recipe: docs/recipes/forest-dwelling.md.
##
## Placement (seeded, regenerated on load): `count` lanterns at random in a box `extent` (x, z
## size, centred on the origin). Each cord's top is at a height in `hang_from` (the branches) and
## its lantern at a height in `float_height`, both local y; with `follow_ground` and a Terrain in
## the scene they are measured above the ground under each lantern instead. Lanterns keep
## `min_spacing` m apart (and 0.45 m apart in plan, so no cord runs through a lower lantern).
## Kept clear: `trunks` (each Vector3 = (x, z, radius), local: columns no cord enters; list the
## giant trees and stair rings), `avoid` (local AABBs no lantern or cord enters), `keep_clear` (a
## local polyline, y ignored) with `keep_clear_radius` (no lantern within that many m of it).
##
## Lighting as an event: `lit` (0..1) lights them as a wave spreading from `wave_origin` (local):
## each lantern's rank = its plan distance from wave_origin / the farthest one's (INSTANCE_CUSTOM.r),
## and a lantern's brightness = clamp((lit - rank * (1 - wave_soft)) / wave_soft). So a Sequence
## step tweening `lit` 0 -> 1 over 10-20 s lights the forest outward from the origin with a soft
## front `wave_soft` wide (0.05 = crisp, one by one; 1 = all together). Instance data per lantern:
## (rank, phase, cord length, brightness variation). The editor and the harness show the exported `lit`.
##
## Look: `glow` (glass emission energy), `glow_color`, `flicker` (0..1), `sway` (radians),
## `halo_size` (m), `halo_energy`, `halo_fade` (m), `size_range` (scale of the 0.30 m globe), `seed`.

const LM = preload("res://core/kit/forest/lantern_mesh.gd")

@export var count := 150:
	set(v): count = maxi(v, 0); _queue()
@export var extent := Vector2(40, 40):
	set(v): extent = v; _queue()
@export var hang_from := Vector2(14, 22):
	set(v): hang_from = v; _queue()
@export var float_height := Vector2(3, 15):
	set(v): float_height = v; _queue()
@export var follow_ground := true:
	set(v): follow_ground = v; _queue()
@export var min_spacing := 1.2:
	set(v): min_spacing = v; _queue()
@export var min_cord := 0.6:
	set(v): min_cord = v; _queue()
@export var size_range := Vector2(0.85, 1.2):
	set(v): size_range = v; _queue()
@export var trunks := PackedVector3Array():
	set(v): trunks = v; _queue()
@export var avoid: Array[AABB] = []:
	set(v): avoid = v; _queue()
@export var keep_clear := PackedVector3Array():
	set(v): keep_clear = v; _queue()
@export var keep_clear_radius := 2.0:
	set(v): keep_clear_radius = v; _queue()
## Stop drawing the whole cloud beyond this many metres from its node (0 = always drawn). The cloud is
## three MultiMeshes over its whole extent, so without it every lantern is drawn from anywhere in view.
@export var draw_distance := 0.0:
	set(v): draw_distance = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()
@export_group("Lighting")
@export_range(0.0, 1.0) var lit := 0.0:
	set(v):
		lit = v
		LM.apply(_mmis, {"lit": lit})
@export var wave_origin := Vector3.ZERO:
	set(v): wave_origin = v; _queue()
@export_range(0.01, 1.0) var wave_soft := 0.2:
	set(v): wave_soft = v; _apply()
@export var glow := 3.0:
	set(v): glow = v; _apply()
@export var glow_color := Color(1.0, 0.66, 0.32):
	set(v): glow_color = v; _apply()
@export_range(0.0, 1.0) var flicker := 0.08:
	set(v): flicker = v; _apply()
@export var sway := 0.025:
	set(v): sway = v; _apply()
@export var halo_size := 0.5:
	set(v): halo_size = v; _apply()
@export var halo_energy := 1.0:
	set(v): halo_energy = v; _apply()
@export var halo_fade := 40.0:
	set(v): halo_fade = v; _apply()
@export_group("")

var _mmis: Array[MultiMeshInstance3D] = []
var _queued := false
## Local positions of the lanterns' tops (for scripts and reviewers).
var lanterns := PackedVector3Array()


func _ready() -> void:
	_rebuild()


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


func _ok(p: Vector3, top: float) -> bool:
	for t in trunks:
		if Vector2(p.x - t.x, p.z - t.y).length() < t.z + 0.4: return false
	for b: AABB in avoid:
		if p.x > b.position.x and p.x < b.end.x and p.z > b.position.z and p.z < b.end.z \
				and p.y - 0.5 < b.end.y and top > b.position.y:
			return false
	if keep_clear.size() >= 2 and keep_clear_radius > 0.0:
		var q := Vector2(p.x, p.z)
		for i in keep_clear.size() - 1:
			var a := Vector2(keep_clear[i].x, keep_clear[i].z)
			var b := Vector2(keep_clear[i + 1].x, keep_clear[i + 1].z)
			var ab := b - a
			var f := clampf((q - a).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
			if q.distance_to(a + ab * f) < keep_clear_radius: return false
	return true


func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if String(c.name).begins_with("_"):
			remove_child(c); c.queue_free()
	_mmis.clear()
	lanterns = PackedVector3Array()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var TM = load("res://core/kit/traversal/timber_mesh.gd")
	var g: Node = TM.find_ground(self, NodePath()) if follow_ground and is_inside_tree() else null
	var pts: Array = []        # [lantern pos (local), cord length, scale]
	var tries := 0
	while pts.size() < count and tries < count * 40:
		tries += 1
		var x := rng.randf_range(-extent.x * 0.5, extent.x * 0.5)
		var z := rng.randf_range(-extent.y * 0.5, extent.y * 0.5)
		var base := 0.0
		if g != null:
			base = TM.to_local_y(self, Vector3(x, 0, z), TM.ground_y(self, g, Vector3(x, 0, z)))
		var top := base + rng.randf_range(hang_from.x, hang_from.y)
		var y := base + rng.randf_range(float_height.x, float_height.y)
		y = minf(y, top - min_cord)
		if y < base + float_height.x * 0.8: continue
		var p := Vector3(x, y, z)
		if not _ok(p, top): continue
		var close := false
		for q in pts:
			var qp: Vector3 = q[0]
			if qp.distance_to(p) < min_spacing or Vector2(qp.x - x, qp.z - z).length() < 0.45:
				close = true; break
		if close: continue
		pts.append([p, top - y, rng.randf_range(size_range.x, size_range.y)])
	var dmax := 0.001
	for q in pts:
		var qp: Vector3 = q[0]
		dmax = maxf(dmax, Vector2(qp.x - wave_origin.x, qp.z - wave_origin.z).length())
	var items := []
	var lo := Vector3.INF; var hi := -Vector3.INF
	for q in pts:
		var p: Vector3 = q[0]; var cord: float = q[1]; var s: float = q[2]
		var rank := Vector2(p.x - wave_origin.x, p.z - wave_origin.z).length() / dmax
		var xf := Transform3D(Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * s), p)
		items.append({"xf": xf, "custom": Color(rank, rng.randf(), cord, rng.randf())})
		lanterns.append(p)
		lo = lo.min(p - Vector3(0.6, 0.6, 0.6)); hi = hi.max(p + Vector3(0.6, cord + 0.2, 0.6))
	if items.is_empty(): return
	var aabb := AABB(lo - Vector3(1, 1, 1), hi - lo + Vector3(2, 2, 2))
	_mmis = LM.build(self, "_Lanterns", items, aabb, false)
	for mmi in _mmis:
		mmi.visibility_range_end = draw_distance
		mmi.visibility_range_end_margin = 10.0 if draw_distance > 0.0 else 0.0
		mmi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_DISABLED
	_apply()


func _apply() -> void:
	LM.apply(_mmis, {"lit": lit, "soft": wave_soft, "glow": glow, "glow_color": glow_color,
		"flicker": flicker, "sway": sway, "halo_size": halo_size, "halo_energy": halo_energy,
		"halo_fade": halo_fade})
