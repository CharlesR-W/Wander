@tool
extends MultiMeshInstance3D
## Wrack: heaps and strands of dark wet kelp left by the tide (adv-stacks; the kits have no seaweed).
## Low lumpy olive-brown mounds as one MultiMesh, standing on the Terrain, leaning with the ground.
## Where: `spots` (x, z, radius: a patch of `per_spot` mounds round each) and `lines` (a polyline whose
## mounds lie `band` m to either side of it, one per `line_step` m: the tide line along a causeway's
## kerbs). Cheap: one draw, no collision.
const TM = preload("res://core/kit/traversal/timber_mesh.gd")

@export var spots := PackedVector3Array():
	set(v): spots = v; _queue()
@export var per_spot := 7:
	set(v): per_spot = v; _queue()
@export var lines := PackedVector3Array():
	set(v): lines = v; _queue()
@export var band := Vector2(1.9, 3.2):      ## distance either side of `lines` (min, max)
	set(v): band = v; _queue()
@export var line_step := 1.6:
	set(v): line_step = v; _queue()
@export var size := Vector2(0.35, 1.3):     ## mound width (min, max); height ~ 0.16 of it
	set(v): size = v; _queue()
@export var min_ground := -0.1:             ## skip mounds where the ground is lower (pools)
	set(v): min_ground = v; _queue()
@export var max_ground := 2.4:              ## and higher (above the tide line)
	set(v): max_ground = v; _queue()
@export var material: Material:
	set(v): material = v; _queue()
@export var seed := 1:
	set(v): seed = v; _queue()

var _queued := false

func _ready() -> void:
	_rebuild.call_deferred()

func _queue() -> void:
	if not is_inside_tree() or _queued: return
	_queued = true
	_rebuild.call_deferred()

## One lumpy flattened dome (unit width, ~0.2 high), a few hundred triangles.
func _mound() -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var rings := 6; var segs := 14
	var noise := FastNoiseLite.new(); noise.seed = 7; noise.frequency = 2.2
	var pos := []
	for r in rings + 1:
		var row := []
		var t := float(r) / rings                          # 0 = top, 1 = rim
		for k in segs:
			var a := TAU * k / segs
			var lump := 1.0 + 0.35 * noise.get_noise_2d(cos(a) * 1.3 + t, sin(a) * 1.3 - t)
			var rad := 0.5 * sin(t * PI * 0.5) * lump
			var y := 0.2 * cos(t * PI * 0.5) * (0.8 + 0.4 * noise.get_noise_2d(a * 3.0, t * 5.0)) - 0.02
			row.append(Vector3(cos(a) * rad, y, sin(a) * rad))
		pos.append(row)
	for r in rings:
		for k in segs:
			var k2 := (k + 1) % segs
			var a: Vector3 = pos[r][k]; var b: Vector3 = pos[r][k2]
			var c: Vector3 = pos[r + 1][k2]; var d: Vector3 = pos[r + 1][k]
			for tri in [[a, c, b], [a, d, c]]:
				for v: Vector3 in tri:
					st.set_uv(Vector2(v.x, v.z))
					st.add_vertex(v)
	st.generate_normals()
	return st.commit()

func _rebuild() -> void:
	_queued = false
	var g := TM.find_ground(self, NodePath())
	var rng := RandomNumberGenerator.new(); rng.seed = seed
	var xs: Array[Transform3D] = []
	var cols: Array[Color] = []
	var place := func(x: float, z: float) -> void:
		var p := Vector3(x, 0, z)
		var y := TM.ground_y(self, g, p) if g != null else 0.0
		if y < min_ground or y > max_ground: return
		var w := rng.randf_range(size.x, size.y)
		var e := 0.35
		var n := Vector3.UP
		if g != null:
			var hx := TM.ground_y(self, g, p + Vector3(e, 0, 0)) - TM.ground_y(self, g, p - Vector3(e, 0, 0))
			var hz := TM.ground_y(self, g, p + Vector3(0, 0, e)) - TM.ground_y(self, g, p - Vector3(0, 0, e))
			n = Vector3(-hx, 2.0 * e, -hz).normalized()
		var b := Basis(Vector3.UP, rng.randf_range(0, TAU))
		b = Basis(Quaternion(Vector3.UP, n)) * b
		b = b.scaled(Vector3(w * rng.randf_range(0.8, 1.6), w * rng.randf_range(0.55, 1.0), w))
		xs.append(Transform3D(b, Vector3(x, TM.to_local_y(self, p, y) - 0.03, z)))
		var k := rng.randf()
		cols.append(Color(0.24, 0.21, 0.08).lerp(Color(0.09, 0.08, 0.04), k))
	for sp in spots:
		for i in per_spot:
			var a := rng.randf_range(0, TAU)
			var r := sp.z * sqrt(rng.randf())
			place.call(sp.x + cos(a) * r, sp.y + sin(a) * r)
	if lines.size() >= 2:
		var rp: Array = TM.resample(lines, line_step)
		var pts: PackedVector3Array = rp[0]
		for i in pts.size():
			var t := TM.tangent(pts, i)
			var side := t.cross(Vector3.UP).normalized()
			for sgn: float in [-1.0, 1.0]:
				if rng.randf() < 0.3: continue
				var o := side * sgn * rng.randf_range(band.x, band.y) + t * rng.randf_range(-0.6, 0.6)
				place.call(pts[i].x + o.x, pts[i].z + o.z)
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = _mound()
	mm.instance_count = xs.size()
	for i in xs.size():
		mm.set_instance_transform(i, xs[i])
		mm.set_instance_color(i, cols[i])
	multimesh = mm
	material_override = material
	cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
