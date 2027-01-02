extends RefCounted
## Small mesh builder for the ship's outside: quads and bars gathered into one surface per material.
var v := PackedVector3Array()
var n := PackedVector3Array()
var uv := PackedVector2Array()
var uv2 := PackedVector2Array()
var col := PackedColorArray()

## Corners in order round the face; the front is the side `out` points to.
func quad(p: Array, nn: Array, t: Array, t2: Array = [], c := Color.BLACK) -> void:
	var g: Vector3 = (p[1] - p[0]).cross(p[2] - p[0])
	if g.length_squared() < 1e-12: g = (p[2] - p[0]).cross(p[3] - p[0])
	var idx := [0, 2, 1, 0, 3, 2] if g.dot(nn[0] + nn[2]) > 0 else [0, 1, 2, 0, 2, 3]   # Godot's front faces are clockwise
	for i: int in idx:
		v.append(p[i]); n.append(nn[i]); uv.append(t[i]); uv2.append(t2[i] if t2.size() else Vector2.ZERO); col.append(c)

func flat(a: Vector3, b: Vector3, c: Vector3, d: Vector3, out: Vector3) -> void:
	var s := a.distance_to(b); var h := a.distance_to(d)
	quad([a, b, c, d], [out, out, out, out], [Vector2(0, 0), Vector2(s, 0), Vector2(s, h), Vector2(0, h)])

## A straight bar a->b, `w` wide, `d` deep along `up`.
func bar(a: Vector3, b: Vector3, up: Vector3, w: float, d: float) -> void:
	var f := (b - a).normalized(); var s := f.cross(up).normalized(); var u := s.cross(f)
	var x := s * w / 2; var y := u * d / 2
	for k: Array in [[x + y, -x + y, u], [-x - y, x - y, -u], [x - y, x + y, s], [-x + y, -x - y, -s]]:
		flat(a + k[0], b + k[0], b + k[1], a + k[1], k[2])
	flat(a + x + y, a - x + y, a - x - y, a + x - y, -f); flat(b + x + y, b - x + y, b - x - y, b + x - y, f)

## Turn a profile (points of r, y) round `axis_y`, from a0 to a1 (radians), smooth round, flat along the profile.
func lathe(prof: PackedVector2Array, a0: float, a1: float, seg: int, closed := false) -> void:
	var c := Vector2.ZERO
	for p in prof: c += p / prof.size()
	var s := 0.0
	for k in prof.size() - (0 if closed else 1):
		var p := prof[k]; var q := prof[(k + 1) % prof.size()]
		var m := Vector2((q - p).y, -(q - p).x).normalized()
		if m.dot((p + q) / 2 - c) < 0: m = -m
		var l := p.distance_to(q)
		for i in seg:
			var t0 := lerpf(a0, a1, float(i) / seg); var t1 := lerpf(a0, a1, float(i + 1) / seg)
			var d0 := Vector3(cos(t0), 0, sin(t0)); var d1 := Vector3(cos(t1), 0, sin(t1)); var Y := Vector3.UP
			var n0 := d0 * m.x + Y * m.y; var n1 := d1 * m.x + Y * m.y; var r := (p.x + q.x) / 2
			quad([d0 * p.x + Y * p.y, d1 * p.x + Y * p.y, d1 * q.x + Y * q.y, d0 * q.x + Y * q.y], [n0, n1, n1, n0],
				[Vector2(t0 * r, s), Vector2(t1 * r, s), Vector2(t1 * r, s + l), Vector2(t0 * r, s + l)])
		s += l

func commit(parent: Node3D, node_name: String, mat: Material, layers := 1, shadow := true) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.name = node_name
	if v.size():
		var a := []; a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = v; a[Mesh.ARRAY_NORMAL] = n; a[Mesh.ARRAY_TEX_UV] = uv; a[Mesh.ARRAY_TEX_UV2] = uv2; a[Mesh.ARRAY_COLOR] = col
		var m := ArrayMesh.new(); m.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, a)
		mi.mesh = m
	mi.material_override = mat; mi.layers = layers
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if shadow else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	parent.add_child(mi)
	return mi

static func clear(parent: Node) -> void:
	for c in parent.get_children(): if c.name.begins_with("_"): c.free()
