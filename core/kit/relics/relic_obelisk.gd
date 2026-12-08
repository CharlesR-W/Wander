@tool
class_name RelicObelisk
extends Relic
## An obelisk or a rough standing stone (docs/recipes/relics.md). Origin = the ground at its foot.
##   kind      "obelisk" (dressed, tapering square shaft, pyramidion, on a stepped pedestal, banded with
##             `trim` metal near the top) or "monolith" (a rough slab, slightly twisted, no pedestal)
##   height    of the shaft (m); base = its width at the foot (default height / 10)
##   state     standing / leaning (`lean` degrees, toward -Z) / toppled (lying in 2-3 pieces beside its
##             empty pedestal) / stump (snapped at a third, the shard lying by it)
##   capped    a metal cap on the pyramidion (`trim`), the kind that once caught the sun
## Collision: shaft or pieces (boxes), pedestal.

@export_enum("obelisk", "monolith") var kind := 0:
	set(v): kind = v; _queue()
@export var stuff := "stone":
	set(v): stuff = v; _queue()
@export var trim := "bronze":
	set(v): trim = v; _queue()
@export var height := 9.0:
	set(v): height = v; _queue()
@export var base := 0.0:
	set(v): base = v; _queue()
@export_enum("standing", "leaning", "toppled", "stump") var state := 0:
	set(v): state = v; _queue()
@export var lean := 9.0:
	set(v): lean = v; _queue()
@export var capped := true:
	set(v): capped = v; _queue()
@export var pedestal := true:
	set(v): pedestal = v; _queue()


func _build() -> void:
	var m := new_mesh()
	var d := new_mesh()
	var H := height
	var B := base if base > 0.0 else H / 10.0
	var ob := kind == 0
	var py := 0.0
	if ob and pedestal:
		var p1 := B * 2.4
		var p2 := B * 1.7
		m.box("s", T(Vector3(0, 0.25 - 0.4, 0)), Vector3(p1, 1.3, p1))
		m.box("s", T(Vector3(0, 0.9 - 0.4 + 0.25, 0)), Vector3(p2, 0.9 + 0.1, p2))
		d.box("s", T(Vector3(0, 1.32, 0)), Vector3(p2 + 0.16, 0.12, p2 + 0.16))
		py = 1.3
		col_box(T(Vector3(0, 0.45, 0)), Vector3(p1, 1.3, p1))
		col_box(T(Vector3(0, 1.0, 0)), Vector3(p2, 0.9, p2))
	# the shaft, built in its own frame (foot at origin, up = +Y), then placed by state
	var shaft := RelicMesh.new()
	var top_w := B * (0.68 if ob else 0.6)
	var pyr := B * 0.9 if ob else 0.0
	var sh := H - pyr
	var cut := 1.0
	if state == 3:
		cut = 0.34
	if ob:
		var bot := RelicMesh.rect(B, B)
		var tw := lerpf(B, top_w, cut)
		shaft.loft("s", Transform3D.IDENTITY, bot, RelicMesh.rect(tw, tw), 0.0, sh * cut, cut >= 1.0 and pyr <= 0.0)
		if cut >= 1.0:
			shaft.loft("c" if capped else "s", Transform3D.IDENTITY, RelicMesh.rect(top_w, top_w), RelicMesh.rect(0.02, 0.02), sh, H, false)
			# metal bands below the pyramidion
			for k in 2:
				var by := sh - 0.35 - k * 0.55
				var bw := lerpf(B, top_w, by / sh) + 0.05
				shaft.box("c", T(Vector3(0, by, 0)), Vector3(bw, 0.16, bw))
		else:
			_snap(shaft, tw, sh * cut)
	else:
		# monolith: an irregular slab, wider than deep, twisted a little, tapering to a rounded crown
		var w0 := B * 1.4
		var d0 := B * 0.7
		var tw2 := rng.randf_range(-8.0, 8.0)
		var hh := H * cut
		var n := 4
		var prev := _slab(w0, d0, 0.0, 0.0)
		for k in n:
			var f := float(k + 1) / n
			var nxt := _slab(w0 * lerpf(1.0, 0.55, f * f) * rng.randf_range(0.92, 1.05), d0 * lerpf(1.0, 0.8, f) , tw2 * f, rng.randf_range(-0.08, 0.08) * B)
			shaft.loft("s", Transform3D.IDENTITY, prev, nxt, hh * k / n, hh * f, k == n - 1)
			prev = nxt
	# place the shaft by state
	var place := Transform3D.IDENTITY
	match state:
		0, 3:
			place = T(Vector3(0, py, 0))
		1:
			place = T(Vector3(0, py, 0), Vector3(-lean, 0, rng.randf_range(-3, 3)))
		2:
			# toppled: lying toward -Z, broken in two, the top piece skewed; pedestal empty
			var piece := RelicMesh.new()
			var a := T(Vector3(0.3, B * 0.42, -0.6 - B * 1.4), Vector3(-88, 4, 0))
			var cut_at := 0.58
			var low := RelicMesh.new()
			if ob:
				var wm := lerpf(B, top_w, cut_at)
				low.loft("s", Transform3D.IDENTITY, RelicMesh.rect(B, B), RelicMesh.rect(wm, wm), 0.0, sh * cut_at, true)
				m.merge_from(low, a)
				var b := T(Vector3(-0.5, B * 0.36, -0.6 - B * 1.4 - sh * cut_at - 0.7), Vector3(-90, -9, 3))
				piece.loft("s", Transform3D.IDENTITY, RelicMesh.rect(wm, wm), RelicMesh.rect(top_w, top_w), 0.0, sh * (1.0 - cut_at), false)
				piece.loft("c" if capped else "s", Transform3D.IDENTITY, RelicMesh.rect(top_w, top_w), RelicMesh.rect(0.02, 0.02), sh * (1.0 - cut_at), sh * (1.0 - cut_at) + pyr, false)
				m.merge_from(piece, b)
				col_box(a * T(Vector3(0, sh * cut_at / 2, 0)), Vector3(B, sh * cut_at, B))
				col_box(b * T(Vector3(0, sh * (1.0 - cut_at) / 2, 0)), Vector3(wm, sh * (1.0 - cut_at), wm))
			else:
				m.merge_from(shaft, T(Vector3(0, B * 0.3, -0.4), Vector3(-87, rng.randf_range(-20, 20), 6)))
				col_box(T(Vector3(0, B * 0.3, -0.4 - H / 2), Vector3(0, 0, 0)), Vector3(B * 1.4, B * 0.7, H))
			add_mesh(m, {"s": stuff, "c": trim})
			add_mesh(d, {"s": stuff}, null, "Detail", true)
			return
	m.merge_from(shaft, place)
	if state == 3:
		# the shard lies by the stump
		var tw3 := lerpf(B, top_w, cut)
		var sh2 := RelicMesh.new()
		sh2.loft("s", Transform3D.IDENTITY, RelicMesh.rect(tw3, tw3), RelicMesh.rect(lerpf(B, top_w, 0.6), lerpf(B, top_w, 0.6)), 0.0, sh * 0.26, true)
		m.merge_from(sh2, T(Vector3(B * 1.6, B * 0.4, -B * 0.4), Vector3(-90, 30, 0)))
	var cb_h := H * cut
	col_box(place * T(Vector3(0, cb_h / 2, 0)), Vector3(B, cb_h, B if ob else B * 0.7))
	add_mesh(m, {"s": stuff, "c": trim})
	add_mesh(d, {"s": stuff}, null, "Detail", true)


func _slab(w: float, dp: float, rot: float, off: float) -> PackedVector2Array:
	var o := PackedVector2Array()
	var pts := [Vector2(-0.5, -0.35), Vector2(-0.2, -0.5), Vector2(0.25, -0.48), Vector2(0.5, -0.2), Vector2(0.48, 0.3), Vector2(0.15, 0.5), Vector2(-0.3, 0.45), Vector2(-0.5, 0.15)]
	for p in pts:
		var q := Vector2(p.x * w, p.y * dp * 2.0).rotated(deg_to_rad(rot)) + Vector2(off, 0)
		o.append(q)
	return o


func _snap(sh: RelicMesh, w: float, y: float) -> void:
	# a jagged break on top of a stump: a few tilted shards
	for k in 3:
		var s := Vector3(w * rng.randf_range(0.4, 0.7), w * rng.randf_range(0.2, 0.45), w * rng.randf_range(0.4, 0.7))
		sh.box("s", T(Vector3(rng.randf_range(-0.2, 0.2) * w, y + s.y * 0.2, rng.randf_range(-0.2, 0.2) * w), Vector3(rng.randf_range(-20, 20), rng.randf() * 90, rng.randf_range(-20, 20))), s)
