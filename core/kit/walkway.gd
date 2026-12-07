@tool
extends Node3D
## Steel gallery / catwalk: a deck framed by white steel channels, optional legs and wall brackets,
## optional railings on any edge with gaps where stairs, ladders or doors meet it.
## Origin = centre of the START edge, at deck-top height. Runs toward -Z for `length`; `width`
## across X. Sides: "l" = -X edge, "r" = +X edge, "s" = start edge (z = 0), "e" = end edge.
## gaps: Array of {"side": "l"|"r"|"s"|"e", "at": centre, "w": width}. For l/r, `at` = distance
##   from the start edge; for s/e, `at` = offset from the centreline along +X.
## Legs stand on the floor `leg_height` below the deck top; a leg that would fall inside a railing
## gap on its side, or inside a `leg_skip` range (Vector2(from, to) along the length), is left out.
## Deck collision is a box; railings get thin invisible walls (see steel_mesh.gd). One mesh.
const SteelMesh = preload("res://core/kit/steel_mesh.gd")

@export var length := 6.0:
	set(v): length = v; _queue()
@export var width := 1.2:
	set(v): width = v; _queue()
@export var deck_thickness := 0.04:
	set(v): deck_thickness = v; _queue()
@export var beam_depth := 0.2:           ## edge channel depth below the deck top
	set(v): beam_depth = v; _queue()
@export var panel_length := 1.0:         ## deck panel seams every n m (0 = one piece)
	set(v): panel_length = v; _queue()
@export var deck_material: Material:     ## steel_grating.tres, birch, white_steel…
	set(v): deck_material = v; _queue()
@export var steel_material: Material:    ## white_steel.tres
	set(v): steel_material = v; _queue()
@export_group("Railings")
@export var rail_left := true:
	set(v): rail_left = v; _queue()
@export var rail_right := true:
	set(v): rail_right = v; _queue()
@export var rail_start := false:
	set(v): rail_start = v; _queue()
@export var rail_end := false:
	set(v): rail_end = v; _queue()
@export var gaps: Array = []:
	set(v): gaps = v; _queue()
@export var rail_height := 1.05:
	set(v): rail_height = v; _queue()
@export var mid_rails := 2:
	set(v): mid_rails = v; _queue()
@export var balusters := false:
	set(v): balusters = v; _queue()
@export var toe_board := true:
	set(v): toe_board = v; _queue()
@export var post_spacing := 1.4:
	set(v): post_spacing = v; _queue()
@export_group("Supports")
@export var legs := "":                  ## sides with legs: "lr", "r", ""…
	set(v): legs = v; _queue()
@export var leg_height := 2.4:            ## deck top to floor
	set(v): leg_height = v; _queue()
@export var leg_spacing := 3.0:
	set(v): leg_spacing = v; _queue()
@export var leg_skip := PackedVector2Array():
	set(v): leg_skip = v; _queue()
@export var brackets := "":              ## wall knee-brackets under this side ("l" or "r")
	set(v): brackets = v; _queue()
@export_group("")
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
	var m := SteelMesh.new()
	var L := length; var hw := width / 2.0; var D := beam_depth
	var ft := 0.06   # flange width
	var t := 0.01    # plate thickness
	# --- frame: side and end channels
	for sx in [-1.0, 1.0]:
		var x: float = sx * (hw - t / 2)
		m.box("steel", Vector3(x, -D / 2, -L / 2), Vector3(t, D, L))
		m.box("steel", Vector3(sx * (hw - ft / 2), -t / 2, -L / 2), Vector3(ft, t, L))
		m.box("steel", Vector3(sx * (hw - ft / 2), -D + t / 2, -L / 2), Vector3(ft, t, L))
	for z in [-t / 2, -L + t / 2]:
		var zin: float = -ft / 2 if z > -L / 2 else -L + ft / 2
		m.box("steel", Vector3(0, -D / 2, z), Vector3(width - 2 * t, D, t))
		m.box("steel", Vector3(0, -t / 2, zin), Vector3(width - 2 * ft, t, ft))
	# --- deck panels between the flanges, cross members under each seam
	var dl := L - 2 * ft
	var np := 1 if panel_length <= 0.0 else maxi(1, roundi(dl / panel_length))
	var pl := dl / np
	var seam := 0.006 if np > 1 else 0.0
	for i in np:
		var z0 := -ft - pl * i - seam / 2 * float(i > 0)
		var z1 := -ft - pl * (i + 1) + seam / 2 * float(i < np - 1)
		var top := PackedVector3Array([Vector3(-hw + ft, 0, z0), Vector3(hw - ft, 0, z0), Vector3(hw - ft, 0, z1), Vector3(-hw + ft, 0, z1)])
		m.prism("deck", top, Vector3(0, -deck_thickness, 0), Vector3.RIGHT)
		if i > 0:
			m.box("steel", Vector3(0, -deck_thickness - 0.025, -ft - pl * i), Vector3(width - 2 * t, 0.05, 0.05))
	# --- railings around the perimeter, minus gaps
	var ins := 0.03
	var hx := hw - ins
	var A := Vector3(-hx, 0, -ins); var B := Vector3(-hx, 0, -L + ins)
	var C := Vector3(hx, 0, -L + ins); var Dd := Vector3(hx, 0, -ins)
	var edges := [["l", A, B, rail_left], ["e", B, C, rail_end], ["r", C, Dd, rail_right], ["s", Dd, A, rail_start]]
	var runs: Array = []
	var corners: Array = []
	var base := 0.0
	for e in edges:
		var k: String = e[0]; var p0: Vector3 = e[1]; var p1: Vector3 = e[2]
		var el := p0.distance_to(p1)
		if e[3]:
			var cuts: Array = []
			for g in gaps:
				if str(g.get("side", "")) != k: continue
				var at: float = g.get("at", 0.0); var gw: float = g.get("w", 1.0)
				var c := 0.0
				match k:
					"l": c = at - ins
					"r": c = (L - ins) - at
					"e": c = at + hx
					"s": c = hx - at
				cuts.append(Vector2(c - gw / 2, c + gw / 2))
			cuts.sort_custom(func(p, q): return p.x < q.x)
			var cur := 0.0
			for cut in cuts:
				if cut.x > cur + 0.01: runs.append(Vector2(base + cur, base + minf(cut.x, el)))
				cur = maxf(cur, cut.y)
			if cur < el - 0.01: runs.append(Vector2(base + maxf(cur, 0.0), base + el))
		base += el
		corners.append(base)
	var P := base
	var merged: Array = []
	for r in runs:
		if merged.size() > 0 and absf(merged[-1].y - r.x) < 1e-3: merged[-1].y = r.y
		else: merged.append(r)
	if merged.size() > 1 and merged[0].x < 1e-3 and absf(merged[-1].y - P) < 1e-3:
		merged[0] = Vector2(merged[-1].x - P, merged[0].y)
		merged.pop_back()
	var loop := [A, B, C, Dd]
	var corner_s := [0.0, corners[0], corners[1], corners[2]]
	for r in merged:
		var pts := PackedVector3Array([_perim(loop, corner_s, P, r.x)])
		for k in range(-1, 9):   # corners (also the wrapped ones) strictly inside the run
			var cs: float = corner_s[posmod(k, 4)] + P * floori(k / 4.0)
			if cs > r.x + 1e-3 and cs < r.y - 1e-3: pts.append(loop[posmod(k, 4)])
		pts.append(_perim(loop, corner_s, P, r.y))
		m.railing(pts, {"height": rail_height, "mid_rails": mid_rails, "balusters": balusters,
			"toe_board": toe_board, "post_spacing": post_spacing})
	# --- legs
	var col: Array = [{"pos": Vector3(0, -0.05, -L / 2), "size": Vector3(width, 0.1, L)}]
	var lh := leg_height
	if legs != "" and lh > D + 0.1:
		var n := maxi(1, ceili((L - 0.2) / leg_spacing))
		for side in legs:
			var sx := -1.0 if side == "l" else 1.0
			var x := sx * (hw - 0.05)
			for j in n + 1:
				var s := 0.1 + (L - 0.2) * j / n
				if _skip_leg(side, s): continue
				var z := -s
				m.beam("steel", Vector3(x, -lh, z), Vector3(x, -D, z), 0.08, 0.08, Vector3.BACK)
				m.box("steel", Vector3(x, -lh + 0.005, z), Vector3(0.2, 0.01, 0.2))
				for dz in [-1.0, 1.0]:   # knee braces along the run
					var zb: float = z + dz * 0.45
					if zb > -0.05 or zb < -L + 0.05: continue
					m.beam("steel", Vector3(x, -D - 0.45, z + dz * 0.03), Vector3(x, -D, zb), 0.05, 0.05, Vector3(1, 0, 0))
				col.append({"pos": Vector3(x, -(lh + D) / 2, z), "size": Vector3(0.1, lh - D, 0.1)})
			# tie between the leg pair on two-sided catwalks happens via knee braces only (keeps headroom)
	# --- wall brackets (arm under the deck + diagonal strut back to the wall)
	if brackets != "":
		var n2 := maxi(1, ceili((L - 0.2) / leg_spacing))
		for side in brackets:
			var sx := -1.0 if side == "l" else 1.0
			for j in n2 + 1:
				var z := -(0.1 + (L - 0.2) * j / n2)
				var wall_x := sx * hw
				var tip_x := -sx * (hw - 0.1)
				m.beam("steel", Vector3(wall_x, -D - 0.04, z), Vector3(tip_x, -D - 0.04, z), 0.06, 0.08, Vector3.UP)
				m.beam("steel", Vector3(wall_x, -D - 0.08 - width * 0.55, z), Vector3(lerpf(wall_x, tip_x, 0.65), -D - 0.08, z), 0.05, 0.05, Vector3.UP)
				m.box("steel", Vector3(wall_x - sx * 0.005, -D - width * 0.3, z), Vector3(0.01, width * 0.6 + 0.2, 0.16))
	m.commit(self, {"steel": steel_material, "deck": deck_material}, cast_shadows, steel_material)
	m.commit_collision(self)
	SteelMesh.boxes_body(self, col, footstep, "_Deck")

func _skip_leg(side: String, s: float) -> bool:
	for r in leg_skip:
		if s >= r.x and s <= r.y: return true
	if side == "l" or side == "r":
		for g in gaps:
			if str(g.get("side", "")) == side:
				var at: float = g.get("at", 0.0); var gw: float = g.get("w", 1.0)
				if absf(s - at) < gw / 2 + 0.15: return true
	return false

func _perim(loop: Array, cs: Array, P: float, s: float) -> Vector3:
	s = fposmod(s, P)
	if s > P - 1e-4 and s > 0.0: s = P   # keep the run end on the closing corner
	for k in 4:
		var s0: float = cs[k]
		var s1: float = cs[k + 1] if k < 3 else P
		if s <= s1 + 1e-5:
			var a: Vector3 = loop[k]; var b: Vector3 = loop[(k + 1) % 4]
			return a.lerp(b, clampf((s - s0) / maxf(s1 - s0, 1e-6), 0, 1))
	return loop[0]
