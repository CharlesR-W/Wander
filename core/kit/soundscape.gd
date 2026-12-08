class_name Soundscape
extends Node3D
## Outdoor sound for a whole landscape, one node per place (docs/recipes/sound.md "Outdoor soundscape").
## About once a second it reads where the listener stands and mixes a few looped layers to suit it,
## then fades every layer toward its new level over `fade_time` seconds:
##   wind bed      out_wind_soft / _moor / _strong, picked by wind x exposure (ridge loud, hollow quiet),
##                 plus out_air_high, a quiet floor that is always on (the world is never silent)
##   foliage       out_wind_pines / out_wind_leaves by the conifers / broadleaf trees within `tree_radius`,
##                 out_grass_rustle on open grassy ground
##   water         out_sea_far (surf heard from a height), out_sea_shore (swash at the waterline),
##                 out_lake_lap; out_rain_grass and out_thunder_far from the weather
##   life          out_birds_moor (day), out_birds_dawn (dawn/dusk), out_insects_night, out_gulls_far (coast)
## At most `max_voices` layers play at once (the loudest; the air floor always counts as one), and one
## random one-shot at a time: a bird call 40-150 m away in a random direction every 20-90 s (dawn more
## often, night rarely; an owl at night), now and then a gust on exposed ground, a far sheep, dog or bell,
## stones clattering below a slope.
##
## Cues, all computed here from the listener position (player camera, else the current camera):
##  - height above sea: the Terrain's `water_level` when it has `water` (else `sea_level`).
##  - shelter: the horizon around you from Terrain heights (12 bearings, 8-128 m; a hollow sees a high
##    horizon) combined with 8 physics rays (buildings, cliff props, walls) and one ray up (roof, canopy);
##    prominence: your ground against the mean ground 40 m around (ridge +, hollow -).
##    exposure = mostly 1 - shelter, plus prominence and height above sea.
##  - sea distance: rings of Terrain height samples out to 400 m, first one below the water line; plus any
##    Node3D in group "soundscape_sea". Lakes: Node3Ds in group "soundscape_lake" (metadata `radius`, m:
##    distance is measured to the edge). Give a lake or sea that Terrain can't see such a marker.
##  - trees: every NatureScatter's tall instances (mesh 4 m+; "pine/fir/spruce/larch/conifer" in the
##    mesh path = conifer, else broadleaf, "dead" skipped), instanced nature tree_* prefabs, and Node3Ds in
##    group "soundscape_trees" (metadata `kind` "conifer" or "broadleaf"). Indexed once after load.
##  - wind: `wind` (0 still .. 1 gale), raised by a Weather's storm/gust (its `_gust`, as the arctic
##    wind zones read it) and breathing on its own slow gust noise otherwise.
##  - rain / thunder: Weather precipitation (not snow) or a state name with "rain"/"storm"; or `rain`.
##  - time of day: `time_of_day`, or "auto" from the Weather state name (night/moon/star, dawn,
##    dusk/golden/sunset, else day).
## Weather: by default the preset's own bed (env_sea, env_birds_wind, …) is switched off
## (`mute_weather_bed`), since this replaces it; layers play on the Weather's "Weather" bus when there is
## one, so they are ducked and low-passed inside `Indoors` like the wind was.
## Point sources (a stream, a waterfall, a creaking mast) are not layers: instance the prefabs in
## assets/shared/prefabs/ambient/sound_*.tscn where they are.
## Debug: `debug = true` prints the cues and levels every update. WANDER_SOUNDSCAPE_PROBE=1 (headless run
## of a place, see docs/recipes/sound.md) prints the mix at every shot and waypoint marker, then quits.

const AMB := "res://assets/shared/audio/ambience/"
const SFX := "res://assets/shared/audio/sfx/"
## name -> [file in AMB, dB relative to master_db at full cue]. Loops are all -23 LUFS integrated.
const LAYERS := {
	"air": ["out_air_high", -8.0],
	"wind_soft": ["out_wind_soft", -1.0],
	"wind_moor": ["out_wind_moor", 0.0],
	"wind_strong": ["out_wind_strong", 0.0],
	"pines": ["out_wind_pines", -1.0],
	"leaves": ["out_wind_leaves", -1.0],
	"grass": ["out_grass_rustle", -5.0],
	"sea_far": ["out_sea_far", -1.0],
	"sea_shore": ["out_sea_shore", 0.0],
	"lake": ["out_lake_lap", -3.0],
	"rain": ["out_rain_grass", -1.0],
	"thunder": ["out_thunder_far", -4.0],
	"birds_day": ["out_birds_moor", -7.0],
	"birds_dawn": ["out_birds_dawn", -5.0],
	"insects": ["out_insects_night", -6.0],
	"gulls": ["out_gulls_far", -9.0],
}
## One-shot kinds -> [files in SFX, dB relative to event_db, distance range m].
const EVENTS := {
	"bird": [["out_bird_a", "out_bird_b", "out_bird_c", "out_bird_d", "out_bird_e"], 0.0, Vector2(40, 150)],
	"owl": [["out_owl"], 0.0, Vector2(50, 140)],
	"gust": [["out_gust_a", "out_gust_b"], -2.0, Vector2(8, 25)],
	"bell": [["out_bell_far"], -4.0, Vector2(250, 450)],
	"rocks": [["out_rock_clatter"], -3.0, Vector2(30, 80)],
	"dog": [["out_dog_far"], -6.0, Vector2(200, 400)],
	"sheep": [["out_sheep_far"], -4.0, Vector2(80, 200)],
}
const OFF := 0.0
const EYE := 1.62

## Overall level of a layer at full cue (dB). Loops are -23 LUFS, so -14 puts a full layer near -37 LUFS:
## a backdrop well under an audiobook. The whole mix usually lands around -33 to -38 LUFS.
@export_range(-40, 6) var master_db := -14.0
## Seconds for a layer to move most of the way to a new level (smooth, no audible steps).
@export var fade_time := 4.0
## How often the cues are recomputed (s).
@export var update_interval := 1.0
## Layers playing at once (the air floor counts as one); one more voice is kept for one-shots.
@export_range(2, 8) var max_voices := 5
## Base wind, 0 still .. 1 gale. A Weather's storm and gusts raise it.
@export_range(0.0, 1.0) var wind := 0.4
## "auto" reads the Weather state name.
@export_enum("auto", "day", "dawn", "dusk", "night") var time_of_day := "auto"
## Grass cover 0..1; < 0 = guess (0.6 when the Terrain has grass cards or a map, else 0.35).
@export var grass := -1.0
## Rain 0..1; < 0 = from the Weather.
@export var rain := -1.0
## Sea level when no Terrain with `water` is found (also the zero for "height above sea").
@export var sea_level := 0.0
@export var tree_radius := 30.0
## Weighted tree count (1 = a tree at your feet, 0 at tree_radius) that counts as full woodland.
@export var trees_full := 5.0
## Height above sea (m) that counts as fully exposed for the wind.
@export var altitude_scale := 80.0
## Per-layer extra dB, e.g. {"gulls": -6.0, "grass": 3.0}; and stream replacements {"sea_far": stream}.
@export var layer_db: Dictionary = {}
@export var streams: Dictionary = {}
## Switch off the Weather preset's own bed (it would double the wind/sea/birds).
@export var mute_weather_bed := true
## Weather state -> rain (0..1) / distant thunder (0..1). States not listed are dry and quiet.
@export var state_rain: Dictionary = {"night_rain": 0.8, "rain": 0.8, "storm_rain": 1.0}
@export var state_thunder: Dictionary = {"storm_rain": 1.0}

@export_group("One-shots")
@export var events := true
## Seconds between one-shots in daytime (random in range); dawn x0.6, dusk x1.3, night x2.
@export var event_interval := Vector2(20, 90)
@export_range(-40, 6) var event_db := -12.0
## Per-kind weight multipliers, e.g. {"dog": 0.0, "bell": 2.0}.
@export var event_weights: Dictionary = {}

@export_group("Debug")
@export var debug := false

var cues := {}        # last computed cues (read by debug/probe)
var targets := {}     # layer -> target linear gain (after the voice cap)
var _players := {}    # layer -> AudioStreamPlayer
var _gain := {}       # layer -> current linear gain
var _streams := {}    # layer -> AudioStream (null if missing)
var _bus := "Master"
var _weather: Node = null
var _terrain: Node = null
var _t := 0.0
var _time := 0.0
var _trees_built := 0
var _tree_cells := {}   # Vector2i -> Array of Vector3(x, z, kind 0 conifer / 1 broadleaf)
const TREE_CELL := 16.0
var _gust_noise := FastNoiseLite.new()
var _shot: AudioStreamPlayer3D
var _next_event := 0.0
var _rng := RandomNumberGenerator.new()
var _event_streams := {}
var _muted_weather := false


func _ready() -> void:
	add_to_group("soundscape")
	_rng.randomize()
	_gust_noise.seed = _rng.randi()
	_gust_noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	_gust_noise.frequency = 1.0
	_gust_noise.fractal_octaves = 1
	for k: String in LAYERS:
		var s: AudioStream = streams.get(k, null)
		if s == null:
			var p := AMB + str(LAYERS[k][0]) + ".ogg"
			s = load(p) if ResourceLoader.exists(p) else null
			if s == null: push_warning("Soundscape: missing %s" % p)
		_streams[k] = s
		_gain[k] = OFF
	for k: String in EVENTS:
		var arr: Array = []
		for f in EVENTS[k][0]:
			var p := SFX + str(f) + ".ogg"
			if ResourceLoader.exists(p): arr.append(load(p))
		_event_streams[k] = arr
	_shot = AudioStreamPlayer3D.new()
	_shot.attenuation_model = AudioStreamPlayer3D.ATTENUATION_INVERSE_DISTANCE
	_shot.unit_size = 25.0
	_shot.max_distance = 800.0
	_shot.attenuation_filter_cutoff_hz = 7000.0
	_shot.attenuation_filter_db = -18.0
	add_child(_shot)
	_shot.top_level = true
	_next_event = _rng.randf_range(event_interval.x * 0.3, event_interval.x)
	_t = update_interval   # first update on the first physics frame
	if OS.get_environment("WANDER_SOUNDSCAPE_PROBE") != "":
		_probe_markers.call_deferred()


# ------------------------------------------------------------------ scene lookups

func _find_weather() -> Node:
	if _weather == null or not is_instance_valid(_weather):
		_weather = get_tree().get_first_node_in_group("weather")
	return _weather


func _find_terrain() -> Node:
	if _terrain == null or not is_instance_valid(_terrain):
		_terrain = null
		for n in get_tree().get_nodes_in_group("snowfield"):
			if n.has_method("ground_at"):
				_terrain = n
				if "water" in n and n.get("water"): break   # prefer the one with the sea
	return _terrain


func _listener() -> Vector3:
	var cam: Camera3D = null
	# off-screen perf views render through the harness's own SubViewport (as weather.gd's _camera())
	if Harness.active and Harness._perf_sv and is_instance_valid(Harness._perf_sv):
		cam = Harness._perf_sv.get_child(0) as Camera3D
	if cam == null: cam = get_viewport().get_camera_3d()
	if cam: return cam.global_position
	var p := get_tree().get_first_node_in_group("player") as Node3D
	if p: return p.global_position + Vector3(0, EYE, 0)
	return global_position


func _sea_y() -> float:
	var t := _find_terrain()
	if t and "water" in t and t.get("water"):
		return (t as Node3D).global_position.y + float(t.get("water_level"))
	return sea_level


func _ground(x: float, z: float, fallback: float) -> float:
	var t := _find_terrain()
	if t: return float(t.call("ground_at", Vector3(x, 0, z)))
	return fallback


# ------------------------------------------------------------------ trees

func _add_tree(p: Vector3, kind: int, seen: Dictionary) -> void:
	var key := Vector3i(floori(p.x / 1.5), floori(p.z / 1.5), kind)
	if seen.has(key): return
	seen[key] = true
	var c := Vector2i(floori(p.x / TREE_CELL), floori(p.z / TREE_CELL))
	if not _tree_cells.has(c): _tree_cells[c] = []
	_tree_cells[c].append(Vector3(p.x, p.z, kind))


static func _kind_of(path: String) -> int:
	var s := path.to_lower()
	if "dead" in s: return -1
	for w in ["pine", "fir", "spruce", "larch", "conifer", "cedar", "yew"]:
		if w in s: return 0
	return 1


## Indexes trees once the scatters have built (they build deferred); again a few seconds later.
func _build_tree_index() -> void:
	_tree_cells.clear()
	var seen := {}
	var root := get_tree().current_scene if get_tree().current_scene else get_parent()
	for n in root.find_children("*", "", true, false):
		var sc: Script = n.get_script()
		if sc and sc.get_global_name() == "NatureScatter":
			_index_scatter(n, seen)
		elif n is Node3D and (n.is_in_group("soundscape_trees") or (n.scene_file_path.contains("/prefabs/nature/tree_"))):
			var k := _kind_of(n.scene_file_path + " " + str(n.name))
			if n.has_meta("kind"): k = 0 if str(n.get_meta("kind")) == "conifer" else 1
			if k >= 0: _add_tree((n as Node3D).global_position, k, seen)
	_trees_built += 1


## A NatureScatter's trees. Its items are read once: a tree is an item whose path says tree (or whose
## root `metadata/height` is 4 m+), kind from the path. Positions come from its collider body (one
## CollisionShape3D per instance, sharing the prefab's shape resource, so the shape names the item);
## with `colliders` off, from its MultiMeshes (these need a renderer: a --headless run sees none), all
## taken as the scatter's most common tree kind.
func _index_scatter(n: Node, seen: Dictionary) -> void:
	var items: Array = n.get("items") if "items" in n else []
	var shape_kind := {}
	var kinds := [0, 0]
	for it in items:
		var ps := it as PackedScene
		if ps == null: continue
		var inst := ps.instantiate()
		var k := _kind_of(ps.resource_path)
		var tall := ps.resource_path.get_file().contains("tree") or float(inst.get_meta("height", 0.0)) >= 4.0
		if tall and k >= 0:
			kinds[k] += 1
			for cs in inst.find_children("*", "CollisionShape3D", true, false):
				if (cs as CollisionShape3D).shape: shape_kind[(cs as CollisionShape3D).shape] = k
		inst.free()
	if kinds[0] + kinds[1] == 0: return
	var from_colliders := false
	for body in n.get_children(true):
		if body is StaticBody3D:
			for cs in body.get_children():
				if cs is CollisionShape3D and shape_kind.has((cs as CollisionShape3D).shape):
					_add_tree((cs as Node3D).global_position, shape_kind[(cs as CollisionShape3D).shape], seen)
					from_colliders = true
	if from_colliders: return
	var main := 0 if kinds[0] >= kinds[1] else 1
	for mmi in n.get_children(true):
		if not (mmi is MultiMeshInstance3D): continue
		var mm: MultiMesh = (mmi as MultiMeshInstance3D).multimesh
		if mm == null or mm.mesh == null or mm.mesh.get_aabb().size.y < 4.0: continue
		var xf := (mmi as Node3D).global_transform
		for i in mm.instance_count:
			var o := mm.get_instance_transform(i).origin
			if o != Vector3.ZERO: _add_tree(xf * o, main, seen)


func _woods(p: Vector3) -> Vector2:
	var out := Vector2.ZERO   # x conifer, y broadleaf
	var r := tree_radius
	var c0 := Vector2i(floori((p.x - r) / TREE_CELL), floori((p.z - r) / TREE_CELL))
	var c1 := Vector2i(floori((p.x + r) / TREE_CELL), floori((p.z + r) / TREE_CELL))
	for cx in range(c0.x, c1.x + 1):
		for cz in range(c0.y, c1.y + 1):
			for t: Vector3 in _tree_cells.get(Vector2i(cx, cz), []):
				var d := Vector2(t.x - p.x, t.y - p.z).length()
				if d < r:
					var w := 1.0 - d / r
					if t.z < 0.5: out.x += w
					else: out.y += w
	return Vector2(clampf(out.x / trees_full, 0, 1), clampf(out.y / trees_full, 0, 1))


# ------------------------------------------------------------------ cues

func _time_of_day() -> String:
	if time_of_day != "auto": return time_of_day
	var w := _find_weather()
	if w == null: return "day"
	var s := str(w.get("state")).to_lower()
	for k in ["night", "moon", "star"]:
		if k in s: return "night"
	if "dawn" in s: return "dawn"
	for k in ["dusk", "golden", "sunset", "evening"]:
		if k in s: return "dusk"
	return "day"


func compute_cues(eye: Vector3) -> Dictionary:
	var c := {}
	var sea_y := _sea_y()
	var g0 := _ground(eye.x, eye.z, eye.y - EYE)
	c["altitude"] = eye.y - EYE - sea_y
	# horizon shelter from the terrain + prominence
	var shelter_t := 0.0
	var ring := 0.0
	var ring_n := 0
	var dists := [8.0, 16.0, 32.0, 64.0, 128.0]
	for i in 12:
		var a := TAU * i / 12.0
		var dir := Vector2(sin(a), cos(a))
		var best := -1.0
		for d: float in dists:
			var h := _ground(eye.x + dir.x * d, eye.z + dir.y * d, g0)
			best = maxf(best, (h - eye.y) / d)   # tangent of the horizon angle
			if d == 32.0 or d == 64.0:
				ring += h; ring_n += 1
		shelter_t += smoothstep(0.0, 0.3, best)   # 0 at eye level, full at ~17 degrees up
	shelter_t /= 12.0
	var prom := clampf((g0 - ring / maxf(ring_n, 1)) / 12.0, -1.0, 1.0)
	# physics rays: buildings, walls, cliff props, a roof or canopy overhead
	var shelter_r := 0.0
	var overhead := 0.0
	var space := get_world_3d().direct_space_state if is_inside_tree() else null
	if space:
		var ex: Array[RID] = []
		var pl := get_tree().get_first_node_in_group("player")
		if pl is CollisionObject3D: ex.append((pl as CollisionObject3D).get_rid())
		var hits := 0.0
		for i in 8:
			var a := TAU * (i + 0.5) / 8.0
			var dir := Vector3(sin(a), 0.1, cos(a)).normalized()
			var q := PhysicsRayQueryParameters3D.create(eye, eye + dir * 40.0, 0xFFFFFFFF, ex)
			var r := space.intersect_ray(q)
			if r: hits += 1.0 - clampf(eye.distance_to(r["position"]) / 40.0, 0, 1) * 0.7
		shelter_r = hits / 8.0
		var qu := PhysicsRayQueryParameters3D.create(eye, eye + Vector3.UP * 25.0, 0xFFFFFFFF, ex)
		if space.intersect_ray(qu): overhead = 1.0
	var shelter := 1.0 - (1.0 - shelter_t) * (1.0 - shelter_r * 0.8) * (1.0 - overhead * 0.5)
	c["shelter"] = shelter
	c["prominence"] = prom
	var alt_e := clampf(float(c["altitude"]) / altitude_scale, 0.0, 1.0)
	c["exposure"] = clampf(0.65 * (1.0 - shelter) + 0.2 * (prom * 0.5 + 0.5) + 0.25 * alt_e - 0.05, 0.0, 1.0)
	# sea: nearest ground below the water line, on rings around the listener
	var sea_d := INF
	var t := _find_terrain()
	if t and "water" in t and t.get("water"):
		var prev := 0.0
		for r: float in [3.0, 6.0, 10.0, 15.0, 22.0, 32.0, 45.0, 65.0, 90.0, 130.0, 190.0, 280.0, 400.0]:
			var found := false
			for i in 16:
				var a := TAU * i / 16.0
				if _ground(eye.x + sin(a) * r, eye.z + cos(a) * r, 0.0) < sea_y - 0.05:
					found = true; break
			if found:
				sea_d = (prev + r) * 0.5; break
			prev = r
	for n in get_tree().get_nodes_in_group("soundscape_sea"):
		var p := (n as Node3D).global_position
		sea_d = minf(sea_d, maxf(Vector2(p.x - eye.x, p.z - eye.z).length() - float(n.get_meta("radius", 0.0)), 0.0))
	c["sea_dist"] = sea_d
	var lake_d := INF
	for n in get_tree().get_nodes_in_group("soundscape_lake"):
		var p := (n as Node3D).global_position
		lake_d = minf(lake_d, maxf(Vector2(p.x - eye.x, p.z - eye.z).length() - float(n.get_meta("radius", 0.0)), 0.0))
	c["lake_dist"] = lake_d
	var wd := _woods(eye)
	c["conifer"] = wd.x
	c["broadleaf"] = wd.y
	# a wood breaks the wind at head height (the treetops still roar: see mix())
	c["exposure"] = float(c["exposure"]) * (1.0 - 0.45 * maxf(wd.x, wd.y))
	# wind: base, weather storm/gust, own slow breathing
	var gust := 0.5 + 0.5 * clampf(1.3 * _gust_noise.get_noise_1d(_time / 40.0), -1.0, 1.0)
	var w := wind
	var tod := _time_of_day()
	var rain_v := maxf(rain, 0.0)
	var thunder := 0.0
	var wn := _find_weather()
	if wn:
		var cur: Dictionary = wn.get("_cur") if "_cur" in wn else {}
		var storm := float(cur.get("storm", 0.0))
		var sname := str(wn.get("state")).to_lower()
		if "storm" in sname or "blizzard" in sname or "gale" in sname: storm = maxf(storm, 0.7)
		if storm > 0.0 and "_gust" in wn: gust = lerpf(gust, float(wn.get("_gust")), storm)
		w = maxf(w, 0.35 + 0.6 * storm)
		# explicit maps: the polar states carry snow/hail precipitation and "storm" names (night_storm),
		# which must not read as rain or thunder
		var st := str(wn.get("state"))
		if rain < 0.0: rain_v = float(state_rain.get(st, 0.0))
		thunder = float(state_thunder.get(st, 0.0))
	c["gust"] = gust
	c["wind"] = clampf(w * lerpf(0.8, 1.2, gust), 0.0, 1.0)
	# wind where you stand: ridge full, hollow a fraction
	c["wind_here"] = clampf(float(c["wind"]) * lerpf(0.3, 1.25, float(c["exposure"])), 0.0, 1.0)
	c["rain"] = rain_v
	c["thunder"] = thunder
	c["tod"] = tod
	var gr := grass
	if gr < 0.0:
		gr = 0.35
		if t and (("grass" in t and int(t.get("grass")) > 0) or ("shape" in t and str(t.get("shape")) == "map")): gr = 0.6
	c["grass"] = gr
	c["indoors"] = clampf(float(wn.get("_indoor")), 0, 1) if wn and "_indoor" in wn else 0.0
	return c


## Cues -> target linear gain per layer (0..1, before the voice cap).
func mix(c: Dictionary) -> Dictionary:
	var g := {}
	var w: float = c["wind_here"]
	var wtop: float = c["wind"]   # treetops and grass heads feel the open wind even in a hollow
	# three wind intensities, equal-power crossfade around 0.15 / 0.5 / 0.85
	# the intensity picks the loop (timbre); exposure sets the loudness on top (a hollow is ~10 dB
	# quieter than a ridge in the same wind, not just a softer loop)
	var env := lerpf(0.3, 1.0, smoothstep(0.0, 0.9, float(c["exposure"])))
	g["wind_soft"] = _bump(w, -0.2, 0.15, 0.5) * env
	g["wind_moor"] = _bump(w, 0.15, 0.5, 0.85) * env
	g["wind_strong"] = _bump(w, 0.5, 0.85, 1.4) * env
	g["air"] = 0.8
	var woods := maxf(float(c["conifer"]), float(c["broadleaf"]))
	var tree_wind := lerpf(0.35, 1.0, smoothstep(0.1, 0.8, wtop))
	g["pines"] = sqrt(float(c["conifer"])) * tree_wind
	g["leaves"] = sqrt(float(c["broadleaf"])) * tree_wind
	g["grass"] = float(c["grass"]) * (1.0 - woods) * smoothstep(0.08, 0.5, maxf(w, wtop * 0.6)) * (1.0 - 0.5 * float(c["rain"]))
	# sea: swash close to the waterline and low; surf heard from heights and farther off
	var sd: float = c["sea_dist"]
	var alt: float = c["altitude"]
	var shore := (1.0 - smoothstep(5.0, 45.0, sd)) * (1.0 - smoothstep(3.0, 14.0, alt))
	g["sea_shore"] = shore
	var far := 1.0 - smoothstep(10.0, 450.0, sd + maxf(alt, 0.0) * 0.5)
	var screen := lerpf(1.0, 0.35, smoothstep(0.2, 0.7, float(c["shelter"]))) * (1.0 - 0.5 * woods)   # hills, trees
	g["sea_far"] = far * (1.0 - 0.55 * shore) * screen
	g["lake"] = 1.0 - smoothstep(3.0, 35.0, float(c["lake_dist"]))
	g["rain"] = float(c["rain"])
	g["thunder"] = float(c["thunder"])
	var tod: String = c["tod"]
	var dry := 1.0 - 0.8 * float(c["rain"])
	var calm := 1.0 - smoothstep(0.55, 0.95, w)
	var day := 1.0 if tod == "day" else (0.4 if tod == "dusk" else (0.3 if tod == "dawn" else 0.0))
	g["birds_day"] = day * lerpf(1.0, 0.5, woods) * dry * calm
	var chorus := 1.0 if tod == "dawn" else (0.45 if tod == "dusk" else 0.0)
	g["birds_dawn"] = chorus * lerpf(0.5, 1.0, maxf(woods, 0.4)) * dry * calm
	var night := 1.0 if tod == "night" else (0.35 if tod == "dusk" else 0.0)
	g["insects"] = night * dry * (1.0 - smoothstep(0.45, 0.85, w)) * lerpf(0.6, 1.0, 1.0 - float(c["exposure"])) * (1.0 - 0.6 * woods)
	g["gulls"] = (1.0 if tod == "day" else 0.4 if tod != "night" else 0.0) * (1.0 - smoothstep(40.0, 320.0, sd)) * dry * screen
	for k in g: g[k] = clampf(float(g[k]), 0.0, 1.0)
	return g


static func _bump(x: float, a: float, b: float, c: float) -> float:
	# equal-power triangle: 1 at b, 0 at a and c
	if x <= a or x >= c: return 0.0
	var t := (x - a) / (b - a) if x < b else (c - x) / (c - b)
	return sin(t * PI * 0.5)


func _db(k: String) -> float:
	return master_db + float(LAYERS[k][1]) + float(layer_db.get(k, 0.0))


## The voice cap: the `max_voices` loudest audible layers keep their gain (air always), the rest 0.
## Playing layers get a small bonus so near-ties don't swap back and forth; water gets one too, so a
## beach keeps both swash and surf rather than a bird loop. _process() also counts fading tails as
## voices: a newly chosen layer waits for a free voice before it starts.
func cap(g: Dictionary) -> Dictionary:
	var order: Array = []
	for k: String in g:
		if _streams.get(k) == null or float(g[k]) < 0.03: continue
		var loud := linear_to_db(float(g[k])) + _db(k)
		if _gain.get(k, 0.0) > 0.01: loud += 2.0
		if k in ["sea_shore", "sea_far", "lake"]: loud += 4.0
		if k == "air": loud += 100.0
		order.append([loud, k])
	order.sort_custom(func(a, b): return a[0] > b[0])
	var out := {}
	for k in g: out[k] = 0.0
	for i in mini(order.size(), max_voices):
		out[order[i][1]] = g[order[i][1]]
	return out


# ------------------------------------------------------------------ runtime

func _physics_process(delta: float) -> void:
	_time += delta
	_t += delta
	if (_trees_built == 0 and _time > 1.0) or (_trees_built == 1 and _time > 6.0):
		_build_tree_index()
	if _t < update_interval: return
	_t = 0.0
	_update_bus()
	cues = compute_cues(_listener())
	targets = cap(mix(cues))
	if debug: print(_line("", cues, targets))
	if events: _tick_events(update_interval)


func _process(delta: float) -> void:
	if targets.is_empty(): return
	var k_up := 1.0 - exp(-delta / maxf(fade_time * 0.5, 0.05))
	var k_down := 1.0 - exp(-delta / maxf(fade_time * 0.25, 0.05))   # tails clear in ~4 s
	var pitch := lerpf(0.97, 1.04, float(cues.get("gust", 0.5)))
	var voices := 0
	for k in _players:
		if (_players[k] as AudioStreamPlayer).playing: voices += 1
	var audible := false
	for k: String in targets:
		var s: AudioStream = _streams.get(k)
		if s == null: continue
		var tg: float = targets[k]
		var g: float = _gain[k]
		var p: AudioStreamPlayer = _players.get(k)
		var starting := tg > 0.0 and (p == null or not p.playing)
		if starting and k != "air" and voices >= max_voices:
			continue   # no free voice yet: wait for a tail to finish
		g += (tg - g) * (k_up if tg > g else k_down)
		_gain[k] = g
		if p == null and tg > 0.0:
			p = AudioStreamPlayer.new()
			p.stream = Wander.looped(s)
			p.bus = _bus
			p.volume_db = -80.0
			add_child(p)
			_players[k] = p
		if p == null: continue
		if starting:
			p.volume_db = -80.0
			p.play(_rng.randf() * maxf(s.get_length() - 1.0, 0.0))
			voices += 1
		if p.playing:
			p.volume_db = linear_to_db(maxf(g, 0.0001)) + _db(k)
			if k.begins_with("wind"): p.pitch_scale = pitch
			if g > 0.25: audible = true
			if tg == 0.0 and g < 0.02:   # ~34 dB under the layer's full level: inaudible under the rest
				p.stop()
				voices -= 1
				_gain[k] = 0.0
	# hand over from the Weather preset's bed only once our own floor is audibly playing
	if audible and not _muted_weather and mute_weather_bed:
		_mute_weather()


func _update_bus() -> void:
	var b := "Weather" if AudioServer.get_bus_index("Weather") >= 0 else "Master"
	if b != _bus:
		_bus = b
		for k in _players: (_players[k] as AudioStreamPlayer).bus = b
		_shot.bus = b


## The Weather preset's bed (env_sea, env_birds_wind, ...) doubles what the layers do: clear its
## streams and fade its players out (weather.gd is untouched; it fades to silence for a null stream).
func _mute_weather() -> void:
	var w := _find_weather()
	if w == null or not w.has_method("_crossfade"): return
	if not ("_players" in w) or (w.get("_players") as Array).is_empty(): return   # not set up yet
	_muted_weather = true
	w.set("sounds", {})
	for p in ["sound_clear", "sound_overcast_hail", "sound_blizzard", "sound_night"]:
		w.set(p, null)
	w.call("_crossfade", str(w.get("state")), 2.0)


# ------------------------------------------------------------------ one-shots

func _event_weights(c: Dictionary) -> Dictionary:
	var tod: String = c["tod"]
	var dry := 1.0 - 0.9 * float(c["rain"])
	var calm := 1.0 - smoothstep(0.6, 1.0, float(c["wind_here"]))
	var day := 1.0 if tod == "day" else (1.6 if tod == "dawn" else (0.6 if tod == "dusk" else 0.0))
	var w := {
		"bird": day * dry * calm,
		"owl": (1.0 if tod == "night" else (0.3 if tod == "dusk" else 0.0)) * dry,
		"gust": float(c["exposure"]) * smoothstep(0.3, 0.8, float(c["wind"])) * 1.2,
		"bell": 0.06 * (1.0 if tod != "night" else 0.3),
		"rocks": 0.12 * float(c["shelter"]) * dry,
		"dog": 0.05 * dry,
		"sheep": 0.12 * float(c["grass"]) * (1.0 if tod != "night" else 0.2) * (1.0 - maxf(float(c["conifer"]), float(c["broadleaf"]))),
	}
	for k in w:
		w[k] = float(w[k]) * float(event_weights.get(k, 1.0))
		if (_event_streams.get(k, []) as Array).is_empty(): w[k] = 0.0
	return w


func _tick_events(dt: float) -> void:
	_next_event -= dt
	if _next_event > 0.0 or cues.is_empty(): return
	var tod: String = cues["tod"]
	var rate := 0.6 if tod == "dawn" else (1.3 if tod == "dusk" else (2.0 if tod == "night" else 1.0))
	_next_event = _rng.randf_range(event_interval.x, event_interval.y) * rate
	if _shot.playing or float(cues.get("indoors", 0.0)) > 0.5: return
	var w := _event_weights(cues)
	var total := 0.0
	for k in w: total += float(w[k])
	if total <= 0.0: return
	var pick := _rng.randf() * total
	var kind := ""
	for k in w:
		pick -= float(w[k])
		if pick <= 0.0:
			kind = k; break
	if kind == "": return
	var arr: Array = _event_streams[kind]
	var e: Array = EVENTS[kind]
	# somewhere on land (not offshore, not under water): a few tries, else skip this one
	var eye := _listener()
	var sea_y := _sea_y()
	var pos := Vector3.INF
	for i in 8:
		var d := _rng.randf_range((e[2] as Vector2).x, (e[2] as Vector2).y)
		var a := _rng.randf() * TAU
		var q := eye + Vector3(sin(a) * d, 0, cos(a) * d)
		var gy := _ground(q.x, q.z, eye.y - EYE)
		if gy > sea_y + 0.5 or kind == "gust":
			pos = Vector3(q.x, gy + (_rng.randf_range(4.0, 20.0) if kind == "bird" else 1.0), q.z)
			break
	if pos == Vector3.INF: return
	var d := eye.distance_to(pos)
	_shot.global_position = pos
	_shot.stream = arr[_rng.randi() % arr.size()]
	_shot.volume_db = event_db + float(e[1]) + _rng.randf_range(-3.0, 1.5)
	_shot.pitch_scale = _rng.randf_range(0.94, 1.06)
	_shot.play()
	if debug: print("Soundscape: one-shot %s at %.0f m" % [kind, d])


# ------------------------------------------------------------------ debug / probe

const SHOW := ["wind_soft", "wind_moor", "wind_strong", "air", "pines", "leaves", "grass", "sea_far",
	"sea_shore", "lake", "rain", "birds_day", "birds_dawn", "insects", "gulls"]

func _line(label: String, c: Dictionary, g: Dictionary) -> String:
	var parts := PackedStringArray()
	for k: String in SHOW:
		if float(g.get(k, 0.0)) > 0.0:
			parts.append("%s %.0f" % [k, linear_to_db(float(g[k])) + _db(k)])
	return "%s alt %.1f shelter %.2f prom %+.2f exposure %.2f wind %.2f/%.2f sea %s lake %s conifer %.2f broadleaf %.2f %s | %s" % [
		label, float(c["altitude"]), float(c["shelter"]), float(c["prominence"]), float(c["exposure"]),
		float(c["wind"]), float(c["wind_here"]), _m(float(c["sea_dist"])), _m(float(c["lake_dist"])),
		float(c["conifer"]), float(c["broadleaf"]), str(c["tod"]), ", ".join(parts)]


static func _m(d: float) -> String:
	return "-" if d == INF else "%.0fm" % d


## WANDER_SOUNDSCAPE_PROBE=1: the cues and the mix at every shot and waypoint marker, then quit. Each
## layer is printed with the volume_db its player would settle at; the loops are -23 LUFS, so a layer's
## loudness is about -23 + that figure (LUFS). =night (or dawn/dusk/day) forces that time of day.
func _probe_markers() -> void:
	var v := OS.get_environment("WANDER_SOUNDSCAPE_PROBE")
	if v in ["day", "dawn", "dusk", "night"]: time_of_day = v
	for i in 20: await get_tree().physics_frame   # terrain, scatters and colliders build deferred
	_build_tree_index()
	await get_tree().physics_frame
	var ms: Array = get_tree().get_nodes_in_group("shot") + get_tree().get_nodes_in_group("waypoint")
	var trees := 0
	for c in _tree_cells: trees += (_tree_cells[c] as Array).size()
	print("SOUNDSCAPE PROBE (levels: each layer's settled volume_db after the voice cap)  master_db %.0f  max_voices %d  trees indexed %d  sea_y %.2f" % [master_db, max_voices, trees, _sea_y()])
	for m in ms:
		var p := (m as Node3D).global_position
		if str(m.get("kind")) == "waypoint": p.y = _ground(p.x, p.z, p.y) + EYE   # on the floor
		var c := compute_cues(p)
		var g := cap(mix(c))
		print(_line("SOUNDSCAPE %-10s" % m.name, c, g))   # g: targets after the voice cap (what it settles to)
		var ev := _event_weights(c)
		var evs := PackedStringArray()
		for k in ev: if float(ev[k]) > 0.0: evs.append("%s %.2f" % [k, float(ev[k])])
		print("SOUNDSCAPE %-10s one-shot weights: %s" % [m.name, ", ".join(evs)])
	get_tree().quit()
