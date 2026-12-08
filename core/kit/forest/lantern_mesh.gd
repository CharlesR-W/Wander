@tool
extends RefCounted
## Shared meshes and materials for the hanging glass lanterns (HangingLantern, LanternCloud):
## a round glass globe (0.30 m across at scale 1) with a brass cap, hanging loop, four brass
## meridian wires and a bottom finial, on a thin dark cord. Built once and cached (static), so every
## lantern in the place shares three meshes and three materials: body (brass + cord), glass, halo.
##
## Mesh space: y = 0 is the top of the lantern's loop, where the cord ends. The lantern hangs below
## (to y = -0.48); the cord is a unit tube from y = 0 to y = 1 that the shaders stretch to the
## instance's cord length (INSTANCE_CUSTOM.b), so one mesh serves every cord length. The shaders
## (lantern_body / lantern_glass / lantern_halo.gdshader, common code in lantern_common.gdshaderinc)
## add the sway about the cord's top, the flicker and the per-instance brightness.
## No lights anywhere: the glow is emission plus a small additive camera-facing halo.

const GLASS_Y := -0.26     # keep in step with lantern_common.gdshaderinc
const GLASS_R := 0.15
const BRASS := Color(0.52, 0.37, 0.17, 1.0)   # alpha = metallic
const CORD := Color(0.13, 0.11, 0.09, 0.0)

static var _meshes: Dictionary = {}
static var _mats: Dictionary = {}


static func meshes() -> Dictionary:
	if _meshes.is_empty():
		_meshes = {"body": _body(), "glass": _glass(), "halo": _halo()}
	return _meshes


static func materials() -> Dictionary:
	if _mats.is_empty():
		for k in ["body", "glass", "halo"]:
			var m := ShaderMaterial.new()
			m.shader = load("res://core/kit/forest/lantern_%s.gdshader" % k)
			if k == "halo": m.render_priority = 1
			_mats[k] = m
	return _mats


## Three MultiMeshInstance3D children of `host` (named `prefix` + Body/Glass/Halo) drawing the
## given lanterns. Each entry: {"xf": Transform3D (origin = lantern top, may be scaled), "custom": Color}.
static func build(host: Node3D, prefix: String, items: Array, aabb: AABB, cast_shadows := false) -> Array[MultiMeshInstance3D]:
	var out: Array[MultiMeshInstance3D] = []
	var ms := meshes()
	var mats := materials()
	for k in ["body", "glass", "halo"]:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_custom_data = true
		mm.mesh = ms[k]
		mm.instance_count = items.size()
		for i in items.size():
			mm.set_instance_transform(i, items[i]["xf"])
			mm.set_instance_custom_data(i, items[i]["custom"])
		var mmi := MultiMeshInstance3D.new()
		mmi.name = prefix + String(k).capitalize()
		mmi.multimesh = mm
		mmi.material_override = mats[k]
		mmi.custom_aabb = aabb
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast_shadows and k == "body" \
			else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if k == "halo": mmi.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		mmi.add_to_group("nav_skip")
		host.add_child(mmi, false, Node.INTERNAL_MODE_FRONT)
		out.append(mmi)
	return out


## Push the look parameters into the instance uniforms of `mmis` (from build()).
static func apply(mmis: Array[MultiMeshInstance3D], p: Dictionary) -> void:
	for mmi in mmis:
		if not is_instance_valid(mmi): continue
		var is_halo := String(mmi.name).ends_with("Halo")
		for key: String in p:
			if key.begins_with("halo_") and not is_halo: continue
			mmi.set_instance_shader_parameter(key, p[key])


# ---------------------------------------------------------------- geometry

static func _body() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	# hanging loop: a small torus in the XY plane, its top at y ~ 0
	_torus(st, Vector3(0, -0.024, 0), 0.017, 0.0045, BRASS)
	# cap: finial knob, dome, skirt, neck collar over the globe's top
	_lathe(st, PackedVector2Array([
		Vector2(0.0, -0.034), Vector2(0.012, -0.040), Vector2(0.010, -0.050),
		Vector2(0.040, -0.058), Vector2(0.070, -0.084), Vector2(0.085, -0.108),
		Vector2(0.070, -0.117), Vector2(0.070, -0.134), Vector2(0.0, -0.137)]), 12, BRASS)
	# bottom cup and drop finial
	_lathe(st, PackedVector2Array([
		Vector2(0.0, -0.37), Vector2(0.088, -0.376), Vector2(0.084, -0.396),
		Vector2(0.040, -0.420), Vector2(0.013, -0.440), Vector2(0.018, -0.460), Vector2(0.0, -0.482)]), 10, BRASS)
	# four meridian wires over the globe
	for k in 4:
		var a := TAU * k / 4.0 + PI / 4.0
		var dir := Vector3(cos(a), 0, sin(a))
		var prev := Vector3.ZERO
		for j in 6:
			var th := lerpf(deg_to_rad(28.0), deg_to_rad(150.0), j / 5.0)
			var p := Vector3(0, GLASS_Y, 0) + (dir * sin(th) + Vector3.UP * cos(th)) * (GLASS_R + 0.003)
			if j > 0: _tube(st, prev, p, 0.0035, 3, BRASS)
			prev = p
	# cord: unit tube from the loop up to y = 1 (stretched by the shader)
	_tube(st, Vector3(0, -0.012, 0), Vector3(0, 1.0, 0), 0.006, 5, CORD)
	st.generate_tangents()
	return st.commit()


static func _glass() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var c := Vector3(0, GLASS_Y, 0)
	var rings := 8      # lean on purpose: clouds draw hundreds of lanterns (was 12 x 20, ~1.7k tris a lantern in all)
	var segs := 14
	for i in rings:
		var t0 := PI * i / rings; var t1 := PI * (i + 1) / rings
		for j in segs:
			var p0 := TAU * j / segs; var p1 := TAU * (j + 1) / segs
			var n00 := Vector3(sin(t0) * cos(p0), cos(t0), sin(t0) * sin(p0))
			var n01 := Vector3(sin(t0) * cos(p1), cos(t0), sin(t0) * sin(p1))
			var n10 := Vector3(sin(t1) * cos(p0), cos(t1), sin(t1) * sin(p0))
			var n11 := Vector3(sin(t1) * cos(p1), cos(t1), sin(t1) * sin(p1))
			_tri(st, [c + n00 * GLASS_R, c + n10 * GLASS_R, c + n11 * GLASS_R], [n00, n10, n11], Color.WHITE)
			_tri(st, [c + n00 * GLASS_R, c + n11 * GLASS_R, c + n01 * GLASS_R], [n00, n11, n01], Color.WHITE)
	return st.commit()


static func _halo() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var p := [Vector3(-0.5, -0.5, 0), Vector3(0.5, -0.5, 0), Vector3(0.5, 0.5, 0), Vector3(-0.5, 0.5, 0)]
	var uv := [Vector2(0, 1), Vector2(1, 1), Vector2(1, 0), Vector2(0, 0)]
	for idx in [0, 2, 1, 0, 3, 2]:
		st.set_normal(Vector3.BACK); st.set_uv(uv[idx]); st.add_vertex(p[idx])
	return st.commit()


## Triangle with front face outward (`n` are the outward normals); Godot fronts wind clockwise.
static func _tri(st: SurfaceTool, p: Array, n: Array, col: Color) -> void:
	var fn: Vector3 = n[0] + n[1] + n[2]
	var order := [0, 1, 2]
	if (p[1] - p[0]).cross(p[2] - p[0]).dot(fn) > 0.0: order = [0, 2, 1]
	for i in order:
		st.set_color(col); st.set_normal(n[i])
		st.set_uv(Vector2(atan2(p[i].z, p[i].x), p[i].y)); st.add_vertex(p[i])


## Surface of revolution about Y from a top-to-bottom profile (x = radius, y = height).
static func _lathe(st: SurfaceTool, prof: PackedVector2Array, segs: int, col: Color) -> void:
	for i in prof.size() - 1:
		var a := prof[i]; var b := prof[i + 1]
		var d := (b - a).normalized()
		var n2 := Vector2(-d.y, d.x)     # outward for a top-to-bottom profile
		if n2.x < 0.0 and absf(n2.x) > 1e-4: n2 = -n2
		for j in segs:
			var p0 := TAU * j / segs; var p1 := TAU * (j + 1) / segs
			var c0 := Vector3(cos(p0), 0, sin(p0)); var c1 := Vector3(cos(p1), 0, sin(p1))
			var q := [c0 * a.x + Vector3.UP * a.y, c1 * a.x + Vector3.UP * a.y, c1 * b.x + Vector3.UP * b.y, c0 * b.x + Vector3.UP * b.y]
			var nn := [c0 * n2.x + Vector3.UP * n2.y, c1 * n2.x + Vector3.UP * n2.y, c1 * n2.x + Vector3.UP * n2.y, c0 * n2.x + Vector3.UP * n2.y]
			_tri(st, [q[0], q[1], q[2]], [nn[0], nn[1], nn[2]], col)
			_tri(st, [q[0], q[2], q[3]], [nn[0], nn[2], nn[3]], col)


static func _tube(st: SurfaceTool, a: Vector3, b: Vector3, r: float, sides: int, col: Color) -> void:
	var az := (b - a).normalized()
	var ref := Vector3.UP if absf(az.y) < 0.9 else Vector3.RIGHT
	var ax := ref.cross(az).normalized()
	var ay := az.cross(ax)
	for i in sides:
		var a0 := TAU * i / sides; var a1 := TAU * (i + 1) / sides
		var n0 := ax * cos(a0) + ay * sin(a0); var n1 := ax * cos(a1) + ay * sin(a1)
		_tri(st, [a + n0 * r, b + n0 * r, b + n1 * r], [n0, n0, n1], col)
		_tri(st, [a + n0 * r, b + n1 * r, a + n1 * r], [n0, n1, n1], col)


static func _torus(st: SurfaceTool, c: Vector3, R: float, r: float, col: Color) -> void:
	var segs := 8; var sides := 4
	for i in segs:
		var u0 := TAU * i / segs; var u1 := TAU * (i + 1) / segs
		for j in sides:
			var v0 := TAU * j / sides; var v1 := TAU * (j + 1) / sides
			var pts := []; var nrm := []
			for uv in [[u0, v0], [u1, v0], [u1, v1], [u0, v1]]:
				var ring := Vector3(cos(uv[0]), sin(uv[0]), 0)
				var n: Vector3 = ring * cos(uv[1]) + Vector3(0, 0, 1) * sin(uv[1])
				pts.append(c + ring * R + n * r); nrm.append(n)
			_tri(st, [pts[0], pts[1], pts[2]], [nrm[0], nrm[1], nrm[2]], col)
			_tri(st, [pts[0], pts[2], pts[3]], [nrm[0], nrm[2], nrm[3]], col)
