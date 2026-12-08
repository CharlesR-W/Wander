extends Node3D
## Surf on a Terrain's coast (docs/recipes/ambient-life.md): foam lines rolling in, a swash that runs up
## the beach and drains back as lace. One transparent strip (one draw) lying on the sea along the
## waterline; the beach above the water hides its landward half, so it needs no masking. The coast is
## found by marching rays in from the edge of the Terrain (`terrain`) to the first ground above
## `water_level`, every `step_deg`; fine for islands and simple coves (a ray that crosses the sea twice
## keeps the outer coast). Without a terrain set it uses the first Terrain in the scene.
## The sea itself (core/look/water.gdshader) already moves: two noise normal maps scroll with TIME.
## Cost: one alpha-blended strip, a few hundred metres x `width`; only pixels near the waterline.

@export var terrain: NodePath
## Degrees between rays (smaller = smoother coast).
## vista-pilot copy: only the coast within `limit` m of `centre` (x, z) gets surf (0 = all). See GAPS.md.
@export var centre := Vector2.ZERO
@export var limit := 0.0
@export var step_deg := 1.0
## Metres of surf seaward of the waterline.
@export var width := 9.0
@export var period := 7.0
## Metres the water surface rises as a wave runs up (on a 1:10 beach, 0.1 = 1 m up the sand).
@export var swash := 0.09
@export var opacity := 0.85

const SHADER := preload("res://core/kit/ambient/shoreline.gdshader")


func _ready() -> void:
	if Engine.is_editor_hint(): return
	_build.call_deferred()


func _build() -> void:
	var t: Node3D = get_node_or_null(terrain) as Node3D
	if t == null:
		for n in get_tree().get_nodes_in_group("snowfield"):
			if n.has_method("height_at") and n.get("water"): t = n; break
	if t == null or not t.get("water"):
		push_warning("Shoreline: no Terrain with water")
		return
	var wl: float = t.get("water_level")
	var reach: float = float(t.get("size")) * 0.5
	var n := int(round(360.0 / step_deg))
	var pts: Array[Vector2] = []
	for i in n:
		var a := TAU * i / n
		var dir := Vector2(cos(a), sin(a))
		var r := reach
		while r > 0.0 and t.height_at(dir.x * r, dir.y * r) < wl:
			r -= 1.0
		if r <= 0.0:
			pts.append(Vector2.INF)
			continue
		# refine to 5 cm
		var lo := r
		var hi := r + 1.0
		for k in 5:
			var mid := (lo + hi) * 0.5
			if t.height_at(dir.x * mid, dir.y * mid) < wl: hi = mid
			else: lo = mid
		pts.append(dir * ((lo + hi) * 0.5))
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var along := 0.0
	var inner := -3.0   # m landward (under the sand)
	# outward normal of the coast at each point (from its neighbours, leaning on the radial direction)
	var nrm: Array[Vector2] = []
	for i in n:
		var p: Vector2 = pts[i]
		var a: Vector2 = pts[(i - 1 + n) % n]
		var b: Vector2 = pts[(i + 1) % n]
		if p == Vector2.INF or a == Vector2.INF or b == Vector2.INF:
			nrm.append(p.normalized() if p != Vector2.INF else Vector2.ZERO)
			continue
		var tg := (b - a).normalized()
		var o := Vector2(tg.y, -tg.x)
		if o.dot(p) < 0.0: o = -o
		nrm.append((o + p.normalized()).normalized())
	for i in n:
		var p0: Vector2 = pts[i]
		var p1: Vector2 = pts[(i + 1) % n]
		if p0 == Vector2.INF or p1 == Vector2.INF: continue
		if limit > 0.0 and p0.distance_to(centre) > limit: continue
		var o0: Vector2 = nrm[i]
		var o1: Vector2 = nrm[(i + 1) % n]
		var seg := p0.distance_to(p1)
		# a ray that jumped across a cove or headland: leave a gap rather than a folded quad
		if seg > 4.0 * deg_to_rad(step_deg) * maxf(p0.length(), 1.0) or o0.dot(o1) < 0.5: continue
		var q := [
			[p0 + o0 * inner, Vector2(along, inner)], [p1 + o1 * inner, Vector2(along + seg, inner)],
			[p1 + o1 * width, Vector2(along + seg, width)], [p0 + o0 * width, Vector2(along, width)],
		]
		for k in [0, 1, 2, 0, 2, 3]:
			var v: Vector2 = q[k][0]
			st.set_normal(Vector3.UP)
			st.set_uv(q[k][1])
			st.add_vertex(Vector3(v.x, wl + 0.025, v.y))
		along += seg
	var mesh := st.commit()
	var mat := ShaderMaterial.new()
	mat.shader = SHADER
	# built here rather than as a NoiseTexture2D, whose threaded generation left the sampler black
	var fn := FastNoiseLite.new()
	fn.frequency = 0.03
	fn.fractal_octaves = 3
	var img := fn.get_seamless_image(128, 128)
	img.generate_mipmaps()
	mat.set_shader_parameter("noise_tex", ImageTexture.create_from_image(img))
	mat.set_shader_parameter("width", width)
	mat.set_shader_parameter("period", period)
	mat.set_shader_parameter("swash", swash)
	mat.set_shader_parameter("opacity", opacity)
	var mi := MeshInstance3D.new()
	mi.name = "_Surf"
	mi.mesh = mesh
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)
	mi.global_transform = t.global_transform
