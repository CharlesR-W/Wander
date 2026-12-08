@tool
class_name SunPatch
extends Node3D
## Sun through the canopy, faked cheaply (docs/recipes/deep-forest.md): one SpotLight3D far up the sun
## direction throws a light cookie (dapples, or a clearing's full sun with leafy flecks at its rim) on a
## patch of ground `radius` m across, and fake god-ray shafts (sun_shaft.gdshader: additive camera-facing
## quads) stand on the cookie's brightest spots, slanting up toward the sun into the canopy. No shadows
## from leaves; `shadows` = true lets trunks and ferns in the patch cast real ones (one spot shadow).
## Origin = centre of the patch on the ground. The sun comes from `sun_azimuth_deg` (0 = +X, 90 = -Z,
## counter-clockwise from above, as GiantTree) at `sun_elevation_deg`. Same sun for every patch in a
## place: copy the two angles.
## `cookie` + `cookie_spots` (the generator's JSON: bright spots in cookie UV, which become shafts):
## textures/dapple_a.png/.json (a scatter of sun flecks), clearing_a.png/.json (a sunlit gap).
## Cost: one unshadowed spot light (per-pixel over its patch) + a few additive quads.

const SHADER := preload("res://core/kit/forest/sun_shaft.gdshader")
const NOISE := preload("res://assets/shared/prefabs/forest/textures/canopy_noise.png")

@export var radius := 7.0:
	set(v): radius = v; _queue()
@export_range(10.0, 89.0) var sun_elevation_deg := 58.0:
	set(v): sun_elevation_deg = v; _queue()
@export var sun_azimuth_deg := 120.0:
	set(v): sun_azimuth_deg = v; _queue()
## How far up the sun direction the light sits (m); farther = parallel light, flatter falloff.
@export var distance := 40.0:
	set(v): distance = v; _queue()
@export var energy := 12.0:
	set(v): energy = v; _queue()
@export var color := Color(1.0, 0.88, 0.66):
	set(v): color = v; _queue()
@export var cookie: Texture2D = preload("res://assets/shared/prefabs/forest/textures/dapple_a.png"):
	set(v): cookie = v; _queue()
@export_file("*.json") var cookie_spots := "res://assets/shared/prefabs/forest/textures/dapple_a.json":
	set(v): cookie_spots = v; _queue()
@export var shadows := false:
	set(v): shadows = v; _queue()
## Shafts: on the cookie's bright spots, `shaft_height` m tall (to the canopy), `shaft_strength`
## brightness (additive), `shaft_width` x the spot's size.
@export var shafts := true:
	set(v): shafts = v; _queue()
@export var shaft_height := 22.0:
	set(v): shaft_height = v; _queue()
@export var shaft_strength := 0.1:
	set(v): shaft_strength = v; _queue()
@export var shaft_width := 1.3:
	set(v): shaft_width = v; _queue()
## Extra faint shafts at random over the patch (0 = only the cookie's spots).
@export var extra_shafts := 2:
	set(v): extra_shafts = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var _pending := false


func _ready() -> void:
	_queue()


func _queue() -> void:
	if _pending or not is_inside_tree():
		return
	_pending = true
	_build.call_deferred()


func sun_dir() -> Vector3:
	## Unit vector toward the sun (local).
	var el := deg_to_rad(sun_elevation_deg)
	var az := deg_to_rad(sun_azimuth_deg)
	return Vector3(cos(el) * cos(az), sin(el), -cos(el) * sin(az)).normalized()


func _build() -> void:
	_pending = false
	for c in get_children():
		if c.has_meta("_gen"):
			remove_child(c)
			c.queue_free()
	var sd := sun_dir()
	var lp := sd * distance
	# the cone covers a disc of `radius` across the beam (the ground patch is that, stretched by the slant)
	var half := rad_to_deg(atan(radius / distance))
	var spot := SpotLight3D.new()
	spot.name = "Sun"
	spot.set_meta("_gen", true)
	add_child(spot)
	var up := Vector3.UP if absf(sd.y) < 0.99 else Vector3.FORWARD
	spot.transform = Transform3D(Basis.looking_at(-sd, up), lp)
	spot.spot_angle = half
	spot.spot_angle_attenuation = 0.2
	spot.spot_range = distance + radius * 2.0 + 10.0
	spot.spot_attenuation = 0.0
	spot.light_energy = energy
	spot.light_color = color
	spot.light_projector = cookie
	spot.shadow_enabled = shadows
	spot.light_specular = 0.3
	spot.light_volumetric_fog_energy = 1.0
	if not shafts:
		return
	# shafts: cookie UV -> a point across the beam at the light's distance -> along the beam to the ground
	var spots: Array = []
	if cookie_spots != "" and FileAccess.file_exists(cookie_spots):
		var j: Variant = JSON.parse_string(FileAccess.get_file_as_string(cookie_spots))
		if j is Dictionary:
			spots = j.get("spots", [])
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	for i in extra_shafts:
		var a := rng.randf() * TAU
		var rr := sqrt(rng.randf()) * 0.35
		spots.append({"u": 0.5 + cos(a) * rr, "v": 0.5 + sin(a) * rr, "r": rng.randf_range(0.03, 0.05),
			"b": rng.randf_range(0.35, 0.6)})
	var b := spot.transform.basis   # -Z = beam direction, X / Y = across
	var span := distance * tan(deg_to_rad(half))   # cookie edge (UV 0 / 1) at the light's distance
	var v := PackedVector3Array()
	var uv := PackedVector2Array()
	var uv2 := PackedVector2Array()
	var ix := PackedInt32Array()
	for s in spots:
		var ox := (float(s["u"]) - 0.5) * 2.0 * span
		var oy := -(float(s["v"]) - 0.5) * 2.0 * span
		var dir := (-b.z * distance + b.x * ox + b.y * oy).normalized()
		# ground: the plane y = 0 (the patch's origin)
		if dir.y > -0.05:
			continue
		var t := -lp.y / dir.y
		var g := lp + dir * t
		var top := g + sd * (shaft_height / maxf(sd.y, 0.2))
		var w := float(s["r"]) * 2.0 * span * 2.0 * shaft_width
		var base := v.size()
		for k in 4:
			var across := -1.0 if k % 2 == 0 else 1.0
			var al := float(k / 2)
			v.append(g.lerp(top, al))
			uv.append(Vector2(across, al))
			uv2.append(Vector2(w, float(s["b"])))
		ix.append_array([base, base + 1, base + 2, base + 1, base + 3, base + 2])
	if v.is_empty():
		return
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = v
	arr[Mesh.ARRAY_TEX_UV] = uv
	arr[Mesh.ARRAY_TEX_UV2] = uv2
	arr[Mesh.ARRAY_INDEX] = ix
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	mat.set_shader_parameter("axis_local", sd)
	mat.set_shader_parameter("color", Vector3(color.r, color.g, color.b))
	mat.set_shader_parameter("strength", shaft_strength)
	mat.set_shader_parameter("noise_tex", NOISE)
	mesh.surface_set_material(0, mat)
	var mi := MeshInstance3D.new()
	mi.name = "Shafts"
	mi.mesh = mesh
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.set_meta("_gen", true)
	var aabb := mesh.get_aabb().grow(8.0)
	mi.custom_aabb = aabb
	add_child(mi)
