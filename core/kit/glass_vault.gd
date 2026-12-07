@tool
class_name GlassVault
extends Node3D
## A long glazed barrel-vaulted hall: vertical glass side walls up to the springing line, a faceted
## glass vault over them, thin ribs every `rib_spacing`, purlins along every facet edge, transoms,
## eaves beam, base sill, optional heavier wall columns, glazed/solid/open end walls with doors,
## a floor, collision, and optional snow drifted against the outside of the side glass.
##
## Origin = centre of the floor at mid-length. The hall runs along Z (from -length/2 = "n" end
## to +length/2 = "s" end); X is across ("w" side = -X, "e" side = +X); the glass is at x = ±width/2.
## Interior height to the crown = wall_height + rise (rise <= width/2; width/2 = semicircle).
##
## Cheap by construction: per `chunk_length` along the hall there is ONE frame mesh (all ribs,
## purlins, columns), ONE glass mesh (all panes) and one snow mesh per side, so a 150 m hall is a
## few dozen draw calls and the chunks frustum- and shadow-cull. Glass is a single transparent
## layer (use assets/shared/materials/glass_clear.tres) and never casts shadows.
##
## crossings: Array of Dictionary, one per perpendicular vault that meets or crosses this one.
##   {"at": 0.0, "side": "e", "width": 9.0, "wall_height": 4.5, "rise": 3.0, "panels": 12, "groin": true}
##   at    = Z (in this vault's frame) of the other vault's centre line.
##   side  = "e", "w" or "ew": which side(s) of this vault's axis the other vault occupies.
##   width/wall_height/rise/panels = the OTHER vault's profile (missing keys = same as this one).
##   groin = true on the vault that OWNS the junction: it keeps its floor and draws the groin ribs
##           along the intersection. The other vault lists this one back with "groin": false (its
##           floor stops at this vault's glass, and its glass/frame stop at this vault's surface).
##   Everything of this vault lying inside the other vault's interior is cut away (glass is cut
##   exactly along the faceted intersection), so the two shells join into one groin vault.
##   The other vault's crown must not be higher than this vault's crown.
##   T junction, wing going EAST (+X) from the main at main-z = z0:
##     main:  crossings = [{"at": z0, "side": "e", ...wing profile}]
##     wing:  position = (wing_length/2, 0, z0), rotation_degrees = (0, -90, 0)   # its "s" end (+Z)
##            then points WEST, onto the main centre line; end_s = "open";
##            crossings = [{"at": wing_length/2, "side": "ew", "groin": false, ...main profile}]
##     (west wing: position x = -wing_length/2, rotation +90, main "side": "w").
##   Cross (+): one wing passing through, both list "side": "ew"; the wing uses "groin": false.
## end_doors: Array of {"end": "n"|"s", "at": x_offset, "w": 1.8, "h": 2.4} (doorways in end walls).
## Snow: snow_height > 0 builds a SnowBank (core/kit/snow_bank.gd) outside each side in `snow_sides`,
##   pressed against the glass, skipped where crossings open the side (ends there are capped so the
##   other wing sees a snow face, not the inside of an open drift). snow_peak > snow_height adds long
##   dunes along the hall that climb the vault glass toward the crown; snow_windward picks the high
##   side, the other is lower (snow_lee). Dunes fade out within ~16 m of ends and crossings, so
##   junctions meet at about snow_height. snow_shadows = true stops sunlight passing through buried glass.

@export_group("Shape")
@export var length := 30.0:
	set(v): length = v; _queue()
@export var width := 9.0:
	set(v): width = v; _queue()
## Height of the vertical glazed side walls (the springing line of the vault).
@export var wall_height := 4.5:
	set(v): wall_height = v; _queue()
## Height of the crown above the springing line. width/2 = semicircle; smaller = flatter segment.
@export var rise := 3.0:
	set(v): rise = v; _queue()
## Flat glass facets across the vault; a purlin sits on every facet edge.
@export_range(1, 48) var vault_panels := 16:
	set(v): vault_panels = v; _queue()
## Heights of horizontal glazing bars on the side walls (below wall_height).
@export var transoms := PackedFloat32Array([2.4]):
	set(v): transoms = v; _queue()
@export var crossings: Array = []:
	set(v): crossings = v; _queue()

@export_group("Frame")
@export var rib_spacing := 1.5:
	set(v): rib_spacing = v; _queue()
## Ribs continue down the side walls as mullions only every N ribs (others stop at the eaves).
@export var wall_rib_every := 1:
	set(v): wall_rib_every = v; _queue()
## x = rib width along the hall, y = depth inward from the glass.
@export var rib_size := Vector2(0.07, 0.12):
	set(v): rib_size = v; _queue()
## x = width across the profile, y = depth inward from the glass (purlins and transoms).
@export var purlin_size := Vector2(0.04, 0.06):
	set(v): purlin_size = v; _queue()
@export var eaves_size := Vector2(0.16, 0.24):
	set(v): eaves_size = v; _queue()
## x = sill height, y = depth (the white kerb along the bottom of the glass).
@export var sill_size := Vector2(0.12, 0.16):
	set(v): sill_size = v; _queue()
## A heavier wall column every N ribs (0 = none). Columns stand inside the glass, floor to eaves.
@export var column_every := 3:
	set(v): column_every = v; _queue()
@export var column_size := Vector2(0.24, 0.28):
	set(v): column_size = v; _queue()
## Width of the groin ribs along crossings.
@export var groin_size := Vector2(0.14, 0.16):
	set(v): groin_size = v; _queue()
@export var frame_shadows := true:
	set(v): frame_shadows = v; _queue()

@export_group("Ends")
@export_enum("glazed", "solid", "open") var end_n: String = "glazed":
	set(v): end_n = v; _queue()
@export_enum("glazed", "solid", "open") var end_s: String = "glazed":
	set(v): end_s = v; _queue()
@export var end_doors: Array = []:
	set(v): end_doors = v; _queue()
@export var end_mullion_spacing := 1.5:
	set(v): end_mullion_spacing = v; _queue()
@export var end_thickness := 0.25:
	set(v): end_thickness = v; _queue()

@export_group("Floor")
@export var has_floor := true:
	set(v): has_floor = v; _queue()
@export var floor_thickness := 0.2:
	set(v): floor_thickness = v; _queue()
## Footstep surface: concrete, wood, carpet, tile, metal, gravel, grass.
@export var footstep := "concrete":
	set(v): footstep = v; set_meta("footstep", v); _queue()

@export_group("Materials")
## false = frame only (an unglazed pergola, or to measure what the glass costs).
@export var has_glass := true:
	set(v): has_glass = v; _queue()
@export var glass_material: Material:
	set(v): glass_material = v; _queue()
## Ribs, purlins, columns, sills. Empty = built-in white painted steel.
@export var frame_material: Material:
	set(v): frame_material = v; _queue()
@export var floor_material: Material:
	set(v): floor_material = v; _queue()
## Solid end walls. Empty = frame material.
@export var end_wall_material: Material:
	set(v): end_wall_material = v; _queue()

@export_group("Snow")
## Drift height against the side glass (0 = no snow). 1.5-2.5 m reads as buried.
@export var snow_height := 0.0:
	set(v): snow_height = v; _queue()
@export var snow_sides := "ew":
	set(v): snow_sides = v; _queue()
## End walls with snow against them too ("n", "s", "ns"). Skipped for "open" ends.
@export var snow_ends := "":
	set(v): snow_ends = v; _queue()
## How far the drift's top runs out from the glass, and how far it falls over that distance.
@export var snow_spread := 4.0:
	set(v): snow_spread = v; _queue()
@export var snow_drop := 0.8:
	set(v): snow_drop = v; _queue()
## 0 = compacted snow pressed flat on the glass, 1 = loose sculpted drift (see SnowBank.relief).
@export_range(0.0, 1.0) var snow_relief := 0.15:
	set(v): snow_relief = v; _queue()
## Long dunes along the hall: the drifts rise toward this height in places (m above the floor;
## above wall_height the snow climbs the vault glass, up to just under the crown). 0 = off.
## Dunes fade out near ends and crossings so junctions meet at snow_height.
@export var snow_peak := 0.0:
	set(v): snow_peak = v; _queue()
## Typical spacing of those dunes along the hall, metres.
@export var snow_dune_len := 28.0:
	set(v): snow_dune_len = v; _queue()
## "e" or "w": the windward side gets the full height and dunes; the other (lee) side is lower,
## scaled by snow_lee. "" = both sides alike.
@export var snow_windward := "":
	set(v): snow_windward = v; _queue()
@export_range(0.2, 1.0) var snow_lee := 0.7:
	set(v): snow_lee = v; _queue()
## Snow casts sun shadows (so buried glass does not let sunlight onto the floor). Costs shadow draws.
@export var snow_shadows := false:
	set(v): snow_shadows = v; _queue()
@export var snow_seed := 1:
	set(v): snow_seed = v; _queue()
@export var snow_material: Material:
	set(v): snow_material = v; _queue()

@export_group("Performance")
## Meshes are split every this many metres so they cull (camera and shadow passes).
@export var chunk_length := 12.0:
	set(v): chunk_length = v; _queue()

const SnowBankScript := preload("res://core/kit/snow_bank.gd")

var _queued := false
var _frame_st := {}
var _glass_st := {}
var _col_faces := PackedVector3Array()
var _bays := 1
var _bay := 1.0

func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

# ------------------------------------------------------------------ profile
## Cross-section of a vault, traversed clockwise from the west foot: up the west wall, over the
## vault, down the east wall. Returns {"p": PackedVector2Array, "kind": Array[String]}.
static func profile(w: float, wh: float, r: float, panels: int, trans: PackedFloat32Array) -> Dictionary:
	var hw := w / 2.0
	r = clampf(r, 0.0, hw)
	var pts := PackedVector2Array()
	var kinds: Array[String] = []
	var ts: Array = []
	for t in trans:
		if t > 0.05 and t < wh - 0.05: ts.append(float(t))
	ts.sort()
	pts.append(Vector2(-hw, 0)); kinds.append("sill")
	for t in ts:
		pts.append(Vector2(-hw, t)); kinds.append("transom")
	pts.append(Vector2(-hw, wh)); kinds.append("eaves")
	if r > 0.001:
		var R := (hw * hw + r * r) / (2.0 * r)
		var yc := wh + r - R
		var a0 := atan2(wh - yc, -hw)
		var a1 := atan2(wh - yc, hw)
		for i in range(1, panels):
			var a := lerpf(a0, a1, float(i) / panels)
			pts.append(Vector2(R * cos(a), yc + R * sin(a))); kinds.append("purlin")
	pts.append(Vector2(hw, wh)); kinds.append("eaves")
	for i in range(ts.size() - 1, -1, -1):
		pts.append(Vector2(hw, ts[i])); kinds.append("transom")
	pts.append(Vector2(hw, 0)); kinds.append("sill")
	return {"p": pts, "kind": kinds}

## Half-width of the interior of a profile at height y (-1 above the top).
static func half_width(p: PackedVector2Array, y: float) -> float:
	if y <= 0.0: return absf(p[p.size() - 1].x)
	var top := -INF
	for q in p: top = maxf(top, q.y)
	if y > top + 0.0005: return -1.0
	var best := -1.0
	for i in p.size() - 1:
		var a := p[i]; var b := p[i + 1]
		if a.x < -0.0001 and b.x < -0.0001: continue
		var lo := minf(a.y, b.y); var hi := maxf(a.y, b.y)
		if y < lo - 0.0005 or y > hi + 0.0005: continue
		var x: float
		if hi - lo < 0.0001: x = maxf(a.x, b.x)
		else: x = lerpf(a.x, b.x, (y - a.y) / (b.y - a.y))
		best = maxf(best, x)
	return best

func _crossing_profiles() -> Array:
	var out := []
	for c in crossings:
		if not (c is Dictionary): continue
		var d: Dictionary = c
		var pr := profile(float(d.get("width", width)), float(d.get("wall_height", wall_height)),
			float(d.get("rise", rise)), int(d.get("panels", vault_panels)), PackedFloat32Array())
		var ys: Array = []
		for q in pr["p"]: ys.append(q.y)
		out.append({"at": float(d.get("at", 0.0)), "side": str(d.get("side", "e")),
			"groin": bool(d.get("groin", true)), "p": pr["p"], "ys": ys, "top": ys.max()})
	return out

static func _side_ok(side: String, x: float) -> bool:
	if side == "e": return x > 0.0001
	if side == "w": return x < -0.0001
	return true

# ------------------------------------------------------------------ mesh helpers
func _st(dict: Dictionary, z: float) -> SurfaceTool:
	var c := clampi(int(floor((z + length / 2.0) / maxf(chunk_length, 1.0))), 0, 9999)
	if not dict.has(c):
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		dict[c] = st
	return dict[c]

static func _tri(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, n: Vector3) -> void:
	# Godot front faces are clockwise as seen from the front.
	if (b - a).cross(c - a).dot(n) > 0.0:
		var t := b; b = c; c = t
	st.set_normal(n); st.add_vertex(a)
	st.set_normal(n); st.add_vertex(b)
	st.set_normal(n); st.add_vertex(c)

static func _tri_uv(st: SurfaceTool, v: Array, uv: Array, uv2: Vector2, n: Vector3) -> void:
	var o := [0, 1, 2]
	if (v[1] - v[0]).cross(v[2] - v[0]).dot(n) > 0.0: o = [0, 2, 1]
	for i in o:
		st.set_normal(n); st.set_uv(uv[i]); st.set_uv2(uv2); st.add_vertex(v[i])

static func _orig_before(samples: Array, j: int) -> int:
	while j > 0 and int(samples[j]["orig"]) < 0: j -= 1
	return int(samples[j]["orig"])

static func _quad(st: SurfaceTool, a: Vector3, b: Vector3, c: Vector3, d: Vector3, n: Vector3) -> void:
	_tri(st, a, b, c, n)
	_tri(st, a, c, d, n)

## Sweep a rectangular section along a polyline. ns = inward directions (may carry a miter
## scale); the member spans d0..d0+d along them and w across (perpendicular to the path).
static func _sweep(st: SurfaceTool, pts: Array, ns: Array, w: float, d: float, d0 := 0.0, caps := true) -> void:
	var m := pts.size()
	if m < 2: return
	var rings := []
	var centres := []
	for j in m:
		var P: Vector3 = pts[j]
		var T: Vector3
		if j == 0: T = (pts[1] - pts[0])
		elif j == m - 1: T = (pts[m - 1] - pts[m - 2])
		else: T = (pts[j + 1] - pts[j - 1])
		T = T.normalized()
		var N: Vector3 = ns[j]
		var B := T.cross(N.normalized()).normalized() * (w / 2.0)
		rings.append([P + N * d0 - B, P + N * d0 + B, P + N * (d0 + d) + B, P + N * (d0 + d) - B])
		centres.append(P + N * (d0 + d / 2.0))
	for j in m - 1:
		var r0: Array = rings[j]; var r1: Array = rings[j + 1]
		var cc: Vector3 = (centres[j] + centres[j + 1]) / 2.0
		for f in 4:
			var a: Vector3 = r0[f]; var b: Vector3 = r0[(f + 1) % 4]
			var c: Vector3 = r1[(f + 1) % 4]; var e: Vector3 = r1[f]
			var n := ((a + b + c + e) / 4.0 - cc).normalized()
			_quad(st, a, b, c, e, n)
	if caps:
		var r0: Array = rings[0]; var rl: Array = rings[m - 1]
		_quad(st, r0[0], r0[1], r0[2], r0[3], (pts[0] - pts[1]).normalized())
		_quad(st, rl[0], rl[1], rl[2], rl[3], (pts[m - 1] - pts[m - 2]).normalized())

static func _box(st: SurfaceTool, a: Vector3, b: Vector3, n: Vector3, w: float, d: float) -> void:
	_sweep(st, [a, b], [n, n], w, d)

# ------------------------------------------------------------------ build
func _rebuild() -> void:
	_queued = false
	for c in get_children(true):
		if c.get_meta("_vault", false): c.free()
	_frame_st = {}
	_glass_st = {}
	_col_faces = PackedVector3Array()
	var hw := width / 2.0
	var prof := profile(width, wall_height, rise, vault_panels, transoms)
	var P: PackedVector2Array = prof["p"]
	var kinds: Array = prof["kind"]
	var cps := _crossing_profiles()
	_bays = maxi(1, roundi(length / maxf(rib_spacing, 0.2)))
	_bay = length / _bays

	# Segment inward normals and vertex miter normals of the profile.
	var seg_n: Array = []
	for i in P.size() - 1:
		var d := (P[i + 1] - P[i]).normalized()
		seg_n.append(Vector2(d.y, -d.x))
	var vtx_n: Array = []
	for i in P.size():
		var n: Vector2
		if i == 0: n = seg_n[0]
		elif i == P.size() - 1: n = seg_n[i - 1]
		else:
			n = (seg_n[i - 1] + seg_n[i]).normalized()
			n /= maxf(n.dot(seg_n[i]), 0.3)
		vtx_n.append(n)

	# Refined samples: original vertices plus every height where a crossing profile has a vertex.
	var samples: Array = []   # {p: Vector2, n: Vector2 (miter), orig: int (-1 if inserted)}
	for i in P.size():
		samples.append({"p": P[i], "n": vtx_n[i], "orig": i})
		if i == P.size() - 1: break
		var a := P[i]; var b := P[i + 1]
		if absf(b.y - a.y) < 0.0001: continue
		var ts: Array = []
		for cp in cps:
			for y in cp["ys"]:
				var t: float = (y - a.y) / (b.y - a.y)
				if t > 0.0005 and t < 0.9995: ts.append(t)
		ts.sort()
		var last := -1.0
		for t in ts:
			if t - last < 0.0005: continue
			last = t
			samples.append({"p": a.lerp(b, t), "n": seg_n[i], "orig": -1})

	# per sample pair: list of active cuts {at, h0, h1}
	var seg_cuts: Array = []
	for j in samples.size() - 1:
		var a: Vector2 = samples[j]["p"]; var b: Vector2 = samples[j + 1]["p"]
		var cuts := []
		for ci in cps.size():
			var cp: Dictionary = cps[ci]
			if not _side_ok(cp["side"], (a.x + b.x) / 2.0): continue
			var hm := half_width(cp["p"], (a.y + b.y) / 2.0)
			if hm < 0.0: continue
			# A flat top facet level with the other vault's flat top: the owner keeps it (else
			# both vaults delete the same patch of roof and leave a hole).
			if cp["groin"] and absf(a.y - b.y) < 0.0001 and absf(a.y - float(cp["top"])) < 0.002: continue
			cuts.append({"ci": ci, "at": cp["at"], "h0": maxf(half_width(cp["p"], a.y), 0.0), "h1": maxf(half_width(cp["p"], b.y), 0.0)})
		seg_cuts.append(cuts)

	var fmat := frame_material if frame_material else _default_frame()
	var depth_in := rib_size.y

	# --- glass: per sample strip, per chunk, clipped by crossings
	var cl := maxf(chunk_length, 1.0)
	var nchunks := maxi(1, ceili(length / cl - 0.00001))
	for j in samples.size() - 1:
		var a: Vector2 = samples[j]["p"]; var b: Vector2 = samples[j + 1]["p"]
		var sn: Vector2 = (b - a).normalized(); sn = Vector2(sn.y, -sn.x)
		var n3 := Vector3(sn.x, sn.y, 0)
		for c in nchunks:
			var z0 := -length / 2.0 + c * cl
			var z1 := length / 2.0 if c == nchunks - 1 else minf(z0 + cl, length / 2.0)
			var polys := [[Vector2(0, z0), Vector2(1, z0), Vector2(1, z1), Vector2(0, z1)]]
			for cut in seg_cuts[j]:
				var nxt := []
				for poly in polys:
					# keep z <= at - h(s)   and   z >= at + h(s)
					var p1 := _clip(poly, cut, -1.0)
					var p2 := _clip(poly, cut, 1.0)
					if p1.size() >= 3: nxt.append(p1)
					if p2.size() >= 3: nxt.append(p2)
				polys = nxt
			var st := _st(_glass_st, (z0 + z1) / 2.0)
			# Pane coordinates for the glass shader: UV = (metres across the facet, z in bays),
			# UV2 = (facet width, bay length). Facet = between ORIGINAL profile vertices.
			var fa: Vector2 = P[_orig_before(samples, j)]; var fb: Vector2 = P[_orig_before(samples, j) + 1]
			var flen := fa.distance_to(fb)
			var pane := _bay * (maxi(wall_rib_every, 1) if maxf(a.y, b.y) <= wall_height + 0.001 else 1)
			for poly in polys:
				var v3 := []
				var uvs := []
				for q in poly:
					var pp := a.lerp(b, q.x)
					v3.append(Vector3(pp.x, pp.y, q.y))
					uvs.append(Vector2(pp.distance_to(fa), (q.y + length / 2.0) / pane))
				for k in range(1, v3.size() - 1):
					_tri_uv(st, [v3[0], v3[k], v3[k + 1]], [uvs[0], uvs[k], uvs[k + 1]], Vector2(flen, pane), n3)
					if has_glass:
						for v in [v3[0], v3[k], v3[k + 1]]:
							_col_faces.append(v + n3 * depth_in)

	# --- ribs
	for k in _bays + 1:
		var z := -length / 2.0 + k * _bay
		if k == 0: z += rib_size.x / 2.0
		if k == _bays: z -= rib_size.x / 2.0
		var runs := _rib_runs(samples, seg_cuts, z)
		if wall_rib_every > 1 and k % wall_rib_every != 0 and k != 0 and k != _bays:
			var trimmed := []
			for run in runs:
				var r2 := []
				for e in run:
					if e[0].y >= wall_height - 0.001: r2.append(e)
				if r2.size() >= 2: trimmed.append(r2)
			runs = trimmed
		var st := _st(_frame_st, z)
		for run in runs:
			var pts := []; var ns := []
			for e in run:
				var p2: Vector2 = e[0]; var n2: Vector2 = e[1]
				pts.append(Vector3(p2.x, p2.y, z)); ns.append(Vector3(n2.x, n2.y, 0))
			_sweep(st, pts, ns, rib_size.x, rib_size.y)
		# wall columns
		if column_every > 0 and k % column_every == 0:
			for sx in [-1.0, 1.0]:
				var x: float = sx * hw
				var inside := false
				for cp in cps:
					if _side_ok(cp["side"], x) and absf(z - cp["at"]) < half_width(cp["p"], 0.0) + column_size.x:
						inside = true
				if inside: continue
				var zc := clampf(z, -length / 2.0 + column_size.x / 2.0, length / 2.0 - column_size.x / 2.0)
				var nn := Vector3(-sx, 0, 0)
				_sweep(_st(_frame_st, zc), [Vector3(x, 0, zc), Vector3(x, wall_height, zc)], [nn, nn], column_size.x, column_size.y)
				_box_collider(Vector3(x - sx * column_size.y / 2.0, wall_height / 2.0, zc), Vector3(column_size.y, wall_height, column_size.x))

	# --- purlins, transoms, eaves, sills (longitudinal members at original profile vertices)
	for j in samples.size():
		var oi: int = samples[j]["orig"]
		if oi < 0: continue
		var kind: String = kinds[oi]
		var p2: Vector2 = samples[j]["p"]
		var n2: Vector2 = samples[j]["n"]
		var w := purlin_size.x; var d := purlin_size.y
		var off := Vector2.ZERO
		if kind == "eaves": w = eaves_size.x; d = eaves_size.y
		elif kind == "sill":
			w = sill_size.x; d = sill_size.y; off = Vector2(0, sill_size.x / 2.0); n2 = n2.normalized()
		var ivs := _purlin_intervals(cps, p2)
		for iv in ivs:
			for piece in _split_chunks(iv.x, iv.y):
				var n3 := Vector3(n2.x, n2.y, 0)
				var a3 := Vector3(p2.x + off.x, p2.y + off.y, piece.x)
				var b3 := Vector3(p2.x + off.x, p2.y + off.y, piece.y)
				_box(_st(_frame_st, (piece.x + piece.y) / 2.0), a3, b3, n3, w, d)

	# --- groin ribs along crossings this vault owns
	for ci in cps.size():
		var cp: Dictionary = cps[ci]
		if not cp["groin"]: continue
		for sgn in [-1.0, 1.0]:
			var run_pts := []; var run_ns := []
			for j in samples.size() - 1:
				var active := false
				for cut in seg_cuts[j]:
					if int(cut["ci"]) == ci:
						active = true
						for e in [[j, cut["h0"]], [j + 1, cut["h1"]]]:
							var sp: Vector2 = samples[e[0]]["p"]
							var pt := Vector3(sp.x, sp.y, cp["at"] + sgn * float(e[1]))
							if run_pts.is_empty() or run_pts[-1].distance_to(pt) > 0.001:
								var sn: Vector2 = samples[e[0]]["n"]
								run_pts.append(pt); run_ns.append(Vector3(sn.x, sn.y, 0).normalized())
				if not active and run_pts.size() >= 2:
					_sweep(_st(_frame_st, cp["at"]), run_pts, run_ns, groin_size.x, groin_size.y)
					run_pts = []; run_ns = []
				elif not active:
					run_pts = []; run_ns = []
			if run_pts.size() >= 2:
				_sweep(_st(_frame_st, cp["at"]), run_pts, run_ns, groin_size.x, groin_size.y)

	# --- end walls
	_build_end("n", P, fmat)
	_build_end("s", P, fmat)

	# --- emit meshes
	for c in _frame_st:
		var mi := _emit(_frame_st[c], fmat, "Frame_%d" % c, true)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if frame_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for c in (_glass_st if has_glass else {}):
		var mi := _emit(_glass_st[c], glass_material if glass_material else _default_glass(), "Glass_%d" % c)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

	# --- floor
	if has_floor:
		var ivs := [Vector2(-length / 2.0, length / 2.0)]
		for cp in cps:
			if cp["groin"] or cp["side"] != "ew": continue
			var h0 := half_width(cp["p"], 0.0)
			ivs = _subtract(ivs, Vector2(cp["at"] - h0, cp["at"] + h0))
		for iv in ivs:
			var L: float = iv.y - iv.x
			if L < 0.01: continue
			var mi := MeshInstance3D.new()
			var bm := BoxMesh.new(); bm.size = Vector3(width, floor_thickness, L)
			mi.mesh = bm
			mi.material_override = floor_material
			mi.position = Vector3(0, -floor_thickness / 2.0, (iv.x + iv.y) / 2.0)
			_add(mi, "Floor")
			_box_collider(mi.position, bm.size)

	# --- collision shell (glass + end walls), set back to the inner face of the ribs
	if _col_faces.size() > 0:
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(_col_faces)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		_body().add_child(cs, false, Node.INTERNAL_MODE_FRONT)

	# --- snow
	if snow_height > 0.01:
		_end_snow()
		# the glass leaning in above the wall (same both sides: the bank is mirrored for "w")
		var lean := PackedVector2Array([Vector2(0, wall_height)])
		var lean_pts: Array = []
		for q in P:
			if q.y > wall_height + 0.001 and q.x > -0.0001: lean_pts.append(Vector2(q.x - hw, q.y))
		lean_pts.sort_custom(func(a: Vector2, b: Vector2) -> bool: return a.y < b.y)
		for q in lean_pts: lean.append(q)
		var crown := wall_height + rise
		for side in ["e", "w"]:
			if not snow_sides.contains(side): continue
			var sg := 1.0 if side == "e" else -1.0
			var x := hw * sg
			var h0 := snow_height
			var pk := minf(snow_peak, crown - 0.3)
			if snow_windward != "" and not snow_windward.contains(side):
				h0 = snow_height * snow_lee
				if pk > snow_height: pk = h0 + (pk - snow_height) * snow_lee * 0.6
			# cuts where crossings open this side, pulled back a little so the bank's capped end
			# sits behind the other wing's drift instead of in its glass
			var cuts: Array = []
			for cp in cps:
				if _side_ok(cp["side"], x):
					var hc := half_width(cp["p"], 0.0) + 0.06
					cuts.append(Vector2(cp["at"] - hc, cp["at"] + hc))
			var ivs := [Vector2(-length / 2.0, length / 2.0)]
			for c in cuts: ivs = _subtract(ivs, c)
			var L0 := length
			var fade := func(zl: float) -> float:
				var zw := zl * sg
				var d := L0 / 2.0 - absf(zw)
				for c in cuts:
					d = minf(d, maxf(c.x - zw, zw - c.y))
				return smoothstep(2.0, 16.0, d)
			for iv in ivs:
				for piece in _split_chunks(iv.x, iv.y):
					var L: float = piece.y - piece.x
					if L < 0.05: continue
					var lo_cut: bool = piece.x > -length / 2.0 + 0.001 and absf(piece.x - iv.x) < 0.001
					var hi_cut: bool = piece.y < length / 2.0 - 0.001 and absf(piece.y - iv.y) < 0.001
					var opts := {"peak": pk, "dune_len": snow_dune_len, "glass": lean, "fade": fade,
						"cap0": lo_cut if side == "e" else hi_cut, "cap1": hi_cut if side == "e" else lo_cut}
					var mesh: ArrayMesh = SnowBankScript.build_mesh(L, h0, snow_spread, snow_drop,
						snow_seed + (0 if side == "e" else 977), (piece.x + piece.y) / 2.0 * sg, snow_relief, opts)
					var mi := MeshInstance3D.new()
					mi.mesh = mesh
					mi.material_override = snow_material
					mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if snow_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
					# bank local: +X outward from the glass, Z along. West side is rotated 180°.
					mi.position = Vector3(x + 0.01 * sg, 0, (piece.x + piece.y) / 2.0)
					if side == "w": mi.rotation_degrees = Vector3(0, 180, 0)
					_add(mi, "Snow_" + side)

func _end_snow() -> void:
	for end in ["n", "s"]:
		if not snow_ends.contains(end): continue
		if (end_n if end == "n" else end_s) == "open": continue
		var sz := -1.0 if end == "n" else 1.0
		var mesh: ArrayMesh = SnowBankScript.build_mesh(width + 0.4, snow_height, snow_spread, snow_drop, snow_seed + (311 if end == "n" else 523), 0.0, snow_relief)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = snow_material
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# bank local +X must point out of the end: n end -> -Z, s end -> +Z
		mi.rotation_degrees = Vector3(0, 90.0 if end == "n" else -90.0, 0)
		mi.position = Vector3(0, 0, sz * (length / 2.0 + 0.01))
		_add(mi, "Snow_" + end)

func _clip(poly: Array, cut: Dictionary, sgn: float) -> Array:
	## Sutherland-Hodgman in (s, z): keep sgn * (z - at) >= h(s), h(s) = lerp(h0, h1, s).
	var at: float = cut["at"]; var h0: float = cut["h0"]; var h1: float = cut["h1"]
	var f := func(q: Vector2) -> float: return sgn * (q.y - at) - lerpf(h0, h1, q.x)
	var out := []
	for i in poly.size():
		var a: Vector2 = poly[i]; var b: Vector2 = poly[(i + 1) % poly.size()]
		var fa: float = f.call(a); var fb: float = f.call(b)
		if fa >= 0.0: out.append(a)
		if (fa >= 0.0) != (fb >= 0.0):
			out.append(a.lerp(b, fa / (fa - fb)))
	return out

func _rib_runs(samples: Array, seg_cuts: Array, z: float) -> Array:
	## The rib at z, as polylines of [point2d, normal2d] with the parts inside crossings removed.
	var runs := []
	var cur := []
	for j in samples.size() - 1:
		var a: Vector2 = samples[j]["p"]; var b: Vector2 = samples[j + 1]["p"]
		var na: Vector2 = samples[j]["n"]; var nb: Vector2 = samples[j + 1]["n"]
		# inside intervals on s in [0,1]
		var ins := []
		for cut in seg_cuts[j]:
			var dz: float = absf(z - cut["at"])
			var h0: float = cut["h0"]; var h1: float = cut["h1"]
			var g0 := h0 - dz; var g1 := h1 - dz   # inside where > 0
			if g0 <= 0.0 and g1 <= 0.0: continue
			if g0 > 0.0 and g1 > 0.0: ins.append(Vector2(0, 1))
			else:
				var t := g0 / (g0 - g1)
				ins.append(Vector2(0, t) if g0 > 0.0 else Vector2(t, 1))
		var keep := [Vector2(0, 1)]
		for iv in ins: keep = _subtract(keep, iv)
		var sn := (b - a).normalized(); sn = Vector2(sn.y, -sn.x)
		for iv in keep:
			if iv.y - iv.x < 0.0001: continue
			var pa := a.lerp(b, iv.x); var pb := a.lerp(b, iv.y)
			var nA: Vector2 = na if iv.x < 0.0001 else sn
			var nB: Vector2 = nb if iv.y > 0.9999 else sn
			if iv.x > 0.0001 and not cur.is_empty():
				runs.append(cur); cur = []
			if cur.is_empty(): cur.append([pa, nA])
			cur.append([pb, nB])
			if iv.y < 0.9999:
				runs.append(cur); cur = []
		if keep.is_empty() and not cur.is_empty():
			runs.append(cur); cur = []
	if cur.size() >= 2: runs.append(cur)
	var out := []
	for r in runs:
		if r.size() >= 2: out.append(r)
	return out

func _purlin_intervals(cps: Array, p2: Vector2) -> Array:
	var ivs := [Vector2(-length / 2.0, length / 2.0)]
	for cp in cps:
		if not _side_ok(cp["side"], p2.x): continue
		var h := half_width(cp["p"], p2.y)
		if h <= 0.0: continue
		ivs = _subtract(ivs, Vector2(cp["at"] - h, cp["at"] + h))
	return ivs

static func _subtract(ivs: Array, cut: Vector2) -> Array:
	var out := []
	for iv in ivs:
		if cut.y <= iv.x or cut.x >= iv.y: out.append(iv); continue
		if cut.x > iv.x: out.append(Vector2(iv.x, cut.x))
		if cut.y < iv.y: out.append(Vector2(cut.y, iv.y))
	return out

func _split_chunks(a: float, b: float) -> Array:
	var out := []
	var cl := maxf(chunk_length, 1.0)
	var x := a
	while x < b - 0.0001:
		var c := floorf((x + length / 2.0) / cl + 0.0001)
		var nb := minf(b, -length / 2.0 + (c + 1.0) * cl)
		if nb <= x + 0.0001: nb = b
		out.append(Vector2(x, nb))
		x = nb
	return out

# ------------------------------------------------------------------ end walls
func _top_y(P: PackedVector2Array, x: float) -> float:
	var best := 0.0
	for i in P.size() - 1:
		var a := P[i]; var b := P[i + 1]
		if absf(b.x - a.x) < 0.0001:
			if absf(x - a.x) < 0.0001: best = maxf(best, maxf(a.y, b.y))
			continue
		var lo := minf(a.x, b.x); var hi := maxf(a.x, b.x)
		if x < lo - 0.0001 or x > hi + 0.0001: continue
		best = maxf(best, lerpf(a.y, b.y, (x - a.x) / (b.x - a.x)))
	return best

func _build_end(end: String, P: PackedVector2Array, fmat: Material) -> void:
	var mode := end_n if end == "n" else end_s
	if mode == "open": return
	var hw := width / 2.0
	var sz := -1.0 if end == "n" else 1.0
	var ze := sz * length / 2.0
	var inward := Vector3(0, 0, -sz)
	var doors := []
	for d in end_doors:
		if d is Dictionary and str(d.get("end", "n")) == end:
			var at: float = d.get("at", 0.0); var w: float = d.get("w", 1.8)
			var h: float = minf(float(d.get("h", 2.4)), wall_height - 0.15)   # doorway stays below the eaves
			doors.append(Vector3(at - w / 2.0, at + w / 2.0, h))
	var xs: Array = []
	for q in P:
		if q.y >= wall_height - 0.001: xs.append(q.x)
	xs.append(-hw); xs.append(hw)
	var nm := maxi(1, roundi(width / maxf(end_mullion_spacing, 0.3)))
	var mull: Array = []
	for i in range(1, nm):
		mull.append(-hw + i * width / nm)
	if mode == "glazed": xs.append_array(mull)
	for d in doors: xs.append(d.x); xs.append(d.y)
	xs.sort()
	var bottom := func(x: float) -> float:
		for d in doors:
			if x > d.x + 0.0001 and x < d.y - 0.0001: return d.z
		return 0.0
	var st_glass := _st(_glass_st, ze)
	var st_frame := _st(_frame_st, ze)
	var wall_st := SurfaceTool.new()
	wall_st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var t := end_thickness
	var last := -INF
	for i in xs.size() - 1:
		var xa: float = xs[i]; var xb: float = xs[i + 1]
		if xb - xa < 0.001 or xa < last: continue
		var y0: float = bottom.call((xa + xb) / 2.0)
		var ya := _top_y(P, xa); var yb := _top_y(P, xb)
		if y0 >= minf(ya, yb) - 0.01: continue
		var q := [Vector3(xa, y0, ze), Vector3(xb, y0, ze), Vector3(xb, yb, ze), Vector3(xa, ya, ze)]
		if mode == "glazed":
			var uvs := [Vector2(0, y0 / 100.0), Vector2(xb - xa, y0 / 100.0), Vector2(xb - xa, yb / 100.0), Vector2(0, ya / 100.0)]
			_tri_uv(st_glass, [q[0], q[1], q[2]], [uvs[0], uvs[1], uvs[2]], Vector2(xb - xa, 100.0), inward)
			_tri_uv(st_glass, [q[0], q[2], q[3]], [uvs[0], uvs[2], uvs[3]], Vector2(xb - xa, 100.0), inward)
		else:
			var off := -inward * t
			_quad(wall_st, q[0], q[1], q[2], q[3], inward)
			_quad(wall_st, q[0] + off, q[1] + off, q[2] + off, q[3] + off, -inward)
			var tn := Vector3(-(yb - ya), xb - xa, 0).normalized()
			_quad(wall_st, q[3], q[2], q[2] + off, q[3] + off, tn)
			if y0 > 0.0:
				_quad(wall_st, q[0], q[1], q[1] + off, q[0] + off, Vector3.DOWN)
		for v in ([q[0], q[1], q[2], q[0], q[2], q[3]] if (mode == "solid" or has_glass) else []):
			_col_faces.append(v)
	# door reveals on solid walls
	if mode == "solid":
		var off := -inward * t
		for d in doors:
			for x in [d.x, d.y]:
				var a := Vector3(x, 0, ze); var b := Vector3(x, d.z, ze)
				_quad(wall_st, a, b, b + off, a + off, Vector3(signf(d.x + d.y - 2.0 * x), 0, 0))
		var mi := _emit(wall_st, end_wall_material if end_wall_material else fmat, "EndWall_" + end)
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	# frame: mullions, transoms, door frames
	var fw := rib_size.x; var fd := rib_size.y
	var zf := ze + inward.z * 0.0
	if mode == "glazed":
		for x in mull:
			var y0: float = bottom.call(x)
			var yt := _top_y(P, x)
			if yt - y0 > 0.05:
				_box(st_frame, Vector3(x, y0, zf), Vector3(x, yt, zf), inward, purlin_size.x, purlin_size.y)
		var hs: Array = []
		for tr in transoms:
			if tr > 0.05 and tr < wall_height - 0.05: hs.append(float(tr))
		hs.append(wall_height)
		for y in hs:
			var ivs := [Vector2(-hw, hw)]
			for d in doors:
				if y < d.z: ivs = _subtract(ivs, Vector2(d.x, d.y))
			for iv in ivs:
				var w := eaves_size.x if y == wall_height else purlin_size.x
				var dd := eaves_size.y if y == wall_height else purlin_size.y
				_box(st_frame, Vector3(iv.x, y, zf), Vector3(iv.y, y, zf), inward, w, dd)
		var sivs := [Vector2(-hw, hw)]
		for d in doors: sivs = _subtract(sivs, Vector2(d.x, d.y))
		for iv in sivs:
			_box(st_frame, Vector3(iv.x, sill_size.x / 2.0, zf), Vector3(iv.y, sill_size.x / 2.0, zf), inward, sill_size.x, sill_size.y)
	for d in doors:
		var dw := 0.09
		for x in [d.x - dw / 2.0, d.y + dw / 2.0]:
			_box(st_frame, Vector3(x, 0, zf), Vector3(x, d.z + dw, zf), inward, dw, maxf(fd, t + 0.04) if mode == "solid" else fd)
		_box(st_frame, Vector3(d.x - dw, d.z + dw / 2.0, zf), Vector3(d.y + dw, d.z + dw / 2.0, zf), inward, dw, maxf(fd, t + 0.04) if mode == "solid" else fd)

# ------------------------------------------------------------------ nodes
var _body_node: StaticBody3D

func _body() -> StaticBody3D:
	if _body_node and is_instance_valid(_body_node) and _body_node.get_parent() == self:
		return _body_node
	_body_node = StaticBody3D.new()
	_body_node.name = "_Body"
	_body_node.set_meta("footstep", footstep)
	_body_node.set_meta("_vault", true)
	add_child(_body_node, false, Node.INTERNAL_MODE_FRONT)
	return _body_node

func _box_collider(pos: Vector3, size: Vector3) -> void:
	var cs := CollisionShape3D.new()
	var bs := BoxShape3D.new(); bs.size = size
	cs.shape = bs; cs.position = pos
	_body().add_child(cs, false, Node.INTERNAL_MODE_FRONT)

func _add(n: Node3D, nm: String) -> void:
	n.name = nm
	n.set_meta("_vault", true)
	add_child(n, false, Node.INTERNAL_MODE_FRONT)

func _emit(st: SurfaceTool, mat: Material, nm: String, lods := false) -> MeshInstance3D:
	var mesh: ArrayMesh
	if lods:
		st.index()   # LOD generation needs shared vertices
		mesh = SnowBankScript.with_lods(st.commit())
	else:
		mesh = st.commit()
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = mat
	_add(mi, nm)
	return mi

static var _dframe: StandardMaterial3D
static var _dglass: StandardMaterial3D

static func _default_frame() -> StandardMaterial3D:
	if _dframe == null:
		_dframe = StandardMaterial3D.new()
		_dframe.albedo_color = Color(0.86, 0.87, 0.88)
		_dframe.roughness = 0.45
	return _dframe

static func _default_glass() -> StandardMaterial3D:
	if _dglass == null:
		_dglass = StandardMaterial3D.new()
		_dglass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		_dglass.albedo_color = Color(0.85, 0.92, 0.95, 0.08)
		_dglass.cull_mode = BaseMaterial3D.CULL_DISABLED
	return _dglass
