@tool
class_name LanternLine
extends Sequence
## A line of lanterns on timber posts that light one after another along a path (docs/recipes/events.md).
## A Sequence: anything calls `trigger()`. `points` is the path (local XZ; with `snap` each post stands
## on the Terrain, otherwise at the point's y). A lantern every `spacing` m along it from the first
## point (0 = one at each point), `side` m to the right of the path (negative = left; `alternate`
## swaps sides each time), its arm reaching over the path. They light in order every `interval` s.
## Cost: the glow is emissive glass plus a camera-facing halo (core: no light); only `lights` real
## unshadowed OmniLights exist, following the lit lanterns nearest the camera (per-pixel lights are
## the frame cost: docs/recipes/lighting-and-frame-time.md). Each lantern is ~4 draws.

const M = preload("res://core/kit/events/ev_mesh.gd")
const FX = preload("res://core/kit/events/ev_fx.gd")
const LANTERN := preload("res://assets/library/models/Lantern_01/Lantern_01.gltf")
const HALO := preload("res://assets/shared/prefabs/landmarks/beacon_halo.tscn")
const GLOW := preload("res://assets/shared/prefabs/events/materials/ev_glow.tres")

@export var points := PackedVector3Array([Vector3(0, 0, 0), Vector3(0, 0, -30)]):
	set(v): points = v; _queue()
@export var spacing := 7.0:
	set(v): spacing = v; _queue()
@export var side := 1.1:
	set(v): side = v; _queue()
@export var alternate := false:
	set(v): alternate = v; _queue()
@export var snap := true:
	set(v): snap = v; _queue()
@export var post_height := 2.3:
	set(v): post_height = v; _queue()
@export var lantern_scale := 1.5:
	set(v): lantern_scale = v; _queue()
@export var interval := 0.7
## Emission energy of a lit lantern's glass.
@export var glow := 5.0
@export var glow_color := Color(1.0, 0.62, 0.28):
	set(v): glow_color = v; _queue()
## Real lights following the nearest lit lanterns (0 = none).
@export var lights := 2:
	set(v): lights = v; _queue()
@export var light_energy := 1.4
@export var light_range := 8.0
@export var light_color := Color(1.0, 0.72, 0.45)
@export var timber_material: Material = preload("res://assets/shared/prefabs/traversal/materials/trail_timber_dark.tres"):
	set(v): timber_material = v; _queue()
@export var iron_material: Material = preload("res://assets/shared/prefabs/events/materials/ev_iron.tres"):
	set(v): iron_material = v; _queue()
@export var light_sound: AudioStream
@export var seed := 1:
	set(v): seed = v; _queue()

var _queued := false
var _lamps: Array[Vector3] = []          # local glass centres
var _glass: Array[StandardMaterial3D] = []
var _omni: Array[OmniLight3D] = []
var _omni_at: Array[int] = []
var _omni_e: Array[float] = []
var _pick_t := 0.0


func _ready() -> void:
	_rebuild()
	super._ready()
	if not Engine.is_editor_hint():
		set_physics_process(lights > 0)


func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()


## Lantern feet (local) and the direction of the path there.
func _sites() -> Array:
	var out := []
	if points.size() < 2: return out
	var lens: Array[float] = [0.0]
	for i in range(1, points.size()):
		lens.append(lens[-1] + Vector2(points[i].x - points[i - 1].x, points[i].z - points[i - 1].z).length())
	var total := lens[-1]
	var ds: Array[float] = []
	if spacing <= 0.0:
		ds = lens.duplicate()
	else:
		var d := 0.0
		while d <= total + 0.01:
			ds.append(d); d += spacing
	var k := 0
	for n in ds.size():
		var d := ds[n]
		while k < points.size() - 2 and lens[k + 1] < d: k += 1
		var a := points[k]; var b := points[k + 1]
		var f := clampf((d - lens[k]) / maxf(lens[k + 1] - lens[k], 0.001), 0.0, 1.0)
		var p := a.lerp(b, f)
		var dir := Vector3(b.x - a.x, 0, b.z - a.z).normalized()
		var right := Vector3(-dir.z, 0, dir.x)
		var s := side * (-1.0 if alternate and n % 2 == 1 else 1.0)
		out.append({"foot": p + right * s, "toward": -right * signf(s) if s != 0.0 else dir})
	return out


func _rebuild() -> void:
	_queued = false
	FX.clear(self)
	_lamps.clear(); _glass.clear(); _omni.clear(); _omni_at.clear(); _omni_e.clear()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var col := StaticBody3D.new()
	FX.add(self, col, "_Posts")
	var i := 0
	for s in _sites():
		var foot: Vector3 = s["foot"]
		if snap and is_inside_tree():
			var w := to_global(foot)
			var g := FX.ground_at(self, w.x, w.z)
			if not is_nan(g): foot.y = to_local(Vector3(w.x, g, w.z)).y
		var toward: Vector3 = s["toward"]
		var lamp := Node3D.new()
		lamp.position = foot
		lamp.rotation.y = atan2(-toward.x, -toward.z) + rng.randf_range(-0.06, 0.06)   # -Z = toward the path
		FX.add(self, lamp, "_Lamp%d" % i)
		# post + arm + brace + hook, one mesh
		var st := SurfaceTool.new()
		st.begin(Mesh.PRIMITIVE_TRIANGLES)
		var h := post_height + rng.randf_range(-0.08, 0.08)
		M.box(st, Vector3(-0.075, -0.45, -0.075), Vector3(0.075, h, 0.075))
		M.box(st, Vector3(-0.045, h - 0.2, -0.72), Vector3(0.045, h - 0.1, 0.06))
		var tm := MeshInstance3D.new()
		tm.mesh = st.commit()
		tm.material_override = timber_material
		lamp.add_child(tm)
		var ist := SurfaceTool.new()
		ist.begin(Mesh.PRIMITIVE_TRIANGLES)
		M.box(ist, Vector3(-0.08, h - 0.26, -0.08), Vector3(0.08, h - 0.04, 0.08))       # iron collar
		M.box(ist, Vector3(-0.012, h - 0.42, -0.64), Vector3(0.012, h - 0.2, -0.616))     # hook rod
		var im := MeshInstance3D.new()
		im.mesh = ist.commit()
		im.material_override = iron_material
		lamp.add_child(im)
		var ln := LANTERN.instantiate() as Node3D
		ln.scale = Vector3.ONE * lantern_scale
		var lan_top := h - 0.42
		ln.position = Vector3(0, lan_top - 0.29 * lantern_scale, -0.628)
		lamp.add_child(ln)
		var gl := ln.find_child("Lantern_01_glass", true, false) as MeshInstance3D
		var gm := GLOW.duplicate() as StandardMaterial3D
		gm.emission = glow_color
		if gl: gl.material_override = gm
		_glass.append(gm)
		var glass_at := ln.position + Vector3(0, 0.1 * lantern_scale, 0)
		var halo := HALO.instantiate() as MeshInstance3D
		var hm := (halo.get_surface_override_material(0) as ShaderMaterial).duplicate() as ShaderMaterial
		hm.set_shader_parameter("tint", glow_color)
		hm.set_shader_parameter("energy", 3.0)
		hm.set_shader_parameter("near_size", 0.5)
		hm.set_shader_parameter("min_angle", 0.004)
		halo.set_surface_override_material(0, hm)
		halo.position = glass_at
		halo.name = "Halo"
		lamp.add_child(halo)
		halo.set_instance_shader_parameter("intensity", 0.0)
		_lamps.append(lamp.transform * glass_at)
		var cs := CollisionShape3D.new()
		var b := BoxShape3D.new()
		b.size = Vector3(0.2, h + 0.45, 0.2)
		cs.shape = b
		cs.position = foot + Vector3(0, (h - 0.45) * 0.5, 0)
		col.add_child(cs)
		i += 1
	for k in lights:
		var o := OmniLight3D.new()
		o.light_color = light_color
		o.omni_range = light_range
		o.omni_attenuation = 1.4
		o.light_energy = 0.0
		o.shadow_enabled = false
		o.visible = false
		FX.add(self, o, "_Light%d" % k)
		_omni.append(o); _omni_at.append(-1); _omni_e.append(0.0)


func _generated_steps() -> Array[SeqStep]:
	var out: Array[SeqStep] = []
	var snd := light_sound if light_sound else FX.stream("res://assets/shared/audio/sfx/ev_lantern.ogg")
	for i in _lamps.size():
		var t0 := i * interval
		var lp := NodePath("_Lamp%d" % i)
		var gp := NodePath("_Lamp%d/Halo" % i)
		out.append(SeqStep.tw(t0, gp, "instance_shader_parameters/intensity", 1.0, 0.6, 0.0, Tween.TRANS_EXPO, Tween.EASE_OUT))
		if snd: out.append(SeqStep.snd(t0, lp, snd, -6.0, 0.9 + 0.05 * (i % 5), 6.0))
	return out


## The glass emission is driven here rather than by a property step, so a lantern flutters as it
## catches and the real lights can follow how lit each one is.
var _lit: Array[float] = []
var _lit_to: Array[float] = []

func _refresh(jump: bool) -> void:
	super._refresh(jump)
	# keep glass in step with the playhead: lamp i is lit once t passes i * interval
	while _lit.size() < _glass.size():
		_lit.append(0.0); _lit_to.append(0.0)
	for i in _glass.size():
		var want := 1.0 if _passed(i * interval) else 0.0
		_lit_to[i] = want
		if jump:
			_lit[i] = want
			_glass[i].emission_energy_multiplier = glow * want
	set_physics_process(true)


func _physics_process(delta: float) -> void:
	if Engine.is_editor_hint(): return
	var busy := false
	for i in _lit.size():
		if absf(_lit[i] - _lit_to[i]) > 0.001:
			busy = true
			var up := _lit_to[i] > _lit[i]
			_lit[i] = move_toward(_lit[i], _lit_to[i], delta * (2.2 if up else 1.0))
			# a catching flame: a quick flutter on the way up
			var flick := 1.0 - 0.35 * (1.0 - _lit[i]) * absf(sin((t + i) * 37.0)) if up else 1.0
			_glass[i].emission_energy_multiplier = glow * _lit[i] * flick
	_lights(delta)
	if not busy and _omni.is_empty(): set_physics_process(false)


func _lights(delta: float) -> void:
	if _omni.is_empty(): return
	var cam := _view_camera()
	if cam == null: return
	_pick_t -= delta
	if _pick_t <= 0.0:
		_pick_t = 0.3
		var eye := to_local(cam.global_position)
		var order := []
		for i in _lamps.size():
			if i < _lit.size() and _lit[i] > 0.3:
				order.append([_lamps[i].distance_squared_to(eye), i])
		order.sort_custom(func(a, b): return a[0] < b[0])
		var want := []
		for k in mini(order.size(), _omni.size()): want.append(order[k][1])
		# keep lights that already sit on a wanted lantern; hand the rest out
		var free := []
		for k in _omni.size():
			if _omni_at[k] in want: want.erase(_omni_at[k])
			else: free.append(k)
		for k in free:
			_omni_at[k] = want.pop_front() if not want.is_empty() else -1
	for k in _omni.size():
		var o := _omni[k]
		var target := -1 if _omni_at[k] < 0 else _omni_at[k]
		var at_lamp := target >= 0 and o.position.distance_to(_lamps[target]) < 0.01
		var goal := light_energy * (_lit[target] if target >= 0 and target < _lit.size() else 0.0) if at_lamp else 0.0
		_omni_e[k] = move_toward(_omni_e[k], goal, delta * light_energy * 3.0)
		if not at_lamp and _omni_e[k] <= 0.001 and target >= 0:
			o.position = _lamps[target]   # moved while dark
		o.light_energy = _omni_e[k]
		o.visible = _omni_e[k] > 0.001
