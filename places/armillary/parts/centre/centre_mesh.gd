@tool
extends RefCounted
## Mesh builder shared by the Sun hall, the Deck and their passages (grown from parts/drum/drum_mesh.gd).
## One packed surface per material slot, collision triangles per footstep kind, rivets as a MultiMesh.
## Bearings are degrees clockwise from north (-Z), as in design.toml.

const PAL := "res://places/armillary/materials/"
const MATS := {
	"cream": "steel_cream_local.tres", "green": "steel_greygreen_local.tres", "rib": "steel_rib_local.tres",
	"lattice": "steel_lattice_local.tres", "bright": "steel_bright_local.tres", "brass": "brass_local.tres",
	"oak": "oak_joinery_h_local.tres", "oakv": "oak_joinery_v_local.tres", "cork": "cork_local.tres",
	"lino": "lino_local.tres", "slate": "slate_local.tres", "hull": "ferrite_plain.tres", "black": "bakelite_local.tres",
	"glass": "res://places/armillary/parts/storm/rain_glass.tres", "pane": "glass_thick.tres", "edge": "glass_edge.tres",
	"boards": "res://places/armillary/parts/centre/materials/oak_ring.tres",
	"opal": "res://places/armillary/parts/centre/materials/opal.tres",
}
const NO_SHADOW := ["glass", "pane", "edge", "opal"]

var v := {}
var n := {}
var uv := {}
var faces := {}                            # footstep kind -> collision triangles ("" = walls)
var rivets: Array[Transform3D] = []

static func P(b: float, r: float, y := 0.0) -> Vector3:
	return Vector3(r * sin(deg_to_rad(b)), y, -r * cos(deg_to_rad(b)))

func tri(s: String, a: Vector3, b: Vector3, c: Vector3, na: Vector3, nb: Vector3, nc: Vector3, t := []) -> void:
	if not v.has(s):
		v[s] = PackedVector3Array(); n[s] = PackedVector3Array(); uv[s] = PackedVector2Array()
	var x := (b - a).cross(c - a)
	if x.length_squared() < 1e-12: return
	if t.is_empty(): t = [Vector2.ZERO, Vector2.ZERO, Vector2.ZERO]
	if x.dot(na + nb + nc) > 0.0:          # Godot front faces are clockwise
		v[s].append_array([a, c, b]); n[s].append_array([na, nc, nb]); uv[s].append_array([t[0], t[2], t[1]])
	else:
		v[s].append_array([a, b, c]); n[s].append_array([na, nb, nc]); uv[s].append_array(t)

## Flat convex polygon.
func poly(s: String, p: Array, nrm: Vector3, t := []) -> void:
	for i in range(1, p.size() - 1):
		tri(s, p[0], p[i], p[i + 1], nrm, nrm, nrm, [] if t.is_empty() else [t[0], t[i], t[i + 1]])

## Quad with a normal per corner (smooth curved skins).
func smooth(s: String, p: Array, q: Array) -> void:
	tri(s, p[0], p[1], p[2], q[0], q[1], q[2]); tri(s, p[0], p[2], p[3], q[0], q[2], q[3])

## Convex polygon pushed along `off`.
func prism(s: String, top: Array, off: Vector3) -> void:
	var c := off * 0.5
	for p: Vector3 in top: c += p / top.size()
	var bot := []
	for p: Vector3 in top: bot.append(p + off)
	var nt := Vector3.ZERO
	for i in range(1, top.size() - 1): nt += (top[i] - top[0]).cross(top[i + 1] - top[0])
	nt = nt.normalized()
	if nt.dot(off) > 0: nt = -nt
	poly(s, top, nt); poly(s, bot, -nt)
	for i in top.size():
		var j := (i + 1) % top.size()
		var m: Vector3 = (top[j] - top[i]).cross(off).normalized()
		if m.dot((top[i] + top[j] + off) * 0.5 - c) < 0: m = -m
		poly(s, [top[i], top[j], bot[j], bot[i]], m)

## Box in a frame, by ranges.
func fbox(s: String, f: Transform3D, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> void:
	if x1 - x0 < 0.001 or y1 - y0 < 0.001: return
	prism(s, [f * Vector3(x0, y0, z1), f * Vector3(x1, y0, z1), f * Vector3(x1, y1, z1), f * Vector3(x0, y1, z1)], f.basis.z * (z0 - z1))

## Bar from a to b; w across, h along `up`.
func beam(s: String, a: Vector3, b: Vector3, w: float, h: float, up := Vector3.UP) -> void:
	var d := b - a
	if d.length() < 0.002: return
	var x := up.cross(d).normalized() * w / 2
	var y := d.cross(x).normalized() * h / 2
	prism(s, [a - x - y, a + x - y, a + x + y, a - x + y], d)

func tube(s: String, a: Vector3, b: Vector3, r: float, sides := 8, caps := true) -> void:
	if a.distance_to(b) < 0.002: return
	var z := (b - a).normalized()
	var x := (Vector3.UP if absf(z.y) < 0.9 else Vector3.RIGHT).cross(z).normalized()
	var y := z.cross(x)
	for i in sides:
		var n0 := x * cos(TAU * i / sides) + y * sin(TAU * i / sides)
		var n1 := x * cos(TAU * (i + 1) / sides) + y * sin(TAU * (i + 1) / sides)
		smooth(s, [a + n0 * r, b + n0 * r, b + n1 * r, a + n1 * r], [n0, n0, n1, n1])
		if caps:
			tri(s, b, b + n0 * r, b + n1 * r, z, z, z); tri(s, a, a + n0 * r, a + n1 * r, -z, -z, -z)

func ball(s: String, c: Vector3, r: float, seg := 14, rows := 8) -> void:
	for j in rows:
		for i in seg:
			var q := []
			for k: Vector2i in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(1, 1), Vector2i(0, 1)]:
				var th := PI * (j + k.y) / rows; var ph := TAU * (i + k.x) / seg
				q.append(Vector3(sin(th) * cos(ph), cos(th), sin(th) * sin(ph)))
			smooth(s, q.map(func(e: Vector3) -> Vector3: return c + e * r), q)

## Solid of revolution about the Y axis between bearings: `pts` is a closed convex section of (r, y).
func sweep(s: String, pts: Array, b0: float, b1: float, step := 2.5, caps := true) -> void:
	var m := maxi(1, ceili((b1 - b0) / step - 0.001))
	var mid := Vector2.ZERO
	for p: Vector2 in pts: mid += p / pts.size()
	for k in pts.size():
		var p: Vector2 = pts[k]; var q: Vector2 = pts[(k + 1) % pts.size()]
		var e := (q - p).orthogonal().normalized()
		if e.dot((p + q) / 2 - mid) < 0: e = -e
		for i in m:
			var c0 := lerpf(b0, b1, float(i) / m); var c1 := lerpf(b0, b1, float(i + 1) / m)
			var n0 := P(c0, e.x, e.y); var n1 := P(c1, e.x, e.y)
			smooth(s, [P(c0, p.x, p.y), P(c1, p.x, p.y), P(c1, q.x, q.y), P(c0, q.x, q.y)], [n0, n1, n1, n0])
	if caps and b1 - b0 < 359.9:
		for e: Array in [[b0, -1.0], [b1, 1.0]]:
			poly(s, pts.map(func(p: Vector2) -> Vector3: return P(e[0], p.x, p.y)), P(float(e[0]) + 90.0, 1.0) * float(e[1]))

func rect(r0: float, r1: float, y0: float, y1: float) -> Array:
	return [Vector2(r0, y0), Vector2(r1, y0), Vector2(r1, y1), Vector2(r0, y1)]

func sheet(a: Vector3, b: Vector3, c: Vector3, d: Vector3, kind := "") -> void:
	if not faces.has(kind): faces[kind] = PackedVector3Array()
	if kind != "" and (b - a).cross(c - a).y > 0.0: faces[kind].append_array([a, c, b, a, d, c])   # floors face up, or the navmesh skips them
	else: faces[kind].append_array([a, b, c, a, c, d])

## Upright collision sheet from a to b.
func wall(a: Vector3, b: Vector3, h: float, lo := -0.1) -> void:
	sheet(a + Vector3.UP * lo, b + Vector3.UP * lo, b + Vector3.UP * h, a + Vector3.UP * h)

## Row of rivet heads from a to b standing on a face with normal `nrm`.
func rivet_row(a: Vector3, b: Vector3, nrm: Vector3, pitch := 0.16) -> void:
	var k := maxi(1, roundi(a.distance_to(b) / pitch))
	var x := (b - a).normalized()
	for i in k: rivets.append(Transform3D(Basis(x, nrm, x.cross(nrm)), a.lerp(b, (i + 0.5) / k)))

## Bulkhead opening: a flat plate w x h in frame f with a doorway dw x dh (round upper corners), and its rim.
func bulkhead(s: String, rim: String, f: Transform3D, x0: float, x1: float, h: float, dw: float, dh: float, z0: float, z1: float, rad := 0.35) -> void:
	var w := dw / 2
	fbox(s, f, x0, -w, 0, h, z0, z1); fbox(s, f, w, x1, 0, h, z0, z1); fbox(s, f, -w, w, dh, h, z0, z1)
	var path := [Vector2(-w, 0), Vector2(-w, dh - rad)]
	for i in range(1, 7): path.append(Vector2(-w + rad, dh - rad) + Vector2(-cos(PI / 2 * i / 6), sin(PI / 2 * i / 6)) * rad)
	for i in range(0, 7): path.append(Vector2(w - rad, dh - rad) + Vector2(sin(PI / 2 * i / 6), cos(PI / 2 * i / 6)) * rad)
	path.append(Vector2(w, 0))
	for sg: float in [-1.0, 1.0]:                       # corner fillets
		for i in 6:
			var a0 := PI / 2 * i / 6; var a1 := PI / 2 * (i + 1) / 6
			var o := Vector2((w - rad) * sg, dh - rad)
			var q0 := o + Vector2(sg * sin(a0), cos(a0)) * rad; var q1 := o + Vector2(sg * sin(a1), cos(a1)) * rad
			prism(s, [f * Vector3(w * sg, dh, z1), f * Vector3(q0.x, q0.y, z1), f * Vector3(q1.x, q1.y, z1)], f.basis.z * (z0 - z1))
	for i in path.size() - 1:
		var a: Vector2 = path[i]; var b: Vector2 = path[i + 1]
		if a.distance_to(b) < 0.001: continue
		var o := (b - a).orthogonal().normalized()       # away from the opening
		if o.dot((a + b) / 2 - Vector2(0, dh / 2)) < 0: o = -o
		var t := (b - a).normalized() * 0.008
		a -= o * 0.005; b -= o * 0.005                    # proud of the plate's own reveal
		prism(rim, [f * Vector3(a.x - t.x, a.y - t.y, z1 + 0.045), f * Vector3(b.x + t.x, b.y + t.y, z1 + 0.045), f * Vector3(b.x + o.x * 0.1 + t.x, b.y + o.y * 0.1 + t.y, z1 + 0.045), f * Vector3(a.x + o.x * 0.1 - t.x, a.y + o.y * 0.1 - t.y, z1 + 0.045)], f.basis.z * (z0 - z1 - 0.07))
		if a.distance_to(b) > 0.3: rivet_row(f * Vector3(a.x + o.x * 0.05, a.y, z1 + 0.045), f * Vector3(b.x + o.x * 0.05, b.y, z1 + 0.045), f.basis.z, 0.2)

func commit(owner: Node3D, tag := "", far := 0.0) -> void:
	for s: String in v:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v[s]; arr[Mesh.ARRAY_NORMAL] = n[s]
		var mesh := ArrayMesh.new()
		if s == "boards":
			arr[Mesh.ARRAY_TEX_UV] = uv[s]
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
			var st := SurfaceTool.new()
			st.create_from(mesh, 0); st.generate_tangents()
			mesh = st.commit()
		else:
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		var path: String = MATS[s]
		mesh.surface_set_material(0, load(path if path.begins_with("res:") else PAL + path))
		var mi := MeshInstance3D.new()
		mi.name = "_%s%s" % [tag, s.capitalize()]
		mi.mesh = mesh
		if s in NO_SHADOW: mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		if far > 0: mi.visibility_range_end = far
		owner.add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	if not rivets.is_empty():
		var cyl := CylinderMesh.new()
		cyl.top_radius = 0.006; cyl.bottom_radius = 0.014; cyl.height = 0.009
		cyl.radial_segments = 7; cyl.rings = 0; cyl.cap_bottom = false
		cyl.material = load(PAL + MATS["cream"])
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = cyl; mm.instance_count = rivets.size()
		for i in rivets.size(): mm.set_instance_transform(i, rivets[i].translated_local(Vector3(0, 0.0045, 0)))
		var mi := MultiMeshInstance3D.new()
		mi.name = "_%sRivets" % tag
		mi.multimesh = mm; mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		owner.add_child(mi, false, Node.INTERNAL_MODE_FRONT)
	for kind: String in faces:
		var shape := ConcavePolygonShape3D.new()
		shape.backface_collision = true
		shape.set_faces(faces[kind])
		var body := StaticBody3D.new()
		body.name = "_%sSolid%s" % [tag, kind.capitalize()]
		if kind != "": body.set_meta("footstep", kind)
		var cs := CollisionShape3D.new()
		cs.shape = shape
		body.add_child(cs)
		owner.add_child(body, false, Node.INTERNAL_MODE_FRONT)

static func clear(owner: Node3D) -> void:
	var mine := owner.get_children()
	for c in owner.get_children(true):
		if not c in mine: c.free()
