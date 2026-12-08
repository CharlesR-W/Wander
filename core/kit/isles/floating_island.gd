@tool
class_name FloatingIsland
extends Node3D
## A floating island of turf and rock, 15-80 m across, or a tall rock `spire` (docs/recipes/floating-isles.md).
## Built at load from its exports; the children are generated and never saved.
## Origin = the middle of the top at LIP level: the grassy top rises gently from about y 0 at its edge
## to `dome` m in the middle (+ `relief` bumps, + an optional hill `rise`); the turf rolls over a ragged,
## lobed lip (`lobes`, `crumble`, `lip`, `overhang`) onto a soil band with hanging roots, then sheer rock
## (`cliff` m, strata ledges and joints in world space, moss near the top) and a ragged underside that
## tapers to `depth` m below the lip, with `stalactites` hanging from it.
##  - Ground API: height_at(x, z) (local top), ground_at(world), top_y(), contains(world_xz), scatter_ok,
##    edge_toward(world_target) (a point by the lip toward a target: a bridge end) and
##    wall_at(y, angle) (the rock face's distance from the axis: a stair winding round a spire).
##    All analytic (noise), so they answer before the mesh is built. Put islands under an `IsleSet`
##    (isle_set.gd), which kit pieces find with TimberMesh.find_ground().
##  - One mesh, one material (default isle_ground.tres, core/look/terrain.gdshader): layer A turf on the
##    top, B earth on `paths` and `worn` patches (a small per-island paint map), C rock on every face
##    steeper than its rock_slope (triplanar). Vertex colour carries moss, soil, shade and crevices.
##    `rock_material` (a triplanar StandardMaterial such as rock_layered.tres) re-skins everything below
##    the turf instead (one more draw).
##  - Turf tufts: `grass` cards per m2 (one MultiMesh per texture, gone beyond grass_fade.y), more
##    along the lip, leaning out over it.
##  - Collision: one trimesh of the top, lip and cliff (not the underside); footstep meta `footstep`.
##  - `decor`: a coarse distant island (200-800 m): about a fifth of the triangles, no collision, grass,
##    roots, paint or shadow. Near islands get automatic mesh LODs.
## Keep the transform to a translation and a turn about Y (no tilt or scale).

const MAT := "res://assets/shared/prefabs/isles/materials/isle_ground.tres"
const TUFTS := "res://assets/shared/prefabs/nature/textures/moor_tufts_grass.png"
const FOLIAGE := preload("res://core/look/foliage.gdshader")
enum { TOP, TURF, SOIL, WALL, UNDER, STAL, ROOT }

@export_enum("isle", "spire") var shape := "isle":
	set(v): shape = v; _queue()
## Mean radius of the top (m): 8-40 for an isle, 5-7 for a spire.
@export var radius := 18.0:
	set(v): radius = v; _queue()
## Plan aspect: x radius / z radius.
@export var aspect := 1.25:
	set(v): aspect = v; _queue()
## Broad lobes in the outline (fraction of the radius).
@export_range(0.0, 0.6) var lobes := 0.22:
	set(v): lobes = v; _queue()
## Fine raggedness of the lip (m): bites and spurs a few metres long.
@export var crumble := 1.0:
	set(v): crumble = v; _queue()
## Sheer rock below the lip (m); < 0 = auto (isle 0.6 x radius, 6-28; spire 40).
@export var cliff := -1.0:
	set(v): cliff = v; _queue()
## Lowest point of the underside below the lip (m); < 0 = auto (cliff + 0.9 x radius; spire + 1.6 x).
@export var depth := -1.0:
	set(v): depth = v; _queue()
## The rock wall widens toward its foot by this fraction (a spire's flared base, 0.2); < 0 narrows it.
@export var flare := 0.0:
	set(v): flare = v; _queue()
## Rolling bumps on the top (m, about +-0.7 x this).
@export var relief := 0.6:
	set(v): relief = v; _queue()
## The middle stands this far above the lip (m); < 0 = auto (3% of the radius, at most 2 m).
@export var dome := -1.0:
	set(v): dome = v; _queue()
## A smooth hill on the top: height (m), centre (local XZ) and radius (0 = 0.45 x radius). Walkable
## while rise < 0.6 x rise_radius.
@export var rise := 0.0:
	set(v): rise = v; _queue()
@export var rise_at := Vector2.ZERO:
	set(v): rise_at = v; _queue()
@export var rise_radius := 0.0:
	set(v): rise_radius = v; _queue()
## Turf lip: depth of the rolled turf + soil band (m) and how far the turf hangs out over the rock (m).
@export var lip := 0.8:
	set(v): lip = v; _queue()
@export var overhang := 0.18:
	set(v): overhang = v; _queue()
## Rock: bedding ledges (m deep) and bed thickness (m), vertical joints (m deep), overall roughness.
@export var strata := 0.35:
	set(v): strata = v; _queue()
@export var strata_h := 1.7:
	set(v): strata_h = v; _queue()
@export var joints := 0.45:
	set(v): joints = v; _queue()
@export var roughness := 1.0:
	set(v): roughness = v; _queue()
## Moss on the upper cliff (0-1).
@export_range(0.0, 1.0) var moss := 0.6:
	set(v): moss = v; _queue()
## Rock stalactites under the island and hanging roots; < 0 = auto.
@export var stalactites := -1:
	set(v): stalactites = v; _queue()
@export var roots := -1:
	set(v): roots = v; _queue()
## Worn-earth paths on the top: local XZ polylines, `path_width` m wide (sunk 6 cm, no tufts).
@export var paths: Array[PackedVector2Array] = []:
	set(v): paths = v; _queue()
@export var path_width := 1.8:
	set(v): path_width = v; _queue()
## Level spots on the top: (x, z, radius) local, held at the height of their centre and blended back
## over 2.5 m; the lip's roll-over is levelled too, so a pad at the edge makes a flat bridge head.
## Also for buildings (a windmill, a rotunda).
@export var pads := PackedVector3Array():
	set(v): pads = v; _queue()
## Bare-earth patches on the top and along the crumbling lip (0-1).
@export_range(0.0, 1.0) var worn := 0.12:
	set(v): worn = v; _queue()
## Turf tufts: cards per m2 (0 = none), height range (m), fade distance (m), tint, textures.
@export var grass := 1.3:
	set(v): grass = v; _queue()
@export var grass_height := Vector2(0.16, 0.38):
	set(v): grass_height = v; _queue()
@export var grass_fade := Vector2(18.0, 34.0):
	set(v): grass_fade = v; _queue()
@export var grass_tint := Color(0.74, 0.88, 0.56):
	set(v): grass_tint = v; _queue()
@export var grass_textures: Array[Texture2D] = []:
	set(v): grass_textures = v; _queue()
## The island's ground material (terrain.gdshader ShaderMaterial; default isle_ground.tres).
@export var material: Material:
	set(v): material = v; _queue()
## Optional separate skin for everything below the turf (triplanar StandardMaterial). Empty = `material`.
@export var rock_material: Material:
	set(v): rock_material = v; _queue()
## Distant scenery: coarse, no collision, no tufts, roots, paint or shadow.
@export var decor := false:
	set(v): decor = v; _queue()
## Mesh spacing (m). Larger is cheaper.
@export var cell := 1.2:
	set(v): cell = v; _queue()
@export var collide := true:
	set(v): collide = v; _queue()
@export var footstep := "grass":
	set(v): footstep = v; set_meta("footstep", v)
@export var seed := 1:
	set(v): seed = v; _queue()

var _queued := false
var _built: Array[Node] = []
var _ns_ok := false
var _plan: FastNoiseLite
var _fine: FastNoiseLite
var _rel: FastNoiseLite
var _wob: FastNoiseLite
var _mossn: FastNoiseLite
var _lipn: FastNoiseLite
var _crag: FastNoiseLite
var _pad_h := PackedFloat32Array()


func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild.call_deferred()


func _queue() -> void:
	_ns_ok = false
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


# ---------------------------------------------------------------- shape (analytic)

static func _noise(s: int, f: float, oct: int) -> FastNoiseLite:
	var n := FastNoiseLite.new()
	n.seed = s
	n.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.frequency = f
	n.fractal_octaves = oct
	return n


func _ensure() -> void:
	if _ns_ok: return
	_ns_ok = true
	_plan = _noise(seed + 1, 1.0, 3)
	_fine = _noise(seed + 2, 1.0, 2)
	_rel = _noise(seed + 3, 1.0 / 14.0, 3)
	_wob = _noise(seed + 4, 1.0, 2)
	_mossn = _noise(seed + 5, 1.0 / 3.0, 3)
	_lipn = _noise(seed + 6, 1.0, 1)
	_crag = _noise(seed + 7, 1.0 / maxf(radius * 0.3, 2.5), 2)
	_pad_h.clear()
	for pd in pads:
		var r := _outline(atan2(pd.y, pd.x))
		_pad_h.append(_raw_h(pd.x, pd.y, minf(Vector2(pd.x, pd.y).length() / r, 1.0)))


func _cliff() -> float:
	if cliff > 0.0: return cliff
	return 40.0 if shape == "spire" else clampf(radius * 0.6, 6.0, 28.0)


func _depth() -> float:
	var c := _cliff()
	var d := depth if depth > 0.0 else c + radius * (1.6 if shape == "spire" else 0.9)
	return maxf(d, c + 2.0)


func _dome() -> float:
	if dome >= 0.0: return dome
	return 0.3 if shape == "spire" else clampf(radius * 0.03, 0.2, 2.0)


func _tuck() -> float:
	return 0.15 + 0.2 * roughness


func _xf() -> Transform3D:
	return global_transform if is_inside_tree() else transform


## Outline radius (local, m) toward angle th (radians from +X toward +Z).
func _outline(th: float) -> float:
	var c := cos(th); var s := sin(th)
	var sa := sqrt(maxf(aspect, 0.05))
	var rx := radius * sa; var rz := radius / sa
	var re := 1.0 / sqrt((c / rx) * (c / rx) + (s / rz) * (s / rz))
	var n := _plan.get_noise_2d(c * 1.5 + 0.37, s * 1.5)
	var f := _fine.get_noise_2d(c * re / 3.0, s * re / 3.0)
	return maxf(re * (1.0 + lobes * n * 1.5) + crumble * f, radius * 0.3)


## The rock wall's plan radius at local y (below the lip) toward th, before displacement.
func _wall_base(th: float, r_out: float, y: float) -> float:
	var t := clampf(-y / _cliff(), 0.0, 1.0)
	var wob := 0.2 if shape == "spire" else 0.12
	# the lip's fine bites don't run straight down the face: below ~3 m they wander with depth
	var c := cos(th); var s := sin(th)
	var sa := sqrt(maxf(aspect, 0.05))
	var re := 1.0 / sqrt((c * c) / (radius * radius * sa * sa) + (s * s * sa * sa) / (radius * radius))
	var f2 := _fine.get_noise_2d(c * re / 3.0, s * re / 3.0)
	var f3 := _fine.get_noise_3d(c * re / 3.0, y / 2.5, s * re / 3.0)
	r_out += crumble * 1.3 * (f3 - f2) * smoothstep(0.3, 3.0, -y)
	# nor do the broad lobes: below the lip the outline turns slowly with depth, so bays and spurs
	# spiral instead of running as straight flutes
	var tw := (0.035 if shape == "spire" else 0.02) * y
	r_out = lerpf(r_out, _outline(th + tw) + crumble * 1.3 * (f3 - f2), smoothstep(0.5, 5.0, -y))
	return (r_out - _tuck()) * (1.0 + flare * t) * (1.0 + wob * _wob.get_noise_3d(c * 1.6, y / 5.0, s * 1.6))


func _top_h(x: float, z: float, rho: float) -> float:
	var h := _raw_h(x, z, rho)
	for i in pads.size():
		var pd := pads[i]
		var w := 1.0 - smoothstep(pd.z, pd.z + 2.5, Vector2(x - pd.x, z - pd.y).length())
		if w > 0.0: h = lerpf(h, _pad_h[i], w)
	return h


func _raw_h(x: float, z: float, rho: float) -> float:
	var h := _dome() * (1.0 - rho * rho)
	h += relief * _rel.get_noise_2d(x + seed * 17.0, z)
	var th := atan2(z, x)
	h -= (0.3 + 0.35 * _lipn.get_noise_2d(cos(th) * 4.0 + 7.0, sin(th) * 4.0)) * pow(smoothstep(0.84, 1.0, rho), 2.0)
	if rise != 0.0:
		var rr := rise_radius if rise_radius > 0.0 else radius * 0.45
		var q := (Vector2(x, z) - rise_at).length() / rr
		h += rise * exp(-2.2 * q * q)
	if not paths.is_empty():
		h -= 0.06 * _path_mask(x, z)
	return h


static func _seg_dist(p: Vector2, a: Vector2, b: Vector2) -> float:
	var ab := b - a
	var t := clampf((p - a).dot(ab) / maxf(ab.length_squared(), 1e-6), 0.0, 1.0)
	return p.distance_to(a + ab * t)


## 0..1: how much of a worn path lies at local (x, z).
func _path_mask(x: float, z: float) -> float:
	if paths.is_empty(): return 0.0
	var best := 1e9
	var p := Vector2(x, z)
	for pl in paths:
		for i in pl.size() - 1:
			best = minf(best, _seg_dist(p, pl[i], pl[i + 1]))
	var w := path_width * 0.5
	var n := _wob.get_noise_2d(x * 0.5, z * 0.5) * 0.35
	return 1.0 - smoothstep(w - 0.35, w + 0.35, best + n)


## 0..1: bare earth at local (x, z) (paths, worn patches, the crumbling lip). rho = d / outline.
func _worn_mask(x: float, z: float, rho: float) -> float:
	var m := _path_mask(x, z)
	if worn > 0.0:
		var wn := _rel.get_noise_2d(x * 2.3 + 100.0, z * 2.3)
		m = maxf(m, smoothstep(0.62 - worn * 0.5, 0.75 - worn * 0.5, wn))
		var th := atan2(z, x)
		var fl := _fine.get_noise_2d(cos(th) * 9.0 + 5.0, sin(th) * 9.0)
		m = maxf(m, smoothstep(0.94, 0.995, rho) * smoothstep(0.1 - worn * 0.5, 0.35 - worn * 0.5, fl))
	return m


## Height of the top (local y) at local (x, z); beyond the lip, the height at the lip in that direction.
func height_at(x: float, z: float) -> float:
	_ensure()
	var d := sqrt(x * x + z * z)
	var r := _outline(atan2(z, x))
	if d > r:
		x *= r / d; z *= r / d; d = r
	return _top_h(x, z, d / r)


## World height of the top under a world point (the lip height beyond the edge).
func ground_at(world: Vector3) -> float:
	var xf := _xf()
	var l := xf.affine_inverse() * world
	return (xf * Vector3(l.x, height_at(l.x, l.z), l.z)).y


## Height of the top's middle above the origin (local).
func top_y() -> float:
	return height_at(0.0, 0.0)


## Is the world point (x, z) inside the lip (+ margin m)?
func contains(world_xz: Vector2, margin := 0.0) -> bool:
	_ensure()
	var xf := _xf()
	var l := xf.affine_inverse() * Vector3(world_xz.x, xf.origin.y, world_xz.y)
	return Vector2(l.x, l.z).length() <= _outline(atan2(l.z, l.x)) + margin


## May an item of radius r stand at local (x, z)? On the top, r + 1 m in from the lip, off paths.
## NatureScatter asks its ground this (respect_ground).
func scatter_ok(x: float, z: float, r: float) -> bool:
	_ensure()
	if Vector2(x, z).length() + r + 1.0 > _outline(atan2(z, x)): return false
	if paths.is_empty(): return true
	if _path_mask(x, z) > 0.2: return false
	for k in 6:
		var a := k * TAU / 6.0
		if _path_mask(x + cos(a) * (r + 0.6), z + sin(a) * (r + 0.6)) > 0.2: return false
	return true


## A world point `inset` m in from the lip toward world_target. The default (-0.3, just outside the
## lip) is where a TrailBridge end goes (with a `pads` spot there): the deck meets the turf at its edge.
## Ends further in put a climbing deck under the higher island's lip, a step `walk` can't make.
func edge_toward(world_target: Vector3, inset := -0.3) -> Vector3:
	_ensure()
	var xf := _xf()
	var l := xf.affine_inverse() * world_target
	var th := atan2(l.z, l.x)
	var r := maxf(_outline(th) - inset, 0.0)
	var p := Vector3(cos(th) * r, 0, sin(th) * r)
	p.y = height_at(p.x, p.z)
	return xf * p


## Distance (m) from the axis to the rock face at local y (below the lip, so negative) toward
## `angle_deg` (0 = +X, 90 = +Z), without the strata/joint relief (+- roughness m): wind a stair round
## a spire at wall_at(y, a) + half the stair's width + 0.3.
func wall_at(y: float, angle_deg: float) -> float:
	_ensure()
	var th := deg_to_rad(angle_deg)
	return _wall_base(th, _outline(th), y)


# ---------------------------------------------------------------- build

func _rebuild() -> void:
	_queued = false
	for n in _built:
		if is_instance_valid(n): n.queue_free()
	_built.clear()
	_ns_ok = false
	_ensure()
	var xf := _xf()
	var cl := _cliff()
	var dp := _depth()
	var spire := shape == "spire"
	var c_ := maxf(cell, 0.4)
	if decor: c_ = maxf(cell * 2.2, radius / 14.0)
	var sa := sqrt(maxf(aspect, 0.05))
	var cols := clampi(int(TAU * radius * maxf(sa, 1.0 / sa) / c_), 24, 320)
	var rng := RandomNumberGenerator.new()
	rng.seed = seed * 7919 + 13
	var dirs: Array[Vector3] = []
	var ths := PackedFloat32Array()
	var R := PackedFloat32Array()
	for c in cols:
		var th := TAU * c / cols
		ths.append(th)
		dirs.append(Vector3(cos(th), 0, sin(th)))
		R.append(_outline(th))
	var rows: Array = []
	var rkind: Array[int] = []
	var rt: Array[float] = []    # per row: 0..1 down the wall / underside
	# --- top: rings from the middle out to the lip
	var K := maxi(3, ceili(radius / c_))
	for k in K + 1:
		var rho := float(k) / K
		var row := PackedVector3Array()
		for c in cols:
			var p := dirs[c] * R[c] * rho
			p.y = _top_h(p.x, p.z, rho)
			row.append(p)
		rows.append(row); rkind.append(TOP); rt.append(0.0)
	var edge: PackedVector3Array = rows[K]
	# --- lip: turf rolls over, a soil band tucks under it
	var ln := PackedFloat32Array()
	var lip_ := lip * (0.6 if spire else 1.0)
	for c in cols:
		var nb := _lipn.get_noise_2d(dirs[c].x * radius / 3.0, dirs[c].z * radius / 3.0) + 0.6 * _fine.get_noise_2d(dirs[c].x * radius / 0.9 + 3.0, dirs[c].z * radius / 0.9)
		ln.append(clampf(0.9 + 1.0 * nb, 0.3, 2.0))
	var ytop := PackedFloat32Array()
	for c in cols: ytop.append(edge[c].y - lip_ * ln[c] - 0.45)
	var lip_rows := [[0.7, 0.15, TURF], [0.35, 0.55, TURF], [-0.05, 1.0, SOIL]]
	for spec in lip_rows:
		var row := PackedVector3Array()
		for c in cols:
			var o := overhang * clampf(0.4 + 0.6 * ln[c], 0.2, 1.5)
			row.append(edge[c] + dirs[c] * o * float(spec[0]) + Vector3.DOWN * lip_ * ln[c] * float(spec[1]))
		rows.append(row); rkind.append(spec[2]); rt.append(0.0)
	# --- cliff: displaced rock from under the soil band down to the foot (which wanders by column)
	var d := RockMesh.Disp.new(seed, maxf(radius * 0.35, 3.0), 2.0, maxf(radius * 0.18, 2.0))
	d.lump_amp = 0.45 * roughness * clampf(radius / 10.0, 0.6, 2.0)
	d.ridge_amp = 0.25 * roughness
	d.joint_amp = joints * roughness
	d.strata_amp = strata * roughness * (0.6 if decor else 1.0)
	d.strata_h = strata_h
	var du := RockMesh.Disp.new(seed + 50, maxf(radius * 0.35, 3.0), 2.6, maxf(radius * 0.18, 2.0))
	du.lump_amp = d.lump_amp
	du.ridge_amp = d.ridge_amp * 0.6
	du.joint_amp = d.joint_amp * 0.25
	du.strata_amp = d.strata_amp * 0.6
	du.strata_h = strata_h
	var foot := PackedFloat32Array()
	for c in cols:
		foot.append(-cl * (1.0 + 0.18 * _wob.get_noise_2d(dirs[c].x * 2.2 + 9.0, dirs[c].z * 2.2)))
	var crag_amp := clampf(radius * 0.1, 0.6, 3.5) * roughness
	var dy := minf(c_, strata_h * 0.36) if not decor else c_ * 0.9
	var nw := maxi(3, ceili(cl / dy))
	for j in nw + 1:
		var f := float(j) / nw
		var row := PackedVector3Array()
		for c in cols:
			var y := lerpf(ytop[c], foot[c], f)
			var p := dirs[c] * _wall_base(ths[c], R[c], y)
			p.y = y
			var fade := smoothstep(0.0, 1.5, ytop[c] - y)
			var wp := xf * p
			var crag := _crag.get_noise_3dv(wp) * crag_amp * lerpf(0.35, 1.0, f)
			p += dirs[c] * (d.at(wp, (xf.basis * dirs[c]).normalized()) + crag) * fade
			row.append(p)
		rows.append(row); rkind.append(SOIL if j == 0 else WALL); rt.append(f)
	# --- underside: tapers (lobing more as it goes) to a tip under the middle
	var nu := maxi(3, ceili((dp - cl) / (c_ * 1.4)))
	var tip := Vector2(rng.randf_range(-0.15, 0.15), rng.randf_range(-0.15, 0.15)) * radius
	var rb := PackedFloat32Array()
	for c in cols: rb.append(_wall_base(ths[c], R[c], foot[c]))
	var pw := 0.7 if spire else 0.6
	for j in range(1, nu + 1):
		var t := float(j) / nu
		var ctr := Vector3(tip.x, 0, tip.y) * t * t
		var row := PackedVector3Array()
		for c in cols:
			var y := foot[c] - (dp + foot[c]) * t
			var lob := maxf(1.0 + 0.35 * sqrt(t) * _wob.get_noise_3d(dirs[c].x * 1.8, y / 6.0, dirs[c].z * 1.8), 0.3)
			var rr := rb[c] * pow(1.0 - t, pw) * lob
			var p := ctr + dirs[c] * rr
			p.y = y
			var n := (dirs[c] + Vector3.DOWN * (rb[c] / maxf(dp - cl, 1.0)) * 0.9).normalized()
			var wp := xf * p
			var crag := _crag.get_noise_3dv(wp) * minf(crag_amp, rr * 0.3)
			p += n * (du.at(wp, (xf.basis * n).normalized()) * (1.0 - t) * 1.1 + crag)
			row.append(p)
		rows.append(row); rkind.append(UNDER); rt.append(t)
	var rm := RockMesh.new()
	var kind := PackedByteArray()
	var tv := PackedFloat32Array()
	rm.add_grid(rows, true, false)
	for r in rows.size():
		for c in cols:
			kind.append(rkind[r]); tv.append(rt[r])
	# --- stalactites hanging from the underside
	var ns := stalactites if stalactites >= 0 else (3 if spire else clampi(int(radius / 3.5), 3, 12))
	for i in ns:
		var a := rng.randf() * TAU
		var ci := int(round(a / TAU * cols)) % cols
		var fr := rng.randf_range(0.2, 0.75)
		var t0 := 1.0 - pow(fr, 1.0 / pw)
		var top := Vector3(tip.x, 0, tip.y) * t0 * t0 + dirs[ci] * rb[ci] * fr
		top.y = foot[ci] - (dp + foot[ci]) * t0 + 1.2
		var length := (dp - cl) * rng.randf_range(0.3, 0.75) * (0.6 if spire else 1.0)
		var r0 := clampf(radius * rng.randf_range(0.1, 0.22), 0.8, 8.0)
		var sc := clampi(int(TAU * r0 / c_), 8, 18)
		var srows := maxi(4, ceili(length / (c_ * 1.2)))
		var drift := Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)) * r0 * 0.6
		var grid: Array = []
		for j in srows + 1:
			var t := float(j) / srows
			var row := PackedVector3Array()
			for c in sc:
				var th := TAU * c / sc
				var dir := Vector3(cos(th), 0, sin(th))
				var rr := r0 * pow(1.0 - t, 0.9) * (1.0 + 0.35 * _wob.get_noise_3d(dir.x * 1.5 + i * 7.0, (top.y - length * t) / 2.5, dir.z * 1.5))
				var p := top + drift * t * t + dir * rr + Vector3.DOWN * length * t
				p += dir * d.at(xf * p, (xf.basis * dir).normalized()) * 0.5 * (1.0 - t) * clampf(r0 / 3.0, 0.3, 1.0)
				row.append(p)
			grid.append(row)
		rm.add_grid(grid, true, false)
		for j in grid.size():
			for c in sc:
				kind.append(STAL); tv.append(float(j) / srows)
	# --- hanging roots: clusters from the soil band, a few longer from the underside's shoulder
	var nr := roots if roots >= 0 else (0 if decor else int(TAU * radius / (6.0 if spire else 3.0)))
	var soil_row: PackedVector3Array = rows[K + 3]
	var made := 0
	while made < nr:
		var ci := rng.randi() % cols
		var under := rng.randf() < 0.3
		var n_in := mini(rng.randi_range(2, 5), nr - made)
		for k in n_in:
			var cj := (ci + rng.randi_range(-2, 2) + cols) % cols
			var start: Vector3
			var length: float
			if under:
				var row_u: PackedVector3Array = rows[K + 4 + nw + mini(1, nu - 1)]
				start = row_u[cj] - dirs[cj] * 0.3
				length = rng.randf_range(2.0, 7.0)
			else:
				start = soil_row[cj] - dirs[cj] * 0.12 + Vector3.UP * 0.1
				length = rng.randf_range(0.7, 3.2)
			_root(rm, kind, tv, start, dirs[cj], length, rng.randf_range(0.025, 0.06), rng)
			made += 1
	_commit(rm, kind, tv, xf, cols, K)
	if not decor:
		_paint_and_grass(xf, dirs, R, edge, cols, rng)


func _root(rm: RockMesh, kind: PackedByteArray, tv: PackedFloat32Array, start: Vector3, out: Vector3, length: float, r0: float, rng: RandomNumberGenerator) -> void:
	var segs := clampi(int(length / 0.45), 3, 12)
	var side := Vector3(-out.z, 0, out.x)
	var ph := rng.randf() * TAU
	var curl := rng.randf_range(0.1, 0.5)
	var grid: Array = []
	for j in segs + 1:
		var t := float(j) / segs
		var ctr := start + Vector3.DOWN * length * t + out * curl * sin(t * 2.2) * length * 0.25 \
			+ side * sin(ph + t * 5.0) * 0.12 * length * t
		var rr := lerpf(r0, r0 * 0.25, t)
		var row := PackedVector3Array()
		for c in 4:
			var a := TAU * c / 4.0 + ph
			row.append(ctr + (out * cos(a) + side * sin(a)) * rr)
		grid.append(row)
	rm.add_grid(grid, true, false)
	for j in grid.size():
		for c in 4:
			kind.append(ROOT); tv.append(float(j) / segs)


## Shades and colours the vertices, then builds the mesh (one surface, or two with rock_material),
## its collision and LODs.
func _commit(rm: RockMesh, kind: PackedByteArray, tv: PackedFloat32Array, xf: Transform3D, cols: int, K: int) -> void:
	if rm.idx.is_empty(): return
	var pos := rm.pos
	var sh: Array = IceMesh.indexed_shading(pos, rm.idx, 1.2, 1)
	var nrm: PackedVector3Array = sh[0]
	var cav: PackedFloat32Array = sh[1]
	var col := PackedColorArray(); col.resize(pos.size())
	var turf := Color(1, 1, 1)
	var soil := Color(0.5, 0.38, 0.27)
	var rock := Color(1.0, 0.97, 0.9)
	var moss_c := Color(0.5, 0.6, 0.3)
	var root_c := Color(0.32, 0.24, 0.17)
	for i in pos.size():
		var v := clampf(rm.shade[i] * (1.0 - 0.7 * cav[i]), 0.0, 1.0)
		var t := tv[i]
		var c: Color
		match kind[i]:
			TOP, TURF:
				c = turf * lerpf(1.0, v, 0.35)
			SOIL:
				var sm := smoothstep(-0.3, 0.4, _mossn.get_noise_3dv(xf * pos[i] * 1.7))
				c = soil.lerp(rock * 0.8, sm * 0.6) * v
			WALL:
				c = rock * v
				var w := xf * pos[i]
				var m := smoothstep(0.05, 0.45, _mossn.get_noise_3dv(w) + 0.25 * (1.0 - t) - 0.15) * moss
				m *= clampf(pow(1.0 - t, 1.4) + 0.25, 0.0, 1.0)
				m = maxf(m, smoothstep(0.35, 0.7, nrm[i].y) * moss)    # ledge tops
				c = c.lerp(moss_c * v, clampf(m, 0.0, 0.85))
				c = c.lerp(soil * v, (1.0 - smoothstep(0.0, 0.06, t)) * 0.6)
			UNDER, STAL:
				c = rock * v * lerpf(0.92, 0.7, t)
				c = Color(c.r, c.g * 0.97, c.b * 0.9)
			_:
				c = root_c * lerpf(1.0, 0.8, t)
		col[i] = Color(c.r, c.g, c.b)
	var base_mat := _island_material(xf)
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = pos
	arr[Mesh.ARRAY_NORMAL] = nrm
	arr[Mesh.ARRAY_COLOR] = col
	var surfaces: Array = []   # [indices, material]
	if rock_material and not decor:
		var top_i := PackedInt32Array(); var rock_i := PackedInt32Array()
		for t in range(0, rm.idx.size(), 3):
			var a := rm.idx[t]; var b := rm.idx[t + 1]; var cc := rm.idx[t + 2]
			if maxi(maxi(kind[a], kind[b]), kind[cc]) <= TURF:
				top_i.append(a); top_i.append(b); top_i.append(cc)
			else:
				rock_i.append(a); rock_i.append(b); rock_i.append(cc)
		surfaces = [[top_i, base_mat], [rock_i, RockMesh.skin(rock_material)]]
	else:
		surfaces = [[rm.idx, base_mat]]
	var mesh: ArrayMesh
	if rm.idx.size() > 6000:
		var im := ImporterMesh.new()
		for s in surfaces:
			var a2 := arr.duplicate()
			a2[Mesh.ARRAY_INDEX] = s[0]
			im.add_surface(Mesh.PRIMITIVE_TRIANGLES, a2, [], {}, s[1])
		im.generate_lods(25.0, 60.0, [])
		mesh = im.get_mesh()
	else:
		mesh = ArrayMesh.new()
		for s in surfaces:
			var a2 := arr.duplicate()
			a2[Mesh.ARRAY_INDEX] = s[0]
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a2)
			mesh.surface_set_material(mesh.get_surface_count() - 1, s[1])
	var mi := MeshInstance3D.new()
	mi.name = "Isle"
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if decor else GeometryInstance3D.SHADOW_CASTING_SETTING_DOUBLE_SIDED
	_own(mi)
	if collide and not decor:
		var faces := PackedVector3Array()
		for t in range(0, rm.idx.size(), 3):
			var a := rm.idx[t]; var b := rm.idx[t + 1]; var cc := rm.idx[t + 2]
			if maxi(maxi(kind[a], kind[b]), kind[cc]) > WALL: continue
			faces.append(pos[a]); faces.append(pos[b]); faces.append(pos[cc])
		var shp := ConcavePolygonShape3D.new()
		shp.backface_collision = true
		shp.set_faces(faces)
		var body := StaticBody3D.new()
		body.name = "IsleBody"
		body.set_meta("footstep", footstep)
		var cs := CollisionShape3D.new()
		cs.shape = shp
		body.add_child(cs)
		_own(body)


## The ground material, with this island's paint map (paths, worn earth) when it has any.
func _island_material(xf: Transform3D) -> Material:
	var m: Material = material if material else load(MAT)
	if decor or not (m is ShaderMaterial) or (paths.is_empty() and worn <= 0.0): return m
	var sm := (m as ShaderMaterial).duplicate() as ShaderMaterial
	var half := 0.0
	for k in 64: half = maxf(half, _outline(TAU * k / 64.0))
	half += 2.0
	var px := clampi(int(half * 2.0 / 0.7), 24, 192)
	var img := Image.create(px, px, false, Image.FORMAT_RGBA8)
	var o := xf.origin
	var inv := xf.affine_inverse()
	for j in px:
		for i in px:
			var w := Vector3(o.x - half + (i + 0.5) * half * 2.0 / px, o.y, o.z - half + (j + 0.5) * half * 2.0 / px)
			var l := inv * w
			var dd := Vector2(l.x, l.z).length()
			var rho := dd / _outline(atan2(l.z, l.x))
			img.set_pixel(i, j, Color(_worn_mask(l.x, l.z, minf(rho, 1.0)) if rho < 1.05 else 0.0, 0, 0, 1))
	sm.set_shader_parameter("use_paint", true)
	sm.set_shader_parameter("paint_map", ImageTexture.create_from_image(img))
	sm.set_shader_parameter("paint_rect", Vector4(o.x - half, o.z - half, half * 2.0, half * 2.0))
	return sm


func _paint_and_grass(xf: Transform3D, dirs: Array[Vector3], R: PackedFloat32Array, edge: PackedVector3Array, cols: int, rng: RandomNumberGenerator) -> void:
	if grass <= 0.0: return
	var texs: Array[Texture2D] = []
	for t in grass_textures:
		if t: texs.append(t)
	if texs.is_empty(): texs.append(load(TUFTS))
	var asp: Array[float] = []
	for t in texs: asp.append(float(t.get_width()) / maxf(t.get_height(), 1.0))
	var xs: Array[Transform3D] = []
	var tex_of: Array[int] = []
	var sa := sqrt(maxf(aspect, 0.05))
	var bx := radius * sa * (1.0 + lobes * 1.5) + crumble
	var bz := radius / sa * (1.0 + lobes * 1.5) + crumble
	var want := int(PI * radius * radius * grass)
	var tries := want * 3
	while xs.size() < want and tries > 0:
		tries -= 1
		var x := rng.randf_range(-bx, bx)
		var z := rng.randf_range(-bz, bz)
		var r := _outline(atan2(z, x))
		var rho := sqrt(x * x + z * z) / r
		if rho > 0.985: continue
		var wm := _worn_mask(x, z, rho)
		if wm > 0.3 or rng.randf() < wm * 2.0: continue
		var s := rng.randf_range(grass_height.x, grass_height.y)
		var ti := rng.randi() % texs.size()
		var wdt := s * asp[ti] * rng.randf_range(0.8, 1.2)
		var b := Basis(Vector3.UP, rng.randf() * TAU) * Basis.from_scale(Vector3(wdt, s, wdt))
		xs.append(Transform3D(b, Vector3(x, _top_h(x, z, rho) - 0.03, z)))
		tex_of.append(ti)
	# a fringe over the lip, leaning out
	for k in cols * 2:
		var c := k % cols
		if rng.randf() > 0.85: continue
		var out := dirs[c]
		var s := rng.randf_range(grass_height.x, grass_height.y) * 1.3
		var ti := rng.randi() % texs.size()
		var b := Basis(Vector3(-out.z, 0, out.x), deg_to_rad(-rng.randf_range(25.0, 60.0))) * Basis(Vector3.UP, rng.randf() * TAU)
		b = b * Basis.from_scale(Vector3(s * asp[ti], s, s * asp[ti]))
		xs.append(Transform3D(b, edge[c] + out * (overhang * 0.4 + rng.randf_range(-0.3, 0.1)) + Vector3(-out.z, 0, out.x) * rng.randf_range(-0.6, 0.6) + Vector3.DOWN * 0.1))
		tex_of.append(ti)
	if xs.is_empty(): return
	var cards := _cards_mesh()
	var half := maxf(bx, bz)
	for ti in texs.size():
		var idx: Array[int] = []
		for i in xs.size():
			if tex_of[i] == ti: idx.append(i)
		if idx.is_empty(): continue
		var mat := ShaderMaterial.new()
		mat.shader = FOLIAGE
		mat.set_shader_parameter("tex", texs[ti])
		mat.set_shader_parameter("tint", Vector3(grass_tint.r, grass_tint.g, grass_tint.b))
		mat.set_shader_parameter("fade_near", grass_fade.x)
		mat.set_shader_parameter("fade_far", grass_fade.y)
		mat.set_shader_parameter("fade_jitter", 0.5)
		mat.set_shader_parameter("up_both_sides", true)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = cards
		mm.instance_count = idx.size()
		for k in idx.size():
			mm.set_instance_transform(k, xs[idx[k]])
			var v := rng.randf_range(0.8, 1.15)
			mm.set_instance_color(k, Color(v * rng.randf_range(0.95, 1.08), v, v * rng.randf_range(0.8, 0.95)))
		var mi := MultiMeshInstance3D.new()
		mi.name = "Tufts%d" % ti
		mi.multimesh = mm
		mi.material_override = mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		mi.visibility_range_end = grass_fade.y + half
		_own(mi)


## Two crossed unit cards (1 m wide, 1 m tall, base at y 0); UV.y = 0 at the top (as Terrain's).
static func _cards_mesh() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 2:
		var dd := Vector3(0.5, 0, 0) if k == 0 else Vector3(0, 0, 0.5)
		var p := [-dd, dd, dd + Vector3.UP, -dd + Vector3.UP]
		var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
		for i in [0, 2, 1, 0, 3, 2]:
			st.set_uv(uv[i]); st.set_normal(Vector3.UP); st.set_color(Color.WHITE)
			st.add_vertex(p[i])
	return st.commit()


func _own(n: Node) -> void:
	add_child(n, false, Node.INTERNAL_MODE_FRONT)
	_built.append(n)
