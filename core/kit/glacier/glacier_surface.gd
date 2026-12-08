@tool
class_name GlacierSurface
extends Node3D
## A glacier's ice surface laid over a map Terrain (docs/recipes/glacier.md). The landform recipe
## (tools/wander/landforms/glacier.py) writes glacier.r16 + glacier.json + glacier_paint.rgba8 beside the
## terrain's height map: the smooth ice surface G, a flow axis, crevasse settings and paint (R crevasse
## amount, G dirt, B ice extent, A blocky). The terrain under the ice sits 4 m lower, so this node's mesh is
## what shows and what you walk on. It adds, per vertex:
##  - transverse crevasses across the flow (spacing, depth, width; bowed up-glacier at the margins by
##    `chevron`; pinching out along their length), rounded ridges between them, a second crossing family
##    where the paint is blocky (seracs at a snout or icefall), a little roughness;
##  - vertex colour for glacier_ice.gdshader mode 0 (b: open .. deep in a crevasse, g: depth, a: dirt) and
##    UV = (s along the flow, d across) for the shader's ogive bands and debris streaks;
##  - `hide` rects from the json (another piece, the ice-step massif, owns the surface there): the ice
##    sinks `hide_drop` m out of sight.
## Meshes are 32 m chunks: 0.5 m cells near (to `near_range`), 1.5 m beyond, inside the walkable square
## (`walk_half`); 4 m with the crevasses averaged out beyond it. Each chunk has a skirt so LOD seams never
## gape. Collision: one HeightMapShape3D (1 m) over the walkable ice, with invisible walls along crevasses
## deeper than 1 m (you can't step into one, the walk navmesh routes round them).
## Built at load, cached in user://glacier_cache/ keyed by the input files and settings.
## Usage: [[prop]] scene = "res://assets/shared/prefabs/glacier/glacier_surface.tscn", pos = [0, 0, 0]
## (same frame as the Terrain). With `glacier_map` empty it uses glacier.r16 beside the Terrain's map.

@export_file("*.r16") var glacier_map := "":
	set(v): glacier_map = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
@export var chunk := 32.0:
	set(v): chunk = maxf(v, 8.0); _queue()
@export var near_cell := 0.5:
	set(v): near_cell = v; _queue()
@export var mid_cell := 1.5:
	set(v): mid_cell = v; _queue()
@export var far_cell := 4.0:
	set(v): far_cell = v; _queue()
## Near chunks are drawn within this distance (m), mid chunks beyond it.
@export var near_range := 80.0:
	set(v): near_range = v; _queue()
## Half the walkable square (Terrain `size` / 2): near/mid detail and collision only inside it.
@export var walk_half := 240.0:
	set(v): walk_half = v; _queue()
## Multiplies every crevasse depth (0 = smooth ice).
@export var depth_scale := 1.0:
	set(v): depth_scale = v; _queue()
@export var collision := true:
	set(v): collision = v; _queue()
@export var cast_shadows := true:
	set(v): cast_shadows = v; _queue()
@export var footstep := "ice":
	set(v): footstep = v; set_meta("footstep", v)
@export var use_cache := true

const CACHE_DIR := "user://glacier_cache"
var last_stats := ""
var _queued := false
var _G := PackedFloat32Array()
var _P := PackedByteArray()
var _nx := 0
var _nz := 0
var _res := 1.0
var _x0 := 0.0
var _z0 := 0.0
var _meta: Dictionary = {}
var _ax := PackedVector2Array()
var _acum := PackedFloat32Array()
var _hide: Array[Rect2] = []
var _hide_drop := 40.0
var _sp := 11.0
var _depth := 3.8
var _width := 3.0
var _chev := 0.5
var _ridge := 0.9
var _pinch := 0.35
var _bsp := 9.0
var _hwref := 50.0
var _n1 := FastNoiseLite.new()
var _n2 := FastNoiseLite.new()
var _n3 := FastNoiseLite.new()
# outputs of _surf beside its return value
var _s := 0.0
var _d := 0.0
var _gd := 0.0
var _dirt := 0.0
var _ice := 0.0

func _ready() -> void:
	set_meta("footstep", footstep)
	_rebuild()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

## World-space ice height under (x, z) in this node's frame (with crevasses), or -INF off the data.
func height_at(x: float, z: float) -> float:
	if _nx == 0 and not _load(): return -INF
	return _surf(x, z, 0)

# --- data -------------------------------------------------------------------------------------
func _map_path() -> String:
	if glacier_map != "": return glacier_map
	var root: Node = self
	while root.get_parent() != null and not (root.get_parent() is Window): root = root.get_parent()
	for n in root.find_children("*", "Node3D", true, false):
		if n is Terrain and String((n as Terrain).height_map) != "":
			return String((n as Terrain).height_map).get_base_dir().path_join("glacier.r16")
	return ""

func _load() -> bool:
	var path := _map_path()
	if path == "" or not FileAccess.file_exists(path):
		push_warning("GlacierSurface %s: no glacier map (%s)" % [name, path]); return false
	var meta: Variant = JSON.parse_string(FileAccess.get_file_as_string(path.get_basename() + ".json"))
	if not (meta is Dictionary):
		push_error("GlacierSurface: cannot read %s" % path.get_basename() + ".json"); return false
	_meta = meta
	_nx = int(_meta["px_x"]); _nz = int(_meta["px_z"])
	var bytes := FileAccess.get_file_as_bytes(path)
	if bytes.size() != _nx * _nz * 2:
		push_error("GlacierSurface: %s is %d bytes, expected %d" % [path, bytes.size(), _nx * _nz * 2]); _nx = 0; return false
	var img := Image.create_from_data(_nx, _nz, false, Image.FORMAT_R16, bytes)
	img.convert(Image.FORMAT_RF)
	_G = img.get_data().to_float32_array()
	var lo := float(_meta["min"]); var span := float(_meta["max"]) - lo
	for i in _G.size(): _G[i] = lo + _G[i] * span
	_P = FileAccess.get_file_as_bytes(path.get_base_dir().path_join(String(_meta.get("paint", "glacier_paint.rgba8"))))
	if _P.size() != _nx * _nz * 4:
		_P = PackedByteArray(); _P.resize(_nx * _nz * 4); _P.fill(255)
	_res = float(_meta["res"]); _x0 = float(_meta["x0"]); _z0 = float(_meta["z0"])
	var c: Dictionary = _meta.get("crevasse", {})
	_sp = c.get("spacing", 11.0); _depth = c.get("depth", 3.8); _width = c.get("width", 3.0)
	_chev = c.get("chevron", 0.5); _ridge = c.get("ridge", 0.9); _pinch = c.get("pinch", 0.35)
	_bsp = c.get("block_spacing", 9.0)
	_hwref = float(_meta.get("half_width", 50.0))
	var sd := int(c.get("seed", 1))
	_n1.seed = sd; _n1.frequency = 1.0 / 45.0; _n1.fractal_octaves = 2
	_n2.seed = sd + 11; _n2.frequency = 1.0; _n2.fractal_octaves = 1
	_n3.seed = sd + 23; _n3.frequency = 1.0 / 3.0; _n3.fractal_octaves = 2
	_ax = PackedVector2Array(); _acum = PackedFloat32Array()
	var acc := 0.0
	for p in _meta.get("axis", [[0, -1000], [0, 1000]]):
		var v := Vector2(float(p[0]), float(p[1]))
		if not _ax.is_empty(): acc += v.distance_to(_ax[_ax.size() - 1])
		_ax.append(v); _acum.append(acc)
	_hide.clear()
	for r in _meta.get("hide", []):
		_hide.append(Rect2(float(r[0]), float(r[1]), float(r[2]) - float(r[0]), float(r[3]) - float(r[1])))
	_hide_drop = float(_meta.get("hide_drop", 40.0))
	return true

func _g(x: float, z: float) -> float:
	var fx := clampf((x - _x0) / _res, 0.0, _nx - 1.001)
	var fz := clampf((z - _z0) / _res, 0.0, _nz - 1.001)
	var i := int(fx); var j := int(fz)
	var u := fx - i; var v := fz - j
	var k := j * _nx + i
	return lerpf(lerpf(_G[k], _G[k + 1], u), lerpf(_G[k + _nx], _G[k + _nx + 1], u), v)

func _p(x: float, z: float) -> Color:
	var fx := clampf((x - _x0) / _res, 0.0, _nx - 1.001)
	var fz := clampf((z - _z0) / _res, 0.0, _nz - 1.001)
	var i := int(fx); var j := int(fz)
	var u := fx - i; var v := fz - j
	var k := (j * _nx + i) * 4
	var r := _nx * 4
	var c := PackedFloat32Array([0, 0, 0, 0])
	for ch in 4:
		c[ch] = lerpf(lerpf(_P[k + ch], _P[k + 4 + ch], u), lerpf(_P[k + r + ch], _P[k + r + 4 + ch], u), v) / 255.0
	return Color(c[0], c[1], c[2], c[3])

## Flow coordinates: s along the axis (m from its first point, increasing downstream), d across (+ east).
func _flow(x: float, z: float) -> Vector2:
	var best := INF; var s := 0.0; var d := 0.0
	var q := Vector2(x, z)
	for i in _ax.size() - 1:
		var a := _ax[i]; var b := _ax[i + 1]
		var ab := b - a
		var l2 := ab.length_squared()
		var t := clampf((q - a).dot(ab) / l2, 0.0, 1.0) if l2 > 1e-6 else 0.0
		var dist := q.distance_to(a + ab * t)
		if dist < best:
			best = dist
			s = _acum[i] + t * sqrt(l2)
			d = -(ab.x * (q.y - a.y) - ab.y * (q.x - a.x)) / maxf(sqrt(l2), 1e-6)
	return Vector2(s, d)

static func _hash(k: float) -> float:
	return fposmod(sin(k * 12.9898 + 4.1) * 43758.5453, 1.0)

## Ice height at (x, z). lod 0 = full crevasses, 1 = widened for coarse cells, 2 = averaged out.
## Also sets _s, _d, _gd (crevasse depth below the rim), _dirt, _ice.
func _surf(x: float, z: float, lod: int, cell := 0.5) -> float:
	var g := _g(x, z)
	var pc := _p(x, z)
	_dirt = pc.g; _ice = pc.b; _gd = 0.0
	var f := _flow(x, z)
	_s = f.x; _d = f.y
	var off := 0.12 * _n3.get_noise_2d(x, z) if lod == 0 else 0.0
	var cr := pc.r * depth_scale
	if cr > 0.002:
		var dn := _d / _hwref
		var se := _s - _chev * _sp * dn * dn + _sp * 0.4 * _n1.get_noise_2d(x, z)
		var u := se / _sp
		var k := floorf(u + 0.5)
		var t := (u - k) * _sp
		off += _ridge * cr * (0.5 - 0.5 * cos(TAU * t / _sp))
		var seg := _n2.get_noise_2d(k * 41.0, _d * 0.06) * 0.5 + 0.5
		var open := smoothstep(_pinch, _pinch + 0.3, seg)
		var hk := _hash(k)
		var D := _depth * cr * open * (0.55 + 0.45 * hk)
		var W := _width * (0.6 + 0.6 * _hash(k + 17.0)) * (0.6 + 0.4 * open)
		var gr := _groove(t, D, W, lod, cell)
		if pc.a > 0.01:
			var v := (_d + 5.0 * _n1.get_noise_2d(z * 1.3, x * 1.3)) / _bsp
			var kk := floorf(v + 0.5)
			var tt := (v - kk) * _bsp
			var open2 := smoothstep(0.3, 0.6, _n2.get_noise_2d(kk * 29.0, _s * 0.08) * 0.5 + 0.5)
			var D2 := _depth * 0.8 * cr * pc.a * open2 * (0.5 + 0.5 * _hash(kk + 5.0))
			gr = maxf(gr, _groove(tt, D2, _width * 0.9 * (0.7 + 0.5 * _hash(kk + 9.0)), lod, cell))
			off += 0.6 * pc.a * cr * _n3.get_noise_2d(x * 0.35, z * 0.35)
		off -= gr
		_gd = gr
	if not _hide.is_empty():
		for r in _hide:
			var dx := minf(x - r.position.x, r.end.x - x)
			var dz := minf(z - r.position.y, r.end.y - z)
			var w := smoothstep(1.5, 3.5, minf(dx, dz))
			if w > 0.0: off -= w * _hide_drop
	return g + off

func _groove(t: float, D: float, W: float, lod: int, cell: float) -> float:
	if D < 0.01: return 0.0
	if lod == 2:
		return D * W / _sp * 0.75
	if lod == 1 and W < 2.4 * cell:
		var w2 := 2.4 * cell
		D *= W / w2
		W = w2
	var q := absf(t) / (W * 0.5)
	if q >= 1.0: return 0.0
	return D * (1.0 - q * q * q)

# --- build ------------------------------------------------------------------------------------
func _cache_key(path: String) -> String:
	var scr := get_script() as Script
	var parts := [FileAccess.get_md5(path), FileAccess.get_md5(path.get_basename() + ".json"),
		FileAccess.get_md5(path.get_base_dir().path_join(String(_meta.get("paint", "")))),
		chunk, near_cell, mid_cell, far_cell, walk_half, depth_scale, collision,
		scr.source_code.md5_text() if scr != null else ""]
	return var_to_str(parts).md5_text()

func _rebuild() -> void:
	_queued = false
	for ch in get_children(true):
		if ch.has_meta("_glacier"): ch.free()
	if not _load(): return
	var path := _map_path()
	var key := _cache_key(path)
	var cpath := "%s/%s.bin" % [CACHE_DIR, key]
	var data = null
	if use_cache and FileAccess.file_exists(cpath):
		var fa := FileAccess.open(cpath, FileAccess.READ)
		if fa != null:
			data = fa.get_var(); fa.close()
	if not (data is Dictionary):
		var t0 := Time.get_ticks_usec()
		data = _generate()
		last_stats = "GlacierSurface %s: generated in %.2f s, %s" % [name, (Time.get_ticks_usec() - t0) / 1e6, data["detail"]]
		print(last_stats)
		if use_cache:
			DirAccess.make_dir_recursive_absolute(CACHE_DIR)
			var fw := FileAccess.open(cpath, FileAccess.WRITE)
			if fw != null:
				fw.store_var(data); fw.close()
	else:
		last_stats = "GlacierSurface %s: loaded from cache, %s" % [name, data["detail"]]
	_attach(data)

func _generate() -> Dictionary:
	var chunks := []
	var x_lo := _x0 - _res * 0.5; var x_hi := x_lo + _nx * _res
	var z_lo := _z0 - _res * 0.5; var z_hi := z_lo + _nz * _res
	var tris := [0, 0, 0]
	var ci0 := floori(x_lo / chunk); var ci1 := ceili(x_hi / chunk)
	var cj0 := floori(z_lo / chunk); var cj1 := ceili(z_hi / chunk)
	for cj in range(cj0, cj1):
		for ci in range(ci0, ci1):
			var cx := (ci + 0.5) * chunk; var cz := (cj + 0.5) * chunk
			if not _has_ice(ci * chunk, cj * chunk): continue
			var inside := absf(cx) - chunk * 0.5 < walk_half and absf(cz) - chunk * 0.5 < walk_half
			var lods := [[0, near_cell], [1, mid_cell]] if inside else [[2, far_cell]]
			for l in lods:
				var mesh := _chunk(ci * chunk, cj * chunk, l[1], l[0])
				if mesh.is_empty(): continue
				chunks.append([cx, cz, l[0], mesh])
				tris[int(l[0])] += (mesh[4] as PackedInt32Array).size() / 3
	var col := _collision() if collision else {}
	return {"chunks": chunks, "col": col,
		"detail": "%d chunks, %d / %d / %d triangles near / mid / far" % [chunks.size(), tris[0], tris[1], tris[2]]}

func _has_ice(x0: float, z0: float) -> bool:
	var st := 4.0
	var z := z0
	while z <= z0 + chunk:
		var x := x0
		while x <= x0 + chunk:
			if _p(x, z).b > 0.01: return true
			x += st
		z += st
	return false

## One chunk: [verts, normals, colors, uvs, indices] relative to the chunk centre, with a skirt.
func _chunk(x0: float, z0: float, cell: float, lod: int) -> Array:
	var n := maxi(int(round(chunk / cell)), 1)
	cell = chunk / n   # the grid must land on the chunk's edges
	var m := n + 3   # one-cell border for normals
	var H := PackedFloat32Array(); H.resize(m * m)
	var verts := PackedVector3Array(); var nrm := PackedVector3Array()
	var cols := PackedColorArray(); var uvs := PackedVector2Array()
	var cx := x0 + chunk * 0.5; var cz := z0 + chunk * 0.5
	var any_ice := false
	var info := []   # per inner vertex: [gd, dirt, s, d]
	for j in m:
		for i in m:
			var x := x0 + (i - 1) * cell; var z := z0 + (j - 1) * cell
			H[j * m + i] = _surf(x, z, lod, cell)
			if i >= 1 and i <= n + 1 and j >= 1 and j <= n + 1:
				if _ice > 0.01: any_ice = true
				info.append([_gd, _dirt, _s, _d])
	if not any_ice: return []
	var k := 0
	for j in range(1, n + 2):
		for i in range(1, n + 2):
			var h := H[j * m + i]
			verts.append(Vector3(x0 + (i - 1) * cell - cx, h, z0 + (j - 1) * cell - cz))
			nrm.append(Vector3(H[j * m + i - 1] - H[j * m + i + 1], 2.0 * cell, H[(j - 1) * m + i] - H[(j + 1) * m + i]).normalized())
			var inf: Array = info[k]; k += 1
			var gd: float = inf[0]
			cols.append(Color(1.0 - 0.6 * clampf((gd - 0.6) / 2.5, 0.0, 1.0), 1.0 - clampf((gd - 0.8) / 3.0, 0.0, 1.0),
				1.0 - 0.9 * clampf(gd / 2.2, 0.0, 1.0), clampf(inf[1], 0.0, 1.0)))
			uvs.append(Vector2(inf[2], inf[3]))
	var idx := PackedInt32Array()
	var w := n + 1
	for j in n:
		for i in n:
			var a := j * w + i
			idx.append_array([a, a + 1, a + w, a + 1, a + w + 1, a + w])
	# skirt: each border vertex again, 6 m lower (the shader draws both sides)
	var border := []
	for i in w: border.append(i)
	for j in range(1, w): border.append(j * w + n)
	for i in range(n - 1, -1, -1): border.append(n * w + i)
	for j in range(n - 1, 0, -1): border.append(j * w)
	border.append(0)
	var base := verts.size()
	for bi in border:
		verts.append(verts[bi] + Vector3(0, -6.0, 0)); nrm.append(nrm[bi]); cols.append(cols[bi]); uvs.append(uvs[bi])
	for e in border.size() - 1:
		var a: int = border[e]; var b: int = border[e + 1]
		var a2 := base + e; var b2 := base + e + 1
		idx.append_array([a, b, a2, b, b2, a2])
	return [verts, nrm, cols, uvs, idx]

## HeightMapShape3D data over the walkable ice: [width, depth, data, centre].
func _collision() -> Dictionary:
	var x_lo := maxf(_x0, -walk_half); var x_hi := minf(_x0 + (_nx - 1) * _res, walk_half)
	var z_lo := maxf(_z0, -walk_half); var z_hi := minf(_z0 + (_nz - 1) * _res, walk_half)
	if x_hi <= x_lo or z_hi <= z_lo: return {}
	x_lo = floorf(x_lo); z_lo = floorf(z_lo)
	var w := int(x_hi - x_lo) + 1; var dd := int(z_hi - z_lo) + 1
	var data := PackedFloat32Array(); data.resize(w * dd)
	for j in dd:
		for i in w:
			var x := x_lo + i; var z := z_lo + j
			var h: float
			if _p(x, z).b < 0.01:
				h = _g(x, z) - 12.0
			else:
				h = _surf(x, z, 0)
				if _gd > 1.0: h = h + _gd + 1.4   # a wall along a crevasse: you can't step in
			data[j * w + i] = h
	return {"w": w, "d": dd, "data": data, "centre": Vector3(x_lo + (w - 1) * 0.5, 0.0, z_lo + (dd - 1) * 0.5)}

func _attach(data: Dictionary) -> void:
	var cast := GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for ck in data["chunks"]:
		var mesh: Array = ck[3]
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = mesh[0]
		arrays[Mesh.ARRAY_NORMAL] = mesh[1]
		arrays[Mesh.ARRAY_COLOR] = mesh[2]
		arrays[Mesh.ARRAY_TEX_UV] = mesh[3]
		arrays[Mesh.ARRAY_INDEX] = mesh[4]
		var am := ArrayMesh.new()
		am.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mi := MeshInstance3D.new()
		var lod: int = ck[2]
		mi.name = "_Ice%d_%d_%d" % [lod, int(ck[0]), int(ck[1])]
		mi.mesh = am
		mi.position = Vector3(ck[0], 0.0, ck[1])
		mi.material_override = material
		mi.cast_shadow = cast if lod < 2 else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if lod == 0:
			mi.visibility_range_end = near_range
			mi.visibility_range_end_margin = 8.0
			mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		elif lod == 1:
			mi.visibility_range_begin = near_range
			mi.visibility_range_begin_margin = 8.0
			mi.visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
		mi.set_meta("_glacier", true)
		add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	var col: Dictionary = data.get("col", {})
	if not col.is_empty():
		var body := StaticBody3D.new()
		body.name = "_IceBody"
		body.set_meta("footstep", footstep)
		body.set_meta("_glacier", true)
		var cs := CollisionShape3D.new()
		var shape := HeightMapShape3D.new()
		shape.map_width = col["w"]; shape.map_depth = col["d"]
		shape.map_data = col["data"]
		cs.shape = shape
		cs.position = col["centre"]
		body.add_child(cs)
		add_child(body, false, Node.INTERNAL_MODE_FRONT)
