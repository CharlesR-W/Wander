class_name ArmillaryStorm
extends Node3D
## The storm outside the armillary. Instance storm.tscn at the origin; see README.md beside this file.
## The ship stays still: ground, cloud, rain and lightning channels move toward -x at `speed`.

## A flash began. `strength` is how hard the ship feels it: 1 = the discharge goes through the ship,
## about 0.3 = a kilometre off, near 0 = a glow on the horizon.
signal strike(world_position: Vector3, strength: float)

@export_group("Flight")
@export var speed := 110.0          ## m/s over the ground
## Metres from the ship down to the highest summits (valley floors are about 1700 m lower).
@export_range(300.0, 3000.0) var altitude := 750.0
@export var start_at := Vector2(5200.0, 2600.0)   ## where over the looping 16 km map the flight begins
@export_group("Weather")
@export_range(0.0, 1.0) var rain := 0.7
@export var rain_speed := 26.0      ## m/s the streaks cross the view; true airspeed reads as noise
@export var rain_fall := 22.0       ## m/s downward: with rain_speed it sets the slant (level streaks read as scratches)
@export_range(0.0, 1.0) var cloud_below := 0.28
@export_range(0.0, 1.0) var cloud_around := 0.38
@export_range(0.0, 1.0) var cloud_above := 0.78
@export_range(0.0, 3.0) var haze := 1.0
@export_range(16, 128) var cloud_steps := 96
@export_group("Light")
@export var moonlight := 1.0        ## scales moon, sky and horizon glow outside (not the moon lamp)
@export var moon_dir := Vector3(0.55, 0.42, -0.72)
@export var moon_lamp_energy := 0.22 ## the shadowed light that picks out the ship's hull
@export var shadow_distance := 110.0 ## metres from the eye that moon and flash shadows reach
@export var flash_lamp_energy := 2.2 ## the same for a flash of energy 1 beside the ship
@export var ambient := 2.0          ## night sky light on the ship's outside (Indoors rooms have their own)
@export var flash_ambient := 6.0     ## added to it by a flash of energy 1 beside the ship
@export_group("Lightning")
@export var distant_every := Vector2(5.0, 13.0)   ## seconds between flashes out in the storm
@export var ship_every := Vector2(40.0, 70.0)     ## seconds between strikes through the ship; x <= 0 = never
## Where the ship is hit when strike_ship() gets no point. Set ship_points to choose among places.
@export var ship_points: PackedVector3Array = [Vector3(90, 92, 0), Vector3(60, 110, 40), Vector3(110, 60, -30)]
@export var ship_exit := Vector3(-20, -110, 10)
@export_group("Sound")
@export var sounds := true
@export_range(-40, 12) var thunder_db := 0.0

const TILE := 16384.0
const ROT := 0.2269                 # the map's turn against the flight, radians (13 degrees)
const LEVELS := 6
const HALF := 128
const CELL := 16.0
const SLOTS := 3
# cloud lattices: period in metres, vertical squeeze, x scale, turn (must match clouds.gdshader)
const LATTICE := {"off_field": [15000.0, 2.0, 1.0, 0.3005], "off_base": [3300.0, 1.9, 1.0, -0.2269],
	"off_fine": [760.0, 1.5, 1.0, 0.2003], "off_wisp": [170.0, 1.3, 0.6, 0.0]}
const RAIN := [   # box, count, streak m, half-width m, opacity, near fade m
	[Vector3(22, 12, 22), 5200, 0.6, 0.0016, 0.36, 0.5],
	[Vector3(80, 44, 80), 7000, 1.5, 0.004, 0.27, 9.0],
	[Vector3(260, 130, 260), 11000, 3.2, 0.011, 0.2, 34.0]]

var travelled := 0.0                ## metres flown
var flash := 0.0                    ## 0..about 1: the light of lightning at the ship right now
var hold_age := -1.0                ## >= 0 pins the newest flash at this age, for stills

var _mats: Array[ShaderMaterial] = []
var _ground: ShaderMaterial
var _clouds: ArmillaryClouds
var _rain: Array[ShaderMaterial] = []
var _fallen := Vector3.ZERO
var _heights: PackedByteArray
var _hmin := 0.0
var _hmax := 1.0
var _hn := 2048
var _flashes: Array[Dictionary] = []
var _lamp: DirectionalLight3D
var _rng := RandomNumberGenerator.new()
var _next_far := 3.0
var _next_ship := 30.0
var _thunder: Array[Dictionary] = []
var _picked: Array[Node3D] = []
var _pick_t := 0.0
var _gust_t := 0.0
@onready var _weather: Node = get_node_or_null("Weather")

const DIR := "res://places/armillary/parts/storm" + "/"     # `wander release` ships what these strings name
const SHADERS := ["res://places/armillary/parts/storm/ground.gdshader", "res://places/armillary/parts/storm/sky.gdshader", "res://places/armillary/parts/storm/rain.gdshader", "res://places/armillary/parts/storm/bolt.gdshader"]
static var _noise: ImageTexture3D
static var _height_tex: ImageTexture


func _ready() -> void:
	add_to_group("storm")
	_rng.seed = randi()
	_next_ship = _rng.randf_range(ship_every.x, ship_every.y)
	_load_data()
	_build_ground()
	_clouds = ArmillaryClouds.new()
	_clouds.noise = _noise.get_rid()
	_screen("sky.gdshader", 0)
	for r in RAIN: _build_rain(r)
	_mats.append(load("res://places/armillary/parts/storm/rain_glass.tres"))   # shared by every window
	_lamp = DirectionalLight3D.new()
	_lamp.name = "_Flash"; _lamp.visible = false; _lamp.shadow_enabled = true
	_lamp.light_color = Color(0.74, 0.82, 1.0)
	_lamp.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	_shadow_range(_lamp)
	_lamp.shadow_bias = 0.05; _lamp.shadow_normal_bias = 1.5
	add_child(_lamp)
	if _weather and _weather.get("_sun"):
		var s: DirectionalLight3D = _weather._sun
		s.light_energy = moon_lamp_energy
		_shadow_range(s)
		s.look_at_from_position(Vector3.ZERO, -moon_dir, Vector3.UP)
	_push(0.0)


## Shadows reach `shadow_distance` from the eye: a texel is about 2 cm within a room and 10 cm at the far end.
## (At 320 m they were 3 and 30 cm, which drew the storm light on drum walls as stair-stepped blocks.)
func _shadow_range(l: DirectionalLight3D) -> void:
	l.directional_shadow_max_distance = shadow_distance
	l.directional_shadow_split_1 = 0.22
	l.directional_shadow_blend_splits = true
	l.directional_shadow_fade_start = 0.85
	l.shadow_blur = 1.6


# ------------------------------------------------------------------ building

func _load_data() -> void:
	var dir: String = "res://places/armillary/parts/storm/tex/"
	var j: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(dir + "height.json"))
	_hmin = j["min"]; _hmax = j["max"]; _hn = int(j["size"])
	_heights = FileAccess.get_file_as_bytes(dir + "height.r16")
	if _height_tex == null:
		var img := Image.create_from_data(_hn, _hn, false, Image.FORMAT_R16, _heights)
		img.convert(Image.FORMAT_RF); img.generate_mipmaps()
		_height_tex = ImageTexture.create_from_image(img)
	if _noise == null:
		var b := FileAccess.get_file_as_bytes(dir + "clouds.rgba8")
		var imgs: Array[Image] = []
		var n := 128; var at := 0
		while n >= 1:
			for z in n:
				imgs.append(Image.create_from_data(n, n, false, Image.FORMAT_RGBA8, b.slice(at, at + n * n * 4)))
				at += n * n * 4
			n = n >> 1
		_noise = ImageTexture3D.new()
		_noise.create(Image.FORMAT_RGBA8, 128, 128, 128, true, imgs)


func _material(file: String) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = load(DIR + file)
	_mats.append(m)
	return m


func _add(mesh: Mesh, m: ShaderMaterial, priority := 0) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh; mi.material_override = m; m.render_priority = priority
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
	mi.custom_aabb = AABB(Vector3.ONE * -50000.0, Vector3.ONE * 100000.0)
	mi.top_level = true
	add_child(mi)
	return mi


func _screen(file: String, priority: int) -> ShaderMaterial:
	var q := QuadMesh.new(); q.size = Vector2(2, 2)
	var m := _material(file)
	_add(q, m, priority).name = "_" + file.get_basename().capitalize()
	return m


func _build_ground() -> void:
	_ground = _material("ground.gdshader")
	_ground.set_shader_parameter("height_tex", _height_tex)
	var t := "res://places/armillary/parts/storm/tex/"
	_ground.set_shader_parameter("surface_tex", load(t + "surface.webp"))
	_ground.set_shader_parameter("cover_tex", load(t + "cover.webp"))
	_ground.set_shader_parameter("rock_tex", load("res://assets/library/textures/Rock029/Rock029_2K-JPG_Color.jpg"))
	_ground.set_shader_parameter("snow_tex", load("res://assets/library/textures/Snow006/Snow006_2K-JPG_Color.jpg"))
	_ground.set_shader_parameter("half_cells", float(HALF))
	_ground.set_shader_parameter("rot", Vector2(cos(ROT), sin(ROT)))
	_ground.set_shader_parameter("h_range", Vector2(_hmin, _hmax - _hmin))
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array()
	for l in LEVELS:
		var n := HALF * 2 + 1; var at := v.size(); var hole := HALF / 2 - 2
		for z in n: for x in n:
			v.append(Vector3(x - HALF, 0, z - HALF)); uv.append(Vector2(CELL * (1 << l), l + 1))
		for z in n - 1: for x in n - 1:
			if l > 0 and absi(2 * (x - HALF) + 1) < 2 * hole and absi(2 * (z - HALF) + 1) < 2 * hole: continue
			var i := at + z * n + x
			ix.append_array([i, i + 1, i + n, i + 1, i + n + 1, i + n])
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	_add(m, _ground).name = "_Ground"


func _build_rain(r: Array) -> void:
	var v := PackedVector3Array(); var uv := PackedVector2Array(); var ix := PackedInt32Array()
	for i in int(r[1]):
		var s := Vector3(_rng.randf(), _rng.randf(), _rng.randf())
		var at := v.size()
		for c in [Vector2(0, 0), Vector2(1, 0), Vector2(1, 1), Vector2(0, 1)]: v.append(s); uv.append(c)
		ix.append_array([at, at + 1, at + 2, at, at + 2, at + 3])
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new()
	m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	var mat := _material("rain.gdshader")
	var at_ := {"box": r[0], "streak": r[2], "width": r[3], "opacity": r[4], "near_fade": r[5]}
	for k in at_: mat.set_shader_parameter(k, at_[k])
	_rain.append(mat)
	_add(m, mat, 40 - _rain.size()).name = "_Rain%d" % _rain.size()


# ------------------------------------------------------------------ every frame

func _process(delta: float) -> void:
	travelled += speed * delta
	_gust_t += delta
	var sway := Vector3(0, sin(_gust_t * 0.37) * 1.6 + sin(_gust_t * 1.13) * 0.8, sin(_gust_t * 0.29 + 1.0) * 4.0 + sin(_gust_t * 0.83) * 1.5)
	var wind := Vector3(-rain_speed, -rain_fall, 0) + sway
	_fallen += wind * delta
	for m in _rain: m.set_shader_parameter("fall_dir", wind.normalized())
	_lightning(delta)
	_sound(delta)
	_shelters(delta)
	_push(delta)


func _push(_d: float) -> void:
	var fp: Array[Vector4] = []
	for i in SLOTS:
		var f: Dictionary = _flashes[i] if i < _flashes.size() else {}
		fp.append(Vector4(f["pos"].x, f["pos"].y, f["pos"].z, f["now"]) if f else Vector4(0, 5000, 0, 0))
	for m in _mats:
		m.set_shader_parameter("flash_pos", fp)
		m.set_shader_parameter("moon_dir", moon_dir.normalized())
		m.set_shader_parameter("moon_col", Vector3(0.16, 0.2, 0.26) * moonlight)
		m.set_shader_parameter("sky_top", Vector3(0.007, 0.011, 0.018) * moonlight)
		m.set_shader_parameter("sky_low", Vector3(0.022, 0.033, 0.047) * moonlight)
		m.set_shader_parameter("glow_col", Vector3(0.035, 0.047, 0.056) * moonlight)
	# GDScript floats are doubles, so these stay exact however long the flight
	var o := _map(start_at.x + travelled, start_at.y)
	_ground.set_shader_parameter("offset01", Vector2(fposmod(o[0] / TILE, 1.0), fposmod(o[1] / TILE, 1.0)))
	_ground.set_shader_parameter("base_y", base_y())
	var c := {"below": cloud_below, "around": cloud_around, "above": cloud_above, "haze": haze, "steps": float(cloud_steps),
		"flash_pos": fp, "moon_dir": moon_dir.normalized(), "moon_col": Vector3(0.16, 0.2, 0.26) * moonlight,
		"sky_low": Vector3(0.022, 0.033, 0.047) * moonlight, "glow_col": Vector3(0.035, 0.047, 0.056) * moonlight, "glow_dir": Vector3(0.42, 0.0, -0.9)}
	for k: String in LATTICE:
		var l: Array = LATTICE[k]
		var x := travelled * cos(l[3]) * float(l[2]) / float(l[0]); var z := travelled * sin(l[3]) / float(l[0])
		c[k] = Vector3(fposmod(x, 1.0), 0.37, fposmod(z, 1.0))
	_clouds.p = c
	if _weather and _weather.get("_we") and _weather._we.compositor == null: _weather._we.compositor = Compositor.new()
	if _weather and _weather.get("_we") and not _clouds in _weather._we.compositor.compositor_effects:
		_weather._we.compositor.compositor_effects += ([_clouds] as Array[CompositorEffect])
	for i in _rain.size():
		var b: Vector3 = RAIN[i][0]
		_rain[i].set_shader_parameter("scroll", Vector3(fposmod(_fallen.x / b.x, 1.0), fposmod(_fallen.y / b.y, 1.0), fposmod(_fallen.z / b.z, 1.0)))
		_rain[i].set_shader_parameter("density", rain)


func base_y() -> float: return -altitude - _hmax

func _map(x: float, z: float) -> Array[float]:
	return [cos(ROT) * x - sin(ROT) * z, sin(ROT) * x + cos(ROT) * z]


## World height of the ground below a world position, now.
func ground_height(x: float, z: float) -> float:
	var m := _map(x + start_at.x + travelled, z + start_at.y)
	var i := posmod(int(m[0] / TILE * _hn), _hn) + posmod(int(m[1] / TILE * _hn), _hn) * _hn
	return base_y() + lerpf(_hmin, _hmax, _heights.decode_u16(i * 2) / 65535.0)


## Gather the volumes rain must stay out of: every Indoors box and StormShelter, nearest first.
func _shelters(delta: float) -> void:
	var cam := _camera()
	if cam == null: return
	_pick_t -= delta
	if _pick_t <= 0.0:
		_pick_t = 0.4
		_picked.clear()
		var at := cam.global_position
		var d := {}
		for n in get_tree().get_nodes_in_group("weather_indoors") + get_tree().get_nodes_in_group("storm_shelter"):
			if not (n is Node3D): continue
			d[n] = (n as Node3D).global_position.distance_to(at) - (n.reach() if n.has_method("reach") else n.size.length() * 0.5)
			if d[n] < 180.0: _picked.append(n)
		_picked.sort_custom(func(a, b): return d[a] < d[b])
		if _picked.size() > 24: _picked.resize(24)
	var ms: Array[Projection] = []
	for n in _picked:
		if not is_instance_valid(n): continue
		var x: Transform3D = n.global_transform.affine_inverse(); var q: PackedFloat32Array
		if n.has_method("packed"): q = n.packed()
		else:
			q = [0.0, n.size.x * 0.5 + 0.15, n.size.y * 0.5 + 0.15, n.size.z * 0.5 + 0.15]
			x.origin.y -= n.size.y * 0.5
		ms.append(Projection(Vector4(x.basis.x.x, x.basis.x.y, x.basis.x.z, q[0]), Vector4(x.basis.y.x, x.basis.y.y, x.basis.y.z, q[1]),
			Vector4(x.basis.z.x, x.basis.z.y, x.basis.z.z, q[2]), Vector4(x.origin.x, x.origin.y, x.origin.z, q[3])))
	var c := ms.size()
	while ms.size() < 24: ms.append(Projection.IDENTITY)
	for m in _rain:
		m.set_shader_parameter("shelters", ms); m.set_shader_parameter("shelter_count", c)


func _camera() -> Camera3D:
	if Harness.active and Harness._perf_sv and is_instance_valid(Harness._perf_sv):
		return Harness._perf_sv.get_child(0) as Camera3D
	return get_viewport().get_camera_3d()


# ------------------------------------------------------------------ lightning

func _lightning(delta: float) -> void:
	var wait := delta if hold_age < 0.0 else 0.0            # nothing new while one is held for a still
	_next_far -= wait
	if _next_far <= 0.0:
		_next_far = _rng.randf_range(distant_every.x, distant_every.y)
		distant_strike()
	if ship_every.x > 0.0:
		_next_ship -= wait
		if _next_ship <= 0.0:
			_next_ship = _rng.randf_range(ship_every.x, ship_every.y)
			strike_ship()
	flash = 0.0
	var best := 0.0; var from := Vector3.UP
	for f in _flashes.duplicate():
		f["age"] += delta
		var age: float = f["age"]
		if hold_age >= 0.0 and f == _flashes[-1]: age = hold_age; f["age"] = age
		var e := 0.0
		for s: Vector2 in f["strokes"]:
			if age >= s.x: e += s.y * (exp(-(age - s.x) / 0.055) + 0.22 * exp(-(age - s.x) / 0.22))
		f["now"] = e * float(f["energy"])
		if f["moves"] and hold_age < 0.0: f["pos"].x -= speed * delta
		var node: MeshInstance3D = f["bolt"]
		if node:
			if f["moves"]: node.position.x = f["pos"].x - f["x0"]
			(node.material_override as ShaderMaterial).set_shader_parameter("energy", e)
		var here: float = f["now"] / (1.0 + (f["pos"] as Vector3).length_squared() / 810000.0)
		flash += here
		if here > best: best = here; from = f["pos"]
		if age > 1.6:
			if node: node.queue_free()
			_flashes.erase(f)
	if _weather and _weather.get_environment(): _weather.get_environment().ambient_light_energy = ambient + flash * flash_ambient
	_lamp.visible = flash > 0.01
	if _lamp.visible:
		_lamp.light_energy = flash * flash_lamp_energy
		var up := Vector3.UP if absf(from.normalized().y) < 0.98 else Vector3.RIGHT
		_lamp.look_at_from_position(Vector3.ZERO, -from, up)


## A flash out in the storm: mostly inside the cloud, sometimes a channel down to the mountains.
func distant_strike() -> Vector3:
	var a := _rng.randfn(0.0, 1.15)                        # mostly ahead and abeam: the storm comes from +x
	var d := 1100.0 * pow(9.0, _rng.randf())
	var p := Vector3(cos(a) * d, _rng.randf_range(350.0, 900.0), sin(a) * d)
	strike_at(p, _rng.randf_range(0.6, 1.3) * (1.0 + d / 5000.0), _rng.randf() < 0.4)
	return p


## Lightning at a world position now. `energy` 1 is a strong near flash; `channel` draws the bolt from
## there to the ground, otherwise only the cloud lights up.
func strike_at(p: Vector3, energy := 1.0, channel := true) -> void:
	var bolt: MeshInstance3D = null
	if channel:
		var x := p.x + _rng.randf_range(-400, 400); var z := p.z + _rng.randf_range(-400, 400)
		bolt = _bolt([p + Vector3(0, 250, 0), Vector3(x, ground_height(x, z), z)], 2.2, 0.75)
	_flash(p, energy, bolt, true)
	strike.emit(p, clampf(energy * 0.45 / (1.0 + p.length_squared() / 1.0e6), 0.0, 0.6))


## Lightning through the ship now: in at `at` (or one of ship_points), out at ship_exit, on to the ground.
func strike_ship(at := Vector3.INF) -> Vector3:
	if at == Vector3.INF:
		at = ship_points[_rng.randi() % ship_points.size()] if ship_points.size() else Vector3(0, 128, 0)
	var top := at + Vector3(_rng.randf_range(60, 260), _rng.randf_range(520, 700), _rng.randf_range(-220, 220))
	var foot := ship_exit + Vector3(_rng.randf_range(-700, -100), 0, _rng.randf_range(-400, 400))
	foot.y = ground_height(foot.x, foot.z)
	var bolt := _bolt([top, at], 0.5, 0.6)
	var low := _bolt([ship_exit, foot], 0.5, 0.7)
	(low.material_override as ShaderMaterial).set_shader_parameter("energy", 0.0)
	remove_child(low); bolt.add_child(low); low.material_override = bolt.material_override
	_flash(at + (top - at) * 0.35, 1.5, bolt, false)
	strike.emit(at, 1.0)
	return at


func _flash(p: Vector3, energy: float, bolt: MeshInstance3D, moves: bool) -> void:
	var strokes: Array[Vector2] = [Vector2(0.0, 1.0)]
	var t := 0.0
	for i in _rng.randi_range(1, 4):
		t += _rng.randf_range(0.05, 0.19)
		strokes.append(Vector2(t, _rng.randf_range(0.35, 1.0)))
	_flashes.append({"pos": p, "x0": p.x, "energy": energy, "age": 0.0, "now": 0.0, "strokes": strokes, "bolt": bolt, "moves": moves})
	while _flashes.size() > SLOTS:
		var old: Dictionary = _flashes.pop_front()
		if old["bolt"]: old["bolt"].queue_free()
	_queue_thunder(p, energy, bolt != null)


func _bolt(ends: Array, width: float, branchiness: float) -> MeshInstance3D:
	var v := PackedVector3Array(); var nr := PackedVector3Array(); var uv := PackedVector2Array()
	var uv2 := PackedVector2Array(); var ix := PackedInt32Array()
	var todo := [[ends[0], ends[1], width, 1.0, 0]]
	while todo.size():
		var job: Array = todo.pop_back()
		var pts: Array[Vector3] = [job[0], job[1]]
		var sway: float = (job[1] as Vector3).distance_to(job[0]) * 0.11
		while (pts[1] as Vector3).distance_to(pts[0]) > maxf(9.0, float(job[2]) * 6.0) and pts.size() < 200:
			var n: Array[Vector3] = [pts[0]]
			for i in pts.size() - 1:
				var j := Vector3(_rng.randfn(), _rng.randfn() * 0.5, _rng.randfn()) * sway
				n.append((pts[i] + pts[i + 1]) * 0.5 + j); n.append(pts[i + 1])
			pts = n; sway *= 0.57
		for i in pts.size():
			var dir := (pts[mini(i + 1, pts.size() - 1)] - pts[maxi(i - 1, 0)]).normalized()
			var u := float(i) / (pts.size() - 1)
			var b: float = job[3] * (1.0 if job[4] == 0 else 1.0 - 0.85 * u)
			var w: float = job[2] * (1.0 if job[4] == 0 else 1.0 - 0.7 * u)
			for s in 2: v.append(pts[i]); nr.append(dir); uv.append(Vector2(s, u)); uv2.append(Vector2(w, b))
			if i > 0:
				var k := v.size(); ix.append_array([k - 4, k - 3, k - 2, k - 3, k - 1, k - 2])
			if job[4] < 3 and i > 2 and i < pts.size() - 2 and _rng.randf() < branchiness * 9.0 / pts.size() / (1 + job[4]):
				var left: float = (pts[-1] - pts[i]).length() * _rng.randf_range(0.2, 0.6)
				var bd := ((pts[-1] - pts[0]).normalized() + Vector3(_rng.randfn(), _rng.randfn() * 0.4, _rng.randfn()) * 0.6).normalized()
				todo.append([pts[i], pts[i] + bd * left, job[2] * 0.55, job[3] * _rng.randf_range(0.25, 0.5), job[4] + 1])
	var a := []; a.resize(Mesh.ARRAY_MAX)
	a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = nr; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = uv2; a[Mesh.ARRAY_INDEX] = ix
	var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
	var mat := _material("bolt.gdshader"); _mats.erase(mat)
	return _add(m, mat, -110)


# ------------------------------------------------------------------ thunder

const THUNDER := {"ship": ["thunder_ship"], "near": ["thunder_near_1", "thunder_near_2"], "far": ["thunder_far_1", "thunder_far_2", "thunder_far_3"]}

func _queue_thunder(p: Vector3, energy: float, channel: bool) -> void:
	if not sounds or Harness.active: return
	var cam := _camera()
	var d := p.distance_to(cam.global_position) if cam else p.length()
	var kind := "ship" if d < 420.0 else ("near" if d < 2600.0 and channel else "far")
	var list: Array = THUNDER[kind]
	_thunder.append({"wait": d / 343.0 if kind != "ship" else 0.06, "file": list[_rng.randi() % list.size()], "dir": p.normalized(),
		"db": thunder_db + (4.0 if kind == "ship" else -clampf(8.0 * log(maxf(d, 800.0) / 800.0) / log(2.0) * 0.55, 0.0, 16.0) + 3.0 * (energy - 1.0))})


func _sound(delta: float) -> void:
	for t in _thunder.duplicate():
		t["wait"] -= delta
		if t["wait"] > 0.0: continue
		_thunder.erase(t)
		var path := "res://places/armillary/parts/storm/audio/%s.ogg" % t["file"]
		if not ResourceLoader.exists(path): continue
		var s := AudioStreamPlayer3D.new()
		s.stream = load(path); s.volume_db = minf(t["db"], 3.0); s.pitch_scale = _rng.randf_range(0.9, 1.06)
		s.attenuation_model = AudioStreamPlayer3D.ATTENUATION_DISABLED
		s.panning_strength = 0.6; s.max_distance = 0.0
		s.bus = "Weather" if AudioServer.get_bus_index("Weather") >= 0 else "Master"
		add_child(s)
		var cam := _camera()
		s.global_position = (cam.global_position if cam else Vector3.ZERO) + (t["dir"] as Vector3) * 60.0
		s.play(); s.finished.connect(s.queue_free)
