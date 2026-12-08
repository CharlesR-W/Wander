@tool
extends RefCounted
## Shared bits for the event set pieces: clearing generated children, little particle effects
## (splash, dust, flames, sparks) that are switched on and off with `emitting` from a Sequence step
## (GPUParticles `one_shot` + restart() emitted nothing under the harness: docs/recipes/ambient-life.md).


## Remove the generated (internal) children a set piece made last time.
static func clear(host: Node) -> void:
	for c in host.get_children(true):
		if String(c.name).begins_with("_"):
			host.remove_child(c)
			c.queue_free()


static func add(host: Node, child: Node, nm: String) -> Node:
	child.name = nm
	host.add_child(child, false, Node.INTERNAL_MODE_FRONT)
	return child


static func _dot_material(color: Color, additive := false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	if additive: m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.vertex_color_use_as_albedo = true
	m.albedo_color = color
	m.albedo_texture = _soft_dot()
	return m


static var _dot: Texture2D
static func _soft_dot() -> Texture2D:
	if _dot: return _dot
	var img := Image.create(32, 32, false, Image.FORMAT_RGBA8)
	for y in 32:
		for x in 32:
			var d := Vector2(x - 15.5, y - 15.5).length() / 15.5
			img.set_pixel(x, y, Color(1, 1, 1, clampf(1.0 - d, 0.0, 1.0) ** 1.6))
	_dot = ImageTexture.create_from_image(img)
	return _dot


static func _particles(amount: int, life: float, size: float, mat: Material, pm: ParticleProcessMaterial) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = amount
	p.lifetime = life
	p.emitting = false
	p.process_material = pm
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var q := QuadMesh.new()
	q.size = Vector2(size, size)
	q.material = mat
	p.draw_pass_1 = q
	p.visibility_aabb = AABB(Vector3(-4, -1, -4), Vector3(8, 8, 8))
	return p


## White water thrown up where something breaks the surface (`emitting` on for ~0.5 s).
static func splash(width := 1.0) -> GPUParticles3D:
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = Vector3(width * 0.5, 0.02, width * 0.5)
	pm.direction = Vector3.UP
	pm.spread = 40.0
	pm.initial_velocity_min = 1.2
	pm.initial_velocity_max = 2.8
	pm.gravity = Vector3(0, -9.8, 0)
	pm.scale_min = 0.6
	pm.scale_max = 1.4
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 0.9)); g.set_color(1, Color(1, 1, 1, 0.0))
	var gt := GradientTexture1D.new(); gt.gradient = g
	pm.color_ramp = gt
	return _particles(40, 0.9, 0.09, _dot_material(Color(0.86, 0.9, 0.9)), pm)


## Dust or grit falling and puffing out (a grinding slab, a rumble).
static func dust(extents := Vector3(1.5, 0.1, 0.3), color := Color(0.55, 0.52, 0.47, 0.5)) -> GPUParticles3D:
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = extents
	pm.direction = Vector3(0, 0.3, 1)
	pm.spread = 70.0
	pm.initial_velocity_min = 0.2
	pm.initial_velocity_max = 0.7
	pm.gravity = Vector3(0, -0.4, 0)
	pm.damping_min = 0.3
	pm.damping_max = 0.6
	pm.scale_min = 2.0
	pm.scale_max = 5.0
	var g := Gradient.new()
	g.set_color(0, Color(1, 1, 1, 0.0)); g.add_point(0.15, Color(1, 1, 1, 1)); g.set_color(g.get_point_count() - 1, Color(1, 1, 1, 0.0))
	var gt := GradientTexture1D.new(); gt.gradient = g
	pm.color_ramp = gt
	var p := _particles(36, 3.0, 0.35, _dot_material(color), pm)
	p.visibility_aabb = AABB(Vector3(-6, -2, -6), Vector3(12, 8, 12))
	return p


## Flames: additive licks rising from a bowl `radius` m across.
static func flames(radius := 0.35, tint := Color(1.0, 0.55, 0.2)) -> GPUParticles3D:
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = radius
	pm.direction = Vector3.UP
	pm.spread = 12.0
	pm.initial_velocity_min = 0.8
	pm.initial_velocity_max = 1.6
	pm.gravity = Vector3(0, 1.2, 0)
	pm.scale_min = 0.7
	pm.scale_max = 1.3
	var sc := Curve.new(); sc.add_point(Vector2(0, 0.6)); sc.add_point(Vector2(0.3, 1.0)); sc.add_point(Vector2(1, 0.1))
	var sct := CurveTexture.new(); sct.curve = sc
	pm.scale_curve = sct
	var g := Gradient.new()
	g.set_color(0, Color(1.0, 0.85, 0.5, 1.0)); g.add_point(0.4, Color(1.0, 0.45, 0.12, 0.8)); g.set_color(g.get_point_count() - 1, Color(0.4, 0.1, 0.03, 0.0))
	var gt := GradientTexture1D.new(); gt.gradient = g
	pm.color_ramp = gt
	var m := _dot_material(Color(tint.r * 2.2, tint.g * 2.2, tint.b * 2.2), true)
	var p := _particles(48, 0.9, radius * 1.6, m, pm)
	p.visibility_aabb = AABB(Vector3(-2, -1, -2), Vector3(4, 5, 4))
	return p


## Sparks drifting up from a fire.
static func sparks(radius := 0.3) -> GPUParticles3D:
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_SPHERE
	pm.emission_sphere_radius = radius
	pm.direction = Vector3.UP
	pm.spread = 25.0
	pm.initial_velocity_min = 1.0
	pm.initial_velocity_max = 2.6
	pm.gravity = Vector3(0, 0.3, 0)
	pm.turbulence_enabled = true
	pm.turbulence_noise_strength = 0.6
	var g := Gradient.new()
	g.set_color(0, Color(1, 0.8, 0.4, 1)); g.set_color(1, Color(1, 0.3, 0.05, 0))
	var gt := GradientTexture1D.new(); gt.gradient = g
	pm.color_ramp = gt
	var p := _particles(20, 2.2, 0.035, _dot_material(Color(3.0, 1.6, 0.6), true), pm)
	p.visibility_aabb = AABB(Vector3(-3, -1, -3), Vector3(6, 8, 6))
	return p


## The first Terrain/Snowfield's ground height under a world x, z (NAN without one).
static func ground_at(host: Node, x: float, z: float) -> float:
	if not host.is_inside_tree(): return NAN
	var g := host.get_tree().get_first_node_in_group("snowfield")
	if g and g.has_method("height_at"): return g.height_at(x, z)
	return NAN


## The height of the Terrain's *collision* at world (x, z): its 1 m HeightMapShape3D is triangles between
## `height_at` samples on whole metres, which a bank can put well above or below the smooth `height_at`.
## Takes the higher of the cell's two possible diagonals, so a ramp laid over it is never buried.
## NAN without a Terrain. Assumes the Terrain node is unrotated (as the scaffold writes it).
static func collision_ground_at(host: Node, x: float, z: float) -> float:
	if not host.is_inside_tree(): return NAN
	var g := host.get_tree().get_first_node_in_group("snowfield") as Node3D
	if g == null or not g.has_method("height_at"): return NAN
	if g.get("holes") is Array and not (g.get("holes") as Array).is_empty(): return g.ground_at(Vector3(x, 0, z))
	var l := g.to_local(Vector3(x, 0, z))
	var x0 := floorf(l.x); var z0 := floorf(l.z)
	var u := l.x - x0; var v := l.z - z0
	var o := g.global_position
	var h00: float = g.height_at(x0, z0)
	var h10: float = g.height_at(x0 + 1.0, z0)
	var h01: float = g.height_at(x0, z0 + 1.0)
	var h11: float = g.height_at(x0 + 1.0, z0 + 1.0)
	var a := h00 + u * (h10 - h00) + v * (h11 - h10) if u > v else h00 + v * (h01 - h00) + u * (h11 - h01)
	var b := h00 + u * (h10 - h00) + v * (h01 - h00) if u + v < 1.0 else h11 + (1.0 - u) * (h01 - h11) + (1.0 - v) * (h10 - h11)
	return maxf(a, b) + o.y


## A stream if the file exists (sounds may be added later), else null.
static func stream(path: String) -> AudioStream:
	return load(path) as AudioStream if ResourceLoader.exists(path) else null
